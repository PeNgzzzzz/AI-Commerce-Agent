"""Replay the sealed category, inventory and choice study with its original service."""

import argparse
import ast
from contextlib import contextmanager
from functools import partial
from pathlib import Path

from backend.review import CHECKPOINT
from eval import (
    chat_sessions,
    clauses,
    evidence_examples,
    pointers,
)
from eval.dataset import load_queries

# Keep the protocol accessor available to the original replay checks.
chat = chat_sessions
TASKS = clauses.TASKS.with_name("evidence_tasks.jsonl")
MATCHED = TASKS.with_name("evidence_pairs.jsonl")
ARCHIVE = clauses.ARCHIVE.with_name("evidence")
LATEST = ARCHIVE.name
PREVIOUS = clauses.LATEST
CONTROL = "old-weights"
INSTRUCTION = "instruction-only"
UPDATES = (CONTROL, LATEST)
CONTROLS = (PREVIOUS, CONTROL, INSTRUCTION, LATEST)
BASELINES = ("conditions", PREVIOUS)
DESCRIPTION_CONTROLS = CONTROLS
VERSIONS = ("rules", *BASELINES, CONTROL, INSTRUCTION, LATEST)
PRIOR = (*clauses.PRIOR, clauses.TASKS, clauses.MATCHED)
PRIOR_PROBES = (*clauses.PRIOR_PROBES, *(p for k, p in clauses.PROBES.items() if k != "matched"))
PROBES = {
    "matched": MATCHED,
    "purpose": TASKS.with_name("evidence_uses.jsonl"),
    "context": TASKS.with_name("evidence_context.jsonl"),
    "stay": TASKS.with_name("evidence_stay.jsonl"),
    "priced": TASKS.with_name("evidence_priced.jsonl"),
    "source": TASKS.with_name("evidence_source.jsonl"),
}
CHANGES = (
    "backend/agent.py",
    "backend/context_policy.py",
    "backend/dialogue.py",
    "backend/evidence.py",
    "backend/grounding.py",
    "backend/plan_execution.py",
    "backend/planning.py",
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
    """Isolate the two new predictions on identical serving code."""
    if version != INSTRUCTION:
        with canonical(version) as root:
            yield root
        return
    import numpy as np

    with canonical(CONTROL) as root:
        path = root / "backend/data/review_policy.npz"
        if (
            path.is_symlink()
            or path.samefile(CHECKPOINT)
            or path.samefile(clauses.ARCHIVE / "versions/review_policy.npz")
        ):
            raise ValueError("Expected a private checkpoint")
        with np.load(CHECKPOINT, allow_pickle=False) as full:
            if "category_weight" not in full or "instructions" not in full:
                raise ValueError("Missing new readouts")
            np.savez_compressed(path, **{k: full[k] for k in full.files if not k.startswith("category_")})
        yield root


def additional_prompts():
    yield from clauses.additional_prompts()
    for path in (clauses.TASKS, *clauses.PROBES.values()):
        for c in load_queries(path):
            yield from (t["say"] for t in c["turns"])
    yield from (
        r.message
        for batch in (evidence_examples.paired_terms(), evidence_examples.page_terms())
        for r in batch
    )
    for filename in ("test_evidence.py", "test_evidence_eval.py"):
        tree = ast.parse((TASKS.parents[1] / "tests" / filename).read_text())
        yield from (
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) > 8
        )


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
    replay_module(LATEST, "eval.evidence", *action)


if __name__ == "__main__":
    main()
