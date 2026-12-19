# Category changes, budget transfers and choices across pages

The [service and scorer](protocol.json) were frozen at 2026-12-19T05:14:34.871589+00:00. The [conversations](../../evidence_tasks.jsonl) were sealed at 2026-12-19T05:53:38.132506+00:00, before recording. The test contains 48 conversations, 734 requests and 74 catalog categories. Each length band has six English, six Chinese and four bilingual conversations. A conversation passes only when every turn has the expected tools, state, selections and constraints. Each service follows its own history, including errors. Only one previous exchange is kept as raw text.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rules | 0/48 | 0/16 | 0/16 | 0/16 | 200/734 | 0 | 0 | 44 |
| conditions | 18/48 | 8/16 | 7/16 | 3/16 | 649/734 | 730 | 0 | 0 |
| clauses | 22/48 | 8/16 | 7/16 | 7/16 | 643/734 | 730 | 0 | 0 |
| old-weights | 23/48 | 8/16 | 7/16 | 8/16 | 648/734 | 730 | 0 | 0 |
| instruction-only | 22/48 | 8/16 | 7/16 | 7/16 | 646/734 | 730 | 0 | 0 |
| evidence | 22/48 | 8/16 | 7/16 | 7/16 | 646/734 | 730 | 0 | 0 |

The rules baseline uses the local planner. Conditions and clauses are earlier Qwen releases. Old-weights runs the current service with the exact clauses checkpoint. The [new readout](../../evidence_examples.py) learned from 22,042 generated instructions covering 18 training categories. It predicts which list to act on, the operation, whether to compare first, the stock change, the price operator and two page positions. It cannot supply prices or product identifiers. Instruction-only adds just this readout to old-weights. The full service also fits a category classifier on 11,692 labelled product requests from the earlier training sets, with 158 examples per category. Requests to stay on the same page train the switch detector separately. The checkpoint retains all 174 earlier arrays unchanged. The classifiers share a single pass through frozen Qwen3-0.6B for each model decision. The last column counts replies displaying any product outside the requested price interval.

![Complete conversations overall, after an edit and across 23–31 turns](completion.svg)

The [controlled replay](decisions.md) measures which individual decisions depend on Qwen. It also inspects the filters and the original and most recent choice criteria saved before each return. The [64-turn audit](histories.md) checks whether the saved filters and both criteria survive all 58 intervening turns. The [original 245 requests](original/scores.md) are a separate regression check.

## Paired conversation outcomes

| Full update compared with | Gained | Lost | Both pass | Both fail | Two-sided sign test |
| --- | --- | --- | --- | --- | --- |
| rules | 22 | 0 | 0 | 26 | 4.768e-07 |
| conditions | 7 | 3 | 15 | 23 | 0.3438 |
| clauses | 2 | 2 | 20 | 24 | 1 |
| old-weights | 1 | 2 | 21 | 24 | 1 |
| instruction-only | 0 | 0 | 22 | 26 | 1 |

The sign tests use complete conversations, with ties omitted. They describe these hand-authored scripts. The comparisons overlap, with no adjustment for multiple tests. Turn counts are correlated within a conversation.

| Service | English | Chinese | Bilingual |
| --- | --- | --- | --- |
| clauses | 10/18 | 7/18 | 5/12 |
| old-weights | 11/18 | 7/18 | 5/12 |
| instruction-only | 12/18 | 7/18 | 3/12 |
| evidence | 12/18 | 7/18 | 3/12 |

## Which predictions changed decisions?

The first comparison holds the previous checkpoint fixed while changing how the service combines category scores, stores pending budgets and validates proposals. The second adds the instruction readout. The third adds a classifier for product descriptions. Both keep the service and earlier weights fixed. For each script we counted only the first change in the recorded plan or reply. Earlier recorded plans and replies must match exactly. A tie means both passed or both failed at that first change. The two net columns include all later effects as each service follows its own history.

