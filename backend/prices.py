"""Shared price operators. Resolve negation before tokenizing articles or translating Chinese."""

from __future__ import annotations

import re
from decimal import Decimal

AMOUNT = r"\$?\s*(\d+(?:\.\d+)?)"
# Apply the same interpretation to exact token offsets and to the
# normalized request. Preserve an ordinary hat or a garment.
_CAP_VERB = r"\bcap (?:(?:the|our|my) (?:cost|price|spending)|spending)"
PRICE_NOUN = re.compile(
    r"\b(?:(?:price|spending|budget) (?:cap|ceiling|limit|restriction|constraint)"
    rf"|cap on (?:cost|price|spending)|{_CAP_VERB}(?= (?:of|for|on|at|to) )"
    r"|(?:(?:their|its) (?:own )?|(?:apply|use|borrow|carry over|within|under) (?:the |my |that )?)"
    r"(?:adjusted|revised|updated|lowered|reduced|raised) cap"
    r"|(?:(?:my|the|our) new|revised|previous|earlier|old|updated) cap(?= (?:for|on) (?!\$|usd|\d))"
    r"|(?:new )?cap(?= of (?:strictly )?(?:under|below|at most|less than|up to) (?:\$|usd|\d))"
    r"|top end(?= (?:up |down )?to (?:strictly |at |less |more |under |over |\$|usd|\d))"
    r"|top price|top(?= out at (?:\$|usd|\d)))\b",
    re.IGNORECASE,
)
PRICE_REFERENCE = re.compile(
    r"\b(?:price|pricing|budget|cost|spending|ceiling|allowance|allocation|(?:previous|revised|old|current|reduced|updated|adjusted|raised|lowered) (?:limit|maximum|cap))\b"
    r"|\b(?:the|this|that|same|previous|current|revised|updated) amount (?:for|on|from|set aside|i set|we set)\b"
    r"|\b(?:borrow|copy|transfer|reuse|apply|carry over) (?:the|this|that|our|my) (?:figure|amount|cutoff|price point)\b"
    r"|价格|价位|价钱|预算|花费|限价|最高价|最低价|金额上限|金额限制|限额|钱数",
    re.IGNORECASE,
)
_RANGE = re.compile(
    r"(?<![a-z0-9#.$])(?:from\s+|make it\s+|预算\s*)?\$?\s*(\d+(?:\.\d+)?)"
    r"\s*(?:美元|美金|元)?\s*(?:to\s+|[-–—至到])\s*\$?\s*(\d+(?:\.\d+)?)(?![a-z0-9])"
)
_NEGATION = r"(?:不(?:可以?|能|要|得|许|想)?|别|勿)"
_DIFFERENCE = r"(?:of|from|apart|either|above|below|difference|more|less)\b"
_OTHER_COST = (
    r"(?:shipping|delivery|postage|tax(?:es)?|fees?|coupons?|vouchers?|warrant(?:y|ies)|"
    r"discounts?|refunds?|savings|save|difference|gap|order total)"
)


_NON_PRODUCT = rf"(?:{_OTHER_COST}|gift[ -]?cards?|install?ments?|down payments?|deposits?|tips?|repairs?)"


def _before_amount(pattern: str) -> re.Pattern:
    return re.compile(rf"(?:{pattern})\s*[:：]?(?=\s*\$?\s*\d)")


# A price unit can be separated from its bound by a reference to the
# active list. Do not cross an arbitrary noun, another amount, or an
# operator such as "by", "under" or "about" to recover that link.
_PAGE = r"(?:current |new |active )?(?:list|search|selection|results?|items?|ones?|category|page|pairs?)"
_LIST = (
    rf"(?:here|there|for now|(?:for|on) (?:it|them|us|(?:these|those|this|that|my|our|the)(?: {_PAGE})?))"
)
_LIMIT = r"(?:budget|(?:price |spending |budget |upper )?(?:ceiling|limit)|(?:price|spending|budget) cap|(?:top|upper|highest) price|max(?:imum)?(?: price| amount)?)"
_LOWER = r"(?:minimum(?: price)?(?: limit)?|(?:price )?floor|lower (?:limit|bound))"
_PER_ITEM = r"(?:each|per (?:item|piece|unit|pair|set))"
_SPEND = (
    r"(?:most|maximum) (?:i|we)(?:'ll|'d| can| will| would| could|(?:'m|'re| am| are) willing to)"
    rf" (?:spend|pay|offer)(?: each| for each| per item| {_LIST})?"
)
# A passive update can name its operand before the verb. Keep adjustments
# *by* an amount, relative changes and approximate prices out of this grammar.
_ASSIGN = (
    r"(?:now )?(?:(?:(?:is |be |has been )?(?:set|reset|changed|adjusted|updated|raised|lowered|moved|revised|capped) )?"
    r"(?:at|to)|is(?: now)?|will be|of|(?:up|down)(?: a (?:bit|notch|little))? to|tops? out at)"
)
_ZH_ASSIGN = (
    r"(?:[吧呢]?[，,]?\s*(?:现在|当前|这次|这回|接下来)?(?:我(?:们)?|咱们)?(?:能否|可否|能不能|能|可以|麻烦|请|想|打算)?(?:帮我|给我|替我)?(?:先|就|暂时?|还是)?"
    r"(?:(?:重新|往上|往下)?(?:只留|只给|最多留|最多给|更?改|替换|缩减|调[整高低]?|重?设[定置]?|重?定|换|更新|降|提|提高|降低|上调|下调|收紧|放宽|放|挪|卡|压|控制)(?:到|为|至|成|在)|给到|改用|用|是|为)"
    r"|现在|当前|这次|这回|(?:需要|要|想)?(?:更?改|调整|调|换|更新)(?:一下|下)?[，,]\s*(?:设定|设|定|改|调)(?:到|为|至|成|在))"
)
# A cap can be a product. Only mask the token when it is part of
# a monetary expression governing a search, list or explicit price.
_CAP_PAGE = rf"(?:this|that|my|our|the) {_PAGE}"
_CAP_ASSIGN = (
    rf"(?:cap (?:it|them|this|that|these|those|{_CAP_PAGE}|(?:the |my |our )?(?:price|cost|budget|spending)(?: {_LIST})?) (?:at|to)"
    rf"|(?:the|my|our|this|that) (?:new |revised |updated )?cap {_LIST} {_ASSIGN})"
)
_CURRENCY = r"(?:\$\s*\d|(?:usd|us\$)\s*\$?\d|\d+(?:\.\d+)?\s*(?:usd|(?:us )?dollars?)\b)"
# "$20 cap" alone denotes merchandise. A spending instruction must
# identify the scope or place the cap on the search itself.
_PUT_CAP = rf"put (?:a |the )?(\$\s*\d+(?:\.\d+)?) cap (?=on {_CAP_PAGE}\b)"
_UNIT_CAP = (
    r"with (?:a|an) (\$\s*\d+(?:\.\d+)?) cap "
    r"(?:on each(?: one)?|per (?:unit|item|pair|piece))(?=[.,;!?]|$)"
)
_SPENDING_CAP = (
    r"(?:(?:make|set) (?:it|that|this) |(?:list|results|search|page) with |with (?:only|just) )(?:a|an) "
    r"(\$\s*\d+(?:\.\d+)?) (?:price |spending |budget )?cap\b"
    rf"(?= (?:here|there|instead|now|{_LIST}|on {_CAP_PAGE})\b|[.!?,;]|$)"
)
CAP_EDIT = re.compile(
    r"\b((?:(?:adjust|update|revise|tighten|raise|lower|chang(?:e|ing)) (?:only |just )?"
    r"|(?:conditions|filters|settings|requirements|constraints) except (?:for )?)(?:the|my|our) )cap\b"
    rf"(?= (?:alone\b|only\b|(?:{_LIST} )?{_ASSIGN} (?:(?:strictly )?(?:less than|below|under|at most|up to) )?{_CURRENCY}))",
    re.IGNORECASE,
)
CAP_USAGE = re.compile(
    rf"\b(?:(?:{_CAP_ASSIGN}|cap (?:up|down) to|cap of) (?={_CURRENCY})|{_PUT_CAP}|{_UNIT_CAP}|{_SPENDING_CAP}|{CAP_EDIT.pattern})",
    re.IGNORECASE,
)
_NO_ITEM = r"(?:nothing (?:is |costs |(?:can|may|should|must) (?:be |cost ))?|not |no (?:(?:items?|products?|results?|options?) )?)"
_SCOPED_FLOOR = re.compile(
    rf"\b{_LOWER}(?: {_LIST}| {_PER_ITEM})? {_ASSIGN} (?=\$\s*\d)"
    rf"|(?:最低限价|最低(?:单价|价格?|售价)|最低要求|(?:价格)?下限){_ZH_ASSIGN}?"
    r"(?=\s*(?:\$\s*\d|\d+(?:\.\d+)?\s*(?:美元|美金)))"
)
_SCOPED_CEILING = re.compile(
    rf"\b(?:{_LIMIT}(?: (?:i|we) (?:want to|will|can|would|could) (?:use|pay|accept|spend|afford))?(?: {_LIST}| {_PER_ITEM})? {_ASSIGN} "
    r"|(?:raise|change|adjust|lower|increase|reduce|set) (?:the amount |what )(?:i|we) can (?:spend|pay)(?: here| on (?:these|this|it|them))? (?:to|at) "
    rf"|{_SPEND} (?:now is|is(?: now)?|would be) "
    rf"|(?:make|set) (?:the )?{_SPEND} (?:to )?"
    rf"|{_CAP_ASSIGN} |limit {_CAP_PAGE} (?:at|to) "
    rf"|(?:make|set) (?:the |my |our )?{_LIMIT} {_LIST} (?:to |at )?"
    r"|(?:cap|limit) what (?:i|we) (?:pay|spend) (?:at|to) "
    r"|limit (?:the |my |our )?(?:price|cost|budget|spending) (?:at|to) "
    r"|capped at )(?=\$\s*\d)"
    rf"|(?:最高(?:单价|售价|价格?|金额|限价|花费|开销|花销|支出|预算)?|最贵|限价|限额|(?:价格|预算)?上限|预算|封顶)(?:{_ZH_ASSIGN}|(?:麻烦|请)?(?:先|就|暂时)?(?:更?改|调整|调|设定|设|定|换|到|至)?)"
    r"(?=\s*(?:\$\s*\d|\d+(?:\.\d+)?\s*(?:美元|美金)))"
)


