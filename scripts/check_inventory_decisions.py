"""Replay real decisions under paired changes to one input or one model output."""

import argparse
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from eval import chat_sessions as chat
from eval import inventory
from eval.generalization import sha
from eval.generalization_report import table
from scripts.check_pointer_decisions import record

ARMS = ("repeat", inventory.CONTROL, "hide-topics", "hide-message", "rules")
NOTE = (
    "Old-weights removes the price and stock model and the page model. "
    "The other classifiers and the executor stay fixed. "
    "The protocol checks that all earlier weights match the archived checkpoint."
)


def intervene(context, arm):
    if not context.permissions or not context.displays:
        raise ValueError("Expected inventory and page classifiers")
    if arm == inventory.CONTROL:
        return patch.multiple(context, permissions=[], displays=[])
    return nullcontext()


def memory_check(episode, records):
    """Follow the saved owner from first departure to the final transfer."""
    turns = episode.case["turns"]
    if len(episode.rows) != 64 or len(turns) != 64 or len(records) != 64:
        raise ValueError("Expected one state for each of the 64 turns")
    expected = turns[1]["filters"]
    (owner,) = expected["subcategories"]
    first, last = (turns[i]["priority"] for i in (2, 3))
    observations = []
    for index, snapshot in enumerate(records, 1):
        if (snapshot["episode"], snapshot["turn"]) != (episode.case["id"], index) or snapshot["controls"]:
            raise ValueError("Unexpected state or intervention")
        names = [t["name"] for t in snapshot["topics"]]
        if len(names) != len(set(names)) or len(names) > 4:
            raise ValueError("Invalid saved lists")
        if 5 <= index <= 62:
            found = next((t for t in snapshot["topics"] if t["name"] == owner), None)
            if not found:
                observations.append("absent")
            elif found["pending"] or found["filters"] != expected:
                observations.append("filters")
            elif (found["first"], found["last"]) != (first, last):
                observations.append("choices")
            else:
                observations.append("exact")
    return [
        episode.case["id"],
        sum(r["passed"] for r in episode.rows[:4]),
        observations[0],
        observations[-2],
        observations[-1],
        sum(v == "exact" for v in observations),
        sum(r["passed"] for r in episode.rows[-3:]),
    ]


def history_report(cases, records):
    if len(records) != 64 * len(cases):
        raise ValueError("Unmatched memory records")
    items = [memory_check(e, records[i * 64 : (i + 1) * 64]) for i, e in enumerate(cases)]
    saved = sum(row[2] == "exact" for row in items)
    steady = sum(row[5] == 58 for row in items)
    ready = sum(row[3] == "exact" for row in items)
    succeeded = sum(row[3] == "exact" and row[-1] == 3 for row in items)
    return (
        "\n\n".join(
            (
                "# Saved lists over 64 turns",
                (
                    "We replayed the [paired histories](../../inventory_pairs.jsonl) on the full service and matched each reply and recorded plan to the sealed run. "
                    "The service received only the shopper's messages. We then compared its saved lists with the revised filters from turn 2 and both choice criteria from turns 3 and 4. "
                    "The first detour starts at turn 5, turn 61 ends the other searches and turn 62 borrows the price. "
                    "On turn 63 the original list should become active again."
                ),
                (
                    f"The saved record was exact after turn 5 in {saved}/{len(items)} histories. Of those, {steady} had an exact record at every check through turn 62. "
                    f"Before the transfer, {ready}/{len(items)} had an exact record. Of those, {succeeded} passed the final three requests. "
                    "The pairs share a long sequence of messages. Counts describe the scripts and do not estimate independent shopper outcomes."
                ),
                (
                    "Absent means the expected list was missing from inactive storage, including when the agent never switched away. "
                    "Filters means the price or another filter differed or was pending. Choices means the filters matched but one or both criteria differed. "
                    "First 4 and last 3 count successful requests. Exact checks counts matching snapshots after turns 5 through 62."
                ),
                table(
                    [
                        "History",
                        "First 4",
                        "After 5",
                        "After 61",
                        "After 62",
                        "Exact checks / 58",
                        "Last 3",
                    ],
                    items,
                ),
            )
        )
        + "\n"
    )


def check_histories(args):
    folder = inventory.ARCHIVE
    meta = chat.protocol(inventory.LATEST)
    token = {"protocol_sha256": sha(folder / "protocol.json")}
    if sha(inventory.MATCHED) != meta["matched"]["task_sha256"]:
        raise ValueError("Different history scripts")
    cases = chat.grade(
        folder / "matched",
        {**meta, **meta["matched"]},
        versions=(inventory.LATEST,),
        tasks=inventory.MATCHED,
    )[inventory.LATEST]
    if args.record:
        # No fork is needed here. Keep snapshots from the uninterrupted run.
        rows = list(record(cases, (), intervene))
        chat.write(args.record, "histories", [token, *rows])
        (args.record / "histories.md").write_text(history_report(cases, rows))
    else:
        header, *rows = chat.read(folder, "histories")
        if header != token or history_report(cases, rows) != (folder / "histories.md").read_text():
            raise ValueError("Different recorded history")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--record", type=Path)
    actions.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    from eval.transfer_snapshot import replay_module

    if args.record and args.record.resolve().is_relative_to(inventory.ARCHIVE.parent):
        parser.error("Choose an output path outside the archive")
    action = ["--record", str(args.record.resolve())] if args.record else ["--verify"]
    replay_module(inventory.LATEST, "scripts.check_inventory_decisions", *action)


if __name__ == "__main__":
    main()