| Sample | Change | Scripts changed | First gain | First loss | First tie | Net turns | Net scripts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Main | Service changes | 6 | 2 | 1 | 3 | 5 | 1 |
| Main | Instruction model | 8 | 1 | 4 | 3 | -2 | -1 |
| Main | Category model | 0 | 0 | 0 | 0 | 0 | 0 |
| Purpose | Service changes | 0 | 0 | 0 | 0 | 0 | 0 |
| Purpose | Instruction model | 0 | 0 | 0 | 0 | 0 | 0 |
| Purpose | Category model | 3 | 3 | 0 | 0 | 3 | 3 |
| Context | Service changes | 1 | 1 | 0 | 0 | 4 | 1 |
| Context | Instruction model | 0 | 0 | 0 | 0 | 0 | 0 |
| Context | Category model | 3 | 2 | 0 | 1 | 7 | 2 |
| Priced | Service changes | 2 | 2 | 0 | 0 | 2 | 2 |
| Priced | Instruction model | 0 | 0 | 0 | 0 | 0 | 0 |
| Priced | Category model | 3 | 2 | 0 | 1 | 2 | 2 |
| Stay | Service changes | 0 | 0 | 0 | 0 | 0 | 0 |
| Stay | Instruction model | 0 | 0 | 0 | 0 | 0 | 0 |
| Stay | Category model | 0 | 0 | 0 | 0 | 0 | 0 |
| Source | Service changes | 8 | 5 | 0 | 3 | 8 | 3 |
| Source | Instruction model | 1 | 0 | 0 | 1 | 1 | 0 |
| Source | Category model | 0 | 0 | 0 | 0 | 0 | 0 |
| Long | Service changes | 4 | 2 | 0 | 2 | 2 | 0 |
| Long | Instruction model | 6 | 2 | 2 | 2 | -2 | 0 |
| Long | Category model | 0 | 0 | 0 | 0 | 0 | 0 |

## Switching categories and borrowing a budget

| Request | Service | Turns | Right category | Exact filters | Passed |
| --- | --- | --- | --- | --- | --- |
| Changed filters | clauses | 62 | 57 | 53 | 53 |
| Changed filters | evidence | 62 | 58 | 53 | 53 |
| Changed filters | instruction-only | 62 | 58 | 53 | 53 |
| Changed filters | old-weights | 62 | 57 | 53 | 53 |
| New category | clauses | 128 | 122 | 109 | 109 |
| New category | evidence | 128 | 122 | 110 | 110 |
| New category | instruction-only | 128 | 122 | 110 | 110 |
| New category | old-weights | 128 | 122 | 110 | 110 |
| Return | clauses | 216 | 200 | 191 | 191 |
| Return | evidence | 216 | 202 | 193 | 193 |
| Return | instruction-only | 216 | 202 | 193 | 193 |
| Return | old-weights | 216 | 200 | 192 | 192 |
| Return on turn 21+ | clauses | 51 | 46 | 45 | 45 |
| Return on turn 21+ | evidence | 51 | 46 | 45 | 45 |
| Return on turn 21+ | instruction-only | 51 | 46 | 45 | 45 |
| Return on turn 21+ | old-weights | 51 | 46 | 45 | 45 |

The wording checks include 575,987 distinct prior messages and a second check that masks category names and amounts. The scripts have distinct category sequences. The 65 named pairs avoid the 492 previously detected pairs in both directions. 33 transfers name the target first and 32 name the budget owner first. One name falls outside the 18 categories sampled by the reference classifier on 37 requests. Both names fall outside on 28. All 74 catalog categories appear in the description training set. This tests new instructions, combinations and histories within that catalog. Qwen may have seen the words during pretraining.

