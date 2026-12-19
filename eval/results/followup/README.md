# Second evaluation of multi-turn shopping plans

[Full scores and failures](scores.md) · [Regression](regression.md) · [First sample](../context/README.md) · [Latest study](../continuity/README.md)

The [first study](../context/scores.md) exposed mistakes in resuming an earlier decision and handling negated prices. This version introduced explicit predictions for reusing or switching a criterion and additional training contrasts for composed steps. It used 60,905 synthetic bilingual training rows. Its [protocol](protocol.json) records the model freeze, followed by a second freeze for the [new requests](../../followup_tasks.jsonl).

## Same requests across releases

| Measure | Original model-led policy | First context policy | Second context policy |
| --- | ---: | ---: | ---: |
| Eight regular families | 93/256 | 138/256 | 147/256 |
| All multi-turn sessions | 58/296 | 135/296 | 162/296 |
| Both histories correct | 3/48 | 19/48 | 29/48 |
| At least three tools in the final request | 0/64 | 30/64 | 35/64 |
| Full sample | 108/416 | 209/416 | 241/416 |
| Goals completed in all four forms | 9/104 | 19/104 | 23/104 |

The original model-led policy scored 77/192 on a different sample. On these new requests the second policy gained 21.1 percentage points over that release in the eight regular families. A paired bootstrap over 64 shopping goals gave a 95% interval of +13.7 to +28.5 points. Relative to the first context policy, the change in those families was +3.5 points with an interval of −1.6 to +8.6. The most consistent improvement in the second round was on history contrasts.

## What the controls show

The earlier adapter with the second executor passed 136/416. Keeping the executor unchanged and removing the history from the second model's last prediction cut its result from 241 to 179 sessions. Keeping only the scene label recovered 219. Correct pairs fell from 29/48 to 12/48 without history, and reached 20/48 with only the label. Forming a correct pair requires both histories to work from the beginning.

For example, sessions `g-257` and `g-261` both ended with “Apply the previous criterion to wallets 2 and 3 now.” After a detour to ask about stitching, the first session selected #2 for price and the second selected #3 for rating. The ledger records the order of the candidates, criterion and choice separately.

Qwen ran on 895/908 text turns with zero planner fallbacks. Another 28 turns were direct photo uploads. The CPU timings in the report include runs with concurrent offline feature extraction, so avoid comparing latency across these arms.

## What still failed

- On the regular families the second policy completed 87/128 direct sessions and 60/128 conversational sessions. It passed only 8/32 reference sessions. The first wrong step sometimes came from the initial category or an extra inferred filter.
- Two of 696 turns with annotated price bounds displayed an out-of-range card. Sessions `g-298` and `g-302` shared the phrase “top to bottom.” A false category change from leggings to tops dropped the previous price bound.
- For long programs, 40/64 had the requested final tool order and 35/64 passed every check. The older service could not express some of the required sequences.

The [regression table](regression.md) includes the first sample and earlier requests. Its raw files live in `regression/` to keep the reverse comparison separate. In particular, `first-context.jsonl.gz` is the first model on the second sample, and `regression/first-context.jsonl.gz` is the second model on the first sample. The stored requests and catalog are synthetic, with familiar products. See the [latest study](../continuity/README.md) for a separate test after further development.
