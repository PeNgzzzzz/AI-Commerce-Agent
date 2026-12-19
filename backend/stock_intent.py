"""Read the scope of a stock instruction separately from the requested price.

A new search can borrow a cap without inheriting inventory. A reference to
an earlier preference or a question about changing it grants no permission.
"""

import re
from dataclasses import replace
from typing import NamedTuple

from . import clauses, grounding
from .grounding import Vote
from .ordinal import winner
from .shopping_language import stock_reservation

DECISIONS = ("require", "release", "keep", "deny", "ask", "mention", "none")
FIELDS = (
    ("new", "revise", "restore", "own", "active", "to_first", "to_last", "own_first", "own_last", "other"),
    clauses.OPERATORS,
    DECISIONS,
)
SIZES = tuple(map(len, FIELDS))
TAGS = tuple(
    f"{name}_{k}"
    for name, labels in zip(("source", "operator", "decision"), FIELDS, strict=True)
    for k in labels
)


class Instruction(NamedTuple):
    binding: Vote
    operator: Vote
    stock: Vote


def predict(models, text, offsets, prefix, tokens, lengths):
    values = grounding.field_scores(models, text, offsets, prefix, tokens, lengths, FIELDS, SIZES)
    return Instruction(*(Vote(*winner(group)) for group in values)) if values else None


# A donor's stock filter is independent of the requested price. These
# checks can validate a predicted edit but cannot initiate one.
_STOCK = re.compile(
    grounding.STOCK_WORDS.pattern + r"|\binventory\b|(?:售罄|售完|卖光|卖完|补货)",
    re.IGNORECASE,
)
_OUT = re.compile(
    r"\b(?:unavailable|sold[ -]out|out[ -]of[ -]stock|not in stock|(?:aren't|not) available)\b|(?:卖光|卖完|售罄|售完|无货|没货|缺货|(?<!有)没(?:有)?(?:现货|库存|货))",
    re.IGNORECASE,
)
_VETO = re.compile(
    r"\b(?:never|refuse|forbid|cannot|can[’']t|unclear|yet to decide|unless|previously|earlier we|"
    r"agreed|said|might|perhaps|suppose|mandatory|essential|obligatory|mustn[’']t|except|without (?:relaxing|dropping|changing|removing|lifting|losing|altering|waiving)|keep checking|stay in stock|stick with|as before|as usual|unchanged)\b"
    r"|(?:请勿|不许|不准|不允许|不能|不可|严禁|别忘|不要忘|一定|非得|上回说|不可以|没同意|还没|拒绝|除非|能否|如果|也许|不确定|不应该|别误会|假如|没说|原话)"
    r"|\b(?:not|don[’']t|do not|won[’']t|wouldn[’']t|isn[’']t|aren[’']t|no)\b.{0,20}"
    r"\b(?:want|allow|see|fine|okay|willing|accept|include|permit|ignore|waive|drop|forget|lift|release|skip|change|cancel|remove)\b"
    r"|(?:别|不想|不要|不同意|不愿意|不该|不必|无需|没有|未曾|没让|不让).{0,10}"
    r"(?:去掉|取消|忽略|移除|放开|放宽|跳过|包括|接受|允许|纳入|放进|显示|列出|认可|松动|忘|撤|删|解除|不要|不带|不管)"
    r"|[?？“”\"‘]|(?:吗|么)[。！]?$",
    re.IGNORECASE,
)
# An allowance for unavailable items must positively admit them. A
# refusal to copy an in-stock condition has the opposite polarity.
_ADMIT = re.compile(
    r"\b(?:fine|ok|okay|acceptable|welcome|allow|allowing|accept|include|including|open to|can consider|willing|happy|let me see|let us see|even if|can wait|are ok)\b"
    r"|(?:能看|愿意|可以|包括|包含|考虑(?!到)|都行|也行|也想|也给|都想|接受|允许|显示|照样|列出|算进|没(?:什么)?关系|无所谓|没问题)",
    re.IGNORECASE,
)
_WAIVE = re.compile(
    r"\b(?:without|regardless|waiv(?:e|ing)|omit|drop|skip|ignore|disregard|remove|lift|optional|irrelevant|unrestricted|"
    r"not (?:the |our |that |its |their )?(?:inventory|availability|stock|in[ -]stock)|no (?:need|requirement|restriction)|needn[’']t|no longer|doesn[’']t matter|leave (?:out|behind)|"
    r"(?:don[’']t|do not|won[’']t|not) (?:have to|need|require|insist|carry|transfer|copy|bring|check|filter|limited|restrict))\b"
    r"|(?:不(?:用|再|必|跟|需要|强求|要求|限|筛|管|带|考虑|影响|借|搬|传|继承|复制)|可以不是|无须|无需|无关|随意|都行|(?<!特)别(?=把|按|算|跟|用|带|带走|借|搬|限|管|继承|考虑|套)|忽略|取消|可选|不用管|作废|没关系|去掉|撤掉)",
    re.IGNORECASE,
)


