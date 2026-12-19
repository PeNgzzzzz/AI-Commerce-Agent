# Development replay

The preceding test exposed unnecessary comparisons and gaps in price parsing. Its prompts, histories and named triples are excluded from the fresh sample. The two rightmost columns count actual requests with a displayed item outside the expected price range.

| Sample | Previous | Current | Gains | Losses | Outside before | Outside now |
| --- | --- | --- | --- | --- | --- | --- |
| [Earlier price test](../intervals/README.md) | 1110/1920 | 1648/1920 | 538 | 0 | 36/5376 | 2/5376 |

| Gains after a setup repair | Losses during setup | Previous on common setups | Current on common setups |
| --- | --- | --- | --- |
| 484 | 0 | 1110/1320 | 1164/1320 |
