# Switching products and reusing earlier choices

The [service and scorer](protocol.json) were frozen at 2026-12-19T02:30:50.645602+00:00. The [conversations](../../clauses_tasks.jsonl) were sealed at 2026-12-19T03:09:30.886778+00:00, before recording. The test contains 48 conversations, 734 requests and 74 catalog categories. Each length band has six English, six Chinese and four bilingual conversations. A conversation passes only when every turn has the expected tools, state, selections and constraints. Each service follows its own history, including errors. Only one previous exchange is kept as raw text.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rules | 0/48 | 0/16 | 0/16 | 0/16 | 185/734 | 0 | 0 | 114 |
| discourse | 14/48 | 8/16 | 5/16 | 1/16 | 629/734 | 733 | 0 | 6 |
| conditions | 18/48 | 9/16 | 6/16 | 3/16 | 647/734 | 733 | 0 | 4 |
| old-weights | 18/48 | 9/16 | 6/16 | 3/16 | 650/734 | 733 | 0 | 4 |
| without-attributes | 19/48 | 9/16 | 8/16 | 2/16 | 651/734 | 733 | 0 | 2 |
| clauses | 19/48 | 9/16 | 8/16 | 2/16 | 651/734 | 733 | 0 | 2 |

Rules uses the local planner. Discourse and conditions are earlier Qwen releases. Old-weights runs the current service with the exact conditions checkpoint. The [clause classifier](../../clause_examples.py) learned from 25,848 examples to distinguish a saved search, a transfer and a new amount, and to predict the price operator and availability instruction separately. The [sequence classifier](../../order_examples.py) learned from 16,110 prompts that change the page, the time of an earlier choice or the owner of the revised filters. The [visual and usage descriptions](../../attribute_examples.py) supplied 4,715 prompts to distinguish new requests from follow-ups and identify the category. Without-attributes removes only this last classifier. Old-weights removes all three. The checkpoint retains all 144 earlier arrays unchanged. The classifiers share one frozen Qwen pass. The last column counts replies displaying any product outside the requested price interval.

![Complete conversations overall, after an edit and across 23–31 turns](completion.svg)

The [controlled replay](decisions.md) measures which individual decisions depend on Qwen. It also inspects the filters and the original and most recent choice criteria saved before each return. The [original 245 requests](original/scores.md) are a separate regression check.

## Paired conversation outcomes

| Full update compared with | Gained | Lost | Both pass | Both fail | Two-sided sign test |
| --- | --- | --- | --- | --- | --- |
| rules | 19 | 0 | 0 | 29 | 3.815e-06 |
| discourse | 5 | 0 | 14 | 29 | 0.0625 |
| conditions | 3 | 2 | 16 | 27 | 1 |
| old-weights | 3 | 2 | 16 | 27 | 1 |
| without-attributes | 0 | 0 | 19 | 29 | 1 |

The sign tests use complete conversations, with ties omitted. They describe these hand-authored scripts. The comparisons overlap, with no adjustment for multiple tests. Turn counts are correlated within a conversation.

| Service | English | Chinese | Bilingual |
| --- | --- | --- | --- |
| conditions | 6/18 | 8/18 | 4/12 |
| old-weights | 6/18 | 8/18 | 4/12 |
| clauses | 7/18 | 8/18 | 4/12 |

## Which predictions changed decisions?

The first comparison adds the clause and sequence classifiers to old-weights. The second adds the attribute classifier to without-attributes. Both comparisons keep the current execution code and all earlier weights fixed. For each script we counted only the first change in the recorded plan or reply. Earlier recorded plans and replies must match exactly. A tie means both passed or both failed at that first change. The two net columns include all later effects as each service follows its own history.

| Sample | Predictions added | Scripts changed | First gain | First loss | First tie | Net turns | Net scripts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Main | Clauses | 26 | 5 | 4 | 17 | 1 | 1 |
| Main | Attributes | 0 | 0 | 0 | 0 | 0 | 0 |
| Purpose | Clauses | 0 | 0 | 0 | 0 | 0 | 0 |
| Purpose | Attributes | 1 | 1 | 0 | 0 | 1 | 1 |
| Context | Clauses | 0 | 0 | 0 | 0 | 0 | 0 |
| Context | Attributes | 2 | 2 | 0 | 0 | 8 | 2 |
| Priced | Clauses | 0 | 0 | 0 | 0 | 0 | 0 |
| Priced | Attributes | 5 | 4 | 0 | 1 | 4 | 4 |
| Stay | Clauses | 0 | 0 | 0 | 0 | 0 | 0 |
| Stay | Attributes | 0 | 0 | 0 | 0 | 0 | 0 |

