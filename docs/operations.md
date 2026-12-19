# Serving, deployment and measurement

The local developer setup runs without Redis. The [Compose stack](../docker-compose.yml) uses local CLIP, Redis, FastAPI and the production React build behind Nginx. The same shopping tools and ranking code run in both configurations.

## Run the demo

Install Docker with Compose v2 and put the Kaggle photos in `dataset/images/` as described in the [setup guide](../README.md#run-the-local-app). Compose uses the checked-in product catalog and requires no API key or environment file. The first startup downloads CLIP and builds the indexes. Allow time for both operations.

```bash
make docker-check
make docker-up
make docker-smoke
```

Open [the storefront](http://127.0.0.1:3000/) and try `black backpacks in stock under $80 excluding Adidas`, `compare the first two` and `help me choose`. The [smoke test](../scripts/smoke_deployment.py) checks the proxy, an actual image, the result list, a follow-up reference, reset and metrics using a fresh session. It runs with Python's standard library.

| Task | Command |
|---|---|
| Start with the local rules ranker and Prometheus, then verify a scrape | `make docker-monitor` |
| Start with a [trained ranker](learning-to-rank.md) in `backend/.artifacts/ltr/` | `make docker-up-ltr` |
| Use guarded LambdaMART with monitoring | `docker compose --profile monitoring -f docker-compose.yml -f deploy/compose.ltr.yml up --build --wait` |
| Check current service states | `docker compose --profile monitoring ps` |
| Investigate slow startup or a failed health check | `docker compose logs --tail 100 backend redis` |
| Stop services and retain the model and index cache | `make docker-down` |

Nginx serves static files and proxies `/api/` to FastAPI. The UI uses a relative API URL for requests and product images. Its proxy blocks `/api/metrics`. The host ports for the storefront, [API](http://127.0.0.1:8000/docs) and optional [Prometheus](http://127.0.0.1:9090/) bind to loopback. Redis has a private network and no host port. The container reads photos and the optional ranker from read-only mounts. A named volume keeps the Linux FAISS indexes and model downloads separate from the host's indexes.

Compose starts a single API process. Run one process per scrape target when deploying replicas. Prebuild the indexes once, disable automatic rebuilds on replicas and give every replica matching artifacts. A process-local build lock cannot coordinate independent builders. The learned ranker verifies its model checksum, feature names, candidate pool and index manifest on load.

## Session lifecycle

| | Local development | Shared deployment |
|---|---|---|
| Setting | `SESSION_BACKEND=memory` | `SESSION_BACKEND=redis` and `REDIS_URL` |
| Conversation | Up to 1,024 in-process entries by default | One versioned JSON document per session |
| Preferences | SQLite, retained across service restarts until expiry | Tab preferences share the conversation document. Opted-in browser profiles use a separate key. |
| Concurrent turns | Striped locks by shared profile or session | Optimistic commit with Redis WATCH, MULTI and EXEC |
| Idle expiry | Conversation and tab profile default to 30 minutes. Browser profile defaults to 90 days since its last write. | Tab state expires after 30 minutes. Browser profiles have an independent 90-day TTL. Compose Redis is ephemeral. |

The optional [browser memory](personalization.md) key is a bearer credential. Keep it out of logs. A session bound to a browser profile uses a separate conversation namespace. An opted-in turn watches both Redis keys. A profile clear, expiry or pause invalidates other tabs' cached choices on their next request. A SQLite read ignores expired rows and writes prune expired records. Restarting the disposable Redis instance drops all records regardless of TTL.

The [Redis store](../backend/shared_session.py) watches a key derived from the session ID, loads one snapshot and runs the tools. Nested operations such as a catalog click and its preference update share that transaction. Successful turns commit the next state and renew its TTL atomically. A read-only context refresh leaves the expiry unchanged. A reset replaces the document with an empty, expiring marker. This invalidates an in-flight first request even if it had watched a missing key.

The [conversation codec](../backend/dialogue.py) stores visible IDs and match diagnostics. Each replica restores product fields from its own matching catalog. It validates the catalog digest and CLIP model identity. A photo refinement uses a float32 vector after the uploaded file is removed. The Redis document still contains user text, model replies and shopping preferences. Keep it private. The demo uses random session identifiers and has no account authentication. Public use would require access control, protected transport and an explicit data-retention policy.

The [topic history](model-policy.md#transferring-filters-between-categories) shares this transaction and expires with the session. Each of the four earlier searches holds hard constraints, a flag for an unfinished price edit and up to two decision criteria. A flagged saved search cannot supply an old limit. Older snapshots with a pending budget question and no flag on the active search require a new price before that budget can be copied. The service validates saved categories, bounds and page references when a worker loads the session. Reopening a search retrieves a new page from the catalog.

| Symptom | Meaning and recovery |
|---|---|
| `context-sync` response | The client's acknowledged turn is stale. Show the returned list before interpreting another reference. |
| HTTP 409 | Another worker committed, cleared or expired a watched turn. Refresh the context before retrying. |
| HTTP 429 | The worker is at its configured request limit. Respect `Retry-After`. |
| HTTP 503 | Check model readiness and Redis reachability. A bad or incompatible session can be cleared with `/reset-memory`. The server never switches to a private memory session on a Redis failure. |

## Measure across processes

The integration commands require `redis-server` 7.x in the Python environment's bin directory, on PATH or at `REDIS_SERVER`. The [test launcher](../scripts/with_redis.py) creates a private Unix socket and disables disk persistence and TCP. These commands run on Linux and macOS.

To try the shared session backend without Docker, finish the [local setup](../README.md#run-the-local-app) and run `make dev-redis` or `make dev-redis-ltr`. The latter requires a trained model. The launcher starts a temporary Redis instance, the API and Vite. Stopping the command discards demo sessions. For an existing Redis service, run `SESSION_BACKEND=redis make dev-local` with `REDIS_URL` in your environment.

```bash
make install-core
make test-redis
# After installing the full app, preparing images and training the ranker
make test-all
make check-replicas check-replicas-ltr
make check-bundle-replicas
# With the pinned Qwen weights from make download-planner
make test-policy-redis
make check-topic-replicas
make check-triple-replicas
make check-interruption-replicas
make check-return-replicas
make check-revisit-replicas
make check-binding-replicas
make check-limit-replicas
make check-interval-replicas
make check-review-replicas
make check-transition-replicas
make check-boundary-replicas
make check-reopen-replicas
make check-navigation-replicas
make check-journey-replicas
make check-renewal-replicas
make check-reference-replicas
make check-itinerary-replicas
make check-pointer-replicas
make check-discourse-replicas
make check-conditions-replicas
make check-clauses-replicas
make check-evidence-replicas
make check-inventory-replicas
```

Run `make -j1 check-inventory-replicas` to check 734 main requests, 768 long-history requests, 370 category-switch requests and 240 price and availability requests from [the current study](../eval/results/inventory/README.md). The two workers alternate requests within each session. They share Redis. Each response and plan must agree with the single-worker recording.

Run `make -j1 check-evidence-replicas` to check 734 main requests, 768 long-history requests, 370 category-switch requests and 240 price and availability requests from [the evidence study](../eval/results/evidence/README.md). The alternating workers share Redis. The check compares both plans and responses with the saved single-worker recording.

Run `make -j1 check-clauses-replicas` to replay 734 main requests, 768 paired-history turns, 370 category-switch turns and 240 price and availability turns from [the clauses study](../eval/results/clauses/README.md). Only one replica serves a turn at a time. The test checks reproducibility against both correct and incorrect archived decisions.

Run `make -j1 check-conditions-replicas` to compare two alternating API workers against the [conditions recording](../eval/results/conditions/README.md). They use a private Redis socket and process one turn at a time. The check covers 734 main requests, 768 turns in paired histories, 370 turns involving an implicit product change and 240 turns varying price and stock independently. It checks agreement with the archived decisions, including incorrect ones.

Run `make -j1 check-discourse-replicas` for three panels with two alternating API workers and a private Redis socket. They replay the 734 main requests, 768 turns from paired histories and 370 turns from the implicit product test. Both workers keep only one exchange of raw dialogue. [The recorded replies](../eval/results/discourse/README.md) are the reference, including any errors. `make -j1 verify-discourse` checks the archived observations and `make -j1 eval-discourse` runs services sequentially.

Run `make -j1 check-pointer-replicas` to alternate 734 requests between two API processes with a shared private Redis socket. The live replay checks that the plans, visible products and selected positions match the recordings, including any misses. `make -j1 verify-pointers` regrades [the pointers conversations](../eval/results/pointers/README.md) and the [interventions](../eval/results/pointers/decisions.md). The six services in `make -j1 eval-pointers` run sequentially.

Run `make -j1 check-itinerary-replicas` for the [previous set of 48 conversations](../eval/results/itineraries/README.md). Two API processes alternate requests against one private Redis socket. Only the most recent exchange is retained as raw text. This check compares 734 responses to the recordings, including any wrong answers. Use `make -j1 verify-itineraries` to grade task success. The seven services in `make -j1 eval-itineraries` run one at a time.

Use `make -j1 check-reference-replicas` to alternate [48 sessions](../eval/results/references/README.md) across two local Qwen workers with private Redis and a single exchange of raw dialogue. The test compares all 728 turns with the archived service, including incorrect decisions. Use `make -j1 verify-references` for task success and the checks on saved filters.

To check [category returns after a change of criteria](../eval/results/renewals/README.md), run `make check-renewal-replicas`. It interleaves sessions between two processes with one exchange of raw dialogue in Redis. Both workers reproduced all 698 recorded turns across 48 interleaved sessions, including errors. The temporary Redis instance uses a private Unix socket and exits after the check. Use `make verify-renewals` to check task success separately. The earlier [journeys study](../eval/results/journeys/README.md) has its own frozen service and replica check.

On a shared machine, run the heavy targets in sequence. For example, `make -j1 train-review eval-inventory REPORT_DIR=backend/.artifacts/run-1` finishes training before it starts inference. Use a fresh directory. The study runs one service at a time and limits its numerical libraries to one thread. Replica tests require two copies of the model and indexes. They send one request at a time.

The [replica test](../eval/check_replicas.py) starts two independent Uvicorn processes with local inference. Requests from each shopper alternate between the processes. A reset in one process must immediately clear the other process's view. The [rules trace](../eval/results/replicas-rules.json) and [guarded LambdaMART trace](../eval/results/replicas-ltr.json) each passed **26/26 dialogues, 84/84 turns and 23/23 reference checks**. These are scripted scenarios using simulated catalog fields.

With guarded LambdaMART, `make check-bundle-replicas` also reproduced all [48 shopping-list dialogues](../eval/results/bundle-replay.md) across those two processes. It compares 480 alternating responses with the single-process trace, including stale unlock attempts, failed cap changes and rollback. The two processes share Redis and load their own retrieval indexes.

The [Qwen test](../tests/test_context_topics.py) alternates one English and one Chinese dialogue between two real API processes with guarded LambdaMART. Each runs for 14 turns. The test confines the transcript to the latest exchange and checks the stored length in Redis. It verifies the earlier category's filters and both the initial and most recent criteria after a return. The final choice is checked against catalog prices on the restored page. These cases are integration tests used during development.

A separate bilingual test in the [same file](../tests/test_context_topics.py) checks the four-search capacity. It swaps just the first two of six searches. The last 16 turns and the request on turn 25 are identical. In one ordering, belts are the oldest saved category and the service restores the exclusive $128 maximum, in-stock filter and both decision criteria. In the other, belts have expired from the list. The agent must ask for clarification and leave the active category and the saved searches intact.

An earlier [long-session replay](../scripts/check_topic_replicas.py) covered 608 conversations of 12 or more turns. These include 76 from the [main sample](../eval/results/retention/README.md), 68 from [the 17-pair test](../eval/results/retention/pairs/README.md), 48 from the [three-category contrasts](../eval/results/roles/README.md), 32 from the [budget source contrasts](../eval/results/roles/sources.md), 192 from the [four endings](../eval/results/filters/README.md) and 192 from the [unseen triples](../eval/results/triples/README.md). It reverses session order within each group, interleaves the shoppers and switches workers after each request. Redis retains at most one raw exchange per shopper. After applying explicit session controls, the test compares decision state, proposals, tools, visible IDs, returned products and filters with the same build's single-process recording. Both processes reproduced all 8,200 turns for that version. Task completion is graded separately.

## Latency experiment

The [text cache](../backend/vector_cache.py) keeps up to 512 vectors for five minutes per process. Keys include the provider, model and a SHA-256 digest of the exact text. Simultaneous identical misses share one encoder call. Errors release waiting callers and leave no cache entry. Search, filtering, ranking, preferences and tool decisions still run for each request. Photos and final responses stay outside the cache. Offline retrieval benchmarks call the encoder directly.

```bash
make verify-api
# After local model setup
make bench-api
OMP_NUM_THREADS=4 make bench-api-redis
OMP_NUM_THREADS=2 make bench-api-redis EVAL_DIR=backend/.artifacts/eval/omp2
```

`make verify-api` recomputes the tracked reports from saved timings with core dependencies. Live measurements use [this runner](../eval/benchmark_api.py) and write to `backend/.artifacts/eval/` by default. The Redis runs below used four concurrent clients, a single Uvicorn worker, CLIP, NumPy and rules on macOS arm64. Each row pools three trials of 120 new sessions per cache setting. The initial lookup of each text counts toward the timing.

| CPU threads | Input mix | Requests/s off → on | p50 ms off → on | p95 ms off → on |
|---:|---|---:|---:|---:|
| 4 | 120 distinct | 95.6 → 94.6 | 41.53 → 41.74 | 46.43 → 48.30 |
| 4 | 60 distinct | 97.8 → 156.9 | 40.57 → 15.61 | 45.44 → 51.32 |
| 4 | 12 distinct | 97.1 → 312.2 | 40.84 → 8.54 | 47.04 → 39.88 |
| 2 | 120 distinct | 98.7 → 101.2 | 40.40 → 38.62 | 47.00 → 46.09 |
| 2 | 60 distinct | 100.5 → 163.6 | 39.48 → 9.52 | 46.49 → 49.20 |
| 2 | 12 distinct | 101.3 → 321.5 | 39.05 → 8.61 | 45.31 → 37.19 |

All 2,160 cache-on/off pairs agreed on ordered IDs, executed tools and filters. Repetition improved throughput. The mixed workload's p95 increased in both configurations. The all-distinct workload showed little change. Prompt reuse, local CPU scheduling and concurrency matter when interpreting these figures. The experiment excludes model startup, browser rendering, TCP, the reverse proxy, photos and paid model latency.

See the [four-thread report](../eval/results/api-redis.md) and [samples](../eval/results/api-redis.json), plus the [two-thread report](../eval/results/api-redis-omp2.md) and [samples](../eval/results/api-redis-omp2.json) for p99, cache counts and environment details.


## Observe the service

`GET /healthz` answers while models are loading. `GET /readyz` checks startup status, Redis connectivity when selected, the index, configured CLIP warmup and the ranker. A readiness probe never launches a rebuild. Restart the API after correcting a failed model startup. In local mode `WARMUP_CLIP_MODEL=false` defers the encoder cost to the first applicable search.

The [HTTP middleware](../backend/http_service.py) assigns an `X-Request-Id` and reports time to response headers through `Server-Timing`. `LOG_REQUESTS=true` adds a JSON record with the identifier, route, status and duration. Raw paths, shopper text and session IDs stay out of those records and the metric labels. The default limit of eight concurrent shopping requests applies per process, before multipart parsing. Health, reset and metrics requests bypass that admission limit.

Run `make docker-monitor` and open [Prometheus](http://127.0.0.1:9090/). The [scrape configuration](../deploy/prometheus.yml) collects [application metrics](../backend/metrics.py) every ten seconds. Useful PromQL queries include

| Question | Expression |
|---|---|
| How many requests succeed or fail? | `sum by (status) (rate(commerce_requests_total{route="/chat"}[5m]))` |
| Where is chat p95? | `histogram_quantile(0.95, sum by (le) (rate(commerce_request_seconds_bucket{route="/chat"}[5m])))` |
| Which tools return no products? | `sum by (tool) (increase(commerce_tool_calls_total{status="empty"}[5m]))` |
| When does the planner fall back? | `sum by (fallback) (increase(commerce_agent_turns_total{fallback!="none"}[5m]))` |
| How often is encoding reused? | `sum by (result) (increase(commerce_embedding_lookups_total[5m]))` |
| How many shopping requests are active? | `commerce_inflight` |

The [alert rules](../deploy/commerce.rules.yml) flag an unreachable scrape target or sustained spikes in HTTP 5xx or 429 responses. Their thresholds are examples for this demo. They appear in the Prometheus Alerts page. No notification service is configured. To check syntax and replay the [alert fixtures](../deploy/rules.test.yml), run

```bash
promtool check config deploy/prometheus.yml
promtool test rules deploy/rules.test.yml
```
