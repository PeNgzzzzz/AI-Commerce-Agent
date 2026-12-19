# Which price should apply after a revision?

This separate stress test uses 12 pairs of products and 13 turns. The shopper revises the price of A, browses three other categories and gives B a different ceiling. A is now the oldest saved search. The last request asks for A with only the current ceiling or only its own revised ceiling. Neither request keeps the stock filter.

We swap the two ceilings between histories and keep the final request unchanged. The smaller limit excludes at least one product that the larger limit admits. All four requires both sources at both price assignments, with every earlier step correct, in one language and style. Outside counts protected turns that returned an item above the requested limit.

| Policy | All | Current | Revised | All four | Outside |
| --- | --- | --- | --- | --- | --- |
| tenth-context | 88/192 | 40/96 | 48/96 | 17/48 | 13/768 |
| context | 98/192 | 48/96 | 50/96 | 21/48 | 8/768 |
| recent-only | 40/192 | 40/96 | 0/96 | 0/48 | 1/768 |

Earlier failures count sessions that failed before the source request. Final filters are scored only after a completely correct setup. Every other completion metric includes earlier failures.

| Policy | Earlier failures | Final filters | Qwen turns | Calls | Fallback |
| --- | --- | --- | --- | --- | --- |
| tenth-context | 64 | 88/128 | 2488/2496 | 2488 | 0 |
| context | 64 | 98/128 | 2488/2496 | 2488 | 0 |
| recent-only | 64 | 40/128 | 2488/2496 | 2488 | 0 |

| Compared with | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- |
| tenth-context | 10 | 0 | +5.2 | +1.0 to +10.4 |
| recent-only | 60 | 2 | +30.2 | +20.8 to +40.6 |

We reserved the pairs and froze scoring before writing the [scripts](../../../revised_budgets.jsonl). The pairs share no categories with one another. The pairings differ from the two earlier filter-source tests. The catalog is familiar and other training examples can contain the same products. All 192 sessions use fresh wording and all final requests passed entity masking. The intervals resample the 12 pairs, so they can be wide. Results are separate from the [three-category test](../README.md).

[First error in each incomplete session](misses.md)
