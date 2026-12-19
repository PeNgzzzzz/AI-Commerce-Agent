# Do the returns depend on the model?

The [probe](../../../scripts/check_journey_decisions.py) repeats each category return from a private copy of the preceding conversation and ranking profile. Only the original exchange advances the session. The unmodified repeat must match the [original run](README.md) exactly. These are the same conversations, so the counts do not add to the number of independent scripts.

| Control | Correct | On turn 21+ | 10+ turns away | Qwen calls | Gained | Lost | Plans changed | Tool sequences changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| repeat | 123/167 | 37/50 | 33/42 | 165 | 0 | 0 | 0 | 0 |
| hide-topics | 112/167 | 37/50 | 33/42 | 165 | 3 | 14 | 44 | 13 |
| hide-message | 19/167 | 5/50 | 5/42 | 165 | 1 | 105 | 165 | 67 |
| without-program | 119/167 | 38/50 | 34/42 | 165 | 1 | 5 | 23 | 4 |
| rules | 21/167 | 6/50 | 5/42 | 0 | 3 | 105 | n/a | 35 |

The topics intervention hides the saved category names and their criteria from the model. The message intervention hides the request from the Qwen encoder alone. The executor can still access the saved filters and literal request in both controls. Without-program removes only the new classifier for locations and operations. Qwen, the other classifiers, the service and the saved history remain unchanged. The local rules control has no Qwen proposal. A different proposal can invoke the same tools with different arguments.

Run `make check-itinerary-decisions` to repeat the live experiment. Use `make verify-itineraries` to regrade the [recorded observations](decisions.jsonl.gz).
