"""Factor the referents of a shopping instruction into roles learned from the same Qwen pass."""

import re
from dataclasses import replace
from typing import NamedTuple

from .ordinal import winner
from .review import DIRECTION_SCALE, request_scores
from .shopping_language import (
    STOCK_CONCESSION,
    STOCK_REMOVAL,
    stock_reservation,
    vetoed_selection,
)

# Keep page-relative coordinates until the catalog has returned a result.
POINTS = ("none", "first", "second", "third", "last", "middle", "penultimate", "other")
LOCATIONS = (
    "visible",
    "next",
    "search",
    "restore",
    "first_price",
    "last_price",
    "own_price",
    "active_price",
    "reset",
    "separate",
    "other",
)
GOALS = ("list", "details", "compare", "price", "rating", "prior", "initial", "other")
AVAILABILITY = ("require", "release", "keep", "other")
BEFORE = ("compare", "direct", "other")
HEADS = {
    "location": LOCATIONS,
    "goal": GOALS,
    "before": BEFORE,
    "stock": AVAILABILITY,
    "left": POINTS,
    "right": POINTS,
}
TAGS = tuple(f"{name}_{label}" for name, options in HEADS.items() for label in options)
SIZES = tuple(map(len, HEADS.values()))


class Vote(NamedTuple):
    label: str
    margin: float


class Reading(NamedTuple):
    location: Vote
    goal: Vote
    before: Vote
    stock: Vote
    left: Vote
    right: Vote
    direction: Vote = Vote("other", 0.0)


def field_scores(models, message, offsets, prefix, tokens, lengths, fields, sizes):
    values = request_scores(models, message, offsets, prefix, tokens, lengths)
    if values is None:
        return None
    return tuple(
        dict(zip(keys, value.tolist(), strict=True))
        for keys, value in zip(fields, values.split(sizes), strict=True)
    )


def read(models, text, offsets, prefix, tokens, lengths):
    scores = field_scores(models, text, offsets, prefix, tokens, lengths, HEADS.values(), SIZES)
    if scores is None:
        return None
    return decode_votes(dict(zip(HEADS, scores, strict=True)))


def decode_votes(logits):
    # Whether a price should move and which mention owns it are
    # different questions. Once a two-name transfer is supported,
    # unrelated alternatives such as "restore" cannot identify its owner.
    locations = logits["location"]
    direction = Vote(*winner({name: locations[name] for name in ("first_price", "last_price")}))
    return Reading(*(Vote(*winner(logits[name])) for name in HEADS), direction)


