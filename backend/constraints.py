"""Parse a small set of explicit shopping constraints from the original user text."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache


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
    "basketball shoes": "sports_shoes",
    "trainers": "sports_shoes",
    "dress shoes": "formal_shoes",
    "flip flops": "flip_flops",
    "backpack": "backpacks",
    "rucksack": "backpacks",
    "scarves": "scarves",
    "scarf": "scarves",
    "watch": "watches",
    "dress": "dresses",
    "clutch": "clutches",
    "joggers": "track_pants",
    "necktie": "ties",
}
_NEGATIVE_PREFIX = (
    r"\b(?:not|no|exclude|excluding|except|without|anything but|avoid|skip|leave out|instead of)"
    r"\s+(?:(?:a|an|the) )?"
)
_NEGATION = re.compile(_NEGATIVE_PREFIX + "$")
_UPPER = re.compile(
    r"(<=|<|less than|under|below|up to|at most|no more than|max(?:imum)?(?: of)?|budget of)\s*\$?\s*(\d+(?:\.\d+)?)\b"
)
_LOWER = re.compile(r"(>=|>|more than|over|above|at least)\s*\$?\s*(\d+(?:\.\d+)?)\b")


def strip_price_bounds(text: str) -> str:
    return _LOWER.sub(" ", _UPPER.sub(" ", text))


def _mentions(pattern: re.Pattern, words: str):
    previous_end = 0
    negated = False
    for match in pattern.finditer(words):
        between = words[previous_end : match.start()]
        negated = bool(_NEGATION.search(between)) or bool(
            negated and re.fullmatch(r"(?:and|or|nor)(?: a| an| the)?", between.strip())
        )
        yield match[0], negated
        previous_end = match.end()


@lru_cache(maxsize=8)
def _article_names(subcategories: tuple[str, ...]) -> dict[str, str]:
    names = {key: value for key, value in _ALIASES.items() if value in subcategories}
    for subcategory in subcategories:
        phrase = subcategory.replace("_", " ")
        names[phrase] = subcategory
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

        def pattern(values):
            names = sorted((name for name in values if name), key=lambda x: (-len(x), x))
            return re.compile(r"\b(?:" + "|".join(map(re.escape, names)) + r")\b" if names else r"(?!)")

        self.article_pattern = pattern(self.articles)
        self.color_pattern = pattern(colors - {"na", "multi"})
        self.brand_pattern = pattern(brands)
        modifier = rf"(?:{self.color_pattern.pattern}|{self.brand_pattern.pattern})"
        self.rejected_phrase = re.compile(
            _NEGATIVE_PREFIX + rf"(?:{modifier} ){{1,2}}({self.article_pattern.pattern})"
        )

    def parse(self, query: str, *, include_brands: bool = False) -> Constraints:
        # A complementary item ("a tie to go with my white shirt") is context.
        target = re.split(
            r"\b(?:to go with|to wear with|to keep my|to match my)\b",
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
        upper = _UPPER.search(query.lower())
        lower = _LOWER.search(_UPPER.sub(" ", query.lower()))
        return Constraints(
            subcategories=frozenset(subcategories),
            excluded_subcategories=frozenset(excluded_subcategories),
            colors=frozenset(colors),
            excluded_colors=frozenset(excluded_colors),
            excluded_brands=frozenset(excluded_brands),
            brands=frozenset(brands),
            max_price=float(upper[2]) if upper else None,
            max_inclusive=not upper or upper[1] not in {"under", "below", "less than", "<"},
            min_price=float(lower[2]) if lower else None,
            min_inclusive=not lower or lower[1] in {">=", "at least"},
            in_stock=bool(re.search(r"\bin stock\b", words)),
        )
