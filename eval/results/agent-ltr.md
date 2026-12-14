# Shopping dialogue checks with `ltr-guarded` retrieval

These hand-authored regression scenarios run through FastAPI with the local planner. The control drops conversation state before every turn and keeps its own SQLite preference profile. Each run uses its own result order to resolve numbered references.

| Check | Agent | Without conversation state |
|---|---:|---:|
| Complete dialogues | 26/26 | 6/26 |
| Turns passing every check | 84/84 | 33/84 |
| Exact tool sequence | 84/84 | 39/84 |
| Filters, pending question, list and photo state | 84/84 | 33/84 |
| Grounded cards and expected result presence | 84/84 | 42/84 |
| Nonempty result sets satisfying all expected filters | 65/65 | 22/65 |
| Selections and relative searches | 23/23 | 3/23 |
| Correct choice within the requested subset | 2/2 | 0/2 |
| Nonempty pages without repeats | 2/2 | 0/2 |
| Scripted no-match responses with expected recovery | 4/4 | 3/4 |

Each dialogue passes only if all its turns pass. Selection and filter checks use the previously displayed IDs and catalog metadata. Prices and inventory are simulated. These cases measure specified behaviors and give no estimate of live model accuracy or conversion.

| Scenario | Turns passed | Without conversation state |
|---|---:|---:|
| filter-stack | 4/4 | 1/4 |
| replace-color | 4/4 | 1/4 |
| price-before-article | 3/3 | 1/3 |
| strict-boundary | 3/3 | 1/3 |
| brand-correction | 4/4 | 1/4 |
| budget-conflict | 3/3 | 1/3 |
| confirm-one-change | 3/3 | 1/3 |
| decline-and-edit | 4/4 | 1/4 |
| ordinal-repair | 5/5 | 1/5 |
| relative-price | 3/3 | 1/3 |
| direct-relative-price | 2/2 | 1/2 |
| page-and-compare | 4/4 | 1/4 |
| new-category | 4/4 | 4/4 |
| isolated-sessions | 5/5 | 2/5 |
| zh-shopping | 6/6 | 1/6 |
| search-then-compare | 1/1 | 1/1 |
| search-then-inspect | 1/1 | 1/1 |
| insufficient-options | 1/1 | 1/1 |
| no-history | 2/2 | 2/2 |
| read-only | 2/2 | 2/2 |
| photo-and-edit | 3/3 | 2/3 |
| photo-lookup | 3/3 | 1/3 |
| click-and-refine | 3/3 | 1/3 |
| text-similarity | 3/3 | 1/3 |
| choose-on-price | 4/4 | 1/4 |
| choose-on-rating | 4/4 | 1/4 |

## Inputs

- Scenarios SHA-256 `c7d84cfa92573ac8e93209aebe37f38ac8bfa90f4fa113b5c82c7ab5401e44f6`
- Catalog SHA-256 `6869f5b5d46823a3db858c42bf26e2f13867b9bc7d1e07d950ec8e524d28af82`
- Model SHA-256 `aa705f2d48c02df152d1dae8b8f6c944629ccb93b70771a9b23cb7106de5d0d8`
