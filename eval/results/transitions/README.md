# Does the action belong on this page or on an earlier search?

One earlier category name changes in each pair. The shopper reopens that search, changes its price limit, then moves on. The same later request can require a different category or a question about a search that has fallen out of the four saved slots. All intermediate actions, filters, product references, choices and protected prices must pass.

The [protocol](protocol.json) drew 24 triples from 212 feasible groups among 258 previously unused triples. They contain 61 named categories and 74 across all searches. The [scripts](../../transition_tasks.jsonl) contain 1,968 distinct messages, including 480 final requests which remain distinct after masking catalog names, brands, colors and numbers. The audit checks 276,041 earlier requests from this project. No two groups share a masked request. The base model's pretraining data are unknown.

## 1,920 paths from 192 distinct setups

![Complete dialogue paths by policy and length](completion.svg)

| Policy | Complete | Rate | 11 turns | 31 turns | English | Chinese | Qwen calls | Fallbacks | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 123/1920 | 6.4% | 71/960 | 52/960 | 104/960 | 19/960 | 5748 | 0 | 154/5760 |
| parser | 123/1920 | 6.4% | 71/960 | 52/960 | 104/960 | 19/960 | 5748 | 0 | 154/5760 |
| context | 156/1920 | 8.1% | 78/960 | 78/960 | 118/960 | 38/960 | 5748 | 0 | 124/5760 |
| no-spans | 103/1920 | 5.4% | 51/960 | 52/960 | 71/960 | 32/960 | 5748 | 0 | 161/5760 |
| recent-only | 96/1920 | 5.0% | 48/960 | 48/960 | 72/960 | 24/960 | 5748 | 0 | 63/5760 |
| without-message | 2/1920 | 0.1% | 1/960 | 1/960 | 2/960 | 0/960 | 5748 | 0 | 277/5760 |

Each policy received 5,760 actual HTTP requests. The runner saves each setup once and uses the observed state for ten alternative endings. Each ending makes a fresh request. An early failure invalidates every path that shares it. Scoring covers 40,320 turns with reused prefixes. Calls, fallbacks and price violations count each real request once. A Qwen forward hook counts model calls. The last column counts protected replies with any item beyond the expected limit.

The parent runs the [previous service](../reviews/README.md). The parser control uses that same service with updated [amount](../../../backend/prices.py) and [availability](../../../backend/shopping_language.py) validation. The context service also runs the [new action model](../../../backend/review.py) on the same Qwen states. No-spans removes the local category, source and ordinal classifiers for the final request while retaining the new action model. Recent-only takes the context service and removes saved searches and related decision state at the final step. The [protocol](../../reopen_protocol.py) checks the sources, model weights and control builds.

Without-message hides the final request from Qwen alone. The service still processes the original words for category, price, position and other explicit features. The planner retains the same session. Of 1,912 final requests sent to the model, 1,910 changed the proposed plan and 1,446 changed the ordered tool names. The test checks every prompt digest, earlier response and state snapshot. A blank prompt is an artificial intervention. It measures dependence on text and does not simulate a standalone rules policy.

## Paired changes for the current policy

| Control | Gains | Losses | Difference (pp) | 95% cluster interval (pp) |
| --- | --- | --- | --- | --- |
| parent | 33 | 0 | +1.7 | +0.2 to +4.0 |
| parser | 33 | 0 | +1.7 | +0.2 to +4.0 |
| no-spans | 55 | 2 | +2.8 | +0.6 to +5.2 |
| recent-only | 60 | 0 | +3.1 | +0.7 to +5.7 |
| without-message | 154 | 0 | +8.0 | +2.0 to +14.8 |

The interval uses 10,000 paired resamples of 24 category groups. Each group keeps both languages, phrasings, lengths, return histories and tasks together. These are scripted tests on one catalog. The dialogue paths share inputs.

## Citing a comparison or requesting another one

Immediately before the last request, all shoppers refer to a pair the service has just compared. Half request another comparison before choosing. The other half ask for a choice alone. Both cases require the exact candidates, criterion, winner and ordered actions.

