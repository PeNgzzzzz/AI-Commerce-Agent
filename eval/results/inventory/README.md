# Who owns the budget after a change of category?

The [service and scorer](protocol.json) were frozen at 2026-12-19T08:12:59.934845+00:00. The [conversations](../../inventory_tasks.jsonl) were sealed at 2026-12-19T09:04:37.247425+00:00, before recording. The test contains 48 conversations, 734 requests and 74 catalog categories. Each length band has six English, six Chinese and four bilingual conversations. A conversation passes only when every turn has the expected tools, state, selections and constraints. Each service follows its own history, including errors. Only one previous exchange is kept as raw text.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rules | 0/48 | 0/16 | 0/16 | 0/16 | 197/734 | 0 | 0 | 42 |
| clauses | 22/48 | 11/16 | 8/16 | 3/16 | 647/734 | 734 | 0 | 0 |
| evidence | 20/48 | 11/16 | 7/16 | 2/16 | 638/734 | 734 | 0 | 0 |
| old-weights | 20/48 | 11/16 | 7/16 | 2/16 | 638/734 | 734 | 0 | 0 |
| terms-only | 21/48 | 11/16 | 8/16 | 2/16 | 644/734 | 734 | 0 | 0 |
| inventory | 23/48 | 11/16 | 9/16 | 3/16 | 648/734 | 734 | 0 | 0 |

The rules baseline uses the local planner. Clauses and evidence are earlier Qwen releases. Old-weights runs the current service with the exact evidence checkpoint. Terms-only adds [price and stock predictions](../../inventory_examples.py) trained on 46,786 generated requests. The model predicts the recipient and whether to use that category’s own earlier price or borrow a limit. It separately predicts the price operator and any stock change. The executor supplies the amount from a matching record or an explicit price. The full service also uses [page and card predictions](../../card_examples.py) trained on 13,042 requests. The model proposes the reading of a reference, the operation and the positions. The executor checks the actual page before using a proposed position. The checkpoint retains all 190 earlier arrays unchanged. The classifiers share a single pass through frozen Qwen3-0.6B for each model decision. The last column counts replies displaying any product outside the requested price interval.

![Complete conversations overall, after an edit and across 23–31 turns](completion.svg)

The [controlled replay](decisions.md) measures which individual decisions depend on Qwen. It also inspects the filters and the original and most recent choice criteria saved before each return. The [64-turn audit](histories.md) checks whether the saved filters and both criteria survive all 58 intervening turns. The [original 245 requests](original/scores.md) are a separate regression check.

## Paired conversation outcomes

| Full update compared with | Gained | Lost | Both pass | Both fail | Two-sided sign test |
| --- | --- | --- | --- | --- | --- |
| rules | 23 | 0 | 0 | 25 | 2.384e-07 |
| clauses | 1 | 0 | 22 | 25 | 1 |
| evidence | 3 | 0 | 20 | 25 | 0.25 |
| old-weights | 3 | 0 | 20 | 25 | 0.25 |
| terms-only | 2 | 0 | 21 | 25 | 0.5 |

The sign tests use complete conversations, with ties omitted. They describe these hand-authored scripts. The comparisons overlap, with no adjustment for multiple tests. Turn counts are correlated within a conversation.

| Service | English | Chinese | Bilingual |
| --- | --- | --- | --- |
| evidence | 10/18 | 6/18 | 4/12 |
| old-weights | 10/18 | 6/18 | 4/12 |
| terms-only | 10/18 | 7/18 | 4/12 |
| inventory | 11/18 | 8/18 | 4/12 |

## Which predictions changed decisions?

The first comparison holds the previous checkpoint fixed while changing how the service parses requests and validates proposals. The second adds predictions for the budget owner, price operator and inventory. The third adds page and card predictions. Both keep the service and earlier weights fixed. For each script we counted only the first change in the recorded plan or reply. Earlier recorded plans and replies must match exactly. A tie means both passed or both failed at that first change. The two net columns include all later effects as each service follows its own history.

