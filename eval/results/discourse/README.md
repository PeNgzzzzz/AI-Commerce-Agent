# Switching product categories and retaining search history

The [service and scorer](protocol.json) were frozen at 2026-12-18T20:32:35.480480+00:00. The [conversations](../../discourse_tasks.jsonl) were sealed at 2026-12-18T20:57:53.262690+00:00, before recording. The test contains 48 conversations, 734 requests and 74 catalog categories. Each length band has six English, six Chinese and four bilingual conversations. A conversation passes only when every turn has the expected tools, state, selections and constraints. Each service follows its own history, including errors. Only one previous exchange is kept as raw text.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rules | 0/48 | 0/16 | 0/16 | 0/16 | 184/734 | 0 | 0 | 13 |
| references | 9/48 | 6/16 | 2/16 | 1/16 | 547/734 | 731 | 0 | 2 |
| itineraries | 14/48 | 10/16 | 3/16 | 1/16 | 576/734 | 731 | 0 | 2 |
| pointers | 24/48 | 14/16 | 7/16 | 3/16 | 649/734 | 731 | 0 | 0 |
| old-weights | 26/48 | 14/16 | 8/16 | 4/16 | 663/734 | 731 | 0 | 0 |
| discourse | 28/48 | 14/16 | 9/16 | 5/16 | 666/734 | 731 | 0 | 0 |

Rules uses the local planner. References, itineraries and pointers are earlier Qwen releases. Old-weights runs the new service with the exact pointers checkpoint. This isolates the combined effect of the changed classifiers. The full update learns from 92,191 [role examples](../../discourse_examples.py), and 16,424 pairs of product mentions, with 14,132 shared prompts. Of 17,198 [description decisions](../../description_examples.py), 8,732 ask for a product. The others teach the model to recognize a continuation. The classifiers share one frozen Qwen pass. The last column counts replies displaying any product outside the requested price interval.

![Complete conversations overall, after an edit and across 23–31 turns](completion.svg)

The [controlled replay](decisions.md) measures which individual decisions depend on Qwen. It also inspects the filters and the original and most recent choice criteria saved before each return. The [original 245 requests](original/scores.md) are a separate regression check.

## Paired conversation outcomes

| Full update compared with | Gained | Lost | Both pass | Both fail | Two-sided sign test |
| --- | --- | --- | --- | --- | --- |
| rules | 28 | 0 | 0 | 20 | 7.451e-09 |
| references | 19 | 0 | 9 | 20 | 3.815e-06 |
| itineraries | 14 | 0 | 14 | 20 | 0.0001221 |
| pointers | 6 | 2 | 22 | 18 | 0.2891 |
| old-weights | 5 | 3 | 23 | 17 | 0.7266 |

The sign tests use complete conversations, with ties omitted. They describe these hand-authored scripts. The comparisons overlap, with no adjustment for multiple tests. Turn counts are correlated within a conversation.

| Service | English | Chinese | Bilingual |
| --- | --- | --- | --- |
| pointers | 11/18 | 7/18 | 6/12 |
| old-weights | 13/18 | 7/18 | 6/12 |
| discourse | 14/18 | 6/18 | 8/12 |

## Switching categories and borrowing a budget

| Request | Service | Turns | Right category | Exact filters | Passed |
| --- | --- | --- | --- | --- | --- |
| Changed filters | discourse | 80 | 71 | 67 | 67 |
| Changed filters | old-weights | 80 | 72 | 68 | 68 |
| Changed filters | pointers | 80 | 70 | 66 | 66 |
| New category | discourse | 124 | 120 | 115 | 115 |
| New category | old-weights | 124 | 120 | 116 | 116 |
| New category | pointers | 124 | 120 | 116 | 116 |
| Return | discourse | 186 | 169 | 165 | 165 |
| Return | old-weights | 186 | 170 | 165 | 165 |
| Return | pointers | 186 | 165 | 160 | 160 |
| Return on turn 21+ | discourse | 57 | 49 | 49 | 49 |
| Return on turn 21+ | old-weights | 57 | 51 | 50 | 50 |
| Return on turn 21+ | pointers | 57 | 50 | 49 | 49 |

