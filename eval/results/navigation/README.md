# Does the agent preserve a search while the shopper changes categories?

Each of the [36 new scripts](../../navigation_tasks.jsonl) starts a different conversation. Each length group includes five English scripts, five Chinese scripts and two that change languages. Every script switches categories and later returns to one. These are authored simulations on one catalog.

We [fixed the services and grading](protocol.json) before writing the requests and sealed the scripts before inference. We checked all 534 messages for exact and masked duplicates within this sample and against 291,358 earlier project inputs, including the [preceding conversations](../detours/README.md). The check masks product types, colors, brands and numbers. It cannot exclude similar meanings or overlap with pretraining.

Each version receives the same messages through the API. Sessions continue even after a failure, using the actual results. An entire script passes only if every turn executes the requested tools in order, respects the price limit and passes the [reference, product and filter checks](../../context_policy_report.py). Each conversation contributes one result. The last column counts responses showing an item beyond the requested limit, including those after earlier errors.

## Complete conversations

| Policy | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Budget source | 17/36 | 8/12 | 6/12 | 3/12 | 473/534 | 534 | 0 | 0 |
| Search and page | 16/36 | 8/12 | 5/12 | 3/12 | 474/534 | 534 | 0 | 0 |
| Budget source + latest parser | 18/36 | 8/12 | 7/12 | 3/12 | 480/534 | 534 | 0 | 0 |
| Search and page + latest parser | 17/36 | 8/12 | 6/12 | 3/12 | 481/534 | 534 | 0 | 0 |
| Current service | 17/36 | 8/12 | 6/12 | 3/12 | 481/534 | 534 | 0 | 0 |

| Policy | English | Chinese | Both languages |
| --- | --- | --- | --- |
| Budget source | 7/15 | 7/15 | 3/6 |
| Search and page | 6/15 | 7/15 | 3/6 |
| Budget source + latest parser | 7/15 | 7/15 | 4/6 |
| Search and page + latest parser | 6/15 | 7/15 | 4/6 |
| Current service | 6/15 | 7/15 | 4/6 |

## What changed on the same conversations?

The [budget source service](../boundaries/README.md) predates the classifier for [switching searches and pages](../switches/README.md). The two parser controls keep the earlier models but use the current price and availability checks. The final comparison changes only how the decoder combines page predictions. It retains all the same weights. A vote to advance can now reinforce the page prediction only when the action model also favors advancing by at least three score units. This limits accidental changes to the products referenced by number.

| Current service compared with | Gained | Lost | Both passed | Both failed |
| --- | --- | --- | --- | --- |
| Budget source | 1 | 1 | 16 | 18 |
| Search and page | 1 | 0 | 16 | 19 |
| Budget source + latest parser | 0 | 1 | 17 | 18 |
| Search and page + latest parser | 0 | 0 | 17 | 19 |

A difference of one conversation shifts the rate by about 2.8 percentage points. These small groups do not establish a production success rate.

## Where did each conversation first fail?

Each cell shows the first failed turn and checks, or a pass for the entire conversation.

