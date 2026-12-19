"""Separate a choice within a slate from a request to retrieve alternatives."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Literal

Priority = Literal["price", "rating"]

# Location and purpose are weak evidence, not article filters. Multiple independent cues
# can narrow the choices. Retain ties so the planner can abstain or ask a question.
_USES = {
    r"\bwrists?\b|手腕|腕上": {"watches", "bangle", "bracelet"},
    r"\b(?:fingers?|hands?)\b|手指|手掌|双手|手上": {"gloves", "ring", "bracelet"},
    r"\b(?:neck|throat)\b|脖子|颈部": {"necklace_and_chains", "scarves", "ties", "mufflers"},
    r"\b(?:feet|foot|toes?)\b|脚上|双脚|脚趾": {"socks", "flats", "sandals", "sports_shoes"},
    r"\b(?:waist|waistband|hips?)\b|腰间|腰带环|裤腰|腰上": {"belts", "trousers", "suspenders"},
    r"\b(?:fasten(?:ers?|ing)?|buckle|hold up|loops?)\b|固定|扣紧|环扣|系紧": {
        "cufflinks",
        "belts",
        "ties",
    },
    r"\b(?:cuffs?|sleeves?)\b|袖口|袖子": {"cufflinks", "shirts", "jackets"},
    r"\b(?:glare|sun|sunlight|eyes?)\b|阳光|眩光|遮阳|眼睛|刺眼": {"sunglasses", "caps", "scarves"},
    r"\b(?:cash|banknotes?|coins?|credit cards?|debit cards?)\b|现金|零钱|钞票|银行卡|信用卡": {
        "wallets",
        "clutches",
        "handbags",
    },
    r"\b(?:carry|pack|luggage|storage)\b|收纳|随身携带|装下|行李": {
        "backpacks",
        "laptop_bag",
        "messenger_bag",
        "duffel_bag",
        "handbags",
        "wallets",
        "clutches",
    },
    r"\b(?:workout|training|jogging|marathon|gym)\b|健身|训练|马拉松": {
        "sports_shoes",
        "duffel_bag",
        "shorts",
        "track_pants",
        "tracksuits",
    },
    r"\b(?:cold|warm|warmth|winter)\b|冬天|暖和|保暖|御寒": {
        "gloves",
        "socks",
        "jackets",
        "sweaters",
        "scarves",
        "mufflers",
    },
    r"\b(?:jewel(?:le)?ry|jewels?|ornaments?)\b|首饰|珠宝|饰品": {
        "bracelet",
        "bangle",
        "necklace_and_chains",
        "earrings",
        "ring",
        "pendant",
    },
}


def article_hints(raw: str, articles: set[str]) -> tuple[str, ...]:
    scores = Counter(
        article
        for pattern, group in _USES.items()
        if re.search(pattern, raw, re.IGNORECASE)
        for article in group & articles
    )
    best = max(scores.values(), default=0)
    if best == 1 and len(scores) == 1:
        # Catalog omissions do not make a weak cue conclusive.
        return ()
    return tuple(sorted(key.replace("_", " ") for key, score in scores.items() if score == best))


_CHOOSE = re.compile(
    r"\b(?:help me (?:choose|decide|pick)|(?:pick|choose|recommend|select) (?:one|for me|between|from)|"
    r"(?:what|which)(?: one)? (?:would you|should i|do you) (?:go with|pick|choose|buy|recommend|prefer|get)|"
    r"which (?:one )?is (?:best|better)|your (?:choice|pick)|which of .{0,50} (?:pick|choose|recommend))\b"
    r"|(?:怎么选|该选|选哪|推荐哪|你会选|帮我挑|选一个|挑一个|哪个更好|哪件更好)"
)
_PRICE = re.compile(
    r"\b(?:lowest price|price (?:comes )?first|least expensive|"
    r"(?:pick|choose|select|take|recommend|go (?:for|with)) (?:the )?"
    r"(?:cheap(?:er|est)|less expensive|more affordable|lower[ -]priced))\b"
    r"|(?:选|挑|要)(?:更|最)?便宜|(?:更看重|优先考虑)价格|价格更低"
)
_RATING = re.compile(
    r"\b(?:(?:best|better|top|higher|highest)[ -](?:rated|rating|reviews?)|most stars|rating (?:comes )?first)\b"
    r"|(?:更看重|优先考虑)评分|(?:评分|评价)(?:更高|最高|更好|最好)"
)
_PAIR = re.compile(r"\b(?:(?:those|these|the) (?:two|pair)|both of (?:them|these))\b|(?:这|那|刚才的?)两")
_PAGE = re.compile(
    r"\b(?:all (?:three|of them|of these|options|results)|whole (?:page|list)|entire list)\b|全部|所有|这三"
)
_ALTERNATIVE = re.compile(r"\b(?:cheaper|less expensive|more affordable|lower priced) than\b")
_DECLINED = re.compile(
    r"\b(?:never|do not|don't|not) (?:(?:pick|choose|want|use|prioritize|care about) )?(?:the )?"
    r"(?P<en>cheapest|cheaper|lowest price|price|highest rated|best rated|ratings?|reviews?)\b"
    r"|(?:不要|别|不想|不看|不在乎|不考虑)(?:选|挑|优先考虑)?(?:最|更)?(?P<zh>便宜|价格|评分|评价)"
)


def ordered_priority(raw: str) -> Priority | None:
    """Recognize explicit trade-offs in either direction, without assigning arbitrary weights."""
    words = re.sub(r"\b(?:cost|price)\b|价格|价钱", " price ", raw.lower())
    words = re.sub(r"\b(?:ratings?|reviews?|stars?)\b|评分|评价", " rating ", words)
    words = " ".join(words.split())
    order = re.search(
        r"\b(price|rating) (?:(?:is |matters )?more (?:important )?than|over|before|rather than|比) "
        r"(price|rating)\b(?: 更重要| 优先)?",
        words,
    )
    if not order or order[1] == order[2]:
        return None
    if " 比 " in order[0] and not order[0].endswith(("更重要", "优先")):
        return None
    if re.search(r"(?:\bnot|不|别)\s*$", words[: order.start()]):
        return None
    return order[1]


@dataclass(frozen=True)
class Choice:
    """The criterion can be missing. Resolve the scope only after the relevant cards are known."""

    priority: Priority | None
    scope: Literal["listed", "pair", "page", "previous"]

    def candidates(self, refs: list[int], compared: tuple[int, ...], count: int) -> tuple[int, ...]:
        page = tuple(range(1, count + 1))
        if self.scope == "listed":
            group = tuple(refs)
            if len(group) not in {2, 3}:
                return ()
        elif self.scope == "pair":
            group = compared or page
            if len(group) != 2:
                return ()
        else:
            group = page if self.scope == "page" else compared or page
        if len(set(group)) != len(group) or not all(1 <= pos <= count for pos in group):
            return ()
        return group


def parse_choice(text: str, raw: str, refs: list[int], pending: str | None) -> Choice | None:
    if _ALTERNATIVE.search(text):
        return None
    # English normalization deliberately drops untranslated Chinese. Retain it for intent only.
    words = text + " " + raw if re.search("[\u4e00-\u9fff]", raw) else text
    pick = bool(_CHOOSE.search(words))
    if len(refs) >= 2:
        pick |= bool(re.search(r"\b(?:choose|pick|select)\b|(?:选|挑).*(?:便宜|评分|价格)", words))
    price, rating = bool(_PRICE.search(words)), bool(_RATING.search(words))
    if (pending == "priority" and not refs) or pick:
        price |= bool(
            re.search(
                r"\b(?:spend less|save money|less expensive|cheap(?:er|est)?|cost|price)\b|价格|省钱", words
            )
        )
        rating |= bool(re.search(r"\b(?:ratings?|reviews?|stars?)\b|评分|评价", words))
    preference = ordered_priority(raw)
    if preference:
        price, rating = preference == "price", preference == "rating"
    if not (pick or price or rating):
        return None
    # Rejecting one criterion by itself is not consent to the other one.
    for match in _DECLINED.finditer(raw.lower().replace("’", "'")):
        if (match["en"] or match["zh"]) in {"price", "cheaper", "cheapest", "lowest price", "便宜", "价格"}:
            price = False
        else:
            rating = False
    if refs:
        scope = "listed"
    elif _PAGE.search(words):
        scope = "page"
    elif _PAIR.search(words):
        scope = "pair"
    else:
        scope = "previous"
    # Do not choose an arbitrary objective when the shopper gave equal or conflicting signals.
    return Choice(None if price == rating else "price" if price else "rating", scope)
