# Can the agent tell a new search from a return after changing categories?

One earlier category name changes in each pair. The shopper reopens that search, changes its price limit, then moves on. The same later request can require a different category or a question about a search that has fallen out of the four saved slots. All intermediate actions, filters, product references, choices and protected prices must pass.

The [protocol](protocol.json) drew 24 triples from 160 feasible groups among 206 previously unused triples. They contain 60 named categories and 74 across all searches. The [scripts](../../switch_tasks.jsonl) contain 1,968 distinct messages, including 480 final requests which remain distinct after masking catalog names, brands, colors and numbers. The audit checks 289,136 earlier requests from this project. No two groups share a masked request. The base model's pretraining data are unknown.

## 1,920 paths from 192 distinct setups

![Complete dialogue paths by policy and length](completion.svg)

| Policy | Complete | Rate | 11 turns | 31 turns | English | Chinese | Qwen calls | Fallbacks | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 163/1920 | 8.5% | 152/960 | 11/960 | 20/960 | 143/960 | 5744 | 0 | 139/5760 |
| parser | 271/1920 | 14.1% | 225/960 | 46/960 | 126/960 | 145/960 | 5744 | 0 | 130/5760 |
| context | 266/1920 | 13.9% | 220/960 | 46/960 | 126/960 | 140/960 | 5744 | 0 | 130/5760 |
| recent-only | 157/1920 | 8.2% | 132/960 | 25/960 | 72/960 | 85/960 | 5744 | 0 | 117/5760 |
| without-message | 0/1920 | 0.0% | 0/960 | 0/960 | 0/960 | 0/960 | 5744 | 0 | 334/5760 |

Each policy received 5,760 actual HTTP requests. The runner saves each setup once and uses the observed state for ten alternative endings. Each ending makes a fresh request. An early failure invalidates every path that shares it. Scoring covers 40,320 turns with reused prefixes. Calls, fallbacks and price violations count each real request once. A Qwen forward hook counts model calls. The last column counts protected replies with any item beyond the expected limit.

Parent runs the [previous service](../boundaries/README.md) unchanged. Parser keeps its models and uses the new [price](../../../backend/prices.py) and [stock](../../../backend/shopping_language.py) handling. Context adds a [classifier](../../../backend/review.py) trained on [contrasts](../../switch_examples.py) between a fresh search, a full restoration and a transfer, and between this page and the next. Recent-only takes the context service and removes saved searches and related decision state at the final step. The [protocol](../../reopen_protocol.py) checks the sources, model weights and control builds.

Without-message hides the final request from Qwen alone. The service still processes the original words for category, price, position and other explicit features. The planner retains the same session. Of 1,912 final requests sent to the model, 1,911 changed the proposed plan and 1,525 changed the ordered tool names. The test checks every prompt digest, earlier response and state snapshot. A blank prompt is an artificial intervention. It measures dependence on text and does not simulate a standalone rules policy.

## Paired changes for the current policy

| Control | Gains | Losses | Difference (pp) | 95% cluster interval (pp) |
| --- | --- | --- | --- | --- |
| parent | 123 | 20 | +5.4 | -0.1 to +11.8 |
| parser | 15 | 20 | -0.3 | -3.1 to +2.3 |
| recent-only | 111 | 2 | +5.7 | +3.0 to +8.8 |
| without-message | 266 | 0 | +13.9 | +7.6 to +21.0 |

The interval uses 10,000 paired resamples of 24 category groups. Each group keeps both languages, phrasings, lengths, return histories and tasks together. These are scripted tests on one catalog. The dialogue paths share inputs.

## Decisions with the same parser

Both versions passed every earlier turn on the same inputs below. The original parser does not determine which setups qualify. A correct category requires a search in the intended category. Exact filters include the price and stock condition. An expired search requires a clarification. Completion also requires any requested follow-up on the right products.

| Policy | Turns | Search expected | Category | Exact filters | Expired | Complete |
| --- | --- | --- | --- | --- | --- | --- |
| parser | 11 | 192 | 173 | 168 | 42/48 | 205/240 |
| parser | 31 | 48 | 40 | 39 | 9/12 | 46/60 |
| context | 11 | 192 | 173 | 168 | 42/48 | 205/240 |
| context | 31 | 48 | 40 | 39 | 9/12 | 46/60 |

## Replies outside the expected budget

Every actual price-protected reply counts once. A failure early in a conversation can affect many later replies. The first column counts violations with all preceding turns correct. The next column counts violations after any earlier failed check.

| Policy | Prior turns correct | Earlier failure | All |
| --- | --- | --- | --- |
| parent | 14/1494 | 125/4266 | 139/5760 |
| parser | 16/1930 | 114/3830 | 130/5760 |
| context | 16/1980 | 114/3780 | 130/5760 |
| recent-only | 15/1980 | 102/3780 | 117/5760 |
| without-message | 43/1980 | 291/3780 | 334/5760 |

## Which search supplies the budget?