def _spending_limits(text: str) -> str:
    """Keep explicit currency tied to its own clause, including postpositive units."""
    if not re.search(r"\$|美元|美金", text):
        return text
    # Process assignments after comparative exclusions. Rejecting a
    # proposed ceiling does not authorize a floor at the same amount.
    text = re.sub(
        r"(上限|下限)(?:更新|改|调整|换|设)?(?:成|至|到|为)?\s*[,，:：]?\s*(\d+(?:\.\d+)?)\s*(?:美元|美金)",
        lambda m: (" at most " if m[1] == "上限" else " at least ") + m[2] + " ",
        text,
    )
    # An allocation followed by a purchase or an explicit ceiling.
    # Keep past spending, savings and transaction costs out of this slot.
    text = re.sub(
        r"(?:(?:打算|计划|准备)(?:花到|花费不超过|拿|用)|(?:预备|最多可以|最多能)花到|"
        r"(?:这一?项|这一?笔|我为此|我给这项)(?:打算|准备|预留)了?)"
        r"\s*(\d+(?:\.\d+)?)\s*(?:美元|美金)"
        r"(?=买(?!了|过|入|单|礼品卡|代金券|抵用券)|[，,。！!？?]\s*(?:不能再多|不要超|别超|别再高)|$)",
        r" at most \1 ",
        text,
    )
    # A change in direction may be stated just before the new amount.
    # Require a single explicit subject and an absolute replacement.
    text = re.sub(
        rf"\b({_LOWER}|{_LIMIT})(?: {_LIST})? (?:needs? to|should|must) (?:come|go|move) (?:up|down)"
        r"[.,;]\s*(?:please )?(?:set|change|move|adjust) (?:it|that) to (?=\$\s*\d)",
        r"\1 to ",
        text,
    )
    text = re.sub(
        r"(上限|下限|限价)(?:还)?(?:得|需要|要)(?:降|调低|提|调高|提高)(?:下来|上去|一点)?[，,。]\s*"
        r"(?:请|麻烦)?(?:设|改|调|换)(?:为|到|成|至)(?=\s*\d+(?:\.\d+)?\s*(?:美元|美金))",
        r"\1改到",
        text,
    )
    # Check the subject and destination of an allocation. The price of
    # an item, a gift card or a past purchase cannot create a new limit.
    text = re.sub(
        r"\b(?:i|we)(?:'d|'ll| can| could| will| would|(?:'m|'re| am| are) (?:able|prepared|willing) to)"
        r" (?:only do|(?:only )?(?:put|allocate|budget|spend)) (\$\s*\d+(?:\.\d+)?) (?=towards?\b|on\b|for\b)",
        r" at most \1 ",
        text,
    )
    text = re.sub(
        r"\b(?:i(?:'m| am)|we(?:'re| are)) (?:able|prepared|willing) to "
        r"(?:go|stretch|spend|pay) (?:as high as|as much as|up to) (?=\$\s*\d)",
        " at most ",
        text,
    )
    # "Without going above" prohibits a higher price and permits equality.
    # Leave "without going below" pointing in the opposite direction.
    text = re.sub(
        r"\bwithout (?:going|getting|paying|spending) (above|over|past|beyond|more than|below|under|less than) (?=\$\s*\d)",
        lambda m: " at least " if m[1] in {"below", "under", "less than"} else " at most ",
        text,
    )
    text = re.sub(
        r"(?:(?:^|(?<=[,;.!?]))\s*(?:(?:please|let's|let us|we can|i can|i'll|we'll|and|but|(?:i|we)(?:'d| would) (?:prefer|like) to) )?stop at|"
        r"\b(?:and|but) (?:please )?stop at|"
        r"\b(?:top|topping|max|maxing) out at|\bdraw the line at|"
        rf"\b(?:raise|increase|lower|change|set) what(?:'s| is) allowed(?: (?:on|for) {_CAP_PAGE})? to) (?=\$\s*\d)",
        " at most ",
        text,
    )
    text = re.sub(
        r"(?:(?:价格?|单价|价位|售价|预算)(?:范围)?(?:可以|能)?(?:一直|最高|最多|放宽|收紧)到"
        r"|(?:(?:这次|还是|就|现在)?只(?:看|考虑)(?:到|至)|(?:能不能|可不可以|能|可以|愿意)(?:接受|承担|支付|负担)(?:到|至))|我(?:们)?(?:只|就)?(?:出|花|付)到"
        r"|(?:设限|限定价格|最高能到|最多能到|限价给|允许到)(?:为|到|在)?)" + _ZH_MONEY,
        " at most ",
        text,
    )
    text = re.sub(
        r"\$\s*(\d+(?:\.\d+)?) (?:is|would be) as (?:high|far) as (?:i|we)"
        r"(?:'ll|'d| (?:can|could|will|would)) (?:go|stretch)\b",
        r" at most \1 ",
        text,
    )
    text = re.sub(
        r"(?:上限|最高价|限价|预算)(?:变|调|改|换|更新|修改)(?:一下|下)?[，,]\s*"
        r"(?=\d+(?:\.\d+)?\s*(?:美元|美金)(?:就好|就行|就够|即可))",
        " at most ",
        text,
    )
    # The shopper may name the one filter to edit and give its new
    # value in the next clause. Require an explicit update of that same
    # field. Do not apply this across a new subject or another number.
    text = re.sub(
        rf"\b({_LOWER}|{_LIMIT})(?: {_LIST})?[,.;]\s*(?:please )?"
        r"(?:(?:set|change|move|adjust|update) (?:it|that) (?:to|at)|let (?:it|that) be|"
        r"(?:i'd|we'd|i would|we would) like (?:it|that) (?:at|to be)|now) (?=\$\s*\d)",
        lambda m: " at least " if re.fullmatch(_LOWER, m[1]) else " at most ",
        text,
    )
    text = re.sub(
        r"\b(?:i|we) (?:can|could) (?:only )?go to (?=\$\s*\d)",
        " at most ",
        text,
    )
    text = _SCOPED_FLOOR.sub(" at least ", text)
    text = _SCOPED_CEILING.sub(" at most ", text)
    text = re.sub(
        rf"\b(?:let|prefer|want|would like|'d like) (?:my |the |our )?({_LIMIT}|{_LOWER})(?: {_LIST})? "
        r"(?:to )?be (?=\$\s*\d)",
        lambda m: " at least " if re.fullmatch(_LOWER, m[1]) else " at most ",
        text,
    )
    text = re.sub(
        r"\b(?:i|we)(?:'d|'ll| would| could| will) (?:pay|spend) as much as (?=\$\s*\d)",
        " at most ",
        text,
    )
    # A price can precede the statement of how much the shopper can
    # afford. Require the currency as well as the first-person subject.
    text = re.sub(
        rf"\$\s*(\d+(?:\.\d+)?) (?:is|would be|as) (?:the )?{_SPEND}\b",
        r" at most \1 ",
        text,
    )
    text = re.sub(
        r"\b(?:i(?:'m| am)|we(?:'re| are)) (?:willing|prepared|happy) to (?:pay|spend) "
        r"(?:as much as|up to) (?=\$\s*\d)",
        " at most ",
        text,
    )
    # With no comparative, require the end of the allocation. A qualifier
    # such as "more" or "per month" would change its meaning.
    text = re.sub(
        r"\b(?:i(?:'m| am)|we(?:'re| are)) (?:willing|prepared) to spend "
        r"(\$\s*\d+(?:\.\d+)?)(?: now)?(?=[!?,;]|\.(?!\d)|$)"
        r"|\bwith (\$\s*\d+(?:\.\d+)?) for (?:a|my|our) budget(?=[!?,;.]|$)",
        lambda m: f" at most {m[1] or m[2]} ",
        text,
    )
    # Require an allocation by the shopper. A claim about an item's price
    # ("this can go as high as ...") does not set a spending limit.
    text = re.sub(
        r"\b(?:(?:i|we)(?:'ve| have)? (?:set|put) aside|"
        r"(?:i(?:'m| am)|we(?:'re| are)) (?:setting|putting) aside|"
        r"(?:let's|let us|(?:i|we) (?:will|can|could|would)|(?:i|we)'(?:ll|d)) (?:only )?go as high as) (?=\$\s*\d)",
        " at most ",
        text,
    )
    text = re.sub(rf"\b{_UNIT_CAP}", r" at most \1 each ", text)
    text = re.sub(rf"\b(?:{_PUT_CAP}|{_SPENDING_CAP})", lambda m: f" at most {m[1] or m[2]} ", text)
    # A cap can also be merchandise. Only consume it as a bare unit in a
    # spending construction, never in a product description like "a $15 cap".
    text = re.sub(
        r"\b(?:set(?:ting)?|impos(?:e|ing)) (?:a |an |the )?\$\s*(\d+(?:\.\d+)?) (?:cap|limit)\b",
        r" at most \1 ",
        text,
    )
    text = re.sub(
        rf"\$\s*(\d+(?:\.\d+)?) (?:(?:as|is) )?(?:my |the |our )?(?:new )?{_LIMIT}\b",
        r" at most \1 ",
        text,
    )
    text = re.sub(
        r"\b(?:i|we)(?: also)?(?: have|'ve got) (?:only |just )?\$\s*(\d+(?:\.\d+)?) "
        rf"(?:to (?:pay|spend)|set aside|at (?:my|our) disposal {_LIST}"
        r"|for (?:this|that|these|those)(?: (?:one|item|purchase|search|part of (?:my|our) shopping))?(?=[!?,;.]|$))\b",
        r" at most \1 ",
        text,
    )
    text = re.sub(
        rf"\breplace (?:just |only )?(?:my |our |the )?(?:old |previous )?{_LIMIT} with (?=\$\s*\d)",
        " at most ",
        text,
    )
    text = re.sub(
        r"(\d+(?:\.\d+)?)\s*(?:美元|美金)(?:的|作(?:为)?|为)(?:价格)?下限",
        r" at least \1 ",
        text,
    )
    return re.sub(
        r"(\d+(?:\.\d+)?)\s*(?:美元|美金)(?:的?预算|(?:的|作(?:为)?|(?:设|定|改)?为)(?:我的?|我们的?)?新?(?:(?:价格|预算)?上限|最高价|限价|预算))",
        r" at most \1 ",
        text,
    )


