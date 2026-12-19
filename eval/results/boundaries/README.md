# Can a shopper switch categories and recover the right constraints?

One earlier category name changes in each pair. The shopper reopens that search, changes its price limit, then moves on. The same later request can require a different category or a question about a search that has fallen out of the four saved slots. All intermediate actions, filters, product references, choices and protected prices must pass.

The [protocol](protocol.json) drew 24 triples from 185 feasible groups among 231 previously unused triples. They contain 62 named categories and 74 across all searches. The [scripts](../../boundary_tasks.jsonl) contain 1,968 distinct messages, including 480 final requests which remain distinct after masking catalog names, brands, colors and numbers. The audit checks 279,821 earlier requests from this project. No two groups share a masked request. The base model's pretraining data are unknown.

## 1,920 paths from 192 distinct setups

![Complete dialogue paths by policy and length](completion.svg)

| Policy | Complete | Rate | 11 turns | 31 turns | English | Chinese | Qwen calls | Fallbacks | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 251/1920 | 13.1% | 134/960 | 117/960 | 235/960 | 16/960 | 5760 | 0 | 163/5760 |
| parser | 312/1920 | 16.2% | 224/960 | 88/960 | 216/960 | 96/960 | 5760 | 0 | 158/5760 |
| prior-heads | 379/1920 | 19.7% | 241/960 | 138/960 | 277/960 | 102/960 | 5760 | 0 | 134/5760 |
| context | 385/1920 | 20.1% | 245/960 | 140/960 | 281/960 | 104/960 | 5760 | 0 | 132/5760 |
| no-spans | 260/1920 | 13.5% | 166/960 | 94/960 | 189/960 | 71/960 | 5760 | 0 | 197/5760 |
| recent-only | 226/1920 | 11.8% | 144/960 | 82/960 | 164/960 | 62/960 | 5760 | 0 | 94/5760 |
| without-message | 0/1920 | 0.0% | 0/960 | 0/960 | 0/960 | 0/960 | 5760 | 0 | 332/5760 |

Each policy received 5,760 actual HTTP requests. The runner saves each setup once and uses the observed state for ten alternative endings. Each ending makes a fresh request. An early failure invalidates every path that shares it. Scoring covers 40,320 turns with reused prefixes. Calls, fallbacks and price violations count each real request once. A Qwen forward hook counts model calls. The last column counts protected replies with any item beyond the expected limit.

The parent runs [transitions](../transitions/README.md) unchanged. The parser control runs [reviews](../reviews/README.md) with updated [price](../../../backend/prices.py) and [availability](../../../backend/shopping_language.py) parsing. Prior-heads uses the same parser and switches to the [action and category models](../../../backend/review.py) from transitions. Context also predicts the owner of a budget using [paired examples](../../source_examples.py). No-spans removes the local category, source and ordinal classifiers for the final request while retaining the new action model. Recent-only takes the context service and removes saved searches and related decision state at the final step. The [protocol](../../reopen_protocol.py) checks the sources, model weights and control builds.

Without-message hides the final request from Qwen alone. The service still processes the original words for category, price, position and other explicit features. The planner retains the same session. Of 1,920 final requests sent to the model, 1,915 changed the proposed plan and 1,509 changed the ordered tool names. The test checks every prompt digest, earlier response and state snapshot. A blank prompt is an artificial intervention. It measures dependence on text and does not simulate a standalone rules policy.

## Paired changes for the current policy

| Control | Gains | Losses | Difference (pp) | 95% cluster interval (pp) |
| --- | --- | --- | --- | --- |
| parent | 134 | 0 | +7.0 | +2.1 to +12.6 |
| parser | 73 | 0 | +3.8 | +1.3 to +6.9 |
| prior-heads | 6 | 0 | +0.3 | +0.0 to +0.7 |
| no-spans | 125 | 0 | +6.5 | +3.2 to +10.2 |
| recent-only | 159 | 0 | +8.3 | +4.5 to +12.3 |
| without-message | 385 | 0 | +20.1 | +10.7 to +30.0 |

