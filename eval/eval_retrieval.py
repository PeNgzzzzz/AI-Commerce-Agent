"""Run comparable retrieval experiments. The default needs only the bundled catalog."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from PIL import Image

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.config import get_settings
from backend.embeddings import (
    ensure_indexes_loaded,
    load_catalog,
    resolve_catalog_image_path,
)
from backend.retrieval import LEXICAL_STRATEGIES as LEXICAL
from backend.retrieval import (
    LTR_STRATEGIES,
    STRATEGIES,
    get_lexical_index,
    retrieve_products_debug,
)
from backend.visual_category import CategoryPolicy
from eval.build_queries import BENCHMARK, ROOT, VERSION, render
from eval.dataset import load_queries, validate_queries
from eval.metrics import evaluate_query, excluded_id, paired_comparison, summarize

settings = get_settings()


def applicable(strategy: str, mode: str) -> bool:
    if strategy == "image":
        return mode != "text"
    if strategy == "cross":
        return mode == "text"
    if strategy in LEXICAL or strategy in {"dense", "llm"}:
        return mode != "image"
    return True


def load_query_image(query: dict, catalog_by_id: dict[str, dict]) -> Image.Image:
    if "external_image_id" in query:
        path = settings.images_dir / f"{query['external_image_id']}.jpg"
    else:
        product = catalog_by_id[str(query["image_product_id"])]
        path = resolve_catalog_image_path(product.get("image_path") or product.get("image"))
    if not path or not Path(path).is_file():
        raise FileNotFoundError(f"Missing image for query {query['id']}")
    with Image.open(path) as image:
        rgb = image.convert("RGB")
    if "pixels_sha256" in query and hashlib.sha256(rgb.tobytes()).hexdigest() != query["pixels_sha256"]:
        raise ValueError(f"Image pixels changed for {query['id']}")
    return rgb


def run_query_debug(
    query: dict,
    top_k: int,
    catalog_by_id: dict[str, dict],
    strategy: str = "default",
    *,
    include_ltr_features: bool = False,
    category_policy: str = "legacy",
):
    # No gold categories, constraints, relevance grades or preferences enter the search.
    start = time.perf_counter()
    mode = query["mode"]
    use_image = mode != "text" and strategy not in LEXICAL and strategy != "dense"
    image = load_query_image(query, catalog_by_id) if use_image else None
    payload = retrieve_products_debug(
        query=query.get("query", ""),
        image=image,
        mode=mode,
        top_k=top_k,
        exclude_id=excluded_id(query),
        strategy=strategy,
        include_ltr_features=include_ltr_features,
        # Preserve the original training pools unless the caller opts into the new comparison.
        category_policy=CategoryPolicy() if category_policy == "adaptive" else "legacy",
    )
    return payload, (time.perf_counter() - start) * 1000


def _compact_debug(query, strategy, payload, latency_ms):
    def compact(p):
        return {key: p.get(key) for key in ("id", "name", "category", "subcategory", "match_debug")}

    return {
        "id": query["id"],
        "mode": query["mode"],
        "query": query.get("query", ""),
        "strategy": strategy,
        "latency_ms": round(latency_ms, 3),
        **({"visual_category": payload["visual_category"]} if "visual_category" in payload else {}),
        **{
            key: [compact(p) for p in payload[key]]
            for key in (
                "candidate_pool",
                "heuristic_reranked",
                "ltr_reranked",
                "llm_reranked",
                "final_results",
            )
            if key in payload
        },
    }


def evaluate(queries, catalog, top_k, strategy, debug_ids, warmup=False, *, category_policy="legacy"):
    selected = [q for q in queries if applicable(strategy, q["mode"])]
    if not selected:
        raise ValueError(f"No applicable inputs for {strategy} in the selected modes")
    rows, debug = [], []
    warmed = set()
    for query in selected:
        if warmup and query["mode"] not in warmed:
            run_query_debug(query, top_k, catalog, strategy, category_policy=category_policy)
            warmed.add(query["mode"])
        payload, latency_ms = run_query_debug(
            query, top_k, catalog, strategy, category_policy=category_policy
        )
        rows.append(
            evaluate_query(
                query,
                payload["final_results"],
                latency_ms,
                top_k,
                candidate_pool=payload["candidate_pool"],
            )
        )
        if query["id"] in debug_ids:
            debug.append(_compact_debug(query, strategy, payload, latency_ms))
    summary = summarize(rows)
    if strategy == "llm":
        attempted = sum(len(row["result_ids"]) > 1 for row in rows)
        summary["llm_attempt_count"] = attempted
        if attempted != summary["llm_applied_count"]:
            print(
                f"WARNING: {attempted - summary['llm_applied_count']} LLM calls fell back to rules.",
                file=sys.stderr,
            )
    return {"summary": summary, "rows": rows, "debug_dumps": debug}


def _format(value) -> str:
    return "—" if value is None else f"{value:.4f}"


def table(runs: dict, top_k: int) -> str:
    lines = [
        f"| Mode | Strategy | Ranked | Hit@3 | MRR@{top_k} | Recall@{top_k} | nDCG@5 | Constraints@3 | Exact@1 | Empty | P50 ms | P95 ms |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mode in ("text", "image", "multimodal"):
        for name, run in runs.items():
            summary = run["summary"]["by_mode"].get(mode)
            if not summary:
                continue
            values = [
                _format(summary[key])
                for key in (
                    "strict_hit_at_3",
                    "strict_mrr",
                    "recall_at_k",
                    "ndcg_at_5",
                    "constraint_satisfaction_at_3",
                    "exact_hit_at_1",
                    "no_match_accuracy",
                    "p50_latency_ms",
                    "p95_latency_ms",
                )
            ]
            n = summary["denominators"]["strict_hit_at_3"]
            lines.append("| " + " | ".join([mode, name, str(n), *values]) + " |")
    return "\n".join(lines)


def comparisons(runs: dict) -> dict:
    return {
        f"{before} → {after}": paired_comparison(runs[before]["rows"], runs[after]["rows"])
        for before, after in (
            ("bm25", "bm25-rules"),
            ("hybrid", "filtered"),
            ("filtered", "rules"),
            ("hybrid", "rules"),
            ("rules", "llm"),
            ("rules", "ltr"),
            ("rules", "ltr-guarded"),
        )
        if before in runs and after in runs
    }


def comparison_table(pairs: dict) -> str:
    if not pairs:
        return ""
    lines = [
        "## Paired nDCG@5 changes",
        "",
        "| Transition | Mode | Queries | Wins / ties / losses | Mean change | 95% bootstrap interval |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for transition, modes in pairs.items():
        for mode, row in modes.items():
            interval = row["bootstrap_95"]
            bounds = f"[{interval[0]:.4f}, {interval[1]:.4f}]" if interval else "—"
            lines.append(
                f"| {transition} | {mode} | {row['pairs']} | {row['wins']} / {row['ties']} / "
                f"{row['losses']} | {row['ndcg_at_5_delta']:+.4f} | {bounds} |"
            )
    return "\n".join(lines)


def task_table(run: dict) -> str:
    lines = [
        "## Rules by task",
        "",
        "| Task | Cases | Hit@3 | Recall@K | nDCG@5 | Constraints@3 | Hard negative@3 ↓ |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for task, row in run["summary"]["by_task"].items():
        if row["ndcg_at_5"] is None:
            continue
        values = [
            _format(row[key])
            for key in (
                "strict_hit_at_3",
                "recall_at_k",
                "ndcg_at_5",
                "constraint_satisfaction_at_3",
                "hard_negative_hit_at_3",
            )
        ]
        lines.append("| " + " | ".join([task, str(row["query_count"]), *values]) + " |")
    return "\n".join(lines)


def candidate_table(run: dict) -> str:
    lines = [
        "## Candidate coverage and ranking errors for rules",
        "",
        "| Mode | Ranked | Pool hit | Pool recall | Ideal pool nDCG@5 | Actual nDCG@5 | No positive in pool | Positive outside top 3 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mode, row in run["summary"]["by_mode"].items():
        n = row["denominators"]["candidate_hit"]
        if not n:
            continue
        values = [
            _format(row[key])
            for key in ("candidate_hit", "candidate_recall", "candidate_ndcg_ceiling_at_5", "ndcg_at_5")
        ]
        errors = row["miss_counts_at_3"]
        fields = [mode, str(n), *values, str(errors["candidate"]), str(errors["ranking"])]
        lines.append("| " + " | ".join(fields) + " |")
    lines.extend(
        [
            "",
            (
                "The pool is captured after filtering and before reranking. "
                "The last two columns partition Hit@3 misses. The ideal ordering uses labels only for diagnosis."
            ),
        ]
    )
    return "\n".join(lines)


def source_hash() -> str:
    code = hashlib.sha256()
    for folder in (ROOT / "backend", ROOT / "eval"):
        for path in sorted(folder.glob("*.py")):
            code.update(path.read_bytes())
    return code.hexdigest()


def metadata(args, selected: list[dict]) -> dict:
    packages = {}
    for name in ("numpy", "Pillow", "faiss-cpu", "transformers", "torch", "openai", "lightgbm"):
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            pass
    ltr_sha = None
    if LTR_STRATEGIES.intersection(args.strategies):
        from backend.ltr import get_ranker

        ltr_sha = get_ranker().metadata["model_sha256"]
    lexical_only = set(args.strategies) <= LEXICAL
    return {
        "suite": VERSION if args.queries.resolve() == BENCHMARK else args.queries.name,
        "query_count": len(selected),
        "splits": sorted({q.get("split", "legacy") for q in selected}),
        "modes": sorted({q["mode"] for q in selected}),
        "top_k": args.top_k,
        "warmup": args.warmup,
        "strategies": args.strategies,
        "visual_category_policy": args.category_policy,
        "candidate_pool": max(settings.rerank_candidate_pool_size, args.top_k, 6),
        "catalog_sha256": hashlib.sha256(settings.catalog_path.read_bytes()).hexdigest(),
        "suite_sha256": hashlib.sha256(args.queries.read_bytes()).hexdigest(),
        "code_sha256": source_hash(),
        "ltr_model_sha256": ltr_sha,
        "packages": packages,
        "python": platform.python_version(),
        "platform": f"{platform.system()} {platform.machine()}",
        "engine": None if lexical_only else settings.vector_engine,
        "text_model": None
        if lexical_only
        else (settings.clip_model_name if settings.clip_text_enabled else settings.text_embedding_model),
        "clip_model": None if lexical_only else settings.clip_model_name,
        "llm_model": settings.llm_rerank_model if "llm" in args.strategies else None,
    }


def save(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queries", type=Path, default=BENCHMARK)
    parser.add_argument("--split", choices=["dev", "test", "all"], default="dev")
    parser.add_argument("--modes", nargs="+", choices=["text", "image", "multimodal"])
    parser.add_argument("--strategies", nargs="+", choices=sorted(STRATEGIES), default=["bm25-rules"])
    parser.add_argument(
        "--category-policy",
        choices=("legacy", "adaptive"),
        default="legacy",
        help="Article handling on CLIP edits. Historical retrieval experiments use legacy.",
    )
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--warmup", action="store_true", help="One unscored request per mode and strategy.")
    parser.add_argument(
        "--output", type=Path, help="JSON with configuration, per-query rows and summaries."
    )
    parser.add_argument("--report", type=Path, help="Compact Markdown comparison.")
    parser.add_argument("--debug-query", action="append", default=[])
    parser.add_argument("--debug-output", type=Path)
    args = parser.parse_args()
    if args.top_k < 5:
        parser.error("--top-k must be at least 5 to compute Hit@5 and nDCG@5")
    if len(set(args.strategies)) != len(args.strategies):
        parser.error("Specify each strategy only once")
    if args.queries.resolve() == BENCHMARK and args.queries.read_text(encoding="utf-8") != render(
        settings.catalog_path
    ):
        parser.error(
            "Bundled benchmark differs from the catalog. Run make check-eval-data or use --queries."
        )
    products = load_catalog()
    catalog = {str(p["id"]): p for p in products}
    if len(catalog) != len(products):
        parser.error("Duplicate product IDs")
    queries = load_queries(args.queries)
    validate_queries(queries, catalog)
    modes = args.modes or (["text"] if set(args.strategies) <= LEXICAL else ["text", "image", "multimodal"])
    selected = [
        q
        for q in queries
        if q["mode"] in modes and (args.split == "all" or q.get("split", args.split) == args.split)
    ]
    if not selected:
        parser.error("No queries selected")
    if any(not any(applicable(strategy, q["mode"]) for q in selected) for strategy in args.strategies):
        parser.error("One or more strategies cannot run on the selected modes")
    debug_ids = set(args.debug_query)
    if debug_ids - {q["id"] for q in selected}:
        parser.error("Debug query not in selected suite, split and modes")
    if "cross" in args.strategies and not settings.clip_text_enabled:
        parser.error("The cross baseline requires local CLIP (USE_MOCK_OPENAI=true).")
    if args.category_policy == "adaptive" and not settings.clip_text_enabled:
        parser.error("The adaptive photo policy requires local CLIP (USE_MOCK_OPENAI=true).")
    if LTR_STRATEGIES.intersection(args.strategies):
        if not settings.clip_text_enabled:
            parser.error("LambdaMART requires local CLIP. Run make eval-ltr.")
        if any(q.get("split") == "dev" for q in selected):
            parser.error(
                "Training examples selected. Use --split test or make train-ltr for out-of-fold results."
            )
    if "llm" in args.strategies and (settings.use_mock_openai or not settings.openai_api_key):
        parser.error("LLM experiments require live OpenAI and a key. Use 'rules' for the local model.")
    if not set(args.strategies) <= LEXICAL:
        if (
            not settings.clip_text_enabled
            and not settings.openai_api_key
            and set(args.strategies) != {"image"}
        ):
            parser.error("Run make eval-local for CLIP or configure OpenAI explicitly.")
        # Evaluating a changed catalog should never trigger a paid index rebuild.
        ensure_indexes_loaded(allow_build=False)
    get_lexical_index()
    meta = metadata(args, selected)
    runs = {}
    for strategy in args.strategies:
        print(f"Running {strategy} ...", file=sys.stderr, flush=True)
        runs[strategy] = evaluate(
            selected,
            catalog,
            args.top_k,
            strategy,
            debug_ids,
            args.warmup,
            category_policy=args.category_policy,
        )
    pairs = comparisons(runs)
    comparison = table(runs, args.top_k)
    print(comparison)
    dumps = [d for run in runs.values() for d in run["debug_dumps"]]
    if args.output:
        payload = {"metadata": meta, "runs": runs, "comparisons": pairs}
        if len(runs) == 1:
            # Keep original single-run JSON consumers working.
            payload = {"metadata": meta, "top_k": args.top_k, **next(iter(runs.values()))}
        save(args.output, json.dumps(payload, indent=2, ensure_ascii=False))
    if args.debug_output:
        save(args.debug_output, json.dumps(dumps, indent=2, ensure_ascii=False))
    for d in dumps:
        print(d["id"], d["strategy"], [p["id"] for p in d["final_results"][:5]])
    if args.report:
        methodology = os.path.relpath(ROOT / "docs/results.md", args.report.parent)
        packages = ", ".join(f"{k} {v}" for k, v in meta["packages"].items())
        report = (
            "# Retrieval benchmark\n\n"
            f"Suite `{meta['suite']}` · {', '.join(meta['splits'])} · {len(selected)} selected queries · "
            f"{len(products)} products · {meta['platform']} · Python {meta['python']}\n\n"
            f"Text model `{meta['text_model'] or 'none'}` · Image model `{meta['clip_model'] or 'none'}` · "
            f"Vector engine `{meta['engine'] or 'none'}` · Candidate pool {meta['candidate_pool']} · "
            f"Warmup {'on' if meta['warmup'] else 'off'} · Photo policy `{args.category_policy}`\n\n"
            f"{comparison}\n\n"
            f"{comparison_table(pairs)}\n\n"
            f"{task_table(runs['rules']) if 'rules' in runs else ''}\n\n"
            f"{candidate_table(runs['rules']) if 'rules' in runs else ''}\n\n"
            "Ranked counts exclude exact identification and no-match diagnostics. "
            "Only compare rows within the same mode. Timings measure retrieval, including query encoding, "
            f"on this machine. See [methodology]({methodology}).\n\n"
            f"- Versions · {packages}\n"
            f"- Catalog SHA-256 `{meta['catalog_sha256']}`\n"
            f"- Suite SHA-256 `{meta['suite_sha256']}`\n"
            f"- Python source SHA-256 `{meta['code_sha256']}`\n"
        )
        save(args.report, report)


if __name__ == "__main__":
    main()
