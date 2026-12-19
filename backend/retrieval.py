from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import replace
from functools import lru_cache
from typing import Any, Literal

from .clarification import Evidence, observe
from .config import get_settings
from .constraints import CatalogVocabulary, Constraints, is_generic_visual_query
from .embeddings import (
    find_similar_products_by_image,
    find_similar_products_by_text,
    get_image_embedding,
    get_text_embedding,
    load_catalog,
)
from .reranking import (
    INTENT_SUBCATEGORY_RULES,
    detect_query_intents,
    llm_rerank_products,
    product_text,
    rerank_products,
)
from .taste import rerank as personalized_order
from .visual_category import CategoryPolicy, category_index

settings = get_settings()

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "better",
    "but",
    "by",
    "can",
    "could",
    "find",
    "for",
    "from",
    "i",
    "if",
    "in",
    "is",
    "it",
    "like",
    "me",
    "my",
    "of",
    "on",
    "or",
    "please",
    "show",
    "similar",
    "something",
    "that",
    "the",
    "these",
    "this",
    "to",
    "want",
    "with",
    "you",
}


def _tokenize(text: str) -> list[str]:
    return [token for token in re.findall(r"[a-z0-9]+", text.lower()) if token not in STOPWORDS]


class LexicalIndex:
    """Postings shared by the original TF score and a BM25 baseline."""

    def __init__(self, catalog: list[dict]):
        self.by_id = {str(product["id"]): product for product in catalog}
        self.vocabulary = CatalogVocabulary(catalog)
        self.postings = defaultdict(list)
        self.by_article = defaultdict(list)
        total_length = 0
        for product_id, product in self.by_id.items():
            self.by_article[product.get("subcategory")].append(product_id)
            tokens = _tokenize(product_text(product))
            total_length += len(tokens)
            for term, tf in Counter(tokens).items():
                self.postings[term].append((product_id, tf, len(tokens)))
        self.average_length = total_length / len(catalog) if catalog else 0

    def scores(self, query: str, *, bm25: bool = False) -> dict[str, float]:
        tokens = _tokenize(query)
        scores = defaultdict(float)
        for term in tokens:
            postings = self.postings.get(term, ())
            idf = math.log1p((len(self.by_id) - len(postings) + 0.5) / (len(postings) + 0.5))
            for product_id, tf, length in postings:
                if bm25:
                    k1, b = 1.5, 0.75
                    norm = 1 - b + b * length / self.average_length
                    scores[product_id] += idf * tf * (k1 + 1) / (tf + k1 * norm)
                else:
                    scores[product_id] += 1.0 + math.log1p(tf)
        return dict(scores) if bm25 else {key: value / len(tokens) for key, value in scores.items()}


@lru_cache(maxsize=1)
def get_lexical_index() -> LexicalIndex:
    return LexicalIndex(load_catalog())


def _normalize_score_map(scores: dict[str, float]) -> dict[str, float]:
    if not scores:
        return {}
    values = list(scores.values())
    min_score = min(values)
    max_score = max(values)
    if math.isclose(min_score, max_score):
        return {key: 1.0 for key in scores}
    return {key: (value - min_score) / (max_score - min_score) for key, value in scores.items()}


def _rank_scores(results: list[dict], exclude_id: str | None, depth: int) -> dict[str, float]:
    # Remove the source before assigning ranks. Otherwise an exact match would
    # halve the best alternative's contribution to a multimodal score.
    eligible = [str(p["id"]) for p in results if str(p["id"]) != exclude_id]
    return {pid: 1.0 / rank for rank, pid in enumerate(eligible[:depth], 1)}


def _collect_dense_text_scores(
    query: str,
    top_k: int,
    exclude_id: str | None,
    *,
    text_index: bool,
    image_index: bool,
    vectors: dict | None = None,
) -> tuple[dict[str, float], dict[str, float]]:
    embedding = get_text_embedding(query)
    if vectors is not None:
        vectors["text"] = embedding
    depth = top_k + int(exclude_id is not None)
    textual = find_similar_products_by_text(embedding, top_k=depth) if text_index else []
    visual = find_similar_products_by_image(embedding, top_k=depth) if image_index else []
    return _rank_scores(textual, exclude_id, top_k), _rank_scores(visual, exclude_id, top_k)