# A classifier may complete a reference. It cannot authorize changing an
# explicit ordinal, a filter on another field, or a missing product.
CARD_WORDS = re.compile(
    r"\b(?:first|second|third|last|final|top|bottom|middle|central|center|centre|lead|leader|leading|front|opening|closing|head|end|"
    r"start|penultimate|outer|either end|one|two|three|ahead|above|after|before|below|following|next|halfway|midway|behind|"
    r"previous|preceding|adjacent|predecessor|between|flanked|side|left|right)\b|#\d+"
    r"|第[一二三123]|首|末|最后|最前|最上|最下|最底|头[一两]|前两|后两|两端|两头|中间|当中|正中|排头|倒数|底下|尾|开头|末端|"
    r"[上下前后][一面边头]|紧[挨接跟]|之[前后]",
    re.IGNORECASE,
)
STOCK_WORDS = re.compile(
    r"\b(?:stocks?|stocked|restock|availability|available|unavailable|on hand|sold[ -]out|ready to ship|back[ -]?orders?)\b"
    r"|库存|有货|现货|缺货|没货|货源|无货|断货|(?:不用|别|不必|无需)管货",
    re.IGNORECASE,
)
# Evidence of an actual stock release must be local to the stock
# expression. In particular "no more than $50, in stock" cannot qualify.
_STOCK = r"(?:(?:in[ -])?stock|availability)"
_UNAVAILABLE = r"(?:out[ -]of[ -]stock|sold[ -]out|unavailable)"
_MISSING_STOCK = r"(?:没(?:有)?(?:货|库存|现货)|缺货|无货|断货)"
RELEASE = re.compile(
    rf"\b(?:without|skip|drop|remove|ignore|lift|release|disregard|never mind|forget|regardless of|"
    rf"no need (?:to require|for)|stop requiring|(?:do not|don't) (?:filter for|require|"
    rf"keep|use|apply|(?:transfer|carry|bring)(?: over| across)?)) "
    rf"(?:(?:the|that|its|their|any|my|an|on|requiring|previous|old|only|earlier) ){{0,3}}{_STOCK}\b"
    rf"|\b(?:any availability|all stock (?:levels|statuses)|no (?:restriction|requirement|filter) on {_STOCK}"
    rf"|no {_STOCK} (?:filter|condition|requirement|restriction)|even if unavailable|whether sold out or not)\b"
    rf"|\b(?:include|allow|accept|keep including|without excluding) (?:ones that are |those that are )?{_UNAVAILABLE}\b"
    rf"|\b{_UNAVAILABLE} (?:items|listings|options|ones|products) (?:are|remain) (?:fine|okay|allowed|acceptable)\b"
    rf"|\b(?:i|we) can wait if (?:they're|they are|it's|it is|something is) {_UNAVAILABLE}(?=[.,;!]|$)"
    rf"|\b(?:with|leave|keep) (?:the |that |its )?{_STOCK} (?:filter(?:ing)?|requirement|restriction|condition)"
    rf" (?:still )?(?:off|removed|switched off|turned off)\b"
    r"|\b(?:i|we) (?:can|will|am willing to|are willing to) wait for (?:a )?(?:stock|restock)(?=[.,;!]|$)"
    r"|\b(?:i'm|i am|we are|we're) (?:happy|willing) to (?:see|consider|include) "
    r"(?:(?:items|ones|those|pairs|options|pieces|products) (?:that are )?)?(?:unavailable|sold[ -]out|out[ -]of[ -]stock)\b"
    r"|\b(?:stock(?: status| level)?|availability) no longer matters\b"
    r"|\b(?:stock(?: status)?|availability|sold out|back[ -]?orders?) (?:is |are |can be )?"
    r"(?:(?:left |kept )?open|any|fine|okay|optional|unrestricted|anything|irrelevant|doesn't matter|does not matter|not required)\b"
    r"|\b(?:don't|do not) (?:restrict|limit) (?:them|these|(?:the )?results) to (?:available |in[ -])stock\b"
    r"|\beven if (?:(?:they're|they are|it's|it is) )?(?:not in stock|out of stock|sold out)\b"
    rf"|\b(?:don't|do not|no longer) (?:need|require) (?:them|these|those|it|the items|the products) to be (?:in stock|available)(?: anymore)?\b"
    rf"|(?:^|[,;.])\s*(?:dropping|removing|omitting|ignoring|lifting|waiving) (?:the |that |our |my )?{_STOCK} (?:requirement|condition|filter|restriction|rule)(?=[.!;,]|\s*$)"
    rf"|{STOCK_REMOVAL.pattern}"
    r"|(?:撤掉|关掉|取消|去掉|解除)(?:只(?:看|查|要|找)|必须有|需要有|要求有)(?:库存|现货|有货)(?:的)?(?:规定|要求|条件|限制|规则|筛选)?"
    r"|(?:别|不要|不用|不必|无需)(?:再)?(?:强制)?要求(?:有|必须有)?(?:库存|现货|有货)"
    r"|(?:库存|现货|有货)(?:这|那)(?:项|条|个)(?:筛选|条件|限制|要求)?(?:请|麻烦|先|也)?(?:撤掉|关掉|去掉|取消|解除)"
    r"|(?:不限|不要求|不限制|无需|无须|不需要|不必|不用|不管|不带|不看|取消|忽略|去掉|别管|别用|不要沿用|不沿用|不继承|不再沿用)"
    r"(?:再|筛|筛选|限制|要求|管|考虑|看|有|是不是|有没有|是否有){0,3}(?:库存|现货|有货|货源)"
    r"|(?:不要|别)(?:把|将)?(?:库存|现货)(?:条件|要求|限制|筛选)?(?:一起|也|再)?(?:带|沿用|继承)"
    r"|(?:库存|现货|货源|有没有货|有货没货)(?:(?:那|这)?(?:条|项|个)?(?:条件|限制|要求|筛选|状态)?)"
    r"(?:这次|现在|先|都|也|就)?(?:不筛(?:选)?|不设限|不用管|没有限制|不作要求|没要求|不做限制)"
    r"|(?:不管|不论|无论)?(?:有没有货|有货没货|有无现货|有无库存|有货无货)(?:的?(?:选项|款式|商品|产品))?(?:都|也|均)(?:要|能|想|可以)?(?:看看?|查|列|找|搜|显示|展示|接受)"
    r"|(?:库存|现货|货源|有没有货|有货没货)(?:那条|这条|条件|限制|要求|筛选|状态)?(?:这次|现在|先|都|就|也)?"
    r"(?:不限|不要求|不管|没关系|撤|拿掉|去掉|不限制|不要了|取消|不做|不作|随意|无所谓|都行|也可以|放开|不需要|不再)"
    rf"|(?:允许|接受|包括|包含)(?:暂时)?{_MISSING_STOCK}"
    rf"|{_MISSING_STOCK}(?:的?(?:款式?|商品|产品|选项))?(?:的|我|也|都|能|可以){{0,4}}"
    r"(?:可以|也行|接受|要列|列|能看|显示|给我看|想看|无妨|没问题|没关系)"
    r"|(?:现货|库存)(?:这次|现在)?(?:不用|不要|无需|不必)(?:再)?(?:限制|筛选)",
    re.IGNORECASE,
)
HOLD = re.compile(
    r"\b(?:only if|provided that|as long as|on condition|depending on|unless)\b"
    r"|\b(?:can't|cannot|wouldn't|would not|did not|never|don't|do not) (?:actually )?(?:say|mean|think|agree|claim|suggest)\b"
    r"|(?:不要|不能|不想|别|没)(?:再)?(?:说|觉得|以为|假设)(?:我|我们)?"
    r"|(?:前提是|除非|只限于|仅限于|条件是)"
    r"|(?:不能|别|不许|不想|不同意|不要|不打算|没有|没说|不|拒绝|禁止)"
    rf"(?:再|让你|随便|会|能|想|说|要|可以){{0,3}}(?:接受|允许|包含|包括)(?:暂时)?{_MISSING_STOCK}"
    r"|\b(?:not|never|cannot|can't|won't|\w+n't)\b[^.!?;,]{0,28}\b(?:accept|wait for)\b"
    r"|\b(?:might|may|could) (?:want to |decide to )?(?:allow|include|accept|forget|wait for)\b"
    r"|\b(?:decide|check|see|show|ask|note|verify|confirm|tell|say|determine|find out|care|wonder|sure)\b[^.!?;,]{0,25}\bwhether\b"
    r"|\b(?:asked|said|used to|previously|yesterday|suppose|imagine)\b[^.!?;,]{0,22}"
    r"\b(?:accept|wait for|allow|include|forget)\b"
    r"|是否(?:可以|能|要)?(?:接受|允许|包括|包含)|(?:能否|要不要|要是|如果|假如|曾经|之前|上次|原本|原来|原先).{0,6}(?:允许|接受|包含|包括)"
    r"|\b(?:never|don't|do not|cannot|can't|not|didn't|did not)\b[^.!?;,]{0,28}"
    r"\b(?:drop|clear|remove|ignore|lift|release|skip|change|cancel|forget|allow|include|disregard|exclude|omit|leave out|keep out|waive|switch|turn|take|eliminate)\b"
    r"|\b(?:if possible|not sure|uncertain|perhaps|maybe|should (?:we|i)|shall (?:we|i)|unless|undecided)\b"
    r"|(?:别|不要|不能|不想|不许|不准|不允许|不可以|不同意|没有|不用|不必|无需|不需要)[^。，？！]{0,10}(?:去掉|放开|撤|清|取消|删除|丢|忘|动|变|改|忽略|放弃|解除|放宽|关掉)"
    r"|\b(?:never|did not|didn't|haven't|have not) (?:say|said|mean|meant|request|ask|agree|approve)\b"
    r"|\b(?:wonder(?:ing)?|know|ask(?:ing)?|decide[ds]?|deciding|unsure) (?:if|whether)\b"
    r"|\b(?:might|may|could) (?:want to |decide to )?(?:turn|take|switch|drop|lift|remove|skip|ignore|cancel|waive)\b"
    r"|还(?:没(?:有)?(?:确定|决定|想好)|在(?:想|考虑|犹豫))|是否要"
    r"|\b(?:if|whether) (?:i|we|you) (?:can|could|may|should)\b"
    r"|没(?:有)?(?:说|让|同意|要求你|叫)|不确定|要不要|是否应该|也许|或许|可能|要不然|库存不变"
    r"|\b(?:never|don't|do not|can't|cannot|won't|not) (?:go|look|shop|proceed|search) without\b"
    r"|\b(?:never|don't|do not|not|cannot|can't|wouldn't|didn't|did not|won't|couldn't|shouldn't|should not|might|may|could|maybe|if|whether|used to)\b"
    r"[^.!?;,]{0,35}\b(?:accept|include|allow|keep including|(?:with|leave|keep) (?:the |that |its )?(?:in[ -])?(?:stock|availability)|without excluding|can wait)\b"
    r"|(?:不想|不能|别|不要|不同意|不允许|不能让|不愿|不该|没说|不确定|如果|是否|假如|能否|之前|上次|过去|原先)[^。，？！,.;]{0,7}"
    rf"{_MISSING_STOCK}(?:的|也|都|我|能|可以){{0,4}}(?:要列|列|能看|显示|给我看|想看|没问题|可以)",
    re.IGNORECASE,
)
# Only a refusal to transfer stock should veto a proposal to transfer
# it. "Don't remove the stock filter" still permits keeping it.
NO_STOCK_COPY = re.compile(
    r"(?:库存|现货|有货)(?:这|那)?(?:个|条|项)?(?:方面|条件|要求|限制|筛选|设置)?(?:请|就|也|这次)?"
    r"(?:别|不要|不必|不用|无需|不再|不)(?:再|一起|一并)?(?:跟着|跟过去|跟过来|一起带|照搬|一块带|沿用|带过去|带过来|照用|继承|套用|复制)"
    r"|\b(?:don't|do not|never) (?:copy|transfer|carry|bring)(?: over| across)? "
    r"(?:(?:the|its|that|their|my) )?(?:(?:in[ -])?stock|availability)\b",
    re.IGNORECASE,
)
# Treat a refusal to copy a field separately from refusal of a filter
# removal. "Don't carry this over" and "don't remove it" have opposite
# consequences. Both a scope cue and a stock noun must be present.
SKIP_STOCK = re.compile(
    r"\b(?:leave|leaving|left|keep|keeping) out (?:the |that |its |our |my |an )?"
    r"(?:(?:old|previous|earlier|prior) )?(?:(?:in[ -])?stock|availability)"
    r"(?: (?:filter|condition|limit|constraint|restriction|requirement))?\b"
    r"|\b(?:omit|omitting|skip|disregard|waive) (?:the |that |its |an )?(?:(?:in[ -])?stock|availability)\b"
    r"|(?:不要|别|不用|不必|无需|不需要|不想|不)(?:也|再|顺便|连)?(?:把|将|连)?"
    r"(?:原来|之前|原先|先前)?的?(?:那|这)?(?:个|项|条)?(?:现货|库存|有货)(?:方面的?)?"
    r"(?:条件|筛选|限制|要求|设置)?(?:也|再|跟着|一起|一并)?(?:搬|移|抄|带|转|复制|套用|沿用|延续|保留|继承|照搬)"
    r"|(?:不用|不必|不需要|无需|不要|别)(?:再)?管货(?=了|[。，,.;！!]|$)"
    r"|(?:不用|不必|不需要|无需|不要|别)(?:一并|一起|再)?(?:沿用|带|搬|转|照搬|保留|套用|复制|继承|连带)"
    r"(?:上|过来|过去)?(?:原来|之前|原先|先前)?的?(?:这|那)?(?:个|条|项)?(?:现货|库存|有货)"
    r"(?:条件|筛选|限制|要求|设置)?",
    re.IGNORECASE,
)
RETAIN_STOCK = re.compile(
    r"\b(?:keep|include|retain|maintain|preserve) (?:the |its |that |my )?(?:(?:in[ -])?stock|availability) "
    r"(?:restriction|condition|requirement|filter)\b"
    r"|(?:保留|沿用|带上)(?:原来|之前|刚才)?的?(?:现货|库存|有货)(?:条件|限制|要求|筛选)"
    r"|(?:必须|一定|仅|只)(?:要|让|想|有|看|给我|显示|选|查|列){0,3}(?:库存|现货|有货)",
    re.IGNORECASE,
)
# Keep a refusal scoped to its own, explicitly named field. Never
# remove a free-standing refusal or one that also names stock.
KEEP_OTHER = re.compile(
    r"(?:^|(?<=[,，。.;；]))\s*(?:(?:这个|这项|原来的)?(?:价钱|价格|预算|限价|上限|颜色|品牌)"
    r"(?:这条|那条|这项|要求|限制|条件)?(?:先|就)?(?:别|不要|不用|不必)(?:再)?(?:动|改动|改|变|调整)"
    r"|(?:别|不要|不用|不必)(?:再)?(?:动|改|调整)(?:原来的|我的)?(?:价格|价钱|预算|限价)(?:上限|限制|条件)?"
    r"|(?:don't|do not) (?:change|touch|alter|remove|drop) (?:the |my |our )?"
    r"(?:budget|price (?:limit|cap)|colou?r|brand)(?: filter)?)\s*(?=$|[,，。.;；])",
    re.IGNORECASE,
)
QUESTION = re.compile(
    r"(?:^|[.!?。？！])\s*(?:(?:can|could|would|may) (?:you|we|i) (?:please )?)?"
    r"(?:drop|remove|lift|cancel|skip|ignore|release|forget|change|alter|relax)\b[^.!?;]*\?"
    r"|(?:去掉|放开|撤|取消|删除|改|变)[^。，？！]{0,7}(?:库存|现货)[^。，？！]{0,8}(?:[？?]|吗|么)"
    r"|(?:能否|能不能|可不可以|可以)(?:帮我)?(?:去掉|放开|撤|取消|删除)"
    r"|(?:库存|现货)(?:要求|限制|筛选)?.{0,6}(?:去掉|放开|撤|取消|删除).{0,5}(?:吗|[？?])",
    re.IGNORECASE,
)


