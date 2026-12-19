# Development replay

The preceding test exposed frequent price clarifications and missed availability filters. Those failures informed the parser and price-source experiments. The new sample excludes the earlier prompts, histories and named triples. The two rightmost columns count actual requests with a displayed item outside the expected price range.

| Sample | Previous | Current | Gains | Losses | Outside before | Outside now |
| --- | --- | --- | --- | --- | --- | --- |
| [Earlier page transition test](../transitions/README.md) | 156/1920 | 1388/1920 | 1232 | 0 | 124/5760 | 51/5760 |

| Gains after a setup repair | Losses during setup | Previous on common setups | Current on common setups |
| --- | --- | --- | --- |
| 1200 | 0 | 156/200 | 188/200 |
