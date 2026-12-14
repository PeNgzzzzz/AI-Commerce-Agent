"""Collect rule-ordered candidate pools once. Attach labels only after retrieval."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

import numpy as np

from backend.config import get_settings
from backend.embeddings import ensure_indexes_loaded, load_catalog
from backend.ltr_features import FEATURE_NAMES

from .augment_ltr import training_photos
from .build_queries import BENCHMARK, render
from .build_unseen import UNSEEN
from .dataset import load_queries, validate_queries
from .eval_retrieval import run_query_debug
from .metrics import excluded_id, relevance

TOP_K = 20
SUITES = (BENCHMARK, UNSEEN)
FOLDS = 5


@dataclass
class Pool:
    query: dict
    ids: list[str]
    features: np.ndarray

    @property
    def article(self):
        return self.query["expected_subcategories"][0]

    @property
    def training_only(self):
        return self.query["task"].startswith("train-")

    @property
    def diagnostic(self):
        return self.query["task"] == "exact" or bool(self.query.get("expect_empty"))

    @property
    def labels(self):
        grades = relevance(self.query)
        return [grades.get(pid, 0) for pid in self.ids]

    @property
    def informative(self):
        return not self.diagnostic and len(set(self.labels)) >= 2

    @property
    def annotations(self):
        q = self.query
        products = set(relevance(q)) | set(q.get("negative_product_ids", []))
        if q.get("image_product_id"):
            products.add(q["image_product_id"])
        return products


def inputs(split: str):
    settings = get_settings()
    if not settings.clip_text_enabled:
        raise ValueError("Use local CLIP to collect LambdaMART examples")
    if split not in ("dev", "test"):
        raise ValueError("Use one split at a time")
    if BENCHMARK.read_text(encoding="utf-8") != render(settings.catalog_path):
        raise ValueError("Stale catalog labels. Run make check-eval-data")
    catalog = {str(p["id"]): p for p in load_catalog()}
    queries = [q for path in SUITES for q in load_queries(path)]
    validate_queries(queries, catalog)
    ensure_indexes_loaded(allow_build=False)
    return catalog, [q for q in queries if q["split"] == split]


def collect_dev() -> list[Pool]:
    catalog, queries = inputs("dev")
    extra = training_photos(catalog, queries, get_settings().raw_dataset_dir)
    validate_queries(queries + extra, catalog)
    queries.extend(extra)
    pools = []
    for i, query in enumerate(queries):
        if i % 100 == 0:
            print(f"Extracting development features · {i}/{len(queries)}", flush=True)
        payload, _ = run_query_debug(query, TOP_K, catalog, "rules", include_ltr_features=True)
        ids = [str(p["id"]) for p in payload["heuristic_reranked"]]
        if len(set(ids)) != len(ids) or excluded_id(query) in ids:
            raise ValueError(f"Invalid candidate list for {query['id']}")
        if set(ids) != {str(p["id"]) for p in payload["candidate_pool"]}:
            raise ValueError("Rules changed the candidate set")
        pools.append(Pool(query, ids, payload["ltr_features"]))
    return pools


def fold_ids(pools: list[Pool]) -> list[int]:
    if not pools or any(p.query["split"] != "dev" for p in pools):
        raise ValueError("Only development examples can enter training")
    articles = sorted(
        {p.article for p in pools if not p.training_only},
        key=lambda a: hashlib.sha256(f"42:{a}".encode()).digest(),
    )
    if len(articles) < FOLDS:
        raise ValueError("Too few article groups for cross-validation")
    assignment = {article: i % FOLDS for i, article in enumerate(articles)}
    return [assignment[p.article] for p in pools]


def fold_indices(pools: list[Pool], folds: list[int], fold: int):
    valid = [i for i, f in enumerate(folds) if f == fold and not pools[i].training_only]
    # Activity-change probes can use a photo from another article type.
    # Purge any training group sharing a labeled product or reference with validation.
    reserved = set().union(*(pools[i].annotations for i in valid))
    train = [
        i
        for i, f in enumerate(folds)
        if f != fold and pools[i].informative and pools[i].annotations.isdisjoint(reserved)
    ]
    return train, valid


def development_hash(queries: list[dict]) -> str:
    if any(q["split"] != "dev" for q in queries):
        raise ValueError("Development fingerprint cannot include other splits")
    return hashlib.sha256(json.dumps(queries, sort_keys=True).encode()).hexdigest()


def save_examples(path, pools: list[Pool], folds: list[int]):
    """Auditable numeric snapshot. IDs are recorded separately from the feature matrix."""
    if any(p.query["split"] != "dev" for p in pools):
        raise ValueError("Refusing to write test labels to training data")
    np.savez_compressed(
        path,
        query_ids=[p.query["id"] for p in pools],
        fold_ids=folds,
        group_sizes=[len(p.ids) for p in pools],
        informative=[p.informative for p in pools],
        training_only=[p.training_only for p in pools],
        product_ids=[pid for p in pools for pid in p.ids],
        labels=np.array([label for p in pools for label in p.labels], dtype=np.int32),
        features=np.vstack([p.features for p in pools]),
        feature_names=FEATURE_NAMES,
    )