| Sample | Change | Scripts changed | First gain | First loss | First tie | Net turns | Net scripts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Main | Service changes | 5 | 1 | 1 | 3 | 0 | 0 |
| Main | Price and stock model | 11 | 2 | 1 | 8 | 6 | 1 |
| Main | Page model | 9 | 3 | 1 | 5 | 4 | 2 |
| Purpose | Service changes | 0 | 0 | 0 | 0 | 0 | 0 |
| Purpose | Price and stock model | 0 | 0 | 0 | 0 | 0 | 0 |
| Purpose | Page model | 0 | 0 | 0 | 0 | 0 | 0 |
| Context | Service changes | 0 | 0 | 0 | 0 | 0 | 0 |
| Context | Price and stock model | 0 | 0 | 0 | 0 | 0 | 0 |
| Context | Page model | 0 | 0 | 0 | 0 | 0 | 0 |
| Priced | Service changes | 1 | 1 | 0 | 0 | 1 | 1 |
| Priced | Price and stock model | 0 | 0 | 0 | 0 | 0 | 0 |
| Priced | Page model | 0 | 0 | 0 | 0 | 0 | 0 |
| Stay | Service changes | 0 | 0 | 0 | 0 | 0 | 0 |
| Stay | Price and stock model | 0 | 0 | 0 | 0 | 0 | 0 |
| Stay | Page model | 1 | 1 | 0 | 0 | 1 | 1 |
| Source | Service changes | 0 | 0 | 0 | 0 | 0 | 0 |
| Source | Price and stock model | 18 | 7 | 2 | 9 | 8 | 3 |
| Source | Page model | 0 | 0 | 0 | 0 | 0 | 0 |
| Long | Service changes | 6 | 0 | 0 | 6 | 0 | 0 |
| Long | Price and stock model | 10 | 0 | 0 | 10 | 0 | 0 |
| Long | Page model | 12 | 10 | 0 | 2 | 18 | 0 |

## Switching categories and borrowing a budget

| Request | Service | Turns | Right category | Exact filters | Passed |
| --- | --- | --- | --- | --- | --- |
| Changed filters | evidence | 60 | 59 | 57 | 57 |
| Changed filters | inventory | 60 | 59 | 59 | 59 |
| Changed filters | old-weights | 60 | 59 | 57 | 57 |
| Changed filters | terms-only | 60 | 59 | 59 | 59 |
| New category | evidence | 129 | 123 | 115 | 115 |
| New category | inventory | 129 | 122 | 116 | 116 |
| New category | old-weights | 129 | 123 | 115 | 115 |
| New category | terms-only | 129 | 122 | 116 | 116 |
| Return | evidence | 215 | 209 | 197 | 197 |
| Return | inventory | 215 | 209 | 200 | 200 |
| Return | old-weights | 215 | 209 | 197 | 197 |
| Return | terms-only | 215 | 209 | 200 | 200 |
| Return on turn 21+ | evidence | 52 | 52 | 48 | 48 |
| Return on turn 21+ | inventory | 52 | 52 | 49 | 49 |
| Return on turn 21+ | old-weights | 52 | 52 | 48 | 48 |
| Return on turn 21+ | terms-only | 52 | 52 | 49 | 49 |

The wording checks include 635,427 distinct prior messages and a second check that masks category names and amounts. The scripts have distinct category sequences. The 65 named pairs avoid the 569 previously detected pairs in both directions. 33 transfers name the target first and 32 name the budget owner first. One name falls outside the 18 categories sampled by the reference classifier on 42 requests. Both names fall outside on 23. All 74 catalog categories appear in the earlier description training set. This tests new instructions, combinations and histories within that catalog. Qwen may have seen the words during pretraining.

| Service | Mention order | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| evidence | Target first | 33 | 29 | 25 | 25 |
| evidence | Source first | 32 | 32 | 29 | 29 |
| old-weights | Target first | 33 | 29 | 25 | 25 |
| old-weights | Source first | 32 | 32 | 29 | 29 |
| terms-only | Target first | 33 | 28 | 26 | 26 |
| terms-only | Source first | 32 | 32 | 29 | 29 |
| inventory | Target first | 33 | 28 | 26 | 26 |
| inventory | Source first | 32 | 32 | 29 | 29 |

