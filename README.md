# AI Commerce Agent

A shopping agent that searches by text or photo, builds a set of products within one budget and learns from explicit feedback. Shoppers can lock an item, revise a plan in English or Chinese and save preferences across visits.

[Run locally](#run-the-local-app) · [Plan a bundle](docs/bundles.md) · [Try a photo](docs/clarification.md#try-three-conversations) · [Verify results](#run-the-tests-and-lexical-benchmark) · [Architecture](docs/architecture.md) · [API](backend/README.md) · [Frontend](frontend/README.md)

The local demo runs without an API key. React and FastAPI serve a [catalog of 1,200 products across 74 article types](backend/data/catalog/products.json). Retrieval combines BM25, CLIP and explicit filters with optional LightGBM reranking. The local and OpenAI planners share the same shopping tools.

| Experiment | Result | Evaluation |
|---|---|---|
| [Can the agent keep a shopping list within budget?](docs/bundles.md) | Exact search solved **347/347** feasible initial requests. Preserving untouched items cut edits with avoidable replacements from **30 to 0** across 261 feasible changes. | [731 simulated tasks](eval/results/bundles.md) · [480 API requests](eval/results/bundle-replay.md) |
| [Does feedback improve the shortlist?](docs/personalization.md) | The validation-selected strategy raised preference nDCG@5 from **0.5694 to 0.9103**. | [1,008 simulated shoppers, eight strategies and a shuffled control](eval/results/personalization.md) |
| [Can past purchases predict the next basket?](eval/results/retail.md) | For returning shoppers, nDCG@10 rose from **0.2956 to 0.3096** over a repeat-count baseline. | [1,337 shoppers in November, 479 in a forward audit](eval/results/retail.md) |
| [When should the agent ask?](docs/clarification.md) | Predicting recoverable errors raised first-card accuracy within two turns from **84.0% to 89.5%** with 66 questions. | [468 photos, seven policies](eval/results/clarification.md) |
| [Can a photo edit preserve the product type?](docs/visual-category.md) | Adaptive retrieval raised Hit@3 from **328 to 370**. | [402 out-of-index photos](eval/results/category-test.md) |
| [Does learning to rank help?](docs/learning-to-rank.md) | LambdaMART raised nDCG@5 from **0.7535 to 0.8226** over rules on the same candidates. | [205 held-out queries](eval/results/ltr-test.md) |
| [Can a conversation move between servers?](docs/operations.md) | Two API processes sharing Redis passed **84/84 turns** with each ranker. | [Rules](eval/results/replicas-rules.json) · [Guarded LambdaMART](eval/results/replicas-ltr.json) |

These are offline experiments. The fashion tasks use catalog-derived labels, scripted shoppers and simulated prices and inventory. The independent [UCI Online Retail](https://doi.org/10.24432/C5BW33) studies use historical purchases. No transaction data enters the shopping app. Run `make install-core verify-bundles verify-personalization verify-clarification` in a Python 3.11+ virtual environment to check the reports without downloading images, orders or models.

## Replanning a shopping list

Try `A backpack, running shoes and a cap for $300 total`. Lock the backpack, replace the cap and lower the budget. The [bundle panel](docs/bundles.md#try-it) shows the total, remaining spend, changed items and the cheapest complete alternative. If a lock blocks the new budget, the agent checks which locks would need to change and waits for an explicit edit.

![Number of feasible requests solved and number reaching the maximum model score](eval/results/bundles.svg)

Reserving enough money for later items helped a width-eight beam solve **346/347** feasible requests, up from **258/347**. Exact search found the remaining same-color set. During edits, minimizing unrequested replacements cost 7.28 model points on average. Mean saved-preference match fell from 50.6% to 49.0%. [Ablation, timing and paired intervals](eval/results/bundles.md)

In a separate [basket completion experiment](eval/results/basket-completion.md), blending the shopper's previous purchases with one observed item raised November nDCG@10 from **0.2394 to 0.2715**. The smaller December audit had an interval spanning zero. This tests co-purchase prediction on historical orders. Fashion coordination still uses an explicit scoring rule.

## Learning from feedback

Open **Preferences** and choose **Remember on this browser** to share a profile across visits. Try `Remember I prefer red backpacks`, then open a new tab and ask `Show me backpacks`. Try `Why #1?`, `Compare styles` and `Gift mode`. A request for a black backpack still takes priority over saved red. Each tab keeps its own shopping list.

![Ranking quality and unwanted items across feedback strategies](eval/results/personalization.svg)

The relevance model stays frozen. A separate ranker reorders candidates within each product type. On the simulated test, adding current-session history, time decay and explicit dislikes improved nDCG@5. Adding CLIP preference vectors changed it by **−0.0014** with a paired 95% interval of **[−0.0031, +0.0002]**. The simpler model remains a useful option. [Method and trade-offs](docs/personalization.md) · [Cross-session replay of 1,512 API requests](eval/results/memory.md)

## Multi-turn shopping

Try `Find black backpacks in stock under $80 excluding Adidas and compare the first two`. Then ask `Help me choose` or `Cheaper than #2`.

The planner can search and then compare the returned items in a single turn. The server resolves numbered references against the displayed list, checks prices and inventory, and asks before relaxing a filter. A photo can be refined after the upload is deleted. The UI shows the executed tools, active filters, comparison table and suggested follow-ups.

![The assistant compares two qualifying backpacks and shows the five-dollar difference](docs/agent-comparison.png)

The local planner passed **26 scripted dialogues across 84 turns** with both rules and guarded LambdaMART. Clearing conversation state before every request while keeping session preferences reduced complete dialogues to 6/26 and correct references to 3/23. Prices, ratings and stock are simulated.

The [planner comparison](docs/planner-evaluation.md) holds CLIP and guarded LambdaMART fixed. It uses 43 English, Chinese and mixed-language development dialogues, followed by 12 new dialogues with the code frozen. A dialogue passes only if every turn succeeds.

| Planner | [First pass](eval/results/planner-qwen-first.md) | [After fixes](eval/results/planner-qwen.md) | [New dialogues](eval/results/planner-audit.md) |
|---|---:|---:|---:|
| Local rules | 37/43 | 43/43 | 9/12 |
| Qwen3-0.6B without recovery | 5/43 | 5/43 | 0/12 |
| Qwen3-0.6B with local recovery | 28/43 | 41/43 | 7/12 |

On the new dialogues, hybrid planning fell back to local actions on 22 of 28 model-routed turns. The local planner had the highest completion rate and a median response time of 22 ms on this CPU run. The sample is small and the model comparison covers one local checkpoint.

In the [earlier photo follow-up benchmark](eval/results/agent-photos.md), the planner changes raised Hit@3 from 37/63 to 57/63 with guarded LambdaMART. Only 41/63 edits returned exclusively relevant cards. This motivated a separate study of how retrieval handles changes of color and price.

See the [decision flow and evaluation protocol](docs/agent.md), [test scenarios](eval/agent_dialogues.jsonl), [rules report](eval/results/agent-local.md) and [LambdaMART report](eval/results/agent-ltr.md).

## When should the agent ask?

Upload `dataset/images/48566.jpg` with `Try Cream instead.` and choose **#2 Bracelet**. The assistant keeps the photo and color. You can also skip, correct the product type in either language, hide a bad match or select a better visual reference.

The [seven-policy experiment](eval/results/clarification.md) replayed 468 new photos through FastAPI with guarded LambdaMART. A simulated shopper picks the intended type when offered and skips otherwise. Success means the first card matches the type and edit within two turns. Utility charges 0.25 per extra turn and 1 for lost context.

| Policy | Questions | First card correct by turn 2 | Hit@3 | Utility |
|---|---:|---:|---:|---:|
| Return results directly | 0 | 393/468 | 433/468 | 0.8397 |
| Low confidence | 73 | 416/468 | 439/468 | 0.8499 |
| Small margin | 76 | 417/468 | 439/468 | 0.8504 |
| High entropy, selected on development data | 64 | 410/468 | 437/468 | 0.8419 |
| Predict first-card error | 61 | 416/468 | 438/468 | 0.8563 |
| Predict recoverable error | 66 | 419/468 | 437/468 | **0.8600** |
| Ask whenever eligible | 466 | 457/468 | 457/468 | 0.7276 |

Predicting whether a question could fix the first card gained **5.56 percentage points** over direct retrieval (95% paired interval +3.41 to +8.14). With exactly 64 questions per strategy in offline replay, this score recovered 26 first cards and entropy recovered 17.

In a separate recovery test, 35 requests had no relevant result in the top three. When the shopper explicitly named the correct type, the agent recovered 35/35 while keeping the photo and filters, up from 13/35 with feedback handling disabled. When the shopper said **Wrong category** and then chose an offered type or skipped, the agent recovered 24/35 in three turns.

See [how the policy was selected and what the simulation assumes](docs/clarification.md). Use `CLARIFICATION_POLICY=gain make dev-ltr` to try the recoverable-error model.

## Keeping the product type during photo edits

Upload `dataset/images/16193.jpg` and ask `Can you find this style in grey?` The earlier policy showed a T-shirt and two shirts. Both local profiles now return three grey sweaters. The predictor infers the type from the photo and honors explicit filters. A request for a different product type takes precedence.

The [ablation](eval/results/category-test.md) uses 402 new out-of-index photos across 21 held-out article types, with the same guarded LambdaMART model throughout.

| Photo policy | Hit@3 | All cards relevant | Wrong type / cards | Empty | nDCG@3 |
|---|---:|---:|---:|---:|---:|
| Earlier three-neighbor consensus | 328/402 | 206/402 | 393/1,062 (37.0%) | 5 | 0.7426 |
| Candidate expansion and reranking | **376/402** | 140/402 | 459/1,195 (38.4%) | 0 | **0.8225** |
| Also restrict by confidence, the local default | 370/402 | **235/402** | **281/1,010 (27.8%)** | 0 | 0.8148 |

The default gained 50 hits and lost eight against the earlier policy. It returned 60 more relevant cards overall. The confidence filter traded six hits for 95 more entirely relevant lists compared with expansion and reranking alone. The [method and failure analysis](docs/visual-category.md) cover the full factorial experiment, [API replay](eval/results/category-api.md) and [masked catalog references](eval/results/category-masked.md). Labels measure type and requested attributes. They cannot distinguish visual quality within a type.

## Learning to rank with LightGBM

The LambdaMART reranker learned from **716 query groups and 30,738 query–product pairs**. Five-fold validation grouped queries by article type. The final comparison used 205 held-out ranking queries over identical candidate pools, plus 21 exact image lookups and nine no-match checks.

| Ordering | nDCG@5 | Hit@3 | MRR@20 | Recall@20 | Exact image at rank 1 |
|---|---:|---:|---:|---:|---:|
| Existing rules | 0.7535 | 183/205 | 0.8525 | 0.7779 | 21/21 |
| Neighbor votes | 0.8053 | 177/205 | 0.8589 | 0.8333 | 18/21 |
| LambdaMART | **0.8226** | 184/205 | **0.8724** | **0.8358** | 14/21 |
| LambdaMART with image safeguards | 0.8154 | **187/205** | 0.8702 | 0.8355 | 21/21 |

The learned pipeline gained **0.0691 nDCG@5** over rules. Voting on a candidate's article type among its query's nearest neighbors already captured much of that gain. The extra 0.0172 over voting had a 95% paired interval spanning zero. The guarded variant preserves exact matches and the three image alternatives originally chosen by rules, then reorders those alternatives.

The evaluation uses metadata-derived judgments and simulated prices and inventory. [Training ablations](eval/results/ltr-dev.md), [held-out results](eval/results/ltr-test.md) and [per-query predictions](eval/results/ltr-predictions.jsonl) include the evidence behind these numbers.

## Serving and performance

The local app uses in-process conversation state and SQLite preferences. The Compose demo shares each conversation and its preferences in Redis. Optimistic commits prevent an older search from restoring a cleared session. With two independent Uvicorn processes alternating turns, both [rules](eval/results/replicas-rules.json) and [guarded LambdaMART](eval/results/replicas-ltr.json) passed all 84 scripted turns.

The API caches text vectors and shares concurrent encodings for identical prompts. On a local four-client workload with 60 distinct queries per 120 requests, throughput increased from **100.5 to 163.6 requests/s**. Median latency fell from 39.48 to 9.52 ms and p95 rose from 46.49 to 49.20 ms. The all-distinct workload showed little change. These measurements use a single API worker, two OpenMP threads, Redis, CLIP and rules. See the [latency report](eval/results/api-redis-omp2.md) and [deployment guide](docs/operations.md) for raw samples, the four-thread comparison and Prometheus monitoring.

## Retrieval baselines

The benchmark contains 697 catalog queries and 148 additional queries with photos absent from the index. Development and test queries target disjoint article types. All systems search the same catalog. The following results use local CLIP ViT-B/32 and metadata-derived labels.

| Held-out ranking task | Cases | Hybrid Hit@3 | Rules Hit@3 | Hybrid nDCG@5 | Rules nDCG@5 |
|---|---:|---:|---:|---:|---:|
| Text search | 100 | 75/100 | 98/100 | 0.5043 | 0.9542 |
| Find alternatives from a catalog image | 21 | 18/21 | 18/21 | 0.4804 | 0.4804 |
| Edit color or budget using a catalog image | 42 | 23/42 | 36/42 | 0.2177 | 0.6341 |
| Find alternatives from an out-of-index photo | 21 | 17/21 | 17/21 | 0.4273 | 0.4273 |
| Edit color using an out-of-index photo | 21 | 3/21 | 14/21 | 0.1096 | 0.6357 |

The rules pipeline adds filters and heuristics to hybrid retrieval. Filters alone reached **0.9576 nDCG@5** on text queries. Adding heuristics helped most on image edits. For the 42 catalog edits, the top three contained at least one relevant item in 36 cases. Every displayed item in the top three met all constraints in only 19 cases. These historical experiments and the LambdaMART training pipeline retain the original three-neighbor policy.

Known reference products are excluded from alternative search. Exact lookups and no-match checks have separate scores. Prices and inventory are simulated. The benchmark measures retrieval on controlled English queries, with no production traffic or conversion data.

See the [catalog test report](eval/results/local-test.md) and [out-of-index test report](eval/results/unseen-test.md) for baselines, paired changes, candidate coverage, latency and reproducibility information. The [original 18 queries](eval/queries.jsonl) remain a separate regression suite.

## Run the tests and lexical benchmark

Use Python 3.11+ from the repository root. This path needs only the checked-in catalog after dependency installation.

```bash
python3 -m venv .venv
source .venv/bin/activate
make install-core
make test
make eval
make eval-agent
make eval-planner verify-planner verify-agent-photos
make verify-ltr verify-category verify-clarification
make verify-personalization
make verify-bundles
make verify-api
```

`make eval` runs three lexical baselines on development queries. `make eval-agent` exercises 22 text dialogues, checks all 394 first-turn text rankings against direct retrieval and replays 296 two-turn edits. `make eval-planner` runs 36 more text dialogues. `make verify-planner verify-agent-photos` recomputes the planner and photo reports from saved observations. `make verify-ltr` checks the held-out ranking report from saved predictions. `make verify-api` recomputes both service reports from 4,320 saved request timings. These commands require no CLIP weights, LightGBM installation, Kaggle images or API keys.

`make verify-bundles` runs the optimizers and HTTP dialogues again with saved category rankings, then checks the basket metrics. `make verify-category` checks the saved candidate pools, rankings, metrics and API responses using core dependencies. `make verify-clarification` refits the question policies from saved development observations and verifies the recorded decisions, report and chart. The [CI workflow](.github/workflows/retrieval.yml) also checks Redis transactions, native LightGBM training on a small fixture, the frontend, container images and Prometheus rules. For local testing with Redis, see [integration commands](docs/operations.md#measure-across-processes).

## Run the local app

Install Node.js 22.12+ and activate a Python 3.11+ virtual environment. Download [Fashion Product Images (Small)](https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-small) and extract one copy of the data into this layout.

```text
dataset/
├── styles.csv
└── images/
    ├── 1163.jpg
    └── ...
```

```bash
make install
make dev-local
```

The first run downloads CLIP weights and builds text and image indexes. Later runs reuse the cache under `backend/.artifacts/`. Open [the app](http://127.0.0.1:3000/) or [the API explorer](http://127.0.0.1:8000/docs). Use **Clear conversation and preferences** to reset the current session. Local mode uses catalog-based summaries.

With `redis-server` installed, `make dev-redis` starts the same demo with an isolated Redis session store. After training the learned ranker, use `make dev-redis-ltr`. Stopping either command discards the temporary sessions.

## Train and run the learned ranker

After the full installation and dataset setup, run these commands from the repository root.

```bash
make install-ltr
make test-ltr
make train-ltr
make eval-ltr
make test-agent-stack
make eval-agent-local eval-agent-ltr
make eval-planner-local eval-agent-photos
make eval-category
make eval-clarification
make check-agent-search
make dev-ltr
```

`make dev-local` uses rules. `make dev-ltr` starts the guarded variant. Use `make dev-ltr LTR_SERVING=ltr` for the raw model. Both local profiles apply the photo policy after ranking. Set `VISUAL_CATEGORY_POLICY=legacy` to use the earlier behavior. See [training and evaluation](docs/learning-to-rank.md) for the data split, features, model artifacts and failure cases.

Both profiles include the lightweight feedback heuristic by default. Once the base ranker is trained, run `make train-personalization eval-personalization` and `make dev-personalized` to serve the validation-selected model. To compare without CLIP preference vectors, use `PERSONALIZATION_POLICY=negative make dev-personalized`. The [separate order experiment](docs/personalization.md#historical-orders) uses `make download-retail eval-retail`.

## Run the multimodal benchmark

```bash
make eval-local eval-unseen
make eval-local eval-unseen EVAL_SPLIT=test
make eval-legacy
make eval-debug
```

The first two commands cover development and test respectively. They generate Markdown reports and JSON rows in `backend/.artifacts/eval/`. Use the [methodology](docs/results.md) to reproduce the tracked reports or run a custom comparison.

The bundled catalog is ready for evaluation. `make prepare-catalog` regenerates it using the default seed. `make prepare-catalog-small` and `make prepare-catalog-large` replace the catalog for experiments. Restore the default catalog before running the standard benchmark. If deliberately changing the labels, regenerate them with `make eval-data` and `python -m eval.build_unseen`, then review the differences.

## Optional configurations

- For OpenAI, copy [.env.example](.env.example) to `.env`, set `OPENAI_API_KEY` and `USE_MOCK_OPENAI=false`, then run `make dev`. After local training, `make dev-openai-ltr` combines native tool calling with the existing CLIP indexes and learned ranker. Embeddings, chat and image requests can incur charges. See the [API notes](backend/README.md) for data sent to the provider.
- For Docker Compose, provide the dataset above and run `make docker-up docker-smoke` or `make docker-monitor`. The [local deployment](docs/operations.md#run-the-demo) uses CLIP, Redis and Nginx without an API key. Stop it with `make docker-down`.
- Use `make build-local-indexes` for local CLIP or `make build-indexes` for the configured profile. The two profiles keep separate indexes. A forced `make rebuild-indexes` recomputes all embeddings for the configured profile.
