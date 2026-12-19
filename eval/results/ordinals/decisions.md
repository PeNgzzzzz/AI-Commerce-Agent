# Final decisions after the same successful setups

Both full services completed every earlier action on 880 paths. The table keeps exactly those inputs for every policy. A category counts only after a search returns products in the right category. Exact filters also require the requested price and stock conditions. A full search includes any comparison, choice or inspection in the requested order.

| Policy | Task | Search expected | Category | Exact filters | Full search | Expired search | Complete | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | named | 110 | 106 | 100 | 74 | 98/110 | 172/220 | 7/220 |
| parent | rank | 220 | 186 | 186 | 88 | — | 88/220 | 8/220 |
| parent | saved | 110 | 97 | 93 | 80 | 97/110 | 177/220 | 2/220 |
| parent | active | 220 | 183 | 178 | 161 | — | 161/220 | 2/220 |
| context | named | 110 | 106 | 100 | 74 | 99/110 | 173/220 | 7/220 |
| context | rank | 220 | 210 | 210 | 202 | — | 202/220 | 0/220 |
| context | saved | 110 | 97 | 97 | 93 | 101/110 | 194/220 | 0/220 |
| context | active | 220 | 197 | 192 | 181 | — | 181/220 | 2/220 |
| no-spans | named | 110 | 94 | 89 | 65 | 92/110 | 157/220 | 8/220 |
| no-spans | rank | 220 | 186 | 186 | 88 | — | 88/220 | 8/220 |
| no-spans | saved | 110 | 96 | 92 | 81 | 97/110 | 178/220 | 2/220 |
| no-spans | active | 220 | 180 | 175 | 158 | — | 158/220 | 2/220 |
| recent-only | named | 110 | 4 | 0 | 0 | 106/110 | 106/220 | 3/220 |
| recent-only | rank | 220 | 0 | 0 | 0 | — | 0/220 | 0/220 |
| recent-only | saved | 110 | 0 | 0 | 0 | 97/110 | 97/220 | 0/220 |
| recent-only | active | 220 | 192 | 184 | 172 | — | 172/220 | 4/220 |

Expired search counts correct questions about missing settings. Complete includes the paths that required clarification. The budget column counts replies with at least one displayed item beyond the expected limit.

In the recency task, only the ordinal readout applies. In a named task the local models can also predict the destination and the owner of the filters. See the [full paths](README.md) and [first failures](misses.md).

## Search and item numbers across all setups

These 288 paths address a saved search by position and then use product positions. Each column counts complete paths, including earlier errors. The search number can match a requested product number or differ from both. The two phrasings put the search or the items first, using words for every position or digits for every position.

| Policy | Match, search first | Match, items first | Different, search first | Different, items first |
| --- | --- | --- | --- | --- |
| parent | 12/72 | 22/72 | 4/72 | 8/72 |
| context | 38/72 | 44/72 | 42/72 | 38/72 |
| no-spans | 12/72 | 22/72 | 4/72 | 8/72 |
| recent-only | 0/72 | 0/72 | 0/72 | 0/72 |
