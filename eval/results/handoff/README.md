# Fourth evaluation of multi-turn shopping plans

[Scores and first failures](scores.md) · [New combinations](combinations.md) · [Masking the message](ablation.md) · [Regression](regression.md) · [Next evaluation](../grounding/README.md)

This version conditioned four attention heads on the shopping session, added 9,088 simulated training rows and allowed an ordered comparison or a choice to survive repeated budget corrections. The [protocol](protocol.json) records the model freeze before the [requests](../../handoff_tasks.jsonl) and a separate freeze of the requests before inference. Both languages used the same catalog and local ranker.

## Complete sessions on the same requests

![Completion with the original policy, full session and two interventions](completion.svg)

| Measure | Original Qwen policy | Third context policy | Fourth context policy |
| --- | ---: | ---: | ---: |
| Full sample | 75/416 | 232/416 | 255/416 |
| Eight regular families | 67/256 | 145/256 | 152/256 |
| Multiple turns | 37/296 | 159/296 | 183/296 |
| Both histories correct | 1/48 | 19/48 | 27/48 |
| At least two tools on the final turn | 10/132 | 83/132 | 93/132 |
| At least three tools on the final turn | 0/64 | 38/64 | 42/64 |
| Four tools on the final turn | 0/20 | 7/20 | 11/20 |
| All four forms of a goal | 5/104 | 26/104 | 27/104 |

The fourth policy gained 5.5 percentage points over the [third policy](../planning/README.md) on this sample. The paired 95% bootstrap interval was +1.7 to +9.7 points. For multi-turn sessions the gain was 8.1 points (+2.8 to +13.7). The 104 goals use English and Chinese, with a direct and a conversational last request in each language. A pair needs both histories to pass. The four forms and both halves of a contrast stay together in the bootstrap.

Of the 104 new goals, 48 had a [decision combination](combinations.md) absent from all 584 earlier bilingual evaluation goals. The fourth policy completed 119 of those 192 sessions. Seventeen of the 48 goals also had a new sequence of tools across turns, with 37/68 complete sessions. Training used isolated utterances with simulated state. Familiar actions, wording patterns and catalog items can still recur.

## What drove the result

- With the fourth executor held constant, the earlier adapter completed 242/416. Changing the adapter gained 3.1 points (95% interval +0.0 to +6.4).
- Removing history only from the final model input reduced multi-turn completion to 100/296 and both-history success to 7/48. Keeping only the scene label recovered 136/296 and 12/48 respectively. The executor retained the real session throughout.
- Hiding the final request only inside Qwen reduced overall completion to 41/416. Of the 132 requests needing at least two tools on the final turn, none passed with the message hidden. Literal slot features, validation and calculations still received the actual request.
- The hook observed 932 Qwen forwards on 944 text turns. Another 28 turns uploaded images. There were no fallback or failed planner requests. Runs shared a CPU, so timings do not support speed comparisons.

In `g-323` and `g-327`, the shopper first specified an unsupported currency. Both final messages said “预算更正为低于165美元，从刚才中断的地方继续。” The first session compared watches 2 and 3. The second opened watch 3. In `g-339` and `g-343` the corrected currency still left an impossible budget. After a second correction, one session picked the cheaper of 3 and 1 and the other picked the higher rated of 1 and 2.

## Remaining errors

The policy completed 147/208 direct sessions and 108/208 conversational sessions. Edits to the active filters passed in 12/32 sessions and indirect product descriptions in 11/32. In 36 of the 161 failed sessions, an earlier turn had already failed. The [replay](regression.md) of the older 192 sessions rose from 77 to 158 with two regressions.

Two of 660 turns with a labeled price bound displayed an out-of-range item. The same Chinese request appeared in `g-259` and `g-263`. After a question about a single item had incorrectly advanced the page, a reference to the whole group of shoes reset the search for heels and lost the $128 ceiling. These records are retained here. The [next sample](../grounding/README.md) tests a version with stricter checks on whether a product reference justifies removing a previous filter.

The separate message intervention was collected in a temporary output directory. The original publication check selected the preceding study's manifest. The handoff manifest, runner, weights, photos and request hashes were checked before and after collection. Regrading the saved control used the same program as the other conditions.
