# Feedback and long-term memory · offline fashion ablation

The frozen catalog contains 1,200 items. Split by article type into 43 train, 10 validation and 21 test types. Fit 5 preference rankers on 2,064 synthetic shoppers and 16,896 eligible products. Choose **visual** on validation nDCG@5 before evaluating the 1,008 final test lists.

## Method

Each article has 6 seeded splits. Half of its products supply feedback. The remainder form a shared, previously unseen candidate set for eight simulated shoppers per split. A hidden value of color, brand, style, season, catalog gender field or simulated price band defines binary relevance. Require two matching and two contrasting examples in history, and both labels in the candidate set. Neither the hidden attribute nor the shopper ID enters the rankers. Metadata overlaps with the features, so these are controlled behavior tests with synthetic labels. They cannot establish demand or online lift.

Stable shoppers provide two positive choices and one unrelated visual reference. Switch shoppers change tastes in the current conversation. Returning shoppers changed preferences in a prior conversation. Avoidance shoppers supply two explicit dislikes, with matching items graded zero. All strategies start from the same CLIP query and article. B adds a legacy profile bonus before the relevance model. C–H operate after the frozen ranker. Compute features on the same full slate as serving, then score only the unseen items. Shuffling swaps the chosen strategy’s histories within the same article, catalog split, scenario and feedback horizon. The donor stays the same across switch steps.

## Strategy comparison

![Ranking quality and exposure to unwanted products](personalization.svg)

Metrics average over shoppers. Pair accuracy counts the fraction of positive–negative pairs in the correct order. Avoided@3 is the fraction of top-three slots matching the unwanted attribute on avoidance cases. Lower is better for that column. Latency covers warm in-process text retrieval with cached text vectors on 168 lists per policy. It excludes HTTP, profile I/O and model startup. The harness checks that the timed serving order matches replay.

| Policy | Valid nDCG@5 | Test nDCG@5 | Hit@3 | Pair accuracy | Avoided@3 ↓ | p50 ms | p95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| A · Guarded LambdaMART | 0.5654 | 0.5694 | 0.8125 | 0.5225 | 0.4259 | 1.43 | 1.52 |
| B · Legacy additive score | 0.5903 | 0.5687 | 0.7877 | 0.5148 | 0.4259 | 1.43 | 1.52 |
| C · Independent heuristic | 0.7621 | 0.7508 | 0.9127 | 0.7136 | 0.3056 | 1.59 | 1.70 |
| D · Learned history | 0.7561 | 0.7476 | 0.9187 | 0.6868 | 0.4259 | 1.62 | 1.77 |
| E · + session | 0.8137 | 0.7920 | 0.9454 | 0.7348 | 0.4259 | 1.64 | 1.87 |
| F · + time decay | 0.8589 | 0.8592 | 0.9663 | 0.8102 | 0.4259 | 1.65 | 1.83 |
| G · + dislikes | 0.9118 | 0.9117 | 0.9802 | 0.8940 | 0.1944 | 1.64 | 1.77 |
| H · + CLIP centroids | 0.9119 | 0.9103 | 0.9802 | 0.8946 | 0.1918 | 1.68 | 1.79 |
| Selected · shuffled history | 0.6594 | 0.6105 | 0.7679 | 0.5614 | 0.3651 | — | — |

### By scenario and change of intent

The first four columns show nDCG@5 after all feedback. The remaining columns track the same switch shoppers before and after each new choice. Steps counts choices until the first relevant top item, with three assigned if it never appears in two choices.

| Policy | Stable | Switch | Return | Avoid | Top 1 at 0 | Top 1 at 1 | Top 1 at 2 | Steps ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A · Guarded LambdaMART | 0.5554 | 0.5309 | 0.5570 | 0.6341 | 0.3810 | 0.3810 | 0.3810 | 1.8571 |
| B · Legacy additive score | 0.5615 | 0.5282 | 0.5507 | 0.6341 | 0.3730 | 0.3929 | 0.3929 | 1.8413 |
| C · Independent heuristic | 0.8078 | 0.7338 | 0.7084 | 0.7533 | 0.2659 | 0.5952 | 0.6389 | 1.3333 |
| D · Learned history | 0.9022 | 0.7164 | 0.7377 | 0.6341 | 0.2143 | 0.3810 | 0.6349 | 1.6111 |
| E · + session | 0.8962 | 0.9073 | 0.7304 | 0.6341 | 0.1786 | 0.7976 | 0.9127 | 1.0437 |
| F · + time decay | 0.9248 | 0.9324 | 0.9455 | 0.6341 | 0.4167 | 0.7500 | 0.9365 | 0.7698 |
| G · + dislikes | 0.9216 | 0.9311 | 0.9424 | 0.8516 | 0.3452 | 0.7460 | 0.9325 | 0.8571 |
| H · + CLIP centroids | 0.9191 | 0.9296 | 0.9421 | 0.8505 | 0.3690 | 0.7500 | 0.9365 | 0.8095 |
| Selected · shuffled history | 0.6133 | 0.5788 | 0.5642 | 0.6856 | 0.3056 | 0.4722 | 0.4683 | 1.3413 |

### Paired changes in test nDCG@5

Percentile 95% intervals resample whole article types 2,000 times. Repeated shoppers and products within a type stay together. These intervals describe this simulation conditional on the fitted models.

- visual − off · +0.3409 [+0.3077, +0.3754]
- visual − legacy · +0.3417 [+0.3096, +0.3742]
- visual − profile · +0.1595 [+0.1433, +0.1760]
- visual − shuffled · +0.2998 [+0.2556, +0.3462]
- legacy − off · -0.0007 [-0.0113, +0.0091]
- profile − legacy · +0.1822 [+0.1523, +0.2149]
- learned − profile · -0.0032 [-0.0239, +0.0169]
- session − learned · +0.0444 [+0.0324, +0.0566]
- decay − session · +0.0672 [+0.0562, +0.0782]
- negative − decay · +0.0525 [+0.0383, +0.0663]
- visual − negative · -0.0014 [-0.0031, +0.0002]

## Constant-score and cold-start controls

Add the same 0.08 legacy category bonus to every rule candidate. The candidate pool and rule order must stay identical. The frozen relevance model also consumes the shifted hybrid score in B. Compare with every independent preference policy and a blank profile.

| Query set | Queries | B changes top 1 | B changes ordered top 3 | B changes top 3 set | C–H changes | Blank changes |
|---|---:|---:|---:|---:|---:|---:|
| held-out | 100 | 6 | 19 | 10 | 0 | 0 |
| article | 74 | 13 | 35 | 27 | 0 | 0 |

The original held-out relevance nDCG@5 is 0.9768 before and 0.9768 after the constant bonus. The original labels do not identify personal preferences.

Reproduce with `make train-personalization eval-personalization` after training the base LTR model. Run `make verify-personalization` for offline replay. Each stored ranking encodes a permutation of the sorted eligible IDs. The independent [UCI retail test](retail.md) measures a different task with real transactions.
