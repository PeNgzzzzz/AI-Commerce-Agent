"""Replay the six earlier dialogue sets and the original scripts as regression tests."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from backend.embeddings import load_catalog

from .context_policy_report import ProgramExpected
from .context_protocol import (
    ARTIFACT,
    BASELINES,
    INITIAL,
    STUDIES,
    previous,
    select_study,
)
from .context_study import packed, read, write
from .dataset import load_queries
from .generalization import expand, sha
from .generalization_report import fraction, table
from .policy_regression import tasks
from .transfer import record
from .transfer_report import FINAL, SUITES, replay, totals


def suites(study=INITIAL):
    for key, source in BASELINES.items():
        if source == study:
            break
        yield key, expand(load_queries(source.tasks)), sha(source.tasks), source.archive
    yield "scripts", *tasks(), FINAL / "scripts"
    for name, (source, *_) in SUITES.items():
        prior = FINAL if name == "final" else FINAL / "regression" / name
        yield name, expand(load_queries(source)), sha(source), prior


def compare(directory, *, run=False, study=INITIAL):
    archive = directory.resolve() == study.archive.resolve()
    if not archive and any(directory.resolve().is_relative_to(s.archive.resolve()) for s in STUDIES):
        raise ValueError("Choose a directory outside the published studies")
    catalog = {str(p["id"]): p for p in load_catalog()}
    protocol = json.loads(study.protocol.read_text())
    rows, changes = [], []
    planner = None
    # "first-context" identifies two directions of comparison. A model replayed
    # on old requests must never overwrite the old model tested on new requests.
    records = directory / "regression" if study.expanded else directory
    if run:
        records.mkdir(parents=True, exist_ok=True)
    for name, cases, digest, source in suites(study):
        if run:
            if archive and packed(records, name).exists():
                raise ValueError("Published regressions cannot be overwritten")
            with tempfile.TemporaryDirectory(dir=directory) as tmp:
                record("qwen", Path(tmp), cases, digest)
                write(records, name, load_queries(Path(tmp) / "qwen.jsonl"))
        if name in BASELINES:
            old, *a = read(source, "context")
            baseline = json.loads(BASELINES[name].protocol.read_text())
        else:
            old, *a = load_queries(source / "qwen.jsonl")
            baseline = previous()
        new, *b = read(records, name)
        if old["task_sha256"] != digest or old["planner_sha256"] != baseline["planner_sha256"]:
            raise ValueError(f"Changed baseline in {name}")
        planner = planner or new["planner_sha256"]
        if new["planner_sha256"] != planner or (archive and planner != protocol["planner_sha256"]):
            raise ValueError("Changed planner across regression suites")
        for field in (
            "arm",
            "task_sha256",
            "catalog_sha256",
            "profile",
            "ranker_sha256",
            "clip",
            "engine",
            "model",
            "revision",
            "runner_sha256",
            "scorer_sha256",
            "readout_sha256",
        ):
            if old[field] != new[field]:
                raise ValueError(f"Different {field} in {name}")
        options = {"expectation": ProgramExpected} if name in BASELINES else {}
        before = replay("qwen", cases, a, catalog, **options)
        after = replay("qwen", cases, b, catalog, **options)
        t = totals(after)
        gained = lost = 0
        for prior, current in zip(before, after, strict=True):
            gained += current.passed and not prior.passed
            if prior.passed and not current.passed:
                lost += 1
                i, miss = next((i, r) for i, r in enumerate(current.rows) if not r["passed"])
                changes.append(
                    [
                        name,
                        current.case["id"],
                        i + 1,
                        current.case["turns"][i]["tools"],
                        " ".join(s["name"] for s in miss["response"]["agent"]["steps"]),
                        ", ".join(k for k, v in miss["checks"].items() if not v),
                    ]
                )
        rows.append(
            [
                name,
                t["turns"],
                fraction(before),
                fraction(after),
                gained,
                lost,
                f"{t['with_call']}/{t['text']}",
                t["fallback"],
                f"{t['outside']}/{t['protected']}",
            ]
        )
        if name == "final":
            breakdown = []
            for family in dict.fromkeys(e.case["family"] for e in before):
                breakdown.append(
                    [
                        family,
                        *[
                            fraction([e for e in group if e.case["family"] == family])
                            for group in (before, after)
                        ],
                    ]
                )
    return (
        "\n\n".join(
            [
                "# Regression on earlier requests",
                (
                    "These shopping goals were available during development. Use [the new evaluation](scores.md) for generalization. "
                    "The two versions share the original scorer, catalog, retriever and ranker. Each gain or loss counts a full session."
                ),
                table(
                    [
                        "Suite",
                        "Turns",
                        "Previous Qwen",
                        "Context policy",
                        "Gained",
                        "Lost",
                        "Qwen / text",
                        "Fallback or failure",
                        "Outside bound",
                    ],
                    rows,
                ),
                "## Previous 192-session set",
                table(["Group", "Previous Qwen", "Context policy"], breakdown),
                "## First failure for sessions that used to pass",
                table(["Suite", "Session", "Turn", "Expected", "Observed", "Checks"], changes),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path)
    parser.add_argument("--verify", action="store_true")
    args, study = select_study(parser)
    directory = study.archive if args.verify else args.dir or ARTIFACT.with_name(study.name)
    directory.mkdir(exist_ok=True, parents=True)
    result = compare(directory, run=not args.verify, study=study)
    target = directory / "regression.md"
    if args.verify:
        if target.read_text() != result:
            raise ValueError("Regressions changed")
    else:
        target.write_text(result)
    print(result.split("## First failure")[0])


if __name__ == "__main__":
    main()
