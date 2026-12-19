"""Re-score every turn from the compact HTTP responses, independently of planner predictions."""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import median

from backend.embeddings import load_catalog
from backend.policy import Plan

from .build_queries import CATALOG
from .dataset import load_queries
from .eval_agent import Expected, eligible
from .generalization import PROFILE, expand, sha
from .generalization_report import Episode, fraction, paired, table
from .planner_models import QWEN, REVISION
from .planner_report import validate_calls
from .transfer import ARMS, SAVED, STRATEGIES, TASKS
from .transfer_protocol import canonical, validate_tasks

AUDIT_TASKS = TASKS.with_name("transfer_audit_tasks.jsonl")
AUDIT = SAVED / "audit"
AUDIT_ARMS = tuple(a for a in ARMS if a != "original-hybrid")
CHECKED = SAVED / "checked"
RELEASE_TASKS = TASKS.with_name("transfer_release_tasks.jsonl")
RELEASE = SAVED / "release"
CONFIRM_TASKS = TASKS.with_name("transfer_confirm_tasks.jsonl")
CONFIRM = SAVED / "confirm"
GUARD_TASKS = TASKS.with_name("transfer_guard_tasks.jsonl")
GUARD = SAVED / "guard"
FINAL_TASKS = TASKS.with_name("transfer_final_tasks.jsonl")
FINAL = SAVED / "final"
SUITES = {
    "primary": (TASKS, SAVED, ARMS, "Model-led shopping decisions on a fresh bilingual suite"),
    "audit": (AUDIT_TASKS, AUDIT, AUDIT_ARMS, "Independent follow-up after validating price operators"),
    "release": (RELEASE_TASKS, RELEASE, AUDIT_ARMS, "New dialogues after validating price exclusions"),
    "confirm": (CONFIRM_TASKS, CONFIRM, AUDIT_ARMS, "Broad test with clarification for ambiguous budgets"),
    "guard": (GUARD_TASKS, GUARD, AUDIT_ARMS, "Targeted follow-up on mixed filters and choices"),
    "final": (FINAL_TASKS, FINAL, AUDIT_ARMS, "New dialogues with the expanded Qwen policy"),
}

NAMES = {
    "original-selective": "Prior selective",
    "original-hybrid": "Prior always + fallback",
    "rules": "Current rules",
    "selective": "Current selective",
    "initial-heads": "Initial Qwen heads",
    "qwen": "Qwen policy",
}


def check_forward(row):
    calls = row["calls"]
    plan = row["plan"]
    unavailable = row["response"]["agent"]["fallback"] == "policy"
    if len(calls) > 1 or any(
        c["name"] != "plan_shopping" or c["ms"] < 0 or not math.isfinite(c["ms"]) for c in calls
    ):
        raise ValueError("Unexpected Qwen forward count or timing")
    if row["origin"] == "qwen":
        if unavailable:
            if plan or row["response"]["products"]:
                raise ValueError("Rejected proposal was executed")
        elif not plan or len(calls) != 1:
            raise ValueError("Model attribution without a single forward and a plan")
        else:
            # Public summaries deliberately omit the literal article and private request text.
            if set(plan) - {
                "review",
                "target",
                "source",
                "saved_rank",
                "history_ordinal",
                "anchors",
                "availability",
            } != {
                "route",
                "goal",
                "scope",
                "treatment",
                "ask_if_empty",
            }:
                raise ValueError("Invalid public plan")
            # The immutable selector tuple travels as a JSON array. Keep
            # strict validation of the other fields and the plan shape.
            Plan.model_validate_json(json.dumps({**plan, "article": "", "positions": [], "bound": "none"}))
    elif calls or plan or unavailable or row["origin"] not in {"local", "direct"}:
        raise ValueError("Incorrect attribution for a direct action")


