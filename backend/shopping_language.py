"""Deterministic shopping phrases. Hard filters always come from the shopper's text."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from typing import Literal

from .constraints import TOPIC_GROUPS, CatalogVocabulary, Constraints
from .decisions import Choice, parse_choice
from .prices import (
    AMOUNT,
    CAP_EDIT,
    OUT_OF_STOCK_EXCLUSION,
    PRICE_NOUN,
    invalid_budget,
    normalize_prices,
    price_subject,
    strip_price_bounds,
)

# The catalog is English. Translate a small shopping vocabulary for the local demo.
_ZH_ITEMS = {
    "双肩背包": "backpacks",
    "双肩包": "backpacks",
    "包包": "bags",
    "箱包": "bags",
    "包类": "bags",
    "斜挎包": "messenger bag",
    "邮差包": "messenger bag",
    "单肩挎包": "messenger bag",
    "电脑包": "laptop bag",
    "笔记本包": "laptop bag",
    "手包": "clutch",
    "手拿包": "clutches",
    "旅行包": "duffel bag",
    "旅行袋": "duffel bag",
    "手机包": "mobile pouch",
    "平角内裤": "boxers",
    "三角内裤": "briefs",
    "印度紧腿裤": "churidar",
    "印度长巾": "dupatta",
    "内衣背心": "innerwear vests",
    "背心": "vest",
    "仿牛仔打底裤": "jeggings",
    "印度长衫套装": "kurta sets",
    "印度长衫": "kurtas",
    "印度短衫": "kurtis",
    "家居短裤": "lounge shorts",
    "保暖围脖": "mufflers",
    "围脖": "mufflers",
    "宽褶裤": "patiala",
    "印度灯笼裤": "salwar",
    "纱丽": "sarees",
    "鞋配件": "shoe accessories",
    "女上衣": "tops",
    "男士贴身平角裤": "trunk",
    "长款上衣": "tunics",
    "挎包": "messenger bag",
    "背带": "suspenders",
    "浴袍": "bath robe",
    "文胸": "bra",
    "吊带背心": "camisoles",
    "紧身裤": "leggings",
    "打底裤": "leggings",
    "睡裙": "nightdress",
    "长筒袜": "stockings",
    "运动套装": "tracksuits",
    "运动凉鞋": "sports sandals",
    "七分裤": "capris",
    "披肩": "stoles",
    "配饰礼盒": "accessory gift set",
    "棒球帽": "baseball cap",
    "鸭舌帽": "caps",
    "针织衫": "sweaters",
    "半身短裙": "skirts",
    "短裙": "skirts",
    "首饰套装": "jewellery set",
    "珠宝套装": "jewellery set",
    "长款罩衫": "tunics",
    "长罩衫": "tunics",
    "吊坠": "pendant",
    "项链": "necklace and chains",
    "手镯": "bangle",
    "手套": "gloves",
    "皮带": "belts",
    "腰带": "belts",
    "围巾": "scarves",
    "袜子": "socks",
    "高跟鞋": "heels",
    "领带": "ties",
    "运动裤": "track pants",
    "运动长裤": "track pants",
    "西裤": "trousers",
    "戒指": "ring",
    "耳环": "earrings",
    "卫衣": "sweatshirts",
    "半身裙": "skirts",
    "睡衣套装": "night suits",
    "家居裤": "lounge pants",
    "平底鞋": "flats",
    "人字拖": "flip flops",
    "正装鞋": "formal shoes",
    "正装皮鞋": "formal shoes",
    "商务皮鞋": "formal shoes",
    "凉鞋": "sandals",
    "袖扣": "cufflinks",
    "毛衣": "sweaters",
    "手链": "bracelet",
    "毛衫": "sweaters",
    "背包": "backpacks",
    "书包": "backpacks",
    "运动鞋": "sports shoes",
    "跑鞋": "running shoes",
    "休闲鞋": "casual shoes",
    "鞋子": "shoes",
    "鞋": "shoes",
    "跑步": "running",
    "短裤": "shorts",
    "长裤": "trousers",
    "手表": "watches",
    "腕表": "watches",
    "衬衫": "shirts",
    "连衣裙": "dresses",
    "外套": "jackets",
    "夹克": "jackets",
    "牛仔裤": "jeans",
    "帽子": "caps",
    "钱包": "wallets",
    "手提包": "handbags",
    "太阳镜": "sunglasses",
    "墨镜": "sunglasses",
    "t恤": "tshirts",
}
_ZH = {
    **_ZH_ITEMS,
    "具体是": "specifically",
    "特指": "specifically",
    "阿迪达斯": "adidas",
    "阿迪": "adidas",
    "耐克": "nike",
    "彪马": "puma",
    "黑色": "black",
    "白色": "white",
    "蓝色": "blue",
    "红色": "red",
    "棕色": "brown",
    "粉色": "pink",
    "绿色": "green",
    "灰色": "grey",
    "银色": "silver",
    "金色": "gold",
    "米色": "beige",
    "橙色": "orange",
    "卡其色": "khaki",
    "酒红色": "maroon",
    "米白色": "cream",
    "奶油色": "cream",
    "藏蓝色": "navy blue",
    "黄色": "yellow",
    "紫色": "purple",
    "颜色不限": "any color",
    "不限颜色": "any color",
    "不要限制颜色": "any color",
    "不用限制颜色": "any color",
    "品牌不限": "any brand",
    "不限品牌": "any brand",
    "不要限制品牌": "any brand",
    "不用限制品牌": "any brand",
    "取消预算": "remove budget",
    "不限价格": "any price",
    "价格不限": "any price",
    "不限价钱": "any price",
    "不限制价格": "any price",
    "价格不变": "same budget",
    "同样的颜色": "same color",
    "相同颜色": "same color",
    "同色": "same color",
    "原来的颜色": "same color",
    "不限预算": "remove budget",
    "预算不限": "remove budget",
    "预算不变": "same budget",
    "保留预算": "same budget",
    "条件不变": "same filters",
    "颜色不变": "same color",
    "库存不限": "any availability",
    "不限库存": "any availability",
    "有没有货都行": "any availability",
    "有没有货无所谓": "any availability",
    "有无现货都行": "any availability",
    "和": "and",
    "或者": "or",
    "或": "or",
    "有货": "in stock",
    "有存货": "in stock",
    "有库存": "in stock",
    "现在能买到": "in stock",
    "现在就能买": "in stock",
    "可以直接发货": "in stock",
    "能发货": "in stock",
    "能马上发货": "in stock",
    "随时可以发货": "in stock",
    "没现货不行": "in stock",
    "不含预售": "in stock",
    "现货": "in stock",
    "有货可发": "in stock",
    "能马上发": "in stock",
    "直接发货": "in stock",
    "立即发货": "in stock",
    "能现发": "in stock",
    "能现在发": "in stock",
    "能立刻发": "in stock",
    "有得卖": "in stock",
    "去掉缺货的": "in stock",
    "排除缺货": "in stock",
    "不要断货": "in stock",
    "不看缺货": "in stock",
    "缺货的别给我": "in stock",
    "库存充足": "in stock",
    "去掉卖光的": "in stock",
    "卖光的去掉": "in stock",
    "只留有货的": "in stock",
    "排除": "exclude",
    "不要": "exclude",
    "别要": "exclude",
    "别选": "exclude",
    "排除掉": "exclude",
    "不想要": "exclude",
    "不是": "not",
    "而是": "instead",
    "不含": "exclude",
    "类似": "similar",
    "相似": "similar",
    "原图": "original photo",
    "上传的图片": "uploaded photo",
    "上传的照片": "uploaded photo",
    "上传的图": "uploaded photo",
    "这张照片": "this photo",
    "这张图": "this photo",
    "同款": "similar",
    "像它": "similar",
    "更便宜": "cheaper",
    "价格低一点": "cheaper",
    "太贵": "cheaper",
    "再便宜": "cheaper",
    "便宜一点": "cheaper",
    "便宜点": "cheaper",
    "便宜": "cheap",
    "价格最低": "lowest price",
    "价格优先": "lowest price",
    "评分优先": "highest rating",
    "最高评分": "highest rating",
    "评分最高": "highest rating",
    "评分": "rating",
    "帮我选": "help me choose",
    "哪款更好": "help me choose",
    "选哪个": "help me choose",
    "买哪个": "help me choose",
    "推荐哪": "help me choose",
    "选最便宜": "pick the cheapest",
    "挑最便宜": "pick the cheapest",
    "最便宜": "cheapest",
    "换一批": "show more",
    "下一页": "next page",
    "更多": "show more",
    "对比": "compare",
    "比较": "compare",
    "区别": "compare",
    "详情": "details",
    "前者": "former",
    "后者": "latter",
    "介绍": "details",
    "多少钱": "price",
    "材质": "material",
    "重新开始": "start over",
    "重新搜索": "new search",
    "重新找": "new search",
    "换个任务": "new search",
    "可以": "yes",
    "好的": "yes",
    "同意": "yes",
    "不用": "no",
    "不需要": "no",
    "是的": "yes",
    "下单": "checkout",
    "购买者": "buyer",
    "购买": "checkout",
    "不行": "no",
    "你好": "hello",
    "谢谢": "thanks",
}
_ZH_PATTERN = re.compile("|".join(sorted(_ZH, key=len, reverse=True)))
_SHORT_COLOR = re.compile(r"(?<!网)([红黄蓝黑白绿棕粉灰紫])(?=的|" + "|".join(_ZH_ITEMS) + ")")
_ZH_LABEL = "(?:" + "|".join(sorted(_ZH_ITEMS, key=len, reverse=True)) + "|表|鞋|包|选项|商品|结果)"
_ZH_NAMED_PAIR = re.compile(
    rf"({_ZH_LABEL})([一二三四五六七八九十])(?:和|与|、|跟|对比|比)\1([一二三四五六七八九十])(?![十百元折岁])"
)
_SHOWN = r"(?:这(?:些|一?[批组页])|这几[个款件双条套对只副盒])"
_CARD_UNIT = r"[个件款双副条顶只块种样把枚套对盒]"
_POSITION_TERMS = (
    ("最前面|最靠前|最前|开头|排头|打头|最上面|最上边", "first"),
    ("正中间|中间|正中|居中|当中", "middle"),
    (
        "最末尾|末尾|结尾|尾端|末端|最靠后|最后面|最后|最末|最底下|最下面|最下边|底下|末位|尾(?=件|款|双|条|套)",
        "last",
    ),
)
_LOCATION = "(" + "|".join(term for term, _ in _POSITION_TERMS) + ")"
_LOCATION_PAIR = re.compile(rf"{_LOCATION}(?:和|与|跟|、){_LOCATION}的?(?:这|那)?[两二2]{_CARD_UNIT}")
_ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth"]
_CARDINALS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
_INDEX = r"(?:\d+|" + "|".join(_CARDINALS) + r")\b"
_ADJACENT = (
    r" (?:with|and|vs|against|or) (?:the )?(?:item|result|one|option) "
    r"(?:just |right |immediately )?"
)
_NUMBERS = "零一二三四五六七八九十"
_STOCK_OPTIONAL = r"no need to require (?:in[ -])?stock"
# An absence of obligation is not positive evidence of availability.
# This mask alone never authorizes relaxing a saved filter.
STOCK_CONCESSION = re.compile(
    r"\b(?:whether (?:they are |it's |it is |they're )?(?:in[ -]stock|available) or (?:not|unavailable)"
    r"|no need to (?:insist on|limit (?:the )?(?:choices|results|options) to) (?:in[ -]stock|stock on hand|stock|availability)"
    r"|(?:don't|do not) (?:restrict|limit|narrow) (?:the |our |my )?(?:selection|results|choices|options|list) to "
    r"(?:(?:items|pieces|pairs|products|those|ones) (?:that are )?)?(?:in[ -]stock|available)"
    r"|(?:need not|needn't|(?:do not|don't|does not|doesn't) (?:need|have) to) be "
    r"(?:in[ -]stock|available)|(?:do not|don't) require (?:them to be )?(?:in[ -]stock|availability)"
    r"|without (?:checking|considering|filtering (?:by|on)) (?:the )?(?:availability|stock)"
    r"|without (?:its |their |the |that )?(?:(?:previous|old) )?(?:(?:in[ -])?stock|availability) (?:condition|filter|requirement|restriction))\b"
    r"|不带(?:上|入)?(?:先前的|之前的|原来的)?(?:库存|现货|有货)(?:条件|限制|要求|筛选)"
    r"|(?:别|不要|不必|不用|无需|不需要|不(?=筛|要求|再))(?:再|另外)?(?:筛选?|限定|要求|只看|只要|只列|只找|只选|限制为|看是否)(?:一定|必须)?(?:有库存|有现货|有货|现货|库存)"
    r"|(?:库存|现货|有货)(?:条件|要求|限制|筛选|这条)?(?:这次|这回)?不(?:跟|带|搬)(?:过去|过来|上|走)"
    r"|(?:别|不要|不用|不需要|无需)(?:有|加)?(?:库存|现货|有货)(?:条件|要求|限制|筛选)(?!去掉|取消|撤|删除)"
    r"|(?:不需要|不必|不用)(?:有货|有库存|有现货)(?=也(?:行|可以))"
    r"|(?:(?:不用|不必|无需|不需要)(?:再)?(?:查|查询|看|检查|都有|都是)(?:现货|库存)|"
    r"(?:库存|现货)(?:要求|条件|限制|筛选)(?:这次|现在)?(?:可以)?不用了|"
    r"(?:不要|别|不必|不用)(?:再|另外)?(?:加|加上|带上|附加|设置|设)(?:现货|库存|有货)(?:条件|限制|筛选|要求))",
    re.IGNORECASE,
)
# A separate, final refusal to remove a filter can accompany a
# different product request. The isolated refusal still goes through
# protected_action, as does any question or conflict about availability.
_KEEP_STOCK_SUFFIX = re.compile(
    r"(?:[,.;，。；]|\band)\s*(?:(?:please )?(?:don't|do not|never) (?:drop|remove|cancel) "
    r"(?:the |my |that )?(?:in[ -])?(?:stock|availability) (?:filter|condition|restriction|requirement)"
    r"|(?:请|不过)?(?:不要|别|不能)(?:去掉|取消|删除|解除|撤销)(?:库存|现货)(?:条件|限制|要求|筛选))"
    r"[.。!！\s]*$",
    re.IGNORECASE,
)


def _independent_stock_veto(raw: str) -> bool:
    text = raw.replace("’", "'")
    match = _KEEP_STOCK_SUFFIX.search(text)
    if not match:
        return False
    other = text[: match.start()]
    return confirmation_reply(other) is None and not re.search(
        r"\b(?:stocks?|availability|available|unavailable|preorders?|sold out|on hand)\b|库存|有货|现货|缺货|没货|无货",
        other,
        re.IGNORECASE,
    )


_CLEAR = {
    "color": r"\b(?:any colou?r|all colou?rs|no colou?r preference|(?:remove|drop) (?:the )?colou?r(?: filter| restriction)?|no longer mind the colou?r)\b",
    "brand": r"\b(?:any brand|all brands|remove (?:the )?brand(?: filter)?)\b",
    "stock": r"\b(?:any availability|include (?:all stock|preorders?|out of stock|sold out)|(?:remove|drop) (?:the )?stock(?: filter)?|"
    r"no (?:in[ -])?stock (?:filter|requirement|restriction)|any stock status|all stock statuses|"
    r"(?:stock(?: status)?|availability) (?:is (?:unrestricted|open(?=[,.!;]|$))|unrestricted|can be anything|"
    r"(?:doesn't|won't) matter)|"
    r"(?:ignore|regardless of) (?:the )?(?:availability|stock status|stock|what(?:'s| is) in stock)|"
    r"(?:remove|drop) (?:just |only )?(?:the )?(?:in stock|availability (?:requirement|filter|restriction)|"
    r"requirement (?:that )?(?:they be |it be )?in stock)|"
    r"(?:out of stock|sold out) (?:is |are )?(?:fine|okay|ok))\b",
    "budget": r"\b(?:(?:remove|drop|ignore|clear|lift) (?:only |just )?(?:the |my |that )?(?:budget|price(?: limit| cap| filter| restriction| constraint)?)|"
    r"take (?:the |my |that )?budget off|let go of (?:the |my |that )?(?:budget|price limit)|"
    r"any (?:price|budget)|no (?:budget|price limit|limit on (?:the )?price))\b",
}
_COMPARE = re.compile(
    r"\b(?:compare|comparison|vs|versus|side[ -]by[ -]side|differences?|cheapest|which (?:is|one|of))\b"
)
_COMPOUND = re.compile(
    r"\b(?:(?:and |then )?(?:then )?(compare|tell me about|show details for)|"
    r"(?:and |then )(?:then )?(?:pick|choose|select|help me choose))\b"
)
_SHOES, _BAGS = TOPIC_GROUPS["shoes"], TOPIC_GROUPS["bags"]
_FAMILIES = {r"\b(?:shoes?|sneakers?)\b": _SHOES, r"\bbags?\b": _BAGS}
# A generic search uses a small default set. An existing page can contain a
# more specific member which is outside that set (e.g. flats or clutches).
_FAMILY_MEMBERS = {
    _SHOES: _SHOES | {"heels", "flats", "sandals", "sports_sandals", "flip_flops"},
    _BAGS: _BAGS | {"clutches"},
}
# A plain noun can label a card in a more specific search. Keep this
# relation separate from the catalog keys used to start or restore lists.
_CARD_NAMES = {
    "lounge_shorts": "shorts",
    "sports_sandals": "sandals",
    "camisoles": "innerwear_vests",
    "stockings": "socks",
    "tshirts": "shirts",
}
_FILLERS = re.compile(
    r"\b(?:a|an|the|for|to|i|my|me|please|can|could|you|show|find|looking|search|want|need|would|like|"
    r"just|make|it|ones?|only|actually|instead|prefer|change|switch|now|same|keep|also|still|and|or|but|try|"
    r"how|what|about|am|recommend|recommendations?|get|give|options?|available|suggest|see|some|do|have|any|"
    r"in stock|in|that|those|with|exclude|excluding|except|not|avoid|without|no|this|these|of|are|is|"
    r"something|products?|items?|under|than|less|more|above|below|up|budget|price|new search)\b"
)


def _number(text: str) -> int:
    if text == "两":
        return 2
    return _NUMBERS.index(text) if text in _NUMBERS else int(text[:6])


def confirmation_reply(raw: str) -> str | None:
    """Interpret the unmodified reply. Translation may discard negation and question marks."""
    reply = " ".join(raw.lower().replace("’", "'").split()).strip(" !.,，。！")
    if re.fullmatch(
        r"yes(?:,? please)?|sure|ok(?:ay)?|agreed|i agree|(?:当然)?可以|好(?:的)?[啊呀]?|同意|确认|是的",
        reply,
    ):
        return "accept"
    if re.search(r"(?:还?没(?:有)?(?:决定|想好)|不确定).{0,12}(?:能不能|要不要|是否|能否)", reply):
        return "uncertain"
    if re.fullmatch(r"no(?:,? (?:thanks|thank you))?|不用[了]?|不需要|不行|不|算了", reply):
        return "decline"
    if re.search(
        r"不(?:要|用|同意|可以|允许|想|能|行)|别(?:把(?:库存|现货)|取消|放宽|去掉|解除|拿掉|动)|保留(?:原来的)?预算"
        r"|(?:没有|没)(?:说|让|要求|允许|答应|同意)|(?:无意|拒绝)(?:取消|移除|去掉|放宽)"
        r"|\b(?:do not|don't|didn't|wouldn't|never|cannot|can't|not)\b|^no[, ]+(?!budget|price (?:limit|cap)|more than)"
        r"|\bkeep (?:the |my )?(?:budget|price limit|price cap)\b",
        reply,
    ):
        return "decline"
    if (
        "?" in reply
        or "？" in reply
        or re.search(
            r"吗$|不确定|还没|再想|犹豫|考虑一下|也许|要不要|能否|可否|\b(?:maybe|unsure|whether|perhaps|let me think|"
            r"need to (?:decide|think)|might|have to think|undecided)\b",
            reply,
        )
    ):
        return "uncertain"
    return None


# Compound stock clauses can place the restriction before its field
# ("remove the filter on availability") or use a separable verb. They
# still require an instruction about the filter itself, not an unrelated
# feature such as a back-in-stock notification.
_STOCK_RULE = r"(?:condition|filter|requirement|restriction|rule|constraint)"
_STOCK_NAME = r"(?:(?:in[ -])?stock(?: on hand)?|availability)"
STOCK_REMOVAL = re.compile(
    rf"\b(?:"
    rf"(?:lift|remove|drop|eliminate|cancel|waive|forget) (?:(?:the|that|my|our|old|previous) ){{0,2}}{_STOCK_RULE} (?:on|about|for|of) (?:being )?{_STOCK_NAME}"
    rf"|(?:turn|switch|take) (?:the |that |my |our )?{_STOCK_NAME} {_STOCK_RULE} off"
    rf"|(?:turn|switch) off (?:the |that |my |our )?{_STOCK_NAME} {_STOCK_RULE}"
    rf")\b",
    re.IGNORECASE,
)


_STOCK_RELEASE = re.compile(
    r"(?<!别)(?<!不)(?:(?:(?:不用|不必|无需)(?:再)?(?:管|看(?=有没有|有无|是否)|考虑|在乎|在意|要求|限制|限定)|不(?:管|在乎|在意|限制|限定))"
    r"(?:有没有(?:现货|货)|有无(?:库存|现货)|是否有货|库存|现货)"
    r"|(?:对)?(?:库存|现货)(?:状态|情况)?(?:没(?:有)?要求|不做要求|不作要求|不限|随意|不管|无所谓)|不限(?:库存|现货)"
    r"|(?:是否有货的?|库存|现货)(?:条件|限制|要求|那条|这一条|这条)(?:这次|这回|现在|暂时)?"
    r"(?:先)?(?:去掉|拿掉|取消|解除|清掉|不要|不用|不再用)(?!不|取消|去掉|移除|动|变)"
    r"|(?:(?:有没有|有无|是否有)(?:现货|库存|货)|(?:现货|库存)(?:有无|是否充足)|有货没货)"
    r"(?:均可|都不限制|(?:都|均)(?:没关系|可以|行|无所谓)))"
)


def _separate_stock_question(raw: str) -> str:
    """Separate an independent shopping question from an explicit stock edit."""
    if raw.count("?") + raw.count("？") != 1:
        return raw
    parts = [p for p in re.split(r"(?<=[.!。！?？])\s*", raw.strip()) if p]
    # A trailing, inclusive stock range can modify a shopping question.
    # A question about permission to change a filter must still stop here.
    if len(parts) == 1 and parts[0].endswith("?"):
        query, sep, tail = parts[0][:-1].rpartition(",")
        if (
            sep
            and re.match(
                r"(?:can|could|may) (?:i|we|you) (?:please )?(?:see|get|shop for|find|list|browse|show|price)\b",
                query,
                re.IGNORECASE,
            )
            and not re.search(
                r"\b(?:stock|availability|available|sold out|change|drop|remove|if|unless|maybe|should|or)\b",
                query,
                re.IGNORECASE,
            )
            and re.fullmatch(
                r"(?:any availability|all stock statuses|any stock status|regardless of (?:what(?: is|'s) in stock|stock|availability)"
                r"|without (?:any |the )?(?:in[ -]stock|stock|availability) (?:filter|restriction|requirement))",
                tail.strip(),
                re.IGNORECASE,
            )
        ):
            return parts[0][:-1]
    if (
        len(parts) == 2
        and parts[0].endswith(("？", "?"))
        and re.search(r"(?:查|搜|选|找|看|挑|换到|切到)", parts[0])
        and not re.search(r"有货|库存|现货|没货|缺货|去掉|取消|要不|还没|不确定|如果|是否需要", parts[0])
        and re.fullmatch(
            r"(?:(?:只|仅)(?:沿用|留|保留|带|用)(?:这个|之前的|原来的)?(?:预算|价格?|限价|上限|限额)[，,]?)?"
            r"(?:(?:这次|这回)?(?:库存|现货)(?:状态|条件|限制|要求)?(?:不限|无所谓|不作要求|不(?:必|用)(?:再)?(?:查|管|筛选|考虑))|不限库存)[。！!]?",
            parts[1],
        )
    ):
        # Remove the polite modal only at the start of a request to shop.
        # In particular, "不能" by itself and a later refusal still count.
        parts[0] = re.sub(
            r"^(?:请问[，,]?)?(?:能不能|能否|可否)(?=(?:帮我|给我|再|让我|先|直接)*(?:查|搜|选|找|看|挑|换到|切到))",
            "",
            parts[0][:-1],
        )
    # A polite request for a list can end in a question mark. A standalone
    # instruction after it is unambiguous only if the two do not conflict.
    if (
        len(parts) == 2
        and re.match(
            r"(?:(?:can|could|may|would) (?:we|i|you) (?:please )?(?:find|see|show|get|search|price|revisit|reopen|return|go back|pull up|shop for)\b"
            r"|are there\b|(?:with [^?!,]+, )?what [^?!,]+ (?:can|would|do|could) you (?:suggest|recommend|find|show)\b)",
            parts[0],
            re.IGNORECASE,
        )
        and parts[0].endswith("?")
        and not re.search(
            r"\b(?:stocks?|stocked|availability|available|sold out|preorder|if|unless|permission|should|allowed|maybe|remove|cancel|drop|ignore|change|release|without|restrictions?|filters?)\b",
            parts[0],
            re.IGNORECASE,
        )
        and (
            STOCK_REMOVAL.fullmatch(parts[1].rstrip(".!"))
            or re.fullmatch(
                r"(?:(?:(?:i|we) )?(?:just|only) (?:need |want )?(?:that|the) (?:price )?(?:rule|limit|ceiling|budget|restriction),? )?"
                + _CLEAR["stock"]
                + r"(?: (?:on|for) (?:these|those|this|this (?:list|search|page)))?",
                normalize(parts[1]),
            )
        )
    ):
        parts[0] = parts[0][:-1]
    for i, sentence in enumerate(parts):
        if not i or not sentence.endswith(("?", "？")):
            continue
        before = normalize(" ".join(parts[:i]))
        if not re.search(_CLEAR["stock"], before):
            continue
        if re.search(
            r"\b(?:stock|availability|restriction|filter|limit|budget)\b|库存|现货|限制|预算",
            sentence,
            re.IGNORECASE,
        ):
            continue
        # Keep the words intact so a refusal or any uncertainty still
        # prevents the edit. This cannot convert the message into assent.
        if len(set(positions(normalize(sentence), 3))) >= 2:
            parts[i] = sentence[:-1]
    return " ".join(parts)


# A plan to reconsider an inventory setting is not a change to it.
# Check this on the original text before normalizing a positive phrase.
_STOCK_RESERVATION = re.compile(
    r"\b(?:not now|maybe later|in the future|later on|used to (?:allow|accept|include)|"
    r"(?:stock|availability)(?: filter| restriction)? (?:later|tomorrow)|"
    r"(?:what|how|only) if (?:we |you |i )?(?:waive|drop|lift|ignore|include|allow)|"
    r"hesitant|reluctant|unsure|wonder(?:ing)? (?:whether|if)|might|mustn['’]t|"
    r"said to|no permission|(?:don['’]t|do not) (?:just )?assume|(?:no[ -]?one|nobody) (?:asked|told)|refuse[ds]? to|"
    r"(?:haven['’]t|hasn['’]t|never|not) (?:yet )?(?:asked|authori[sz]ed|approved|agreed))\b"
    r"|(?:没(?:有)?(?:同意|答应|允许)|不同意|不赞成|假如|假设|如果|怎么能|不是说|不应该|不一定要|"
    r"是否(?=应|该|去|撤|要|能|可以|可否|接受|允许|取消)|不打算|还没决定|等以后|打算以后|不接受)"
    r"[^。！；]{0,14}(?:库存|现货|缺货|没货|无货|售罄|售完|断货|有货)"
    r"|(?:原先|上周|上份|上回|当时|以前)[^，。！？；]{0,8}(?:接受|允许|看过|列出|能看|考虑)"
    r"|(?:不要|不想|别)(?:再)?(?:不(?:再|限|要|筛|看|管)|别管)[^，。；！]{0,8}(?:库存|现货|有货)"
    r"|库存(?:有限|紧张|不足|不够|告急)|(?:库存|现货)(?:要求|限制)?以后",
    re.IGNORECASE,
)


def stock_reservation(raw: str) -> bool:
    return bool(_STOCK_RESERVATION.search(raw))


def filter_reply(raw: str, clear: set[str]) -> str | None:
    """Keeping the budget can accompany an explicit release of another, independent slot."""
    if "stock" in clear:
        if stock_reservation(raw):
            return "decline" if confirmation_reply(raw) == "decline" else "uncertain"
        if re.search(
            r"(?:别|不许|不准|不允许|不可以|拒绝|反对)[^，。；？！]{0,16}(?:取消|解除|放开|放宽|清除|改成|变成|撤销|去掉|移除|忽略)(?:[^，。；？！]{0,8}(?:现货|有货|库存))",
            raw,
        ):
            return "decline"
        if clear == {"stock"}:
            raw = _separate_stock_question(raw)
        raw = _STOCK_RELEASE.sub("库存不限", raw)
        # A bare “no stock filter” names the slot. Keep separate refusals intact.
        raw = re.sub(
            rf"^\s*(?:{_STOCK_OPTIONAL}|no (?:in[ -])?stock (?:filter|requirement|restriction))\b",
            "any availability",
            raw,
            flags=re.IGNORECASE,
        )
    if clear and "budget" not in clear:
        raw = re.sub(r"(?:不要|不用)限制(品牌|颜色)", r"\1不限", raw)
        raw = re.sub(
            r"保留(?:原来的)?预算|\bkeep (?:the |my )?(?:budget|price limit|price cap)\b",
            "same budget",
            raw,
            flags=re.IGNORECASE,
        )
    return confirmation_reply(raw)


def _mask_en_search_numbers(text: str) -> str:
    """Mask an index into a time-ordered list before converting product numbers to #n."""
    if not re.search(r"\b(?:search(?:es)?|quer(?:y|ies)|categor(?:y|ies))\b", text):
        return text
    # The order can come before or after the collection noun. Do not
    # consume labels like 'item 2' or an ordinal qualifying a product.
    noun = r"(?:search(?:es)?|quer(?:y|ies)|categor(?:y|ies))"
    order = (
        r"(?:(?:from )?newest to oldest|(?:latest|newest|most recent) first|by recency|work(?:ing)? back(?:wards)?|"
        r"(?:counting|going back|starting) from (?:the )?(?:most recent|latest)|"
        r"(?:in )?reverse (?:chronological )?order|as (?:number |#)?(?:one|1))"
    )
    numbered = rf"(?:#?\d+(?:st|nd|rd|th)?|number {_INDEX}|first|second|third|fourth|fifth|sixth)"
    # A reference point for counting dates a search. Restrict this to an
    # explicitly named history and keep product labels on either side.
    text = re.sub(
        rf"\b({noun} (?:back,? )?counting (?:[a-z]+ ){{1,7}}as )(?:number |#)?(?:one|1)\b",
        r"\1",
        text,
    )
    text = re.sub(
        rf"\b((?:searches|queries|categories) (?:[a-z]+ ){{0,4}}?){numbered} (?:one )?from (?:the )?(?:most recent|newest|latest)\b",
        r"\1",
        text,
    )
    order += r"|from (?:the )?(?:most recent|newest|latest)(?: and)?"
    text = re.sub(
        rf"\b((?:{noun}(?: [a-z]+){{0,4}}[, ]+(?:{order})|(?:{order})(?: [a-z]+){{0,6}}? {noun})"
        r"(?: on hold)?[,. ]+(?:(?:please|can|could|you|i|we|would|like|want|to|let's|now) )*"
        r"(?:reopen |open |restore |resume |revisit |bring up |pull up |pull |show me )?(?:the )?)"
        rf"{numbered}(?= (?:one|back|again|please|then|and|with)\b|[.,!?]|$)",
        lambda m: re.sub(
            r"\b(?:first|(?:in )?reverse (?:chronological )?order)\b|(?:number |#)?(?:one|1)\b", " ", m[1]
        ),
        text,
    )
    # Reopening a numbered entry in a history and opening a card on
    # the resulting page use different coordinate systems. Attach the
    # ordinal to the search verb only when it has a history antecedent.
    text = re.sub(
        rf"\b{numbered} (?:most|least) recent of (?:my |the |our )?(?:earlier |prior |saved )?{noun}\b",
        " ",
        text,
    )
    text = re.sub(
        rf"\b((?:searches|queries|categories|{noun} history|(?:most recent|last|prior) {noun})\b[^.!?;]{{0,68}}?\b"
        rf"(?:restore|reopen|resume|revisit|reinstate|return to|bring back|bring up|run) (?:the )?)"
        rf"{numbered}(?: one)?(?=$|[,.!?;]| (?:back|again|with|using|and|then|as)\b)",
        r"\1",
        text,
    )
    text = re.sub(
        rf"\b((?:searches|queries|categories)\b[^.!?;]{{0,50}}[, ]+(?:{order})[,. ]+"
        r"(?:(?:i'd|we'd|i|we|would|like|want|get|please|can|could|you|the) )*)"
        rf"{numbered} (?:one )?(?=back|restored|reopened|again)",
        r"\1",
        text,
    )
    text = re.sub(
        rf"\b(count(?:ing)? back(?:wards)? to ){numbered}(?= (?:and )?(?:reopen|restore|resume))"
        rf"|\b{numbered} entry (?=counting back|starting from)",
        r"\1",
        text,
    )
    return text


