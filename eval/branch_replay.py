"""Run each distinct setup once and execute all endings from the observed session.

Only text requests qualify. The serving model sees ordinary sessions. The
archive stores one row per HTTP request, with a link to any shared history.
"""

from __future__ import annotations

import json
import tempfile
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from backend import dialogue, qwen_policy
from backend.context_policy import CHECKPOINT

from . import context_study, transfer
from .context_study import instrument, write
from .dataset import load_queries
from .generalization import expand, sha


def schedule(cases):
    """Group by complete inputs and expected checks before looking at any predictions."""
    seen = {}
    for case in cases:
        turns = case["turns"]
        if len(turns) < 2 or any("say" not in t or "photo" in t or "click" in t for t in turns):
            raise ValueError("Expected multi-turn text requests")
        key = json.dumps(turns[:-1], ensure_ascii=False, sort_keys=True)
        parent = seen.setdefault(key, case["id"])
        yield parent, case if parent == case["id"] else {**case, "turns": turns[-1:]}


def local_control(stack, cases, arm):
    """Change only the readouts in the last forward, including when a setup already failed."""
    events = instrument(stack, cases, arm)
    predict = qwen_policy.QwenPolicy.predict

    def ablate(policy, context, text):
        if not events[-1]["final"]:
            return predict(policy, context, text)
        events[-1]["spans_removed"] = True
        with patch.object(policy.context, "spans", {}):
            return predict(policy, context, text)

    stack.enter_context(patch.object(qwen_policy.QwenPolicy, "predict", ablate))
    return events


def record(folder, arm, source):
    cases = expand(load_queries(source))
    parents, branches = zip(*schedule(cases), strict=True)
    roots = {case["id"]: parent for parent, case in zip(parents, branches, strict=True)}
    probes = {case["id"]: case["turns"][-1] for case in branches}
    lengths = {case["id"]: len(case["turns"]) for case in cases}
    saved = {}
    folder.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        tmp = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=folder)))
        install = local_control if arm == "no-spans" else instrument
        events = install(stack, branches, arm)
        send = transfer.send_turn

        def submit(client, session, turn, expected):
            # The original (unmodified) prefix is sent through /chat.
            # Take a copy immediately before its first ending. Rebuild
            # every sibling with the existing session storage codec.
            if turn is probes[session]:
                parent = roots[session]
                if parent == session:
                    state = dialogue.recall(session)
                    saved[parent] = dialogue._pack(state)
                else:
                    state = dialogue._unpack(saved[parent])
                    if session in dialogue.CONVERSATION_MEMORY:
                        raise ValueError("Branch has residual history")
                    dialogue.CONVERSATION_MEMORY[session] = state
                if state.turn != lengths[session] - 1:
                    raise ValueError("Expired or incomplete setup")
            response = send(client, session, turn, expected)
            events[-1]["observed_turn"] = response["agent"]["turn"]
            return response

        stack.enter_context(patch.object(transfer, "send_turn", submit))
        transfer.record("qwen", tmp, branches, sha(source))
        meta, *rows = load_queries(tmp / "qwen.jsonl")
    for row, event in zip(rows, events, strict=True):
        key = row["episode"]
        if ("actual" in event) != bool(row["calls"]):
            raise ValueError("Missing model observation")
        row["observed_turn"] = event.pop("observed_turn")
        row["history"] = event if row["calls"] else None
        if roots[key] != key:
            if row["turn"] != 1:
                raise ValueError("Expected just one follow-up per branch")
            row["shared_setup"] = roots[key]
            row["turn"] = lengths[key]
    meta.update(
        variant=arm,
        study_sha256=sha(Path(context_study.__file__)),
        branch_sha256=sha(Path(__file__)),
        context_sha256=sha(CHECKPOINT),
        requests=len(rows),
        setups=len(saved),
    )
    write(folder, arm, [meta, *rows])


def unfold(cases, records):
    """Expand only for per-path scoring. Reused observations never count as new forwards."""
    stream = iter(records)
    observed = {}
    for parent, case in schedule(cases):
        key = case["id"]
        if key != parent:
            for row in observed[parent]:
                yield {**row, "episode": key, "reused_from": parent}
        else:
            observed[key] = []
        for i in range(len(case["turns"])):
            row = next(stream, None)
            shared = parent if parent != key else None
            n = len(observed[parent]) + 1 if shared else i + 1
            if (
                not row
                or row.get("shared_setup") != shared
                or "reused_from" in row
                or row["episode"] != key
                or row["turn"] != n
                or row["observed_turn"] != n
            ):
                raise ValueError(f"Missing or mislinked observation {key}/{n}")
            if i + 1 < len(case["turns"]):
                observed[key].append(row)
            yield row
    if next(stream, None) is not None:
        raise ValueError("Surplus branch observations")
