"""Numeric features shared by LambdaMART training and local CLIP serving."""

from __future__ import annotations

import re
from functools import lru_cache

import numpy as np

from .config import get_settings
from .embeddings import load_catalog

# None of the feature columns encodes a product, query, task or category ID.
SIGNALS = (
    "base_hybrid_score",
    "lexical_score",
    "text_score",
    "text_to_image_score",
    "image_score",
    "intent_seed_score",
    "query_alignment_score",
    "query_attribute_score",
    "intent_filter_score",
    "rerank_bonus",
    "hybrid_score",
)
SCORE_NAMES = (*SIGNALS, "rule_reciprocal_rank", "has_text", "has_image")
COSINE_NAMES = (
    "text_to_text_cos",
    "text_to_image_cos",
    "image_to_text_cos",
    "image_to_image_cos",
)
NEIGHBOR_FIELDS = ("subcategory", "category", "color", "gender", "brand")
FEATURE_NAMES = (
    *SCORE_NAMES,
    *COSINE_NAMES,
    "title_overlap",
    "tag_overlap",
    *(f"neighbor_{field}" for field in NEIGHBOR_FIELDS),
    "article_mean_cos",
    "article_best_cos",
)
FEATURE_VERSION = 1


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


class FeatureIndex:
    """Read the same normalized catalog vectors as the first retrieval stage."""

    def __init__(self, products: list[dict], text: np.ndarray, images: np.ndarray):
        self.position = {str(p["id"]): i for i, p in enumerate(products)}
        if (
            text.shape != images.shape
            or text.ndim != 2
            or len(text) != len(products)
            or len(self.position) != len(products)
        ):
            raise ValueError("Feature index and catalog must align")
        self.text = text
        self.images = images
        self.titles = [tokens(p.get("name", "")) for p in products]
        self.tags = [tokens(" ".join(p.get("tags", []))) for p in products]
        self.attributes = {
            name: np.unique([p.get(name, "") for p in products], return_inverse=True)[1].reshape(-1)
            for name in NEIGHBOR_FIELDS
        }

    def context(self, similarities: np.ndarray, positions: np.ndarray, exclude_id: str | None):
        # Mask before computing either the nearest-neighbor votes or article statistics.
        # The reference product never gets a vote, including after a color/price filter.
        eligible = np.arange(len(similarities))
        if exclude_id is not None:
            eligible = eligible[eligible != self.position[str(exclude_id)]]
        neighbors = eligible[np.argsort(-similarities[eligible], kind="stable")[:10]]
        weights = 1 / np.sqrt(np.arange(1, len(neighbors) + 1))
        weights /= weights.sum()
        for codes in self.attributes.values():
            support = np.bincount(codes[neighbors], weights=weights, minlength=int(codes.max()) + 1)
            yield support[codes[positions]]
        types = self.attributes["subcategory"]
        labels = types[eligible]
        counts = np.bincount(labels, minlength=int(types.max()) + 1)
        total = np.bincount(labels, weights=similarities[eligible], minlength=len(counts))
        best = np.full(len(counts), -np.inf)
        np.maximum.at(best, labels, similarities[eligible])
        active = types[positions]
        yield total[active] / counts[active]
        yield best[active]

    def matrix(self, query: str, ranked: list[dict], vectors: dict, exclude_id: str | None) -> np.ndarray:
        if not ranked:
            return np.empty((0, len(FEATURE_NAMES)), dtype=np.float32)
        if not {"image", "text"}.intersection(vectors):
            raise ValueError("Ranking requires a text or image embedding")
        positions = np.array([self.position[str(p["id"])] for p in ranked])
        if exclude_id is not None and self.position[str(exclude_id)] in positions:
            raise ValueError("Reference leaked into LTR candidates")
        n = len(ranked)
        signals = np.array([[p["match_debug"][name] for name in SIGNALS] for p in ranked])
        columns = [
            signals,
            1 / np.arange(1, n + 1),
            np.full(n, "text" in vectors),
            np.full(n, "image" in vectors),
        ]
        # For image edits the photo determines the neighborhood even if the text names a new color.
        for channel in ("text", "image"):
            if channel not in vectors:
                columns.extend([np.zeros(n), np.zeros(n)])
                continue
            vector = np.asarray(vectors[channel], dtype=np.float32)
            similarities = self.images @ vector
            columns.extend([self.text[positions] @ vector, similarities[positions]])
        words = tokens(query)
        for field in (self.titles, self.tags):
            columns.append([len(words & field[i]) / max(1, len(words)) for i in positions])
        columns.extend(self.context(similarities, positions, exclude_id))
        features = np.column_stack(columns).astype(np.float32)
        if features.shape != (n, len(FEATURE_NAMES)) or not np.isfinite(features).all():
            raise ValueError("Invalid LTR features")
        return features


@lru_cache(maxsize=1)
def feature_index() -> FeatureIndex:
    settings = get_settings()
    if not settings.clip_text_enabled:
        raise ValueError("The learned ranker requires local CLIP text and image embeddings")
    folder = settings.active_index_dir
    return FeatureIndex(
        load_catalog(),
        np.load(folder / "text_embeddings.npy", mmap_mode="r", allow_pickle=False),
        np.load(folder / "image_embeddings.npy", mmap_mode="r", allow_pickle=False),
    )
