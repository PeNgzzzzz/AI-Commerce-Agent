# Final decisions after the same successful setups

All three service versions completed every earlier action on 1,060 paths. The table keeps exactly those inputs for every policy. A category counts only after a search returns products in the right category. Exact filters also require the requested price and stock conditions. A full search includes any comparison, choice or inspection in the requested order.

| Policy | Task | Search expected | Category | Exact filters | Full search | Expired search | Complete | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | named | 106 | 94 | 73 | 43 | 76/106 | 119/212 | 23/212 |
| parent | rank | 212 | 186 | 186 | 154 | — | 154/212 | 4/212 |
| parent | saved | 106 | 96 | 94 | 85 | 106/106 | 191/212 | 0/212 |
| parent | active | 212 | 210 | 210 | 202 | — | 202/212 | 0/212 |
| parent | fresh | 212 | 181 | 181 | 151 | — | 151/212 | 0/212 |
| parser | named | 106 | 94 | 73 | 43 | 76/106 | 119/212 | 23/212 |
| parser | rank | 212 | 186 | 186 | 154 | — | 154/212 | 4/212 |
| parser | saved | 106 | 96 | 94 | 85 | 106/106 | 191/212 | 0/212 |
| parser | active | 212 | 210 | 210 | 202 | — | 202/212 | 0/212 |
| parser | fresh | 212 | 181 | 181 | 151 | — | 151/212 | 0/212 |
| context | named | 106 | 94 | 73 | 52 | 76/106 | 128/212 | 23/212 |
| context | rank | 212 | 186 | 186 | 152 | — | 152/212 | 4/212 |
| context | saved | 106 | 96 | 94 | 89 | 106/106 | 195/212 | 0/212 |
| context | active | 212 | 210 | 210 | 206 | — | 206/212 | 0/212 |
| context | fresh | 212 | 181 | 181 | 173 | — | 173/212 | 0/212 |
| no-spans | named | 106 | 65 | 50 | 35 | 54/106 | 89/212 | 41/212 |
| no-spans | rank | 212 | 168 | 168 | 50 | — | 50/212 | 14/212 |
| no-spans | saved | 106 | 83 | 79 | 73 | 106/106 | 179/212 | 0/212 |
| no-spans | active | 212 | 198 | 198 | 194 | — | 194/212 | 0/212 |
| no-spans | fresh | 212 | 122 | 122 | 109 | — | 109/212 | 0/212 |
| recent-only | named | 106 | 21 | 0 | 0 | 85/106 | 85/212 | 18/212 |
| recent-only | rank | 212 | 0 | 0 | 0 | — | 0/212 | 2/212 |
| recent-only | saved | 106 | 0 | 0 | 0 | 106/106 | 106/212 | 0/212 |
| recent-only | active | 212 | 202 | 202 | 198 | — | 198/212 | 0/212 |
| recent-only | fresh | 212 | 178 | 178 | 172 | — | 172/212 | 0/212 |

Expired search counts correct questions about missing settings. Complete includes the paths that required clarification. The budget column counts replies with at least one displayed item beyond the expected limit.

In the recency task the model distinguishes saved search positions from product numbers. In a named task it predicts the destination and the owner of the filters. See the [full paths](README.md) and [first failures](misses.md).

## Search and item numbers across all setups

These 384 paths address a saved search by position and then use product positions. Each column counts complete paths, including earlier errors. The search number can match a requested product number or differ from both. The two phrasings put the search or the items first, using words for every position or digits for every position.

| Policy | Match, search first | Match, items first | Different, search first | Different, items first |
| --- | --- | --- | --- | --- |
| parent | 38/96 | 32/96 | 50/96 | 34/96 |
| parser | 38/96 | 32/96 | 50/96 | 34/96 |
| context | 38/96 | 32/96 | 48/96 | 34/96 |
| no-spans | 18/96 | 14/96 | 12/96 | 6/96 |
| recent-only | 0/96 | 0/96 | 0/96 | 0/96 |