| Service | Mention order | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| clauses | Target first | 33 | 29 | 22 | 22 |
| clauses | Source first | 32 | 30 | 25 | 25 |
| old-weights | Target first | 33 | 29 | 22 | 22 |
| old-weights | Source first | 32 | 30 | 26 | 26 |
| instruction-only | Target first | 33 | 29 | 22 | 22 |
| instruction-only | Source first | 32 | 31 | 26 | 26 |
| evidence | Target first | 33 | 29 | 22 | 22 |
| evidence | Source first | 32 | 31 | 26 | 26 |

| Service | Names outside training list | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| rules | One | 37 | 0 | 0 | 0 |
| rules | Both | 28 | 0 | 0 | 0 |
| conditions | One | 37 | 33 | 27 | 27 |
| conditions | Both | 28 | 27 | 23 | 23 |
| clauses | One | 37 | 32 | 24 | 24 |
| clauses | Both | 28 | 27 | 23 | 23 |
| old-weights | One | 37 | 32 | 25 | 25 |
| old-weights | Both | 28 | 27 | 23 | 23 |
| instruction-only | One | 37 | 33 | 25 | 25 |
| instruction-only | Both | 28 | 27 | 23 | 23 |
| evidence | One | 37 | 33 | 25 | 25 |
| evidence | Both | 28 | 27 | 23 | 23 |

## Returning after a detour

| Service | Turns away | Returns | Correct | Correct history | Correct history and return |
| --- | --- | --- | --- | --- | --- |
| clauses | 1–4 | 116 | 99 | 68 | 63 |
| clauses | 5–9 | 83 | 77 | 43 | 42 |
| clauses | 10+ | 17 | 15 | 8 | 7 |
| old-weights | 1–4 | 116 | 100 | 72 | 67 |
| old-weights | 5–9 | 83 | 77 | 50 | 49 |
| old-weights | 10+ | 17 | 15 | 9 | 8 |
| instruction-only | 1–4 | 116 | 101 | 73 | 69 |
| instruction-only | 5–9 | 83 | 77 | 48 | 47 |
| instruction-only | 10+ | 17 | 15 | 9 | 8 |
| evidence | 1–4 | 116 | 101 | 73 | 69 |
| evidence | 5–9 | 83 | 77 | 48 | 47 |
| evidence | 10+ | 17 | 15 | 9 | 8 |

A visit includes inspecting cards or changing pages. The gap counts requests between leaving and returning to the category. Correct history requires every earlier turn to pass for that version. Every long script has a return on turn 21 or later after ten or more intervening requests.

| Service | Page only | Page with action | Compare and choose | All compound requests | Expired search |
| --- | --- | --- | --- | --- | --- |
| clauses | 12/14 | 35/44 | 15/18 | 50/62 | 4/4 |
| old-weights | 13/14 | 36/44 | 16/18 | 52/62 | 4/4 |
| instruction-only | 13/14 | 35/44 | 15/18 | 50/62 | 4/4 |
| evidence | 13/14 | 35/44 | 15/18 | 50/62 | 4/4 |

## First failures on the new scripts

