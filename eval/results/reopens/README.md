# Which search survived the detour?

One earlier category name changes in each pair. The shopper reopens that search, changes its price limit, then moves on. The same later request can require a different category or a question about a search that has fallen out of the four saved slots. All intermediate actions, filters, product references, choices and protected prices must pass.

The [protocol](protocol.json) drew 24 triples from 344 feasible groups among 390 previously unused triples. They contain 67 named categories and 74 across all searches. The [scripts](../../reopen_tasks.jsonl) contain 986 distinct messages, including 384 final requests which remain distinct after masking catalog names, brands, colors and numbers. The audit checks 235,740 earlier requests from this project. The base model's pretraining data are unknown.

## 1,536 paths from 192 distinct setups

![Complete dialogue paths by policy and length](completion.svg)

| Policy | Complete | Rate | 9 turns | 29 turns | English | Chinese | Qwen calls | Fallbacks | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 1021/1536 | 66.5% | 504/768 | 517/768 | 510/768 | 511/768 | 4992 | 0 | 11/4992 |
| context | 1080/1536 | 70.3% | 533/768 | 547/768 | 555/768 | 525/768 | 4992 | 0 | 11/4992 |
| no-spans | 1050/1536 | 68.4% | 517/768 | 533/768 | 532/768 | 518/768 | 4992 | 0 | 18/4992 |
| recent-only | 548/1536 | 35.7% | 271/768 | 277/768 | 267/768 | 281/768 | 4992 | 0 | 15/4992 |

Each policy received 4,992 actual HTTP requests. The runner saves each setup once and uses the observed state for eight alternative endings. Each ending makes a fresh request. An early failure invalidates every path that shares it. Scoring covers 29,184 turns with reused prefixes. Calls, fallbacks and price violations count each real request once. A Qwen forward hook counts model calls. The last column counts protected replies with any item beyond the expected limit.

The parent runs the [previous service](../bindings/README.md) with the same checkpoint and ranker. On the last request alone, no-spans removes the classifiers centered on category mentions. Recent-only removes the saved searches, first decision criterion and earlier groups from the working session.

## Paired changes for the current policy

| Control | Gains | Losses | Difference (pp) | 95% cluster interval (pp) |
| --- | --- | --- | --- | --- |
| parent | 59 | 0 | +3.8 | +2.1 to +5.8 |
| no-spans | 36 | 6 | +2.0 | +0.8 to +3.3 |
| recent-only | 535 | 3 | +34.6 | +30.7 to +38.4 |

The interval uses 10,000 paired resamples of 24 category groups. Each group keeps both languages, phrasings, lengths, return histories and tasks together. These are scripted tests on one catalog. The dialogue paths share inputs.

## Endings and memory

| Policy | Three names | By recency | Saved limit | Active limit | Evicted | Evicted given setup |
| --- | --- | --- | --- | --- | --- | --- |
| parent | 300/384 | 150/384 | 306/384 | 265/384 | 337/384 | 337/352 |
| context | 318/384 | 186/384 | 311/384 | 265/384 | 337/384 | 337/352 |
| no-spans | 297/384 | 186/384 | 316/384 | 251/384 | 329/384 | 329/352 |
| recent-only | 169/384 | 0/384 | 167/384 | 212/384 | 336/384 | 336/352 |

The named search and the saved price refer to different categories. Exactly one of those requests requires clarification in each history. The active limit remains available for both histories. The recency request must resolve to the revised search, which can occupy the first, second or third saved slot.

| Policy | Setups passed | Exact long state | Complete given setup | Common setups | Outside given setup |
| --- | --- | --- | --- | --- | --- |
| parent | 176/192 | 704/704 | 1021/1408 | 1021/1408 | 6/1408 |
| context | 176/192 | 704/704 | 1080/1408 | 1080/1408 | 6/1408 |
| no-spans | 176/192 | 704/704 | 1050/1408 | 1050/1408 | 12/1408 |
| recent-only | 176/192 | 704/704 | 548/1408 | 548/1408 | 10/1408 |

Exact long state checks the order, filters and initial and latest choice criteria of all four saved searches just before the last decision on successful 29-turn setups. State is measured before any intervention. Common setups keeps only paths where both full services passed all earlier turns. The last column counts final budget violations following a correct setup.

| Policy | Both histories | Both lengths | Short only | Long only | Lost in setup |
| --- | --- | --- | --- | --- | --- |
| parent | 453/768 | 497/768 | 7 | 20 | 0 |
| context | 494/768 | 526/768 | 7 | 21 | 0 |
| no-spans | 486/768 | 510/768 | 7 | 23 | 0 |
| recent-only | 106/768 | 266/768 | 5 | 11 | 0 |

Each long path adds 20 product inspections, comparisons and choices after the price change. The first column counts pairs where both versions of the shopper's past lead to correct outcomes. The second requires success with and without the extra product actions. The last column counts short-only successes where the longer dialogue failed before the final request.

See the [first failures](misses.md), [development replays](regression.md) and [evaluation design](../../../docs/planner-evaluation.md).