def _mask_zh_search_numbers(text: str) -> str:
    """Keep units of time and search order distinct from units of merchandise."""
    number = r"[一二三四五六七八九十两\d]+"
    text = re.sub(r"(搜索|查询|品类|类别)算第[1一](?:条|项|类|个|份|位)", r"\1按倒序", text)
    text = re.sub(r"(?:最新|最近)(?:一次|一份|的)?排(?:在)?第[一1](?![个件款\d])", "按倒序", text)
    text = re.sub(
        rf"((?:搜索|查询|品类|类别)(?:里|中)?从(?:最新|最近)(?:的)?(?:那|这)?(?:份|条|项|个)?算)"
        rf"第[一1](?:份|次|项|类)[，, ]*(?:调出|打开|恢复|看|重开)?第{number}(?:份|类|次|项)(?!商品|产品)",
        r"\1 ",
        text,
    )
    # These forms have explicit units. Mask them before 前两 and similar
    # quantities expand to sets of product positions.
    text = re.sub(rf"(?:往前|前|后|最后|上){number}(?:次|回|轮|个?(?:品类|类别|搜索|查询))", " ", text)
    text = re.sub(
        rf"(?:倒数)?第{number}(?:个|项|次|份|条)?(?:最近|保存|存下|搁下|暂停|保留|离开|先前|之前|关闭|关掉|收起|挂起|暂存|搁置|封存|的|来|我|已){{0,7}}"
        r"(?:品类|搜索|查询|类别|筛选|类)",
        " ",
        text,
    )
    # A bare position can follow an explicitly time-ordered collection.
    # Keep it if attached to a product noun, as in the second result.
    return re.sub(
        r"((?:搜索|查询|品类|类别|几类|保存的|暂存的|存下来的)(?:里|面|中|的|从|开始|目前|历史|记录|，|,)*"
        r"(?:按)?(?:时间)?(?:从)?(?:最近|最新|新到旧|新数|近到远|晚到早|后往前|往[前回]数|倒着?数|倒序)"
        r"(?:的|算|起|数|排|开始|往前|往回|，|,|按原条件|重新|重开|打开|恢复|调出|看|我想回到)*)"
        rf"第{number}(?:条|项|类|个|份|位)(?!{_ZH_LABEL}|产品|卡片|选项|物品)",
        lambda m: m[1].replace("倒序", " ") + " ",
        text,
    )


