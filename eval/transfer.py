"""Matched offline runs. This entry point also runs with the previous backend on PYTHONPATH."""

from __future__ import annotations

import argparse
import json
import platform
from contextlib import ExitStack
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from backend import agent
from backend.config import get_settings
from backend.embeddings import load_catalog
from eval.build_queries import CATALOG
from eval.dataset import load_queries
from eval.eval_agent import Expected, agent_client, send_turn
from eval.generalization import PROFILE, expand, sha
from eval.planner_benchmark import compact, planner_digest, run_arm
from eval.planner_models import QWEN, REVISION, Meter, Qwen

TASKS = Path(__file__).with_name("transfer_tasks.jsonl")
SAVED = Path(__file__).with_name("results") / "transfer"
ARMS = ("original-selective", "original-hybrid", "rules", "selective", "qwen")
STRATEGIES = {
    "rules": "local",
    "selective": "selective",
    "original-selective": "selective",
    "original-hybrid": "hybrid",
}
ARTIFACT = Path("backend/.artifacts/eval/transfer")


def forward_run(cases):
    """Use the serving configuration. Count actual passes at the Qwen transformer boundary."""
    from backend import qwen_policy

    catalog = {str(p["id"]): p for p in load_catalog()}
    calls = []
    model = qwen_policy.QwenPolicy()
    start = 0.0

    def begin(module, args):
        nonlocal start
        start = perf_counter()

    def observe(module, args, output):
        calls.append({"name": "plan_shopping", "ms": round((perf_counter() - start) * 1000, 3)})

    with ExitStack() as stack:
        client = stack.enter_context(agent_client(PROFILE))
        stack.enter_context(patch.object(agent.settings, "local_planner", "qwen"))
        stack.enter_context(patch.object(agent.settings, "planner_routing", "model"))
        stack.enter_context(patch.object(qwen_policy, "_policy", model))
        stack.callback(model.qwen.model.model.register_forward_pre_hook(begin).remove)
        stack.callback(model.qwen.model.model.register_forward_hook(observe).remove)
        for case in cases:
            expected = Expected()
            for i, turn in enumerate(case["turns"], 1):
                offset = len(calls)
                started = perf_counter()
                response = send_turn(client, case["id"], turn, expected)
                ms = round((perf_counter() - started) * 1000, 3)
                expected.score(turn, response, catalog)
                meta = response["agent"]
                yield {
                    "policy": "qwen",
                    "episode": case["id"],
                    "turn": i,
                    "ms": ms,
                    "calls": calls[offset:],
                    "origin": meta["planner"],
                    "plan": meta.get("plan"),
                    "response": compact(response),
                }


def record(arm, directory, cases, task_sha):
    settings = get_settings()
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{arm}.jsonl"
    tmp = path.with_suffix(".partial")
    metadata = {
        "arm": arm,
        "profile": PROFILE,
        "started": datetime.now(UTC).isoformat(),
        "planner_sha256": planner_digest(),
        "task_sha256": task_sha,
        "catalog_sha256": sha(CATALOG),
        "ranker_sha256": sha(settings.ltr_model_dir / "model.txt"),
        "clip": settings.clip_model_name,
        "engine": settings.vector_engine,
        "runner_sha256": sha(Path(__file__)),
        "scorer_sha256": sha(Path(__file__).with_name("eval_agent.py")),
        "python": platform.python_version(),
    }
    total = sum(len(c["turns"]) for c in cases)
    if arm != "rules":
        import torch

        metadata.update(
            model=QWEN,
            revision=REVISION,
            torch=version("torch"),
            transformers=version("transformers"),
            threads=torch.get_num_threads(),
        )
    if arm == "qwen":
        from backend.qwen_policy import WEIGHTS

        metadata["readout_sha256"] = sha(WEIGHTS)
        observations = forward_run(cases)
    else:
        provider = STRATEGIES[arm]
        meter = None if provider == "local" else Meter(Qwen(), total * 2)
        observations = run_arm(provider, PROFILE, cases, meter)

    calls = 0
    with tmp.open("w", encoding="utf-8") as stream:
        print(json.dumps(metadata), file=stream, flush=True)
        for i, row in enumerate(observations, 1):
            calls += len(row["calls"])
            print(json.dumps(row, separators=(",", ":"), ensure_ascii=False), file=stream, flush=True)
            if i % 10 == 0 or i == total:
                print(arm, i, "/", total, "turns,", calls, "calls", flush=True)
    if i != total:
        raise ValueError("Incomplete run")
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", choices=ARMS, default="qwen")
    parser.add_argument("--tasks", type=Path, default=TASKS)
    parser.add_argument("--dir", type=Path, default=ARTIFACT)
    args = parser.parse_args()
    cases = expand(load_queries(args.tasks))
    if not cases:
        parser.error("At least one task is required")
    record(args.arm, args.dir, cases, sha(args.tasks))


if __name__ == "__main__":
    main()
