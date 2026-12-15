"""Fixed shopping lists and common edit snapshots for paired evaluations."""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, replace

from backend.bundle import Plan, Slot
from backend.bundle_agent import offers
from backend.constraints import _words

from .bundle_methods import ids, run
from .personalization_metrics import SEED

# Equal numbers of two-, three- and four-item templates, with no sampled duplicates.
LISTS = (
    "backpacks wallets",
    "sports_shoes caps",
    "watches sunglasses",
    "jeans shirts",
    "jackets scarves",
    "dresses heels",
    "wallets belts",
    "tshirts shorts",
    "backpacks sports_shoes caps",
    "jeans tshirts casual_shoes",
    "trousers belts shirts",
    "jackets gloves scarves",
    "handbags wallets sunglasses",
    "dresses flats earrings",
    "track_pants sweatshirts socks",
    "watches ties cufflinks",
    "sports_shoes track_pants tshirts caps",
    "backpacks jackets jeans casual_shoes",
    "shirts trousers ties formal_shoes",
    "sweaters scarves gloves caps",
    "handbags dresses heels earrings",
    "watches belts wallets sunglasses",
    "duffel_bag sports_shoes shorts socks",
    "messenger_bag shirts jeans watches",
)
# In cents relative to the sum of cheapest in-stock items before cross-item conditions.
SLACK = (-1, 0, 300, 900, 1800, 3000, 5000, 9000, 0, 1500, 4000, 8000, 1000, 3500, 5000, 9000)


@dataclass(frozen=True)
class Case:
    key: str
    template: int
    kind: str
    plan: Plan
    pools: list
    keep: tuple
    saved: dict

    @property
    def phase(self):
        return "initial" if self.kind == "initial" else "edit"


def check_orders(orders, catalog):
    expected = {}
    for pid, p in catalog.items():
        if p["inventory_status"] == "in_stock":
            expected.setdefault(p["subcategory"], set()).add(pid)
    if set(expected) != set(orders):
        raise ValueError("Missing article types")
    for a, products in expected.items():
        if len(orders[a]) != len(products) or set(orders[a]) != products:
            raise ValueError("In-stock permutations must be complete and unique")


def cases(orders, catalog):
    check_orders(orders, catalog)
    for index, template in enumerate(LISTS):
        slots = tuple(Slot(a, order=tuple(orders[a])) for a in template.split())
        for k, slack in enumerate(SLACK):
            key = f"{index:02}.{k:02}"
            # Select a value uniformly from distinct available choices, independent of retrieval order.
            rng = random.Random(f"{SEED}/{key}")
            saved = {}
            for i, s in enumerate(slots):
                attr = "color" if (k + i) % 2 else "brand"
                vals = sorted({_words(catalog[pid][attr]) for pid in s.order})
                saved[s.article] = {attr: rng.choice(vals)}
            profile = {"saved": saved}
            minimum = sum(min(round(catalog[pid]["price"] * 100) for pid in s.order) for s in slots)
            plan = Plan(
                slots, minimum + slack, strict=k == 2, different_brands=8 <= k <= 12, same_color=k >= 14
            )
            pools = offers(plan, catalog, profile)
            yield Case(key, index, "initial", plan, pools, (), saved)
            # All methods see exactly the same prior display. Build the next request
            # from that display, never from a competing policy's result or an oracle.
            previous = run("joint", plan, pools)
            if not previous:
                continue
            selected = ids(previous)
            keep = list(selected)
            kind = ("swap", "limit", "lock_swap", "color")[(index + k) % 4]
            target = (index + k // 2) % len(slots)
            if kind == "limit":
                plan = replace(plan, budget=sum(o.price for o in previous) - 500, strict=False)
            else:
                updated = list(slots)
                item = slots[target]
                keep[target] = None
                if kind == "color":
                    colors = sorted(
                        {_words(catalog[pid]["color"]) for pid in item.order}
                        - {_words(previous[target].product["color"])}
                    )
                    if colors:
                        item = replace(
                            item, filters=replace(item.filters, colors=frozenset({rng.choice(colors)}))
                        )
                    else:
                        kind = "swap"
                if kind in {"swap", "lock_swap"}:
                    item = replace(item, omitted=frozenset({selected[target]}))
                if kind == "lock_swap":
                    lock = (target + 1) % len(slots)
                    updated[lock] = replace(slots[lock], locked=selected[lock])
                updated[target] = item
                plan = replace(plan, slots=tuple(updated))
            yield Case(
                key + "." + kind, index, kind, plan, offers(plan, catalog, profile), tuple(keep), saved
            )


def digest():
    import json

    return hashlib.sha256(json.dumps([SEED, LISTS, SLACK]).encode()).hexdigest()
