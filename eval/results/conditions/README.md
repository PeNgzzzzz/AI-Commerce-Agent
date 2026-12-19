# Preserving price and stock separately across category changes

The [service and scorer](protocol.json) were frozen at 2026-12-18T23:37:41.651945+00:00. The [conversations](../../conditions_tasks.jsonl) were sealed at 2026-12-19T00:27:11.895486+00:00, before recording. The test contains 48 conversations, 734 requests and 74 catalog categories. Each length band has six English, six Chinese and four bilingual conversations. A conversation passes only when every turn has the expected tools, state, selections and constraints. Each service follows its own history, including errors. Only one previous exchange is kept as raw text.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rules | 0/48 | 0/16 | 0/16 | 0/16 | 163/734 | 0 | 0 | 32 |
| references | 6/48 | 6/16 | 0/16 | 0/16 | 508/734 | 730 | 0 | 5 |
| pointers | 18/48 | 11/16 | 7/16 | 0/16 | 590/734 | 730 | 0 | 1 |
| discourse | 19/48 | 12/16 | 7/16 | 0/16 | 616/734 | 730 | 0 | 2 |
| old-weights | 20/48 | 12/16 | 7/16 | 1/16 | 620/734 | 731 | 0 | 2 |
| without-timing | 20/48 | 12/16 | 7/16 | 1/16 | 622/734 | 731 | 0 | 0 |
| conditions | 21/48 | 12/16 | 8/16 | 1/16 | 623/734 | 731 | 0 | 0 |

Rules uses the local planner. References, pointers and discourse are earlier Qwen releases. Old-weights runs the current service with the exact discourse checkpoint. The new [classifier](../../condition_examples.py) learned from 38,512 distinct prompts with separate labels for the price source and the availability instruction. One development trial used 11,002 additional inputs. We excluded their wording from this study and kept the smaller classifier. The [timing classifier](../../temporal_examples.py) learned from 34,782 prompts to distinguish page changes and recall the first or most recent choice criterion. Without-timing removes only that classifier. Old-weights removes both new classifiers. The checkpoint retains all 118 earlier arrays unchanged. The classifiers share one frozen Qwen pass. The last column counts replies displaying any product outside the requested price interval.

![Complete conversations overall, after an edit and across 23–31 turns](completion.svg)

The [controlled replay](decisions.md) measures which individual decisions depend on Qwen. It also inspects the filters and the original and most recent choice criteria saved before each return. The [original 245 requests](original/scores.md) are a separate regression check.

## Paired conversation outcomes

| Full update compared with | Gained | Lost | Both pass | Both fail | Two-sided sign test |
| --- | --- | --- | --- | --- | --- |
| rules | 21 | 0 | 0 | 27 | 9.537e-07 |
| references | 15 | 0 | 6 | 27 | 6.104e-05 |
| pointers | 3 | 0 | 18 | 27 | 0.25 |
| discourse | 2 | 0 | 19 | 27 | 0.5 |
| old-weights | 1 | 0 | 20 | 27 | 1 |
| without-timing | 1 | 0 | 20 | 27 | 1 |

The sign tests use complete conversations, with ties omitted. They describe these hand-authored scripts. The comparisons overlap, with no adjustment for multiple tests. Turn counts are correlated within a conversation.

| Service | English | Chinese | Bilingual |
| --- | --- | --- | --- |
| discourse | 7/18 | 7/18 | 5/12 |
| old-weights | 7/18 | 7/18 | 6/12 |
| conditions | 8/18 | 7/18 | 6/12 |

## Which predictions changed decisions?

We first added price and stock predictions to old-weights, then page and criterion predictions to without-timing. Both comparisons keep the current execution code and all earlier weights fixed. For each script we counted only the first change in the recorded plan or reply. Earlier recorded plans and replies must match exactly. A tie means both passed or both failed at that first change. The two net columns include all later effects as each service follows its own history.

| Sample | Predictions added | Scripts changed | First gain | First loss | First tie | Net turns | Net scripts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Main | Price and stock | 13 | 1 | 0 | 12 | 2 | 0 |
| Main | Page and criterion | 1 | 1 | 0 | 0 | 1 | 1 |
| 64 turns | Price and stock | 12 | 0 | 2 | 10 | 0 | 0 |
| 64 turns | Page and criterion | 0 | 0 | 0 | 0 | 0 | 0 |

