"""Additional matched test on category pairs absent from training requests plus the active category."""

import argparse
import json
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path

from backend.embeddings import load_catalog
from eval.context_policy_report import (
    ProgramExpected,
    check_intervention,
    grouped_delta,
    passed,
)
from eval.context_protocol import (
    BASELINES,
    RETENTION,
    ROUTING_TASKS,
    STUDIES,
    normalized,
    signatures,
)
from eval.context_study import packed, read, run
from eval.dataset import load_queries
from eval.eval_agent import eligible
from eval.generalization import expand, sha
from eval.generalization_report import table
from eval.policy_examples import catalog
from eval.transfer_protocol import PRIOR, prior_inputs, validate_tasks
from eval.transfer_report import SUITES, replay
from scripts import inspect_planner

TASKS = RETENTION.tasks.with_name("retention_pairs.jsonl")
ARCHIVE = RETENTION.archive / "pairs"
PROTOCOL = ARCHIVE / "protocol.json"
ARMS = ("sixth-context", "seventh-context", "context", "without-history")
ACTIONS = [
    "search_products",
    "choose_product",
    "search_products",
    "get_product_details",
    "compare_products",
    "choose_product",
    "get_product_details",
    "show_more",
    "get_product_details",
    "compare_products",
    "choose_product",
    "search_products",
    "choose_product",
]


def candidates(*, before_authoring=False):
    """Select all qualifying pairs, independently of any model output or test success."""
    prior = [
        PRIOR,
        *(path for path, *_ in SUITES.values()),
        *(s.tasks for s in STUDIES[: STUDIES.index(RETENTION)]),
        ROUTING_TASKS,
    ]
    if not before_authoring:
        prior.extend((RETENTION.tasks, RETENTION.routing))
    words, _ = prior_inputs()
    for path in (TASKS.with_name("context_development.json"), TASKS.with_name("topics_development.json")):
        words.update(json.loads(path.read_text()))
    pairs = set(combinations(sorted(key for key, *_ in catalog()), 2))
    for path in prior:
        tasks = load_queries(path)
        for task in tasks:
            names = {
                name
                for turn in (*task["setup"], task["probe"])
                for name in (*turn.get("filters", {}).get("subcategories", []), *turn.get("items", []))
            }
            pairs.difference_update(combinations(sorted(names), 2))
        words.update(t["say"] for c in expand(tasks) for t in c["turns"] if "say" in t)

    def batches():
        for name, rows in RETENTION.batches():
            words.update(row.message for row, _ in rows)
            yield name, rows

    _, active, including_saved = inspect_planner.training_pairs(batches())
    return pairs - active, pairs - including_saved, {normalized(w) for w in words}


def selection(pairs):
    return {
        "reserved": [list(pair) for pair in sorted(pairs)],
        "analysis": sha(Path(__file__)),
        "coverage": sha(Path(inspect_planner.__file__)),
    }


def reserve():
    """Record the entire set before authoring any of the three new samples."""
    wanted, beyond_history, _ = candidates(before_authoring=True)
    if len(wanted) != 17 or beyond_history:
        raise ValueError("Unexpected set of eligible pairs")
    return selection(wanted)


def validate():
    wanted, beyond_history, seen = candidates()
    if selection(wanted) != json.loads(RETENTION.protocol.read_text())["pair_selection"]:
        raise ValueError("Pair selection or analysis changed after the first freeze")
    tasks = load_queries(TASKS)
    validate_tasks(tasks, expanded=True)
    rows = load_catalog()
    found = set()
    for task in tasks:
        turns = [*task["setup"], task["probe"]]
        if [t["tools"] for t in turns] != ACTIONS:
            raise ValueError(f"Unexpected steps in {task['id']}")
        if [i for i, t in enumerate(turns) if "filters" in t] != [0, 2, 11]:
            raise ValueError("Unexpected change of filters")
        for t in turns:
            for lang in ("en", "zh"):
                for message in [t[lang]] if isinstance(t[lang], str) else t[lang]:
                    key = normalized(message)
                    if key in seen:
                        raise ValueError(f"Repeated request in {task['id']} {message!r}")
                    seen.add(key)
        source, target, restored = (turns[i]["filters"] for i in (0, 2, 11))
        (a,), (b,) = source["subcategories"], target["subcategories"]
        found.add(tuple(sorted((a, b))))
        retained = {k: v for k, v in target.items() if k != "subcategories"}
        if (
            source != restored
            or set(retained) not in ({"colors"}, {"in_stock"}, {"max_price", "max_inclusive"})
            or any(source.get(k) != v for k, v in retained.items())
            or len(source) <= len(target)
            or sum(eligible(row, source) for row in rows) < 3
            or sum(eligible(row, target) for row in rows) < 6
        ):
            raise ValueError(f"Invalid transfer in {task['id']}")
        if (
            turns[1]["priority"] != turns[12]["priority"]
            or turns[5]["priority"] != turns[10]["priority"]
            or turns[1]["priority"] == turns[5]["priority"]
            or turns[4]["select"] != turns[5]["among"]
            or turns[9]["select"] != turns[10]["among"]
            or turns[6]["refer"] not in ("winner", "other")
        ):
            raise ValueError(f"Wrong criterion or scope in {task['id']}")
    if wanted != found or len(found) != len(tasks) or len(found) != 17 or beyond_history:
        raise ValueError(f"Expected every eligible pair exactly once, difference {wanted ^ found}")
    return {
        "pairs": len(found),
        "also_absent_from_saved_state": len(beyond_history),
        "arms": list(ARMS),
        "tasks": sha(TASKS),
        "main_protocol": sha(RETENTION.protocol),
        "analysis": sha(Path(__file__)),
        "coverage": sha(Path(inspect_planner.__file__)),
    }