## Switching categories and borrowing a budget

| Request | Service | Turns | Right category | Exact filters | Passed |
| --- | --- | --- | --- | --- | --- |
| Changed filters | clauses | 70 | 64 | 56 | 56 |
| Changed filters | conditions | 70 | 63 | 58 | 58 |
| Changed filters | old-weights | 70 | 63 | 58 | 58 |
| New category | clauses | 144 | 133 | 130 | 130 |
| New category | conditions | 144 | 133 | 131 | 131 |
| New category | old-weights | 144 | 134 | 132 | 132 |
| Return | clauses | 200 | 192 | 181 | 181 |
| Return | conditions | 200 | 188 | 180 | 180 |
| Return | old-weights | 200 | 189 | 181 | 181 |
| Return on turn 21+ | clauses | 58 | 57 | 54 | 54 |
| Return on turn 21+ | conditions | 58 | 54 | 52 | 52 |
| Return on turn 21+ | old-weights | 58 | 54 | 52 | 52 |

The wording checks include 552,742 distinct prior messages and a second check that masks category names and amounts. The scripts have distinct category sequences. The 65 named pairs avoid the 417 previously detected pairs in both directions. 33 transfers name the target first and 32 name the budget owner first. One name falls outside the 18 categories sampled by the reference classifier on 45 requests. Both names fall outside on 20. The catalog is shared, and Qwen may have seen these words during pretraining.

| Service | Mention order | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| conditions | Target first | 33 | 31 | 30 | 30 |
| conditions | Source first | 32 | 31 | 30 | 30 |
| old-weights | Target first | 33 | 31 | 30 | 30 |
| old-weights | Source first | 32 | 31 | 30 | 30 |
| clauses | Target first | 33 | 30 | 29 | 29 |
| clauses | Source first | 32 | 31 | 29 | 29 |

| Service | Names outside training list | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| rules | One | 45 | 1 | 0 | 0 |
| rules | Both | 20 | 0 | 0 | 0 |
| discourse | One | 45 | 42 | 40 | 40 |
| discourse | Both | 20 | 20 | 20 | 20 |
| conditions | One | 45 | 42 | 40 | 40 |
| conditions | Both | 20 | 20 | 20 | 20 |
| old-weights | One | 45 | 42 | 40 | 40 |
| old-weights | Both | 20 | 20 | 20 | 20 |
| without-attributes | One | 45 | 41 | 38 | 38 |
| without-attributes | Both | 20 | 20 | 20 | 20 |
| clauses | One | 45 | 41 | 38 | 38 |
| clauses | Both | 20 | 20 | 20 | 20 |

## Returning after a detour

| Service | Turns away | Returns | Correct | Correct history | Correct history and return |
| --- | --- | --- | --- | --- | --- |
| conditions | 1–4 | 59 | 51 | 33 | 29 |
| conditions | 5–9 | 120 | 108 | 38 | 37 |
| conditions | 10+ | 21 | 21 | 3 | 3 |
| old-weights | 1–4 | 59 | 51 | 33 | 29 |
| old-weights | 5–9 | 120 | 109 | 38 | 37 |
| old-weights | 10+ | 21 | 21 | 3 | 3 |
| clauses | 1–4 | 59 | 52 | 35 | 32 |
| clauses | 5–9 | 120 | 108 | 44 | 42 |
| clauses | 10+ | 21 | 21 | 3 | 3 |

A visit includes inspecting cards or changing pages. The gap counts requests between leaving and returning to the category. Correct history requires every earlier turn to pass for that version. Every long script has a return on turn 21 or later after ten or more intervening requests.

| Service | Page only | Page with action | Compare and choose | All compound requests | Expired search |
| --- | --- | --- | --- | --- | --- |
| conditions | 11/14 | 34/44 | 18/18 | 52/62 | 4/4 |
| old-weights | 11/14 | 34/44 | 18/18 | 52/62 | 4/4 |
| clauses | 12/14 | 35/44 | 18/18 | 53/62 | 4/4 |