TOP_COUNT = re.compile(r"\btop (?=two\b|three\b|\d+\b)")
TOP_RATING = re.compile(r"\btop[ -](rated|rating|reviews)\b")
# A sum set aside for one catalog article becomes a ceiling only when the
# next clause explicitly says to stay within it. Do not span quantities,
# fees, rejected allocations or an unrelated second amount.
_ARTICLE_ALLOWANCE = re.compile(
    r"(?:^|(?<=[。！？；]))(?:这次|这回)?(?:我(?:们)?|咱们)?(?:还|能|打算|想|准备)?"
    rf"(?:(?:给|为)(?P<item>{_ZH_LABEL})预?留[出了]?|拿出)"
    rf"(?P<amount>\s*\d+(?:\.\d+)?\s*(?:美元|美金))(?(item)|买(?P<purchase>{_ZH_LABEL}))"
    r"(?=[，,]\s*(?:请|麻烦|帮我)?(?:只)?(?:看[看下]?|挑|找|搜|查)?(?:在)?"
    r"这(?:笔钱|个(?:数|价位|金额|额度|预算))以内(?!的?(?:不|别|就不|都不|排除)))"
)


def _browse_question(text: str, articles: re.Pattern) -> str:
    """Disambiguate a question about browsing a category from a checkout request."""
    if "check out" not in text.lower() or re.search(
        r"\b(?:cart|basket|orders?|checkout|payment|pay|buy|purchase|transaction)\b", text, re.IGNORECASE
    ):
        return text

    def browsing(match):
        noun = match[2].lower().replace("-", " ")
        return match[1] + "browse " + match[2] if articles.fullmatch(noun) else match[0]

    # Keep bare "check out", imperatives, individual items and any
    # transaction language for the read-only guard. The model sees the
    # original request and decides what to search for.
    return re.sub(
        r"\b((?:can|could|may) (?:i|we) (?:also |please )?)check out ([a-z-]+(?: [a-z-]+){0,4})(?=\s*\?)",
        browsing,
        text,
        flags=re.IGNORECASE,
    )


def _shopping_advice(raw: str, text: str, refs: list[int], count: int) -> str:
    """Keep first-person shopping intent distinct from instructions to place an order."""
    if (
        "buy the" not in text
        or not text.isascii()
        or len(set(refs)) < 2
        or any(i < 1 or i > count for i in refs)
        or len(re.findall(r"\bbuy\b", text)) != 1
        or not re.search(r"\b(?:which|what)\b[^.!?]*\?", raw, re.IGNORECASE)
        or re.search(
            r"\b(?:cart|basket|orders?|checkout|check out|payment|pay|purchase|transaction|ship|delivery|place)\b",
            text,
        )
    ):
        return text
    # Only normalize the shopper's own stated intention. A second
    # command, a request to act for them and imperatives stay protected.
    return re.sub(
        r"\b((?:i|we) (?:need|want|plan|intend|hope) to )buy (?=the (?:cheaper|cheapest|less expensive|least expensive|(?:better|higher|best|highest)[ -]rated)\b)",
        r"\1consider ",
        text,
    )


