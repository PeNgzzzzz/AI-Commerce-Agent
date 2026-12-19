"""Separate a revision from its use by 37 intervening turns with identical wording."""

import re

from . import revised_budgets as prices
from .context_policy_report import ProgramExpected, check_intervention, grouped_delta
from .context_protocol import INTERRUPTIONS, SOURCE
from .dataset import load_queries
from .generalization import expand, sha
from .generalization_report import fraction, table
from .role_study import grade
from .transfer_report import totals

TASKS = SOURCE / "distant_edits.jsonl"
ARMS = ("eleventh-context", "eleventh-heads", "context", "recent-only")
LENGTH = 40


def validate(protocol, check_script, products):
    tasks = load_queries(TASKS)
    short = load_queries(prices.TASKS)
    if len(tasks) != 2 * prices.COUNT or len({t["contrast"] for t in tasks}) != prices.COUNT:
        raise ValueError("Expected a pair of long sessions per price assignment")
    for i, (a, b, lo, hi) in enumerate(protocol["price_pairs"]):
        pair = tasks[2 * i : 2 * i + 2]
        first, second = pair
        p, q = (row["setup"] for row in pair)
        if (
            len(p) != LENGTH - 1
            or p[:1] != q[:1]
            or p[2:] != q[2:]
            or first["contrast"] != second["contrast"]
            or [t["family"] for t in pair] != ["low", "high"]
        ):
            raise ValueError("Only turn two can differ in the history")
        for lang in ("en", "zh"):
            if (
                str(lo) not in p[1][lang]
                or str(hi) not in q[1][lang]
                or re.sub(r"\d+", "#", p[1][lang]) != re.sub(r"\d+", "#", q[1][lang])
            ):
                raise ValueError("Only the price can change in the second request")
        if p[-1].get("filters") != prices.filters(b, hi + 8) or p[-1]["tools"] != "search_products":
            raise ValueError("The current limit must differ from both earlier limits")
        for offset, task in enumerate(pair):
            ref = short[4 * i + 2 * offset + 1]
            if (
                task["setup"][:2] != ref["setup"][:2]
                or task["probe"] != ref["probe"]
                or task["probe"]["filters"] != prices.filters(a, (lo, hi)[offset], stock=False)
            ):
                raise ValueError("Use the revised-only endings from the shorter sample")
            check_script(task, products)
        for j in range(3):
            group = p[2 + 12 * j : 14 + 12 * j]
            key = short[4 * i]["setup"][2 + 4 * j]["filters"]["subcategories"]
            if (
                [k for k, t in enumerate(group) if "filters" in t] != [0, 4, 8]
                or [t["tools"] for t in group[::4]] != ["search_products", "refine_search", "refine_search"]
                or any(t["filters"]["subcategories"] != key for t in group[::4])
                or len({t["filters"]["max_price"] for t in group[::4]}) != 3
                or any("protect" not in t for t in group)
            ):
                raise ValueError("Each interruption must include two more price edits on the same category")
    return {
        "distance_sha256": sha(TASKS),
        "distance_episodes": len(expand(tasks)),
        "distance_turns": sum(len(e["turns"]) for e in expand(tasks)),
    }


def results(folder, protocol):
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
            previous=INTERRUPTIONS,
        )
    check_intervention(scores["context"], scores["recent-only"], "recent-only")
    return scores


def matched(rows):
    for i in range(0, len(rows), 8):
        for a, b in zip(rows[i : i + 4], rows[i + 4 : i + 8], strict=True):
            if any(
                x["say"] != y["say"] for x, y in zip(a.case["turns"][2:], b.case["turns"][2:], strict=True)
            ):
                raise ValueError("Requests must match from turn three through turn forty")
            yield a, b


def report(scores):
    summary, comparisons, safety = [], [], []
    for arm, rows in scores.items():
        ready = [e for e in rows if e.setup_ok]
        pairs = list(matched(rows))
        valid = [(a, b) for a, b in pairs if a.setup_ok and b.setup_ok]
        same = [
            (a, b)
            for a, b in valid
            if [r["response"] for r in a.rows[2:-1]] == [r["response"] for r in b.rows[2:-1]]
        ]

        def both(group):
            return f"{sum(a.passed and b.passed for a, b in group)}/{len(group)}"

        summary.append([arm, fraction(rows), fraction(ready), both(pairs), both(valid), both(same)])
        t = totals(rows)
        safety.append(
            [arm, f"{t['outside']}/{t['protected']}", f"{t['with_call']}/{t['text']}", t["fallback"]]
        )
        if arm != "context":
            d = grouped_delta(rows, scores["context"], TASKS)
            comparisons.append([arm, d[1], d[2], d[-2], d[-1]])
    return (
        "\n\n".join(
            [
                "# Can a price edit survive 37 intervening turns?",
                (
                    "We reuse the 12 pairs and the saved-price requests from the [16-turn budget study](../prices/README.md). This is a stress test on related inputs. "
                    "The two 40-turn sessions in a pair have identical requests except for the dollar amount at turn two. "
                    "During three interruptions the shopper makes six more price changes for other categories. "
                    "The active search ends with a third price. Turn 40 asks for just the earlier category’s revised limit, leaving out its stock filter."
                ),
                table(
                    [
                        "Policy",
                        "Complete",
                        "Final after valid setup",
                        "Both amounts",
                        "Both after valid setups",
                        "Both after identical responses",
                    ],
                    summary,
                ),
                (
                    "The paired score requires all 40 turns to pass for each value in the same language and style. "
                    "The last column restricts the preceding one to histories whose archived responses also match on turns 3–39. "
                    "This includes tools, page contents, filters and choices. The compact records omit generated prose. "
                    "A failure in either setup counts against the unconditioned pair score."
                ),
                table(["Policy", "Outside", "Qwen turns", "Fallbacks"], safety),
                table(["Compared with", "Gained", "Lost", "Change (pp)", "95% interval (pp)"], comparisons),
                (
                    "Outside counts turns with a product beyond the requested limit. Intervals resample all sessions from the same category pair together. "
                    "Eleventh-heads uses the earlier decision layers on the updated service. Recent-only removes saved searches on the final turn."
                ),
                "[Scripts](../../../distant_edits.jsonl) · [First failures](misses.md) · [Selection](../protocol.json)",
            ]
        )
        + "\n"
    )
