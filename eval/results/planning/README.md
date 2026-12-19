# Third evaluation of multi-turn shopping plans

[All scores and failures](scores.md) · [New decision combinations](combinations.md) · [Text intervention](ablation.md) · [Earlier requests](regression.md) · [Next evaluation](../handoff/README.md)

The third policy added four learned attention heads over intermediate Qwen token features. The model encodes each message once and combines the result with 68 features of the search session. Training on 70,865 generated examples included interruptions, changes of criterion and optional steps around a choice. The [protocol](protocol.json) records separate freeze times for the model and the [test requests](../../planning_tasks.jsonl).

## Same 416 sessions across versions

| Measure | Original model-led policy | Second context policy | Third context policy |
| --- | ---: | ---: | ---: |
| All sessions | 100/416 | 223/416 | 273/416 |
| Eight regular families | 85/256 | 141/256 | 163/256 |
| Multiple turns | 50/296 | 145/296 | 189/296 |
| Both histories correct | 5/48 | 19/48 | 28/48 |
| At least two tools on the last turn | 11/120 | 69/120 | 89/120 |
| At least three tools on the last turn | 0/64 | 35/64 | 49/64 |
| Four tools on the last turn | 0/16 | 5/16 | 11/16 |
| All four forms of a shopping goal | 7/104 | 19/104 | 31/104 |

The third version gained 12.0 percentage points over the second on this sample, with a 95% paired bootstrap interval of +7.5 to +16.7 points. For multiple turns alone the gain was 14.9 points (+9.1 to +20.8). Training materials and older evaluation results informed the development. The 158/192 replay of the original 77/192 sample is a regression result.

The [combination analysis](combinations.md) compares the expected steps against 480 prior bilingual evaluation goals. For the 48 goals with a new combination of actions and references, the third model completed 131/192 sessions. For the smaller subset with a new sequence of tools it completed 35/40. The same product catalog and action vocabulary were available throughout.

## Evidence that the learned policy matters

- Holding the third executor fixed and using the second adapter produced 238/416. The third adapter gained 8.4 points (+4.5 to +12.5).
- With the real session kept in the service, removing history from just the final model input lowered multi-turn completion to 112/296. A coarse scene label recovered 156/296. Both-history success was 9/48 with no history, 17/48 with a scene label and 28/48 with the full state.
- A separate [text intervention](ablation.md) hid only the final shopper message inside the Qwen prompt. The original slot features and validation remained intact. Completion dropped from 273/416 to 50/416 overall and from 89/120 to 4/120 on multi-tool requests.
- In `g-323` and `g-327` the last message was “之前指的商品有误，应该是本页第一件。” The preceding request for a nonexistent seventh item asked for details in one case and cheaper alternatives in the other. The system opened the first result in the first session and searched below its price in the second.
- In `g-393`, the shopper asked to turn the page, compare scarves 3 and 1, select by rating and describe the winner. The last two tools both used scarf 3 on the new page.

The hook counted 899 actual Qwen forwards on 908 text requests, with no planner failures or fallbacks. Another 28 turns uploaded photos. Some runs shared CPU with offline development, so their timings are descriptive.

## Why another round was necessary

The model completed 156/208 direct sessions and 117/208 conversational ones. Only 15/32 reference sessions passed, including failures in earlier searches. The service sometimes mistook multiple mentions of one product type for a bundle. When a shopper supplied a supported budget after an unsupported currency, a deferred comparison or inspection could be lost.

One of 636 turns annotated with price bounds displayed an out-of-range product. In `g-173` the phrase “omit dresses cheaper than $49” became a request for dresses below $49. The earlier snapshots made the same error. The [next study](../handoff/README.md) tests a later version on fresh requests.