# Verify what a waiver modifies. A request to "drop the price on
# in-stock items" is a price edit even when the model disagrees.
_UNRELATED = re.compile(
    r"\b(?:budget|cost|limit on|price|amount|colour|color|brand|coupon|logo|size|payment|delivery|"
    r"cap|filter by price|maximum|minimum|markup|discount)s?\b"
    r"|价|金额|预算|开销|运费|颜色|色|品牌|物流|折扣|优惠|尺码|只要|仅要|一定",
    re.IGNORECASE,
)
_CONNECTOR = re.compile(
    r"(?:(?:the|that|their|this|our|its|any|a|an|on|of|my|to|one|by|for|checking|check|require|they|"
    r"re|it|be|have|insist|are|being|in|only|filter|condition|restriction|"
    r"rule|requirement|limit|results|options|whether|about|must|include|need|is|as|new|current|previous|old|you|these|them|has|those|right|now|status|bring|limits|was)"
    r"[\s'-]+){0,9}",
    re.IGNORECASE,
)


def _linked(phrase):
    """Waiver and field share one clause, with no intervening object."""
    for stock in _STOCK.finditer(phrase):
        for waiver in _WAIVE.finditer(phrase):
            if waiver.end() <= stock.start():
                # In "price is optional for available items", the
                # permission describes a different subject.
                subject = phrase[: waiver.start()]
                if _UNRELATED.search(subject) and re.fullmatch(
                    r"(?:optional|irrelevant|unrestricted|doesn't matter|都行|无关|随意|没关系|不用管|不需要|不限|不管|可选)",
                    waiver[0],
                    re.IGNORECASE,
                ):
                    continue
                gap = phrase[waiver.end() : stock.start()]
            elif stock.end() <= waiver.start():
                # "In stock without a discount" modifies the product.
                if waiver[0].lower() in {"without", "regardless", "no need", "no longer", "无需", "无须"}:
                    continue
                gap = phrase[stock.end() : waiver.start()]
            else:
                return True
            if _UNRELATED.search(gap) or re.search(r"无[须需]给|[不无]用给|不需要给", phrase):
                continue
            if not gap.strip() or _CONNECTOR.fullmatch(gap.strip() + " "):
                return True
            if re.fullmatch(r"[\u4e00-\u9fff ]{1,10}", gap):
                return True
    return False


def relevant(req):
    return (
        req.invalid_budget
        or bool(_STOCK.search(req.raw))
        or (
            len(req.changes.subcategories) >= 2
            and bool(grounding.LIMIT.search(req.raw) or "budget" in req.carry)
        )
    )


def supported(req):
    """Check a proposed stock release against its own clause only."""
    raw = req.raw.replace("’", "'")
    if (
        stock_reservation(raw)
        or grounding.prior_release(req)
        or grounding.HOLD.search(grounding.KEEP_OTHER.sub(" ", raw))
        or grounding.QUESTION.search(raw)
        or re.search(r"[“”\"]|\b(?:said|told|quoted|mentioned)\b|原话|上回说", raw, re.IGNORECASE)
    ):
        return False
    clauses_with_stock = [
        phrase.strip()
        for phrase in re.split(
            r"(?<=[,;.!?，。；！？])|\b(?:and|but|while)\b|并且|同时|另外|但是", raw, flags=re.IGNORECASE
        )
        if _STOCK.search(phrase)
    ]
    # A statement about waiting for replenishment can corroborate
    # permission but cannot authorize a release alone. Every inventory
    # clause must agree, even when split across sentences.
    authorized = False
    for phrase in clauses_with_stock:
        if _admission(phrase):
            authorized = True
        elif not _WAIT.fullmatch(phrase):
            return False
    return authorized


_WAIT = re.compile(
    r"(?:[Ii] (?:can|will|would) wait for (?:a )?restock|(?:我|我们)?(?:愿意|可以|能)等(?:待)?[^，,。！？?!不没别]{0,12}补货了?)[.,!，。！;；]?"
)


def _admission(phrase):
    if _VETO.search(phrase) or re.search(
        r"(?:不|别|不要)(?:再)?(?:变|动|修改|放松|放开|放宽|少|漏)|保持|照旧|依旧|不变|不会|不愿|才可以|\b(?:insist on|preserve|retain|ensure|still require)\b",
        phrase,
        re.IGNORECASE,
    ):
        return False
    if _OUT.search(phrase):
        if re.search(
            r"\b(?:won't|not|don't|didn't|no|exclude|leave out|hide|omit|except|drop|remove|avoid|refuse|reject|filter out)\b"
            r"|(?:原先|上次|当时|以前|过去|不可以|排除|去掉|不要|不想|不接受|别|除外|不行|滤掉|剔除|不考虑|不愿|不看|免谈|不得)",
            phrase,
            re.IGNORECASE,
        ):
            return False
        return bool(_ADMIT.search(phrase))
    return _linked(phrase)


