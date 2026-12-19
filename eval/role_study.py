"""New, paired three-category test and separate replays of the retention study."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from backend.context_policy import CHECKPOINT
from backend.embeddings import load_catalog

from .context_policy_report import (
    ProgramExpected,
    check_intervention,
    contrasts,
    grouped_delta,
)
from .context_protocol import (
    RETENTION,
    ROUTING_TASKS,
    SOURCE,
    STUDIES,
    SUITES,
    normalized,
    prior_inputs,
    signatures,
    validate_three_types,
)
from .context_study import packed, read, run
from .dataset import load_queries
from .generalization import expand, sha
from .generalization_report import fraction, table
from .retention_examples import COMMON
from .role_examples import relation_batches
from .topic_routing import RoutingExpected
from .train_context import digest
from .transfer_report import replay

TASKS = SOURCE / "role_contrasts.jsonl"
SOURCES = SOURCE / "role_sources.jsonl"
ARCHIVE = SOURCE / "results" / "roles"
PROTOCOL = ARCHIVE / "protocol.json"
ARMS = ("eighth-context", "eighth-heads", "context", "without-history")
REPLAYS = {
    "main": (RETENTION.tasks, ProgramExpected),
    "pairs": (SOURCE / "retention_pairs.jsonl", ProgramExpected),
    "routing": (RETENTION.routing, RoutingExpected),
}
NAMES = {
    "eighth-context": "Retention",
    "eighth-heads": "New validator, earlier heads",
    "context": "Validator + learned roles",
    "without-history": "Final model input without history",
}


def version(*, training=relation_batches):
    values = signatures(RETENTION)
    batches = list(training())
    count = sum(len(batch) for _, batch in batches)
    with np.load(CHECKPOINT, allow_pickle=False) as weights:
        key = digest(batches)
        if weights["roles.training_sha256"].item() != key or weights["roles.examples"].item() != count:
            raise ValueError("Category role training data do not match the model")
    for path in (
        Path(__file__),
        SOURCE / "role_examples.py",
        RETENTION.archive / "versions/retention.patch",
        RETENTION.archive / "versions/context_policy.npz",
    ):
        values["study_sha256"][str(path.relative_to(SOURCE))] = sha(path)
    return {
        **values,
        "role_examples": count,
        "role_training_sha256": key,
        "arms": list(ARMS),
        "routing_pairs": 24,
        "source_pairs": 12,
        "retention_protocol": sha(RETENTION.protocol),
        "replays": {key: sha(src) for key, (src, _) in REPLAYS.items()},
    }


def validate_sources(prior, ids):
    """A single named type competes with a different, more recent budget."""
    from .policy_examples import catalog
    from .transfer_protocol import canonical, validate_tasks

    rows = load_queries(SOURCES)
    if (
        len(rows) != 24
        or len({t["id"] for t in rows} - ids) != len(rows)
        or len({t["contrast"] for t in rows}) != 12
    ):
        raise ValueError("Expected twelve new source contrasts")
    for group in (rows[::2], rows[1::2]):
        validate_tasks(group, expanded=True)
    labels = {k: {"en": en, "zh": zh} for k, en, zh, *_ in catalog()}
    seen = set()
    sizes = []
    for current, saved in zip(rows[::2], rows[1::2], strict=True):
        setup = saved["setup"]
        first = setup[0]["filters"]
        active = next(t["filters"] for t in reversed(setup) if "filters" in t)
        (target,) = first["subcategories"]
        if (
            current["contrast"] != saved["contrast"]
            or current["setup"] != setup
            or target in active["subcategories"]
            or first["max_price"] == active["max_price"]
            or len(setup) not in (2, 5, 12)
        ):
            raise ValueError("Expected two competing budgets with identical setups")
        sizes.append((len(setup), first["max_price"] < active["max_price"]))
        for side, name, source in ((current, "current", active), (saved, "saved", first)):
            wanted = {k: v for k, v in source.items() if k.startswith(("min_", "max_"))}
            probe = side["probe"]
            if (
                side["family"] != name
                or probe["filters"] != {"subcategories": [target], **wanted}
                or probe["tools"] != "search_products"
                or probe["protect"] != wanted
            ):
                raise ValueError("Expected a single transfer of the indicated budget")
        for language in ("en", "zh"):
            probes = [*current["probe"][language], *saved["probe"][language]]
            if not all(canonical(labels[target][language]) in canonical(s) for s in probes):
                raise ValueError(f"Expected an explicit target in {saved['id']}")
            for words in [*(t[language] for t in setup), *probes]:
                key = normalized(words)
                if key in seen or key in prior:
                    raise ValueError(f"Repeated source utterance: {words}")
                seen.add(key)
    if any(sizes.count((n, lower)) != 2 for n in (2, 5, 12) for lower in (True, False)):
        raise ValueError("Unbalanced history lengths or price order")
    return {
        "source_sha256": sha(SOURCES),
        "source_messages": len(seen),
        "source_turns": sum(len(c["turns"]) for c in expand(rows)),
    }


def validate():
    """Use canonical names and catalog rows. Never call the planner to select prompts."""
    words, _ = prior_inputs()
    ids = set()
    for name in ("context_development", "topics_development"):
        words.update(json.loads((SOURCE / f"{name}.json").read_text()))
    for source in (
        *(path for path, *_ in SUITES.values()),
        *(study.tasks for study in STUDIES),
        ROUTING_TASKS,
        RETENTION.routing,
        REPLAYS["pairs"][0],
    ):
        tasks = load_queries(source)
        ids.update(t["id"] for t in tasks)
        words.update(t["say"] for c in expand(tasks) for t in c["turns"] if "say" in t)
    words.update(r.message for _, rows in RETENTION.batches() for r, _ in rows)
    words.update(r.message for _, rows in relation_batches() for r, _ in rows)
    prior = {normalized(w) for w in words}
    result = validate_three_types(prior, ids, source=TASKS, extended=True)
    tasks = load_queries(TASKS)
    triples = [set(t["probe"]["items"]) for t in tasks[1::2]]
    if any(names <= COMMON for names in triples):
        raise ValueError("Each triple must include a type outside the role curriculum")
    return {
        **result,
        **validate_sources(
            prior | {normalized(t["say"]) for c in expand(tasks) for t in c["turns"]},
            ids | {t["id"] for t in tasks},
        ),
        "prior_templates": len(prior),
        "outside_role_curriculum": sum(not names & COMMON for names in triples),
        "planned_turns": sum(len(case["turns"]) for case in expand(tasks)),
    }


def grade(directory, arm, source, expected, reference, frozen, common, *, previous=RETENTION):
    meta, *rows = read(directory, arm)
    old = json.loads(previous.protocol.read_text())
    baseline = arm.endswith("-context")
    planner = old if baseline else reference
    if (
        meta["arm"] != "qwen"
        or meta["variant"] != arm
        or meta["task_sha256"] != sha(source)
        or meta["planner_sha256"] != planner["planner_sha256"]
        or meta["study_sha256"] != reference["study_sha256"]["context_study.py"]
        or datetime.fromisoformat(meta["started"]) <= datetime.fromisoformat(frozen)
    ):
        raise ValueError(f"Changed task, planner or start time for {arm}")
    if not baseline:
        adapter = old if arm.endswith("-heads") else reference
        if meta["context_sha256"] != adapter["context_sha256"]:
            raise ValueError(f"Unexpected readout in {arm}")
    for key in (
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
        if meta[key] != common.setdefault(key, reference.get(key, meta[key])):
            raise ValueError(f"Inconsistent {key} for {arm}")
    catalog = {str(p["id"]): p for p in load_catalog()}
    return replay("qwen", expand(load_queries(source)), rows, catalog, expectation=expected)


def report(path, reference):
    common = {}
    metrics = {}
    summary, breakdown = [], []
    for arm in ARMS:
        episodes = grade(path, arm, TASKS, RoutingExpected, reference, reference["sealed"], common)
        metrics[arm] = episodes
        pairs = contrasts(episodes, TASKS)
        for a, b in pairs:
            if [r["response"] for r in a.rows[:-1]] != [r["response"] for r in b.rows[:-1]]:
                raise ValueError("The two endings must start from the same setup")
        summary.append(
            [
                NAMES[arm],
                fraction(episodes),
                *[
                    fraction([e for e in episodes if e.case["family"] == k])
                    for k in ("first", "middle", "last", "bundle")
                ],
                f"{sum(a.passed and b.passed for a, b in pairs)}/{len(pairs)}",
            ]
        )
        breakdown.append(
            [
                NAMES[arm],
                *[fraction([e for e in episodes if len(e.rows) == k]) for k in (2, 3, 6, 13)],
                *[fraction([e for e in episodes if e.case["language"] == k]) for k in ("en", "zh")],
                str(sum(bool(r["calls"]) for e in episodes for r in e.rows)),
                str(sum(bool(r["outside"]) for e in episodes for r in e.rows)),
            ]
        )
    check_intervention(metrics["context"], metrics["without-history"], "without-history")
    effects = []
    for arm in ("eighth-context", "eighth-heads"):
        change = grouped_delta(metrics[arm], metrics["context"], TASKS)
        effects.append([NAMES[arm], str(change[1]), str(change[2]), change[-2], change[-1]])
    fails = [
        [
            e.case["task"],
            e.case["language"],
            e.case["wording"],
            next(str(r["turn"]) for r in e.rows if not r["passed"]),
            " ".join(step["name"] for step in e.rows[-1]["response"]["agent"]["steps"]),
        ]
        for e in metrics["context"]
        if not e.passed
    ]
    return (
        "\n\n".join(
            [
                "# Choosing among three categories",
                (
                    "We froze the service and scoring code before writing 24 pairs of bilingual conversations. "
                    "Each pair has two endings in the same mention order. One asks for a single category, "
                    "the other for all three with a total cap. Each ending has two wordings per language. "
                    "A pass requires every setup turn and the exact tools, filters and catalog checks. "
                    "We also check basket order, stock and total cost. Both means both endings pass "
                    "for the same language and wording."
                ),
                table(["Arm", "All", "First", "Middle", "Last", "Basket", "Both"], summary),
                (
                    "The 2- and 6-turn sessions request a new category. The 3- and 13-turn sessions "
                    "reopen a filtered search from turn one. Each length and target position has both a "
                    "named and an unrelated active category. Length and type of request are linked in this design."
                ),
                table(
                    [
                        "Arm",
                        "2 turns",
                        "3 turns",
                        "6 turns",
                        "13 turns",
                        "EN",
                        "ZH",
                        "Turns with Qwen",
                        "Out of bounds",
                    ],
                    breakdown,
                ),
                (
                    "The parser-only arm keeps the earlier Qwen readout. The last row removes history from "
                    "the model input on the final turn only. The executor still has the session. "
                    "Changes below compare the full new service with each baseline. The 95% interval "
                    "resamples 24 independent sets of eight linked sessions, retaining both endings."
                ),
                table(["Baseline", "Gained", "Lost", "Change (pp)", "95% interval (pp)"], effects),
                (
                    f"After digit masking and normalization, {reference['routing_messages']:,} unique utterances "
                    f"were checked against {reference['prior_templates']:,} earlier and training forms. "
                    f"In {reference['outside_role_curriculum']}/24 pairs, all three categories are absent from "
                    "the additional position training. All category names exist in the service catalog. "
                    "This is a focused test following the [first three-type study](../retention/routing.md). "
                    "The [earlier samples](regression.md) are replays. See the separate [budget source test](sources.md)."
                ),
                "## Misses on the full service",
                table(["Task", "Language", "Wording", "First miss", "Final actions"], fails)
                if fails
                else "All sessions passed.",
            ]
        )
        + "\n"
    )


def source_report(directory, reference):
    common, scores = {}, {}
    summary = []
    for arm in ARMS:
        episodes = grade(
            directory / "sources", arm, SOURCES, ProgramExpected, reference, reference["sealed"], common
        )
        scores[arm] = episodes
        pairs = contrasts(episodes, SOURCES)
        if any(
            [r["response"] for r in a.rows[:-1]] != [r["response"] for r in b.rows[:-1]] for a, b in pairs
        ):
            raise ValueError("Responses differ before the source choice")
        summary.append(
            [
                NAMES[arm],
                fraction(episodes),
                *[
                    fraction([e for e in episodes if e.case["family"] == name])
                    for name in ("current", "saved")
                ],
                *[fraction([e for e in episodes if len(e.rows) == size]) for size in (3, 6, 13)],
                f"{sum(a.passed and b.passed for a, b in pairs)}/{len(pairs)}",
                str(sum(bool(r["outside"]) for e in episodes for r in e.rows)),
            ]
        )
    check_intervention(scores["context"], scores["without-history"], "without-history")
    effect = grouped_delta(scores["eighth-context"], scores["context"], SOURCES)
    fails = [
        [
            e.case["task"],
            e.case["language"],
            e.case["wording"],
            str(next(r["turn"] for r in e.rows if not r["passed"])),
            str(e.rows[-1]["response"]["agent"]["filters"].get("max_price", "—")),
        ]
        for e in scores["context"]
        if not e.passed
    ]
    return (
        "\n\n".join(
            [
                "# Reuse the live budget or recover an earlier one?",
                (
                    "Each pair starts with identical shopping history. Both endings request the same category. "
                    "Only the source of its budget changes. The saved limit is lower in half of the pairs "
                    "at each length. A pass requires the full conversation and the exact final filters."
                ),
                table(
                    [
                        "Arm",
                        "All",
                        "Live",
                        "Saved",
                        "3 turns",
                        "6 turns",
                        "13 turns",
                        "Both",
                        "Out of bounds",
                    ],
                    summary,
                ),
                (
                    f"Across 12 groups of eight sessions, the full service gained {effect[1]} and lost {effect[2]} "
                    f"relative to retention. The change was {effect[-2]} pp (95% cluster bootstrap interval {effect[-1]} pp). "
                    f"The {reference['source_turns']} turns and {reference['source_messages']} distinct utterances are separate "
                    "from the [three-category study](README.md). Out of bounds counts turns with a returned product "
                    "outside a protected price range."
                ),
                "## Misses on the full service",
                table(["Task", "Language", "Wording", "First miss", "Final upper bound"], fails)
                if fails
                else "All sessions passed.",
            ]
        )
        + "\n"
    )


def regression(directory, reference):
    rows = []
    common = {}
    for key, (source, expected) in REPLAYS.items():
        old = RETENTION.archive if key == "main" else RETENTION.archive / key
        catalog = {str(p["id"]): p for p in load_catalog()}
        before = replay(
            "qwen", expand(load_queries(source)), read(old, "context")[1:], catalog, expectation=expected
        )
        after = grade(directory / key, "context", source, expected, reference, reference["frozen"], common)
        change = grouped_delta(before, after, source)
        changed = sum(
            a["response"] != b["response"] or a["plan"] != b["plan"]
            for x, y in zip(before, after, strict=True)
            for a, b in zip(x.rows, y.rows, strict=True)
        )
        rows.append([key, fraction(before), fraction(after), str(change[1]), str(change[2]), str(changed)])
    return (
        "\n\n".join(
            [
                "# Replays of the retention samples",
                (
                    "The earlier results informed development. Only the [new contrasts](README.md) are fresh for this version. "
                    "Changed turns count any difference in plan or compact response."
                ),
                table(["Sample", "Retention", "Updated", "Gained", "Lost", "Changed turns"], rows),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--freeze", action="store_true")
    actions.add_argument("--seal", action="store_true")
    actions.add_argument("--run", choices=(*ARMS, *REPLAYS, "all"))
    actions.add_argument("--report", action="store_true")
    actions.add_argument("--verify", action="store_true")
    parser.add_argument("--dir", type=Path, default=ARCHIVE)
    args = parser.parse_args()
    if args.freeze:
        if TASKS.exists() or SOURCES.exists():
            parser.error("Freeze the planner before writing the contrasts")
        values = version()
        ARCHIVE.mkdir(exist_ok=True)
        with PROTOCOL.open("x") as out:
            json.dump({**values, "frozen": datetime.now(UTC).isoformat()}, out, indent=2)
            out.write("\n")
        return
    reference = json.loads(PROTOCOL.read_text())
    if args.verify:
        # This study has been superseded. Verify the archived readout and
        # training data without requiring that policy to be live.
        from .transfer_snapshot import snapshot

        with (
            snapshot("roles") as restored,
            np.load(restored / "backend/data/context_policy.npz", allow_pickle=False) as params,
        ):
            if params["roles.training_sha256"].item() != digest(relation_batches()):
                raise ValueError("The original role training examples changed")
    elif not args.seal and args.dir.resolve() != ARCHIVE.resolve():
        from .filter_examples import filter_batches

        # A fresh replay may use the working service on these older tasks.
        working = version(training=filter_batches)
        for key in ("planner_sha256", "study_sha256", "context_sha256"):
            reference[key] = working[key]
    elif any(reference[k] != v for k, v in version().items()):
        raise ValueError("The frozen model or training manifest changed")
    if args.seal:
        if "sealed" in reference:
            parser.error("Contrasts are already sealed")
        reference.update(validate(), sealed=datetime.now(UTC).isoformat())
        PROTOCOL.write_text(json.dumps(reference, indent=2) + "\n")
        return
    directory = args.dir
    if args.run:
        if any(directory.resolve().is_relative_to(s.archive.resolve()) for s in STUDIES) or (
            directory.resolve() != ARCHIVE.resolve()
            and directory.resolve().is_relative_to(ARCHIVE.resolve())
        ):
            parser.error("Keep replays outside published results")
        jobs = []
        for name in (*ARMS, *REPLAYS) if args.run == "all" else [args.run]:
            if name in REPLAYS:
                jobs.append((directory / name, "context", REPLAYS[name][0], reference["replays"][name]))
            else:
                jobs.append((directory, name, TASKS, reference["routing_sha256"]))
                jobs.append((directory / "sources", name, SOURCES, reference["source_sha256"]))
        for where, arm, source, key in jobs:
            if sha(source) != key or packed(where, arm).exists():
                parser.error("Cannot change the tasks or replace a recording")
            run(where, arm, source)
        return
    if any(reference[k] != v for k, v in validate().items()):
        raise ValueError("Changed routing inputs")
    for name, build in (
        ("README.md", report),
        ("sources.md", source_report),
        ("regression.md", regression),
    ):
        result = build(directory, reference)
        path = directory / name
        if args.verify:
            if path.read_text() != result:
                raise ValueError(f"Report differs from recorded responses in {name}")
        else:
            path.write_text(result)
        print(result)


if __name__ == "__main__":
    main()
