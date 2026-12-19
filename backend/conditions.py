"""Independent sources for prices and availability in a proposed search.

A price can belong to one category and the availability can be new.
These scores never supply actual field values or authorize a relaxation.
"""

from .grounding import (
    AVAILABILITY,
    STOCK_WORDS,
    Vote,
    availability,
    field_scores,
    may_copy_stock,
    promote,
)
from .grounding import LIMIT as PRICE_WORDS
from .ordinal import winner

# Across 120 named transfers in the two previous studies, the mean
# absolute target gap was 22.6, versus 9.9 for the price and stock model.
# Bring votes onto comparable scales before adding the recipient score.
PRICE_DIRECTION_SCALE = 2.0

BASIS = (
    "saved",
    "active",
    "resume",
    "fresh",
    "to_first",
    "to_last",
    "resume_first",
    "resume_last",
    "edit",
    "other",
)
FIELDS = (BASIS, AVAILABILITY)
SIZES = tuple(map(len, FIELDS))
TAGS = tuple(
    f"{name}_{label}" for name, keys in zip(("basis", "stock"), FIELDS, strict=True) for label in keys
)


PAIR_LABELS = {"to_first", "to_last", "resume_first", "resume_last"}


def resolve(logits, mentions):
    """Remove impossible noun addresses before comparing legal alternatives.

    Never exclude a missing saved source from the competition. Its absence
    is handled by the executor, which must ask instead of borrowing another.
    """
    basis, stock = logits
    if mentions < 2:
        basis = {key: value for key, value in basis.items() if key not in PAIR_LABELS}
    elif mentions == 2:
        # A category plus its broader family can still name a single
        # saved list. Keep "resume" alongside the two ordered addresses.
        basis = {key: value for key, value in basis.items() if key not in {"active", "saved", "edit"}}
    return Vote(*winner(basis)), Vote(*winner(stock))


def predict(models, message, offsets, prefix, tokens, lengths, *, mentions):
    scores = field_scores(models, message, offsets, prefix, tokens, lengths, FIELDS, SIZES)
    return resolve(scores, mentions) if scores else None