| Conversation | Length | First missed turn and checks | Shopper | Expected | Observed |
| --- | --- | --- | --- | --- | --- |
| hot-springs | 8 | 6 · context | Move the handbag ceiling to the bath robes, and drop the requirement that they're in stock. | search_products | search_products |
| relay-lockers | 6 | 3 · context | 把刚才旅行包的预算用在T恤上，现货那条就不带了。 | search_products | search_products |
| floor-guides | 8 | 8 · tool_sequence, context, cards, constraints | 回头看手机包，把原上限降到不含77美元。 | search_products | ask_clarification |
| jazz-parade | 6 | 3 · context | 我还要挑背带，借手套的限额，不要求它有库存。 | search_products | search_products |
| winter-concierge | 5 | 2 · context | 拿休闲鞋的限价去查保暖围脖，别把只看现货也套过去。 | search_products | search_products |
| home-recovery | 7 | 3 · tool_sequence, context, cards, constraints | 文胸能按睡裙的上限找吗？库存条件不用管。 | search_products | ask_clarification |
| bike-lending | 8 | 4 · tool_sequence, reference, context | Could I read more about the pair you placed first? | get_product_details | show_more get_product_details |
| weaving-workshop | 8 | 3 · tool_sequence, context, cards, constraints | Could you price shirts within the limit on the patiala pants? I only need that price rule, no stock filter. | search_products | ask_clarification |
| campus-spa | 15 | 13 · tool_sequence, context, cards, constraints, protected | Bring the shoe accessories back, only now make $76 the highest I'll pay. | search_products | ask_clarification |
| track-meet | 12 | 2 · tool_sequence, decision, cards, constraints | Between entry three and entry two I'd buy the cheaper pair. Make the pick for me. | choose_product | read_only |
| moving-cart | 11 | 3 · context, protected | 先给我查查T恤，72美元以下，不能刚好72。 | search_products | search_products |
| loom-procession | 13 | 9 · context | 把刚给印度灯笼裤定的新限额转到袜子上，现货筛选别带过来。 | search_products | search_products |
| river-lab | 10 | 3 · context | 牛仔裤的最高价沿用运动凉鞋那份，不用同步现货限制。 | search_products | search_products |
| craft-inspection | 15 | 14 · context | 刚放开库存的那份手链，按调整过的限价再显示一次。 | search_products | search_products |
| rental-sleds | 12 | 3 · context | 运动裤借一下保暖围脖的预算，库存这项别借。 | search_products | search_products |
| dinner-theatre | 15 | 10 · decision | 再来一页，顺便按评分高低在新一页最上和最下那双里选好的。 | show_more choose_product | show_more choose_product |
| packing-cubes | 14 | 9 · tool_sequence, context, cards, constraints, protected | 再翻出旅行包，天花板降到96美元，算上刚好这个数。 | search_products | ask_clarification |
| fabric-loan | 26 | 8 · context | Apply to bracelets only the budget from the salwars, and let me see unavailable pieces too. | search_products | search_products |
| coastal-walk | 23 | 9 · context | Find some track pants using just the cap budget. It's fine if they're sold out. | search_products | search_products |
| island-registry | 25 | 21 · tool_sequence, context, constraints | Remember the flip flops for the ceremony? Pull up my in-stock search with the original allowance. | search_products | memory_status |
| sewing-coop | 27 | 3 · tool_sequence, context, cards, constraints, protected | 价格还能再降，改成不到77美元，现货不能去掉。 | refine_search | ask_clarification |
| orchard-volunteers | 30 | 8 · context | 牛仔裤限价多少就按那个金额查配饰礼盒，但不需要礼盒有现货。 | search_products | search_products |
| artisan-counters | 24 | 6 · tool_sequence, context, cards, constraints | 手拿包预算就按皮带说的那个上限算，能搜些看看吗？ | search_products | ask_clarification |
| student-runway | 26 | 25 · decision, compare_products | 先给我比比最上和最下这两件，再选里面便宜的。 | compare_products choose_product | compare_products choose_product |
| sleeper-hotel | 23 | 7 · context | 睡裙就借用双肩包最后那版预算，不用管现在有没有货。 | search_products | search_products |
| dance-marathon | 25 | 13 · reference | 请把最上面那条和最下面的做个比较。 | compare_products | compare_products |

## New 64-turn histories

Each of [six pairs](../../evidence_pairs.jsonl) changes only the revised budget on turn 2 or the choice criterion on turn 3. The requests from turn 4 on are identical within a pair. Turn 4 makes a second choice. The shopper then visits four other categories. Turn 62 borrows the revised budget, turn 63 restores the original category after 58 intervening requests, and turn 64 chooses using the first criterion. Both histories must pass all three final requests for a pair to pass.

The pairs were sealed with the 48 main scripts. We checked paths, named transfers and wording against those scripts and earlier samples. Within each pair, most requests repeat. These 12 histories are scored separately. The [choice check](../../context_policy_report.py) requires the right criterion even if the cheapest and highest-rated product coincide.