_CEILING = _before_amount(
    rf"{_NEGATION}\s*(?:买|购买|推荐|给我看|付|花|花费|支付)?(?:价格|售价)?(?:超过|超出|高于|大于|多于|多过|超|过)"
    r"|(?:最多|至多|最贵|最高价?|(?:预算|价格)?上限)(?:是|为|在|可以到|能拿出|能出|能花|(?:准备|打算|想|计划)(?:出|花|付)|出|花|就?给到|调到|调成|调低到|调高到|降到|改到|改为|改成|设为|提高到|上调到|下调到)?"
    r"|(?:最多|至多|最高)(?:我(?:们)?|咱们)?(?:只|只能|可以?|能|肯|愿意)?(?:只?看|接受|支付|付|承受|出|花|卖|给(?:它们?)?)(?:到|至)?"
    r"|(?:可以|能|最多|愿意)(?:花|出|给|付|支付)?到(?=\s*\d+(?:\.\d+)?\s*(?:美元|美金))"
    r"|预算(?:放宽到|调低到|调高到|提高到|降到|调整为|改为|改到|改成|是|为|给)?"
    rf"|\b(?:{_NO_ITEM}"
    r"(?:over|above|higher than|greater than|more than)"
    r"|(?:can'?t|cannot|can not|won't|wouldn't|don't|do not|must not|shouldn't|not) "
    r"(?:(?:(?:want|plan|prepared) to )?(?:spend |pay |go |cost (?:me )?)?|(?:want |show (?:me )?)?(?:anything|items?|products?) )"
    r"(?:over|above|more than|exceed)|not to exceed|nothing (?:should|may|can|must) exceed"
    r"|(?:can'?t|cannot|can not|won't|do not|don't|wouldn't) (?:want to )?(?:go|pay|spend) past"
    r"|(?:(?:my|the|our) )?(?:cap|budget|ceiling|upper limit) (?:down|up) to"
    r"|(?:(?:my |a )?(?:(?:spending|price|budget) )?(?:limit|ceiling|upper bound)|(?:my|price|budget|spending) cap|"
    r"max(?:imum)?(?: price)?|budget)(?: (?:is|of|at|to))?|cap of|up to|make it"
    r"|(?:the )?(?:most|maximum) (?:i|we)(?:'d|'ll| would| can| will| could| (?:am|are) willing to) "
    r"(?:pay|spend|offer|budget)(?: (?:on|for) (?:them|it|this|that|those|these|each))? (?:is|would be)"
    r"|(?:(?:i|we|you) (?:can|could)|^(?:can|could)) go as high as"
    r"|(?:can|could) (?:stretch to|spend up to|(?:pay|spend|allow|budget) as much as))\b"
    r"|≤"
)
_FLOOR = _before_amount(
    rf"{_NEGATION}\s*(?:低于|小于|少于)|至少|最少|最低价?(?:是|为|提高到|降到|改为|设为)?"
    rf"|\b(?:{_NO_ITEM}"
    r"(?:under|below|less than|lower than)|(?:minimum(?: price)?|lower bound)(?: of| is| to| at)?)\b|≥"
)
_BOUND = re.compile(
    r"(<=|>=|<|>|(?<![a-z0-9_])(?:less than|under|below|at most|more than|over|above|at least))"
    r"\s*\$?\s*(\d+(?:\.\d+)?)(?![a-z0-9_])"
)
# Only neutral determiners, relative clauses and price words may connect an
# exclusion to a comparison. A color, article or brand ends its scope.
_QUALIFIERS = (
    r"(?:(?:me|the|any|all|each|every|anything|everything|those|these|prices?(?: of)?|items?|"
    r"products?|ones?|options?|pairs?|that|which|are|is|priced|cost(?:s|ing)?|(?:selling|going|go|goes) for)\s+)*"
)
_EXCLUDE = (
    r"(?:\b(?:skip(?:ping)?|exclud(?:e|ing)|except(?: for)?|avoid(?:ing)?|omit(?:ting)?|reject(?:ing)?|"
    r"remov(?:e|ing)|eliminat(?:e|ing)|"
    r"(?:leav(?:e|ing)|filter(?:ing)?|rul(?:e|ing)|cut(?:ting)?|knock(?:ing)?|screen(?:ing)?) out|pass on|"
    r"(?:don't|do not) (?:want|show|include)|(?:can't|cannot|won't) accept)\s+"
    + _QUALIFIERS
    + r"|(?:排除|剔除|去掉|过滤掉|不要|跳过|略过|忽略|避开)(?:价格|售价|单价|标价)?在?\s*)"
)
_COMPARATIVE = r"(?:under|below|over|above|(?:less|more|lower|higher) than|at (?:least|most)|up to)"
# "$30 and below" ends a bound. "above $30 and below $70" starts
# a second comparison. Leave the latter to the interval parser.
_POSTFIX_JOIN = r"(?:or|and(?!\s+(?:above|below|(?:more|less|higher|lower) than)\s*\$?\s*\d))"
_OR_HIGHER = (
    rf"(?:\s+{_POSTFIX_JOIN}\s+(?:above|more expensive|more|higher|up)\b"
    r"|\s*(?:美元|美金|元)?(?:(?:及|或)?以上|的?(?:或(?:者)?|和|跟|以及)(?:比(?:这|那)还|更)(?:贵|高)))"
)
_OR_LOWER = (
    # "and lower the ceiling" starts a separate edit.
    rf"(?:\s+{_POSTFIX_JOIN}\s+(?:below|less|lower(?! (?:my|our|the|this|that)\b)|cheaper|down)\b"
    r"|\s*(?:美元|美金)内(?=[，。！？!,?]|就|即|的|都|找|挑|选|$)"
    r"|\s*(?:美元|美金|元)?(?:(?:及|或)?以下|以内|的?(?:或(?:者)?|和|跟|以及)(?:比(?:这|那)还|更)(?:便宜|低)))"
)
_ZH_OMIT = (
    r"(?:略过(?:去)?|跳过|忽略|排除|剔除|去掉|过滤掉|不考虑|不看|不要|不用|免了|不行|算了|(?:别|不用|不要|不)(?:看|推荐|显示|展示|列出?|给我(?:看|推荐)?))"
    r"(?:给我看|给我推荐|给我|再看|掉)?(?:了|吧|啊|呀|哈|啦|哦)*(?![\u4e00-\u9fff])"
)
_REJECT_PRICE = (
    r"(?:\s*,?\s*(?:(?:that|it|they)(?:'s|'re| is| are)|is|are)\s+"
    r"(?:out|off limits|unacceptable|too (?:high|low|expensive|cheap|costly|steep|much))\b"
    rf"|\s*的?(?:那些|这些)?\s*(?:我(?:们)?|咱们|请(?:帮我)?)?(?:全都|都|就|也)?(?:先|直接|一律)?"
    rf"(?:{_ZH_OMIT}|(?:放|搁)(?:在|到)?一边(?:了|吧)?(?![\u4e00-\u9fff])))"
)
_ENDPOINT = rf"(?:{_COMPARATIVE}\s*{AMOUNT}|(?:at )?{AMOUNT}(?:{_OR_LOWER}|{_OR_HIGHER}))"
_COORDINATED = re.compile(rf"({_EXCLUDE}{_ENDPOINT})\s*,?\s+(?:or|nor|and)\s+(?={_QUALIFIERS}{_ENDPOINT})")
_DEFERRED_EXCLUSION = re.compile(
    r"\b(?:leav(?:e|ing)|filter(?:ing)?|rul(?:e|ing)|keep(?:ing)?|cut(?:ting)?|"
    r"count(?:ing)?|knock(?:ing)?|screen(?:ing)?) "
    r"(?:(?:all|any|each) of )?(?:it|them|those|these|that|such)(?: ones?| items?| options?| products?)? out\b"
)


# A parenthetical exclusion tightens the predicate before an outer "exclude"
# inverts it. A bare postfix bound remains inclusive.
_POSTFIX = re.compile(
    AMOUNT + r"\s*(?:美元|美金|元)((?:及|或)?以上|(?:及|或)?以下|以内)"
    r"(?:\s*[（(]\s*(不含|不包括|不包含|含|包含|包括)\s*" + AMOUNT + r"\s*(?:美元|美金|元)?\s*[）)])?"
)
_ZH_PRICE = (
    r"(?:不足|不到|低于|小于|少于|高于|大于|超过|至少|不低于|不少于|至多|最多|不高于|不超过)\s*" + AMOUNT
)
_ZH_SHARED = re.compile(rf"({_EXCLUDE}{_ZH_PRICE})\s*(?:以及|和|或|、|与)\s*(?={_ZH_PRICE})")


def _postfix(match: re.Match) -> str:
    amount, direction, qualifier, repeated = match.groups()
    if repeated and (
        not re.fullmatch(r"\d{1,8}(?:\.\d{1,2})?", repeated) or Decimal(repeated) != Decimal(amount)
    ):
        return match[0]
    strict = bool(qualifier and qualifier.startswith("不"))
    if direction.endswith("以上"):
        op = "高于" if strict else "至少"
    else:
        op = "低于" if strict else "至多"
    return op + amount + " "


