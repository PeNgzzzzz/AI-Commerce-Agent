"""Read a complete shopping instruction from a single Qwen request span.

The address is relative: which list, which operation on that list and
which positions. The model never predicts a product id or a dollar amount.
"""

from typing import NamedTuple

from . import clauses, grounding
from .constraints import Constraints
from .grounding import Vote, promote
from .ordinal import winner
from .prices import PRICE_REFERENCE, per_item_limit

ADDRESSES = (
    "new",
    "revise",
    "restore",
    "own",
    "active",
    "to_first",
    "to_last",
    "visible",
    "advance",
    "other",
)
FIELDS = {
    "address": ADDRESSES,
    "operation": grounding.GOALS,
    "prelude": grounding.BEFORE,
    "stock": grounding.AVAILABILITY,
    "operator": clauses.OPERATORS,
    "left": grounding.POINTS,
    "right": grounding.POINTS,
}
SIZES = tuple(map(len, FIELDS.values()))
TAGS = tuple(f"{name}_{label}" for name, labels in FIELDS.items() for label in labels)


class Instruction(NamedTuple):
    address: Vote
    operation: Vote
    prelude: Vote
    stock: Vote
    operator: Vote
    left: Vote
    right: Vote


def predict(models, text, offsets, prefix, tokens, lengths, mentions):
    fields = grounding.field_scores(models, text, offsets, prefix, tokens, lengths, FIELDS.values(), SIZES)
    if fields is not None:
        address, *others = fields
        # A direction is defined only between two named categories.
        # Keep 'own' in contention even without a matching record. Its
        # absence should trigger a question, never a fallback to this page.
        if mentions != 2:
            address = {k: v for k, v in address.items() if k not in {"to_first", "to_last"}}
        return Instruction(*(Vote(*winner(field)) for field in (address, *others)))
    return None


def price(req, reading, instruction, margin):
    """A second model proposal still needs a supported literal and operator."""
    resolved, operator = clauses.resolve_amount(reading, req, margin)
    if (
        not resolved.invalid_budget
        or instruction is None
        or instruction.address.label not in {"new", "revise"}
        or instruction.operation.label != "list"
        or min(instruction.operation.margin, instruction.operator.margin) < margin
        or instruction.operator.label in {"none", "reject"}
    ):
        return resolved, operator
    if (
        reading
        and reading.operator.label not in {"none", instruction.operator.label}
        and reading.operator.margin >= instruction.operator.margin
    ):
        return resolved, operator
    return clauses.resolve_amount(instruction, req, margin)


def top(scores, field):
    return max(scores[field], key=scores[field].get)


def saved_terms(scores, request, instruction, margin, relation, owner, order, reading):
    """Decide which fields a saved name refers to, independently of the active page."""
    address, gap = instruction.address
    stock, confidence = instruction.stock
    old = top(scores, "treatment")
    has_owner = owner and owner.label == "saved" and "source" in scores
    # Agreement on restoring two fields is more specific than agreement
    # on the owner alone. Check it before returning the price-only plan.
    if (
        has_owner
        and owner.margin >= margin
        and old == "carry_budget"
        and address == "restore"
        and stock == "keep"
        and relation
        and relation.binding.label == "restore"
        and relation.binding.margin >= 2 * margin
        and relation.stock.label in {"require", "keep"}
        and relation.stock.margin >= margin
        and scores.get("availability") != "release"
        and grounding.may_copy_stock(request)
    ):
        promote(scores["source"], "saved", owner.margin)
        promote(scores["treatment"], "carry_budget_stock", relation.stock.margin)
        return True
    if (
        has_owner
        and old in {"carry_budget", "carry_budget_stock"}
        and (grounding.LIMIT.search(request.raw) or PRICE_REFERENCE.search(request.raw))
    ):
        # A transfer address can lose its second mention during decoding.
        # If several other heads agree on the named list's own saved terms,
        # repair the owner alone. The model's selected fields stay unchanged.
        votes = (
            instruction.address,
            relation.binding if relation else None,
            order[0] if order else None,
            reading.location if reading else None,
        )
        supporting = [
            v.margin
            for v in votes
            if v and v.margin > 0 and v.label in {"own", "restore", "resume", "saved", "own_price"}
        ]
        support = sum(supporting)
        confirmed = owner.margin >= margin and len(supporting) >= 2
        if (
            support
            and (confirmed or owner.margin + support >= 2 * margin)
            and (address != "active" or gap < margin)
        ):
            promote(scores["source"], "saved", owner.margin + support)
            return True
    # Agreeing on an edit alone cannot identify the list. Require two
    # predictions of a return to this saved category and a grounded edit.
    if (
        address == "restore"
        and not request.carry
        and old in {"literal", "carry_stock"}
        and reading
        and reading.location.label == "restore"
        and reading.stock.label == stock
        and min(confidence, reading.stock.margin) >= margin
        and stock in {"release", "require"}
        and grounding.availability(request, stock) != request
    ):
        strength = gap + min(confidence, reading.stock.margin)
        if strength >= 2 * margin:
            promote(scores["route"], "new", strength)
            promote(scores["treatment"], "recall", strength)
            return True
    return False


