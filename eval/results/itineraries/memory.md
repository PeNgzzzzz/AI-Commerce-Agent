# What was stored before the shopper returned?

This follow-up replays the [same conversations](README.md) with one exchange of raw history. Each proposal and public tool result must match its original recording. After every response we read the saved searches from the session store. No expected value enters the service.

| Returns | Service | Total | Exact, passed | Exact, missed | Different | Still active | Absent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All | references | 167 | 114 | 32 | 15 | 1 | 5 |
| Changed filters | references | 56 | 32 | 21 | 2 | 0 | 1 |
| Return on turn 21+ | references | 50 | 35 | 5 | 8 | 1 | 1 |
| Clean prefix | references | 22 | 16 | 6 | 0 | 0 | 0 |
| 10+ turns away | references | 42 | 31 | 3 | 6 | 1 | 1 |
| All | itineraries | 167 | 122 | 24 | 11 | 0 | 10 |
| Changed filters | itineraries | 56 | 35 | 19 | 0 | 0 | 2 |
| Return on turn 21+ | itineraries | 50 | 37 | 6 | 4 | 0 | 3 |
| Clean prefix | itineraries | 40 | 33 | 7 | 0 | 0 | 0 |
| 10+ turns away | itineraries | 42 | 33 | 4 | 3 | 0 | 2 |

Exact means the inactive search held the last filters requested for that category before the return, including any earlier edits. A new limit in the current request is not expected in the snapshot yet. Different includes unresolved budgets. Still active means the category was on screen instead of in memory. The five outcomes sum to the total.

An exact record can still lead to a missed turn. Selecting a different source, dropping a restriction or failing a subsequent comparison can all fail the request. An absent record can result from a failed earlier search. We check stored filters here. Choice criteria, positions and whole sessions are graded separately. The clean prefix subset requires all earlier turns to have passed for that service. Subsets overlap.

The [audit](../../../scripts/audit_renewal_memory.py) reads the [previous](memory-references.jsonl.gz) and [updated](memory-itineraries.jsonl.gz) observations. Use `make verify-itineraries` to check the table offline or `make check-itinerary-memory` for a new replay.
