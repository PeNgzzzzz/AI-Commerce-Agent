# Final decisions after the same successful setups

All three service versions completed every earlier action on 880 paths. The table keeps exactly those inputs for every policy. A category counts only after a search returns products in the right category. Exact filters also require the requested price and stock conditions. A full search includes any comparison, choice or inspection in the requested order.

| Policy | Task | Search expected | Category | Exact filters | Full search | Expired search | Complete | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pilot | named | 88 | 88 | 88 | 63 | 88/88 | 151/176 | 0/176 |
| pilot | rank | 176 | 148 | 148 | 82 | — | 82/176 | 10/176 |
| pilot | saved | 88 | 81 | 69 | 52 | 86/88 | 138/176 | 2/176 |
| pilot | active | 176 | 163 | 147 | 137 | — | 137/176 | 0/176 |
| pilot | fresh | 176 | 153 | 147 | 86 | — | 86/176 | 0/176 |
| parent | named | 88 | 88 | 88 | 63 | 88/88 | 151/176 | 0/176 |
| parent | rank | 176 | 156 | 156 | 128 | — | 128/176 | 4/176 |
| parent | saved | 88 | 85 | 75 | 62 | 86/88 | 148/176 | 0/176 |
| parent | active | 176 | 172 | 156 | 153 | — | 153/176 | 0/176 |
| parent | fresh | 176 | 153 | 147 | 86 | — | 86/176 | 0/176 |
| context | named | 88 | 88 | 88 | 69 | 88/88 | 157/176 | 0/176 |
| context | rank | 176 | 156 | 156 | 128 | — | 128/176 | 4/176 |
| context | saved | 88 | 85 | 75 | 62 | 86/88 | 148/176 | 0/176 |
| context | active | 176 | 172 | 156 | 153 | — | 153/176 | 0/176 |
| context | fresh | 176 | 165 | 159 | 139 | — | 139/176 | 0/176 |
| no-spans | named | 88 | 85 | 85 | 66 | 84/88 | 150/176 | 2/176 |
| no-spans | rank | 176 | 148 | 148 | 82 | — | 82/176 | 10/176 |
| no-spans | saved | 88 | 85 | 69 | 51 | 86/88 | 137/176 | 4/176 |
| no-spans | active | 176 | 161 | 145 | 135 | — | 135/176 | 0/176 |
| no-spans | fresh | 176 | 156 | 151 | 98 | — | 98/176 | 0/176 |
| recent-only | named | 88 | 0 | 0 | 0 | 88/88 | 88/176 | 0/176 |
| recent-only | rank | 176 | 0 | 0 | 0 | — | 0/176 | 0/176 |
| recent-only | saved | 88 | 0 | 0 | 0 | 86/88 | 86/176 | 0/176 |
| recent-only | active | 176 | 162 | 146 | 138 | — | 138/176 | 0/176 |
| recent-only | fresh | 176 | 148 | 148 | 134 | — | 134/176 | 0/176 |

Expired search counts correct questions about missing settings. Complete includes the paths that required clarification. The budget column counts replies with at least one displayed item beyond the expected limit.

In the recency task, only the ordinal readout applies. In a named task the local models can also predict the destination and the owner of the filters. See the [full paths](README.md) and [first failures](misses.md).

## Search and item numbers across all setups

These 288 paths address a saved search by position and then use product positions. Each column counts complete paths, including earlier errors. The search number can match a requested product number or differ from both. The two phrasings put the search or the items first, using words for every position or digits for every position.

| Policy | Match, search first | Match, items first | Different, search first | Different, items first |
| --- | --- | --- | --- | --- |
| pilot | 18/72 | 16/72 | 8/72 | 8/72 |
| parent | 34/72 | 20/72 | 24/72 | 16/72 |
| context | 50/72 | 32/72 | 36/72 | 28/72 |
| no-spans | 26/72 | 20/72 | 12/72 | 16/72 |
| recent-only | 0/72 | 0/72 | 0/72 | 0/72 |
