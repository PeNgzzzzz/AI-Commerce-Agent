"""Paired photo-edit ablations with frozen CLIP vectors and a frozen LambdaMART model."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from importlib.metadata import version
from pathlib import Path
from time import perf_counter_ns

import numpy as np

from backend.config import get_settings
from backend.embeddings import (
    ensure_indexes_loaded,
    get_image_embedding,
    get_text_embedding,
)
from backend.ltr import get_ranker
from backend.retrieval import get_lexical_index, retrieve_products_debug
from backend.shopping_language import Request
from backend.vector_cache import TextVectorCache, request_cache
from backend.visual_category import (
    TEXT_WEIGHT,
    CategoryIndex,
    CategoryPolicy,
    category_index,
)

from .build_category_edits import EDITS
from .build_queries import BENCHMARK, CATALOG, ROOT
from .category_report import ARMS, load_suite, report
from .dataset import load_queries
from .eval_ltr import check_training, ids
from .eval_retrieval import load_query_image, save


def policy_for(arm):
    group = ARMS[arm]
    if group == "legacy":
        return "legacy"
    if group == "first":
        return CategoryPolicy(gate="first")
    return CategoryPolicy(
        expand="E" in group, gate="confidence" if "G" in group else "off", rerank=arm.endswith("R")
    )


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(split):
    fixture = BENCHMARK if split == "masked" else EDITS
    return {"split": split, "catalog_sha256": digest(CATALOG), "edits_sha256": digest(fixture)}


def metadata(split, catalog, queries):
    settings = get_settings()
    if not settings.use_mock_openai or settings.rerank_candidate_pool_size != 50:
        raise ValueError("Run locally with USE_MOCK_OPENAI=true and a 50-item pool")
    if digest(settings.catalog_path) != digest(CATALOG):
        raise ValueError("Use the bundled serving catalog")
    ensure_indexes_loaded(allow_build=False)
    model = get_ranker().metadata
    check_training(catalog, model)
    training = load_queries(settings.ltr_model_dir / "training-only.jsonl")
    for key in ("external_image_id", "pixels_sha256"):
        if {q[key] for q in queries if key in q}.intersection(q[key] for q in training):
            raise ValueError(f"Training photo leaked into edits by {key}")
    return {
        **inputs(split),
        "ranker_sha256": model["model_sha256"],
        "index_sha256": model["signature"]["index_sha256"],
        "source": {
            name: digest(ROOT / "backend" / name) for name in ("visual_category.py", "retrieval.py")
        },
        "clip": settings.clip_model_name,
        "engine": settings.vector_engine,
        "versions": {k: version(k) for k in ("numpy", "torch", "transformers", "lightgbm")},
    }


def probes(vector, exclude_id):
    """Compare the visual signals before seeing the requested color or price."""
    index = category_index()
    prediction = index.predict(vector, exclude_id)
    if exclude_id is not None:
        # Check the fast leave-one-out update against a full refit outside the timed section.
        i = index.position[exclude_id]
        keep = np.arange(len(index.products)) != i
        index = CategoryIndex(
            index.products[:i] + index.products[i + 1 :], index.images[keep], index.text[keep]
        )
        refit = index.predict(vector)
        np.testing.assert_allclose(
            [prediction.support.get(a, 0) for a in index.articles],
            [refit.support.get(a, 0) for a in index.articles],
            atol=1e-10,
        )
    near = np.argsort(-(index.images @ vector), kind="stable")[:3]
    votes = [index.products[i]["subcategory"] for i in near]
    # Ablate the three image-to-article signals using the same query and catalog.
    q = np.asarray(vector, dtype=np.float64)
    q = q / np.linalg.norm(q)

    def cosine(sums):
        return (sums @ q) / np.maximum(np.linalg.norm(sums, axis=1), 1e-12)

    ridge = q @ index.weights
    images = cosine(index.image_sums)
    descriptions = TEXT_WEIGHT * cosine(index.text_sums)
    signals = {
        "ridge": ridge,
        "images": images,
        "descriptions": descriptions,
        "centroids": images + descriptions,
        "ridge_images": ridge + images,
        "ridge_descriptions": ridge + descriptions,
    }
    return {
        "nearest": votes[0],
        "consensus": votes[0] if len(set(votes)) == 1 else None,
        **{name: index.articles[int(np.argmax(values))] for name, values in signals.items()},
        "top": list(prediction.support)[:3],
        "confidence": round(prediction.confidence, 8),
        "exact": prediction.exact,
    }


def compare(query, vector, offset, positions):
    # Uploads supply only text and pixels. The catalog regression also masks the reference ID.
    exclude_id = query.get("image_product_id")
    if exclude_id is None:
        req = Request.parse(query["query"], get_lexical_index().vocabulary, 0)
        text, filters = req.query, req.changes
    else:
        text, filters = query["query"], None  # Same request as the original ranker benchmark.
    if text:
        get_text_embedding(text)  # Prime the request cache before measuring any arm.
    diagnostic = probes(vector, exclude_id)
    results, pools, timings = {}, {}, {}
    names = list(ARMS)
    start = offset % len(names)
    for name in names[start:] + names[:start]:
        strategy = "rules" if name.startswith("rules") else "ltr-guarded"
        policy = policy_for(name)
        begin = perf_counter_ns()
        response = retrieve_products_debug(
            query=text,
            constraints=filters,
            exclude_id=exclude_id,
            image_embedding=vector,
            mode="multimodal",
            strategy=strategy,
            top_k=3,
            category_policy=policy,
        )
        elapsed = (perf_counter_ns() - begin) / 1000
        if name in ("legacy", "EGR"):
            timings[name] = round(elapsed)
        if policy != "legacy":
            route = response["visual_category"]
            if (
                route["article"] != diagnostic["top"][0]
                or round(route["confidence"], 8) != diagnostic["confidence"]
            ):
                raise ValueError(f"{query['id']}: prediction changed between policies")
            if name == "EGR":
                diagnostic["allowed"] = route["allowed"]
        group = ARMS[name]
        pool = [positions[pid] for pid in ids(response["candidate_pool"])]
        if pools.setdefault(group, pool) != pool:
            raise ValueError(f"{query['id']}: {name} changed its paired ordered pool")
        results[name] = ids(response["final_results"])
    return {
        "id": query["id"],
        "prediction": diagnostic,
        "pools": {g: pools[g] for g in dict.fromkeys(ARMS.values())},
        "results": {arm: results[arm] for arm in ARMS},
        "us": timings,
    }


def collect(queries, catalog):
    positions = {pid: i for i, pid in enumerate(catalog)}
    # Cache only text vectors. Every arm still performs search, filtering and ranking.
    token = request_cache.set(TextVectorCache(capacity=512, ttl=3600))
    try:
        for i, query in enumerate(queries):
            image = load_query_image(query, catalog)
            vector = get_image_embedding(image)
            if not i:
                compare(query, vector, 0, positions)  # Untimed warm-up of all arms.
            yield compare(query, vector, i, positions)
            if (i + 1) % 100 == 0:
                print(f"{i + 1}/{len(queries)} photos", flush=True)
    finally:
        request_cache.reset(token)


def write(path, header, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    partial = path.with_suffix(".partial")
    with partial.open("w", encoding="utf-8") as handle:
        print(json.dumps(header, separators=(",", ":")), file=handle)
        for row in rows:
            print(json.dumps(row, separators=(",", ":"), allow_nan=False), file=handle)
    partial.replace(path)


def replay(path, split):
    catalog, queries = load_suite(split)
    header, *records = load_queries(path)
    if any(header.get(key) != value for key, value in inputs(split).items()):
        raise ValueError("Photo suite, catalog or split changed")
    method = Path(os.path.relpath(ROOT / "docs/visual-category.md", path.parent))
    return report(header, records, queries, catalog, method.as_posix())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--split", choices=("dev", "test", "masked"), required=True)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    raw = args.dir / f"category-{args.split}.jsonl"
    summary = raw.with_suffix(".md")
    if not args.verify:
        catalog, queries = load_suite(args.split)
        write(raw, metadata(args.split, catalog, queries), collect(queries, catalog))
    content = replay(raw, args.split)
    if args.verify:
        if content != summary.read_text(encoding="utf-8"):
            parser.error(f"Recomputed results differ from {summary}")
        print(f"Verified all paired rankings in {summary}")
    else:
        save(summary, content)
        print(content)


if __name__ == "__main__":
    main()
