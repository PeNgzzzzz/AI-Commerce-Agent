"""Earlier price and stock controls. Replay the study against its archived code."""

import argparse
import ast
from contextlib import contextmanager
from functools import partial
from pathlib import Path

from backend.review import CHECKPOINT
from eval import chat_sessions as chat
from eval import (
    condition_examples,
    condition_probe,
    discourse,
    pointers,
    purpose_probe,
    temporal_examples,
)
from eval.dataset import load_queries

TASKS = chat.TASKS.with_name("conditions_tasks.jsonl")
MATCHED = TASKS.with_name("conditions_pairs.jsonl")
ARCHIVE = discourse.ARCHIVE.with_name("conditions")
LATEST = ARCHIVE.name
PREVIOUS = discourse.LATEST
CONTROL = "old-weights"
NO_TIME = "without-timing"
UPDATES = (CONTROL, LATEST)
CONTROLS = (PREVIOUS, *UPDATES)
BASELINES = ("references", "pointers", PREVIOUS)
HISTORY_CONTROLS = (PREVIOUS, CONTROL, NO_TIME, LATEST)
VERSIONS = ("rules", *BASELINES, CONTROL, NO_TIME, LATEST)
PRIOR = (*discourse.PRIOR, discourse.TASKS, discourse.MATCHED)
PRIOR_PROBES = (purpose_probe.TASKS, *(p for k, p in discourse.PROBES.items() if k != "matched"))
PROBES = {
    "matched": MATCHED,
    "purpose": TASKS.with_name("conditions_uses.jsonl"),
    "context": TASKS.with_name("conditions_context.jsonl"),
    "stay": TASKS.with_name("conditions_stay.jsonl"),
    "priced": TASKS.with_name("conditions_priced.jsonl"),
    "source": condition_probe.TASKS,
}
CHANGES = (
    "backend/conditions.py",
    "backend/temporal.py",
    "backend/grounding.py",
    "backend/agent.py",
    "backend/context_policy.py",
    "backend/dialogue.py",
    "backend/memory.py",
    "backend/plan_execution.py",
    "backend/prices.py",
    "backend/shopping_language.py",
    "eval/planner_benchmark.py",
)
canonical = partial(
    pointers.service,
    latest=LATEST,
    previous=PREVIOUS,
    control=CONTROL,
    changes=CHANGES,
)


@contextmanager
def service(version):
    """Use an isolated checkpoint copy for the timing ablation."""
    if version != NO_TIME:
        with canonical(version) as root:
            yield root
        return
    import numpy as np

    with canonical(CONTROL) as root:
        path = root / "backend/data/review_policy.npz"
        if (
            path.is_symlink()
            or path.samefile(CHECKPOINT)
            or path.samefile(discourse.ARCHIVE / "versions/review_policy.npz")
        ):
            raise ValueError("Expected a private checkpoint")
        with np.load(CHECKPOINT, allow_pickle=False) as full:
            if "timing_count" not in full:
                raise ValueError("Expected timing parameters")
            np.savez_compressed(path, **{k: full[k] for k in full.files if not k.startswith("timing")})
        yield root


def additional_prompts():
    yield from discourse.additional_prompts()
    for path in (discourse.TASKS, *discourse.PROBES.values()):
        for c in load_queries(path):
            yield from (t["say"] for t in c["turns"])
    yield from (r.message for r in condition_examples.contrasts())
    yield from (r.message for r in temporal_examples.contrasts())
    for filename in ("test_conditions.py", "test_conditions_eval.py"):
        tree = ast.parse((TASKS.parents[1] / "tests" / filename).read_text())
        yield from (
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) > 8
        )


def first_change(before, after):
    """Stop at the first differing recorded plan or response, including ties."""
    changed = improved = regressed = 0
    for old, new in zip(before, after, strict=True):
        if old.case != new.case:
            raise ValueError("Expected paired scripts")
        for a, b in zip(old.rows, new.rows, strict=True):
            if (a["plan"], a["response"]) == (b["plan"], b["response"]):
                if a["passed"] != b["passed"]:
                    raise ValueError("Different score for identical observations")
                continue
            changed += 1
            improved += b["passed"] and not a["passed"]
            regressed += a["passed"] and not b["passed"]
            break
    return [changed, improved, regressed, changed - improved - regressed]


def main():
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

    if args.run:
        action = ["--run", str(args.run.resolve())]
    elif args.inspect:
        action = ["--inspect", args.inspect, "--version", args.version]
    else:
        action = ["--verify" if args.verify else "--replicas"]
    replay_module(LATEST, "eval.conditions", *action)


if __name__ == "__main__":
    main()
