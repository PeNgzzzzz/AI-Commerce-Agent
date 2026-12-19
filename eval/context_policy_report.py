"""Independent end-to-end grading and intervention checks for the session policy."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import numpy as np

from backend.context_policy import Context
from backend.embeddings import load_catalog

from .context_protocol import (
    ADAPTERS,
    ARTIFACT,
    BASELINES,
    INITIAL,
    TASKS,
    TOPIC_MINIMUMS,
    previous,
    select_study,
    topic_groups,
    topic_path,
    validate,
)
from .context_study import context_digest, read
from .dataset import load_queries
from .eval_agent import SEARCH, Expected
from .generalization import expand, sha
from .generalization_report import fraction, paired, table
from .transfer_report import replay, totals

NAMES = {
    "previous": "Previous Qwen",
    "first-context": "First context policy",
    "second-context": "Second context policy",
    "second-heads": "Second adapter, new executor",
    "third-context": "Third context policy",
    "third-heads": "Third adapter, new executor",
    "fourth-context": "Fourth context policy",
    "fourth-heads": "Fourth adapter, new executor",
    "fifth-context": "Fifth context policy",
    "fifth-heads": "Fifth adapter, new executor",
    "sixth-context": "Sixth context policy",
    "sixth-heads": "Sixth adapter, new executor",
    "seventh-context": "Seventh context policy",
    "seventh-heads": "Seventh adapter, new executor",
    "recent-only": "Recent state only",
    "previous-heads": "Old adapter, new executor",
    "context": "Context policy",
    "without-history": "No model history",
    "scene-only": "Scene label only",
}


class ProgramExpected(Expected):
    """Use the original checks, plus a catalog oracle for outputs feeding subsequent tools."""

    last_pick = None
    last_pool = ()

    def score(self, case, result, catalog):
        requested = case["tools"].split()
        selecting = "priority" in case
        chain = selecting and ("compare_products" in requested or "get_product_details" in requested)
        target = case.copy()
        if requested[0] in SEARCH or requested[0] == "start_over":
            self.last_pick = None
            self.last_pool = ()
        if case.get("refer") == "winner":
            target["select"] = [self.last_pick or 0]
        if case.get("refer") == "other":
            other = [i for i in self.last_pool if i != self.last_pick]
            target["select"] = other if len(other) == 1 else [0]
        if chain:
            # The original scorer assumes the choice is the last tool. Check the
            # whole ordered program below, leaving all non-decision checks intact.
            target.pop("priority")
        observed = super().score(target, result, catalog)
        if not selecting:
            return observed
        checks = observed["checks"]
        priority = case["priority"]
        positions = case["among"]
        candidates = [self.resolve(i) for i in positions]
        self.last_pick = None
        if chain:
            checks["decision"] = False
        if not all(i in catalog for i in candidates):
            return observed
        best = min if priority == "price" else max
        winner = best(positions, key=lambda i: catalog[self.resolve(i)][priority])
        self.last_pick = winner
        self.last_pool = positions
        if not chain:
            return observed
        meta = result["agent"]
        by_name = {s["name"]: s for s in meta["steps"]}
        choice = by_name.get("choose_product", {})
        cards = observed["ids"]
        if requested[0] in SEARCH:
            # The original scorer checks the actual search page, filter
            # compliance and catalog fields. Check the hand-off to inspection.
            valid_cards = (
                set(candidates) <= set(cards)
                and meta["steps"][0].get("count") == len(cards)
                and meta["steps"][0].get("status") == "ok"
            )
        else:
            valid_cards = cards == (
                candidates if requested[0] == "compare_products" else [self.resolve(winner)]
            )
        checks["decision"] = (
            meta["selected"] == [winner]
            and meta["focus"] == winner
            and meta["compared"] == positions
            and valid_cards
            and choice.get("priority") == priority
            and choice.get("count") == 1
            and choice.get("positions") == positions
            and choice.get("status") == "ok"
        )
        for name, selected in (("compare_products", positions), ("get_product_details", [winner])):
            if name in requested:
                step = by_name.get(name, {})
                checks[name] = (
                    step.get("positions") == selected
                    and step.get("status") == "ok"
                    and step.get("count") == len(selected)
                )
        return observed


def check_intervention(original, modified, mode):
    for left, right in zip(original, modified, strict=True):
        for i, (a, b) in enumerate(zip(left.rows, right.rows, strict=True)):
            last = i == len(left.rows) - 1
            if a["origin"] != b["origin"] or len(a["calls"]) != len(b["calls"]):
                raise ValueError("Changed model routing")
            if (not last or not a["calls"]) and any(
                a[field] != b[field] for field in ("plan", "response", "history")
            ):
                raise ValueError("Setup or local control changed")
            if not a["calls"]:
                continue
            src, dst = a["history"], b["history"]
            if not src or not dst or src["actual"] != src["used"] or src["final"] != last:
                raise ValueError("Invalid unmasked state")
            wanted = src["actual"]
            if last and mode == "recent-only":
                wanted = src["recent"]
            elif last:
                masked = Context() if mode == "without-history" else Context(mode=src["mode"])
                wanted = context_digest(masked)
            if dst != {**src, "used": wanted}:
                raise ValueError("Unexpected intervention")


def runs(directory, study=INITIAL):
    archived = directory.resolve() == study.archive.resolve()
    protocol = json.loads(study.protocol.read_text())
    tasks = load_queries(study.tasks)
    if archived and any(
        protocol[k] != v
        for k, v in validate(tasks, recorded_photos=protocol["photo_sha256"], study=study).items()
    ):
        raise ValueError("Changed held-out data")
    if datetime.fromisoformat(protocol["tasks_frozen_utc"]) <= datetime.fromisoformat(
        protocol["frozen_utc"]
    ):
        raise ValueError("Invalid freeze order")
    cases = expand(tasks)
    catalog = {str(p["id"]): p for p in load_catalog()}
    common = {"task_sha256": sha(study.tasks)}
    scores = {}
    for name in study.arms:
        header, *data = read(directory, name)
        if header["variant"] != name or header["arm"] != "qwen":
            raise ValueError("Swapped planner labels")
        for key in (
            "task_sha256",
            "revision",
            "model",
            "catalog_sha256",
            "profile",
            "ranker_sha256",
            "clip",
            "engine",
            "runner_sha256",
            "scorer_sha256",
            "python",
            "threads",
            "torch",
            "transformers",
            "readout_sha256",
            "study_sha256",
        ):
            if common.setdefault(key, header[key]) != header[key]:
                raise ValueError(f"Different {key} in {name}")
        if (
            name == "previous-heads"
            and header["adapter_sha256"] != previous()["code_sha256"]["backend/qwen_policy.py"]
        ):
            raise ValueError("Wrong previous adapter")
        if name in ADAPTERS:
            earlier = json.loads(ADAPTERS[name].protocol.read_text())
            if (
                header["adapter_sha256"] != earlier["code_sha256"]["backend/qwen_policy.py"]
                or header["context_sha256"] != earlier["context_sha256"]
            ):
                raise ValueError(f"Wrong adapter for {name}")
        if name == "previous" and header["planner_sha256"] != previous()["planner_sha256"]:
            raise ValueError("Wrong baseline")
        if (
            name in BASELINES
            and header["planner_sha256"]
            != json.loads(BASELINES[name].protocol.read_text())["planner_sha256"]
        ):
            raise ValueError("Wrong context baseline")
        if (
            name not in {"previous", *BASELINES}
            and common.setdefault("planner_sha256", header["planner_sha256"]) != header["planner_sha256"]
        ):
            raise ValueError("Different execution backend")
        if name in {"context", "without-history", "scene-only", "recent-only"} and (
            common.setdefault("context_sha256", header["context_sha256"]) != header["context_sha256"]
        ):
            raise ValueError("Context readout changed")
        if archived and datetime.fromisoformat(header["started"]) <= datetime.fromisoformat(
            protocol["tasks_frozen_utc"]
        ):
            raise ValueError("Run preceded the task freeze")
        scores[name] = replay("qwen", cases, data, catalog, expectation=ProgramExpected)
    if archived:
        for k, v in common.items():
            if k in {"python", "torch", "threads", "transformers", "model"}:
                continue
            expected = protocol[k] if k != "study_sha256" else protocol[k]["context_study.py"]
            if v != expected:
                raise ValueError(f"Mismatch in {k}")
    for variant in ("without-history", "scene-only", "recent-only"):
        if variant not in scores:
            continue
        check_intervention(scores["context"], scores[variant], variant)
    return scores


def topic_subsets(run):
    groups = {label: [] for label in TOPIC_MINIMUMS}
    for episode in run:
        for group in topic_groups(episode.case["turns"]):
            groups[group].append(episode)
    return groups


def checkpoints(earlier, current):
    """Inspect the operation itself when both systems still have a valid history."""
    groups = defaultdict(list)
    for before, after in zip(earlier, current, strict=True):
        if before.case["id"] != after.case["id"]:
            raise ValueError("Unmatched dialogue checkpoints")
        turns = after.case["turns"]
        indices = {}
        seen = set()
        for i, names in topic_path(turns):
            if seen:
                indices.setdefault("First category change", i)
            if names in seen:
                indices.setdefault("First return", i)
            seen.add(names)
        for n in (5, 7, 12):
            if len(turns) >= n:
                indices[f"Last turn of {n}+ turns"] = len(turns) - 1
        for label, i in indices.items():
            valid = all(r["passed"] for ep in (before, after) for r in ep.rows[:i])
            groups[label].append((valid, before.rows[i]["passed"], after.rows[i]["passed"]))
    return [
        [
            name,
            len(rows),
            sum(v for v, _, _ in rows),
            passed([a for v, a, _ in rows if v]),
            passed([b for v, _, b in rows if v]),
        ]
        for name, rows in groups.items()
    ]


def subsets(run):
    return {
        "Broad": [e for e in run if e.case["family"] not in {"chain", "contrast"}],
        "Contrasts": [e for e in run if e.case["family"] == "contrast"],
        "Longer programs": [e for e in run if e.case["family"] == "chain"],
    }


def contrasts(run, source=TASKS):
    groups = {x["id"]: x["contrast"] for x in load_queries(source) if "contrast" in x}
    buckets = defaultdict(list)
    for e in run:
        if e.case["task"] in groups:
            buckets[(groups[e.case["task"]], e.case["language"], e.case["wording"])].append(e)
    if not buckets or any(len(pair) != 2 for pair in buckets.values()):
        raise ValueError("Unpaired histories")
    return list(buckets.values())


def grouped_delta(left, right, source=TASKS):
    # Aggregate four phrasings together. For contrasts, also keep both histories together.
    groups = {x["id"]: x["contrast"] for x in load_queries(source) if "contrast" in x}

    def cluster(e):
        task = e.case["task"]
        return replace(e, case={**e.case, "task": groups.get(task, task)})

    pairs = []
    changes = defaultdict(list)
    for a, b in zip(left, right, strict=True):
        if a.case["id"] != b.case["id"]:
            raise ValueError("Different sessions in a paired comparison")
        a, b = cluster(a), cluster(b)
        pairs.append((a, b))
        changes[a.case["task"]].append(int(b.passed) - int(a.passed))
    if len({len(c) for c in changes.values()}) == 1:
        return paired(pairs)

    # A contrast has eight episodes and an ordinary goal has four. Sample
    # whole clusters but compute the session-weighted change in each draw.
    sizes = np.array([len(c) for c in changes.values()])
    effects = np.array([sum(c) for c in changes.values()])
    n = len(sizes)
    indices = np.random.default_rng(48192).integers(n, size=(10_000, n))
    draws = np.sort(100 * effects[indices].sum(axis=1) / sizes[indices].sum(axis=1))
    counts = [
        sum(a.passed == first and b.passed == second for a, b in pairs)
        for first, second in ((True, True), (False, True), (True, False), (False, False))
    ]
    return [
        *counts,
        f"{100 * effects.sum() / sizes.sum():+.1f}",
        f"{draws[249]:+.1f} to {draws[9749]:+.1f}",
    ]


def passed(rows):
    return f"{sum(rows)}/{len(rows)}"


def render(scores, study=INITIAL):
    baseline = next((name for name in scores if name in BASELINES), None)
    earlier = ""
    adapter = "old"
    if baseline:
        version = baseline.split("-")[0]
        source = BASELINES[baseline]
        earlier = f"{NAMES[baseline]} runs the archived service from the [{version} sample](../{source.name}/scores.md). "
        if source.expanded:
            adapter = version
    slices = {key: subsets(series) for key, series in scores.items()}
    if study.topics:
        for key, run in scores.items():
            slices[key].update(topic_subsets(run))
    main = slices["context"]["Broad"]
    headings = ["Group", *[NAMES[k] for k in scores]]
    breakdown = {}
    for key in scores:
        broad = slices[key]["Broad"]
        for aspect in ("family", "language", "wording"):
            for label in dict.fromkeys(e.case[aspect] for e in broad):
                group = [e for e in broad if e.case[aspect] == label]
                breakdown.setdefault(label, []).append(fraction(group))
        for label, group in [
            ("Multiple turns", [e for e in broad if len(e.rows) > 1]),
            ("3+ turns", [e for e in broad if len(e.rows) > 2]),
            ("Choice", [e for e in broad if "priority" in e.case["turns"][-1]]),
            ("2+ requested tools", [e for e in broad if len(e.case["turns"][-1]["tools"].split()) >= 2]),
        ]:
            breakdown.setdefault(label, []).append(fraction(group))
        breakdown.setdefault("All four forms", []).append(f"{totals(broad)['robust']}/{len(broad) // 4}")
    groups = []
    for name in slices["context"]:
        groups.append([name, *[fraction(group[name]) for group in slices.values()]])
    groups.append(["All sessions", *[fraction(run) for run in scores.values()]])
    if study.planning:
        for field in ("language", "wording"):
            for label in dict.fromkeys(e.case[field] for e in scores["context"]):
                groups.append(
                    [
                        f"All {label}",
                        *[fraction([e for e in run if e.case[field] == label]) for run in scores.values()],
                    ]
                )
    if study.expanded:
        for label, test in (
            ("All multi-turn sessions", lambda e: len(e.rows) > 1),
            ("At least three turns", lambda e: len(e.rows) > 2),
            ("At least two final tools", lambda e: len(e.case["turns"][-1]["tools"].split()) >= 2),
            ("Four final tools", lambda e: len(e.case["turns"][-1]["tools"].split()) == 4),
        ):
            groups.append([label, *[fraction([e for e in run if test(e)]) for run in scores.values()]])
        groups.append(
            [
                "All four forms of a goal",
                *[f"{totals(run)['robust']}/{len(run) // 4}" for run in scores.values()],
            ]
        )
    groups.append(
        [
            "Both histories correct",
            *[
                passed([all(e.passed for e in pair) for pair in contrasts(run, study.tasks)])
                for run in scores.values()
            ],
        ]
    )
    comparisons = []
    if study.planning:
        for name, run in scores.items():
            slices[name]["All sessions"] = run
            slices[name]["Multi-turn"] = [e for e in run if len(e.rows) > 1]
            slices[name]["2+ final tools"] = [
                e for e in run if len(e.case["turns"][-1]["tools"].split()) >= 2
            ]
    for name, sets in slices.items():
        if name == "context":
            continue
        for key, episodes in sets.items():
            comparisons.append(
                [NAMES[name], key, *grouped_delta(episodes, slices["context"][key], study.tasks)]
            )
    limits = []
    for name, run in scores.items():
        t = totals(run)
        limits.append(
            [
                NAMES[name],
                t["turns"],
                f"{t['with_call']}/{t['text']}",
                t["calls"],
                t["fallback"],
                t["median_ms"],
                f"{t['kept']}/{t['protected']}",
                f"{t['outside']}/{t['protected']}",
            ]
        )
    challenge = []
    for key, series in scores.items():
        pair = contrasts(series, study.tasks)
        valid = [p for p in pair if all(e.setup_ok for e in p)]
        chain = slices[key]["Longer programs"]
        challenge.append(
            [
                NAMES[key],
                passed([all(e.passed for e in p) for p in valid]),
                passed([e.setup_ok for e in chain]),
                passed([e.passed for e in chain if e.setup_ok]),
                passed([e.rows[-1]["checks"]["tool_sequence"] for e in chain]),
            ]
        )
    misses = []
    for before, after in zip(scores["previous"], scores["context"], strict=True):
        if after.passed:
            continue
        index, row = next((i, r) for i, r in enumerate(after.rows) if not r["passed"])
        case = after.case
        outcome = row["response"]["agent"]
        missed = [k for k, ok in row["checks"].items() if not ok]
        if row["outside"]:
            missed.append("outside")
        misses.append(
            [
                case["id"],
                case["task"],
                case["language"],
                case["wording"],
                index + 1,
                case["turns"][index]["tools"],
                " ".join(step["name"] for step in outcome["steps"]),
                ", ".join(missed),
                "yes" if before.passed else "",
            ]
        )
    return (
        "\n\n".join(
            [
                "# Context and multi-step shopping plans",
                (
                    f"The backend and weights were frozen before the [new shopping requests](../../{study.tasks.name}). "
                    "Each goal has a direct and a conversational ending in English and Chinese. Each session starts empty. "
                    "The products are familiar and the requests, prices and inventory are synthetic."
                ),
                "## Complete sessions",
                table(headings, groups),
                (
                    f"The broad group includes {len(main) // 4} shopping goals in the same eight families as the [previous test](../transfer/final/scores.md). "
                    "The two challenge groups measure different skills. Each contrast repeats the same ending with different preceding turns. "
                    "The last row counts a pair only when both full sessions pass. Longer programs require at least three tools on the last turn. "
                    "Every tool, setup turn, filter, reference, choice group, winner and annotated state must pass. "
                    "An unnecessary extra operation fails a session."
                    + (
                        " Category changes require disjoint product types in the expected filters. "
                        "A return revisits an earlier type after a change. These groups can overlap. "
                        "Length counts every turn, including setup failures."
                        if study.topics
                        else ""
                    )
                ),
                *(
                    [
                        "## Decisions after a correct setup in both versions",
                        table(
                            [
                                "Step",
                                "Eligible sessions",
                                "Both setups passed",
                                "Sixth policy",
                                "Current policy",
                            ],
                            checkpoints(scores[baseline], scores["context"]),
                        ),
                        (
                            "These counts isolate a single operation. A session contributes to the two rightmost "
                            "columns only if both versions passed every preceding turn. The eligible count "
                            "includes earlier failures. The groups overlap. The complete-session table above "
                            "retains failures at any point in the conversation."
                        ),
                    ]
                    if study.topics
                    else []
                ),
                "## Broad group",
                table(headings, [[label, *values] for label, values in breakdown.items()]),
                "## Paired change from each comparator to the context policy",
                table(
                    [
                        "Comparator",
                        "Group",
                        "Both pass",
                        "Gained",
                        "Lost",
                        "Both fail",
                        "Δ pp",
                        "95% interval, pp",
                    ],
                    comparisons,
                ),
                (
                    "These intervals use 10,000 paired bootstrap draws over goals, keeping all forms and both histories of each contrast together. "
                    "They describe variation in the authored sample. They cannot estimate the production conversion rate."
                ),
                "## What changed in the challenge groups",
                table(
                    [
                        "Policy",
                        "Both pass given two valid setups",
                        "Valid program setups",
                        "Program success given setup",
                        "Correct final tool order",
                    ],
                    challenge,
                ),
                (
                    earlier
                    + "Previous Qwen runs the restored service. The "
                    + adapter
                    + " adapter on the new executor uses the earlier Qwen readout and decoder "
                    "with today's slot validation and service. "
                    + (
                        "All interventions preserve the setup and final request. No model history clears all final learned "
                        "history features. Scene label only retains the scene. Both retain the full execution state. "
                        "Recent state only removes inactive categories, the original criterion, the opening comparison "
                        "and the prior choice group before the final plan and its execution. The latest criterion, "
                        "comparison, winner, focus and active filters remain available."
                        if study.topics
                        else "The history interventions preserve every setup, the full original request, "
                        "the validator and the actual catalog state. Only the learned policy's final input changes. No model history clears "
                        "all history features, including the label. Scene label only keeps the old label while removing the richer session fields."
                    )
                ),
                "## All turns, including setup",
                table(
                    [
                        "Policy",
                        "Turns",
                        "Text using Qwen",
                        "Forwards",
                        "Fallback or failure",
                        "Median text ms",
                        "Bound preserved",
                        "Outside bound",
                    ],
                    limits,
                ),
                (
                    "A hook counts Qwen forwards. Timings exclude loading and describe this CPU host. A reply can avoid returning an "
                    "out-of-bound card by asking a question and still fail the task. Bounds are measured on explicitly annotated turns."
                ),
                "## First failure of every missed context-policy session",
                table(
                    [
                        "Session",
                        "Goal",
                        "Language",
                        "Wording",
                        "Turn",
                        "Expected",
                        "Observed",
                        "Missed checks",
                        "Passed before",
                    ],
                    misses,
                ),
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
    report = render(runs(directory, study), study)
    target = directory / "scores.md"
    if args.verify:
        if target.read_text() != report:
            raise ValueError("Context scores changed")
    else:
        target.write_text(report)
    print(report.split("## First failure")[0])


if __name__ == "__main__":
    main()
