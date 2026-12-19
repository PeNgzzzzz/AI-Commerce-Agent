# Cross-category shopping and references to earlier choices

The [service and scorer](protocol.json) were frozen at 2026-12-18T17:43:34.166513+00:00. The [conversations](../../pointer_tasks.jsonl) were sealed at 2026-12-18T18:05:41.593831+00:00, before recording. The test contains 48 conversations, 734 requests and 74 catalog categories. Each length band has six English, six Chinese and four bilingual conversations. A conversation passes only when every turn has the expected tools, state, selections and constraints. Each service follows its own history, including errors. Only one previous exchange is kept as raw text.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rules | 0/48 | 0/16 | 0/16 | 0/16 | 193/734 | 0 | 0 | 16 |
| continuity | 0/48 | 0/16 | 0/16 | 0/16 | 250/734 | 689 | 0 | 8 |
| references | 11/48 | 4/16 | 5/16 | 2/16 | 547/734 | 734 | 0 | 1 |
| itineraries | 15/48 | 7/16 | 6/16 | 2/16 | 569/734 | 734 | 0 | 1 |
| without-grounding | 15/48 | 7/16 | 6/16 | 2/16 | 570/734 | 734 | 0 | 1 |
| pointers | 22/48 | 10/16 | 10/16 | 2/16 | 613/734 | 734 | 0 | 2 |

Rules uses the local planner. Continuity predates category memory. References and itineraries are earlier Qwen releases. The full update (pointers) learns page, owner, action, availability and ordered card references from 59,350 [generated inputs](../../pointer_examples.py) using the same Qwen forward pass. A second classifier learns from 4,736 [descriptions](../../purpose_examples.py) across all catalog categories. Without-grounding runs the updated service with the previous weights. It omits both new classifiers. All earlier arrays are checked for exact equality. The last column counts replies displaying any product outside the requested price interval.

![Complete conversations overall, after an edit and across 23–31 turns](completion.svg)

The [controlled replay](decisions.md) measures which individual decisions depend on Qwen. It also inspects the filters and the original and most recent choice criteria saved before each return. The [original 245 requests](original/scores.md) are a separate regression check.

## Paired conversation outcomes

| Full update compared with | Gained | Lost | Both pass | Both fail | Two-sided sign test |
| --- | --- | --- | --- | --- | --- |
| rules | 22 | 0 | 0 | 26 | 4.768e-07 |
| continuity | 22 | 0 | 0 | 26 | 4.768e-07 |
| references | 12 | 1 | 10 | 25 | 0.003418 |
| itineraries | 8 | 1 | 14 | 25 | 0.03906 |
| without-grounding | 8 | 1 | 14 | 25 | 0.03906 |

The sign tests use complete conversations, with ties omitted. They describe these hand-authored scripts. The comparisons overlap, with no adjustment for multiple tests. Turn counts are correlated within a conversation.

| Service | English | Chinese | Bilingual |
| --- | --- | --- | --- |
| itineraries | 6/18 | 6/18 | 3/12 |
| without-grounding | 6/18 | 6/18 | 3/12 |
| pointers | 6/18 | 11/18 | 5/12 |

## Switching categories and borrowing a budget

| Request | Service | Turns | Right category | Exact filters | Passed |
| --- | --- | --- | --- | --- | --- |
| Changed filters | itineraries | 53 | 41 | 34 | 34 |
| Changed filters | pointers | 53 | 43 | 38 | 38 |
| Changed filters | without-grounding | 53 | 41 | 34 | 34 |
| New category | itineraries | 115 | 105 | 102 | 101 |
| New category | pointers | 115 | 104 | 104 | 104 |
| New category | without-grounding | 115 | 105 | 102 | 101 |
| Return | itineraries | 198 | 167 | 151 | 150 |
| Return | pointers | 198 | 169 | 162 | 162 |
| Return | without-grounding | 198 | 167 | 151 | 150 |
| Return on turn 21+ | itineraries | 54 | 42 | 33 | 33 |
| Return on turn 21+ | pointers | 54 | 42 | 38 | 38 |
| Return on turn 21+ | without-grounding | 54 | 42 | 33 | 33 |

The wording checks include 392,457 distinct prior messages and a second check that masks category names and amounts. The scripts have distinct category sequences. The 47 named pairs avoid the 208 previously detected pairs in both directions. 24 transfers name the target first and 23 name the budget owner first. One name falls outside the 18 categories sampled by the reference classifier on 30 requests. Both names fall outside on 17. The catalog is shared, and Qwen may have seen these words during pretraining.

