"""Predict the page, action, reference order and optional steps from one Qwen pass."""

from dataclasses import replace
from pathlib import Path
from typing import NamedTuple

from .ordinal import winner
from .prices import per_item_limit

CHECKPOINT = Path(__file__).with_name("data") / "review_policy.npz"
GOALS = ("list", "compare", "details", "price", "rating", "unsure")
STEPS = ("none", "compare", "details", "both")
LOCATIONS = ("current", "next", "pair", "history", "recall", "redirect", "other")
ADDRESSES = ("first", "last", "absent")
TARGETS = ("first", "middle", "last")
DIRECTIONS = ("first_budget", "last_budget", "first_recall", "last_recall", "other")
# Match the units of the two classifiers when they agree on the operation.
# Across 23 earlier requests the mean absolute margins were 14.2 for
# first vs last and 9.3 for the two-name readout. No test messages used.
DIRECTION_SCALE = 1.5
ORIGINS = ("current", "saved", "other")
PLACES = ("visible", "advance", "restore", "revise", "saved_price", "active_price", "fresh", "other")
OPERATIONS = ("list", "details", "compare", "price", "rating", "compare_price", "compare_rating", "other")
PROGRAM_TASKS = {"place": PLACES, "operation": OPERATIONS}
PROGRAM_LABELS = tuple(name + "_" + label for name, values in PROGRAM_TASKS.items() for label in values)
PROGRAM_SIZES = tuple(map(len, PROGRAM_TASKS.values()))
SWITCHES = (
    "fresh",
    "restore",
    "other",
    "current",
    "next",
    "displayed",
    "revision",
    "saved_price",
    "current_price",
)
TASKS = {"goal": GOALS, "review": STEPS, "location": LOCATIONS, "address": ADDRESSES}
TAGS = tuple(name + "_" + k for name, choices in TASKS.items() for k in choices)
SIZES = tuple(map(len, TASKS.values()))
WEIGHT = 1.5
ORIGIN_WEIGHT = 2.0


class Evidence(NamedTuple):
    goals: dict[str, float]
    steps: dict[str, float]
    location: dict[str, float]
    address: dict[str, float]


def request_scores(models, text, offsets, prefix, tokens, lengths):
    """One utterance span on the same token states as the search and position models."""
    if not models or offsets is None:
        return None
    import torch

    from .context_policy import token_spans

    spans = token_spans([(0, len(text.strip()), 0)], offsets, prefix)
    if not spans:
        return None
    with torch.inference_mode():
        locations = torch.tensor([spans])
        return torch.stack([model(tokens, lengths, locations)[0, 0] for model in models]).mean(0)


def predict(models, text, offsets, prefix, tokens, lengths):
    votes = request_scores(models, text, offsets, prefix, tokens, lengths)
    if votes is None:
        return None
    return Evidence(
        *(
            dict(zip(choices, scores.tolist(), strict=True))
            for choices, scores in zip(TASKS.values(), votes.split(SIZES), strict=True)
        )
    )


class Program(NamedTuple):
    places: dict[str, float]
    operations: dict[str, float]


def predict_program(models, text, offsets, prefix, tokens, lengths):
    """Joint training separates *where* an instruction applies from *what* to do."""
    if not models:
        return None
    raw = request_scores(models, text, offsets, prefix, tokens, lengths)
    if raw is None:
        return None
    return Program(
        *(
            dict(zip(labels, part.tolist(), strict=True))
            for labels, part in zip(PROGRAM_TASKS.values(), raw.split(PROGRAM_SIZES), strict=True)
        )
    )