| Service | Complete | Correct turns | Borrow | Restore | Choose | All three | Pairs | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clauses | 0/12 | 692/768 | 6 | 10 | 8 | 4 | 2/6 | 768 | 0 | 2 |
| old-weights | 0/12 | 694/768 | 8 | 10 | 8 | 6 | 3/6 | 768 | 0 | 0 |
| instruction-only | 0/12 | 692/768 | 8 | 10 | 8 | 6 | 3/6 | 768 | 0 | 0 |
| evidence | 0/12 | 692/768 | 8 | 10 | 8 | 6 | 3/6 | 768 | 0 | 0 |

| Service | Changed field | Language | First history | Second history | Passed all three |
| --- | --- | --- | --- | --- | --- |
| clauses | budget | en | field-course-a | field-course-b | neither |
| clauses | priority | en | mentor-evening-a | mentor-evening-b | neither |
| clauses | budget | zh | night-commute-a | night-commute-b | neither |
| clauses | priority | zh | autumn-recital-a | autumn-recital-b | both |
| clauses | budget | mixed | garden-portraits-a | garden-portraits-b | neither |
| clauses | priority | mixed | ticket-office-a | ticket-office-b | both |
| old-weights | budget | en | field-course-a | field-course-b | neither |
| old-weights | priority | en | mentor-evening-a | mentor-evening-b | neither |
| old-weights | budget | zh | night-commute-a | night-commute-b | neither |
| old-weights | priority | zh | autumn-recital-a | autumn-recital-b | both |
| old-weights | budget | mixed | garden-portraits-a | garden-portraits-b | both |
| old-weights | priority | mixed | ticket-office-a | ticket-office-b | both |
| instruction-only | budget | en | field-course-a | field-course-b | neither |
| instruction-only | priority | en | mentor-evening-a | mentor-evening-b | neither |
| instruction-only | budget | zh | night-commute-a | night-commute-b | neither |
| instruction-only | priority | zh | autumn-recital-a | autumn-recital-b | both |
| instruction-only | budget | mixed | garden-portraits-a | garden-portraits-b | both |
| instruction-only | priority | mixed | ticket-office-a | ticket-office-b | both |
| evidence | budget | en | field-course-a | field-course-b | neither |
| evidence | priority | en | mentor-evening-a | mentor-evening-b | neither |
| evidence | budget | zh | night-commute-a | night-commute-b | neither |
| evidence | priority | zh | autumn-recital-a | autumn-recital-b | both |
| evidence | budget | mixed | garden-portraits-a | garden-portraits-b | both |
| evidence | priority | mixed | ticket-office-a | ticket-office-b | both |

### Did the early decision change the products?

Each service sees three budget pairs and three criterion pairs. Before running the agent, we checked that changing a budget changes the eligible inventory for both categories, and that each criterion pair leaves exactly three eligible products, all with higher ratings at higher prices. The table includes a pair only when both histories pass turns 62–64. For a changed budget we count a change in the set of products on either turn 62 or 63, ignoring order. For a changed criterion we compare winners only when both lists on turn 64 contain identical product IDs in identical order. Correctly restoring a budget or preference can still give the same products.

| Service | Budget pairs passed | Different products | Criterion pairs passed | Same page | Different winner |
| --- | --- | --- | --- | --- | --- |
| clauses | 0 | 0 | 2 | 2 | 2 |
| old-weights | 1 | 1 | 2 | 2 | 2 |
| instruction-only | 1 | 1 | 2 | 2 | 2 |
| evidence | 1 | 1 | 2 | 2 | 2 |

## Changing price and availability independently

The [12 groups](../../evidence_source.jsonl) each have four branches. Start two in-stock searches at different prices. On turn 3 revisit the first category with either its own maximum or the current maximum. Separately require stock or drop the requirement. Each combination changes the eligible inventory. Then reopen the second and first categories in that order. Only the two clauses on turn 3 vary within a group. All 12 targets are outside the 18 categories sampled for condition training.

