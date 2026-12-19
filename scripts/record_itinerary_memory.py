"""Record the frozen itinerary release, including refusals that do not advance storage."""

import argparse
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from backend import dialogue
from eval import chat_sessions as chat
from eval.generalization import sha
from eval.journeys import ARCHIVE, TASKS
from eval.transfer import forward_run, planner_digest
from eval.transfer_snapshot import replay_module
from scripts.audit_renewal_memory import report


def committed(before, after, result):
    """Request numbers and committed state versions differ after a policy failure."""
    skipped = result["response"]["agent"]["fallback"] == "policy"
    if len(after.history) > 2 or after.turn != before.turn + int(not skipped):
        raise ValueError("Wrong committed turn or transcript limit")
    if skipped and before != after:
        raise ValueError("A failed request changed the stored conversation")


def snapshots(episodes):
    with (
        patch.object(dialogue.settings, "memory_turn_limit", 1),
        closing(forward_run([e.case for e in episodes])) as observations,
    ):
        for episode in episodes:
            session = episode.case["id"]
            state = dialogue.Conversation()
            for n, ref in enumerate(episode.rows, 1):
                actual = next(observations)
                if any(actual[k] != ref[k] for k in ("episode", "turn", "response", "plan", "origin")):
                    raise ValueError(f"Different live observation in {session} at turn {n}")
                after = dialogue.recall(session)
                committed(state, after, actual)
                state = after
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
        if next(observations, None) is not None:
            raise ValueError("Extra live turns")


def record(directory):
    protocol = chat.protocol("itineraries")
    if planner_digest() != protocol["versions"]["itineraries"]:
        raise ValueError("Run inside the itinerary snapshot")
    versions = ("references", "itineraries")
    runs = chat.grade(ARCHIVE, protocol, versions=versions, tasks=TASKS)
    meta = {"protocol_sha256": sha(ARCHIVE / "protocol.json")}
    if directory.is_relative_to(ARCHIVE.parent.resolve()) or directory.is_file():
        raise ValueError("Use a separate output directory")
    directory.mkdir(exist_ok=True, parents=True)
    for policy in versions:
        name = "memory-" + policy
        expected = {**meta, "policy": policy}
        if chat.packed(directory, name).exists():
            if chat.read(directory, name)[0] != expected:
                raise ValueError(f"Existing recording belongs to a different study: {policy}")
            continue
        if policy == "references":
            replay_module(
                policy, "scripts.audit_renewal_memory", "--previous", str(directory), "--itineraries"
            )
        else:
            chat.write(directory, name, [expected, *snapshots(runs[policy])])
    text = report(runs, directory, meta)
    summary = directory / "memory.md"
    if summary.exists() and summary.read_text() != text:
        raise ValueError("Existing summary differs")
    if not summary.exists():
        summary.write_text(text)
    print(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", required=True, type=Path)
    record(parser.parse_args().record.resolve())
