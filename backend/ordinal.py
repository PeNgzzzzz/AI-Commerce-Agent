"""Ground the model's saved-search address separately from explicit product positions."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from pathlib import Path

from .prices import PRICE_REFERENCE
from .shopping_language import mark_positions, normalize, positions

CHECKPOINT = Path(__file__).with_name("data") / "ordinal_policy.npz"
RANKS = ("previous", "second", "third", "fourth", "unknown")
ROLES = ("search", "card", "other")
HISTORY = (*RANKS, "oldest", "page")
GOALS = ("list", "details", "compare", "price", "rating")
OPERATIONS = (*GOALS, "sequence")
SOURCES = ("current", "saved", "recall", "redirect", "literal", "other")
TAGS = (*HISTORY, *OPERATIONS, *SOURCES, *ROLES)


@dataclass(frozen=True)
class Evidence:
    history: dict[str, float]
    goals: dict[str, float]
    roles: list[tuple]
    sources: dict[str, float]


def winner(scores):
    top, second = sorted(scores, key=scores.get, reverse=True)[:2]
    return top, scores[top] - scores[second]


_EN = ("first", "second", "third", "fourth", "fifth", "sixth")
_ZH = "一二三四五六"
_MARKER = re.compile(
    r"\b(?:" + "|".join(_EN) + r")\b|第\s*[一二三四五六](?![十百千万])"
    r"|(?:第\s*|#\s*|(?<![\w$#]))[1-6](?:st|nd|rd|th)?(?![a-z0-9]|\.\d)",
    re.IGNORECASE,
)


def mentions(text: str):
    """Literal coordinates only. The transformer distinguishes their referents."""
    spans = []
    for match in _MARKER.finditer(text):
        token = match[0].lower().replace("第", "").replace("#", "").strip()
        if token in _EN:
            number = _EN.index(token) + 1
        elif token in _ZH:
            number = _ZH.index(token) + 1
        else:
            number = int(token[0])
        spans.append((*match.span(), number))
    return spans


def bind_ordinal(req, rank, ordinal, vocabulary):
    """Validate a single model-selected ordinal without editing any literal filter."""
    if not ordinal:
        return req
    text = req.raw.strip()
    spans = mentions(text)
    if not 1 <= ordinal <= len(spans) or rank not in RANKS[:4]:
        return replace(req, missing_topic=True)
    start, end, number = spans[ordinal - 1]
    if number > 4 or RANKS[number - 1] != rank:
        return replace(req, missing_topic=True)
    # Never let a proposal erase an unambiguous card or currency literal.
    left, right = text[:start].rstrip(), text[end:].lstrip()
    if (
        text[start] == "#"
        or left.endswith("$")
        or re.search(r"\b(?:items?|products?|results?|options?|listings?|cards?)$", left, re.IGNORECASE)
        or re.match(
            r"(?:美元|美金|元|件|款|双|个?商品|个?产品|个?结果|[项条]结果|\b(?:item|option|product|result|card|listing)s?\b)",
            right,
            re.IGNORECASE,
        )
    ):
        return replace(req, missing_topic=True)
    # Price and category extraction has already finished. Re-tokenize only
    # the position expression and require a single, exact deletion. A
    # normalized-away search ordinal cannot consume an additional card.
    marked = mark_positions(normalize(text[:start] + " " + text[end:]), vocabulary)
    changed = False
    for size in (1, 2, 3):
        before, after = positions(req.text, size), positions(marked, size)
        if before == after:
            continue
        if not any(
            item == number and before[:i] + before[i + 1 :] == after for i, item in enumerate(before)
        ):
            return req
        changed = True
    return replace(req, text=marked) if changed else req


def read(models, message, offsets, prefix, tokens, lengths):
    """Score one global span and each literal coordinate from the existing Qwen pass."""
    if not models or offsets is None:
        return None
    import torch

    from .context_policy import token_spans

    text = message.strip()
    found = mentions(text)
    # Too many literals for this instruction type. Keep the previous readout
    # instead of silently truncating a shopper's list or a long number.
    if not text or len(found) > 8:
        return None
    spans = token_spans([(0, len(text), 0), *found], offsets, prefix)
    if not spans:
        return None
    with torch.inference_mode():
        locations = torch.tensor([spans])
        values = torch.stack([model(tokens, lengths, locations)[0] for model in models]).mean(0)
        sizes = (len(HISTORY), len(OPERATIONS), len(SOURCES), len(ROLES))
        history, goals, sources, roles = values.split(sizes, dim=-1)
    return Evidence(
        dict(zip(HISTORY, history[0].tolist(), strict=True)),
        dict(zip(OPERATIONS, goals[0].tolist(), strict=True)),
        [(n, *scores) for (_, _, n), scores in zip(found, roles[1:].tolist(), strict=True)],
        dict(zip(SOURCES, sources[0].tolist(), strict=True)),
    )


def combine(intent, vote, treatment, margin) -> int | None:
    """Return the 1-based coordinate, zero for no marker or None for a conflict."""
    if vote is None:
        return 0
    history, goals, roles = vote.history, vote.goals, vote.roles
    reference, prior = intent["reference"], intent["history"]
    prior_rank = max(prior, key=prior.get)
    elected = max(history, key=history.get)
    if elected == "page":
        return 0
    candidates = [
        (i, n, search - max(card, other))
        for i, (n, search, card, other) in enumerate(roles, 1)
        if search - max(card, other) >= margin
    ]
    # Preserve the general page vote without independent evidence of a return.
    if treatment != "recall" and (reference["search"] <= reference["page"] or prior_rank == "page"):
        return 0
    # Coordinate roles and a sentence-wide prediction are separately
    # supervised. Only an unambiguous ordinal can be bound to the saved slot.
    if len(candidates) > 1:
        return None
    ordinal = 0
    if len(candidates) == 1:
        i, n, lead = candidates[0]
        if n > 4 or RANKS[n - 1] not in (prior_rank, elected):
            return None
        prior[RANKS[n - 1]] += lead
        if elected == RANKS[n - 1]:
            # Independent agreement on the address is also evidence that
            # this is a saved search rather than a card on the live page.
            reference["search"] += min(lead, history[elected] - history["page"])
        ordinal = i
    if ordinal or prior_rank == elected or prior_rank == "unknown":
        for name in history:
            prior[name] += history[name]
    selected = max(prior, key=prior.get)
    if ordinal and RANKS[candidates[0][1] - 1] != selected:
        return None
    # Do not infer an additional comparison or inspection for a simple return.
    # Keep compound choices available through the existing review predictions.
    if selected not in {"unknown", "page"} and max(goals, key=goals.get) != "sequence":
        for name in GOALS:
            intent["operation"][name] += goals[name]
    return ordinal


def adjust_action(intent, evidence, margin):
    """Fuse an utterance-level action with the independent-search prediction.

    The global vote applies to every noun equally. On earlier contrasts the
    source head alone also voted for recall when only a distractor referred
    to a previous search. Require agreement before reinforcing either action.
    """
    if not evidence:
        return
    source, lead = winner(evidence.sources)
    independent, gap = winner(intent["independent"])
    if (source, independent) in {("recall", "no"), ("redirect", "yes")} and min(lead, gap) >= margin:
        # The mention readout contributes at twice the scale of the
        # sentence scores. Put the two agreeing heads on that same scale.
        intent["action"][source] += 2 * (lead + gap)
    elif lead < margin and gap >= 2 * margin:
        # The full distribution also covers price transfers. When it
        # cannot separate those classes, use only the independent vote,
        # and only if the two-way ordering corroborates it. A tie,
        # disagreement or confident transfer cannot reinforce a reset.
        action, other = ("redirect", "recall") if independent == "yes" else ("recall", "redirect")
        if evidence.sources[action] > evidence.sources[other]:
            intent["action"][action] += 2 * gap


def reinforce_operation(result, intent, evidence, req, margin):
    """Use the monetary readout to corroborate the next step on a named search.

    A price can describe a filter or a request to choose by price. Preserve
    the existing operations when the general and amount-aware predictions
    disagree, or the price has no usable literal.
    """
    if evidence is None or req.invalid_budget or "budget" in req.clear:
        return
    if req.changes.min_price is None and req.changes.max_price is None:
        return
    source, lead = winner(evidence.sources)
    goal, gap = winner(evidence.goals)
    if source != "literal" or lead < margin or gap < margin or goal not in GOALS:
        return
    if goal != max(result["goal"], key=result["goal"].get):
        return
    for name in GOALS:
        intent["operation"][name] += evidence.goals[name]


def uncertain_reset(intent, evidence, local, margin):
    """Abstain if neither sentence head nor the named spans support dropping filters."""
    if not evidence or local is None:
        return False
    source, _ = winner(evidence.sources)
    _, gap = winner(intent["independent"])
    if source not in {"recall", "redirect"} or gap >= margin:
        return False
    if abs(evidence.sources["recall"] - evidence.sources["redirect"]) >= margin:
        return False
    return max(row[1] for row in local) - max(row[0] for row in local) < margin


def refine_transfer(result, treatment, evidence, req, margin):
    """Separate an explicit request from borrowing a price or making a choice."""
    if not evidence:
        return treatment
    source, lead = winner(evidence.sources)
    if lead < margin:
        return treatment
    if (
        source == "literal"
        and treatment in {"carry_budget", "carry_budget_stock"}
        and not req.carry
        and not req.invalid_budget
        and (req.changes.max_price is not None or req.changes.min_price is not None)
        and (treatment == "carry_budget" or req.changes.in_stock)
    ):
        result["treatment"]["literal"] = result["treatment"].pop(treatment)
        result.pop("source", None)
        return "literal"
    if treatment == "carry_budget" and source in ("current", "saved") and "source" in result:
        # A tie still goes through the normal abstention check. Execution
        # verifies that the winning donor exists and owns the requested field.
        for key in ("current", "saved"):
            result["source"][key] = (result["source"][key] + 2 * evidence.sources[key]) / 3
    if treatment != "carry_budget" or source not in ("current", "saved"):
        return treatment
    goal, gap = winner(evidence.goals)
    # Keep deliberate multi-step programs. Absolute choices and optional
    # actions already have separate scores in the general policy.
    if goal in GOALS and gap >= margin and max(result["goal"], key=result["goal"].get) in GOALS:
        result["goal"][goal] += gap
        if goal in ("rating", "price"):
            for key in ("comparison", "description"):
                result[key]["no"] += 0.5 * gap
    return treatment


def refine_literal(result, evidence, req, margin):
    """Vote on a price instruction only if it can be grounded in the request."""
    if not evidence or req.invalid_budget or "budget" in req.clear:
        return
    source, lead = winner(evidence.sources)
    goal, gap = winner(evidence.goals)
    amount = req.changes.max_price is not None or req.changes.min_price is not None
    scores = result["goal"]
    if (
        amount
        and not req.refs
        and goal == "list"
        and source == "literal"
        and max(scores, key=scores.get) == "details"
    ):
        # A leading ordinal can number an errand instead of an item.
        scores[goal] += min(gap, lead)
    if amount or source not in ("current", "saved") or lead < 2 * margin:
        return
    if (req.carry - {"budget"}) or not (PRICE_REFERENCE.search(req.raw) or "budget" in req.carry):
        return
    # Keep the literal alternative for all routes. The model cannot
    # supply the value or substitute a different page if this one expired.
    result["treatment"]["carry_budget"] = result["treatment"]["literal"] + lead
    result["source"] = evidence.sources.copy()