def excluded_prices(text: str) -> str:
    """Invert an explicitly excluded interval, including its open or closed endpoint."""
    # Normalize monetary comparisons before looking for a trailing
    # rejection. Relative product references like "比二号便宜" remain intact.
    for adjective, comparison, inverse in (("便宜", "低于", "at least"), ("贵", "高于", "at most")):
        phrase = r"比\s*" + AMOUNT + rf"\s*(?:美元|美金|元)(?:还|更)?{adjective}"
        text = re.sub(_NEGATION + r"\s*" + phrase, rf" {inverse} \1 ", text)
        text = re.sub(phrase, rf"{comparison}\1美元", text)
    if re.search(_EXCLUDE, text):
        text = _POSTFIX.sub(_postfix, text)
        text = _ZH_SHARED.sub(r"\1 排除", text)
    for comparison, inverse in (
        ("不足|不到|低于|小于|少于", "at least"),
        ("高于|大于|超过", "at most"),
        ("至少|不低于|不少于", "under"),
        ("至多|最多|不高于|不超过", "over"),
    ):
        text = re.sub(_EXCLUDE + rf"(?:{comparison})\s*" + AMOUNT, rf" {inverse} \1 ", text)
        text = re.sub(
            rf"(?<!不)(?:{comparison})\s*" + AMOUNT + r"\s*(?:美元|美金|元)?" + _REJECT_PRICE,
            rf" {inverse} \1 ",
            text,
        )
    # Resolve inclusive operators before exclusion. Otherwise a substring
    # such as "below" in "at or below" would change the boundary twice.
    for comparison, inclusive in (
        (r"(?:at or (?:under|below)|(?:less|lower) than or equal to|equal to or less than)", "at most"),
        (
            r"(?:at or (?:over|above)|(?:more|greater|higher) than or equal to|equal to or greater than)",
            "at least",
        ),
    ):
        text = re.sub(rf"\b{comparison}(?=\s*\$?\d)", inclusive, text)
    # Distribute a shared negation before reducing either bound. The lookahead
    # requires another complete monetary predicate, so "or blue" stays untouched.
    text = _COORDINATED.sub(r"\1 exclude ", text)
    for direction, inverse in ((_OR_HIGHER, "under"), (_OR_LOWER, "over")):
        text = re.sub(_EXCLUDE + r"(?:at )?" + AMOUNT + direction, rf" {inverse} \1 ", text)
        text = re.sub(AMOUNT + direction + _REJECT_PRICE, rf" {inverse} \1 ", text)
    for op, inverse in (
        ("under|below|less than|lower than", "at least"),
        ("over|above|more than|higher than", "at most"),
        ("at least", "under"),
        ("at most|up to", "over"),
    ):
        text = re.sub(_EXCLUDE + rf"(?:{op})\s*" + AMOUNT, rf" {inverse} \1 ", text)
        text = re.sub(rf"\b(?:{op})\s*" + AMOUNT + _REJECT_PRICE, rf" {inverse} \1 ", text)
    return text


def _dollar_literals(text: str) -> str:
    """Share the same supported notation for scoping, binding and checking amounts."""
    text = re.sub(r"\b(?:usd|us\$)\s*\$?(?=\d)", "$", text, flags=re.IGNORECASE)
    return re.sub(
        r"(?<![\d$.])(\d+(?:\.\d+)?)\s*(?:usd|(?:us )?dollars?)\b", r"$\1", text, flags=re.IGNORECASE
    )


def price_subject(raw: str, articles: re.Pattern) -> str:
    """Scope a price operator to a single unmodified catalog noun.

    'Exclude coats below ...' keeps coats, unlike 'exclude the red coats'.
    If two articles or extra modifiers compete for that negation, leave it
    unresolved so the ordinary polarity check can ask for clarification.
    """
    if not re.search(
        r"\b(?:exclude|omit|skip|reject|avoid|filter out|leave out|maximum|minimum|ceiling|floor|bound|limit|budget|cap)\b",
        raw,
        re.IGNORECASE,
    ):
        return raw
    # Preserve offsets while treating a hyphenated compound exactly like
    # its space-separated catalog name. Never change signs or price ranges.
    words = re.sub(r"(?<=[a-z])-(?=[a-z])", " ", raw.lower())
    units = [m.span() for m in PRICE_NOUN.finditer(words)]
    matches = [
        m
        for m in articles.finditer(words)
        if not any(start <= m.start() and m.end() <= stop for start, stop in units)
    ]
    if len(matches) != 1:
        return raw
    noun = matches[0]
    before, after = raw[: noun.start()], raw[noun.end() :]
    subject = re.search(
        rf"\b({_LOWER}|{_LIMIT}|upper bound)(?: price)? (?:for|on) (?:(?:a|an|the|my|this|that|these|those|our) )?$",
        before,
        re.IGNORECASE,
    )
    if subject and re.match(rf"\s+(?:{_ASSIGN} )?\$\s*\d", _dollar_literals(after), re.IGNORECASE):
        # Restore adjacency for "maximum for <article> $..." without
        # consuming the noun or permitting a second, competing subject.
        limit = "minimum" if re.fullmatch(_LOWER, subject[1].lower()) else "maximum"
        # Keep the preposition. Deleting "budget for" would turn the
        # merchandise in "set my budget for a cap" into a price modifier.
        return before + noun[0] + " " + limit + after
    negative = re.search(
        r"\b(?:exclude|omit|skip|reject|avoid|filter out|leave out)\s+(?:(?:any|all|the)\s+)?$",
        before,
        re.IGNORECASE,
    )
    if not negative or not re.match(
        r"\s+(?:(?:priced|costing|that cost|that are)\s+)?"
        r"(?:(?:cheaper|less|more|lower|higher|less expensive|more expensive|pricier|costlier) than|under|over|above|below|at least|at most)"
        r"\s+(?:\$|USD\s*)\s*\d",
        after,
        re.IGNORECASE,
    ):
        return raw
    return before[: negative.start()] + noun[0] + " exclude" + after


# A repeated endpoint can be separated from its qualifier by a product description.
# Don't span a second number, cross sentence boundaries, or swallow a card or size.
_REPEATED = re.compile(
    _BOUND.pattern
    + r"([^\d$#。!！?？.;；]{0,48}?)(不包含|不含|不包括|不算|包含|包括|含|\bnot including|\bexcluding|\bincluding|"
    r"(?=\d+(?:\.\d+)?(?:美元|美金|元)?也(?:行|可以|算)))"
    r"\s*\$?\s*(\d+(?:\.\d+)?)(?!\d|\.\d|\s*(?:号|码|折|件|个|双|款|张|%|分钟|pairs?\b|items?\b|stars?\b))"
    r"\s*(?:美元|美金|元)?"
)


def _endpoint(match: re.Match) -> str:
    op, amount, description, qualifier, repeated = match.groups()
    if not re.fullmatch(r"\d{1,8}(?:\.\d{1,2})?", repeated) or Decimal(amount) != Decimal(repeated):
        return match[0]
    if qualifier.startswith(("不", "excluding", "not including")):
        op = {"at most": "under", "at least": "over"}.get(op, op)
    elif op not in {"at most", "at least"}:
        # A strict operator and explicit inclusion disagree.
        return match[0]
    return f"{op} {amount} {description} "


_ENDPOINT_WORDS = re.compile(
    r"\b(up to|down to),?\s+(?:(?:and|but)\s+)?(not including|excluding|including),?\s+"
    r"(?=\$\s*\d)"
)
_ENDPOINT_SUFFIX = re.compile(
    r"\b(up to|down to|at most|at least|(?:up )?through)\s+(\$\s*\d+(?:\.\d+)?),?\s+(inclusive|exclusive)\b"
)
_ZH_MONEY = r"(?=\s*(?:\$\s*\d|\d+(?:\.\d+)?\s*(?:美元|美金)))"


def _qualified_limits(text: str) -> str:
    """Bind explicit inclusion and direction before inverting exclusions."""
    if not re.search(r"\$|美元|美金", text):
        return text

    def endpoint(direction, qualifier):
        upper = direction in {"up to", "at most", "through", "up through"}
        if qualifier in {"including", "inclusive"}:
            return "at most " if upper else "at least "
        return "under " if upper else "over "

    # An equality adverb qualifying the same endpoint must not add
    # a second bound in the opposite direction.
    text = re.sub(
        r"(\$\s*\d+(?:\.\d+)?),?\s+((?:not )?including|excluding)\s+(?:exactly|precisely)\s+"
        r"(\$\s*\d+(?:\.\d+)?)(?!\d|\.\d)",
        lambda m: f"{m[1]} {m[2]} {m[3]}" if m[1] == m[3] else m[0],
        text,
    )
    text = _ENDPOINT_WORDS.sub(lambda m: endpoint(m[1], m[2]), text)
    text = _ENDPOINT_SUFFIX.sub(lambda m: endpoint(m[1], m[3]) + m[2], text)
    # A demonstrative here denotes the immediately preceding endpoint.
    # Do not consume a different literal or a qualification about shipping.
    text = re.sub(
        r"(\d+(?:\.\d+)?)\s*(?:美元|美金)(之上|之下|以上|以下|以内)"
        r"(?:\s*[,，]?\s*(?:但|且)?(?:不含|不包括|不包含|不算)(?:这(?:个)?数(?:字)?|本数|该金额|这个价(?:格)?))?",
        lambda m: (
            (("低于" if m[2] in {"以下", "以内", "之下"} else "高于") + m[1] + " ")
            if m[2].startswith("之") or "不" in m[0]
            else m[0]
        ),
        text,
    )
    # Require a clause boundary for a bare spending comparison to avoid treating savings as caps.
    text = re.sub(
        r"(?:^|(?<=[,;.!?]))\s*(?:(?:please |let (?:me|us) )?(?:allow|pay|spend|budget) )?as much as "
        r"(?=\$\s*\d+(?:\.\d+)?(?!\d|\.\d)(?:$|[,;.!?]| (?:for|on|each|apiece|per|a|an)\b))",
        " at most ",
        text,
    )
    # A dollar amount after "within" can also specify a distance
    # between two prices. Only the absolute form is a ceiling.
    text = re.sub(
        rf"\bwithin\s+(?=\$\s*\d+(?:\.\d+)?(?!\d|\.\d|\s+{_DIFFERENCE}))",
        "at most ",
        text,
    )
    text = re.sub(
        r"\b(?:how far (?:will|would|can)|how much (?:will|would)) (\$\s*\d+(?:\.\d+)?) (?:get|buy) (?:me|us)\b",
        r" at most \1 ",
        text,
    )
    # An amount standing alone is ambiguous, even if a dollar sign
    # or currency suffix is present. Retain its stated role on an edit.
    text = re.sub(
        rf"(?<!\w)(\$\s*\d+(?:\.\d+)?) (?:work|do) as (?:my |our |the )?(?:new )?{_LIMIT}\b",
        r" at most \1 ",
        text,
    )
    text = re.sub(
        r"(?<!不)(?:搜|查|查找|只?看|能看|可以看|单价|价格|价钱|花|付)到\s*(\d+(?:\.\d+)?)\s*(?:美元|美金)"
        r"(?:为止|都(?:行|可以)|也(?:行|可以)|了(?=[，,。！？?!]|$))",
        r" at most \1 ",
        text,
    )
    text = re.sub(
        r"(\d+(?:\.\d+)?)\s*(?:美元|美金)(?:也行|也可以|没问题)?[，,]\s*"
        r"(?:别|不能|不要)(?:再|更|再更)(?:贵|高)(?:了|啦|吧)?(?=[，,。！？?!]|$)",
        r" at most \1 ",
        text,
    )
    # A monetary comparison can be negated or coordinated. Map only the
    # adjective next to the unit. Keep the outer polarity and card labels.
    text = re.sub(r"(?:低于|小于|少于)(?:或者?)?等于" + _ZH_MONEY, " at most ", text)
    text = re.sub(r"(?:高于|大于|多于)(?:或者?)?等于" + _ZH_MONEY, " at least ", text)
    text = re.sub(r"(?:贵过|高过)" + _ZH_MONEY, "高于", text)
    text = re.sub(r"(?:便宜过|低过)" + _ZH_MONEY, "低于", text)
    return re.sub(
        r"(?:(?:价格|售价|单价|价钱|卖|花|付)(?:可以|能)?|(?:^|(?<=[，。！？,;；]))\s*)到\s*(\d+(?:\.\d+)?)\s*(?:美元|美金)"
        r"(?:也|都)(?:可以|能接受|行|没问题|可接受)",
        r" at most \1 ",
        text,
    )