The wording checks include 433,684 distinct prior messages and a second check that masks category names and amounts. The scripts have distinct category sequences. The 61 named pairs avoid the 263 previously detected pairs in both directions. 31 transfers name the target first and 30 name the budget owner first. One name falls outside the 18 categories sampled by the reference classifier on 38 requests. Both names fall outside on 23. The catalog is shared, and Qwen may have seen these words during pretraining.

| Service | Mention order | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| pointers | Target first | 31 | 29 | 29 | 29 |
| pointers | Source first | 30 | 27 | 25 | 25 |
| old-weights | Target first | 31 | 29 | 29 | 29 |
| old-weights | Source first | 30 | 28 | 26 | 26 |
| discourse | Target first | 31 | 28 | 28 | 28 |
| discourse | Source first | 30 | 28 | 25 | 25 |

| Service | Names outside training list | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| rules | One | 38 | 0 | 0 | 0 |
| rules | Both | 23 | 0 | 0 | 0 |
| references | One | 38 | 34 | 29 | 29 |
| references | Both | 23 | 18 | 15 | 14 |
| itineraries | One | 38 | 34 | 30 | 30 |
| itineraries | Both | 23 | 18 | 16 | 16 |
| pointers | One | 38 | 37 | 35 | 35 |
| pointers | Both | 23 | 19 | 19 | 19 |
| old-weights | One | 38 | 38 | 36 | 36 |
| old-weights | Both | 23 | 19 | 19 | 19 |
| discourse | One | 38 | 38 | 35 | 35 |
| discourse | Both | 23 | 18 | 18 | 18 |

## Returning after a detour

| Service | Turns away | Returns | Correct | Correct history | Correct history and return |
| --- | --- | --- | --- | --- | --- |
| pointers | 1–4 | 76 | 63 | 55 | 51 |
| pointers | 5–9 | 73 | 66 | 23 | 22 |
| pointers | 10+ | 37 | 31 | 11 | 9 |
| old-weights | 1–4 | 76 | 66 | 56 | 51 |
| old-weights | 5–9 | 73 | 68 | 29 | 28 |
| old-weights | 10+ | 37 | 31 | 12 | 11 |
| discourse | 1–4 | 76 | 65 | 59 | 54 |
| discourse | 5–9 | 73 | 69 | 36 | 34 |
| discourse | 10+ | 37 | 31 | 14 | 14 |

A visit includes inspecting cards or changing pages. The gap counts requests between leaving and returning to the category. Correct history requires every earlier turn to pass for that version. Every long script has a return on turn 21 or later after ten or more intervening requests.

| Service | Page only | Page with action | Compare and choose | All compound requests | Expired search |
| --- | --- | --- | --- | --- | --- |
| pointers | 25/26 | 40/46 | 22/25 | 61/69 | 4/4 |
| old-weights | 25/26 | 39/46 | 22/25 | 60/69 | 4/4 |
| discourse | 23/26 | 42/46 | 22/25 | 63/69 | 3/4 |

## First failures on the new scripts

