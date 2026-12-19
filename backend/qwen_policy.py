"""One frozen Qwen3 pass with session-conditioned and catalog-specific prediction heads."""

from __future__ import annotations

import hashlib
import threading
from pathlib import Path

import numpy as np

from .qwen import REVISION, Qwen

# Stored separately from the base language model. Nothing loads on the core-only path.
WEIGHTS = Path(__file__).with_name("data") / "policy.npz"
FEATURE_VERSION = "qwen3-plan-v1"
HEADS = ("route", "goal", "scope", "article", "bound", "treatment", "recovery")


def prompt(state: str, text: str) -> str:
    return f"Shopping [{state}]\n{text.strip()}\nTask:"


TOKEN_VERSION = "layer14-rms-int8-v1"


def encode(qwen: Qwen, texts: list[str], *, with_tokens: bool = False, with_offsets: bool = False):
    """Pool contextual states, masking right padding in both the attention and the readout."""
    import torch

    batch = qwen.tokenizer(
        texts,
        padding=True,
        return_tensors="pt",
        add_special_tokens=False,
        return_offsets_mapping=with_offsets,
    )
    mask = batch.attention_mask
    if mask.shape[1] > 1024:
        raise ValueError("Request exceeds the policy context")
    last = mask.sum(dim=1) - 1
    with torch.inference_mode():
        states = qwen.model.model(
            input_ids=batch.input_ids, attention_mask=mask, output_hidden_states=True, use_cache=False
        ).hidden_states
        pooled = []
        for index in (14, 21, 27):
            hidden = states[index].float()
            pooled.append(hidden[torch.arange(len(texts)), last])
            pooled.append((hidden * mask.unsqueeze(-1)).sum(dim=1) / mask.sum(dim=1, keepdim=True))
        sentence = torch.stack(pooled, dim=1).cpu().numpy()
        if not with_tokens:
            return sentence
        # Keep local evidence for secondary actions. One byte per activation lets
        # offline training cache unpadded tokens from the same forward pass.
        local = torch.nn.functional.layer_norm(states[14].float(), (states[14].shape[-1],))
        local = (local * 24).round().clamp(-127, 127).to(torch.int8)
        encoded = sentence, local.cpu().numpy(), mask.sum(dim=1).cpu().numpy()
        return (*encoded, batch.offset_mapping.tolist()) if with_offsets else encoded


def features(hidden: np.ndarray, center: np.ndarray, scale: np.ndarray):
    standardized = (hidden - center) / scale
    blocks = standardized / np.maximum(np.linalg.norm(standardized, axis=2, keepdims=True), 1e-6)
    return blocks.reshape(len(blocks), -1) / np.float32(np.sqrt(blocks.shape[1]))


class Readout:
    """Independent scores share one contextual representation. Labels are learned offline."""

    def __init__(self, path=WEIGHTS):
        with np.load(path, allow_pickle=False) as data:
            if data["revision"].item() != REVISION or data["version"].item() != FEATURE_VERSION:
                raise ValueError("Wrong policy checkpoint version")
            self.center, self.scale = data["center"], data["scale"]
            self.heads = {
                name: (data[name + "_labels"].tolist(), data[name + "_weight"].astype("float32"))
                for name in HEADS
            }

    def scores(self, hidden):
        vectors = features(hidden, self.center, self.scale)
        x = np.pad(vectors, ((0, 0), (0, 1)), constant_values=1.0)
        return {key: (labels, x @ weight) for key, (labels, weight) in self.heads.items()}

    def decode(self, hidden):
        return {
            key: dict(zip(labels, pred[0].tolist(), strict=True))
            for key, (labels, pred) in self.scores(hidden).items()
        }


def transfer_source(scores, treatment, target):
    """Abstain when the learned scores cannot clearly separate two filter sources."""
    from .context_policy import REFERENCE_MARGIN

    if target and treatment in {"carry_budget", "carry_budget_stock"}:
        # The one-name model cannot choose between addresses in a pair.
        return scores.get("named_owner", {}).get(target, "")
    if target or not treatment.startswith("carry_") or "source" not in scores:
        return ""
    logits = scores["source"]
    # A small margin can turn an unclear reference into a higher price limit.
    # This is a logit gap selected on development data, not a probability.
    if abs(logits["current"] - logits["saved"]) < REFERENCE_MARGIN:
        return "unknown"
    return "saved" if logits["saved"] > logits["current"] else ""


