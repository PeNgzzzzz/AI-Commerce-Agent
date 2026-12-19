# Revisiting categories and choosing from a page of products

Each [new conversation](../../itinerary_tasks.jsonl) switches category and later returns. In each length group, at least half of the scripts require a return with different filters. We fixed the [models and scoring](protocol.json) before drafting these 48 scripts and sealed all 734 requests before inference. We checked for exact and masked duplicates within the sample and against 328,923 earlier inputs. The mask removes product types, colors, brands and numbers. The scripts cover 74 catalog categories. No sequence of categories repeats within this sample or across the 228 previous scripts in the [six earlier samples](../../journeys.py). Edits and page changes within one category count as a single visit. This check covers project inputs. Similar meanings and overlap with pretraining remain possible.

Each length group has six English, six Chinese and four bilingual conversations. Each one starts with an empty session. All seven services keep just the preceding exchange as raw text. The planner receives the message and structured state. After a mistake the next request uses the actual state left by that service. A script passes only when every turn passes. We check tool order, product IDs, filters, references, choices and the requested price range. In a comparison followed by a choice, the comparison must use the correct pair and the choice must select the winner computed from the catalog. [Scoring](../../context_policy_report.py)

## Complete conversations

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| continuity | 0/48 | 0/16 | 0/16 | 0/16 | 218/734 | 683 | 0 | 5 |
| journeys | 3/48 | 3/16 | 0/16 | 0/16 | 500/734 | 731 | 0 | 0 |
| renewals | 3/48 | 3/16 | 0/16 | 0/16 | 502/734 | 731 | 0 | 0 |
| references | 3/48 | 3/16 | 0/16 | 0/16 | 508/734 | 731 | 0 | 0 |
| literals | 7/48 | 7/16 | 0/16 | 0/16 | 522/734 | 731 | 0 | 0 |
| no-direction | 11/48 | 10/16 | 1/16 | 0/16 | 546/734 | 731 | 1 | 0 |
| itineraries | 11/48 | 10/16 | 1/16 | 0/16 | 544/734 | 731 | 1 | 0 |

The [continuity service](../continuity/README.md) predates category memory. The [journeys version](../journeys/README.md) stores four inactive searches. The [renewals version](../renewals/README.md) refines saved searches. The [references version](../references/README.md) is the previous service. The literals control uses its planner with the new handling of stock, prices, catalog terms and relative positions. The itineraries version adds a classifier that jointly scores the requested location and sequence of operations, trained on 16,456 distinct [inputs](../../request_examples.py). The no-direction control removes only the classifier for the roles of two named categories from the full update. All seven use the same base Qwen weights, catalog and ranker. The last column counts replies showing any product outside the requested budget.

| New service compared with | Gained | Lost | Both passed | Both failed |
| --- | --- | --- | --- | --- |
| continuity | 11 | 0 | 0 | 37 |
| journeys | 8 | 0 | 3 | 37 |
| renewals | 8 | 0 | 3 | 37 |
| references | 8 | 0 | 3 | 37 |
| literals | 4 | 0 | 7 | 37 |
| no-direction | 0 | 0 | 11 | 37 |

| Service | English | Chinese | Bilingual |
| --- | --- | --- | --- |
| continuity | 0/18 | 0/18 | 0/12 |
| journeys | 0/18 | 2/18 | 1/12 |
| renewals | 0/18 | 2/18 | 1/12 |
| references | 0/18 | 2/18 | 1/12 |
| literals | 3/18 | 2/18 | 2/12 |
| no-direction | 4/18 | 3/18 | 4/12 |
| itineraries | 4/18 | 3/18 | 4/12 |

## When does a page change include another operation?

The script determines each group before the service sees the request. Page only means the shopper wants another set of products. A subsequent action on that page puts the request in the next column. A compound request requires two or more tools in a specific order. A request for an expired search should prompt clarification. Counts include earlier errors in the session and the groups overlap.

| Service | Page only | Page with action | Compare and choose | All compound requests | Expired search |
| --- | --- | --- | --- | --- | --- |
| continuity | 18/54 | 6/42 | 5/24 | 11/74 | 0/4 |
| journeys | 40/54 | 25/42 | 8/24 | 37/74 | 3/4 |
| renewals | 40/54 | 26/42 | 9/24 | 39/74 | 3/4 |
| references | 41/54 | 26/42 | 9/24 | 39/74 | 3/4 |
| literals | 40/54 | 26/42 | 14/24 | 45/74 | 3/4 |
| no-direction | 44/54 | 28/42 | 16/24 | 49/74 | 3/4 |
| itineraries | 44/54 | 28/42 | 16/24 | 49/74 | 3/4 |

