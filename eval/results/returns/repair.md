# Budget clarification across searches

The [original inputs](pre-repair.json) were sealed before predictions. During the first runs, an existing [execution test](../../../tests/test_model_policy.py) found that asking how to transfer a limit could invalidate the source search. The [repair](budget.patch) keeps a pending price edit with its own search. The decision networks, category draw, four task files, oracle and metrics stayed fixed.

| Sample | Before | After | Turns | Changed turns |
| --- | --- | --- | --- | --- |
| main | 318/384 | 318/384 | 3840 | 0 |
| prices | 166/192 | 166/192 | 3072 | 0 |
| ranks | 136/192 | 136/192 | 3072 | 0 |
| distance | 58/96 | 58/96 | 3840 | 156 |

Each row compares the original full service in [before](before/) with the repaired service on the same inputs. A changed turn differs in decision origin, proposal, recorded conversation state, API output or scoring checks. Timing varies under concurrent load and is excluded. Matching turns can include identical errors. The [main results](README.md) and control comparisons use fresh runs of the repaired build and archived baselines.
