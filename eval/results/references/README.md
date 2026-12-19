# Changing categories and referring to the products on screen

Each [new conversation](../../reference_tasks.jsonl) switches category and later returns. In each length group, at least half of the scripts require a return with different filters. We fixed the [models and scoring](protocol.json) before drafting these 48 scripts and sealed all 728 requests before inference. We checked for exact and masked duplicates within the sample and against 315,522 earlier inputs. The mask removes product types, colors, brands and numbers. The scripts cover 74 catalog categories. No sequence of categories repeats within this sample or across the 180 previous scripts in the [five earlier samples](../../journeys.py). Edits and page changes within one category count as a single visit. This check covers project inputs. Similar meanings and overlap with pretraining remain possible.

Each length group has six English, six Chinese and four bilingual conversations. Each one starts with an empty session, continues with the actual service state after errors and passes only when every turn passes. We check tool order, product IDs, filters, references, choices and the requested price range. In a comparison followed by a choice, the comparison must use the correct pair and the choice must select the winner computed from the catalog. [Scoring](../../context_policy_report.py)

## Complete conversations

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| continuity | 2/48 | 2/16 | 0/16 | 0/16 | 292/728 | 680 | 0 | 25 |
| journeys | 8/48 | 6/16 | 1/16 | 1/16 | 606/728 | 728 | 0 | 5 |
| renewals | 12/48 | 6/16 | 4/16 | 2/16 | 620/728 | 728 | 0 | 4 |
| literals | 12/48 | 6/16 | 4/16 | 2/16 | 620/728 | 728 | 0 | 4 |
| decoder | 12/48 | 6/16 | 4/16 | 2/16 | 620/728 | 728 | 0 | 4 |
| no-direction | 12/48 | 6/16 | 4/16 | 2/16 | 621/728 | 728 | 0 | 4 |
| references | 12/48 | 6/16 | 4/16 | 2/16 | 624/728 | 728 | 0 | 4 |

The [continuity service](../continuity/README.md) predates category memory. The [journeys version](../journeys/README.md) stores four inactive searches. The [renewals version](../renewals/README.md) is the preceding service. The literals control uses its weights and decoder with updated parsing of card positions, inventory and prices. The decoder control also changes how the service scores candidate pages and sources of filters. The no-direction control then adds a switch classifier retrained with 6,008 more [contrastive inputs](../../reference_contrasts.py) before the final references version adds a classifier trained on 5,626 [two-category requests](../../direction_examples.py). All seven use the same base Qwen weights, catalog and ranker. The last column counts replies showing any product outside the requested budget.

| New service compared with | Gained | Lost | Both passed | Both failed |
| --- | --- | --- | --- | --- |
| continuity | 11 | 1 | 1 | 35 |
| journeys | 4 | 0 | 8 | 36 |
| renewals | 0 | 0 | 12 | 36 |
| literals | 0 | 0 | 12 | 36 |
| decoder | 0 | 0 | 12 | 36 |
| no-direction | 0 | 0 | 12 | 36 |

| Service | English | Chinese | Bilingual |
| --- | --- | --- | --- |
| continuity | 0/18 | 1/18 | 1/12 |
| journeys | 2/18 | 5/18 | 1/12 |
| renewals | 3/18 | 7/18 | 2/12 |
| literals | 3/18 | 7/18 | 2/12 |
| decoder | 3/18 | 7/18 | 2/12 |
| no-direction | 3/18 | 7/18 | 2/12 |
| references | 3/18 | 7/18 | 2/12 |

## What happens at each change of category?

Here the unit is one request. The category count requires a successful search in the requested category. Exact filters also require all other fields, including price and availability. The last column adds the remaining turn checks, including any follow-up actions. Returns are split by whether the shopper asks for the same filters or different ones. Late returns and returns with successful histories are overlapping subsets. A request that should trigger a question about an expired search contributes to session scores and stays out of search counts.