## What happens at each change of category?

Here the unit is one request. The category count requires a successful search in the requested category. Exact filters also require all other fields, including price and availability. The last column adds the remaining turn checks, including any follow-up actions. Returns are split by whether the shopper asks for the same filters or different ones. Late returns and returns with successful histories are overlapping subsets. A request that should trigger a question about an expired search contributes to session scores and stays out of search counts.

| Change | Service | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| New category | continuity | 120 | 68 | 59 | 52 |
| New category | journeys | 120 | 116 | 108 | 100 |
| New category | renewals | 120 | 116 | 108 | 99 |
| New category | references | 120 | 116 | 108 | 100 |
| New category | literals | 120 | 112 | 104 | 99 |
| New category | no-direction | 120 | 112 | 104 | 99 |
| New category | itineraries | 120 | 112 | 104 | 99 |
| Return | continuity | 167 | 85 | 11 | 10 |
| Changed filters | continuity | 56 | 20 | 8 | 7 |
| Return | journeys | 167 | 146 | 118 | 114 |
| Changed filters | journeys | 56 | 46 | 37 | 35 |
| Return | renewals | 167 | 146 | 120 | 116 |
| Changed filters | renewals | 56 | 46 | 37 | 35 |
| Return | references | 167 | 145 | 121 | 117 |
| Changed filters | references | 56 | 45 | 37 | 35 |
| Return | literals | 167 | 142 | 118 | 117 |
| Changed filters | literals | 56 | 44 | 36 | 35 |
| Return | no-direction | 167 | 147 | 125 | 124 |
| Changed filters | no-direction | 56 | 46 | 38 | 37 |
| Return | itineraries | 167 | 146 | 124 | 123 |
| Changed filters | itineraries | 56 | 45 | 37 | 36 |
| Same filters | continuity | 111 | 65 | 3 | 3 |
| Same filters | journeys | 111 | 100 | 81 | 79 |
| Same filters | renewals | 111 | 100 | 83 | 81 |
| Same filters | references | 111 | 100 | 84 | 82 |
| Same filters | literals | 111 | 98 | 82 | 82 |
| Same filters | no-direction | 111 | 101 | 87 | 87 |
| Same filters | itineraries | 111 | 101 | 87 | 87 |
| Return after all services passed earlier turns | continuity | 6 | 4 | 0 | 0 |
| Return after all services passed earlier turns | journeys | 6 | 5 | 4 | 4 |
| Return after all services passed earlier turns | renewals | 6 | 5 | 4 | 4 |
| Return after all services passed earlier turns | references | 6 | 5 | 4 | 4 |
| Return after all services passed earlier turns | literals | 6 | 5 | 4 | 4 |
| Return after all services passed earlier turns | no-direction | 6 | 5 | 5 | 5 |
| Return after all services passed earlier turns | itineraries | 6 | 5 | 5 | 5 |
| Return on turn 21+ | continuity | 50 | 30 | 5 | 5 |
| Return on turn 21+ | journeys | 50 | 46 | 37 | 37 |
| Return on turn 21+ | renewals | 50 | 46 | 37 | 37 |
| Return on turn 21+ | references | 50 | 45 | 37 | 37 |
| Return on turn 21+ | literals | 50 | 45 | 37 | 37 |
| Return on turn 21+ | no-direction | 50 | 46 | 38 | 38 |
| Return on turn 21+ | itineraries | 50 | 45 | 37 | 37 |

## Which category gets the other category's budget?

These requests mention both categories and borrow only the upper price limit, preserving whether the limit itself is allowed. The target is the item to find. The source is the category that supplied the price. The script marks their order before inference, independently of the planner's ability to identify either name. Only the shopper's message goes to the service. The two groups contain different requests and include earlier errors. Each of the 45 pairs is distinct even in reverse order. We excluded all 142 pairs identifiable by catalog names or transfer labels in individual messages from the six previous conversation sets. Implicit mentions and pairs seen in training can still occur.

