"""Recompute the held-out report from recorded product IDs with only core dependencies."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from .build_queries import CATALOG, ROOT
from .dataset import load_queries, validate_queries
from .eval_ltr import STRATEGIES, slices
from .eval_retrieval import save
from .ltr_data import SUITES, TOP_K
from .ltr_report import test_report
from .metrics import evaluate_query

RESULTS = ROOT / "eval/results"


def export_predictions(doc: dict, path: Path):
    records = [{"metadata": doc["metadata"]}]
    for rows in zip(*(doc["runs"][name]["rows"] for name in STRATEGIES), strict=True):
        qid = rows[0]["id"]
        if any(row["id"] != qid for row in rows):
            raise ValueError("Predictions are not paired")
        records.append(
            {
                "id": qid,
                "pool": doc["pools"][qid],
                "results": {name: row["result_ids"] for name, row in zip(STRATEGIES, rows, strict=True)},
                "median_ms": {name: row["latency_ms"] for name, row in zip(STRATEGIES, rows, strict=True)},
            }
        )
    save(path, "\n".join(json.dumps(r, separators=(",", ":")) for r in records))


def replay(path: Path):
    header, *records = load_queries(path)
    meta = header["metadata"]
    if meta["top_k"] != TOP_K or meta["catalog_sha256"] != hashlib.sha256(CATALOG.read_bytes()).hexdigest():
        raise ValueError("Catalog or cutoff changed")
    if meta["suite_sha256"] != {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in SUITES}:
        raise ValueError("Test labels changed")
    catalog = {p["id"]: p for p in json.loads(CATALOG.read_text(encoding="utf-8"))}
    queries = [q for p in SUITES for q in load_queries(p) if q["split"] == "test"]
    validate_queries(queries, catalog)
    if len(records) != meta["queries"] or [q["id"] for q in queries] != [r["id"] for r in records]:
        raise ValueError("Expected each held-out query exactly once in suite order")
    pools = {r["id"]: r["pool"] for r in records}
    if meta["pools_sha256"] != hashlib.sha256(json.dumps(pools, sort_keys=True).encode()).hexdigest():
        raise ValueError("Ordered candidate pools changed")
    runs = {name: {"rows": []} for name in STRATEGIES}
    for query, record in zip(queries, records, strict=True):
        pool = [catalog[pid] for pid in record["pool"]]
        for name, run in runs.items():
            ids = record["results"][name]
            latency = record["median_ms"][name]
            if len(ids) != min(TOP_K, len(pool)) or not math.isfinite(latency) or latency < 0:
                raise ValueError(f"Invalid prediction for {query['id']}")
            row = evaluate_query(query, [catalog[pid] for pid in ids], latency, TOP_K, candidate_pool=pool)
            row["suite"] = "external" if "external_image_id" in query else "catalog"
            run["rows"].append(row)
    return {"metadata": meta, "slices": slices(runs)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, help="Export a completed run JSON before verifying.")
    parser.add_argument("--predictions", type=Path, default=RESULTS / "ltr-predictions.jsonl")
    parser.add_argument("--report", type=Path, default=RESULTS / "ltr-test.md")
    args = parser.parse_args()
    if args.export:
        export_predictions(json.loads(args.export.read_text(encoding="utf-8")), args.predictions)
    doc = replay(args.predictions)
    if test_report(doc, args.report).strip() != args.report.read_text(encoding="utf-8").strip():
        parser.error("Recomputed scores differ from the saved report")
    print(
        f"Verified {doc['metadata']['queries']} test queries across {len(STRATEGIES)} orderings against {args.report}"
    )


if __name__ == "__main__":
    main()