| Change | Service | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| New category | continuity | 124 | 83 | 80 | 78 |
| New category | journeys | 124 | 123 | 122 | 120 |
| New category | renewals | 124 | 123 | 122 | 120 |
| New category | literals | 124 | 123 | 122 | 120 |
| New category | decoder | 124 | 123 | 122 | 120 |
| New category | no-direction | 124 | 123 | 122 | 120 |
| New category | references | 124 | 123 | 122 | 120 |
| Return | continuity | 161 | 69 | 12 | 12 |
| Changed filters | continuity | 56 | 15 | 12 | 12 |
| Return after all services passed earlier turns | continuity | 8 | 3 | 2 | 2 |
| Return | journeys | 161 | 144 | 128 | 128 |
| Changed filters | journeys | 56 | 46 | 39 | 39 |
| Return after all services passed earlier turns | journeys | 8 | 7 | 5 | 5 |
| Return | renewals | 161 | 147 | 132 | 132 |
| Changed filters | renewals | 56 | 48 | 42 | 42 |
| Return after all services passed earlier turns | renewals | 8 | 7 | 5 | 5 |
| Return | literals | 161 | 147 | 132 | 132 |
| Changed filters | literals | 56 | 48 | 42 | 42 |
| Return after all services passed earlier turns | literals | 8 | 7 | 5 | 5 |
| Return | decoder | 161 | 147 | 132 | 132 |
| Changed filters | decoder | 56 | 48 | 42 | 42 |
| Return after all services passed earlier turns | decoder | 8 | 7 | 5 | 5 |
| Return | no-direction | 161 | 147 | 133 | 133 |
| Changed filters | no-direction | 56 | 48 | 43 | 43 |
| Return after all services passed earlier turns | no-direction | 8 | 7 | 5 | 5 |
| Return | references | 161 | 148 | 135 | 135 |
| Changed filters | references | 56 | 49 | 44 | 44 |
| Return after all services passed earlier turns | references | 8 | 7 | 5 | 5 |
| Same filters | continuity | 105 | 54 | 0 | 0 |
| Same filters | journeys | 105 | 98 | 89 | 89 |
| Same filters | renewals | 105 | 99 | 90 | 90 |
| Same filters | literals | 105 | 99 | 90 | 90 |
| Same filters | decoder | 105 | 99 | 90 | 90 |
| Same filters | no-direction | 105 | 99 | 90 | 90 |
| Same filters | references | 105 | 99 | 91 | 91 |
| Return on turn 21+ | continuity | 53 | 26 | 2 | 2 |
| Return on turn 21+ | journeys | 53 | 46 | 41 | 41 |
| Return on turn 21+ | renewals | 53 | 48 | 43 | 43 |
| Return on turn 21+ | literals | 53 | 48 | 43 | 43 |
| Return on turn 21+ | decoder | 53 | 48 | 43 | 43 |
| Return on turn 21+ | no-direction | 53 | 48 | 43 | 43 |
| Return on turn 21+ | references | 53 | 48 | 43 | 43 |

## Which category gets the other category's budget?

These requests mention both categories and borrow only the upper price limit, preserving whether the limit itself is allowed. The target is the item to find. The source is the category that supplied the price. The script marks their order before inference, independently of the planner's ability to identify either name. Only the shopper's message goes to the service. The two groups contain different requests and include earlier errors.

| Service | Mention order | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| continuity | Target first | 20 | 1 | 1 | 1 |
| continuity | Source first | 21 | 1 | 0 | 0 |
| journeys | Target first | 20 | 19 | 17 | 17 |
| journeys | Source first | 21 | 20 | 19 | 19 |
| renewals | Target first | 20 | 19 | 17 | 17 |
| renewals | Source first | 21 | 21 | 20 | 20 |
| literals | Target first | 20 | 19 | 17 | 17 |
| literals | Source first | 21 | 21 | 20 | 20 |
| decoder | Target first | 20 | 19 | 17 | 17 |
| decoder | Source first | 21 | 21 | 20 | 20 |
| no-direction | Target first | 20 | 19 | 17 | 17 |
| no-direction | Source first | 21 | 21 | 20 | 20 |
| references | Target first | 20 | 20 | 18 | 18 |
| references | Source first | 21 | 21 | 20 | 20 |

