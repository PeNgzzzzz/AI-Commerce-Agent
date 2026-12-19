"""Intervene on one category return at a time, keeping the actual preceding dialogue fixed.

Run with ./scripts/ltr-python.sh -m scripts.check_journey_decisions. These are
supplemental diagnostics, separate from the sealed end-to-end evaluations.
"""

import argparse
import json
from collections import Counter
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from backend import agent, dialogue, qwen_policy
from backend.embeddings import load_catalog
from backend.personalization import clear_profile, load_profile, save_profile
from eval.context_policy_report import ProgramExpected
from eval.eval_agent import agent_client, eligible, send_turn
from eval.generalization import PROFILE, sha
from eval.generalization_report import table
from eval.journeys import ARCHIVE, TASKS, chat, signature, time_away
from eval.planner_benchmark import compact
from eval.policy_ablation import stimulus
from eval.transfer_snapshot import replay_module
from scripts.inspect_navigation import changes

CONTROLS = ("repeat", "hide-topics", "hide-message", "without-program", "rules")


def steps(response):
    return [s["name"] for s in response["agent"]["steps"]]


def score(turn, result, catalog):
    # A category return starts with a fresh search and a complete filter label.
    # Its item positions refer exclusively to the new list.
    if not turn["tools"].startswith("search_products") or "filters" not in turn:
        raise ValueError("Expected a self-contained search label")
    checks = ProgramExpected().score(turn, result, catalog)["checks"]
    return (
        all(checks.values())
        and result["agent"]["fallback"] is None
        and all(eligible(catalog[str(p["id"])], turn["protect"]) for p in result["products"])
    )


def probe(client, saved, turn, model, arm):
    """Use the normal endpoint. Each probe has a private copy and cannot alter the next prefix."""
    session = "journey-probe"
    predict = model.predict
    inputs = []
    prompts = []

    def read(context, text):
        inputs.append((context, text))
        return predict(replace(context, topics=()) if arm == "hide-topics" else context, text)

    def prompt(mode, text):
        encoded = stimulus(mode, text, "without-message" if arm == "hide-message" else None)
        prompts.append(encoded)
        return encoded

    with ExitStack() as stack:
        if session in dialogue.CONVERSATION_MEMORY:
            raise ValueError("Probe ID already in use")
        # The ranker also reads session feedback outside of the dialogue record.
        conversation, profile = saved
        dialogue.CONVERSATION_MEMORY[session] = dialogue._unpack(conversation)
        stack.callback(dialogue.CONVERSATION_MEMORY.pop, session, None)
        save_profile(session, profile)
        stack.callback(clear_profile, session)
        if load_profile(session) != profile:
            raise ValueError("Probe has different ranking preferences")
        stack.enter_context(patch.object(model, "predict", read))
        stack.enter_context(patch.object(qwen_policy, "prompt", prompt))
        if arm == "without-program":
            if not model.context.programs:
                raise ValueError("No request classifier to remove")
            stack.enter_context(patch.object(model.context, "programs", ()))
        if arm == "rules":
            stack.enter_context(patch.object(agent.settings, "local_planner", "rules"))
        result = send_turn(client, session, turn, ProgramExpected())
    meta = result["agent"]
    if meta["fallback"] or len(inputs) != int(meta["planner"] == "qwen") or len(prompts) != len(inputs):
        raise ValueError("Unexpected provider, retry or fallback")
    if arm == "rules" and inputs:
        raise ValueError("Rules used Qwen")
    if inputs:
        context, text = inputs[0]
        if text != turn["say"] or prompts != [
            stimulus(context.mode, text, "without-message" if arm == "hide-message" else None)
        ]:
            raise ValueError("Wrong model input")
    return result, inputs


def record(cases):
    """Keep only public tool observations and proposals. The live state stays in RAM."""
    records = []
    model = qwen_policy.QwenPolicy()
    with (
        agent_client(PROFILE) as client,
        patch.object(agent.settings, "local_planner", "qwen"),
        patch.object(agent.settings, "planner_routing", "model"),
        patch.object(agent.settings, "memory_turn_limit", 1),
        patch.object(qwen_policy, "_policy", model),
    ):
        for episode in cases:
            session = episode.case["id"]
            turns = episode.case["turns"]
            returns = {i for i, groups in changes(turns) if "Return" in groups}
            for i, (turn, ref) in enumerate(zip(turns, episode.rows, strict=True)):
                state = dialogue.recall(session)
                if state.turn != i or len(state.history) > 2 or "say" not in turn:
                    raise ValueError(f"Wrong state at {session} turn {i + 1}")
                saved = (dialogue._pack(state), load_profile(session)) if i in returns else None
                actual = send_turn(client, session, turn, ProgramExpected())
                meta = actual["agent"]
                if (
                    compact(actual) != ref["response"]
                    or meta["planner"] != ref["origin"]
                    or meta.get("plan") != ref["plan"]
                ):
                    raise ValueError(f"Different original response at {session} turn {i + 1}")
                if saved is None:
                    continue
                identity = None
                for arm in CONTROLS:
                    result, inputs = probe(client, saved, turn, model, arm)
                    if arm == "repeat":
                        identity = inputs
                    elif arm != "rules" and inputs != identity:
                        raise ValueError("Input changed before intervention")
                    records.append(
                        {
                            "episode": session,
                            "turn": i + 1,
                            "arm": arm,
                            "calls": len(inputs),
                            "planner": result["agent"]["planner"],
                            "plan": result["agent"].get("plan"),
                            "response": compact(result),
                        }
                    )
            print("Verified", session, len(turns), "turns,", len(returns), "returns", flush=True)
    return records


