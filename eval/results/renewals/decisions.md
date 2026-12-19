# Do the returns depend on the model?

The [probe](../../../scripts/check_journey_decisions.py) repeats each category return from a private copy of the preceding conversation and ranking profile. Only the original exchange advances the session. The unmodified repeat must match the [original run](README.md) exactly. These are the same conversations, so the counts do not add to the number of independent scripts.

| Control | Correct | On turn 21+ | Qwen calls | Gained | Lost | Plans changed | Tool sequences changed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| repeat | 153/191 | 34/52 | 191 | 0 | 0 | 0 | 0 |
| hide-topics | 138/191 | 34/52 | 191 | 2 | 17 | 32 | 3 |
| hide-message | 7/191 | 0/52 | 191 | 0 | 146 | 191 | 67 |
| rules | 7/191 | 0/52 | 0 | 0 | 146 | n/a | 38 |

The topics intervention hides the saved category names and their criteria from the model. The message intervention hides the request from the Qwen encoder alone. The executor can still access the saved filters and literal request in both controls. The local rules control has no Qwen proposal. A different proposal can invoke the same tools with different arguments.

Run `make check-renewal-decisions` to repeat the live experiment. Use `make verify-renewals` to regrade the [recorded observations](decisions.jsonl.gz).