## Switching categories and borrowing a budget

| Request | Service | Turns | Right category | Exact filters | Passed |
| --- | --- | --- | --- | --- | --- |
| Changed filters | conditions | 66 | 59 | 56 | 56 |
| Changed filters | discourse | 66 | 60 | 55 | 55 |
| Changed filters | old-weights | 66 | 60 | 55 | 55 |
| New category | conditions | 122 | 108 | 103 | 103 |
| New category | discourse | 122 | 108 | 102 | 102 |
| New category | old-weights | 122 | 108 | 103 | 103 |
| Return | conditions | 195 | 177 | 168 | 167 |
| Return | discourse | 195 | 179 | 167 | 166 |
| Return | old-weights | 195 | 178 | 167 | 166 |
| Return on turn 21+ | conditions | 53 | 47 | 44 | 44 |
| Return on turn 21+ | discourse | 53 | 47 | 44 | 44 |
| Return on turn 21+ | old-weights | 53 | 47 | 44 | 44 |

The wording checks include 509,273 distinct prior messages and a second check that masks category names and amounts. The scripts have distinct category sequences. The 65 named pairs avoid the 340 previously detected pairs in both directions. 33 transfers name the target first and 32 name the budget owner first. One name falls outside the 18 categories sampled by the reference classifier on 45 requests. Both names fall outside on 20. The catalog is shared, and Qwen may have seen these words during pretraining.

| Service | Mention order | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| discourse | Target first | 33 | 29 | 27 | 27 |
| discourse | Source first | 32 | 29 | 26 | 26 |
| old-weights | Target first | 33 | 29 | 27 | 27 |
| old-weights | Source first | 32 | 29 | 27 | 27 |
| conditions | Target first | 33 | 29 | 27 | 27 |
| conditions | Source first | 32 | 29 | 27 | 27 |

| Service | Names outside training list | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| rules | One | 45 | 0 | 0 | 0 |
| rules | Both | 20 | 0 | 0 | 0 |
| references | One | 45 | 34 | 29 | 28 |
| references | Both | 20 | 18 | 17 | 17 |
| pointers | One | 45 | 38 | 33 | 33 |
| pointers | Both | 20 | 18 | 17 | 17 |
| discourse | One | 45 | 40 | 36 | 36 |
| discourse | Both | 20 | 18 | 17 | 17 |
| old-weights | One | 45 | 40 | 37 | 37 |
| old-weights | Both | 20 | 18 | 17 | 17 |
| without-timing | One | 45 | 40 | 37 | 37 |
| without-timing | Both | 20 | 18 | 17 | 17 |
| conditions | One | 45 | 40 | 37 | 37 |
| conditions | Both | 20 | 18 | 17 | 17 |

## Returning after a detour

| Service | Turns away | Returns | Correct | Correct history | Correct history and return |
| --- | --- | --- | --- | --- | --- |
| discourse | 1–4 | 84 | 76 | 41 | 38 |
| discourse | 5–9 | 90 | 71 | 23 | 20 |
| discourse | 10+ | 21 | 19 | 4 | 3 |
| old-weights | 1–4 | 84 | 76 | 42 | 39 |
| old-weights | 5–9 | 90 | 71 | 24 | 20 |
| old-weights | 10+ | 21 | 19 | 5 | 4 |
| conditions | 1–4 | 84 | 76 | 43 | 40 |
| conditions | 5–9 | 90 | 72 | 26 | 22 |
| conditions | 10+ | 21 | 19 | 5 | 4 |

A visit includes inspecting cards or changing pages. The gap counts requests between leaving and returning to the category. Correct history requires every earlier turn to pass for that version. Every long script has a return on turn 21 or later after ten or more intervening requests.

| Service | Page only | Page with action | Compare and choose | All compound requests | Expired search |
| --- | --- | --- | --- | --- | --- |
| discourse | 28/31 | 33/43 | 18/21 | 49/61 | 2/4 |
| old-weights | 29/31 | 33/43 | 18/21 | 49/61 | 2/4 |
| conditions | 29/31 | 35/43 | 18/21 | 51/61 | 2/4 |

## First failures on the new scripts

