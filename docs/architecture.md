# Architecture

The app runs as a React client and a FastAPI service. The offline index builder and evaluation runner import the same Python retrieval code as the service. Stateless API replicas can share shopping conversations through Redis.

```mermaid
flowchart TD
    Raw[Kaggle images and styles.csv] --> Prep[Catalog preparation]
    Prep --> Catalog[Versioned product metadata]
    Catalog --> Lex[In-memory lexical postings]
    Catalog --> Build[Batch embedding jobs]
    Raw --> Build
    Build --> Vectors[Text and image indexes]
    UI[React client] --> API[FastAPI]
    API --> Monitoring[Prometheus metrics]
    API --> Agent[Structured Qwen or OpenAI plan]
    API -->|Active list edit| List[Local shopping list controller]
    Agent -->|New bundle| List
    List <--> State
    List --> Search
    State[Session filters and displayed options] <--> Agent
    State <--> Store[Local memory and SQLite or shared Redis]
    Agent --> Tool[Validate tool and arguments]
    Tool --> Search[Candidate retrieval]
    Tool --> Inspect[Compare, inspect or select]
    Tool --> Ask[Ask for missing information]
    Lex --> Search
    Vectors --> Search
    Vectors --> Article[Photo edit category prediction]
    Article --> Merge
    Cache[API text vector cache] --> Search
    Eval[Evaluation runner] --> Search
    Search --> Merge[Filter and merge]
    Merge --> Rank[Intent and attribute reranking]
    Store --> Profiles[Tab or browser preferences]
    Agent --> Feedback[Validate feedback against displayed positions]
    Feedback --> Store
    Rank --> Features[Shared CLIP and neighborhood features]
    Features --> Train[Grouped LambdaMART training]
    Train --> Model[Versioned ranker]
    Features --> Local[Local learned ranking]
    Model --> Local
    Local --> Adjust[Apply article support on eligible edits]
    Rank --> Adjust
    Article --> Adjust
    Rank --> LLM[Optional OpenAI ordering]
    LLM --> Adjust
    Adjust --> Personalize[Reorder within article slots]
    Profiles --> Personalize
    Personalize --> Solve[Budget and compatibility solver]
    List --> Solve
    Solve --> Summary
    Solve --> Ask
    Personalize --> Optional[Final top K]
    Optional --> Observe[Observe returned items]
    Article --> Risk[Question policy]
    Observe --> Risk
    Risk --> Ask
    Observe --> Inspect
    Observe --> Summary[Summary and product cards]
    Inspect --> Summary
    Ask --> Summary
    Optional --> Metrics[Per-query metrics and stage traces]
```

## Catalog and indexes

[Catalog preparation](../backend/prepare_kaggle_catalog.py) filters items with images, samples by article type and normalizes fields. The checked-in 1,200-product snapshot covers 74 article types. Prices, ratings, review counts and inventory are deterministic simulation fields. Brand, material, use cases and descriptions are derived from the source metadata.

[Embedding jobs](../backend/embeddings.py) validate image paths before making text embedding requests, then encode in batches of 16. Both vector engines use exact squared L2 distance. Linux defaults to FAISS `IndexFlatL2`. macOS defaults to NumPy to avoid loading conflicting OpenMP runtimes from FAISS and PyTorch. The index manifest includes catalog and image hashes, model names and text provider. The local CLIP and OpenAI profiles use separate directories. An in-process lock coordinates index loading and builds. Readiness probes never rebuild indexes.

## Retrieval

[Retrieval](../backend/retrieval.py) exposes a serving function and a debug function. Serving returns the final products from the same computation that generates the debug stages.

1. **Interpret the original query.** [Constraints](../backend/constraints.py) recognizes English article names and selected aliases, base colors, exclusions, in-stock requests and price bounds. The original wording remains available after a model rewrite. A phrase such as “like this but better for running” carries a modifier and is handled separately from “like this”.
2. **Collect candidates.** A cached posting list supports the original term-frequency score and BM25. Vector queries retrieve neighbors by reciprocal rank. Local CLIP text queries can search both catalog descriptions and images. OpenAI text embeddings search only their own text index. Image queries use CLIP image neighbors. Known reference products are removed before assigning ranks for similar-item search.
3. **Fuse and filter.** Scores are normalized per channel and combined with mode-specific weights. A generic visual query favors the image. Explicit article requirements take precedence over activity preferences. For local CLIP photo edits with no named type or activity switch, the [article predictor](../backend/visual_category.py) can narrow the eligible types and reserve extra visual neighbors inside the pool. Derived filters live only for this retrieval. The legacy setting uses three agreeing neighbors.
4. **Rerank.** [Heuristics](../backend/reranking.py) score intent, attributes, matching features and optional preference signals. The default pool is 50. A configured LLM can reorder a smaller subset before the final top-K cut. Unknown IDs are dropped, missing IDs retain their previous relative order, and malformed replies fall back to the heuristic order.
5. **Optionally apply LambdaMART in local mode.** [Feature extraction](../backend/ltr_features.py) reuses the query embeddings and computes 27 numeric features for each eligible product. [The ranker](../backend/ltr.py) scores the full rule-ordered pool before truncation. The guarded policy preserves the first three image alternatives as a set, protects a near-identical image at position one, and keeps rule order on detected activity changes. See [training and comparison](learning-to-rank.md).
6. **Preserve the type on photo edits.** The [adaptive policy](visual-category.md) combines visual support with a discount for repeated types. It keeps the previous ordering within each type. Pure text requests, unmodified images, explicit category changes and activity switches bypass this step.
7. **Apply feedback.** The [preference ranker](../backend/taste.py) can change which item fills each slot within a type. It preserves type positions, hard filters and guarded image boundaries. The legacy comparison alone adds its preference bonus before the frozen ranker. [Experiment and failure analysis](personalization.md).
8. **Decide whether to ask.** For an eligible photo edit, the [question policy](clarification.md) reuses the category distribution and ranking from this pass. It offers feasible types using the shopper's original filters. The server commits either a question or the result page. An explicit reply resolves the pending question through the same session store.

