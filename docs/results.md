# Retrieval results

This page records the baseline retrieval experiments. The [LambdaMART comparison](learning-to-rank.md) reuses the rules candidate pools and tests new orderings on the same held-out queries.

These commands pin the legacy article heuristic. The [photo-edit study](visual-category.md) separately varies the candidate pool, category filter and final ordering with the ranker frozen.

## Held-out evaluation

Run on 2026-12-14 with local CLIP ViT-B/32, 1,200 catalog products and 21 held-out article types. Of 235 test queries, 205 measure ranked retrieval, 21 check exact identification and 9 ask for an unavailable price. Each comparison below keeps the query, index and evaluation code fixed.

| Test slice | Ranked | Hybrid nDCG@5 | + filters | + rules | Rules Hit@3 | Rules Recall@20 |
|---|---:|---:|---:|---:|---:|---:|
| Catalog text | 100 | 0.5043 | **0.9576** | 0.9542 | 98/100 | 0.9557 |
| Catalog image alternatives | 21 | 0.4804 | 0.4804 | 0.4804 | 18/21 | 0.4506 |
| Catalog image + text | 42 | 0.2177 | 0.4605 | **0.6341** | 36/42 | 0.7108 |
| Out-of-index image alternatives | 21 | 0.4273 | 0.4273 | 0.4273 | 17/21 | 0.4324 |
| Out-of-index image + color | 21 | 0.1096 | 0.1656 | **0.6357** | 14/21 | 0.7381 |

[Catalog test](../eval/results/local-test.md) · [Out-of-index test](../eval/results/unseen-test.md) · [Catalog dev](../eval/results/local-dev.md) · [Out-of-index dev](../eval/results/unseen-dev.md)

### Which changes helped?

**Text search** benefited most from explicit filters. Adding the remaining heuristics changed test nDCG@5 by −0.0034 across 100 queries, with 99 ties and one loss. The 95% paired interval is [−0.0102, 0.0000]. BM25 with filters and heuristics reached 0.9499 at 1.1 ms P95. The rules pipeline satisfied all constraints on the 75 annotated text requests. The four paraphrases without explicit article names had only two hits, so overall text performance says little about unfamiliar language.

**Image edits** benefited from both stages. Filters improved nDCG@5 by 0.2427 on the 42 catalog edits. Adding heuristics improved 22 queries, left 20 unchanged and hurt none. That second step added 0.1736 with a 95% paired interval of [0.1076, 0.2510]. Hit@3 rose from 23/42 for hybrid to 34/42 with filters and 36/42 with rules. Only 19/42 returned a nonempty list whose first three items all satisfied the requested attribute and article type. The stricter check passed 6/21 color edits and 13/21 budget edits.

**Image alternatives** were harder to find than exact products. A lookup using an exact catalog image found its source at rank one in 21/21 diagnostic cases. Searching for alternatives to a different set of products, with the source excluded, returned a relevant article within the top three on 18/21. Fresh photos from outside the index yielded 17/21. Both sample sizes are small.

**No-match checks** returned an empty list on 9/9 unavailable-price test cases with rules. The original 18 queries use hand-selected IDs. With reference products excluded, local CLIP with rules achieved Hit@3 of 8/8 text, 2/5 image and 4/5 multimodal. Keyword checks passed 13/13 annotated queries. Legacy figures that counted self-matches or scored unannotated keyword cases use different definitions.

### Where did relevant products disappear?

Across the two held-out suites, the rules pipeline missed the top three on 22 of 205 ranked queries. In 17 cases a relevant product had already reached the candidate pool. In five cases no reranker could recover a relevant product from the available candidates.

| Test slice | Misses with no relevant candidate | Misses with a relevant candidate | Ideal pool nDCG@5 |
|---|---:|---:|---:|
| Catalog text | 0 | 2 | 0.9823 |
| Catalog image alternatives | 0 | 3 | 0.9386 |
| Catalog image + text | 3 | 3 | 0.8414 |
| Out-of-index image alternatives | 0 | 4 | 0.9789 |
| Out-of-index image + color | 2 | 5 | 0.9048 |

- For `bath_robe.paraphrase` (“A wrap to put on after a shower.”), a sari ranked first. The first bathrobe ranked fourth.
- For `laptop_bag.change-color`, a black heel ranked first and a relevant laptop bag ranked fifth. For `laptop_bag.change-budget`, none of the four candidates was a relevant laptop bag. The two failures need different fixes.
- In the out-of-index color task, six white-item queries missed Hit@3 with the same sports shoe ranked first. Color alone conveys little about which type of product to preserve.

The [paired ranking experiment](../eval/results/ltr-test.md) addresses the 17 ranking misses with a fixed candidate pool. The five remaining cases require changes to retrieval or filtering.

### Latency

Warm retrieval P95 with rules was 19.5 ms for text, 32.8 ms for catalog images and 50.8 ms for catalog image edits on the test split. These are local single-request measurements. See the timing boundaries below.

## Suites and label quality

| Suite | Dev | Test | How it is built |
|---|---:|---:|---|
| [Catalog](../eval/benchmark.jsonl) | 504 | 193 | 74 article types, text, reference images, color and budget edits, conflicts and no-match cases |
| [Out-of-index photos](../eval/unseen.jsonl) | 106 | 42 | Two additional products per article type, one image query and one image with a color change |
| [Original regression set](../eval/queries.jsonl) | 18 historical | — | Hand-selected product IDs. Evaluated separately. |

The new suites have **845 queries** across 53 development and 21 test article types. The split is deterministic and stratified by broad category. Article types from the original queries remain in development. The catalog is common to both splits. Target article types, annotated positive and negative products, and reference IDs do not cross splits. Templates can recur across splits.