def _collect_image_scores(
    image, top_k: int, exclude_id: str | None = None, *, vectors: dict | None = None, embedding=None
) -> dict[str, float]:
    if embedding is None:
        embedding = get_image_embedding(image)
    if vectors is not None:
        vectors["image"] = embedding
    results = find_similar_products_by_image(embedding, top_k=top_k + int(exclude_id is not None))
    return _rank_scores(results, exclude_id, top_k)


def _consistent_article(image_scores: dict[str, float], products: dict[str, dict]) -> str | None:
    """Only infer the visual article when all three closest alternatives agree."""
    neighbors = list(image_scores)[:3]
    articles = {products[pid].get("subcategory") for pid in neighbors}
    return articles.pop() if len(neighbors) == 3 and len(articles) == 1 else None


def _intent_seed_scores(query: str, intents: set[str]) -> dict[str, float]:
    if not intents:
        return {}

    query_tokens = set(_tokenize(query))
    scores: dict[str, float] = {}
    for product in load_catalog():
        subcategory = product.get("subcategory", "")
        seed_score = 0.0
        for intent in sorted(intents):
            rules = INTENT_SUBCATEGORY_RULES[intent]
            if subcategory in rules["allow"]:
                seed_score = max(seed_score, 0.12)
                text_blob = product_text(product).lower()
                if query_tokens & set(_tokenize(text_blob)):
                    seed_score += 0.08
        if seed_score > 0:
            scores[product["id"]] = max(scores.get(product["id"], 0.0), seed_score)
    return scores


def _merge_candidates(
    keyword_scores: dict[str, float],
    dense_scores: dict[str, float],
    image_scores: dict[str, float],
    seed_scores: dict[str, float],
    candidate_pool_size: int,
    text_weight: float,
    lexical_weight: float,
    image_weight: float,
    constraints: Constraints,
    exclude_id: str | None,
    cross_scores: dict[str, float],
    reserved: tuple[str, ...] = (),
    fill_to: int = 0,
) -> list[dict[str, Any]]:
    keyword_scores = _normalize_score_map(keyword_scores)
    dense_scores = _normalize_score_map(dense_scores)
    image_scores = _normalize_score_map(image_scores)
    cross_scores = _normalize_score_map(cross_scores)
    seed_scores = _normalize_score_map(seed_scores)
    index = get_lexical_index()
    product_map = index.by_id

    merged: list[dict[str, Any]] = []
    candidates = set(keyword_scores).union(dense_scores, image_scores, seed_scores, cross_scores, reserved)
    # An alias can identify an exact category without matching its spelling
    # in any document. If retrieval fell short, admit the eligible rows of
    # that category for normal ranking, without fabricating similarity scores.
    if (
        fill_to
        and constraints.subcategories
        and sum(pid != exclude_id and constraints.matches(product_map[pid]) for pid in candidates) < fill_to
    ):
        for article in constraints.subcategories:
            candidates.update(index.by_article.get(article, ()))
    for product_id in candidates:
        if product_id == exclude_id or not constraints.matches(product_map[product_id]):
            continue
        product = dict(product_map[product_id])
        text_score = dense_scores.get(product_id, 0.0)
        cross_score = cross_scores.get(product_id, 0.0)
        # CLIP text and image vectors share a space. OpenAI text vectors do not.
        if cross_scores:
            text_score = 0.25 * text_score + 0.75 * cross_score if dense_scores else cross_score
        lexical_score = keyword_scores.get(product_id, 0.0)
        image_score = image_scores.get(product_id, 0.0)
        seed_score = seed_scores.get(product_id, 0.0)

        base_hybrid_score = (
            text_weight * text_score
            + lexical_weight * lexical_score
            + image_weight * image_score
            + 0.20 * seed_score
        )
        product["match_debug"] = {
            "text_score": round(text_score, 4),
            "text_to_image_score": round(cross_score, 4),
            "lexical_score": round(lexical_score, 4),
            "image_score": round(image_score, 4),
            "intent_seed_score": round(seed_score, 4),
            "base_hybrid_score": round(base_hybrid_score, 4),
            "hybrid_score": round(base_hybrid_score, 4),
            "matched_modalities": [
                modality
                for modality, enabled in [
                    ("text", text_score > 0 or lexical_score > 0),
                    ("image", image_score > 0),
                ]
                if enabled
            ],
            "match_reasons": [],
        }
        if product_id in reserved:
            product["match_debug"]["article_seed"] = True
        merged.append(product)

    merged.sort(key=lambda product: (-product["match_debug"]["base_hybrid_score"], str(product["id"])))
    if reserved and len(merged) > candidate_pool_size:
        # Reserve slots at the tail, preserving the original fusion scores and order.
        keep = set(reserved).intersection(str(p["id"]) for p in merged)
        for product in merged:
            if len(keep) == candidate_pool_size:
                break
            keep.add(str(product["id"]))
        merged = [p for p in merged if str(p["id"]) in keep]
    return merged[:candidate_pool_size]