| Conversation | Length | First missed turn and checks | Shopper | Expected | Observed |
| --- | --- | --- | --- | --- | --- |
| grant-panel | 8 | 2 · tool_sequence, decision, context, cards, constraints | Can you recommend the higher rated bag out of the last two, starting with number three? | choose_product | ask_clarification |
| guest-room | 7 | 3 · tool_sequence, context, cards, constraints | Are there lounge pants within the revised camisole budget? No stock requirement on this search. | search_products | ask_clarification |
| basketball-camp | 5 | 1 · tool_sequence, context, cards, constraints, protected | 给夏令营队员准备帽子，最高按83美元算，帮我找找。 | search_products | ask_clarification |
| hotel-conference | 8 | 3 · context | 袖扣也查一下，接着用改过的围巾预算，现货这个条件不跟过去。 | search_products | search_products |
| carry-on-only | 12 | 8 · tool_sequence, context, cards, constraints | Show me briefs with nothing carried over except the allocation for trunks. | search_products | ask_clarification |
| orchard-docent | 14 | 8 · tool_sequence, context, cards, constraints, protected | Let's return to tunics, set aside $72 each and look for stock only. | search_products | ask_clarification |
| outdoor-screening | 13 | 3 · tool_sequence, context, cards, constraints, protected | 再单查一组衬衫，我的最高出价是91美元。 | search_products | ask_clarification |
| holiday-apartment | 12 | 9 · tool_sequence, decision, context, cards, constraints | 如果还是第一次选文胸时的考虑，第三和第二件你更推荐哪一件？ | choose_product | ask_clarification |
| music-workshop | 15 | 3 · context | 参照宽褶裤的限价再搜印度长巾，现货不必沿用。 | search_products | search_products |
| ballet-rehearsal | 13 | 7 · context | 先恢复耳环的价格过滤，这次有货没货都要看。 | search_products | search_products |
| postdoc-move | 13 | 3 · tool_sequence, context, cards, constraints, protected | I need shirts on a separate allowance of $93. Only include what's in stock. | search_products | ask_clarification |
| coastal-shuttle | 13 | 9 · tool_sequence, context, cards, constraints, protected | Let's revisit the capri pants but lower the amount to $85. | search_products | ask_clarification |
| film-location | 27 | 5 · tool_sequence, context, cards, constraints, protected | I'll tighten the cap on these to less than $94 and keep stock mandatory. | refine_search | ask_clarification |
| harpsichord-tour | 27 | 19 · tool_sequence | Can we see the clutches on the last terms I gave for them? | search_products | search_products get_product_details |
| pier-restoration | 25 | 4 · tool_sequence, decision, context | What if we made the call by rating instead, between number two and the first one? | choose_product | show_more choose_product |
| council-oath | 27 | 6 · tool_sequence, context, cards, constraints, protected | Start looking for shirts in stock. For this item I can spend $102. | search_products | ask_clarification |
| costume-archive | 29 | 14 · tool_sequence, context, cards, constraints, protected | Back to my trousers, except now I need the cost below $93. | search_products | ask_clarification |
| band-uniforms | 27 | 7 · tool_sequence, context, cards, constraints, protected | For another part of the order I have $88 per pair. Find cufflinks for me. | search_products | ask_clarification |
| summer-concert | 28 | 2 · decision | 开头那款先排除，后面这两款帮我选便宜的。 | choose_product | choose_product |
| mountain-volunteer | 27 | 21 · tool_sequence, context, cards, constraints | 我们回最早查的双肩包吧，照旧要现货，预算缩到119美元。 | search_products | ask_clarification |
| craft-cooperative | 25 | 12 · context | 之前挑围巾还是贵了点，改为103美元以内，库存也不限制了。 | search_products | search_products |
| table-tennis | 26 | 25 · tool_sequence, pagination, decision, context | 下一页运动套装的第一套和末尾那套给我挑个评分高的。 | show_more choose_product | choose_product |
| cabinet-display | 27 | 3 · decision | 我在前后两款之间犹豫，按顾客打分挑一个吧。 | choose_product | choose_product |
| volcano-cruise | 26 | 11 · context | 帽子的预算拿来查一下人字拖，只借用预算，有没有货不筛。 | search_products | search_products |
| wedding-anniversary | 23 | 7 · tool_sequence, context, cards, constraints | With the revised wallet budget alone, what high heels would you suggest? Ignore stock for these. | search_products | ask_clarification |
| beach-library | 23 | 7 · tool_sequence, decision, context, cards, constraints | 从这页第二、三双人字拖中选一双便宜的。 | choose_product | ask_clarification |
| puppet-museum | 23 | 12 · tool_sequence, context, cards, constraints, protected | Back to the salwars, but limit the spend to $75 and make sure they're in stock. | search_products | ask_clarification |

