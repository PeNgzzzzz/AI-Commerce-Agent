# Can the shopper refer to a saved search by its position?

Each of 12 groups has six categories, two orderings, two endings and four English or Chinese phrasings. All 16 turns must pass. The shopper moves on from the initial search, visits four other categories and then opens a sixth one. The initial search has expired. The last request gives no category name or price. The agent must recover the specified filters or ask about an unavailable fifth search while preserving the active page.

| Policy | All | Previous | Third | Second | Fourth | Oldest left | Fifth (ask) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| eleventh-context | 18/192 | 18/32 | 0/32 | 0/32 | 0/32 | 0/32 | 0/32 |
| eleventh-heads | 18/192 | 18/32 | 0/32 | 0/32 | 0/32 | 0/32 | 0/32 |
| context | 136/192 | 22/32 | 26/32 | 28/32 | 28/32 | 16/32 | 16/32 |
| recent-only | 16/192 | 0/32 | 0/32 | 0/32 | 0/32 | 0/32 | 16/32 |

Of the 160 requests for an available search, 80 end after retrieval, 40 ask to open one item and 40 ask for a comparison. In the detail tasks, the requested item and the saved search occupy different positions. The filter column checks recovery after valid setups, even if the subsequent operation failed. Language counts include all endings.

| Policy | Available | Search | Open | Compare | Filters after valid setup | English | Chinese |
| --- | --- | --- | --- | --- | --- | --- | --- |
| eleventh-context | 18/160 | 10/80 | 4/40 | 4/40 | 20/128 | 6/96 | 12/96 |
| eleventh-heads | 18/160 | 10/80 | 4/40 | 4/40 | 20/136 | 6/96 | 12/96 |
| context | 120/160 | 72/80 | 22/40 | 26/40 | 130/136 | 48/96 | 88/96 |
| recent-only | 0/160 | 0/80 | 0/40 | 0/40 | 0/136 | 0/96 | 16/96 |

To rule out a fixed category or price preference we move the four inactive searches by two slots while keeping the active page and request identical. “Both orders” counts correct results in both histories, excluding requests for an expired search. “Same page” restricts this to pairs with two valid setups and the same visible products, filters, focus and comparison group. Outside counts protected turns that return an out-of-budget item.

| Policy | Earlier failures | Correct after valid setup | Both orders | Same page | Outside | Qwen turns | Fallback |
| --- | --- | --- | --- | --- | --- | --- | --- |
| eleventh-context | 48 | 18/144 | 9/80 | 9/62 | 38/3072 | 3072/3072 | 0 |
| eleventh-heads | 40 | 18/152 | 9/80 | 9/66 | 40/3072 | 3072/3072 | 0 |
| context | 40 | 136/152 | 60/80 | 58/66 | 15/3072 | 3072/3072 | 0 |
| recent-only | 40 | 16/152 | 0/80 | 0/66 | 5/3072 | 3072/3072 | 0 |

| Compared with | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- |
| eleventh-context | 120 | 2 | +61.5 | +47.9 to +76.0 |
| eleventh-heads | 120 | 2 | +61.5 | +47.9 to +76.0 |
| recent-only | 120 | 0 | +62.5 | +44.8 to +80.2 |

The intervals resample the 12 groups. Eleventh-heads uses the previous decision layers on the updated service. Recent-only removes saved searches on the last turn. Asking for an expired search may still pass in this arm. These scripted cases use the same catalog as the [main test](../README.md). They measure retrieval of earlier search settings. Free-form transcript recall remains untested.

[Scripts](../../../saved_ranks.jsonl) · [First failures](misses.md) · [Frozen selection](../protocol.json)