| Service | Mention order | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| itineraries | Target first | 24 | 21 | 18 | 18 |
| itineraries | Source first | 23 | 15 | 11 | 11 |
| without-grounding | Target first | 24 | 21 | 18 | 18 |
| without-grounding | Source first | 23 | 15 | 11 | 11 |
| pointers | Target first | 24 | 21 | 19 | 19 |
| pointers | Source first | 23 | 17 | 14 | 14 |

| Service | Names outside training list | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| rules | One | 30 | 0 | 0 | 0 |
| rules | Both | 17 | 0 | 0 | 0 |
| continuity | One | 30 | 1 | 1 | 1 |
| continuity | Both | 17 | 1 | 0 | 0 |
| references | One | 30 | 23 | 17 | 17 |
| references | Both | 17 | 13 | 11 | 11 |
| itineraries | One | 30 | 23 | 18 | 18 |
| itineraries | Both | 17 | 13 | 11 | 11 |
| without-grounding | One | 30 | 23 | 18 | 18 |
| without-grounding | Both | 17 | 13 | 11 | 11 |
| pointers | One | 30 | 25 | 21 | 21 |
| pointers | Both | 17 | 13 | 12 | 12 |

## Returning after a detour

| Service | Turns away | Returns | Correct | Correct history | Correct history and return |
| --- | --- | --- | --- | --- | --- |
| itineraries | 1–4 | 116 | 94 | 47 | 43 |
| itineraries | 5–9 | 42 | 32 | 15 | 14 |
| itineraries | 10+ | 40 | 24 | 7 | 6 |
| without-grounding | 1–4 | 116 | 94 | 47 | 43 |
| without-grounding | 5–9 | 42 | 32 | 15 | 14 |
| without-grounding | 10+ | 40 | 24 | 7 | 6 |
| pointers | 1–4 | 116 | 100 | 68 | 68 |
| pointers | 5–9 | 42 | 35 | 20 | 19 |
| pointers | 10+ | 40 | 27 | 14 | 11 |

A visit includes inspecting cards or changing pages. The gap counts requests between leaving and returning to the category. Correct history requires every earlier turn to pass for that version. Every long script has a return on turn 21 or later after ten or more intervening requests.

| Service | Page only | Page with action | Compare and choose | All compound requests | Expired search |
| --- | --- | --- | --- | --- | --- |
| itineraries | 22/27 | 34/38 | 24/31 | 66/78 | 0/3 |
| without-grounding | 22/27 | 34/38 | 24/31 | 66/78 | 0/3 |
| pointers | 22/27 | 33/38 | 27/31 | 69/78 | 0/3 |

## First failures on the new scripts

