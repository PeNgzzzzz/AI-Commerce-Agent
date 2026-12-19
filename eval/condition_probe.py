"""Factorial edits of one saved search, followed by two independent returns."""

from collections import Counter
from itertools import product

from backend.embeddings import load_catalog
from eval import chat_sessions as chat
from eval.dataset import load_queries
from eval.eval_agent import eligible
from eval.generalization import sha
from eval.generalization_report import fraction, table
from eval.retention_examples import COMMON

TASKS = chat.TASKS.with_name("conditions_source.jsonl")
VARIANTS = tuple(product(("saved", "active"), (True, False)))


def groups(rows):
    for i in range(0, len(rows), len(VARIANTS)):
        yield rows[i : i + len(VARIANTS)]


def validate(quad, products):
    """Change only the price clause and the stock clause on turn 3.

    All four possible filters must select different inventories in the catalog.
    The two later requests are identical in every branch, including punctuation.
    """
    if [(c["basis"], c["available"]) for c in quad] != list(VARIANTS):
        raise ValueError("Missing price or stock contrast")
    opening, other, _, back, final = quad[0]["turns"]
    saved, active = (t["filters"] for t in (opening, other))
    (target,) = saved["subcategories"]
    (second,) = active["subcategories"]
    amounts = {k: v["max_price"] for k, v in zip(("saved", "active"), (saved, active), strict=True)}
    if (
        target == second
        or target in COMMON
        or len(set(amounts.values())) != 2
        or any(
            t
            != {
                "subcategories": t["subcategories"],
                "in_stock": True,
                "max_price": t["max_price"],
                "max_inclusive": True,
            }
            for t in (saved, active)
        )
    ):
        raise ValueError("Use a new target and two different in-stock budgets")
    pools = set()
    words = {}
    prompts = []
    for c in quad:
        a, b, edit, reopen, restore = c["turns"]
        key, stocked = c["basis"], c["available"]
        limit = {"max_price": amounts[key], "max_inclusive": True}
        expected = {"subcategories": [target], **limit}
        if stocked:
            expected["in_stock"] = True
        price, availability = c["clauses"]
        if (
            not price.strip()
            or not availability.strip()
            or words.setdefault(key, price) != price
            or words.setdefault(stocked, availability) != availability
            or edit["say"] != price + availability
            or c["language"] != quad[0]["language"]
            or c["family"] != quad[0]["family"]
            or (a, b, reopen) != (opening, other, back)
            or back["filters"] != active
            or restore["say"] != final["say"]
            or any(
                t != {"say": t["say"], "tools": "search_products", "filters": expected, "protect": limit}
                for t in (edit, restore)
            )
            or any(t["tools"] != "search_products" for t in (opening, other, back))
        ):
            raise ValueError(f"Unmatched conditions in {c['id']}")
        chat.check_script({"setup": c["turns"][:-1], "probe": restore}, products)
        pools.add(frozenset(p["id"] for p in products if eligible(p, expected)))
        prompts.append(edit)
    if len(pools) != 4 or len({p["say"] for p in prompts}) != 4:
        raise ValueError(f"Need four different requests and inventories in {quad[0]['family']}")
    return target, [opening, other, *prompts, back, final]


def design(sources, prompts, *, tasks=TASKS):
    cases = load_queries(tasks)
    products = load_catalog()
    old = [case for path in sources for case in load_queries(path)]
    if (
        len(cases) != 48
        or len({c["id"] for c in cases} - {c["id"] for c in old}) != 48
        or Counter(c["language"] for c in cases) != {"zh": 24, "en": 24}
        or len({c["family"] for c in cases}) != 12
    ):
        raise ValueError("Expected 12 balanced groups of four new scripts")
    targets = set()
    unique = []
    for quad in groups(cases):
        target, turns = validate(quad, products)
        targets.add(target)
        unique.append({"turns": turns})
    if len(targets) != 12:
        raise ValueError("Require distinct target categories")
    past = chat.novelty(unique, products, extra={*prompts, *(t["say"] for c in old for t in c["turns"])})
    return {
        "task_sha256": sha(tasks),
        "turns": 5 * len(cases),
        "prior_messages": past,
        "families": len(targets),
    }


def measures(episodes):
    price = stock = both = target = edit = return_ok = prefix = 0
    complete = Counter()
    outside = calls = 0
    for episode in episodes:
        wanted = episode.case["turns"][2]["filters"]
        actual = episode.rows[2]["response"]["agent"]["filters"]
        same = actual.get("subcategories") == wanted["subcategories"]
        amount = same and all(
            actual.get(k) == wanted.get(k) for k in ("min_price", "max_price", "max_inclusive")
        )
        flag = same and bool(actual.get("in_stock")) == bool(wanted.get("in_stock"))
        target += same
        price += amount
        stock += flag
        both += amount and flag
        edit += episode.rows[2]["passed"]
        prefix += all(r["passed"] for r in episode.rows[:3])
        return_ok += all(r["passed"] for r in episode.rows[3:])
        complete[episode.case["basis"], episode.case["available"]] += episode.passed
        outside += sum(r["outside"] for r in episode.rows)
        calls += sum(len(r["calls"]) for r in episode.rows)
    robust = sum(all(e.passed for e in quad) for quad in groups(episodes))
    return (
        [target, price, stock, both, edit, prefix, return_ok, outside, calls],
        [*(complete[v] for v in VARIANTS), robust],
    )


def report(runs, *, tasks=TASKS):
    counts = {v: measures(e) for v, e in runs.items()}
    return "\n\n".join(
        (
            "## Changing price and availability independently",
            (
                f"The [12 groups](../../{tasks.name}) each have four branches. Start two in-stock searches at different prices. "
                "On turn 3 revisit the first category with either its own maximum or the current maximum. "
                "Separately require stock or drop the requirement. Each combination changes the eligible inventory. "
                "Then reopen the second and first categories in that order. Only the two clauses on turn 3 vary within a group. "
                "All 12 targets are outside the 18 categories sampled for condition training."
            ),
            table(
                [
                    "Service",
                    "Complete",
                    "Category",
                    "Price",
                    "Stock",
                    "Both",
                    "Turn 3",
                    "First 3",
                    "Last 2",
                    "Over budget",
                    "Qwen calls",
                ],
                [[name, fraction(episodes), *counts[name][0]] for name, episodes in runs.items()],
            ),
            (
                "Category, price and stock refer to the filters on turn 3. Price and stock each require the correct category. "
                "Turn 3 also requires the operation and products to pass. Last 2 counts both returns, regardless of earlier failures. "
                "Over budget counts replies over all 240 turns. The first four columns below count complete conversations out of 12. "
                "The last counts groups in which all four variants passed."
            ),
            table(
                ["Service", "Saved + stock", "Saved + any", "Current + stock", "Current + any", "All four"],
                [[name, *counts[name][1]] for name in runs],
            ),
        )
    )