def _score_margin(candidates: list[dict[str, Any]]) -> float:
    if len(candidates) < 2:
        return float("inf")
    first = float(candidates[0].get("match_debug", {}).get("hybrid_score", 0.0))
    second = float(candidates[1].get("match_debug", {}).get("hybrid_score", 0.0))
    return abs(first - second)


def _should_apply_llm_reranking(query: str, mode: str, candidates: list[dict[str, Any]]) -> bool:
    if not settings.enable_llm_reranking or not query.strip():
        return False
    if mode.lower() not in settings.normalized_llm_rerank_modes:
        return False
    if len(candidates) <= 1:
        return False

    # Multimodal cases are the main high-value target. For other enabled modes,
    # only spend LLM cost when the heuristic ranking is genuinely ambiguous.
    if mode == "multimodal":
        return True
    return _score_margin(candidates) <= settings.llm_rerank_margin_threshold


LEXICAL_STRATEGIES = {"keyword", "bm25", "bm25-rules"}
LTR_STRATEGIES = {"ltr", "ltr-guarded"}
STRATEGIES = (
    LEXICAL_STRATEGIES
    | LTR_STRATEGIES
    | {"default", "dense", "cross", "image", "hybrid", "filtered", "rules", "llm"}
)


def retrieve_products(
    query: str | None = None,
    image=None,
    user_profile: dict[str, Any] | None = None,
    top_k: int | None = None,
    mode: str = "text",
    generic_visual_query: bool | None = None,
    *,
    exclude_id: str | None = None,
    original_query: str | None = None,
    constraints: Constraints | None = None,
    image_embedding=None,
    strategy: str = "default",
    on_category: Callable[[Evidence], None] | None = None,
) -> list[dict[str, Any]]:
    return retrieve_products_debug(
        query=query,
        image=image,
        user_profile=user_profile,
        top_k=top_k,
        mode=mode,
        generic_visual_query=generic_visual_query,
        exclude_id=exclude_id,
        original_query=original_query,
        constraints=constraints,
        image_embedding=image_embedding,
        strategy=strategy,
        on_category=on_category,
    )["final_results"]


