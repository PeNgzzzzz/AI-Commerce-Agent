# Final decisions after the same successful setups

All three service versions completed every earlier action on 760 paths. The table keeps exactly those inputs for every policy. A category counts only after a search returns products in the right category. Exact filters also require the requested price and stock conditions. A full search includes any comparison, choice or inspection in the requested order.

| Policy | Task | Search expected | Category | Exact filters | Full search | Expired search | Complete | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pilot | named | 76 | 75 | 75 | 49 | 75/76 | 124/152 | 0/152 |
| pilot | rank | 152 | 128 | 128 | 52 | — | 52/152 | 0/152 |
| pilot | saved | 76 | 69 | 69 | 49 | 73/76 | 122/152 | 0/152 |
| pilot | active | 152 | 135 | 133 | 124 | — | 124/152 | 0/152 |
| pilot | fresh | 152 | 123 | 122 | 76 | — | 76/152 | 0/152 |
| parent | named | 76 | 75 | 75 | 55 | 75/76 | 130/152 | 0/152 |
| parent | rank | 152 | 132 | 132 | 110 | — | 110/152 | 0/152 |
| parent | saved | 76 | 76 | 76 | 63 | 75/76 | 138/152 | 0/152 |
| parent | active | 152 | 148 | 146 | 137 | — | 137/152 | 0/152 |
| parent | fresh | 152 | 139 | 138 | 110 | — | 110/152 | 0/152 |
| context | named | 76 | 75 | 75 | 55 | 75/76 | 130/152 | 0/152 |
| context | rank | 152 | 132 | 132 | 110 | — | 110/152 | 0/152 |
| context | saved | 76 | 76 | 76 | 63 | 75/76 | 138/152 | 0/152 |
| context | active | 152 | 148 | 146 | 137 | — | 137/152 | 0/152 |
| context | fresh | 152 | 139 | 138 | 110 | — | 110/152 | 0/152 |

Expired search counts correct questions about missing settings. Complete includes the paths that required clarification. The budget column counts replies with at least one displayed item beyond the expected limit.

In the recency task, only the ordinal readout applies. In a named task the local models can also predict the destination and the owner of the filters. See the [full paths](README.md) and [first failures](misses.md).

## Search and item numbers across all setups

These 288 paths address a saved search by position and then use product positions. Each column counts complete paths, including earlier errors. The search number can match a requested product number or differ from both. The two phrasings put the search or the items first, using words for every position or digits for every position.

| Policy | Match, search first | Match, items first | Different, search first | Different, items first |
| --- | --- | --- | --- | --- |
| pilot | 8/72 | 14/72 | 4/72 | 2/72 |
| parent | 36/72 | 18/72 | 28/72 | 22/72 |
| context | 56/72 | 32/72 | 36/72 | 26/72 |