def reconcile(scores, predictions, req, context, names, margin, reading=None):
    """Project independent field scores onto operations supported by this search.

    Preserve named targets, literal bounds and all other slot types. A direction
    vote competes with the scores attached to the two mentions. The executor
    must still find the donor, resolve any missing price and validate new values.
    """
    if not predictions or len(names) > 2:
        return
    basis, stock = predictions
    # The request classifier and this readout can disagree about a
    # mention of stock. Keep a stronger, specific vote. Both proposals
    # must still pass the same local permission check in the executor.
    if (
        reading
        and reading.stock.label != "other"
        and reading.stock.margin >= stock.margin
        and not (
            stock.label == "release" and stock.margin >= margin and availability(req, "release") != req
        )
    ):
        stock = reading.stock
    fields = req.changes
    priced = fields.min_price is not None or fields.max_price is not None
    # With no named item, a literal amount can modify the current search
    # or be part of a description. A vote for a fresh limit only helps
    # if the independent role model also predicts a separate list. As
    # with source agreement, a weak vote needs a stronger agreeing one.
    if (
        not names
        and priced
        and context.size
        and not context.waiting
        and not req.invalid_budget
        and basis.label == "fresh"
        and reading
        and reading.location.label == "separate"
        and scores.get("single_list")
        and min(basis.margin, reading.location.margin) >= margin / 2
        and basis.margin + reading.location.margin >= 2 * margin
    ):
        scores["fresh_price"] = True
    initial = max(scores["treatment"], key=scores["treatment"].get)
    if (
        basis.label == "other"
        or context.waiting
        or req.invalid_budget
        or req.missing_topic
        or req.clear - {"stock"}
        or req.carry - {"stock", "budget"}
        or fields.excluded_subcategories
        or fields.excluded_brands
        or fields.excluded_colors
        or fields.brands
        or fields.colors
        or scores.get("history_ordinal")
        or max(scores["goal"], key=scores["goal"].get) != "list"
        or initial
        not in {"carry_stock", "carry_budget", "carry_budget_stock", "literal", "recall", "criteria_only"}
    ):
        return

    single = len(names) == 1
    saved = {name for name, _, _ in context.topics}
    current = single and req.names_active_topic(names[0], context.filters.subcategories)
    named_stock = bool(STOCK_WORDS.search(req.raw))
    # A margin on the source of a limit measures uncertainty about
    # price. It should not suppress an independent inventory edit.
    if (
        names
        and not current
        and not priced
        and max(scores["route"], key=scores["route"].get) == "new"
        and named_stock
        and stock.margin >= margin
        and stock.label in {"release", "require"}
        and availability(req, stock.label) != req
    ):
        scores["availability"] = stock.label
    if single and reading and margin / 2 <= basis.margin < margin:
        # A return and a saved price have the same owner. Transfer only
        # when different model predictions agree on that address.
        same = (basis.label == "saved" and reading.location.label in {"restore", "own_price"}) or (
            basis.label == "active" and reading.location.label == "active_price"
        )
        if same:
            basis = Vote(basis.label, basis.margin + reading.location.margin)
    if basis.margin < margin:
        return
    if not names or current:
        if (
            basis.label == "edit"
            and priced
            and context.size
            and not req.resets_session
            and not req.refs
            and not req.carry - {"stock"}
            and initial in {"literal", "carry_stock", "carry_budget"}
        ):
            promote(scores["route"], "edit", basis.margin)
            promote(scores["treatment"], "literal", basis.margin)
            scores.pop("source", None)
        return
    if max(scores["route"], key=scores["route"].get) != "new":
        return
    if priced:
        # A new amount and a phrase such as "same occasion" do not identify
        # an existence requirement on the source list.
        if (
            single
            and initial == "carry_stock"
            and basis.label == "fresh"
            and stock.label == "other"
            and stock.margin >= margin
            and names[0] not in saved
            and not req.carry
            and not STOCK_WORDS.search(req.raw)
        ):
            promote(scores["treatment"], "literal", basis.margin)
            scores.pop("source", None)
        return

    if not single and basis.label == "resume" and initial == "recall":
        # A model reading one resumed search may see both a concrete
        # category and its family. Resolve only a unique exact match.
        if not fields.subcategories or len(fields.subcategories) != 1:
            return
        (article,) = fields.subcategories
        if article in names and article in saved:
            i = names.index(article)
            alias = names[1 - i]
            if alias not in saved and req.names_active_topic(alias, fields.subcategories):
                promote(scores["target"], ("first", "last")[i], basis.margin)
        return
    if not single and basis.label in {"resume_first", "resume_last"}:
        # A second name may be a postponed search instead of a budget donor.
        target = basis.label.removeprefix("resume_")
        # A proposal to resume a search can change both the operation and
        # its address. Compare against both contextual decisions before
        # promoting either one. Never move just the address on a conflict.
        evidence = PRICE_DIRECTION_SCALE * basis.margin
        for field, option in (("treatment", "recall"), ("target", target)):
            options = scores[field]
            if option in options and max(options.values()) - options[option] >= evidence:
                return
        if basis.margin >= 2 * margin and not req.carry:
            promote(scores["treatment"], "recall", basis.margin)
            promote(scores["target"], target, basis.margin)
            scores.pop("source", None)
        return
    if single and basis.label == "resume":
        if initial.startswith("carry_") and basis.margin >= 2 * margin and not req.carry:
            promote(scores["treatment"], "recall", basis.margin)
            scores.pop("source", None)
        return
    if not (PRICE_WORDS.search(req.raw) or "budget" in req.carry):
        return

    keep = stock.label == "keep" and stock.margin >= margin and named_stock
    if "stock" in req.carry:
        keep = True
    keep = keep and may_copy_stock(req) and scores.get("availability") != "release"
    if single:
        if basis.label not in {"active", "saved"}:
            return
        # Do not collapse an entire saved search to one field on weak evidence.
        # When the user states an independent change of stock, the earlier
        # stock-only proposal cannot explain the requested price as well.
        if not named_stock and not (
            initial in {"carry_budget", "carry_budget_stock"} and "source" in scores
        ):
            return
        if initial == "recall" and (not named_stock or basis.margin < 2 * margin):
            return
        origin = "current" if basis.label == "active" else "saved"
        owners = scores.get("source", {})
        alternative = "saved" if origin == "current" else "current"
        # Scores for the owner of a stock-only transfer cannot determine
        # the source of a price if stock is being stipulated independently.
        stock_edit = named_stock and stock.label in {"require", "release"} and stock.margin >= margin
        # With an explicit change of inventory the general source vote
        # may describe stock. Favor the field-specific price vote when
        # both fields are decisive. Preserve a stronger direct conflict.
        lead = owners.get(alternative, 0) - owners.get(origin, 0)
        if stock_edit and min(basis.margin, stock.margin) >= 2 * margin:
            lead /= 2
        if not (initial == "carry_stock" and stock_edit) and lead >= basis.margin:
            return
        source = {origin: basis.margin, alternative: 0.0}
    else:
        if basis.label not in {"to_first", "to_last"} or not initial.startswith("carry_"):
            return
        if stock.margin < margin and named_stock:
            return
    if named_stock and not (keep or fields.in_stock or "stock" in req.clear or scores.get("availability")):
        # An undecided stock reference must not silently revoke a requirement.
        return
    if single:
        scores["source"] = source
    else:
        scores["target"][basis.label.removeprefix("to_")] += PRICE_DIRECTION_SCALE * basis.margin
        scores.pop("source", None)
    promote(scores["treatment"], "carry_budget_stock" if keep else "carry_budget", basis.margin)
