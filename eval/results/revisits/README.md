# Does reopening a search move it ahead of older ones?

This extra test was reserved after the [budget repair](../returns/repair.md). The two 22-turn histories differ in a single request. After browsing A, B and C, the shopper reopens A or B on turn four and revises its limit on turn five. Four more categories follow. The last request mentions A, B and the active category. The shopper wants either A or B with the filters it had. All 22 turns must pass.

The four inactive slots should now hold the three most recent side trips and the search reopened on turn four. The other search has expired. Retained requires a fresh search with the updated price and original stock condition. Evicted requires a question about the missing category while keeping the active filters and visible list. Both requires success on the same request after both histories. Identical also restricts the denominator to pairs with correct setups and identical compact API responses from turn 6 through turn 21.

| Policy | Complete | Retained | Evicted | Both | Both, identical |
| --- | --- | --- | --- | --- | --- |
| eleventh-context | 36/192 | 16/96 | 20/96 | 16/96 | 16/20 |
| earlier-ending | 37/192 | 17/96 | 20/96 | 17/96 | 17/20 |
| context | 37/192 | 17/96 | 20/96 | 17/96 | 17/20 |
| recent-only | 20/192 | 0/96 | 20/96 | 0/96 | 0/20 |

The full service reached the last request with 40 correct setups. The four saved categories were in the expected order in 40 of those cases. A correct order alone cannot establish that the model interpreted the final request correctly.

| Policy | Earlier failures | Final after correct setup | English | Chinese | Direct | Conversational |
| --- | --- | --- | --- | --- | --- | --- |
| eleventh-context | 152 | 36/40 | 22/96 | 14/96 | 19/96 | 17/96 |
| earlier-ending | 152 | 37/40 | 23/96 | 14/96 | 20/96 | 17/96 |
| context | 152 | 37/40 | 23/96 | 14/96 | 20/96 | 17/96 |
| recent-only | 152 | 20/40 | 12/96 | 8/96 | 10/96 | 10/96 |

| Policy | Qwen turns | Calls | Fallbacks | Outside price |
| --- | --- | --- | --- | --- |
| eleventh-context | 4224/4224 | 4224 | 0 | 28/4224 |
| earlier-ending | 4224/4224 | 4224 | 0 | 26/4224 |
| context | 4224/4224 | 4224 | 0 | 26/4224 |
| recent-only | 4224/4224 | 4224 | 0 | 24/4224 |

| Compared with | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- |
| eleventh-context | 1 | 0 | +0.5 | +0.0 to +1.6 |
| earlier-ending | 0 | 0 | +0.0 | +0.0 to +0.0 |
| recent-only | 17 | 0 | +8.9 | +1.6 to +17.7 |

Eleventh-context runs the previous service. Earlier-ending uses the current service and only changes the decision weights and decoder at the last request. Recent-only removes earlier searches and extended memory from both model and executor for that request. All policies share the catalog and inputs. Intervals resample the 12 groups. Repeated language and the small number of groups limit generalization.

After excluding the supervised observations and earlier studies, 427 triples were available. The sampler chose 12 involving 36 types in the final requests. Together the histories include 69 catalog types. The probes cover all six noun orders, twice each. All 540 distinct requests passed the wording checks, including masking catalog attributes and numbers. They include 96 final requests (96 distinct after masking). This is a scripted test in the same shop. It includes no new categories or customer logs.

[Protocol](protocol.json) · [Requests](../../revisits.jsonl) · [First missed turns](misses.md) · [Source](../../revisits.py)
