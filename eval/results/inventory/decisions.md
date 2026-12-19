# Changing one decision at a time

Each intervention receives a private copy of the same prior conversation and ranking profile. The repeat must match the [unmodified service](README.md), including the public plan and returned cards. The return, distance and budget subsets overlap.

| Request | Intervention | Passed | Gained | Lost | Qwen requests |
| --- | --- | --- | --- | --- | --- |
| Borrow budget | repeat | 55/65 | 0 | 0 | 65 |
| Borrow budget | old-weights | 54/65 | 1 | 2 | 65 |
| Borrow budget | hide-topics | 55/65 | 0 | 0 | 65 |
| Borrow budget | hide-message | 0/65 | 0 | 55 | 65 |
| Borrow budget | rules | 0/65 | 0 | 55 | 0 |
| Return | repeat | 200/215 | 0 | 0 | 215 |
| Return | old-weights | 200/215 | 0 | 0 | 215 |
| Return | hide-topics | 192/215 | 1 | 9 | 215 |
| Return | hide-message | 51/215 | 0 | 149 | 215 |
| Return | rules | 52/215 | 0 | 148 | 0 |
| 10+ turns away | repeat | 17/17 | 0 | 0 | 17 |
| 10+ turns away | old-weights | 17/17 | 0 | 0 | 17 |
| 10+ turns away | hide-topics | 15/17 | 0 | 2 | 17 |
| 10+ turns away | hide-message | 0/17 | 0 | 17 | 17 |
| 10+ turns away | rules | 0/17 | 0 | 17 | 0 |

Old-weights removes the price and stock model and the page model. The other classifiers and the executor stay fixed. The protocol checks that all earlier weights match the archived checkpoint. Hide-topics removes the names and preferences of inactive searches from the model input. Hide-message removes the user request from the Qwen encoder. Literal validation and the physical store still see the request and state. Rules uses the local planner on the same history.

## Saved state immediately before the return

| Request | Total | Exact, passed | Exact, missed | Different | Still active | Absent |
| --- | --- | --- | --- | --- | --- | --- |
| All | 215 | 193 | 2 | 15 | 0 | 5 |
| Changed filters | 60 | 52 | 0 | 4 | 0 | 4 |
| Return on turn 21+ | 52 | 49 | 1 | 2 | 0 | 0 |
| Clean prefix | 86 | 86 | 0 | 0 | 0 | 0 |
| 10+ turns away | 17 | 17 | 0 | 0 | 0 | 0 |

Exact means the inactive search contained the last requested filters, including earlier edits. A new edit requested on the return is excluded. Different includes unresolved prices. Absent can indicate an earlier failed search or eviction. Clean prefix requires every earlier turn to pass. The chosen products are graded separately in the end-to-end evaluation.

## First and most recent choice criteria

| Previously chosen | Returns | Both correct | Different | Missing record |
| --- | --- | --- | --- | --- |
| All with a choice | 102 | 93 | 8 | 1 |
| Different initial and latest | 21 | 20 | 1 | 0 |
| 10+ turns away | 16 | 15 | 1 | 0 |

Only returns to a category with a previously requested choice are counted here. Both criteria in the inactive record must match, including after edits. The expected values come from the script up to the previous request. A transfer of another category's budget starts a new choice history for the recipient. A missing record can follow a wrong turn, an unexpected active page or an eviction. The subsets overlap.
