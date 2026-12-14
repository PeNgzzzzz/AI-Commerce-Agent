"""Optional native LightGBM reranker for local CLIP retrieval."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

from .config import get_settings
from .ltr_features import FEATURE_NAMES, FEATURE_VERSION


def lightgbm():
    try:
        import lightgbm as lgb
    except (ImportError, OSError) as exc:
        raise RuntimeError(
            "Install the optional ranker with make install-ltr. On macOS use scripts/ltr-python.sh."
        ) from exc
    return lgb


def index_signature() -> dict:
    settings = get_settings()
    if not settings.clip_text_enabled:
        raise ValueError("LambdaMART requires local CLIP")
    manifest = settings.active_index_dir / "manifest.json"
    return {
        "index_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
        "candidate_pool": settings.rerank_candidate_pool_size,
        "feature_version": FEATURE_VERSION,
        "features": list(FEATURE_NAMES),
    }


def score_order(scores: np.ndarray, features: np.ndarray, mode: str, *, guarded: bool = False) -> np.ndarray:
    """Stable ties. Optional serving policy depends only on runtime features."""
    if scores.shape != (len(features),) or not np.isfinite(scores).all():
        raise ValueError("Invalid LambdaMART predictions")
    order = np.argsort(-scores, kind="stable")
    if not guarded or not len(order):
        return order
    if mode == "multimodal" and np.any(features[:, FEATURE_NAMES.index("intent_filter_score")]):
        # Strong activity switches have very few examples in the training data.
        return np.arange(len(order))
    if mode == "image" or (mode == "multimodal" and not features[0, FEATURE_NAMES.index("has_text")]):
        # Reorder within the first three and the tail independently.
        order = np.concatenate((order[order < 3], order[order >= 3]))
        if features[0, FEATURE_NAMES.index("image_to_image_cos")] >= 0.99999:
            return np.concatenate(([0], order[order != 0]))
    return order


class Ranker:
    def __init__(self, folder: Path):
        manifest_path = folder / "model.json"
        model_path = folder / "model.txt"
        if not manifest_path.is_file() or not model_path.is_file():
            raise FileNotFoundError("No trained LambdaMART model. Run make train-ltr.")
        self.metadata = json.loads(manifest_path.read_text(encoding="utf-8"))
        if self.metadata["signature"] != index_signature():
            raise ValueError("LambdaMART index, pool or features changed. Run make train-ltr.")
        model = model_path.read_bytes()
        if hashlib.sha256(model).hexdigest() != self.metadata["model_sha256"]:
            raise ValueError("LambdaMART model does not match its manifest")
        self.booster = lightgbm().Booster(model_str=model.decode("utf-8"))
        if self.booster.feature_name() != list(FEATURE_NAMES):
            raise ValueError("Unexpected feature order in LambdaMART model")

    def rerank(self, ranked: list[dict], features: np.ndarray, mode: str, *, guarded: bool) -> list[dict]:
        if features.shape != (len(ranked), len(FEATURE_NAMES)):
            raise ValueError("Feature matrix and products must align")
        if len(ranked) < 2:
            return ranked
        predictions = self.booster.predict(features, num_threads=1)
        order = score_order(predictions, features, mode, guarded=guarded)
        results = []
        for i in order:
            product = ranked[i]
            debug = {
                **product["match_debug"],
                "rule_position": int(i + 1),
                "ltr_score": round(float(predictions[i]), 6),
                "ranker": "ltr-guarded" if guarded else "ltr",
            }
            results.append({**product, "match_debug": debug})
        return results


@lru_cache(maxsize=1)
def get_ranker() -> Ranker:
    return Ranker(get_settings().ltr_model_dir)