| Conversation | Length | First missed turn and checks | Shopper | Expected | Observed |
| --- | --- | --- | --- | --- | --- |
| open-water | 7 | 3 · tool_sequence, context, cards, constraints, protected | 接着看看袜子，价格比82美元低才行。 | search_products | ask_clarification |
| museum-counter | 6 | 5 · tool_sequence, context, cards, constraints | 钱包按前面的限额重新找，加上现货要求。 | search_products | ask_clarification |
| opera-foyer | 12 | 10 · tool_sequence, context, cards, constraints, protected | 项链再找一下，不过花费最多改到97美元。 | search_products | ask_clarification |
| linen-closet | 11 | 8 · context, protected | 切回家居短裤，金额不调了，增加有现货这项。 | search_products | search_products |
| spring-exhibit | 13 | 11 · tool_sequence, context, cards, constraints | 还是单独的印度长衫吧，之前的价钱条件再加上必须有货。 | search_products | ask_clarification |
| rainy-walk | 10 | 8 · tool_sequence, context, cards, constraints, protected | 长裤我再考虑考虑，最高只接受81美元了，按这次的找。 | search_products | ask_clarification |
| alteration-shop | 11 | 3 · tool_sequence, context, cards, constraints | Can you show dupattas on just the salwar budget, regardless of what's in stock? | search_products | ask_clarification |
| costume-rental | 14 | 9 · context | Show ties with prices up to $84 for the same production. | search_products | search_products |
| residential-course | 10 | 10 · tool_sequence, context, cards, constraints, protected | 再搜之前看的睡衣套装，价钱照旧，追加条件是只要有货。 | search_products | ask_clarification |
| relay-trip | 26 | 26 · tool_sequence, decision, context, cards, constraints | I'd like a recommendation on better ratings from the two after the first tracksuit. | choose_product | ask_clarification |
| art-opening | 26 | 4 · context | Use the amount from shirts to bring up stoles, leaving out that stock requirement. | search_products | search_products |
| contract-week | 28 | 21 · tool_sequence, context, cards, constraints, protected | Pick up the sweater search at its existing price point. Add the requirement to be in stock. | search_products | ask_clarification |
| riverside-summer | 26 | 2 · decision | Select whichever costs less from the last two shown, starting at the bottom. | choose_product | choose_product |
| park-guide | 26 | 14 · reference | 这一组夹克最靠后的和开头的，帮我对照着看看差别。 | compare_products | compare_products |
| snow-fair | 27 | 12 · tool_sequence, pagination, context | 再看后面一批围巾，把刚出来排最前的那条信息展开。 | show_more get_product_details | get_product_details |
| evening-banquet | 24 | 9 · context | 照之前的手链预算查一批连衣裙，不要把现货要求也搬过来。 | search_products | search_products |
| heritage-parade | 26 | 3 · tool_sequence, context, cards, constraints, protected | 预算不如改成严格低于102美元，照样只看有货的。 | refine_search | ask_clarification |
| record-shop | 29 | 8 · context, protected | 电脑包看看113美元以下的，113不算，还得有货。 | search_products | search_products |
| beach-terrace | 25 | 13 · tool_sequence, reference, context, cards, constraints | 这次第一眼喜欢第三款，拿它跟第一款对比。 | compare_products | ask_clarification |
| tent-wedding | 31 | 6 · context | I also need to check handbags available below $108, can you look? | search_products | search_products |

## New 64-turn histories

Each of [six pairs](../../discourse_pairs.jsonl) changes only the revised budget on turn 2 or the choice criterion on turn 3. The requests from turn 4 on are identical within a pair. Turn 4 makes a second choice. The shopper then visits four other categories. Turn 62 borrows the revised budget, turn 63 restores the original category after 58 intervening requests, and turn 64 chooses using the first criterion. Both histories must pass all three final requests for a pair to pass.

The pairs were sealed with the 48 main scripts. We checked paths, named transfers and wording against those scripts and earlier samples. Within each pair, most requests repeat. These 12 histories are scored separately. The [choice check](../../context_policy_report.py) requires the right criterion even if the cheapest and highest-rated product coincide.

| Service | Complete | Correct turns | Borrow | Restore | Choose | All three | Pairs | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pointers | 0/12 | 553/768 | 8 | 8 | 7 | 7 | 3/6 | 768 | 0 | 24 |
| old-weights | 0/12 | 571/768 | 8 | 8 | 7 | 7 | 3/6 | 768 | 0 | 30 |
| discourse | 0/12 | 602/768 | 8 | 8 | 8 | 8 | 4/6 | 768 | 0 | 27 |

