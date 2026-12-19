"""New paired histories. The first differing decision must still matter after 58 other requests."""

from collections import Counter
from itertools import chain

from backend.embeddings import load_catalog
from eval import chat_sessions as chat
from eval import journeys
from eval.dataset import load_queries
from eval.depth_probe import ending
from eval.eval_agent import eligible
from eval.generalization import sha
from eval.generalization_report import fraction, table

TASKS = journeys.TASKS.with_name("pointer_pairs.jsonl")


def same_except_intervention(turns, field):
    """Remove the intervention and just the labels that depend on it."""
    result = []
    for i, turn in enumerate(turns):
        item = turn.copy()
        if i == (1 if field == "budget" else 2):
            del item["say"]
        if field == "budget" and i in (1, 2, 3, 61, 62, 63):
            for name in ("filters", "protect"):
                if name in item:
                    item[name] = dict(item[name], max_price=None)
        if field == "priority" and i in (2, 63):
            del item["priority"]
        result.append(item)
    return result


def intervention(one, two):
    field = one["field"]
    a, b = one["turns"], two["turns"]
    if (
        field not in {"budget", "priority"}
        or two["field"] != field
        or one["language"] != two["language"]
        or len(a) != 64
        or len(b) != 64
    ):
        raise ValueError("Mismatched histories")
    diff = [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x["say"] != y["say"]]
    if (
        diff != [1 if field == "budget" else 2]
        or same_except_intervention(a, field) != same_except_intervention(b, field)
        or (a[1]["filters"]["max_price"] != b[1]["filters"]["max_price"]) != (field == "budget")
        or (a[2]["priority"] != b[2]["priority"]) != (field == "priority")
    ):
        raise ValueError("Each pair may change only the early budget or the first priority")
    if field == "budget":
        # Both literal amounts are written as digits with no thousands separators.
        def neutral(t):
            n = str(t["filters"]["max_price"])
            if t["say"].count(n) != 1:
                raise ValueError("Missing explicit revised price")
            return t["say"].replace(n, "<amount>")

        if neutral(a[1]) != neutral(b[1]):
            raise ValueError("The revised amount is the only difference allowed")
    return diff[0]


def check_script(c, products):
    turns = c["turns"]
    donor = turns[0]["filters"]
    (owner,) = donor["subcategories"]
    revised = turns[1]["filters"]
    others = {t["filters"]["subcategories"][0] for t in turns[4:61] if "filters" in t}
    if (
        len(others) != 4
        or owner in others
        or revised["subcategories"] != [owner]
        or not revised.get("in_stock")
        or revised["max_price"] >= donor["max_price"]
        or turns[0]["tools"] != "search_products"
        or turns[1]["tools"] != "refine_search"
        or turns[62]["tools"] != "search_products"
        or any("filters" in turns[i] for i in (2, 3, 63))
        or any(t["tools"] != "choose_product" for t in (turns[2], turns[3], turns[-1]))
        or "filters" not in turns[4]
        or [i for i, _ in journeys.named_transfers(turns)] != [61]
        or turns[61]["filters"]["subcategories"][0] not in others
        or turns[61]["budget_from"] != owner
        or turns[62]["filters"] != revised
        or list(journeys.time_away(turns))[-1] != (62, 58)
        or turns[-1]["priority"] != turns[2]["priority"]
    ):
        raise ValueError(f"Incorrect price, history or criterion in {c['id']}")
    steps = [chat.inventory_step(t) for t in turns]
    chat.check_script({"setup": steps[:-1], "probe": steps[-1]}, products)
    for t in turns:
        if "filters" in t:
            active = t["filters"]
            needed = 3
        if t["tools"].split()[0] == "show_more":
            needed += 3
            if sum(eligible(p, active) for p in products) < needed:
                raise ValueError("Insufficient stock for a page")


def design(main, earlier, prompts, *, tasks=TASKS):
    cases = load_queries(tasks)
    products = load_catalog()
    if Counter((c["field"], c["language"]) for c in cases) != {
        (field, lang): 2 for field in ("budget", "priority") for lang in chat.LANGUAGES
    }:
        raise ValueError("Expected a price pair and a priority pair per language")
    ordinary = load_queries(main)
    old = [c for path in earlier for c in load_queries(path)]
    all_cases = old + ordinary + cases
    if len({c["id"] for c in all_cases}) != len({c["id"] for c in old + ordinary}) + len(cases):
        raise ValueError("Repeated session ID")
    base = cases[::2]
    journeys.check_paths(base, old + ordinary)
    counts = journeys.check_pairs(base, old + ordinary, products)
    extra = []
    for a, b in zip(base, cases[1::2], strict=True):
        i = intervention(a, b)
        for case in (a, b):
            check_script(case, products)
        # Price variants use identical language after masking amounts.
        if a["field"] == "priority":
            extra.append({"turns": [b["turns"][i]]})
    prior = chat.novelty(
        base + extra, products, extra=chain(prompts, (t["say"] for c in ordinary for t in c["turns"]))
    )
    return {
        "task_sha256": sha(tasks),
        "prior_messages": prior,
        "pairs": len(base),
        "transfer_pairs": counts,
        "turns": sum(len(c["turns"]) for c in cases),
    }


def report(runs, *, tasks=TASKS):
    scores = []
    pairs = []
    for name, episodes in runs.items():
        rows = [row for e in episodes for row in e.rows]
        scores.append(
            [
                name,
                fraction(episodes),
                f"{sum(r['passed'] for r in rows)}/{len(rows)}",
                *(sum(e.rows[i]["passed"] for e in episodes) for i in (-3, -2, -1)),
                sum(map(ending, episodes)),
                f"{sum(ending(a) and ending(b) for a, b in zip(episodes[::2], episodes[1::2], strict=True))}/{len(episodes) // 2}",
                sum(len(r["calls"]) for r in rows),
                sum(r["response"]["agent"]["fallback"] in ("policy", "planner") for r in rows),
                sum(r["outside"] for r in rows),
            ]
        )
        for a, b in zip(episodes[::2], episodes[1::2], strict=True):
            passed = ("neither", "first", "second", "both")[int(ending(a)) + 2 * int(ending(b))]
            pairs.append([name, a.case["field"], a.case["language"], a.case["id"], b.case["id"], passed])
    return "\n\n".join(
        (
            "## New 64-turn histories",
            f"Each of [six pairs](../../{tasks.name}) changes only the revised budget on turn 2 or the choice criterion on turn 3. The requests from turn 4 on are identical within a pair. Turn 4 makes a second choice. The shopper then visits four other categories. Turn 62 borrows the revised budget, turn 63 restores the original category after 58 intervening requests, and turn 64 chooses using the first criterion. Both histories must pass all three final requests for a pair to pass.",
            (
                "The pairs were sealed with the 48 main scripts. We checked paths, named transfers and wording against those scripts and earlier samples. Within each pair, most requests repeat. These 12 histories are scored separately. "
                "The [choice check](../../context_policy_report.py) requires the right criterion even if the cheapest and highest-rated product coincide."
            ),
            table(
                [
                    "Service",
                    "Complete",
                    "Correct turns",
                    "Borrow",
                    "Restore",
                    "Choose",
                    "All three",
                    "Pairs",
                    "Qwen calls",
                    "Fallbacks",
                    "Over budget",
                ],
                scores,
            ),
            table(
                [
                    "Service",
                    "Changed field",
                    "Language",
                    "First history",
                    "Second history",
                    "Passed all three",
                ],
                pairs,
            ),
        )
    )
