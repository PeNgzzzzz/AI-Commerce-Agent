# Development replay

The earlier test exposed gaps in price parsing. Its prompts, histories and named triples are excluded from the fresh sample. The two rightmost columns count actual requests with a displayed item outside the expected price range.

| Sample | Previous | Current | Gains | Losses | Outside before | Outside now |
| --- | --- | --- | --- | --- | --- | --- |
| [Earlier price test](../limits/README.md) | 1034/1920 | 1502/1920 | 468 | 0 | 30/5376 | 14/5376 |

## Where did the price parser change the outcome?

| Policy | Correct setups | Budget question first | Other setup errors | Complete given both setups |
| --- | --- | --- | --- | --- |
| parent | 124 | 64 | 4 | 1034/1240 |
| context | 180 | 4 | 8 | 1034/1240 |

These two services have identical model weights. Each setup counts once in the first three columns. A budget error here means that asking for the price was the first failed check. The final column keeps the 1,240 paths on which both passed every earlier step. The current version completed 468 paths on which the parent failed during setup. The reverse happened on 0 paths.