| Service | Names outside training list | Requests | Category | Exact filters | Correct turns |
| --- | --- | --- | --- | --- | --- |
| rules | One | 42 | 0 | 0 | 0 |
| rules | Both | 23 | 0 | 0 | 0 |
| clauses | One | 42 | 39 | 33 | 33 |
| clauses | Both | 23 | 22 | 21 | 21 |
| evidence | One | 42 | 39 | 34 | 34 |
| evidence | Both | 23 | 22 | 20 | 20 |
| old-weights | One | 42 | 39 | 34 | 34 |
| old-weights | Both | 23 | 22 | 20 | 20 |
| terms-only | One | 42 | 38 | 35 | 35 |
| terms-only | Both | 23 | 22 | 20 | 20 |
| inventory | One | 42 | 38 | 35 | 35 |
| inventory | Both | 23 | 22 | 20 | 20 |

## Returning after a detour

| Service | Turns away | Returns | Correct | Correct history | Correct history and return |
| --- | --- | --- | --- | --- | --- |
| evidence | 1–4 | 116 | 104 | 39 | 39 |
| evidence | 5–9 | 82 | 76 | 24 | 24 |
| evidence | 10+ | 17 | 17 | 2 | 2 |
| old-weights | 1–4 | 116 | 104 | 39 | 39 |
| old-weights | 5–9 | 82 | 76 | 24 | 24 |
| old-weights | 10+ | 17 | 17 | 2 | 2 |
| terms-only | 1–4 | 116 | 105 | 42 | 42 |
| terms-only | 5–9 | 82 | 78 | 29 | 29 |
| terms-only | 10+ | 17 | 17 | 2 | 2 |
| inventory | 1–4 | 116 | 105 | 49 | 49 |
| inventory | 5–9 | 82 | 78 | 34 | 34 |
| inventory | 10+ | 17 | 17 | 3 | 3 |

A visit includes inspecting cards or changing pages. The gap counts requests between leaving and returning to the category. Correct history requires every earlier turn to pass for that version. Every long script has a return on turn 21 or later after ten or more intervening requests.

| Service | Page only | Page with action | Compare and choose | All compound requests | Expired search |
| --- | --- | --- | --- | --- | --- |
| evidence | 13/14 | 37/44 | 15/18 | 52/62 | 3/4 |
| old-weights | 13/14 | 36/44 | 15/18 | 51/62 | 3/4 |
| terms-only | 13/14 | 37/44 | 15/18 | 52/62 | 3/4 |
| inventory | 13/14 | 38/44 | 15/18 | 53/62 | 3/4 |

## What did the shopper actually see?

For each reply we looked up every displayed product ID in the catalog. A wrong limit can still return affordable items, so the filter scores and these display counts answer different questions. Bound differs counts changes to the requested amount or its inclusivity, including stricter limits. Missing or looser counts the subset that could admit a price outside the requested range. Over budget counts replies that actually contain such a product. The fractions use all requests subject to that constraint. Empty replies display no violations and can still fail the task. A dash marks a sample without that requirement.

| Sample | Service | Replies | No cards | Bound differs | Missing or looser | Over budget | Unavailable | Wrong category | Against service filters |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Main | evidence | 734 | 35 | 35/734 | 30/734 | 0/734 | 4/350 | 2 | 0 |
| Main | inventory | 734 | 37 | 37/734 | 32/734 | 0/734 | 4/350 | 2 | 0 |
| Long | evidence | 768 | 60 | 60/768 | 60/768 | 4/768 | 12/612 | 6 | 0 |
| Long | inventory | 768 | 54 | 60/768 | 60/768 | 4/768 | 12/612 | 6 | 0 |
| Source | evidence | 240 | 26 | 44/240 | 32/240 | 6/240 | 0/192 | 2 | 0 |
| Source | inventory | 240 | 26 | 38/240 | 32/240 | 6/240 | 0/192 | 2 | 0 |
| Purpose | evidence | 74 | 0 | — | — | — | — | 4 | 0 |
| Purpose | inventory | 74 | 0 | — | — | — | — | 4 | 0 |
| Context | evidence | 370 | 6 | 5/296 | 1/296 | 0/296 | 0/148 | 8 | 0 |
| Context | inventory | 370 | 6 | 5/296 | 1/296 | 0/296 | 0/148 | 8 | 0 |
| Priced | evidence | 148 | 1 | 1/148 | 0/148 | 0/148 | 0/74 | 5 | 0 |
| Priced | inventory | 148 | 0 | 0/148 | 0/148 | 0/148 | 0/74 | 5 | 0 |
| Stay | evidence | 48 | 1 | 1/48 | 1/48 | 0/48 | 0/48 | 0 | 0 |
| Stay | inventory | 48 | 1 | 1/48 | 1/48 | 0/48 | 0/48 | 0 | 0 |

