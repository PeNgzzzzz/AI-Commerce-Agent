"""Shared controls for paired histories. Replay this release with its archived service."""

import argparse
import ast
import itertools
from functools import partial
from pathlib import Path

from eval import (
    description_examples,
    discourse_examples,
    history_pairs,
    implicit_returns,
    pointers,
    purpose_probe,
)
from eval.dataset import load_queries
from eval.depth_probe import ending
from eval.generalization_report import table

TASKS = pointers.TASKS.with_name("discourse_tasks.jsonl")
MATCHED = TASKS.with_name("discourse_pairs.jsonl")
ARCHIVE = pointers.ARCHIVE.with_name("discourse")
LATEST = ARCHIVE.name
PREVIOUS = pointers.LATEST
CONTROL = "old-weights"
UPDATES = (CONTROL, LATEST)
CONTROLS = (PREVIOUS, *UPDATES)
BASELINES = ("references", "itineraries", PREVIOUS)
VERSIONS = ("rules", *BASELINES, *UPDATES)
PRIOR = (*pointers.PRIOR, pointers.TASKS, history_pairs.TASKS)
PROBES = {
    "matched": MATCHED,
    "purpose": implicit_returns.USES,
    "context": implicit_returns.TASKS,
    "stay": implicit_returns.STAY,
    "priced": implicit_returns.PRICED,
}
CHANGES = (
    "backend/grounding.py",
    "backend/agent.py",
    "backend/context_policy.py",
    "backend/dialogue.py",
    "backend/plan_execution.py",
    "backend/policy.py",
    "backend/prices.py",
    "backend/qwen_policy.py",
    "backend/shopping_language.py",
)
service = partial(pointers.service, latest=LATEST, previous=PREVIOUS, control=CONTROL, changes=CHANGES)


def additional_prompts():
    yield from pointers.additional_prompts()
    for path in (pointers.TASKS, history_pairs.TASKS, purpose_probe.TASKS):
        for c in load_queries(path):
            yield from (t["say"] for t in c["turns"])
    yield from (r.message for r in discourse_examples.examples())
    yield from (r.message for r in description_examples.dataset()[0])
    yield from implicit_returns.controls()
    for filename in ("test_discourse.py", "test_discourse_eval.py"):
        tree = ast.parse((TASKS.parents[1] / "tests" / filename).read_text())
        yield from (
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) > 8
        )


def check_effects(cases, products):
    """Check that each intervention can change an outcome without running the planner."""
    from eval.eval_agent import eligible

    def pool(case, i):
        slots = case["turns"][i]["filters"]
        return {str(p["id"]) for p in products if eligible(p, slots)}

    for left, right in zip(cases[::2], cases[1::2], strict=True):
        if left["field"] == "budget":
            if any(pool(left, i) == pool(right, i) for i in (-3, -2)):
                raise ValueError(f"Budget change does not affect both inventories in {left['id']}")
        else:
            # The opening maximum has been revised. Among the three remaining
            # products every cheaper option must also have a lower rating.
            # Then any pair of cards produces a different winner, in any order.
            ids = pool(left, -2)
            attrs = sorted((p["price"], p["rating"]) for p in products if str(p["id"]) in ids)
            if (
                len(ids) != 3
                or ids != pool(right, -2)
                or len(left["turns"][-1].get("among", [])) != 2
                or any(x[0] >= y[0] or x[1] >= y[1] for x, y in itertools.pairwise(attrs))
            ):
                raise ValueError(f"Criterion change cannot guarantee a different winner in {left['id']}")


def matched_effects(episodes):
    """Count visible effects only when both versions of the ending were correct."""
    budgets = different_sets = priorities = same_page = different_winners = 0
    for a, b in zip(episodes[::2], episodes[1::2], strict=True):
        if not (ending(a) and ending(b)):
            continue
        if a.case["field"] == "budget":
            budgets += 1
            # A revision can affect the recipient, the original page or both.
            # Reordering the same products is not a membership change.
            different_sets += any(
                set(a.rows[i]["response"]["agent"]["visible_ids"])
                != set(b.rows[i]["response"]["agent"]["visible_ids"])
                for i in (-3, -2)
            )
        else:
            priorities += 1
            left, right = (e.rows[-1]["response"]["agent"] for e in (a, b))
            if left["visible_ids"] == right["visible_ids"]:
                same_page += 1
                # The regular choice grader already checked both winners,
                # the requested positions and the criterion against the catalog.
                different_winners += left["selected"] != right["selected"]
    return budgets, different_sets, priorities, same_page, different_winners


def visible_changes(matched):
    return "\n\n".join(
        (
            "### Did the early decision change the products?",
            (
                "Each service sees three budget pairs and three criterion pairs. Before running the agent, we "
                "checked that changing a budget changes the eligible inventory for both categories, and that "
                "each criterion pair leaves exactly three eligible products, all with higher ratings at higher prices. "
                "The table includes a pair only "
                "when both histories pass turns 62–64. For a changed budget we count a change in the set of "
                "products on either turn 62 or 63, ignoring order. For a changed criterion we compare winners "
                "only when both lists on turn 64 contain identical product IDs in identical order. "
                "Correctly restoring a budget or preference can still give the same products."
            ),
            table(
                [
                    "Service",
                    "Budget pairs passed",
                    "Different products",
                    "Criterion pairs passed",
                    "Same page",
                    "Different winner",
                ],
                [[name, *matched_effects(episodes)] for name, episodes in matched.items()],
            ),
        )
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
    replay_module(LATEST, "eval.discourse", *action)


if __name__ == "__main__":
    main()
