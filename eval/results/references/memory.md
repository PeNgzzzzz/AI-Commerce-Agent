# What was stored before the shopper returned?

This follow-up replays the [same conversations](README.md) with one exchange of raw history. Each proposal and public tool result must match its original recording. After every response we read the saved searches from the session store. No expected value enters the service.

| Returns | Service | Total | Exact, passed | Exact, missed | Different | Still active | Absent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All | renewals | 161 | 131 | 22 | 7 | 0 | 1 |
| Changed filters | renewals | 56 | 41 | 14 | 1 | 0 | 0 |
| Return on turn 21+ | renewals | 53 | 43 | 6 | 3 | 0 | 1 |
| Clean prefix | renewals | 55 | 47 | 8 | 0 | 0 | 0 |
| 10+ turns away | renewals | 45 | 39 | 4 | 1 | 0 | 1 |
| All | references | 161 | 134 | 20 | 6 | 0 | 1 |
| Changed filters | references | 56 | 43 | 12 | 1 | 0 | 0 |
| Return on turn 21+ | references | 53 | 43 | 6 | 3 | 0 | 1 |
| Clean prefix | references | 55 | 47 | 8 | 0 | 0 | 0 |
| 10+ turns away | references | 45 | 39 | 4 | 1 | 0 | 1 |

Exact means the inactive search held the last filters requested for that category before the return, including any earlier edits. A new limit in the current request is not expected in the snapshot yet. Different includes unresolved budgets. Still active means the category was on screen instead of in memory. The five outcomes sum to the total.

An exact record can still lead to a missed turn. Selecting a different source, dropping a restriction or failing a subsequent comparison can all fail the request. An absent record can result from a failed earlier search. This check measures stored filters, not the choice criterion, card positions or correctness of the entire dialogue. The clean prefix subset requires all earlier turns to have passed for that service. Subsets overlap.

The [audit](../../../scripts/audit_renewal_memory.py) reads the [previous](memory-renewals.jsonl.gz) and [updated](memory-references.jsonl.gz) observations. Use `make verify-references` to check the table offline or `make check-reference-memory` for a new replay.