def decode(scores, state, text):
    """Decode only shapes that can be executed. Every score comes from this Qwen pass."""
    from . import grounding
    from .dialogue import merge_filters
    from .plan_execution import bind_positions
    from .policy import (
        CURRENT_ONLY,
        GROUP_SCOPES,
        LITERAL_LISTS,
        NO_SCOPE,
        PRIOR_SCOPES,
        SINGLE,
        SINGLE_SCOPES,
        TOPIC_OPERATIONS,
        Plan,
    )
    from .retrieval import get_lexical_index
    from .shopping_language import Request, positions

    def best(head, allowed=None):
        logits = scores[head]
        return max((label for label in logits if allowed is None or label in allowed), key=logits.get)

    # A page inspection cannot persist a change to the search constraints. An
    # explicit position may still be inspected on the displayed page, subject
    # to the product-level constraint check in the executor.
    req = Request.parse(
        text,
        get_lexical_index().vocabulary,
        len(state.visible),
        state.pending,
        state.compared,
        interpret=False,
    )
    editing = (
        state.search
        and not req.refs
        and merge_filters(state.filters, req.on_page(state.filters).changes, req.clear) != state.filters
    )
    routes = {"current", "new"}
    if state.search:
        routes.add("edit")
        routes.add("next")
    valid = []
    for route in scores["route"]:
        if route not in routes:
            continue
        treatments = {
            name
            for name in scores["treatment"]
            if (name == "literal" or route in {"new", "edit"})
            and (name not in TOPIC_OPERATIONS or route == "new")
            and (name != "add_color" or route == "edit")
            and (name not in LITERAL_LISTS or route == "new")
        }
        strategy = best("treatment", treatments)
        for goal in scores["goal"]:
            if goal == "bundle" and route != "new":
                continue
            if (goal in CURRENT_ONLY and route != "current") or (goal == "list" and route == "current"):
                continue
            if (
                editing
                and route in {"current", "next"}
                and goal in {"price", "rating", "unsure", "compare"}
            ):
                continue
            if goal == "resume" and (not state.continuation or route != "edit"):
                continue
            if goal == "repeat" and not state.pending_choice:
                continue
            if goal in {"decline", "confirm"} and not (state.pending or "").startswith("relax_"):
                continue
            if strategy in LITERAL_LISTS and goal != "list":
                continue
            treatment = "literal" if goal == "bundle" else strategy
            score = scores["route"][route] + scores["goal"][goal] + scores["treatment"][treatment]
            valid.append((score, route, goal, treatment))
    _, route, goal, treatment = max(valid)
    # The category logits are conditioned on there being a product at all.
    # A separate prediction must also favour a new description over a continuation.
    described = grounding.described_product(scores, req, state, goal)
    if described:
        route, goal = "new", "list"
        treatment = "switch_by_use" if state.search else "description"
    # Missing priorities cannot be inherited. Ask if both goal readouts
    # support uncertainty and the grounded choice does not corroborate a criterion.
    if (
        route == "current"
        and goal in {"price", "rating"}
        and scores.get("uncertain_priority")
        and scores.get("stated_preference") != goal
    ):
        goal = "unsure"
    saved_rank = ""
    ordinal = 0
    if treatment == "recall" and "history" in scores:
        from .ordinal import bind_ordinal

        saved_rank = best("history")
        ordinal = scores.get("history_ordinal", 0)
        if ordinal:
            req = bind_ordinal(req, saved_rank, ordinal, get_lexical_index().vocabulary)
    scope = "none"
    anchors = ()
    if goal not in NO_SCOPE:
        available = set(SINGLE_SCOPES if goal in SINGLE else GROUP_SCOPES)
        if route != "current":
            available.difference_update(PRIOR_SCOPES)
        if route != "current" or state.visible:
            # Mask contradictions with explicit ordinals. Leave invalid or absent references
            # intact for the execution layer to ask about, without clamping or guessing.
            page = state if route == "current" else None
            literal = req.refs if page else positions(req.text, 3)
            proposed = scores.get("anchors", ())
            count = len(state.visible) if page else 3
            # Older comparisons and ranked searches have their own coordinate
            # systems. Complete only a missing page-local card reference.
            if (
                not saved_rank
                and goal in grounding.INSPECTIONS
                and len(proposed) == (1 if goal == "details" else 2)
                and len(literal) < len(proposed)
                and grounding.accept(proposed, req.raw, literal, count, focus=page.focus if page else None)
            ):
                anchors = proposed
                available = {"mentioned"}
            elif literal:
                legal = {s for s in available if bind_positions(s, text, page, literal, [])}
                available = legal or available
            else:
                available.difference_update({"mentioned", "except", "with_focus", "before_focus"})
        scope = best("scope", available)
    articles = scores["article"]
    # Only blend the two catalog predictions for a fresh, unlabelled
    # search. A saved topic, transfer or explicit type has its own binding.
    if (
        "purpose" in scores
        and route == "new"
        and goal == "list"
        and treatment in {"literal", "description"}
        and not (req.changes.subcategories or req.carry or req.clear or req.refs)
    ):
        articles = {key: (value + scores["purpose"][key]) / 2 for key, value in articles.items()}
    article = max(articles, key=articles.get)
    if (
        route in {"current", "next"}
        or goal == "bundle"
        or treatment in LITERAL_LISTS
        or articles[article] < 0.16
    ):
        article = ""
    bound = best("bound")
    target = ""
    if treatment in TOPIC_OPERATIONS:
        target = req.target_role(get_lexical_index().vocabulary, treatment, scores["target"])
    if saved_rank:
        article = ""
    elif described:
        article = described
    order = sorted(scores["recovery"], key=scores["recovery"].get, reverse=True)
    review = "none"
    if goal in {"price", "rating"}:
        # The two optional steps can occur independently on either side of a choice.
        review = ("none", "compare", "details", "both")[
            (best("comparison") == "yes") + 2 * (best("description") == "yes")
        ]
    return Plan(
        route=route,
        goal=goal,
        scope=scope,
        positions=[],
        anchors=anchors,
        availability=scores.get("availability", "")
        if route in {"new", "edit"} and goal != "bundle"
        else "",
        article=article,
        bound=bound if scores["bound"][bound] >= 0.48 else "none",
        treatment=treatment,
        target=target,
        saved_rank=saved_rank,
        history_ordinal=ordinal,
        source=transfer_source(scores, treatment, target),
        review=review,
        ask_if_empty=[]
        if order[0] == "none" and scores["recovery"]["none"] > 0.7
        else [slot for slot in order if slot != "none"],
    )


