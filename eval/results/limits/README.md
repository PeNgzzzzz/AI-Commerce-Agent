# Can the shopper start over without losing the option to resume?

One earlier category name changes in each pair. The shopper reopens that search, changes its price limit, then moves on. The same later request can require a different category or a question about a search that has fallen out of the four saved slots. All intermediate actions, filters, product references, choices and protected prices must pass.

The [protocol](protocol.json) drew 24 triples from 291 feasible groups among 337 previously unused triples. They contain 66 named categories and 74 across all searches. The [scripts](../../limit_tasks.jsonl) contain 1,164 distinct messages, including 480 final requests which remain distinct after masking catalog names, brands, colors and numbers. The audit checks 248,005 earlier requests from this project. The base model's pretraining data are unknown.

## 1,920 paths from 192 distinct setups

![Complete dialogue paths by policy and length](completion.svg)

| Policy | Complete | Rate | 9 turns | 29 turns | English | Chinese | Qwen calls | Fallbacks | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pilot | 594/1920 | 30.9% | 296/960 | 298/960 | 433/960 | 161/960 | 5376 | 0 | 48/5376 |
| parent | 699/1920 | 36.4% | 350/960 | 349/960 | 491/960 | 208/960 | 5376 | 0 | 30/5376 |
| context | 1034/1920 | 53.9% | 519/960 | 515/960 | 596/960 | 438/960 | 5376 | 0 | 30/5376 |
| no-spans | 846/1920 | 44.1% | 422/960 | 424/960 | 481/960 | 365/960 | 5376 | 0 | 52/5376 |
| recent-only | 624/1920 | 32.5% | 301/960 | 323/960 | 372/960 | 252/960 | 5376 | 0 | 4/5376 |

Each policy received 5,376 actual HTTP requests. The runner saves each setup once and uses the observed state for ten alternative endings. Each ending makes a fresh request. An early failure invalidates every path that shares it. Scoring covers 36,480 turns with reused prefixes. Calls, fallbacks and price violations count each real request once. A Qwen forward hook counts model calls. The last column counts protected replies with any item beyond the expected limit.

The pilot runs the [earlier service](../reopens/README.md) before the number classifier. The parent runs the [previous service](../ordinals/README.md) with the same transformer, readouts and ranker as the current service. The comparison includes changes in combining action scores, interpreting monetary amounts and deciding which requests reach Qwen. On the final request alone, no-spans removes predictions centered on ordinals and category mentions. Recent-only removes the saved searches, first decision criterion and earlier groups from the working session.

## Paired changes for the current policy

| Control | Gains | Losses | Difference (pp) | 95% cluster interval (pp) |
| --- | --- | --- | --- | --- |
| pilot | 443 | 3 | +22.9 | +14.4 to +31.9 |
| parent | 335 | 0 | +17.4 | +9.7 to +25.8 |
| no-spans | 191 | 3 | +9.8 | +6.6 to +13.3 |
| recent-only | 416 | 6 | +21.4 | +16.0 to +26.6 |

The interval uses 10,000 paired resamples of 24 category groups. Each group keeps both languages, phrasings, lengths, return histories and tasks together. These are scripted tests on one catalog. The dialogue paths share inputs.

## Endings and memory

| Policy | Resume by name | By recency | Saved limit | Active limit | Start fresh | Both intents | Evicted | Evicted given setup |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pilot | 151/384 | 82/384 | 138/384 | 137/384 | 86/384 | 71/384 | 174/384 | 174/176 |
| parent | 159/384 | 136/384 | 154/384 | 160/384 | 90/384 | 75/384 | 182/384 | 182/184 |
| context | 222/384 | 194/384 | 214/384 | 216/384 | 188/384 | 171/384 | 246/384 | 246/248 |
| no-spans | 208/384 | 120/384 | 191/384 | 191/384 | 136/384 | 120/384 | 238/384 | 238/248 |
| recent-only | 124/384 | 0/384 | 122/384 | 194/384 | 184/384 | 92/384 | 246/384 | 246/248 |

Both intents counts pairs where the service handles both a return by name and a fresh search correctly. The two endings mention the same three categories in the same order and request the same target and follow-up. A fresh search uses a newly stated price without inheriting stock restrictions, even if the older search has expired. The named return and the saved price refer to different categories. Exactly one of those requests requires clarification in each history. The active limit remains available for both histories. The recency request must resolve to the revised search, which can occupy the first, second or third saved slot.

| Policy | Setups passed | Exact long state | Complete given setup | Common setups | Outside given setup |
| --- | --- | --- | --- | --- | --- |
| pilot | 88/192 | 440/440 | 594/880 | 594/880 | 12/880 |
| parent | 92/192 | 460/460 | 699/920 | 666/880 | 4/920 |
| context | 124/192 | 620/620 | 1034/1240 | 725/880 | 6/1240 |
| no-spans | 124/192 | 620/620 | 846/1240 | 602/880 | 25/1240 |
| recent-only | 124/192 | 620/620 | 624/1240 | 446/880 | 0/1240 |

Exact long state checks the order, filters and initial and latest choice criteria of all four saved searches just before the last decision on successful 29-turn setups. State is measured before any intervention. Common setups keeps only paths where all service versions passed all earlier turns. The last column counts final budget violations following a correct setup.

| Policy | Both histories | Both lengths | Short only | Long only | Lost in setup |
| --- | --- | --- | --- | --- | --- |
| pilot | 256/960 | 287/960 | 9 | 11 | 0 |
| parent | 317/960 | 340/960 | 10 | 9 | 0 |
| context | 481/960 | 501/960 | 18 | 14 | 0 |
| no-spans | 365/960 | 409/960 | 13 | 15 | 0 |
| recent-only | 189/960 | 297/960 | 4 | 26 | 0 |

Each long path adds 20 product inspections, comparisons and choices after the price change. The first column counts pairs where both versions of the shopper's past lead to correct outcomes. The second requires success with and without the extra product actions. The last column counts short-only successes where the longer dialogue failed before the final request.

See [decisions on matched setups](decisions.md), [first failures](misses.md), [development replays](regression.md) and [evaluation design](../../../docs/planner-evaluation.md).