Wrong category counts replies containing a product outside the requested category. The last column tests only price and stock against the service’s own chosen filters. An error there would mean a product violated a filter the service had actually applied. The samples overlap and have separate denominators.

## First failures on the new scripts

| Conversation | Length | First missed turn and checks | Shopper | Expected | Observed |
| --- | --- | --- | --- | --- | --- |
| courier-supper | 7 | 3 · tool_sequence, context, cards, constraints, protected | 晚饭还有份礼物要买。吊坠按斜挎包的限价找就行，缺货的也可以看。 | search_products | ask_clarification |
| stage-dance | 5 | 1 · context, protected | 排舞穿的打底裤帮我搜一搜，要有货，88美元以下，不含上限。 | search_products | search_products |
| temple-lunch | 7 | 7 · tool_sequence, reference, context | Show me more about the last set here. | get_product_details | show_more get_product_details |
| lane-training | 7 | 5 · tool_sequence, reference, context, cards, constraints | I'd like the bottom pair side by side, last item first. | compare_products | ask_clarification |
| engagement-portrait | 8 | 1 · tool_sequence, context, cards, constraints, protected | For our engagement pictures I'd like watches through $168, in stock please. | search_products | ask_clarification |
| weekend-launch | 15 | 7 · tool_sequence, decision, compare_products | 倒数第一件和倒数第二件先做比较，再挑实惠的。 | compare_products choose_product | choose_product |
| road-race | 11 | 5 · tool_sequence, decision, context, cards, constraints | Can you pick between the two lower entries by rating? | choose_product | ask_clarification |
| wedding-shuttle | 14 | 1 · context, protected | 婚礼要穿正装鞋，必须有现货，价钱控制在167美元以下，不含。 | search_products | search_products |
| porch-stall | 11 | 2 · tool_sequence, context, cards, constraints, protected | 文胸麻烦单独搜，价格含73美元在内，只挑有现货的。 | search_products | ask_clarification |
| circus-fair | 10 | 5 · tool_sequence, context, cards, constraints, protected | 还想配长款上衣，95美元是最高限额。 | search_products | ask_clarification |
| studio-retreat | 12 | 2 · tool_sequence, decision, context, cards, constraints | Please choose the one rated higher of the first couple. | choose_product | ask_clarification |
| museum-steps | 15 | 10 · decision | 第一条先放一放，最后和第二条里帮我挑低价的。 | choose_product | choose_product |
| stationery-expo | 26 | 15 · decision | 倒数头两件里，顺着从下到上给我按高评分挑。 | choose_product | choose_product |
| winter-ball | 31 | 15 · context, constraints | Find me some cufflinks below $88, just those with inventory. | search_products | search_products |
| gallery-residency | 23 | 9 · tool_sequence, reference, context | Show the full description of the last result one page further on. | show_more get_product_details | show_more ask_clarification |
| science-camp | 29 | 5 · tool_sequence, context, cards, constraints | 手机包拿夹克的金额限制搜一搜，哪怕缺货也行。 | search_products | ask_clarification |
| indoor-pool | 25 | 7 · context | Borrow the updated price threshold from the flip flops for gloves. These can be out of stock too. | search_products | search_products |
| family-ceremony | 28 | 20 · decision, compare_products | Compare the two sets below the first and select the cheaper set. | compare_products choose_product | compare_products choose_product |
| alumni-advice | 28 | 3 · decision | 在尾端从下往上数那两款里，便宜的给我选出来。 | choose_product | choose_product |
| tea-warehouse | 24 | 2 · tool_sequence, decision, compare_products | 排最后的那件比着开头那件一起看，选定价低的。 | compare_products choose_product | choose_product |
| regional-theatre | 30 | 17 · tool_sequence, reference, context, cards, constraints | Tell me about the pair between the top and bottom ones. | get_product_details | ask_clarification |
| beach-cleanup | 26 | 9 · context, protected | For wallets borrow the revised sports sandals threshold, but show sold-out options too. | search_products | search_products |
| rail-cruise | 24 | 1 · tool_sequence, context, cards, constraints, protected | 坐观光列车想带条围巾，最高可到109美元。 | search_products | ask_clarification |
| dry-cleaners | 26 | 7 · tool_sequence, reference, context | Show more detail on the pair that comes first. | get_product_details | show_more get_product_details |
| travel-counter | 25 | 2 · decision | 相隔最远的两条里面，请帮我定下来价格低的那条。 | choose_product | choose_product |