def scores(directory, frozen):
    cases = expand(load_queries(TASKS))
    products = {str(p["id"]): p for p in load_catalog()}
    reference = json.loads(RETENTION.protocol.read_text())
    common = {"task_sha256": frozen["tasks"], "study_sha256": reference["study_sha256"]["context_study.py"]}
    results = {}
    for arm in ARMS:
        meta, *turns = read(directory, arm)
        version = json.loads(BASELINES[arm].protocol.read_text()) if arm in BASELINES else reference
        if (
            meta["arm"] != "qwen"
            or meta["variant"] != arm
            or meta["planner_sha256"] != version["planner_sha256"]
            or datetime.fromisoformat(meta["started"]) <= datetime.fromisoformat(frozen["sealed"])
        ):
            raise ValueError(f"Unmatched version or date in {arm}")
        for key in (
            "task_sha256",
            "study_sha256",
            "ranker_sha256",
            "catalog_sha256",
            "model",
            "revision",
            "engine",
            "profile",
            "clip",
            "runner_sha256",
            "scorer_sha256",
            "readout_sha256",
            "python",
            "threads",
            "torch",
            "transformers",
        ):
            if common.setdefault(key, meta[key]) != meta[key]:
                raise ValueError(f"Different {key} in {arm}")
        results[arm] = replay("qwen", cases, turns, products, expectation=ProgramExpected)
    check_intervention(results["context"], results["without-history"], "without-history")
    return results


def report(results):
    rows = []
    for name, sample in results.items():
        setups = [e for e in sample if e.case["wording"] == "direct"]
        for a, b in zip(setups, sample[1::2], strict=True):
            if [r["response"] for r in a.rows[:-1]] != [r["response"] for r in b.rows[:-1]]:
                raise ValueError("Expected identical setup before the two endings")
        prefixes = [passed([all(r["passed"] for r in e.rows[:i]) for e in setups]) for i in (2, 3, 11, 12)]
        rows.append([name, *prefixes, passed([e.passed for e in sample])])
    delta = grouped_delta(results["seventh-context"], results["context"], TASKS)
    return (
        "\n\n".join(
            [
                "# Category pairs outside the active training context",
                (
                    "This additional test is separate from the [main study](../README.md). For each synthetic training row "
                    "we took the union of the active category and all category names detected in the request. We excluded "
                    "every unordered pair in any such union and every pair present in the filter labels of a single earlier "
                    "evaluation goal, including the main and routing sets. All 17 remaining pairs are [included](../../../retention_pairs.jsonl). "
                    "The lexical check expands broad family names and can miss paraphrases. All 17 pairs occur if we also include "
                    "randomly sampled inactive categories in training. No product category is new."
                ),
                (
                    "Each dialogue starts by choosing in category A, borrows one filter for B, chooses by the other criterion, "
                    "changes page and returns to A. The last turn asks for A’s earlier criterion after it has left the transcript. "
                    "The first four columns count complete prefixes once per pair and language. Only the last request has two "
                    "phrasings. The final column counts complete sessions with both phrasings scored separately."
                ),
                table(
                    [
                        "Policy",
                        "Initial choice (2)",
                        "Transfer (3)",
                        "Detour (11)",
                        "Return (12)",
                        "Full (13)",
                    ],
                    rows,
                ),
                (
                    "The without-history control hides the model’s history on the last turn. The executor keeps its full state. "
                    f"The full policy gained {delta[1]} sessions and lost {delta[2]} against the seventh policy. "
                    f"The paired change was {delta[-2]} pp (95% interval {delta[-1]} pp across 17 pairs). "
                    "This sample uses a single action sequence. Its results describe that particular stress test."
                ),
                "## Complete sessions per category pair",
                table(
                    ["Pair", *ARMS],
                    [
                        [
                            t["id"],
                            *[
                                passed([e.passed for e in group if e.case["task"] == t["id"]])
                                for group in results.values()
                            ],
                        ]
                        for t in load_queries(TASKS)
                    ],
                ),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--seal", action="store_true")
    modes.add_argument("--run", type=Path)
    modes.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    checked = validate()
    if args.seal:
        ARCHIVE.mkdir(parents=True, exist_ok=True)
        with PROTOCOL.open("x") as out:
            out.write(json.dumps({**checked, "sealed": datetime.now(UTC).isoformat()}, indent=2) + "\n")
        print(f"Sealed {len(load_queries(TASKS))} pairs")
        return
    frozen = json.loads(PROTOCOL.read_text())
    if any(frozen.get(k) != v for k, v in checked.items()):
        raise ValueError("Changed pair selection, analysis or tasks")
    directory = args.run or ARCHIVE
    if args.run:
        if directory.resolve() != ARCHIVE.resolve() and any(
            directory.resolve().is_relative_to(s.archive.resolve()) for s in STUDIES
        ):
            parser.error("Choose a directory outside the published studies")
        reference = json.loads(RETENTION.protocol.read_text())
        if any(reference[k] != v for k, v in signatures(RETENTION).items()):
            raise ValueError("Use the frozen planner")
        for arm in ARMS:
            if packed(directory, arm).exists():
                raise ValueError("Choose a new output directory")
            run(directory, arm, TASKS)
    result = report(scores(directory, frozen))
    path = directory / "README.md"
    if args.verify:
        if path.read_text() != result:
            raise ValueError("Changed category pair results")
    else:
        path.write_text(result)
    print(result)


if __name__ == "__main__":
    main()