# Complete clauses with an explicit non-price object. Leave a trailing
# modifier, an unresolved pronoun or a rejected amount untouched.
_OLD_SETTINGS = (
    r"(?:(?:全部|所有|我)?(?:之前|先前|以前|原来|上次|旧|老|保存|存下)的?"
    r"|(?:给|为)它们?设过的(?:全部|所有)?)(?:筛选(?:条件)?|条件|偏好|设置|限制|要求)"
)
_DISCARD_SETTINGS = re.compile(
    rf"(?:{_OLD_SETTINGS}(?:这回|这次|现在)?(?:一个都|全都|都|一律|全部|全|统统)?(?:不用|不要|不留|作废|去掉|清空|清除)"
    rf"|(?:不要|不用|忽略|去掉|取消|不留){_OLD_SETTINGS})(?:了|吧)?(?=\s*[,，。.!！？?；;]|$)"
)
_SOLD_OUT = r"(?:没(?:有)?(?:货|现货|库存)|缺货|无货|断货|卖光|卖完|售罄)"
_STOCK_NOUN = rf"{_SOLD_OUT}的?(?:商品|款式|选项)?"
_OMIT_STOCK = r"(?:先|就|都|全都|全部|一律)?(?:不要|不看|跳过|不考虑|略过|(?:不用|别|不要)(?:显示|列出?|放进来|算进去|给我看|推荐))"
OUT_OF_STOCK_EXCLUSION = re.compile(
    # Match the object of the exclusion too. An unresolved "exclude"
    # elsewhere in the same clause must still block a monetary edit.
    rf"(?:^|(?<=[,，。.!！？?；;]))\s*(?:这次|这回|请|麻烦|那些)?"
    rf"(?:{_STOCK_NOUN}{_OMIT_STOCK}|(?:过滤掉?|去掉|排除|跳过|略过|剔除|不看|不要){_STOCK_NOUN})"
    r"(?:了|吧)?(?=\s*[,，。.!！？?；;]|$)"
    r"|\b(?<!not )(?<!don't )(?<!never )(?:leav(?:e|ing) out|exclud(?:e|ing)|omit(?:ting)?|skip(?:ping)?|"
    r"remov(?:e|ing)|filter(?:ing)? out|hide|avoid(?:ing)?|ignor(?:e|ing)|nothing) "
    r"(?:(?:the|anything|everything|all|any|items|products|styles|those) )?(?:that(?:'s| is| are) )?"
    r"(?:sold[ -]out|out[ -]of[ -]stock)(?: (?:items|styles|products|options|listings))?(?=\s*[,.;!?]|$)"
)


def _filter_clauses(text: str) -> str:
    """Separate constraints before translation removes Chinese punctuation."""
    # An imperative or a positive requirement after "except" can
    # introduce a replacement. Leave "except those below ..." and
    # rejected intervals untouched for the exclusion check.
    text = re.sub(
        r"(?<=,)\s*except (?:that )?(?=(?:(?:keep|make) (?:the price|it|them|each one|each item|each pair)|"
        r"(?:they|it) (?:should|must|need to|needs to) (?:be|cost)) "
        r"(?:under|below|above|over|at most|up to|at least) \$\s*\d)",
        " ",
        text,
    )
    # Exempting a named slot from preservation is different from
    # excluding merchandise in a stated interval.
    text = re.sub(
        r"\b((?:filters|constraints|criteria|conditions|settings|restrictions|preferences|requirements)"
        r"(?: unchanged| untouched| alone| in place| on (?:them|it))?|everything(?: i have here| else| alone)?|"
        r"nothing (?:has )?changed(?: for [a-z -]{1,28})?) except (?:that |for )?"
        rf"(?=(?:my |the |our |a |an )?(?:new )?(?:\$\s*\d+(?:\.\d+)? )?(?:{_LIMIT}|{_LOWER})\b)",
        r"\1 ",
        text,
    )
    # A shared trailing rejection applies both to an interval and to
    # unavailable items. Keep the operator attached to the amount.
    text = re.sub(
        rf"({_ZH_PRICE}\s*(?:美元|美金))的?(?:以及|和|或|、|跟){_STOCK_NOUN}{_OMIT_STOCK}"
        r"(?:了|吧)?(?=[。！？,，;；]|$)",
        r"排除\1，in stock ",
        text,
    )
    # Clearing old requirements cannot flip a newly specified interval.
    text = re.sub(
        r"\beverything (?:removed|cleared|reset) except (?:for )?(?=(?:a |the )?(?:new )?"
        rf"(?:\$\s*\d+(?:\.\d+)? )?(?:{_LIMIT}|{_LOWER})\b)",
        " ",
        text,
    )
    text = re.sub(
        r"\b(?:all )?(?:my |our |the )?(?:previous |old )?(?:filters|conditions|settings|limits) "
        r"(?:removed|cleared|reset) except (?:for )?(?=(?:a |the )?(?:new )?(?:price |budget )?"
        r"(?:cap|ceiling|maximum|limit|floor|minimum)\b)",
        " ",
        text,
    )
    text = re.sub(
        r"除了((?:价格|预算|最高价?|最低价?|上限|下限|限价)\s*(?:为|是)?\s*\d+(?:\.\d+)?\s*(?:美元|美金))"
        r"(?:以外|之外)?(?:不加|没有|不要)(?:其他|别的|任何)(?:限制|条件|要求)",
        r"\1 ",
        text,
    )
    # A negative governing the *remaining fields* leaves an explicit
    # price replacement intact. Never strip a refusal of the price itself.
    text = re.sub(
        r"除了((?:价格|预算|最高价|最低价|上限|下限|限价)(?:调整|更改|改|换|调|设)(?:成|为|到|至)"
        r"(?:最高|最多|最低|至少|不超过|低于|高于)?\s*\d+(?:\.\d+)?\s*(?:美元|美金))"
        r"(?:以外|之外)(?:其他|其余|别的)?(?:条件|要求|设置)?(?:都)?(?:不要|别)(?:动|改|变)(?=[，,。.!！？?；;]|$)",
        r"\1 ",
        text,
    )
    return _DISCARD_SETTINGS.sub(" ", text)


def _price_clauses(text: str) -> str:
    """Protect local amounts and their scope before the bilingual tokenization step."""
    if not re.search(r"美元|美金|\$", text):
        return text
    # Keep translations of casual refusals from negating the comparison
    # in the *next* clause. Retain any refusal that names a bound or price.
    text = re.sub(r"(?:不用|不需要|不必|没必要)(?:这么|那么|太)(?:贵|便宜)(?:了)?(?=[，,。；;])", " ", text)
    text = re.sub(r"不如(?=(?:把)?(?:预算|价格?|上限|限额)?(?:改|换|调|设|降|提))", " ", text)
    # An amount may name a boundary rather than a permitted price.
    # Only resolve a demonstrative at the end of a clause. An explicit
    # repeated number is checked by _endpoint after translation.
    text = re.sub(
        r"(上限|下限|最高价|最低价|封顶价)(?:也|再)?(?:是|为|定为|(?:升|降|提|设|压|改|调)(?:高|低|整)?(?:为|成|到|至))?"
        r"\s*(?:(不含|不包括|不包含)\s*)?(\d+(?:\.\d+)?)\s*(美元|美金)"
        r"(?:[，,]\s*(?:但|且)?(?:不含|不包括|不算|不包含)(?:这(?:个)?数(?:字)?|本数|该金额|这个价(?:格)?))?"
        r"(?=[。；;！!？，,]|$)",
        lambda m: (
            (("高于" if m[1] in {"下限", "最低价"} else "低于") + m[3] + m[4])
            if m[2] or "不" in m[0]
            else m[0]
        ),
        text,
    )
    text = re.sub(
        r"((?:美元|美金)(?:以内|以上|以下)[，,]\s*)(?:不能|不可|不要)(?:正好|恰好|刚好|等于)(?=\s*\d)",
        r"\1不含",
        text,
    )

    # Consume the negation with the comparison. Otherwise "不能比…贵"
    # becomes "不能 over …" and the price is both inverted and rejected.
    # The negative syllable in a question like "能不能比…低" is not a veto.
    def comparison(match: re.Match) -> str:
        lower = match["direction"] in {"低", "少", "便宜"}
        if match["negation"]:
            op = "at least" if lower else "at most"
        else:
            op = "under" if lower else "over"
        return f" {op} {match['amount']} "

    text = re.sub(
        rf"(?:(?:能不能够?|可不可以)|(?P<negation>{_NEGATION}))?\s*比\s*"
        r"(?P<amount>\d+(?:\.\d+)?)\s*(?:美元|美金)\s*(?P<direction>便宜|低|少|贵|高|多)"
        r"(?=[的了才，,。！!？?；;]|$)",
        comparison,
        text,
    )
    # The following clause can explicitly state which side of an
    # earlier, absolute amount is eligible.
    text = re.sub(
        r"(?:准备|打算|预留)(?:花|付|用)?\s*(\d+(?:\.\d+)?)\s*(?:美元|美金)[，,]\s*"
        r"(?:想|请|先)?(?:查查|查一下|看看|看一下|搜索|找找)?(?:在)?这(?:个|一)?(?:价位|价格|价钱|金额|预算)(以内|以下|之内|之下|以上|之上)",
        lambda m: (
            {"之下": " under ", "之上": " over ", "以上": " at least "}.get(m[2], " at most ") + m[1] + " "
        ),
        text,
    )
    # Make a qualifier after a repeated endpoint equivalent to one before
    # it. _endpoint still requires exact decimal equality with the first.
    text = re.sub(
        r"([，,])\s*(\d+(?:\.\d+)?)\s*(?:美元|美金)?(不算|不含|不包括|不包含|算在内)"
        r"(?=[，,。！!？?；;]|$)",
        lambda m: m[1] + ("含" if m[3] == "算在内" else m[3]) + m[2],
        text,
    )
    return text


