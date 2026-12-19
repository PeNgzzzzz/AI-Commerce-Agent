# Do model decisions transfer to new shopping requests?

This is the original model-led baseline. See the [multi-turn evaluation](../continuity/README.md) for the latest comparison on new requests.

[Final scores and errors](final/scores.md) · [Input ablation](final/ablation.md) · [Original 245 turns](final/scripts/scores.md) · [Regression history](checked/scores.md) · [How the policy works](../../../docs/model-policy.md)

On the final set of **48 previously unused shopping goals**, a policy trained on frozen Qwen3-0.6B representations completed **77 of 192 sessions (40.1%)**. The previous selective planner completed **37 (19.3%)** and rules on the same new backend completed **45 (23.4%)**. The model improved the handling of conversational requests and implicit categories. Most complete sessions still failed. The catalog is familiar and all requests are synthetic.

## What changed in a decision

The previous planner usually chose an action locally and sometimes requested a category proposal. The new planner predicts the action, whether to reuse or edit the list, the candidate group, the criterion, a product type, a filtering strategy and possible recovery questions. The service checks the [plan](../../../backend/policy.py), binds prices and references against real data and [executes](../../../backend/plan_execution.py) it. Selecting by price or rating uses exact catalog arithmetic. Permission to remove a restriction must come from the shopper.

One example shows both a gain and a weakness. In [sessions g-015 and g-016](final/qwen.jsonl), the shopper first asked for blue jeans in stock below $93. The model picked the cheapest pair from all three, item #3 at $72. The next request changed both the group and the criterion.

| Final wording | Planned group | Result |
|---|---|---|
| 改一下，第二、第三条之间按评分高低选出更高的那条。 | #2 and #3 | Both scored 4.1. Item #2 won by the requested order. |
| 这一回不冲着省钱了，看最初排在后面的两条，顾客给哪条打的分更好？ | #1 and #2 | The model recognized the new priority but used the first two items. Item #1 was outside the requested group. |

