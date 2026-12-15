# Keeping the product type during a photo edit

A shopper uploads a sweater and asks for the same style in grey. The words identify a color. The photo supplies the missing article type. The first version trusted a type only when all three nearest images agreed. That happened on 172 of 402 held-out edits. The adaptive policy can consider several plausible types, find alternatives outside the original neighbors and adjust the ordering after ranking.

[Held-out results](../eval/results/category-test.md) · [Development](../eval/results/category-dev.md) · [FastAPI replay](../eval/results/category-api.md) · [Masked references](../eval/results/category-masked.md)

This benchmark measures a single result page with proactive questions disabled. The [clarification and recovery study](clarification.md) keeps the adaptive ranker fixed and evaluates when to ask the shopper for a type.

## What changed

The same guarded LightGBM LambdaMART model served both policies. The 402 photos in this comparison are absent from the index. There were 201 color changes and 201 price limits.

| Metric | Earlier consensus | Adaptive | Paired difference |
|---|---:|---:|---:|
| Hit@1 | 296/402 | 325/402 | +7.2 points |
| Hit@3 | 328/402 | 370/402 | +10.4 points [5.7, 15.5] |
| Nonempty lists with every card relevant | 206/402 | 235/402 | +7.2 points [2.9, 11.9] |
| Wrong article type among returned cards | 393/1,062 | 281/1,010 | −9.2 points [−13.3, −4.7] |
| Relevant cards / available slots | 669/920 | 729/920 | +6.5 points [2.0, 10.9] |
| Empty lists | 5 | 0 | −5 requests |
| Binary nDCG@3 | 0.7426 | 0.8148 | +0.0722 |

The adaptive policy gained 50 hits and lost eight. It served 52 fewer cards overall and 60 more relevant cards. All returned cards in both policies satisfied the explicit color or price. Intervals are paired 95% bootstrap estimates over **21 article types**. Each draw resamples whole types with replacement and recomputes each ratio, keeping paired requests together. The sample is small and the comparisons exploratory.

### Two examples from the saved test run

| Request | Earlier first three | Adaptive first three | Explanation |
|---|---|---|---|
| `sweaters.photo-13` · photo `16193` · “Can you find this style in grey?” | T-shirt, shirt, shirt | Sweater, sweater, sweater | Sweaters led with 0.786 support. They covered the confidence target after applying the grey filter. |
| `messenger_bag.photo-01` · photo `22679` · “Can you find this style in blue?” | Backpack, messenger bag, mobile pouch | One backpack | Backpacks received 0.921 support. The gate removed a correct messenger bag. |

