"""Alternatives for the same in-stock pools, with independent enumeration as a reference."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product

from backend.bundle import compatibility, solve

POLICIES = {
    "top1": "A · Independent top 1",
    "greedy": "B · Greedy remaining budget",
    "reserve": "C · Top 3 plus cheapest",
    "dp": "D · Full additive DP",
    "personal": "E · DP with preferences",
    "joint": "F · Pairwise exact search",
    "stable": "G · Preserve untouched items",
    "beam": "Beam · width 8",
    "beam_floor": "Beam · width 8 + budget reserve",
}


def ids(row):
    return tuple(o.pid for o in row)


def changed(row, keep):
    return sum(bool(k) and k != o.pid for o, k in zip(row, keep, strict=True)) if keep else 0


def utility(row, plan):
    return sum(o.score for o in row) + sum(
        compatibility(a.product, b.product, plan) for a, b in combinations(row, 2)
    )


def greedy(plan, pools):
    chosen = []
    left = plan.limit
    for pool in pools:
        item = next(
            (o for o in pool if o.price <= left and plan.allows([p.product for p in chosen], o.product)),
            None,
        )
        if not item:
            return ()
        left -= item.price
        chosen.append(item)
    return tuple(chosen)


def additive(plan, pools, personal=False):
    """Multiple-choice knapsack. Merge partial lists only at equal cost and future constraints."""
    states = {(0, frozenset(), frozenset()): (0, (), ())}
    for pool in pools:
        next_states = {}
        for (cost, colors, brands), (loss, path, row) in states.items():
            for o in pool:
                c, b = o.product["color"], o.product["brand"]
                if cost + o.price > plan.limit or (
                    (plan.same_color and colors and c not in colors)
                    or (plan.same_brand and brands and b not in brands)
                    or (plan.different_colors and c in colors)
                    or (plan.different_brands and b in brands)
                ):
                    continue
                key = (
                    cost + o.price,
                    colors | {c} if plan.same_color or plan.different_colors else colors,
                    brands | {b} if plan.different_brands or plan.same_brand else brands,
                )
                candidate = (loss - (o.score if personal else o.relevance), (*path, o.pid), (*row, o))
                if key not in next_states or candidate[:2] < next_states[key][:2]:
                    next_states[key] = candidate
        states = next_states
    if not states:
        return ()
    return min((loss, key[0], path, row) for key, (loss, path, row) in states.items())[-1]


def beam(plan, pools, width=8, *, reserve=False):
    if any(not pool for pool in pools):
        return ()
    remaining = [0] * (len(pools) + 1)
    if reserve:
        for i in reversed(range(len(pools))):
            remaining[i] = remaining[i + 1] + min(o.price for o in pools[i])
    paths = [((), 0, 0)]
    for i, pool in enumerate(pools):
        expanded = []
        for path, cost, score in paths:
            items = [p.product for p in path]
            for o in pool:
                if cost + o.price + remaining[i + 1] > plan.limit or not plan.allows(items, o.product):
                    continue
                extra = o.score + sum(compatibility(o.product, p, plan) for p in items)
                expanded.append(((*path, o), cost + o.price, score + extra))
        paths = sorted(expanded, key=lambda x: (-x[2], x[1], ids(x[0])))[:width]
    return paths[0][0] if paths else ()


def run(policy, plan, pools, keep=()):
    # Rank order is the same for A–D even when profile signals are nonzero.
    if policy == "top1":
        row = tuple(pool[0] for pool in pools if pool)
        return row if plan.valid([o.product for o in row]) else ()
    if policy == "greedy":
        return greedy(plan, pools)
    if policy == "reserve":
        limited = []
        for pool in pools:
            if not pool:
                return ()
            lowest = min(pool, key=lambda o: (o.price, o.pid))
            limited.append(pool[:3] + ([lowest] if lowest not in pool[:3] else []))
        return additive(plan, limited)
    if policy in {"dp", "personal"}:
        return additive(plan, pools, personal=policy == "personal")
    if policy in {"beam", "beam_floor"}:
        return beam(plan, pools, reserve=policy == "beam_floor")
    if policy in {"joint", "stable"}:
        return solve(plan, pools, keep=keep if policy == "stable" else ())
    raise ValueError("Unknown bundle policy")


@dataclass(frozen=True)
class Oracle:
    minimum: int | None
    best: int | None
    edits: int | None
    stable_best: int | None
    pairs: int


def enumerate_reference(plan, pools, keep):
    """Independent Cartesian search. It never calls solve, beam, DP or the serving validity test."""
    if any(not pool for pool in pools):
        return Oracle(None, None, None, None, 0)
    edges = {
        (a.pid, b.pid): compatibility(a.product, b.product, plan)
        for left, right in combinations(pools, 2)
        for a in left
        for b in right
    }
    minimum = best = edits = stable_best = None
    count = 0
    for row in product(*pools):
        if plan.same_color and len({o.product["color"] for o in row}) > 1:
            continue
        if plan.different_colors and len({o.product["color"] for o in row}) != len(row):
            continue
        if plan.same_brand and len({o.product["brand"] for o in row}) > 1:
            continue
        if plan.different_brands and len({o.product["brand"] for o in row}) != len(row):
            continue
        cost = sum(o.price for o in row)
        if minimum is None or cost < minimum:
            minimum = cost
        if cost > plan.budget or (cost == plan.budget and plan.strict):
            continue
        count += 1
        value = sum(o.score for o in row) + sum(edges[a.pid, b.pid] for a, b in combinations(row, 2))
        delta = changed(row, keep)
        if best is None or value > best:
            best = value
        if edits is None or delta < edits:
            edits, stable_best = delta, value
        elif delta == edits:
            stable_best = max(stable_best, value)
    return Oracle(minimum, best, edits, stable_best, count)
