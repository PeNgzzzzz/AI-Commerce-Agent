# Is that number a saved search or a product?

One earlier category name changes in each pair. The shopper reopens that search, changes its price limit, then moves on. The same later request can require a different category or a question about a search that has fallen out of the four saved slots. All intermediate actions, filters, product references, choices and protected prices must pass.

The [protocol](protocol.json) drew 24 triples from 315 feasible groups among 361 previously unused triples. They contain 64 named categories and 74 across all searches. The [scripts](../../ordinal_tasks.jsonl) contain 1,048 distinct messages, including 384 final requests which remain distinct after masking catalog names, brands, colors and numbers. The audit checks 246,960 earlier requests from this project. The base model's pretraining data are unknown.

## 1,536 paths from 192 distinct setups

![Complete dialogue paths by policy and length](completion.svg)

| Policy | Complete | Rate | 9 turns | 29 turns | English | Chinese | Qwen calls | Fallbacks | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 598/1536 | 38.9% | 300/768 | 298/768 | 333/768 | 265/768 | 4960 | 0 | 37/4992 |
| context | 782/1536 | 50.9% | 390/768 | 392/768 | 424/768 | 358/768 | 4960 | 0 | 20/4992 |
| no-spans | 605/1536 | 39.4% | 303/768 | 302/768 | 325/768 | 280/768 | 4960 | 0 | 32/4992 |
| recent-only | 391/1536 | 25.5% | 194/768 | 197/768 | 217/768 | 174/768 | 4960 | 0 | 21/4992 |

Each policy received 4,992 actual HTTP requests. The runner saves each setup once and uses the observed state for eight alternative endings. Each ending makes a fresh request. An early failure invalidates every path that shares it. Scoring covers 29,184 turns with reused prefixes. Calls, fallbacks and price violations count each real request once. A Qwen forward hook counts model calls. The last column counts protected replies with any item beyond the expected limit.

The parent runs the [previous service](../reopens/README.md) with the same transformer, prior readouts and ranker. The new ordinal readout learned from 11,978 inputs with 22,023 labeled numbers. On the final request alone, no-spans removes predictions centered on ordinals and category mentions. Recent-only removes the saved searches, first decision criterion and earlier groups from the working session.

## Paired changes for the current policy

| Control | Gains | Losses | Difference (pp) | 95% cluster interval (pp) |
| --- | --- | --- | --- | --- |
| parent | 184 | 0 | +12.0 | +7.6 to +17.1 |
| no-spans | 181 | 4 | +11.5 | +7.6 to +16.0 |
| recent-only | 399 | 8 | +25.5 | +19.2 to +31.6 |

The interval uses 10,000 paired resamples of 24 category groups. Each group keeps both languages, phrasings, lengths, return histories and tasks together. These are scripted tests on one catalog. The dialogue paths share inputs.

## Endings and memory

| Policy | Three names | By recency | Saved limit | Active limit | Evicted | Evicted given setup |
| --- | --- | --- | --- | --- | --- | --- |
| parent | 172/384 | 88/384 | 177/384 | 161/384 | 195/384 | 195/220 |
| context | 181/384 | 210/384 | 202/384 | 189/384 | 208/384 | 208/228 |
| no-spans | 165/384 | 88/384 | 186/384 | 166/384 | 197/384 | 197/228 |
| recent-only | 110/384 | 0/384 | 101/384 | 180/384 | 211/384 | 211/228 |

The named search and the saved price refer to different categories. Exactly one of those requests requires clarification in each history. The active limit remains available for both histories. The recency request must resolve to the revised search, which can occupy the first, second or third saved slot.

| Policy | Setups passed | Exact long state | Complete given setup | Common setups | Outside given setup |
| --- | --- | --- | --- | --- | --- |
| parent | 110/192 | 432/448 | 598/880 | 598/880 | 19/880 |
| context | 114/192 | 448/464 | 782/912 | 750/880 | 9/912 |
| no-spans | 114/192 | 448/464 | 605/912 | 581/880 | 20/912 |
| recent-only | 114/192 | 448/464 | 391/912 | 375/880 | 7/912 |

Exact long state checks the order, filters and initial and latest choice criteria of all four saved searches just before the last decision on successful 29-turn setups. State is measured before any intervention. Common setups keeps only paths where both full services passed all earlier turns. The last column counts final budget violations following a correct setup.

| Policy | Both histories | Both lengths | Short only | Long only | Lost in setup |
| --- | --- | --- | --- | --- | --- |
| parent | 264/768 | 280/768 | 20 | 18 | 0 |
| context | 367/768 | 374/768 | 16 | 18 | 0 |
| no-spans | 266/768 | 285/768 | 18 | 17 | 0 |
| recent-only | 90/768 | 190/768 | 4 | 7 | 0 |

Each long path adds 20 product inspections, comparisons and choices after the price change. The first column counts pairs where both versions of the shopper's past lead to correct outcomes. The second requires success with and without the extra product actions. The last column counts short-only successes where the longer dialogue failed before the final request.

See [decisions on matched setups](decisions.md), [first failures](misses.md), [development replays](regression.md) and [evaluation design](../../../docs/planner-evaluation.md).