class QwenPolicy:
    def __init__(self, path=WEIGHTS):
        from .context_policy import ContextReadout

        self.readout = Readout(path)
        self.context = ContextReadout(hashlib.sha256(path.read_bytes()).hexdigest())
        if self.context.purpose is not None:
            names, weights = self.context.purpose
            if (
                names != self.readout.heads["article"][0]
                or weights.shape[0] != self.readout.center.size // 2 + 1
            ):
                raise ValueError("Description classifier and catalog labels do not match")
        self.qwen = Qwen()

    def predict(self, context, text):
        """All learned inputs pass this boundary. Keep physical state for validation separate."""
        from .retrieval import get_lexical_index

        message = prompt(context.mode, text)
        hidden, tokens, lengths, offsets = encode(self.qwen, [message], with_tokens=True, with_offsets=True)
        vectors = features(hidden, self.readout.center, self.readout.scale)
        scores = self.readout.decode(hidden)
        independent = scores["goal"]
        scores.update(
            self.context.decode(
                vectors,
                context,
                text,
                get_lexical_index().vocabulary,
                tokens,
                lengths,
                offsets=offsets[0],
                prefix=message.index("\n") + 1,
            )
        )
        if context.size and not context.criterion and not context.waiting:
            from .grounding import uncertain_priority

            scores["uncertain_priority"] = uncertain_priority(independent, scores["goal"])
        return scores

    def decide(self, state, text):
        from .context_policy import Context

        return decode(self.predict(Context.observe(state), text), state, text)


_lock = threading.Lock()
_policy = None


def decide_local(state, text):
    global _policy
    with _lock:
        if _policy is None:
            _policy = QwenPolicy()
        return _policy.decide(state, text)