def replay(arm, cases, records, catalog, *, expectation=Expected):
    queue = iter(records)
    episodes = []
    for case in cases:
        expected = expectation()
        rows = []
        for index, turn in enumerate(case["turns"], 1):
            row = next(queue, None)
            if not row or (row["episode"], row["turn"], row["policy"]) != (
                case["id"],
                index,
                STRATEGIES.get(arm, arm),
            ):
                raise ValueError(f"Missing or reordered {arm} turn {case['id']}/{index}")
            if not math.isfinite(row["ms"]) or row["ms"] < 0:
                raise ValueError("Invalid request latency")
            response = row["response"]
            recovered = response["agent"]["fallback"] == "planner"
            if arm == "qwen":
                if recovered:
                    raise ValueError("Model policy fell back to rules")
                if (row["origin"] == "direct") != ("say" not in turn):
                    raise ValueError("Direct-action attribution disagrees with the request")
                check_forward(row)
            else:
                if response["agent"]["fallback"] == "policy":
                    raise ValueError("Unexpected rule arm recovery")
                validate_calls(row["calls"], STRATEGIES[arm], recovered)
            checks = expected.score(turn, response, catalog)["checks"]
            if response["agent"]["fallback"] == "policy":
                checks["model_available"] = False
            bounds = turn.get("protect")
            outside = bool(bounds) and any(
                not eligible(catalog[str(p["id"])], bounds) for p in response["products"]
            )
            rows.append(
                {
                    **row,
                    "checks": checks,
                    "passed": all(checks.values()) and not outside,
                    "outside": outside,
                    "protected": bool(bounds),
                }
            )
        episodes.append(Episode(case, rows))
    if next(queue, None) is not None:
        raise ValueError(f"Unpaired {arm} observations")
    return episodes


def validate_audit(tasks, *, suite="audit"):
    info = validate_tasks(tasks, expanded=suite == "final")
    prior = []
    for name, (source, *_) in SUITES.items():
        if name == suite:
            break
        prior.extend(load_queries(source))
        label = "transfer" if name == "primary" else name
        info[f"prior_{label}_sha256"] = sha(source)
    if {r["id"] for r in tasks} & {r["id"] for r in prior}:
        raise ValueError("Duplicate goal ID")

    def used(cases):
        return {
            re.sub(r"\d+", "#", canonical(t["say"]))
            for c in expand(cases)
            for t in c["turns"]
            if "say" in t
        }

    if used(tasks) & used(prior):
        raise ValueError("Reused earlier prompt")
    if set(info["photo_ids"]) & {t.get("photo") for c in expand(prior) for t in c["turns"]}:
        raise ValueError("Reused earlier photo")
    return info


