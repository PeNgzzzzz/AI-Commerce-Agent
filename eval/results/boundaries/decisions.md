# Final decisions after the same successful setups

All four service versions completed every earlier action on 260 paths. The table keeps exactly those inputs for every policy. A category counts only after a search returns products in the right category. Exact filters also require the requested price and stock conditions. A full search includes any comparison, choice or inspection in the requested order.

| Policy | Task | Search expected | Category | Exact filters | Full search | Expired search | Complete | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | named | 26 | 24 | 23 | 21 | 25/26 | 46/52 | 1/52 |
| parent | rank | 52 | 44 | 44 | 42 | — | 42/52 | 0/52 |
| parent | saved | 26 | 25 | 23 | 23 | 24/26 | 47/52 | 2/52 |
| parent | active | 52 | 45 | 43 | 43 | — | 43/52 | 0/52 |
| parent | fresh | 52 | 42 | 42 | 40 | — | 40/52 | 0/52 |
| parser | named | 26 | 20 | 18 | 16 | 22/26 | 38/52 | 2/52 |
| parser | rank | 52 | 44 | 44 | 34 | — | 34/52 | 0/52 |
| parser | saved | 26 | 25 | 23 | 21 | 24/26 | 45/52 | 2/52 |
| parser | active | 52 | 45 | 43 | 43 | — | 43/52 | 0/52 |
| parser | fresh | 52 | 46 | 46 | 44 | — | 44/52 | 0/52 |
| prior-heads | named | 26 | 24 | 23 | 21 | 25/26 | 46/52 | 1/52 |
| prior-heads | rank | 52 | 44 | 44 | 42 | — | 42/52 | 0/52 |
| prior-heads | saved | 26 | 25 | 23 | 23 | 24/26 | 47/52 | 2/52 |
| prior-heads | active | 52 | 45 | 43 | 43 | — | 43/52 | 0/52 |
| prior-heads | fresh | 52 | 46 | 46 | 44 | — | 44/52 | 0/52 |
| context | named | 26 | 24 | 23 | 21 | 25/26 | 46/52 | 1/52 |
| context | rank | 52 | 44 | 44 | 42 | — | 42/52 | 0/52 |
| context | saved | 26 | 25 | 23 | 23 | 24/26 | 47/52 | 2/52 |
| context | active | 52 | 48 | 46 | 46 | — | 46/52 | 0/52 |
| context | fresh | 52 | 46 | 46 | 44 | — | 44/52 | 0/52 |
| no-spans | named | 26 | 9 | 7 | 7 | 11/26 | 18/52 | 14/52 |
| no-spans | rank | 52 | 44 | 44 | 32 | — | 32/52 | 0/52 |
| no-spans | saved | 26 | 24 | 19 | 19 | 21/26 | 40/52 | 5/52 |
| no-spans | active | 52 | 41 | 39 | 39 | — | 39/52 | 0/52 |
| no-spans | fresh | 52 | 20 | 18 | 16 | — | 16/52 | 0/52 |
| recent-only | named | 26 | 1 | 0 | 0 | 25/26 | 25/52 | 1/52 |
| recent-only | rank | 52 | 0 | 0 | 0 | — | 0/52 | 0/52 |
| recent-only | saved | 26 | 2 | 0 | 0 | 24/26 | 24/52 | 2/52 |
| recent-only | active | 52 | 44 | 40 | 38 | — | 38/52 | 0/52 |
| recent-only | fresh | 52 | 46 | 46 | 44 | — | 44/52 | 0/52 |
| without-message | named | 26 | 0 | 0 | 0 | 0/26 | 0/52 | 27/52 |
| without-message | rank | 52 | 0 | 0 | 0 | — | 0/52 | 0/52 |
| without-message | saved | 26 | 13 | 0 | 0 | 0/26 | 0/52 | 12/52 |
| without-message | active | 52 | 4 | 0 | 0 | — | 0/52 | 0/52 |
| without-message | fresh | 52 | 0 | 0 | 0 | — | 0/52 | 0/52 |

Expired search counts correct questions about missing settings. Complete includes the paths that required clarification. The budget column counts replies with at least one displayed item beyond the expected limit.

In the recency task the model distinguishes saved search positions from product numbers. In a named task it predicts the destination and the owner of the filters. See the [full paths](README.md) and [first failures](misses.md).

## Search and item numbers across all setups

These 384 paths address a saved search by position and then use product positions. Each column counts complete paths, including earlier errors. The search number can match a requested product number or differ from both. The two phrasings put the search or the items first, using words for every position or digits for every position.

| Policy | Match, search first | Match, items first | Different, search first | Different, items first |
| --- | --- | --- | --- | --- |
| parent | 16/96 | 12/96 | 10/96 | 10/96 |
| parser | 17/96 | 13/96 | 12/96 | 10/96 |
| prior-heads | 24/96 | 20/96 | 12/96 | 14/96 |
| context | 24/96 | 20/96 | 12/96 | 14/96 |
| no-spans | 18/96 | 16/96 | 6/96 | 6/96 |
| recent-only | 0/96 | 0/96 | 0/96 | 0/96 |
| without-message | 0/96 | 0/96 | 0/96 | 0/96 |