def opening(scores, program, req, margin):
    """Separate weak bundle proposals from a list with its own per-item budget."""
    if (
        not program
        or req.invalid_budget
        or req.changes.max_price is None
        or not per_item_limit(req.raw)
        or len(req.changes.subcategories) != 1
        or req.changes.excluded_subcategories
        or winner(scores["route"])[0] != "new"
    ):
        return
    goals = scores["goal"]
    top, _ = winner(goals)
    # A single item name may also appear in a real bundle. Preserve
    # confident plans and ask the model for both parts of a list vote.
    if top != "bundle" or goals["bundle"] - goals["list"] >= margin:
        return
    place, lead = winner(program.places)
    action, strength = winner(program.operations)
    if place == "fresh" and action == "list" and min(lead, strength) >= 2 * margin:
        goals["list"] += min(lead, strength)


def revisit(scores, program, req, treatment, *, saved, margin):
    """Score the requested fields and owner only for one named, inactive topic."""
    if (
        not program
        or not saved
        or len(req.changes.subcategories) != 1
        or req.invalid_budget
        or "budget" in req.clear
        or "history" in scores
        or winner(scores["route"])[0] != "new"
        or treatment
        not in {"literal", "carry_stock", "carry_budget", "carry_budget_stock", "carry_filters", "redirect"}
    ):
        return treatment
    place, lead = winner(program.places)
    has_amount = req.changes.max_price is not None or req.changes.min_price is not None
    choices = scores["treatment"]
    if lead >= margin and ((place == "revise" and has_amount) or (place == "restore" and not has_amount)):
        # A revision copies the saved fields before the executor applies
        # the new amount. Never reinterpret a reset with a replacement
        # price. If one named category is rejected, the other may still
        # refer to a saved search.
        single_slot = bool(req.carry - {"stock"}) and not req.keeps_all_filters
        explicit_reset = treatment == "redirect" and (
            has_amount
            or not req.changes.excluded_subcategories
            or choices.get("recall", float("-inf")) + lead <= choices[treatment]
        )
        if (
            not single_slot
            and not explicit_reset
            and (has_amount or not req.clear)
            and (lead >= 2 * margin or treatment in {"carry_stock", "literal"})
        ):
            choices["recall"] = choices[treatment] + lead
            scores.pop("source", None)
            return "recall"
    # Both restore and saved_price put the price on the same record.
    # Even if they tie, their margin over the current price can resolve
    # the source of a field transfer. Leave its slot mask unchanged.
    if (
        treatment in {"carry_budget", "carry_budget_stock"}
        and "source" in scores
        and not has_amount
        and not req.carry - {"budget", "stock"}
        and not req.changes.excluded_subcategories
    ):
        prices = {
            "saved": max(program.places["restore"], program.places["saved_price"]),
            "current": program.places["active_price"],
            "other": max(
                value
                for name, value in program.places.items()
                if name not in {"restore", "saved_price", "active_price"}
            ),
        }
        owner, confidence = winner(prices)
        if owner != "other" and confidence >= 2 * margin:
            for name in ("current", "saved"):
                prior = scores["source"][name]
                scores["source"][name] = (prior + ORIGIN_WEIGHT * prices[name]) / (1 + ORIGIN_WEIGHT)
    return treatment