def normalize(message: str) -> str:
    text = message.strip().lower().replace("gray", "grey").replace("’", "'")
    text = re.sub(r"^(?:算了|不找了)[，。,\s]*(?=帮我|我想|找|换|看看)", "new search ", text)
    text = re.sub(r"^(?:start a new search|forget (?:it|that))\b[,]?", "new search ", text)
    text = TOP_COUNT.sub("first ", text)
    text = TOP_RATING.sub(r"highest \1", text)
    text = re.sub(
        r"\bcompare (?:item |option |number |product )?#?(\d+) to #?(\d+)\b",
        r"compare #\1 and #\2",
        text,
    )
    text = _ARTICLE_ALLOWANCE.sub(r"\g<item>\g<purchase>\g<amount>以内", text)
    text = _mask_en_search_numbers(normalize_prices(text))
    if "available stock" in text:
        text = re.sub(
            r"\b((?:\w+n't|not|never|no|except|exclude|avoid|without)\b[^,.!?;]*?)?"
            r"\b(?:from|limit (?:them|these|(?:the )?results) to) (?:the )?available stock\b",
            lambda match: match[0] if match[1] else " in stock ",
            text,
        )
    # A concession is not a positive stock filter. The planning and
    # consent layers still have to authorize an actual release.
    text = re.sub(
        r"\beven if (?:(?:they're|they are|it's|it is) )?not in stock\b",
        "even if unavailable",
        text,
    )
    text = STOCK_CONCESSION.sub(" optional availability ", text)
    text = OUT_OF_STOCK_EXCLUSION.sub(" in stock ", text)
    text = re.sub(rf"\b{_STOCK_OPTIONAL}\b", "any availability", text)
    text = re.sub(
        r"\b(?<!not )(?<!don't )(?<!never )(?:(?:need|want|require|show|find|use) (?:only )?(?:the )?"
        r"(?:(?:current|available|on-hand) stock|stock (?:available|on hand))|(?:current|available) stock only|"
        r"require stock(?=$|[,;.!?]| (?:and|for|this|here|now)\b))\b"
        r"|(?<!不)(?<!没)库存(?:必须|得|一定要|需要|要)(?:充足|有货|有)(?!问题)",
        " in stock ",
        text,
    )
    text = re.sub(r"(?<!don't )(?<!not )(?<!never )\bcheck (?:the )?stock for\b", "in stock for", text)
    # A short trip or deadline is not an order for shorts.
    text = re.sub(r"\bshort (?=(?:trip|journey|visit|walk|notice|break|flight|commute)\b)", "", text)
    # A spending idiom does not add a second article to a shopping list.
    text = re.sub(
        r"\b(?:easy|light|easier|lighter|kind|kinder|kindest) (?:on|to) (?:my|your|the) wallet\b|\bwallet[- ]friendly\b",
        "affordable",
        text,
    )
    # Keep catalog nouns separate from idioms about the list or budget.
    text = re.sub(
        r"\bcap(?= (?:up|down) to (?:under |below |at most |over |above |at least )?\$?\d)",
        "budget",
        text,
    )
    # A dress code is not a request for dresses. A revised spending cap
    # grouped with filters is distinct from a hat.
    text = re.sub(r"\bdress[ -]codes?\b", "attire requirements", text)
    text = re.sub(
        r"\b(?:updated|revised|adjusted) cap(?= (?:and|with) (?:the |my )?(?:rest of |other )?(?:my |the )?(?:filters|settings|conditions))",
        "budget",
        text,
    )
    text = re.sub(
        r"\bcap(?= and (?:the )?(?:in[ -])?(?:stock|availability) (?:condition|restriction|filter|setting|requirement)s?\b)",
        "budget",
        text,
    )
    text = PRICE_NOUN.sub("budget", text)
    text = CAP_EDIT.sub(r"\1budget", text)
    text = re.sub(
        r"\b((?:lift|drop|rais|increas|remov|chang|keep|scrap|set|reset|adjust|lower|reduc)\w* "
        r"(?:the|my|that|our) (?:new |old |previous |original |current )?)cap\b",
        r"\1budget",
        text,
    )
    text = re.sub(
        r"\b(?:remove|drop|lift) (?:the |my )?limit on (?:the )?(?:price|cost)\b", "remove budget", text
    )
    text = re.sub(
        r"\b(?:a )?bags? for (?:a |the |my |your )?(?:laptop|notebook computer)\b", "laptop bag", text
    )
    if re.search("[\u4e00-\u9fff]", text):
        # Declining specific cards does not exclude their whole category.
        # A bare category followed by the same rejection still excludes it.
        text = re.sub(
            rf"{_SHOWN}({_ZH_LABEL})(?:我|我们)?(?:都)?"
            r"(?:暂时|目前|这次)?(?:先)?(?:不选|不考虑|不看)(?:了|啦|吧)?(?=\s*(?:[，,。！？；;.!?]|$))",
            r" \1 ",
            text,
        )
        # Rejection of the visible cards ends at the clause boundary. Otherwise
        # the negative can attach to a product named in the following clause.
        text = re.sub(
            rf"{_SHOWN}({_ZH_LABEL})?(?:都)?不是(?:我|我们)(?:想要|要|想找|要找)的"
            r"(?=\s*[，,。！？；;.!?])",
            r" \1 ",
            text,
        )
        text = re.sub(
            rf"(?:暂时|这次|目前)?(?:先)?不(?:再)?(?:挑|选|看|考虑)({_ZH_LABEL})(?:了|啦|吧)?(?=\s*[，,。！？；;.!?]|$)",
            r" exclude \1 ",
            text,
        )
        # Attach a clause-final rejection to its own catalog noun before
        # translation erases punctuation. Otherwise the trailing “no” in
        # “帽子先不要了。请找背包” would exclude the next category instead.
        text = re.sub(
            rf"({_ZH_LABEL})(?:我|我们)?(?:暂时|目前|这次)?(?:先)?"
            r"(?:不需要|不用|不要|不想要|不考虑|不看|不选)(?:了|啦|吧)?(?=\s*(?:[，,。！？；;.!?]|$))",
            r" exclude \1 ",
            text,
        )
        # Keep the boundary between 一下 and 单价. 下单 is a protected action.
        text = text.replace("一下单价", "一下 单价")
        # Advice about which item to buy can contain 购买. Normalize only
        # the advice verb, preserving any independent purchase command.
        text = re.sub(r"(建议|推荐)(?:我|我们)?购买(?=哪|什么|评分|评价|价格|价钱)", r"\1", text)
        # An availability question names a product class. Keep a second
        # request to place an order intact, even in the same message.
        text = re.sub(
            rf"((?:有哪些|哪些|哪几款){_ZH_LABEL})(?:现在|目前|今天)?(?:就)?(?:能|可以)下单(?=[？?]|$)",
            r"\1 in stock ",
            text,
        )
        text = re.sub(
            r"(?:把)?(?:预算|价格|价钱)(?:限制|上限)?(?:去掉|拿掉|取消|不设上限)", " remove budget ", text
        )
        text = re.sub(r"(?:取消|去掉|不再设)(?:这个|该)?(?:限价|价格上限)", " remove budget ", text)
        text = re.sub(r"(?:取消|去掉|解除)(?:库存|现货)(?:条件|限制|要求)", " any availability ", text)
        # Resolve the scope of a release before translating shorter 有货/有库存.
        text = _STOCK_RELEASE.sub(" any availability ", text)
        text = re.sub(r"(?:取消|去掉|解除)颜色(?:限制|要求|条件)|颜色(?:现在)?随意", " any color ", text)
        text = re.sub(
            r"(?:去掉|拿掉|取消|放开|解除)(?:(?:这个|刚才的)?(?:预算|价格|价钱|金额)(?:限制|上限)?|限价)",
            " remove budget ",
            text,
        )
        text = re.sub(
            r"(?:给|为)?(?:笔记本(?:电脑)?|电脑)(?:配|挑|买)(?:一?个|只)?包", " laptop bag ", text
        )
        text = re.sub(r"(?:一?块|(?<=现货))表(?![格示现面情])", "手表", text)
        # Bare 包 is also part of longer product names and non-product
        # words. Keep the short form only in noun position.
        text = re.sub(
            r"(?:^|(?<=[看找搜挑选买个些款]))包(?=$|[，。！？、,.!?\s]|的|有没有|还有)",
            " bags ",
            text,
        )
        text = _SHORT_COLOR.sub(r"\1色", text)
        text = re.sub(r"([红黄蓝黑白绿棕粉灰紫]色)的?(?:都)?(?:不要|不选|不考虑)", r" exclude \1 ", text)
        text = re.sub(r"比(.{1,12}?)(?:更)?便宜", r" cheaper than \1 ", text)
        text = _mask_zh_search_numbers(text)
        # Keep relative card references through the removal of particles.
        # The actual coordinate is computed only once the page is known.
        text = re.sub(
            rf"(和|跟|与|还是|或)(?:排在?)?(?:它|其)?(前|后|左|右|(?<=[它其])[上下])(?:边|面|侧)?的?(?:那|这)?一?{_CARD_UNIT}(?!任务|要求|条件|搜索|查询)",
            lambda m: " and the one before it " if m[2] in "前左上" else " and the one after it ",
            text,
        )
        # A priority or a place in a ranking is not a product position.
        text = re.sub(
            r"((?:评分|评价|价格|价钱)(?:排在|排|优先级)?)第[一二三123](?![个件款项条双副位\d])",
            r"\1 ",
            text,
        )
        text = re.sub(r"(?:排|选)(?:个|个?第)?一名", " ", text)
        # A repeated coordinate can specify the order of an already
        # named pair. Keep duplicates in an actual pair for validation.
        text = re.sub(
            rf"(第([一二三123]){_CARD_UNIT}(?:跟|和|与|、)第[一二三123]{_CARD_UNIT}[^，。！？]{{0,12}})[，,]第\2{_CARD_UNIT}(?:放|排)(?:在)?(?:前面|最前|前头)(?=[。！？,.!?]|$)",
            r"\1",
            text,
        )
        text = re.sub(
            rf"(?:这|那)?两{_CARD_UNIT}排在最(前|后)(?:面|边)?的",
            lambda m: " first 2 " if m[1] == "前" else " last 2 ",
            text,
        )
        # A page, errand or numbered shopping-list entry is not a product.
        # Leave an ordinal attached to a result/card untouched.
        text = re.sub(
            r"(?:第[一二三四五六七八九十\d]+|最[后末]一?)(?:页|回合|个?任务|次采购|笔采购|次搜索|个?品类)",
            " ",
            text,
        )
        text = re.sub(
            r"(?:采购单|购物清单|采购清单|待办清单|购物单)(?:[上里中来的，,：: ])*"
            r"第[一二三四五六七八九十\d]+(?:项|样|件|类)(?=是|想|要|查|买|看|找)",
            " ",
            text,
        )
        text = re.sub(
            r"第[一二三四五六七八九十\d]+(?:条消息|个问题|轮|次|回|句话|页|批|屏|[条个项]?(?=(?:选择|购买|挑选|购物|评选)?(?:标准|原则|准则|优先级)))",
            " ",
            text,
        )
        text = re.sub(
            r"第[一二三四五六七八九十\d]+(?:项|样)(?=(?:我|咱们|我们)(?:打算|计划|准备|想|需要))"
            rf"|(?:^|[。！？；，,])第[一二三四五六七八九十\d]+(?:项|样)(?=先?(?:看|查|搜|找|买|挑){_ZH_LABEL})",
            " ",
            text,
        )
        text = re.sub(
            r"(?:最[前后]|最末)(?=的?(?:条件|设置|预算|要求|筛选|搜索|清单|决定|一次))", " ", text
        )
        # In 之前二选一 the characters 前二 are not a request for cards 1 and 2.
        text = re.sub(r"(?<![第\d])[二三23]选[一1](?!\d)", " ", text)
        # A shared unit after two endpoints describes both cards, e.g.
        # 最后和最前的两件. It is not a request for the last two items.
        text = re.sub(r"(?:头尾|首尾|首末|前后)(?:这|那)?[两二2]" + _CARD_UNIT, " first and last ", text)
        text = re.sub(
            r"(?:从下往上|由下到上|逆序|倒序)(?=看|读|排列|列|比|展示|选|挑|[，。！？,]|$)",
            " in reverse order ",
            text,
        )
        text = re.sub(r"第[一二三]眼(?=看|瞧|觉|觉得|喜欢|相中|就|印象)", " ", text)
        text = re.sub(r"头一个(?=标准|条件|依据|偏好|规则|原则|理由|决定|要求)", " ", text)
        text = re.sub(
            rf"{_LOCATION}(?:和|跟|与|、){_LOCATION}(?=之间|中间|两者)",
            r"\1一件和\2一件",
            text,
        )
        text = re.sub(
            rf"从(?:最末|最后|末尾|最底下)一?{_CARD_UNIT}(?:开始)?(?:向|往)上(?:看|数|选|取)?[两二2]{_CARD_UNIT}",
            " last 2 in reverse order ",
            text,
        )
        text = re.sub(
            rf"{_LOCATION}的?(?:和|与|跟|、){_LOCATION}的(?:吗|呢|吧)?(?=[，,。？?！!]|$)",
            r"\1一件和\2一件",
            text,
        )
        text = _LOCATION_PAIR.sub(r"\1一件和\2一件", text)
        # A reverse position has to survive a change in result count.
        # Numbered searches and page names were removed above.
        text = re.sub(
            r"倒数第([一二12])(?![一二三四五六七八九十\d])",
            lambda m: " last " if m[1] in "一1" else " penultimate ",
            text,
        )
        # A group has one unit and may share an ordinal prefix.
        text = re.sub(
            rf"第([一二三四五六七八九十]|\d+)(?:、|和|与|跟)([一二三四五六七八九十]|\d+)(?={_CARD_UNIT})",
            lambda m: f" #{_number(m[1])} and #{_number(m[2])} ",
            text,
        )
        # The number before an offset is a pivot, not a member of
        # the requested pair. Use the same range check in both languages.
        text = re.sub(
            rf"(?:第([一二三123]){_CARD_UNIT}?|([一二三123])号|首{_CARD_UNIT})之?(前|后)(?:面|边)?的?(?:这|那)?[两二2]{_CARD_UNIT}",
            lambda m: " the two items {} the {} item ".format(
                "before" if m[3] == "前" else "after",
                ("first", "second", "third")[_number(m[1] or m[2] or "一") - 1],
            ),
            text,
        )
        text = re.sub(
            rf"(?<!以)(前面|开头|后面|末尾)(?:这|那|的)?[两二2]{_CARD_UNIT}",
            lambda m: " first 2 " if m[1] in {"前面", "开头"} else " last 2 ",
            text,
        )
        text = re.sub(r"最后([两二三]|\d+)", lambda m: f" last {_number(m[1])} ", text)
        text = re.sub("(?:最后|最末|末尾|压轴)的?那?一?[个件款双副条顶只块种样把枚]", " last one ", text)
        text = re.sub(
            "(?:开头|最前|头一|首|排头)的?那?一?[个件款双副条顶只块种样把枚]", " first one ", text
        )
        text = re.sub(
            r"(?:序号|编号|位置)([一二三四五六七八九十]|\d+)(?!\d|号)",
            lambda m: f" #{_number(m[1])} ",
            text,
        )
        text = re.sub(
            r"(?<![第一二三十])([一二三])([一二三])号(?!码)",
            lambda m: f" #{_number(m[1])} and #{_number(m[2])} ",
            text,
        )
        # A repeated noun makes a pair of numbered labels, unlike "两双鞋".
        text = _ZH_NAMED_PAIR.sub(lambda m: f" {m[1]} #{_number(m[2])} and #{_number(m[3])} ", text)
        # Mark coordinated ordinals before discarding unknown Chinese words.
        for term, ordinal in _POSITION_TERMS:
            text = re.sub(
                rf"(?:{term})(?:的?[这那]?一?{_CARD_UNIT}|(?=的?(?:和|跟|与|、)|的(?:那|这)?{_ZH_LABEL}|(?:做|再)?对比|比一比|比较))",
                f" {ordinal} one ",
                text,
            )
        text = re.sub(
            r"按([一二三四五六七八九十\d])、([一二三四五六七八九十\d])(?:的)?顺序",
            lambda m: f" #{_number(m[1])} #{_number(m[2])} ",
            text,
        )
        text = re.sub(r"(?:第)?([一二三四五六七八九十]|\d+)号(?!码)", lambda m: f" #{_number(m[1])} ", text)
        text = re.sub(r"第([一二三四五六七八九十]|\d+)", lambda m: f" #{_number(m[1])} ", text)
        text = re.sub(r"(?:前|头)([两二三]|\d+)", lambda m: f" first {_number(m[1])} ", text)
        text = re.sub(
            r"(?:后|末)([两二三]|\d+)(?=[个件款双副条顶只块种样把枚项]|$)",
            lambda m: f" last {_number(m[1])} ",
            text,
        )
        text = re.sub(
            r"(?<![第十])([一二三])(?:和|与|、|跟)([一二三])(?=里|两|中|之|这|比|做|号|$)",
            lambda m: f" #{_number(m[1])} and #{_number(m[2])} ",
            text,
        )
        # Keep the polarity of a card in a final, separate exclusion.
        # A refusal concerning a price or product noun stays untouched.
        text = re.sub(
            rf"[，,。！？；;!?]\s*(?:不考虑|不选|去掉|排除|别选|不要)(?=\s*(?:#\d+\s*{_CARD_UNIT}?|(?:first|middle|last) one)\s*[。.!！]?$)",
            " exclude ",
            text,
        )
        # A leftover unit must survive translation even when no price
        # operator could be resolved. "shirts 2" would name card #2.
        text = re.sub(r"(?<![\d.$#])(\d+(?:\.\d+)?)\s*(?:美元|美金)", r" $\1 ", text)
        text = _ZH_PATTERN.sub(lambda m: f" {_ZH[m[0]]} ", text)
        # A translated refusal without a noun in its own clause cannot
        # negate a noun across a sentence boundary. Keep bare replies.
        text = re.sub(r"\b(?:no|not|exclude)\b(?=[\u4e00-\u9fff\s]*[。！？；;!?].*\w)", " ", text)
        text = re.sub("[\u4e00-\u9fff，。！？、]", " ", text)
    text = re.sub(r"\b(?:don't want|do not want|anything but)\b", "exclude", text)
    text = re.sub(r"\brather than\b", "instead of", text)
    # Distribute an explicit release across two coordinated filter names.
    # Limit this to bare slot names. “Any color and in stock” is a new
    # requirement for stock, as is “any color and price under $70” for price.
    names = r"(?:price|budget|brand|colou?r|availability)"
    text = re.sub(
        rf"\bany ({names}) (?:and|or) ({names})(?=$|[.,!?]|\s+(?:is|are|will|would|works?|please)\b)",
        r"any \1 any \2",
        text,
    )
    text = re.sub(
        r"\b(?:in-stock|(?:what's |what is )?available (?:right )?now|currently available|available (?:items )?only|"
        r"(?:that |which )?are available\b(?! for)|(?<!not )available(?= (?:in |below |under |at |for (?:less|under|at most|up to|\$\s*\d)))|"
        r"(?<!not )(?<!don't )(?<!never )(?:need|require|want) (?:only )?stock(?= (?:at |below |under |up to |for \$))|"
        r"(?:on hand|on the shelf|ready to ship|(?:(?:can|could) )?(?:ship|send out|dispatch) (?:right now|now|immediately|right away))|"
        r"(?:immediate availability|available immediately|ready for (?:immediate )?(?:shipment|dispatch)|"
        r"available to (?:ship|order) now|with (?:inventory|stock) on hand)|"
        r"(?:with (?:inventory|stock) available|(?:get|buy|order|ship|deliver) from stock)|"
        r"(?:(?<!not )(?<!don't )(?:remove|exclude|skip|hide|filter out) (?:all |the |anything |anything that is )?"
        r"(?:sold[ -]out|out[ -]of[ -]stock)(?: (?:products|items|options))?))\b",
        "in stock",
        text,
    )
    text = re.sub(
        rf"\b(?:number|item|option|product|position|slot|place|result|listing) ({_INDEX})",
        lambda m: "#" + _index(m[1]),
        text,
    )
    text = re.sub(r"\b(tell me about|cheaper than|similar to|details for) (\d+)\b", r"\1 #\2", text)
    text = re.sub(
        r"\b(hide|remove|dislike|dismiss|reject|skip|like|prefer|use|select|pick|choose|why) (\d+)$",
        r"\1 #\2",
        text,
    )
    return " ".join(text.split()).strip("!?., ")[:4000]


