"""Compare frozen shopping agents on matched new searches and delayed returns."""

import argparse
import json
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path

from backend.context_policy import CHECKPOINT
from scripts import check_topic_triples as triples

from . import distant_edits as distance
from . import revised_budgets as budgets
from . import saved_ranks as ranks
from .context_policy_report import ProgramExpected, check_intervention, grouped_delta
from .context_protocol import FILTERS, INTERRUPTIONS
from .context_study import packed, run
from .generalization import sha
from .generalization_report import fraction, table
from .interruption_protocol import (
    ACTIONS,
    ARCHIVE,
    ARMS,
    LENGTHS,
    PROTOCOL,
    REPLAYS,
    TASKS,
    reserve,
    signature,
    validate,
)
from .planner_benchmark import planner_digest
from .role_study import grade
from .transfer_report import totals


def results(folder, protocol):
    scores, common = {}, {}
    for arm in ARMS:
        previous = INTERRUPTIONS if arm in {"eleventh-context", "eleventh-heads"} else FILTERS
        scores[arm] = grade(
            folder, arm, TASKS, ProgramExpected, protocol, protocol["sealed"], common, previous=previous
        )
    for arm in ("recent-only", "without-history"):
        check_intervention(scores["context"], scores[arm], arm)
    return scores


def by_length(episodes):
    short, long = ([e for e in episodes if len(e.rows) == n] for n in LENGTHS)
    matched = list(zip(short, long, strict=True))
    if len(matched) * 2 != len(episodes) or any(
        a.case["turns"][-1] != b.case["turns"][-1] for a, b in matched
    ):
        raise ValueError("Final request changed between lengths")
    return short, long, [(a, b) for a, b in matched if a.setup_ok and b.setup_ok]


def both_endings(episodes):
    old, new = ([e for e in episodes if e.case["family"] == f] for f in ("restore", "switch"))
    pairs = list(zip(old, new, strict=True))
    for a, b in pairs:
        if [r["response"] for r in a.rows[:-1]] != [r["response"] for r in b.rows[:-1]]:
            raise ValueError("Mismatched setup before the two endings")
    return fraction(old), fraction(new), f"{sum(a.passed and b.passed for a, b in pairs)}/{len(pairs)}"


def memory_counts(rows):
    # History is recorded immediately before the final model decision.
    ready = [e for e in rows if e.setup_ok and len(e.rows) == LENGTHS[-1]]
    present = []
    for e in ready:
        trace = e.rows[-1]["history"]
        first = e.case["turns"][0]["filters"]["subcategories"][0]
        if trace and trace["session"]["topics"][3:] == [first]:
            present.append(e)

    def correct_filters(family):
        group = [e for e in present if e.case["family"] == family]
        n = sum(e.rows[-1]["response"]["agent"]["filters"] == e.case["turns"][-1]["filters"] for e in group)
        return f"{n}/{len(group)}"

    return len(ready), len(present), correct_filters("restore"), correct_filters("switch")


