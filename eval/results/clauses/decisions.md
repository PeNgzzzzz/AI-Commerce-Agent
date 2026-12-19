# Changing one decision at a time

Each intervention receives a private copy of the same prior conversation and ranking profile. The repeat must match the [unmodified service](README.md), including the public plan and returned cards. The return, distance and budget subsets overlap.

| Request | Intervention | Passed | Gained | Lost | Qwen requests |
| --- | --- | --- | --- | --- | --- |
| Borrow budget | repeat | 58/65 | 0 | 0 | 65 |
| Borrow budget | old-weights | 60/65 | 2 | 0 | 65 |
| Borrow budget | hide-topics | 58/65 | 0 | 0 | 65 |
| Borrow budget | hide-message | 0/65 | 0 | 58 | 65 |
| Borrow budget | rules | 0/65 | 0 | 58 | 0 |
| Return | repeat | 181/200 | 0 | 0 | 200 |
| Return | old-weights | 181/200 | 4 | 4 | 200 |
| Return | hide-topics | 179/200 | 7 | 9 | 200 |
| Return | hide-message | 38/200 | 1 | 144 | 200 |
| Return | rules | 38/200 | 1 | 144 | 0 |
| 10+ turns away | repeat | 21/21 | 0 | 0 | 21 |
| 10+ turns away | old-weights | 21/21 | 0 | 0 | 21 |
| 10+ turns away | hide-topics | 20/21 | 0 | 1 | 21 |
| 10+ turns away | hide-message | 0/21 | 0 | 21 | 21 |
| 10+ turns away | rules | 0/21 | 0 | 21 | 0 |

Old-weights disables the new clause, sequence and attribute classifiers. The other classifiers and the executor stay fixed. The protocol checks that all earlier weights match the archived checkpoint. Hide-topics removes the names and preferences of inactive searches from the model input. Hide-message removes the user request from the Qwen encoder. Literal validation and the physical store still see the request and state. Rules uses the local planner on the same history.

## Saved state immediately before the return

| Request | Total | Exact, passed | Exact, missed | Different | Still active | Absent |
| --- | --- | --- | --- | --- | --- | --- |
| All | 200 | 178 | 11 | 9 | 0 | 2 |
| Changed filters | 70 | 54 | 11 | 3 | 0 | 2 |
| Return on turn 21+ | 58 | 52 | 3 | 3 | 0 | 0 |
| Clean prefix | 82 | 77 | 5 | 0 | 0 | 0 |
| 10+ turns away | 21 | 21 | 0 | 0 | 0 | 0 |

Exact means the inactive search contained the last requested filters, including earlier edits. A new edit requested on the return is excluded. Different includes unresolved prices. Absent can indicate an earlier failed search or eviction. Clean prefix requires every earlier turn to pass. The chosen products are graded separately in the end-to-end evaluation.

## First and most recent choice criteria

| Previously chosen | Returns | Both correct | Different | Missing record |
| --- | --- | --- | --- | --- |
| All with a choice | 92 | 85 | 6 | 1 |
| Different initial and latest | 17 | 14 | 3 | 0 |
| 10+ turns away | 17 | 16 | 1 | 0 |

Only returns to a category with a previously requested choice are counted here. Both criteria in the inactive record must match, including after edits. The expected values come from the script up to the previous request. A transfer of another category's budget starts a new choice history for the recipient. A missing record can follow a wrong turn, an unexpected active page or an eviction. The subsets overlap.