## New 64-turn histories

Each of [six pairs](../../inventory_pairs.jsonl) changes only the revised budget on turn 2 or the choice criterion on turn 3. The requests from turn 4 on are identical within a pair. Turn 4 makes a second choice. The shopper then visits four other categories. Turn 62 borrows the revised budget, turn 63 restores the original category after 58 intervening requests, and turn 64 chooses using the first criterion. Both histories must pass all three final requests for a pair to pass.

The pairs were sealed with the 48 main scripts. We checked paths, named transfers and wording against those scripts and earlier samples. Within each pair, most requests repeat. These 12 histories are scored separately. The [choice check](../../context_policy_report.py) requires the right criterion even if the cheapest and highest-rated product coincide.

| Service | Complete | Correct turns | Borrow | Restore | Choose | All three | Pairs | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| evidence | 0/12 | 642/768 | 8 | 8 | 8 | 8 | 4/6 | 768 | 0 | 4 |
| old-weights | 0/12 | 642/768 | 8 | 8 | 8 | 8 | 4/6 | 768 | 0 | 4 |
| terms-only | 0/12 | 642/768 | 8 | 8 | 8 | 8 | 4/6 | 768 | 0 | 4 |
| inventory | 0/12 | 660/768 | 8 | 8 | 8 | 8 | 4/6 | 768 | 0 | 4 |

| Service | Changed field | Language | First history | Second history | Passed all three |
| --- | --- | --- | --- | --- | --- |
| evidence | budget | en | orchestra-box-a | orchestra-box-b | neither |
| evidence | priority | zh | fabric-market-a | fabric-market-b | both |
| evidence | budget | mixed | coastal-transfer-a | coastal-transfer-b | both |
| evidence | priority | en | volunteer-hut-a | volunteer-hut-b | both |
| evidence | budget | zh | repair-stand-a | repair-stand-b | both |
| evidence | priority | mixed | scholarship-trip-a | scholarship-trip-b | neither |
| old-weights | budget | en | orchestra-box-a | orchestra-box-b | neither |
| old-weights | priority | zh | fabric-market-a | fabric-market-b | both |
| old-weights | budget | mixed | coastal-transfer-a | coastal-transfer-b | both |
| old-weights | priority | en | volunteer-hut-a | volunteer-hut-b | both |
| old-weights | budget | zh | repair-stand-a | repair-stand-b | both |
| old-weights | priority | mixed | scholarship-trip-a | scholarship-trip-b | neither |
| terms-only | budget | en | orchestra-box-a | orchestra-box-b | neither |
| terms-only | priority | zh | fabric-market-a | fabric-market-b | both |
| terms-only | budget | mixed | coastal-transfer-a | coastal-transfer-b | both |
| terms-only | priority | en | volunteer-hut-a | volunteer-hut-b | both |
| terms-only | budget | zh | repair-stand-a | repair-stand-b | both |
| terms-only | priority | mixed | scholarship-trip-a | scholarship-trip-b | neither |
| inventory | budget | en | orchestra-box-a | orchestra-box-b | neither |
| inventory | priority | zh | fabric-market-a | fabric-market-b | both |
| inventory | budget | mixed | coastal-transfer-a | coastal-transfer-b | both |
| inventory | priority | en | volunteer-hut-a | volunteer-hut-b | both |
| inventory | budget | zh | repair-stand-a | repair-stand-b | both |
| inventory | priority | mixed | scholarship-trip-a | scholarship-trip-b | neither |

### Did the early decision change the products?

Each service sees three budget pairs and three criterion pairs. Before running the agent, we checked that changing a budget changes the eligible inventory for both categories, and that each criterion pair leaves exactly three eligible products, all with higher ratings at higher prices. The table includes a pair only when both histories pass turns 62–64. For a changed budget we count a change in the set of products on either turn 62 or 63, ignoring order. For a changed criterion we compare winners only when both lists on turn 64 contain identical product IDs in identical order. Correctly restoring a budget or preference can still give the same products.