def apply_program(scores, program, req, *, same_page, margin, paged=False, unnamed_history=False):
    """Combine action scores with grounded page or search locations."""
    # An unresolved saved rank can leave only a clarification list.
    # There is no competing goal to refine in that case.
    if not program or req.invalid_budget or len(scores["goal"]) < 2:
        return
    place, location_gap = winner(program.places)
    operation, action_gap = winner(program.operations)
    if place == "other" or operation == "other" or action_gap < margin:
        return
    route, route_gap = winner(scores["route"])
    main, _ = winner(scores["goal"])
    if main not in GOALS:
        return
    compare = operation.startswith("compare_")
    action = operation.removeprefix("compare_")
    if place in {"visible", "advance"}:
        # A follow-up on a restored list may look like another return.
        # Compete only with an implicit address. Explicit names, search
        # positions, edits and unconfirmed prices stay in the binder.
        if (
            unnamed_history
            and route == "new"
            and main == action == "list"
            and place == "advance"
            and min(location_gap, action_gap) >= 2 * margin
            and not req.refs
            and not scores.get("history_ordinal")
        ):
            scores["route"]["next"] += location_gap + action_gap
            return
        if not same_page or route not in {"current", "next", "edit"}:
            return
        if action == "list":
            # There is no follow-up action on this page. A reference to
            # a rejected card can accompany an independently predicted
            # advance, but must not initiate one by itself.
            if place != "advance" or location_gap < margin or req.refs and route != "next":
                return
            # Evidence for paging also applies to a page followed by
            # inspection. It cannot by itself remove a grounded action.
            if main in {"details", "compare"}:
                scope, confidence = winner(scores["scope"])
                specific = scope in {"first", "middle", "last", "first_two", "last_two", "outer"}
                if req.refs or (specific and confidence >= 2 * margin):
                    return
            if main in {"list", "unsure", "details", "compare"}:
                scores["route"]["next"] += location_gap
                scores["goal"]["list"] += location_gap + action_gap
            return

        # Once a page has loaded, "new" and "next" may describe that
        # very page. The state-aware route decides between current and
        # next. The operation is meaningful on either, even for a tie
        # between the two locations.
        explicit = len(req.refs) == (1 if action == "details" else 2)
        scope = winner(scores["scope"])[0]
        if req.refs:
            if not explicit or any(index <= 0 for index in req.refs):
                return
        elif scope not in {"first_two", "last_two", "outer", "first", "last", "middle"}:
            return
        if location_gap >= margin:
            target = "current" if place == "visible" else "next"
            if route == "edit" or target == route:
                scores["route"][target] += location_gap
            elif paged and target == "current" and route_gap < location_gap * 2:
                # Disagreement with a strong prediction of an already
                # visible result matters only after an actual page turn.
                scores["route"][target] += 2 * location_gap
        if explicit and action == "details":
            scores["scope"]["mentioned"] += action_gap
    elif route != "new" or not req.changes.subcategories or location_gap < margin:
        return
    elif action == "list":
        if not req.refs and main in {"list", "details", "compare", "unsure"}:
            scores["goal"]["list"] += 2 * min(location_gap, action_gap)
        return

    if main in {"price", "rating"} and action in {"price", "rating"} and main != action:
        # Resolve original and switched criteria using the topic history.
        return
    if req.refs and len(req.refs) == (1 if action == "details" else 2):
        scores["goal"][action] += action_gap
    if (
        action in {"price", "rating"}
        and main == action
        # A shopper can mention a comparison just to define the pair.
        # Require a stronger vote to change the number of tool calls.
        and action_gap >= 2 * margin
        and (len(req.refs) == 2 or not req.refs and same_page)
    ):
        scores["comparison"]["yes" if compare else "no"] += WEIGHT * action_gap


def switch_vote(models, message, offsets, prefix, tokens, lengths, *, paged=False):
    votes = request_scores(models, message, offsets, prefix, tokens, lengths)
    if votes is None:
        return None
    return switch_intent(dict(zip(SWITCHES, votes.tolist(), strict=True)), paged=paged)


def switch_intent(scores, *, paged=False):
    """Measure confidence against a different action, preserving the predicted subtype."""
    label, gap = winner(scores)
    # A past edit can identify which version of a search to reopen.
    # Both readings keep all its filters. A price-only request competes
    # with both, even when it also names the revision.
    recover = {"revision", "restore"}
    if label in recover:
        gap = scores[label] - max(value for key, value in scores.items() if key not in recover)
    # A page that has already been delivered is also the current page.
    # Those labels agree only when this search actually advanced.
    stay = {"displayed", "current"}
    if paged and label in stay:
        gap = scores[label] - max(value for key, value in scores.items() if key not in stay)
    return label, gap


