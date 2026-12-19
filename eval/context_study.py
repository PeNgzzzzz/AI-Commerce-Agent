"""Run paired model versions and interventions on one frozen file of shopping requests."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from contextlib import ExitStack
from dataclasses import asdict, replace
from pathlib import Path
from unittest.mock import patch

from backend import context_policy, qwen_policy
from backend.context_policy import CHECKPOINT, Context

from . import transfer
from .context_protocol import (
    ADAPTERS,
    ARTIFACT,
    BASELINES,
    STUDIES,
    TASKS,
    previous,
    select_study,
    signatures,
)
from .dataset import load_queries
from .generalization import expand, sha
from .transfer_snapshot import snapshot


def packed(directory, arm):
    return directory / (arm + ".jsonl.gz")


def write(directory, arm, rows):
    path = packed(directory, arm)
    partial = path.with_suffix(".partial")
    with partial.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as f:
        for row in rows:
            f.write((json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode())
    partial.replace(path)


def read(directory, arm):
    with gzip.open(packed(directory, arm), "rt", encoding="utf-8") as file:
        return [json.loads(row) for row in file]


def context_digest(ctx):
    data = asdict(ctx)
    # Preserve the exact empty and scene-only digests from earlier studies.
    for key in ("topics", "original", "opening", "selection"):
        if key in data and not data[key]:
            del data[key]
    return hashlib.sha256(json.dumps(data, default=sorted, sort_keys=True).encode()).hexdigest()


def recent_only(state):
    """Keep the sixth policy's memory, removing only the four new fields."""
    return replace(state, topics=(), first_priority=None, opening=(), selection=())


def session_snapshot(state):
    """Auditable state before an intervention. Exclude transcripts, products and embeddings."""
    # The Qwen input uses relations to named searches. This extra digest
    # also checks the actual stored filters used by the executor on each worker.
    settings = [asdict(t) for t in state.topics]
    digest = hashlib.sha256(json.dumps(settings, default=sorted, sort_keys=True).encode()).hexdigest()
    return {
        "first_priority": state.first_priority,
        "last_priority": state.last_priority,
        "opening": list(state.opening),
        "selection": list(state.selection),
        "winner": state.winner,
        "topics": [topic.article for topic in state.topics],
        **({"settings_sha256": digest} if settings else {}),
    }


def previous_module(stack, root, name):
    """Load a verified former adapter with the current state transitions and validators."""
    path = root / "backend" / (name + ".py")
    spec = importlib.util.spec_from_file_location("backend._previous_" + name, path)
    module = importlib.util.module_from_spec(spec)
    # Dataclasses look up postponed type annotations via the module registry.
    sys.modules[spec.name] = module
    stack.callback(sys.modules.pop, spec.name)
    spec.loader.exec_module(module)
    return module


def same_backend_control(stack, root, arm):
    if arm in ADAPTERS:
        old = previous_module(stack, root, "context_policy")
        stack.enter_context(patch.object(context_policy, "ContextReadout", old.ContextReadout))
        stack.enter_context(patch.object(context_policy, "Context", old.Context))
    adapter = previous_module(stack, root, "qwen_policy")
    stack.enter_context(patch.object(qwen_policy, "QwenPolicy", adapter.QwenPolicy))


def instrument(stack, cases, arm):
    """Intervene only on the final turn. Track the exact inputs to each forward."""
    probes = {case["id"]: case["turns"][-1] for case in cases}
    send = transfer.send_turn
    predict = qwen_policy.QwenPolicy.predict
    model_plan = transfer.agent.ShoppingTurn.model_plan
    events = []

    def submit(client, session, turn, expected):
        events.append({"final": turn is probes[session]})
        return send(client, session, turn, expected)

    def plan(turn, *, after_search):
        if not after_search:
            events[-1]["session"] = session_snapshot(turn.state)
        if not after_search and events[-1]["final"]:
            full = Context.observe(turn.state)
            recent = recent_only(turn.state)
            events[-1].update(before=context_digest(full), recent=context_digest(Context.observe(recent)))
            if arm == "recent-only":
                # Apply only at the actual model boundary. Direct actions
                # (e.g. explicit consent) must keep the original state.
                decide = turn.policy.decide

                def limited(state, text):
                    turn.state = recent_only(state)
                    return decide(turn.state, text)

                turn.policy = replace(turn.policy, decide=limited)
        return model_plan(turn, after_search=after_search)

    def observe(self, context, text):
        event = events[-1]
        if "actual" in event:
            raise ValueError("Multiple model requests for one shopping turn")
        applied = context
        if event["final"] and arm == "without-history":
            applied = Context()
        if event["final"] and arm == "scene-only":
            applied = Context(mode=context.mode)
        actual = event.pop("before", context_digest(context))
        event.update(mode=context.mode, actual=actual, used=context_digest(applied))
        return predict(self, applied, text)

    stack.enter_context(patch.object(transfer, "send_turn", submit))
    stack.enter_context(patch.object(transfer.agent.ShoppingTurn, "model_plan", plan))
    stack.enter_context(patch.object(qwen_policy.QwenPolicy, "predict", observe))
    return events