## How long was the shopper away?

A return on turn 21 can refer to a search used as recently as turn 19. Here we count only intervening requests between visits to the same category. A comparison or a page change is still part of the visit. Every long script includes a return on turn 21 or later after at least ten intervening requests. We use the requested history to assign the groups, even if the service made a mistake. Correct history requires every earlier turn to have passed for that service.

| Service | Turns away | Returns | Correct | Correct history | Correct history and return |
| --- | --- | --- | --- | --- | --- |
| continuity | 1–4 | 73 | 8 | 8 | 2 |
| continuity | 5–9 | 43 | 2 | 0 | 0 |
| continuity | 10+ | 45 | 2 | 0 | 0 |
| journeys | 1–4 | 73 | 62 | 33 | 27 |
| journeys | 5–9 | 43 | 28 | 7 | 7 |
| journeys | 10+ | 45 | 38 | 9 | 7 |
| renewals | 1–4 | 73 | 63 | 36 | 30 |
| renewals | 5–9 | 43 | 30 | 10 | 10 |
| renewals | 10+ | 45 | 39 | 9 | 7 |
| literals | 1–4 | 73 | 63 | 36 | 30 |
| literals | 5–9 | 43 | 30 | 10 | 10 |
| literals | 10+ | 45 | 39 | 9 | 7 |
| decoder | 1–4 | 73 | 63 | 36 | 30 |
| decoder | 5–9 | 43 | 30 | 10 | 10 |
| decoder | 10+ | 45 | 39 | 9 | 7 |
| no-direction | 1–4 | 73 | 64 | 36 | 30 |
| no-direction | 5–9 | 43 | 30 | 10 | 10 |
| no-direction | 10+ | 45 | 39 | 9 | 7 |
| references | 1–4 | 73 | 64 | 36 | 30 |
| references | 5–9 | 43 | 32 | 10 | 10 |
| references | 10+ | 45 | 39 | 9 | 7 |

## Returns after the same successful history

Each comparison stops after the first error or difference in the recorded plan, tool observations or product results. That turn still counts when it is a return. This separates immediate mistakes from errors that could have propagated from earlier decisions. These subsets depend on the pair of services and can overlap. Hidden state is not compared here.

| Baseline | Change | Requests | Baseline correct | References correct | Gained | Lost |
| --- | --- | --- | --- | --- | --- | --- |
| journeys | Return | 49 | 41 | 41 | 0 | 0 |
| journeys | Changed filters | 20 | 15 | 15 | 0 | 0 |
| journeys | Return on turn 21+ | 9 | 7 | 7 | 0 | 0 |
| journeys | 10+ turns away | 9 | 7 | 7 | 0 | 0 |
| renewals | Return | 53 | 46 | 46 | 0 | 0 |
| renewals | Changed filters | 23 | 18 | 18 | 0 | 0 |
| renewals | Return on turn 21+ | 8 | 7 | 7 | 0 | 0 |
| renewals | 10+ turns away | 8 | 7 | 7 | 0 | 0 |
| literals | Return | 53 | 46 | 46 | 0 | 0 |
| literals | Changed filters | 23 | 18 | 18 | 0 | 0 |
| literals | Return on turn 21+ | 8 | 7 | 7 | 0 | 0 |
| literals | 10+ turns away | 8 | 7 | 7 | 0 | 0 |
| decoder | Return | 53 | 46 | 46 | 0 | 0 |
| decoder | Changed filters | 23 | 18 | 18 | 0 | 0 |
| decoder | Return on turn 21+ | 8 | 7 | 7 | 0 | 0 |
| decoder | 10+ turns away | 8 | 7 | 7 | 0 | 0 |
| no-direction | Return | 55 | 47 | 47 | 0 | 0 |
| no-direction | Changed filters | 23 | 18 | 18 | 0 | 0 |
| no-direction | Return on turn 21+ | 9 | 7 | 7 | 0 | 0 |
| no-direction | 10+ turns away | 9 | 7 | 7 | 0 | 0 |