def shared_source(roles, intent, margin):
    """Both sentence classifiers must independently identify the same filter owner."""
    first, a = winner(roles)
    second, b = winner(intent)
    return first if first == second and min(a, b) >= margin else None


def switch_search(
    scores, treatment, change, prices, action, req, margin, *, owner=None, saved=False, agreed_source=None
):
    """Score a single named search. A literal price need not reset its other filters."""
    if (
        not change
        or prices is None
        or action is None
        or max(scores["route"], key=scores["route"].get) != "new"
        or req.invalid_budget
        or req.clear
        or req.changes.excluded_subcategories
        or len(req.changes.subcategories) != 1
    ):
        return treatment
    source, lead = winner(prices.sources)
    page, gap = winner(action.location)
    # A matched saved search and a grounded replacement amount give the
    # model a concrete edit target. An unseen name gets no such support.
    matched_edit = saved and source == "literal" and lead >= margin
    # An explicit transfer of individual fields must keep its source.
    # An edit to the full search needs both a named return and a new
    # limit. If the location model abstains, require strong evidence
    # for both. A prediction of a different location is a veto.
    if req.carry and not (
        matched_edit
        and req.keeps_all_filters
        and req.changes.max_price is not None
        and change[0] == "restore"
        and (page == "recall" or (page == "other" and min(lead, change[1]) >= 2 * margin))
    ):
        return treatment
    # When two heads independently prefer a return, retaining the other
    # filters only narrows the result. Require a confirmed new amount and
    # an actual saved search. This cannot relax a filter or copy a price.
    confirmed_edit = (
        matched_edit
        and lead >= 2 * margin
        and req.changes.max_price is not None
        and change[0] == "restore"
        and page == "recall"
        and min(change[1], gap) > 0
    )
    if change[1] < margin and not confirmed_edit:
        return treatment
    if (
        treatment in {"literal", "carry_budget", "carry_filters"}
        and change[0] == "restore"
        and (matched_edit or change[1] + (gap if page == "recall" else 0) >= 2 * margin)
        and req.changes.max_price is not None
        and source in {"literal", "recall"}
        and not (page == "redirect" and gap >= margin)
    ):
        # Predict the retained filters separately from the new amount.
        # Keep the literal score available for routes that cannot recall.
        scores["treatment"]["recall"] = scores["treatment"][treatment] + change[1]
        scores.pop("source", None)
        return "recall"
    if (
        change[0] == "revision"
        # If both source predictions and the price readout already
        # identify the same stored budget, a revision can preserve its
        # other fields without selecting a different spending limit.
        and (change[1] >= 2 * margin or (agreed_source == source == "saved" and lead >= margin))
        and saved
        and treatment in {"carry_budget", "carry_filters", "literal"}
        and req.changes.max_price is None
        and req.changes.min_price is None
        and source in {"saved", "recall"}
        and owner != "current"
        and page != "redirect"
    ):
        # Here the edit identifies a past version. The model was trained
        # against transfers of just the price from that same version.
        scores["treatment"]["recall"] = scores["treatment"][treatment] + change[1]
        scores.pop("source", None)
        return "recall"
    if (
        change[0] == "restore"
        and change[1] >= 2 * margin
        and treatment == "carry_budget"
        and req.changes.max_price is None
        and req.changes.min_price is None
        and {"current", "saved"} <= scores.get("source", {}).keys()
        and scores["source"]["saved"] - scores["source"]["current"] >= margin
        and source in {"saved", "recall"}
        and page != "redirect"
        # A confident single-field transfer needs independent evidence
        # of a full return. Never substitute a different price donor.
        and (owner is None or (owner == "saved" and page == "recall" and gap >= margin))
    ):
        # A past price revision may identify the entire search. The
        # donor must already be the same named search. The executor
        # checks availability and any outstanding price question.
        replacement = "recall"
    elif change[0] == "fresh" and treatment in {
        "carry_filters",
        "carry_stock",
        "carry_budget",
        "carry_budget_stock",
        "recall",
    }:
        # A model cannot discard a budget without a grounded replacement.
        # A change of price alone does not entail a new search.
        if (
            req.changes.max_price is None
            or source != "literal"
            or lead < margin
            or (page == "recall" and gap >= margin)
        ):
            return treatment
        replacement = "literal"
    elif (
        saved
        and treatment == "literal"
        and change[0] == "restore"
        and source == page == "recall"
        and lead >= margin
        and req.refs
        and req.changes.max_price is None
        and req.changes.min_price is None
    ):
        # Inspecting named cards can be part of a return. All three
        # predictions must agree on reopening the same stored search.
        scores["treatment"]["recall"] = scores["treatment"]["literal"] + change[1]
        return "recall"
    elif (
        change[0] == "restore"
        and treatment == "carry_filters"
        and page == "recall"
        and gap >= margin
        and (
            (source == "recall" and lead >= margin)
            or (
                saved
                and change[1] >= 2 * margin
                and req.changes.min_price is None
                and req.changes.max_price is None
                and {"current", "recall"} <= scores.get("source", {}).keys()
                and abs(scores["source"]["current"] - scores["source"]["recall"]) < margin
            )
        )
    ):
        # The location and transition models agree on a return. A close
        # call between copying the page and using the named search can be
        # resolved only with an actual match and a strong transition vote.
        replacement = "recall"
    else:
        return treatment
    scores["treatment"][replacement] = scores["treatment"].pop(treatment)
    scores.pop("source", None)
    return replacement