def read_runs(directory, archived=False, *, suite="primary"):
    source, _, arms, _ = SUITES[suite]
    tasks = load_queries(source)
    cases = expand(tasks)
    expected = {
        "task_sha256": sha(source),
        "catalog_sha256": sha(CATALOG),
        "profile": PROFILE,
        "model": QWEN,
        "revision": REVISION,
    }
    protocol = None
    if archived:
        protocol = json.loads((directory / "protocol.json").read_text())
        validated = validate_tasks(tasks) if suite == "primary" else validate_audit(tasks, suite=suite)
        if protocol["arms"] != list(arms) or not all(protocol[k] == v for k, v in validated.items()):
            raise ValueError("Inconsistent frozen design")
        if protocol["families"] != protocol["planned_families"] or datetime.fromisoformat(
            protocol["tasks_frozen_utc"]
        ) <= datetime.fromisoformat(protocol["frozen_utc"]):
            raise ValueError("Design or freeze order changed")
        for key in ("task_sha256", "catalog_sha256", "profile", "revision"):
            if protocol[key] != expected[key]:
                raise ValueError(f"Changed {key}")
        for key in ("runner_sha256", "scorer_sha256", "ranker_sha256", "readout_sha256", "engine", "clip"):
            expected[key] = protocol[key]
    catalog = {str(p["id"]): p for p in load_catalog()}
    runs = {}
    planners = {}
    for arm in arms:
        path = directory / f"{arm}.jsonl"
        if not path.exists() and not archived and arm.startswith("original-"):
            continue
        meta, *records = load_queries(path)
        if meta["arm"] != arm:
            raise ValueError(f"Wrong provider in {path.name}")
        label = "original_planner_sha256" if arm.startswith("original-") else "planner_sha256"
        if planners.setdefault(label, meta["planner_sha256"]) != meta["planner_sha256"]:
            raise ValueError("Mismatched backend for paired arms")
        if archived and (
            meta["planner_sha256"] != protocol[label]
            or datetime.fromisoformat(meta["started"])
            < datetime.fromisoformat(protocol["tasks_frozen_utc"])
        ):
            raise ValueError("Planner snapshot or freeze time mismatch")
        common = [
            "task_sha256",
            "catalog_sha256",
            "profile",
            "runner_sha256",
            "scorer_sha256",
            "ranker_sha256",
            "engine",
            "clip",
            "python",
        ]
        if arm != "rules":
            common.extend(("model", "revision", "torch", "transformers", "threads"))
        if arm == "qwen":
            common.append("readout_sha256")
        for key in common:
            if expected.setdefault(key, meta[key]) != meta[key]:
                raise ValueError(f"Inconsistent {key} for {arm}")
        if arm == "qwen" and suite == "final" and archived:
            # The frozen executor and transformer are identical. Only the
            # supervised readout file is replaced in the temporary checkout.
            control, *observations = load_queries(directory / "initial-heads" / "qwen.jsonl")
            if (
                protocol["readout_control_sha256"] != sha(SAVED / "versions" / "initial-policy.npz")
                or control["planner_sha256"] == meta["planner_sha256"]
                or datetime.fromisoformat(control["started"]) < datetime.fromisoformat(meta["started"])
                or control
                != {
                    **meta,
                    "started": control["started"],
                    "planner_sha256": control["planner_sha256"],
                    "readout_sha256": protocol["readout_control_sha256"],
                }
            ):
                raise ValueError("Unmatched first readout comparison")
            runs["initial-heads"] = replay("qwen", cases, observations, catalog)
        runs[arm] = replay(arm, cases, records, catalog)
    return runs