The judgments are **weak labels derived from metadata**. A query for similar items accepts alternatives in the same article type, with grade 2 when color and gender also match. For style queries, matching the source usage receives grade 2. Other eligible products receive grade 1. A color or budget edit requires the intended article type and the requested attribute. Hard negatives belong to the intended article type but violate the attribute. Price and stock are simulated. A shoe query tests the catalog's article type, without establishing suitability for a particular sport.

The catalog suite includes 24 hand-written paraphrases that omit the article name, seven targeted activity probes, 74 exact lookups and 25 no-match cases. Many templated English queries favor systems that parse the catalog vocabulary. These scores measure controlled retrieval, with no inference about live shopping behavior or conversion.

For the out-of-index suite, [the generator](../eval/build_unseen.py) excludes indexed product IDs and compares decoded RGB pixel hashes against the entire catalog and earlier selected queries. No target is chosen using a retrieval score. The photos still share the source dataset and photographic style with the index. Color selection is uneven. White accounts for 15 of the 21 out-of-index color requests in the test split.

## Scoring

- A known reference product is removed **before rank assignment** and excluded from positives for alternatives. Only the exact-lookup task permits self-matches. Duplicate predictions and leaked reference IDs fail evaluation.
- **Hit@K** requires at least one labeled positive in the first K. **MRR@K** averages the reciprocal rank of the first positive, with zero for a miss. **Recall@K** divides distinct retrieved positives by all eligible positives for each query.
- **nDCG@5** uses gain `2^grade - 1`, logarithmic discount and the ideal ordering of all eligible labels. Metrics use macro averages across queries.
- **Pool hit** is the fraction of ranked queries with at least one positive after candidate fusion and filtering, before reranking. **Pool recall** is the mean fraction of positives in those candidates. The **ideal pool nDCG@5** places the highest available grades first, using the same full-catalog ideal denominator as actual nDCG. This is an upper bound for reranking a fixed pool. The evaluation code computes it after search.
- For a Hit@3 miss, `miss_stage_at_3` is `candidate` when the pool has no positive, or `ranking` when one is available below the cutoff. A candidate miss may reflect a filter, an empty result or limited retrieval depth. Exact and no-match diagnostics are excluded from both counts.
- **Constraints@3** requires at least one result and every returned item in the first three to satisfy all annotated conditions, including the intended article type. **Hard negative@3** measures whether any explicitly marked near-miss appears. Lower is better for this last metric.
- **Exact@1** and **no-match accuracy** use their own denominators. Neither task enters the ranked metrics. An absent annotation contributes no value to that metric. JSON contains the denominators for every slice.
- The paired tables match query IDs, resample whole article-type groups 2,000 times with seed 42 and report percentile intervals for mean nDCG@5 changes. Groups keep related templates together. These intervals describe variability within this sample.
- Latencies are nearest-rank percentiles. Timing aggregates include diagnostics for the same mode. The timer includes query image loading, query embeddings, retrieval and ranking. It excludes index building, one warmup request per strategy and mode, agent routing, personalization, summary generation, HTTP and rendering. Measurements are serial and hardware dependent.

## What each strategy uses

| Strategy | Inputs and stages |
|---|---|
| `keyword` | Original log term-frequency score on inverted postings |
| `bm25` | BM25 on the same terms with k1 = 1.5 and b = 0.75 |
| `bm25-rules` | BM25, parsed constraints, activity seeds and heuristic reranking |
| `dense` | Text query against catalog text embeddings |
| `cross` | CLIP text query against image vectors, for text-only queries in local mode |
| `image` | CLIP image neighbors |
| `hybrid` | Weighted lexical and vector fusion. Local text queries blend the two CLIP channels. |
| `filtered` | Hybrid with explicit constraints parsed from the original search terms |
| `rules` | Filtered retrieval plus intent seeds, visual article inference and heuristic reranking |
| `llm` | Optional OpenAI ordering on the first subset of the rules ranking, with attempted and applied counts in JSON |

On multimodal inputs, lexical and dense baselines use only the text. The image baseline ignores the text. On pure images, several rows are intentionally identical because there are no text modifiers. An ablation between `filtered` and `rules` measures the entire group of additional heuristics.

## Reproduction

Run from the repository root after [setup](../README.md). Default commands use development data. Keep the test split for a fixed retrieval configuration.

```bash
make test
make eval
make eval-local eval-unseen
make eval-local eval-unseen EVAL_SPLIT=test
make eval-legacy
make eval-debug
```

The full reports use a 50-candidate pool, K = 20, CLIP ViT-B/32, CPU inference, NumPy exact search on Apple silicon, and `OMP_NUM_THREADS=4`. The runs use no paid API. To regenerate the tracked Markdown tables, add `REPORT_DIR=eval/results` to the local and unseen commands. Each report records package versions and hashes. The Python source hash covers the sorted top-level Python files in `backend/` then `eval/`.

Full JSON rows, exact metric denominators and optional debug traces are written to `backend/.artifacts/eval/`. The historical [debug file](../eval/results/debug.json) predates this evaluation and is retained for reference. New traces come from the scored invocation itself.

```bash
# Customize a text-only comparison without a key, images or model downloads.
python -m eval.eval_retrieval --modes text --strategies keyword bm25 bm25-rules \
  --debug-query backpacks.budget --output backend/.artifacts/eval/example.json

# Verify or regenerate the checked-in labels from the original data.
make check-eval-data
python -m eval.build_unseen --check
```

For an optional OpenAI comparison, configure a live key, set `USE_MOCK_OPENAI=false`, build the OpenAI index separately and run `python -m eval.eval_retrieval --strategies hybrid filtered rules llm --modes text multimodal`. This can incur charges. The evaluator refuses to rebuild missing or stale indexes automatically.
