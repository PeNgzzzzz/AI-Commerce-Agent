"""Resolve when to act and which recorded choice the shopper refers to.

Both predictions reuse the same Qwen token states as product and price
binding. A scope prediction cannot invent a saved search, product or filter.
"""

from .constraints import Constraints
from .grounding import INSPECTIONS, Vote, field_scores, promote
from .ordinal import winner
from .policy import saved_index

PAGES = ("visible", "advance", "saved", "other")
CRITERIA = ("first", "latest", "price", "rating", "unsure", "other")
FIELDS = (PAGES, CRITERIA)
SIZES = tuple(map(len, FIELDS))
TAGS = tuple(
    f"{name}_{label}" for name, values in zip(("page", "choice"), FIELDS, strict=True) for label in values
)


# The second reading distinguishes a price change on a saved list from
# a deliberately fresh search. Only relative addresses are predicted.
OPERATIONS = (
    "visible",
    "advance",
    "resume",
    "revise",
    "saved",
    "active",
    "fresh",
    "transfer",
    "edit",
    "other",
)
ORDER_FIELDS = (OPERATIONS, CRITERIA)
ORDER_SIZES = tuple(map(len, ORDER_FIELDS))
ORDER_TAGS = tuple(
    f"{name}_{label}"
    for name, values in zip(("operation", "choice"), ORDER_FIELDS, strict=True)
    for label in values
)


def read_order(models, message, offsets, prefix, tokens, lengths):
    scores = field_scores(models, message, offsets, prefix, tokens, lengths, ORDER_FIELDS, ORDER_SIZES)
    return tuple(Vote(*winner(logits)) for logits in scores) if scores else None


def predict(models, message, offsets, prefix, tokens, lengths):
    scores = field_scores(models, message, offsets, prefix, tokens, lengths, FIELDS, SIZES)
    return tuple(Vote(*winner(logits)) for logits in scores) if scores else None


def choice_history(scores, context, req, vocabulary):
    """Resolve the address after the category predictions have been combined."""
    route = max(scores["route"], key=scores["route"].get)
    if route in {"current", "next"}:
        types = req.on_page(context.filters).changes.subcategories
        if types and types != context.filters.subcategories:
            return None
        return context.original, context.criterion
    treatment = max(scores["treatment"], key=scores["treatment"].get)
    if route != "new" or treatment != "recall":
        return None
    role = req.target_role(vocabulary, treatment, scores["target"])
    name, _ = req.topic_roles(vocabulary, role, treatment)
    if name:
        return next(((first, last) for key, first, last in context.topics if key == name), None)
    if "history" in scores and not req.changes.subcategories:
        rank = max(scores["history"], key=scores["history"].get)
        index = saved_index(rank, len(context.topics))
        if index is not None:
            return context.topics[index][1:]
    return None


def resolve_return(scores, operation, context, req, vocabulary, margin, prior_action):
    """A revision retains the decision history of the named saved search.

    A whole-list return may include a fresh stock instruction. In
    particular the earlier search may have *no* stock restriction.
    Asking for a missing stock field would change the meaning.
    """
    role, lead = operation
    if (
        role not in {"resume", "revise"}
        or lead < margin / 2
        or req.refs
        or req.carry - {"stock", "budget"}
        or req.clear - {"stock"}
        or req.changes.excluded_subcategories
        or scores.get("history_ordinal")
        or max(scores["route"], key=scores["route"].get) not in {"new", "edit"}
    ):
        return
    name, _ = req.topic_roles(vocabulary, "")
    if (
        not name
        or req.names_active_topic(name, context.filters.subcategories)
        or not any(key == name for key, _, _ in context.topics)
    ):
        return
    priced = req.changes.max_price is not None or req.changes.min_price is not None
    current = max(scores["treatment"], key=scores["treatment"].get)
    if role == "revise" and not priced:
        return
    if lead < 2 * margin:
        # An existing choice history and a revision score can support
        # keeping the criteria alone. The requested replacement filters
        # remain entirely literal. A weak vote cannot import older bounds.
        if (
            role == "revise"
            and current == "literal"
            and not req.carry
            and any(key == name and last for key, _, last in context.topics)
        ):
            promote(scores["route"], "new", lead)
            promote(scores["treatment"], "criteria_only", lead)
            scores.pop("source", None)
            return
        if not (prior_action and prior_action[0] == "recall" and prior_action[1] >= 2 * margin):
            return
        lead += prior_action[1]
    if current == "literal":
        # A fresh amount can belong to a separate search. Preserve a
        # stronger contextual vote for starting that list from scratch.
        choices = scores["treatment"]
        if "recall" not in choices or choices[current] - choices["recall"] >= lead:
            return
    elif current not in {"carry_budget", "carry_budget_stock", "carry_stock"}:
        return
    promote(scores["route"], "new", lead)
    promote(scores["treatment"], "recall", lead)
    scores.pop("source", None)


def combine_votes(votes, order, margin):
    """Reconcile page and preference separately, retaining weak disagreements."""
    if not order:
        return votes
    page, choice = votes
    operation, priority = order
    if operation.label in {"visible", "advance"} and operation.margin >= margin:
        if operation.label == page.label:
            page = Vote(page.label, page.margin + operation.margin)
        elif operation.margin > page.margin + margin:
            page = operation
    if priority.label != "other" and priority.margin >= margin:
        if priority.label == choice.label:
            choice = Vote(choice.label, choice.margin + priority.margin)
        elif priority.margin > choice.margin + margin or (
            priority.label in {"first", "latest"}
            and priority.margin >= 2 * margin
            and priority.margin > choice.margin
        ):
            choice = priority
    return page, choice


