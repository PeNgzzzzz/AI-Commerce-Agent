# Changing one decision at a time

Each intervention receives a private copy of the same prior conversation and ranking profile. The repeat must match the [unmodified service](README.md), including the public plan and returned cards. The return, distance and budget subsets overlap.

| Request | Intervention | Passed | Gained | Lost | Qwen requests |
| --- | --- | --- | --- | --- | --- |
| Borrow budget | repeat | 54/65 | 0 | 0 | 63 |
| Borrow budget | old-weights | 54/65 | 0 | 0 | 63 |
| Borrow budget | hide-topics | 54/65 | 0 | 0 | 63 |
| Borrow budget | hide-message | 0/65 | 0 | 54 | 63 |
| Borrow budget | rules | 0/65 | 0 | 54 | 0 |
| Return | repeat | 167/195 | 0 | 0 | 195 |
| Return | old-weights | 166/195 | 0 | 1 | 195 |
| Return | hide-topics | 156/195 | 3 | 14 | 195 |
| Return | hide-message | 40/195 | 1 | 128 | 195 |
| Return | rules | 40/195 | 1 | 128 | 0 |
| 10+ turns away | repeat | 19/21 | 0 | 0 | 21 |
| 10+ turns away | old-weights | 19/21 | 0 | 0 | 21 |
| 10+ turns away | hide-topics | 17/21 | 0 | 2 | 21 |
| 10+ turns away | hide-message | 3/21 | 0 | 16 | 21 |
| 10+ turns away | rules | 3/21 | 0 | 16 | 0 |

Old-weights disables price-source, stock, page and choice-history predictions. The other classifiers and the executor stay fixed. The protocol checks that all earlier weights match the archived checkpoint. Hide-topics removes the names and preferences of inactive searches from the model input. Hide-message removes the user request from the Qwen encoder. Literal validation and the physical store still see the request and state. Rules uses the local planner on the same history.

## Saved state immediately before the return

| Request | Total | Exact, passed | Exact, missed | Different | Still active | Absent |
| --- | --- | --- | --- | --- | --- | --- |
| All | 195 | 159 | 10 | 23 | 1 | 2 |
| Changed filters | 66 | 52 | 7 | 6 | 0 | 1 |
| Return on turn 21+ | 53 | 42 | 2 | 8 | 0 | 1 |
| Clean prefix | 74 | 66 | 8 | 0 | 0 | 0 |
| 10+ turns away | 21 | 19 | 1 | 1 | 0 | 0 |

Exact means the inactive search contained the last requested filters, including earlier edits. A new edit requested on the return is excluded. Different includes unresolved prices. Absent can indicate an earlier failed search or eviction. Clean prefix requires every earlier turn to pass. The chosen products are graded separately in the end-to-end evaluation.

## First and most recent choice criteria

| Previously chosen | Returns | Both correct | Different | Missing record |
| --- | --- | --- | --- | --- |
| All with a choice | 106 | 90 | 15 | 1 |
| Different initial and latest | 15 | 12 | 3 | 0 |
| 10+ turns away | 17 | 17 | 0 | 0 |

Only returns to a category with a previously requested choice are counted here. Both criteria in the inactive record must match, including after edits. The expected values come from the script up to the previous request. A transfer of another category's budget starts a new choice history for the recipient. A missing record can follow a wrong turn, an unexpected active page or an eviction. The subsets overlap.
