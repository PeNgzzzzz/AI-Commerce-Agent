"""Post-retrieval preferences. Keep the base ranker blind to user history."""

from __future__ import annotations

import hashlib
import json
import math
import time
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

from .config import get_settings
from .constraints import _words

POSITIVE = {"reference": 0.45, "like": 1.0, "select": 1.0, "pair": 1.0}
ATTRS = ("brand", "color", "price", "style", "tags", "usage")
LONG = ("base_rank", *ATTRS)
SHORT = tuple(f"session_{k}" for k in ATTRS)
AGED = tuple(f"recent_{k}" for k in ATTRS) + ("recency",)
NEGATIVE = ("negative", "rejected_id")
VISUAL = ("visual_positive", "visual_negative")
FEATURES = {
    "learned": LONG,
    "session": LONG + SHORT,
    "decay": LONG + SHORT + AGED,
    "negative": LONG + SHORT + AGED + NEGATIVE,
    "visual": LONG + SHORT + AGED + NEGATIVE + VISUAL,
}
POLICIES = ("off", "legacy", "profile", *FEATURES)
VERSION = 1


def _affinity(p, other):
    price = max(0, 1 - abs(math.log((1 + p["price"]) / (1 + other["price"]))) / math.log(3))
    tags = set(p["tags"])
    other_tags = set(other["tags"])
    return (
        p["brand"] == other["brand"],
        p["color"] == other["color"],
        price,
        p.get("style") == other.get("style"),
        len(tags & other_tags) / max(1, len(tags | other_tags)),
        bool(set(p["use_cases"]).intersection(other["use_cases"])),
    )


def opinions(profile, catalog, now, article=None):
    """Last explicit opinion per product wins. No evidence from future events or other tasks."""
    latest = {}
    for e in profile.get("events", ()):
        kind = e["kind"]
        if kind not in POSITIVE and kind != "dislike" or not e["positions"] or e["at"] > now:
            continue
        pos = e["positions"][0]
        if not 1 <= pos <= len(e["slate"]):
            continue
        pid = e["slate"][pos - 1]
        p = catalog.get(pid)
        if not p or (article is not None and p["subcategory"] != article):
            continue
        # Browsing similar items must not revoke an explicit opinion.
        priority = (kind != "reference", e["at"])
        if pid not in latest or priority >= latest[pid][0]:
            latest[pid] = (priority, e, p)
    return [(e, p) for _, e, p in sorted(latest.values(), key=lambda item: item[1]["at"], reverse=True)]


def history(profile, catalog, article, now):
    for e, p in opinions(profile, catalog, now, article)[:24]:
        age = (now - e["at"]) / 86400
        yield p, POSITIVE.get(e["kind"], -1.0), e["episode"] == profile.get("_episode"), age


def _cosines(vectors, products, events, weights):
    """Compute a normalized weighted centroid without storing any uploaded pixels or vectors."""
    if not np.any(weights):
        return np.zeros(len(products))
    ids = [vectors.position[str(p["id"])] for p in products]
    old = [vectors.position[str(e[0]["id"])] for e in events]
    center = weights @ vectors.images[old]
    return vectors.images[ids] @ (center / max(1e-9, np.linalg.norm(center)))


def feature_matrix(products, history_rows, *, vectors=None):
    """The evaluator and online ranker use exactly this transform and base order."""
    n = len(products)
    rank = 1 / np.sqrt(1 + np.arange(n))
    if not history_rows:
        return np.column_stack([rank, np.zeros((n, len(FEATURES["visual"]) - 1))]).astype(np.float32)
    affinity = np.array([[_affinity(p, e[0]) for e in history_rows] for p in products])
    weights = np.asarray([e[1] for e in history_rows])
    days = np.asarray([e[3] for e in history_rows])
    positive = weights.clip(0)
    recent = np.exp2(-days / 14)
    negative = (-weights).clip(0) * recent
    short = positive * [e[2] and i < 4 for i, e in enumerate(history_rows)]

    def average(w):
        return np.einsum("ijk,j->ik", affinity, w) / max(1, w.sum())

    bad = {p["id"]: a for (p, *_), a in zip(history_rows, negative, strict=True) if a > 0}
    recency = (positive * recent).sum() / max(1, positive.sum())
    columns = [
        rank,
        average(positive),
        average(short),
        average(positive * recent),
        np.full(n, recency),
        average(negative) @ [0.32, 0.35, 0.06, 0.12, 0.10, 0.05],
        [bad.get(p["id"], 0) for p in products],
    ]
    if vectors is not None:
        columns += [_cosines(vectors, products, history_rows, w) for w in (positive * recent, negative)]
    else:
        columns.append(np.zeros((n, 2)))
    return np.column_stack(columns).astype(np.float32)


def signature():
    settings = get_settings()
    return {
        "version": VERSION,
        "catalog": hashlib.sha256(settings.catalog_path.read_bytes()).hexdigest(),
        "index": hashlib.sha256((settings.active_index_dir / "manifest.json").read_bytes()).hexdigest(),
        "base_ltr": hashlib.sha256((settings.ltr_model_dir / "model.txt").read_bytes()).hexdigest(),
    }