The interval uses 10,000 paired resamples of 24 category groups. Each group keeps both languages, phrasings, lengths, return histories and tasks together. These are scripted tests on one catalog. The dialogue paths share inputs.

## Decisions with the same parser

All three versions passed every earlier turn on the same inputs below. The original parser does not determine which setups qualify. A correct category requires a search in the intended category. Exact filters include the price and stock condition. An expired search requires a clarification. Completion also requires any requested follow-up on the right products.

| Policy | Turns | Search expected | Category | Exact filters | Expired | Complete |
| --- | --- | --- | --- | --- | --- | --- |
| parser | 11 | 224 | 191 | 186 | 51/56 | 224/280 |
| parser | 31 | 88 | 75 | 73 | 20/22 | 88/110 |
| prior-heads | 11 | 224 | 196 | 193 | 54/56 | 241/280 |
| prior-heads | 31 | 88 | 78 | 76 | 21/22 | 95/110 |
| context | 11 | 224 | 200 | 197 | 54/56 | 245/280 |
| context | 31 | 88 | 79 | 77 | 21/22 | 96/110 |

## Replies outside the expected budget

Every actual price-protected reply counts once. A failure early in a conversation can affect many later replies. The first column counts violations with all preceding turns correct. The next column counts violations after any earlier failed check.

| Policy | Prior turns correct | Earlier failure | All |
| --- | --- | --- | --- |
| parent | 4/1594 | 159/4166 | 163/5760 |
| parser | 13/2070 | 145/3690 | 158/5760 |
| prior-heads | 12/2212 | 122/3548 | 134/5760 |
| context | 12/2212 | 120/3548 | 132/5760 |
| no-spans | 34/2212 | 163/3548 | 197/5760 |
| recent-only | 12/2212 | 82/3548 | 94/5760 |
| without-message | 66/2212 | 266/3548 | 332/5760 |

## Which search supplies the budget?

Both models passed every turn before the last request on these paths. The table checks the source in the proposed plan. When the shopper asks for a missing saved budget, choosing the saved source lets the executor ask about that limit. Unknown means the planner declined to choose a source. Other covers plans that did not propose transferring just a budget. Completion requires the correct tool sequence, filters and products or the correct clarification.

| Policy | Requested | Paths | Right source | Wrong source | Unknown | Other | Complete | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prior-heads | active | 88 | 74 | 2 | 3 | 9 | 73/88 | 0/88 |
| prior-heads | saved | 88 | 71 | 0 | 9 | 8 | 80/88 | 2/88 |
| context | active | 88 | 79 | 0 | 0 | 9 | 78/88 | 0/88 |
| context | saved | 88 | 74 | 0 | 6 | 8 | 81/88 | 2/88 |

## Citing a comparison or requesting another one

Immediately before the last request, all shoppers refer to a pair the service has just compared. Half request another comparison before choosing. The other half ask for a choice alone. Both cases require the exact candidates, criterion, winner and ordered actions.

| Policy | Reached choice | Choose only | Compare then choose | Stored state on long histories |
| --- | --- | --- | --- | --- |
| parent | 30 | 26/26 | 4/4 | 22/96 |
| parser | 39 | 32/32 | 7/7 | 31/96 |
| prior-heads | 44 | 36/36 | 8/8 | 33/96 |
| context | 44 | 36/36 | 8/8 | 33/96 |
| no-spans | 44 | 36/36 | 8/8 | 33/96 |
| recent-only | 44 | 36/36 | 8/8 | 33/96 |
| without-message | 44 | 36/36 | 8/8 | 33/96 |

The first three columns count distinct setups once, keeping only those that passed through the first comparison. The last column includes every long setup, even after earlier errors. It checks the saved category order, filters and decision criteria before the final request.