def read_recheck():
    """Compare identical requests across frozen planner versions using matching headers."""
    protocols = {
        name: json.loads((directory / "protocol.json").read_text())
        for name, (_, directory, _, _) in SUITES.items()
    }
    shared = (
        "original_planner_sha256",
        "original_snapshot_manifest_sha256",
        "profile",
        "runner_sha256",
        "scorer_sha256",
        "revision",
        "catalog_sha256",
        "ranker_sha256",
        "clip",
        "engine",
        "inputs_sha256",
        "metric",
    )
    for key in shared:
        if any(protocol[key] != protocols["primary"][key] for protocol in protocols.values()):
            raise ValueError(f"Changed {key} between suites")
    for key in ("training_sha256", "readout_sha256"):
        for name, protocol in protocols.items():
            if (protocol[key] != protocols["primary"][key]) != (name == "final"):
                raise ValueError(f"Unexpected change to {key} for {name}")
    for first, second, expected in (
        ("primary", "audit", {"backend/prices.py", "backend/plan_execution.py"}),
        ("audit", "release", {"backend/prices.py"}),
        ("release", "confirm", {"backend/prices.py", "backend/plan_execution.py"}),
        ("confirm", "guard", {"backend/prices.py", "backend/plan_execution.py"}),
        (
            "guard",
            "final",
            {
                "backend/agent.py",
                "backend/feedback.py",
                "backend/plan_execution.py",
                "backend/policy.py",
                "backend/prices.py",
                "eval/policy_examples.py",
                "eval/train_policy.py",
                "eval/transfer_protocol.py",
            },
        ),
    ):
        a, b = (protocols[n]["code_sha256"] for n in (first, second))
        if {p for p in a.keys() | b.keys() if a.get(p) != b.get(p)} != expected:
            raise ValueError("Unexpected scope of the planner revision")
    catalog = {str(p["id"]): p for p in load_catalog()}
    runs = {}
    versions = list(SUITES)
    for index, suite in enumerate(versions[:-1]):
        tasks, directory, _, _ = SUITES[suite]
        cases = expand(load_queries(tasks))
        original, *records = load_queries(directory / "qwen.jsonl")
        current = protocols[suite]
        if (
            original["arm"] != "qwen"
            or original["task_sha256"] != sha(tasks)
            or original["planner_sha256"] != current["planner_sha256"]
            or original["readout_sha256"] != current["readout_sha256"]
        ):
            raise ValueError("Unmatched reference version")
        runs[suite] = replay("qwen", cases, records, catalog)
        for version in versions[index + 1 :]:
            folder = CHECKED if version == "audit" else SUITES[version][1] / "regression" / suite
            header, *observed = load_queries(folder / "qwen.jsonl")
            expected = {
                **original,
                "planner_sha256": protocols[version]["planner_sha256"],
                "readout_sha256": protocols[version]["readout_sha256"],
                "started": header["started"],
            }
            if header != expected:
                raise ValueError(f"Mismatched configuration for {suite} on {version}")
            timeline = [current["tasks_frozen_utc"], original["started"]]
            if version == "audit":
                timeline.extend((header["started"], protocols[version]["frozen_utc"]))
            elif version == "guard":
                timeline.extend((protocols[version]["frozen_utc"], header["started"]))
            elif version in {"confirm", "final"}:
                timeline.extend(
                    (
                        protocols[version]["frozen_utc"],
                        header["started"],
                        protocols[version]["tasks_frozen_utc"],
                    )
                )
            else:
                timeline.extend((protocols[version]["tasks_frozen_utc"], header["started"]))
            dates = list(map(datetime.fromisoformat, timeline))
            if dates != sorted(set(dates)):
                raise ValueError("Unexpected regression chronology")
            runs[f"{suite}-{version}"] = replay("qwen", cases, observed, catalog)
    return runs


def totals(episodes):
    rows = [r for e in episodes for r in e.rows]
    text = [r for e in episodes for t, r in zip(e.case["turns"], e.rows, strict=True) if "say" in t]
    calls = [c for r in rows for c in r["calls"]]
    wins = Counter(e.case["task"] for e in episodes if e.passed)
    protected = [r for r in rows if r["protected"]]
    return {
        "passes": sum(e.passed for e in episodes),
        "episodes": len(episodes),
        "robust": sum(n == 4 for n in wins.values()),
        "turns": len(rows),
        "text": len(text),
        "with_call": sum(bool(r["calls"]) for r in text),
        "calls": len(calls),
        "fallback": sum(r["response"]["agent"]["fallback"] in {"planner", "policy"} for r in rows),
        "protected": len(protected),
        "outside": sum(r["outside"] for r in protected),
        "kept": sum(r["checks"]["protected"] for r in protected),
        "budget_questions": sum(r["response"]["agent"]["pending"] == "budget" for r in rows),
        "median_ms": round(median(r["ms"] for r in text), 1),
    }


