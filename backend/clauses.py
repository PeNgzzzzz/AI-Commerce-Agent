"""Read the amount, inventory instruction and search role from the same Qwen states.

These classifiers propose operations. Literal checks still own quantities,
the direction of a price interval and permission to relax constraints.
"""

from typing import NamedTuple

from .grounding import AVAILABILITY, LIMIT, Vote, availability, field_scores, promote
from .ordinal import winner

BINDING = ("new", "revise", "restore", "own", "active", "to_first", "to_last", "stock_only", "other")
OPERATORS = ("lt", "le", "ge", "gt", "reject", "none")
FIELDS = (BINDING, OPERATORS, AVAILABILITY)
SIZES = tuple(map(len, FIELDS))
TAGS = tuple(
    f"{name}_{k}"
    for name, choices in zip(("binding", "operator", "availability"), FIELDS, strict=True)
    for k in choices
)


class Reading(NamedTuple):
    binding: Vote
    operator: Vote
    stock: Vote


def predict(models, text, offsets, prefix, tokens, lengths):
    logits = field_scores(models, text, offsets, prefix, tokens, lengths, FIELDS, SIZES)
    if not logits:
        return None
    return Reading(*(Vote(*winner(d)) for d in logits))


def resolve_amount(reading, req, margin):
    """Use exactly the same value and safety checks during planning and execution."""
    if reading is None or not req.invalid_budget:
        return req, None
    from .plan_execution import bind_literal

    operator, gap = reading.operator
    if operator == "reject" and gap >= margin:
        return req, "none"
    if gap < margin or operator not in {"le", "lt", "gt", "ge"}:
        return req, None
    resolved = bind_literal(operator, req)
    return (resolved, operator) if not resolved.invalid_budget else (req, None)


# These names denote the same operations in the two training tasks.
_BASIS = {
    "new": "fresh",
    "revise": "edit",
    "restore": "resume",
    "own": "saved",
    "active": "active",
    "to_first": "to_first",
    "to_last": "to_last",
}


def combine(source, reading, req, names, margin, grounding=None):
    """Pool votes for the owner and inventory separately, before resolving names.

    A price edit and a request to copy fields need different evidence.
    Do not use one-name predictions to rank two competing addresses.
    """
    if reading is None or not source:
        return source
    basis, stock = source
    label = _BASIS.get(reading.binding.label)
    gap = reading.binding.margin
    explicit = req.changes.min_price is not None or req.changes.max_price is not None
    if label in {"to_first", "to_last"}:
        valid = len(names) == 2 and not explicit
    elif label in {"active", "saved"}:
        valid = len(names) == 1 and not explicit
    elif label == "resume":
        valid = len(names) == 1
    else:
        valid = label in {"fresh", "edit"} and len(names) <= 1 and explicit
    if valid and gap >= margin:
        if basis.label == label:
            basis = Vote(label, basis.margin + gap)
        elif {label, basis.label} == {"resume", "saved"}:
            # They agree on the owner. Keep the price vote separate
            # from the decision about which other fields to restore.
            basis = Vote("saved", basis.margin + gap)
        elif basis.label == "other" or gap > basis.margin + margin:
            basis = Vote(label, gap)
    suggestion = reading.stock
    if suggestion.label == stock.label and stock.label != "other":
        stock = Vote(stock.label, stock.margin + suggestion.margin)
    elif (
        suggestion.label != "other"
        and suggestion.margin >= margin
        and (stock.label == "other" or suggestion.margin > stock.margin)
    ):
        stock = suggestion
    if (
        stock.label == "other"
        and grounding
        and grounding.stock.label == "keep"
        and grounding.stock.margin >= 2 * margin
    ):
        # Neither of the specialized classifiers identified a positive
        # change. A field-level keep vote still requires explicit stock
        # language and an available source at execution.
        stock = grounding.stock
    return basis, stock


def apply(scores, reading, req, context, names, margin, source=None):
    """Resolve a full saved search independently of an inventory-only transfer.

    Proposing a return still requires the executor to find the addressed
    topic. No value is synthesized here, including for a missing price.
    """
    if (
        not reading
        or context.waiting
        or req.missing_topic
        or req.invalid_budget
        or req.resets_session
        or req.changes.excluded_subcategories
        or req.carry - {"stock", "budget"}
        or req.clear - {"stock"}
        or scores.get("history_ordinal")
        or max(scores["goal"], key=scores["goal"].get) != "list"
        or max(scores["route"], key=scores["route"].get) not in {"new", "edit"}
    ):
        return
    decision = max(scores["treatment"], key=scores["treatment"].get)
    if decision not in {
        "carry_stock",
        "carry_budget_stock",
        "carry_budget",
        "recall",
        "literal",
        "criteria_only",
    }:
        return
    stock, confidence = reading.stock
    if source and source[1].label == stock:
        confidence = source[1].margin
    threshold = margin
    if source and source[1].label == stock == "require" and confidence > reading.stock.margin:
        # Two agreeing models can support a positive stock requirement.
        # A release still needs the full margin and explicit permission.
        threshold = margin / 2
    if confidence >= threshold and stock in {"require", "release"} and availability(req, stock) != req:
        scores["availability"] = stock
    if len(names) != 1 or req.refs or req.names_active_topic(names[0], context.filters.subcategories):
        return
    role, lead = reading.binding
    if role == "restore" and source and source[0].label in {"resume", "saved"} and lead >= margin:
        lead = max(lead, source[0].margin)
    incomplete = decision == "carry_stock" and bool(LIMIT.search(req.raw))
    if lead < (margin if incomplete else 2 * margin) or not any(
        name == names[0] for name, _, _ in context.topics
    ):
        return
    if role == "restore":
        # The evidence for restoring all fields must exceed the lead of
        # the competing operation, except when a stock-only proposal
        # cannot account for a separate request about an amount.
        prior = scores["treatment"]
        if "recall" not in prior:
            # resolve_source can move the joint recall score to a
            # transfer. Only the ownership head still distinguishes them.
            prior = scores.get("source", {})
        if incomplete or ("recall" in prior and max(prior.values()) - prior["recall"] < lead):
            promote(scores["route"], "new", lead)
            promote(scores["treatment"], "recall", lead)
            scores.pop("source", None)
