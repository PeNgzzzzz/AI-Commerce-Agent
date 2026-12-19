# Can a price edit survive 37 intervening turns?

We reuse the 12 pairs and the saved-price requests from the [16-turn budget study](../prices/README.md). This is a stress test on related inputs. The two 40-turn sessions in a pair have identical requests except for the dollar amount at turn two. During three interruptions the shopper makes six more price changes for other categories. The active search ends with a third price. Turn 40 asks for just the earlier category’s revised limit, leaving out its stock filter.

| Policy | Complete | Final after valid setup | Both amounts | Both after valid setups | Both after identical responses |
| --- | --- | --- | --- | --- | --- |
| eleventh-context | 56/96 | 56/60 | 28/48 | 28/30 | 28/30 |
| eleventh-heads | 58/96 | 58/60 | 29/48 | 29/30 | 29/30 |
| context | 58/96 | 58/60 | 29/48 | 29/30 | 29/30 |
| recent-only | 0/96 | 0/60 | 0/48 | 0/30 | 0/30 |

The paired score requires all 40 turns to pass for each value in the same language and style. The last column restricts the preceding one to histories whose archived responses also match on turns 3–39. This includes tools, page contents, filters and choices. The compact records omit generated prose. A failure in either setup counts against the unconditioned pair score.

| Policy | Outside | Qwen turns | Fallbacks |
| --- | --- | --- | --- |
| eleventh-context | 26/3840 | 3840/3840 | 0 |
| eleventh-heads | 24/3840 | 3838/3840 | 0 |
| context | 20/3840 | 3838/3840 | 0 |
| recent-only | 25/3840 | 3838/3840 | 0 |

| Compared with | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- |
| eleventh-context | 2 | 0 | +2.1 | +0.0 to +6.2 |
| eleventh-heads | 0 | 0 | +0.0 | +0.0 to +0.0 |
| recent-only | 58 | 0 | +60.4 | +50.0 to +70.8 |

Outside counts turns with a product beyond the requested limit. Intervals resample all sessions from the same category pair together. Eleventh-heads uses the earlier decision layers on the updated service. Recent-only removes saved searches on the final turn.

[Scripts](../../../distant_edits.jsonl) · [First failures](misses.md) · [Selection](../protocol.json)