| Comparison | Gains after a setup repair | Losses during setup | Before on common setups | After on common setups |
| --- | --- | --- | --- | --- |
| Price and availability parsing | 124 | 0 | 251/300 | 255/300 |
| Action and category models | 43 | 0 | 312/390 | 336/390 |
| Price source model | 0 | 0 | 379/440 | 385/440 |
| All model changes | 44 | 0 | 312/390 | 341/390 |

The first two counts require one service to complete the entire path while the other fails before the final request. The remaining columns compare the same final inputs when both services passed the setup. Each setup has ten endings.

## Endings and memory

| Policy | Resume by name | By recency | Saved limit | Active limit | Start fresh | Both intents | Evicted | Evicted given setup |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 52/384 | 48/384 | 54/384 | 49/384 | 48/384 | 40/384 | 56/384 | 56/60 |
| parser | 60/384 | 52/384 | 69/384 | 65/384 | 66/384 | 50/384 | 71/384 | 71/78 |
| prior-heads | 80/384 | 70/384 | 80/384 | 73/384 | 76/384 | 68/384 | 84/384 | 84/88 |
| context | 80/384 | 70/384 | 81/384 | 78/384 | 76/384 | 68/384 | 84/384 | 84/88 |
| no-spans | 40/384 | 46/384 | 67/384 | 67/384 | 40/384 | 32/384 | 56/384 | 56/88 |
| recent-only | 42/384 | 0/384 | 42/384 | 66/384 | 76/384 | 36/384 | 84/384 | 84/88 |
| without-message | 0/384 | 0/384 | 0/384 | 0/384 | 0/384 | 0/384 | 0/384 | 0/88 |

Both intents counts pairs where the service handles both a return by name and a fresh search correctly. The two endings mention the same three categories in the same order and request the same target and follow-up. A fresh search uses a newly stated price without inheriting stock restrictions, even if the older search has expired. The named return and the saved price refer to different categories. Exactly one of those requests requires clarification in each history. The active limit remains available for both histories. The recency request must resolve to the revised search, which can occupy the first, second or third saved slot.

| Policy | Setups passed | Exact long state | Complete given setup | Common setups | Outside given setup |
| --- | --- | --- | --- | --- | --- |
| parent | 30/192 | 140/140 | 251/300 | 218/260 | 4/300 |
| parser | 39/192 | 110/110 | 312/390 | 204/260 | 5/390 |
| prior-heads | 44/192 | 160/160 | 379/440 | 222/260 | 4/440 |
| context | 44/192 | 160/160 | 385/440 | 225/260 | 4/440 |
| no-spans | 44/192 | 160/160 | 260/440 | 145/260 | 26/440 |
| recent-only | 44/192 | 160/160 | 226/440 | 131/260 | 4/440 |
| without-message | 44/192 | 160/160 | 0/440 | 0/260 | 58/440 |

Exact long state checks the order, filters and initial and latest choice criteria of all four saved searches just before the last decision on successful 31-turn setups. State is measured before any intervention. Common setups keeps only paths where all service versions passed all earlier turns. The last column counts final budget violations following a correct setup.

| Policy | Both histories | Both lengths | Short only | Long only | Lost in setup |
| --- | --- | --- | --- | --- | --- |
| parent | 117/960 | 117/960 | 17 | 0 | 16 |
| parser | 140/960 | 88/960 | 136 | 0 | 136 |
| prior-heads | 178/960 | 138/960 | 103 | 0 | 102 |
| context | 184/960 | 140/960 | 105 | 0 | 104 |
| no-spans | 114/960 | 94/960 | 72 | 0 | 71 |
| recent-only | 71/960 | 82/960 | 62 | 0 | 62 |
| without-message | 0/960 | 0/960 | 0 | 0 | 0 |

Each long path adds 20 product inspections, comparisons and choices after the price change. The first column counts pairs where both versions of the shopper's past lead to correct outcomes. The second requires success with and without the extra product actions. The last column counts short-only successes where the longer dialogue failed before the final request.

See [decisions on matched setups](decisions.md), [first failures](misses.md), [development replays](regression.md) and [evaluation design](../../../docs/planner-evaluation.md).