| Service | Changed field | Language | First history | Second history | Passed all three |
| --- | --- | --- | --- | --- | --- |
| pointers | budget | en | opening-speech-a | opening-speech-b | both |
| pointers | priority | en | rowing-week-a | rowing-week-b | neither |
| pointers | budget | zh | garden-workout-a | garden-workout-b | both |
| pointers | priority | zh | mountain-bus-a | mountain-bus-b | neither |
| pointers | budget | mixed | alumni-night-a | alumni-night-b | both |
| pointers | priority | mixed | weekend-workshop-a | weekend-workshop-b | first |
| old-weights | budget | en | opening-speech-a | opening-speech-b | both |
| old-weights | priority | en | rowing-week-a | rowing-week-b | neither |
| old-weights | budget | zh | garden-workout-a | garden-workout-b | both |
| old-weights | priority | zh | mountain-bus-a | mountain-bus-b | neither |
| old-weights | budget | mixed | alumni-night-a | alumni-night-b | both |
| old-weights | priority | mixed | weekend-workshop-a | weekend-workshop-b | first |
| discourse | budget | en | opening-speech-a | opening-speech-b | both |
| discourse | priority | en | rowing-week-a | rowing-week-b | neither |
| discourse | budget | zh | garden-workout-a | garden-workout-b | both |
| discourse | priority | zh | mountain-bus-a | mountain-bus-b | neither |
| discourse | budget | mixed | alumni-night-a | alumni-night-b | both |
| discourse | priority | mixed | weekend-workshop-a | weekend-workshop-b | both |

### Did the early decision change the products?

Each service sees three budget pairs and three criterion pairs. Before running the agent, we checked that changing a budget changes the eligible inventory for both categories, and that each criterion pair leaves exactly three eligible products, all with higher ratings at higher prices. The table includes a pair only when both histories pass turns 62–64. For a changed budget we count a change in the set of products on either turn 62 or 63, ignoring order. For a changed criterion we compare winners only when both lists on turn 64 contain identical product IDs in identical order. Correctly restoring a budget or preference can still give the same products.

| Service | Budget pairs passed | Different products | Criterion pairs passed | Same page | Different winner |
| --- | --- | --- | --- | --- | --- |
| pointers | 3 | 3 | 0 | 0 | 0 |
| old-weights | 3 | 3 | 0 | 0 | 0 |
| discourse | 3 | 3 | 1 | 1 | 1 |

## Recognizing a product from its use

These [74 separate requests](../../discourse_uses.jsonl) give one description per catalog category, with 37 in each language. They were written after the freeze. The literal filter parser and the name matcher find no category. These categories are known to the model. The test measures new descriptions of known goods.

The recorder observes the category on the model proposal without changing the public response. The product check requires at least one result and every returned item in the intended category. A complete pass also requires a search with the expected tool, session state and product facts. The English and Chinese columns count complete passes. The questions are independent of the dialogue scores.

| Service | Proposed category | Returned products | Complete | English | Chinese | Qwen calls | Fallbacks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pointers | 63/74 | 63/74 | 63/74 | 33/37 | 30/37 | 74 | 0 |
| old-weights | 63/74 | 63/74 | 63/74 | 33/37 | 30/37 | 74 | 0 |
| discourse | 67/74 | 67/74 | 67/74 | 34/37 | 33/37 | 74 | 0 |

### Missed proposals or final responses for the full update

| Request | Expected | Proposed | Response checks missed |
| --- | --- | --- | --- |
| need-08 | bracelet | pendant | tool_sequence, intent |
| need-37 | lounge_pants | — | intent |
| need-38 | lounge_shorts | lounge_pants | intent |
| need-43 | night_suits | shirts | intent |
| need-54 | shorts | sandals | intent |
| need-66 | tops | sandals | intent |
| need-67 | track_pants | tracksuits | intent |

## Same description after an unrelated search

These [five-turn probes](../../discourse_context.jsonl) reuse the 74 new descriptions. Only turn 2 is new wording. The fixed steps were used in development. First ask for gloves in stock up to $140 (belts for the glove question). Then describe a different product, change its limit to $175, return to the original search, and reopen the described product by name. Turn 3 must still show only the intended product, without a literal category filter. Turn 5 must restore its own edited budget.

