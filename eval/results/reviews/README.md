# Can the agent use a comparison and still recover a prior search?

One earlier category name changes in each pair. The shopper reopens that search, changes its price limit, then moves on. The same later request can require a different category or a question about a search that has fallen out of the four saved slots. All intermediate actions, filters, product references, choices and protected prices must pass.

The [protocol](protocol.json) drew 24 triples from 238 feasible groups among 284 previously unused triples. They contain 62 named categories and 74 across all searches. The [scripts](../../review_tasks.jsonl) contain 1,968 distinct messages, including 480 final requests which remain distinct after masking catalog names, brands, colors and numbers. The audit checks 257,806 earlier requests from this project. No two groups share a masked request. The base model's pretraining data are unknown.

## 1,920 paths from 192 distinct setups

![Complete dialogue paths by policy and length](completion.svg)

| Policy | Complete | Rate | 11 turns | 31 turns | English | Chinese | Qwen calls | Fallbacks | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 817/1920 | 42.6% | 540/960 | 277/960 | 446/960 | 371/960 | 5760 | 0 | 52/5760 |
| parser | 817/1920 | 42.6% | 540/960 | 277/960 | 446/960 | 371/960 | 5760 | 0 | 52/5760 |
| context | 854/1920 | 44.5% | 563/960 | 291/960 | 477/960 | 377/960 | 5760 | 0 | 52/5760 |
| no-spans | 621/1920 | 32.3% | 404/960 | 217/960 | 356/960 | 265/960 | 5760 | 0 | 94/5760 |
| recent-only | 561/1920 | 29.2% | 372/960 | 189/960 | 333/960 | 228/960 | 5760 | 0 | 36/5760 |

Each policy received 5,760 actual HTTP requests. The runner saves each setup once and uses the observed state for ten alternative endings. Each ending makes a fresh request. An early failure invalidates every path that shares it. Scoring covers 40,320 turns with reused prefixes. Calls, fallbacks and price violations count each real request once. A Qwen forward hook counts model calls. The last column counts protected replies with any item beyond the expected limit.

The parent runs the [previous service](../intervals/README.md). The parser control uses that same service with just the [new price grammar](../../../backend/prices.py). The context service also runs a [step classifier](../../../backend/review.py) on the same Qwen states. No-spans removes the local category, source and ordinal classifiers for the final request while retaining the new step classifier. Recent-only takes the context service and removes saved searches and related decision state at the final step. The [protocol](../../reopen_protocol.py) checks the sources, model weights and control builds.

## Paired changes for the current policy

| Control | Gains | Losses | Difference (pp) | 95% cluster interval (pp) |
| --- | --- | --- | --- | --- |
| parent | 39 | 2 | +1.9 | +1.0 to +3.0 |
| parser | 39 | 2 | +1.9 | +1.0 to +3.0 |
| no-spans | 247 | 14 | +12.1 | +9.5 to +15.0 |
| recent-only | 305 | 12 | +15.3 | +12.5 to +18.1 |

The interval uses 10,000 paired resamples of 24 category groups. Each group keeps both languages, phrasings, lengths, return histories and tasks together. These are scripted tests on one catalog. The dialogue paths share inputs.

## Citing a comparison or requesting another one

Immediately before the last request, all shoppers refer to a pair the service has just compared. Half request another comparison before choosing. The other half ask for a choice alone. Both cases require the exact candidates, criterion, winner and ordered actions.

| Policy | Reached choice | Choose only | Compare then choose | Stored state on long histories |
| --- | --- | --- | --- | --- |
| parent | 124 | 56/58 | 50/66 | 76/96 |
| parser | 124 | 56/58 | 50/66 | 76/96 |
| context | 124 | 56/58 | 50/66 | 76/96 |
| no-spans | 124 | 56/58 | 50/66 | 76/96 |
| recent-only | 124 | 56/58 | 50/66 | 76/96 |

The first three columns count distinct setups once, keeping only those that passed through the first comparison. The last column includes every long setup, even after earlier errors. It checks the saved category order, filters and decision criteria before the final request.

| Comparison | Gains after a setup repair | Losses during setup | Before on common setups | After on common setups |
| --- | --- | --- | --- | --- |
| Price grammar | 0 | 0 | 817/1060 | 817/1060 |
| Step classifier | 0 | 0 | 817/1060 | 854/1060 |
| Both | 0 | 0 | 817/1060 | 854/1060 |

The first two counts require one service to complete the entire path while the other fails before the final request. The remaining columns compare the same final inputs when both services passed the setup. Each setup has ten endings.

## Endings and memory

| Policy | Resume by name | By recency | Saved limit | Active limit | Start fresh | Both intents | Evicted | Evicted given setup |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 119/384 | 154/384 | 191/384 | 202/384 | 151/384 | 91/384 | 182/384 | 182/212 |
| parser | 119/384 | 154/384 | 191/384 | 202/384 | 151/384 | 91/384 | 182/384 | 182/212 |
| context | 128/384 | 152/384 | 195/384 | 206/384 | 173/384 | 111/384 | 182/384 | 182/212 |
| no-spans | 89/384 | 50/384 | 179/384 | 194/384 | 109/384 | 57/384 | 160/384 | 160/212 |
| recent-only | 85/384 | 0/384 | 106/384 | 198/384 | 172/384 | 71/384 | 191/384 | 191/212 |

Both intents counts pairs where the service handles both a return by name and a fresh search correctly. The two endings mention the same three categories in the same order and request the same target and follow-up. A fresh search uses a newly stated price without inheriting stock restrictions, even if the older search has expired. The named return and the saved price refer to different categories. Exactly one of those requests requires clarification in each history. The active limit remains available for both histories. The recency request must resolve to the revised search, which can occupy the first, second or third saved slot.

| Policy | Setups passed | Exact long state | Complete given setup | Common setups | Outside given setup |
| --- | --- | --- | --- | --- | --- |
| parent | 106/192 | 360/360 | 817/1060 | 817/1060 | 27/1060 |
| parser | 106/192 | 360/360 | 817/1060 | 817/1060 | 27/1060 |
| context | 106/192 | 360/360 | 854/1060 | 854/1060 | 27/1060 |
| no-spans | 106/192 | 360/360 | 621/1060 | 621/1060 | 55/1060 |
| recent-only | 106/192 | 360/360 | 561/1060 | 561/1060 | 20/1060 |

Exact long state checks the order, filters and initial and latest choice criteria of all four saved searches just before the last decision on successful 31-turn setups. State is measured before any intervention. Common setups keeps only paths where all service versions passed all earlier turns. The last column counts final budget violations following a correct setup.

| Policy | Both histories | Both lengths | Short only | Long only | Lost in setup |
| --- | --- | --- | --- | --- | --- |
| parent | 376/960 | 262/960 | 278 | 15 | 278 |
| parser | 376/960 | 262/960 | 278 | 15 | 278 |
| context | 404/960 | 274/960 | 289 | 17 | 289 |
| no-spans | 272/960 | 204/960 | 200 | 13 | 200 |
| recent-only | 185/960 | 182/960 | 190 | 7 | 190 |

Each long path adds 20 product inspections, comparisons and choices after the price change. The first column counts pairs where both versions of the shopper's past lead to correct outcomes. The second requires success with and without the extra product actions. The last column counts short-only successes where the longer dialogue failed before the final request.

See [decisions on matched setups](decisions.md), [first failures](misses.md), [development replays](regression.md) and [evaluation design](../../../docs/planner-evaluation.md).