def bind(plan, req):
    """The executor checks both the permission and the planned operation."""
    checked = grounding.availability(req, plan.availability)
    if (
        plan.availability == "release"
        and checked == req
        and plan.route in {"new", "edit"}
        and plan.goal == "list"
        and "stock" not in req.clear
        and not req.invalid_budget
        and not req.refs
        and not req.missing_topic
        and supported(req)
    ):
        return replace(req, clear=req.clear | {"stock"}, changes=replace(req.changes, in_stock=False))
    return checked


def resolve_amount(vote, req, bound, margin, instruction=None):
    """Use a proposed operator only if the existing price validator can bind it."""
    if not vote or not req.invalid_budget or bound is not None:
        return req, bound
    if vote.binding.label not in {"new", "revise"} or vote.binding.margin <= 0:
        return req, bound
    # When the address agrees but operator margins are small, the
    # validator can still rule out an impossible strict/inclusive reading.
    # Only consider actual model proposals. A tie or an unrecognised
    # amount is left for clarification.
    agreed = (
        instruction
        and instruction.address.label == vote.binding.label
        and (instruction.address.margin >= margin and instruction.operation.label == "list")
    )
    candidates = (vote, instruction) if agreed else (vote,)
    for candidate in candidates:
        if candidate.operator.label not in {"lt", "le", "gt", "ge"}:
            continue
        if (
            candidate.operator.margin <= 0
            or not agreed
            and min(vote.binding.margin, vote.operator.margin) < 2 * margin
        ):
            continue
        resolved, operator = clauses.resolve_amount(candidate, req, 0 if agreed else margin)
        if operator:
            return resolved, operator
    return req, bound


def resolve_owner(
    scores,
    req,
    context,
    vote,
    names,
    margin,
    *,
    contextual=None,
    relation=None,
    instruction=None,
    owner=None,
    order=None,
):
    """Select a list and its budget separately when two lists are named.

    In "back to A at its own price, instead of B's", B is a contrast,
    not the donor. The names are only addresses. bind_topic still checks
    that the chosen record and the requested field actually exist.
    """
    if not vote or len(names) != 2 or not context.topics and not context.size:
        return
    if (
        req.invalid_budget
        or req.refs
        or req.missing_topic
        or req.resets_session
        or req.changes.min_price is not None
        or req.changes.max_price is not None
        or req.clear - {"stock"}
        or req.carry - {"budget", "stock"}
        or not (grounding.LIMIT.search(req.raw) or "budget" in req.carry)
        or context.waiting
        or context.photo
        or max(scores["goal"], key=scores["goal"].get) != "list"
        or not {"first", "last"} <= scores.get("target", {}).keys()
    ):
        return
    treatment = max(scores["treatment"], key=scores["treatment"].get)
    if treatment not in {
        "carry_budget",
        "carry_budget_stock",
        "recall",
        "literal",
        "criteria_only",
        "redirect",
    }:
        return
    label, lead = vote.binding
    if contextual and {"first", "last"} <= contextual.keys():
        # A clause may identify the owner while its wording gives no
        # reliable position. The contextual target head was supervised
        # separately and can still resolve which search is requested.
        recipient, gap = winner({k: contextual[k] for k in ("first", "last")})
        own = label in {"own", "own_first", "own_last"}
        own_clause = relation and relation.binding.label in {"restore", "own"}
        # Distinguish an already saved list from a new target. A
        # projection from an unpositioned owner is only meaningful for
        # a known target. An explicit own_first or own_last prediction
        # can still request an evicted record (the executor will ask).
        known = {k for k, _, _ in context.topics}
        proposed = names[0 if recipient == "first" else 1]
        direction = "to_" + recipient
        agreed = (
            instruction and instruction.address.label == direction and instruction.address.margin >= margin
        )
        # A chronological reference to an existing target can distinguish
        # the price it had before another search from the other search's
        # price, even when both names occur in the amount clause.
        # "Saved" only distinguishes two sources if the other list is
        # the current one. Two archived lists are both saved.
        other = names[1 if recipient == "first" else 0]
        dated = (
            (own or label.startswith("to_"))
            and req.names_active_topic(other, context.filters.subcategories)
            and order
            and order[0].label == "saved"
            and order[0].margin >= margin
        )
        if proposed in known and gap >= 2 * margin and (own and own_clause and lead > 0 or dated):
            label, lead = "own_" + recipient, gap
        elif own and agreed and gap > lead and not own_clause:
            return
        elif label.startswith("to_"):
            if gap >= margin:
                scores["target"][recipient] += gap
            # Direction and transfer are different questions. If two
            # predictors select a transfer but disagree with the context
            # on who receives it, a confident target remains usable.
            if treatment in {"recall", "redirect"} and owner and owner.label == label and gap >= 2 * margin:
                label, lead = direction, gap
            elif label != direction and (
                agreed
                or not any(
                    field and field.label == label and field.margin >= margin
                    for field in (relation and relation.binding, instruction and instruction.address)
                )
            ):
                label = direction
        elif label == "active" and gap >= 2 * margin:
            scores["target"][recipient] += gap
    if label not in {"own_first", "own_last", "to_first", "to_last"}:
        return
    origin, target = label.split("_")
    if lead < margin:
        return
    if origin == "own" or treatment in {"recall", "redirect", "literal", "criteria_only"}:
        if lead < 2 * margin:
            return
        grounding.promote(scores["target"], target, lead)
        grounding.promote(scores["route"], "new", lead)
        copy_stock = "stock" in req.carry and grounding.may_copy_stock(req)
        grounding.promote(scores["treatment"], "carry_budget_stock" if copy_stock else "carry_budget", lead)
    else:
        # Combine the independent votes when both propose a transfer.
        scores["target"][target] += lead
    if origin == "own":
        scores["named_owner"] = {target: "target"}