## New 64-turn histories

Each of [six pairs](../../conditions_pairs.jsonl) changes only the revised budget on turn 2 or the choice criterion on turn 3. The requests from turn 4 on are identical within a pair. Turn 4 makes a second choice. The shopper then visits four other categories. Turn 62 borrows the revised budget, turn 63 restores the original category after 58 intervening requests, and turn 64 chooses using the first criterion. Both histories must pass all three final requests for a pair to pass.

The pairs were sealed with the 48 main scripts. We checked paths, named transfers and wording against those scripts and earlier samples. Within each pair, most requests repeat. These 12 histories are scored separately. The [choice check](../../context_policy_report.py) requires the right criterion even if the cheapest and highest-rated product coincide.

| Service | Complete | Correct turns | Borrow | Restore | Choose | All three | Pairs | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| discourse | 0/12 | 666/768 | 10 | 10 | 10 | 10 | 5/6 | 768 | 0 | 2 |
| old-weights | 0/12 | 670/768 | 8 | 10 | 10 | 8 | 4/6 | 768 | 0 | 2 |
| without-timing | 0/12 | 670/768 | 8 | 10 | 10 | 8 | 4/6 | 768 | 0 | 2 |
| conditions | 0/12 | 670/768 | 8 | 10 | 10 | 8 | 4/6 | 768 | 0 | 2 |

| Service | Changed field | Language | First history | Second history | Passed all three |
| --- | --- | --- | --- | --- | --- |
| discourse | budget | en | cross-country-a | cross-country-b | both |
| discourse | priority | en | writers-residence-a | writers-residence-b | neither |
| discourse | budget | zh | island-host-a | island-host-b | both |
| discourse | priority | zh | textile-exhibition-a | textile-exhibition-b | both |
| discourse | budget | mixed | touring-circus-a | touring-circus-b | both |
| discourse | priority | mixed | ceramics-course-a | ceramics-course-b | both |
| old-weights | budget | en | cross-country-a | cross-country-b | both |
| old-weights | priority | en | writers-residence-a | writers-residence-b | neither |
| old-weights | budget | zh | island-host-a | island-host-b | both |
| old-weights | priority | zh | textile-exhibition-a | textile-exhibition-b | both |
| old-weights | budget | mixed | touring-circus-a | touring-circus-b | both |
| old-weights | priority | mixed | ceramics-course-a | ceramics-course-b | neither |
| without-timing | budget | en | cross-country-a | cross-country-b | both |
| without-timing | priority | en | writers-residence-a | writers-residence-b | neither |
| without-timing | budget | zh | island-host-a | island-host-b | both |
| without-timing | priority | zh | textile-exhibition-a | textile-exhibition-b | both |
| without-timing | budget | mixed | touring-circus-a | touring-circus-b | both |
| without-timing | priority | mixed | ceramics-course-a | ceramics-course-b | neither |
| conditions | budget | en | cross-country-a | cross-country-b | both |
| conditions | priority | en | writers-residence-a | writers-residence-b | neither |
| conditions | budget | zh | island-host-a | island-host-b | both |
| conditions | priority | zh | textile-exhibition-a | textile-exhibition-b | both |
| conditions | budget | mixed | touring-circus-a | touring-circus-b | both |
| conditions | priority | mixed | ceramics-course-a | ceramics-course-b | neither |

### Did the early decision change the products?

Each service sees three budget pairs and three criterion pairs. Before running the agent, we checked that changing a budget changes the eligible inventory for both categories, and that each criterion pair leaves exactly three eligible products, all with higher ratings at higher prices. The table includes a pair only when both histories pass turns 62–64. For a changed budget we count a change in the set of products on either turn 62 or 63, ignoring order. For a changed criterion we compare winners only when both lists on turn 64 contain identical product IDs in identical order. Correctly restoring a budget or preference can still give the same products.