def switch_page(evidence, change, margin, *, paged=False):
    """A page already delivered and a request to advance can mention the same cards."""
    if paged and change and change[0] == "displayed" and change[1] >= margin and evidence:
        page, _ = winner(evidence.location)
        if page in {"current", "next"} or (page == "other" and change[1] >= 2 * margin):
            # A vote for the page just delivered is grounded by the
            # continuation in this search, never by a previous category.
            scores = evidence.location.copy()
            if page == "other":
                # The location head has no page preference. Use the
                # continuation evidence without overriding a named search.
                scores["current"] = scores["other"]
            scores["current"] += 2 * change[1]
            return evidence._replace(location=scores)
    if not change or change[0] not in {"current", "next"} or change[1] < 2 * margin or evidence is None:
        return evidence
    page, gap = winner(evidence.location)
    if page not in {"current", "next"} or gap >= 2 * margin:
        return evidence
    # Advancing changes what each card number denotes. Require a second
    # independent prediction of the next page before strengthening it.
    # A confident vote to stay may still counter a weak advance.
    if change[0] == "next" and (page != "next" or gap < margin):
        return evidence
    location = dict(evidence.location)
    # On a continuation a confident vote to stay has the same meaning
    # as an explicit reference to the already displayed page.
    location[change[0]] += change[1] * (2 if paged and change[0] == "current" else 1)
    return evidence._replace(location=location)


def visible_action(scores, evidence, change, refs, margin):
    """Combine a page prediction with an operation on an unchanged list."""
    if not change or change[1] < margin:
        return
    route, _ = winner(scores["route"])
    goal, strength = winner(evidence.goals)
    location, lead = winner(evidence.location)
    if strength < margin or max(scores["goal"], key=scores["goal"].get) != goal:
        return
    if (
        not refs
        and change[0] == "next"
        and change[1] >= 2 * margin
        and goal == "list"
        and route in {"current", "next"}
        and location not in {"history", "recall", "pair"}
    ):
        # A plain request to advance has no numbered cards. Keep any
        # stronger evidence for a different route or compound action.
        scores["route"]["next"] += change[1]
        scores["goal"]["list"] += strength
    elif (
        refs
        and route == "edit"
        and location == change[0] == "current"
        and goal in {"compare", "details", "price", "rating"}
        and lead >= margin
    ):
        scores["route"]["current"] += min(change[1], lead, strength)