## Serving and feedback

[FastAPI](../backend/main.py) uses synchronous worker handlers for blocking processing. A browser tab supplies an `X-Session-Id`. Shopping requests without a session receive a fresh ID, including when clients share an IP. The [service middleware](../backend/http_service.py) limits concurrent work and tracks response time by route. An [API-only cache](../backend/vector_cache.py) shares identical text encodings while keeping ranking and profile updates specific to each shopper.

The local service uses memory for dialogue and SQLite for [preferences](../backend/personalization.py). The [shared session store](../backend/shared_session.py) commits conversation state and preferences in one Redis transaction after a successful turn. Conflicting writers receive HTTP 409. See [serving and deployment](operations.md) for TTL, failure handling, capacity settings and monitoring.

[Agent orchestration](../backend/agent.py) obtains one [structured plan](model-policy.md) for each eligible shopping request. A single Qwen forward produces features for the [session model](../backend/context_policy.py). Four attention heads use the current session to weigh tokens in the new request. When the category names align with tokenizer offsets, an additional learned attention model uses those same tokens to identify the intended category or source of a filter. For a request with three product types, the [decoder](model-policy.md#when-predictions-disagree) compares the predicted action and object together. A [number classifier](../backend/ordinal.py) reads the same Qwen states to separate a search address from positions on the retrieved page. The policy selects a route, goal, candidate scope, optional comparison and details, target category, saved search position, filter strategy, slots to transfer and order of questions for an empty result.

For a request like “show me necklaces on the jacket budget,” the [price and stock model](../backend/stock_intent.py) selects the destination and source of the price and scores the requested availability. After a page change, the [reference model](../backend/card_scope.py) can point to positions on the new list. When the shopper describes an item without naming it, a [separate category model](../eval/evidence_examples.py) estimates which item fits. The [planner](../backend/context_policy.py) weighs that estimate only for a proposed change of category. These predictions share the same Qwen forward. The executor looks up the authorized price from the named search. A missing source requires clarification.

[Execution](../backend/plan_execution.py) checks the proposed plan against the user's explicit filters, authorized changes and displayed products. Search and paging bind positions after retrieval. The ordered comparison and choice operate on the same candidates. An optional detail step receives the computed winner. If the shopper needs to clarify a budget or authorize a change, the service can suspend the inspection. The [remaining steps](model-policy.md#when-a-search-pauses) can survive multiple corrections. A resumed inspection binds ordered positions to the new list. A refusal removes the suspended steps. Unavailable planning returns a retry message without committing the turn. Direct uploads, memory commands, explicit consent, read-only controls and bundle optimization remain local.

The [conversation](../backend/dialogue.py) tracks explicit constraints, displayed order, focus, last recommendation, initial and latest criteria, opening comparison, most recent comparison and decision group, pending questions, an interrupted inspection and an optional CLIP image vector. Up to four inactive text searches for an individual type or complete named family retain [filters and criteria](model-policy.md#what-the-planner-remembers) within the same session. An unanswered price correction marks the budget as unresolved in place of the superseded amount. If a price transfer fails before a new page exists, up to four pending target names survive other searches without shifting the ranks of saved lists. Permission to show out-of-stock items belongs to the list where the shopper granted it. A shopper can refer to a search by name or recency. The model selects it and the server checks that it exists before querying the catalog and resolving positions on the new page. An unavailable search triggers a clarification. The [frontend](../frontend/src/App.jsx) supplies the last acknowledged turn and refreshes the list if the server completed a canceled request. See the [shopping agent guide](agent.md) for decision rules and recovery.

## Measurement boundary

The model can start a list with `goal=bundle`. The [bundle controller](../backend/bundle_agent.py) extends per-type retrieval with all remaining in-stock IDs. It recomputes eligibility and profile adjustments on each edit. The [solver experiment](../eval/results/bundles.md) times selection on frozen candidate pools. It excludes retrieval, minimum-price diagnosis and HTTP processing. The [bundle replay](../eval/results/bundle-replay.md) checks the full request path separately. The independent [historical basket study](../eval/results/basket-completion.md) has its own SKU vocabulary and never enters the serving system.

The [retrieval runner](../eval/eval_retrieval.py) directly exercises retrieval with no user profile. It never passes gold labels into candidate generation. Query encoding, image loading and ranking are timed. Agent routing, summary generation, browser rendering and user preferences are outside this measurement. The separate [dialogue runner](../eval/eval_agent.py) exercises FastAPI with isolated profiles and checks tool decisions, filter retention and result references. See [evaluation methodology](results.md) before interpreting the scores.

The [API benchmark](../eval/benchmark_api.py) measures completed HTTP requests to a local Uvicorn process over a Unix socket. The [cross-process replay](../eval/check_replicas.py) alternates turns between two instances to test state sharing independently of latency.