| Service | Mention order | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| continuity | Target first | 22 | 0 | 0 | 0 |
| continuity | Source first | 23 | 2 | 1 | 1 |
| journeys | Target first | 22 | 17 | 15 | 13 |
| journeys | Source first | 23 | 21 | 19 | 19 |
| renewals | Target first | 22 | 17 | 15 | 13 |
| renewals | Source first | 23 | 21 | 19 | 18 |
| references | Target first | 22 | 17 | 15 | 13 |
| references | Source first | 23 | 20 | 18 | 17 |
| literals | Target first | 22 | 17 | 15 | 14 |
| literals | Source first | 23 | 19 | 17 | 16 |
| no-direction | Target first | 22 | 17 | 15 | 14 |
| no-direction | Source first | 23 | 20 | 18 | 17 |
| itineraries | Target first | 22 | 17 | 15 | 14 |
| itineraries | Source first | 23 | 19 | 17 | 16 |

The [direction](../../direction_examples.py), [search transition](../../switch_examples.py) and [request](../../request_examples.py) training generators sample product names from [one list](../../intent_examples.py) of 18 types. Each pair in this test includes at least one type outside that list. The table regroups the same requests by whether one or both names fall outside it. The catalog, other classifiers and Qwen pretraining may already contain those names.

| Service | Names outside training list | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| continuity | One | 25 | 1 | 1 | 1 |
| continuity | Both | 20 | 1 | 0 | 0 |
| journeys | One | 25 | 23 | 21 | 19 |
| journeys | Both | 20 | 15 | 13 | 13 |
| renewals | One | 25 | 23 | 21 | 19 |
| renewals | Both | 20 | 15 | 13 | 12 |
| references | One | 25 | 22 | 20 | 18 |
| references | Both | 20 | 15 | 13 | 12 |
| literals | One | 25 | 22 | 20 | 19 |
| literals | Both | 20 | 14 | 12 | 11 |
| no-direction | One | 25 | 23 | 21 | 20 |
| no-direction | Both | 20 | 14 | 12 | 11 |
| itineraries | One | 25 | 22 | 20 | 19 |
| itineraries | Both | 20 | 14 | 12 | 11 |

## How long was the shopper away?

A return on turn 21 can refer to a search used as recently as turn 19. Here we count only intervening requests between visits to the same category. A comparison or a page change is still part of the visit. Every long script includes a return on turn 21 or later after at least ten intervening requests. We use the requested history to assign the groups, even if the service made a mistake. Correct history requires every earlier turn to have passed for that service.

| Service | Turns away | Returns | Correct | Correct history | Correct history and return |
| --- | --- | --- | --- | --- | --- |
| continuity | 1–4 | 76 | 4 | 6 | 0 |
| continuity | 5–9 | 49 | 4 | 0 | 0 |
| continuity | 10+ | 42 | 2 | 0 | 0 |
| journeys | 1–4 | 76 | 52 | 19 | 14 |
| journeys | 5–9 | 49 | 31 | 3 | 2 |
| journeys | 10+ | 42 | 31 | 0 | 0 |
| renewals | 1–4 | 76 | 53 | 19 | 14 |
| renewals | 5–9 | 49 | 32 | 3 | 2 |
| renewals | 10+ | 42 | 31 | 0 | 0 |
| references | 1–4 | 76 | 54 | 19 | 14 |
| references | 5–9 | 49 | 31 | 3 | 2 |
| references | 10+ | 42 | 32 | 0 | 0 |
| literals | 1–4 | 76 | 53 | 27 | 20 |
| literals | 5–9 | 49 | 31 | 4 | 3 |
| literals | 10+ | 42 | 33 | 0 | 0 |
| no-direction | 1–4 | 76 | 57 | 33 | 28 |
| no-direction | 5–9 | 49 | 34 | 6 | 5 |
| no-direction | 10+ | 42 | 33 | 1 | 0 |
| itineraries | 1–4 | 76 | 57 | 33 | 28 |
| itineraries | 5–9 | 49 | 33 | 6 | 5 |
| itineraries | 10+ | 42 | 33 | 1 | 0 |

## Returns after the same successful history

Each comparison stops after the first error or difference in the recorded plan, tool observations or product results. That turn still counts when it is a return. This separates immediate mistakes from errors that could have propagated from earlier decisions. These subsets depend on the pair of services and can overlap. Hidden state is not compared here.

