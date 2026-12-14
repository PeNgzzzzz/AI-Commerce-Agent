"""Query-level judgments and macro averages. Missing annotations never score as zero."""

from __future__ import annotations

import math
import statistics
from collections import defaultdict

from .build_queries import matches_constraints


def excluded_id(query: dict) -> str | None:
    reference = query.get("image_product_id")
    return str(reference) if reference is not None and query.get("task") != "exact" else None


def relevance(query: dict) -> dict[str, int]:
    grades = query.get("relevance")
    if grades is None:  # Original 18 hand-authored cases.
        grades = {str(pid): 1 for pid in query.get("positive_product_ids", [])}
    return {str(pid): grade for pid, grade in grades.items() if str(pid) != excluded_id(query)}


def reciprocal_rank(results: list[dict], positive_ids: set[str]) -> float:
    return next((1 / i for i, p in enumerate(results, 1) if str(p["id"]) in positive_ids), 0.0)


def _dcg(grades: list[int]) -> float:
    return sum((2**grade - 1) / math.log2(rank + 1) for rank, grade in enumerate(grades, 1))


def _keyword_text(product: dict) -> str:
    parts = [
        product.get(k, "")
        for k in ("name", "brand", "category", "subcategory", "description", "visual_description")
    ]
    return " ".join(
        parts + [s for k in ("features", "tags", "use_cases") for s in product.get(k, [])]
    ).lower()


def evaluate_query(
    query: dict,
    results: list[dict],
    latency_ms: float,
    top_k: int = 20,
    *,
    candidate_pool: list[dict] | None = None,
) -> dict:
    results = results[:top_k]
    ids = [str(p["id"]) for p in results]
    grades = relevance(query)
    if len(ids) != len(set(ids)) or excluded_id(query) in ids:
        raise ValueError(f"{query['id']}: duplicate results or leaked reference product")
    pool_ids = None
    if candidate_pool is not None:
        pool_ids = [str(p["id"]) for p in candidate_pool]
        if len(pool_ids) != len(set(pool_ids)) or excluded_id(query) in pool_ids:
            raise ValueError(f"{query['id']}: duplicate candidates or leaked reference product")
        if set(ids) - set(pool_ids):
            raise ValueError(f"{query['id']}: ranked product missing from candidate pool")
    task = query.get("task", "legacy")
    exact = task == "exact"
    empty = query.get("expect_empty", False)
    top = results[0] if results else {}
    row = {
        "id": query["id"],
        "mode": query["mode"],
        "task": task,
        "query": query.get("query", ""),
        "article_group": (query.get("expected_subcategories") or [query["id"]])[0],
        "split": query.get("split", "legacy"),
        "latency_ms": latency_ms,
        "result_ids": ids,
        "top_result_id": ids[0] if ids else None,
        "top_result_name": top.get("name"),
        "top_result_subcategory": top.get("subcategory"),
        "strict_hit_at_1": None,
        "strict_hit_at_3": None,
        "strict_hit_at_5": None,
        "strict_mrr": None,
        "recall_at_k": None,
        "ndcg_at_5": None,
        "candidate_count": len(pool_ids) if pool_ids is not None else None,
        "candidate_hit": None,
        "candidate_recall": None,
        "candidate_ndcg_ceiling_at_5": None,
        "miss_stage_at_3": None,
        "semantic_category_hit_at_3": None,
        "semantic_subcategory_hit_at_3": None,
        "semantic_keyword_hit_at_3": None,
        "constraint_satisfaction_at_3": None,
        "hard_negative_hit_at_3": None,
        "exact_hit_at_1": None,
        "no_match_accuracy": None,
        "llm_applied": any(p.get("match_debug", {}).get("llm_rerank_applied", False) for p in results),
    }
    if exact:
        row["exact_hit_at_1"] = int(bool(ids) and ids[0] == str(query["image_product_id"]))
        return row
    if empty:
        row["no_match_accuracy"] = int(not results)
        return row
    if not grades:
        raise ValueError(f"{query['id']}: no eligible positives")
    for k in (1, 3, 5):
        row[f"strict_hit_at_{k}"] = int(any(pid in grades for pid in ids[:k]))
    row["strict_mrr"] = reciprocal_rank(results, set(grades))
    row["recall_at_k"] = len(set(ids).intersection(grades)) / len(grades)
    ideal = _dcg(sorted(grades.values(), reverse=True)[:5])
    row["ndcg_at_5"] = _dcg([grades.get(pid, 0) for pid in ids[:5]]) / ideal
    if pool_ids is not None:
        # Oracle ordering is computed only after search, using this invocation's actual pool.
        available = sorted((grades[pid] for pid in pool_ids if pid in grades), reverse=True)
        row["candidate_hit"] = int(bool(available))
        row["candidate_recall"] = len(available) / len(grades)
        row["candidate_ndcg_ceiling_at_5"] = _dcg(available[:5]) / ideal
        if not row["strict_hit_at_3"]:
            row["miss_stage_at_3"] = "ranking" if available else "candidate"
    for field, key in (("category", "expected_categories"), ("subcategory", "expected_subcategories")):
        if query.get(key):
            row[f"semantic_{field}_hit_at_3"] = int(any(p.get(field) in query[key] for p in results[:3]))
    if query.get("expected_keywords"):
        row["semantic_keyword_hit_at_3"] = int(
            any(term.lower() in _keyword_text(p) for p in results[:3] for term in query["expected_keywords"])
        )
    if query.get("constraints"):
        row["constraint_satisfaction_at_3"] = int(
            bool(results) and all(matches_constraints(p, query["constraints"]) for p in results[:3])
        )
    if query.get("negative_product_ids"):
        row["hard_negative_hit_at_3"] = int(bool(set(ids[:3]).intersection(query["negative_product_ids"])))
    return row


