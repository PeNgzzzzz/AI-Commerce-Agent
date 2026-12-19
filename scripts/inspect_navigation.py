"""Inspect category changes, optionally comparing the service before saved searches."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path


def changes(turns):
    """Use the shopper's intended searches, even after the service has lost the thread."""
    previous = {}
    active = None
    for i, turn in enumerate(turns):
        if "filters" not in turn:
            continue
        fields = turn["filters"]
        (name,) = fields["subcategories"]
        if active is not None and active != name:
            if name not in previous:
                yield i, ("New category",)
            else:
                kind = "Same filters" if previous[name] == fields else "Changed filters"
                late = ("Return on turn 21+",) if i >= 20 else ()
                yield i, ("Return", kind, *late)
        previous[name] = fields
        active = name


def counts(runs):
    """Count all switches and also compare returns after the same successful history."""
    result = defaultdict(Counter)
    for episodes in zip(*runs.values(), strict=True):
        case = episodes[0].case
        if any(e.case != case or len(e.rows) != len(case["turns"]) for e in episodes):
            raise ValueError("Mismatched conversations")
        for i, groups in changes(case["turns"]):
            expected = case["turns"][i]["filters"]
            if "Return" in groups and all(r["passed"] for e in episodes for r in e.rows[:i]):
                groups += ("Return after all services passed earlier turns",)
            for version, episode in zip(runs, episodes, strict=True):
                row = episode.rows[i]
                agent = row["response"]["agent"]
                step = agent["steps"][0] if agent["steps"] else {}
                found = (
                    step.get("name") == "search_products"
                    and step.get("status") == "ok"
                    and agent["filters"].get("subcategories") == expected["subcategories"]
                )
                for group in groups:
                    result[group, version].update(
                        total=1,
                        category=int(found),
                        filters=int(found and agent["filters"] == expected),
                        passed=int(row["passed"]),
                    )
    return result


def inspect(episode):
    labels = dict(changes(episode.case["turns"]))
    for i, (turn, row) in enumerate(zip(episode.case["turns"], episode.rows, strict=True)):
        agent = row["response"]["agent"]
        actions = " ".join(step["name"] for step in agent["steps"])
        errors = [k for k, v in row["checks"].items() if not v]
        if row["outside"]:
            errors.append("over budget")
        print(f"{i + 1:2}. {turn['say']}")
        if i in labels:
            print("    " + ", ".join(labels[i]))
        print(f"    {actions}  (expected {turn['tools']})  {', '.join(errors) or 'OK'}")
        if "filters" in turn:
            print("    Expected", turn["filters"])
        print("    Active  ", agent["filters"])


def record_continuity(folder):
    """Use the service immediately before the introduction of separate search histories."""
    from eval.chat_sessions import ARCHIVE, TASKS
    from eval.context_study import write
    from eval.dataset import load_queries
    from eval.transfer_snapshot import snapshot

    folder = folder.resolve()
    if folder.is_relative_to(ARCHIVE.parent):
        raise ValueError("Choose a new folder outside eval/results")
    folder.mkdir(parents=True)
    with snapshot("continuity") as root, tempfile.TemporaryDirectory(dir=folder) as temporary:
        subprocess.run(
            [
                sys.executable,
                "-u",
                "-c",
                (
                    "import sys; from pathlib import Path; from eval.transfer import record,load_queries,sha; "
                    "src=Path(sys.argv[1]); record('qwen',Path(sys.argv[2]),load_queries(src),sha(src))"
                ),
                str(TASKS),
                temporary,
            ],
            cwd=root,
            env=dict(
                os.environ,
                PYTHONPATH=".",
                HF_HUB_OFFLINE="1",
                USE_MOCK_OPENAI="true",
                AUTO_BUILD_INDEXES="false",
                OMP_NUM_THREADS="1",
                OPENBLAS_NUM_THREADS="1",
                VECLIB_MAXIMUM_THREADS="1",
                MKL_NUM_THREADS="1",
            ),
            check=True,
        )
        write(folder, "continuity", load_queries(Path(temporary) / "qwen.jsonl"))


def main():
    from eval.chat_sessions import ARCHIVE, VERSIONS, grade
    from eval.generalization_report import fraction, table

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inspect", metavar="ID", help="Show the requests, tools and filters for one session"
    )
    parser.add_argument(
        "--version", choices=(*VERSIONS, "continuity"), default="navigation", help="Version to inspect"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--with-continuity", action="store_true", help="Include the archived earlier service")
    mode.add_argument(
        "--record-continuity", type=Path, metavar="DIR", help="Run the earlier service in a new folder"
    )
    args = parser.parse_args()
    manifest = json.loads((ARCHIVE / "protocol.json").read_bytes())
    runs = grade(ARCHIVE, manifest)
    if args.with_continuity or args.record_continuity or args.version == "continuity":
        # This is a supplementary replay. Its model digest comes from its own
        # release and its task hash and capture time must match the new study.
        folder = args.record_continuity or ARCHIVE / "earlier"
        if args.record_continuity:
            record_continuity(folder)
        earlier = grade(
            folder, {k: manifest[k] for k in ("task_sha256", "sealed")}, versions=("continuity",)
        )
        runs = {**earlier, **runs}
    if args.inspect:
        for episode in runs[args.version]:
            if episode.case["id"] == args.inspect:
                inspect(episode)
                return
        parser.error("Unknown conversation ID")
    sessions = []
    for name, run in runs.items():
        turns = [r for e in run for r in e.rows]
        sessions.append(
            [
                name,
                fraction(run),
                sum(r["passed"] for r in turns),
                sum(len(r["calls"]) for r in turns),
                sum(r["outside"] for r in turns),
            ]
        )
    print(table(["Service", "Complete", "Correct turns", "Qwen calls", "Over budget"], sessions))
    rows = [
        [group, version, c["total"], c["category"], c["filters"], c["passed"]]
        for (group, version), c in counts(runs).items()
    ]
    print("Each row counts turns. Return subgroups overlap. Filters include the correct category.")
    print(table(["Request", "Service", "Total", "Category", "Exact filters", "Passed turn"], rows))


if __name__ == "__main__":
    main()
