"""Offline analysis of new request wording versus new sequences of shopping decisions."""

from __future__ import annotations

import argparse
from pathlib import Path

from .context_policy_report import NAMES, grouped_delta, runs
from .context_protocol import ARTIFACT, PLANNING, ROUTING_TASKS, STUDIES
from .dataset import load_queries
from .generalization_report import fraction, table
from .transfer_protocol import PRIOR
from .transfer_report import SUITES


def trace(task, *, tools_only=False):
    """Compare the expected sequence across turns, ignoring wording, inventory and numeric budgets."""
    turns = (*task["setup"], task["probe"])
    if tools_only:
        return tuple(t["tools"] for t in turns)
    return tuple(
        (
            t["tools"],
            t.get("pending"),
            t.get("priority"),
            tuple(t.get("select", t.get("scope", t.get("among", [])))),
            t.get("refer"),
            t.get("similar"),
            t.get("cheaper"),
        )
        for t in turns
    )


def report(scores, study):
    previous = [
        PRIOR,
        *(s for s, *_ in SUITES.values()),
        *(s.tasks for s in STUDIES[: STUDIES.index(study)]),
    ]
    if study.retention:
        previous.append(ROUTING_TASKS)
    prior = [task for path in previous for task in load_queries(path)]
    sample = load_queries(study.tasks)

    def novel(tools_only):
        old = {trace(t, tools_only=tools_only) for t in prior}
        return {t["id"] for t in sample if trace(t, tools_only=tools_only) not in old}

    decisions, sequences = novel(False), novel(True)
    arms = ("previous", study.arms[1], "context", "without-history")
    rows = []
    for label, ids in (
        ("New decision combinations", decisions),
        ("Of those, new tool sequences", sequences),
        ("Previously represented combinations", {t["id"] for t in sample} - decisions),
    ):
        groups = [[e for e in scores[arm] if e.case["task"] in ids] for arm in arms]
        if any(len(rows_) != 4 * len(ids) for rows_ in groups):
            raise ValueError("Expected all four forms of each goal")
        delta = grouped_delta(groups[0], groups[2], study.tasks)
        rows.append([label, len(ids), *map(fraction, groups), *delta[-2:]])

    return (
        "\n\n".join(
            [
                "# Which decision combinations are new?",
                (
                    f"Exploratory breakdown of the [same sessions](scores.md) by expected action sequences. "
                    f"The reference set contains {len(prior)} goals from the earlier bilingual suite, six "
                    "transfer suites and earlier context studies. The grouping uses task labels only."
                ),
                table(["Group", "Goals", *[NAMES[k] for k in arms], "Δ pp", "95% interval, pp"], rows),
                (
                    "A decision combination records the ordered tools for each turn, any pending question, "
                    "criterion, ordered positions and references to a winner, other product, similar item "
                    "or cheaper alternative. Changing the wording, product type, colors, price or photo alone "
                    "cannot create a new combination. A new tool sequence must also differ after dropping "
                    "everything except the ordered tool names and turn boundaries."
                ),
                (
                    "The second row is a subset of the first. The last two columns compare the full context policy "
                    "with Previous Qwen. Intervals use 10,000 paired bootstrap samples over goals, keeping each "
                    "contrast together within the group. These are small subsets of simulated tasks. A sequence "
                    "absent from the earlier evaluations could still occur in the training curriculum."
                ),
                "## Goals with new tool sequences",
                ", ".join(f"`{name}`" for name in sorted(sequences)),
                "## Other goals with new decision combinations",
                ", ".join(f"`{name}`" for name in sorted(decisions - sequences)),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path)
    parser.add_argument("--study", choices=[s.name for s in STUDIES if s.planning], default=PLANNING.name)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    study = next(s for s in STUDIES if s.name == args.study)
    folder = study.archive if args.verify else args.dir or ARTIFACT.with_name(study.name)
    if (
        not args.verify
        and folder.resolve() != study.archive.resolve()
        and any(folder.resolve().is_relative_to(s.archive.resolve()) for s in STUDIES)
    ):
        parser.error("Use the current planning study or a replay outside the archives")
    text = report(runs(folder, study), study)
    path = folder / "combinations.md"
    if args.verify:
        if path.read_text() != text:
            raise ValueError("Unexpected decision combination report")
    else:
        path.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