Session g-100 kept the uploaded image, black color and $92 exclusive ceiling through a correction to messenger bags. Session g-121 asked about an already clear price floor. Session g-172 interpreted a description of suspenders as jackets. The [error table](final/scores.md#first-failure-of-each-missed-qwen-session) lists the first missed check for every failed session.

## Final paired comparison

Each goal has four forms. The English and Chinese setups are fixed within a language. Only the last request changes between direct and conversational phrasing. Sessions start empty. **Every turn must pass**, including the requested actions, product facts, hard filters, state, pending questions, positions and the winner. An extra question or a different tool sequence can fail an otherwise useful response. The evaluator uses the actual ranked list for each planner and checks returned prices against the catalog independently.

| Policy | Complete | Direct | Conversational | Final choice | Text turns using model | Median text latency |
|---|---:|---:|---:|---:|---:|---:|
| [Previous selective](final/original-selective.jsonl) | 37/192 | 29/96 | 8/96 | 9/44 | 14/340 | 21.7 ms |
| [Rules on final backend](final/rules.jsonl) | 45/192 | 35/96 | 10/96 | 9/44 | 0/340 | 22.1 ms |
| [Selective on final backend](final/selective.jsonl) | 47/192 | 35/96 | 12/96 | 9/44 | 16/340 | 22.3 ms |
| [Qwen with initial heads](final/initial-heads/qwen.jsonl) | 78/192 | 49/96 | 29/96 | 15/44 | 336/340 | 161.8 ms |
| [Qwen with expanded heads](final/qwen.jsonl) | **77/192** | 48/96 | 29/96 | 16/44 | 336/340 | 165.3 ms |

The final policy gained 47 and lost 7 sessions against the previous implementation. The net improvement was **20.8 percentage points**, with a paired 95% interval of **+12.5 to +29.7**. Against rules sharing the same final code, the gain was **16.7 points** with an interval of **+8.3 to +25.5**. These intervals use 10,000 bootstrap draws over the 48 goals. They describe variation within these authored scenarios. They cannot estimate production performance.

The expanded heads use 12,755 examples. Holding all execution code constant and substituting the earlier 9,447-example heads changed 9 outcomes. The expanded heads gained 4 and lost 5, a difference of **−0.5 points** with an interval of **−3.1 to +2.1**. The new training addressed a photo correction and a topic switch in browser testing. There is no evidence of an overall accuracy gain from the extra examples alone.

- **Model use.** A [forward hook](../../transfer.py) recorded 336 Qwen passes on 340 text requests. The remaining four handled consent or refusal locally. There were 24 direct image uploads. No model request fell back to rules. Selective calls measure autoregressive generation requests. Local decision calls measure one forward through the transformer with supervised prediction heads. Timings are descriptive on one CPU host, excluding model load.
- **Dependence on input.** In the [paired ablation](final/ablation.md), hiding only the last message from Qwen reduced completed sessions to **11/192** and choices to **0/44**. The executor still had the original words. Resetting only the encoder's session label yielded **75/192**, with a small and uncertain difference. The execution layer still had the true state in both experiments.
- **Limits.** Only **6/48** goals passed all four forms. Compound requests passed **7/24** and explicit choices passed **16/44**. Of 264 turns with a protected amount, **228** retained an equal or stricter bound in state. No returned card violated a protected bound in this sample. Clarifying instead of showing cards can avoid a violation while failing the task.
- **Familiar scripts.** The [earlier 105 dialogues](final/scripts/scores.md) went from 105 to 103 complete. The original system made three requests in 245 turns. The new system used Qwen on 219 of 234 text turns. Eleven uploads and 15 local control turns account for the remainder. The two regressions inferred gloves for a cold-weather neck covering and casual shoes for wrist jewelry.

## How the study evolved

Each row records the first run for that set. A–E informed development of the release, so **F is the held-out result for the shipped code**. All comparisons keep the same frozen Qwen backbone, CLIP, guarded LambdaMART and catalog. The pre-refactor snapshot and training, serving and task digests are in the individual protocols. Earlier scores remain available even when a later revision fixes a failure.

| Round and input | Change before writing the requests | Previous selective | Same-version rules | Same-version selective | Qwen | Out-of-range turns |
|---|---|---:|---:|---:|---:|---:|
| [A](scores.md) · [64 goals](../../transfer_tasks.jsonl) | First model-led planner | 69/256 | 69/256 | 70/256 | 143/256 | 4/136 |
| [B](audit/scores.md) · [32 goals](../../transfer_audit_tasks.jsonl) | Validate monetary operators | 28/128 | 31/128 | 31/128 | 73/128 | 3/136 |
| [C](release/scores.md) · [32 goals](../../transfer_release_tasks.jsonl) | Validate excluded price intervals | 31/128 | 33/128 | 36/128 | 61/128 | 6/136 |
| [D](confirm/scores.md) · [32 goals](../../transfer_confirm_tasks.jsonl) | Ask about unresolved price scope | 25/128 | 31/128 | 32/128 | 58/128 | 2/136 |
| [E](guard/scores.md) · [16 targeted goals](../../transfer_guard_tasks.jsonl) | Separate attribute and price exclusions | 12/64 | 23/64 | 23/64 | 27/64 | 2/104 |
| [F](final/scores.md) · [48 goals](../../transfer_final_tasks.jsonl) | Extend training, validate pending budgets and explicit feedback | 37/192 | 45/192 | 47/192 | 77/192 | 0/264 |

In A, running the older generative planner on every eligible turn with local recovery completed 71/256 sessions in 566 calls, with 231 recoveries. [B's diagnostic](audit/ablation.md) measured 73/128 complete with the original heads and 15/128 without the last message. In C, one photo-similarity label assumes an empty category filter while the implementation can record the anchor category. Rechecking the label with the anchor category left all four totals unchanged. No recorded labels were changed after inference.

Replaying A–E on F produced **363/704** completed sessions and **0/648** protected turns returning out-of-range cards, with stored bounds preserved on **571/648**. All five are now regression data. [The replay table](checked/scores.md) retains cases that improved and cases that regressed. Do not pool these replays with F to estimate generalization.

## Scope and reproduction

The [final protocol](final/protocol.json) records separate times for the code freeze and the task freeze before the first prediction. The [validator](../../transfer_protocol.py) checks catalog feasibility and references without querying the planner. It compares normalized text against the training examples, prior evaluations and generated price checks. It also masks digits to reject changes of amount alone. The [follow-up validator](../../transfer_report.py) checks previous rounds, including photo IDs. Six catalog photos were unused in those dialogue sets. The images were already indexed. Category, author and paraphrase overlap remain possible. Prices, ratings and stock are simulated. No paid provider or real customer traffic was used.

From the project root with core dependencies installed, re-score the observations and restore the archived source versions in temporary directories.

```bash
make verify-transfer
make check-transfer-versions
```

After the [local dataset, CLIP and ranker setup](../../../README.md#train-and-run-the-learned-ranker), run the model or reproduce one archived arm.

```bash
make download-planner
make test-policy
make eval-transfer-version TRANSFER_SUITE=final TRANSFER_ARM=original-selective
make eval-transfer-version TRANSFER_SUITE=final TRANSFER_ARM=initial-heads
make eval-transfer-version TRANSFER_SUITE=final TRANSFER_ARM=qwen
make eval-transfer
```

The [snapshot utility](../../transfer_snapshot.py) copies source files into the project artifact directory, applies [versioned changes](versions/) there and checks their hashes. Reproduction results go under `backend/.artifacts/eval/transfer/` by default. `make eval-transfer` runs the current backend against the published inputs. The checked-in heads suffice for inference. `make train-policy` rebuilds them using the pinned transformer. Once the requests and outcomes have been inspected, future replays measure regressions.
