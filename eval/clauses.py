"""Replay the sealed category, inventory and choice study with its original service."""

import argparse
import ast
from contextlib import contextmanager
from functools import partial
from pathlib import Path

from backend.review import CHECKPOINT
from eval import (
    attribute_examples,
    clause_examples,
    conditions,
    order_examples,
    pointers,
)
from eval import chat_sessions as chat
from eval.dataset import load_queries

TASKS = chat.TASKS.with_name("clauses_tasks.jsonl")
MATCHED = TASKS.with_name("clauses_pairs.jsonl")
ARCHIVE = conditions.ARCHIVE.with_name("clauses")
LATEST = ARCHIVE.name
PREVIOUS = conditions.LATEST
CONTROL = "old-weights"
NO_ATTRIBUTES = "without-attributes"
UPDATES = (CONTROL, LATEST)
CONTROLS = (PREVIOUS, *UPDATES)
BASELINES = ("discourse", PREVIOUS)
DESCRIPTION_CONTROLS = (PREVIOUS, CONTROL, NO_ATTRIBUTES, LATEST)
VERSIONS = ("rules", *BASELINES, CONTROL, NO_ATTRIBUTES, LATEST)
PRIOR = (*conditions.PRIOR, conditions.TASKS, conditions.MATCHED)
PRIOR_PROBES = (*conditions.PRIOR_PROBES, *(p for k, p in conditions.PROBES.items() if k != "matched"))
PROBES = {
    "matched": MATCHED,
    "purpose": TASKS.with_name("clauses_uses.jsonl"),
    "context": TASKS.with_name("clauses_context.jsonl"),
    "stay": TASKS.with_name("clauses_stay.jsonl"),
    "priced": TASKS.with_name("clauses_priced.jsonl"),
    "source": TASKS.with_name("clauses_source.jsonl"),
}
CHANGES = (
    "backend/agent.py",
    "backend/clauses.py",
    "backend/temporal.py",
    "backend/grounding.py",
    "backend/context_policy.py",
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
    """Use an isolated checkpoint copy for the attribute ablation."""
    if version != NO_ATTRIBUTES:
        with canonical(version) as root:
            yield root
        return
    import numpy as np

    with canonical(CONTROL) as root:
        path = root / "backend/data/review_policy.npz"
        if (
            path.is_symlink()
            or path.samefile(CHECKPOINT)
            or path.samefile(conditions.ARCHIVE / "versions/review_policy.npz")
        ):
            raise ValueError("Expected a private checkpoint")
        with np.load(CHECKPOINT, allow_pickle=False) as full:
            if "attributes" not in full:
                raise ValueError("Expected attribute parameters")
            np.savez_compressed(path, **{k: full[k] for k in full.files if not k.startswith("attribute")})
        yield root


def additional_prompts():
    yield from conditions.additional_prompts()
    for path in (conditions.TASKS, *conditions.PROBES.values()):
        for c in load_queries(path):
            yield from (t["say"] for t in c["turns"])
    yield from (
        r.message
        for batch in (
            clause_examples.contrasts(),
            clause_examples.paired_returns(),
            order_examples.choices(),
            order_examples.returns(),
            attribute_examples.dataset()[0],
        )
        for r in batch
    )
    for filename in ("test_clauses.py", "test_clauses_eval.py"):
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
    replay_module(LATEST, "eval.clauses", *action)


if __name__ == "__main__":
    main()