def two_names(scores, treatment, pair, margin, *, change=None, prices=None, donor=None):
    """Score the recipient separately from a second named category.

    Only a proposed price transfer or return is eligible. Changing a
    return to a transfer requires agreement on the operation and donor.
    The executor checks the actual budget and whether it can be reused.
    """
    if not pair or treatment not in {"carry_budget", "recall"}:
        return treatment
    label, lead = winner(pair)
    if lead < margin or label == "other":
        return treatment
    position, operation = label.split("_")
    predicted = "carry_budget" if operation == "budget" else "recall"
    if predicted == treatment:
        lead *= DIRECTION_SCALE
    else:
        choices = scores.get("treatment", {})
        if (
            predicted != "carry_budget"
            or predicted not in choices
            or lead < 2 * margin
            or not change
            or not prices
            or not donor
            or change[0] != donor + "_price"
            or change[1] < 2 * margin
        ):
            return treatment
        source, gap = winner(prices.sources)
        if source != donor or gap < margin:
            return treatment
        candidate = choices[predicted] + min(lead, change[1], gap)
        alternate = "last" if position == "first" else "first"
        if (
            candidate <= choices[treatment]
            or scores["target"][position] + lead <= scores["target"][alternate]
        ):
            return treatment
        choices[predicted] = candidate
        treatment = predicted
    scores["target"][position] += lead
    return treatment


def price_owner(votes, margin):
    """Return a price donor only when the dedicated transfer model is confident."""
    if votes is None:
        return None
    local = dict(zip(ORIGINS, votes.tolist(), strict=True))
    owner, gap = winner(local)
    # A wrong transfer can increase the spending limit. Require twice
    # the ordinary abstention margin before adding this evidence.
    return owner if owner != "other" and gap >= 2 * margin else None


def refine_origin(scores, votes, margin, *, change=None, prices=None):
    """A vote about ownership cannot create a transfer or choose its destination."""
    if "source" not in scores:
        return
    prior = scores["source"]
    owner = price_owner(votes, margin)
    if owner:
        local = dict(zip(ORIGINS, votes.tolist(), strict=True))
        for name in ("current", "saved"):
            prior[name] = (prior[name] + ORIGIN_WEIGHT * local[name]) / (1 + ORIGIN_WEIGHT)
    # Only an existing price-only plan is eligible. A second model must
    # confirm the donor and the final decoder can still abstain.
    if change and change[0] in {"current_price", "saved_price"} and change[1] >= 2 * margin:
        donor = change[0].removesuffix("_price")
        if prices is not None:
            source, lead = winner(prices.sources)
            if source == donor and lead >= margin:
                prior[donor] += change[1]


def refine(scores, evidence, *, on_pair, margin):
    """Keep routing, scope, filter ownership and the choice criterion in the general policy."""
    if evidence is None:
        return
    goals, steps = evidence[:2]
    action, strength = winner(goals)
    primary = max(scores["goal"], key=scores["goal"].get)
    if primary not in GOALS or strength < margin:
        return
    if not on_pair and primary == "price" and action in {"list", "compare", "details"}:
        # A price filter can be mistaken for an instruction to choose by price.
        # A clear vote for a non-choice must overcome the existing margin.
        scores["goal"][action] += WEIGHT * strength
        return
    if primary not in {"price", "rating"} or action != primary:
        return
    # The two steps are supervised jointly. A fresh comparison can precede
    # a choice, a description can follow it, or the shopper can want both.
    program, lead = winner(steps)
    # On an earlier pair the words for comparison are present even when
    # the shopper only names its results. Use a wider abstention band.
    # Calibrated on development contrasts, separate from the next sample.
    if lead < (2 * margin if on_pair else margin):
        return
    for field, option in (("comparison", "compare"), ("description", "details")):
        requested = program in (option, "both")
        scores[field]["yes" if requested else "no"] += WEIGHT * lead