| Service | Complete | Start | Switch | Edit | Original | Reopen | Over budget | Qwen calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pointers | 0/74 | 74 | 0 | 0 | 0 | 0 | 0 | 370 |
| old-weights | 0/74 | 74 | 0 | 0 | 0 | 0 | 0 | 370 |
| discourse | 65/74 | 74 | 65 | 65 | 68 | 65 | 0 | 370 |

Each step counts passes out of 74, including earlier errors. The next table compares the identical question alone and on turn 2. The first two counts require a correct category proposal or only correct products on turn 2. Old filters counts replies with the previous stock flag or price, including clarification replies that keep the old page. The final four columns partition the 74 questions by full turn success. These scripted probes share a prefix and are excluded from the main score.

| Service | Proposed | Products | Old filters | Both | Alone only | After setup only | Neither |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pointers | 42 | 0 | 74 | 0 | 63 | 0 | 11 |
| old-weights | 42 | 0 | 74 | 0 | 63 | 0 | 11 |
| discourse | 66 | 65 | 6 | 65 | 2 | 0 | 7 |

| Incomplete probe | Target | Proposed on turn 2 | Missed turns |
| --- | --- | --- | --- |
| context-need-08 | bracelet | — | 2, 3, 4, 5 |
| context-need-28 | jackets | — | 2, 3, 4, 5 |
| context-need-37 | lounge_pants | lounge_pants | 2, 3, 4, 5 |
| context-need-38 | lounge_shorts | capris | 2, 3, 4, 5 |
| context-need-43 | night_suits | shirts | 2, 3, 5 |
| context-need-54 | shorts | skirts | 2, 3, 4, 5 |
| context-need-66 | tops | sandals | 2, 3, 5 |
| context-need-67 | track_pants | tracksuits | 2, 3, 5 |
| context-need-72 | tunics | nightdress | 2, 3, 4, 5 |

## Switching by use with a new budget

These [paired variants](../../discourse_priced.jsonl) add a $168 upper limit to each description after the same $140 in-stock setup. They reuse the questions and the fixed price phrase. Each count refers to the 74 second turns, except Complete, which also requires the setup to pass. A correct response must display only the intended product type and apply the new inclusive price without carrying the old stock filter.

| Service | Complete | Proposed | Products | Exact filters | Switch | Over budget |
| --- | --- | --- | --- | --- | --- | --- |
| pointers | 0/74 | 25 | 0 | 0 | 0 | 0 |
| old-weights | 0/74 | 25 | 0 | 0 | 0 | 0 |
| discourse | 62/74 | 63 | 62 | 63 | 62 | 0 |

## Does a follow-up accidentally change the category?

The [24 negative controls](../../discourse_stay.jsonl) start with a fixed, priced search in stock, followed by a new request about the same results. Eight lower a cap, eight turn the page and eight select from two items. Each group contains four English and four Chinese requests. Switch proposals count the new model action on turn 2. Changed or missing counts a category mismatch after turn 2, even when caused by a failure on turn 1.

| Service | Complete | Edit | Next page | Select | Switch proposals | Changed or missing | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pointers | 22/24 | 6/8 | 8/8 | 8/8 | 0 | 0 | 0 |
| old-weights | 22/24 | 6/8 | 8/8 | 8/8 | 0 | 0 | 0 |
| discourse | 22/24 | 6/8 | 8/8 | 8/8 | 0 | 0 | 0 |

## Development replay

The [preceding 48 conversations](../pointers/README.md) informed development. This table excludes them from the new scores. The first row uses the original recording. The other rows are new runs on those same older scripts.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pointers | 22/48 | 10/16 | 10/16 | 2/16 | 613/734 | 734 | 0 | 2 |
| old-weights | 41/48 | 14/16 | 16/16 | 11/16 | 710/734 | 734 | 0 | 0 |
| discourse | 47/48 | 16/16 | 16/16 | 15/16 | 733/734 | 734 | 0 | 0 |

Run `make eval-discourse` for a new recording outside the archive, or `make verify-discourse` to rescore the saved replies. Use `python -m eval.discourse --inspect ID` to see individual steps.
