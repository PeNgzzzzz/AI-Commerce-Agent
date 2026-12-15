"""Fit a small first-card error predictor using development photos only."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from backend.clarification import Evidence, risk

from .build_queries import stable_id
from .category_report import load_suite
from .clarification_replay import POLICIES, inputs
from .dataset import load_queries

BUDGET = 0.20
COST = 0.25
FOLDS = 5
BASE = ("confidence", "margin", "entropy")
# Keep the two targets on identical feature columns.
FULL = (*BASE, "first_share", "mixed", "agreement")
FEATURES = {
    "calibrated": ("confidence",),
    "visual": BASE,
    "no_neighbors": (*BASE, "first_share", "mixed"),
    "learned": FULL,
    "gain": FULL,
}
SCORES = (*BASE, *FEATURES)


@dataclass(frozen=True)
class Example:
    article: str
    evidence: Evidence
    error: bool

    @property
    def recoverable(self):
        return self.error and self.article in self.evidence.options


def examples(queries, rows, catalog):
    for q, row in zip(queries, rows, strict=True):
        if q["split"] != "dev" or row["id"] != q["id"]:
            raise ValueError("Training requires paired development queries")
        first = row["direct"]["ids"][0]
        article = q["constraints"]["subcategory"]
        yield Example(article, Evidence(**row["evidence"]), catalog[first]["subcategory"] != article)


def fit(data, names, *, gain=False):
    """Standardize within each training fold. Solve L2 logistic regression by Newton steps."""
    x = np.array([[d.evidence.features()[k] for k in names] for d in data])
    y = np.array([d.recoverable if gain else d.error for d in data], dtype=float)
    if not 0 < y.sum() < len(y):
        raise ValueError("Both outcomes are required to fit a risk model")
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-8] = 1
    design = np.column_stack([np.ones(len(data)), (x - mean) / scale])
    beta = np.zeros(design.shape[1])
    penalty = np.diag([0.0] + [2.0] * len(names))
    for _ in range(40):
        p = 1 / (1 + np.exp(np.clip(-design @ beta, -40, 40)))
        gradient = design.T @ (p - y) + penalty @ beta
        hessian = design.T @ (design * (p * (1 - p))[:, None]) + penalty
        delta = np.linalg.solve(hessian, gradient)
        beta -= delta
        if np.linalg.norm(delta) < 1e-9:
            break
    else:
        raise ValueError("Logistic regression did not converge")
    weights = beta[1:] / scale
    return {
        "bias": round(float(beta[0] - mean @ weights), 8),
        "weights": {k: round(float(w), 8) for k, w in zip(names, weights, strict=True)},
    }


def threshold(values, limit):
    """Never split tied scores at the boundary or exceed the training question budget."""
    ordered = sorted(values, reverse=True)
    if len(ordered) <= limit:
        return 0.0
    above = [v for v in ordered[:limit] if v > ordered[limit]]
    return round((min(above) + ordered[limit]) / 2, 12) if above else round(ordered[0] + 1, 12)


def train(data):
    models = {key: fit(data, cols, gain=key == "gain") for key, cols in FEATURES.items()}
    thresholds = {}
    for key in SCORES:
        scores = [risk(d.evidence, key, {"models": models}) for d in data if d.evidence.eligible]
        thresholds[key] = threshold(scores, int(len(data) * BUDGET))
    return {"models": models, "thresholds": thresholds}


def partitions(data):
    articles = sorted({d.article for d in data}, key=stable_id)
    if len(articles) < FOLDS:
        raise ValueError("Too few independent development groups")
    folds = {article: i % FOLDS for i, article in enumerate(articles)}
    for fold in range(FOLDS):
        yield [d for d in data if folds[d.article] != fold], [d for d in data if folds[d.article] == fold]


def cross_validation(data):
    """Predict unseen types. Only a correct offered answer can repair a wrong first card."""
    outcomes = {p: [] for p in SCORES}
    for training, validation in partitions(data):
        params = train(training)
        for key in SCORES:
            for d in validation:
                value = risk(d.evidence, key, params)
                ask = d.evidence.eligible and value >= params["thresholds"][key]
                gain = ask and d.recoverable
                outcomes[key].append((value, d.error, ask, gain))
    return outcomes


def refit(folder):
    header, *rows = load_queries(folder / "clarification-dev.jsonl")
    if header["inputs"] != inputs("dev"):
        raise ValueError("Development inputs changed")
    catalog, queries = load_suite("dev")
    data = list(examples(queries, rows, catalog))
    cv = cross_validation(data)
    utilities = {
        k: sum(gain - COST * ask for _, _, ask, gain in values) for k, values in cv.items() if k in POLICIES
    }
    chosen = max(utilities, key=utilities.get)
    return {
        "training": header["inputs"],
        "index_sha256": header["index_sha256"],
        "budget": BUDGET,
        "cost": COST,
        "selected": chosen,
        **train(data),
    }, cv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    params, cv = refit(args.dir)
    for key, values in cv.items():
        asks = sum(v[2] for v in values)
        gains = sum(v[3] for v in values)
        print(f"{key}: {asks} questions, {gains} potential gains, net {gains - COST * asks:g}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(params, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print("Development choice:", params["selected"])


if __name__ == "__main__":
    main()