def priced_action(scores, request, context, names, current, instruction, margin):
    """A new price can revise the open page, a previous category or a fresh search."""
    address, gap = instruction.address
    old = top(scores, "treatment")
    if len(names) != 1 or request.carry or address not in {"new", "revise"}:
        return
    # Status and price edits can preserve a list's own history. Arm
    # a new list only for an independent request with one priced item.
    if address == "new" and not current and not any(k == names[0] for k, _, _ in context.topics):
        if top(scores, "goal") == "bundle" and not per_item_limit(request.raw):
            return
        promote(scores["route"], "new", gap)
        promote(scores["treatment"], "literal", gap)
        promote(scores["goal"], "list", instruction.operation.margin)
    elif (
        address == "revise"
        and not current
        and top(scores, "goal") == "list"
        and old in {"literal", "redirect", "criteria_only"}
    ):
        # A revision of a different named product needs a new search.
        # The positions and unrequested filters on this page cannot apply.
        promote(scores["route"], "new", gap)
        if gap >= 2 * margin and any(name == names[0] for name, _, _ in context.topics):
            promote(scores["treatment"], "criteria_only", gap)
    elif current and address == "revise" and context.size:
        promote(scores["route"], "edit", gap)
        promote(scores["treatment"], "literal", gap)
        promote(scores["goal"], "list", instruction.operation.margin)