| Service | Complete | Category | Price | Stock | Both | Turn 3 | First 3 | Last 2 | Over budget | Qwen calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clauses | 18/48 | 43 | 30 | 31 | 22 | 22 | 22 | 18 | 10 | 240 |
| old-weights | 21/48 | 43 | 30 | 38 | 27 | 27 | 27 | 21 | 10 | 240 |
| instruction-only | 21/48 | 44 | 30 | 38 | 27 | 27 | 27 | 21 | 12 | 240 |
| evidence | 21/48 | 44 | 30 | 38 | 27 | 27 | 27 | 21 | 12 | 240 |

Category, price and stock refer to the filters on turn 3. Price and stock each require the correct category. Turn 3 also requires the operation and products to pass. Last 2 counts both returns, regardless of earlier failures. Over budget counts replies over all 240 turns. The first four columns below count complete conversations out of 12. The last counts groups in which all four variants passed.

| Service | Saved + stock | Saved + any | Current + stock | Current + any | All four |
| --- | --- | --- | --- | --- | --- |
| clauses | 3 | 3 | 8 | 4 | 2 |
| old-weights | 3 | 4 | 8 | 6 | 2 |
| instruction-only | 3 | 4 | 8 | 6 | 2 |
| evidence | 3 | 4 | 8 | 6 | 2 |

## Recognizing a product from its use

These [74 separate requests](../../evidence_uses.jsonl) give one description per catalog category, with 37 in each language. They were written after the freeze. The literal filter parser and the name matcher find no category. These categories are known to the model. The test measures new descriptions of known goods.

The recorder observes the category on the model proposal without changing the public response. The product check requires at least one result and every returned item in the intended category. A complete pass also requires a search with the expected tool, session state and product facts. The English and Chinese columns count complete passes. The questions are independent of the dialogue scores.

| Service | Proposed category | Returned products | Complete | English | Chinese | Qwen calls | Fallbacks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clauses | 66/74 | 66/74 | 66/74 | 33/37 | 33/37 | 74 | 0 |
| old-weights | 66/74 | 66/74 | 66/74 | 33/37 | 33/37 | 74 | 0 |
| instruction-only | 66/74 | 66/74 | 66/74 | 33/37 | 33/37 | 74 | 0 |
| evidence | 69/74 | 69/74 | 69/74 | 35/37 | 34/37 | 74 | 0 |

### Missed proposals or final responses for the full update

| Request | Expected | Proposed | Response checks missed |
| --- | --- | --- | --- |
| clue-36 | leggings | stockings | intent |
| clue-37 | lounge_pants | lounge_shorts | intent |
| clue-48 | salwar | churidar | intent |
| clue-51 | scarves | ties | tool_sequence, intent |
| clue-53 | shoe_accessories | sports_shoes | intent |

## Same description after an unrelated search

These [five-turn probes](../../evidence_context.jsonl) reuse the 74 new descriptions. Only turn 2 is new wording. The fixed steps were used in development. First ask for gloves in stock up to $140 (belts for the glove question). Then describe a different product, change its limit to $175, return to the original search, and reopen the described product by name. Turn 3 must still show only the intended product, without a literal category filter. Turn 5 must restore its own edited budget.

| Service | Complete | Start | Switch | Edit | Original | Reopen | Over budget | Qwen calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clauses | 64/74 | 74 | 64 | 64 | 67 | 64 | 0 | 370 |
| old-weights | 65/74 | 74 | 65 | 65 | 68 | 65 | 0 | 370 |
| instruction-only | 65/74 | 74 | 65 | 65 | 68 | 65 | 0 | 370 |
| evidence | 67/74 | 74 | 67 | 67 | 69 | 67 | 0 | 370 |