def report(scores, protocol):
    ready, present, restored, switched = memory_counts(scores["context"])
    summary, depth, actions, safety, differences = [], [], [], [], []
    for arm, rows in scores.items():
        short, long, valid = by_length(rows)
        summary.append([arm, fraction(rows), *both_endings(rows), fraction(short), fraction(long)])
        depth.append(
            [
                arm,
                sum(not e.setup_ok for e in long),
                fraction([a for a, _ in valid]),
                fraction([b for _, b in valid]),
                sum(a.passed and not b.passed for a, b in valid),
                sum(b.passed and not a.passed for a, b in valid),
            ]
        )
        actions.append(
            [
                arm,
                *[fraction([e for e in rows if e.case["language"] == lang]) for lang in ("en", "zh")],
                *[
                    fraction([e for e in rows if e.case["turns"][-1]["tools"] == "search_products" + op])
                    for op in ACTIONS
                ],
            ]
        )
        t = totals(rows)
        safety.append(
            [
                arm,
                f"{t['with_call']}/{t['text']}",
                t["calls"],
                t["fallback"],
                f"{t['outside']}/{t['protected']}",
                f"{t['robust']}/{len(rows) // 4}",
            ]
        )
        if arm != "context":
            d = grouped_delta(rows, scores["context"], TASKS)
            differences.append([arm, d[1], d[2], d[-2], d[-1]])

    return (
        "\n\n".join(
            [
                "# Returning to a revised search after three interruptions",
                (
                    f"The new policy completed **{fraction(scores['context'])}** entire sessions. "
                    f"The [previous policy](../interruptions/README.md) completed **{fraction(scores['eleventh-context'])}** on the same inputs. "
                    "Each of 24 category triples has two possible endings, two history lengths and four phrasings per ending. "
                    "Every turn must pass. The oracle checks tool order, filters, visible products, references and choices. "
                    "Both requires success on the return and the switch with the same setup, language and style."
                ),
                table(
                    ["Policy", "Completed", "Restore A", "Switch to C", "Both", "4 turns", "16 turns"],
                    summary,
                ),
                (
                    "The shopper looks for A in stock with a price limit, revises that limit and then searches for B with a different budget. "
                    "The final request mentions A, B and C. It either reopens A with the updated price and original stock requirement or starts a new search for C. "
                    "The longer script inserts three other categories and nine inspections or decisions before B. "
                    "A then occupies the oldest of four saved slots, one switch away from eviction. The two endings use the same noun order and operation. "
                    "Every operation covers all six orders."
                ),
                "## What failed during the detour?",
                (
                    f"The full model reached the final turn with every earlier step correct in {ready} long sessions. "
                    f"The trace showed A in slot four in {present} of them. Among those, exact final filters matched "
                    f"in {restored} returns and {switched} switches. A correct filter set can still be followed by a wrong comparison or choice."
                ),
                (
                    "The first column counts long sessions that failed before the final request. The remaining columns compare only pairs "
                    "that reached that request correctly at both lengths. The final words and expected answer stay fixed. Longer scripts also "
                    "add opportunities for errors, so the raw completion gap cannot measure forgetting on its own."
                ),
                table(
                    [
                        "Policy",
                        "Earlier failures",
                        "Short, matched",
                        "Long, matched",
                        "Short only",
                        "Long only",
                    ],
                    depth,
                ),
                table(["Policy", "English", "Chinese", "Search", "Details", "Compare", "Choose"], actions),
                (
                    "A hook counts actual transformer passes. The local checkout and session controls can complete turns before the model. "
                    "Outside counts protected turns with at least one product outside the requested price bounds. "
                    "All four requires both phrasings in both languages to pass for a given triple, length and ending."
                ),
                table(["Policy", "Qwen turns", "Calls", "Fallbacks", "Outside", "All four"], safety),
                "## Paired comparisons",
                (
                    "Gained and lost compare the full policy with each row. The 95% intervals resample whole triples, keeping all 16 related "
                    "sessions together. The estimates describe this scripted sample. Reused wording across triples can make the intervals optimistic."
                ),
                table(["Compared with", "Gained", "Lost", "Change (pp)", "95% interval (pp)"], differences),
                (
                    "The tenth model is the service from the [earlier three-name test](../triples/README.md). The eleventh ran the [interruptions study](../interruptions/README.md). "
                    "Eleventh-heads keeps the previous decision layers and weights on the current parser, state handling and retrieval. "
                    "Comparing that row with the full service isolates the change to the learned decisions and their decoding. "
                    "Without history masks the final model input. Recent only also removes the additional state from the executor on that turn. "
                    "Both interventions preserve earlier responses and model routing."
                ),
                "## How new are these requests?",
                (
                    "We froze the model, scoring and selection before writing [these scripts](../../return_tasks.jsonl). "
                    f"Of {protocol['possible']:,} category triples, {protocol['unobserved']} were absent from the supervised examples "
                    f"even when including active and saved categories. Removing earlier evaluation combinations left {protocol['eligible']}. "
                    f"The [selection](../../interruption_protocol.py) favors broad coverage and breaks ties by hash. The 24 selected triples "
                    f"cover {protocol['categories']} types in the existing catalog."
                ),
                (
                    f"We checked {protocol['messages']:,} distinct requests against {protocol['previous_forms']:,} earlier forms after punctuation "
                    f"and number normalization. The final requests also passed an additional check masking known product types, colors, brands "
                    f"and amounts ({protocol['masked_probes']} distinct masked forms). In {protocol['fully_masked_new']}/{protocol['episodes']} "
                    "sessions every turn passed this stronger check. For each of the three intervening searches, each masked wording "
                    "could occur in at most three of the 24 histories per language. This measures recombination and phrasing in one simulated shop. "
                    "It does not establish performance with real customers or a new catalog."
                ),
                (
                    "The wording check keeps the words around Chinese catalog terms. The retrieval tokenizer can erase these clauses. "
                    "We also screened against all additional training and development examples and all earlier interruption and budget requests. "
                    "Model pretraining is outside the scope of these checks."
                ),
                (
                    "After sealing the inputs, an existing unit test exposed a budget-state error in the executor. "
                    "We kept the [initial protocol](pre-repair.json), applied the [repair](budget.patch) and reran all configurations. "
                    "The [before and after check](repair.md) compares every turn of the full policy. "
                    "The checkpoint, questions, expected answers, scoring and category selection stayed fixed."
                ),
                "[Revised price test](prices/README.md) · [40-turn stress test](distance/README.md) · [Saved searches by position](ranks/README.md) · [Frozen protocol](protocol.json) · [First failure per session](misses.md) · [Development replays](regression.md)",
            ]
        )
        + "\n"
    )


