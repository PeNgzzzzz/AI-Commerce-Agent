# Editing a search after switching categories

Each [new conversation](../../renewal_tasks.jsonl) switches category and later returns. In each length group, at least half of the scripts require a return with different filters. We fixed the [models and scoring](protocol.json) before drafting these 48 scripts and sealed all 698 requests before inference. We checked for exact and masked duplicates within the sample and against 304,008 earlier inputs. The mask removes product types, colors, brands and numbers. The scripts cover 74 catalog categories. No sequence of categories repeats within this sample or across the 132 previous scripts in the [four earlier samples](../../journeys.py). Edits and page changes within one category count as a single visit. This check covers project inputs. Similar meanings and overlap with pretraining remain possible.

Each length group has six English, six Chinese and four bilingual conversations. Each one starts with an empty session, continues with the actual service state after errors and passes only when every turn passes. We check tool order, product IDs, filters, references, choices and the requested price range. In a comparison followed by a choice, the comparison must use the correct pair and the choice must select the winner computed from the catalog. [Scoring](../../context_policy_report.py)

## Complete conversations

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| continuity | 0/48 | 0/16 | 0/16 | 0/16 | 275/698 | 685 | 0 | 33 |
| navigation | 16/48 | 9/16 | 7/16 | 0/16 | 538/698 | 698 | 0 | 7 |
| journeys | 17/48 | 10/16 | 7/16 | 0/16 | 557/698 | 698 | 0 | 7 |
| literals | 20/48 | 12/16 | 8/16 | 0/16 | 575/698 | 698 | 0 | 4 |
| renewals | 25/48 | 13/16 | 11/16 | 1/16 | 594/698 | 698 | 0 | 3 |

The [continuity service](../continuity/README.md) predates category memory. The [navigation service](../navigation/audit.md) already retains four inactive searches. The [journeys service](../journeys/README.md) is the immediate predecessor. The literals control uses its weights and decision code with only the new catalog terms, references and price parser. The renewals service adds the revised decoder and a classifier trained on [contrasting edits and transfers](../../followup_contrasts.py). All five use the same base Qwen weights, catalog and ranker. The last column counts replies showing any product outside the requested budget.

| New service compared with | Gained | Lost | Both passed | Both failed |
| --- | --- | --- | --- | --- |
| continuity | 25 | 0 | 0 | 23 |
| navigation | 9 | 0 | 16 | 23 |
| journeys | 8 | 0 | 17 | 23 |
| literals | 5 | 0 | 20 | 23 |

| Service | English | Chinese | Bilingual |
| --- | --- | --- | --- |
| continuity | 0/18 | 0/18 | 0/12 |
| navigation | 7/18 | 5/18 | 4/12 |
| journeys | 7/18 | 6/18 | 4/12 |
| literals | 8/18 | 6/18 | 6/12 |
| renewals | 8/18 | 8/18 | 9/12 |

## What happens at each change of category?

Here the unit is one request. The category count requires a successful search in the requested category. Exact filters also require all other fields, including price and availability. The last column adds the remaining turn checks, including any follow-up actions. Returns are split by whether the shopper asks for the same filters or different ones. Late returns and returns with successful histories are overlapping subsets. A request that should trigger a question about an expired search contributes to session scores and stays out of search counts.

