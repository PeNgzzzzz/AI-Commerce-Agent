"""Observe the filters in session storage before a return. Never feed expected filters to the service."""

import argparse
import json
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from backend import dialogue
from eval import chat_sessions as chat
from eval.generalization import sha
from eval.generalization_report import table
from eval.transfer import forward_run, planner_digest
from eval.transfer_snapshot import replay_module
from scripts.inspect_navigation import changes


def observe(episodes):
    """Run the real service continuously. Save no raw text, user identifiers or products."""
    with patch.object(dialogue.settings, "memory_turn_limit", 1):
        observed = forward_run([e.case for e in episodes])
        for episode in episodes:
            session = episode.case["id"]
            for n, ref in enumerate(episode.rows, 1):
                actual = next(observed)
                if any(actual[k] != ref[k] for k in ("episode", "turn", "response", "plan", "origin")):
                    raise ValueError(f"Different live observation in {session} at turn {n}")
                state = dialogue.recall(session)
                if state.turn != n or len(state.history) > 2:
                    raise ValueError("Wrong conversation or transcript limit")
                yield {
                    "episode": session,
                    "turn": n,
                    "topics": [
                        {
                            "name": topic.article,
                            "pending": topic.budget_pending,
                            "filters": dialogue.Conversation(
                                search=dialogue.Search(filters=topic.filters)
                            ).public_filters(),
                        }
                        for topic in state.topics
                    ],
                }
            print("Checked", session, len(episode.rows), flush=True)
        if next(observed, None) is not None:
            raise ValueError("Extra live turns")


def audit(episodes, records, *, distances=False):
    """Compare against the most recent requested version before the current edit."""
    groups = {key: Counter() for key in ("All", "Changed filters", "Return on turn 21+", "Clean prefix")}
    if distances:
        from eval.journeys import time_away

        groups["10+ turns away"] = Counter()
    stream = iter(records)
    for e in episodes:
        prior, saved, active, clean = {}, {}, set(), True
        labels = dict(changes(e.case["turns"]))
        away = dict(time_away(e.case["turns"])) if distances else {}
        for i, (turn, row) in enumerate(zip(e.case["turns"], e.rows, strict=True)):
            if "filters" in turn:
                fields = turn["filters"]
                (name,) = fields["subcategories"]
                kind = labels.get(i, ())
                if "Return" in kind:
                    entry = saved.get(name)
                    if entry is None:
                        status = "active" if name in active else "absent"
                    elif entry["pending"] or entry["filters"] != prior[name]:
                        status = "different"
                    else:
                        status = "pass" if row["passed"] else "miss"
                    for label, counts in groups.items():
                        if (
                            label == "All"
                            or label in kind
                            or (label == "Clean prefix" and clean)
                            or (label == "10+ turns away" and away[i] >= 10)
                        ):
                            counts[status] += 1
                prior[name] = fields
            # Advance the snapshot only after scoring this turn. In particular a
            # price edit on return cannot be credited to the preceding memory.
            snapshot = next(stream, None)
            if not snapshot or (snapshot["episode"], snapshot["turn"]) != (e.case["id"], i + 1):
                raise ValueError("Missing or reordered observation")
            saved = {t["name"]: t for t in snapshot["topics"]}
            if len(saved) != len(snapshot["topics"]) or len(saved) > dialogue.TOPIC_LIMIT:
                raise ValueError("Invalid saved searches")
            active = set(row["response"]["agent"]["filters"].get("subcategories", ()))
            clean &= row["passed"]
    if next(stream, None) is not None:
        raise ValueError("Extra observations")
    return groups


def singular(study):
    return "itinerary" if study == "itineraries" else study.removesuffix("s")


