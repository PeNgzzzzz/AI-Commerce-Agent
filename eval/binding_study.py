"""Compare two shopping histories with the same tail, inputs and grading rules."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from backend.constraints import Constraints
from backend.dialogue import Conversation, Topic
from scripts.replay_filter_release import supply_inputs

from . import binding_protocol as setup
from . import interruption_protocol as parent
from .binding_protocol import ARCHIVE, ARMS, PROTOCOL, REPLAYS, TASKS
from .branch_replay import record, unfold
from .context_policy_report import ProgramExpected, check_intervention, grouped_delta
from .context_study import packed, read, run, session_snapshot
from .dataset import load_queries
from .generalization import expand
from .generalization_report import fraction, table
from .interruption_study import misses
from .role_study import grade
from .transfer_report import replay, totals
from .transfer_snapshot import snapshot


def location(folder, tag):
    if tag in REPLAYS:
        return folder / "replay" / tag, "context", REPLAYS[tag][0]
    if tag == "parent":
        return folder / tag, "context", TASKS
    return folder, tag, TASKS


def collect(folder, tag, *, tasks=TASKS, release="returns"):
    target, arm, source = location(folder, tag)
    if tag in ARMS:
        source = tasks
    if packed(target, arm).exists():
        raise FileExistsError("Choose a fresh directory for a new recording")
    if tag == "parent":
        with snapshot(release) as restored:
            supply_inputs(setup.SOURCE, restored / "eval")
            (restored / "scripts").symlink_to(setup.SOURCE.parent / "scripts", target_is_directory=True)
            subprocess.run(
                [
                    sys.executable,
                    "-c",
                    (
                        "from eval.branch_replay import record; from pathlib import Path; import sys; "
                        "record(Path(sys.argv[1]), 'context', Path(sys.argv[2]))"
                    ),
                    str(target.resolve()),
                    str(source.resolve()),
                ],
                cwd=restored,
                env=dict(os.environ, PYTHONPATH=".", PYTHONDONTWRITEBYTECODE="1"),
                check=True,
            )
    elif tag in ARMS:
        record(target, arm, source)
    else:
        run(target, arm, source)


def check_local_intervention(full, ablated, *, ordinal=False):
    for a, b in zip(full, ablated, strict=True):
        if a.case != b.case:
            raise ValueError("Mismatched input")
        for i, (left, right) in enumerate(zip(a.rows, b.rows, strict=True)):
            final = i == len(a.rows) - 1
            expected = left.get("history")
            if final and left["calls"]:
                expected = {**expected, "spans_removed": True}
            if right.get("history") != expected or len(left["calls"]) != len(right["calls"]):
                raise ValueError("Different observations or unexpected local readout intervention")
            keys = ["origin"]
            if not final or (not ordinal and a.case["family"] == "rank"):
                keys.extend(("plan", "response"))
            if any(left.get(k) != right.get(k) for k in keys):
                raise ValueError("Unexpected change outside the named decision")


def grade_branches(folder, arm, tasks, reference, protocol, common):
    meta, *records = read(folder, arm)
    expected = {
        "arm": "qwen",
        "variant": arm,
        "planner_sha256": reference["planner_sha256"],
        "task_sha256": setup.sha(tasks),
        "study_sha256": reference["study_sha256"]["context_study.py"],
        "branch_sha256": protocol["study_sha256"]["branch_replay.py"],
        "context_sha256": reference["context_sha256"],
        "requests": protocol["requests"],
        "setups": protocol["setups"],
    }
    if any(meta[k] != value for k, value in expected.items()) or len(records) != meta["requests"]:
        raise ValueError("Unexpected model, input, runner or number of recorded requests")
    if datetime.fromisoformat(meta["started"]) <= datetime.fromisoformat(protocol["sealed"]):
        raise ValueError("Run must follow the seal")
    for k in (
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
        if meta[k] != common.setdefault(k, reference.get(k, meta[k])):
            raise ValueError(f"Changed {k} in {arm}")
    cases = expand(load_queries(tasks))
    catalog = {str(p["id"]): p for p in setup.load_catalog()}
    return replay("qwen", cases, unfold(cases, records), catalog, expectation=ProgramExpected)


def score(folder, protocol):
    common, results, previous = {}, {}, json.loads(parent.PROTOCOL.read_bytes())
    for tag in ARMS:
        target, arm, path = location(folder, tag)
        reference = previous if tag == "parent" else protocol
        results[tag] = grade_branches(target, arm, path, reference, protocol, common)
    check_local_intervention(results["context"], results["no-spans"])
    check_intervention(results["context"], results["recent-only"], "recent-only")
    return results


def replays(folder, protocol):
    previous = json.loads(parent.PROTOCOL.read_bytes())
    old_config, new_config, rows = {}, {}, []
    for key, (path, archive, cls) in REPLAYS.items():
        location_, arm, _ = location(folder, key)
        old = grade(archive, arm, path, cls, previous, previous["sealed"], old_config)
        new = grade(location_, arm, path, cls, protocol, protocol["sealed"], new_config)
        if any(old_config[k] != new_config[k] for k in old_config if k != "threads"):
            raise ValueError("Hardware controls differ beyond the worker thread count")
        changed = [(a.passed, b.passed) for a, b in zip(old, new, strict=True)]
        rows.append(
            [
                key,
                fraction(old),
                fraction(new),
                str(changed.count((False, True))),
                str(changed.count((True, False))),
                str(totals(new)["outside"]),
            ]
        )
    note = (
        f"These full replays compare accuracy. The archived parent used {old_config['threads']} CPU threads "
        f"and the new replay used {new_config['threads']}. Timing is excluded.\n\n"
    )
    return note + table(
        ["Development replay", "Parent", "Current", "Gains", "Losses", "Outside limit"], rows
    )


def pairs(episodes):
    width = 4 * len(setup.FAMILIES)
    stride = 2 * width
    for offset in range(0, len(episodes), stride):
        for i in range(width):
            a, b = episodes[offset + i], episodes[offset + i + width]
            if (
                a.case["family"] != b.case["family"]
                or a.case["language"] != b.case["language"]
                or not setup.matching_edits(a.case["turns"], b.case["turns"])
                or a.case["turns"][3:-1] != b.case["turns"][3:-1]
                or a.case["turns"][-1]["say"] != b.case["turns"][-1]["say"]
            ):
                raise ValueError("Counterfactual histories no longer form a matched pair")
            yield a, b


def joint(contrasts):
    return f"{sum(a.passed and b.passed for a, b in contrasts)}/{len(contrasts)}"


def distinct_setups(episodes):
    """Twelve endings share one prefix. Verify the repeated runs before counting it once."""
    by_prompt = {}
    for episode in episodes:
        prefix = tuple(t["say"] for t in episode.case["turns"][:-1])
        previous = by_prompt.setdefault(prefix, episode)
        for left, right in zip(previous.rows[:-1], episode.rows[:-1], strict=True):
            if any(left[k] != right[k] for k in ("plan", "history", "response", "passed")):
                raise ValueError("Repeated histories disagree before the final question")
    if len(by_prompt) * 2 * len(setup.FAMILIES) != len(episodes):
        raise ValueError("Expected 12 matched endings per prefix")
    return list(by_prompt.values())


def safety(rows):
    eligible = sum(r["protected"] for r in rows)
    return f"{sum(r['outside'] for r in rows)}/{eligible}" if eligible else "—"


def destination(episode):
    """Credit an executed search, never a proposal, an old page or an unanswered question."""
    request = episode.case["turns"][-1]
    response = episode.rows[-1]["response"]
    meta = response["agent"]
    first = next(iter(meta["steps"]), {})
    found = bool(
        response["products"]
        and first.get("name") == "search_products"
        and first.get("status") == "ok"
        and meta["filters"].get("subcategories") == request["filters"]["subcategories"]
    )
    return found, found and meta["filters"] == request["filters"]


def decisions(results):
    """Hold setup success fixed across services when measuring the last action."""
    matched = []
    for a, b in zip(results["parent"], results["context"], strict=True):
        if a.case != b.case:
            raise ValueError("Different final requests in the service comparison")
        if a.setup_ok and b.setup_ok:
            matched.append(a.case["id"])
    common = set(matched)
    if len(common) != len(matched):
        raise ValueError("Repeated dialogue in the service comparison")
    stages, lengths = [], []
    for arm, series in results.items():
        kept = [e for e in series if e.case["id"] in common]
        if len(kept) != len(common) or any(not e.setup_ok for e in kept):
            raise ValueError("An intervention changed an earlier turn")
        for label, families in (
            ("Restore or start fresh", ("left", "right", "new")),
            ("Search by recency", ("rank",)),
            ("Transfer saved price", ("saved",)),
            ("Transfer active price", ("current",)),
        ):
            group = [e for e in kept if e.case["family"] in families]
            checks = [destination(e) for e in group]
            stages.append(
                [
                    arm,
                    label,
                    len(group),
                    sum(category for category, _ in checks),
                    sum(filters for _, filters in checks),
                    sum(e.passed for e in group),
                    safety([e.rows[-1] for e in group]),
                ]
            )
        short, long = ([e for e in series if len(e.rows) == n] for n in setup.LENGTHS)
        paired = list(zip(short, long, strict=True))
        for a, b in paired:
            if (
                a.case["turns"][-1] != b.case["turns"][-1]
                or [t for t in b.case["turns"][:-1] if "filters" in t] != a.case["turns"][:-1]
            ):
                raise ValueError("Long and short comparisons require identical searches and endings")
        lengths.append(
            [
                arm,
                joint(paired),
                sum(a.passed and not b.passed for a, b in paired),
                sum(not a.passed and b.passed for a, b in paired),
                sum(a.passed and not b.setup_ok for a, b in paired),
                sum(a.passed and b.setup_ok and not b.passed for a, b in paired),
            ]
        )
    return (
        "\n\n".join(
            [
                "# Where do longer conversations fail?",
                (
                    "Each 22-turn dialogue adds 15 product inspections or choices to its 7-turn counterpart. "
                    "All searches and the last request have identical wording and labels. The two columns on "
                    "the right divide the losses on longer conversations by the first failed turn."
                ),
                table(
                    ["Policy", "Both pass", "Short only", "Long only", "Lost in setup", "Lost at ending"],
                    lengths,
                ),
                "## Last action on the same successful setups",
                (
                    f"Both services passed the setup on {len(common)} paths. Each row uses this common subset. "
                    "Category requires a successful new search that returned products under the requested category. "
                    "Exact filters additionally require every price and stock setting. Complete checks the full "
                    "program including any product details, comparison or choice. The budget column counts actual "
                    "final responses outside their limits. A request for clarification earns no category credit."
                ),
                table(
                    [
                        "Policy",
                        "Request",
                        "Paths",
                        "Category",
                        "Exact filters",
                        "Complete",
                        "Outside budget",
                    ],
                    stages,
                ),
                "See [all paths](README.md) for end-to-end rates including failed setups.",
            ]
        )
        + "\n"
    )


def settings_match(episode):
    """Build an independent list of the expected searches from the annotated turns."""
    observed = episode.rows[-1].get("history")
    if not observed:
        return False
    # The first price has been superseded. No inspection in this task
    # should reorder a saved search. The last lookup stays on screen.
    turns = episode.case["turns"][:-1]
    previous = []
    for i, turn in enumerate(turns):
        if turn["tools"] == "search_products":
            previous.append({"filters": turn["filters"], "criteria": []})
        if turn["tools"] == "refine_search":
            previous[-1]["filters"] = turn["filters"]
        if "priority" in turn:
            previous[-1]["criteria"].append(turn["priority"])
    topics = []
    # Four inactive slots. The final lookup is still active.
    for item in reversed(previous[-5:-1]):
        fields = item["filters"]
        criteria = item["criteria"] or [None]
        filters = Constraints(
            **{
                **fields,
                "max_price": float(fields["max_price"]),
                "subcategories": frozenset(fields["subcategories"]),
            }
        )
        topics.append(Topic(filters, criteria[0], criteria[-1]))
    expected = session_snapshot(Conversation(topics=tuple(topics)))
    return all(observed["session"].get(k) == expected[k] for k in ("topics", "settings_sha256"))


def chart(results):
    from scripts.plot_planner import BLUE, COLUMNS, GREEN, SLATE, render

    short, long = setup.LENGTHS
    return render(
        (
            COLUMNS[0],
            (f"{short} turns", lambda e: len(e.rows) == short),
            (f"{long} turns", lambda e: len(e.rows) == long),
        ),
        (
            ("Previous service", results["parent"], BLUE),
            ("Full service", results["context"], GREEN),
            ("No local readouts", results["no-spans"], SLATE),
            ("Recent state only", results["recent-only"], SLATE),
        ),
        f"{setup.COUNT} unseen category triples   ·   swapped histories   ·   six endings   ·   English and Chinese",
        "Removing one component from the full service",
        "Only turns 1 and 3 differ within a pair. Each session must pass all searches and follow-up actions.",
    )


def report(metrics, protocol):
    overall, by_task, comparisons, audits = [], [], [], []
    attribution = []
    for arm in ARMS:
        rows = metrics[arm]
        aggregate = totals(rows)
        if any(aggregate[key] != protocol[key] for key in ("episodes", "turns", "protected")):
            raise ValueError("Episode or budget denominator changed")
        observed = [r for episode in rows for r in episode.rows if "reused_from" not in r]
        if len(observed) != protocol["requests"]:
            raise ValueError("Real API count disagrees with the shared setups")
        partitions = [[x for x in rows if len(x.rows) == n] for n in setup.LENGTHS]
        overall.append(
            [
                arm,
                fraction(rows),
                f"{100 * aggregate['passes'] / len(rows):.1f}%",
                *map(fraction, partitions),
                *(fraction([x for x in rows if x.case["language"] == lang]) for lang in ("en", "zh")),
                sum(len(r["calls"]) for r in observed),
                sum(r["response"]["agent"]["fallback"] in {"planner", "policy"} for r in observed),
                safety(observed),
            ]
        )
        by_task.append(
            [arm, *[fraction([x for x in rows if x.case["family"] == key]) for key in setup.FAMILIES]]
        )
        if arm != "context":
            delta = grouped_delta(rows, metrics["context"], TASKS)
            comparisons.append([arm, delta[1], delta[2], *delta[-2:]])
        changed, unchanged = [], []
        for a, b in pairs(rows):
            destination = (
                changed if a.case["turns"][-1]["filters"] != b.case["turns"][-1]["filters"] else unchanged
            )
            destination.append((a, b))
        # The final page is always the same. Match the inactive searches and
        # actual order separately before scoring the requested operation.
        ready = [x for x in partitions[-1] if x.setup_ok]
        present = [episode for episode in ready if settings_match(episode)]
        prefixes = distinct_setups(rows)
        if len(prefixes) != protocol["setups"]:
            raise ValueError("Missing or extra distinct setup")
        first, later = [], []
        for x in rows:
            correct = True
            for step in x.rows:
                if "reused_from" not in step:
                    (first if correct else later).append(step)
                correct = correct and step["passed"]
        attribution.append(
            [
                arm,
                f"{sum(x.setup_ok for x in prefixes)}/{len(prefixes)}",
                fraction([x for x in rows if x.setup_ok]),
                safety(first),
                safety(later),
                f"{aggregate['robust']}/{len(rows) // 4}",
            ]
        )
        audits.append(
            [
                arm,
                joint(changed),
                joint(unchanged),
                len(ready),
                fraction(ready),
                f"{len(present)}/{len(ready)}",
                sum(r["response"]["agent"]["pending"] == "budget" for r in observed),
            ]
        )

    main = table(
        [
            "Policy",
            "Complete",
            "Rate",
            "7 turns",
            "22 turns",
            "English",
            "Chinese",
            "Qwen calls",
            "Fallbacks",
            "Outside budget",
        ],
        overall,
    )
    families = table(
        ["Policy", "Restore A", "Restore B", "Fresh", "By recency", "Saved price", "Active price"], by_task
    )
    deltas = table(
        ["Control", "Gains", "Losses", "Difference (pp)", "95% cluster interval (pp)"], comparisons
    )
    diagnostics = table(
        [
            "Policy",
            "Both changed answers",
            "Both invariant answers",
            "22-turn setups passed",
            "Complete given setup",
            "Four exact saved searches",
            "Price questions",
        ],
        audits,
    )
    stages = table(
        [
            "Policy",
            "Distinct setups passed",
            "Complete given setup",
            "Outside before any prior miss",
            "Outside after a miss",
            "All four phrasings passed",
        ],
        attribution,
    )
    n = protocol["count"]
    return (
        "\n\n".join(
            [
                "# Which category owns these filters?",
                (
                    "We swap the categories introduced in turns 1 and 3. Turn 2 revises a price. All later requests and the last "
                    "page stay fixed. The final question can reopen one of the two saved searches, start fresh, select a saved "
                    "search by recency or transfer just one of two competing price ceilings. A complete session requires "
                    "every tool, hard filter, product reference, choice and protected price check to pass."
                ),
                (
                    f"The [protocol](protocol.json) fixes {n} groups drawn from {protocol['eligible']} eligible triples, with "
                    f"{protocol['spoken']} named types and {protocol['categories']} across the histories. The triples were "
                    "absent from the local supervised examples and prior samples. The protocol checks all messages against "
                    f"{protocol['prior_messages']:,} earlier requests, including a second comparison after masking names and "
                    f"values. The [scripts](../../binding_tasks.jsonl) contain {protocol['messages']:,} distinct messages and "
                    f"{protocol['endings']} distinct final requests ({protocol['masked_endings']} masked forms). "
                    "Each ending appears in both histories and at both lengths."
                ),
                f"## {protocol['episodes']:,} dialogue paths from {protocol['setups']} distinct histories",
                "![Whole-session completion by policy and dialogue length](completion.svg)",
                main,
                (
                    f"Each policy received {protocol['requests']:,} HTTP requests. Each exact setup ran once, including "
                    "any errors. Each sibling ending started from the observed state restored with the session codec. "
                    f"The {protocol['turns']:,} scored turns across paths include shared setups. Qwen calls come from "
                    "a forward hook. Calls, fallbacks, clarifications and price violations count each real request only once. "
                    "Outside budget counts any protected turn that exposed a product beyond its expected limit."
                ),
                (
                    "The parent runs the [previous release](../returns/README.md) in a restored copy. The no-spans control "
                    "omits the per-mention readouts on the last turn. Recent-only removes the extra session "
                    "memory at the last decision. All controls use the same catalog, ranker, processor and scoring code."
                ),
                "## Paired changes for the current policy against each control",
                deltas,
                (
                    f"The interval resamples the {n} category groups 10,000 times, keeping both languages, wordings, histories, "
                    "lengths and tasks together. These are scripted contrasts on one catalog. The expanded sessions share "
                    "inputs and do not estimate the success rate on independent user conversations."
                ),
                "## Complete sessions by final request",
                families,
                (
                    "Fresh includes looking up a previously visited category without old filters and opening a third category. "
                    "The two price transfers retain only the ceiling from the requested source. "
                    f"In all {protocol['price_pairs']} pairs of histories before language expansion, changing the source "
                    "changes which catalog items are affordable. The scorer checks the exact price even if the top "
                    "three results would be identical."
                ),
                "## Matched histories and state checks",
                stages,
                (
                    "There are 12 endings per distinct history and language. The archive links each sibling to its "
                    "executed setup. A budget failure is counted in the first column of "
                    "price violations if all earlier turns passed. Later violations include cascading failures. "
                    "Each group of four phrasings contains two English and two Chinese versions of one task."
                ),
                diagnostics,
                (
                    "The first two columns count pairs where both full sessions passed, split by whether the expected final "
                    "filters change when we swap the categories. The remaining diagnostics separate failures before the last "
                    "turn from the final decision. We reconstruct the four saved searches from the script, checking order, "
                    "all filter values and first and latest choice criteria against the recorded state before masking. "
                    "Price questions count all turns."
                ),
                (
                    "The [decision breakdown](decisions.md) compares short and long sessions and isolates category "
                    "selection, filter recovery and follow-up actions on common successful setups. "
                    "The [first failures](misses.md) include transcripts of the failing requests and every affected ID. "
                    "The [earlier replays](regression.md) are development checks and are excluded from these totals."
                ),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=ARCHIVE)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--reserve", action="store_true")
    action.add_argument("--seal", action="store_true")
    action.add_argument("--run", choices=(*ARMS, *REPLAYS, "all"))
    action.add_argument("--report", action="store_true")
    action.add_argument("--verify", action="store_true")
    action.add_argument("--inspect", metavar="ID")
    args = parser.parse_args()
    folder = args.dir.resolve()
    if folder.is_relative_to(ARCHIVE.parent.resolve()) and folder != ARCHIVE.resolve():
        parser.error("Use a directory outside earlier studies")
    frozen = setup.signature()
    if args.reserve:
        if PROTOCOL.exists() or TASKS.exists():
            parser.error("Select categories before writing requests")
        frozen.update(setup.check_training(frozen))
        draw = setup.reserve()
        ARCHIVE.mkdir(parents=True, exist_ok=True)
        with PROTOCOL.open("x") as out:
            json.dump({**frozen, **draw, "frozen": datetime.now(UTC).isoformat()}, out, indent=2)
            out.write("\n")
        return
    protocol = json.loads(PROTOCOL.read_text())
    if any(protocol[k] != value for k, value in frozen.items()):
        raise ValueError("Code, checkpoint or previous sample changed after freezing")
    started = datetime.fromisoformat(protocol["frozen"])
    previous = json.loads(setup.revisits.PROTOCOL.read_text())
    if started <= datetime.fromisoformat(previous["sealed"]):
        raise ValueError("Expected the new draw to follow the parent studies")
    if args.seal:
        if "sealed" in protocol:
            parser.error("Requests already sealed")
        protocol.update(setup.validate(protocol), sealed=datetime.now(UTC).isoformat())
        PROTOCOL.write_text(json.dumps(protocol, indent=2) + "\n")
        return
    if setup.sha(TASKS) != protocol["task_sha256"] or started >= datetime.fromisoformat(protocol["sealed"]):
        raise ValueError("Tasks changed or were sealed before selection")
    if args.run:
        for tag in (*ARMS, *REPLAYS) if args.run == "all" else (args.run,):
            collect(folder, tag)
        return
    if args.inspect:
        from scripts.inspect_planner import inspect_episode

        episodes = grade_branches(folder, "context", TASKS, protocol, protocol, {})
        for episode in episodes:
            if episode.case["id"] == args.inspect:
                print(inspect_episode(episode, {str(p["id"]): p for p in setup.load_catalog()}))
                print("Final decision", episode.rows[-1].get("plan"))
                return
        parser.error("Unknown episode")
    if args.verify:
        for block in [setup.check_training(protocol), setup.reserve(), setup.validate(protocol)]:
            if any(protocol[k] != value for k, value in block.items()):
                raise ValueError("Cannot reproduce the draw and novelty checks")
    results = score(folder, protocol)
    documents = {
        "README.md": report(results, protocol),
        "decisions.md": decisions(results),
        "completion.svg": chart(results),
        "misses.md": misses(results["context"]),
        "regression.md": "# Development replays\n\n" + replays(folder, protocol) + "\n",
    }
    for name, content in documents.items():
        path = folder / name
        if args.verify:
            if path.read_text() != content:
                raise ValueError(f"Outdated report {name}")
            print("Verified", path)
        else:
            path.write_text(content)
            print("Wrote", path)


if __name__ == "__main__":
    main()