| Change | Service | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| New category | continuity | 108 | 91 | 88 | 84 |
| New category | navigation | 108 | 106 | 105 | 100 |
| New category | journeys | 108 | 106 | 105 | 100 |
| New category | literals | 108 | 106 | 105 | 100 |
| New category | renewals | 108 | 106 | 105 | 100 |
| Return | continuity | 191 | 80 | 7 | 6 |
| Changed filters | continuity | 48 | 17 | 6 | 6 |
| Return after all services passed earlier turns | continuity | 17 | 7 | 2 | 2 |
| Return | navigation | 191 | 161 | 126 | 124 |
| Changed filters | navigation | 48 | 38 | 30 | 30 |
| Return after all services passed earlier turns | navigation | 17 | 16 | 12 | 12 |
| Return | journeys | 191 | 161 | 136 | 134 |
| Changed filters | journeys | 48 | 38 | 31 | 31 |
| Return after all services passed earlier turns | journeys | 17 | 16 | 12 | 12 |
| Return | literals | 191 | 173 | 144 | 142 |
| Changed filters | literals | 48 | 43 | 33 | 33 |
| Return after all services passed earlier turns | literals | 17 | 17 | 13 | 13 |
| Return | renewals | 191 | 174 | 155 | 153 |
| Changed filters | renewals | 48 | 43 | 37 | 37 |
| Return after all services passed earlier turns | renewals | 17 | 17 | 15 | 15 |
| Same filters | continuity | 143 | 63 | 1 | 0 |
| Same filters | navigation | 143 | 123 | 96 | 94 |
| Same filters | journeys | 143 | 123 | 105 | 103 |
| Same filters | literals | 143 | 130 | 111 | 109 |
| Same filters | renewals | 143 | 131 | 118 | 116 |
| Return on turn 21+ | continuity | 52 | 24 | 0 | 0 |
| Return on turn 21+ | navigation | 52 | 39 | 28 | 28 |
| Return on turn 21+ | journeys | 52 | 39 | 31 | 31 |
| Return on turn 21+ | literals | 52 | 42 | 33 | 33 |
| Return on turn 21+ | renewals | 52 | 42 | 34 | 34 |

## Returns after the same successful history

Each comparison stops after the first error or difference in the recorded plan, tool observations or product results. That turn still counts when it is a return. This separates immediate mistakes from errors that could have propagated from earlier decisions. These subsets depend on the pair of services and can overlap. Hidden state is not compared here.

| Baseline | Change | Requests | Baseline correct | Renewals correct | Gained | Lost |
| --- | --- | --- | --- | --- | --- | --- |
| navigation | Return | 63 | 48 | 59 | 11 | 0 |
| navigation | Changed filters | 27 | 19 | 24 | 5 | 0 |
| navigation | Return on turn 21+ | 1 | 1 | 1 | 0 | 0 |
| journeys | Return | 64 | 50 | 60 | 10 | 0 |
| journeys | Changed filters | 27 | 19 | 24 | 5 | 0 |
| journeys | Return on turn 21+ | 2 | 1 | 2 | 1 | 0 |
| literals | Return | 72 | 58 | 66 | 8 | 0 |
| literals | Changed filters | 29 | 20 | 24 | 4 | 0 |
| literals | Return on turn 21+ | 2 | 1 | 2 | 1 | 0 |

## First failures