def run(directory, arm, tasks=TASKS):
    cases = expand(load_queries(tasks))
    directory.mkdir(parents=True, exist_ok=True)
    events = None
    with ExitStack() as stack:
        target = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=directory))).resolve()
        if arm in {"previous", "previous-heads", *ADAPTERS, *BASELINES}:
            version = (
                BASELINES[arm].name
                if arm in BASELINES
                else ADAPTERS[arm].name
                if arm in ADAPTERS
                else "final"
            )
            restored = stack.enter_context(snapshot(version))
        if arm == "previous" or arm in BASELINES:
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "eval.transfer",
                    "--arm",
                    "qwen",
                    "--tasks",
                    str(tasks.resolve()),
                    "--dir",
                    str(target),
                ],
                env=dict(
                    os.environ,
                    PYTHONPATH=".",
                    USE_MOCK_OPENAI="true",
                    HF_HUB_OFFLINE="1",
                    AUTO_BUILD_INDEXES="false",
                ),
                cwd=restored,
                check=True,
            )
        else:
            if arm in {"previous-heads", *ADAPTERS}:
                same_backend_control(stack, restored, arm)
            else:
                events = instrument(stack, cases, arm)
            transfer.record("qwen", target, cases, sha(tasks))
        meta, *rows = load_queries(target / "qwen.jsonl")
    if events is not None:
        for row, event in zip(rows, events, strict=True):
            if ("actual" in event) != bool(row["calls"]):
                raise ValueError("Context record disagrees with transformer call count")
            row["history"] = event if row["calls"] else None
    elif arm == "previous" or arm in BASELINES:
        baseline = previous() if arm == "previous" else json.loads(BASELINES[arm].protocol.read_text())
        if meta["planner_sha256"] != baseline["planner_sha256"]:
            raise ValueError("Previous arm did not run the archived version")
    elif arm in ADAPTERS:
        baseline = json.loads(ADAPTERS[arm].protocol.read_text())
        meta["adapter_sha256"] = baseline["code_sha256"]["backend/qwen_policy.py"]
        meta["context_sha256"] = baseline["context_sha256"]
    else:
        meta["adapter_sha256"] = previous()["code_sha256"]["backend/qwen_policy.py"]
    meta.update(variant=arm, study_sha256=sha(Path(__file__)))
    if events is not None:
        meta.update(context_sha256=sha(CHECKPOINT))
    write(directory, arm, [meta, *rows])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path)
    parser.add_argument("--arm", choices=sorted({arm for s in STUDIES for arm in s.arms}))
    args, study = select_study(parser)
    directory = args.dir or ARTIFACT.with_name(study.name)
    protocol = json.loads(study.protocol.read_text())
    if args.arm and args.arm not in study.arms:
        parser.error("Unknown arm for this sample")
    if sha(study.tasks) != protocol["task_sha256"]:
        raise ValueError("The test set has changed")
    for pid, digest in protocol["photo_sha256"].items():
        if sha(TASKS.parents[1] / "dataset" / "images" / f"{pid}.jpg") != digest:
            raise ValueError("The test images have changed")
    archive = directory.resolve() == study.archive.resolve()
    if archive and any(protocol[k] != v for k, v in signatures(study).items()):
        raise ValueError("Published scores require the frozen model")
    if not archive and any(directory.resolve().is_relative_to(s.archive.resolve()) for s in STUDIES):
        parser.error("Write replays outside the archived results")
    for arm in [args.arm] if args.arm else study.arms:
        if archive and packed(directory, arm).exists():
            raise ValueError("Published results cannot be overwritten")
        print("Running", arm, flush=True)
        run(directory, arm, study.tasks)


if __name__ == "__main__":
    main()