def translated_bound_conflicts(raw: str, text: str) -> bool:
    """Translation may add literal evidence but must not invert or relax a recognized price."""
    if not re.search(r"[\u4e00-\u9fff]", raw) or not _BOUND.search(text):
        return False
    original = price_bounds(raw)
    if not original:
        return False
    normalized = price_bounds(text)
    for side in ("min", "max"):
        name = f"{side}_price"
        if name in original and (
            name not in normalized
            or normalized[name] != original[name]
            or normalized[f"{side}_inclusive"] != original[f"{side}_inclusive"]
        ):
            return True
    return False


def normalize_prices(text: str) -> str:
    """Map monetary phrases to four operators without consuming non-price negations or ordinals."""
    text = " ".join(text.lower().replace("’", "'").split())
    text = _dollar_literals(text)
    text = re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))", "", text)
    text = _qualified_limits(_price_clauses(text))
    # A price can be the direct object of cap. Leave a hat as merchandise.
    text = re.sub(
        _CAP_VERB + r" ((?:(?:for|of|on) [a-z -]{1,45} )?)(?:at|to) "
        r"(\$\s*\d+(?:\.\d+)?)(?: (inclusive|exclusive))?(?=[,.;!?]|$| (?:and|but|with|without)\b)",
        lambda m: m[1] + ("under " if m[3] == "exclusive" else "at most ") + m[2],
        text,
    )
    if re.search(r"\$|美元|美金", text):
        text = CAP_EDIT.sub(r"\1budget", text)
        text = re.sub(
            rf"(\$\s*\d+(?:\.\d+)?) {_PER_ITEM} (?=at (?:most|least)\b|or (?:less|more)\b)",
            r"\1 ",
            text,
        )
        # "No conditions except price" scopes the exception to the other
        # filters. Inverting the price interval here would reverse the cap.
        text = re.sub(
            r"\bno (?:other )?(?:conditions|filters|requirements|restrictions) (?:except|apart from) "
            r"(?=(?:a |the )?(?:prices?|pricing|budget|up to|at most|at least|under|over)\b)",
            " ",
            text,
        )
        text = _filter_clauses(text)
    # A terminal A-not-A question asks for confirmation of the stated
    # amount. A plain negative such as “不行” still blocks the assignment.
    text = re.sub(
        r"(?<=\d)(\s*(?:美元|美金)?\s*)(?:行不行|好不好|可以不可以|可不可以|成不成)(?=[，,。！？?!]|$)",
        r"\1",
        text,
    )
    text = re.sub(
        r"\bfrom\s+\$\s*(\d+(?:\.\d+)?)\s+(inclusive|exclusive)\s+to\s+(?=(?:under|below|at most)\b)",
        lambda m: ("at least " if m[2] == "inclusive" else "over ") + m[1] + " and ",
        text,
    )
    symbols = {
        "<": "under",
        ">": "over",
        "<=": "at most",
        ">=": "at least",
        "≤": "at most",
        "≥": "at least",
    }
    text = re.sub(r"(?:[<>]=?|[≤≥])(?=\s*\$?\d)", lambda m: f" {symbols[m[0]]} ", text)
    # Suffix operators are common when modifying a prior budget. Require
    # an explicit currency for postfix English to avoid consuming positions.
    text = re.sub(r"\$\s*(\d+(?:\.\d+)?)\s+(at most|at least)\b(?!\s*\$?\d)", r" \2 \1 ", text)
    text = re.sub(r"\$\s*(\d+(?:\.\d+)?),?\s+tops\b(?! out)", r" at most \1 ", text)
    text = re.sub(r"(?:^|(?<=[，。！]))要不(?=最多|至少|最高|最低|上限|预算)", " ", text)
    text = re.sub(r"(\d+(?:\.\d+)?)\s*(?:美元|美金)(?:都)?不到(?!\s*\d)", r" under \1 ", text)
    text = re.sub(
        r"(?:(?:exactly|precisely)\s*\$\s*|(?:正好|恰好|刚好)(?=\d+(?:\.\d+)?(?:美元|美金)))"
        r"(\d+(?:\.\d+)?)(?!\d)",
        r" at least \1 at most \1 ",
        text,
    )
    # Normalize monetary comparisons before checking polarity. In particular,
    # "cheaper than $20" is a price clause but "cheaper than #2" is a reference.
    text = re.sub(r"\b(?:(?:cheaper|less expensive) than|beneath)\s+(?=\$\s*\d|\d{2,})", "under ", text)
    text = re.sub(r"\b(?:more expensive|pricier|costlier) than\s+(?=\$\s*\d|\d{2,})", "over ", text)
    text = excluded_prices(text)
    text = re.sub(rf"{_NEGATION}\s*(?:卖|达|涨|花|付)?到(?=\s*\$?\d)", " under ", text)
    text = re.sub(r"\b(?:higher|greater) than (?=\$?\d)", "over ", text)
    text = re.sub(r"\blower than (?=\$?\d)", "under ", text)
    text = re.sub(
        r"\b(?:can't|cannot|won't|do not|don't) (?:spend|pay|go) (?:a |one )?(?:cent|penny) (?:over|above)\b",
        "at most",
        text,
    )
    text = re.sub(AMOUNT + r"\s+is (?:my |the )?(?:cutoff|ceiling|limit|maximum)\b", r" at most \1 ", text)
    text = re.sub(rf"{_NEGATION}\s*比\s*{AMOUNT}\s*贵", r" at most \1 ", text)
    text = _RANGE.sub(r" at least \1 at most \2 ", text)
    text = re.sub(r"\bbetween\s*" + AMOUNT + r"\s+and\s*" + AMOUNT, r"at least \1 at most \2", text)
    text = _spending_limits(text)
    text = re.sub(
        AMOUNT
        + rf"(?:{_OR_LOWER}|\s*(?:美元|美金|元)?(?:封顶|上限)|\s+(?:price cap|price ceiling|spending limit|budget|max(?:imum)?)\b)",
        r" at most \1 ",
        text,
    )
    text = re.sub(
        AMOUNT
        + rf"(?:{_OR_HIGHER}|\s*(?:美元|美金|元)?起步|\s*(?:美元|美金|元)起(?!码|来)|\s+min(?:imum)?\b)",
        r" at least \1 ",
        text,
    )
    text = _CEILING.sub(" at most ", text)
    text = _FLOOR.sub(" at least ", text)
    text = re.sub(r"低于|小于|少于|(?:不足|不到)(?=\s*\$?\d)", " under ", text)
    text = re.sub(r"高于|超过|大于", " over ", text)
    return " ".join(_REPEATED.sub(_endpoint, text).split())


def _polarity_text(raw: str) -> str:
    """Keep negations of earlier settings separate from a newly supplied price."""
    text = normalize_prices(raw)
    text = re.sub(
        r"\b(?:leave out|omit|ignore|discard|exclude|skip) (?:the |my |our )?"
        r"(?:previous|old|earlier|prior) (?:filters|settings|constraints)"
        r"(?=\s+(?:and|but) (?:use|set|keep|apply|add|limit)\b)",
        " ",
        text,
    )
    # A clause preserving *other* filters does not reject a price just
    # supplied. A bare refusal, or one naming the budget, still does.
    text = re.sub(
        r"(?<=[，,。；;])\s*(?:其他|其它|其余|别的)(?:的|各项|所有)?(?:筛选(?:条件)?|设置|条件|要求|限制)?"
        r"(?:都|一律|全部)?(?:请|先)?(?:不要|不用|别)(?:动|碰|重置|修改|改动|改|变|变动)(?:了|吧)?(?=[，,。；;！!？?]|$)",
        " ",
        text,
    )
    # In "except now I want ..." the exception introduces a new
    # affirmative clause. Preserve a negative or a bare "except under".
    text = re.sub(
        r"(?<=[,;])\s*except (?=(?:now|this time) (?:i|we) (?:want|need|would like) (?:the )?(?:price|cost|budget|limit)\b)",
        " ",
        text,
    )
    # A veto scoped to the stock condition cannot negate a price in a
    # separate clause. Leave any trailing rejection of the price intact.
    text = re.sub(
        r"(?<=[，,；;。])\s*(?:库存|有货|现货)(?:筛选|条件|要求|限制)?(?:别|不要|不能|不许)(?:去掉|删除|取消|解除|撤销)(?:了)?(?=[，,；;。！!]|$)",
        " ",
        text,
    )
    return OUT_OF_STOCK_EXCLUSION.sub(" ", _DISCARD_SETTINGS.sub(" ", text))


def unresolved_exclusion(raw: str) -> bool:
    """A comma may separate an exclusion from its numeric description."""
    for sentence in re.split(r"[!?;。！？；]|\.(?!\d)", _polarity_text(raw)):
        if _BOUND.search(sentence) and re.search(_EXCLUDE, sentence):
            return True
    return False