| Service | Budget pairs passed | Different products | Criterion pairs passed | Same page | Different winner |
| --- | --- | --- | --- | --- | --- |
| evidence | 2 | 2 | 2 | 2 | 2 |
| old-weights | 2 | 2 | 2 | 2 | 2 |
| terms-only | 2 | 2 | 2 | 2 | 2 |
| inventory | 2 | 2 | 2 | 2 | 2 |

## Changing price and availability independently

The [12 groups](../../inventory_source.jsonl) each have four branches. Start two in-stock searches at different prices. On turn 3 revisit the first category with either its own maximum or the current maximum. Separately require stock or drop the requirement. Each combination changes the eligible inventory. Then reopen the second and first categories in that order. Only the two clauses on turn 3 vary within a group. All 12 targets are outside the 18 categories sampled for condition training.

| Service | Complete | Category | Price | Stock | Both | Turn 3 | First 3 | Last 2 | Over budget | Qwen calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| evidence | 21/48 | 44 | 31 | 41 | 28 | 27 | 23 | 23 | 6 | 240 |
| old-weights | 21/48 | 44 | 31 | 41 | 28 | 27 | 23 | 23 | 6 | 240 |
| terms-only | 24/48 | 44 | 34 | 44 | 34 | 32 | 28 | 26 | 6 | 240 |
| inventory | 24/48 | 44 | 34 | 44 | 34 | 32 | 28 | 26 | 6 | 240 |

Category, price and stock refer to the filters on turn 3. Price and stock each require the correct category. Turn 3 also requires the operation and products to pass. Last 2 counts both returns, regardless of earlier failures. Over budget counts replies over all 240 turns. The first four columns below count complete conversations out of 12. The last counts groups in which all four variants passed.

| Service | Saved + stock | Saved + any | Current + stock | Current + any | All four |
| --- | --- | --- | --- | --- | --- |
| evidence | 3 | 2 | 9 | 7 | 2 |
| old-weights | 3 | 2 | 9 | 7 | 2 |
| terms-only | 5 | 4 | 8 | 7 | 3 |
| inventory | 5 | 4 | 8 | 7 | 3 |

## Recognizing a product from its use

These [74 separate requests](../../inventory_uses.jsonl) give one description per catalog category, with 37 in each language. They were written after the freeze. The literal filter parser and the name matcher find no category. These categories are known to the model. The test measures new descriptions of known goods.

The recorder observes the category on the model proposal without changing the public response. The product check requires at least one result and every returned item in the intended category. A complete pass also requires a search with the expected tool, session state and product facts. The English and Chinese columns count complete passes. The questions are independent of the dialogue scores.

| Service | Proposed category | Returned products | Complete | English | Chinese | Qwen calls | Fallbacks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| evidence | 70/74 | 70/74 | 70/74 | 33/37 | 37/37 | 74 | 0 |
| old-weights | 70/74 | 70/74 | 70/74 | 33/37 | 37/37 | 74 | 0 |
| terms-only | 70/74 | 70/74 | 70/74 | 33/37 | 37/37 | 74 | 0 |
| inventory | 70/74 | 70/74 | 70/74 | 33/37 | 37/37 | 74 | 0 |

### Missed proposals or final responses for the full update

| Request | Expected | Proposed | Response checks missed |
| --- | --- | --- | --- |
| purpose32-34 | kurtis | kurtas | intent |
| purpose32-38 | lounge_shorts | capris | intent |
| purpose32-42 | necklace_and_chains | bracelet | intent |
| purpose32-54 | shorts | capris | intent |

## Same description after an unrelated search

These [five-turn probes](../../inventory_context.jsonl) reuse the 74 new descriptions. Only turn 2 is new wording. The fixed steps were used in development. First ask for gloves in stock up to $140 (belts for the glove question). Then describe a different product, change its limit to $175, return to the original search, and reopen the described product by name. Turn 3 must still show only the intended product, without a literal category filter. Turn 5 must restore its own edited budget.

