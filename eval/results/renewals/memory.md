# What was stored before the shopper returned?

This follow-up replays the [same conversations](README.md) with one exchange of raw history. Each proposal and public tool result must match its original recording. After every response we read the saved searches from the session store. No expected value enters the service.

| Returns | Service | Total | Exact, passed | Exact, missed | Different | Still active | Absent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All | journeys | 191 | 131 | 36 | 21 | 2 | 1 |
| Changed filters | journeys | 48 | 28 | 16 | 3 | 0 | 1 |
| Return on turn 21+ | journeys | 52 | 30 | 9 | 12 | 1 | 0 |
| Clean prefix | journeys | 67 | 53 | 14 | 0 | 0 | 0 |
| All | renewals | 191 | 151 | 22 | 17 | 1 | 0 |
| Changed filters | renewals | 48 | 35 | 10 | 3 | 0 | 0 |
| Return on turn 21+ | renewals | 52 | 34 | 8 | 10 | 0 | 0 |
| Clean prefix | renewals | 89 | 81 | 8 | 0 | 0 | 0 |

Exact means the inactive search held the last filters requested for that category before the return, including any earlier edits. A new limit in the current request is not expected in the snapshot yet. Different includes unresolved budgets. Still active means the category was on screen instead of in memory. The five outcomes sum to the total.

An exact record can still lead to a missed turn. Selecting a different source, dropping a restriction or failing a subsequent comparison can all fail the request. An absent record can result from a failed earlier search. This check measures stored filters, not the choice criterion, card positions or correctness of the entire dialogue. The clean prefix subset requires all earlier turns to have passed for that service. Subsets overlap.

The [audit](../../../scripts/audit_renewal_memory.py) reads the [previous](memory-journeys.jsonl.gz) and [updated](memory-renewals.jsonl.gz) observations. Use `make verify-renewals` to check the table offline or `make check-renewal-memory` for a new replay.