## First failures

| Session | Language | Turns | continuity | journeys | renewals | literals | decoder | no-direction | references |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| theatre-usher | en | 6 | 5 · tool_sequence, context | 5 · tool_sequence, context, cards, constraints | 5 · tool_sequence, context, cards, constraints | 5 · tool_sequence, context, cards, constraints | 5 · tool_sequence, context, cards, constraints | 5 · tool_sequence, context, cards, constraints | 5 · tool_sequence, context, cards, constraints |
| pavilion-bench | en | 5 | 5 · tool_sequence, reference, context, cards, constraints | Pass | Pass | Pass | Pass | Pass | Pass |
| river-patrol | en | 7 | 4 · context, constraints | 7 · tool_sequence, pagination, context, cards, constraints | 7 · tool_sequence, pagination, context, cards, constraints | 7 · tool_sequence, pagination, context, cards, constraints | 7 · tool_sequence, pagination, context, cards, constraints | 7 · tool_sequence, pagination, context, cards, constraints | 7 · tool_sequence, pagination, context, cards, constraints |
| bakery-uniform | en | 6 | 4 · tool_sequence, context, cards, constraints | 6 · tool_sequence, reference, context, cards, constraints | 6 · tool_sequence, reference, context, cards, constraints | 6 · tool_sequence, reference, context, cards, constraints | 6 · tool_sequence, reference, context, cards, constraints | 6 · tool_sequence, reference, context, cards, constraints | 6 · tool_sequence, reference, context, cards, constraints |
| bus-depot | en | 8 | 3 · context, constraints | Pass | Pass | Pass | Pass | Pass | Pass |
| grandmas-drawer | en | 7 | 1 · context | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products |
| campus-chime | zh | 6 | 2 · reference | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints |
| dye-workshop | zh | 6 | 1 · context, constraints | Pass | Pass | Pass | Pass | Pass | Pass |
| newspaper-route | zh | 7 | 5 · tool_sequence, context, cards, constraints, protected | Pass | Pass | Pass | Pass | Pass | Pass |
| spring-recital | zh | 5 | Pass | Pass | Pass | Pass | Pass | Pass | Pass |
| brass-studio | zh | 8 | 4 · tool_sequence, context, cards, constraints, protected | 4 · context | 4 · context | 4 · context | 4 · context | 4 · context | 4 · context |
| closet-audit | zh | 7 | 5 · tool_sequence, context, cards, constraints | Pass | Pass | Pass | Pass | Pass | Pass |
| terrace-garden | mixed | 6 | 5 · context, constraints, protected, price | 5 · context, protected | 5 · context, protected | 5 · context, protected | 5 · context, protected | 5 · context, protected | 5 · context, protected |
| first-contract | mixed | 6 | 2 · decision | 2 · decision | 2 · decision | 2 · decision | 2 · decision | 2 · decision | 2 · decision |
| rainy-commute | mixed | 7 | 2 · tool_sequence, context, constraints | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints |
| photo-anniversary | mixed | 5 | Pass | 4 · context, protected | 4 · context, protected | 4 · context, protected | 4 · context, protected | 4 · context, protected | 4 · context, protected |
| pool-locker | en | 12 | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints |
| tutors-conference | en | 11 | 4 · context, constraints | 5 · tool_sequence, context | 5 · tool_sequence, context | 5 · tool_sequence, context | 5 · tool_sequence, context | 5 · tool_sequence, context | 5 · tool_sequence, context |
| weekday-run | en | 14 | 2 · tool_sequence, context | 6 · tool_sequence, context, cards, constraints, decision, compare_products | 6 · tool_sequence, context, cards, constraints, decision, compare_products | 6 · tool_sequence, context, cards, constraints, decision, compare_products | 6 · tool_sequence, context, cards, constraints, decision, compare_products | 6 · tool_sequence, context, cards, constraints, decision, compare_products | 6 · tool_sequence, context, cards, constraints, decision, compare_products |
| travel-laundry | en | 10 | 1 · context | 8 · tool_sequence, reference, context, cards, constraints | Pass | Pass | Pass | Pass | Pass |
| orchestra-tour | en | 15 | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints |
| bookshop-window | en | 13 | 1 · context | 1 · context | 1 · context | 1 · context | 1 · context | 1 · context | 1 · context |
| morning-tai-chi | zh | 12 | 6 · tool_sequence, context, cards, constraints, protected | Pass | Pass | Pass | Pass | Pass | Pass |
| hallway-shoes | zh | 11 | 3 · tool_sequence, context, cards, constraints | 7 · tool_sequence, decision, context, cards, constraints | Pass | Pass | Pass | Pass | Pass |
| wardrobe-donation | zh | 13 | 1 · context, constraints | 12 · context | 12 · context | 12 · context | 12 · context | 12 · context | 12 · context |
| dress-rehearsal | zh | 14 | 1 · context | 12 · tool_sequence, context, cards, constraints, decision, compare_products | 12 · tool_sequence, context, cards, constraints, decision, compare_products | 12 · tool_sequence, context, cards, constraints, decision, compare_products | 12 · tool_sequence, context, cards, constraints, decision, compare_products | 12 · tool_sequence, context, cards, constraints, decision, compare_products | 12 · tool_sequence, context, cards, constraints, decision, compare_products |
| weekend-hosts | zh | 10 | 5 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected |
| chamber-music | zh | 13 | 4 · tool_sequence, context, constraints | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| moving-boxes | mixed | 11 | 1 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, reference, context, constraints | Pass | Pass | Pass | Pass | Pass |
| coaching-kit | mixed | 12 | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products | 5 · tool_sequence, decision, compare_products |
| auction-table | mixed | 13 | 6 · tool_sequence, context | 12 · tool_sequence, decision, context, cards, constraints | 12 · tool_sequence, decision, context, cards, constraints | 12 · tool_sequence, decision, context, cards, constraints | 12 · tool_sequence, decision, context, cards, constraints | 12 · tool_sequence, decision, context, cards, constraints | 12 · tool_sequence, decision, context, cards, constraints |
| baggage-scale | mixed | 14 | 3 · tool_sequence, reference | 3 · tool_sequence, reference | 3 · tool_sequence, reference | 3 · tool_sequence, reference | 3 · tool_sequence, reference | 3 · tool_sequence, reference | 3 · tool_sequence, reference |
| walking-map | en | 26 | 7 · tool_sequence, reference, context, cards, constraints | 7 · tool_sequence, reference, context, cards, constraints | 7 · tool_sequence, reference, context, cards, constraints | 7 · tool_sequence, reference, context, cards, constraints | 7 · tool_sequence, reference, context, cards, constraints | 7 · tool_sequence, reference, context, cards, constraints | 7 · tool_sequence, reference, context, cards, constraints |
| moonlight-ferry | en | 26 | 2 · tool_sequence, reference, context | 9 · tool_sequence | 9 · tool_sequence | 9 · tool_sequence | 9 · tool_sequence | 9 · tool_sequence | 9 · tool_sequence |
| press-briefing | en | 27 | 12 · tool_sequence, context, cards, constraints, protected | 24 · tool_sequence, context, cards, constraints, protected | 24 · tool_sequence, context, cards, constraints, protected | 24 · tool_sequence, context, cards, constraints, protected | 24 · tool_sequence, context, cards, constraints, protected | 24 · tool_sequence, context, cards, constraints, protected | 24 · tool_sequence, context, cards, constraints, protected |
| stage-movement | en | 25 | 8 · tool_sequence, context, cards, constraints, protected | 9 · tool_sequence, reference, context, cards, constraints | 9 · tool_sequence, reference, context, cards, constraints | 9 · tool_sequence, reference, context, cards, constraints | 9 · tool_sequence, reference, context, cards, constraints | 9 · tool_sequence, reference, context, cards, constraints | 9 · tool_sequence, reference, context, cards, constraints |
| museum-audio | en | 29 | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints |
| cooking-retreat | en | 25 | 1 · context | 1 · context | 1 · context | 1 · context | 1 · context | 1 · context | 1 · context |
| harbor-cafe | zh | 27 | 3 · tool_sequence | 10 · tool_sequence, decision, compare_products | 10 · tool_sequence, decision, compare_products | 10 · tool_sequence, decision, compare_products | 10 · tool_sequence, decision, compare_products | 10 · tool_sequence, decision, compare_products | 10 · tool_sequence, decision, compare_products |
| pottery-prize | zh | 26 | 3 · tool_sequence, context, cards, constraints, protected | 21 · context, constraints | 21 · context, constraints | 21 · context, constraints | 21 · context, constraints | 21 · context, constraints | 21 · context, constraints |
| canyon-picnic | zh | 28 | 10 · tool_sequence, context, cards, constraints | 7 · tool_sequence, decision | 7 · tool_sequence, decision | 7 · tool_sequence, decision | 7 · tool_sequence, decision | 7 · tool_sequence, decision | 7 · tool_sequence, decision |
| neighborhood-radio | zh | 29 | 5 · decision | 28 · tool_sequence, reference, context, constraints, protected, price | Pass | Pass | Pass | Pass | Pass |
| stationers-expo | zh | 26 | 5 · tool_sequence | 5 · tool_sequence | 5 · tool_sequence | 5 · tool_sequence | 5 · tool_sequence | 5 · tool_sequence | 5 · tool_sequence |
| film-society | zh | 25 | 13 · tool_sequence, context, cards, constraints, protected | 16 · tool_sequence, pagination | 16 · tool_sequence, pagination | 16 · tool_sequence, pagination | 16 · tool_sequence, pagination | 16 · tool_sequence, pagination | 16 · tool_sequence, pagination |
| visitor-center | mixed | 27 | 6 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence | 7 · tool_sequence | 7 · tool_sequence | 7 · tool_sequence | 7 · tool_sequence | 7 · tool_sequence |
| train-sleeper | mixed | 28 | 10 · context | 12 · tool_sequence, context, cards, constraints, protected | 12 · tool_sequence, context, cards, constraints, protected | 12 · tool_sequence, context, cards, constraints, protected | 12 · tool_sequence, context, cards, constraints, protected | 12 · tool_sequence, context, cards, constraints, protected | 12 · tool_sequence, context, cards, constraints, protected |
| photo-finish | mixed | 31 | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, decision, context, cards, constraints |
| festival-tickets | mixed | 23 | 1 · context, constraints | Pass | Pass | Pass | Pass | Pass | Pass |

These are authored simulations on one catalog. Individual turns in a session are related. Use `make verify-references` to regrade all archived responses, `make eval-references` to run the seven services in sequence or `make check-reference-replicas` to replay the current service across two processes sharing Redis. Run `python -m eval.journeys --references --inspect ID` to trace a conversation.

## Development replay

The preceding [48 scripts](../../renewal_tasks.jsonl) helped identify errors when binding card positions, prices and references to previous searches. This replay is separate from the new conversations above.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| renewals | 25/48 | 13/16 | 11/16 | 1/16 | 594/698 | 698 | 0 | 3 |
| literals | 33/48 | 15/16 | 12/16 | 6/16 | 660/698 | 698 | 0 | 3 |
| decoder | 34/48 | 15/16 | 12/16 | 7/16 | 667/698 | 698 | 0 | 0 |
| no-direction | 39/48 | 16/16 | 14/16 | 9/16 | 680/698 | 698 | 0 | 0 |
| references | 41/48 | 16/16 | 14/16 | 11/16 | 685/698 | 698 | 0 | 0 |
