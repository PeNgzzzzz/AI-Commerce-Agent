# When should the shopping agent ask a question?

All seven policies ran through FastAPI on the same 468 additional photos across 19 held-out article types, using local CLIP, guarded LambdaMART and adaptive category retrieval. The simulated shopper selects the intended type by position when offered, otherwise skips. The agent sees only the image and the request before deciding. A skip must return the original cards in order.

## Proactive questions on new photos

`entropy` was selected on development data. Thresholds target at most 20% questions on development photos. Actual rates can change on a different type distribution. Here shoppers answer questions but do not volunteer corrections.

| Policy | Asked | Already correct / asked | First in one turn | First by turn 2 | Hit@3 | Entire list correct | Mean turns | Utility |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Direct | 0 (0.0%) | — | 393 | 393 (84.0%) | 433 | 293 | 1.000 | 0.8397 |
| Low confidence | 73 (15.6%) | 43/73 | 350 | 416 (88.9%) | 439 | 352 | 1.156 | 0.8499 |
| Small margin | 76 (16.2%) | 45/76 | 348 | 417 (89.1%) | 439 | 354 | 1.162 | 0.8504 |
| High entropy | 64 (13.7%) | 39/64 | 354 | 410 (87.6%) | 437 | 340 | 1.137 | 0.8419 |
| Predict first-card error | 61 (13.0%) | 29/61 | 364 | 416 (88.9%) | 438 | 345 | 1.130 | 0.8563 |
| Predict recoverable error | 66 (14.1%) | 32/66 | 361 | 419 (89.5%) | 437 | 351 | 1.141 | 0.8600 |
| Ask when eligible | 466 (99.6%) | 391/466 | 2 | 457 (97.6%) | 457 | 457 | 1.996 | 0.7276 |

Each metric counts a query once. A hit requires the photo type and requested color or price. First means the first card matches. Entire list requires a nonempty result and no incorrect cards. The reference and explicit filter must also survive. Utility = first by turn 2 − 0.25 × extra turns − 1 × lost context. Costs are assumptions.

## Paired differences vs direct, in percentage points

95% intervals resample all 19 article types as clusters with replacement, 5,000 draws, seed 2026. Intervals are exploratory. The same shopper choices and photo rows stay paired.

| Policy | First by turn 2 | Utility × 100 | Confirmed | Skipped | Lost context |
|---|---:|---:|---:|---:|---:|
| Low confidence | +4.91 [+2.49, +8.05] | +1.01 [-0.27, +2.58] | 66 | 7 | 0 |
| Small margin | +5.13 [+2.49, +8.49] | +1.07 [-0.21, +2.64] | 69 | 7 | 0 |
| High entropy | +3.63 [+1.52, +6.54] | +0.21 [-1.27, +1.86] | 56 | 8 | 0 |
| Predict first-card error | +4.91 [+2.64, +7.65] | +1.66 [+0.50, +3.06] | 52 | 9 | 0 |
| Predict recoverable error | +5.56 [+3.41, +8.14] | +2.03 [+0.85, +3.39] | 58 | 8 | 0 |
| Ask when eligible | +13.68 [+7.54, +21.20] | -11.22 [-17.36, -3.70] | 455 | 11 | 0 |

### Does predicting a recoverable error help?

These descriptive contrasts use the frozen thresholds. The last two logistic models differ only in the training target. Wins and losses refer to first-card success by turn two. Intervals have no adjustment for multiple comparisons.

| Recoverable-error model vs | Wins | Losses | First by turn 2 | Utility × 100 |
|---|---:|---:|---:|---:|
| Low confidence | 8 | 5 | +0.64 [-0.71, +1.96] | +1.01 [-0.06, +2.16] |
| Small margin | 9 | 7 | +0.43 [-1.19, +1.90] | +0.96 [+0.00, +1.91] |
| High entropy | 13 | 4 | +1.92 [+0.51, +3.40] | +1.82 [+0.43, +3.36] |
| Predict first-card error | 5 | 2 | +0.64 [+0.00, +1.33] | +0.37 [-0.30, +1.01] |

## What if shoppers skip useful questions?

Skipping restored the original cards, order, photo state and filters on 466/466 eligible photos. Suppose the shopper chooses the intended type with probability p when it is offered. Otherwise they skip. Every question costs a full extra turn. These are expected utilities under the stated assumptions. Direct retrieval scores 0.8397. Break-even is the acceptance probability that matches direct retrieval.

| Policy | p = 0 | p = 0.5 | p = 0.75 | p = 1 | Break-even |
|---|---:|---:|---:|---:|---:|
| Low confidence | 0.8007 | 0.8253 | 0.8376 | 0.8499 | 79.3% |
| Small margin | 0.7991 | 0.8248 | 0.8376 | 0.8504 | 79.2% |
| High entropy | 0.8056 | 0.8237 | 0.8328 | 0.8419 | 94.1% |
| Predict first-card error | 0.8072 | 0.8317 | 0.8440 | 0.8563 | 66.3% |
| Predict recoverable error | 0.8045 | 0.8323 | 0.8462 | 0.8600 | 63.5% |
| Ask when eligible | 0.5908 | 0.6592 | 0.6934 | 0.7276 | Unreachable |