| Baseline | Change | Requests | Baseline correct | Itineraries correct | Gained | Lost |
| --- | --- | --- | --- | --- | --- | --- |
| journeys | Return | 17 | 12 | 14 | 2 | 0 |
| journeys | Changed filters | 8 | 5 | 5 | 0 | 0 |
| journeys | Return on turn 21+ | 0 | 0 | 0 | 0 | 0 |
| journeys | 10+ turns away | 0 | 0 | 0 | 0 | 0 |
| renewals | Return | 17 | 12 | 14 | 2 | 0 |
| renewals | Changed filters | 8 | 5 | 5 | 0 | 0 |
| renewals | Return on turn 21+ | 0 | 0 | 0 | 0 | 0 |
| renewals | 10+ turns away | 0 | 0 | 0 | 0 | 0 |
| references | Return | 17 | 12 | 14 | 2 | 0 |
| references | Changed filters | 8 | 5 | 5 | 0 | 0 |
| references | Return on turn 21+ | 0 | 0 | 0 | 0 | 0 |
| references | 10+ turns away | 0 | 0 | 0 | 0 | 0 |
| literals | Return | 25 | 19 | 21 | 2 | 0 |
| literals | Changed filters | 12 | 8 | 8 | 0 | 0 |
| literals | Return on turn 21+ | 0 | 0 | 0 | 0 | 0 |
| literals | 10+ turns away | 0 | 0 | 0 | 0 | 0 |
| no-direction | Return | 40 | 33 | 33 | 0 | 0 |
| no-direction | Changed filters | 19 | 13 | 13 | 0 | 0 |
| no-direction | Return on turn 21+ | 1 | 0 | 0 | 0 | 0 |
| no-direction | 10+ turns away | 1 | 0 | 0 | 0 | 0 |

## First failures