def list_action(
    scores,
    request,
    context,
    names,
    instruction,
    margin,
    relation=None,
    owner=None,
    order=None,
    reading=None,
):
    """Join a category address and an inventory instruction independently."""
    address, gap = instruction.address
    stock, confidence = instruction.stock
    filters = request.changes
    priced = filters.min_price is not None or filters.max_price is not None
    old = top(scores, "treatment")
    if (
        len(names) not in (1, 2)
        or request.refs
        or request.carry - {"stock", "budget"}
        or request.clear - {"stock"}
        or old
        not in {
            "literal",
            "recall",
            "criteria_only",
            "carry_stock",
            "carry_budget",
            "carry_budget_stock",
            "redirect",
        }
    ):
        return
    if (
        stock in {"require", "release"}
        and confidence >= margin
        and (
            grounding.availability(request, stock) != request
            or stock == "release"
            and grounding.prior_release(request)
        )
    ):
        scores["availability"] = stock
    if (
        relation
        and relation.binding.label == "active"
        and relation.binding.margin >= 2 * margin
        and relation.binding.margin > gap
        and not priced
        and len(names) == 2
        and top(scores, "goal") == "list"
    ):
        # The clause model can address the donor as the open list even
        # when the shopper spells out both names. That role is executable
        # only if exactly one mention refers to the active category.
        first, last = (request.names_active_topic(name, context.filters.subcategories) for name in names)
        if first != last:
            address = "to_last" if first else "to_first"
            gap = relation.binding.margin
    current = len(names) == 1 and request.names_active_topic(names[0], context.filters.subcategories)
    if (
        len(names) == 1
        and not current
        and not priced
        and top(scores, "goal") == "list"
        and any(name == names[0] for name, _, _ in context.topics)
        and saved_terms(scores, request, instruction, margin, relation, owner, order, reading)
    ):
        return
    if gap < margin:
        return
    if priced:
        priced_action(scores, request, context, names, current, instruction, margin)
        return
    if current or top(scores, "goal") != "list" or not (context.size or context.topics):
        return
    if address == "restore" and len(names) == 1 and not request.carry:
        if old in {"literal", "carry_stock"} and gap >= 2 * margin:
            promote(scores["route"], "new", gap)
            promote(scores["treatment"], "recall", gap)
        return
    if not (
        grounding.LIMIT.search(request.raw)
        or PRICE_REFERENCE.search(request.raw)
        or "budget" in request.carry
    ):
        return
    if len(names) == 2:
        if (
            address not in {"to_first", "to_last"}
            or not {"first", "last"} <= scores.get("target", {}).keys()
        ):
            return
        # First and last refer to the order of distinct named types, never
        # to a position in the list of older searches.
        recipient = address.removeprefix("to_")
        scores["target"][recipient] += gap * 2
    else:
        if address not in {"active", "own"} or gap < 2 * margin:
            return
        if old == "recall" and not grounding.STOCK_WORDS.search(request.raw):
            return
        origin = "saved" if address == "own" else "current"
        owners = scores.setdefault("source", {"saved": 0.0, "current": 0.0})
        owners[origin] += gap
    keep = (
        (
            stock == "keep"
            and confidence >= margin
            and grounding.STOCK_WORDS.search(request.raw)
            or "stock" in request.carry
        )
        and grounding.may_copy_stock(request)
        and scores.get("availability") != "release"
    )
    promote(scores["route"], "new", gap)
    promote(scores["treatment"], "carry_budget_stock" if keep else "carry_budget", gap)


