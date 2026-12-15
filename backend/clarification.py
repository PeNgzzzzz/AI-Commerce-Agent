"""Question selection for a photo edit. Only serving-time evidence enters a decision."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .config import ClarificationPolicy, get_settings
from .constraints import Constraints
from .visual_category import Prediction


@dataclass(frozen=True)
class Evidence:
    options: tuple[str, ...]
    confidence: float
    margin: float
    entropy: float
    first_share: float
    agreement: float
    mixed: int

    @property
    def eligible(self) -> bool:
        return len(self.options) >= 2

    def features(self) -> dict[str, float]:
        return {
            "confidence": self.confidence,
            "margin": self.margin,
            "entropy": self.entropy,
            "first_share": self.first_share,
            "agreement": self.agreement,
            "mixed": self.mixed,
        }


def observe(
    prediction: Prediction,
    filters: Constraints,
    catalog: dict[str, dict],
    image_scores: dict[str, float],
    results: list[dict],
) -> Evidence:
    """Use the original user filters, before the category gate drops alternative types."""
    allowed = {p["subcategory"] for p in catalog.values() if filters.matches(p)}
    weights = prediction.support
    feasible = [name for name in weights if name in allowed]
    first = results[0]["subcategory"]
    total = sum(weights[k] for k in feasible)
    neighbors = [catalog[i]["subcategory"] for i in list(image_scores)[:5]]
    probabilities = list(weights.values())
    return Evidence(
        options=tuple(feasible[:3]),
        confidence=round(prediction.confidence, 8),
        margin=round(prediction.confidence - (probabilities[1] if len(probabilities) > 1 else 0), 8),
        entropy=round(-sum(p * math.log(p) for p in probabilities if p > 0), 8),
        first_share=round(weights.get(first, 0) / total, 8) if total else 0.0,
        agreement=neighbors.count(first) / max(1, len(neighbors)),
        mixed=int(any(p["subcategory"] != first for p in results[1:3])),
    )


@lru_cache(maxsize=2)
def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parameters() -> dict:
    return _read(get_settings().clarification_model_path)


def risk(evidence: Evidence, policy: str, params: dict) -> float:
    if policy == "confidence":
        return 1 - evidence.confidence
    if policy == "margin":
        return 1 - evidence.margin
    if policy == "entropy":
        return evidence.entropy
    # A small logistic model ships as plain coefficients. No training dependencies at runtime.
    model = params["models"][policy]
    values = evidence.features()
    z = model["bias"] + sum(values[name] * weight for name, weight in model["weights"].items())
    return 1 / (1 + math.exp(-max(-40, min(40, z))))


def should_ask(evidence: Evidence, policy: ClarificationPolicy, params: dict | None = None) -> bool:
    if policy == "off" or not evidence.eligible:
        return False
    if policy == "always":
        return True
    params = parameters() if params is None else params
    return risk(evidence, policy, params) >= params["thresholds"][policy]
