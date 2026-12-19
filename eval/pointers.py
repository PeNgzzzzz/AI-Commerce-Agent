"""Shared dialogue controls and tables. Run this release with its frozen service."""

import argparse
import ast
import json
import shutil
from collections import Counter
from contextlib import contextmanager
from math import comb
from pathlib import Path

from eval import chat_sessions as chat
from eval import (
    journeys,
    pointer_examples,
    purpose_examples,
)
from eval.dataset import load_queries
from eval.depth_probe import CASES as DEPTH
from eval.generalization import sha
from eval.generalization_report import table
from eval.transfer_snapshot import snapshot
from scripts.inspect_navigation import counts

TASKS = journeys.TASKS.with_name("pointer_tasks.jsonl")
ARCHIVE = journeys.ARCHIVE.with_name("pointers")
PREVIOUS = "itineraries"
LATEST = "pointers"
PRIOR = (*journeys.EARLIER, journeys.TASKS, DEPTH)
CONTROL = "without-grounding"
UPDATES = (CONTROL, LATEST)
BASELINES = ("continuity", "references", PREVIOUS)
VERSIONS = ("rules", *BASELINES, *UPDATES)
CHANGES = (
    "backend/grounding.py",
    "backend/agent.py",
    "backend/qwen_policy.py",
    "backend/context_policy.py",
    "backend/policy.py",
    "backend/plan_execution.py",
    "backend/prices.py",
    "backend/shopping_language.py",
    "backend/feedback.py",
    "backend/review.py",
    "backend/memory.py",
    "eval/planner_benchmark.py",
)


@contextmanager
def service(version, *, latest=LATEST, previous=PREVIOUS, control=CONTROL, changes=CHANGES):
    if version in {"rules", latest}:
        yield TASKS.parents[1]
    else:
        with snapshot(previous if version == control else version) as root:
            if version == control:
                # New code, byte-identical parent weights. The loader omits
                # exactly the new predictions in the absence of those arrays.
                for name in changes:
                    shutil.copyfile(TASKS.parents[1] / name, root / name)
                if sha(root / "backend/data/review_policy.npz") != chat.protocol(previous)["review_sha256"]:
                    raise ValueError("Wrong control checkpoint")
            yield root


def additional_prompts():
    """Include the last two samples, all of the new training prompts and unit-test text."""
    from eval.depth_probe import expand

    pairs = load_queries(DEPTH)
    for i in range(0, len(pairs), 2):
        for case in expand(pairs[i : i + 2], 64):
            yield from (t["say"] for t in case["turns"])
    for case in load_queries(journeys.TASKS):
        yield from (t["say"] for t in case["turns"])
    yield from (e.message for e in pointer_examples.examples())
    yield from (r.message for r in purpose_examples.dataset()[0])
    yield from purpose_examples.reserved()
    for name in ("test_grounding.py", "test_pointers.py", "test_depth_probe.py"):
        tree = ast.parse((TASKS.parents[1] / "tests" / name).read_text())
        yield from (
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) > 8
        )


def verify_original(version, expected):
    """Keep the original scripted regression separate from unseen dialogue scores."""
    from eval import policy_regression

    directory = ARCHIVE.parent / version / "original"
    with (directory / "qwen.jsonl").open() as f:
        header = json.loads(next(f))
    release = {**chat.protocol("switches"), "planner_sha256": expected}
    if header["threads"] != 1 or any(header[k] != release[k] for k in chat.FIELDS):
        raise ValueError(f"Wrong model or data in {version} regression")
    if (
        policy_regression.compare(*policy_regression.read(directory))
        != (directory / "scores.md").read_text()
    ):
        raise ValueError(f"Wrong regression scores for {version}")


def paired(old, new):
    """An exact two-sided sign test over discordant whole conversations."""
    cells = Counter()
    for a, b in zip(old, new, strict=True):
        if a.case != b.case:
            raise ValueError("Different conversations")
        cells[a.passed, b.passed] += 1
    gain, loss = cells[False, True], cells[True, False]
    n = gain + loss
    p = min(1.0, 2 * sum(comb(n, i) for i in range(min(gain, loss) + 1)) / (2**n))
    return [gain, loss, cells[True, True], cells[False, False], f"{p:.4g}"]


def mistakes(run):
    """One earliest failure per conversation. Later errors remain in all scores."""
    rows = []
    for episode in run:
        if episode.passed:
            continue
        i = next(i for i, r in enumerate(episode.rows) if not r["passed"])
        turn = episode.case["turns"][i]
        row = episode.rows[i]
        actual = " ".join(s["name"] for s in row["response"]["agent"]["steps"])
        rows.append(
            [
                episode.case["id"],
                len(episode.rows),
                journeys.first_miss(episode),
                turn["say"].replace("|", "&#124;"),
                turn["tools"],
                actual or "—",
            ]
        )
    return table(
        ["Conversation", "Length", "First missed turn and checks", "Shopper", "Expected", "Observed"], rows
    )


def switches(runs):
    groups = counts(runs)
    return table(
        ["Request", "Service", "Turns", "Right category", "Exact filters", "Passed"],
        [
            [group, version, c["total"], c["category"], c["filters"], c["passed"]]
            for (group, version), c in sorted(groups.items())
            if group in {"New category", "Return", "Changed filters", "Return on turn 21+"}
        ],
    )


def replay():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    for name in ("freeze", "seal", "verify", "replicas"):
        group.add_argument("--" + name, action="store_true")
    group.add_argument("--run", type=Path)
    group.add_argument("--inspect", metavar="ID")
    parser.add_argument("--version", choices=VERSIONS, default=LATEST)
    args = parser.parse_args()
    if args.run and (args.run.exists() or args.run.resolve().is_relative_to(ARCHIVE.parent)):
        parser.error("Choose an unused path outside eval/results")
    if args.freeze or args.seal:
        parser.error("This study was already sealed")
    from eval.transfer_snapshot import replay_module

    action = (
        ["--run", str(args.run.resolve())]
        if args.run
        else ["--inspect", args.inspect, "--version", args.version]
        if args.inspect
        else ["--verify" if args.verify else "--replicas"]
    )
    replay_module(LATEST, "eval.pointers", *action)


if __name__ == "__main__":
    replay()
