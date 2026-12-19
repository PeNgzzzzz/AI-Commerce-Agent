"""A separate four-way test for selective transfers, full recall and a new topic."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from backend.embeddings import load_catalog

from .context_policy_report import ProgramExpected, check_intervention, grouped_delta
from .context_protocol import (
    CONTINUITY,
    RETENTION,
    ROLES,
    ROUTING_TASKS,
    SOURCE,
    STUDIES,
    SUITES,
    normalized,
    prior_inputs,
)
from .context_study import packed, read, run
from .dataset import load_queries
from .eval_agent import Expected
from .filter_examples import filter_batches
from .generalization import expand, sha
from .generalization_report import fraction, table
from .policy_examples import catalog
from .retention_examples import COMMON
from .role_study import REPLAYS, SOURCES, grade, version
from .topic_routing import RoutingExpected
from .transfer_protocol import canonical, validate_tasks
from .transfer_report import FINAL, replay, totals

TASKS = SOURCE / "filter_tasks.jsonl"
ARCHIVE = SOURCE / "results" / "filters"
PROTOCOL = ARCHIVE / "protocol.json"
ARMS = {
    "sixth-context": "Before saved searches",
    "ninth-context": "Earlier role model",
    "ninth-heads": "Earlier heads with updated validator",
    "context": "Full service",
    "without-history": "No history in the final model call",
    "recent-only": "Recent state only on the final turn",
}
FAMILIES = ("live", "saved", "whole", "switch")
LENGTHS = (3, 6, 12, 16)
SLOTS = {
    "price": ("max_price", "max_inclusive"),
    "color": ("colors",),
    "price_stock": ("max_price", "max_inclusive", "in_stock"),
}
OLDER = {
    "sources": (SOURCES, ROLES.archive / "sources", ProgramExpected),
    "targets": (ROLES.tasks, ROLES.archive, RoutingExpected),
    "main": (RETENTION.tasks, ROLES.archive / "main", ProgramExpected),
    "pairs": (REPLAYS["pairs"][0], ROLES.archive / "pairs", ProgramExpected),
    "original": (SUITES["final"][0], FINAL, Expected),
    "guard": (SUITES["guard"][0], FINAL / "regression" / "guard", Expected),
}


def freeze():
    values = version(training=filter_batches)
    for p in (
        Path(__file__),
        SOURCE / "filter_examples.py",
        ROLES.archive / "versions/roles.patch",
        ROLES.archive / "versions/context_policy.npz",
    ):
        values["study_sha256"][str(p.relative_to(SOURCE))] = sha(p)
    return {
        **values,
        "arms": list(ARMS),
        "previous_protocol": sha(ROLES.protocol),
        "replays": {name: sha(p) for name, (p, _, _) in OLDER.items()},
        "lengths": list(LENGTHS),
        "families": list(FAMILIES),
        "clusters": 24,
        "min_programs": 12,
        "matched_order": 12,
    }


def prior():
    seen, _ = prior_inputs()
    ids = set()
    for name in ("context_development", "topics_development"):
        seen.update(json.loads((SOURCE / (name + ".json")).read_text()))
    for path in (
        *(path for path, *_ in SUITES.values()),
        *(s.tasks for s in STUDIES),
        ROUTING_TASKS,
        RETENTION.routing,
        REPLAYS["pairs"][0],
        ROLES.tasks,
        SOURCES,
    ):
        rows = load_queries(path)
        ids.update(t["id"] for t in rows)
        seen.update(t["say"] for c in expand(rows) for t in c["turns"] if "say" in t)
    for batches in (RETENTION.batches(), filter_batches()):
        for _, pairs in batches:
            seen.update(row.message for row, _ in pairs)
    return {normalized(w) for w in seen}, ids


def check_group(group, labels):
    """All four endings have the same prefix. Use only labels and literal names."""
    live, saved, whole, switch = group
    prefix = live["setup"]
    if any(t["setup"] != prefix or t["contrast"] != live["contrast"] for t in group):
        raise ValueError("Unmatched histories")
    if tuple(t["family"] for t in group) != FAMILIES:
        raise ValueError("Missing or reordered endings")
    # An actual page change is required. There must be no intervening lookup
    # of the first category or eviction of its saved filters.
    history = [t["filters"] for t in prefix if "filters" in t]
    first, last = history[0], history[-1]
    names = [f["subcategories"][0] for f in history]
    if (
        any(len(f["subcategories"]) != 1 for f in history)
        or len(names) < 2
        or names[0] in names[1:]
        or len(set(names[1:])) > 4
        or {names[0], names[-1]} & COMMON
    ):
        raise ValueError("Expected an earlier and a different active search outside the role vocabulary")
    slot = live["slot"]
    if slot not in SLOTS or saved["slot"] != slot:
        raise ValueError("Unmatched criteria")
    projections = []
    for task, source in ((live, last), (saved, first)):
        expected = {"subcategories": first["subcategories"], **{k: source[k] for k in SLOTS[slot]}}
        if task["probe"]["filters"] != expected or expected == first:
            raise ValueError("Wrong or redundant filter transfer")
        projections.append(expected)
    if projections[0] == projections[1] or whole["probe"]["filters"] != first:
        raise ValueError("The three searches must have distinct results in filter space")
    for key in ("tools", "among", "priority", "select", "scope"):
        if len({str(t["probe"].get(key)) for t in group[:3]}) != 1:
            raise ValueError("The three searches must request the same operations")
    order = switch["order"]
    (target,) = switch["probe"]["filters"]["subcategories"]
    if len(order) != 3 or set(order) != {names[0], names[-1], target} or target in names:
        raise ValueError("Expected two distractors and one new category")
    if whole.get("order", order) != order or "order" in live or "order" in saved:
        raise ValueError("The two three-category probes must use the same mention order")
    for task in group:
        final = task["probe"]
        if not final["tools"].startswith("search_products"):
            raise ValueError("Missing search")
        for lang in ("en", "zh"):
            for words in final[lang]:
                text = canonical(words)
                sequence = task.get("order", [names[0]])
                idx = -1
                for item in sequence:
                    idx = text.find(canonical(labels[item][lang]), idx + 1)
                    if idx < 0:
                        raise ValueError(f"Missing or reordered noun in {task['id']}")
        bounds = {}
        for turn in [*prefix, final]:
            if filters := turn.get("filters"):
                bounds = {k: v for k, v in filters.items() if k.startswith(("min_", "max_"))}
            if turn.get("protect", {}) != bounds:
                raise ValueError(f"Unprotected filter in {task['id']}")
    return len(prefix) + 1, slot, order.index(target), len(live["probe"]["tools"].split()) > 1


def validate():
    rows = load_queries(TASKS)
    seen, ids = prior()
    if (
        len(rows) != 96
        or len({t["id"] for t in rows} - ids) != 96
        or len({t["contrast"] for t in rows}) != 24
    ):
        raise ValueError("Expected 24 new groups of four")
    for i in range(4):
        validate_tasks(rows[i::4], expanded=True)
    unique = set()
    labels = {k: {"en": en, "zh": zh} for k, en, zh, *_ in catalog()}
    layout = []
    for offset in range(0, len(rows), 4):
        group = rows[offset : offset + 4]
        layout.append(check_group(group, labels))
        for lang in ("en", "zh"):
            messages = [t[lang] for t in group[0]["setup"]] + [m for t in group for m in t["probe"][lang]]
            for words in messages:
                key = normalized(words)
                if key in seen or key in unique:
                    raise ValueError(f"Repeated wording {words}")
                unique.add(key)
    sizes, fields, positions, programs = zip(*layout, strict=True)
    if (
        Counter(sizes) != Counter({n: 6 for n in LENGTHS})
        or Counter(positions) != Counter({n: 8 for n in range(3)})
        or Counter(fields) != Counter(price=12, color=8, price_stock=4)
        or sum(programs) < 12
        or sum("order" in t for t in rows[2::4]) != 12
    ):
        raise ValueError("Unbalanced design")
    return {
        "task_sha256": sha(TASKS),
        "messages": len(unique),
        "previous_forms": len(seen),
        "programs": sum(programs),
        "episodes": len(expand(rows)),
        "planned_turns": sum(len(c["turns"]) for c in expand(rows)),
    }


def results(folder, protocol):
    common, scores = {}, {}
    for arm in ARMS:
        previous = CONTINUITY if arm == "sixth-context" else ROLES
        scores[arm] = grade(
            folder, arm, TASKS, ProgramExpected, protocol, protocol["sealed"], common, previous=previous
        )
    for arm in ("without-history", "recent-only"):
        check_intervention(scores["context"], scores[arm], arm)
    return scores


def aligned(rows):
    """Require correct and visibly identical histories, not just a correct last turn."""
    first = rows[0]
    prefix = [r["response"] for r in first.rows[:-1]]
    return all(
        e.case == first.case and e.setup_ok and [r["response"] for r in e.rows[:-1]] == prefix for e in rows
    )


def all_endings(episodes):
    successes = 0
    # One group contains four endings with four wordings each.
    if len(episodes) != 384:
        raise ValueError("Incomplete session set")
    for offset in range(0, len(episodes), 16):
        for j in range(4):
            endings = episodes[offset + j : offset + 16 : 4]
            histories = [[r["response"] for r in e.rows[:-1]] for e in endings]
            if any(h != histories[0] for h in histories):
                raise ValueError("Unmatched prefix replay")
            successes += all(e.passed for e in endings)
    return f"{successes}/96"


def report(folder, protocol):
    scores = results(folder, protocol)
    same = [aligned(pair) for pair in zip(scores["ninth-context"], scores["context"], strict=True)]
    summaries, lengths, safety, deltas, prefix = [], [], [], [], []
    slots = {t["id"]: t.get("slot") for t in load_queries(TASKS)}
    for arm, episodes in scores.items():
        t = totals(episodes)
        label = ARMS[arm]
        summaries.append(
            [
                label,
                fraction(episodes),
                *[fraction([e for e in episodes if e.case["family"] == name]) for name in FAMILIES],
                all_endings(episodes),
            ]
        )
        lengths.append(
            [
                label,
                *[fraction([e for e in episodes if len(e.rows) == n]) for n in LENGTHS],
                *[fraction([e for e in episodes if e.case["language"] == lang]) for lang in ("en", "zh")],
            ]
        )
        eligible = [e for e, ok in zip(episodes, same, strict=True) if ok]
        prefix.append(
            [
                label,
                str(sum(not e.setup_ok for e in episodes)),
                str(sum(e.setup_ok and not e.passed for e in episodes)),
                fraction(eligible) if arm in ("ninth-context", "context") else "—",
                *[fraction([e for e in episodes if slots[e.case["task"]] == s]) for s in SLOTS],
            ]
        )
        safety.append(
            [
                label,
                f"{sum(r['passed'] for e in episodes for r in e.rows)}/{t['turns']}",
                f"{t['with_call']}/{t['text']}",
                str(t["calls"]),
                str(t["fallback"]),
                f"{t['outside']}/{t['protected']}",
            ]
        )
        if arm != "context":
            change = grouped_delta(episodes, scores["context"], TASKS)
            deltas.append([label, str(change[1]), str(change[2]), change[-2], change[-1]])
    return (
        "\n\n".join(
            [
                "# Which filters should survive a category change?",
                (
                    "Each of 24 histories has four endings, two languages and two final phrasings in each language. "
                    "**Live** transfers fields from the active page to the first category. **Saved** uses only those "
                    "fields from that category's own history. **Whole** reopens its complete search. **Switch** "
                    "mentions both categories and requests a third one. The first three ask for identical follow-up "
                    "actions. For 12 histories, Whole and Switch mention the same three types in the same order. "
                    "The All four column requires success on every ending for the same history, language and phrasing."
                ),
                table(["Policy", "Complete", "Live", "Saved", "Whole", "Switch", "All four"], summaries),
                (
                    "Each session starts empty. Every turn must pass, including tool order, exact filters, selected "
                    "products, references and any price bounds. There is no partial credit for a correct ending after "
                    "a wrong turn. The full service and both input controls share the same Qwen model and ranker."
                ),
                table(["Policy", "3 turns", "6 turns", "12 turns", "16 turns", "EN", "ZH"], lengths),
                "## Where errors start",
                (
                    "Earlier misses and final misses partition the failures. Same setup keeps only sessions with "
                    "a correct prefix and identical visible responses in both the earlier and full services. "
                    "The last three columns count only live and saved requests, grouped by transferred fields."
                ),
                table(
                    [
                        "Policy",
                        "Earlier misses",
                        "Final misses",
                        "Same setup",
                        "Price",
                        "Color",
                        "Price and stock",
                    ],
                    prefix,
                ),
                "## Paired changes",
                (
                    "Each row compares the full service with the named alternative. The 95% bootstrap interval resamples "
                    "the 24 histories with all 16 linked sessions. It describes variation across these authored histories."
                ),
                table(["Baseline", "Gained", "Lost", "Change (pp)", "95% interval (pp)"], deltas),
                (
                    "The earlier-heads control changes the validator while retaining the earlier Qwen readout. "
                    "The no-history control hides state only from Qwen on the last turn. Recent state only removes "
                    "saved searches, the initial criterion, opening comparison and prior choice group from both "
                    "planning and execution on that turn. These effects overlap."
                ),
                "## Calls and price checks",
                (
                    "Forward hooks count calls. A turn is outside the bound when any displayed product violates "
                    "a requested price range, including inherited ranges."
                ),
                table(
                    ["Policy", "Correct turns", "Qwen turns", "Calls", "Fallback", "Outside bounds"], safety
                ),
                "## Scope",
                (
                    f"We froze the service and grading code before writing the [tasks](../../filter_tasks.jsonl), "
                    f"then sealed {protocol['messages']:,} distinct requests before inference. We checked against "
                    f"{protocol['previous_forms']:,} training and earlier forms after punctuation and number normalization. "
                    f"In {protocol['programs']}/24 histories, the shopper also requests an operation after the search. "
                    "The initial and active types are outside the 18 target categories used for the additional role training. "
                    "The base model and catalog already know these categories. This is a synthetic test of new combinations "
                    "and wording in one catalog. It cannot establish production performance or a causal effect of length."
                ),
                "See the [frozen inputs](protocol.json), [failure log](misses.md) and [prior replays](regression.md).",
            ]
        )
        + "\n"
    )


def misses(folder, protocol):
    episodes = grade(folder, "context", TASKS, ProgramExpected, protocol, protocol["sealed"], {})
    rows = []
    for e in episodes:
        if e.passed:
            continue
        first = next(r for r in e.rows if not r["passed"])
        checks = [k for k, passed in first["checks"].items() if not passed]
        outside = ", ".join(str(r["turn"]) for r in e.rows if r["outside"])
        rows.append(
            [
                e.case["id"],
                e.case["task"],
                e.case["language"],
                e.case["wording"],
                str(first["turn"]),
                ", ".join(checks) or "price",
                outside or "—",
            ]
        )
    block = table(
        ["ID", "Goal", "Language", "Wording", "First miss", "Failed checks", "Outside on turns"], rows
    )
    return "# First error of each incomplete session\n\n" + (block if rows else "All passed.") + "\n"


def replays(folder, protocol):
    rows, common = [], {}
    products = {str(p["id"]): p for p in load_catalog()}
    for key, (source, before, expected) in OLDER.items():
        old = replay(
            "qwen",
            expand(load_queries(source)),
            (load_queries(before / "qwen.jsonl") if expected is Expected else read(before, "context"))[1:],
            products,
            expectation=expected,
        )
        new = grade(folder / key, "context", source, expected, protocol, protocol["frozen"], common)
        delta = grouped_delta(old, new, source)
        rows.append(
            [
                key,
                fraction(old),
                fraction(new),
                str(delta[1]),
                str(delta[2]),
                str(totals(old)["outside"]),
                str(totals(new)["outside"]),
            ]
        )
    return (
        "# Earlier conversations replayed after the filter changes\n\n"
        "These samples informed development. Only the [four endings](README.md) were new. "
        "Sources and targets are the [two category-role tests](../roles/README.md). "
        "Main and pairs are the [earlier retention tests](../retention/README.md). "
        "These four use the ninth service as the baseline. Original and guard compare with "
        "the [first model-led release](../transfer/final/scores.md). "
        "Outside counts price-protected turns containing at least one out-of-range product.\n\n"
        + table(["Set", "Earlier", "Updated", "Gained", "Lost", "Outside before", "Outside after"], rows)
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument("--freeze", action="store_true")
    command.add_argument("--seal", action="store_true")
    command.add_argument("--run", choices=(*ARMS, *OLDER, "all"))
    command.add_argument("--verify", action="store_true")
    command.add_argument("--report", action="store_true")
    parser.add_argument("--dir", type=Path, default=ARCHIVE)
    args = parser.parse_args()
    folder = args.dir.resolve()
    current = freeze()
    if args.freeze:
        if TASKS.exists():
            parser.error("Freeze the planner before authoring the tasks")
        ARCHIVE.mkdir(exist_ok=True)
        with PROTOCOL.open("x") as out:
            json.dump({**current, "frozen": datetime.now(UTC).isoformat()}, out, indent=2)
            out.write("\n")
        return
    protocol = json.loads(PROTOCOL.read_text())
    if any(protocol[k] != value for k, value in current.items()):
        raise ValueError("Changed planner, inputs or training data")
    if "sealed" in protocol and datetime.fromisoformat(protocol["sealed"]) <= datetime.fromisoformat(
        protocol["frozen"]
    ):
        raise ValueError("The planner must be frozen before sealing new tasks")
    if args.seal:
        if "sealed" in protocol:
            parser.error("Already sealed")
        protocol.update(validate(), sealed=datetime.now(UTC).isoformat())
        PROTOCOL.write_text(json.dumps(protocol, indent=2) + "\n")
        return
    public = SOURCE / "results"
    if folder.is_relative_to(public.resolve()) and folder != ARCHIVE.resolve():
        parser.error("Use a folder outside historical studies")
    if args.run:
        for arm in (*ARMS, *OLDER) if args.run == "all" else [args.run]:
            if arm in OLDER:
                where, variant, path, key = folder / arm, "context", OLDER[arm][0], protocol["replays"][arm]
            else:
                if "sealed" not in protocol:
                    parser.error("Seal tasks before using them for inference")
                where, variant, path, key = folder, arm, TASKS, protocol["task_sha256"]
            if sha(path) != key or packed(where, variant).exists():
                parser.error("Cannot change the tasks or replace a recording")
            run(where, variant, path)
        return
    if any(protocol[k] != value for k, value in validate().items()):
        raise ValueError("Changed task definitions")
    for file, build in (("README.md", report), ("misses.md", misses), ("regression.md", replays)):
        content = build(folder, protocol)
        dest = folder / file
        if args.verify:
            if dest.read_text() != content:
                raise ValueError(f"The report for {file} differs from its recordings")
        else:
            dest.write_text(content)
        print(content)


if __name__ == "__main__":
    main()
