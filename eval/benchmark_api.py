"""Compare a disabled and cold-starting text-vector cache on a local offline API."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

from prometheus_client.parser import text_string_to_metric_families

from backend.config import get_settings

from .build_queries import BENCHMARK
from .dataset import load_queries
from .service import local_api

SEED = 42
SIZE = 512


def workloads() -> dict[str, list[str]]:
    queries = [
        r["query"]
        for r in load_queries(BENCHMARK)
        if r["mode"] == "text" and r["split"] == "dev" and not r.get("expect_empty")
    ]
    rng = random.Random(SEED)
    rng.shuffle(queries)
    if len(set(queries[:200])) != 200:
        raise ValueError("Need 200 distinct development queries")
    # Disjoint inputs. Every repeated vector starts cold once per run.
    batches = {
        "warmup": queries[:8],
        "unique": queries[8:128],
        "mixed": queries[128:176] + queries[176:188] * 6,
        "repeated": queries[188:200] * 10,
    }
    for batch in batches.values():
        rng.shuffle(batch)
    return batches


def lookups(client) -> Counter:
    response = client.get("/metrics")
    response.raise_for_status()
    return Counter(
        {
            sample.labels["result"]: int(sample.value)
            for family in text_string_to_metric_families(response.text)
            for sample in family.samples
            if sample.name == "commerce_embedding_lookups_total"
        }
    )


def request(client, message: str) -> tuple[float, dict]:
    # A fresh session makes cache hits independent of dialogue reuse.
    headers = {"X-Session-Id": uuid4().hex}
    start = time.perf_counter()
    reply = client.post("/chat", headers=headers, json={"message": message, "expected_turn": 0})
    duration = (time.perf_counter() - start) * 1000
    reply.raise_for_status()
    result = reply.json()
    agent = result["agent"]
    if agent["turn"] != 1 or agent["fallback"] or agent["steps"][0]["name"] != "search_products":
        raise ValueError("Expected one successful offline search per request")
    return round(duration, 3), {
        "ids": [str(p["id"]) for p in result["products"]],
        "steps": agent["steps"],
        "filters": agent["filters"],
    }


def run_batch(client, pool, texts: list[str]) -> dict:
    before = lookups(client)
    start = time.perf_counter()
    results = list(pool.map(lambda message: request(client, message), texts))
    elapsed = time.perf_counter() - start
    cache = lookups(client) - before
    if sum(cache.values()) != len(results):
        raise ValueError("Unexpected number of text vector lookups.")
    decisions = json.dumps([data for _, data in results], sort_keys=True)
    return {
        "elapsed_s": round(elapsed, 6),
        "latency_ms": [latency for latency, _ in results],
        "lookups": dict(cache),
        "decisions_sha256": hashlib.sha256(decisions.encode()).hexdigest(),
    }


def run(options) -> dict:
    batches = workloads()
    runs = []
    for iteration in range(options.repeats):
        # Reverse the order every other time. Give each arm a new process.
        for size in (SIZE, 0) if iteration % 2 else (0, SIZE):
            print(f"Trial {iteration + 1} with embedding cache size {size}", flush=True)
            with (
                local_api(ranker=options.ranker, cache_size=size, shared=options.redis) as client,
                ThreadPoolExecutor(max_workers=options.concurrency) as pool,
            ):
                for name, texts in batches.items():
                    batch = run_batch(client, pool, texts)
                    if name == "warmup":
                        continue
                    runs.append({"trial": iteration + 1, "workload": name, "capacity": size, **batch})
                    print(
                        name, batch["lookups"], round(len(texts) / batch["elapsed_s"], 1), "req/s", flush=True
                    )
    settings = get_settings()
    return {
        "platform": f"{platform.system()} {platform.machine()} ({os.cpu_count()} logical CPUs)",
        "python": sys.version.split()[0],
        "torch": version("torch"),
        "engine": settings.vector_engine,
        "clip": settings.clip_model_name,
        "omp_threads": os.environ.get("OMP_NUM_THREADS"),
        "ranker": options.ranker,
        "sessions": "redis" if options.redis else "memory",
        "concurrency": options.concurrency,
        "repeats": options.repeats,
        "dataset_sha256": hashlib.sha256(BENCHMARK.read_bytes()).hexdigest(),
        "runs": runs,
    }


def percentile(samples: list[float], q: float) -> float:
    return sorted(samples)[math.ceil(len(samples) * q) - 1]


def report(data: dict) -> str:
    if data["dataset_sha256"] != hashlib.sha256(BENCHMARK.read_bytes()).hexdigest():
        raise ValueError("Benchmark changed since the timing run.")
    batches = workloads()
    if data["repeats"] < 1 or len(data["runs"]) != 6 * data["repeats"]:
        raise ValueError("Expected a matched pair of cache runs for each workload and trial.")
    lines = [
        "# Local shopping API latency",
        "",
        (
            f"One Uvicorn process with {data['concurrency']} concurrent clients over a private Unix socket. "
            f"Sessions use {data['sessions']}. Each request opens a new session and runs one text search. "
            f"The local planner uses {data['clip']} with {data['engine']} and the {data['ranker']} ranker."
        ),
        "",
        (
            f"Measured on {data['platform']} with Python {data['python']}, torch {data['torch']} "
            f"and OMP_NUM_THREADS={data['omp_threads']}. Each arm ran {data['repeats']} times, "
            "alternating order and starting a new process each time."
        ),
        "",
        "| Workload | Cache | Requests | Hits | Merged waits | p50 ms | p95 ms | p99 ms | Requests/s |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    comparisons = 0
    for workload, texts in batches.items():
        if workload == "warmup":
            continue
        runs = [r for r in data["runs"] if r["workload"] == workload]
        if len({r["decisions_sha256"] for r in runs}) != 1:
            raise ValueError(f"Ordered IDs, filters or tool decisions changed for {workload}.")
        for capacity in (0, SIZE):
            group = [r for r in runs if r["capacity"] == capacity]
            if sorted(r["trial"] for r in group) != list(range(1, data["repeats"] + 1)):
                raise ValueError("Missing or duplicated trials")
            counts = Counter()
            for row in group:
                observed = Counter(row["lookups"])
                if (
                    len(row["latency_ms"]) != len(texts)
                    or not all(math.isfinite(value) and value > 0 for value in row["latency_ms"])
                    or not math.isfinite(row["elapsed_s"])
                    or row["elapsed_s"] <= 0
                    or sum(observed.values()) != len(texts)
                    or any(n < 0 for n in observed.values())
                ):
                    raise ValueError("Incomplete workload")
                if capacity:
                    if set(observed) - {"hit", "miss", "coalesced"} or observed["miss"] != len(set(texts)):
                        raise ValueError("The enabled cache did not encode each distinct text exactly once.")
                elif observed != {"disabled": len(texts)}:
                    raise ValueError("Expected the uncached baseline.")
                counts.update(observed)
            samples = [ms for r in group for ms in r["latency_ms"]]
            rate = len(samples) / sum(r["elapsed_s"] for r in group)
            p50, p95, p99 = (percentile(samples, p) for p in (0.5, 0.95, 0.99))
            lines.append(
                f"| {workload} | {'on' if capacity else 'off'} | {len(samples)} | {counts['hit']} | "
                f"{counts['coalesced']} | {p50:.2f} | {p95:.2f} | {p99:.2f} | {rate:.1f} |"
            )
            if capacity:
                comparisons += len(samples)
    lines.extend(
        [
            "",
            (
                f"All {comparisons} paired searches returned identical ordered product IDs, tools and filters. "
                "The runner stops on an HTTP error, a fallback or an unexpected tool."
            ),
            "",
            (
                "Each run warms the model on eight separate prompts, then sends three disjoint batches "
                "of 120 development queries. Unique uses 120 distinct texts. Mixed uses 48 singletons and "
                "12 prompts repeated six times each. Repeated uses 12 prompts ten times each. The first "
                "lookup of each prompt is included. Merged waits share another in-flight encoding."
            ),
            "",
            (
                "Percentiles are nearest ranks over pooled client timings. Throughput divides total requests "
                "by total batch time. This excludes startup, browser rendering, external networking, images "
                "and paid services. The synthetic repetition rates do not estimate production traffic."
            ),
            "",
            f"Benchmark SHA-256 `{data['dataset_sha256']}`. Sampling seed {SEED}.",
        ]
    )
    return "\n".join(lines) + "\n"


def verify() -> None:
    folder = Path(__file__).with_name("results")
    for stem in ("api-redis", "api-redis-omp2"):
        data = json.loads((folder / f"{stem}.json").read_text(encoding="utf-8"))
        if report(data) != (folder / f"{stem}.md").read_text(encoding="utf-8"):
            raise ValueError(f"Report for {stem} differs from its samples.")
        print(f"{stem}: verified {sum(len(r['latency_ms']) for r in data['runs'])} requests")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--redis", action="store_true")
    parser.add_argument("--ranker", choices=("rules", "ltr-guarded"), default="rules")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--verify", action="store_true", help="Recompute the two saved reports offline")
    options = parser.parse_args()
    if options.verify:
        verify()
        return
    if not options.output or not options.report:
        parser.error("Provide --output and --report for a new run.")
    if options.repeats < 1 or not 1 <= options.concurrency <= get_settings().max_inflight_requests:
        parser.error("Use positive repeats and concurrency within the configured serving limit.")
    data = run(options)
    options.output.parent.mkdir(exist_ok=True, parents=True)
    options.output.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    summary = report(data)
    options.report.parent.mkdir(exist_ok=True, parents=True)
    options.report.write_text(summary, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
