# Which filters should survive a category change?

Each of 24 histories has four endings, two languages and two final phrasings in each language. **Live** transfers fields from the active page to the first category. **Saved** uses only those fields from that category's own history. **Whole** reopens its complete search. **Switch** mentions both categories and requests a third one. The first three ask for identical follow-up actions. For 12 histories, Whole and Switch mention the same three types in the same order. The All four column requires success on every ending for the same history, language and phrasing.

| Policy | Complete | Live | Saved | Whole | Switch | All four |
| --- | --- | --- | --- | --- | --- | --- |
| Before saved searches | 17/384 | 17/96 | 0/96 | 0/96 | 0/96 | 0/96 |
| Earlier role model | 256/384 | 62/96 | 52/96 | 64/96 | 78/96 | 23/96 |
| Earlier heads with updated validator | 256/384 | 62/96 | 52/96 | 64/96 | 78/96 | 23/96 |
| Full service | 308/384 | 75/96 | 79/96 | 75/96 | 79/96 | 44/96 |
| No history in the final model call | 224/384 | 27/96 | 53/96 | 69/96 | 75/96 | 14/96 |
| Recent state only on the final turn | 149/384 | 70/96 | 0/96 | 0/96 | 79/96 | 0/96 |

Each session starts empty. Every turn must pass, including tool order, exact filters, selected products, references and any price bounds. There is no partial credit for a correct ending after a wrong turn. The full service and both input controls share the same Qwen model and ranker.

| Policy | 3 turns | 6 turns | 12 turns | 16 turns | EN | ZH |
| --- | --- | --- | --- | --- | --- | --- |
| Before saved searches | 5/96 | 4/96 | 6/96 | 2/96 | 9/192 | 8/192 |
| Earlier role model | 63/96 | 64/96 | 65/96 | 64/96 | 114/192 | 142/192 |
| Earlier heads with updated validator | 63/96 | 64/96 | 65/96 | 64/96 | 114/192 | 142/192 |
| Full service | 76/96 | 75/96 | 78/96 | 79/96 | 141/192 | 167/192 |
| No history in the final model call | 52/96 | 53/96 | 61/96 | 58/96 | 107/192 | 117/192 |
| Recent state only on the final turn | 35/96 | 35/96 | 39/96 | 40/96 | 67/192 | 82/192 |

## Where errors start

Earlier misses and final misses partition the failures. Same setup keeps only sessions with a correct prefix and identical visible responses in both the earlier and full services. The last three columns count only live and saved requests, grouped by transferred fields.

| Policy | Earlier misses | Final misses | Same setup | Price | Color | Price and stock |
| --- | --- | --- | --- | --- | --- | --- |
| Before saved searches | 104 | 263 | — | 8/96 | 6/64 | 3/32 |
| Earlier role model | 8 | 120 | 256/376 | 53/96 | 40/64 | 21/32 |
| Earlier heads with updated validator | 8 | 120 | — | 53/96 | 40/64 | 21/32 |
| Full service | 8 | 68 | 308/376 | 77/96 | 51/64 | 26/32 |
| No history in the final model call | 8 | 152 | — | 26/96 | 32/64 | 22/32 |
| Recent state only on the final turn | 8 | 227 | — | 34/96 | 23/64 | 13/32 |

## Paired changes

Each row compares the full service with the named alternative. The 95% bootstrap interval resamples the 24 histories with all 16 linked sessions. It describes variation across these authored histories.

| Baseline | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- |
| Before saved searches | 292 | 1 | +75.8 | +71.1 to +79.9 |
| Earlier role model | 62 | 10 | +13.5 | +9.6 to +17.7 |
| Earlier heads with updated validator | 62 | 10 | +13.5 | +9.6 to +17.7 |
| No history in the final model call | 91 | 7 | +21.9 | +16.4 to +27.9 |
| Recent state only on the final turn | 160 | 1 | +41.4 | +38.5 to +44.3 |

The earlier-heads control changes the validator while retaining the earlier Qwen readout. The no-history control hides state only from Qwen on the last turn. Recent state only removes saved searches, the initial criterion, opening comparison and prior choice group from both planning and execution on that turn. These effects overlap.

## Calls and price checks

Forward hooks count calls. A turn is outside the bound when any displayed product violates a requested price range, including inherited ranges.

| Policy | Correct turns | Qwen turns | Calls | Fallback | Outside bounds |
| --- | --- | --- | --- | --- | --- |
| Before saved searches | 2770/3552 | 3422/3552 | 3422 | 0 | 19/3392 |
| Earlier role model | 3410/3552 | 3550/3552 | 3550 | 0 | 14/3392 |
| Earlier heads with updated validator | 3410/3552 | 3550/3552 | 3550 | 0 | 14/3392 |
| Full service | 3463/3552 | 3550/3552 | 3550 | 0 | 5/3392 |
| No history in the final model call | 3377/3552 | 3550/3552 | 3550 | 0 | 9/3392 |
| Recent state only on the final turn | 3304/3552 | 3550/3552 | 3550 | 0 | 5/3392 |

## Scope

We froze the service and grading code before writing the [tasks](../../filter_tasks.jsonl), then sealed 780 distinct requests before inference. We checked against 172,855 training and earlier forms after punctuation and number normalization. In 14/24 histories, the shopper also requests an operation after the search. The initial and active types are outside the 18 target categories used for the additional role training. The base model and catalog already know these categories. This is a synthetic test of new combinations and wording in one catalog. It cannot establish production performance or a causal effect of length.

See the [frozen inputs](protocol.json), [failure log](misses.md) and [prior replays](regression.md).
