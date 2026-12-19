"""Replay the same 245 turns that originally routed three requests to Qwen."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from backend.embeddings import load_catalog

from .dataset import load_queries
from .generalization import PROFILE, sha
from .generalization_report import fraction, table
from .planner_report import SUITES, fingerprint, scenarios
from .transfer import ARTIFACT, SAVED, record
from .transfer_report import FINAL, replay, totals

ARCHIVE = FINAL / "scripts"


def tasks():
    rows = [
        dict(case, family=name, task=case["id"])
        for name in SUITES
        for case in scenarios(PROFILE, None, name)
    ]
    if len(rows) != len({c["id"] for c in rows}):
        raise ValueError("Sessions must start with unique IDs")
    values = [sha(path) for path in SUITES.values()]
    return rows, hashlib.sha256("".join(values).encode()).hexdigest()


def read(directory):
    cases, digest = tasks()
    catalog = {str(p["id"]): p for p in load_catalog()}
    protocol = json.loads((FINAL / "protocol.json").read_bytes())
    meta, *observations = load_queries(directory / "qwen.jsonl")
    if meta["arm"] != "qwen" or meta["task_sha256"] != digest:
        raise ValueError("Mismatched scripted requests")
    if directory.resolve() == ARCHIVE.resolve():
        for key in ("planner_sha256", "scorer_sha256", "runner_sha256", "readout_sha256", "catalog_sha256"):
            if meta[key] != protocol[key]:
                raise ValueError(f"Changed {key}")
    current = replay("qwen", cases, observations, catalog)
    previous = []
    for name in SUITES:
        header, *rows = load_queries(SAVED.parent / "decisions" / f"current-{name}.jsonl")
        if (
            header["planner_sha256"] != protocol["original_planner_sha256"]
            or header["inputs"] != fingerprint(name)
            or header["suite"] != name
            or any(
                header[k] != meta[k]
                for k in ("model", "revision", "profile", "ranker_sha256", "clip", "engine")
            )
        ):
            raise ValueError("Mismatched prior selective planner")
        previous.extend(r for r in rows if r["policy"] == "selective")
    return replay("original-selective", cases, previous, catalog), current


def compare(previous, current):
    def row(title, old, new):
        a, b = totals(old), totals(new)
        return [
            title,
            a["turns"],
            fraction(old),
            a["calls"],
            fraction(new),
            f"{b['with_call']}/{b['text']}",
            b["fallback"],
        ]

    results, misses = [], []
    for name in SUITES:
        old, new = ([e for e in group if e.case["family"] == name] for group in (previous, current))
        results.append(row(name, old, new))
        for e in new:
            if e.passed:
                continue
            n, bad = next((i, r) for i, r in enumerate(e.rows) if not r["passed"])
            observed = " → ".join(s["name"] for s in bad["response"]["agent"]["steps"])
            missed = [k for k, ok in bad["checks"].items() if not ok]
            if bad["outside"]:
                missed.append("outside")
            misses.append(
                [name, e.case["id"], n + 1, e.case["turns"][n]["tools"], observed, ", ".join(missed)]
            )
    results.append(row("All", previous, current))
    return (
        "\n\n".join(
            [
                "# Regression on the original 245 turns",
                (
                    "The prior selective policy was developed against these scripts. Both policies use guarded LambdaMART, "
                    "the same catalog and Qwen backbone. Each complete session must pass every check, including tool order. "
                    "The archived baseline counts generation requests. The new policy counts transformer forwards on text "
                    "turns. The total includes eleven image uploads. These scripts influenced development and measure regressions."
                ),
                table(
                    [
                        "Suite",
                        "Turns",
                        "Prior sessions",
                        "Prior calls",
                        "New sessions",
                        "Text turns with Qwen",
                        "Fallback or failure",
                    ],
                    results,
                ),
                "## First failure per missed session",
                table(["Suite", "ID", "Turn", "Expected", "Observed", "Missed checks"], misses)
                if misses
                else "No misses.",
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=ARTIFACT / "scripts")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    directory = ARCHIVE if args.verify else args.dir
    if not args.verify:
        record("qwen", directory, *tasks())
    report = compare(*read(directory))
    path = directory / "scores.md"
    if args.verify:
        if path.read_text(encoding="utf-8") != report:
            raise ValueError("Scripted regression differs from recorded responses")
    else:
        path.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
