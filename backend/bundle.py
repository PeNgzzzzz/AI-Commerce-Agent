"""Typed shopping lists and a small exact solver. All money in the solver is integer cents."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from math import sqrt

from .constraints import Constraints, _words

MAX_ITEMS = 4
PAIR_PREFERENCE = 50


def cents(value) -> int:
    amount = Decimal(str(value)) * 100
    if not amount.is_finite() or amount < 0 or amount != int(amount):
        raise ValueError("Expected a nonnegative price with at most two decimal places")
    return int(amount)


@dataclass(frozen=True)
class Slot:
    article: str
    filters: Constraints = field(default_factory=Constraints)
    locked: str | None = None
    omitted: frozenset[str] = frozenset()
    # Only category ranking is cached. Reapply availability, edits and preferences on every turn.
    order: tuple[str, ...] = ()

    def accepts(self, p: dict) -> bool:
        return (
            p["subcategory"] == self.article
            and p["inventory_status"] == "in_stock"
            and (not self.locked or str(p["id"]) == self.locked)
            and str(p["id"]) not in self.omitted
            and self.filters.matches(p)
        )


@dataclass(frozen=True)
class Plan:
    slots: tuple[Slot, ...]
    budget: int | None = None
    strict: bool = False
    same_color: bool = False
    same_brand: bool = False
    different_colors: bool = False
    different_brands: bool = False
    prefer_matching: frozenset[str] = frozenset()
    prefer_distinct: frozenset[str] = frozenset()
    prefer_colors: frozenset[str] = frozenset()
    prefer_brands: frozenset[str] = frozenset()
    excluded_brands: frozenset[str] = frozenset()
    excluded_colors: frozenset[str] = frozenset()

    def __post_init__(self):
        if not 2 <= len(self.slots) <= MAX_ITEMS:
            raise ValueError("A bundle needs two to four slots")
        if len({slot.article for slot in self.slots}) != len(self.slots):
            raise ValueError("Each slot must request a different article type")
        if self.budget is not None and self.budget < 0:
            raise ValueError("Invalid total budget")
        if (self.prefer_matching | self.prefer_distinct) - {
            "color",
            "brand",
        } or self.prefer_matching & self.prefer_distinct:
            raise ValueError("Invalid pairing preference")

    @property
    def limit(self) -> int | None:
        return self.budget - int(self.strict) if self.budget is not None else None

    def accepts(self, slot: Slot, p: dict) -> bool:
        return (
            slot.accepts(p)
            and _words(p["brand"]) not in self.excluded_brands
            and _words(p["color"]) not in self.excluded_colors
        )

    def allows(self, chosen, p: dict) -> bool:
        if self.same_color and chosen and chosen[0]["color"] != p["color"]:
            return False
        if self.same_brand and chosen and chosen[0]["brand"] != p["brand"]:
            return False
        if self.different_colors and any(item["color"] == p["color"] for item in chosen):
            return False
        return not self.different_brands or all(item["brand"] != p["brand"] for item in chosen)

    def valid(self, products, *, ignore_budget=False) -> bool:
        if len(products) != len(self.slots):
            return False
        if not ignore_budget and (self.limit is None or total(products) > self.limit):
            return False
        return all(
            self.accepts(slot, p) and self.allows(products[:i], p)
            for i, (slot, p) in enumerate(zip(self.slots, products, strict=True))
        )


def total(products):
    return sum(cents(p["price"]) for p in products)


@dataclass(frozen=True)
class Selection:
    plan: Plan
    ids: tuple[str, ...] = ()
    cheapest: tuple[str, ...] = ()

    def validate(self, catalog):
        for slot in self.plan.slots:
            if any(catalog[pid]["subcategory"] != slot.article for pid in slot.order):
                raise ValueError("Stored candidates have the wrong type")
            if len(set(slot.order)) != len(slot.order):
                raise ValueError("Duplicate candidates")
            if slot.locked and catalog[slot.locked]["subcategory"] != slot.article:
                raise ValueError("Unexpected locked product")
        for ids, minimum in ((self.ids, False), (self.cheapest, True)):
            if ids and not self.plan.valid([catalog[pid] for pid in ids], ignore_budget=minimum):
                raise ValueError("Invalid saved selection")


@dataclass(frozen=True)
class Bundle:
    current: Selection
    # If an edit fails, keep an explicit undo target, never pass it off as a valid result.
    previous: Selection | None = None
    changed: tuple[int, ...] = ()
    missing: tuple[int, ...] = ()

    def validate(self, catalog, page):
        self.current.validate(catalog)
        if tuple(str(p["id"]) for p in page) != self.current.ids:
            raise ValueError("Bundle and visible products disagree")
        if self.previous:
            self.previous.validate(catalog)
            if not self.previous.ids or self.current.ids:
                raise ValueError("Invalid rollback target")


@dataclass(frozen=True)
class Offer:
    product: dict
    price: int
    relevance: int
    personal: int = 0

    @property
    def pid(self):
        return str(self.product["id"])

    @property
    def score(self):
        return self.relevance + self.personal


def make_offer(product, rank, plan, *, personal=0):
    soft = int(_words(product["color"]) in plan.prefer_colors)
    soft += int(_words(product["brand"]) in plan.prefer_brands)
    return Offer(product, cents(product["price"]), round(100 / sqrt(rank)) + 200 * soft, personal)


def compatibility(a, b, plan: Plan):
    """An interpretable coordination prior, with no labels learned from purchases."""
    base = (
        12 * (a["color"] == b["color"])
        + 10 * (bool(a.get("style")) and a["style"] == b.get("style"))
        + 6 * bool(set(a.get("use_cases", ())).intersection(b.get("use_cases", ())))
        + 4 * (bool(a.get("season")) and a["season"] == b.get("season"))
    )
    if not plan.prefer_matching and not plan.prefer_distinct:
        return base
    matches = sum(a[k] == b[k] for k in plan.prefer_matching)
    distinct = sum(a[k] != b[k] for k in plan.prefer_distinct)
    return base + PAIR_PREFERENCE * (matches + distinct)


def solve(
    plan: Plan, pools, *, keep: tuple[str | None, ...] = (), cheapest=False, coordinated=True
) -> tuple[Offer, ...]:
    """Branch and bound. Prefer fewer unrequested changes, then utility, price and ID.

    The price pass ignores only the shared cap. It supplies an exact minimum even
    with locks, distinct brands or matching colors. A partial bundle is never returned.
    """
    n = len(plan.slots)
    if len(pools) != n or (keep and len(keep) != n):
        raise ValueError("Misaligned shopping slots")
    if not cheapest and plan.limit is None:
        return ()
    keep = (None,) * n if not keep or cheapest else keep
    ordered = []
    for i, (slot, pool) in enumerate(zip(plan.slots, pools, strict=True)):
        options = [o for o in pool if plan.accepts(slot, o.product)]
        if not options:
            return ()
        if cheapest:
            options.sort(key=lambda o: (o.price, o.pid))
        else:
            options.sort(key=lambda o: (o.pid != keep[i], -o.score, o.price, o.pid))
        ordered.append(options)

    # Cheap suffix lower bounds and optimistic utility upper bounds. A remaining
    # pair can add 32 base points plus one bonus per requested relationship.
    max_pair = 32 + PAIR_PREFERENCE * (len(plan.prefer_matching) + len(plan.prefer_distinct))
    floor = [0] * (n + 1)
    ceiling = [0] * (n + 1)
    edits = [0] * (n + 1)
    for i in reversed(range(n)):
        floor[i] = floor[i + 1] + min(o.price for o in ordered[i])
        ceiling[i] = (
            ceiling[i + 1] + max(o.score for o in ordered[i]) + (max_pair * i if coordinated else 0)
        )
        edits[i] = edits[i + 1] + int(bool(keep[i]) and all(o.pid != keep[i] for o in ordered[i]))
    if cheapest and not (
        plan.same_color or plan.different_brands or plan.same_brand or plan.different_colors
    ):
        return tuple(pool[0] for pool in ordered)

    best = ()
    key = None
    path = []
    products = []

    def visit(i, changes, value, spent):
        nonlocal best, key
        if not cheapest and spent + floor[i] > plan.limit:
            return
        if key is not None:
            if cheapest and spent + floor[i] >= key[0]:
                return
            if not cheapest and (changes + edits[i], -value - ceiling[i], spent + floor[i]) > key[:3]:
                return
        if i == n:
            candidate = (spent,) if cheapest else (changes, -value, spent, tuple(o.pid for o in path))
            if key is None or candidate < key:
                best, key = tuple(path), candidate
            return
        for offer in ordered[i]:
            cost = spent + offer.price
            if not cheapest and cost + floor[i + 1] > plan.limit:
                continue
            if not plan.allows(products, offer.product):
                continue
            delta = int(bool(keep[i]) and offer.pid != keep[i])
            if not cheapest and key and changes + delta + edits[i + 1] > key[0]:
                continue
            score = offer.score
            if coordinated and not cheapest:
                score += sum(compatibility(p, offer.product, plan) for p in products)
            path.append(offer)
            products.append(offer.product)
            visit(i + 1, changes + delta, value + score, cost)
            products.pop()
            path.pop()

    visit(0, 0, 0, 0)
    return best
