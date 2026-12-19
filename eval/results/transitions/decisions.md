# Final decisions after the same successful setups

All three service versions completed every earlier action on 180 paths. The table keeps exactly those inputs for every policy. A category counts only after a search returns products in the right category. Exact filters also require the requested price and stock conditions. A full search includes any comparison, choice or inspection in the requested order.

| Policy | Task | Search expected | Category | Exact filters | Full search | Expired search | Complete | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | named | 18 | 16 | 12 | 12 | 12/18 | 24/36 | 6/36 |
| parent | rank | 36 | 28 | 28 | 24 | — | 24/36 | 0/36 |
| parent | saved | 18 | 11 | 11 | 9 | 18/18 | 27/36 | 0/36 |
| parent | active | 36 | 34 | 32 | 32 | — | 32/36 | 2/36 |
| parent | fresh | 36 | 16 | 16 | 16 | — | 16/36 | 0/36 |
| parser | named | 18 | 16 | 12 | 12 | 12/18 | 24/36 | 6/36 |
| parser | rank | 36 | 28 | 28 | 24 | — | 24/36 | 0/36 |
| parser | saved | 18 | 11 | 11 | 9 | 18/18 | 27/36 | 0/36 |
| parser | active | 36 | 34 | 32 | 32 | — | 32/36 | 2/36 |
| parser | fresh | 36 | 16 | 16 | 16 | — | 16/36 | 0/36 |
| context | named | 18 | 16 | 16 | 16 | 18/18 | 34/36 | 0/36 |
| context | rank | 36 | 28 | 28 | 28 | — | 28/36 | 0/36 |
| context | saved | 18 | 11 | 11 | 9 | 18/18 | 27/36 | 0/36 |
| context | active | 36 | 34 | 32 | 32 | — | 32/36 | 2/36 |
| context | fresh | 36 | 16 | 16 | 16 | — | 16/36 | 0/36 |
| no-spans | named | 18 | 10 | 8 | 8 | 9/18 | 17/36 | 5/36 |
| no-spans | rank | 36 | 24 | 24 | 6 | — | 6/36 | 4/36 |
| no-spans | saved | 18 | 18 | 13 | 11 | 16/18 | 27/36 | 0/36 |
| no-spans | active | 36 | 30 | 28 | 23 | — | 23/36 | 2/36 |
| no-spans | fresh | 36 | 14 | 14 | 14 | — | 14/36 | 0/36 |
| recent-only | named | 18 | 0 | 0 | 0 | 18/18 | 18/36 | 0/36 |
| recent-only | rank | 36 | 0 | 0 | 0 | — | 0/36 | 0/36 |
| recent-only | saved | 18 | 0 | 0 | 0 | 18/18 | 18/36 | 0/36 |
| recent-only | active | 36 | 32 | 32 | 32 | — | 32/36 | 0/36 |
| recent-only | fresh | 36 | 16 | 16 | 16 | — | 16/36 | 0/36 |
| without-message | named | 18 | 0 | 0 | 0 | 2/18 | 2/36 | 13/36 |
| without-message | rank | 36 | 0 | 0 | 0 | — | 0/36 | 0/36 |
| without-message | saved | 18 | 0 | 0 | 0 | 0/18 | 0/36 | 0/36 |
| without-message | active | 36 | 0 | 0 | 0 | — | 0/36 | 0/36 |
| without-message | fresh | 36 | 0 | 0 | 0 | — | 0/36 | 0/36 |

Expired search counts correct questions about missing settings. Complete includes the paths that required clarification. The budget column counts replies with at least one displayed item beyond the expected limit.

In the recency task the model distinguishes saved search positions from product numbers. In a named task it predicts the destination and the owner of the filters. See the [full paths](README.md) and [first failures](misses.md).

## Search and item numbers across all setups

These 384 paths address a saved search by position and then use product positions. Each column counts complete paths, including earlier errors. The search number can match a requested product number or differ from both. The two phrasings put the search or the items first, using words for every position or digits for every position.

| Policy | Match, search first | Match, items first | Different, search first | Different, items first |
| --- | --- | --- | --- | --- |
| parent | 10/96 | 2/96 | 8/96 | 4/96 |
| parser | 10/96 | 2/96 | 8/96 | 4/96 |
| context | 12/96 | 8/96 | 8/96 | 4/96 |
| no-spans | 8/96 | 0/96 | 0/96 | 0/96 |
| recent-only | 0/96 | 0/96 | 0/96 | 0/96 |
| without-message | 0/96 | 0/96 | 0/96 | 0/96 |
