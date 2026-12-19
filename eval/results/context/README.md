# First evaluation of multi-turn shopping plans

[Scores and every first error](scores.md) · [Earlier requests](regression.md) · [Next evaluation](../followup/README.md) · [Planner design](../../../docs/model-policy.md)

This was the first test of a planner that receives structured session state and can compose search, comparison, choice and details. The [protocol](protocol.json) records the policy and checkpoint hashes before the [requests](../../context_tasks.jsonl) were written, then the requests before inference.

## What changed on the same requests

Each of 104 shopping goals has four forms. The shopper ends with a direct or conversational request in English or Chinese. An episode passes only when every turn passes. A paired history passes when both episodes with the same ending succeed.

| Measure | Original model-led policy | First context policy |
| --- | ---: | ---: |
| Eight regular request families | 108/256 | 159/256 |
| All sessions with more than one turn | 73/296 | 171/296 |
| Both histories correct | 7/48 | 22/48 |
| Three or more tools on the last turn | 0/64 | 33/64 |
| Full sample | 132/416 | 247/416 |

The eight regular families are the closest comparison to the [previous 192 sessions](../transfer/final/scores.md). The two additional challenges increase the share of tasks the earlier version could not express. Results on earlier requests are reported separately.

## Did the policy use history?

Using the old adapter on the new executor completed 139/416 sessions. Removing the history from only the new model's final input reduced completion from 247/416 to 174/416, including a decrease from 22/48 to 4/48 on paired histories. Keeping a coarse scene label recovered 233/416 and 17/48. The executor always retained the actual search state and shopper request. This control measures information available to the learned policy.

The new planner ran Qwen on 895 of 912 text turns. A successful sequence of tool names still failed if it chose the wrong candidate or described a different item. Among 64 long programs, 35 had the right final tool sequence and 33 passed end to end.

## Why there was another round

The first context policy returned an out-of-range card on 5 of 680 turns with annotated price limits. It also confused requests to keep a criterion with explicit instructions to switch. These failures informed the next development round. The [follow-up](../followup/README.md) evaluates a revised model on separate requests and retains this sample for regression.

Use `make verify-context` to regrade all six archives. `make eval-context` runs the current build on the first sample. To compare releases on the second sample, `make eval-followup` restores this version from its [source delta](versions/context.patch) and [checkpoint](versions/context_policy.npz) in a temporary directory.