def _index(word: str) -> str:
    return str(_CARDINALS.index(word) + 1) if word in _CARDINALS else word


_BARE_RESTART = re.compile(
    r"(?:请|麻烦|帮我|给我|再|先|我想|\s)*(?:重新搜索|重新找)(?:一下|一遍|吧|下|。|！|!|\s)*"
)
_NEW_SESSION = re.compile(
    r"^(?:(?:请|麻烦|帮我|给我|先|\s)*(?:算了|不找了|换个任务|重新开始|忘掉|忘记|清空)"
    r"|(?:please )?(?:forget|reset|clear|erase|start over)\b)",
    re.IGNORECASE,
)


def scope_restart(raw: str, text: str) -> str:
    """An abbreviated Chinese translation cannot grant permission to reset memory."""
    if (
        not text.startswith("new search")
        or not re.search("重新搜索|重新找", raw)
        or _BARE_RESTART.fullmatch(raw.strip())
        or _NEW_SESSION.match(raw.strip())
    ):
        return text
    # Additional words can identify a named or numbered saved search,
    # even when no translated token survives. The model sees the original.
    return text.removeprefix("new ")


def mark_positions(text: str, vocabulary: CatalogVocabulary) -> str:
    """Mark named item numbers and ordered pairs. Leave money and quantities untouched."""
    text = re.sub(r"\b(?:from )?bottom to top\b", "in reverse order", text)
    # Mark both ends in the requested order before extracting catalog nouns.
    # An actual clothing request such as “a top and bottom” stays intact.
    text = re.sub(
        r"\bthe (top|bottom) (?:and|or|against|vs) (?:the )?(top|bottom)\b",
        lambda m: " and ".join("first" if end == "top" else "last" for end in m.groups()),
        text,
    )
    families = "|".join(_FAMILIES)  # Explicit family nouns can name a card.
    label = rf"(?:{vocabulary.article_pattern.pattern}|{families}|\b(?:options|results|numbers|listings|choices|matches|match|pairs?|items|positions|products|robes?|pouch(?:es)?|entry|entries|cards?)\b)"
    # A single catalog noun can refer to the item before the last
    # one. Preserve the noun and leave explicit counts to the pair parser.
    text = re.sub(
        rf"\b(?:the|a) ({label}|bag|one|card|item|entry|result) (?:just |immediately |directly )?(?:above|before) the last (?:one|card|item|entry|result|pair)\b",
        r"\1 penultimate",
        text,
    )
    # The article following a cardinal is a count, not one of the
    # requested positions. Preserve the anchor for neighbouring_pair.
    text = re.sub(
        rf"\bthe two (?P<article>{label}) (?=(?:just |immediately |right )?(?:after|before|below|above|following|preceding) the (?:first|second|third|last)\b)",
        r"\g<article> the two items ",
        text,
        flags=re.IGNORECASE,
    )
    # Date a remembered choice without erasing an actual position.
    text = re.sub(
        rf"\b((?:when|how|way) (?:i|we|you) (?:chose|picked|selected|recommended) (?:our|my|your)) (?:very )?(?:first|last) (?={label}[,.;!?])",
        r"\1 ",
        text,
    )
    # Vertical superlatives may mean a price or a rating. Require both
    # an explicit page and a spatial ordering instruction to bind them.
    text = re.sub(
        r"\b(?:highest and (?:the )?lowest|lowest and (?:the )?highest) "
        r"((?:entries|items|cards|results|listings) on (?:the|this) (?:page|screen)[^.!?;]{0,120}?)"
        r"\b(?:the )?(top|bottom) (?:entry|item|card|result|listing|one) first\b",
        lambda m: ("last and first " if m[2] == "bottom" else "first and last ") + m[1],
        text,
    )
    text = re.sub(
        rf"\b({label}|one|item|option|result|listing|card|choice) (?:that |which )?(?:comes?|appears?) "
        r"(before|after) (?:all (?:the )?others|every other (?:one|item|entry|card))\b",
        lambda m: ("first " if m[2] == "before" else "last ") + m[1],
        text,
    )
    # Name the anchor before a product followed by "one spot down"
    # can be mistaken for item 1.
    text = re.sub(
        r"\bone (?:spot|place|position|slot) (up|down) from the (first|second|third)(?: one)?\b",
        lambda m: "the item " + ("above" if m[1] == "up" else "below") + " the " + m[2] + " item",
        text,
    )
    # These describe groups of displayed cards.
    text = re.sub(
        rf"\btwo pairs of ({label}) (?:at|on) the (top|bottom) (?:of|in) (?:the|this|that) (?:page|list|group|screen)\b",
        lambda m: ("first two " if m[2] == "top" else "last two ") + m[1],
        text,
    )
    text = re.sub(
        r"\b(first|last) pair of (entries|listings|results|options|cards|choices|items)\b",
        r"\1 two \2",
        text,
    )
    text = re.sub(
        rf"\b(?:outer|outermost|outside) two (?={label} (?:choices|listings|entries|options|results|cards)\b)",
        "first and last ",
        text,
    )
    text = re.sub(
        rf"\bthe two ({label}) (above|below|before|after|following|preceding) the (top|bottom|first|last) one\b",
        lambda m: f"{m[1]} the two items {m[2]} the {'first' if m[3] in ('top', 'first') else 'last'} item",
        text,
    )
    text = re.sub(
        r"\b(?:the|my|our|your) (?:first|last) (?=(?:goal|priority|criterion|preference) (?:i|we|you) (?:set|gave|had|used|chose)\b)",
        "",
        text,
    )
    # Preserve product words as evidence for the search while marking the
    # anchor of a two-card offset. Resolve the size only on the retrieved page.
    text = re.sub(
        rf"\bthe two (?:({label}) )?((?:immediately |just |right )?(?:after|before|above|below|following|preceding)) "
        rf"the (?:(first|second|third|last) ({label})|(?:one|item|card|result) in (first|second|third|last) place)\b",
        lambda m: " ".join(
            t for t in (m[1], "the two items", m[2], "the", m[3] or m[5], "item", m[4]) if t
        ),
        text,
    )
    text = re.sub(
        rf"\b({label}) (?:that (?:is |comes )?)?(?:leading|at the head of|at the beginning of) (?:this|the) (?:page|list)\b",
        r"first \1",
        text,
    )
    text = re.sub(
        r"\b(?:read|see|review|check|open|view) (?:its |the |their )?(?:full |product |complete )*"
        r"(?:description|specifications|specs|details|information) first(?=[.,!?;]|$)",
        lambda m: m[0].removesuffix(" first"),
        text,
    )
    # This rank dates a decision, unlike "my first belt and my last belt".
    text = re.sub(
        rf"\b(my|our|the|your) (?:very )?(?:first|last)(?:[ -]ever)? (?=(?:{label}) (?:choice|decision|selection|pick|criterion)\b)",
        r"\1 ",
        text,
    )
    # In "shirts first, gloves last" the ordinal follows the category.
    # A card index precedes the category or attaches to a numbered result.
    text = re.sub(
        rf"({vocabulary.article_pattern.pattern}) (?:first|last)(?=[.!?,;]|$| and (?:save|leave|put|do)\b)",
        r"\1",
        text,
    )
    text = re.sub(
        r"\bpair of (items|options|results|cards|listings|entries) (?:at|on) the (top|bottom)\b",
        lambda m: ("first two " if m[2] == "top" else "last two ") + m[1],
        text,
    )
    # Resolve collective positions before rewriting "pairs at the top"
    # as a single coordinate. Keep amounts and measurements out.
    text = re.sub(
        rf"\b(two|three) ({label}) (?:at|on) the (top|bottom)\b",
        lambda m: ("first " if m[3] == "top" else "last ") + m[1] + " " + m[2],
        text,
    )
    text = re.sub(
        rf"\b({label}|one|item|option|result|listing|card|choice) (?:(?:that's|that is|which is) )?"
        r"(?:in the (?:very )?middle|between the other two)\b",
        r"middle one \1",
        text,
    )
    text = re.sub(rf"\b(two|three) (?:leading|topmost) (?={label})", r"first \1 ", text)
    text = re.sub(rf"\b(?:leading|topmost) (?=(?:pair of |set of )?{label})", "first ", text)
    # Restrict vertical positions to card labels and list coordinates.
    text = re.sub(rf"\bfinal (?=(?:one|item|result|option|listing)\b|{label})", "last ", text)
    text = re.sub(
        rf"\b({label}) (?:at|on) the (?:very )?(top|bottom)\b(?!{_ADJACENT}(?:above|below|after|before)\b)",
        lambda m: ("first " if m[2] == "top" else "last ") + m[1],
        text,
    )
    text = re.sub(
        rf"\b(?:the )?(top|bottom) (?=(?:one\b|{label}|(?:and|with|or|against|vs) (?:the )?(?:middle|first|second|third|last)\b))",
        lambda m: "first " if m[1] == "top" else "last ",
        text,
    )
    number = rf"({_INDEX})(?!\.\d| (?:usd|dollars?|euros?|pounds?|stars?|pairs?|sizes?|packs?|pages?|screens?)\b)"
    text = re.sub(
        rf"\b(?:in|at) (?:spot|position|slot) {number}",
        lambda m: " #" + _index(m[1]),
        text,
    )
    # "Sets" can be a verb. Only mark it as a plural card label when
    # two indices follow. Keep an actual quantity or monetary unit intact.
    text = re.sub(
        rf"\bset {number} (and|or|vs|versus|against|with) set {number}",
        lambda m: f"set #{_index(m[1])} {m[2]} set #{_index(m[3])}",
        text,
    )
    text = re.sub(
        rf"\bsets {number} (and|or|vs|versus|against|with) {number}"
        r"(?=$|[,!?;.]| (?:and|with|on|from|in|of|here|please|now|then|again|before|after|using)\b)",
        lambda m: f"sets #{_index(m[1])} {m[2]} #{_index(m[3])}",
        text,
    )
    text = re.sub(
        rf"({label}) {number}(?! (?:more time|last|other|of the)\b)",
        lambda m: m[1] + " #" + _index(m[2]),
        text,
    )
    text = re.sub(
        rf"(#\d+ (?:and|or|vs|versus|then|with|next to|against|alongside|followed by|and then) ){number}",
        lambda m: m[1] + "#" + _index(m[2]),
        text,
    )
    # Coordinated cardinals have no attached quantity or currency. A word
    # such as "pairs", "stars" or "dollars" after the second one rules them out.
    text = re.sub(
        r"(?<!size )(?<!sizes )(?<!pages )(?<!page )(?<!first )(?<!last )(?<!middle )"
        r"(?<!price between )(?<!prices between )(?<!priced between )(?<!budget between )(?<!cost between )"
        r"\b(one|two|three) (and|or|vs|versus|against|with) (one|two|three)"
        r"(?=$|[,!?;.]| (?:here|there|please|now|again|then|instead(?=[.!?;,]|$)|in that order|in the same way|on (?:this|the) page|"
        r"(?:do|would|will) you (?:recommend|pick|choose|suggest|select)|"
        r"for (?:the |a )?(?:lowest|highest|cheaper|better|lower|higher|best) (?:cost|price|rating|score)|"
        r"(?:from|among|of) (?:these|those|the|this|our))\b)",
        lambda m: f"#{_index(m[1])} {m[2]} #{_index(m[3])}",
        text,
    )
    text = re.sub(
        rf"\b(?:middle|cent(?:er|re)) (?=(?:(?:image|photo|search) )?{label})", "middle one ", text
    )
    text = re.sub(
        rf"\b((?:first|second|third|last|middle) (?:pair of |set of )?{label}) first"
        r"(?=[.!?,;]|$| (?:in|for|when) (?:a |the |this |our )?(?:comparison|matchup|comparing)\b)",
        r"\1",
        text,
    )

    text = re.sub(
        r"\b(?:the )?(two|three) (?:ones? )?at the (top|bottom)\b",
        lambda m: ("first " if m[2] == "top" else "last ") + m[1],
        text,
    )

    # Expand closed ranges only for explicitly numbered cards.
    def expand_range(m):
        start, end = int(m[1][:6]), int(_index(m[2])[:6])
        if not 1 <= start <= end <= 3:
            return "#0"
        return " and ".join(f"#{i}" for i in range(start, end + 1))

    text = re.sub(rf"#(\d+) (?:through|thru) #?{number}", expand_range, text)
    return text