| Service | Budget pairs passed | Different products | Criterion pairs passed | Same page | Different winner |
| --- | --- | --- | --- | --- | --- |
| discourse | 3 | 3 | 2 | 2 | 2 |
| old-weights | 3 | 3 | 1 | 1 | 1 |
| without-timing | 3 | 3 | 1 | 1 | 1 |
| conditions | 3 | 3 | 1 | 1 | 1 |

## Changing price and availability independently

The [12 groups](../../conditions_source.jsonl) each have four branches. Start two in-stock searches at different prices. On turn 3 revisit the first category with either its own maximum or the current maximum. Separately require stock or drop the requirement. Each combination changes the eligible inventory. Then reopen the second and first categories in that order. Only the two clauses on turn 3 vary within a group. All 12 targets are outside the 18 categories sampled for condition training.

| Service | Complete | Category | Price | Stock | Both | Turn 3 | First 3 | Last 2 | Over budget | Qwen calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| discourse | 22/48 | 46 | 43 | 32 | 30 | 30 | 26 | 24 | 1 | 240 |
| old-weights | 23/48 | 47 | 44 | 33 | 31 | 31 | 27 | 25 | 0 | 240 |
| conditions | 28/48 | 48 | 46 | 34 | 32 | 32 | 28 | 30 | 0 | 240 |

Category, price and stock refer to the filters on turn 3. Price and stock each require the correct category. Turn 3 also requires the operation and products to pass. Last 2 counts both returns, regardless of earlier failures. Over budget counts replies over all 240 turns. The first four columns below count complete conversations out of 12. The last counts groups in which all four variants passed.

| Service | Saved + stock | Saved + any | Current + stock | Current + any | All four |
| --- | --- | --- | --- | --- | --- |
| discourse | 9 | 3 | 7 | 3 | 3 |
| old-weights | 9 | 3 | 8 | 3 | 3 |
| conditions | 10 | 4 | 10 | 4 | 4 |

## Recognizing a product from its use

These [74 separate requests](../../conditions_uses.jsonl) give one description per catalog category, with 37 in each language. They were written after the freeze. The literal filter parser and the name matcher find no category. These categories are known to the model. The test measures new descriptions of known goods.

The recorder observes the category on the model proposal without changing the public response. The product check requires at least one result and every returned item in the intended category. A complete pass also requires a search with the expected tool, session state and product facts. The English and Chinese columns count complete passes. The questions are independent of the dialogue scores.

| Service | Proposed category | Returned products | Complete | English | Chinese | Qwen calls | Fallbacks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| discourse | 66/74 | 66/74 | 66/74 | 32/37 | 34/37 | 74 | 0 |
| old-weights | 66/74 | 66/74 | 66/74 | 32/37 | 34/37 | 74 | 0 |
| conditions | 66/74 | 66/74 | 66/74 | 32/37 | 34/37 | 74 | 0 |

### Missed proposals or final responses for the full update

| Request | Expected | Proposed | Response checks missed |
| --- | --- | --- | --- |
| goal-17 | kurtis | tops | intent |
| goal-19 | lounge_shorts | ties | intent |
| goal-21 | necklace_and_chains | bangle | intent |
| goal-22 | nightdress | tunics | intent |
| goal-33 | tops | dresses | intent |
| goal-42 | briefs | capris | intent |
| goal-54 | kurtas | shirts | intent |
| goal-56 | lounge_pants | — | tool_sequence, context, cards, intent |

## Same description after an unrelated search

These [five-turn probes](../../conditions_context.jsonl) reuse the 74 new descriptions. Only turn 2 is new wording. The fixed steps were used in development. First ask for gloves in stock up to $140 (belts for the glove question). Then describe a different product, change its limit to $175, return to the original search, and reopen the described product by name. Turn 3 must still show only the intended product, without a literal category filter. Turn 5 must restore its own edited budget.

| Service | Complete | Start | Switch | Edit | Original | Reopen | Over budget | Qwen calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| discourse | 59/74 | 74 | 59 | 59 | 59 | 59 | 0 | 370 |
| old-weights | 59/74 | 74 | 59 | 59 | 59 | 59 | 0 | 370 |
| conditions | 59/74 | 74 | 59 | 59 | 59 | 59 | 0 | 370 |

