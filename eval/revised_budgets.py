"""Hold the words fixed and swap two prices after the shopper revises a search."""

import hashlib
from itertools import permutations

from backend.embeddings import load_catalog

from .dataset import load_queries
from .filter_study import TASKS as FILTER_TASKS
from .generalization import expand, sha
from .generalization_report import fraction, table
from .policy_examples import catalog
from .retention_examples import COMMON
from .role_study import SOURCES

TASKS = FILTER_TASKS.with_name("shifted_budgets.jsonl")
ARMS = ("tenth-context", "eleventh-context", "eleventh-heads", "context", "recent-only")
COUNT = 12
LENGTH = 16


def reserve():
    """Choose disjoint pairs where using the other cap changes the eligible products."""
    old = set()
    for path in (
        FILTER_TASKS,
        SOURCES,
        TASKS.with_name("revised_budgets.jsonl"),
        TASKS.with_name("interruptions.jsonl"),
    ):
        for row in load_queries(path):
            names = [t["filters"]["subcategories"][0] for t in row["setup"] if "filters" in t]
            old.add(frozenset((names[0], names[-1])))
    products = load_catalog()
    stock = {
        key: sorted(
            p["price"] for p in products if p["subcategory"] == key and p["inventory_status"] == "in_stock"
        )
        for key, *_ in catalog()
        if key not in COMMON
    }
    candidates = []
    for a, b in permutations(sorted(stock), 2):
        if min(len(stock[a]), len(stock[b])) < 3 or frozenset((a, b)) in old:
            continue
        lower = max(stock[a][2], stock[b][2]) + 2
        upper = lower + 14
        if not any(p["subcategory"] == a and lower < p["price"] <= upper for p in products):
            continue
        candidates.append((a, b, lower, upper))
    used, pairs = set(), []
    for a, b, lo, hi in sorted(candidates, key=lambda p: hashlib.sha256("/".join(p[:2]).encode()).digest()):
        if used.isdisjoint((a, b)):
            pairs.append([a, b, lo, hi])
            used.update((a, b))
        if len(pairs) == COUNT:
            return pairs
    raise ValueError("Not enough price contrasts")


def filters(name, cap, stock=True):
    values = {"subcategories": [name], "max_price": cap, "max_inclusive": True}
    if stock:
        values["in_stock"] = True
    return values


def check_group(rows, pair):
    a, b, low, high = pair
    if [r["family"] for r in rows] != ["current", "saved"] * 2 or len({r["contrast"] for r in rows}) != 1:
        raise ValueError("Each pair needs both sources at both prices")
    for index, (x, y) in enumerate(((low, high), (high, low))):
        current, saved = rows[2 * index : 2 * index + 2]
        history = current["setup"]
        if (
            len(history) != LENGTH - 1
            or history != saved["setup"]
            or history[0]["filters"] not in (filters(a, high + 15), filters(a, low - 2))
            or history[1]["tools"] != "refine_search"
            or history[1]["filters"] != filters(a, x)
            or history[-1]["filters"] != filters(b, y)
            or history[0] != rows[0]["setup"][0]
            or history[2:-1] != rows[0]["setup"][2:-1]
        ):
            raise ValueError("Only the revised and active budgets may vary across histories")
        extra = [t["filters"]["subcategories"][0] for t in history[2:-1] if "filters" in t]
        if len(extra) != 3 or len({a, b, *extra}) != 5:
            raise ValueError("Budget test needs four different saved topics")
        for pos, (task, cap) in enumerate(((current, y), (saved, x))):
            final = task["probe"]
            if final["filters"] != filters(a, cap, stock=False) or final["tools"] != "search_products":
                raise ValueError("Only the selected price may transfer")
            for lang in ("en", "zh"):
                if len(set(final[lang])) != 2 or final[lang] != rows[pos]["probe"][lang]:
                    raise ValueError("The same request must be tested at both prices")


def validate(protocol, check_script, products):
    rows = load_queries(TASKS)
    if len(rows) != 4 * COUNT or len({r["contrast"] for r in rows}) != COUNT:
        raise ValueError("Unexpected number of price scripts")
    for i, pair in enumerate(protocol["price_pairs"]):
        check_group(rows[i * 4 : i * 4 + 4], pair)
        expected = pair[2] - 2 if i % 2 else pair[3] + 15
        if rows[i * 4]["setup"][0]["filters"]["max_price"] != expected:
            raise ValueError("Raise half the initial limits and lower the other half")
    for row in rows:
        check_script(row, products)
    return {
        "price_sha256": sha(TASKS),
        "price_episodes": len(expand(rows)),
        "price_turns": sum(len(e["turns"]) for e in expand(rows)),
    }