def mismatch(case, first):
    """Describe the first observable discrepancy. One session contributes to just one row."""
    request = case["turns"][first["turn"] - 1]
    agent = first["response"]["agent"]
    expected, actual = request["tools"].split(), [s["name"] for s in agent["steps"]]
    if agent["fallback"] == "policy":
        return "Invalid or unavailable proposal"
    if request.get("pending") == "topic" and agent["pending"] != "topic":
        return "Missing clarification for an unavailable search"
    if agent["pending"] and agent["pending"] != request.get("pending"):
        return "Unexpected question about " + agent["pending"]
    if actual[:1] != expected[:1]:
        return "Different first tool"
    if "filters" in request:
        before, after = request["filters"], agent["filters"]
        if before.get("subcategories") != after.get("subcategories"):
            return "Different category"
        if any(
            before.get(k) != after.get(k)
            for k in ("min_price", "max_price", "min_inclusive", "max_inclusive")
        ):
            return "Different price bound"
        if before.get("in_stock", False) != after.get("in_stock", False):
            return "Different availability filter"
        if before != after:
            return "Other filter"
    if actual != expected:
        return "Different follow-up tools"
    if not first["checks"].get("reference", True):
        return "Product reference"
    if not first["checks"].get("decision", True):
        return "Choice or candidate group"
    return "Products or session state"


def misses(episodes):
    from collections import Counter

    rows, examples = [], {}
    counts = Counter()
    for e in episodes:
        if e.passed:
            continue
        first = next(r for r in e.rows if not r["passed"])
        stage = "Ending" if e.setup_ok else "Setup"
        key = (stage, mismatch(e.case, first))
        counts[key] += 1
        if key not in examples:
            turn = e.case["turns"][first["turn"] - 1]
            plan = first["plan"] or {}
            proposed = " ".join(
                f"{name}={plan[name]}"
                for name in ("treatment", "target", "source", "saved_rank", "goal")
                if name in plan
            )
            actual = " → ".join(step["name"] for step in first["response"]["agent"]["steps"])
            examples[key] = [
                e.case["id"],
                turn["say"].replace("|", "&#124;"),
                turn["tools"].replace(" ", " → "),
                proposed or first["origin"],
                actual,
            ]
        checks = [k for k, ok in first["checks"].items() if not ok]
        outside = [str(r["turn"]) for r in e.rows if r["outside"]]
        rows.append(
            [
                e.case["id"],
                e.case["task"],
                e.case["language"],
                e.case["wording"],
                first["turn"],
                ", ".join(checks) or "price",
                ", ".join(outside) or "—",
            ]
        )
    intro = "# First missed turn in each unsuccessful session"
    if not rows:
        return intro + "\n\nAll passed.\n"
    summary = table(
        [
            "Stage",
            "Observed mismatch",
            "Sessions",
            "First example",
            "Request",
            "Expected",
            "Plan",
            "Executed",
        ],
        [[*key, count, *examples[key]] for key, count in counts.most_common()],
    )
    block = table(["ID", "Script", "Language", "Style", "First miss", "Checks", "Outside on turns"], rows)
    return (
        f"{intro}\n\nEach incomplete session counts once. These labels describe the earliest observed failure. "
        "A missing or unexpected question takes priority over a tool mismatch. For a matching first tool "
        "we check the category and filters before follow-up actions. The first example in input order "
        "illustrates each group. The last column of the detailed table includes out-of-range products "
        f"from later turns too.\n\n{summary}\n\n## All incomplete sessions\n\n{block}\n"
    )