def report(runs, directory, meta):
    results = []
    before, after = runs
    # Earlier reports are checked byte for byte with the original wording.
    scope = (
        "We check stored filters here. Choice criteria, positions and whole sessions are graded separately."
        if after == "itineraries"
        else "This check measures stored filters, not the choice criterion, card positions or correctness of the entire dialogue."
    )
    for policy, episodes in runs.items():
        header, *records = chat.read(directory, "memory-" + policy)
        if header != {**meta, "policy": policy}:
            raise ValueError("Wrong service or input sample")
        for group, cells in audit(
            episodes, records, distances=after in {"references", "itineraries"}
        ).items():
            results.append(
                [
                    group,
                    policy,
                    sum(cells.values()),
                    cells["pass"],
                    cells["miss"],
                    cells["different"],
                    cells["active"],
                    cells["absent"],
                ]
            )
    return (
        "\n\n".join(
            [
                "# What was stored before the shopper returned?",
                (
                    "This follow-up replays the [same conversations](README.md) with one exchange of raw history. "
                    "Each proposal and public tool result must match its original recording. After every response "
                    "we read the saved searches from the session store. No expected value enters the service."
                ),
                table(
                    [
                        "Returns",
                        "Service",
                        "Total",
                        "Exact, passed",
                        "Exact, missed",
                        "Different",
                        "Still active",
                        "Absent",
                    ],
                    results,
                ),
                (
                    "Exact means the inactive search held the last filters requested for that category before the "
                    "return, including any earlier edits. A new limit in the current request is not expected in "
                    "the snapshot yet. Different includes unresolved budgets. Still active means the category "
                    "was on screen instead of in memory. The five outcomes sum to the total."
                ),
                (
                    "An exact record can still lead to a missed turn. Selecting a different source, dropping a "
                    "restriction or failing a subsequent comparison can all fail the request. An absent record "
                    f"can result from a failed earlier search. {scope} The clean prefix subset "
                    "requires all earlier turns to have passed for that service. Subsets overlap."
                ),
                (
                    f"The [audit](../../../scripts/audit_renewal_memory.py) reads the [previous](memory-{before}.jsonl.gz) "
                    f"and [updated](memory-{after}.jsonl.gz) observations. Use `make verify-{after}` to check "
                    f"the table offline or `make check-{singular(after)}-memory` for a new replay."
                ),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    study = parser.add_mutually_exclusive_group()
    study.add_argument("--references", action="store_true", help="Use the page reference study")
    study.add_argument("--itineraries", action="store_true", help="Use the itinerary study")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--record", type=Path)
    mode.add_argument("--previous", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.itineraries:
        before, after = "references", "itineraries"
    elif args.references:
        before, after = "renewals", "references"
    else:
        before, after = "journeys", "renewals"
    archive = chat.ARCHIVE.parent / after
    tasks = chat.TASKS.with_name(singular(after) + "_tasks.jsonl")
    path = archive / "protocol.json"
    protocol = json.loads(path.read_bytes())
    meta = {"protocol_sha256": sha(path)}
    policies = (before,) if args.previous else (before, after)
    runs = chat.grade(archive, protocol, versions=policies, tasks=tasks)
    if args.verify:
        if report(runs, archive, meta) != (archive / "memory.md").read_text():
            raise ValueError("Memory summary differs from recorded states")
        print("Verified saved filters in both recordings")
        return
    directory = (args.previous or args.record).resolve()
    if directory.is_relative_to(archive.parent.resolve()):
        parser.error("Choose an output path outside the archives")
    if args.record:
        directory.mkdir(parents=True)
        flags = ["--itineraries"] if args.itineraries else ["--references"] if args.references else []
        replay_module(before, "scripts.audit_renewal_memory", "--previous", str(directory), *flags)
    policy = policies[-1]
    if (
        planner_digest() != protocol["versions"][policy]
        or chat.packed(directory, "memory-" + policy).exists()
    ):
        raise ValueError("Wrong service or existing recording")
    chat.write(directory, "memory-" + policy, [{**meta, "policy": policy}, *observe(runs[policy])])
    if args.record:
        text = report(runs, directory, meta)
        (directory / "memory.md").write_text(text)
        print(text)


if __name__ == "__main__":
    main()
