"""Recheck compound comparisons in the two independent session archives."""

import argparse
import json

from backend.embeddings import load_catalog
from eval.chat_sessions import ARCHIVE, DETOURS, LENGTHS, TASKS, grade, protocol
from eval.context_policy_report import ProgramExpected
from eval.generalization import sha
from eval.generalization_report import fraction, table
from eval.transfer_report import replay


def canonical_turn(turn):
    """An ordered comparison has two candidates. The subsequent choice has one winner."""
    if turn["tools"] != "compare_products choose_product" or "select" not in turn:
        return turn
    if (
        turn.get("priority") not in ("price", "rating")
        or turn.get("among") != turn["select"]
        or len(set(turn["select"])) != 2
        or len(turn["select"]) != 2
    ):
        raise ValueError("Conflicting comparison and choice candidates")
    # ProgramExpected uses 'among' for the intermediate tool and card order,
    # computes the winner from the catalog, and checks the final selected ID.
    return {k: v for k, v in turn.items() if k != "select"}


def rescore(episodes, catalog):
    cases = [{**e.case, "turns": [canonical_turn(t) for t in e.case["turns"]]} for e in episodes]
    raw = [r for e in episodes for r in e.rows]
    corrected = replay("qwen", cases, raw, catalog, expectation=ProgramExpected)
    for original, updated in zip(episodes, corrected, strict=True):
        for t, before, after in zip(original.case["turns"], original.rows, updated.rows, strict=True):
            checks = before["checks"].copy()
            if canonical_turn(t) != t:
                checks.pop("reference")
            if checks != after["checks"] or before["outside"] != after["outside"]:
                raise ValueError("Another check changed")
    return corrected


def originals(study):
    info = protocol(study)
    if study == "detours":
        return grade(ARCHIVE.parent / study, info, versions=("boundaries", "switches"), tasks=DETOURS)
    if study != "navigation":
        raise ValueError(study)
    folder = ARCHIVE / "earlier"
    extra = json.loads((folder / "comparison.json").read_bytes())
    if not (
        info["frozen"] == extra["frozen"] < extra["supplement"] < info["sealed"]
        and extra["protocol_sha256"] == sha(ARCHIVE.parent / "continuity/protocol.json")
        and extra["planner_sha256"] == protocol("continuity")["planner_sha256"]
        and extra["inspection_sha256"] == sha(TASKS.parents[1] / "scripts/inspect_navigation.py")
    ):
        raise ValueError("Changed supplementary comparison")
    earlier = grade(folder, {k: info[k] for k in ("task_sha256", "sealed")}, versions=("continuity",))
    return {**earlier, **grade(ARCHIVE, info)}


def report(study):
    runs = originals(study)
    catalog = {str(p["id"]): p for p in load_catalog()}
    groups = LENGTHS if study == "navigation" else ((3, 5), (7, 8), (13, 16))
    affected = [
        f"`{e.case['id']}` turn {i}"
        for e in next(iter(runs.values()))
        for i, t in enumerate(e.case["turns"], 1)
        if t != canonical_turn(t)
    ]
    rows = []
    changes = []
    for name, run in runs.items():
        fixed = rescore(run, catalog)
        turns = [r for e in fixed for r in e.rows]
        rows.append(
            [
                name,
                fraction(run),
                fraction(fixed),
                *(fraction([e for e in fixed if lo <= len(e.rows) <= hi]) for lo, hi in groups),
                f"{sum(r['passed'] for r in turns)}/{len(turns)}",
                sum(len(r["calls"]) for r in turns),
                sum(r["outside"] for r in turns),
            ]
        )
        changes.append(
            [
                name,
                ", ".join(e.case["id"] for e, f in zip(run, fixed, strict=True) if e.passed != f.passed)
                or "—",
            ]
        )
    lines = [
        "# Comparing two products and selecting one",
        (
            "This is a post-run review of the [original scores](README.md). All services received the same "
            "requests as before. We regraded the saved responses without running any model again."
        ),
        (
            "The label `select` required both products to remain selected after `choose_product`. The "
            "decision check required exactly one winner. The two requirements contradicted each other. "
            "The [audit](../../comparison_audit.py) removes that duplicate label only where it names the "
            "same ordered pair as `among`. The original [scorer](../../context_policy_report.py) still checks "
            "the order of both tools, the two displayed products and comparison positions, and the winner "
            "calculated from price or rating. Every other check must match the original grade."
        ),
        "The affected requests were " + ", ".join(affected) + ".",
        table(
            [
                "Service",
                "Original",
                "Regraded",
                *(f"{lo}–{hi} turns" for lo, hi in groups),
                "Correct turns",
                "Qwen calls",
                "Over budget",
            ],
            rows,
        ),
        "The length and turn columns use the corrected labels. The following conversations changed from failing to passing.",
        table(["Service", "Changed conversations"], changes),
    ]
    if study == "navigation":
        lines.extend(
            [
                (
                    "The [supplementary comparison](earlier/comparison.json) uses the earlier "
                    "[service](../continuity/README.md) that preceded category memory. It was added before "
                    "inference after the scripts were drafted. The other five configurations were fixed before "
                    "drafting. Every conversation requires a category return. The earlier service lacked this "
                    "capability, so these results apply specifically to that workload."
                ),
                (
                    "The HTTP client rejected a non-ASCII session ID before conversation six in the first run. "
                    "We changed only the [session IDs](header/aliases.json) and restarted from empty sessions. "
                    "A [test](../../../tests/test_navigation_analysis.py) reconstructs the [first file hash](header/first.json) "
                    "from the new IDs. The requests and expected actions are identical."
                ),
            ]
        )
    lines.append(f"Reproduce both sets of scores with `make verify-{study}`.")
    return "\n\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=("detours", "navigation"))
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    text = report(args.study)
    if args.verify:
        path = ARCHIVE.parent / args.study / "audit.md"
        if path.read_text() != text:
            raise ValueError(f"Changed audit in {path}")
    print(text, end="")


if __name__ == "__main__":
    main()