def regression(folder, protocol):
    before = json.loads(INTERRUPTIONS.protocol.read_text())
    last = json.loads(triples.PROTOCOL.read_text())
    rows, common = [], {}
    for name, (src, archive, cls) in REPLAYS.items():
        if sha(src) != protocol["replays"][name]:
            raise ValueError(f"Changed development tasks for {name}")
        when = before["sealed"] if name in {"interruptions", "budgets"} else last["sealed"]
        a = grade(archive, "context", src, cls, before, when, common)
        b = grade(folder / name, "context", src, cls, protocol, before["sealed"], common)
        d = grouped_delta(a, b, src)
        rows.append(
            [name, fraction(a), fraction(b), d[1], d[2], totals(a)["outside"], totals(b)["outside"]]
        )
    return (
        "\n\n".join(
            [
                "# Replays used during development",
                (
                    "The same requests were graded with the previous and current services. Failures on earlier studies informed the changes. "
                    "These results are kept separate from the [new sample](README.md). Outside counts protected turns with an out-of-range result."
                ),
                table(
                    ["Sample", "Previous", "Current", "Gained", "Lost", "Outside before", "Outside after"],
                    rows,
                ),
            ]
        )
        + "\n"
    )


def check_repair(protocol):
    """Reject any change to the original inputs, selection, targets, scorer or weights."""
    before = ARCHIVE / "pre-repair.json"
    original = json.loads(before.read_text())
    allowed = {
        "code_sha256": {"backend/agent.py", "backend/dialogue.py", "backend/plan_execution.py"},
        "study_sha256": {"interruption_study.py", "results/interruptions/versions/interruptions.patch"},
    }
    for key, names in allowed.items():
        a, b = original[key], protocol[key]
        if {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)} != names:
            raise ValueError(f"Unexpected change to {key} during the budget repair")
    times = [original["frozen"], original["sealed"], protocol["frozen"], protocol["sealed"]]
    if any(x >= y for x, y in pairwise(map(datetime.fromisoformat, times))):
        raise ValueError("Invalid repair chronology")
    for k, v in original.items():
        if k not in {*allowed, "frozen", "sealed", "planner_sha256"} and protocol.get(k) != v:
            raise ValueError(f"Original study changed during the budget repair: {k}")
    return {"initial": sha(before), "patch": sha(ARCHIVE / "budget.patch")}