# In a request to see a named product, a trailing "even if sold
# out" can be a condition on the search. A question about changing
# the restriction itself is not permission to do so.
SHOPPING_QUESTION = re.compile(
    r"\s*(?:can|could|would|may) (?:i|we|you) (?:please )?(?:see|show|find|list|browse|look for|get(?: a list of)?)\b"
    r"[^?,!;]+(?:,\s*|\s+)",
    re.IGNORECASE,
)


# A description of a previous list cannot grant a new permission.
# Resolve this only against an explicitly released setting on that list.
OPEN_HISTORY = re.compile(
    rf"\b(?:that|which) (?:also )?(?:included|allowed|accepted) {_UNAVAILABLE} (?:products|items|listings|options|ones|results)\b"
    r"|(?:之前|先前|上次|那时|当时)(?:没(?:有)?|未)(?:加上?|设置?|带上?|限定)(?:现货|库存)(?:要求|筛选|条件|限制)"
    r"|(?:刚才?|之前|先前|上次|那时|当时)(?:放开|取消|去掉|解除)(?:了)?(?:现货|库存)(?:要求|筛选|条件|限制)?的(?=这|那|一)",
    re.IGNORECASE,
)


def prior_release(req):
    match = OPEN_HISTORY.search(req.raw)
    if not match:
        return False
    other = req.raw[: match.start()] + " " + req.raw[match.end() :]
    return not (
        STOCK_WORDS.search(other)
        or HOLD.search(other)
        or re.search(
            r"[?？]|别|不要|不想|否认|从没|并非|\b(?:not|never|instead|except)\b", other, re.IGNORECASE
        )
    )