def _ambiguous_polarity(raw: str) -> bool:
    """A numeric match is insufficient if its clause still contains an unresolved negation."""
    # Recognized comparisons consume their own negation. Check what remains
    # before Chinese tokenization drops connecting words. Preserve decimals.
    normalized = _polarity_text(raw)
    # A release naming a non-price slot has no effect on the interval.
    normalized = re.sub(r"(?:库存|颜色|品牌|牌子)不限|不限(?:库存|颜色|品牌|牌子)", " ", normalized)
    if _REPEATED.search(normalized):
        return True
    for sentence in re.split(r"[!?;。！？；]|\.(?!\d)", normalized):
        # A trailing rejection can refer back across a comma. Do not infer
        # which side to keep from an amount alone.
        bound = _BOUND.search(sentence)
        if bound and (
            _DEFERRED_EXCLUSION.search(sentence)
            or re.search(_ZH_OMIT, sentence[bound.end() :])
            or re.search(
                r"[,，]\s*(?:只?要|只看)?\s*(?:over|under)\s*的(?:就好|就行|才行|才要)",
                sentence[bound.end() :],
            )
        ):
            return True
    for clause in re.split(r"[!?,;，。！？；]|\.(?!\d)", normalized):
        # A clause-initial adversative does not negate the comparison
        # that follows. A real negation in the same clause still blocks it.
        clause = re.sub(
            r"^\s*不过(?=\s*(?:我|这|那|现在|把|请|只|预算|金额|售价|花费|价格?|单价|上限|下限|at most|at least))",
            "",
            clause,
        )
        # An ability question can come before or after the product name.
        # Its internal negative has no effect on the direction of the edit.
        # Any denial of the request outside the question remains intact.
        clause = re.sub(
            r"(?<!不)(?:能不能够?|可不可以)",
            " ",
            clause,
        )
        bounds = list(_BOUND.finditer(clause))
        if not bounds:
            continue
        before, after = clause[: bounds[-1].start()], clause[bounds[0].end() :]
        if (
            re.search(r"\bno(?: (?:change to|changing|raising|updating|lowering)\b|\s*$)", before)
            or re.search(_EXCLUDE, before)
            or re.search(
                r"\b(?:\w+n't|not|never|cannot|no need to|unless|used to have)\b|不|别|勿|没(?:有)?(?:说|要|想|让|同意|打算|决定)",
                before,
            )
        ):
            return True
        if re.search(r"不|别|勿|排除|剔除|\b(?:is|are) (?:not|never)\b", after):
            return True
    return False


def unsupported_amount(raw: str, text: str) -> bool:
    if _BOUND.search(text) and (_ambiguous_polarity(raw) or translated_bound_conflicts(raw, text)):
        return True
    raw = _dollar_literals(raw)
    # A reference to a past allocation or a question about the
    # allocation can otherwise be normalized into an absolute limit.
    literal = raw.casefold().replace("’", "'")
    if _ALLOCATION.search(literal) and _ALLOCATION_VETO.search(literal):
        return True
    # If the object of "cap" is shipping, or the user is reporting
    # an old limit, the amount cannot authorize a product-price change.
    if re.search(_CAP_VERB, literal) and (
        _ALLOCATION_VETO.search(literal)
        or re.search(
            rf"{_CAP_VERB} (?:of|for|on) (?:the |our |my |a |an )?{_NON_PRODUCT}\b",
            literal,
        )
    ):
        return True
    if re.search(
        r"(?:不要|不想|别|不能|拒绝|不同意)(?:把|让)?(?:上限|下限|最高价|最低价)(?:改|调|升|降|放|设|定|提|压|变)"
        r"[^，。！？；]{0,10}\d+(?:\.\d+)?\s*(?:美金|美元)"
        r"|(?:上次|上一次|昨天|上周)(?:的)?(?:上限|下限|最高价|最低价)(?:原本|当时)?(?:是|为)"
        r"\s*\d+(?:\.\d+)?\s*(?:美金|美元)(?:[，,](?:不含|不包括|不算)(?:这个数|本数))?[。.!！]?$",
        raw,
    ):
        return True
    # Test the object and units before reducing "within" or "up to" to
    # an interval. A price difference or a fee isn't a product budget.
    if re.search(
        rf"\bwithin\s+\$\s*\d+(?:\.\d+)?\s+{_DIFFERENCE}"
        r"|\$\s*\d+(?:\.\d+)?\s+(?:for|on|towards?)\s+(?:(?:the|an?|my|our|that|this|its)\s+)?"
        rf"{_NON_PRODUCT}\b"
        rf"|\b{_NON_PRODUCT}\b[^,;.?!\d]{{0,28}}\b(?:stop(?:ping)? at|(?:top|topping|max|maxing) out at|"
        r"draw the line at|without going (?:over|above|under|below))\s+\$\s*\d"
        rf"|\b{_OTHER_COST}\b(?: costs?| fees?| prices?)?,? (?:is |are |of |for |stays? |should be )?"
        r"(?:(?:within|up to|capped at|at most|under|below|over|at least|above|(?:up )?through|as much as) )?\$\s*\d"
        r"|\b(?:as much as|through) \$\s*\d+(?:\.\d+)? (?:or (?:more|above)|over|under|above|below|apart|from)\b"
        r"|\$\s*\d+(?:\.\d+)?\s*(?:(?:more|less|extra|additional|or so)\b|\+\s*(?:tax|shipping|delivery)\b|per (?:month|week|hour|year)\b)"
        r"|(?:运费|邮费|配送费|税费|手续费|优惠|折扣|差价|整单|订单总价)[^，,。！？；\d]{0,12}\d+(?:\.\d+)?\s*(?:美元|美金)",
        raw,
        re.IGNORECASE,
    ):
        return True
    # Approximate totals and tax adjustments do not specify an exact bound.
    if re.search(
        r"\b(?:around|roughly|about|approximately|estimate of)\s+(?:a |an )?(?:\$\s*|usd )\d"
        r"|\$\s*\d+(?:\.\d+)?\s+(?:plus|minus)\s+(?:tax|shipping|delivery)\b"
        r"|(?:大概|大约|约为?|差不多)\s*\$?\s*\d+(?:\.\d+)?\s*(?:美元|美金)"
        r"|\d\s*(?:美元|美金)\s*(?:左右|上下)"
        r"|(?:税费|运费|邮费|配送费|手续费)(?:的)?(?:预算|上限|最高|最低|最多|限价|价格|下限|[低高大小多少]于)[^，,。！？；]{0,12}\d",
        raw,
        re.IGNORECASE,
    ):
        return True
    # Relative adjustments, discounts and separate fees are not absolute
    # product prices. Block them for the learned-operator fallback as well.
    if re.search(
        r"\bby\s+(?:(?:up to|down to|at most|at least|under|over|more than|less than)\s+)?\$\s*\d"
        r"|\$\s*\d+(?:\.\d+)?\s+(?:off|discount|shipping|delivery|tax)\b"
        r"|\b(?:on|for) (?:the )?(?:shipping|delivery|postage|tax)\b.{0,24}\$\s*\d"
        r"|\$\s*\d+(?:\.\d+)?.{0,24}\b(?:on|for) (?:the )?(?:shipping|delivery|postage|tax)\b"
        rf"|\b(?:shipping|delivery|postage|tax) (?:cost|fee|{_LIMIT})\b[^,;.!?]{{0,64}}\$\s*\d"
        r"|(?:优惠|运费|邮费|折扣|减掉|加上|再加)\s*\d+(?:\.\d+)?\s*(?:美元|美金)",
        _qualified_limits(raw.casefold()),
        re.IGNORECASE,
    ):
        return True
    # Excluding a whole interval creates two disjoint ranges. The catalog
    # can express one interval, so ask for a supported bound instead.
    if re.search(_EXCLUDE + rf"(?:between\s+{AMOUNT}|{_RANGE.pattern})", raw.casefold().replace("’", "'")):
        return True
    if re.search(
        r"[−-]\s*(?:\$\s*\d|\d+(?:\.\d+)?\s*(?:美元|美金|元|usd|dollars?))",
        _RANGE.sub(" ", raw),
        re.IGNORECASE,
    ):
        return True
    if re.search(
        r"\b(?:ca?|au?|nz|hk|sg)\$\s*\d|\b(?:cad|aud|nzd|hkd|sgd|jpy|inr)\s*\$?\d|\d\s*(?:cad|aud|nzd|hkd|sgd|jpy|inr)\b|"
        r"\b(?:canadian|australian|new zealand|hong kong|singapore) dollars?\b|"
        r"[€£¥￥]\s*\d|\d\s*(?:欧元|英镑|(?:元\s*)?人民币|日元|港元|港币|加元|澳元|eur|gbp|cny|rmb|euros?|pounds?|yen|yuan)|"
        r"(?:eur|gbp|cny|rmb|人民币)\s*\d|(?:预算|超过|低于|高于|上限|最多)\s*[-负]\s*\d"
        r"|[零一二两三四五六七八九十百千万]+\s*(?:美元|美金|元)"
        r"|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|[a-z]+teen|"
        r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)\s+(?:dollars?|usd)\b",
        raw,
        re.IGNORECASE,
    ):
        return True
    if re.search(r"\$\s*-|(?:budget|under|over|at most|at least|below|above|[<>]=?)\s*-\s*\$?\d", text):
        return True
    values = {m[2] for m in _BOUND.finditer(text)}
    return any(not re.fullmatch(r"\d{1,8}(?:\.\d{1,2})?", n) for n in values)


def invalid_budget(raw: str, text: str) -> bool:
    """Do not silently ignore an unsupported currency, invalid amount or unparsed dollar amount."""
    if unsupported_amount(raw, text):
        return True
    unbound = _BOUND.sub(" ", text)
    values = {Decimal(m[2]) for m in _BOUND.finditer(text)}
    literals = re.findall(r"\$\s*(\d+(?:\.\d+)?)", unbound)
    literals.extend(re.findall(r"(\d+(?:\.\d+)?)\s*(?:美元|美金)", raw))
    return any(
        not re.fullmatch(r"\d{1,8}(?:\.\d{1,2})?", number) or Decimal(number) not in values
        for number in literals
    )