_RELATIVE = re.compile(
    r"\b(?:and|with|or|vs|versus|against|to|alongside|followed by) "
    r"(?:(?:the |its |their )?(?:one|item|option|pair|result|card|neighbou?r) "
    r"(?:(?:just |right |immediately )?(?:(before|above|after|below|preceding|following)(?: (?:it|that|them)|(?=[,.!?;]|$))|"
    r"(?:on|to) (?:its|the|their) (left|right)|"
    r"(?:beside|next to) (?:it|that|them)|(?:that|which) (starts|ends) (?:this|the) (?:page|list)))|"
    r"(?:the )?(previous|next)(?: one| pair| item| card| option| result)?(?=$|[,;.!?]))\b"
)


def _adjacent_card(clean: str, anchor: int, end: int, count: int) -> int | None:
    """Resolve a coordinate relative to the sole card named in this clause."""
    tail = re.split(r"[.;!?]", clean[end:], maxsplit=1)[0]
    match = _RELATIVE.search(tail)
    if not match:
        return None
    side, direction, endpoint, order = match.groups()
    if endpoint:
        return 1 if endpoint == "starts" else count
    relative = side or direction or order
    if relative:
        return (
            anchor - 1 if relative in {"before", "above", "left", "previous", "preceding"} else anchor + 1
        )
    # At an endpoint there is only one neighbor. Inside the page there
    # are two, so the reference cannot be bound without a direction.
    return 2 if anchor == 1 else count - 1 if anchor == count else 0


_CARD_ADDRESS = r"(?:#\d+|first|second|third|middle|last)(?: one)?"
_CARD_VETO = re.compile(
    rf"(?<!\S)({_CARD_ADDRESS}) exclude$"
    rf"|(?:(?<!not )(?<!don't )(?<!never )\bexclude"
    rf"|[.!?,;] (?:please )?(?:skip|leave out|omit|not|don't consider|do not consider)) (?:the )?({_CARD_ADDRESS})$"
)


def vetoed_selection(raw: str, group, count: int) -> bool:
    """Check the actual selection, including positions supplied by a model or a prior pair."""
    if not re.search(
        r"\b(?:skip|leave out|omit|exclude|not|don['’]t)\b|不考虑|不选|去掉|排除|别选|不要",
        raw,
        re.IGNORECASE,
    ):
        return False
    veto = _CARD_VETO.search(normalize(raw))
    if not veto:
        return False
    denied = positions(veto[1] or veto[2], count)
    return len(denied) != 1 or not 1 <= denied[0] <= count or denied[0] in group


