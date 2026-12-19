# Learning to rank for multimodal shopping

When the rules have already found the right product, can a learned model put it nearer the top? In the [baseline analysis](results.md), 17 of 22 top-three misses had at least one relevant candidate. The other five had no relevant item available to any reranker.

## Result and trade-offs

Training and the comparison below pin the original photo policy. The [later category experiment](visual-category.md) holds this trained model fixed while changing how photo edits retrieve candidates and present the top three.

On 205 held-out ranking queries, LightGBM LambdaMART improved mean nDCG@5 from **0.7535 to 0.8226**. The absolute change was +0.0691, a 9.2% relative gain. The paired 95% interval was [+0.0495, +0.0910]. There were 57 wins, 136 ties and 12 losses. The upper bound for ideal ordering of these pools was 0.9407.

| Input | Count | Rules nDCG@5 | LambdaMART | Guarded | Rules → guarded Hit@3 |
|---|---:|---:|---:|---:|---:|
| Text | 100 | 0.9542 | 0.9768 | 0.9768 | 98 → 99 |
| Image alternatives | 21 | 0.4804 | 0.5643 | 0.5399 | 18 → 18 |
| Image with color or price change | 42 | 0.6341 | 0.7195 | 0.7195 | 36 → 34 |
| Out-of-index image alternatives | 21 | 0.4273 | 0.5560 | 0.5100 | 17 → 17 |
| Out-of-index image with color change | 21 | 0.6357 | 0.8191 | 0.8191 | 14 → 19 |

The raw model maximized nDCG@5 in this comparison. The **guarded option** retained the top-three set for image searches, kept 21/21 exact image lookups at rank one and achieved 187/205 Hit@3 overall. It gained eight hits and lost four relative to rules. The 95% paired interval for the Hit@3 change was −0.49 to +4.48 percentage points, so this sample does not establish a consistent Hit@3 gain. The raw model had 184/205 hits and only 14/21 exact lookups. All four methods correctly returned empty results on the nine no-match checks.

A simple **neighbor vote** also reached 0.8053 nDCG@5. It sorted the same candidates by the weighted frequency of their article type among the ten nearest catalog images, using rule order for ties. The model's incremental difference versus voting was +0.0172 with an interval of [−0.0034, +0.0387]. The held-out data supports an improvement over the original rules. It leaves considerable uncertainty about how much a fitted model adds beyond this single strong signal.

[Development ablations](../eval/results/ltr-dev.md) · [Paired test results and timings](../eval/results/ltr-test.md) · [Recorded predictions](../eval/results/ltr-predictions.jsonl)

### What changed for a shopper?

- With “I'd like a timepiece I can wear on my wrist.” the first rule result was a pair of slippers. The learned model promoted three watches from rule positions 33, 34 and 35 to the first three places.
- For `clutches.change-budget`, the original first result was a clutch. The model moved wallets ahead of it and lost the top-three hit. Visually related products can belong to different catalog classes.
- For `laptop_bag.change-budget`, the pool contained no qualifying laptop bag. All rerankers missed. Five candidate-stage misses remained in every run.

Out-of-index color changes had the largest top-three improvement. Of the 21 examples, 15 request white and all photos come from the same data source as the index. The 42 catalog edits also show why both metrics matter. More top positions received relevance credit on average, yet two fewer queries had a hit in the first three. Within this slice, the count of queries satisfying all constraints across the returned top three rose from 19 to 25.

On the local Apple silicon CPU, warm retrieval P95 went from 17.64 to 18.20 ms for text, 29.30 to 30.02 ms for images and 47.28 to 48.06 ms for combined queries when switching from rules to guarded scoring. These are single-machine measurements. Sub-millisecond differences can vary between runs.

## Experimental design