Each step counts passes out of 74, including earlier errors. The next table compares the identical question alone and on turn 2. The first two counts require a correct category proposal or only correct products on turn 2. Old filters counts replies with the previous stock flag or price, including clarification replies that keep the old page. The final four columns partition the 74 questions by full turn success. These scripted probes share a prefix and are excluded from the main score.

| Service | Proposed | Products | Old filters | Both | Alone only | After setup only | Neither |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clauses | 66 | 64 | 7 | 64 | 2 | 0 | 8 |
| old-weights | 67 | 65 | 6 | 65 | 1 | 0 | 8 |
| instruction-only | 67 | 65 | 6 | 65 | 1 | 0 | 8 |
| evidence | 69 | 67 | 5 | 67 | 2 | 0 | 5 |

| Incomplete probe | Target | Proposed on turn 2 | Missed turns |
| --- | --- | --- | --- |
| context-clue-16 | cufflinks | — | 2, 3, 4, 5 |
| context-clue-36 | leggings | stockings | 2, 3, 5 |
| context-clue-37 | lounge_pants | lounge_pants | 2, 3, 4, 5 |
| context-clue-48 | salwar | churidar | 2, 3, 5 |
| context-clue-51 | scarves | — | 2, 3, 4, 5 |
| context-clue-53 | shoe_accessories | sports_shoes | 2, 3, 4, 5 |
| context-clue-55 | skirts | skirts | 2, 3, 4, 5 |

## Switching by use with a new budget

These [paired variants](../../evidence_priced.jsonl) add a $168 upper limit to each description after the same $140 in-stock setup. They reuse the questions and the fixed price phrase. Each count refers to the 74 second turns, except Complete, which also requires the setup to pass. A correct response must display only the intended product type and apply the new inclusive price without carrying the old stock filter.

| Service | Complete | Proposed | Products | Exact filters | Switch | Over budget |
| --- | --- | --- | --- | --- | --- | --- |
| clauses | 63/74 | 64 | 63 | 67 | 63 | 0 |
| old-weights | 65/74 | 66 | 65 | 69 | 65 | 0 |
| instruction-only | 65/74 | 66 | 65 | 69 | 65 | 0 |
| evidence | 67/74 | 68 | 67 | 71 | 67 | 0 |

## Does a follow-up accidentally change the category?

The [24 negative controls](../../evidence_stay.jsonl) start with a fixed, priced search in stock, followed by a new request about the same results. Eight lower a cap, eight turn the page and eight select from two items. Each group contains four English and four Chinese requests. Switch proposals count the new model action on turn 2. Changed or missing counts a category mismatch after turn 2, even when caused by a failure on turn 1.

| Service | Complete | Edit | Next page | Select | Switch proposals | Changed or missing | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clauses | 24/24 | 8/8 | 8/8 | 8/8 | 0 | 0 | 0 |
| old-weights | 24/24 | 8/8 | 8/8 | 8/8 | 0 | 0 | 0 |
| instruction-only | 24/24 | 8/8 | 8/8 | 8/8 | 0 | 0 | 0 |
| evidence | 24/24 | 8/8 | 8/8 | 8/8 | 0 | 0 | 0 |

## Development replay

The [preceding 48 conversations](../clauses/README.md) informed development. They appear only in this development table and are excluded from all new scores. The first row uses the original recording. The other rows are new runs on those same older scripts.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clauses | 19/48 | 9/16 | 8/16 | 2/16 | 651/734 | 733 | 0 | 2 |
| old-weights | 33/48 | 12/16 | 14/16 | 7/16 | 705/734 | 734 | 0 | 0 |
| evidence | 45/48 | 16/16 | 15/16 | 14/16 | 729/734 | 734 | 0 | 0 |

Run `make eval-evidence` for a new recording outside the archive, or `make verify-evidence` to rescore the saved replies. Use `python -m eval.evidence --inspect ID` to see individual steps.
