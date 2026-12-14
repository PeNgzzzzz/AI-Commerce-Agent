"""Train LambdaMART on development queries using article-grouped validation."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path

import numpy as np

from backend.config import get_settings
from backend.ltr import index_signature, lightgbm, score_order
from backend.ltr_features import COSINE_NAMES, FEATURE_NAMES, SCORE_NAMES

from .eval_retrieval import save
from .ltr_data import (
    FOLDS,
    TOP_K,
    Pool,
    collect_dev,
    development_hash,
    fold_ids,
    fold_indices,
    save_examples,
)
from .metrics import evaluate_query, summarize

PARAMS = {
    "objective": "lambdarank",
    "metric": "ndcg",
    "ndcg_eval_at": [5],
    "lambdarank_truncation_level": 8,
    "label_gain": [0, 1, 3, 7],
    "learning_rate": 0.06,
    "min_data_in_leaf": 20,
    "lambda_l2": 1.0,
    "feature_fraction": 0.85,
    "seed": 42,
    "deterministic": True,
    "force_col_wise": True,
    "num_threads": 1,
    "verbosity": -1,
}
VARIANTS = {
    "signals": SCORE_NAMES,
    "cosines": (*SCORE_NAMES, *COSINE_NAMES),
    "full": FEATURE_NAMES,
    "augmented": FEATURE_NAMES,
}
LEAVES = (7, 15)
ROUNDS = (12, 24, 48, 80, 120)


def fit(groups: list[Pool], names: tuple, leaves: int, rounds: int):
    if not groups or any(p.query["split"] != "dev" or not p.informative for p in groups):
        raise ValueError("Training requires informative, development-only ranking groups")
    lgb = lightgbm()
    data = lgb.Dataset(
        np.vstack([p.features for p in groups])[:, : len(names)],
        label=np.array([grade for p in groups for grade in p.labels], dtype=np.int32),
        group=[len(p.ids) for p in groups],
        feature_name=list(names),
    )
    return lgb.train({**PARAMS, "num_leaves": leaves}, data, num_boost_round=rounds)


def score_pool(pool, order, catalog):
    candidates = [catalog[pid] for pid in pool.ids]
    results = [candidates[i] for i in order[:TOP_K]]
    return evaluate_query(pool.query, results, 0, TOP_K, candidate_pool=candidates)


def validation_rows(model, valid: list[Pool], catalog, rounds: int, *, guarded=False):
    matrix = np.vstack([p.features for p in valid])[:, : model.num_feature()]
    predictions = model.predict(matrix, num_iteration=rounds, num_threads=1)
    offset = 0
    for p in valid:
        end = offset + len(p.ids)
        order = score_order(predictions[offset:end], p.features, p.query["mode"], guarded=guarded)
        yield score_pool(p, order, catalog)
        offset = end


def cross_validate(pools, folds, catalog):
    """Select by full-catalog nDCG@5 across all held-out ranked queries, including empty pools."""
    partitions = [fold_indices(pools, folds, fold) for fold in range(FOLDS)]
    details = []
    for i, (train, valid) in enumerate(partitions):
        details.append(
            {
                "fold": i,
                "valid_articles": sorted({pools[j].article for j in valid}),
                "valid_queries": len(valid),
                "training_groups": len(train),
                "base_training_groups": sum(not pools[j].training_only for j in train),
                "training_rows": sum(len(pools[j].ids) for j in train),
            }
        )
    trials = []
    winners = {}
    for variant, names in VARIANTS.items():
        best = -1
        for leaves in LEAVES:
            predictions = {r: [] for r in ROUNDS}
            for train, valid in partitions:
                groups = [pools[i] for i in train if variant == "augmented" or not pools[i].training_only]
                model = fit(groups, names, leaves, max(ROUNDS))
                for rounds in ROUNDS:
                    predictions[rounds].extend(
                        validation_rows(model, [pools[i] for i in valid], catalog, rounds)
                    )
            for rounds, rows in predictions.items():
                score = statistics.mean(r["ndcg_at_5"] for r in rows if r["ndcg_at_5"] is not None)
                trial = {"variant": variant, "num_leaves": leaves, "rounds": rounds, "ndcg_at_5": score}
                trials.append(trial)
                if score > best:
                    winners[variant] = {**trial, "summary": summarize(rows), "rows": rows}
                    best = score
        print(f"{variant} · development OOF nDCG@5 {best:.5f}", flush=True)
    chosen = max((winners["full"], winners["augmented"]), key=lambda trial: trial["ndcg_at_5"])
    guarded = []
    for train, valid in partitions:
        groups = [pools[i] for i in train if chosen["variant"] == "augmented" or not pools[i].training_only]
        model = fit(groups, FEATURE_NAMES, chosen["num_leaves"], chosen["rounds"])
        guarded.extend(
            validation_rows(model, [pools[i] for i in valid], catalog, chosen["rounds"], guarded=True)
        )
    winners["guarded"] = {"summary": summarize(guarded), "rows": guarded}
    return winners, trials, details, chosen


def train(pools: list[Pool], catalog: dict, folder: Path, report: Path):
    from .ltr_report import dev_report

    folds = fold_ids(pools)
    folder.mkdir(parents=True, exist_ok=True)
    save_examples(folder / "development.npz", pools, folds)
    benchmark = [p for p in pools if not p.training_only]
    rules = [score_pool(p, range(len(p.ids)), catalog) for p in benchmark]
    winners, trials, details, chosen = cross_validate(pools, folds, catalog)
    groups = [p for p in pools if p.informative and (chosen["variant"] == "augmented" or not p.training_only)]
    model = fit(groups, FEATURE_NAMES, chosen["num_leaves"], chosen["rounds"])
    gain = model.feature_importance(importance_type="gain")
    model_bytes = model.model_to_string().encode("utf-8")
    metadata = {
        "signature": index_signature(),
        "model_sha256": hashlib.sha256(model_bytes).hexdigest(),
        "lightgbm": lightgbm().__version__,
        "dev_sha256": development_hash([p.query for p in benchmark]),
        "extra_sha256": development_hash([p.query for p in pools if p.training_only]),
        "recipe": chosen["variant"],
        "params": {**PARAMS, "num_leaves": chosen["num_leaves"]},
        "rounds": model.current_iteration(),
        "dev_queries": len(benchmark),
        "diagnostics": sum(p.diagnostic for p in benchmark),
        "informative_queries": sum(p.informative for p in benchmark),
        "extra_queries": len(pools) - len(benchmark),
        "extra_informative": sum(p.informative and p.training_only for p in pools),
        "training_groups": len(groups),
        "training_rows": sum(len(p.ids) for p in groups),
        "training_modes": Counter(p.query["mode"] for p in groups),
        "grade_counts": Counter(grade for p in groups for grade in p.labels),
        "gain_share": {k: float(v / gain.sum()) for k, v in zip(FEATURE_NAMES, gain, strict=True)},
    }
    (folder / "model.txt").write_bytes(model_bytes)
    save(folder / "model.json", json.dumps(metadata, indent=2))
    save(folder / "training-only.jsonl", "\n".join(json.dumps(p.query) for p in pools if p.training_only))
    dev = {
        "model": metadata,
        "folds": details,
        "grid": trials,
        "runs": {"rules": {"summary": summarize(rules), "rows": rules}, **winners},
    }
    save(folder / "development.json", json.dumps(dev, indent=2))
    markdown = dev_report(dev, report)
    save(report, markdown)
    print(markdown)


def main():
    from backend.embeddings import load_catalog

    folder = get_settings().ltr_model_dir
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=folder / "ltr-dev.md")
    args = parser.parse_args()
    pools = collect_dev()
    train(pools, {str(p["id"]): p for p in load_catalog()}, folder, args.report)


if __name__ == "__main__":
    main()