def retrieve_products_debug(
    query: str | None = None,
    image=None,
    user_profile: dict[str, Any] | None = None,
    top_k: int | None = None,
    mode: str = "text",
    generic_visual_query: bool | None = None,
    *,
    exclude_id: str | None = None,
    original_query: str | None = None,
    constraints: Constraints | None = None,
    image_embedding=None,
    strategy: str = "default",
    include_ltr_features: bool = False,
    category_policy: CategoryPolicy | Literal["legacy"] | None = None,
    on_category: Callable[[Evidence], None] | None = None,
) -> dict[str, Any]:
    """Run one pipeline. All stages are captured from the same invocation."""
    if strategy not in STRATEGIES:
        raise ValueError(f"Unknown retrieval strategy: {strategy}")
    if mode not in {"text", "image", "multimodal"}:
        raise ValueError(f"Unknown retrieval mode: {mode}")
    if top_k is None:
        top_k = settings.text_top_k if mode == "text" else settings.image_top_k
    if top_k <= 0:
        raise ValueError("top_k must be positive")
    query = (query or "").strip()
    raw = original_query.strip() if original_query is not None else query
    if generic_visual_query is None:
        generic_visual_query = is_generic_visual_query(raw)
    if (
        strategy == "default"
        and settings.clip_text_enabled
        and settings.enable_reranking
        and settings.local_ranker in LTR_STRATEGIES
    ):
        strategy = settings.local_ranker
    use_ltr = strategy in LTR_STRATEGIES
    if include_ltr_features and strategy not in {"rules", "ltr"}:
        raise ValueError("Feature capture requires the rules candidate pipeline")
    if (include_ltr_features or use_ltr) and not settings.clip_text_enabled:
        raise ValueError("LambdaMART requires the local CLIP profile")
    use_rules = (
        use_ltr
        or strategy in {"rules", "llm", "bm25-rules"}
        or (strategy == "default" and settings.enable_reranking)
    )
    pool_size = max(settings.rerank_candidate_pool_size, top_k, 6)
    if (use_ltr or include_ltr_features) and pool_size != settings.rerank_candidate_pool_size:
        raise ValueError("LTR requires top_k within the configured candidate pool (minimum pool size 6)")
    exclude_id = str(exclude_id) if exclude_id is not None else None
    index = get_lexical_index()
    use_filters = use_rules or strategy == "filtered"
    # Both entry points can resolve an alias even when its literal tokens
    # have no postings. Keep unplanned retrieval baselines unchanged.
    fill_category = mode == "text" and (use_rules or (use_filters and constraints is not None))
    if constraints is None:
        constraints = index.vocabulary.parse(raw) if use_filters else Constraints()
        # A standalone text search and the first chat turn share the same interpretation.
        # Never reinterpret an already planned search, image edit or raw lexical baseline.
        if use_rules and mode == "text" and original_query is None:
            hints = index.vocabulary.suggestions(raw, constraints)
            if len(hints) == 1:
                constraints = replace(
                    index.vocabulary.parse(raw, include_brands=True),
                    subcategories=frozenset({index.vocabulary.articles[hints[0]]}),
                )
                raw = query = hints[0]
    intents = detect_query_intents(raw, constraints) if use_rules else set()
    lexical_only = strategy in LEXICAL_STRATEGIES
    if category_policy is None:
        category_policy = CategoryPolicy() if settings.visual_category_policy == "adaptive" else "legacy"
    adaptive = settings.clip_text_enabled and category_policy != "legacy"
    visual_edit = (
        use_rules
        and not lexical_only
        and mode == "multimodal"
        and not intents
        and not constraints.subcategories
        and not (adaptive and constraints.excluded_subcategories)
        and (image is not None or image_embedding is not None)
        and (
            bool(constraints.colors)
            or (adaptive and bool(constraints.excluded_colors))
            or constraints.max_price is not None
            or constraints.min_price is not None
        )
    )
    vectors = {} if include_ltr_features or use_ltr or (visual_edit and adaptive) else None
    keyword_scores, dense_scores, image_scores, seed_scores, cross_scores = {}, {}, {}, {}, {}
    if strategy == "cross" and not settings.clip_text_enabled:
        raise ValueError("The cross baseline requires CLIP text embeddings")
    if query and strategy not in {"image", "dense", "cross"}:
        keyword_scores = index.scores(query, bm25=strategy.startswith("bm25"))
    if query and not lexical_only and strategy != "image":
        dense_scores, cross_scores = _collect_dense_text_scores(
            query,
            top_k=pool_size,
            exclude_id=exclude_id,
            text_index=strategy != "cross",
            image_index=settings.clip_text_enabled and mode == "text" and strategy != "dense",
            vectors=vectors,
        )
    if (image is not None or image_embedding is not None) and not lexical_only and strategy != "dense":
        image_scores = _collect_image_scores(
            image, top_k=pool_size, exclude_id=exclude_id, vectors=vectors, embedding=image_embedding
        )
    if exclude_id is not None:
        keyword_scores.pop(exclude_id, None)
    explicit = constraints
    prediction = None
    reserved = ()
    details = {}
    if intents:
        seed_scores = _intent_seed_scores(raw, intents)
    elif visual_edit and adaptive:
        articles = category_index()
        prediction = articles.predict(vectors["image"], exclude_id)
        if prediction is not None:
            constraints, seeds = articles.route(
                prediction, vectors["image"], constraints, exclude_id, category_policy
            )
            reserved = tuple(seeds[: pool_size // 2])
            details["visual_category"] = {
                "article": prediction.article,
                "confidence": prediction.confidence,
                "exact": prediction.exact,
                "allowed": sorted(constraints.subcategories),
                "reserved": list(reserved),
            }
    elif visual_edit:
        # Historical baseline and non-CLIP text profiles.
        article = _consistent_article(image_scores, index.by_id)
        if article:
            constraints = replace(constraints, subcategories=frozenset({article}))

    if mode == "image":
        weights, personalization_scale, rerank_scale = (0, 0, 1), 0.1, 0.06
    elif mode == "multimodal":
        if generic_visual_query:
            weights, personalization_scale = (0.15, 0.05, 0.80), 0.2
        else:
            weights, personalization_scale = (0.35, 0.15, 0.50), 0.45
        rerank_scale = 0.10
    else:
        weights, personalization_scale, rerank_scale = (0.50, 0.30, 0), 1.0, 0.15
    if lexical_only:
        weights = (0, 1, 0)
    elif strategy in {"dense", "cross"}:
        weights = (1, 0, 0)
    elif strategy == "image":
        weights = (0, 0, 1)

    candidates = _merge_candidates(
        keyword_scores,
        dense_scores,
        image_scores,
        seed_scores,
        pool_size,
        *weights,
        constraints=constraints,
        exclude_id=exclude_id,
        cross_scores=cross_scores,
        reserved=reserved,
        fill_to=top_k if fill_category else 0,
    )
    ranked = candidates
    policy = settings.personalization_policy if settings.enable_personalization else "off"
    if user_profile and user_profile.get("paused"):
        policy = "off"
    if use_rules:
        ranked = rerank_products(
            query=raw,
            candidates=candidates,
            user_profile=user_profile if policy == "legacy" else None,
            mode=mode,
            personalization_scale=personalization_scale,
            rerank_scale=rerank_scale,
            top_k=pool_size,
            constraints=constraints,
        )
    final = ranked
    if include_ltr_features or use_ltr:
        from .ltr_features import feature_index

        features = feature_index().matrix(raw, ranked, vectors, exclude_id)
        if include_ltr_features:
            details["ltr_features"] = features
        if use_ltr:
            from .ltr import get_ranker

            final = get_ranker().rerank(ranked, features, mode, guarded=strategy == "ltr-guarded")
            details["ltr_reranked"] = final
    elif use_rules and (
        (strategy == "llm" and raw and len(ranked) > 1)
        or (strategy == "default" and _should_apply_llm_reranking(raw, mode, ranked))
    ):
        final = llm_rerank_products(
            query=raw,
            candidates=ranked,
            mode=mode,
            top_n=min(settings.llm_rerank_top_n, len(ranked)),
        )
    before_category = final
    if prediction is not None and category_policy.rerank:
        final = prediction.rerank(final)
    # Keep the same visual guard even when a generic prompt uses the multimodal route.
    visual_only = mode == "image" or (mode == "multimodal" and not raw)
    protected_intent = strategy == "ltr-guarded" and mode == "multimodal" and bool(intents)
    if use_rules and user_profile and not protected_intent:
        final = personalized_order(
            final,
            user_profile,
            index.by_id,
            policy=policy,
            mode="image" if visual_only else mode,
            guarded=strategy == "ltr-guarded",
            use_clip=settings.clip_text_enabled and not lexical_only,
        )
    if on_category and prediction and not prediction.exact and final and exclude_id is None:
        on_category(observe(prediction, explicit, index.by_id, image_scores, final))
    return {
        "mode": mode,
        "query": query,
        "strategy": strategy,
        "candidate_pool": candidates,
        "heuristic_reranked": ranked,
        "llm_reranked": ranked if use_ltr else before_category,
        **details,
        "final_results": final[:top_k],
    }
