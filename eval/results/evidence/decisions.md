# Changing one decision at a time

Each intervention receives a private copy of the same prior conversation and ranking profile. The repeat must match the [unmodified service](README.md), including the public plan and returned cards. The return, distance and budget subsets overlap.

| Request | Intervention | Passed | Gained | Lost | Qwen requests |
| --- | --- | --- | --- | --- | --- |
| Borrow budget | repeat | 48/65 | 0 | 0 | 63 |
| Borrow budget | old-weights | 48/65 | 0 | 0 | 63 |
| Borrow budget | hide-topics | 48/65 | 0 | 0 | 63 |
| Borrow budget | hide-message | 0/65 | 0 | 48 | 63 |
| Borrow budget | rules | 0/65 | 0 | 48 | 0 |
| Return | repeat | 193/216 | 0 | 0 | 215 |
| Return | old-weights | 193/216 | 0 | 0 | 215 |
| Return | hide-topics | 188/216 | 1 | 6 | 215 |
| Return | hide-message | 49/216 | 1 | 145 | 215 |
| Return | rules | 50/216 | 1 | 144 | 0 |
| 10+ turns away | repeat | 15/17 | 0 | 0 | 16 |
| 10+ turns away | old-weights | 15/17 | 0 | 0 | 16 |
| 10+ turns away | hide-topics | 14/17 | 0 | 1 | 16 |
| 10+ turns away | hide-message | 0/17 | 0 | 15 | 16 |
| 10+ turns away | rules | 0/17 | 0 | 15 | 0 |

Old-weights removes the instruction and conditional category readouts. The other classifiers and the executor stay fixed. The protocol checks that all earlier weights match the archived checkpoint. Hide-topics removes the names and preferences of inactive searches from the model input. Hide-message removes the user request from the Qwen encoder. Literal validation and the physical store still see the request and state. Rules uses the local planner on the same history.

## Saved state immediately before the return

| Request | Total | Exact, passed | Exact, missed | Different | Still active | Absent |
| --- | --- | --- | --- | --- | --- | --- |
| All | 216 | 185 | 9 | 18 | 1 | 3 |
| Changed filters | 62 | 49 | 7 | 6 | 0 | 0 |
| Return on turn 21+ | 51 | 45 | 2 | 3 | 0 | 1 |
| Clean prefix | 130 | 124 | 6 | 0 | 0 | 0 |
| 10+ turns away | 17 | 15 | 1 | 1 | 0 | 0 |

Exact means the inactive search contained the last requested filters, including earlier edits. A new edit requested on the return is excluded. Different includes unresolved prices. Absent can indicate an earlier failed search or eviction. Clean prefix requires every earlier turn to pass. The chosen products are graded separately in the end-to-end evaluation.

## First and most recent choice criteria

| Previously chosen | Returns | Both correct | Different | Missing record |
| --- | --- | --- | --- | --- |
| All with a choice | 110 | 100 | 7 | 3 |
| Different initial and latest | 10 | 9 | 1 | 0 |
| 10+ turns away | 16 | 16 | 0 | 0 |

Only returns to a category with a previously requested choice are counted here. Both criteria in the inactive record must match, including after edits. The expected values come from the script up to the previous request. A transfer of another category's budget starts a new choice history for the recipient. A missing record can follow a wrong turn, an unexpected active page or an eviction. The subsets overlap.