def render_recheck(runs):
    def describe(episode):
        if episode.passed:
            return "pass"
        n, bad = next((i, r) for i, r in enumerate(episode.rows, 1) if not r["passed"])
        step = bad["response"]["agent"]
        action = " → ".join(s["name"] for s in step["steps"])
        return f"turn {n} · {action} · {step['pending'] or 'no question'}"

    version_id = dict(zip(SUITES, "ABCDEF", strict=True))
    labels = {}
    summary = []
    for name, group in runs.items():
        suite, _, version = name.partition("-")
        run = "first attempt" if not version else f"replay with {version_id[version]}"
        labels[name] = f"{version_id[suite]} · {run}"
        info = totals(group)
        summary.append(
            [
                labels[name],
                fraction(group),
                info["calls"],
                info["budget_questions"],
                f"{info['kept']}/{info['protected']}",
                f"{info['outside']}/{info['protected']}",
            ]
        )
    sections = [
        "# Replaying the five development suites",
        (
            "Each replay follows inspection of the original results. A–E share the same trained heads. "
            "F adds training examples and updates validation. The frozen Qwen backbone, ranker and scorer "
            "are unchanged. The [final suite](../final/scores.md) uses new requests on version F."
        ),
        table(
            [
                "Suite and version",
                "Sessions",
                "Forwards",
                "Budget questions",
                "Bounds preserved",
                "Turns outside bounds",
            ],
            summary,
        ),
        (
            "Budget questions count all responses with a pending budget clarification. A question "
            "can prevent a price violation and still fail the requested action. A stricter or equal "
            "stored limit passes the preservation check. The episode also requires exact filters."
        ),
        "## Sessions with a pass change or a price violation",
    ]
    for suite in list(SUITES)[:-1]:
        names = [name for name in runs if name.split("-")[0] == suite]
        differences = []
        for group in zip(*(runs[key] for key in names), strict=True):
            case = group[0].case
            outside = [sum(r["outside"] for r in e.rows) for e in group]
            if len({e.passed for e in group}) > 1 or any(outside):
                differences.append(
                    [case["id"], case["task"], *map(describe, group), " → ".join(map(str, outside))]
                )
        sections.append(
            table(["ID", "Goal", *(labels[n] for n in names), "Turns outside bounds"], differences)
        )
    return "\n\n".join(sections) + "\n"