# A learned operator for a noncanonical amount is only a proposal. The same message
# must independently support the direction and strictness before the executor can bind it.
_MONETARY_EVIDENCE = {
    "le": r"\b(?:(?:price|budget|spending) cap|ceiling|limit|maximum|upper bound|highest (?:we|i)(?:'ll| can| will) (?:spend|pay|go)|most i can|all i (?:have|can afford))\b|天花板|上限|极限|最多|至多|封顶|到顶|再贵不行",
    "lt": r"\b(?:already too (?:much|expensive|high)|strictly less)\b|必须低于|就太贵|必须不到",
    "ge": r"\b(?:floor|minimum|least i can)\b|下限|最少|起步",
    "gt": r"\b(?:already too (?:little|cheap|low)|strictly greater)\b|必须高于|就太便宜",
}


# Less canonical ways to state an allocation. These phrases only license
# a model-proposed upper bound next to the actual amount. A separate
# mention of the budget elsewhere in the message is not sufficient.
_ALLOCATION = re.compile(
    r"\b(?:(?:allowance|allocation)(?: per [a-z-]{2,24})? (?:is|of|at|(?:went|moved|goes) (?:up|down) to)"
    r"|(?:i|we) (?:can|will|could|am willing to|are willing to) (?:spend|pay|afford)"
    r"|(?:set|put) aside|(?:i'm|we're|i am|we are) budgeting|(?:my |our )?highest bid (?:is|of)"
    r"|(?:cut|raise|lower|reduce|increase|change|adjust|set) (?:the |my |our )?(?:amount|allowance|allowed price) to)"
    r"\s*\$\s*\d"
    r"|\b(?:i|we)(?: have|'ve got) \$\s*\d+(?:\.\d+)? (?:each|apiece|per (?:item|unit|piece|pair)|left to spend)\b"
    r"|(?:我(?:们)?|咱们)(?:(?:在|为|给)(?:这|那)(?:一)?(?:项|件|个|次)(?:上)?)?(?:专门)?(?:预留|准备|留出)了"
    r"\s*(?:\$\s*\d|\d+(?:\.\d+)?\s*(?:美元|美金))"
    r"|(?:预算|限价|最高价|上限)(?:是|为|按)?(?:每(?:件|条|双|对|个|只|副|套|顶|样|款)|单件)"
    r"\s*(?:\$\s*\d|\d+(?:\.\d+)?\s*(?:美元|美金))"
    r"|(?:上限|最高价|限价|预算|金额)(?:得|需要|要|可以)(?:调|改|设|降|提|加)(?:为|成|到|至)"
    r"\s*(?:\$\s*\d|\d+(?:\.\d+)?\s*(?:美元|美金))"
    r"|(?:预算|上限|限价)[，,：:]\s*含\s*(?:\$\s*\d+(?:\.\d+)?|\d+(?:\.\d+)?\s*(?:美元|美金))在内"
    r"|\d+(?:\.\d+)?\s*(?:美元|美金)(?:是|为)(?:我|我们)?(?:能接受的|能出的|能给的|愿意付的)?(?:最高价|上限|最高出价)"
    r"|(?:最高(?:只)?(?:按|给|花|接受|出(?:价)?|能出|能付)(?:是|为|到|至)?"
    r"|(?:每(?:件|个|双|条|样|款)|单件)(?:就|只)?(?:按|给|能花|能出|能付|(?:最多|允许|可以|愿意)(?:花|付|给|出)到)"
    r"|(?:预算|花费|开销|限价|额度|最高价|单价上限)(?:按|缩到|压到|缩至|收紧到|给到|调到|降到|增加到|是|为))"
    r"\s*(?:\$\s*\d|\d+(?:\.\d+)?\s*(?:美元|美金))"
)
_ALLOCATION_VETO = re.compile(
    r"\b(?:why|when|how) (?:would|did|should|could) (?:i|we)\b"
    r"|\b(?:undecided|unconfirmed|uncertain|not sure|unsure|haven't decided|still considering|perhaps|whether|wondering)\b"
    r"|\b(?:on|for|in) (?:my |our |the )?(?:last|previous|earlier) (?:order|purchase|trip)\b"
    r"|\b(?:each|per|every) (?:day|week|month|year|hour|night|person|order|shipment|delivery)\b"
    r"|\$\s*\d+(?:\.\d+)? (?:altogether|total) (?:for|between|across)\b"
    r"|\b(?:last (?:year|month|week)|yesterday|previous (?:budget|allowance)|hypothetical|hypothetically)\b"
    r"|昨天|去年|上周|每(?:天|月|周|年|人|小时|单)|一共|合计|总共|现金|存款|备用金|差价|定金|押金|维修|最低|至少|下限"
    r"|还没(?:有)?(?:想好|决定|确定|定好)|还在(?:想|考虑|犹豫)|也许|或许|不确定|上一次|上个(?:月|星期)"
)
_UNCOMMITTED = re.compile(
    rf"\b(?:{_NON_PRODUCT}|total|either|each month|used to|before|if|unless|had|was|were|previously|why|possibly|maybe|might"
    r"|exactly|exclusive|excluding|under|below|less than|over|above|more than|extra|plus|minus|additional|nearly|almost|about|off)\b"
    r"|不(?:能|想|该|要|是|打算|愿意|同意|考虑)|别|并非|没(?:有)?(?:说|同意|打算|决定)|如果|假[设如]|之前|以前|上[次回]|要是|是否|可能|考虑中|吗|[?？]"
    r"|运费|邮费|税|配送|手续费|首付|折扣|优惠|总价|整单|差额|精确|正好|恰好|必须低于|不到|少于|高于|超过|以下|以上|不含|以外"
)


def _unit_allocation(text, products):
    """A unit can be an explicit product. Do not treat time or a fee as a unit."""
    if not products:
        return False
    unit = "(?:" + "|".join(re.escape(name) for name in products) + ")"
    # "Another $X" alone could be an increment. Require a per-item
    # allocation naming the recipient in the same clause.
    amount = r"\$\s*\d+(?:\.\d+)?"
    rate = rf"(?:per {unit}|{_PER_ITEM})"
    return bool(
        re.search(
            rf"(?<![\w$+-])(?:(?:i|we)(?: have|'ve got) (?:"
            rf"{amount} (?:left |available )?per {unit}"
            rf"|(?:another |a separate )?{amount} {_PER_ITEM} (?:set aside )?for {unit})"
            rf"|there(?:'s| is) room for {amount} {rate}"
            rf"|(?:i|we) (?:can|will) (?:allow|allocate|budget) {amount} {rate}"
            rf"|(?:i'm|we're|i am|we are) (?:setting|putting) {amount} aside {rate}"
            rf"|{amount} {rate} is (?:allowed|authori[zs]ed|approved)"
            rf"(?: after (?:our |the |a )?(?:latest |last |recent )?(?:budget )?(?:change|cut|increase|decrease|reduction))?)"
            rf"(?=$|[.,;!]| and | with )",
            text,
        )
    )


def _allocation_is_committed(text: str) -> bool:
    # A separate browsing question need not make a statement about
    # spending hypothetical. Keep all words for the other vetoes, including
    # uncertainty and charges mentioned in the following sentence.
    statement = re.sub(
        r"([.!]\s+(?:(?:can|could|may) (?:i|we|you) (?:see|show|find|browse|search|look at)"
        r"|what (?:[a-z-]+ ){0,4}(?:are there|do you have|can you offer))\b[^?!.$]*)\?\s*$",
        r"\1",
        text,
    )
    # Only a trailing stock condition can be separated from the money
    # clause this way. Do not strip general conditionals or fee questions.
    statement = re.sub(r", if (?:they're|they are|it's|it is) in stock(?=[.!]|$)", ", in stock", statement)
    statement = re.sub(
        r"([，,。](?:有货|有现货|有库存)的(?:有哪[些几]款?|有什么|有哪些选择))\s*[？?]\s*$",
        r"\1",
        statement,
    )
    return not (_UNCOMMITTED.search(statement) or _ALLOCATION_VETO.search(statement))


def supports_operator(text: str, proposal: str, products=()) -> bool:
    text = text.casefold().replace("’", "'")
    if re.search(
        r"\b(?:\w+n't|not|never|no|cannot|without|remove|ignore|skip|exclude|except|on top of|in addition to|added to)\b"
        r"|不要|不看|不考虑|不限|取消|没(?:有)?(?:说|要|想|让|同意|打算|决定)",
        text,
    ):
        return False
    eligible = {k for k, pattern in _MONETARY_EVIDENCE.items() if re.search(pattern, text)}
    if _ALLOCATION.search(text) or _unit_allocation(text, products):
        if not _allocation_is_committed(text):
            return False
        eligible.add("le")
    return eligible == {proposal}


def strip_price_bounds(text: str) -> str:
    return _BOUND.sub(" ", normalize_prices(text))


def per_item_limit(raw: str) -> bool:
    """An explicit unit price cannot stand in for a joint spending limit."""
    if re.search(
        r"\b(?:total|altogether|combined|joint|shared|in all|for both)\b"
        r"|总(?:计|共|价|预算|额)|一共|合计|加起来|整套|两件一起",
        raw,
        re.IGNORECASE,
    ):
        return False
    return bool(
        re.search(
            rf"\b(?:{_PER_ITEM}|apiece|per person|unit price)\b|单价|每(?:款|件|条|双|个|人|件商品|样|顶|套|对|只|副|盒)",
            raw,
            re.IGNORECASE,
        )
    )


def price_bounds(text: str) -> dict:
    """Intersect simultaneous limits, including a strict bound at the same price."""
    result = {}
    for op, amount in _BOUND.findall(normalize_prices(text)):
        upper = op in {"<", "<=", "less than", "under", "below", "at most"}
        key = "max" if upper else "min"
        inclusive = op in {"<=", ">=", "at most", "at least"}
        price = float(amount)
        old = result.get(f"{key}_price")
        if old is None or (price < old if upper else price > old):
            result.update({f"{key}_price": price, f"{key}_inclusive": inclusive})
        elif price == old and not inclusive:
            result[f"{key}_inclusive"] = False
    return result
