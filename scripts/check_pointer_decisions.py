"""Check saved search state and intervene on one real HTTP decision at a time."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch

from backend import agent, dialogue, qwen_policy
from backend.embeddings import load_catalog
from backend.personalization import load_profile
from eval.context_policy_report import ProgramExpected
from eval.eval_agent import agent_client, send_turn
from eval.generalization import PROFILE, sha
from eval.generalization_report import table
from eval.journeys import time_away
from eval.planner_benchmark import compact
from eval.pointers import ARCHIVE, LATEST, chat
from scripts.audit_renewal_memory import audit
from scripts.check_journey_decisions import probe, score
from scripts.record_itinerary_memory import committed


def probes(turns):
    labels = defaultdict(list)
    for i, distance in time_away(turns):
        labels[i].append("Return")
        if distance >= 10:
            labels[i].append("10+ turns away")
    for i, turn in enumerate(turns):
        if "budget_from" in turn:
            labels[i].append("Borrow budget")
    return labels


def record(cases, arms, intervene):
    """Fork only at the labeled turns. Do not expose the expected answer to the service."""
    model = qwen_policy.QwenPolicy()
    if not model.context.groundings or model.context.purpose is None:
        raise ValueError("Missing role or description classifier")
    with (
        agent_client(PROFILE) as client,
        patch.object(agent.settings, "local_planner", "qwen"),
        patch.object(agent.settings, "planner_routing", "model"),
        patch.object(agent.settings, "memory_turn_limit", 1),
        patch.object(qwen_policy, "_policy", model),
    ):
        for episode in cases:
            session = episode.case["id"]
            committed_turn = 0
            turns = episode.case["turns"]
            selected = probes(turns)
            for i, (turn, ref) in enumerate(zip(turns, episode.rows, strict=True)):
                state = dialogue.recall(session)
                if state.turn != committed_turn or len(state.history) > 2:
                    raise ValueError("Wrong original conversation or history length")
                saved = (dialogue._pack(state), load_profile(session)) if i in selected else None
                actual = send_turn(client, session, turn, ProgramExpected())
                meta = actual["agent"]
                if (compact(actual), meta["planner"], meta.get("plan")) != (
                    ref["response"],
                    ref["origin"],
                    ref["plan"],
                ):
                    raise ValueError(f"Different reference at {session} turn {i + 1}")
                after = dialogue.recall(session)
                committed(state, after, ref)
                committed_turn = after.turn
                record = {
                    "episode": session,
                    "turn": i + 1,
                    "topics": [
                        {
                            "name": t.article,
                            "first": t.first_priority,
                            "last": t.last_priority,
                            "pending": t.budget_pending,
                            "filters": dialogue.Conversation(
                                search=dialogue.Search(filters=t.filters)
                            ).public_filters(),
                        }
                        for t in after.topics
                    ],
                    "controls": {},
                }
                if saved is not None:
                    for arm in arms:
                        with intervene(model.context, arm):
                            result, inputs = probe(client, saved, turn, model, arm)
                        if arm == "repeat":
                            identity = inputs
                        elif arm != "rules" and inputs != identity:
                            raise ValueError("Observation changed before intervention")
                        record["controls"][arm] = {
                            "calls": len(inputs),
                            "origin": result["agent"]["planner"],
                            "plan": result["agent"].get("plan"),
                            "response": compact(result),
                        }
                    if dialogue._pack(dialogue.recall(session)) != dialogue._pack(after):
                        raise ValueError("Intervention changed the live session")
                yield record
            print("Verified", session, len(turns), "turns,", len(selected), "interventions", flush=True)


def stored_criteria(cases, records):
    """Check the criterion before a return, independently from the subsequent decision."""
    counts = {
        key: Counter() for key in ("All with a choice", "Different initial and latest", "10+ turns away")
    }
    stream = iter(records)
    for episode in cases:
        turns = episode.case["turns"]
        distances = dict(time_away(turns))
        wanted = {}
        stored = {}
        active = None
        for i, turn in enumerate(turns):
            if "filters" in turn:
                (active,) = turn["filters"]["subcategories"]
                if i in distances and active in wanted:
                    pair = wanted[active]
                    status = (
                        "missing"
                        if active not in stored
                        else "exact"
                        if pair == stored[active]
                        else "different"
                    )
                    counts["All with a choice"][status] += 1
                    if pair[0] != pair[1]:
                        counts["Different initial and latest"][status] += 1
                    if distances[i] >= 10:
                        counts["10+ turns away"][status] += 1
                if "budget_from" in turn:
                    # A transfer copies the named price and starts a new
                    # search. It never imports another category's criterion.
                    wanted.pop(active, None)
            if "priority" in turn:
                value = turn["priority"]
                wanted[active] = (wanted.get(active, (value, value))[0], value)
            row = next(stream)
            if (row["episode"], row["turn"]) != (episode.case["id"], i + 1):
                raise ValueError("Mismatched state record")
            stored = {}
            for topic in row["topics"]:
                first, last = topic["first"], topic["last"]
                if (
                    bool(first) != bool(last)
                    or first not in {None, "price", "rating"}
                    or last not in {None, "price", "rating"}
                ):
                    raise ValueError("Invalid criterion pair")
                stored[topic["name"]] = (first, last)
    if next(stream, None) is not None:
        raise ValueError("Unexpected state record")
    return counts


def criterion_table(cases, records):
    return table(
        ["Previously chosen", "Returns", "Both correct", "Different", "Missing record"],
        [
            [label, sum(c.values()), c["exact"], c["different"], c["missing"]]
            for label, c in stored_criteria(cases, records).items()
        ],
    )


def report(cases, records, arms, intervention_note):
    catalog = {str(p["id"]): p for p in load_catalog()}
    memory = audit(cases, records, distances=True)
    totals = defaultdict(Counter)
    stream = iter(records)
    for episode in cases:
        turns = episode.case["turns"]
        selected = probes(turns)
        for i, (turn, ref) in enumerate(zip(turns, episode.rows, strict=True)):
            rows = next(stream)["controls"]
            if list(rows) != (list(arms) if i in selected else []):
                raise ValueError("Missing or unexpected intervention")
            for arm, row in rows.items():
                planner = "local" if arm == "rules" else ref["origin"]
                if (
                    row["origin"] != planner
                    or row["calls"] != int(planner == "qwen")
                    or row["response"]["agent"]["fallback"]
                ):
                    raise ValueError("Incorrect model attribution")
                passed = score(turn, row["response"], catalog)
                if arm == "repeat" and (
                    row["plan"] != ref["plan"]
                    or row["response"] != ref["response"]
                    or passed != ref["passed"]
                ):
                    raise ValueError("Unstable unmodified repeat")
                for label in selected[i]:
                    totals[label, arm].update(
                        total=1,
                        right=int(passed),
                        calls=row["calls"],
                        gain=int(passed and not ref["passed"]),
                        loss=int(not passed and ref["passed"]),
                    )
    return (
        "\n\n".join(
            (
                "# Changing one decision at a time",
                (
                    "Each intervention receives a private copy of the same prior conversation and ranking profile. "
                    "The repeat must match the [unmodified service](README.md), including the public plan and returned cards. "
                    "The return, distance and budget subsets overlap."
                ),
                table(
                    ["Request", "Intervention", "Passed", "Gained", "Lost", "Qwen requests"],
                    [
                        [label, arm, f"{c['right']}/{c['total']}", c["gain"], c["loss"], c["calls"]]
                        for (label, arm), c in totals.items()
                    ],
                ),
                (
                    intervention_note
                    + " Hide-topics removes the names and preferences of inactive searches from the model input. Hide-message removes the user request from the Qwen encoder. "
                    "Literal validation and the physical store still see the request and state. "
                    "Rules uses the local planner on the same history."
                ),
                "## Saved state immediately before the return",
                table(
                    [
                        "Request",
                        "Total",
                        "Exact, passed",
                        "Exact, missed",
                        "Different",
                        "Still active",
                        "Absent",
                    ],
                    [
                        [
                            label,
                            sum(c.values()),
                            c["pass"],
                            c["miss"],
                            c["different"],
                            c["active"],
                            c["absent"],
                        ]
                        for label, c in memory.items()
                    ],
                ),
                (
                    "Exact means the inactive search contained the last requested filters, including earlier edits. "
                    "A new edit requested on the return is excluded. Different includes unresolved prices. "
                    "Absent can indicate an earlier failed search or eviction. Clean prefix requires every earlier turn to pass. "
                    "The chosen products are graded separately in the end-to-end evaluation."
                ),
                "## First and most recent choice criteria",
                criterion_table(cases, records),
                (
                    "Only returns to a category with a previously requested choice are counted here. "
                    "Both criteria in the inactive record must match, including after edits. The expected values "
                    "come from the script up to the previous request. A transfer of another category's budget "
                    "starts a new choice history for the recipient. A missing record can follow a wrong turn, "
                    "an unexpected active page or an eviction. The subsets overlap."
                ),
            )
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--record", type=Path)
    actions.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    from eval.transfer_snapshot import replay_module

    if args.record and args.record.resolve().is_relative_to(ARCHIVE.parent):
        parser.error("Choose an output path outside the archive")
    action = ["--record", str(args.record.resolve())] if args.record else ["--verify"]
    replay_module(LATEST, "scripts.check_pointer_decisions", *action)


def evaluate(args, parser, study, arms, intervene, note):
    archive, tasks, version = study.ARCHIVE, study.TASKS, study.LATEST
    meta = chat.protocol(version)
    if sha(tasks) != meta["task_sha256"] or any(meta[k] != v for k, v in study.signature().items()):
        raise ValueError("Different service or inputs")
    cases = chat.grade(archive, meta, versions=(version,), tasks=tasks)[version]
    header = {"protocol_sha256": sha(archive / "protocol.json")}
    if args.record:
        folder = args.record.resolve()
        if folder.exists() or folder.is_relative_to(archive.parent):
            parser.error("Select a new folder outside the archive")
        folder.mkdir(parents=True)
        rows = list(record(cases, arms, intervene))
        chat.write(folder, "decisions", [header, *rows])
        (folder / "decisions.md").write_text(report(cases, rows, arms, note))
    else:
        h, *rows = chat.read(archive, "decisions")
        if h != header or report(cases, rows, arms, note) != (archive / "decisions.md").read_text():
            raise ValueError("Different observation summary")
    print(report(cases, rows, arms, note))


if __name__ == "__main__":
    main()
