# Shopping API

The FastAPI service supports local retrieval with CLIP and an optional OpenAI chat pipeline. From the repository root, run `make install`, put the Kaggle files under `dataset/`, and run `make dev-local`. This serves the API on `http://127.0.0.1:8000`. The first build downloads the CLIP weights.

## Endpoints

| Method | Path | Input or purpose |
|---|---|---|
| GET | `/healthz` | Process health |
| GET | `/readyz` | Model startup, index availability, selected ranker and Redis connectivity when configured |
| GET | `/metrics` | Per-process Prometheus counters, in-flight gauge and latency histogram |
| GET | `/memory-status` | Memory mode, current turn and retention limits. No preference contents or TTL renewal. |
| POST | `/chat` | JSON with `message` and optional integer `expected_turn` |
| POST | `/search-image` | Multipart `file` and optional `expected_turn` |
| POST | `/chat-multimodal` | Multipart `message`, optional `file` and optional `expected_turn` |
| POST | `/search-similar-product` | JSON with `product_id` and optional `expected_turn`. The reference ID is excluded. |
| POST | `/reset-memory` | Clear this conversation and its attached tab or browser profile |

Send the same `X-Session-Id` header on every shopping request in a session. A missing header starts a new session and the response includes its ID. Use one header containing up to 128 ASCII letters, digits or characters from `_.:-`. Duplicate or invalid IDs return 400. Session identifiers group interactions and provide no account authentication. Use the service locally or add authentication before public deployment.

Responses include a generated `X-Request-Id` for correlation and `Server-Timing` for application time to response headers. A concurrent Redis update can return 409. Busy workers return 429 with `Retry-After`. Unavailable models during startup and Redis failures return 503. See [recovery and monitoring](../docs/operations.md).

Uploads accept JPEG, PNG and WebP up to 8 MiB by default and 25 million pixels. The server creates its own temporary filenames and cleans them up after success or failure.

## Continuing a conversation

For [cross-session memory](../docs/personalization.md), opt in by sending a separate `X-Memory-Key` header containing 32 cryptographically random bytes encoded as 64 lowercase hex characters. Keep the same key with a different session ID in each tab. Duplicate or malformed keys return 400. Keep it private. Anyone with the key can access that profile. The server uses its digest for storage and never echoes the key.

`agent.memory` reports `session`, `device`, `paused`, `gift` or `disabled`. When `agent.can_compare_styles` is true, send `Compare styles`. A `preference` question returns two products in randomized order, with their original page positions in `selected`. Reply `Prefer #2` if 2 is one of the choices, or `No preference`. The original `visible_ids` remain unchanged. Use `Show my preferences`, `Pause memory`, `Resume memory` or `Forget my preferences` to manage the profile.

Send the same session ID and the last acknowledged turn with follow-ups. The UI starts at turn zero. These two calls search once and then inspect the second item without repeating retrieval.

```bash
session=$(python3 -c 'import uuid; print(uuid.uuid4().hex)')
curl -s http://127.0.0.1:8000/chat -H "X-Session-Id: $session" -H 'Content-Type: application/json' \
  -d '{"message":"black backpacks in stock under $80 excluding Adidas","expected_turn":0}'
curl -s http://127.0.0.1:8000/chat -H "X-Session-Id: $session" -H 'Content-Type: application/json' \
  -d '{"message":"How much is the second one?","expected_turn":1}'
```

Responses keep `type`, `response` and `products`. Successful shopping requests also include `agent`.

