# Development replay

The preceding test exposed frequent price clarifications and missed availability filters. We used those failures to improve price and stock parsing and develop the search classifier. The new sample excludes the earlier prompts, histories and named triples. The two rightmost columns count actual requests with a displayed item outside the expected price range.

| Sample | Previous | Current | Gains | Losses | Outside before | Outside now |
| --- | --- | --- | --- | --- | --- | --- |
| [Earlier budget and category test](../boundaries/README.md) | 385/1920 | 1178/1920 | 793 | 0 | 132/5760 | 46/5760 |

| Gains after a setup repair | Losses during setup | Previous on common setups | Current on common setups |
| --- | --- | --- | --- |
| 787 | 0 | 385/440 | 391/440 |

## Independent conversation scripts used in development

We also reran the [24 conversations](../chat/README.md) after reviewing their failures. The new service gained 7 and lost 0. Neither replay counts toward the new category sample.

| Version | Complete | 3–5 turns | 7–8 turns | 13–16 turns | Correct turns | Qwen calls | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Boundaries | 14/24 | 6/8 | 6/8 | 2/8 | 180/210 | 210 | 4 |
| Switches | 21/24 | 8/8 | 7/8 | 6/8 | 207/210 | 210 | 0 |