@lru_cache(maxsize=len(FEATURES))
def load_model(folder: Path, policy: str):
    from .ltr import lightgbm

    if policy not in FEATURES:
        raise ValueError("Unknown personalization model")
    try:
        meta = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        content = (folder / f"{policy}.txt").read_bytes()
        expected = meta["models"][policy]
        trained_on = meta["signature"]
    except (FileNotFoundError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise ValueError("Missing or incomplete model. Run make train-personalization.") from exc
    if trained_on != signature() or hashlib.sha256(content).hexdigest() != expected:
        raise ValueError("Personalization model and serving indexes do not match")
    model = lightgbm().Booster(model_str=content.decode("utf-8"))
    if model.feature_name() != list(FEATURES[policy]):
        raise ValueError("Unexpected personalization features")
    return model


def affinity_score(x):
    """Independent heuristic for the core installation."""
    negative = FEATURES["negative"].index("negative")
    return (
        x[:, 1:7] @ [0.85, 1.0, 0.20, 0.25, 0.35, 0.15]
        + x[:, 7:13] @ [0.30, 0.4, 0.05, 0.08, 0.12, 0.05]
        - x[:, negative] * 0.65
        - x[:, negative + 1] * 2
    )


def order(x, policy):
    """Relevance is a deterministic tie-breaker. A non-informative profile cannot move any card."""
    count = len(x)
    if policy == "off" or count < 2:
        return np.arange(count)
    if policy == "profile":
        delta = affinity_score(x)
        scores = 0.6 * x[:, 0] + delta
        if np.ptp(delta) < 1e-6:
            return np.arange(count)
    else:
        values = x[:, : len(FEATURES[policy])]
        if not np.any(np.ptp(values[:, 1:], axis=0) > 1e-6):
            return np.arange(count)
        model = load_model(get_settings().personalization_model_dir, policy)
        scores = model.predict(values, num_threads=1)
    if not np.isfinite(scores).all():
        raise ValueError("Personalization returned non-finite scores")
    return np.argsort(-scores, kind="stable")


def preference(profile, article):
    return {
        **profile.get("saved", {}).get("*", {}),
        **{k: v for k, v in profile.get("saved", {}).get(article, {}).items() if v is not None},
    }


def explicit_matches(p, saved):
    reasons = []
    for name in ("brand", "color"):
        if saved.get(name) and _words(p[name]) == saved[name]:
            reasons.append(f"saved {name} {p[name]}")
    if saved.get("budget") is not None and p["price"] <= saved["budget"]:
        reasons.append(f"usual budget up to ${saved['budget']:g}")
    return reasons


def rerank(products, profile, catalog, *, policy, mode, guarded=False, use_clip=False):
    """Reorder within each article's existing slots, retaining guarded image boundaries."""
    if not profile or profile.get("paused") or policy in {"off", "legacy"} or len(products) < 2:
        return products
    if (
        not profile.get("saved")
        and not profile.get("price_band")
        and not any(e["kind"] in POSITIVE or e["kind"] == "dislike" for e in profile.get("events", ()))
    ):
        return products
    now = profile.get("_now", time.time())
    groups = defaultdict(list)
    for i, p in enumerate(products):
        if i == 0 and mode == "image":
            continue
        groups[p["subcategory"], guarded and mode == "image" and i >= 3].append(i)
    result = list(products)
    for (article, _), slots in groups.items():
        if len(slots) < 2:
            continue
        events = list(history(profile, catalog, article, now))
        saved = preference(profile, article)
        band = profile.get("price_band") if saved.get("budget") is None else None
        if not events and not saved and not band:
            continue
        group = [products[i] for i in slots]
        reasons = [explicit_matches(p, saved) for p in group]
        vectors = None
        if policy == "visual" and events and use_clip:
            from .ltr_features import feature_index

            vectors = feature_index()
        matrix = feature_matrix(group, events, vectors=vectors)
        # A saved choice takes priority over weaker inferred interests within a type.
        permutation = order(matrix, policy)
        # Exact recent rejections outrank positive inferences, even if the
        # model has only trained on previously unseen items.
        rejected = (
            {p["id"] for p, weight, _, age in events if weight < 0 and age <= 14}
            if policy in {"profile", "negative", "visual"}
            else set()
        )
        budget_match = [
            (band == "low" and p["price"] <= 80) or (band == "high" and p["price"] >= 120) for p in group
        ]
        permutation = sorted(
            permutation, key=lambda i: (group[i]["id"] in rejected, -len(reasons[i]), -budget_match[i])
        )
        for dst_idx, src_idx in enumerate(permutation):
            p = group[src_idx]
            why = list(reasons[src_idx])
            if budget_match[src_idx]:
                why.append("matches your recent price range")
            if dst_idx < src_idx and events and not why:
                if policy == "profile":
                    for j, attr in ((1, "brand"), (2, "color")):
                        if matrix[src_idx, j] > 0 and matrix[src_idx, j] > matrix[:, j].min():
                            why.append(f"{p[attr]} in your recent choices")
                if not why:
                    why.append("ranked using your product feedback")
            debug = {
                **p.get("match_debug", {}),
                "preference_policy": policy,
                "before_preferences": slots[src_idx] + 1,
                "preference_reasons": why,
            }
            result[slots[dst_idx]] = {**p, "match_debug": debug}
    return result