Both models passed every turn before the last request on these paths. The table checks the source in the proposed plan. When the shopper asks for a missing saved budget, choosing the saved source lets the executor ask about that limit. Unknown means the planner declined to choose a source. Other covers plans that did not propose transferring just a budget. Completion requires the correct tool sequence, filters and products or the correct clarification.

| Policy | Requested | Paths | Right source | Wrong source | Unknown | Other | Complete | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parser | active | 60 | 58 | 0 | 0 | 2 | 56/60 | 0/60 |
| parser | saved | 60 | 51 | 0 | 2 | 7 | 53/60 | 0/60 |
| context | active | 60 | 58 | 0 | 0 | 2 | 56/60 | 0/60 |
| context | saved | 60 | 51 | 0 | 2 | 7 | 53/60 | 0/60 |

## Citing a comparison or requesting another one

Immediately before the last request, all shoppers refer to a pair the service has just compared. Half request another comparison before choosing. The other half ask for a choice alone. Both cases require the exact candidates, criterion, winner and ordered actions.

| Policy | Reached choice | Choose only | Compare then choose | Stored state on long histories |
| --- | --- | --- | --- | --- |
| parent | 26 | 12/12 | 8/14 | 26/96 |
| parser | 38 | 18/18 | 14/20 | 30/96 |
| context | 38 | 18/18 | 14/20 | 32/96 |
| recent-only | 38 | 18/18 | 14/20 | 32/96 |
| without-message | 38 | 18/18 | 14/20 | 32/96 |

The first three columns count distinct setups once, keeping only those that passed through the first comparison. The last column includes every long setup, even after earlier errors. It checks the saved category order, filters and decision criteria before the final request.

| Comparison | Gains after a setup repair | Losses during setup | Before on common setups | After on common setups |
| --- | --- | --- | --- | --- |
| Price and availability parsing | 106 | 0 | 163/200 | 165/200 |
| Model for switching searches and pages | 15 | 20 | 251/300 | 251/300 |
| Both changes | 121 | 20 | 143/180 | 145/180 |

The first two counts require one service to complete the entire path while the other fails before the final request. The remaining columns compare the same final inputs when both services passed the setup. Each setup has ten endings.

## Endings and memory

| Policy | Resume by name | By recency | Saved limit | Active limit | Start fresh | Both intents | Evicted | Evicted given setup |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 30/384 | 28/384 | 35/384 | 36/384 | 34/384 | 24/384 | 33/384 | 33/40 |
| parser | 54/384 | 50/384 | 57/384 | 60/384 | 50/384 | 40/384 | 55/384 | 55/64 |
| context | 54/384 | 48/384 | 55/384 | 59/384 | 50/384 | 40/384 | 54/384 | 54/64 |
| recent-only | 28/384 | 0/384 | 27/384 | 54/384 | 48/384 | 20/384 | 55/384 | 55/64 |
| without-message | 0/384 | 0/384 | 0/384 | 0/384 | 0/384 | 0/384 | 0/384 | 0/64 |

Both intents counts pairs where the service handles both a return by name and a fresh search correctly. The two endings mention the same three categories in the same order and request the same target and follow-up. A fresh search uses a newly stated price without inheriting stock restrictions, even if the older search has expired. The named return and the saved price refer to different categories. Exactly one of those requests requires clarification in each history. The active limit remains available for both histories. The recency request must resolve to the revised search, which can occupy the first, second or third saved slot.

| Policy | Setups passed | Exact long state | Complete given setup | Common setups | Outside given setup |
| --- | --- | --- | --- | --- | --- |
| parent | 20/192 | 20/20 | 163/200 | 143/180 | 8/200 |
| parser | 32/192 | 60/60 | 271/320 | 145/180 | 8/320 |
| context | 32/192 | 60/60 | 266/320 | 145/180 | 8/320 |
| recent-only | 32/192 | 60/60 | 157/320 | 88/180 | 7/320 |
| without-message | 32/192 | 60/60 | 0/320 | 0/180 | 35/320 |

Exact long state checks the order, filters and initial and latest choice criteria of all four saved searches just before the last decision on successful 31-turn setups. State is measured before any intervention. Common setups keeps only paths where all service versions passed all earlier turns. The last column counts final budget violations following a correct setup.

| Policy | Both histories | Both lengths | Short only | Long only | Lost in setup |
| --- | --- | --- | --- | --- | --- |
| parent | 79/960 | 11/960 | 141 | 0 | 141 |
| parser | 132/960 | 46/960 | 179 | 0 | 179 |
| context | 129/960 | 46/960 | 174 | 0 | 174 |
| recent-only | 51/960 | 25/960 | 107 | 0 | 107 |
| without-message | 0/960 | 0/960 | 0 | 0 | 0 |

Each long path adds 20 product inspections, comparisons and choices after the price change. The first column counts pairs where both versions of the shopper's past lead to correct outcomes. The second requires success with and without the extra product actions. The last column counts short-only successes where the longer dialogue failed before the final request.

See [decisions on matched setups](decisions.md), [first failures](misses.md), [development replays](regression.md) and [evaluation design](../../../docs/planner-evaluation.md).