| Session | Language | Turns | continuity | navigation | journeys | literals | renewals |
| --- | --- | --- | --- | --- | --- | --- | --- |
| orchard-shift | en | 6 | 5 · tool_sequence, context, constraints | Pass | Pass | Pass | Pass |
| printmaking | en | 6 | 4 · tool_sequence, decision, context, cards, constraints | Pass | Pass | Pass | Pass |
| visiting-musician | en | 6 | 5 · tool_sequence, context, cards, constraints, protected | 6 · decision, compare_products | 6 · decision, compare_products | Pass | Pass |
| bench-repairs | en | 6 | 5 · context | Pass | Pass | Pass | Pass |
| tutor-start | en | 7 | 3 · tool_sequence | Pass | Pass | Pass | Pass |
| mudroom | en | 5 | 4 · context, cards, constraints | Pass | Pass | Pass | Pass |
| ice-rink | zh | 6 | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 5 · context | 5 · context |
| puppet-theatre | zh | 6 | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints |
| baking-class | zh | 7 | 1 · context | Pass | Pass | Pass | Pass |
| volunteer-desk | zh | 5 | 4 · tool_sequence, context, cards, constraints, protected | 4 · context | 4 · context | 4 · context | 4 · context |
| charity-tea | zh | 6 | 4 · context, constraints, protected, price | 5 · context, constraints | Pass | Pass | Pass |
| laundromat | zh | 7 | 1 · context, constraints | Pass | Pass | Pass | Pass |
| pottery-shed | mixed | 6 | 4 · tool_sequence, reference, context, cards, constraints | Pass | Pass | Pass | Pass |
| record-launch | mixed | 6 | 5 · tool_sequence, context, constraints, protected, price | 5 · context | 5 · context | 5 · context | Pass |
| boathouse | mixed | 7 | 6 · tool_sequence, decision, context, cards, constraints | 6 · tool_sequence, decision, context, cards, constraints | 6 · tool_sequence, decision, context, cards, constraints | Pass | Pass |
| basket-weaving | mixed | 5 | 4 · context, protected | Pass | Pass | Pass | Pass |
| library-benefit | en | 12 | 8 · tool_sequence, context, constraints | Pass | Pass | Pass | Pass |
| lake-boat | en | 11 | 8 · context, constraints, protected, price | Pass | Pass | Pass | Pass |
| costume-archive | en | 13 | 5 · tool_sequence, decision, context | 7 · tool_sequence, reference, context, cards, constraints, protected | 7 · tool_sequence, reference, context, cards, constraints, protected | 7 · context, constraints | 10 · context, constraints, protected |
| boarding-house | en | 11 | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints |
| lunch-counter | en | 11 | 7 · context, protected | 10 · context, protected | 10 · context, protected | 10 · context, protected | 10 · context, protected |
| bicycle-courier | en | 12 | 6 · tool_sequence, context, cards, constraints, protected | 3 · reference | 3 · reference | 3 · reference | 3 · reference |
| amateur-radio | zh | 11 | 8 · tool_sequence, context, cards, constraints | 8 · context, constraints | 8 · context, constraints | 8 · context, constraints | Pass |
| festival-drums | zh | 12 | 1 · context | Pass | Pass | Pass | Pass |
| linen-box | zh | 11 | 1 · context | Pass | Pass | Pass | Pass |
| porcelain-sale | zh | 12 | 3 · tool_sequence, context, cards, constraints, protected | 3 · tool_sequence, context, cards, constraints, protected | 3 · tool_sequence, context, cards, constraints, protected | 3 · tool_sequence, context, cards, constraints, protected | 3 · tool_sequence, context, cards, constraints, protected |
| first-salary | zh | 12 | 4 · tool_sequence, reference, context | 8 · context, constraints | 12 · context, constraints | 12 · context, constraints | Pass |
| youth-band | zh | 11 | 2 · tool_sequence, reference, cards, constraints | Pass | Pass | Pass | Pass |
| heritage-hall | mixed | 12 | 3 · tool_sequence, context, cards, constraints | Pass | Pass | Pass | Pass |
| museum-guide | mixed | 11 | 9 · context, cards, constraints | Pass | Pass | Pass | Pass |
| needlework | mixed | 10 | 7 · tool_sequence, context, constraints, protected | 7 · context, constraints, protected, price | 7 · context, constraints, protected, price | Pass | Pass |
| window-display | mixed | 11 | 1 · context, constraints | 10 · tool_sequence, context, cards, constraints, protected | 10 · tool_sequence, context, cards, constraints, protected | 10 · tool_sequence, context, cards, constraints, protected | Pass |
| rehearsal-dinner | en | 27 | 4 · tool_sequence | 10 · tool_sequence, reference, context, cards, constraints | 10 · tool_sequence, reference, context, cards, constraints | 10 · tool_sequence, reference, context, cards, constraints | 10 · tool_sequence, reference, context, cards, constraints |
| coastal-survey | en | 25 | 9 · context, constraints | 12 · context | 12 · context | 12 · context | 21 · context, constraints, protected |
| winter-choir | en | 25 | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints |
| dorm-supervisor | en | 24 | 11 · tool_sequence, reference, context, cards, constraints | 11 · tool_sequence, reference, context, cards, constraints | 11 · tool_sequence, reference, context, cards, constraints | 11 · tool_sequence, reference, context, cards, constraints | 11 · tool_sequence, reference, context, cards, constraints |
| night-shift | en | 27 | 1 · context | 8 · tool_sequence, context, cards, constraints, protected | 8 · tool_sequence, context, cards, constraints, protected | 8 · tool_sequence, context, cards, constraints, protected | 8 · tool_sequence, context, cards, constraints, protected |
| art-student | en | 25 | 9 · context | 11 · tool_sequence, reference, context, cards, constraints | 11 · tool_sequence, reference, context, cards, constraints | 12 · tool_sequence, context, cards, constraints, protected | 12 · tool_sequence, context, cards, constraints, protected |
| shadow-play | zh | 26 | 4 · tool_sequence, context | 15 · tool_sequence, pagination, context, cards, constraints | 15 · tool_sequence, pagination, context, cards, constraints | 15 · tool_sequence, pagination, context, cards, constraints | 15 · tool_sequence, pagination, context, cards, constraints |
| tea-factory | zh | 26 | 5 · tool_sequence, context, cards, constraints, protected | 5 · tool_sequence, context, cards, constraints, protected | 5 · tool_sequence, context, cards, constraints, protected | 5 · tool_sequence, context, cards, constraints, protected | 5 · tool_sequence, context, cards, constraints, protected |
| photo-booth | zh | 26 | 2 · reference | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints |
| camp-clinic | zh | 24 | 9 · context, constraints | 9 · context, constraints | 9 · context, constraints | 9 · context, constraints | 9 · context, constraints |
| reading-garden | zh | 25 | 2 · tool_sequence, reference, context, cards, constraints | 10 · tool_sequence, reference, context | 10 · tool_sequence, reference, context | 10 · tool_sequence, reference, context | 10 · tool_sequence, reference, context |
| quilting-week | zh | 26 | 11 · context | 13 · tool_sequence, reference, context | 13 · tool_sequence, reference, context | 2 · tool_sequence, context, constraints, protected | 2 · tool_sequence, context, constraints, protected |
| station-lockers | mixed | 27 | 3 · tool_sequence, reference, context, cards, constraints | 13 · tool_sequence, context, cards, constraints, protected | 13 · tool_sequence, context, cards, constraints, protected | 19 · tool_sequence, pagination, context, cards, constraints | 19 · tool_sequence, pagination, context, cards, constraints |
| trail-illustration | mixed | 27 | 5 · tool_sequence, context | 20 · context, constraints | 11 · context, constraints | 11 · context, constraints | 22 · tool_sequence, decision, context, cards, constraints |
| craft-residency | mixed | 27 | 3 · tool_sequence, context, cards, constraints, protected | 22 · decision, compare_products | 22 · decision, compare_products | 22 · decision, compare_products | 22 · decision, compare_products |
| market-cafe | mixed | 31 | 5 · tool_sequence | 17 · context, constraints | 22 · context | 22 · context | Pass |

These are authored simulations on one catalog. Individual turns in a session are related. Use `make verify-renewals` to regrade all archived responses, `make eval-renewals` to run the five services in sequence or `make check-renewal-replicas` to replay the current service across two processes sharing Redis. Run `python -m eval.journeys --renewals --inspect ID` to trace a conversation.

## Development replay

The preceding [48 scripts](../../journey_tasks.jsonl) helped identify errors in monetary expressions and in recovering revised filters. This replay is separate from the new conversations above.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| journeys | 24/48 | 11/16 | 10/16 | 3/16 | 614/726 | 726 | 0 | 10 |
| literals | 31/48 | 14/16 | 13/16 | 4/16 | 668/726 | 726 | 0 | 0 |
| renewals | 37/48 | 16/16 | 14/16 | 7/16 | 693/726 | 726 | 0 | 0 |