Of the 32 remaining misses, 25 lost the correct type at the gate. Seven had an eligible candidate below rank three. Mobile pouches accounted for four of the eight lost hits. Strict accuracy on budget edits fell from 121/201 to 114/201 even as Hit@3 increased from 157/201 to 183/201. The [failure analysis](../eval/results/category-test.md#failure-analysis) lists each lost hit and the per-type scores.

## Serving path

[Retrieval](../backend/retrieval.py) applies the [category policy](../backend/visual_category.py) to local CLIP image-plus-text searches with a color edit or a price bound. Plain uploads, text-only searches, named or excluded article types, and detected activity changes bypass the predictor. A stored photo vector works across turns. Inferred types are local to a single search. A later explicit change can choose a different type.

1. **Fit once from the catalog.** Let `X` contain unit image vectors and `Y` the one-hot article labels. Solve `(XᵀX + 0.1 I) W = XᵀY`. The same process builds normalized image and description centroids for each type. It uses the local index and NumPy. No additional checkpoint or LightGBM refit is needed.
2. **Score the photo.** For a unit image vector `q`, combine `qW`, cosine to each image centroid and twice the cosine to each description centroid. Softmax with temperature 0.085 gives relative support. These are estimated scores. High scores can be wrong, as the bag example shows.
3. **Apply the confidence gate (G).** Check the shopper's filters, including stock, brand and exclusive bounds. If the most likely type has eligible products, retain the shortest prefix covering 80% of the total support among feasible types. A confident prediction can keep just one type. If the leading guess is unavailable, leave the explicit filters in control.
4. **Expand the candidate pool (E).** Reserve up to three nearest eligible items for each of the first three plausible types. Reservations are deduplicated and capped at half the pool. The normal 50-item limit and original channel score normalization stay fixed. A candidate outside the original image top 50 can now reach the ranker.
5. **Apply article support (R).** Run the existing rules or LambdaMART first. In that order, assign each card `p(type) / (1 + m²)`, where `m` counts earlier cards of its type. A stable sort by that score discounts repetition when a second type is plausible. Within any one type, the ranker's order is unchanged.

An image cosine of at least 0.99999 anchors a catalog upload if all matching vectors share one label. Conflicting exact matches split the support. A confirmed anchor can yield an empty list when nothing matches the requested change. With a known exclusion ID, remove that product from the neighbors, ridge fit, centroids and candidates. A rank-one update avoids refitting for each exclusion. The masked experiment checks the entire support vector against a separate fit without the row.

The default is `VISUAL_CATEGORY_POLICY=adaptive`. Set `VISUAL_CATEGORY_POLICY=legacy` to restore the earlier three-neighbor decision. The OpenAI text embedding profile keeps the legacy decision because its vectors do not share the CLIP space. Both `make dev-local` and `make dev-ltr` enable the adaptive policy.

## What each component contributes

**Predicting the type from pixels.** The nearest catalog photo identified the correct type on 273/402 edits. Ridge alone got 290. Adding the image centroid gave 291, adding the description centroid to ridge instead gave 297, and using all three gave 299. The small differences between these combinations warrant caution. The correct type appeared among the first three predictions on 385/402 edits. Of 215 predictions with raw support of at least 0.8, 192 were correct.

The [full report](../eval/results/category-test.md) has all eight E/G/R combinations, the earlier policy, a top-one-only gate and two rule-based controls. Removing one component from the selected policy gives these comparisons.

| Policy | Hit@3 | All relevant | Wrong share | Correct cards | Empty |
|---|---:|---:|---:|---:|---:|
| E + G + R | 370 | 235 | 27.8% | 729 | 0 |
| Without expansion | 366 | 236 | 28.3% | 717 | 0 |
| Without the gate | 376 | 140 | 38.4% | 736 | 0 |
| Without reranking | 338 | 261 | 28.8% | 719 | 0 |
| Always require the predicted top type | 299 | 299 | 19.5% | 687 | 35 |

**The gate makes lists more consistent.** It sacrifices six hits while adding 95 entirely relevant lists. **Reranking increases coverage.** It gains 34 hits, loses two, and reduces the number of entirely relevant lists by 26. Expansion contributes four additional hits and twelve correct cards. The effects depend on the other components and do not add linearly.

With all three enabled, rules and LambdaMART gave the same ordered types on every test edit. Their ordered product IDs differed on 191 edits. The current labels cannot judge which within-type ordering better preserves cut, material or style.

## Experiment design

- The [fixture generator](../eval/build_category_edits.py) uses a stable ID hash, up to 20 photos per article type, and alternating color and budget templates. It excludes the 1,200 catalog items, the 148 earlier external photos and 617 auxiliary LambdaMART training photos by ID and decoded RGB digest. It selects without consulting retrieval scores. Near-duplicate poses and product variants may remain.
- The [fixture](../eval/category_edits.jsonl) contains 890 development photos across 49 types and 402 test photos across 21 different types. The **catalog contains examples of all 74 types**. The split holds out query types from development and LambdaMART fitting. This measures generalization to new query photos within the catalog vocabulary.
- The development set guided the choice of ridge regularization, centroid combination, temperature, confidence target and repetition discount. The selected policy balanced wrong cards, hits, empty lists and correct slots. The test results did not determine those parameters.
- The [runner](../eval/category_benchmark.py) reuses a single encoded photo per edit and a cached text vector. It parses only the user text. No gold filter, source ID or type is passed for out-of-index uploads. Every ordering with the same retrieval settings must have the same ordered candidate pool. Runs rotate execution order. Warm retrieval p50 moved from 1.99 to 2.49 ms on this CPU run. These times exclude CLIP encoding and HTTP.
- A correct item matches the photo's article type and the explicit constraint. Each request has at least one eligible item by construction. Empty lists fail Hit@3 and all-relevant accuracy. Correct slots divide total relevant cards by the sum of `min(3, eligible products)`. Binary nDCG@3 compares each list with its own ideal list.
- The [API check](../eval/category_api.py) uploads JPEGs via FastAPI with an isolated session for each phrasing. It pairs a joint request with an identical follow-up after a bare upload. Short edits and explicit photo references exercise additional language variants on the same images. They are repeated measures.
- Guarded Hit@3 on the older 63 API cases rose from 57 to 62. The 42 indexed photos reached 42/42 with the original image available for matching. The [masked control](../eval/results/category-masked.md) uses the same 42 catalog edits while excluding the source ID. Guarded Hit@3 went from 34 to 36 and all-relevant lists from 25 to 24. These historical cases stay separate from the new test set.

The images are from one fashion dataset. The queries are English templates. The catalog uses simulated prices. There are no human similarity judgments, shopper sessions or conversion measurements.

## Reproduce

With the [core installation](../README.md#run-the-tests-and-lexical-benchmark), replay the saved results offline.

```bash
make verify-category
```

For new inference, use the [local dataset and CLIP setup](../README.md#run-the-local-app) and a trained ranker.

```bash
make install-ltr
make train-ltr
make check-category-data
make eval-category
```

`make eval-category-dev` runs development only. `make eval-category-test` runs the independent test. `make eval-category-masked` checks the leave-one-out implementation. `make eval-category-api` runs the test and both API policies. The full command writes to `backend/.artifacts/eval/`. Use `REPORT_DIR=eval/results` when intentionally refreshing the published reports.

The first line of each retrieval JSONL records input, model, index and source hashes. Each subsequent line has a photo case ID, predictions, ordered candidate pools as zero-based catalog positions, top-three product IDs per policy and timing samples in microseconds. [Offline verification](../eval/category_report.py) recomputes relevance and intervals from those observations. `make eval-ltr` and `make eval-agent-photos` pin the legacy policy so the existing comparisons remain reproducible.

For a detailed trace of the masked bracelet regression, run the original retrieval CLI with the adaptive policy enabled. Inspect `visual_category` for the chosen types and reserved candidates, then compare `pre_article_rank` and `article_support` on each card.

```bash
USE_MOCK_OPENAI=true HF_HUB_OFFLINE=1 HF_HOME="$PWD/backend/.artifacts/huggingface" \
  ./scripts/ltr-python.sh -m eval.eval_retrieval --split test --modes multimodal \
  --strategies rules ltr-guarded --category-policy adaptive --debug-query bracelet.change-color \
  --debug-output backend/.artifacts/eval/category-trace.json
```
