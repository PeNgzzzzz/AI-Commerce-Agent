# Shopping bundles · constrained ranking and replanning

24 shopping lists × 16 conditions give 384 initial requests. Every feasible starting point supplies one edit (347 more requests). Exhaustive enumeration checks all 731 tasks. 48 initial cases also have an independent mixed integer solve. Prices, availability and shopper preferences are simulated.

![Budget feasibility and maximum model score by strategy](bundles.svg)

## Can a shortlist support a shared budget?

Guarded LambdaMART ranks all 725 in-stock products by type. Across 2,701 unordered pairs of distinct types, count those with at least one affordable combination after truncation. This sweep has no locks or shared color restrictions.

| Cap | Top 1 each | Top 3 | Top 5 | Full / top 3 plus cheapest |
|---|---:|---:|---:|---:|
| $120 | 546 | 1,419 | 1,742 | 1,904 |
| $150 | 1,713 | 2,187 | 2,284 | 2,357 |
| $180 | 2,372 | 2,530 | 2,614 | 2,638 |

The cheapest option of each type suffices for this feasibility test. This guarantee breaks when colors must agree or brands must be different. The next experiment includes both conditions.

## Initial recommendations

| Policy | Solved / feasible | Rejected / impossible | Max score / feasible | Preference match | Usage agreement | Mean gap | Excess changes | p95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A · Independent top 1 | 79/347 | 37/37 | 5/347 | 15.2% | 72.6% | 301.23 | — | 0.013 |
| B · Greedy remaining budget | 159/347 | 37/37 | 18/347 | 16.9% | 74.2% | 271.02 | — | 0.005 |
| C · Top 3 plus cheapest | 331/347 | 37/37 | 76/347 | 17.4% | 72.4% | 203.09 | — | 0.091 |
| D · Full additive DP | 347/347 | 37/37 | 88/347 | 17.0% | 72.6% | 198.10 | — | 2.011 |
| E · DP with preferences | 347/347 | 37/37 | 310/347 | 61.4% | 71.7% | 1.26 | — | 1.871 |
| F · Pairwise exact search | 347/347 | 37/37 | 347/347 | 61.4% | 74.8% | 0.00 | — | 0.529 |
| Beam · width 8 | 258/347 | 37/37 | 242/347 | 73.4% | 72.5% | 4.40 | — | 0.457 |
| Beam · width 8 + budget reserve | 346/347 | 37/37 | 343/347 | 61.4% | 74.7% | 0.72 | — | 0.406 |

## Replanning from the same prior selection

All policies start from F’s original display. Edits tighten the cap, replace one SKU, lock another SKU before replacement, or change an item's color. G first minimizes changes to untouched items. It maximizes F's score only among these minimum-change plans.

| Policy | Solved / feasible | Rejected / impossible | Max score / feasible | Preference match | Usage agreement | Mean gap | Excess changes | p95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A · Independent top 1 | 76/261 | 86/86 | 17/261 | 19.1% | 82.9% | 198.38 | 1.079 | 0.012 |
| B · Greedy remaining budget | 132/261 | 86/86 | 35/261 | 19.4% | 76.9% | 176.37 | 1.015 | 0.005 |
| C · Top 3 plus cheapest | 247/261 | 86/86 | 71/261 | 19.2% | 75.6% | 149.31 | 0.903 | 0.072 |
| D · Full additive DP | 261/261 | 86/86 | 89/261 | 19.2% | 74.9% | 145.94 | 0.889 | 1.065 |
| E · DP with preferences | 261/261 | 86/86 | 228/261 | 50.6% | 71.5% | 1.93 | 0.138 | 1.032 |
| F · Pairwise exact search | 261/261 | 86/86 | 261/261 | 50.6% | 75.7% | 0.00 | 0.115 | 0.410 |
| G · Preserve untouched items | 261/261 | 86/86 | 232/261 | 49.0% | 76.6% | 7.28 | 0.000 | 0.169 |
| Beam · width 8 | 198/261 | 86/86 | 185/261 | 57.2% | 73.1% | 3.62 | 0.131 | 0.380 |
| Beam · width 8 + budget reserve | 261/261 | 86/86 | 255/261 | 50.5% | 75.6% | 0.62 | 0.130 | 0.315 |

## Cost of retaining untouched items

| Edit | Solved by F and G | Require another change | F makes excess changes | G makes excess changes | G mean score cost |
|---|---:|---:|---:|---:|---:|
| swap | 73 | 15 | 10 | 0 | 4.96 |
| lock_swap | 66 | 5 | 6 | 0 | 6.56 |
| color | 57 | 23 | 9 | 0 | 9.33 |
| limit | 65 | 65 | 5 | 0 | 8.83 |
| all | 261 | 108 | 30 | 0 | 7.28 |

### Paired differences

Differences and 95% intervals use the same feasible requests and 2,000 bootstrap draws over whole list templates. Templates can share products. These descriptive intervals condition on this catalog and task generator.

- D − C · feasibility · +0.0461 [+0.0229, +0.0737]
- Budget reserve − plain beam · feasibility · +0.2536 [+0.1785, +0.3284]
- F − beam with budget reserve · feasibility · +0.0029 [+0.0000, +0.0087]
- E − D · preference fraction · +0.4443 [+0.4053, +0.4854]
- F − E · usage agreement · +0.0307 [+0.0161, +0.0473]
- F − E · preference fraction · +0.0000 [+0.0000, +0.0000]
- G − F · fraction with excess changes · -0.1149 [-0.1565, -0.0760]
- G − F · utility points lost · +7.2835 [+4.4400, +10.0223]

## Reading the results

- All 4,172 returned sets pass the complete item, stock, budget, lock and relationship checks. Infeasible suggestions are withheld. A failed shortlist on a feasible case counts as a miss.
- Max score counts how often a policy reaches F’s optimum among all feasible requests. Preference, usage, gap and excess changes average over returned sets only. Use D, E, F and G for comparisons with identical coverage. G is identical to F at the first turn.
- Both beams rank by F’s score and retain up to eight prefixes. Budget reserve prunes a prefix if the remaining budget cannot buy even the cheapest product from each remaining type.
- Gap is the point difference from the maximum coordinated score at the same budget. Excess changes subtract the fewest possible changes to untouched slots, including changes forced by the cap.
- Preference match measures explicit simulated saved colors and brands. Usage agreement counts pairs that share the catalog source's usage label. Both overlap with ranking features or their proxies. Neither measures human taste. Exactness on an authored objective does not establish shopper satisfaction.
- Timing is the 95th percentile over per-case medians of three interleaved solver calls, in milliseconds. Candidate retrieval, goal parsing, preference features, minimum-cost diagnosis, HTTP and UI time are excluded.

[Protocol and examples](../../docs/bundles.md) · [Orders, choices and timing observations](bundles.jsonl)