def availability(req, value):
    """Validate a proposed stock edit independently of category and price."""
    if value not in {"release", "require"} or not STOCK_WORDS.search(req.raw) or prior_release(req):
        return req
    raw = req.raw.replace("’", "'")
    if stock_reservation(raw) or HOLD.search(KEEP_OTHER.sub(" ", raw)) or QUESTION.search(raw):
        return req
    concession = STOCK_CONCESSION.search(raw)
    skipped = SKIP_STOCK.search(raw)
    # A postposed refusal to copy stock needs an explicit destination.
    if req.changes.subcategories and not skipped:
        skipped = NO_STOCK_COPY.search(raw)
    # Check the explicit veto on copying a field first. A separate
    # concession may then corroborate the veto without conflicting with it.
    permission = skipped or concession or RELEASE.search(raw)
    if skipped and re.search(
        r"(?:不能|不应该|不允许|不同意|不许|别|不要)\s*(?:放宽|去掉|取消|忽略|不限制|不要求)", raw
    ):
        return req
    if permission and re.search(
        r"(?:不想|不该|不能|不可(?:以)?|不是|不要|不许|不允许|不准|不同意|别|拒绝|禁止|不支持|能不能|可不可以)"
        r"(?:再|随意|随便|说|让你|直接|就)?\s*$"
        r"|\b(?:not|never|cannot|can't|don't|didn't|do not|did not) (?:want (?:you )?to )?$",
        raw[: permission.start()],
        re.IGNORECASE,
    ):
        return req
    if permission and re.search(
        r"[？?]|(?:吗|么)(?:[。！]|$)", re.split(r"[.。]", raw[permission.end() :], maxsplit=1)[0]
    ):
        search_condition = (
            value == "release"
            and req.changes.subcategories
            and not req.changes.in_stock
            and (
                permission[0].lower().startswith(("even if ", "without "))
                and raw[: permission.start()].rstrip().endswith(",")
                or permission[0].lower().startswith("with ")
                and permission[0].lower().endswith((" off", " removed"))
            )
            and SHOPPING_QUESTION.fullmatch(raw[: permission.start()])
            and raw[permission.end() :].strip() == "?"
        )
        if not search_condition:
            return req
    if permission:
        # A separate positive requirement contradicts a proposed release.
        # Do not count the words within the permission itself twice.
        remainder = raw[: permission.start()] + " " + raw[permission.end() :]
        if (
            re.match(
                r"\s*(?:不|别|没必要|去掉|排除|过滤|跳过|剔除|"
                r"(?:[a-z-]+ ){0,2}(?:excluded|removed|filtered|left out|hidden|omitted|rejected)\b)",
                raw[permission.end() :],
                re.IGNORECASE,
            )
            or (concession and req.changes.in_stock)
            or RETAIN_STOCK.search(remainder)
            or (STOCK_REMOVAL.search(raw) and STOCK_WORDS.search(remainder))
            or (skipped and STOCK_WORDS.search(RELEASE.sub(" ", remainder)))
        ):
            return req
    if value == "release":
        if not permission:
            return req
        return replace(req, clear=req.clear | {"stock"}, changes=replace(req.changes, in_stock=False))
    if (
        "stock" in req.clear
        or permission
        or re.search(
            r"\b(?:do not|don't|never) (?:require|restrict|limit|filter)\b|不(?:用|必|要|要求|需要)(?:再)?(?:有|限|筛|管)(?:库存|现货)",
            raw,
            re.IGNORECASE,
        )
    ):
        return req
    return replace(req, changes=replace(req.changes, in_stock=True))


INDEX = {"first": 1, "second": 2, "third": 3}