| Service | Complete | Start | Switch | Edit | Original | Reopen | Over budget | Qwen calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| evidence | 69/74 | 74 | 70 | 70 | 73 | 69 | 0 | 370 |
| old-weights | 69/74 | 74 | 70 | 70 | 73 | 69 | 0 | 370 |
| terms-only | 69/74 | 74 | 70 | 70 | 73 | 69 | 0 | 370 |
| inventory | 69/74 | 74 | 70 | 70 | 73 | 69 | 0 | 370 |

Each step counts passes out of 74, including earlier errors. The next table compares the identical question alone and on turn 2. The first two counts require a correct category proposal or only correct products on turn 2. Old filters counts replies with the previous stock flag or price, including clarification replies that keep the old page. The final four columns partition the 74 questions by full turn success. These scripted probes share a prefix and are excluded from the main score.

| Service | Proposed | Products | Old filters | Both | Alone only | After setup only | Neither |
| --- | --- | --- | --- | --- | --- | --- | --- |
| evidence | 70 | 70 | 0 | 70 | 0 | 0 | 4 |
| old-weights | 70 | 70 | 0 | 70 | 0 | 0 | 4 |
| terms-only | 70 | 70 | 0 | 70 | 0 | 0 | 4 |
| inventory | 70 | 70 | 0 | 70 | 0 | 0 | 4 |

| Incomplete probe | Target | Proposed on turn 2 | Missed turns |
| --- | --- | --- | --- |
| context-purpose32-01 | accessory_gift_set | accessory_gift_set | 4, 5 |
| context-purpose32-34 | kurtis | kurtas | 2, 3, 5 |
| context-purpose32-38 | lounge_shorts | capris | 2, 3, 5 |
| context-purpose32-42 | necklace_and_chains | bracelet | 2, 3, 5 |
| context-purpose32-54 | shorts | capris | 2, 3, 5 |

## Switching by use with a new budget

These [paired variants](../../inventory_priced.jsonl) add a $168 upper limit to each description after the same $140 in-stock setup. They reuse the questions and the fixed price phrase. Each count refers to the 74 second turns, except Complete, which also requires the setup to pass. A correct response must display only the intended product type and apply the new inclusive price without carrying the old stock filter.

| Service | Complete | Proposed | Products | Exact filters | Switch | Over budget |
| --- | --- | --- | --- | --- | --- | --- |
| evidence | 68/74 | 70 | 68 | 72 | 68 | 0 |
| old-weights | 69/74 | 70 | 69 | 73 | 69 | 0 |
| terms-only | 69/74 | 70 | 69 | 73 | 69 | 0 |
| inventory | 69/74 | 70 | 69 | 73 | 69 | 0 |

## Does a follow-up accidentally change the category?

The [24 negative controls](../../inventory_stay.jsonl) start with a fixed, priced search in stock, followed by a new request about the same results. Eight lower a cap, eight turn the page and eight select from two items. Each group contains four English and four Chinese requests. Switch proposals count the new model action on turn 2. Changed or missing counts a category mismatch after turn 2, even when caused by a failure on turn 1.

| Service | Complete | Edit | Next page | Select | Switch proposals | Changed or missing | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- |
| evidence | 22/24 | 7/8 | 8/8 | 7/8 | 0 | 0 | 0 |
| old-weights | 22/24 | 7/8 | 8/8 | 7/8 | 0 | 0 | 0 |
| terms-only | 22/24 | 7/8 | 8/8 | 7/8 | 0 | 0 | 0 |
| inventory | 23/24 | 7/8 | 8/8 | 8/8 | 0 | 0 | 0 |

## Development replay

The [preceding 48 conversations](../evidence/README.md) informed development. They appear only in this development table and are excluded from all new scores. The first row uses the original recording. The other rows are new runs on those same older scripts.

| Service | Complete | 5–8 | 10–15 | 23–31 | Correct turns | Qwen calls | Fallbacks | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| evidence | 22/48 | 8/16 | 7/16 | 7/16 | 646/734 | 730 | 0 | 0 |
| old-weights | 28/48 | 10/16 | 10/16 | 8/16 | 690/734 | 734 | 0 | 0 |
| inventory | 48/48 | 16/16 | 16/16 | 16/16 | 734/734 | 734 | 0 | 0 |

Run `make eval-inventory` for a new recording outside the archive, or `make verify-inventory` to rescore the saved replies. Use `python -m eval.inventory --inspect ID` to see individual steps.
