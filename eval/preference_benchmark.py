"""Reproduce the fashion ablation with the production CLIP index and feedback features."""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import numpy as np

from backend import taste
from backend.config import get_settings

from .build_queries import BENCHMARK, CATALOG
from .feedback_cases import NOW, cases, partitions, shuffled
from .personalization_metrics import (
    SEED,
    TREES,
    dump_rows,
    load_rows,
    publish,
    train_ranker,
)


def question(article):
    return "Show me " + article.replace("_", " ")


def query(text, policy="off", profile=None):
    from backend.retrieval import retrieve_products_debug

    with patch.object(get_settings(), "personalization_policy", policy):
        return retrieve_products_debug(
            query=text, mode="text", strategy="ltr-guarded", top_k=50, user_profile=profile
        )


def ids(products):
    return [str(p["id"]) for p in products]


def slate(catalog, article):
    result = query(question(article))["final_results"]
    if sorted(ids(result)) != sorted(pid for pid, p in catalog.items() if p["subcategory"] == article):
        raise ValueError("Base query must retrieve every product of exactly one article")
    return result


def train(catalog, articles):
    from backend.ltr_features import feature_index

    folder = get_settings().personalization_model_dir
    vectors = feature_index()
    folder.mkdir(parents=True, exist_ok=True)
    rows, labels, sizes = [], [], []
    for article in articles:
        ranked = slate(catalog, article)
        for case in cases(catalog, article):
            if case.step != 2:
                continue
            profile = case.profile(catalog)
            events = list(taste.history(profile, catalog, article, NOW))
            matrix = taste.feature_matrix(ranked, events, vectors=vectors)
            # Preserve the full-slate features used by serving, but only learn
            # from the previously unseen, eligible products.
            indices = [i for i, pid in enumerate(ids(ranked)) if pid in case.pool]
            rows.append(matrix[indices])
            labels.extend(int(str(ranked[i]["id"]) in case.positives) for i in indices)
            sizes.append(len(indices))
    x = np.concatenate(rows)
    y = np.array(labels, dtype=np.int32)
    meta = {
        "signature": taste.signature(),
        "train_articles": articles,
        "seed": SEED,
        "trees": TREES,
        "groups": len(sizes),
        "rows": len(x),
        "models": {},
    }
    for policy, features in taste.FEATURES.items():
        booster = train_ranker(x, y, sizes, features)
        content = booster.model_to_string().encode()
        meta["models"][policy] = hashlib.sha256(content).hexdigest()
        (folder / f"{policy}.txt").write_bytes(content)
    (folder / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    taste.load_model.cache_clear()
    print(f"Fitted {len(meta['models'])} rankers on {len(sizes)} shoppers, {len(x)} items", flush=True)
    return meta


def project(ranked, case):
    positions = {pid: i for i, pid in enumerate(case.pool)}
    indices = [positions[p] for p in ids(ranked) if p in positions]
    if sorted(indices) != list(range(len(case.pool))) or len(indices) > 10:
        raise ValueError("A strategy changed the eligible set")
    return "".join(map(str, indices))


def replay(catalog, articles, *, timings=None):
    rows = []
    for article in articles:
        base = slate(catalog, article)
        text = question(article)
        examples = list(cases(catalog, article))
        cache = {}
        for case in examples:
            profile = case.profile(catalog)
            ranks = {}
            timed = timings is not None and case.step == 2 and case.block == 0
            # Rotate execution order on the warm path.
            offset = len(rows) % len(taste.POLICIES)
            for policy in taste.POLICIES[offset:] + taste.POLICIES[:offset]:
                actual = None
                if timed or policy == "legacy":
                    start = time.perf_counter_ns()
                    actual = query(text, policy, profile)["final_results"]
                    if timed:
                        timings[policy].append(round((time.perf_counter_ns() - start) / 1000))
                if policy == "legacy":
                    ranked = actual
                else:
                    ranked = taste.rerank(
                        base, profile, catalog, policy=policy, mode="text", guarded=True, use_clip=True
                    )
                    if actual is not None and ids(actual) != ids(ranked):
                        raise ValueError("Offline and online rankers disagree")
                ranks[policy] = project(ranked, case)
            cache[case.shopper, case.step] = ranks
        for case, donor in shuffled(examples):
            ranks = cache[case.shopper, case.step]
            rows.append(
                {
                    "id": case.shopper,
                    "step": case.step,
                    "ranking": {p: ranks[p] for p in taste.POLICIES},
                    "donor": donor.shopper,
                }
            )
    return rows


def probes(catalog):
    queries = [
        (p["id"], p["query"])
        for p in load_rows(BENCHMARK)
        if p["mode"] == "text" and p["split"] == "test" and p["relevance"]
    ]
    for qid, text in queries:
        yield "held-out", qid, text
    for article in sorted({p["subcategory"] for p in catalog.values()}):
        yield "article", article, question(article)


def controls(catalog):
    from backend.personalization import default_profile

    blank = default_profile()
    flat = {**blank, "preferred_categories": {p["category"]: 1 for p in catalog.values()}}
    for source, qid, text in probes(catalog):
        base = query(text)
        old = query(text, "legacy", flat)
        if (
            ids(base["candidate_pool"]) != ids(old["candidate_pool"])
            or ids(base["heuristic_reranked"]) != ids(old["heuristic_reranked"])
            or any(p["match_debug"]["personalization_score"] != 0.08 for p in old["heuristic_reranked"])
        ):
            raise ValueError("Constant-score control changed the rule order")
        original = ids(base["final_results"])
        cold, post = {}, {}
        for p in taste.POLICIES[1:]:
            cold[p] = ids(query(text, p, blank)["final_results"])
            if cold[p] != original:
                raise ValueError("Cold-start order changed")
            if p == "legacy":
                continue
            post[p] = ids(query(text, p, flat)["final_results"])
            if post[p] != original:
                raise ValueError("Uniform preference changed the new order")
        yield {
            "source": source,
            "id": qid,
            "off": original[:5],
            "legacy": ids(old["final_results"])[:5],
            "cold": {p: values[:5] for p, values in cold.items()},
            "post": {p: values[:5] for p, values in post.items()},
        }


@contextmanager
def local_replay():
    from backend.embeddings import ensure_indexes_loaded
    from backend.vector_cache import TextVectorCache, request_cache

    settings = get_settings()
    if (
        not settings.enable_personalization
        or not settings.clip_text_enabled
        or not settings.enable_reranking
    ):
        raise ValueError("Enable personalized local CLIP retrieval for the benchmark")
    ensure_indexes_loaded(allow_build=False)
    token = request_cache.set(TextVectorCache(512, 3600))
    try:
        yield
    finally:
        request_cache.reset(token)


def benchmark(catalog):
    from .preference_report import best_policy

    split = partitions(catalog)
    folder = get_settings().personalization_model_dir
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if (
        manifest["train_articles"] != split["train"]
        or manifest["seed"] != SEED
        or manifest["trees"] != TREES
    ):
        raise ValueError("Rerun make train-personalization")
    for p in taste.FEATURES:
        taste.load_model(folder, p)
    print("Validation", flush=True)
    valid = replay(catalog, split["valid"])
    selected = best_policy(catalog, valid)
    print("Fixed on validation", selected, flush=True)
    timings = {p: [] for p in taste.POLICIES}
    misses = taste.load_model.cache_info().misses
    test = replay(catalog, split["test"], timings=timings)
    if taste.load_model.cache_info().misses != misses:
        raise ValueError("Measured warm retrieval must not reload any model")
    print("Checking cold and uniform histories", flush=True)
    for rows in (valid, test):
        lookup = {(r["id"], r["step"]): r["ranking"][selected] for r in rows}
        for row in rows:
            row["ranking"]["shuffled"] = lookup[row["donor"], row["step"]]
    yield {
        "manifest": manifest,
        "selected": selected,
        "warm_us": timings,
        "benchmark": hashlib.sha256(BENCHMARK.read_bytes()).hexdigest(),
        "controls": list(controls(catalog)),
    }
    yield from valid
    yield from test


def main():
    from .preference_plot import plot
    from .preference_report import check, report

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=Path("backend/.artifacts/eval"))
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--train-only", action="store_true")
    group.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    path = args.dir / "personalization.jsonl"
    catalog = {str(p["id"]): p for p in json.loads(CATALOG.read_text(encoding="utf-8"))}
    if not args.verify:
        with local_replay():
            if args.train_only:
                train(catalog, partitions(catalog)["train"])
                return
            dump_rows(path, benchmark(catalog))
    checked = check(catalog, load_rows(path))
    publish(path.with_suffix(".md"), report(catalog, checked), verify=args.verify)
    chart = path.with_suffix(".svg")
    content = plot(checked[2])
    if args.verify:
        if chart.read_text(encoding="utf-8") != content:
            raise ValueError("Chart differs from saved preference rankings")
    else:
        chart.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
