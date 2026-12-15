"""Recompute feasibility, objective gaps and collateral replacements from individual decisions."""

from __future__ import annotations

import math
from itertools import combinations
from statistics import mean

from backend.bundle import solve
from backend.constraints import _words

from .bundle_cases import LISTS, SLACK
from .bundle_methods import POLICIES, changed, enumerate_reference, utility
from .personalization_metrics import interval


def evaluate(case, row):
    plan, pools = case.plan, case.pools
    ref = enumerate_reference(plan, pools, case.keep)
    low = solve(plan, pools, cheapest=True)
    if (sum(o.price for o in low) if low else None) != ref.minimum:
        raise ValueError("Minimum cost disagrees with enumeration")
    if "milp" in row and row["milp"] != ref.best:
        raise ValueError("MILP disagrees with enumeration")
    for policy, selection in row["predictions"].items():
        us = row["us"][policy]
        if not math.isfinite(us) or us <= 0:
            raise ValueError("Invalid solver time")
        picked = tuple(next((o for o in pool if o.pid == pid), None) for pool, pid in zip(pools, selection))
        if selection and (
            len(selection) != len(pools) or None in picked or not plan.valid([o.product for o in picked])
        ):
            raise ValueError("Returned a partial or invalid bundle")
        if selection and ref.best is None:
            raise ValueError("Returned a bundle on an infeasible request")
        if policy in {"dp", "personal", "joint", "stable"} and bool(selection) != (ref.best is not None):
            raise ValueError("Exact method failed feasibility check")
        value = utility(picked, plan) if picked else 0
        edits = changed(picked, case.keep) if picked else None
        if policy == "joint" and selection and value != ref.best:
            raise ValueError("Wrong joint maximum")
        if policy == "stable" and selection and (edits, value) != (ref.edits, ref.stable_best):
            raise ValueError("Wrong minimum-change maximum")
        matches = []
        for o in picked:
            signals = case.saved[o.product["subcategory"]]
            matches.append(all(_words(o.product[k]) == v for k, v in signals.items()))
        # Descriptive alignment proxy only. Never read source fields in the coordination scorer.
        aligned = [
            a.product["source"]["usage"] == b.product["source"]["usage"] for a, b in combinations(picked, 2)
        ]
        yield {
            "policy": policy,
            "key": case.key,
            "cluster": case.template,
            "phase": case.phase,
            "kind": case.kind,
            "feasible": ref.best is not None,
            "success": bool(picked),
            "audited": "milp" in row,
            "exact": value == ref.best,
            "regret": (ref.best - value) if picked else None,
            "matched": mean(matches) if matches else None,
            "align": mean(aligned) if aligned else None,
            "excess": edits - ref.edits if picked else None,
            "avoidable": int(edits > ref.edits) if picked else None,
            "required": ref.edits,
            "us": us,
        }


def sweep(orders, catalog):
    prices = {a: [catalog[pid]["price"] for pid in ids] for a, ids in orders.items()}
    lines = []
    for cap in (120, 150, 180):
        counts = []
        for k in (1, 3, 5, None):
            counts.append(sum(min(a[:k]) + min(b[:k]) <= cap for a, b in combinations(prices.values(), 2)))
        lines.append(f"| ${cap} | " + " | ".join(f"{n:,}" for n in counts) + " |")
    return lines


