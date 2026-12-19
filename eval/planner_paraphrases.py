"""Check whether category interpretation helps or hurts existing indirect search requests."""

import argparse
import hashlib
import json
from pathlib import Path

from backend.config import get_settings
from backend.embeddings import load_catalog
from backend.planning import Planner

from .agent_search import chat
from .build_queries import BENCHMARK
from .dataset import load_queries
from .eval_agent import agent_client
from .planner_benchmark import planner_digest
from .planner_models import QWEN, REVISION, Meter, Qwen


def prompts():
    return [r for r in load_queries(BENCHMARK) if r["mode"] == "text" and r["task"] == "paraphrase"]


def run(path):
    settings = get_settings()
    queries = prompts()
    data = [{"id": q["id"]} for q in queries]
    meter = Meter(Qwen(), len(queries))
    for arm in ("local", "selective"):
        planner = Planner("qwen", meter, selective=True) if arm == "selective" else None
        with agent_client("ltr-guarded", personalize=False, planner=planner) as client:
            for query, row in zip(queries, data, strict=True):
                start = len(meter.calls)
                _, ids = chat(client, query["id"], query["query"])
                row[arm] = {"ids": ids, "calls": len(meter.calls) - start}
    meta = {
        "planner_sha256": planner_digest(),
        "ranker_sha256": hashlib.sha256((settings.ltr_model_dir / "model.txt").read_bytes()).hexdigest(),
        "benchmark": hashlib.sha256(BENCHMARK.read_bytes()).hexdigest(),
        "model": QWEN,
        "revision": REVISION,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in [meta, *data]), encoding="utf-8")


def replay(path):
    meta, *data = load_queries(path)
    if meta["benchmark"] != hashlib.sha256(BENCHMARK.read_bytes()).hexdigest():
        raise ValueError("Search benchmark changed")
    catalog = {str(p["id"]) for p in load_catalog()}
    for query, row in zip(prompts(), data, strict=True):
        if query["id"] != row["id"]:
            raise ValueError("Paraphrase order changed")
        for arm in ("local", "selective"):
            record = row[arm]
            ids = record["ids"]
            if len(set(ids)) != len(ids) or len(ids) > 3 or not set(ids) <= catalog:
                raise ValueError("Invalid ranked IDs")
            if record["calls"] not in ((0, 1) if arm == "selective" else (0,)):
                raise ValueError("Unexpected model use")
            relevant = set(query["relevance"])
            record.update(
                hit=bool(relevant.intersection(ids)),
                three=len(relevant.intersection(ids)) == 3,
            )
    return meta, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    run(args.output)
    _, rows = replay(args.output)
    for arm in ("local", "selective"):
        print(arm, len(rows), {k: sum(r[arm][k] for r in rows) for k in ("hit", "three", "calls")})


if __name__ == "__main__":
    main()