| Session | Language | Turns | continuity | journeys | renewals | references | literals | no-direction | itineraries |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cloakroom-check | en | 6 | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints |
| walking-archive | en | 7 | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | Pass | Pass | Pass |
| bell-recital | en | 5 | 2 · tool_sequence, reference, context | 2 · tool_sequence, reference, context | 2 · tool_sequence, reference, context | 2 · tool_sequence, reference, context | Pass | Pass | Pass |
| phone-tether | en | 7 | 4 · tool_sequence, decision, context, cards, constraints | 4 · tool_sequence, decision, context, cards, constraints | 4 · tool_sequence, decision, context, cards, constraints | 4 · tool_sequence, decision, context, cards, constraints | 5 · tool_sequence, context, cards, constraints, protected | 5 · tool_sequence, context, cards, constraints, protected | 5 · tool_sequence, context, cards, constraints, protected |
| tide-pool | en | 6 | 3 · context, constraints | 3 · tool_sequence, context, cards, constraints | 3 · tool_sequence, context, cards, constraints | 3 · tool_sequence, context, cards, constraints | 3 · tool_sequence, context, cards, constraints | 3 · tool_sequence, context, cards, constraints | 3 · tool_sequence, context, cards, constraints |
| matchbook-art | en | 8 | 3 · tool_sequence | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | Pass | Pass | Pass |
| woodblock-fair | zh | 7 | 3 · tool_sequence, context, cards, constraints | 3 · context | 3 · context | 3 · context | 3 · context | 3 · context | 3 · context |
| drum-rehearsal | zh | 6 | 1 · context | Pass | Pass | Pass | Pass | Pass | Pass |
| breakfast-tray | zh | 7 | 7 · context, protected | Pass | Pass | Pass | Pass | Pass | Pass |
| junior-coach | zh | 5 | 5 · context | 5 · tool_sequence, context, cards, constraints | 5 · tool_sequence, context, cards, constraints | 5 · tool_sequence, context, cards, constraints | 5 · tool_sequence, context, cards, constraints | 5 · tool_sequence, context, cards, constraints | 5 · tool_sequence, context, cards, constraints |
| clay-market | zh | 8 | 5 · context, constraints, protected | 8 · tool_sequence, decision, context, cards, constraints | 8 · tool_sequence, decision, context, cards, constraints | 8 · tool_sequence, decision, context, cards, constraints | 8 · tool_sequence, decision, context, cards, constraints | Pass | Pass |
| loft-rotation | zh | 6 | 1 · context, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints |
| beach-cinema | mixed | 7 | 4 · tool_sequence, context, constraints | 7 · tool_sequence, decision, context, cards, constraints | 7 · tool_sequence, decision, context, cards, constraints | 7 · tool_sequence, decision, context, cards, constraints | 7 · tool_sequence, decision, context, cards, constraints | Pass | Pass |
| meteor-shift | mixed | 6 | 4 · tool_sequence, context, cards, constraints | Pass | Pass | Pass | Pass | Pass | Pass |
| bead-swap | mixed | 5 | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | Pass | Pass | Pass |
| tour-captain | mixed | 8 | 5 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, decision, context | 7 · tool_sequence, decision, context | 7 · tool_sequence, decision, context | 7 · tool_sequence, decision, context | Pass | Pass |
| courier-locker | en | 12 | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 3 · tool_sequence, pagination, context | Pass | Pass |
| train-platform | en | 13 | 3 · tool_sequence, context | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints |
| poetry-bus | en | 10 | 2 · tool_sequence, reference, context, cards, constraints | 8 · tool_sequence, decision, context, cards, constraints | 8 · tool_sequence, decision, context, cards, constraints | 8 · tool_sequence, decision, context, cards, constraints | 8 · tool_sequence, decision, context, cards, constraints | 8 · tool_sequence, decision, context, cards, constraints | 8 · tool_sequence, decision, context, cards, constraints |
| festival-stitch | en | 14 | 3 · tool_sequence, reference, context | 3 · reference | 3 · reference | 3 · reference | 3 · reference | 3 · reference | 3 · reference |
| climbing-lecture | en | 11 | 1 · context | 2 · tool_sequence, context, cards, constraints, decision, compare_products | 2 · tool_sequence, context, cards, constraints, decision, compare_products | 2 · tool_sequence, context, cards, constraints, decision, compare_products | 11 · tool_sequence, decision, context, cards, constraints | 11 · tool_sequence, decision, context, cards, constraints | 11 · tool_sequence, decision, context, cards, constraints |
| gallery-intern | en | 15 | 3 · tool_sequence, decision, context, cards, constraints | 3 · decision | 3 · decision | 3 · decision | 3 · decision | 3 · decision | 3 · decision |
| seaside-host | zh | 12 | 3 · tool_sequence, context, cards, constraints, protected | 10 · context | 10 · context | 10 · context | 10 · context | 10 · context | 10 · context |
| costume-repair | zh | 13 | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 12 · tool_sequence, decision, context, cards, constraints | 12 · tool_sequence, decision, context, cards, constraints |
| night-editor | zh | 10 | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints |
| clock-repair | zh | 14 | 5 · reference | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints |
| swim-bag | zh | 11 | 1 · context | 7 · tool_sequence, decision, context | 7 · tool_sequence, decision, context | 7 · tool_sequence, decision, context | 7 · tool_sequence, decision, context | 7 · tool_sequence, decision, context | 7 · tool_sequence, decision, context |
| choir-travel | zh | 15 | 5 · context, protected | 7 · context | 7 · context | 7 · context | 7 · context | 7 · context | 7 · context |
| youth-referee | mixed | 12 | 4 · tool_sequence, decision, context, cards, constraints | 6 · tool_sequence, decision, context | 6 · tool_sequence, decision, context | 6 · tool_sequence, decision, context | 6 · tool_sequence, decision, context | 6 · tool_sequence, decision, context | 6 · tool_sequence, decision, context |
| overnight-ferry | mixed | 13 | 6 · tool_sequence, context, cards, constraints | 10 · tool_sequence, context, cards, constraints | 10 · tool_sequence, context, cards, constraints | 10 · tool_sequence, context, cards, constraints | 10 · tool_sequence, context, cards, constraints | 10 · tool_sequence, context, cards, constraints | 10 · tool_sequence, context, cards, constraints |
| pin-collector | mixed | 10 | 4 · tool_sequence, reference, context | 4 · reference | 4 · tool_sequence, reference, context | 4 · tool_sequence, reference, context | 4 · tool_sequence, reference, context | 4 · tool_sequence, reference, context | 4 · tool_sequence, reference, context |
| map-room | mixed | 14 | 6 · tool_sequence, pagination, context | 6 · tool_sequence, pagination, context, cards, constraints | 6 · tool_sequence, pagination, context, cards, constraints | 6 · tool_sequence, pagination, context, cards, constraints | 6 · tool_sequence, pagination, context, cards, constraints | 6 · tool_sequence, pagination, context, cards, constraints | 6 · tool_sequence, pagination, context, cards, constraints |
| lost-luggage | en | 26 | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints |
| snow-line | en | 27 | 3 · decision | 3 · decision | 3 · decision | 3 · decision | 3 · decision | 3 · decision | 3 · decision |
| copper-print | en | 25 | 1 · context, cards, constraints | 1 · context, cards, constraints | 1 · context, cards, constraints | 1 · context, cards, constraints | 1 · context, cards, constraints | 1 · context, cards, constraints | 1 · context, cards, constraints |
| rowing-dinner | en | 29 | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 7 · tool_sequence, decision, context, cards, constraints | 7 · tool_sequence, decision, context, cards, constraints | 7 · tool_sequence, decision, context, cards, constraints |
| station-piano | en | 23 | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints |
| garden-sketch | en | 28 | 3 · tool_sequence, decision, context, cards, constraints | 6 · context, constraints | 6 · context, constraints | 6 · context, constraints | 6 · context, constraints | 6 · context, constraints | 6 · context, constraints |
| tram-depot | zh | 26 | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints |
| paper-kites | zh | 27 | 8 · tool_sequence, context, cards, constraints | 17 · tool_sequence, context, cards, constraints, decision, compare_products | 17 · tool_sequence, context, cards, constraints, decision, compare_products | 17 · tool_sequence, context, cards, constraints, decision, compare_products | 18 · context | 18 · context | 18 · context |
| stage-pass | zh | 26 | 3 · tool_sequence | 17 · context | 17 · context | 17 · context | 17 · context | 17 · context | 17 · context |
| library-dance | zh | 29 | 1 · context, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 6 · tool_sequence, pagination, reference | 6 · tool_sequence, pagination, reference | 6 · tool_sequence, pagination, reference | 6 · tool_sequence, pagination, reference |
| studio-attic | zh | 28 | 7 · context, constraints | 11 · tool_sequence, context, cards, constraints, protected | 11 · tool_sequence, context, cards, constraints, protected | 11 · tool_sequence, context, cards, constraints, protected | 11 · tool_sequence, context, cards, constraints, protected | 21 · context, protected | 21 · context, protected |
| orchard-road | zh | 26 | 9 · tool_sequence, decision, context, cards, constraints | 9 · tool_sequence, decision, context, cards, constraints | 9 · tool_sequence, decision, context, cards, constraints | 9 · tool_sequence, decision, context, cards, constraints | 9 · tool_sequence, decision, context, cards, constraints | 9 · tool_sequence, decision, context, cards, constraints | 9 · tool_sequence, decision, context, cards, constraints |
| jazz-trio | mixed | 26 | 3 · tool_sequence, decision, context, cards, constraints | 3 · tool_sequence, decision, context, cards, constraints | 3 · tool_sequence, decision, context, cards, constraints | 3 · tool_sequence, decision, context, cards, constraints | 3 · tool_sequence, decision, context, cards, constraints | 3 · tool_sequence, decision, context, cards, constraints | 3 · tool_sequence, decision, context, cards, constraints |
| thesis-poster | mixed | 29 | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints | 4 · tool_sequence, reference, context, cards, constraints |
| indigo-dye | mixed | 27 | 1 · context, constraints | 6 · reference | 6 · reference | 7 · context, constraints | 7 · context, constraints | 7 · context, constraints | 7 · context, constraints |
| roadside-cafe | mixed | 29 | 8 · context, protected | 8 · context, protected | 8 · context, protected | 8 · context, protected | 8 · context, protected | 9 · tool_sequence, reference, context | 9 · tool_sequence, reference, context |

These are authored simulations on one catalog. Individual turns in a session are related. Use `make verify-itineraries` to regrade all archived responses, `make eval-itineraries` to run the seven services in sequence or `make check-itinerary-replicas` to replay the current service across two processes sharing Redis. Run `python -m eval.journeys --itineraries --inspect ID` to trace a conversation.

## Development replay

The preceding [48 scripts](../../reference_tasks.jsonl) helped identify errors when binding card positions, prices and references to previous searches. This replay is separate from the new conversations above.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| references | 12/48 | 6/16 | 4/16 | 2/16 | 624/728 | 728 | 0 | 4 |
| literals | 24/48 | 11/16 | 10/16 | 3/16 | 679/728 | 728 | 0 | 2 |
| no-direction | 45/48 | 16/16 | 14/16 | 15/16 | 720/728 | 728 | 0 | 0 |
| itineraries | 45/48 | 16/16 | 14/16 | 15/16 | 724/728 | 728 | 0 | 0 |