def render(records, orders, catalog):
    initial = [r for r in records if r["phase"] == "initial"]
    edits = [r for r in records if r["phase"] == "edit"]
    base = [r for r in initial if r["policy"] == "joint"]
    second = [r for r in edits if r["policy"] == "joint"]
    audits = sum(r["audited"] for r in base)
    valid = sum(r["success"] for r in records)
    count = len(base) + len(second)
    lines = [
        "# Shopping bundles · constrained ranking and replanning",
        "",
        (
            f"{len(LISTS)} shopping lists × {len(SLACK)} conditions give {len(base)} initial requests. "
            f"Every feasible starting point supplies one edit ({len(second)} more requests). "
            f"Exhaustive enumeration checks all {count} tasks. {audits} initial cases also have an independent "
            "mixed integer solve. Prices, availability and shopper preferences are simulated."
        ),
        "",
        "![Budget feasibility and maximum model score by strategy](bundles.svg)",
        "",
        "## Can a shortlist support a shared budget?",
        "",
        (
            f"Guarded LambdaMART ranks all {sum(map(len, orders.values()))} in-stock products by type. "
            f"Across {math.comb(len(orders), 2):,} unordered pairs of distinct types, count those with at least "
            "one affordable combination after truncation. This sweep has no locks or shared color restrictions."
        ),
        "",
        "| Cap | Top 1 each | Top 3 | Top 5 | Full / top 3 plus cheapest |",
        "|---|---:|---:|---:|---:|",
        *sweep(orders, catalog),
        "",
        (
            "The cheapest option of each type suffices for this feasibility test. This guarantee breaks "
            "when colors must agree or brands must be different. The next experiment includes both conditions."
        ),
    ]
    for title, phase in (
        ("Initial recommendations", initial),
        ("Replanning from the same prior selection", edits),
    ):
        lines.extend(["", f"## {title}", ""])
        if phase is edits:
            lines.extend(
                [
                    (
                        "All policies start from F’s original display. Edits tighten the cap, replace one SKU, "
                        "lock another SKU before replacement, or change an item's color. G first minimizes changes "
                        "to untouched items. It maximizes F's score only among these minimum-change plans."
                    ),
                    "",
                ]
            )
        lines.extend(
            [
                "| Policy | Solved / feasible | Rejected / impossible | Max score / feasible | Preference match | Usage agreement | Mean gap | Excess changes | p95 ms |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for name, label in POLICIES.items():
            all_rows = [r for r in phase if r["policy"] == name]
            if not all_rows:
                continue
            feasible = [r for r in all_rows if r["feasible"]]
            done = [r for r in feasible if r["success"]]
            impossible = len(all_rows) - len(feasible)
            tail = sorted(r["us"] for r in all_rows)[math.ceil(0.95 * len(all_rows)) - 1] / 1000
            extra = f"{mean(r['excess'] for r in done):.3f}" if phase is edits else "—"
            optimal = sum(r["exact"] for r in done)
            lines.append(
                f"| {label} | {len(done)}/{len(feasible)} | {impossible}/{impossible} | "
                f"{optimal}/{len(feasible)} | "
                f"{mean(r['matched'] for r in done):.1%} | {mean(r['align'] for r in done):.1%} | "
                f"{mean(r['regret'] for r in done):.2f} | {extra} | {tail:.3f} |"
            )
    lines.extend(
        [
            "",
            "## Cost of retaining untouched items",
            "",
            "| Edit | Solved by F and G | Require another change | F makes excess changes | G makes excess changes | G mean score cost |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for kind in ("swap", "lock_swap", "color", "limit", "all"):
        selected = [r for r in edits if r["success"] and (kind == "all" or r["kind"] == kind)]
        f = [r for r in selected if r["policy"] == "joint"]
        g = [r for r in selected if r["policy"] == "stable"]
        lines.append(
            f"| {kind} | {len(f)} | {sum(r['required'] > 0 for r in f)} | "
            f"{sum(r['avoidable'] for r in f)} | {sum(r['avoidable'] for r in g)} | "
            f"{mean(r['regret'] for r in g):.2f} |"
        )
    lines.extend(
        [
            "",
            "### Paired differences",
            "",
            (
                "Differences and 95% intervals use the same feasible requests and 2,000 bootstrap draws over whole list templates. "
                "Templates can share products. These descriptive intervals condition on this catalog and task generator."
            ),
            "",
        ]
    )
    for rows, metric, a, b, desc in (
        (initial, "success", "dp", "reserve", "D − C · feasibility"),
        (initial, "success", "beam_floor", "beam", "Budget reserve − plain beam · feasibility"),
        (initial, "success", "joint", "beam_floor", "F − beam with budget reserve · feasibility"),
        (initial, "matched", "personal", "dp", "E − D · preference fraction"),
        (initial, "align", "joint", "personal", "F − E · usage agreement"),
        (initial, "matched", "joint", "personal", "F − E · preference fraction"),
        (edits, "avoidable", "stable", "joint", "G − F · fraction with excess changes"),
        (edits, "regret", "stable", "joint", "G − F · utility points lost"),
    ):
        left = {r["key"]: r for r in rows if r["feasible"] and r["policy"] == a}
        right = {r["key"]: r for r in rows if r["feasible"] and r["policy"] == b}
        if left.keys() != right.keys():
            raise ValueError("Unpaired comparisons")
        lines.append(
            f"- {desc} · "
            + interval(
                [left[k][metric] - right[k][metric] for k in left], [r["cluster"] for r in left.values()]
            )
        )
    lines.extend(
        [
            "",
            "## Reading the results",
            "",
            (
                f"- All {valid:,} returned sets pass the complete item, stock, budget, lock and relationship checks. "
                "Infeasible suggestions are withheld. A failed shortlist on a feasible case counts as a miss."
            ),
            (
                "- Max score counts how often a policy reaches F’s optimum among all feasible requests. "
                "Preference, usage, gap and excess changes average over returned sets only. "
                "Use D, E, F and G for comparisons with identical coverage. G is identical to F at the first turn."
            ),
            (
                "- Both beams rank by F’s score and retain up to eight prefixes. Budget reserve prunes a prefix if "
                "the remaining budget cannot buy even the cheapest product from each remaining type."
            ),
            (
                "- Gap is the point difference from the maximum coordinated score at the same budget. Excess changes "
                "subtract the fewest possible changes to untouched slots, including changes forced by the cap."
            ),
            (
                "- Preference match measures explicit simulated saved colors and brands. Usage agreement counts pairs "
                "that share the catalog source's usage label. Both overlap with ranking features or their proxies. "
                "Neither measures human taste. Exactness on an authored objective does not establish shopper satisfaction."
            ),
            (
                "- Timing is the 95th percentile over per-case medians of three interleaved solver calls, in milliseconds. "
                "Candidate retrieval, goal parsing, preference features, minimum-cost diagnosis, HTTP and UI time are excluded."
            ),
            "",
            "[Protocol and examples](../../docs/bundles.md) · [Orders, choices and timing observations](bundles.jsonl)",
            "",
        ]
    )
    return "\n".join(lines)
