# Returning to an earlier product category

Each of the [distinct conversations](../../journey_tasks.jsonl) switches category and later returns. We fixed the [models and scoring](protocol.json) before drafting these 48 scripts and sealed all 726 requests before inference. We checked for exact and masked duplicates within the sample and against 296,966 earlier inputs. The mask removes product types, colors, brands and numbers. This check covers project inputs. Similar meanings and overlap with pretraining remain possible.

Each length group has six English, six Chinese and four bilingual conversations. Each one starts with an empty session, continues with the actual service state after errors and passes only when every turn passes. We check tool order, product IDs, filters, references, choices and the requested price range. In a comparison followed by a choice, the comparison must use the correct pair and the choice must select the winner computed from the catalog. [Scoring](../../context_policy_report.py)

## Complete conversations

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| continuity | 0/48 | 0/16 | 0/16 | 0/16 | 334/726 | 709 | 0 | 28 |
| navigation | 18/48 | 11/16 | 7/16 | 0/16 | 602/726 | 726 | 0 | 10 |
| journeys | 24/48 | 11/16 | 10/16 | 3/16 | 614/726 | 726 | 0 | 10 |

The [continuity service](../continuity/README.md) predates category memory. The [navigation service](../navigation/audit.md) already retains four inactive searches. The new service uses the same Qwen model, catalog, ranker, tools and literal parsing as navigation. It learns from [paired requests](../../followup_contrasts.py) about a revised search or a newly displayed page. The last column counts replies showing any product outside the requested budget.

| New service compared with | Gained | Lost | Both passed | Both failed |
| --- | --- | --- | --- | --- |
| continuity | 24 | 0 | 0 | 24 |
| navigation | 6 | 0 | 18 | 24 |

| Service | English | Chinese | Bilingual |
| --- | --- | --- | --- |
| continuity | 0/18 | 0/18 | 0/12 |
| navigation | 7/18 | 8/18 | 3/12 |
| journeys | 10/18 | 11/18 | 3/12 |

## What happens at each change of category?

Here the unit is one request. The category count requires a successful search in the requested category. Exact filters also require all other fields, including price and availability. The last column adds the remaining turn checks, including any follow-up actions. Returns are split by whether the shopper asks for the same filters or different ones. Late returns and returns with successful histories are overlapping subsets. A request that should trigger a question about an expired search contributes to session scores and stays out of search counts.

| Change | Service | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| New category | continuity | 128 | 101 | 101 | 101 |
| New category | navigation | 128 | 125 | 125 | 125 |
| New category | journeys | 128 | 125 | 125 | 125 |
| Return | continuity | 173 | 80 | 5 | 5 |
| Same filters | continuity | 139 | 68 | 3 | 3 |
| Return after all services passed earlier turns | continuity | 24 | 12 | 1 | 1 |
| Return | navigation | 173 | 150 | 121 | 120 |
| Same filters | navigation | 139 | 124 | 103 | 103 |
| Return after all services passed earlier turns | navigation | 24 | 23 | 20 | 20 |
| Return | journeys | 173 | 150 | 128 | 127 |
| Same filters | journeys | 139 | 124 | 111 | 111 |
| Return after all services passed earlier turns | journeys | 24 | 23 | 21 | 21 |
| Changed filters | continuity | 34 | 12 | 2 | 2 |
| Changed filters | navigation | 34 | 26 | 18 | 17 |
| Changed filters | journeys | 34 | 26 | 17 | 16 |
| Return on turn 21+ | continuity | 52 | 23 | 2 | 2 |
| Return on turn 21+ | navigation | 52 | 43 | 32 | 31 |
| Return on turn 21+ | journeys | 52 | 43 | 33 | 32 |

## First failures

