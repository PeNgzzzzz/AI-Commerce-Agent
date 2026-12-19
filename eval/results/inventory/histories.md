# Saved lists over 64 turns

We replayed the [paired histories](../../inventory_pairs.jsonl) on the full service and matched each reply and recorded plan to the sealed run. The service received only the shopper's messages. We then compared its saved lists with the revised filters from turn 2 and both choice criteria from turns 3 and 4. The first detour starts at turn 5, turn 61 ends the other searches and turn 62 borrows the price. On turn 63 the original list should become active again.

The saved record was exact after turn 5 in 12/12 histories. Of those, 8 had an exact record at every check through turn 62. Before the transfer, 8/12 had an exact record. Of those, 8 passed the final three requests. The pairs share a long sequence of messages. Counts describe the scripts and do not estimate independent shopper outcomes.

Absent means the expected list was missing from inactive storage, including when the agent never switched away. Filters means the price or another filter differed or was pending. Choices means the filters matched but one or both criteria differed. First 4 and last 3 count successful requests. Exact checks counts matching snapshots after turns 5 through 62.

| History | First 4 | After 5 | After 61 | After 62 | Exact checks / 58 | Last 3 |
| --- | --- | --- | --- | --- | --- | --- |
| orchestra-box-a | 4 | exact | absent | absent | 39 | 0 |
| orchestra-box-b | 4 | exact | absent | absent | 39 | 0 |
| fabric-market-a | 4 | exact | exact | exact | 58 | 3 |
| fabric-market-b | 4 | exact | exact | exact | 58 | 3 |
| coastal-transfer-a | 4 | exact | exact | exact | 58 | 3 |
| coastal-transfer-b | 4 | exact | exact | exact | 58 | 3 |
| volunteer-hut-a | 4 | exact | exact | exact | 58 | 3 |
| volunteer-hut-b | 4 | exact | exact | exact | 58 | 3 |
| repair-stand-a | 4 | exact | exact | exact | 58 | 3 |
| repair-stand-b | 4 | exact | exact | exact | 58 | 3 |
| scholarship-trip-a | 4 | exact | absent | absent | 12 | 0 |
| scholarship-trip-b | 4 | exact | absent | absent | 12 | 0 |