Each step counts passes out of 74, including earlier errors. The next table compares the identical question alone and on turn 2. The first two counts require a correct category proposal or only correct products on turn 2. Old filters counts replies with the previous stock flag or price, including clarification replies that keep the old page. The final four columns partition the 74 questions by full turn success. These scripted probes share a prefix and are excluded from the main score.

| Service | Proposed | Products | Old filters | Both | Alone only | After setup only | Neither |
| --- | --- | --- | --- | --- | --- | --- | --- |
| discourse | 65 | 59 | 15 | 59 | 7 | 0 | 8 |
| old-weights | 65 | 59 | 15 | 59 | 7 | 0 | 8 |
| conditions | 65 | 59 | 15 | 59 | 7 | 0 | 8 |

| Incomplete probe | Target | Proposed on turn 2 | Missed turns |
| --- | --- | --- | --- |
| context-goal-17 | kurtis | — | 2, 3, 4, 5 |
| context-goal-19 | lounge_shorts | suspenders | 2, 3, 4, 5 |
| context-goal-21 | necklace_and_chains | — | 2, 3, 4, 5 |
| context-goal-22 | nightdress | — | 2, 3, 4, 5 |
| context-goal-23 | pendant | pendant | 2, 3, 4, 5 |
| context-goal-29 | sports_shoes | sports_sandals | 2, 3, 4, 5 |
| context-goal-31 | suspenders | suspenders | 2, 3, 4, 5 |
| context-goal-33 | tops | — | 2, 3, 4, 5 |
| context-goal-38 | accessory_gift_set | accessory_gift_set | 2, 3, 4, 5 |
| context-goal-42 | briefs | skirts | 2, 3, 4, 5 |
| context-goal-47 | dupatta | — | 2, 3, 4, 5 |
| context-goal-54 | kurtas | — | 2, 3, 4, 5 |
| context-goal-56 | lounge_pants | lounge_pants | 2, 3, 4, 5 |
| context-goal-70 | ties | ties | 2, 3, 4, 5 |
| context-goal-74 | wallets | wallets | 2, 3, 4, 5 |

## Switching by use with a new budget

These [paired variants](../../conditions_priced.jsonl) add a $168 upper limit to each description after the same $140 in-stock setup. They reuse the questions and the fixed price phrase. Each count refers to the 74 second turns, except Complete, which also requires the setup to pass. A correct response must display only the intended product type and apply the new inclusive price without carrying the old stock filter.

| Service | Complete | Proposed | Products | Exact filters | Switch | Over budget |
| --- | --- | --- | --- | --- | --- | --- |
| discourse | 54/74 | 58 | 54 | 55 | 54 | 0 |
| old-weights | 54/74 | 58 | 54 | 55 | 54 | 0 |
| conditions | 58/74 | 61 | 58 | 59 | 58 | 0 |

## Does a follow-up accidentally change the category?

The [24 negative controls](../../conditions_stay.jsonl) start with a fixed, priced search in stock, followed by a new request about the same results. Eight lower a cap, eight turn the page and eight select from two items. Each group contains four English and four Chinese requests. Switch proposals count the new model action on turn 2. Changed or missing counts a category mismatch after turn 2, even when caused by a failure on turn 1.

| Service | Complete | Edit | Next page | Select | Switch proposals | Changed or missing | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- |
| discourse | 24/24 | 8/8 | 8/8 | 8/8 | 0 | 0 | 0 |
| old-weights | 24/24 | 8/8 | 8/8 | 8/8 | 0 | 0 | 0 |
| conditions | 24/24 | 8/8 | 8/8 | 8/8 | 0 | 0 | 0 |

## Development replay

The [preceding 48 conversations](../discourse/README.md) informed development. This table excludes them from the new scores. The first row uses the original recording. The other rows are new runs on those same older scripts.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| discourse | 28/48 | 14/16 | 9/16 | 5/16 | 666/734 | 731 | 0 | 0 |
| old-weights | 38/48 | 15/16 | 12/16 | 11/16 | 715/734 | 734 | 0 | 0 |
| conditions | 46/48 | 15/16 | 16/16 | 15/16 | 729/734 | 734 | 0 | 0 |

Run `make eval-conditions` for a new recording outside the archive, or `make verify-conditions` to rescore the saved replies. Use `python -m eval.conditions --inspect ID` to see individual steps.
