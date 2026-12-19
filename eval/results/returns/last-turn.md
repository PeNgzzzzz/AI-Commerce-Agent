# How much changed on the last request alone?

This extra analysis uses the [same four samples](README.md). The full agent starts each session. In the comparison run only the final decision uses the earlier context weights and decoder. The Qwen encoder, catalog, parser, execution and scoring stay fixed. The code verifies the public plans and compact responses through the preceding turn, then checks the observation and saved-search digests and the number of Qwen calls on every turn.

| Sample | Valid setups | Swaps | Earlier ending | Current | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| main | 352 | 384 | 304/384 | 318/384 | 18 | 4 | +3.6 | +1.0 to +6.2 |
| prices | 176 | 188 | 154/192 | 166/192 | 12 | 0 | +6.2 | +1.0 to +12.5 |
| ranks | 152 | 192 | 18/192 | 136/192 | 120 | 2 | +61.5 | +47.9 to +76.0 |
| distance | 60 | 94 | 58/96 | 58/96 | 0 | 0 | +0.0 | +0.0 to +0.0 |

The completion columns include all sessions. An earlier error fails both versions. Gains and losses therefore measure only the last decision and its consequences. The intervals resample each whole group of related requests. The 40-turn test reuses the price pairs. This diagnostic was added after the original protocol. It uses no additional shopper examples.

## Which categories and filters did the agent use?

These columns include only correct setups followed by a request to search. They exclude unavailable positions that require a question. A category match requires an actual search in the right category. An exact match also requires every filter, including price and stock, with no unwanted constraints. A later comparison or choice can still fail.

| Sample | Earlier category | Earlier exact | Current category | Current exact |
| --- | --- | --- | --- | --- |
| main | 326/352 | 318/352 | 336/352 | 326/352 |
| prices | 176/176 | 154/176 | 176/176 | 166/176 |
| ranks | 20/136 | 20/136 | 130/136 | 130/136 |
| distance | 60/60 | 58/60 | 60/60 | 58/60 |