def results(folder, protocol):
    from .context_policy_report import ProgramExpected, check_intervention
    from .context_protocol import FILTERS, INTERRUPTIONS
    from .role_study import grade

    scores, common = {}, {}
    for arm in ARMS:
        scores[arm] = grade(
            folder,
            arm,
            TASKS,
            ProgramExpected,
            protocol,
            protocol["sealed"],
            common,
            previous=INTERRUPTIONS if arm in {"eleventh-context", "eleventh-heads"} else FILTERS,
        )
    check_intervention(scores["context"], scores["recent-only"], "recent-only")
    return scores


def report(scores, protocol):
    from .context_policy_report import grouped_delta
    from .transfer_report import totals

    complete, attribution, changes = [], [], []
    for arm, rows in scores.items():
        live, saved = ([e for e in rows if e.case["family"] == family] for family in ("current", "saved"))
        for a, b in zip(live, saved, strict=True):
            if [r["response"] for r in a.rows[:-1]] != [r["response"] for r in b.rows[:-1]]:
                raise ValueError("Different histories before the source request")
        groups = [rows[i : i + 16] for i in range(0, len(rows), 16)]
        quartets = [group[i::4] for group in groups for i in range(4)]
        t = totals(rows)
        complete.append(
            [
                arm,
                fraction(rows),
                fraction(live),
                fraction(saved),
                f"{sum(all(e.passed for e in four) for four in quartets)}/{len(quartets)}",
                f"{t['outside']}/{t['protected']}",
            ]
        )
        ready = [e for e in rows if e.setup_ok]
        exact = sum(
            e.rows[-1]["response"]["agent"]["filters"] == e.case["turns"][-1]["filters"] for e in ready
        )
        attribution.append(
            [
                arm,
                len(rows) - len(ready),
                f"{exact}/{len(ready)}",
                f"{t['with_call']}/{t['text']}",
                t["calls"],
                t["fallback"],
            ]
        )
        if arm != "context":
            d = grouped_delta(rows, scores["context"], TASKS)
            changes.append([arm, d[1], d[2], d[-2], d[-1]])
    return (
        "\n\n".join(
            [
                "# Which price should apply after a revision?",
                (
                    "This separate stress test uses 12 category pairs and 16 turns. The shopper raises or lowers the limit for A, "
                    "browses three other categories and gives B a different ceiling. A is now the oldest saved search. "
                    "The last request asks for A with only the current ceiling or only its own revised ceiling. Neither request keeps the stock filter."
                ),
                (
                    "We swap the two ceilings between histories and keep the final request unchanged. The smaller limit excludes at least "
                    "one product that the larger limit admits. All four requires both sources at both price assignments, with every earlier "
                    "step correct, in one language and style. Outside counts protected turns that returned an item above the requested limit."
                ),
                table(["Policy", "All", "Current", "Revised", "All four", "Outside"], complete),
                (
                    "Earlier failures count sessions that failed before the source request. Final filters are scored only after a completely "
                    "correct setup. Every other completion metric includes earlier failures. Eleventh-heads runs the previous decision layers "
                    "on the updated parser, state handling and retrieval. The other numbered rows run the complete earlier services."
                ),
                table(
                    ["Policy", "Earlier failures", "Final filters", "Qwen turns", "Calls", "Fallback"],
                    attribution,
                ),
                table(["Compared with", "Gained", "Lost", "Change (pp)", "95% interval (pp)"], changes),
                (
                    f"We reserved the pairs and froze scoring before writing the [scripts](../../../shifted_budgets.jsonl). "
                    f"The pairs share no categories with one another. The pairings differ from the earlier filter-source tests. Six pairs start below both final limits and six start above both. "
                    f"The catalog is familiar and other training examples can contain the same products. "
                    f"All {protocol['price_episodes']} sessions use fresh wording and all final requests passed entity masking. "
                    "The intervals resample the 12 pairs, so they can be wide. Results are separate from the [three-category test](../README.md)."
                ),
                "[First error in each incomplete session](misses.md)",
            ]
        )
        + "\n"
    )