def named(intent, evidence, nouns, margin):
    """Predict the requested operation and noun independently before joint decoding."""
    if evidence is None:
        return
    source, gap = winner(evidence.location)
    if source not in {"recall", "redirect"} or gap < margin:
        return
    # The joint decoder already sums the sentence, mention and independent
    # search evidence. Put the new vote on that combined scale. A return
    # or reset applies equally to all three candidate nouns.
    intent["action"][source] += 8 * gap
    if not nouns:
        return
    role, strength = winner(nouns)
    if strength >= margin:
        # This score supports the same noun under either operation. The
        # decoder still projects away explicitly excluded categories.
        intent["target"][role] += 4 * strength


def ranked(intent, vote, evidence, margin):
    """Combine the position of the search reference with token roles.

    A card instruction can come before the search. Require the predicted
    location to identify the same slot as at least one distance model.
    Never invent a saved slot or alter a product/price literal here.
    """
    if vote is None or evidence is None or len(vote.roles) not in (2, 3):
        return vote
    source, lead = winner(evidence.location)
    address, gap = winner(evidence.address)
    strength = min(gap, lead)
    if source != "history" or address == "absent" or strength < margin:
        return vote
    from .ordinal import RANKS

    index = 0 if address == "first" else len(vote.roles) - 1
    number, search, card, other = vote.roles[index]
    if not 1 <= number <= 4 or RANKS[number - 1] not in (
        winner(vote.history)[0],
        winner(intent["history"])[0],
    ):
        return vote
    if any(i != index and s - max(c, o) >= margin for i, (_, s, c, o) in enumerate(vote.roles)):
        return vote
    roles = vote.roles.copy()
    roles[index] = (number, search + strength, card, other)
    history = vote.history.copy()
    history[RANKS[number - 1]] += strength
    return replace(vote, roles=roles, history=history)


def page(scores, evidence, *, compared, refs, margin):
    """Resolve whether explicit card commands stay here, advance, or use the last pair."""
    if evidence is None:
        return
    location, confidence = winner(evidence.location)
    goal, gap = winner(evidence.goals)
    strength = min(confidence, gap)
    route = max(scores["route"], key=scores["route"].get)
    current = max(scores["goal"], key=scores["goal"].get)
    if route not in ("current", "next") or current not in GOALS or confidence < margin:
        return
    scope = max(scores["scope"], key=scores["scope"].get)
    if location == "pair":
        if (
            gap < margin
            or refs
            or len(compared) != 2
            or scope == "opening"
            or goal not in ("price", "rating", "compare")
        ):
            return
        scores["scope"]["pair"] += WEIGHT * strength
        location = "current"
    elif location not in ("current", "next") or not refs:
        return
    elif goal == "list" or len(refs) != (1 if goal == "details" else 2):
        # A partial reference or an instruction involving a third item
        # needs the existing scope model, including its clarification paths.
        return
    elif gap >= margin and scope not in ("except", "with_focus", "before_focus"):
        scores["scope"]["mentioned"] += strength
    # Explicit references can locate the page even when the model is
    # unsure how to choose between two products. Score those independently.
    scores["route"][location] += 2 * confidence
    if gap >= (2 * margin if goal == "unsure" else margin):
        scores["goal"][goal] += WEIGHT * gap


def after_search(scores, evidence, treatment, margin):
    """A deferred errand need not request any operation on the new list."""
    if evidence is None:
        return
    source, gap = winner(evidence.location)
    target = "history" if "history" in scores else treatment
    if source != target or source not in ("recall", "redirect", "history") or gap < margin:
        return
    goals = scores["goal"]
    primary = max(goals, key=goals.get)
    goal, strength = winner(evidence.goals)
    if primary in GOALS and goal in goals and strength >= margin:
        goals[goal] += min(strength, gap)
