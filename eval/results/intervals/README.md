# How often does a price expression break a multi-turn search?

One earlier category name changes in each pair. The shopper reopens that search, changes its price limit, then moves on. The same later request can require a different category or a question about a search that has fallen out of the four saved slots. All intermediate actions, filters, product references, choices and protected prices must pass.

The [protocol](protocol.json) drew 24 triples from 267 feasible groups among 313 previously unused triples. They contain 66 named categories and 74 across all searches. The [scripts](../../limit_tasks.jsonl) contain 1,144 distinct messages, including 480 final requests which remain distinct after masking catalog names, brands, colors and numbers. The audit checks 249,122 earlier requests from this project. The base model's pretraining data are unknown.

## 1,920 paths from 192 distinct setups

![Complete dialogue paths by policy and length](completion.svg)

| Policy | Complete | Rate | 9 turns | 29 turns | English | Chinese | Qwen calls | Fallbacks | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pilot | 498/1920 | 25.9% | 273/960 | 225/960 | 391/960 | 107/960 | 5376 | 0 | 66/5376 |
| parent | 758/1920 | 39.5% | 416/960 | 342/960 | 588/960 | 170/960 | 5376 | 0 | 40/5376 |
| context | 1110/1920 | 57.8% | 646/960 | 464/960 | 690/960 | 420/960 | 5376 | 0 | 36/5376 |

Each policy received 5,376 actual HTTP requests. The runner saves each setup once and uses the observed state for ten alternative endings. Each ending makes a fresh request. An early failure invalidates every path that shares it. Scoring covers 36,480 turns with reused prefixes. Calls, fallbacks and price violations count each real request once. A Qwen forward hook counts model calls. The last column counts protected replies with any item beyond the expected limit.

The pilot runs the [earlier service](../reopens/README.md) before the number classifier. The parent runs the [previous service](../limits/README.md). Its model, classifiers, decision code, session storage and ranker are identical to the current service. The [protocol](../../reopen_protocol.py) checks that the only serving code change is in the [price parser](../../../backend/prices.py). The earlier study separately tests removal of memory and local predictions.

## Paired changes for the current policy

| Control | Gains | Losses | Difference (pp) | 95% cluster interval (pp) |
| --- | --- | --- | --- | --- |
| pilot | 614 | 2 | +31.9 | +22.2 to +41.7 |
| parent | 352 | 0 | +18.3 | +9.0 to +28.2 |

The interval uses 10,000 paired resamples of 24 category groups. Each group keeps both languages, phrasings, lengths, return histories and tasks together. These are scripted tests on one catalog. The dialogue paths share inputs.

## Where did the price parser change the outcome?

| Policy | Correct setups | Budget question first | Other setup errors | Complete given both setups |
| --- | --- | --- | --- | --- |
| parent | 92 | 82 | 18 | 758/920 |
| context | 132 | 34 | 26 | 758/920 |

These two services have identical model weights. Each setup counts once in the first three columns. A budget error here means that asking for the price was the first failed check. The final column keeps the 920 paths on which both passed every earlier step. The current version completed 352 paths on which the parent failed during setup. The reverse happened on 0 paths.

## Endings and memory

| Policy | Resume by name | By recency | Saved limit | Active limit | Start fresh | Both intents | Evicted | Evicted given setup |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pilot | 124/384 | 52/384 | 122/384 | 124/384 | 76/384 | 64/384 | 148/384 | 148/152 |
| parent | 156/384 | 136/384 | 166/384 | 165/384 | 135/384 | 120/384 | 182/384 | 182/184 |
| context | 226/384 | 200/384 | 240/384 | 240/384 | 204/384 | 179/384 | 262/384 | 262/264 |

Both intents counts pairs where the service handles both a return by name and a fresh search correctly. The two endings mention the same three categories in the same order and request the same target and follow-up. A fresh search uses a newly stated price without inheriting stock restrictions, even if the older search has expired. The named return and the saved price refer to different categories. Exactly one of those requests requires clarification in each history. The active limit remains available for both histories. The recency request must resolve to the revised search, which can occupy the first, second or third saved slot.

| Policy | Setups passed | Exact long state | Complete given setup | Common setups | Outside given setup |
| --- | --- | --- | --- | --- | --- |
| pilot | 76/192 | 340/340 | 498/760 | 498/760 | 0/760 |
| parent | 92/192 | 420/420 | 758/920 | 625/760 | 0/920 |
| context | 132/192 | 560/560 | 1110/1320 | 625/760 | 0/1320 |

Exact long state checks the order, filters and initial and latest choice criteria of all four saved searches just before the last decision on successful 29-turn setups. State is measured before any intervention. Common setups keeps only paths where all service versions passed all earlier turns. The last column counts final budget violations following a correct setup.

| Policy | Both histories | Both lengths | Short only | Long only | Lost in setup |
| --- | --- | --- | --- | --- | --- |
| pilot | 209/960 | 201/960 | 72 | 24 | 68 |
| parent | 349/960 | 315/960 | 101 | 27 | 85 |
| context | 515/960 | 450/960 | 196 | 14 | 174 |

Each long path adds 20 product inspections, comparisons and choices after the price change. The first column counts pairs where both versions of the shopper's past lead to correct outcomes. The second requires success with and without the extra product actions. The last column counts short-only successes where the longer dialogue failed before the final request.

See [decisions on matched setups](decisions.md), [first failures](misses.md), [development replays](regression.md) and [evaluation design](../../../docs/planner-evaluation.md).
