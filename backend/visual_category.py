"""Catalog-only article prediction and selective routing of CLIP photo edits."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import Literal

import numpy as np

from .constraints import Constraints
from .embeddings import load_catalog
from .ltr_features import feature_index

RIDGE = 0.1
TEXT_WEIGHT = 2.0
TEMPERATURE = 0.085
CONFIDENCE = 0.80
N_TYPES = 3
PER_TYPE = 3


@dataclass(frozen=True)
class CategoryPolicy:
    expand: bool = True
    gate: Literal["confidence", "first", "off"] = "confidence"
    rerank: bool = True


@dataclass(frozen=True)
class Prediction:
    # Ordered by decreasing support. Ties follow the sorted catalog vocabulary.
    support: dict[str, float]
    exact: bool

    @property
    def article(self) -> str:
        return next(iter(self.support))

    @property
    def confidence(self) -> float:
        return self.support[self.article]

    def credible_set(self, eligible: dict[str, list[int]]) -> frozenset[str]:
        """Minimum prefix covering 80% of the probability on feasible types."""
        if self.exact:
            return frozenset({self.article})
        if self.article not in eligible:
            # Do not force a runner-up when the most likely type is unavailable.
            return frozenset()
        mass = sum(self.support[a] for a in eligible)
        selected = set()
        cumulative = 0.0
        for article in eligible:
            selected.add(article)
            cumulative += self.support[article]
            if cumulative >= CONFIDENCE * mass:
                break
        return frozenset(selected)

    def rerank(self, products: list[dict]) -> list[dict]:
        """Preserve within-article order. Give alternatives a chance on ambiguous photos."""
        counts = Counter()
        scored = []
        for rank, product in enumerate(products, 1):
            article = product["subcategory"]
            probability = self.support.get(article, 0.0)
            score = probability / (1 + counts[article] ** 2)
            counts[article] += 1
            debug = {
                **product["match_debug"],
                "article_support": round(probability, 6),
                "article_score": round(score, 6),
                "pre_article_rank": rank,
            }
            scored.append((score, {**product, "match_debug": debug}))
        scored.sort(key=lambda pair: -pair[0])
        return [product for _, product in scored]


def _unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


class CategoryIndex:
    """Fit one-vs-rest ridge and CLIP centroids from the serving catalog only."""

    def __init__(self, products: list[dict], images: np.ndarray, text: np.ndarray):
        self.products = products
        self.position = {str(p["id"]): i for i, p in enumerate(products)}
        if (
            images.ndim != 2
            or images.shape != text.shape
            or not len(products)
            or len(images) != len(products)
            or len(self.position) != len(products)
            or not all(p.get("subcategory") for p in products)
        ):
            raise ValueError("Article labels, IDs and CLIP vectors must align")
        self.images = _unit(np.asarray(images, dtype=np.float64))
        self.text = _unit(np.asarray(text, dtype=np.float64))
        if not np.isfinite(self.images).all() or not np.isfinite(self.text).all():
            raise ValueError("Non-finite catalog embeddings")
        names, codes = np.unique([p["subcategory"] for p in products], return_inverse=True)
        self.articles = names.tolist()
        self.codes = codes.reshape(-1)
        self.members = {a: np.flatnonzero(self.codes == i) for i, a in enumerate(self.articles)}
        y = np.eye(len(names))[self.codes]
        x = self.images
        # Cache the ridge projection so exclusions only require a rank-one update.
        self.projection = np.linalg.solve(x.T @ x + RIDGE * np.eye(x.shape[1]), x.T)
        self.weights = self.projection @ y
        self.image_sums = y.T @ x
        self.text_sums = y.T @ self.text
        self.centroids = _unit(self.image_sums) + TEXT_WEIGHT * _unit(self.text_sums)

    def predict(self, embedding, exclude_id: str | None = None) -> Prediction | None:
        q = np.asarray(embedding, dtype=np.float64)
        if q.shape != (self.images.shape[1],) or not np.isfinite(q).all() or not np.linalg.norm(q):
            raise ValueError("Expected one finite, nonzero CLIP image vector")
        q = _unit(q)
        similarities = self.images @ q
        logits = q @ self.weights + self.centroids @ q
        if exclude_id in self.position:
            if len(self.products) == 1:
                return None
            i = self.position[exclude_id]
            c = self.codes[i]
            similarities[i] = -np.inf
            # Sherman-Morrison gives the same ridge fit as deleting the reference.
            x, column = self.images[i], self.projection[:, i]
            residual = x @ self.weights
            residual[c] -= 1
            logits += (q @ column) / (1 - x @ column) * residual
            if len(self.members[self.articles[c]]) == 1:
                logits[c] = -np.inf
            else:
                centroid = _unit(self.image_sums[c] - x) + TEXT_WEIGHT * _unit(
                    self.text_sums[c] - self.text[i]
                )
                logits[c] += (centroid - self.centroids[c]) @ q

        identical = np.unique(self.codes[similarities >= 0.99999])
        if len(identical):
            # Never pick an arbitrary label for duplicate vectors with conflicting tags.
            return Prediction(
                {self.articles[i]: 1 / len(identical) for i in identical}, len(identical) == 1
            )
        weights = np.exp((logits - logits.max()) / TEMPERATURE)
        support = weights / weights.sum()
        order = np.argsort(-support, kind="stable")
        return Prediction({self.articles[i]: float(support[i]) for i in order if support[i] > 0}, False)

    def route(
        self,
        prediction: Prediction,
        embedding,
        constraints: Constraints,
        exclude_id: str | None,
        policy: CategoryPolicy,
    ) -> tuple[Constraints, list[str]]:
        """Build a credible set over eligible types. Never persist an inferred filter."""
        if not policy.expand and policy.gate == "off":
            return constraints, []
        eligible = {}
        for article in prediction.support:
            rows = [
                i
                for i in self.members[article]
                if str(self.products[i]["id"]) != exclude_id and constraints.matches(self.products[i])
            ]
            if rows:
                eligible[article] = rows
            if policy.gate == "first":
                break
            if policy.gate == "confidence" and prediction.article in eligible:
                if prediction.confidence >= CONFIDENCE:
                    break
            elif not policy.expand or len(eligible) == N_TYPES:
                break
        if policy.gate == "first":
            constraints = replace(constraints, subcategories=frozenset({prediction.article}))
        elif policy.gate == "confidence":
            constraints = replace(constraints, subcategories=prediction.credible_set(eligible))
        reserved = []
        if policy.expand:
            for article, rows in list(eligible.items())[:N_TYPES]:
                if constraints.subcategories and article not in constraints.subcategories:
                    break
                order = np.argsort(-(self.images[rows] @ embedding), kind="stable")
                reserved.extend(str(self.products[rows[i]]["id"]) for i in order[:PER_TYPE])
        return constraints, reserved


@lru_cache(maxsize=1)
def category_index() -> CategoryIndex:
    index = feature_index()
    return CategoryIndex(load_catalog(), index.images, index.text)