def coordinates(anchors, count):
    relative = {"middle": count // 2 + 1 if count % 2 else 0, "last": count, "penultimate": count - 1}
    values = [relative.get(a, a) for a in anchors]
    if any(i < 1 or i > count for i in values) or len(values) != len(set(values)):
        return []
    return values


def accept(anchors, raw, literal, count, *, focus=None):
    """Only complete a missing reference. Never replace an explicit selection."""
    if not anchors:
        return []
    result = coordinates(anchors, count)
    if not result or len(literal) > len(result) or vetoed_selection(raw, result, count):
        return []
    # Relative references to the item in focus require that exact
    # record on this page. Do not reuse it on a subsequent page.
    adjacent = re.search(
        r"\b(?:the )?(?:two|2) (?:items |entries |cards |options )?(?:just |immediately )?"
        r"(above|before|after|below) (?:it|that(?: entry| one| card| item| option)?)\b",
        raw,
        re.IGNORECASE,
    )
    if adjacent:
        if not focus or literal or not 1 <= focus <= count:
            return []
        pivot = focus - 2 if adjacent[1].casefold() in {"above", "before"} else focus + 1
        return result if result == [pivot, pivot + 1] else []
    if len(result) == len(literal):
        return result if result == literal else []
    if literal and literal[0] not in result:
        return []
    # A pronoun after an ordinal and the destination of a page turn
    # are not additional cards ("second one on the following page").
    evidence = re.sub(
        r"\b(first|second|third|last|middle|final) one\b"
        r"|\b(?:(?:previous|next|following|first|second|third|last) (?:page|batch|screen)|between)\b"
        r"|\b(?:side[ -]by[ -]side|head[ -]to[ -]head|one another|each other)\b"
        r"|\b(?:one (?:more )?(?:page|batch|screen)|(?:page|batch|screen) (?:after|before)(?: this one)?)\b"
        r"|\b(?:(?:these|those|the) (?:same )?two|(?:the|this|that) one)\b"
        r"|[上下前后]一(?:页|批|组)|第[一二三123](?:页|轮|批|组|次|回)",
        lambda m: m[1] or " ",
        raw,
        flags=re.IGNORECASE,
    )
    # A single item flanked by the other two is the unique middle
    # card on a three-item page. No such address exists on a pair.
    if re.search(
        r"\bbetween (?:the |those )?(?:others|other two|two others)\b|夹在另外两", raw, re.IGNORECASE
    ):
        return result if count == 3 and list(anchors) == ["middle"] else []
    if len(CARD_WORDS.findall(evidence)) < len(result) and not (
        len(result) == 2
        and re.search(
            r"\b(?:outer|ends|(?:upper|lower) pair|pair at (?:the )?(?:top|bottom))\b"
            r"|[前后头]两|首尾|两头|两端|(?:靠?[上下底][头面边方]?)(?:那|这|的)?两(?=[款件只条副个对种双位项样])",
            raw,
            re.IGNORECASE,
        )
    ):
        return []
    return result


# A role is evidence about a specific, executable object. Use existing
# action scores for anything outside that domain (bundles, confirmations,
# focus-relative edits, numbered searches and unparsed prices).
LIMIT = re.compile(
    r"\b(?:allowance|allocation|cap|ceiling|budget|price|cost|limit|maximum|cutoff|threshold|spending|amount)\b"
    r"|预算|上限|限额|限价|价格?|价位|花费|金额|额度|花销",
    re.IGNORECASE,
)
INSPECTIONS = {"price", "rating", "compare", "details", "unsure"}


def mean_features(vectors):
    """The frozen readout alternates final-token and mean pooling for three layers."""
    import numpy as np

    # Match the unit length of a full six-block feature vector.
    return vectors.reshape(len(vectors), 6, -1)[:, 1::2].reshape(len(vectors), -1) * np.sqrt(np.float32(2))


def description_evidence(req):
    """A stated amount and stock flag belong to a new description if chosen.

    No other hard slot may be rewritten, and the amount or stock condition
    alone cannot authorize a switch. The raw Chinese description sometimes
    disappears when translating literal fields to the search language.
    """
    from .constraints import Constraints
    from .dialogue import without
    from .shopping_language import has_description

    if req.refs or req.carry or req.clear or req.invalid_budget or req.missing_topic:
        return False
    if req.changes == Constraints():
        return True
    remainder = without(without(req.changes, "budget"), "stock")
    return remainder == Constraints() and bool(req.topic or has_description(req.raw))


def corroborate_description(scores, joint, attributes):
    """Combine category predictions without averaging unrelated alternatives.

    Description training includes both purchases and continuations.
    Use that broader model as an anchor. Pool scores only for readouts
    that favor the same category. A particularly clear physical feature
    can also resolve a close call between two broader categories.
    """
    main, gap = winner(joint)
    detail, strength = winner(attributes)
    scores["attribute_category"] = detail
    purpose = scores["purpose"]
    use, _ = winner(purpose)
    if main == detail:
        scores["attribute_support"] = True
        joint = {k: (2 * v + attributes[k]) / 3 for k, v in joint.items()}
    elif detail == use:
        # The shape and the intended use independently favor a different
        # product. Preserve the broader description unless their pooled
        # evidence also resolves the conflict against its nearest rival.
        pooled = {k: (2 * v + attributes[k] + purpose[k]) / 4 for k, v in joint.items()}
        choice, lead = winner(pooled)
        if choice == detail and lead >= 0.025:
            scores["attribute_support"] = True
            joint = pooled
    elif gap < 0.05 and attributes[detail] >= 0.25 and strength > (0.20 if main == use else 0.10):
        joint = attributes
    return joint


def priced_description(scores, relation, reading, margin):
    """Corroborate a new purchase when an amount makes it look like an edit."""
    if (
        not relation
        or not reading
        or "described_article" not in scores
        or not scores.get("single_list")
        or relation.binding.label != "new"
        or relation.binding.margin < margin
        or reading.location.label not in {"search", "separate"}
    ):
        return
    category, gap = winner(scores["described_article"])
    if gap >= 0.10 and (scores.get("attribute_support") or category == winner(scores["purpose"])[0]):
        scores["fresh_price"] = True


def description_agreement(scores):
    """Require corroboration from intent, shape and category predictions.

    The attribute request classifier also saw continuations. The category
    scores can support its switch vote but never supply one on their own.
    """
    if not scores.get("attribute_request") or not scores.get("conditional_article"):
        return False, False
    conditional, gap = winner(scores["conditional_article"])
    primary, use = scores["described_article"], scores["purpose"]
    if gap < 0.025 or scores["conditional_article"][conditional] < 0.20:
        return False, False
    # On a broad description, a majority can resolve an apparent
    # comparison. Overriding a negative broad switch score requires
    # unanimity across all four description classifiers and a separate
    # prediction that just one list is wanted.
    agreement = sum(
        name == conditional
        for name in (winner(primary)[0], winner(use)[0], scores.get("attribute_category"))
    )
    confirmed = agreement >= 2 or (
        scores.get("attribute_category") == conditional
        and scores.get("article")
        and max(scores["article"], key=scores["article"].get) == conditional
    )
    unanimous = (
        agreement == 3
        and scores.get("single_list")
        and gap >= 0.10
        and min(winner(primary)[1], winner(use)[1]) >= 0.10
    )
    return bool(confirmed), bool(unanimous)


def described_product(scores, req, state, goal):
    """A high category score alone is meaningless on a page command or a follow-up."""
    # Two independent predictions that the amount belongs to a separate
    # list can resolve an uncertain description vote. Keep a strong vote
    # for continuing the search, and still require a supported product.
    if "described_article" not in scores or "purpose" not in scores:
        return ""
    confirmed, unanimous = description_agreement(scores)
    fresh_price = scores.get("fresh_price", False)
    supported = scores.get("attribute_support", False)
    switch_gap = 0.025 if supported else 0.05 if fresh_price else 0.10
    if (
        (not unanimous and scores.get("new_product", 0) < (0.25 if fresh_price else 0.50))
        or not (
            goal in {"list", "details", "unsure", "price", "rating"}
            or goal in {"bundle", "compare"}
            and scores.get("single_list")
            or goal == "compare"
            and (supported or confirmed)
            and scores.get("new_product", 0) >= 0.9
            and not req.refs
        )
        or state.bundle
        or state.pending
        or state.continuation
        or state.budget_pending
        or (state.search and state.search.mode != "text")
        or not description_evidence(req)
        or scores.get("history_ordinal")
    ):
        return ""
    # The conditional classifier only learns to distinguish products.
    # It cannot trigger a switch on its own. A close call still needs
    # an agreeing readout trained on another set of descriptions.
    if conditional := scores.get("conditional_article"):
        product, lead = winner(conditional)
        described, description_lead = winner(scores["described_article"])
        agrees = product in {
            winner(scores["purpose"])[0],
            described,
            scores.get("attribute_category"),
        }
        if product in state.topic_filters.subcategories and lead >= 0.025:
            return ""
        if (
            lead >= (0.025 if agrees else 0.05)
            and conditional[product] >= (0.15 if agrees else 0.2)
            # The switch probability estimates whether to start a new
            # search. It does not make a lone product prediction more
            # reliable than two agreeing classifiers with a larger lead.
            and (agrees or (scores["new_product"] >= 0.8 and (not supported or lead > description_lead)))
        ):
            return product
    # The description classifier was also trained on continuations and
    # prices. Use it for the category, and let the purpose classifier
    # corroborate the choice. A conflict must not let two older readouts
    # silently pick a different item by averaging away this prediction.
    joint = scores["described_article"]
    purpose = scores["purpose"]
    name, gap = winner(joint)
    confidence = joint[name]
    if name == max(purpose, key=purpose.get):
        pooled = {key: (2 * value + purpose[key]) / 3 for key, value in joint.items()}
        name, gap = winner(pooled)
        confidence = pooled[name]
    elif (not supported and scores["new_product"] < 0.65) or (state.search and gap < switch_gap):
        # When categories disagree the description classifier must
        # favor a new product on its own. Evidence about a fresh amount
        # can reduce but never remove the extra margin for a switch.
        return ""
    # Ridge magnitudes differ by category. Two agreeing classifiers and
    # a clear lead can support a less common label with a smaller score.
    agreement = supported or name == max(purpose, key=purpose.get)
    threshold = 0.15 if agreement and gap >= 0.05 and scores["new_product"] >= 0.80 else 0.20
    if confidence < threshold or gap < 0.025 or name in state.topic_filters.subcategories:
        return ""
    return name


def uncertain_priority(independent, contextual):
    """Use the short prompt to disambiguate two competing goals in the session prediction."""
    # Compare ranks within each head. The first predicts one-hot targets
    # by regression and the second emits logits on a different scale.
    choices = sorted(contextual, key=contextual.get, reverse=True)
    if (
        len(choices) < 2
        or choices[0] not in {"price", "rating"}
        or choices[1] != "unsure"
        or contextual["unsure"] <= 0
    ):
        return False
    decision, lead = winner(independent)
    return decision == "unsure" and independent[decision] >= 0.5 and lead >= 0.25


def promote(options, label, confidence):
    """Give the learned alternative a lead without removing other legal decodings."""
    other = max((v for k, v in options.items() if k != label), default=0)
    options[label] = max(options.get(label, other), other + confidence)


def may_copy_stock(req):
    """A proposed transfer still needs permission on this exact request."""
    return (
        "stock" not in req.clear
        and not STOCK_CONCESSION.search(req.raw)
        and not NO_STOCK_COPY.search(req.raw)
        and availability(req, "release") == req
    )


def search_roles(scores, reading, names, req, saved, margin):
    """Translate an owner and a target into a proposed transfer, never a price."""
    location, lead = reading.location
    slots = req.changes
    # The contextual source head can corroborate a weak reference to
    # this category's own amount. Do not use it to invent a missing record
    # or to resolve an ambiguous transfer between two named categories.
    source = scores.get("source", {})
    if (
        saved
        and location == "own_price"
        and len(names) == 1
        and margin / 2 <= lead < margin
        and len(source) >= 2
        and max(scores["treatment"], key=scores["treatment"].get).startswith("carry_")
        and reading.goal.label == "list"
        and reading.goal.margin >= margin
    ):
        owner, confidence = winner(source)
        if owner == "saved" and confidence >= 2 * margin:
            lead += confidence
    if lead < margin or slots.excluded_subcategories or "budget" in req.clear:
        return
    priced = slots.min_price is not None or slots.max_price is not None
    if location == "search":
        # An explicit new product and amount can contradict an otherwise
        # plausible return to a missing topic. Require independent support
        # for a new search and for a list, with no transfer or history address.
        if (
            priced
            and len(names) == 1
            and not saved
            and not req.carry
            and not req.refs
            and not scores.get("history_ordinal")
            and reading.goal.label == "list"
            and min(lead, reading.goal.margin) >= 2 * margin
            and max(scores["route"], key=scores["route"].get) == "new"
            and max(scores["treatment"], key=scores["treatment"].get) == "recall"
        ):
            promote(scores["treatment"], "literal", lead)
        # A new set of prices and filters does not erase a previous
        # decision on this product type. A model-selected reset still does.
        if (
            priced
            and saved
            and not req.carry
            and not req.resets_session
            and reading.goal.label == "list"
            and reading.goal.margin >= margin
            and max(scores["route"], key=scores["route"].get) == "new"
            and max(scores["treatment"], key=scores["treatment"].get) == "literal"
        ):
            promote(scores["treatment"], "criteria_only", lead)
        return
    if location == "restore" and len(names) == 1 and (saved or lead >= 2 * margin):
        # A named revision retains the other hard constraints and both
        # criteria only when the model selected an existing saved search.
        if priced and (not saved or lead < 2 * margin):
            return
        if req.carry and not req.keeps_all_filters and req.carry - {"stock", "budget"}:
            return
        promote(scores["route"], "new", lead)
        promote(scores["treatment"], "recall", lead)
        scores.pop("source", None)
        return
    if priced or req.carry - {"budget", "stock"} or not ("budget" in req.carry or LIMIT.search(req.raw)):
        return
    existing = max(scores["treatment"], key=scores["treatment"].get)
    if location in {"first_price", "last_price"} and len(names) == 2:
        # Another category can date a saved search. A close owner vote
        # alone must not replace a confident contextual recall.
        if (
            existing == "recall"
            and not req.carry
            and lead < 2 * margin
            and winner(scores["treatment"])[1] >= 2 * lead
        ):
            return
        # The model predicts the owner. The other mention is the destination.
        target = "last" if location == "first_price" else "first"
        # Combine the two learned scores on the existing direction scale.
        # The independent vote can resolve a tie without overriding a
        # much stronger reading of the same two mentions.
        conditional = reading.direction.margin if reading.direction.label == location else lead
        scores["target"][target] += DIRECTION_SCALE * conditional
        scores.pop("source", None)
    elif location in {"active_price", "own_price"} and len(names) == 1:
        # Keep explicit, unavailable owners: bind_topic must ask about them.
        previous = scores.get("source", {})
        saved_source = location == "own_price"
        # Both classifiers can observe a budget transfer even on
        # the first category change. A saved price is still a valid
        # prediction when the requested entry is missing. Binding it
        # then prompts for clarification instead of guessing a value.
        owner, other = ("saved", "current") if saved_source else ("current", "saved")
        if (
            existing == "carry_budget"
            and {owner, other} <= previous.keys()
            and previous[other] - previous[owner] >= lead
        ):
            return
        if saved:
            # A mention of a prior price may identify the entire search.
            # Do not narrow the recall on weak evidence alone.
            origin = winner(previous) if len(previous) > 1 else ("", 0)
            if (
                existing == "recall"
                and saved_source
                and (
                    origin[0] == "recall"
                    and origin[1] >= 2 * lead
                    or lead < 2 * margin
                    and reading.stock.label == "other"
                    and not req.carry
                    and not req.clear
                )
            ):
                return
            if not saved_source and (
                previous.get("saved", 0) - previous.get("current", 0) >= 2 * lead
                or scores["treatment"].get("recall", 0) - scores["treatment"].get("carry_budget", 0)
                >= 2 * lead
            ):
                return
        scores["source"] = {"saved": lead if saved_source else 0, "current": 0 if saved_source else lead}
    else:
        return
    # Permission to remove a stock condition cannot serve as evidence
    # for keeping it. A veto never clears a filter on the source topic.
    named_stock = bool(STOCK_WORDS.search(req.raw)) and may_copy_stock(req)
    keep_stock = named_stock and (
        (reading.stock.label == "keep" and reading.stock.margin >= margin)
        or (reading.stock.margin < margin and existing in {"carry_stock", "carry_budget_stock"})
    )
    if "stock" in req.carry and may_copy_stock(req):
        keep_stock = True
    promote(scores["route"], "new", lead)
    promote(scores["treatment"], "carry_budget_stock" if keep_stock else "carry_budget", lead)


def transfer_candidates(scores, req, vocabulary):
    """Only two distinct names on a predicted transfer can compete for the recipient."""
    treatment = max(scores["treatment"], key=scores["treatment"].get)
    if (
        treatment not in {"carry_budget", "carry_budget_stock"}
        or max(scores["route"], key=scores["route"].get) != "new"
        or req.invalid_budget
        or req.changes.excluded_subcategories
        or req.changes.min_price is not None
        or req.changes.max_price is not None
        or "budget" in req.clear
        or req.carry - {"budget", "stock"}
        or not {"first", "last"} <= scores.get("target", {}).keys()
    ):
        return ()
    names = vocabulary.topic_order(req.text, req.changes.subcategories)
    return names if len(names) == len(set(names)) == 2 else ()


def rank_recipient(scores, local, margin):
    """Compare both mentions with shared weights. Do not choose a different operation."""
    if local is None:
        return
    alternatives = dict(zip(("first", "last"), local[:, 0].tolist(), strict=True))
    name, lead = winner(alternatives)
    if lead >= margin:
        # The two mention scores are already on the scale of the
        # contextual target logits (mean absolute gaps 26 and 23).
        scores["target"][name] += lead


def selectors(reading, margin):
    result = []
    for vote in (reading.left, reading.right):
        if vote.margin < margin or vote.label == "other":
            return ()
        if vote.label != "none":
            result.append(INDEX.get(vote.label, vote.label))
    return tuple(result)


# A separate clause is allowed only when it has its own product and
# amount. Never drop money, availability, brand, exclusion or a direct
# color requirement in the first sentence.
DIRECT = re.compile(
    r"\b(?:only|must|choose|exclude|include|without|except|prefer|need|want|looking|require|buy|find|"
    r"search|avoid|match|wear only|show|give|please|same|order|keep|filter|budget|colou?r|limit|either)\b"
    r"|想要|想买|买|搜|查找|请|只|选|限|希望|预算|必须|别|不要|想找|想看|同色|颜色|喜欢|更爱|偏好|要求|保持|排除",
    re.IGNORECASE,
)


def target_clause(req, vocabulary):
    """Validate the final sentence selected by the model, preserving all other fields."""
    from .shopping_language import Request

    full = req.changes
    if (
        req.invalid_budget
        or req.clear
        or req.carry
        or req.refs
        or req.alternative
        or full.excluded_colors
        or full.excluded_subcategories
        or full.excluded_brands
        or full.max_price is None
        or not (full.colors or len(full.subcategories) > 1)
    ):
        return None
    sentences = re.split(r"(?<!\d)[.!?。？！]\s*", req.raw.strip().rstrip(".!?。？！"))
    if len(sentences) != 2 or not all(sentences):
        return None
    intro, raw = sentences
    if DIRECT.search(intro) or STOCK_WORDS.search(intro) or len(intro) < 6 or re.search(r"\d|\$", intro):
        return None
    tail = Request.parse(raw, vocabulary, 0, interpret=False)
    fields = tail.changes
    if (
        tail.clear
        or tail.carry
        or tail.invalid_budget
        or tail.alternative
        or tail.refs
        or len(fields.subcategories) != 1
        or not fields.subcategories <= full.subcategories
        or not fields.colors <= full.colors
        or replace(full, colors=fields.colors, subcategories=fields.subcategories) != fields
        or full == fields
    ):
        return None
    return replace(req, query=tail.query, topic=tail.topic, changes=fields)


def page_route(scores, reading, context, req, anchors, margin):
    """Resolve competing model votes for an inspection on this page or the next one."""
    location, lead = reading.location
    goal, gap = reading.goal
    if lead < margin or (goal != "list" and not (req.refs or CARD_WORDS.search(req.raw))):
        return

    route = "current" if location == "visible" else "next"
    routes = scores["route"]
    primary, strength = winner(routes)
    # A lone reference is compatible with either page. Override a
    # confident prediction only when the model independently grounds
    # the same item and strongly prefers a different page.
    if (
        goal == "details"
        and primary in {"current", "next"}
        and strength >= margin
        and not (
            lead >= 2 * strength
            and gap >= 2 * margin
            and len(anchors) == 1
            and coordinates(anchors, context.size if route == "current" else 3) == req.refs
        )
    ):
        return

    main = max(scores["goal"], key=scores["goal"].get)
    remembered = {"initial": context.original or context.criterion, "prior": context.criterion}.get(goal)
    bound = (
        goal in {"price", "rating", "details", "compare", "initial", "prior"}
        and gap >= (margin if remembered and remembered == main else 2 * margin)
        and len(anchors) == (1 if goal == "details" else 2)
        and bool(accept(anchors, req.raw, req.refs, context.size if route == "current" else 3))
    )
    # On a page we have already delivered, "new page" alone does not
    # distinguish that page from a further advance. Resolve close calls
    # with the contextual prediction, which saw that the page was loaded.
    if (
        context.paged
        and primary == "current"
        and route == "next"
        and goal != "list"
        and strength >= margin
        and lead < strength + margin
    ):
        return
    # Two independently identified cards and a clear request to use
    # the visible page deserve as much weight as a selection. An
    # advance for a plain comparison still needs stronger page evidence.
    selection = goal in {"price", "rating", "initial", "prior"}
    weight = 4 if selection or route == "current" else 2
    if (bound and strength < weight * lead) or primary not in {"current", "next"}:
        promote(routes, route, lead)
    else:
        routes[route] += lead
    promote(scores["treatment"], "literal", lead)


def combine(scores, reading, context, req, vocabulary, *, margin):
    """Resolve the model's references against the supplied conversation snapshot."""
    from .constraints import Constraints

    location, lead = reading.location
    goal, gap = reading.goal
    main = max(scores["goal"], key=scores["goal"].get)
    # This role classifier reads the request independently of the
    # contextual goal. A single-item description can beat a spurious
    # bundle or comparison only if this model also asks for a list.
    if goal == "list" and gap >= margin and "new_product" in scores:
        scores["single_list"] = True
    if (
        main not in {*INSPECTIONS, "list", "more"}
        or location == "other"
        or req.invalid_budget
        or context.waiting
    ):
        return
    if location not in {"next", "visible"}:
        stock = reading.stock
        # Only a proposed release that also passes explicit, local
        # permission checks can use a smaller classification margin.
        threshold = margin / 2 if stock.label == "release" else margin
        if stock.margin >= threshold and availability(req, stock.label) != req:
            scores["availability"] = stock.label
    if location == "separate":
        if (
            goal == "list"
            and lead >= margin
            and gap >= 2 * margin
            and main == "list"
            and max(scores["route"], key=scores["route"].get) == "new"
            and target_clause(req, vocabulary) is not None
        ):
            promote(scores["treatment"], "target_clause", lead)
        return
    anchors = selectors(reading, margin)
    # A numbered query has its own address space. A single ordinal
    # cannot identify both a search and a displayed product. For a
    # detail view the model must identify that one numeral as a card.
    if scores.get("history_ordinal"):
        from .ordinal import mentions

        pair = (
            len(req.refs) == 2 and min(lead, gap, reading.left.margin, reading.right.margin) >= 2 * margin
        )
        single = (
            goal == "details"
            and len(req.refs) == 1
            and len(mentions(req.raw)) == 1
            and lead >= margin
            and min(gap, reading.left.margin) >= 2 * margin
            and not req.changes.subcategories
            and context.size
        )
        if not (
            location == "visible" and (single or pair) and coordinates(anchors, context.size) == req.refs
        ):
            return
    names = vocabulary.topic_order(req.text, req.changes.subcategories)
    active = context.filters.subcategories
    unchanged = (
        context.size
        and not req.carry
        and not req.clear
        and req.on_page(context.filters).changes in (Constraints(), Constraints(subcategories=active))
    )
    prior, initial = context.criterion, context.original
    if location in {"next", "visible"}:
        if not unchanged or (location == "visible" and goal == "list"):
            return
        page_route(scores, reading, context, req, anchors, margin)
    else:
        if len(names) > 2 or not names and not active:
            return
        saved = {k: (first, last) for k, first, last in context.topics}
        target = names[0] if len(names) == 1 else ""
        returning = not active or not target or not req.names_active_topic(target, active)
        if returning:
            search_roles(scores, reading, names, req, target in saved, margin)
            if location in {"restore", "own_price"}:
                initial, prior = saved.get(target, ("", ""))
    if goal == "list":
        if gap >= margin and not req.refs and main in {"details", "compare", "unsure", "list", "more"}:
            promote(scores["goal"], "list", gap)
        return
    if location not in {"next", "visible", "restore", "own_price"} or goal == "other":
        return
    # A title can refer to an earlier choice. The criterion belongs to
    # the selected topic, irrespective of which search was seen last.
    action = {"prior": prior or "unsure", "initial": initial or prior or "unsure"}.get(goal, goal)
    if (
        location == "visible"
        and not req.refs
        and anchors
        and context.compared
        and len(scores["scope"]) >= 2
    ):
        scope, confidence = winner(scores["scope"])
        if scope == "pair" and confidence > max(reading.left.margin, reading.right.margin):
            # A contextual comparison can contain two numbers ("of
            # the two, pick one") without identifying two page positions.
            anchors = ()
    if anchors:
        scores["anchors"] = anchors
    if gap < margin or (
        not req.refs
        and (
            len(anchors) != (1 if action == "details" else 2)
            or not accept(anchors, req.raw, [], context.size if location == "visible" else 3)
        )
    ):
        return
    goals = scores["goal"]
    same_criteria = (
        location in {"next", "visible"} and main in {"price", "rating"} and action in {"price", "rating"}
    )
    if goal in {"initial", "prior"} and action == "unsure" and location == "visible" and gap < 2 * margin:
        # A weak allusion to an unavailable earlier choice may accompany
        # an explicit criterion. Keep both candidates on the current page.
        goals["unsure"] += gap
    elif goal in {"initial", "prior"} and lead >= margin and not same_criteria:
        # After the predicted address changes, a literal score computed
        # using a different topic's priorities cannot resolve a reference.
        promote(goals, action, gap)
    elif action in goals and main in INSPECTIONS and main != "unsure":
        goals[action] += gap
    else:
        promote(goals, action, gap)
    if (
        location == "visible"
        and goal in {"price", "rating"}
        and gap >= 2 * margin
        and lead >= margin
        and main == goal
        and (req.refs or anchors)
    ):
        # Two independent readings of the page agree on the criterion.
        scores["stated_preference"] = goal
    if action in {"price", "rating"} and reading.before.margin >= margin:
        step = {"compare": "yes", "direct": "no"}.get(reading.before.label)
        if step:
            scores["comparison"][step] += reading.before.margin