def inspect(scores, request, context, names, instruction, margin, reading=None, order=None):
    """Bind a model-selected decision to the indicated page and topic."""
    address, gap = instruction.address
    operation, confidence = instruction.operation
    if address not in {"visible", "advance", "restore"} or gap < margin:
        return
    if (
        request.carry
        or request.clear
        or len(names) > 1
        or request.changes not in (Constraints(), Constraints(subcategories=request.changes.subcategories))
    ):
        return
    anchors = grounding.selectors(instruction, margin)
    count = context.size if address == "visible" else 3
    expected = 1 if operation == "details" else 2
    if reading:
        # A page can be requested without a card. Preserve the two
        # independent list predictions against a weaker request for details.
        if (
            top(scores, "goal") == reading.goal.label == "list"
            and reading.goal.margin > confidence
            and not request.refs
        ):
            return
        # The page and the action have different sources of evidence.
        # The contextual model knows which page has already been loaded.
        # The sequence classifier reads the request span. Once we have
        # paged, "the new page" may now refer to the visible results.
        # Do not add its vote for advancing again over a contextual veto.
        page_support = gap
        if (
            order
            and order[0].label == address
            and order[0].margin >= margin
            and not (context.paged and address == "advance")
        ):
            page_support += order[0].margin
        prior = top(scores, "route")
        other_page = {"visible": "current", "next": "next"}.get(reading.location.label)
        proposed = {"visible": "current", "advance": "next"}.get(address)
        if (
            proposed
            and prior != proposed
            and prior == other_page
            and reading.location.margin + (margin if context.paged else 0) > page_support
        ):
            return
    valid = len(anchors) == expected and grounding.accept(anchors, request.raw, request.refs, count)
    if not valid:
        if (
            address == "visible"
            and context.compared
            and not request.refs
            and operation in {"rating", "price"}
            and instruction.prelude.label == "direct"
            and instruction.prelude.margin >= 2 * margin
            and top(scores, "route") == "current"
            and scores.get("scope")
            and top(scores, "scope") == "pair"
            and (not names or request.names_active_topic(names[0], context.filters.subcategories))
        ):
            # The selected pair is state. A choice of metric need not supply
            # either card again and cannot replace the existing pair.
            promote(scores["goal"], operation, confidence)
            promote(scores["comparison"], "no", instruction.prelude.margin)
            scores["stated_preference"] = operation
            return
        if (
            address == "advance"
            and top(scores, "route") == "current"
            and order
            and order[0].label != "advance"
            and not context.paged
        ):
            return
        # A fully specified position needs no learned completion. Require
        # agreement on the operation before using a different page or time.
        same_operation = reading and (
            reading.goal.label == operation
            or operation in {"initial", "prior"}
            and top(scores, "goal") in {"price", "rating", "unsure"}
        )
        if not (
            same_operation
            and len(request.refs) == expected
            and len(set(request.refs)) == expected
            and all(1 <= n <= count for n in request.refs)
        ):
            return
        anchors = ()
    elif (
        scores.get("anchors")
        and not request.refs
        and context.compared
        and grounding.coordinates(scores["anchors"], count) != grounding.coordinates(anchors, count)
    ):
        # Conflicting predictions cannot reassign the existing pair.
        return
    if address == "restore":
        if not names or names[0] not in {k for k, _, _ in context.topics}:
            return
        route = "new"
        _, first, latest = next(t for t in context.topics if t[0] == names[0])
    else:
        if not context.size or (
            names and not request.names_active_topic(names[0], context.filters.subcategories)
        ):
            return
        route = "next" if address == "advance" else "current"
        first, latest = context.original, context.criterion
    if operation in {"prior", "initial"} and reading and order:
        # A well-grounded page says nothing about when a choice was
        # made. Resolve a contradictory date before reading either metric.
        date, lead = order[1]
        alternative = {"first": "initial", "latest": "prior"}.get(date)
        if alternative == reading.goal.label and min(lead, reading.goal.margin) > confidence:
            operation = alternative
    if operation in {"prior", "initial"}:
        action = latest if operation == "prior" else first
        if not action:
            return
    else:
        action = operation
    if action not in grounding.INSPECTIONS:
        return
    promote(scores["route"], route, gap)
    promote(scores["treatment"], "recall" if route == "new" else "literal", gap)
    promote(scores["goal"], action, confidence)
    if anchors:
        scores["anchors"] = anchors
    if action in {"price", "rating"}:
        scores["stated_preference"] = action
        prelude, lead = instruction.prelude
        if reading and reading.before.label not in {"other", prelude} and lead < reading.before.margin:
            return
        if lead >= margin and prelude in {"compare", "direct"}:
            promote(scores["comparison"], "yes" if prelude == "compare" else "no", lead)


def apply(
    scores,
    instruction,
    request,
    context,
    vocabulary,
    margin,
    *,
    reading=None,
    relation=None,
    order=None,
    owner=None,
):
    """Keep the contextual model for unsupported, ambiguous or incomplete plans."""
    if (
        instruction is None
        or context.mode not in {"start", "list", "pair", "focus"}
        or context.waiting
        or context.photo
        or request.invalid_budget
        or request.missing_topic
        or request.resets_session
        or request.changes.excluded_subcategories
        or scores.get("history_ordinal")
        or instruction.operation.margin < 2 * margin
        or instruction.operation.label == "other"
        or top(scores, "goal") not in grounding.INSPECTIONS | {"list", "more", "bundle"}
    ):
        return
    names = vocabulary.topic_order(request.text, request.changes.subcategories)
    if instruction.operation.label == "list":
        list_action(scores, request, context, names, instruction, margin, relation, owner, order, reading)
    elif top(scores, "goal") != "bundle":
        inspect(scores, request, context, names, instruction, margin, reading, order)