| Conversation | Length | First missed turn and checks | Shopper | Expected | Observed |
| --- | --- | --- | --- | --- | --- |
| river-camp | 6 | 3 · tool_sequence, context, cards, constraints, protected | How about track pants? Allow as much as $74 for those. | search_products | ask_clarification |
| sewing-class | 6 | 2 · reference | Set the two after the first one next to each other for comparison. | compare_products | compare_products |
| airport-pickup | 8 | 2 · tool_sequence, decision, context, cards, constraints | I want the smaller bill out of items two and three. | choose_product | ask_clarification |
| violin-recital | 6 | 6 · decision | Of the closing and opening sets in this list, pick the cheaper one. | choose_product | choose_product |
| rooftop-toast | 6 | 3 · tool_sequence, context, cards, constraints, protected | Let's move to ties. $77 is as far as I'll go on one. | search_products | ask_clarification |
| city-walk | 7 | 4 · tool_sequence, context, cards, constraints, protected | Any caps for $82 or less for the same outing? | search_products | ask_clarification |
| dance-studio | 11 | 5 · tool_sequence, context, cards, constraints, protected | Now let's try dupattas, as much as $76 for one. | search_products | ask_clarification |
| winter-practice | 13 | 12 · decision, compare_products | Compare the final two in reverse order, then pick the one that's easier on my wallet. | compare_products choose_product | compare_products choose_product |
| coastal-trail | 15 | 1 · tool_sequence, context, cards, constraints, protected | For a coastal hike, show in-stock sports sandals through $161 inclusive. | search_products | ask_clarification |
| gym-locker | 13 | 12 · context | 价钱这条别动，没货的也可以列出来。 | refine_search | refine_search |
| overnight-bus | 10 | 2 · tool_sequence | 第一批先跳过去，我想浏览后面一页睡衣套装。 | show_more | show_more get_product_details |
| campus-radio | 13 | 3 · tool_sequence, decision, context, cards, constraints | 首件和尾件，选价格更亲民的那件。 | choose_product | ask_clarification |
| orchard-volunteer | 27 | 7 · tool_sequence, pagination, reference, context, cards, constraints | Check the following page and compare the bottom two jackets, bottom one first. | show_more compare_products | ask_clarification |
| gallery-opening | 25 | 7 · tool_sequence, decision, context, cards, constraints | Pick whichever belt is more affordable among the last two, middle one first. | choose_product | ask_clarification |
| summer-cabin | 27 | 13 · context, cards, constraints | Take the most recent limit on watches and search for flip flops using just that price. | search_products | search_products |
| charity-mile | 29 | 22 · tool_sequence, decision, context, cards, constraints | Use the basis for my first ever tracksuit choice for items one and three. | choose_product | ask_clarification |
| winter-birthday | 28 | 24 · tool_sequence, decision, context, cards, constraints | Keep to the standard I had when choosing a set at first. Decide between third and first. | choose_product | ask_clarification |
| ballet-evening | 28 | 10 · tool_sequence, context, cards, constraints, protected | 场外戴的帽子也要看，卖到90美元都能接受。 | search_products | ask_clarification |
| rainy-season | 28 | 2 · tool_sequence, decision, context, cards, constraints | 从当中那双和底下那双中选评分高的吧。 | choose_product | ask_clarification |
| family-portrait | 26 | 23 · context, constraints, protected | 手提包改用首饰套装最后确定的预算再查，库存方面别跟着改。 | search_products | search_products |
| island-kiosk | 27 | 1 · tool_sequence, context, cards, constraints, protected | 沙滩那边的小店缺码，这边找凉鞋，现货，158美元以下不算158。 | search_products | ask_clarification |
| indie-stage | 26 | 23 · context | 单把手拿包当时的预算挪过来给袜子，不要现货条件，按这个搜。 | search_products | search_products |
| radio-fundraiser | 26 | 1 · context, protected | 慈善义卖那天会降温，先看看围巾现货，116美元以下，不算116。 | search_products | search_products |
| alumni-weekend | 26 | 11 · tool_sequence, decision, context, cards, constraints | Take the highest rated between the third pair and the opening pair. | choose_product | ask_clarification |
| textile-tour | 27 | 3 · tool_sequence, decision | 第一条跟第二条比价钱，我要实惠一些的。 | choose_product | compare_products choose_product |
| night-run | 27 | 23 · context | 再找T恤，改成牛仔裤的预算就行，库存不跟过去。 | search_products | search_products |

## New 64-turn histories

Each of [six pairs](../../pointer_pairs.jsonl) changes only the revised budget on turn 2 or the choice criterion on turn 3. The requests from turn 4 on are identical within a pair. Turn 4 makes a second choice. The shopper then visits four other categories. Turn 62 borrows the revised budget, turn 63 restores the original category after 58 intervening requests, and turn 64 chooses using the first criterion. Both histories must pass all three final requests for a pair to pass.

The pairs were sealed with the 48 main scripts. We checked paths, named transfers and wording against those scripts and earlier samples. Within each pair, most requests repeat. These 12 histories are scored separately. The [choice check](../../context_policy_report.py) requires the right criterion even if the cheapest and highest-rated product coincide.

| Service | Complete | Correct turns | Borrow | Restore | Choose | All three | Pairs | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| itineraries | 0/12 | 580/768 | 8 | 10 | 8 | 6 | 3/6 | 764 | 0 | 2 |
| without-grounding | 0/12 | 584/768 | 8 | 10 | 8 | 6 | 3/6 | 764 | 0 | 2 |
| pointers | 0/12 | 686/768 | 12 | 12 | 10 | 10 | 5/6 | 764 | 0 | 2 |

| Service | Changed field | Language | First history | Second history | Passed all three |
| --- | --- | --- | --- | --- | --- |
| itineraries | budget | en | sketchbook-a | sketchbook-b | both |
| itineraries | priority | en | chamber-concert-a | chamber-concert-b | neither |
| itineraries | budget | zh | photography-club-a | photography-club-b | both |
| itineraries | priority | zh | wedding-table-a | wedding-table-b | neither |
| itineraries | budget | mixed | consulting-trip-a | consulting-trip-b | both |
| itineraries | priority | mixed | harbour-week-a | harbour-week-b | neither |
| without-grounding | budget | en | sketchbook-a | sketchbook-b | both |
| without-grounding | priority | en | chamber-concert-a | chamber-concert-b | neither |
| without-grounding | budget | zh | photography-club-a | photography-club-b | both |
| without-grounding | priority | zh | wedding-table-a | wedding-table-b | neither |
| without-grounding | budget | mixed | consulting-trip-a | consulting-trip-b | both |
| without-grounding | priority | mixed | harbour-week-a | harbour-week-b | neither |
| pointers | budget | en | sketchbook-a | sketchbook-b | both |
| pointers | priority | en | chamber-concert-a | chamber-concert-b | neither |
| pointers | budget | zh | photography-club-a | photography-club-b | both |
| pointers | priority | zh | wedding-table-a | wedding-table-b | both |
| pointers | budget | mixed | consulting-trip-a | consulting-trip-b | both |
| pointers | priority | mixed | harbour-week-a | harbour-week-b | both |

