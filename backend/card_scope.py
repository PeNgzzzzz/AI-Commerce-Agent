"""Point to products on a page or in the immediately preceding comparison.

The classifier reads the same Qwen pass as search planning. It proposes
relative anchors. The executor binds them on the actual page.
"""

from typing import NamedTuple

from . import grounding
from .constraints import Constraints
from .evidence import top
from .grounding import Vote
from .ordinal import winner

FIELDS = (
    ("visible", "advance", "compared", "other"),
    grounding.GOALS,
    grounding.BEFORE,
    grounding.POINTS,
    grounding.POINTS,
)
SIZES = tuple(map(len, FIELDS))
TAGS = tuple(
    f"{name}_{k}"
    for name, labels in zip(("page", "operation", "prelude", "left", "right"), FIELDS, strict=True)
    for k in labels
)


class Reference(NamedTuple):
    page: Vote
    operation: Vote
    prelude: Vote
    left: Vote
    right: Vote


def predict(models, text, offsets, prefix, tokens, lengths):
    scores = grounding.field_scores(models, text, offsets, prefix, tokens, lengths, FIELDS, SIZES)
    return Reference(*(Vote(*winner(group)) for group in scores)) if scores else None


def eligible(context, req):
    return (
        context.size > 0
        and context.mode in {"list", "pair", "focus"}
        and not (
            context.photo
            or context.waiting
            or req.carry
            or req.clear
            or req.invalid_budget
            or req.missing_topic
            or req.resets_session
        )
        and req.changes in (Constraints(), Constraints(subcategories=req.changes.subcategories))
        and (
            not req.changes.subcategories
            or req.compatible_types(context.filters.subcategories) == context.filters.subcategories
        )
    )


def _page(choice, reading, instruction, order, paged, margin, page_vote):
    """Score visible vs next independently of how many items were selected."""
    if choice.page.label == "compared" or not reading or not instruction:
        return choice.page
    evidence = [choice.page, instruction.address]
    place, gap = reading.location
    evidence.append(Vote("advance" if place == "next" else place, gap))
    if order and not paged:
        evidence.append(order[0])
    counts = {"visible": 0, "advance": 0}
    for label, gap in evidence:
        if label in counts and gap >= margin:
            counts[label] += gap
    # "More" in a detail request often refers to the information,
    # not the page. This head can see which page was actually loaded.
    if (
        page_vote
        and instruction.operation.label == reading.goal.label == "details"
        and page_vote.label in {"current", "next"}
        and page_vote.margin >= margin
    ):
        target = "visible" if page_vote.label == "current" else "advance"
        counts[target] += page_vote.margin
    label, lead = winner(counts)
    # An inconclusive vote should leave the current plan unchanged.
    # Do not advance against both the page and time classifiers on
    # the strength of a generic request for more information.
    if label == "advance" and choice.page.label == "visible" and order and order[0].label == "visible":
        return choice.page
    return Vote(label, lead)


def _prelude(choice, comparison, reading, instruction, margin):
    if not comparison or not reading or not instruction:
        return choice.prelude
    if choice.page.label == "compared":
        # A pair selected from the last comparison may be compared
        # again. The page classifier only learned direct picks for this
        # address, so it cannot veto a separately predicted repeat.
        if (
            instruction.prelude.label == reading.before.label == "compare"
            and min(instruction.prelude.margin, reading.before.margin) >= margin
        ):
            return Vote("other", 0)
        return choice.prelude
    # The contextual head reads the full dialogue state. Each of the
    # other classifiers sees the same message, so average their margins
    # instead of counting three paraphrases as separate observations.
    if (
        instruction.prelude.label == reading.before.label == "compare"
        and instruction.prelude.margin >= choice.prelude.margin + margin
    ):
        return instruction.prelude
    direction = {"compare": 1, "direct": -1}
    requests = (choice.prelude, instruction.prelude, reading.before)
    local = sum(direction.get(k, 0) * gap for k, gap in requests) / len(requests)
    score = (comparison.margin if comparison.label == "yes" else -comparison.margin) + local
    if choice.page.margin < margin:
        return Vote("other", 0)
    if abs(score) < margin and comparison.margin >= 2 * margin:
        return Vote("compare" if comparison.label == "yes" else "direct", comparison.margin)
    if abs(score) >= margin:
        return Vote("compare" if score > 0 else "direct", abs(score))
    return choice.prelude