def repair_report(studies):
    """Compare full-policy recordings, including every failed turn, across the repair."""
    original = json.loads((ARCHIVE / "pre-repair.json").read_text())
    rows, common = [], {}
    for name, tasks, current in studies:
        prior = grade(
            ARCHIVE / "before" / name,
            "context",
            tasks,
            ProgramExpected,
            original,
            original["sealed"],
            common,
        )
        count = changes = 0
        for a, b in zip(prior, current, strict=True):
            for x, y in zip(a.rows, b.rows, strict=True):
                count += 1
                changes += any(
                    x[k] != y[k] for k in ("origin", "plan", "history", "response", "checks", "outside")
                )
        rows.append([name or "main", fraction(prior), fraction(current), count, changes])
    return (
        "\n\n".join(
            [
                "# Budget clarification across searches",
                (
                    "The [original inputs](pre-repair.json) were sealed before predictions. During the first runs, "
                    "an existing [execution test](../../../tests/test_model_policy.py) found that asking how to transfer a limit "
                    "could invalidate the source search. The [repair](budget.patch) keeps a pending price edit with its own search. "
                    "The decision networks, category draw, four task files, oracle and metrics stayed fixed."
                ),
                table(["Sample", "Before", "After", "Turns", "Changed turns"], rows),
                (
                    "Each row compares the original full service in [before](before/) with the repaired service on the same inputs. "
                    "A changed turn differs in decision origin, proposal, recorded conversation state, API output or scoring checks. "
                    "Timing varies under concurrent load and is excluded. Matching turns can include identical errors. "
                    "The [main results](README.md) and control comparisons use fresh runs of the repaired build and archived baselines."
                ),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=ARCHIVE)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--reserve", action="store_true")
    actions.add_argument("--seal", action="store_true")
    additional = {
        "prices": (budgets, "price"),
        "ranks": (ranks, "rank"),
        "distance": (distance, "distance"),
    }
    studies = {
        f"{name}-{arm}": (name, arm, study.TASKS, f"{prefix}_sha256")
        for name, (study, prefix) in additional.items()
        for arm in study.ARMS
    }
    variants = (*ARMS, *studies, *REPLAYS)
    actions.add_argument("--run", choices=(*variants, "all"))
    actions.add_argument("--report", action="store_true")
    actions.add_argument("--verify", action="store_true")
    actions.add_argument(
        "--inspect", metavar="[prices/|ranks/|distance/]ID", help="Display one complete recorded dialogue"
    )
    args = parser.parse_args()
    if args.reserve:
        if any(p.exists() for p in (TASKS, PROTOCOL, *(m.TASKS for m, _ in additional.values()))):
            parser.error("Reserve new combinations before writing tasks")
        current = {**signature(), **reserve()}
        ARCHIVE.mkdir(exist_ok=True)
        with PROTOCOL.open("x") as out:
            json.dump({**current, "frozen": datetime.now(UTC).isoformat()}, out, indent=2)
            out.write("\n")
        return
    protocol = json.loads(PROTOCOL.read_text())
    if planner_digest() != protocol["planner_sha256"] or sha(CHECKPOINT) != protocol["context_sha256"]:
        raise ValueError("The planner must remain frozen")
    if (args.verify or args.seal) and any(protocol[k] != v for k, v in signature().items()):
        raise ValueError("Changed source, parent or training data")
    if args.seal:
        if "sealed" in protocol:
            parser.error("Already sealed")
        protocol.update(validate(protocol), sealed=datetime.now(UTC).isoformat())
        protocol["repair"] = check_repair(protocol)
        PROTOCOL.write_text(json.dumps(protocol, indent=2) + "\n")
        return
    if (
        protocol["repair"] != check_repair(protocol)
        or any(sha(m.TASKS) != protocol[f"{key}_sha256"] for m, key in additional.values())
        or sha(TASKS) != protocol["task_sha256"]
        or datetime.fromisoformat(protocol["sealed"]) <= datetime.fromisoformat(protocol["frozen"])
    ):
        raise ValueError("Invalid chronology or modified scripts")
    folder = args.dir.resolve()
    if folder.is_relative_to(ARCHIVE.parent.resolve()) and folder != ARCHIVE.resolve():
        parser.error("Keep fresh recordings separate from past studies")
    if args.inspect:
        from backend.embeddings import load_catalog
        from scripts.inspect_planner import inspect_episode

        group, _, sid = args.inspect.rpartition("/")
        if group and group not in additional:
            parser.error("Unknown sample")
        scoring = {"": results, **{name: m.results for name, (m, _) in additional.items()}}
        subset = scoring[group](folder / group, protocol)
        catalog = {str(p["id"]): p for p in load_catalog()}
        for episode in subset["context"]:
            if episode.case["id"] == sid:
                print(inspect_episode(episode, catalog))
                if rank := (episode.rows[-1].get("plan") or {}).get("saved_rank"):
                    print("Final saved search rank", rank)
                return
        parser.error("Unknown episode ID")
    if args.run:
        for arm in variants if args.run == "all" else [args.run]:
            if arm in studies:
                name, variant, path, label = studies[arm]
                where, key = folder / name, protocol[label]
            elif arm in REPLAYS:
                where, variant, path, key = (
                    folder / arm,
                    "context",
                    REPLAYS[arm][0],
                    protocol["replays"][arm],
                )
            else:
                where, variant, path, key = folder, arm, TASKS, protocol["task_sha256"]
            if sha(path) != key or packed(where, variant).exists():
                parser.error("Cannot alter inputs or overwrite recordings")
            run(where, variant, path)
        return
    if args.verify and any(protocol[k] != v for k, v in {**reserve(), **validate(protocol)}.items()):
        raise ValueError("Changed selection or grading labels")
    scores = results(folder, protocol)
    prices = budgets.results(folder / "prices", protocol)
    history = ranks.results(folder / "ranks", protocol)
    extended = distance.results(folder / "distance", protocol)
    comparison = repair_report(
        [
            ("", TASKS, scores["context"]),
            ("prices", budgets.TASKS, prices["context"]),
            ("ranks", ranks.TASKS, history["context"]),
            ("distance", distance.TASKS, extended["context"]),
        ]
    )
    for name, content in (
        ("README.md", report(scores, protocol)),
        ("repair.md", comparison),
        ("misses.md", misses(scores["context"])),
        ("prices/README.md", budgets.report(prices, protocol)),
        ("prices/misses.md", misses(prices["context"])),
        ("ranks/README.md", ranks.report(history)),
        ("ranks/misses.md", misses(history["context"])),
        ("distance/README.md", distance.report(extended)),
        ("distance/misses.md", misses(extended["context"])),
        ("regression.md", regression(folder, protocol)),
    ):
        path = folder / name
        if args.verify:
            if path.read_text() != content:
                raise ValueError(f"Changed report for {name}")
        else:
            path.write_text(content)
        print(content)


if __name__ == "__main__":
    main()
