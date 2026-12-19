# Final decisions after the same successful setups

All four service versions completed every earlier action on 180 paths. The table keeps exactly those inputs for every policy. A category counts only after a search returns products in the right category. Exact filters also require the requested price and stock conditions. A full search includes any comparison, choice or inspection in the requested order.

| Policy | Task | Search expected | Category | Exact filters | Full search | Expired search | Complete | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | named | 18 | 18 | 13 | 13 | 13/18 | 26/36 | 4/36 |
| parent | rank | 36 | 24 | 24 | 24 | — | 24/36 | 4/36 |
| parent | saved | 18 | 16 | 16 | 15 | 16/18 | 31/36 | 0/36 |
| parent | active | 36 | 34 | 34 | 32 | — | 32/36 | 0/36 |
| parent | fresh | 36 | 30 | 30 | 30 | — | 30/36 | 0/36 |
| parser | named | 18 | 18 | 13 | 13 | 13/18 | 26/36 | 4/36 |
| parser | rank | 36 | 24 | 24 | 24 | — | 24/36 | 4/36 |
| parser | saved | 18 | 16 | 16 | 15 | 16/18 | 31/36 | 0/36 |
| parser | active | 36 | 34 | 34 | 32 | — | 32/36 | 0/36 |
| parser | fresh | 36 | 32 | 32 | 32 | — | 32/36 | 0/36 |
| context | named | 18 | 18 | 13 | 13 | 13/18 | 26/36 | 4/36 |
| context | rank | 36 | 24 | 24 | 24 | — | 24/36 | 4/36 |
| context | saved | 18 | 16 | 16 | 15 | 16/18 | 31/36 | 0/36 |
| context | active | 36 | 34 | 34 | 32 | — | 32/36 | 0/36 |
| context | fresh | 36 | 32 | 32 | 32 | — | 32/36 | 0/36 |
| recent-only | named | 18 | 4 | 0 | 0 | 14/18 | 14/36 | 4/36 |
| recent-only | rank | 36 | 0 | 0 | 0 | — | 0/36 | 0/36 |
| recent-only | saved | 18 | 2 | 0 | 0 | 16/18 | 16/36 | 2/36 |
| recent-only | active | 36 | 34 | 30 | 28 | — | 28/36 | 0/36 |
| recent-only | fresh | 36 | 30 | 30 | 30 | — | 30/36 | 0/36 |
| without-message | named | 18 | 1 | 0 | 0 | 0/18 | 0/36 | 15/36 |
| without-message | rank | 36 | 0 | 0 | 0 | — | 0/36 | 0/36 |
| without-message | saved | 18 | 5 | 0 | 0 | 0/18 | 0/36 | 4/36 |
| without-message | active | 36 | 16 | 0 | 0 | — | 0/36 | 2/36 |
| without-message | fresh | 36 | 2 | 0 | 0 | — | 0/36 | 0/36 |

Expired search counts correct questions about missing settings. Complete includes the paths that required clarification. The budget column counts replies with at least one displayed item beyond the expected limit.

In the recency task the model distinguishes saved search positions from product numbers. In a named task it predicts the destination and the owner of the filters. See the [full paths](README.md) and [first failures](misses.md).

## Search and item numbers across all setups

These 384 paths address a saved search by position and then use product positions. Each column counts complete paths, including earlier errors. The search number can match a requested product number or differ from both. The two phrasings put the search or the items first, using words for every position or digits for every position.

| Policy | Match, search first | Match, items first | Different, search first | Different, items first |
| --- | --- | --- | --- | --- |
| parent | 8/96 | 10/96 | 8/96 | 2/96 |
| parser | 10/96 | 10/96 | 18/96 | 12/96 |
| context | 8/96 | 8/96 | 18/96 | 14/96 |
| recent-only | 0/96 | 0/96 | 0/96 | 0/96 |
| without-message | 0/96 | 0/96 | 0/96 | 0/96 |
