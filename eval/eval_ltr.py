"""Paired, held-out comparison with strict candidate identity and rotating execution order."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import statistics
import time
from collections import defaultdict
from importlib.metadata import version
from pathlib import Path

import numpy as np

from backend.config import get_settings
from backend.ltr import get_ranker
from backend.ltr_features import FEATURE_NAMES

from .dataset import load_queries, validate_queries
from .eval_retrieval import run_query_debug, save, source_hash
from .ltr_data import SUITES, TOP_K, development_hash, inputs
from .metrics import evaluate_query, paired_comparison, summarize

STRATEGIES = ("rules", "votes", "ltr", "ltr-guarded")


def ids(products):
    return [str(p["id"]) for p in products]


def retrieve(query, catalog, strategy):
    if strategy != "votes":
        return run_query_debug(query, TOP_K, catalog, strategy)
    # Isolate the strongest feature with a simple non-learned, stable ordering.
    start = time.perf_counter()
    payload, _ = run_query_debug(query, TOP_K, catalog, "rules", include_ltr_features=True)
    support = payload["ltr_features"][:, FEATURE_NAMES.index("neighbor_subcategory")]
    order = np.argsort(-support, kind="stable")
    payload["final_results"] = [payload["heuristic_reranked"][i] for i in order[:TOP_K]]
    return payload, (time.perf_counter() - start) * 1000


def compare_one(query, catalog, repeats, offset):
    timings = defaultdict(list)
    results = {}
    pool_ids = rule_ids = None
    for iteration in range(repeats):
        start = (offset + iteration) % len(STRATEGIES)
        for strategy in STRATEGIES[start:] + STRATEGIES[:start]:
            payload, latency = retrieve(query, catalog, strategy)
            pool = payload["candidate_pool"]
            rules = ids(payload["heuristic_reranked"])
            if pool_ids is None:
                pool_ids, rule_ids = ids(pool), rules
            if pool_ids != ids(pool) or rule_ids != rules or sorted(rule_ids) != sorted(pool_ids):
                raise ValueError(f"{query['id']}: candidate pool or rule ranking changed")
            final = payload["final_results"]
            if strategy in {"ltr", "ltr-guarded"}:
                if sorted(ids(payload["ltr_reranked"])) != sorted(pool_ids):
                    raise ValueError(f"{query['id']}: learned ranking changed membership")
                if len(pool) > 1 and not all(p["match_debug"].get("ranker") == strategy for p in final):
                    raise ValueError(f"{query['id']}: missing learned predictions")
            if len(final) != min(TOP_K, len(pool)):
                raise ValueError(f"{query['id']}: incorrect result count")
            if strategy in results and ids(final) != ids(results[strategy]):
                raise ValueError(f"{query['id']}: ranking changed across repeats")
            results[strategy] = final
            timings[strategy].append(latency)
    rows = {}
    for name, final in results.items():
        row = evaluate_query(query, final, statistics.median(timings[name]), TOP_K, candidate_pool=pool)
        row["measurements_ms"] = timings[name]
        row["suite"] = "external" if "external_image_id" in query else "catalog"
        rows[name] = row
    return rows, pool_ids


def compare_rows(before, after):
    if [r["id"] for r in before] != [r["id"] for r in after]:
        raise ValueError("Paired comparisons require identical queries in the same order")
    base = [dict(r, mode="slice") for r in before]
    current = [dict(r, mode="slice") for r in after]
    delta = paired_comparison(base, current)["slice"]
    hit_delta = paired_comparison(base, current, metric="strict_hit_at_3")["slice"]
    hits, misses = [], []
    for a, b in zip(before, after, strict=True):
        if a["strict_hit_at_3"] == 0 and b["strict_hit_at_3"] == 1:
            hits.append(a["id"])
        if a["strict_hit_at_3"] == 1 and b["strict_hit_at_3"] == 0:
            misses.append(a["id"])
    return {
        **delta,
        "gained_hits": hits,
        "lost_hits": misses,
        "hit_at_3_delta": hit_delta["strict_hit_at_3_delta"],
        "hit_at_3_bootstrap_95": hit_delta["bootstrap_95"],
    }


def slices(runs):
    grouped = defaultdict(lambda: defaultdict(list))
    for name, run in runs.items():
        for r in run["rows"]:
            for key in ("all", r["mode"], f"{r['suite']} {r['mode']}"):
                grouped[key][name].append(r)
    return {
        key: {
            "scores": {name: summarize(rows) for name, rows in groups.items()},
            "changes": {name: compare_rows(groups["rules"], groups[name]) for name in STRATEGIES[1:]},
            "ltr_vs_votes": compare_rows(groups["votes"], groups["ltr"]),
        }
        for key, groups in grouped.items()
    }


def check_training(catalog, metadata):
    # Check the actual development and augmentation records against both suites.
    all_queries = [q for path in SUITES for q in load_queries(path)]
    dev = [q for q in all_queries if q["split"] == "dev"]
    extra = load_queries(get_settings().ltr_model_dir / "training-only.jsonl")
    validate_queries(all_queries + extra, catalog)
    if development_hash(dev) != metadata["dev_sha256"] or development_hash(extra) != metadata["extra_sha256"]:
        raise ValueError("Training data changed. Refit with make train-ltr.")
    photo_hashes = [q["pixels_sha256"] for q in all_queries + extra if "pixels_sha256" in q]
    if len(set(photo_hashes)) != len(photo_hashes):
        raise ValueError("Repeated photos between training and evaluation")


def run(repeats):
    catalog, queries = inputs("test")
    model = get_ranker().metadata
    check_training(catalog, model)
    print(f"Evaluating {len(queries)} held-out queries · {repeats} passes", flush=True)
    for mode in ("text", "image", "multimodal"):
        query = next(q for q in queries if q["mode"] == mode)
        for name in STRATEGIES:
            retrieve(query, catalog, name)
    pools = {}
    rows = {name: [] for name in STRATEGIES}
    for i, query in enumerate(queries):
        group, pools[query["id"]] = compare_one(query, catalog, repeats, i)
        for name, row in group.items():
            rows[name].append(row)
        if (i + 1) % 50 == 0:
            print(f"Scored {i + 1}/{len(queries)}", flush=True)
    runs = {name: {"summary": summarize(data), "rows": data} for name, data in rows.items()}
    settings = get_settings()
    metadata = {
        "model": model,
        "repeats": repeats,
        "top_k": TOP_K,
        "queries": len(queries),
        "catalog_sha256": hashlib.sha256(settings.catalog_path.read_bytes()).hexdigest(),
        "suite_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in SUITES},
        "pools_sha256": hashlib.sha256(json.dumps(pools, sort_keys=True).encode()).hexdigest(),
        "code_sha256": source_hash(),
        "packages": {p: version(p) for p in ("lightgbm", "numpy", "scipy", "transformers", "torch")},
        "clip_model": settings.clip_model_name,
        "engine": settings.vector_engine,
        "threads": os.environ.get("OMP_NUM_THREADS"),
        "platform": f"{platform.system()} {platform.machine()} · Python {platform.python_version()}",
    }
    return {"metadata": metadata, "pools": pools, "runs": runs, "slices": slices(runs)}


def main():
    from .ltr_report import test_report

    folder = get_settings().ltr_model_dir
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", type=Path, default=folder / "ltr-test.json")
    parser.add_argument("--report", type=Path, default=folder / "ltr-test.md")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    result = run(args.repeats)
    save(args.output, json.dumps(result, ensure_ascii=False, indent=2))
    report = test_report(result, args.report)
    save(args.report, report)
    print(report)


if __name__ == "__main__":
    main()
