"""Parse a small set of explicit shopping constraints from the original user text."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache

from .decisions import article_hints
from .prices import price_bounds

TOPIC_GROUPS = {
    "shoes": frozenset({"formal_shoes", "casual_shoes", "sports_shoes"}),
    "bags": frozenset({"backpacks", "handbags", "laptop_bag", "messenger_bag", "duffel_bag"}),
}


def topic_key(types: frozenset[str]) -> str | None:
    """Only one catalog type or a complete, named family has a stable lookup key."""
    if len(types) == 1:
        return next(iter(types))
    return next((name for name, group in TOPIC_GROUPS.items() if types == group), None)


def _words(value: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", value.lower().replace("gray", "grey")))


def is_generic_visual_query(query: str) -> bool:
    """A visual reference is generic only when it has no modifying terms."""
    normalized = _words(query or "")
    if not normalized:
        return True
    return bool(
        re.fullmatch(
            r"(?:(?:can|could|would) you )?(?:please )?(?:(?:find|show)(?: me)? )?"
            r"(?:(?:something|items?|products?) )?(?:like this|similar(?: to this)?)"
            r"(?: please)?",
            normalized,
        )
    )


# More specific phrases take precedence over their substrings ("lounge shorts", "shorts").
_ALIASES = {
    "t shirt": "tshirts",
    "t shirts": "tshirts",
    "tee": "tshirts",
    "tees": "tshirts",
    "running shoes": "sports_shoes",
    "running shoe": "sports_shoes",
    "sports shoe": "sports_shoes",
    "formal shoe": "formal_shoes",
    "casual shoe": "casual_shoes",
    "boxer shorts": "boxers",
    "nightdresses": "nightdress",
    "basketball shoes": "sports_shoes",
    "trainers": "sports_shoes",
    "dress shoes": "formal_shoes",
    "dress shoe": "formal_shoes",
    "suit shoes": "formal_shoes",
    "work pants": "trousers",
    "slacks": "trousers",
    "wristwatch": "watches",
    "wristwatches": "watches",
    "tie": "ties",
    "laptop case": "laptop_bag",
    "laptop cases": "laptop_bag",
    "notebook bag": "laptop_bag",
    "notebook bags": "laptop_bag",
    "flip flops": "flip_flops",
    "backpack": "backpacks",
    "rucksack": "backpacks",
    "scarves": "scarves",
    "scarf": "scarves",
    "watch": "watches",
    "dress": "dresses",
    "clutch": "clutches",
    "joggers": "track_pants",
    "jogging bottoms": "track_pants",
    "sweatpants": "track_pants",
    "sweat pants": "track_pants",
    "bathrobe": "bath_robe",
    "bathrobes": "bath_robe",
    "robes": "bath_robe",
    "robe": "bath_robe",
    "short skirt": "skirts",
    "short skirts": "skirts",
    "baseball cap": "caps",
    "baseball caps": "caps",
    "hat": "caps",
    "hats": "caps",
    "jewelry set": "jewellery_set",
    "jewelry sets": "jewellery_set",
    "gift set": "accessory_gift_set",
    "gift sets": "accessory_gift_set",
    # Endings such as -es and -as are deliberately excluded from
    # automatic singularization. Keep the unambiguous catalog forms.
    "camisole": "camisoles",
    "glove": "gloves",
    "kurta": "kurtas",
    "saree": "sarees",
    "sari": "sarees",
    "saris": "sarees",
    "shoe accessory": "shoe_accessories",
    "stole": "stoles",
    "sunglass": "sunglasses",
    "vest": "innerwear_vests",
    "vests": "innerwear_vests",
    "necktie": "ties",
    "neckties": "ties",
    "capri pants": "capris",
    "patiala pants": "patiala",
    "capri": "capris",
    "high heels": "heels",
    "mobile pouches": "mobile_pouch",
    "mobile pouch": "mobile_pouch",
    "necklace": "necklace_and_chains",
    "necklaces": "necklace_and_chains",
}
_NEGATIVE_PREFIX = (
    r"\b(?:not|no|exclude|excluding|except|without|anything but|avoid|skip|leave out|instead of)"
    r"\s+(?:(?:a|an|the) )?"
)
_NEGATION = re.compile(_NEGATIVE_PREFIX + "$")


def _mentions(pattern: re.Pattern, words: str):
    previous_end = 0
    negated = False
    for match in pattern.finditer(words):
        between = words[previous_end : match.start()]
        negated = bool(_NEGATION.search(between)) or bool(
            negated and re.fullmatch(r"(?:and|or|nor)(?: a| an| the)?", between.strip())
        )
        rejected = re.match(
            r" (?:is|are) (?:out(?! of stock)|off limits|not an option)\b", words[match.end() :]
        )
        yield match[0], negated or bool(rejected)
        previous_end = match.end()


@lru_cache(maxsize=8)
def _article_names(subcategories: tuple[str, ...]) -> dict[str, str]:
    names = {key: value for key, value in _ALIASES.items() if value in subcategories}
    for subcategory in subcategories:
        phrase = subcategory.replace("_", " ")
        names[phrase] = subcategory
        if not phrase.endswith("s"):
            names[phrase + ("es" if phrase.endswith(("ch", "sh", "x")) else "s")] = subcategory
        if phrase.endswith("s") and not phrase.endswith(("ss", "ies", "as", "es")):
            names[phrase[:-1]] = subcategory
    return names


@dataclass(frozen=True)
class Constraints:
    subcategories: frozenset[str] = frozenset()
    colors: frozenset[str] = frozenset()
    excluded_colors: frozenset[str] = frozenset()
    excluded_brands: frozenset[str] = frozenset()
    max_price: float | None = None
    min_price: float | None = None
    max_inclusive: bool = True
    min_inclusive: bool = True
    in_stock: bool = False
    brands: frozenset[str] = frozenset()
    excluded_subcategories: frozenset[str] = frozenset()

    def matches(self, product: dict) -> bool:
        if product.get("subcategory") in self.excluded_subcategories:
            return False
        if self.subcategories and product.get("subcategory") not in self.subcategories:
            return False
        if self.colors or self.excluded_colors:
            color = _words(product.get("color", ""))
            if self.colors and color not in self.colors:
                return False
            if color in self.excluded_colors:
                return False
        if self.brands or self.excluded_brands:
            brand = _words(product.get("brand", ""))
            if (self.brands and brand not in self.brands) or brand in self.excluded_brands:
                return False
        if self.in_stock and product.get("inventory_status") != "in_stock":
            return False
        if self.min_price is not None or self.max_price is not None:
            price = product.get("price")
            if price is None:
                return False
            if self.max_price is not None and (
                price > self.max_price or (not self.max_inclusive and price == self.max_price)
            ):
                return False
            if self.min_price is not None and (
                price < self.min_price or (not self.min_inclusive and price == self.min_price)
            ):
                return False
        return True


class CatalogVocabulary:
    """Build matchers once per catalog, independently of evaluation labels."""

    def __init__(self, products: list[dict]):
        self.articles = _article_names(
            tuple(sorted({p["subcategory"] for p in products if p.get("subcategory")}))
        )
        colors = {_words(p["color"]) for p in products if p.get("color")}
        brands = {_words(p["brand"]) for p in products if p.get("brand")}

        def pattern(values, *, nouns=False):
            names = sorted((name for name in values if name), key=lambda x: (-len(x), x))
            # A verb with a particle or direct object can look like a
            # garment. Use the same noun boundaries for filters and Qwen.
            forms = (
                {
                    "stocking": r"stocking(?! (?:up\b|(?:a|an|the|my|our|your) ))",
                    "stole": r"stole(?! (?:a|an|the|my|our|your|his|her|their) )",
                }
                if nouns
                else {}
            )
            alternatives = (forms.get(n, re.escape(n)) for n in names)
            return re.compile(r"\b(?:" + "|".join(alternatives) + r")\b" if names else r"(?!)")

        self.article_pattern = pattern(self.articles, nouns=True)
        # Include broad nouns only for binding category roles. A longer
        # catalog name such as "running shoes" still wins as one mention.
        self.topics = {
            "shoe": "shoes",
            "shoes": "shoes",
            "sneaker": "shoes",
            "sneakers": "shoes",
            "bag": "bags",
            "bags": "bags",
            **self.articles,
        }
        self.topic_pattern = pattern(self.topics, nouns=True)
        self.color_pattern = pattern(colors - {"na", "multi"})
        self.brand_pattern = pattern(brands)
        modifier = rf"(?:{self.color_pattern.pattern}|{self.brand_pattern.pattern})"
        # "Available" modifying merchandise is a stock constraint. Asking
        # about available sizes, colors or shipping methods isn't one.
        self.available_items = re.compile(
            rf"\bavailable (?:{modifier} ){{0,2}}{self.topic_pattern.pattern}"
        )
        self.rejected_phrase = re.compile(
            _NEGATIVE_PREFIX + rf"(?:{modifier} ){{1,2}}({self.article_pattern.pattern})"
        )

    def topic_order(
        self, text: str, allowed: frozenset[str], *, include_rejected: bool = False
    ) -> tuple[str, ...]:
        """A family is one phrase even when it names several catalog types."""
        tokens = _words(text)
        if "specifically" in tokens or "namely" in tokens:
            # A qualified family and its literal subtype can describe the
            # same entity. Keep both names if the subtype doesn't belong.
            def narrow(match):
                family = self.topics.get(match[1])
                detail = self.topic_pattern.match(tokens, match.end())
                if detail and self.topics[detail[0]] in TOPIC_GROUPS.get(family, ()):
                    return ""
                return match[0]

            tokens = re.sub(r"\b(\w+) (?:next )?(?:specifically|namely) (?:the )?", narrow, tokens)

        # A numbered card like "the second bag" can refer to a specific
        # subtype named earlier. A separately addressed family still gets
        # its own slot, as does a family mentioned as a budget source.
        def card_name(match):
            family = self.topics.get(match[1])
            if len(allowed) == 1 and allowed <= TOPIC_GROUPS.get(family, frozenset()):
                return ""
            return match[0]

        tokens = re.sub(
            r"\b(?:first|second|third|last|middle) (bags?|shoes?)\b(?! (?:search|limit|budget|cap|query)\b)",
            card_name,
            tokens,
        )
        names = []
        for word, negated in _mentions(self.topic_pattern, tokens):
            name = self.topics[word]
            if (not negated and (name in allowed or word not in self.articles)) or (
                negated and include_rejected
            ):
                names.append(name)
        return tuple(dict.fromkeys(names))

    def suggestions(self, text: str, filters: Constraints) -> tuple[str, ...]:
        """Use location and purpose only when the shopper did not name a product."""
        if filters.subcategories or re.search(r"\b(?:shoes?|sneakers?|bags?)\b", text, re.IGNORECASE):
            return ()
        return article_hints(text, set(self.articles.values()) - filters.excluded_subcategories)

    def parse(self, query: str, *, include_brands: bool = False) -> Constraints:
        # A complementary item ("a tie to go with my white shirt") is context.
        target = re.split(
            r"\b(?:to (?:go|wear) (?:with|inside)|to keep my|to match my)\b",
            query,
            maxsplit=1,
            flags=re.IGNORECASE,
        )[0]
        words = _words(target)
        # In "a black backpack, not a black handbag", the second color belongs
        # only to the rejected article. Keep single-article color edits intact.
        if len({self.articles[m[0]] for m in self.article_pattern.finditer(words)}) > 1:
            words = self.rejected_phrase.sub(r"exclude \1", words)
        subcategories = set()
        excluded_subcategories = set()
        colors = set()
        excluded_colors = set()
        excluded_brands = set()
        brands = set()
        for article, negated in _mentions(self.article_pattern, words):
            (excluded_subcategories if negated else subcategories).add(self.articles[article])
        for color, negated in _mentions(self.color_pattern, words):
            (excluded_colors if negated else colors).add(color)
        for brand, negated in _mentions(self.brand_pattern, words):
            if negated:
                excluded_brands.add(brand)
            elif include_brands and brand not in {"only", "na", "id", "w", "basics", "ant"}:
                brands.add(brand)
        return Constraints(
            subcategories=frozenset(subcategories),
            excluded_subcategories=frozenset(excluded_subcategories),
            colors=frozenset(colors),
            excluded_colors=frozenset(excluded_colors),
            excluded_brands=frozenset(excluded_brands),
            brands=frozenset(brands),
            in_stock=bool(re.search(r"\bin[ -]stock\b", query, flags=re.IGNORECASE))
            or any(not negated for _, negated in _mentions(self.available_items, words)),
            **price_bounds(query),
        )