## Explicit recovery

Both agents receive the same correction naming the intended type and rejecting the first card's type. The control disables only feedback routing. Recovery requires retaining the image, the original constraint, the newly confirmed type and a nonempty, entirely relevant list. This measures instruction following, conditional on the shopper supplying the answer.

| Photos | N | Top 3 missed | Control recovered | Feedback recovered | First wrong | Control recovered | Feedback recovered |
|---|---:|---:|---:|---:|---:|---:|---:|
| Development | 890 | 105 | 32 | 105 | 184 | 56 | 184 |
| Earlier regression | 402 | 32 | 10 | 32 | 77 | 21 | 77 |
| New audit | 468 | 35 | 13 | 35 | 75 | 30 | 75 |

### Feedback without naming a type

In a separate three-turn replay on the new photos the shopper says only “Wrong category” or “品类不对”, then selects an offered answer or skips. The agent recovered **24/35** top-three misses and **64/75** wrong first cards. These cases overlap the explicit correction experiment and never enter the two-turn metrics.

## Questions and voluntary corrections

A non-questioned shopper who sees a wrong first item supplies an explicit correction with probability r. The table averages measured branches analytically. Each cell gives first-card success by turn two / mean user turns. The propensities are hypothetical. All offered correct answers are accepted here.

| Routing | Feedback | r = 0 | r = 0.25 | r = 0.5 | r = 1 |
|---|---|---:|---:|---:|---:|
| Direct | Control | 84.0% / 1.000 | 85.6% / 1.040 | 87.2% / 1.080 | 90.4% / 1.160 |
| Direct | Enabled | 84.0% / 1.000 | 88.0% / 1.040 | 92.0% / 1.080 | 100.0% / 1.160 |
| High entropy | Control | 87.6% / 1.137 | 88.7% / 1.163 | 89.7% / 1.190 | 91.9% / 1.244 |
| High entropy | Enabled | 87.6% / 1.137 | 90.3% / 1.163 | 92.9% / 1.190 | 98.3% / 1.244 |
| Predict recoverable error | Control | 89.5% / 1.141 | 90.5% / 1.163 | 91.6% / 1.185 | 93.6% / 1.229 |
| Predict recoverable error | Enabled | 89.5% / 1.141 | 91.7% / 1.163 | 93.9% / 1.185 | 98.3% / 1.229 |

## Equal question budgets

Offline replay ranks eligible requests by each score and asks the first K. Ties keep fixture order. The table shows **additional first-card successes** vs direct. This comparison uses the full batch to enforce equal budgets. The running app uses the thresholds above.

| Risk ranking | K = 23 | K = 47 | K = 64 | K = 70 | K = 94 | K = 140 | K = 234 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Low confidence | 7 | 16 | 20 | 21 | 28 | 37 | 54 |
| Small margin | 8 | 15 | 19 | 22 | 29 | 40 | 53 |
| High entropy | 5 | 12 | 17 | 17 | 22 | 34 | 53 |
| Logistic · confidence only | 7 | 16 | 20 | 21 | 28 | 37 | 54 |
| Logistic · visual scores | 8 | 15 | 20 | 20 | 27 | 38 | 54 |
| Add feasible share and list mix | 9 | 17 | 21 | 23 | 30 | 47 | 58 |
| Predict first-card error | 10 | 17 | 23 | 27 | 33 | 47 | 59 |
| Predict recoverable error | 8 | 16 | 26 | 28 | 36 | 47 | 57 |

![Question budgets and first-card success](clarification-frontier.svg)

## Development selection and calibration

Five folds hold out whole article types. Each training fold sets its own threshold. A potential gain means the direct first card was wrong and the target was offered. Only confidence, margin, entropy and the two full logistic policies compete for deployment. The other rows isolate feature contributions.

| Score | Development asks | Potential gains | Net after cost | Audit Brier | Audit ECE |
|---|---:|---:|---:|---:|---:|
| Low confidence | 184 | 49 | 3.00 | 0.1320 | 0.0804 |
| Small margin | 179 | 48 | 3.25 | — | — |
| High entropy | 178 | 51 | 6.50 | — | — |
| Logistic · confidence only | 184 | 49 | 3.00 | 0.1194 | 0.0422 |
| Logistic · visual scores | 182 | 47 | 1.50 | 0.1205 | 0.0382 |
| Add feasible share and list mix | 180 | 52 | 7.00 | 0.1076 | 0.0446 |
| Predict first-card error | 176 | 48 | 4.00 | 0.1047 | 0.0351 |
| Predict recoverable error | 176 | 50 | 6.00 | 0.1008 | 0.0435 |

Brier and 10-bin ECE measure first-card error, except the gain model which predicts the narrower recoverable error event and must be interpreted separately. Margin and entropy are ranking scores. Visual scores are confidence, margin and entropy. The last two full models also use feasible support, mixed output types and image-neighbor agreement.

Recorded observations for [development](clarification-dev.jsonl), [regression](clarification-test.jsonl) and [new audit](clarification-audit.jsonl).
