# Where do longer conversations fail?

Each 22-turn dialogue adds 15 product inspections or choices to its 7-turn counterpart. All searches and the last request have identical wording and labels. The two columns on the right divide the losses on longer conversations by the first failed turn.

| Policy | Both pass | Short only | Long only | Lost in setup | Lost at ending |
| --- | --- | --- | --- | --- | --- |
| parent | 232/864 | 0 | 0 | 0 | 0 |
| context | 589/864 | 0 | 0 | 0 | 0 |
| no-spans | 571/864 | 0 | 0 | 0 | 0 |
| recent-only | 166/864 | 0 | 0 | 0 | 0 |

## Last action on the same successful setups

Both services passed the setup on 576 paths. Each row uses this common subset. Category requires a successful new search that returned products under the requested category. Exact filters additionally require every price and stock setting. Complete checks the full program including any product details, comparison or choice. The budget column counts actual final responses outside their limits. A request for clarification earns no category credit.

| Policy | Request | Paths | Category | Exact filters | Complete | Outside budget |
| --- | --- | --- | --- | --- | --- | --- |
| parent | Restore or start fresh | 288 | 240 | 232 | 228 | 0/192 |
| parent | Search by recency | 96 | 96 | 96 | 68 | 0/96 |
| parent | Transfer saved price | 96 | 92 | 92 | 80 | 0/96 |
| parent | Transfer active price | 96 | 96 | 96 | 88 | 0/96 |
| context | Restore or start fresh | 288 | 252 | 252 | 248 | 0/192 |
| context | Search by recency | 96 | 96 | 96 | 68 | 0/96 |
| context | Transfer saved price | 96 | 96 | 96 | 84 | 0/96 |
| context | Transfer active price | 96 | 96 | 96 | 88 | 0/96 |
| no-spans | Restore or start fresh | 288 | 240 | 240 | 236 | 0/192 |
| no-spans | Search by recency | 96 | 96 | 96 | 68 | 0/96 |
| no-spans | Transfer saved price | 96 | 92 | 92 | 80 | 0/96 |
| no-spans | Transfer active price | 96 | 96 | 96 | 88 | 0/96 |
| recent-only | Restore or start fresh | 288 | 84 | 84 | 84 | 4/192 |
| recent-only | Search by recency | 96 | 0 | 0 | 0 | 0/96 |
| recent-only | Transfer saved price | 96 | 0 | 0 | 0 | 0/96 |
| recent-only | Transfer active price | 96 | 68 | 68 | 64 | 0/96 |

See [all paths](README.md) for end-to-end rates including failed setups.