## First failures on the new scripts

| Conversation | Length | First missed turn and checks | Shopper | Expected | Observed |
| --- | --- | --- | --- | --- | --- |
| brass-section | 5 | 4 · reference | Can I get the specs on the pair of suspenders halfway down? | get_product_details | get_product_details |
| inn-laundry | 6 | 5 · tool_sequence, context, cards, constraints, protected | Pull up my bath robes with the earlier ceiling, but include out-of-stock ones this time. | search_products | ask_clarification |
| pit-crew | 8 | 1 · tool_sequence, context, cards, constraints, protected | Find in-stock sweatshirts for a volunteer pit crew with a $94 cap on each. | search_products | ask_clarification |
| boat-house | 5 | 1 · tool_sequence, context, cards, constraints, protected | 给划艇队补几套运动套装，每套不到87美元的有哪些？ | search_products | ask_clarification |
| autumn-fair | 7 | 2 · tool_sequence, reference, context | 你把第二条和排它后面的那条半身裙比一比。 | compare_products | show_more compare_products |
| usher-desk | 7 | 1 · tool_sequence, context | 做引导员想买高跟鞋，最多能花129美元，找几双吧。 | search_products | search_products ask_clarification |
| cycle-errands | 8 | 7 · tool_sequence, reference | Can you move a page ahead on handbags and bring up the bag in spot three there? | show_more get_product_details | show_more |
| canyon-shuttle | 10 | 2 · tool_sequence, reference, context, cards, constraints | Tell me more about the duffel you put after the first two. | get_product_details | ask_clarification |
| service-awards | 11 | 5 · tool_sequence, context, cards, constraints, protected | I'm putting $73 aside per belt. What belts are there in that range? | search_products | ask_clarification |
| bike-post | 13 | 13 · context | Back to mobile pouches with that same limit. Forget the restriction on stock. | search_products | search_products |
| moving-crate | 10 | 6 · tool_sequence, context, cards, constraints, protected | 找几条牛仔裤，我在这项上准备了79美元。 | search_products | ask_clarification |
| stream-crossing | 13 | 5 · tool_sequence, context, cards, constraints, protected | 下水穿的运动凉鞋另有预算，含131美元在内，有货的有哪些？ | search_products | ask_clarification |
| flower-parade | 11 | 3 · tool_sequence, context, cards, constraints | Now look for gloves to go with them, with the price cutoff from the clutches. | search_products | ask_clarification |
| teacher-swap | 12 | 8 · context | Take me back to tops with the original price condition, but accept out-of-stock listings too. | search_products | search_products |
| sound-check | 14 | 6 · tool_sequence, context, cards, constraints, protected | Underneath those we need camisoles. I have $62 per person for that. | search_products | ask_clarification |
| snow-garden | 25 | 7 · context | From the belts carry over the updated price cap alone and show sweatshirts. We can wait for stock. | search_products | search_products |
| customs-window | 26 | 11 · tool_sequence, context, cards, constraints, protected | I'd like bracelets in stock and below $75 for the checkout counter. | search_products | read_only |
| ferry-uniform | 28 | 3 · tool_sequence, context, cards, constraints, protected | New shirts are a separate expense. I can allow $67 per shirt and need them in stock. | search_products | ask_clarification |
| catering-shift | 29 | 5 · tool_sequence, context, cards, constraints, protected | On a different line of the order I have $74 per pair of trousers. Can we look at options? | search_products | ask_clarification |
| weekend-umpires | 31 | 3 · tool_sequence, decision | Comparing costs in my head here, can you choose the cheaper bag of the third and second? | choose_product | compare_products choose_product |
| train-exhibit | 26 | 19 · context | 接着看手提包，改过的预算继续用，缺货也无妨。 | search_products | search_products |
| translation-desk | 27 | 26 · context | 再看看围巾，按上次的价格要求但现在允许缺货了。 | search_products | search_products |
| wardrobe-cubicles | 28 | 8 · tool_sequence, decision, context, cards, constraints | 衬衫这批排在一号后面的两件，哪个更便宜你推荐哪个。 | choose_product | ask_clarification |
| spa-wing | 29 | 6 · tool_sequence, context, cards, constraints | 工作人员另配皮带，先用人字拖的价格上限去筛几条看看。 | search_products | ask_clarification |
| passenger-lounge | 30 | 8 · tool_sequence, reference, context | 再看一页夹克，新一页排第一后面的两件帮我比较下。 | show_more compare_products | show_more ask_clarification |
| home-stay | 23 | 19 · tool_sequence, reference, context | Take trousers one page further and open the last option there. | show_more get_product_details | show_more ask_clarification |
| bunkhouse | 24 | 20 · decision | 衬衫按我改成看评分以前的标准帮我选，从第二件和第一件里挑。 | choose_product | choose_product |
| debate-finals | 25 | 1 · tool_sequence | I have teams going to the debate finals. Show me in-stock ties below $96 for each team member. | search_products | search_products compare_products |
| parcel-route | 26 | 2 · tool_sequence, reference, context | Open the wallet listed just behind the first one so I can read its description. | get_product_details | show_more get_product_details |

