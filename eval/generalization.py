"""Run matched EN/ZH shopping tasks in new sessions using the existing planner benchmark."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
from datetime import UTC, datetime
from pathlib import Path

from backend.config import get_settings

from .build_queries import CATALOG
from .dataset import load_queries
from .planner_benchmark import planner_digest, run_arm
from .planner_models import CALL_PREFIX, QWEN, REVISION, Meter, Qwen

TASKS = Path(__file__).with_name("generalization_tasks.jsonl")
SAVED = Path(__file__).with_name("results") / "generalization"
POLICIES = ("local", "selective", "hybrid", "model")
LANGUAGES = ("en", "zh")
WORDING = ("direct", "conversational")
PROFILE = "ltr-guarded"


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def expand(tasks):
    """Only the final request varies within each (task, language) pair."""
    cases = []
    for task in tasks:
        for language in LANGUAGES:
            for i, phrasing in enumerate(WORDING):
                turns = []
                for turn in [*task["setup"], task["probe"]]:
                    fields = {k: v for k, v in turn.items() if k not in LANGUAGES}
                    if language in turn:
                        text = turn[language]
                        fields["say"] = text[i] if isinstance(text, list) else text
                    turns.append(fields)
                cases.append(
                    {
                        "id": f"g-{len(cases) + 1:03}",
                        "task": task["id"],
                        "family": task["family"],
                        "language": language,
                        "wording": phrasing,
                        "turns": turns,
                    }
                )
    return cases


def record(policy, directory):
    settings = get_settings()
    cases = expand(load_queries(TASKS))
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{policy}.jsonl"
    tmp = path.with_suffix(".partial")
    total = sum(len(c["turns"]) for c in cases)
    meta = {
        "policy": policy,
        "profile": PROFILE,
        "started": datetime.now(UTC).isoformat(),
        "planner_sha256": planner_digest(),
        "task_sha256": sha(TASKS),
        "catalog_sha256": sha(CATALOG),
        "ranker_sha256": sha(settings.ltr_model_dir / "model.txt"),
        "clip": settings.clip_model_name,
        "engine": settings.vector_engine,
        "python": platform.python_version(),
        "runner_sha256": sha(Path(__file__)),
        "scorer_sha256": sha(Path(__file__).with_name("eval_agent.py")),
    }
    meter = None
    if policy != "local":
        from importlib.metadata import version

        import torch

        meta.update(
            model=QWEN,
            revision=REVISION,
            tool_prefix=CALL_PREFIX,
            torch=version("torch"),
            transformers=version("transformers"),
            threads=torch.get_num_threads(),
        )
        meter = Meter(Qwen(), total if policy == "selective" else 2 * total)
    with tmp.open("w", encoding="utf-8") as stream:
        print(json.dumps(meta), file=stream, flush=True)
        for row in run_arm(policy, PROFILE, cases, meter):
            print(json.dumps(row, ensure_ascii=False, separators=(",", ":")), file=stream, flush=True)
            if row["turn"] == 1:
                print(policy, row["episode"], "calls", len(meter.calls) if meter else 0, flush=True)
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", choices=POLICIES, default="local")
    parser.add_argument("--dir", type=Path, default=Path("backend/.artifacts/eval/generalization"))
    args = parser.parse_args()
    record(args.policy, args.dir)


if __name__ == "__main__":
    main()