def apply(scores, req, context, vote, margin, *, alternatives=()):
    """A stock prediction may refine a search, never initiate a search."""
    if not vote or req.invalid_budget or req.missing_topic or req.refs or req.resets_session:
        return
    if context.waiting or context.photo or context.mode not in {"start", "list", "pair", "focus"}:
        return
    if max(scores["goal"], key=scores["goal"].get) != "list" or not _STOCK.search(req.raw):
        return
    action, confidence = vote.stock
    treatment = max(scores["treatment"], key=scores["treatment"].get)
    if treatment not in {"carry_budget", "carry_budget_stock", "recall", "literal", "criteria_only"}:
        return
    # Respect a specific veto. A clause or address head alone cannot
    # authorize a waiver when the shopper is just mentioning the filter.
    # A weak report label can describe another list or an additional
    # instruction. Only reconsider it when every other classifier
    # explicitly proposes release and both text checks accept it.
    corroborated = (
        action == "mention"
        and confidence < 2 * margin
        and len(alternatives) >= 3
        and all(v.label == "release" and v.margin >= 2 * margin for v in alternatives)
        and grounding.availability(req, "release") != req
        and supported(req)
    )
    if (
        action in {"none", "keep", "release"}
        or (action == "require" and confidence < margin)
        or corroborated
    ):
        proposals = [v.margin for v in alternatives if v.label == "release"]
        if action == "release":
            proposals.append(confidence)
        if proposals:
            explicit = grounding.availability(req, "release") != req
            # With a fully recognized opt-out the text disambiguates
            # competing labels. Otherwise require either a strong direct
            # decision or corroboration from a second Qwen readout.
            confirmed = sum(proposals) >= 2 * margin and (len(proposals) > 1 or action == "release")
            if (explicit and max(proposals) > 0) or (confirmed and supported(req)):
                scores["availability"] = "release"
                if treatment == "carry_budget_stock":
                    grounding.promote(scores["treatment"], "carry_budget", max(proposals))
                return
    if confidence < margin:
        return
    if action in {"deny", "ask", "mention", "keep"}:
        # A question or a reference to another search is not affirmative
        # authorization. Preserve any explicit edits already parsed.
        proposed = scores.get("availability")
        if proposed == "release" and not grounding.prior_release(req):
            scores.pop("availability")
        if (
            proposed == "require"
            and action in {"mention", "ask"}
            and confidence >= 2 * margin
            and not req.changes.in_stock
            and not (
                action == "ask"
                and re.search(
                    r"\bonly (?:from |in )?(?:current )?stock\b|只(?:要|看|给).{0,3}(?:有货|现货)",
                    req.raw,
                    re.IGNORECASE,
                )
                and any(v.label == "require" and v.margin >= 2 * margin for v in alternatives)
                and grounding.availability(req, "require") != req
            )
        ):
            # A reference to an old inventory decision should not reimpose
            # stock on a list whose restriction was previously lifted.
            scores.pop("availability")
        if (
            action == "keep"
            and treatment == "carry_budget"
            and grounding.may_copy_stock(req)
            and confidence >= 2 * margin
        ):
            grounding.promote(scores["treatment"], "carry_budget_stock", confidence)
    elif action == "require" and not supported(req) and grounding.availability(req, action) != req:
        scores["availability"] = action