| Script | Language | Turns | Budget source | Search and page | Budget source + latest parser | Search and page + latest parser | Current service |
| --- | --- | --- | --- | --- | --- | --- | --- |
| commuter | en | 6 | Pass | Pass | Pass | Pass | Pass |
| wedding-guest | en | 5 | 5 · reference | 5 · reference | 5 · reference | 5 · reference | 5 · reference |
| day-trip | en | 7 | 6 · context, constraints | 6 · context, constraints | 6 · context, constraints | 6 · context, constraints | 6 · context, constraints |
| studio | en | 6 | Pass | Pass | Pass | Pass | Pass |
| winter-break | en | 8 | Pass | Pass | Pass | Pass | Pass |
| saturday-walk | zh | 6 | Pass | Pass | Pass | Pass | Pass |
| jewel-case | zh | 5 | Pass | Pass | Pass | Pass | Pass |
| train-station | zh | 7 | 5 · context | 5 · context | 5 · context | 5 · context | 5 · context |
| menswear | zh | 5 | 5 · reference | 5 · reference | 5 · reference | 5 · reference | 5 · reference |
| new-season | zh | 8 | Pass | Pass | Pass | Pass | Pass |
| airport | mixed | 6 | Pass | Pass | Pass | Pass | Pass |
| after-work | mixed | 7 | Pass | Pass | Pass | Pass | Pass |
| poolside | en | 10 | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected |
| overnight | en | 12 | 8 · tool_sequence, reference, context, cards, constraints | 8 · tool_sequence, reference, context, cards, constraints | 8 · tool_sequence, reference, context, cards, constraints | 8 · tool_sequence, reference, context, cards, constraints | 8 · tool_sequence, reference, context, cards, constraints |
| club-run | en | 13 | Pass | Pass | Pass | Pass | Pass |
| market-day | en | 14 | Pass | 8 · tool_sequence, reference, context | Pass | 8 · tool_sequence, reference, context | 8 · tool_sequence, reference, context |
| graduation | en | 15 | 2 · reference | 2 · reference | 2 · reference | 2 · reference | 2 · reference |
| office-wardrobe | zh | 10 | 6 · tool_sequence, reference, context | 6 · tool_sequence, reference, context | 6 · tool_sequence, reference, context | 6 · tool_sequence, reference, context | 6 · tool_sequence, reference, context |
| winter-gift | zh | 10 | Pass | Pass | Pass | Pass | Pass |
| workout | zh | 12 | 9 · context, constraints | 11 · tool_sequence, context, cards, constraints | 9 · context, constraints | 11 · tool_sequence, context, cards, constraints | 11 · tool_sequence, context, cards, constraints |
| journey | zh | 13 | Pass | Pass | Pass | Pass | Pass |
| family-gifts | zh | 14 | Pass | Pass | Pass | Pass | Pass |
| carry-on | mixed | 12 | 5 · tool_sequence, context, cards, constraints, protected | 5 · tool_sequence, context, cards, constraints, protected | Pass | Pass | Pass |
| tea-party | mixed | 11 | Pass | Pass | Pass | Pass | Pass |
| festival-week | en | 23 | 20 · tool_sequence, reference, context, constraints, protected | 20 · tool_sequence, reference, context, constraints, protected | 20 · tool_sequence, reference, context, constraints, protected | 20 · tool_sequence, reference, context, constraints, protected | 20 · tool_sequence, reference, context, constraints, protected |
| interviews | en | 25 | 3 · tool_sequence | 3 · tool_sequence | 3 · tool_sequence | 3 · tool_sequence | 3 · tool_sequence |
| coast | en | 26 | Pass | Pass | Pass | Pass | Pass |
| desk-to-dinner | en | 25 | Pass | Pass | Pass | Pass | Pass |
| winter-parcel | en | 31 | 20 · reference | 20 · reference | 20 · reference | 20 · reference | 20 · reference |
| field-trip | zh | 23 | 19 · context, constraints | 19 · context, constraints | 19 · context, constraints | 19 · context, constraints | 19 · context, constraints |
| work-from-home | zh | 24 | 15 · context, constraints | 15 · context, constraints | 15 · context, constraints | 15 · context, constraints | 15 · context, constraints |
| choir | zh | 26 | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| appointment | zh | 26 | Pass | Pass | Pass | Pass | Pass |
| holiday-jewellery | zh | 30 | 2 · reference | 2 · reference | 2 · reference | 2 · reference | 2 · reference |
| layover | mixed | 25 | 16 · context | 16 · context | 16 · context | 16 · context | 16 · context |
| gym-locker | mixed | 28 | 7 · tool_sequence, reference, context | 7 · tool_sequence, reference, context | 7 · tool_sequence, reference, context | 7 · tool_sequence, reference, context | 7 · tool_sequence, reference, context |

Regrade the archived responses with `make verify-navigation`. Use `make eval-navigation` with a new `REPORT_DIR` to run the five services in sequence. Use `make check-navigation-replicas` to compare the current service across two processes sharing Redis.
