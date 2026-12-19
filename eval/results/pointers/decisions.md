# Changing one decision at a time

Each intervention receives a private copy of the same prior conversation and ranking profile. The repeat must match the [unmodified service](README.md), including the public plan and returned cards. The return, distance and budget subsets overlap.

| Request | Intervention | Passed | Gained | Lost | Qwen requests |
| --- | --- | --- | --- | --- | --- |
| Return | repeat | 162/198 | 0 | 0 | 198 |
| Return | without-grounding | 157/198 | 1 | 6 | 198 |
| Return | hide-topics | 159/198 | 0 | 3 | 198 |
| Return | hide-message | 3/198 | 0 | 159 | 198 |
| Return | rules | 3/198 | 0 | 159 | 0 |
| Borrow budget | repeat | 33/47 | 0 | 0 | 47 |
| Borrow budget | without-grounding | 29/47 | 1 | 5 | 47 |
| Borrow budget | hide-topics | 33/47 | 0 | 0 | 47 |
| Borrow budget | hide-message | 0/47 | 0 | 33 | 47 |
| Borrow budget | rules | 0/47 | 0 | 33 | 0 |
| 10+ turns away | repeat | 27/40 | 0 | 0 | 40 |
| 10+ turns away | without-grounding | 28/40 | 1 | 0 | 40 |
| 10+ turns away | hide-topics | 26/40 | 0 | 1 | 40 |
| 10+ turns away | hide-message | 0/40 | 0 | 27 | 40 |
| 10+ turns away | rules | 0/40 | 0 | 27 | 0 |

Without-grounding removes both added classifiers. Hide-topics removes the names and preferences of inactive searches from the model input. Hide-message removes the user request from the Qwen encoder. Literal validation and the physical store still see the request and state. Rules uses the local planner on the same history.

## Saved state immediately before the return

| Request | Total | Exact, passed | Exact, missed | Different | Still active | Absent |
| --- | --- | --- | --- | --- | --- | --- |
| All | 198 | 162 | 20 | 11 | 4 | 1 |
| Changed filters | 53 | 38 | 11 | 3 | 1 | 0 |
| Return on turn 21+ | 54 | 38 | 8 | 4 | 3 | 1 |
| Clean prefix | 102 | 98 | 4 | 0 | 0 | 0 |
| 10+ turns away | 40 | 27 | 7 | 3 | 2 | 1 |

Exact means the inactive search contained the last requested filters, including earlier edits. A new edit requested on the return is excluded. Different includes unresolved prices. Absent can indicate an earlier failed search or eviction. Clean prefix requires every earlier turn to pass. The chosen products are graded separately in the end-to-end evaluation.

## First and most recent choice criteria

| Previously chosen | Returns | Both correct | Different | Missing record |
| --- | --- | --- | --- | --- |
| All with a choice | 116 | 93 | 19 | 4 |
| Different initial and latest | 13 | 11 | 2 | 0 |
| 10+ turns away | 25 | 20 | 2 | 3 |

Only returns to a category with a previously requested choice are counted here. Both criteria in the inactive record must match, including after edits. The expected values come from the script up to the previous request. A transfer of another category's budget starts a new choice history for the recipient. A missing record can follow a wrong turn, an unexpected active page or an eviction. The subsets overlap.