| Field | Meaning |
|---|---|
| `turn`, `planner`, `fallback` | Last completed turn, decision source and degraded path if applicable |
| `steps` | Executed action names, statuses and relevant counts or positions |
| `filters`, `visual` | Active structured filters and whether a visual reference is available |
| `reference_id` | Catalog ID when the reference is a selected product. Null for an upload or text-only search. |
| `category_options` | Ordered type identifiers while `pending` is `category`. Empty for a free-text question or outside that state. |
| `visible_ids` | Ordered IDs for the current search page. Position one maps to index zero. |
| `focus`, `compared`, `selected` | The item referred to by “it”, the current comparison group and the positions selected in this reply |
| `pending`, `suggestions` | Outstanding question and follow-ups that can be sent as text |
| `bundle` | Optional [shopping list and budget state](#shopping-bundles). Present while a bundle is active, including on a stale-turn refresh. |

The filter object includes positive lists such as `subcategories`, `brands` and `colors` and their `excluded_` counterparts. For example, `backpacks, not a handbag` sets `subcategories` to `["backpacks"]` and `excluded_subcategories` to `["handbags"]`. A lower or upper price limit includes a matching `min_inclusive` or `max_inclusive` flag.

When `pending` is `relax_budget`, an explicit yes removes the price bounds. A refusal keeps the filters. An undecided reply preserves the question. `pending: photo` asks for an upload when the original photo is unavailable. The session keeps one active visual vector, so searching by a product card replaces the original reference.

When `pending` is `category`, `products` and `visible_ids` are empty. Send `#2`, a type name or `Show results anyway` through `/chat` with the acknowledged turn. The number resolves against `category_options`. Outside that question, `Wrong category` opens it explicitly, `I meant a messenger bag, not a backpack` corrects the type, `Hide #2` suppresses the second product for this search and `I like #2` switches the visual reference. See [examples and policy behavior](../docs/clarification.md).

An inspection can return only the requested products. A compound search returns the entire new page with `selected` identifying the subset. If `expected_turn` disagrees with the server, the response has type `context-sync` and the current products. The server leaves the attempted request unapplied. Refresh the visible list before asking again. Clients omitting the precondition retain the original API behavior.

## Shopping bundles

Send `{"message":"a black backpack and a brown wallet, budget $150","expected_turn":0}` to `/chat` in a fresh session. With the same header and the returned turn number, send `{"message":"Lock #1 and change the wallet to black, budget $140","expected_turn":1}`. The bundled catalog yields $149 and then $135. Type `Budget $130` to exercise the failed-edit path.

The fields below belong to `agent.bundle`. Prices are USD. Positions start at one and follow request order.

| Field | Meaning |
|---|---|
| `status` | `ready`, `needs_budget`, `over_budget`, `unavailable` for an empty item pool or `incompatible` for conflicting relationships |
| `budget`, `strict`, `total`, `remaining` | The requested ceiling, whether equality is forbidden, selected sum and spendable balance. A strict cap reserves one cent. |
| `slots`, `changed` | Ordered article types with position, lock, availability and item filters. Changed positions identify replaced products. |
| `same_color`, `same_brand`, `different_colors`, `different_brands` | Hard pairwise conditions. The `excluded_*` and `prefer_*` lists carry global exclusions and soft preferences. |
| `minimum`, `shortfall` | Lowest total satisfying all constraints except the shared cap, if one exists. The gap applies only when over budget. |
| `cheapest` | Ordered preview of a distinct minimum-price alternative for a ready set, otherwise empty. |
| `can_undo`, `unlock_option` | Whether `Undo edit` can restore the last feasible plan. The optional proposal gives the fewest positions to unlock and the resulting minimum price. |

A successful plan has type `bundle` and a product per slot. A failed solve returns `bundle-clarification`, `pending` set to `bundle`, and empty product and ID arrays. An ambiguous request such as replacing a locked product instead asks for clarification and keeps the current state. Only explicit changes apply. Send `Unlock #1`, `Replace #2`, `Use cheapest bundle` or `Start over` with the usual turn precondition. See [examples, optimization and limits](../docs/bundles.md).

## Runtime profiles

- `USE_MOCK_OPENAI=true` runs the deterministic shopping planner with local CLIP. It makes no OpenAI calls.
- `USE_MOCK_OPENAI=false` requires `OPENAI_API_KEY`. Native function calling sends the current text, bounded turn history, filters and a compact shortlist to the model with `store=False`. Product-specific answers are built from catalog fields. General chat can return model text. `AGENT_TIMEOUT_SECONDS` defaults to 12 per planner request, with SDK retries disabled for those calls.
- In the live profile, `USE_LOCAL_TEXT_EMBEDDINGS=true` reuses the local CLIP indexes and allows LambdaMART. Otherwise text embeddings are sent to OpenAI. Image search and catalog similarity can send the reference image and candidate previews to the vision filter as resized inline JPEGs with `store=False`. Filtering failures preserve retrieval order. `ENABLE_LLM_RERANKING` separately controls optional reranking.
- `VECTOR_ENGINE` selects exact squared L2 search. The default is NumPy on macOS and FAISS elsewhere.
- `RERANK_CANDIDATE_POOL_SIZE` defaults to 50. `TEXT_TOP_K` and `IMAGE_TOP_K` default to 3 for the UI.
- `CLARIFICATION_POLICY` selects `off`, `confidence`, `margin`, `entropy` (default), `learned`, `gain` or `always` for eligible adaptive photo edits. Explicit feedback works under every policy. `CLARIFICATION_MODEL_PATH` defaults to [the fitted thresholds and logistic weights](data/clarification.json). Restart the service after changing this file.
- `VISUAL_CATEGORY_POLICY=adaptive` is the [local CLIP default for photo edits](../docs/visual-category.md). It fits a small category predictor once per process from the indexed catalog. It works with either local ranker and requires no new model download. Set `VISUAL_CATEGORY_POLICY=legacy` to use three-neighbor consensus. For eligible edits, `retrieve_products_debug` includes `visual_category` with the inferred type, confidence, allowed types and reserved IDs. Each returned card records the earlier position and article support in `match_debug`.
- With CLIP text embeddings, `LOCAL_RANKER` defaults to `rules`. The optional `ltr` and `ltr-guarded` settings require a [trained LightGBM model](../docs/learning-to-rank.md) and `ENABLE_RERANKING=true`. Use `make dev-ltr` for the guarded version. Products in a scored list include the previous rule position, the raw LambdaMART score and the selected ranker in `match_debug`. Restart after replacing the model or indexes.

The repo-level [environment example](../.env.example) documents common settings. Explicit environment variables override values loaded from the file.

## Index and profile storage

Run `make build-local-indexes` for the local CLIP profile. Run `make build-indexes` for the configured profile. Building OpenAI text embeddings can incur charges. Indexes are stored in `backend/.artifacts/indexes/`, with a separate `local-clip/` directory for local vectors. A manifest records catalog, image and model identity. Stale artifacts require a full rebuild. Restart the service after replacing a catalog or index.

Each conversation retains `MEMORY_TURN_LIMIT` recent exchanges, default 10, plus the current query, result page and optional CLIP image vector. The idle timeout is `AGENT_SESSION_TTL_SECONDS`, default 1,800.

With `SESSION_BACKEND=memory`, a process keeps up to `AGENT_MAX_SESSIONS` conversations, default 1,024. A restart discards conversation state. SQLite persists profiles separately in `backend/.artifacts/personalization.db`. With `SESSION_BACKEND=redis`, set `REDIS_URL` on all replicas. Changes to the conversation and profile commit together. Browser profiles use a separate watched key with `DEVICE_MEMORY_TTL_SECONDS`, default 7,776,000 seconds since the last profile write. Tab profiles use the session lifetime. The Redis connection timeout defaults to one second.

The profile holds explicit choices and at most 128 recent activity records. Impressions, inspection and comparison carry no positive weight. The text command `start over` resets the search. The reset endpoint also clears preferences in the active store. Set `ENABLE_PERSONALIZATION=false` to disable learning and use of preferences. The default `PERSONALIZATION_POLICY=profile` works without additional model files.

The per-process API text vector cache defaults to 512 entries and a five-minute TTL. Configure `EMBEDDING_CACHE_SIZE` and `EMBEDDING_CACHE_TTL_SECONDS`, or set the size to zero to disable it. `MAX_INFLIGHT_REQUESTS` defaults to eight concurrent shopping requests per process.

See [architecture](../docs/architecture.md) and [evaluation](../docs/results.md) for the scoring pipeline, limitations and reproduction commands.