## Recognizing a product from its use

These [74 separate requests](../../purpose_tasks.jsonl) give one description per catalog category, with 37 in each language. They were written after the freeze. The literal filter parser and the name matcher find no category. These categories are known to the model. The test measures new descriptions of known goods.

The recorder observes the category on the model proposal without changing the public response. The product check requires at least one result and every returned item in the intended category. A complete pass also requires a search with the expected tool, session state and product facts. The English and Chinese columns count complete passes. The questions are independent of the dialogue scores.

| Service | Proposed category | Returned products | Complete | English | Chinese | Qwen calls | Fallbacks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| itineraries | 45/74 | 45/74 | 44/74 | 24/37 | 20/37 | 74 | 0 |
| without-grounding | 45/74 | 45/74 | 44/74 | 24/37 | 20/37 | 74 | 0 |
| pointers | 65/74 | 65/74 | 64/74 | 34/37 | 30/37 | 74 | 0 |

### Missed proposals or final responses for the full update

| Request | Expected | Proposed | Response checks missed |
| --- | --- | --- | --- |
| use-10 | camisoles | trunk | intent |
| use-18 | duffel_bag | bath_robe | intent |
| use-25 | handbags | backpacks | intent |
| use-31 | jewellery_set | earrings | intent |
| use-32 | kurta_sets | skirts | intent |
| use-38 | lounge_shorts | lounge_pants | intent |
| use-46 | pendant | pendant | tool_sequence |
| use-54 | shorts | capris | intent |
| use-68 | tracksuits | kurta_sets | intent |
| use-71 | tshirts | sweatshirts | intent |

## Repeated 10- and 64-turn probes

These [12 paired histories](../depth/README.md) are a separate regression check. They vary the initial price or choice criterion, with the same three final requests. Both variants must pass the final three turns for a pair to pass. The middle requests intentionally repeat. Results here describe these 12 scripts separately from the new conversations.

| Service | Length | Complete | Borrow | Restore | Choose | All three | Pairs | Correct turns | Over budget | Over budget without a category |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| itineraries | 10 | 2/24 | 10 | 18 | 14 | 6 | 3/12 | 198/240 | 1 | 0 |
| itineraries | 64 | 0/24 | 4 | 4 | 2 | 2 | 1/12 | 628/1536 | 348 | 346 |
| pointers | 10 | 24/24 | 24 | 24 | 24 | 24 | 12/12 | 240/240 | 0 | 0 |
| pointers | 64 | 22/24 | 22 | 22 | 22 | 22 | 11/12 | 1530/1536 | 0 | 0 |

| Service | Both lengths | Only 10 | Only 64 | Neither |
| --- | --- | --- | --- | --- |
| itineraries | 2 | 4 | 0 | 18 |
| pointers | 22 | 2 | 0 | 0 |

## Development replay

The first three rows use the [itineraries conversations](../itineraries/README.md). The final two run the same update on [references](../references/README.md) and [renewals](../renewals/README.md). All three samples informed development and are excluded from the new scores.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| itineraries | 11/48 | 10/16 | 1/16 | 0/16 | 544/734 | 731 | 1 | 0 |
| without-grounding | 14/48 | 10/16 | 4/16 | 0/16 | 575/734 | 734 | 0 | 0 |
| pointers | 45/48 | 16/16 | 15/16 | 14/16 | 728/734 | 734 | 0 | 0 |
| pointers on references | 45/48 | 16/16 | 16/16 | 13/16 | 724/728 | 728 | 0 | 0 |
| pointers on renewals | 44/48 | 16/16 | 15/16 | 13/16 | 694/698 | 698 | 0 | 0 |

Run `make eval-pointers` for a new recording outside the archive, or `make verify-pointers` to rescore the saved replies. Use `python -m eval.pointers --inspect ID` to see individual steps.
