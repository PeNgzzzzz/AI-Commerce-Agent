# Changing one decision at a time

Each intervention receives a private copy of the same prior conversation and ranking profile. The repeat must match the [unmodified service](README.md), including the public plan and returned cards. The return, distance and budget subsets overlap.

| Request | Intervention | Passed | Gained | Lost | Qwen requests |
| --- | --- | --- | --- | --- | --- |
| Borrow budget | repeat | 53/61 | 0 | 0 | 59 |
| Borrow budget | old-weights | 55/61 | 2 | 0 | 59 |
| Borrow budget | without-recipient | 53/61 | 0 | 0 | 59 |
| Borrow budget | hide-topics | 53/61 | 0 | 0 | 59 |
| Borrow budget | hide-message | 0/61 | 0 | 53 | 59 |
| Borrow budget | rules | 0/61 | 0 | 53 | 0 |
| Return | repeat | 165/186 | 0 | 0 | 185 |
| Return | old-weights | 167/186 | 6 | 4 | 185 |
| Return | without-recipient | 165/186 | 0 | 0 | 185 |
| Return | hide-topics | 155/186 | 2 | 12 | 185 |
| Return | hide-message | 21/186 | 1 | 145 | 185 |
| Return | rules | 21/186 | 1 | 145 | 0 |
| 10+ turns away | repeat | 31/37 | 0 | 0 | 36 |
| 10+ turns away | old-weights | 32/37 | 1 | 0 | 36 |
| 10+ turns away | without-recipient | 31/37 | 0 | 0 | 36 |
| 10+ turns away | hide-topics | 29/37 | 0 | 2 | 36 |
| 10+ turns away | hide-message | 1/37 | 0 | 30 | 36 |
| 10+ turns away | rules | 1/37 | 0 | 30 | 0 |

Old-weights restores the earlier request classifier and disables the new description and per-mention predictions. Without-recipient disables only the latter. All other arrays and the service stay fixed. Hide-topics removes the names and preferences of inactive searches from the model input. Hide-message removes the user request from the Qwen encoder. Literal validation and the physical store still see the request and state. Rules uses the local planner on the same history.

## Saved state immediately before the return

| Request | Total | Exact, passed | Exact, missed | Different | Still active | Absent |
| --- | --- | --- | --- | --- | --- | --- |
| All | 186 | 160 | 13 | 11 | 0 | 2 |
| Changed filters | 80 | 64 | 11 | 5 | 0 | 0 |
| Return on turn 21+ | 57 | 46 | 4 | 6 | 0 | 1 |
| Clean prefix | 109 | 102 | 7 | 0 | 0 | 0 |
| 10+ turns away | 37 | 30 | 3 | 4 | 0 | 0 |

Exact means the inactive search contained the last requested filters, including earlier edits. A new edit requested on the return is excluded. Different includes unresolved prices. Absent can indicate an earlier failed search or eviction. Clean prefix requires every earlier turn to pass. The chosen products are graded separately in the end-to-end evaluation.

## First and most recent choice criteria

| Previously chosen | Returns | Both correct | Different | Missing record |
| --- | --- | --- | --- | --- |
| All with a choice | 101 | 98 | 2 | 1 |
| Different initial and latest | 14 | 14 | 0 | 0 |
| 10+ turns away | 22 | 21 | 1 | 0 |

Only returns to a category with a previously requested choice are counted here. Both criteria in the inactive record must match, including after edits. The expected values come from the script up to the previous request. A transfer of another category's budget starts a new choice history for the recipient. A missing record can follow a wrong turn, an unexpected active page or an eviction. The subsets overlap.