def apply(
    scores,
    req,
    context,
    choice,
    margin,
    *,
    reading=None,
    instruction=None,
    order=None,
    comparison=None,
    page_vote=None,
):
    """Reconcile the address, operation and criterion separately.

    A stale comparison cannot supply either position on another page.
    Relative terms are rebound after the requested page actually exists.
    """
    if not choice or scores.get("history_ordinal") or not eligible(context, req):
        return
    page, pg = _page(choice, reading, instruction, order, context.paged, margin, page_vote)
    goal, strength = choice.operation
    if (
        reading
        and instruction
        and goal == "other"
        and instruction.operation.label == reading.goal.label
        and min(instruction.operation.margin, reading.goal.margin) >= margin
    ):
        goal, strength = instruction.operation
    route = top(scores, "route")
    prior = top(scores, "goal")
    if (
        page == "other"
        or min(pg, strength) < margin
        or goal not in grounding.INSPECTIONS | {"prior", "initial"}
        or route not in {"current", "next"}
        or prior not in grounding.INSPECTIONS | {"more", "list"}
        or top(scores, "treatment") not in {"literal", "criteria_only"}
    ):
        return
    # A stated metric can occur inside a reference to an older
    # decision. Verify its date independently of its value.
    if order and instruction and goal in {"rating", "price", "initial", "prior"}:
        date, gap = order[1]
        when = {"first": "initial", "latest": "prior"}.get(date)
        if when == instruction.operation.label and min(gap, instruction.operation.margin) > max(
            strength, margin
        ):
            goal, strength = instruction.operation
    if goal in {"prior", "initial"}:
        if prior not in {"price", "rating", "unsure"}:
            return
        goal = context.original if goal == "initial" else context.criterion
        if goal not in {"price", "rating"}:
            return
    # The page head has no "unsure" class. Recognizing both cards does
    # not establish a preference. Leave the dialogue and independent
    # priority heads in charge of clarification when the criterion is missing.
    if (
        goal in {"price", "rating"}
        and order
        and order[1].label == "unsure"
        and order[1].margin >= 2 * margin
        and not scores.get("stated_preference")
    ):
        return
    if prior != goal:
        if goal in {"price", "rating"} and prior in {"price", "rating"} and strength < 2 * margin:
            return
        if reading and reading.goal.label == prior and reading.goal.margin > strength:
            return
    if page == "compared":
        if goal not in {"price", "rating"} or req.refs or len(context.compared) != 2 or route != "current":
            return
        scores.pop("anchors", None)
        grounding.promote(scores["scope"], "pair", pg)
    else:
        target = "next" if page == "advance" else "current"
        wanted = 1 if goal == "details" else 2
        literal = req.refs
        count = 3 if target == "next" else context.size
        anchors = grounding.selectors(choice, margin)
        if literal and len(literal) == wanted:
            if len(set(literal)) != wanted or not all(1 <= x <= count for x in literal):
                return
        elif len(anchors) == wanted and grounding.accept(
            anchors, req.raw, literal, count, focus=context.focus if target == "current" else None
        ):
            # A relative group must be identified by both readouts when
            # its only alternative is the pair just compared.
            if context.compared and not literal and top(scores, "scope") == "pair" and pg < 2 * margin:
                return
        else:
            return
        if route != target:
            if pg < 2 * margin and not (
                instruction
                and instruction.address.label == choice.page.label == page
                and min(instruction.address.margin, choice.page.margin) >= 2 * margin
            ):
                return
            grounding.promote(scores["route"], target, pg)
        if len(literal) < wanted:
            scores["anchors"] = anchors
    grounding.promote(scores["goal"], goal, strength)
    if goal in {"rating", "price"}:
        scores["stated_preference"] = goal
        how, gap = _prelude(choice, comparison, reading, instruction, margin)
        if how in {"compare", "direct"} and gap >= margin:
            grounding.promote(scores["comparison"], "yes" if how == "compare" else "no", gap)