def _aggregate(rows: list[dict]) -> dict:
    summary = {"query_count": len(rows), "llm_applied_count": sum(r["llm_applied"] for r in rows)}
    counts = {}
    for metric in (
        "strict_hit_at_1",
        "strict_hit_at_3",
        "strict_hit_at_5",
        "strict_mrr",
        "recall_at_k",
        "ndcg_at_5",
        "candidate_hit",
        "candidate_recall",
        "candidate_ndcg_ceiling_at_5",
        "semantic_category_hit_at_3",
        "semantic_subcategory_hit_at_3",
        "semantic_keyword_hit_at_3",
        "constraint_satisfaction_at_3",
        "hard_negative_hit_at_3",
        "exact_hit_at_1",
        "no_match_accuracy",
    ):
        values = [r[metric] for r in rows if r[metric] is not None]
        summary[metric] = round(statistics.mean(values), 4) if values else None
        counts[metric] = len(values)
    summary["denominators"] = counts
    summary["miss_counts_at_3"] = {
        stage: sum(row["miss_stage_at_3"] == stage for row in rows) for stage in ("candidate", "ranking")
    }
    timings = sorted(row["latency_ms"] for row in rows)
    summary["avg_latency_ms"] = round(statistics.mean(timings), 3) if timings else None
    for p in (50, 95, 99):
        summary[f"p{p}_latency_ms"] = (
            round(timings[math.ceil(len(timings) * p / 100) - 1], 3) if timings else None
        )
    return summary


def summarize(rows: list[dict]) -> dict:
    summary = _aggregate(rows)
    for key in ("mode", "task", "split"):
        groups = defaultdict(list)
        for row in rows:
            group = row[key]
            if key == "task" and group.startswith("activity-"):
                group = "activity"
            groups[group].append(row)
        summary[f"by_{key}"] = {name: _aggregate(group) for name, group in sorted(groups.items())}
    return summary


def paired_comparison(
    reference: list[dict], candidate: list[dict], *, metric: str = "ndcg_at_5"
) -> dict[str, dict]:
    """Match query IDs and bootstrap whole article groups to keep related templates together."""
    import numpy as np

    baseline = {row["id"]: row for row in reference}
    modes = defaultdict(list)
    for row in candidate:
        before = baseline.get(row["id"])
        if before is None or row[metric] is None or before[metric] is None:
            continue
        delta = row[metric] - before[metric]
        modes[row["mode"]].append((row["article_group"], delta))

    result = {}
    for mode, pairs in sorted(modes.items()):
        grouped = defaultdict(list)
        for group, delta in pairs:
            grouped[group].append(delta)
        totals = np.array([sum(values) for values in grouped.values()])
        counts = np.array([len(values) for values in grouped.values()])
        interval = None
        if len(grouped) > 1:
            rng = np.random.default_rng(42)
            draws = rng.integers(0, len(grouped), size=(2000, len(grouped)))
            estimates = totals[draws].sum(axis=1) / counts[draws].sum(axis=1)
            interval = np.quantile(estimates, [0.025, 0.975]).round(4).tolist()
        result[mode] = {
            "pairs": len(pairs),
            "groups": len(grouped),
            f"{metric}_delta": round(sum(delta for _, delta in pairs) / len(pairs), 4),
            "wins": sum(delta > 1e-12 for _, delta in pairs),
            "ties": sum(abs(delta) <= 1e-12 for _, delta in pairs),
            "losses": sum(delta < -1e-12 for _, delta in pairs),
            "bootstrap_95": interval,
        }
    return result