def render(runs, *, suite="primary"):
    model = runs["qwen"]
    count = totals(model)
    goals = len({e.case["task"] for e in model})
    sections = [
        "# " + SUITES[suite][3],
        (
            f"{goals} author-written shopping goals × English and Chinese × direct and conversational wording. "
            f"All {count['episodes']} sessions start empty. Only the final request varies within each language pair. "
            "The catalog is the same as in development. These are synthetic requests against familiar inventory."
        ),
        "## End-to-end outcomes",
        (
            "Every setup and probe must pass. The scorer checks tool order, returned products, price bounds, "
            "context, requested positions and decisions against the actual ranked slate. A clarification can be correct when requested by the label."
        ),
    ]
    outcomes = []
    for arm, episodes in runs.items():
        t = totals(episodes)
        outcomes.append(
            [
                NAMES[arm],
                fraction(episodes),
                f"{t['passes'] / t['episodes']:.1%}",
                f"{t['robust']}/{goals}",
                f"{t['with_call']}/{t['text']}",
                t["calls"],
                t["fallback"],
                t["median_ms"],
            ]
        )
    sections.append(
        table(
            [
                "Policy",
                "Sessions",
                "Pass",
                "All 4 variants",
                "Text turns with model",
                "Calls",
                "Fallback or failure",
                "Median text ms",
            ],
            outcomes,
        )
    )
    if "initial-heads" in runs:
        sections.append(
            "The initial heads use the original 9,447 training examples with the final executor. "
            "The Qwen policy uses the extended set of 12,755. All other source and model files in "
            "this pair match. The [input ablation](ablation.md) separately tests which signals the "
            "expanded policy uses on the last turn."
        )
    sections.extend(
        [
            (
                "Rows labeled prior use the saved pre-refactor code. Current rules and current selective use the same backend snapshot as the Qwen policy in this table. "
                "The legacy policies use greedy Qwen tool generation with rule recovery when routed to the model. The new policy runs the same frozen Qwen3-0.6B "
                "backbone with supervised structured heads. The count comes from a transformer forward hook. It does not count generation "
                "tokens, CLIP retrieval or ranker predictions. Model loading is outside timed requests. Latencies are descriptive on this host."
            ),
            "## Paired comparisons",
            (
                "The Qwen policy is the second arm in every pair. Intervals resample goals 10,000 times, keeping all four variants together. "
                "These intervals describe variation within this set of hand-authored goals."
            ),
            table(
                ["Baseline", "Both pass", "Gained", "Lost", "Both fail", "Δ pp", "95% interval, pp"],
                [
                    [NAMES[a], *paired(zip(group, model, strict=True))]
                    for a, group in runs.items()
                    if a != "qwen"
                ],
            ),
            "## Breakdown",
        ]
    )
    groups = []
    for field in ("family", "language", "wording"):
        for value in dict.fromkeys(e.case[field] for e in model):
            groups.append(
                [
                    value,
                    *[
                        fraction([e for e in episodes if e.case[field] == value])
                        for episodes in runs.values()
                    ],
                ]
            )
    sections.append(table(["Slice", *[NAMES[a] for a in runs]], groups))
    focused = []
    for name, episodes in runs.items():
        decisions = [e for e in episodes if "priority" in e.case["turns"][-1]]
        ready = [e for e in decisions if e.setup_ok]
        ambiguous = [e for e in episodes if e.case["turns"][-1].get("pending") == "priority"]
        t = totals(episodes)
        focused.append(
            [
                NAMES[name],
                fraction(decisions),
                fraction(ready) if ready else "—",
                fraction(ambiguous) if ambiguous else "—",
                f"{t['kept']}/{t['protected']}",
                f"{t['outside']}/{t['protected']}",
            ]
        )
    sections.extend(
        [
            "## Decisions and hard limits",
            table(
                [
                    "Policy",
                    "Final choice sessions",
                    "Choice given correct setup",
                    "Ask for criterion",
                    "Bounds preserved",
                    "Cards outside limits",
                ],
                focused,
            ),
            (
                "A correct final choice requires the stated criterion, the exact ordered candidate set and the correct winner. "
                "Ties use the user's order. Bound checks use only explicitly annotated protected turns. "
                "A turn with missing results can avoid returning an out-of-range card while still failing its task."
            ),
            "## First failure of each missed Qwen session",
        ]
    )
    errors = []
    for ep in model:
        if ep.passed:
            continue
        i, row = next((i, r) for i, r in enumerate(ep.rows, 1) if not r["passed"])
        target = ep.case["turns"][i - 1]
        actual = " → ".join(step["name"] for step in row["response"]["agent"]["steps"])
        failed = [name for name, ok in row["checks"].items() if not ok]
        if row["outside"]:
            failed.append("outside")
        errors.append(
            [
                ep.case["id"],
                ep.case["task"],
                ep.case["language"],
                ep.case["wording"],
                i,
                target["tools"],
                actual,
                ", ".join(failed),
            ]
        )
    sections.append(
        table(["ID", "Goal", "Lang", "Style", "Turn", "Expected", "Observed", "Missed checks"], errors)
        if errors
        else "No misses."
    )
    return "\n\n".join(sections) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    for name in SUITES:
        mode.add_argument(f"--{name}", dest="suite", action="store_const", const=name)
    parser.set_defaults(suite="primary")
    mode.add_argument("--recheck", action="store_true", help="Compare archived regression runs")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.recheck:
        if args.dir:
            parser.error("--recheck uses the archived runs")
        directory = CHECKED
        runs = read_recheck()
        report = render_recheck(runs)
    else:
        archive = SUITES[args.suite][1]
        directory = args.dir or archive
        runs = read_runs(directory, archived=directory.resolve() == archive.resolve(), suite=args.suite)
        report = render(runs, suite=args.suite)
    path = directory / "scores.md"
    if args.verify:
        if path.read_text() != report:
            raise ValueError("Report differs from the recorded HTTP responses")
    else:
        path.write_text(report, encoding="utf-8")
    for arm, episodes in runs.items():
        print(arm, totals(episodes))


if __name__ == "__main__":
    main()
