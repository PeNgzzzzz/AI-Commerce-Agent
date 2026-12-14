"""Run separate end-to-end dialogues for local, validated model and fallback policies."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
from contextlib import ExitStack
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

from backend.config import get_settings
from backend.embeddings import load_catalog
from backend.planning import Planner, PlanRejected

from .eval_agent import Expected, agent_client, send_turn
from .planner_models import CALL_PREFIX, QWEN, REVISION, Meter, Qwen, openai_provider
from .planner_report import POLICIES, SUITES, fingerprint, render, scenarios

PROFILES = ("lexical", "rules", "ltr-guarded")


def planner_digest():
    """Identify the planner implementation used across the two suites."""
    root = Path(__file__).resolve().parents[1]
    digest = hashlib.sha256()
    for path in (
        "backend/agent.py",
        "backend/constraints.py",
        "backend/dialogue.py",
        "backend/planning.py",
        "backend/shopping_language.py",
        "backend/shopping_responses.py",
        "eval/planner_models.py",
    ):
        digest.update(path.encode())
        digest.update((root / path).read_bytes())
    return digest.hexdigest()


def compact(response):
    # Retain enough to re-score the observations. No prompt, model prose, file path or session ID.
    return {
        "agent": {
            key: response["agent"][key]
            for key in (
                "steps",
                "filters",
                "visible_ids",
                "visual",
                "focus",
                "compared",
                "selected",
                "pending",
                "fallback",
            )
        },
        "products": [
            {key: p[key] for key in ("id", "name", "price", "rating", "color", "inventory_status")}
            for p in response["products"]
        ],
    }


def run_arm(policy, profile, cases, meter):
    planner = None if policy == "local" else Planner("model", meter, fallback=policy == "hybrid")
    catalog = {str(p["id"]): p for p in load_catalog()}
    with agent_client(profile, planner=planner) as client:
        for episode in cases:
            expected = Expected()
            for i, turn in enumerate(episode["turns"], 1):
                start_call = len(meter.calls) if planner else 0
                start = perf_counter()
                try:
                    response = send_turn(client, episode["id"], turn, expected)
                except PlanRejected:
                    response = None
                ms = round((perf_counter() - start) * 1000, 3)
                if response is not None:
                    expected.score(turn, response, catalog)
                yield {
                    "policy": policy,
                    "episode": episode["id"],
                    "turn": i,
                    "ms": ms,
                    "calls": meter.calls[start_call:] if planner else [],
                    "response": compact(response) if response is not None else None,
                }
                if response is None:
                    # There is no committed observation to which a later ordinal could refer.
                    break


def run(args, output):
    settings = get_settings()
    cases = scenarios(args.profile, args.limit, args.suite)
    policies = POLICIES[:1] if args.provider == "local" else POLICIES
    max_calls = args.max_calls or 4 * sum(len(e["turns"]) for e in cases)
    metadata = {
        "provider": args.provider,
        "profile": args.profile,
        "suite": args.suite,
        "limit": args.limit,
        "inputs": fingerprint(args.suite),
        "planner_sha256": planner_digest(),
        "python": platform.python_version(),
        "system": platform.system(),
        "machine": platform.machine(),
        "prices": args.usd_per_million,
        "max_calls": max_calls,
    }
    if args.profile != "lexical":
        metadata["clip"] = settings.clip_model_name
        metadata["engine"] = settings.vector_engine
    if args.profile == "ltr-guarded":
        metadata["ranker_sha256"] = hashlib.sha256(
            (settings.ltr_model_dir / "model.txt").read_bytes()
        ).hexdigest()
    with ExitStack() as stack:
        meter = None
        if args.provider == "openai":
            if not settings.openai_api_key:
                raise SystemExit("Set OPENAI_API_KEY before running the optional paid comparison.")
            from openai import OpenAI

            client = stack.enter_context(OpenAI(api_key=settings.openai_api_key, max_retries=0))
            metadata["model"] = settings.chat_model
            meter = Meter(openai_provider(client), max_calls)
        elif args.provider == "qwen":
            import torch

            metadata.update(
                model=QWEN,
                revision=REVISION,
                tool_prefix=CALL_PREFIX,
                torch=version("torch"),
                transformers=version("transformers"),
                threads=torch.get_num_threads(),
            )
            meter = Meter(Qwen(), max_calls)
        output.parent.mkdir(parents=True, exist_ok=True)
        partial = output.with_suffix(".partial")
        with partial.open("w", encoding="utf-8") as stream:
            print(json.dumps(metadata), file=stream, flush=True)
            for policy in policies:
                for row in run_arm(policy, args.profile, cases, meter):
                    print(
                        json.dumps(row, ensure_ascii=False, separators=(",", ":")), file=stream, flush=True
                    )
                    if row["turn"] == 1:
                        print(policy, row["episode"], len(meter.calls) if meter else 0, flush=True)
        partial.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=tuple(SUITES), default="standard")
    parser.add_argument("--profile", choices=PROFILES, default="lexical")
    parser.add_argument("--provider", choices=("local", "qwen", "openai"), default="local")
    parser.add_argument("--limit", type=int, help="Only the first N scenarios")
    parser.add_argument("--max-calls", type=int, help="Hard request cap shared across both model policies")
    parser.add_argument("--usd-per-million", nargs=3, type=float, metavar=("INPUT", "CACHED", "OUTPUT"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--verify", action="store_true", help="Only replay a saved report")
    args = parser.parse_args()
    if args.output.suffix != ".jsonl":
        parser.error("--output must name a .jsonl file")
    if not args.verify:
        if any(n is not None and n < 1 for n in (args.max_calls, args.limit)):
            parser.error("Use positive limits")
        if args.usd_per_million and (
            args.provider != "openai" or any(not math.isfinite(x) or x < 0 for x in args.usd_per_million)
        ):
            parser.error("Supply three nonnegative prices only with --provider openai")
        run(args, args.output)
    report = render(args.output)
    path = args.output.with_suffix(".md")
    if args.verify:
        if path.read_text(encoding="utf-8") != report:
            raise SystemExit("Planner report does not match the recorded calls")
    else:
        path.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