def positions(text: str, count: int, compared: tuple[int, ...] = ()) -> list[int]:
    """Resolve ordinals without interpreting a budget as an item number."""
    clean = strip_price_bounds(text)
    # The number preceding "you listed first" is a count.
    clean = re.sub(
        r"\bthe two (?:(?!first|second|third|last|and|or)[a-z-]+ ){1,3}(?:you |we )(?:put|placed|showed|listed|ranked) (first|last)\b",
        r"\1 2",
        clean,
    )
    # A relative coordinate can precede an instruction to present it
    # first. Preserve the ordinal when it describes a card's position.
    clean = re.sub(
        r"\b(first|last|middle|second|third|penultimate)(?: one)? first(?=[, ]+then\b)",
        r"\1",
        clean,
    )
    clean = re.sub(
        r"\b((?:put|place|rank) [^,.!?]{1,90}?(?:first|last|second|third|middle|#\d+)) in first place\b",
        r"\1",
        clean,
    )
    # Two named ends refer to cards in the stated order, even when
    # the noun following the pair is plural.
    clean = re.sub(
        r"\b(opening|closing) (?:and|or|versus|vs) (?:the )?(opening|closing) "
        r"(?=(?:items|options|pairs|sets|cards|entries|choices|results)\b)",
        lambda m: " and ".join("#1" if word == "opening" else f"#{count}" for word in m.groups()) + " ",
        clean,
    )
    clean = re.sub(
        r"\bthe two (?:(?:items|cards|pairs|options|results) )?(?:in front|at the front)(?=[,.!?;]| of the (?:page|list)|$)",
        "first 2",
        clean,
    )
    clean = re.sub(
        r"\b(?:outer|outside|outermost) (?:two|2) (?=cards?|items?|results?|options?|pairs?|choices?|products?|ones?)\b",
        "first and last ",
        clean,
    )
    clean = re.sub(
        r"\b(?:the )?(?:new )?leader (?:of|on|at the top of) (?:this|the|that) (?:new )?(?:page|list|screen)\b",
        "first result",
        clean,
    )
    # Adjacent to a named endpoint is a page coordinate, independent of
    # the last focused card. An absent neighbor must fail validation.
    for edge, direction, first, adjacent in (
        ("end|bottom", "before|above", count, count - 1),
        ("start|beginning|top", "after|below", 1, 2),
    ):
        clean = re.sub(
            rf"\b(?:at|on) the (?:very )?(?:{edge}){_ADJACENT}(?:{direction}) (?:it|that)\b",
            f"#{first} and #{max(0, adjacent)}",
            clean,
        )

    # Count from an explicitly named anchor. Include neither the anchor
    # itself nor a replacement for an out-of-range neighbour.
    def neighbouring_pair(match):
        last = match[2] == "last"
        pivot = count if last else {"first": 1, "second": 2, "third": 3}[match[2]]
        a = pivot + (1 if match[1] in {"after", "below", "following"} else -2)
        if not 1 <= pivot <= count or not 1 <= a < count:
            return "#0"
        return f"#{a} and #{a + 1}"

    clean = re.sub(
        r"\bthe two (?:ones |items |entries |cards )?(?:immediately |just |right )?"
        r"(after|below|following|before|above|preceding) the (first|second|third|last)"
        r"(?= (?:one|item|card|option|entry|result|pair)\b|[,.!?]|$)",
        neighbouring_pair,
        clean,
    )

    # A singular card relative to a numbered one. Preserve invalid
    # offsets as #0 so a short page cannot silently change the answer.
    def neighbouring_card(match):
        pivot = {"first": 1, "second": 2, "third": 3}[match[2]]
        if match[3]:
            if pivot != 1 or match[1] in {"before", "ahead of", "above"}:
                return "#0"
            pivot = 2
        index = pivot + (-1 if match[1] in {"before", "ahead of", "above"} else 1)
        return f"#{index if 1 <= pivot <= count and 1 <= index <= count else 0}"

    clean = re.sub(
        r"\b(?:the (?:one|item|card|listing|result|option)|(?:you )?(?:put|placed|listed|shown)) "
        r"(?:(?:immediately|right|just|directly) )?(behind|after|following|below|ahead of|above|before) "
        r"the (first|second|third)( two)?(?: (?:one|item|card|listing|result|option))?"
        r"(?=$|[,;.!?]| (?:so|and|or|for|on|there|here|please)\b)",
        neighbouring_card,
        clean,
    )
    clean = re.sub(
        r"\b(?:put|putting|place|placing) (?:saving money|cost|price|ratings?|reviews?|quality) first\b",
        " ",
        clean,
    )
    # Time and discourse markers do not refer to cards on the page.
    clean = re.sub(
        r"\b(used|applied|set|had|followed|picked|selected|preferred|chose|decided|recommended)"
        r"( (?:it|them|this|that))? at first(?=[.!?,;]|$)",
        r"\1\2",
        clean,
    )
    clean = re.sub(
        r"\b(?:for (?:just )?a second(?! (?:one|item|pair))|(?:my |the )?(?:first|last) (?:message|request|question|turn|instruction|reply))\b",
        " ",
        clean,
    )
    clean = re.sub(r"\b(?:newest|latest|earliest|oldest|most recent) first(?=[.,!?]|$)", " ", clean)
    # In "turn the page first" the adverb orders the actions. Keep
    # "the first on this page" and every actual card coordinate.
    clean = re.sub(
        r"\b(?:turn|flip|change|load|move to|go to|advance to|flip to|move forward|go forward) (?:the |a )?(?:next |new )?page "
        r"first(?=[.,!?;]|$| (?:then|and)\b)",
        " ",
        clean,
    )
    clean = re.sub(
        r"\b(?:as (?:a |one )?last thing|on second thoughts?)\b|\b(?:come|comes|came|go|goes|went|back) (?:first|last)(?=[,.!?;]|$| and\b)"
        r"|\bevery last (?:setting|condition|requirement|filter|preference)\b"
        r"|\b(?:first|last) (?:settings|conditions|requirements|preferences|terms|ceiling|maximum|cutoff|price limit|price and availability settings)\b"
        r"|\b(?:my|our) (?:very )?(?:first|last) (?:[a-z-]+ ){1,3}(?:preference|criterion|priority|decision|goal)\b"
        r"|\b(?:my|our|the) (?:very )?(?:first|last) (?:way|method) of (?:choosing|judging|picking|selecting|ranking)\b"
        r"|\b(?:the|my|our) last results (?=(?:we|i|you|from|for|on|of)\b)",
        " ",
        clean,
    )
    # A rank in a chronological list counts searches, including when
    # digits have already been normalized to numbered references. Require
    # a search noun or an explicit time order for a plain "saved list".
    rank = r"(?:first|second|third|fourth|fifth|sixth|last|penultimate|#?\d+(?:st|nd|rd|th)?)"
    clean = re.sub(
        rf"(?<!\w){rank} (?:one )?(?:in|on|of|among) (?:my |the )?"
        r"(?:(?:list of )?(?:recent |earlier |saved |previous )+(?:searches|queries|categories)"
        r"(?:,? (?:with (?:the )?)?(?:most recent|latest|newest|oldest) (?:one )?first)?|"
        r"saved list (?:in (?:reverse )?(?:time|chronological) order|sorted by (?:date|time|recency)))\b",
        " ",
        clean,
    )
    clean = re.sub(
        rf"(?<!\w){rank} "
        r"(?:(?:most |least )?(?:recent|recently|newest|latest|previous|last|earlier|prior|stored|saved|paused|inactive) ){0,4}"
        r"(?:product )?(?:search|query|category|topic)\b"
        r"|\b(?:query|search|category) before (?:the )?last(?: one)?\b"
        r"|\blast[ -]but[ -]one (?:saved |earlier |previous )?(?:search|query|category|topic)\b",
        " ",
        clean,
    )
    # Even an unsupported or unresolved amount is never an ordinal. A
    # later price correction may still complete the requested inspection.
    clean = re.sub(r"(?:[$€£¥￥]|\b(?:usd|eur|cny|gbp)\s*)\s*\d+(?:\.\d+)?", " ", clean)
    if re.search(r"#\s*\d+\.\d+", clean):
        return [0]
    clean = re.sub(
        r"(?<!the )(?<!and )(?<!vs )(?<!or )(?<!with )(?<!against )\bfirst[, ]+"
        r"(?=(?:please |can you |let's |let us )?(?:compare|show|find|look|open|pull|put|check|pick|choose|search|filter|select|line up|sort|run|bring|reopen|restore|start|take me|do)\b)",
        "",
        clean,
    )
    # "The last two-way comparison" is a reference to a past event. It
    # cannot be expanded to the bottom two cards of the active page.
    clean = re.sub(
        r"\b(?:first|last|second|third) (?:two|three|2|3)[ -]way (?=comparison|matchup|decision)",
        "",
        clean,
    )
    # An ordinal modifying a named search dates the query. Preserve card
    # references such as "the first in my search" and "the first two".
    clean = re.sub(
        r"\b(?:my|our|that|the) (?:first|last) (?=(?:(?!in\b|of\b|from\b|for\b|two\b|three\b|one\b|and\b)[a-z]+ ){1,3}(?:search|query)\b)",
        "",
        clean,
    )
    # "Our first side-by-side" dates a comparison. "Second and third
    # side by side" names two products and must retain both positions.
    clean = re.sub(
        r"\b(we|i|you) (?:first|last) (?=did|went|had|made|gave|used|applied|adopted|followed|relied|chose|picked|spoke|talked|asked|shopped|looked|browsed|searched|browse|search|ask|left|changed|adjusted|revised|updated|edited|modified|saved|paused|set)\b",
        r"\1 ",
        clean,
    )
    clean = re.sub(
        r"\b(?:our|your|my) (?:last|first|second|third) side[ -]by[ -]side\b",
        "comparison",
        clean,
    )
    clean = re.sub(
        r"\b(?:last|first|second|third)(?:[ -]ever)? (?=(?:time|page|list|query|round|matchup|choice(?! on (?:this|the) page)|comparison|search|batch|separate (?:list|search|page)|"
        r"(?:price |budget )?(?:reduction|increase|decrease)|criterion|standard|priority|preference|decision|selection(?! on (?:this|the) page)|recommendation|rule|pick|reason|deciding factor|"
        r"purchase|errand|task|shopping trip|stop|order of business|limit|ceiling|budget|screen|filters|"
        r"part of (?:my|the|our) (?:shopping|order|purchase)|edited|revised|adjusted|up for|"
        r"(?:price |budget )?(?:edits?|adjustments?|revisions?|updates?|changes?|modifications?)|"
        r"one (?:i|we|you) (?:left|paused|closed|put aside)|"
        r"way (?:i|we|you) |method|occasion|appointment|visit|conversation|exchange|"
        r"side[ -]by[ -]side (?:comparison|view)|pair (?:that )?(?:we|you|i) compared|"
        r"set (?:up|aside|of (?:results|choices|settings|options|filters|requirements|criteria))|"
        r"(?:started|began|used|chose|decided|picked|compared|recommended|put side by side))\b)",
        "",
        clean,
    )
    clean = re.sub(
        r"\b(?:at )?(?:positions?|slots?|places?|options|items|products|numbers) #?(\d+)\b", r"#\1", clean
    )
    clean = re.sub(
        r"\b(?:first|second|third|last) (?:item|entry|thing) on (?:my|our|the) "
        r"(?:(?:shopping|to[ -]?do|grocery|purchase|packing|wish|gift) list\b|(?:[a-z-]+ ){0,2}list(?= (?:is|are)\b))",
        " ",
        clean,
    )
    clean = re.sub(
        r"\b(?:first|second|third|last) (?:on|in) (?:the|my|our) (?:shopping )?list (?=is|are)\b",
        " ",
        clean,
    )
    clean = re.sub(r"\b(?:one thing|first things|but|before that) first\b", " ", clean)
    clean = re.sub(r"^first[, ]+(?=(?:can|could|would|will|may) (?:we|i|you)\b)", "", clean)
    clean = re.sub(
        r"\b(?:prices?|ratings?|costs?|reviews?) (?:comes? )?(?:first|second)\b"
        r"(?=$|[.!?,;]| (?:and|then|please|but|over|on (?:this|the) (?:new )?page)\b)",
        " ",
        clean,
    )
    clean = re.sub(r"\b(?:for me|for us|right now) first(?=[.!?,;]|$)", " ", clean)
    # A trailing order of operations can follow a fully specified group.
    clean = re.sub(
        r"(#\d+ (?:and|or|vs|against|with) #\d+ (?:from|among|of) (?:these|those|the|this|our)"
        r"(?: (?!and\b|or\b|with\b|vs\b|against\b)[a-z]+){1,4}) first(?=[.!?,;]|$)",
        r"\1",
        clean,
    )
    clean = re.sub(
        r"\b(opened|viewed|inspected|mentioned|discussed|looked at|asked about|compared|recommended) "
        r"(?:first|last)\b(?! (?:and|or|with|vs|one|item|option|result)\b)",
        r"\1",
        clean,
    )
    clean = re.sub(
        r"\b(last|middle|second|third|first|penultimate) ((?:one |pair |item )?(?!(?:and|vs|with|against|or)\b)[a-z]+) first(?=[.!?,]|$)",
        r"\1 \2",
        clean,
    )
    clean = re.sub(r"\b(?:look|check|see|read|start|focus) first (?:at|with|about|on)\b", " ", clean)
    clean = re.sub(r"\b(?:one|item|result|option) (?:right )?at the (?:very )?bottom\b", "last", clean)
    clean = re.sub(r"\b(?:one|item|result|option) (?:right )?at the (?:very )?top\b", "first", clean)
    clean = re.sub(r"\b(?:one|item|result|option) in the middle\b", "middle one", clean)
    clean = re.sub(r"\b(first|last|top|bottom) couple of\b", r"\1 two", clean)
    # “First pair of shoes” still points to one product.
    clean = re.sub(
        r"\b(first|last|top|bottom) pair of (?:options|results|matches|listings|items|products|cards)\b",
        r"\1 two",
        clean,
    )
    clean = re.sub(r"\b(?:all )?(\d+) and (\d+)\b(?!\s*(?:dollars?|stars?)\b)", r"#\1 and #\2", clean)
    # In "details for #2 first", first describes the order of actions.
    clean = re.sub(
        r"((?:#\s*|\b(?:option|item|number|product) )\d+) first\b(?! (?:one|item|pair|card)\b)",
        r"\1",
        clean,
    )
    # A redundant exclusion must agree with the size of the visible
    # page. Leave conflicts and empty selections unresolved.
    complement = re.search(
        r"\b(first|last|#1) (?:one )?(?:exclude|excluded|is out) (first|last) (two|2)\b", clean
    )
    if complement and count == 3 and (complement[1] == "last") != (complement[2] == "last"):
        clean = clean[: complement.start()] + complement[2] + " 2 " + clean[complement.end() :]
    group = re.search(r"\b(top|first|last|bottom|final) (two|three|\d+)\b", clean)
    implied = []
    if group:
        n = {"two": 2, "three": 3}.get(group[2]) or int(group[2][:6])
        if not 1 <= n <= 3:
            return [0]
        start = count - n + 1 if group[1] in {"last", "bottom", "final"} else 1
        implied = list(range(start, start + n))
        clean = clean[: group.start()] + " " + clean[group.end() :]
        # An order qualifier applies to the given set. It cannot
        # introduce another card. The end depends on this page's size.
        if re.search(
            r"\b(?:in reverse(?: order)?|(?:from )?(?:bottom to top|right to left|last to first)|(?:start(?:ing)?|begin(?:ning)?|work(?:ing)? back) (?:at|from) the (?:bottom|end))\b",
            clean,
        ):
            implied.reverse()
            clean = re.sub(r"\blast to first\b", " ", clean)
    ordinals = "|".join(_ORDINALS)
    pattern = (
        rf"\b({ordinals}|last|penultimate|former|latter|middle(?= (?:one|item|option|product|pair|result|listing|and|or|with|against|vs)\b|[.,!?]|$))\b"
        r"|(?:#\s*|\b(?:option|item|number|product) )(\d+)\b|\b(\d+)(?:st|nd|rd|th)\b"
    )
    if (
        _COMPARE.search(clean)
        or re.fullmatch(r"[\d #,]+(?:and [#\d ]+)?", clean)
        or re.search(r"#\d+\s*(?:and|or|vs|,|&|to|with)\s*\d+\b", clean)
    ):
        pattern += r"|(?<![\w$.])(\d+)\b"
    result = []
    end = 0
    for match in re.finditer(pattern, clean):
        end = match.end()
        word = next(value for value in match.groups() if value is not None)
        if word == "last":
            result.append(count)
        elif word == "penultimate":
            result.append(max(count - 1, 0))
        elif word in {"former", "latter"}:
            result.append(compared[int(word == "latter")] if len(compared) == 2 else 0)
        elif word == "middle":
            result.append(count // 2 + 1 if count % 2 else 0)
        elif word in _ORDINALS:
            result.append(_ORDINALS.index(word) + 1)
        else:
            result.append(int(word[:6]))
    # In "compare #3 and #1, not #2", the veto is not a third
    # selection. Re-evaluate relative positions on the actual page.
    if len(result) >= 2 and _CARD_VETO.search(text):
        rejected = result.pop()
        if rejected in result or not 1 <= rejected <= count:
            return [0]
    # A demonstrative in an earlier sentence can name the same card as
    # a later explicit ordinal. Duplicate coordinates in a pair stay invalid.
    if (
        len(result) == 2
        and result[0] == result[1]
        and result[0] > 0
        and len(re.findall(r"\b(?:former|latter)\b", clean)) == 1
        and re.search(r"\b(?:former|latter)\b[^.!?]*[.!?]\s+\S", clean)
        and not _COMPARE.search(clean)
    ):
        result.pop()
    if (
        len(implied) == 2
        and len(result) == 1
        and result[0] in implied
        and re.search(
            r"\b(?:first|second|third|last|middle|penultimate) (?:one |item |card |pair |result )?first(?=[,.!?;]|$)"
            r"|\b(?:start(?:ing)?|begin(?:ning)?) (?:with|at|from) (?:the )?(?:first|second|third|last|middle|penultimate|#\d+|number \d+)\b",
            text,
        )
    ):
        return result + [i for i in implied if i != result[0]]
    if len(result) == 1:
        neighbor = _adjacent_card(clean, result[0], end, count)
        if neighbor is not None:
            result.append(neighbor)
    if implied and result and set(implied) != set(result):
        return [0]
    return result or implied


def topic_terms(text: str, vocabulary: CatalogVocabulary) -> str:
    """Keep descriptive terms separate from editable slots so removed filters stay removed."""
    text = strip_price_bounds(text)
    for pattern in _CLEAR.values():
        text = re.sub(pattern, " ", text)
    text = vocabulary.brand_pattern.sub(" ", text)
    text = vocabulary.color_pattern.sub(" ", text)
    return " ".join(re.findall(r"[a-z0-9]+", _FILLERS.sub(" ", text)))


_IF_EMPTY = re.compile(
    r"\b(?:otherwise|if (?:none|not available|unavailable|there are none|no (?:matches|results)|"
    r"(?:you )?can'?t find (?:any|one)))\b|(?:如果|要是)?(?:没货|没有|找不到|无货)(?:的话)?(?:就|再|则)?",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Alternative:
    """An explicitly ordered pair. The second value can replace exactly one slot after a miss."""

    slot: Literal["colors", "brands"]
    preferred: str
    backup: str

    def apply(self, filters: Constraints) -> Constraints:
        return replace(filters, **{self.slot: frozenset({self.backup})})


def alternative(raw: str, vocabulary: CatalogVocabulary) -> tuple[str, Alternative | None]:
    parts = _IF_EMPTY.split(raw, maxsplit=1)
    if len(parts) != 2:
        return raw, None
    primary, secondary = (part.strip(",，。 .;；") for part in parts)
    if confirmation_reply(secondary) == "decline":
        return primary, None
    first = vocabulary.parse(normalize(primary), include_brands=True)
    other = vocabulary.parse(normalize(secondary), include_brands=True)
    for slot in ("colors", "brands"):
        before, after = getattr(first, slot), getattr(other, slot)
        if len(before) == len(after) == 1 and before != after and other == Constraints(**{slot: after}):
            if after & getattr(first, "excluded_" + slot):
                continue
            return primary, Alternative(slot, next(iter(before)), next(iter(after)))
    return raw, None


def display_term(value: str) -> str:
    """Return a readable translation for a known catalog label, preserving unknown brand names."""
    term = value.replace("_", " ")
    return next((key for key, label in _ZH.items() if label == term), term)


def has_description(raw: str) -> bool:
    """A bare Chinese slot edit shouldn't become a request to guess a product."""
    text = _ZH_PATTERN.sub(" ", normalize_prices(raw))
    text = re.sub(r"美元|美金|预算|价格|请问|我想|帮我|推荐|只要|只看|现在|看看|商品|东西", " ", text)
    return bool(re.search("[\u4e00-\u9fff]{4,}", text))


@dataclass(frozen=True)
class Request:
    raw: str
    text: str
    query: str
    topic: str
    changes: Constraints
    clear: set[str]
    carry: set[str]
    refs: list[int]
    choice: Choice | None
    alternative: Alternative | None
    hints: tuple[str, ...]
    invalid_budget: bool
    compare: bool
    details_after_search: bool
    chinese: bool
    source_filters: Constraints | None = None
    missing_topic: bool = False
    source_stock_released: bool = False

    @property
    def keeps_all_filters(self) -> bool:
        return self.carry == _CLEAR.keys() and not self.clear

    def target_role(self, vocabulary: CatalogVocabulary, treatment: str, scores: dict[str, float]) -> str:
        """Mask impossible outputs. With three mentions a donor would be ambiguous."""
        count = len(vocabulary.topic_order(self.text, self.changes.subcategories))
        if count == 2:
            return max(("first", "last"), key=scores.__getitem__)
        if count == 3 and scores and treatment in {"recall", "redirect"}:
            return max(scores, key=scores.__getitem__)
        return ""

    def topic_roles(
        self, vocabulary: CatalogVocabulary, target: str, treatment: str = ""
    ) -> tuple[str, str]:
        """Return the model-named target and donor. Never invent a missing category."""
        names = vocabulary.topic_order(self.text, self.changes.subcategories)
        if len(names) == 1 and not target:
            return names[0], ""
        if len(names) == 2 and target in {"first", "last"}:
            first, last = names
            return (first, last) if target == "first" else (last, first)
        roles = ("first", "middle", "last")
        if len(names) == 3 and treatment in {"recall", "redirect"} and target in roles:
            return names[roles.index(target)], ""
        return "", ""

    def topic_types(self, name: str) -> frozenset[str]:
        return TOPIC_GROUPS.get(name, frozenset({name})) - self.changes.excluded_subcategories

    def names_active_topic(self, name: str, active: frozenset[str]) -> bool:
        types = self.topic_types(name)
        return bool(active and active <= _FAMILY_MEMBERS.get(types, types))

    def compatible_types(self, active: frozenset[str]) -> frozenset[str]:
        """Resolve a generic family name against the narrower type already displayed."""
        supplied = self.changes.subcategories
        if (
            active
            and active <= _FAMILY_MEMBERS.get(supplied, frozenset())
            and not re.search(r"\bsneakers?\b", self.text)
        ):
            return active
        return supplied

    def on_page(self, filters: Constraints) -> Request:
        types = self.compatible_types(filters.subcategories)
        if len(filters.subcategories) == 1 and len(types) == 1:
            active = next(iter(filters.subcategories))
            # A short label following a demonstrative can refer to the
            # visible group. Fresh lookups still use the catalog meaning.
            alias = _CARD_NAMES.get(active)
            points_here = self.refs or re.search(
                rf"{_SHOWN}{_ZH_LABEL}|\b(?:these|those) (?:sandals|shorts|vests|shirts)\b",
                self.raw,
                re.IGNORECASE,
            )
            if (
                points_here
                and alias in types
                and "innerwear" not in self.text.split()
                and (alias != "socks" or "袜子" in self.raw)
            ):
                types = filters.subcategories
        if types != self.changes.subcategories:
            return replace(self, changes=replace(self.changes, subcategories=types))
        return self

    @classmethod
    def parse(
        cls,
        raw: str,
        vocabulary: CatalogVocabulary,
        count: int,
        pending: str | None = None,
        compared: tuple[int, ...] = (),
        *,
        interpret: bool = True,
    ) -> Request:
        primary, backup = alternative(raw, vocabulary) if interpret else (raw, None)
        # Explicit currency and units still bind amounts. In a selection on a
        # visible page the two unqualified card numbers are references.
        if count and re.search(
            r"\b(?:choose|pick|select|selection|compare|decide|cheaper|higher rated|better rated)\b",
            primary,
            re.IGNORECASE,
        ):
            primary = re.sub(
                r"(?<!price )(?<!prices )(?<!budget )(?<!priced )(?<!cost )(?<!costs )"
                r"\bbetween ([123]|one|two|three) and ([123]|one|two|three)"
                r"(?=$|[!?,;]|\.(?!\d)| (?:please|here|instead|on this page|based on|by|using|going by)\b)",
                lambda m: f"between #{_index(m[1].lower())} and #{_index(m[2].lower())}",
                primary,
                flags=re.IGNORECASE,
            )
        primary = price_subject(primary, vocabulary.article_pattern)
        text = normalize(_browse_question(primary, vocabulary.article_pattern))
        if pending == "relax_budget":
            text = re.sub(r"\b(remove|drop|lift) (?:the |my |that )?limit\b(?! on)", r"\1 budget", text)
        if not interpret:
            text = mark_positions(scope_restart(raw, text), vocabulary)
        if pending == "budget" and re.fullmatch(AMOUNT, text):
            text = f"at most {text}"
        compare = bool(_COMPARE.search(text))
        parts = _COMPOUND.split(text, maxsplit=1)
        query = parts[0].strip(" ,")
        details_after_search = bool(
            query and len(parts) > 1 and parts[1] in {"tell me about", "show details for"}
        )
        if not query:
            query = re.sub(r"^compare (?:the )?(?:(?:first|top) (?:two|three|\d+) )?", "", text)
        query = re.sub(r"^new search\b[ ,:]*", "", query)
        # An item worn with the target (for example, socks inside shoes) is context.
        target = re.split(
            r"\b(?:to (?:go|wear) (?:with|inside)|to match my|to keep my)\b", text, maxsplit=1
        )[0]
        filter_text = text
        if not interpret:
            # The ordinal 'top' is not a clothing type in 'top result'.
            filter_text = re.sub(
                r"\b(?:on top|(?:at|from|near|to) the (?:very )?top|"
                r"top(?= (?:to (?:the )?bottom|of (?:the )?(?:list|page|screen)|"
                r"result|match|pick|one|item|option|spot|pair|listing|row|position|bag|shoe|choice)\b))\b",
                "upper",
                text,
            )
            # The contextual complement can end with a pronoun. Keep a
            # separate clause naming a donor or a price after the boundary.
            filter_text = re.sub(
                r"\bto (?:go|wear) (?:with|inside) (?:them|those|these|it|that|this)(?=[,.;!?])",
                " ",
                filter_text,
            )
            filter_text = re.sub(
                r"\b(?:tie[ -]?break(?:er)?|(?:break|in|in case of) (?:a|the) tie|(?:they|prices|ratings) tie)\b",
                "equal scores",
                filter_text,
            )
            # Absence in a conditional clause isn't a request to exclude that
            # color from the first retrieval. The model still chooses the strategy.
            filter_text = re.sub(
                r"\bif (?:there (?:are|is) )?no (?=[a-z ]{1,35} (?:matches|results|options)\b)",
                "if unavailable ",
                filter_text,
            )
        clear = {slot for slot, pattern in _CLEAR.items() if re.search(pattern, text)}
        if "stock" in clear:
            filter_text = re.sub(_CLEAR["stock"], " ", filter_text)
        changes = vocabulary.parse(filter_text, include_brands=True)
        if (
            "budget" in clear
            and (changes.max_price is not None or changes.min_price is not None)
            and filter_reply(raw, clear) == "decline"
        ):
            # A correction may reject unlimited spending and supply a valid
            # replacement ceiling. Never interpret that as permission to clear it.
            clear.discard("budget")
        if not changes.subcategories:
            # "Not a messenger bag" rejects one type. Only a separate generic noun,
            # as in "bags except messenger bags", requests the remaining family.
            generic = vocabulary.article_pattern.sub(" ", target.replace("-", " "))
            for pattern, articles in _FAMILIES.items():
                if re.search(pattern, generic):
                    eligible = articles - changes.excluded_subcategories
                    changes = replace(changes, subcategories=frozenset(eligible or articles))
                    break
        chinese = bool(re.search("[\u4e00-\u9fff]", raw))
        carry = set(
            re.findall(
                r"\b(?:same |keep (?:the |my )?(?:original |previous |current |existing )?)(budget|brand|color|stock)\b",
                text,
            )
        )
        # A price operator can consume the noun in "same budget of $40".
        # Preserve that explicit constraint even when the amount is valid.
        if (changes.min_price is not None or changes.max_price is not None) and re.search(
            r"\b(?:same|keep (?:the |my )?)(?: )?(?:budget|price (?:cap|limit)|spending cap)\b"
            r"|(?:沿用|保留)(?:原来|之前|当前)?的?(?:预算|限价|价格上限)",
            primary,
            re.IGNORECASE,
        ):
            carry.add("budget")
        if clear == {"stock"} and changes.subcategories and _independent_stock_veto(raw):
            clear.remove("stock")
            carry.add("stock")
        if re.search(r"\b(?:same|keep (?:the |my )?)\s*(?:filters|conditions)\b", text):
            carry = set(_CLEAR)
        if not chinese and len(parts) == 1 and not text.startswith("new search"):
            query = primary.strip()
        refs = positions(text, count, compared)
        text = _shopping_advice(primary, text, refs, count)
        return cls(
            raw=raw,
            text=text,
            query=query,
            topic=topic_terms(text if len(parts) == 1 else normalize(query), vocabulary),
            changes=changes,
            clear=clear,
            carry=carry,
            refs=refs,
            choice=parse_choice(text, primary, refs, pending if changes == Constraints() else None)
            if interpret
            else None,
            alternative=backup,
            hints=vocabulary.suggestions(primary, changes) if interpret else (),
            invalid_budget=invalid_budget(price_subject(raw, vocabulary.article_pattern), text),
            compare=compare,
            details_after_search=details_after_search,
            chinese=chinese,
        )

    @property
    def resets_session(self) -> bool:
        return bool(_NEW_SESSION.match(self.raw.strip()))

    def say(self, en: str, zh: str) -> str:
        return zh if self.chinese else en