def regrade(cases, records, catalog):
    """Score the intervention on its own newly returned list and check every unmodified repeat."""
    totals = {arm: Counter() for arm in CONTROLS}
    requests = (
        (e.case["id"], i, distance, arm, e.case["turns"][i], e.rows[i])
        for e in cases
        for i, distance in time_away(e.case["turns"])
        for arm in CONTROLS
    )
    for (session, i, distance, arm, turn, ref), row in zip(requests, records, strict=True):
        if (session, i + 1, arm) != (row["episode"], row["turn"], row["arm"]):
            raise ValueError("Mismatched intervention")
        result = row["response"]
        planner = "local" if arm == "rules" else ref["origin"]
        if (
            row["planner"] != planner
            or row["calls"] != int(planner == "qwen")
            or result["agent"]["fallback"]
        ):
            raise ValueError("Unexpected planner or call count")
        passed = score(turn, result, catalog)
        if arm == "repeat" and (
            result != ref["response"] or row["plan"] != ref["plan"] or passed != ref["passed"]
        ):
            raise ValueError(f"Unstable repeat at {session} turn {i + 1}")
        counts = totals[arm]
        counts.update(
            requests=1,
            model=row["calls"],
            correct=int(passed),
            lost=int(ref["passed"] and not passed),
            gained=int(passed and not ref["passed"]),
            tools_changed=int(steps(result) != steps(ref["response"])),
            late=int(i >= 20),
            late_correct=int(i >= 20 and passed),
            distant=int(distance >= 10),
            distant_correct=int(distance >= 10 and passed),
        )
        if arm != "rules":
            counts["plan_changed"] += row["plan"] != ref["plan"]
    return totals


def report(totals):
    return (
        "\n\n".join(
            [
                "# Do the returns depend on the model?",
                (
                    "The [probe](../../../scripts/check_journey_decisions.py) repeats each category return from a private "
                    "copy of the preceding conversation and ranking profile. Only the original exchange advances the "
                    "session. The unmodified repeat must match the [original run](README.md) exactly. These are the same "
                    "conversations, so the counts do not add to the number of independent scripts."
                ),
                table(
                    [
                        "Control",
                        "Correct",
                        "On turn 21+",
                        "10+ turns away",
                        "Qwen calls",
                        "Gained",
                        "Lost",
                        "Plans changed",
                        "Tool sequences changed",
                    ],
                    [
                        [
                            arm,
                            f"{c['correct']}/{c['requests']}",
                            f"{c['late_correct']}/{c['late']}",
                            f"{c['distant_correct']}/{c['distant']}",
                            c["model"],
                            c["gained"],
                            c["lost"],
                            c.get("plan_changed", "n/a"),
                            c["tools_changed"],
                        ]
                        for arm, c in totals.items()
                    ],
                ),
                (
                    "The topics intervention hides the saved category names and their criteria from the model. "
                    "The message intervention hides the request from the Qwen encoder alone. The executor can still access "
                    "the saved filters and literal request in both controls. Without-program removes only the "
                    "new classifier for locations and operations. Qwen, the other classifiers, the service and "
                    "the saved history remain unchanged. The local rules control has no Qwen proposal. "
                    "A different proposal can invoke the same tools with different arguments."
                ),
                (
                    "Run `make check-itinerary-decisions` to repeat the live experiment. "
                    "Use `make verify-itineraries` to regrade the [recorded observations](decisions.jsonl.gz)."
                ),
            ]
        )
        + "\n"
    )


def run(*, verify=False, output=None):
    path = ARCHIVE / "protocol.json"
    protocol = json.loads(path.read_bytes())
    if (
        any(protocol.get(key) != value for key, value in signature().items())
        or sha(TASKS) != protocol["task_sha256"]
    ):
        raise ValueError("Service or measurement code changed")
    cases = chat.grade(ARCHIVE, protocol, versions=(ARCHIVE.name,), tasks=TASKS)[ARCHIVE.name]
    catalog = {str(p["id"]): p for p in load_catalog()}
    meta = {"study": ARCHIVE.name, "protocol_sha256": sha(path)}
    if output:
        if output.resolve().is_relative_to(ARCHIVE.parent.resolve()) or output.exists():
            raise ValueError("Choose a fresh directory outside eval/results")
        output.mkdir(parents=True)
    if verify:
        header, *records = chat.read(ARCHIVE, "decisions")
        if header != meta:
            raise ValueError("Wrong intervention study")
    else:
        records = record(cases)
    totals = regrade(cases, records, catalog)
    if output:
        chat.write(output, "decisions", [meta, *records])
        (output / "decisions.md").write_text(report(totals))
    elif verify and (ARCHIVE / "decisions.md").read_text() != report(totals):
        raise ValueError("Incorrect intervention report")
    elif (
        not verify
        and (ARCHIVE / "decisions.jsonl.gz").exists()
        and [meta, *records] != chat.read(ARCHIVE, "decisions")
    ):
        raise ValueError("A live intervention differs from its recording")
    print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--previous", action="store_true", help="Use the earlier policy and scripts")
    mode.add_argument("--verify", action="store_true", help="Regrade the recorded probes without inference")
    mode.add_argument("--record", type=Path, help="Save the new observations to an unused directory")
    args = parser.parse_args()
    if args.previous:
        # The earlier measurement code has no distance buckets. Run its
        # original command inside the release that introduced this option.
        replay_module("references", "scripts.check_journey_decisions", "--previous")
    else:
        run(verify=args.verify, output=args.record)