| Session | Language | Turns | continuity | navigation | journeys |
| --- | --- | --- | --- | --- | --- |
| gardening-class | en | 5 | 5 · context, constraints, protected | Pass | Pass |
| matinee | en | 6 | 2 · tool_sequence, context, cards, constraints, protected | 2 · tool_sequence, context, cards, constraints, protected | 2 · tool_sequence, context, cards, constraints, protected |
| night-shift | en | 6 | 3 · tool_sequence, reference, context, cards, constraints | Pass | Pass |
| choosing-souvenirs | en | 6 | 5 · context | Pass | Pass |
| costume-fittings | en | 7 | 4 · tool_sequence, context, cards, constraints, protected | 4 · tool_sequence, context, cards, constraints, protected | 4 · tool_sequence, context, cards, constraints, protected |
| bicycle-messenger | en | 8 | 5 · tool_sequence, reference, context | Pass | Pass |
| orchestra | zh | 5 | 4 · context, constraints | Pass | Pass |
| apartment-move | zh | 6 | 4 · context, protected | Pass | Pass |
| island-ferry | zh | 6 | 5 · context, constraints | Pass | Pass |
| tea-party | zh | 7 | 6 · tool_sequence, context, cards, constraints, protected | 6 · context, constraints | 6 · context, constraints |
| hostel-checkin | zh | 8 | 6 · context, constraints, protected | Pass | Pass |
| book-fair | zh | 6 | 5 · context | Pass | Pass |
| tailor-visit | mixed | 5 | 4 · context, constraints | 2 · reference | 2 · reference |
| dance-break | mixed | 6 | 2 · tool_sequence, context, cards, constraints | Pass | Pass |
| anniversary-dinner | mixed | 7 | 5 · tool_sequence, context, constraints | Pass | Pass |
| trail-lunch | mixed | 8 | 6 · tool_sequence, reference, context, cards, constraints | 7 · context, constraints | 7 · context, constraints |
| tennis-weekend | en | 10 | 6 · tool_sequence, reference, context | Pass | Pass |
| opera-house | en | 11 | 6 · tool_sequence, context, cards, constraints, protected | Pass | Pass |
| laurel-donation | en | 12 | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| wedding-party | en | 13 | 3 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints | 5 · tool_sequence, reference, context, cards, constraints |
| studio-portrait | en | 14 | 6 · tool_sequence, reference, context | 6 · tool_sequence, reference, context | Pass |
| winter-commute | en | 15 | 5 · tool_sequence, context, cards, constraints | Pass | Pass |
| print-stall | zh | 10 | 6 · tool_sequence, context | 8 · tool_sequence, decision, context | 8 · tool_sequence, decision, context |
| badminton-club | zh | 11 | 9 · tool_sequence, context, cards, constraints | 9 · context, constraints | Pass |
| changing-room | zh | 15 | 5 · tool_sequence, reference, context | Pass | Pass |
| pierced-ears | zh | 13 | 5 · tool_sequence, reference, context | 5 · tool_sequence, reference, context | Pass |
| evening-yoga | zh | 14 | 7 · context, protected | Pass | Pass |
| costume-fund | zh | 15 | 1 · context | Pass | Pass |
| team-raffle | mixed | 10 | 2 · tool_sequence, reference, context, cards, constraints | 9 · context, constraints, protected, price | 9 · context, constraints, protected, price |
| morning-swim | mixed | 11 | 9 · context, constraints | Pass | Pass |
| sunday-market | mixed | 13 | 6 · tool_sequence, context | 6 · context, constraints | 6 · context, constraints |
| rural-post | mixed | 15 | 3 · tool_sequence, decision, context | 3 · tool_sequence, decision, context | 3 · tool_sequence, decision, context |
| commencement-photos | en | 23 | 6 · tool_sequence, pagination, context, cards, constraints | 17 · context, constraints | Pass |
| cabin-rental | en | 25 | 15 · tool_sequence, context, constraints, protected, price | 18 · tool_sequence, context, cards, constraints | 18 · tool_sequence, context, cards, constraints |
| concession-counter | en | 25 | 14 · tool_sequence, context, cards, constraints, protected | 16 · context, constraints | Pass |
| kerala-visit | en | 26 | 5 · tool_sequence | 24 · tool_sequence, context, cards, constraints, protected | 24 · tool_sequence, context, cards, constraints, protected |
| campus-store | en | 27 | 1 · tool_sequence, context, cards, constraints, protected | 1 · context | 1 · context |
| marathon-gearing | en | 31 | 5 · tool_sequence, reference, context | 13 · tool_sequence, context, cards, constraints, protected | 13 · tool_sequence, context, cards, constraints, protected |
| wool-shop | zh | 23 | 5 · tool_sequence, pagination, context, cards, constraints | 19 · tool_sequence, context, cards, constraints, protected | 19 · tool_sequence, context, cards, constraints, protected |
| chamber-concert | zh | 25 | 14 · tool_sequence, context, cards, constraints, protected | 21 · context, constraints | Pass |
| dorm-laundry | zh | 25 | 1 · context | 10 · tool_sequence, reference, context, cards, constraints | 10 · tool_sequence, reference, context, cards, constraints |
| studio-costume | zh | 27 | 1 · context, constraints | 18 · context, constraints | 18 · context, constraints |
| jewellery-counter | zh | 27 | 10 · tool_sequence, context | 6 · tool_sequence, pagination, context, cards, constraints | 6 · tool_sequence, pagination, context, cards, constraints |
| mountain-inn | zh | 31 | 15 · tool_sequence, context, cards, constraints, protected | 25 · tool_sequence, context, cards, constraints, protected | 25 · tool_sequence, context, cards, constraints, protected |
| film-club | mixed | 24 | 11 · context, constraints | 16 · context | 21 · context, constraints |
| exchange-student | mixed | 25 | 9 · tool_sequence | 15 · context, constraints | 20 · context, constraints |
| summer-vows | mixed | 28 | 4 · tool_sequence, context, constraints | 25 · context, constraints | 25 · context, constraints |
| fishing-week | mixed | 30 | 15 · context | 16 · context, constraints | 16 · context, constraints |

These are authored simulations on one catalog. Individual turns in a session are related. Use `make verify-journeys` to regrade all archived responses, `make eval-journeys` to run the three services in sequence or `make check-journey-replicas` to replay the current service across two processes sharing Redis. Run `python -m eval.journeys --inspect ID` to trace one conversation.

## Development replay

The preceding 36 scripts helped identify mistakes involving full search returns and pages already shown. We applied the [same comparison label correction](../navigation/audit.md) to both services. This replay is separate from the new conversations above.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| navigation | 19/36 | 10/12 | 6/12 | 3/12 | 485/534 | 534 | 0 | 0 |
| journeys | 23/36 | 12/12 | 7/12 | 4/12 | 504/534 | 534 | 0 | 0 |