## New 64-turn histories

Each of [six pairs](../../clauses_pairs.jsonl) changes only the revised budget on turn 2 or the choice criterion on turn 3. The requests from turn 4 on are identical within a pair. Turn 4 makes a second choice. The shopper then visits four other categories. Turn 62 borrows the revised budget, turn 63 restores the original category after 58 intervening requests, and turn 64 chooses using the first criterion. Both histories must pass all three final requests for a pair to pass.

The pairs were sealed with the 48 main scripts. We checked paths, named transfers and wording against those scripts and earlier samples. Within each pair, most requests repeat. These 12 histories are scored separately. The [choice check](../../context_policy_report.py) requires the right criterion even if the cheapest and highest-rated product coincide.

| Service | Complete | Correct turns | Borrow | Restore | Choose | All three | Pairs | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| conditions | 0/12 | 570/768 | 6 | 6 | 4 | 4 | 2/6 | 766 | 0 | 7 |
| old-weights | 0/12 | 570/768 | 6 | 6 | 4 | 4 | 2/6 | 766 | 0 | 3 |
| clauses | 0/12 | 560/768 | 6 | 6 | 4 | 4 | 2/6 | 766 | 0 | 1 |

| Service | Changed field | Language | First history | Second history | Passed all three |
| --- | --- | --- | --- | --- | --- |
| conditions | budget | en | field-technicians-a | field-technicians-b | neither |
| conditions | priority | en | arena-build-a | arena-build-b | neither |
| conditions | budget | zh | canal-festival-a | canal-festival-b | both |
| conditions | priority | zh | laundry-cafe-a | laundry-cafe-b | both |
| conditions | budget | mixed | station-jubilee-a | station-jubilee-b | neither |
| conditions | priority | mixed | floating-theatre-a | floating-theatre-b | neither |
| old-weights | budget | en | field-technicians-a | field-technicians-b | neither |
| old-weights | priority | en | arena-build-a | arena-build-b | neither |
| old-weights | budget | zh | canal-festival-a | canal-festival-b | both |
| old-weights | priority | zh | laundry-cafe-a | laundry-cafe-b | both |
| old-weights | budget | mixed | station-jubilee-a | station-jubilee-b | neither |
| old-weights | priority | mixed | floating-theatre-a | floating-theatre-b | neither |
| clauses | budget | en | field-technicians-a | field-technicians-b | neither |
| clauses | priority | en | arena-build-a | arena-build-b | neither |
| clauses | budget | zh | canal-festival-a | canal-festival-b | both |
| clauses | priority | zh | laundry-cafe-a | laundry-cafe-b | both |
| clauses | budget | mixed | station-jubilee-a | station-jubilee-b | neither |
| clauses | priority | mixed | floating-theatre-a | floating-theatre-b | neither |

### Did the early decision change the products?

Each service sees three budget pairs and three criterion pairs. Before running the agent, we checked that changing a budget changes the eligible inventory for both categories, and that each criterion pair leaves exactly three eligible products, all with higher ratings at higher prices. The table includes a pair only when both histories pass turns 62–64. For a changed budget we count a change in the set of products on either turn 62 or 63, ignoring order. For a changed criterion we compare winners only when both lists on turn 64 contain identical product IDs in identical order. Correctly restoring a budget or preference can still give the same products.

