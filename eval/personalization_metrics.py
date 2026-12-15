"""Metrics and deterministic training shared by the two independent experiments."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

SEED = 731
TREES = 48
RESAMPLES = 2000


def train_ranker(x, labels, sizes, features):
    from backend.ltr import lightgbm

    lgb = lightgbm()
    if sum(sizes) != len(labels) or len(x) != len(labels) or not np.isfinite(x).all():
        raise ValueError("Invalid grouped ranking data")
    data = lgb.Dataset(x[:, : len(features)], label=labels, group=sizes, feature_name=list(features))
    return lgb.train(
        {
            "objective": "lambdarank",
            "metric": "ndcg",
            "learning_rate": 0.07,
            "num_leaves": 15,
            "min_data_in_leaf": 30,
            "lambda_l2": 1.0,
            "seed": SEED,
            "num_threads": 4,
            "deterministic": True,
            "force_col_wise": True,
            "verbosity": -1,
        },
        data,
        num_boost_round=TREES,
    )


def interval(differences, clusters):
    """Paired percentile bootstrap. Draw whole users or article types together."""
    values = np.asarray(differences, dtype=float)
    if not len(values) or len(values) != len(clusters) or not np.isfinite(values).all():
        raise ValueError("Missing or invalid paired observations")
    _, index = np.unique(clusters, return_inverse=True)
    counts = np.bincount(index)
    totals = np.bincount(index, weights=values)
    rng = np.random.default_rng(SEED)
    samples = []
    for start in range(0, RESAMPLES, 100):
        draws = rng.integers(0, len(counts), size=(min(100, RESAMPLES - start), len(counts)))
        samples.extend(totals[draws].sum(1) / counts[draws].sum(1))
    lower, upper = np.quantile(samples, [0.025, 0.975])
    return f"{values.mean():+.4f} [{lower:+.4f}, {upper:+.4f}]"


def dump_rows(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    content = "".join(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n" for row in rows)
    scratch = path.with_suffix(path.suffix + ".partial")
    scratch.write_text(content, encoding="utf-8")
    scratch.replace(path)


def load_rows(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def publish(path: Path, content: str, *, verify: bool):
    if verify:
        if path.read_text(encoding="utf-8") != content:
            raise ValueError(f"Report differs from its recorded predictions: {path}")
        print("Verified", path)
    else:
        path.write_text(content, encoding="utf-8")
        print(content)
