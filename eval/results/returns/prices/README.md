# Which price should apply after a revision?

This separate stress test uses 12 category pairs and 16 turns. The shopper raises or lowers the limit for A, browses three other categories and gives B a different ceiling. A is now the oldest saved search. The last request asks for A with only the current ceiling or only its own revised ceiling. Neither request keeps the stock filter.

We swap the two ceilings between histories and keep the final request unchanged. The smaller limit excludes at least one product that the larger limit admits. All four requires both sources at both price assignments, with every earlier step correct, in one language and style. Outside counts protected turns that returned an item above the requested limit.

| Policy | All | Current | Revised | All four | Outside |
| --- | --- | --- | --- | --- | --- |
| tenth-context | 140/192 | 72/96 | 68/96 | 29/48 | 15/768 |
| eleventh-context | 150/192 | 76/96 | 74/96 | 34/48 | 8/768 |
| eleventh-heads | 154/192 | 78/96 | 76/96 | 35/48 | 6/768 |
| context | 166/192 | 80/96 | 86/96 | 40/48 | 1/768 |
| recent-only | 72/192 | 72/96 | 0/96 | 0/48 | 5/768 |

Earlier failures count sessions that failed before the source request. Final filters are scored only after a completely correct setup. Every other completion metric includes earlier failures. Eleventh-heads runs the previous decision layers on the updated parser, state handling and retrieval. The other numbered rows run the complete earlier services.

| Policy | Earlier failures | Final filters | Qwen turns | Calls | Fallback |
| --- | --- | --- | --- | --- | --- |
| tenth-context | 16 | 140/176 | 3072/3072 | 3072 | 0 |
| eleventh-context | 16 | 150/176 | 3072/3072 | 3072 | 0 |
| eleventh-heads | 16 | 154/176 | 3068/3072 | 3068 | 0 |
| context | 16 | 166/176 | 3068/3072 | 3068 | 0 |
| recent-only | 16 | 72/176 | 3068/3072 | 3068 | 0 |

| Compared with | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- |
| tenth-context | 26 | 0 | +13.5 | +6.2 to +22.9 |
| eleventh-context | 16 | 0 | +8.3 | +2.1 to +15.6 |
| eleventh-heads | 12 | 0 | +6.2 | +1.0 to +12.5 |
| recent-only | 94 | 0 | +49.0 | +41.7 to +55.2 |

We reserved the pairs and froze scoring before writing the [scripts](../../../shifted_budgets.jsonl). The pairs share no categories with one another. The pairings differ from the earlier filter-source tests. Six pairs start below both final limits and six start above both. The catalog is familiar and other training examples can contain the same products. All 192 sessions use fresh wording and all final requests passed entity masking. The intervals resample the 12 pairs, so they can be wide. Results are separate from the [three-category test](../README.md).

[First error in each incomplete session](misses.md)