| Policy | Reached choice | Choose only | Compare then choose | Stored state on long histories |
| --- | --- | --- | --- | --- |
| parent | 18 | 18/18 | 0/0 | 26/96 |
| parser | 18 | 18/18 | 0/0 | 26/96 |
| context | 20 | 20/20 | 0/0 | 27/96 |
| no-spans | 20 | 20/20 | 0/0 | 27/96 |
| recent-only | 20 | 20/20 | 0/0 | 27/96 |
| without-message | 20 | 20/20 | 0/0 | 27/96 |

The first three columns count distinct setups once, keeping only those that passed through the first comparison. The last column includes every long setup, even after earlier errors. It checks the saved category order, filters and decision criteria before the final request.

| Comparison | Gains after a setup repair | Losses during setup | Before on common setups | After on common setups |
| --- | --- | --- | --- | --- |
| Filter grammar | 0 | 0 | 123/180 | 123/180 |
| Action model | 19 | 0 | 123/180 | 137/180 |
| Both | 19 | 0 | 123/180 | 137/180 |

The first two counts require one service to complete the entire path while the other fails before the final request. The remaining columns compare the same final inputs when both services passed the setup. Each setup has ten endings.

## Endings and memory

| Policy | Resume by name | By recency | Saved limit | Active limit | Start fresh | Both intents | Evicted | Evicted given setup |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 24/384 | 24/384 | 27/384 | 32/384 | 16/384 | 16/384 | 30/384 | 30/36 |
| parser | 24/384 | 24/384 | 27/384 | 32/384 | 16/384 | 16/384 | 30/384 | 30/36 |
| context | 38/384 | 32/384 | 30/384 | 36/384 | 20/384 | 20/384 | 40/384 | 40/40 |
| no-spans | 20/384 | 8/384 | 30/384 | 27/384 | 18/384 | 8/384 | 28/384 | 28/40 |
| recent-only | 20/384 | 0/384 | 20/384 | 36/384 | 20/384 | 10/384 | 40/384 | 40/40 |
| without-message | 2/384 | 0/384 | 0/384 | 0/384 | 0/384 | 0/384 | 2/384 | 2/40 |

Both intents counts pairs where the service handles both a return by name and a fresh search correctly. The two endings mention the same three categories in the same order and request the same target and follow-up. A fresh search uses a newly stated price without inheriting stock restrictions, even if the older search has expired. The named return and the saved price refer to different categories. Exactly one of those requests requires clarification in each history. The active limit remains available for both histories. The recency request must resolve to the revised search, which can occupy the first, second or third saved slot.

| Policy | Setups passed | Exact long state | Complete given setup | Common setups | Outside given setup |
| --- | --- | --- | --- | --- | --- |
| parent | 18/192 | 80/80 | 123/180 | 123/180 | 8/180 |
| parser | 18/192 | 80/80 | 123/180 | 123/180 | 8/180 |
| context | 20/192 | 100/100 | 156/200 | 137/180 | 2/200 |
| no-spans | 20/192 | 100/100 | 103/200 | 87/180 | 12/200 |
| recent-only | 20/192 | 100/100 | 96/200 | 84/180 | 0/200 |
| without-message | 20/192 | 100/100 | 2/200 | 2/180 | 14/200 |

Exact long state checks the order, filters and initial and latest choice criteria of all four saved searches just before the last decision on successful 31-turn setups. State is measured before any intervention. Common setups keeps only paths where all service versions passed all earlier turns. The last column counts final budget violations following a correct setup.

| Policy | Both histories | Both lengths | Short only | Long only | Lost in setup |
| --- | --- | --- | --- | --- | --- |
| parent | 57/960 | 52/960 | 19 | 0 | 19 |
| parser | 57/960 | 52/960 | 19 | 0 | 19 |
| context | 72/960 | 78/960 | 0 | 0 | 0 |
| no-spans | 44/960 | 51/960 | 0 | 1 | 0 |
| recent-only | 28/960 | 48/960 | 0 | 0 | 0 |
| without-message | 0/960 | 1/960 | 0 | 0 | 0 |

Each long path adds 20 product inspections, comparisons and choices after the price change. The first column counts pairs where both versions of the shopper's past lead to correct outcomes. The second requires success with and without the extra product actions. The last column counts short-only successes where the longer dialogue failed before the final request.

See [decisions on matched setups](decisions.md), [first failures](misses.md), [development replays](regression.md) and [evaluation design](../../../docs/planner-evaluation.md).
