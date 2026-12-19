# Do the returns depend on the model?

The [probe](../../../scripts/check_journey_decisions.py) repeats each category return from a private copy of the preceding conversation and ranking profile. Only the original exchange advances the session. The unmodified repeat must match the [original run](README.md) exactly. These are the same conversations, so the counts do not add to the number of independent scripts.

| Control | Correct | On turn 21+ | 10+ turns away | Qwen calls | Gained | Lost | Plans changed | Tool sequences changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| repeat | 135/161 | 43/53 | 39/45 | 161 | 0 | 0 | 0 | 0 |
| hide-topics | 127/161 | 39/53 | 36/45 | 161 | 1 | 9 | 35 | 5 |
| hide-message | 27/161 | 3/53 | 3/45 | 161 | 0 | 108 | 161 | 51 |
| rules | 27/161 | 3/53 | 3/45 | 0 | 0 | 108 | n/a | 34 |

The topics intervention hides the saved category names and their criteria from the model. The message intervention hides the request from the Qwen encoder alone. The executor can still access the saved filters and literal request in both controls. The local rules control has no Qwen proposal. A different proposal can invoke the same tools with different arguments.

Run `make check-reference-decisions` to repeat the live experiment. Use `make verify-references` to regrade the [recorded observations](decisions.jsonl.gz).
