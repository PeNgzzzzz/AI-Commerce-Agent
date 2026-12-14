"""Deterministic shopping phrases. Hard filters always come from the shopper's text."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace

from .constraints import CatalogVocabulary, Constraints, strip_price_bounds

# The catalog is English. Translate a small shopping vocabulary for the local demo.
_ZH = {
    "双肩背包": "backpacks",
    "双肩包": "backpacks",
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
    "t恤": "tshirts",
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
    "黄色": "yellow",
    "紫色": "purple",
    "颜色不限": "any color",
    "不限颜色": "any color",
    "品牌不限": "any brand",
    "不限品牌": "any brand",
    "取消预算": "remove budget",
    "不限预算": "remove budget",
    "预算不限": "remove budget",
    "预算不变": "same budget",
    "保留预算": "same budget",
    "条件不变": "same filters",
    "颜色不变": "same color",
    "和": "and",
    "或者": "or",
    "或": "or",
    "有货": "in stock",
    "现货": "in stock",
    "排除": "exclude",
    "不要": "exclude",
    "不含": "exclude",
    "类似": "similar",
    "相似": "similar",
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
    "最便宜": "cheapest",
    "换一批": "show more",
    "更多": "show more",
    "对比": "compare",
    "比较": "compare",
    "区别": "compare",
    "详情": "details",
    "介绍": "details",
    "多少钱": "price",
    "材质": "material",
    "最后一个": "last one",
    "重新开始": "start over",
    "重新搜索": "new search",
    "可以": "yes",
    "好的": "yes",
    "同意": "yes",
    "不用": "no",
    "不需要": "no",
    "是的": "yes",
    "下单": "checkout",
    "购买": "checkout",
    "不行": "no",
    "你好": "hello",
    "谢谢": "thanks",
}
_ZH_PATTERN = re.compile("|".join(sorted(_ZH, key=len, reverse=True)))
_ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth"]
_NUMBERS = "零一二三四五六七八九十"
_AMOUNT = r"\$?\s*(\d+(?:\.\d+)?)"
_CLEAR = {
    "color": r"\b(?:any colou?r|all colou?rs|no colou?r preference|remove (?:the )?colou?r(?: filter)?)\b",
    "brand": r"\b(?:any brand|all brands|remove (?:the )?brand(?: filter)?)\b",
    "stock": r"\b(?:any availability|include (?:all stock|preorders?|out of stock)|remove (?:the )?stock(?: filter)?)\b",
    "budget": r"\b(?:(?:remove|drop|ignore|clear|lift) (?:the |my )?(?:budget|price(?: limit| cap| filter)?)|any (?:price|budget)|no (?:budget|price limit))\b",
}
_COMPARE = re.compile(r"\b(?:compare|comparison|vs|versus|differences?|cheapest|which (?:is|one|of))\b")
_COMPOUND = re.compile(r"\b(?:and |then )?(?:then )?(compare|tell me about|show details for)\b")
_FAMILIES = {
    r"\b(?:shoes?|sneakers?)\b": {"formal_shoes", "casual_shoes", "sports_shoes"},
    r"\bbags?\b": {"backpacks", "handbags", "laptop_bag", "messenger_bag", "duffel_bag"},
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


def normalize(message: str) -> str:
    text = message.strip().lower().replace("gray", "grey").replace("’", "'")
    if re.search("[\u4e00-\u9fff]", text):
        text = re.sub(r"比(.{1,12}?)(?:更)?便宜", r" cheaper than \1 ", text)
        text = re.sub(r"第([一二三四五六七八九十]|\d+)", lambda m: f" #{_number(m[1])} ", text)
        text = re.sub(r"前([两二三]|\d+)", lambda m: f" first {_number(m[1])} ", text)
        text = re.sub(_AMOUNT + r"\s*(?:美元|美金|元)?(?:以内|以下)", r" at most \1 ", text)
        text = _ZH_PATTERN.sub(lambda m: f" {_ZH[m[0]]} ", text)
        text = re.sub(
            r"不超过|最多|至多|预算(?:放宽到|提高到|降到|改为|改成|是|为)?(?=\s*\$?\d)", " at most ", text
        )
        text = re.sub("不低于|至少", " at least ", text)
        text = re.sub("低于|小于", " under ", text)
        text = re.sub("高于|超过", " over ", text)
        text = re.sub("[\u4e00-\u9fff，。！？、]", " ", text)
    text = re.sub(r"\bbetween\s*" + _AMOUNT + r"\s+and\s*" + _AMOUNT, r"at least \1 at most \2", text)
    text = re.sub(
        r"\b(?:budget(?: (?:is|to|of))?|max price(?: of)?|up to|make it)\s*" + _AMOUNT, r"at most \1", text
    )
    text = re.sub(_AMOUNT + r"\s+or (?:less|lower)\b", r" at most \1", text)
    text = re.sub(r"\b(?:don't want|do not want|anything but)\b", "exclude", text)
    text = re.sub(
        r"\b(?:number|item|option|product) (one|two|three)\b",
        lambda m: "#" + str(("one", "two", "three").index(m[1]) + 1),
        text,
    )
    text = re.sub(r"\b(?:cheaper|less expensive) than (\$\s*\d+|\d{2,})", r"under \1", text)
    text = re.sub(r"\b(tell me about|cheaper than|similar to|details for) (\d+)\b", r"\1 #\2", text)
    return " ".join(text.split()).strip("!?., ")[:4000]


def positions(text: str, count: int) -> list[int]:
    """Resolve ordinals without interpreting a budget as an item number."""
    clean = strip_price_bounds(text)
    group = re.search(r"\b(?:top|first) (two|three|\d+)\b", clean)
    if group:
        n = {"two": 2, "three": 3}.get(group[1]) or int(group[1][:6])
        return list(range(1, n + 1)) if 1 <= n <= 3 else [0]
    ordinals = "|".join(_ORDINALS)
    pattern = (
        rf"\b({ordinals}|last)\b|(?:#\s*|\b(?:option|item|number|product) )(\d+)\b|\b(\d+)(?:st|nd|rd|th)\b"
    )
    if _COMPARE.search(clean) or re.fullmatch(r"[\d #,]+(?:and [#\d ]+)?", clean):
        pattern += r"|(?<![\w$.])(\d+)\b"
    result = []
    for match in re.finditer(pattern, clean):
        word = next(value for value in match.groups() if value is not None)
        if word == "last":
            result.append(count)
        elif word in _ORDINALS:
            result.append(_ORDINALS.index(word) + 1)
        else:
            result.append(int(word[:6]))
    return result


def topic_terms(text: str, vocabulary: CatalogVocabulary) -> str:
    """Keep descriptive terms separate from editable slots so removed filters stay removed."""
    text = strip_price_bounds(text)
    for pattern in _CLEAR.values():
        text = re.sub(pattern, " ", text)
    text = vocabulary.brand_pattern.sub(" ", text)
    text = vocabulary.color_pattern.sub(" ", text)
    return " ".join(re.findall(r"[a-z0-9]+", _FILLERS.sub(" ", text)))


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
    compare: bool
    details_after_search: bool
    chinese: bool

    @classmethod
    def parse(
        cls, raw: str, vocabulary: CatalogVocabulary, count: int, pending: str | None = None
    ) -> Request:
        text = normalize(raw)
        if pending == "budget" and re.fullmatch(_AMOUNT, text):
            text = f"at most {text}"
        compare = bool(_COMPARE.search(text))
        parts = _COMPOUND.split(text, maxsplit=1)
        query = parts[0].strip(" ,")
        details_after_search = bool(query and len(parts) > 1 and parts[1] != "compare")
        if not query:
            query = re.sub(r"^compare (?:the )?(?:(?:first|top) (?:two|three|\d+) )?", "", text)
        query = re.sub(r"^new search\b[ ,:]*", "", query)
        # An item worn with the target (for example, socks inside shoes) is context.
        target = re.split(r"\b(?:to (?:go|wear) (?:with|inside)|to match my|to keep my)\b", text, maxsplit=1)[
            0
        ]
        changes = vocabulary.parse(target, include_brands=True)
        if not changes.subcategories:
            for pattern, articles in _FAMILIES.items():
                if re.search(pattern, target):
                    changes = replace(changes, subcategories=frozenset(articles))
                    break
        chinese = bool(re.search("[\u4e00-\u9fff]", raw))
        carry = set(re.findall(r"\b(?:same|keep (?:the |my )?)(?: )?(budget|brand|color|stock)\b", text))
        if re.search(r"\b(?:same|keep (?:the |my )?)\s*(?:filters|conditions)\b", text):
            carry = set(_CLEAR)
        if not chinese and len(parts) == 1 and not text.startswith("new search"):
            query = raw.strip()
        return cls(
            raw=raw,
            text=text,
            query=query,
            topic=topic_terms(text if len(parts) == 1 else normalize(query), vocabulary),
            changes=changes,
            clear={slot for slot, pattern in _CLEAR.items() if re.search(pattern, text)},
            carry=carry,
            refs=positions(text, count),
            compare=compare,
            details_after_search=details_after_search,
            chinese=chinese,
        )

    def say(self, en: str, zh: str) -> str:
        return zh if self.chinese else en