1. **Keep candidates fixed** using the same [retrieval service](../backend/retrieval.py). It applies the original first-stage CLIP and lexical retrieval, eligibility filters, activity seeds and rules over up to 50 products. The learned model only reorders that pool. The evaluator checks the ordered pool and rule ranking on every repeat. Known reference IDs are removed before ranking and from neighborhood statistics when searching for alternatives.
2. **Split by article type** across 53 development and 21 test types. Five deterministic validation folds keep queries about the same type together. Training groups sharing an annotated product or catalog reference with the validation fold are removed. All systems still search the full 1,200-product catalog. A held-out product can appear as a distractor on a training query.
3. **Use weak relevance judgments** from [catalog-based grading](results.md). The evaluator assigns zero to candidates outside the relevance set, one to eligible matches and two to preferred matches. A same-type image alternative with matching color and gender receives grade two. The [extra training set](../eval/augment_ltr.py) adds up to 12 distinct photos per development article, rejecting IDs and decoded pixel hashes already used by the catalog or benchmark. Its 617 photos never enter validation or test.
4. **Train on comparisons within queries** using the [grouped data pipeline](../eval/ltr_data.py). The 610 original development cases contain 69 diagnostics and 541 ranked queries. Only 236 groups contain at least two grades. Additional training photos yield 480 such groups. Constant-grade or empty groups remain in validation where applicable. The refit used 716 groups, including 46 text, 415 image and 255 multimodal groups. Of the 30,738 rows, 24,936 have grade zero, 4,650 grade one and 1,152 grade two.
5. **Select on grouped development results** using the [training script](../eval/train_ltr.py). Fit with the native LightGBM `lambdarank` objective, exponential label gains, learning rate 0.06, truncation level 8 and seed 42. Compare 7 or 15 leaves and 12, 24, 48, 80 or 120 rounds. Compute nDCG@5 from out-of-fold predictions against the full ideal relevance list, including positives missed by retrieval. The two full-feature recipes compete for the final fit. Simpler feature subsets are diagnostic ablations. The selected model uses 7 leaves, 48 rounds and additional photos. Development results also informed the guard policy, so only test results are used for the final comparison.
6. **Evaluate the fixed configuration** using the [comparison runner](../eval/eval_ltr.py). It covers 193 catalog and 42 out-of-index cases, including 30 diagnostics. It rotates the four orderings over three passes and checks repeatability. Reported latency is the percentile of each query's median warm retrieval time on one machine. It includes encoding and ranking, with no chat generation, network, UI, user history or index construction. Paired percentile intervals resample all queries in an article group together, using 2,000 draws with seed 42. The intervals describe this sample of 21 article types.

## Features and serving

[The same feature code](../backend/ltr_features.py) runs during training and serving. The 27 numeric columns consist of 14 retrieval signals, rank and input flags, four cosine similarities, two text overlap scores, five neighborhood votes and two article similarity statistics. Each neighbor's vote has weight proportional to `1 / sqrt(rank)`. A photo supplies the neighborhood on image edits. Text-only queries use CLIP text-to-image similarity.

Product and query identifiers, raw category IDs, relevance grades, gold constraints and task names never enter the feature columns. Candidate metadata and the query's neighborhood are available at search time. Article-type voting accounted for 71.89% of split gain in the final model. This statistic describes one fit and does not establish a causal contribution.

The [native ranker](../backend/ltr.py) preserves rule order for ties. The optional guarded variant reorders the first three image alternatives and the remaining candidates independently. When the original first image has cosine similarity of at least 0.99999 with the query, it stays first. Multimodal queries with an active rule-based activity adjustment keep rule order. That last safeguard relies on only seven development probes, with no dedicated activity-shift cases in the test split.

All grades come from catalog fields. Some prompts use templates, and stock and prices are simulated. The benchmark provides no evidence about real click-through rate, purchasing behavior or production latency.

## Reproduction

The [setup instructions](../README.md) cover Python, the full dataset and the local CLIP index. To verify the published tables with only core dependencies, run the following from the repository root.

```bash
make install-core
make verify-ltr
```

The verification command reads recorded product IDs, candidate pools and median timings. It checks the dataset fingerprints and recomputes all reported scores, intervals and latency percentiles. To run inference and measure latency again, use the full setup and the commands below.

```bash
make install-ltr
make test-ltr
make train-ltr
make eval-ltr
make dev-ltr
```

`make train-ltr` and `make eval-ltr` check both datasets and build the local index if needed. The first run may download CLIP. Training and evaluation use no OpenAI key. On macOS the [launcher](../scripts/ltr-python.sh) makes the project's PyTorch OpenMP library available to LightGBM for the current process.

- `backend/.artifacts/ltr/` holds the native model, manifest, numeric training snapshot, extra query records and development predictions.
- `backend/.artifacts/eval/` holds generated reports, the full test JSON and compact replay file. Append `REPORT_DIR=eval/results` to the training and evaluation commands to regenerate the checked-in evidence.
- `make dev-local` uses the rule-based ranker. `make dev-ltr` selects guarded ranking. [Text planning](model-policy.md) is configured separately. `make dev-ltr LTR_SERVING=ltr` selects unrestricted learned scoring. The local CLIP model and pool size must match the model manifest. Retrain after changing the feature schema or indexes.