| Service | Budget pairs passed | Different products | Criterion pairs passed | Same page | Different winner |
| --- | --- | --- | --- | --- | --- |
| conditions | 1 | 1 | 1 | 1 | 1 |
| old-weights | 1 | 1 | 1 | 1 | 1 |
| clauses | 1 | 1 | 1 | 1 | 1 |

## Changing price and availability independently

The [12 groups](../../clauses_source.jsonl) each have four branches. Start two in-stock searches at different prices. On turn 3 revisit the first category with either its own maximum or the current maximum. Separately require stock or drop the requirement. Each combination changes the eligible inventory. Then reopen the second and first categories in that order. Only the two clauses on turn 3 vary within a group. All 12 targets are outside the 18 categories sampled for condition training.

| Service | Complete | Category | Price | Stock | Both | Turn 3 | First 3 | Last 2 | Over budget | Qwen calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| conditions | 32/48 | 46 | 43 | 37 | 35 | 35 | 35 | 32 | 3 | 240 |
| old-weights | 32/48 | 46 | 43 | 37 | 35 | 35 | 35 | 32 | 3 | 240 |
| clauses | 30/48 | 46 | 43 | 34 | 32 | 32 | 32 | 30 | 3 | 240 |

Category, price and stock refer to the filters on turn 3. Price and stock each require the correct category. Turn 3 also requires the operation and products to pass. Last 2 counts both returns, regardless of earlier failures. Over budget counts replies over all 240 turns. The first four columns below count complete conversations out of 12. The last counts groups in which all four variants passed.

| Service | Saved + stock | Saved + any | Current + stock | Current + any | All four |
| --- | --- | --- | --- | --- | --- |
| conditions | 12 | 6 | 9 | 5 | 4 |
| old-weights | 12 | 6 | 9 | 5 | 4 |
| clauses | 12 | 5 | 9 | 4 | 3 |

## Recognizing a product from its use

These [74 separate requests](../../clauses_uses.jsonl) give one description per catalog category, with 37 in each language. They were written after the freeze. The literal filter parser and the name matcher find no category. These categories are known to the model. The test measures new descriptions of known goods.

The recorder observes the category on the model proposal without changing the public response. The product check requires at least one result and every returned item in the intended category. A complete pass also requires a search with the expected tool, session state and product facts. The English and Chinese columns count complete passes. The questions are independent of the dialogue scores.

| Service | Proposed category | Returned products | Complete | English | Chinese | Qwen calls | Fallbacks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| conditions | 64/74 | 64/74 | 64/74 | 31/37 | 33/37 | 74 | 0 |
| old-weights | 64/74 | 64/74 | 64/74 | 31/37 | 33/37 | 74 | 0 |
| without-attributes | 64/74 | 64/74 | 64/74 | 31/37 | 33/37 | 74 | 0 |
| clauses | 65/74 | 65/74 | 65/74 | 32/37 | 33/37 | 74 | 0 |

### Missed proposals or final responses for the full update

| Request | Expected | Proposed | Response checks missed |
| --- | --- | --- | --- |
| intent-15 | jeans | sweatshirts | intent |
| intent-19 | lounge_pants | necklace_and_chains | intent |
| intent-25 | sandals | belts | intent |
| intent-26 | scarves | ties | intent |
| intent-36 | tshirts | shorts | intent |
| intent-53 | kurta_sets | kurtas | intent |
| intent-55 | leggings | — | tool_sequence, context, cards, intent |
| intent-56 | lounge_shorts | lounge_pants | intent |
| intent-73 | tunics | capris | intent |

## Same description after an unrelated search

These [five-turn probes](../../clauses_context.jsonl) reuse the 74 new descriptions. Only turn 2 is new wording. The fixed steps were used in development. First ask for gloves in stock up to $140 (belts for the glove question). Then describe a different product, change its limit to $175, return to the original search, and reopen the described product by name. Turn 3 must still show only the intended product, without a literal category filter. Turn 5 must restore its own edited budget.

| Service | Complete | Start | Switch | Edit | Original | Reopen | Over budget | Qwen calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| conditions | 62/74 | 74 | 63 | 63 | 64 | 62 | 0 | 370 |
| old-weights | 62/74 | 74 | 63 | 63 | 64 | 62 | 0 | 370 |
| without-attributes | 62/74 | 74 | 63 | 63 | 64 | 62 | 0 | 370 |
| clauses | 64/74 | 74 | 65 | 65 | 66 | 64 | 0 | 370 |