def apply(
    scores, votes, context, req, vocabulary, reading, margin, prior_page=None, order=None, prior_action=None
):
    if not votes or context.waiting or req.invalid_budget or req.missing_topic or req.resets_session:
        return
    page, choice = combine_votes(votes, order, margin)
    goal = max(scores["goal"], key=scores["goal"].get)
    if order and goal == "list":
        resolve_return(scores, order[0], context, req, vocabulary, margin, prior_action)
    if goal not in INSPECTIONS | {"list", "more"}:
        return
    routes = scores["route"]
    route = max(routes, key=routes.get)
    # The requested action can happen after a page advance or on the
    # page just delivered. Only unchanged filters allow these two paths.
    if (
        page.label in {"visible", "advance"}
        and context.size
        and not req.clear
        and req.carry <= {"budget", "stock"}
        and ("stock" not in req.carry or context.filters.in_stock)
        and (
            "budget" not in req.carry
            or context.filters.min_price is not None
            or context.filters.max_price is not None
        )
        and not scores.get("history_ordinal")
        and req.on_page(context.filters).changes
        in (Constraints(), Constraints(subcategories=context.filters.subcategories))
    ):
        target = "next" if page.label == "advance" else "current"
        linked = goal in INSPECTIONS and bool(req.refs or scores.get("anchors"))
        browsing = goal in {"list", "more"} and target == "next" and not req.refs
        # Compare the proposed page with its specific competitor. A
        # near tie with an unrelated route says nothing about this choice.
        # The grounding vote has already had a chance to change the
        # route. When it agrees with the new prediction, do not add it
        # a second time to override a confident contextual decision.
        strength = routes[route] - routes[target]
        if reading and reading.location.label in {"visible", "next"}:
            aligned = (target == "next") == (reading.location.label == "next")
            if not aligned:
                strength += reading.location.margin
        # A grounding update can replace a confident page prediction.
        # Compare the two original votes before treating the resulting
        # margin as independent evidence for the opposite page.
        backed = False
        if linked and route in {"current", "next"} and reading and prior_page:
            original, lead = prior_page
            opposite = reading.location.margin
            if original == target:
                backed = min(lead, page.margin) >= margin and lead + page.margin > opposite
            elif target == "next" and reading.location.label == "visible":
                # A specific advance can beat an uncertain reading of
                # the current page. Preserve strong visible-card evidence.
                supported = (
                    order
                    and votes[0].label == order[0].label == "advance"
                    and order[0].margin >= 2 * margin
                )
                backed = (
                    (supported and lead < margin)
                    or (
                        goal == "details"
                        and not context.paged
                        and page.margin >= 3 * margin
                        and page.margin > opposite
                        and lead < 2 * page.margin
                    )
                    or (
                        page.margin >= 2 * margin
                        and page.margin > 1.5 * opposite
                        and opposite < 3 * margin
                        and lead < 3 * page.margin
                    )
                )
        if (
            route != target
            and (linked or browsing)
            and (backed or (page.margin >= 2 * margin and page.margin > strength))
        ):
            promote(routes, target, page.margin)
            promote(scores["treatment"], "literal", page.margin)
            if browsing:
                promote(scores["goal"], "list", page.margin)
            route = target
    if goal not in {"price", "rating", "unsure"} or choice.margin < 2 * margin:
        return
    history = choice_history(scores, context, req, vocabulary)
    if history is None:
        return
    if choice.label in {"first", "latest"}:
        first, last = history
        criterion = (first or last) if choice.label == "first" else last
        # A criterion can itself be the change point in a time
        # reference. A direct reading wins unless a stronger model
        # vote identifies which of two different decisions was meant.
        if (
            reading
            and reading.goal.label in {"price", "rating"}
            and reading.goal.margin >= margin
            and not (
                order
                and order[1].label == choice.label
                and first
                and first != last
                and order[1].margin >= 2 * margin
                and order[1].margin + margin > reading.goal.margin
            )
        ):
            return
        corroborated = (
            reading and reading.goal.label in {"initial", "prior"} and reading.goal.margin >= margin
        )
        if not criterion:
            if corroborated:
                promote(scores["goal"], "unsure", choice.margin)
            return
        if corroborated or (first and first != last) or goal == "unsure":
            promote(scores["goal"], criterion, choice.margin)
    elif (
        goal == "unsure"
        and order
        and choice.label in {"price", "rating"}
        and order[1].label == choice.label
        and order[1].margin >= 2 * margin
        and route == "current"
        and (
            req.refs
            or scores.get("anchors")
            or max(scores.get("scope", {}), key=scores.get("scope", {}).get, default=None)
            in {"first_two", "last_two", "outer", "pair"}
        )
        and reading
        and reading.goal.label in {"other", "unsure", choice.label}
        and reading.goal.margin < choice.margin
    ):
        promote(scores["goal"], choice.label, choice.margin)
        scores["stated_preference"] = choice.label
    elif (
        choice.label == goal
        and route == "current"
        and req.refs
        and reading
        and reading.goal.label == goal
        and reading.location.label == "visible"
        and reading.location.margin >= margin
    ):
        # The requested criterion has three independent supporting
        # predictions, even if there is no stored choice on this list.
        scores["stated_preference"] = goal