Each step counts passes out of 74, including earlier errors. The next table compares the identical question alone and on turn 2. The first two counts require a correct category proposal or only correct products on turn 2. Old filters counts replies with the previous stock flag or price, including clarification replies that keep the old page. The final four columns partition the 74 questions by full turn success. These scripted probes share a prefix and are excluded from the main score.

| Service | Proposed | Products | Old filters | Both | Alone only | After setup only | Neither |
| --- | --- | --- | --- | --- | --- | --- | --- |
| conditions | 63 | 63 | 9 | 62 | 2 | 1 | 9 |
| old-weights | 63 | 63 | 9 | 62 | 2 | 1 | 9 |
| without-attributes | 63 | 63 | 9 | 62 | 2 | 1 | 9 |
| clauses | 65 | 65 | 7 | 64 | 1 | 1 | 8 |

| Incomplete probe | Target | Proposed on turn 2 | Missed turns |
| --- | --- | --- | --- |
| context-intent-01 | accessory_gift_set | accessory_gift_set | 4, 5 |
| context-intent-15 | jeans | sweatshirts | 2, 3, 4, 5 |
| context-intent-19 | lounge_pants | salwar | 2, 3, 4, 5 |
| context-intent-26 | scarves | ties | 2, 3, 4, 5 |
| context-intent-36 | tshirts | shorts | 2, 3, 5 |
| context-intent-53 | kurta_sets | — | 2, 3, 4, 5 |
| context-intent-55 | leggings | skirts | 2, 3, 4, 5 |
| context-intent-56 | lounge_shorts | lounge_pants | 2, 3, 5 |
| context-intent-62 | sarees | — | 2, 3, 4, 5 |
| context-intent-73 | tunics | trunk | 2, 3, 4, 5 |

## Switching by use with a new budget

These [paired variants](../../clauses_priced.jsonl) add a $168 upper limit to each description after the same $140 in-stock setup. They reuse the questions and the fixed price phrase. Each count refers to the 74 second turns, except Complete, which also requires the setup to pass. A correct response must display only the intended product type and apply the new inclusive price without carrying the old stock filter.

| Service | Complete | Proposed | Products | Exact filters | Switch | Over budget |
| --- | --- | --- | --- | --- | --- | --- |
| conditions | 55/74 | 58 | 55 | 56 | 55 | 0 |
| old-weights | 55/74 | 58 | 55 | 56 | 55 | 0 |
| without-attributes | 55/74 | 58 | 55 | 56 | 55 | 0 |
| clauses | 59/74 | 61 | 59 | 61 | 59 | 0 |

## Does a follow-up accidentally change the category?

The [24 negative controls](../../clauses_stay.jsonl) start with a fixed, priced search in stock, followed by a new request about the same results. Eight lower a cap, eight turn the page and eight select from two items. Each group contains four English and four Chinese requests. Switch proposals count the new model action on turn 2. Changed or missing counts a category mismatch after turn 2, even when caused by a failure on turn 1.

| Service | Complete | Edit | Next page | Select | Switch proposals | Changed or missing | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- |
| conditions | 23/24 | 8/8 | 8/8 | 7/8 | 0 | 0 | 0 |
| old-weights | 24/24 | 8/8 | 8/8 | 8/8 | 0 | 0 | 0 |
| without-attributes | 24/24 | 8/8 | 8/8 | 8/8 | 0 | 0 | 0 |
| clauses | 24/24 | 8/8 | 8/8 | 8/8 | 0 | 0 | 0 |

## Development replay

The [preceding 48 conversations](../conditions/README.md) informed development. This table excludes them from the new scores. The first row uses the original recording. The other rows are new runs on those same older scripts.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| conditions | 21/48 | 12/16 | 8/16 | 1/16 | 623/734 | 731 | 0 | 0 |
| old-weights | 36/48 | 15/16 | 12/16 | 9/16 | 708/734 | 734 | 0 | 0 |
| clauses | 47/48 | 16/16 | 15/16 | 16/16 | 732/734 | 734 | 0 | 0 |

Run `make eval-clauses` for a new recording outside the archive, or `make verify-clauses` to rescore the saved replies. Use `python -m eval.clauses --inspect ID` to see individual steps.
