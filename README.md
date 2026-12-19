# AI Commerce Agent

A bilingual shopping agent that can search, compare products, choose within a shortlist and ask for clarification. A local Qwen model plans the next steps from the request and conversation state. FastAPI checks its proposal against live results and calculates prices, ratings and bundle totals. The app also supports image search and opt-in preferences.

[Run locally](#run-the-local-app) · [Decision layer](docs/model-policy.md) · [Generalization](eval/results/inventory/README.md) · [Plan a bundle](docs/bundles.md) · [Try a photo](docs/clarification.md#try-three-conversations) · [Verify results](#run-the-tests-and-lexical-benchmark) · [Architecture](docs/architecture.md) · [API](backend/README.md) · [Frontend](frontend/README.md)

The local demo runs without an API key. React and FastAPI serve a [catalog of 1,200 products across 74 article types](backend/data/catalog/products.json). Default retrieval combines term frequency, CLIP and explicit filters with optional LightGBM reranking. The API can run with local rules, a cached Qwen model or an OpenAI planner.

| Experiment | Result | Evaluation |
|---|---|---|
| [Can it switch categories and remember an earlier search?](docs/model-policy.md) | The planner passed **23 of 48** new conversations, up from **20**. It handled **200/215** returns and **55/65** budget transfers correctly. | [734 requests](eval/inventory_tasks.jsonl) · [Results and first errors](eval/results/inventory/README.md) · [Evaluation design](docs/planner-evaluation.md#model-led-planning) |
| [Can the agent keep a shopping list within budget?](docs/bundles.md) | Exact search solved **347/347** feasible initial requests. Preserving untouched items cut edits with avoidable replacements from **30 to 0** across 261 feasible changes. | [731 simulated tasks](eval/results/bundles.md) · [480 API requests](eval/results/bundle-replay.md) |
| [Does feedback improve the shortlist?](docs/personalization.md) | The validation-selected strategy raised preference nDCG@5 from **0.5694 to 0.9103**. | [1,008 simulated shoppers, eight strategies and a shuffled control](eval/results/personalization.md) |
| [Can past purchases predict the next basket?](eval/results/retail.md) | For returning shoppers, nDCG@10 rose from **0.2956 to 0.3096** over a repeat-count baseline. | [1,337 shoppers in November, 479 in a forward audit](eval/results/retail.md) |
| [When should the agent ask?](docs/clarification.md) | Predicting recoverable errors raised first-card accuracy within two turns from **84.0% to 89.5%** with 66 questions. | [468 photos, seven policies](eval/results/clarification.md) |
| [Can a photo edit preserve the product type?](docs/visual-category.md) | Adaptive retrieval raised Hit@3 from **328 to 370**. | [402 out-of-index photos](eval/results/category-test.md) |
| [Does learning to rank help?](docs/learning-to-rank.md) | LambdaMART raised nDCG@5 from **0.7535 to 0.8226** over rules on the same candidates. | [205 held-out queries](eval/results/ltr-test.md) |
| [Can a conversation move between servers?](docs/operations.md) | Two API processes sharing Redis passed **84/84 turns** with each ranker. | [Rules](eval/results/replicas-rules.json) · [Guarded LambdaMART](eval/results/replicas-ltr.json) |

These are offline experiments. The fashion tasks use catalog-derived labels, scripted shoppers and simulated prices and inventory. The independent [UCI Online Retail](https://doi.org/10.24432/C5BW33) studies use historical purchases. No transaction data enters the shopping app. Run `make -j1 install-core verify-inventory verify-bundles verify-personalization verify-clarification` in a Python 3.11+ virtual environment to check the reports without downloading images, orders or models.

## Replanning a shopping list

Try `A backpack, running shoes and a cap for $300 total`. Lock the backpack, replace the cap and lower the budget. The [bundle panel](docs/bundles.md#try-it) shows the total, remaining spend, changed items and the cheapest complete alternative. If a lock blocks the new budget, the agent checks which locks would need to change and waits for an explicit edit.

![Number of feasible requests solved and number reaching the maximum model score](eval/results/bundles.svg)

Reserving enough money for later items helped a width-eight beam solve **346/347** feasible requests, up from **258/347**. Exact search found the remaining same-color set. During edits, minimizing unrequested replacements cost 7.28 model points on average. Mean saved-preference match fell from 50.6% to 49.0%. [Ablation, timing and paired intervals](eval/results/bundles.md)

In a separate [basket completion experiment](eval/results/basket-completion.md), blending the shopper's previous purchases with one observed item raised November nDCG@10 from **0.2394 to 0.2715**. The smaller December audit had an interval spanning zero. This tests co-purchase prediction on historical orders. Fashion coordination still uses an explicit scoring rule.

## Learning from feedback

Open **Preferences** and choose **Remember on this browser** to share a profile across visits. Try `Remember I prefer red backpacks`, then open a new tab and ask `Show me backpacks`. Try `Why #1?`, `Compare styles` and `Gift mode`. A request for a black backpack still takes priority over saved red. Each tab keeps its own shopping list.

![Ranking quality and unwanted items across feedback strategies](eval/results/personalization.svg)

The relevance model stays frozen. A separate ranker reorders candidates within each product type. On the simulated test, adding current-session history, time decay and explicit dislikes improved nDCG@5. Adding CLIP preference vectors changed it by **−0.0014** with a paired 95% interval of **[−0.0031, +0.0002]**. The simpler model remains a useful option. [Method and trade-offs](docs/personalization.md) · [Cross-session replay of 1,512 API requests](eval/results/memory.md)

## Multi-turn shopping

In [`ski-chalet`](eval/inventory_tasks.jsonl), a shopper wants in-stock gloves below $92. After two other searches they ask for jeggings at the same price limit and explicitly allow sold-out items. The agent applies the strict limit, leaves the glove search unchanged and compares the last two items on the next page. For lounge pants, the shopper initially chooses by rating and later switches to price. On turn 14 they ask for their first criterion again. The agent uses rating.

The evaluated planner passed **648/734 turns**, up from **638/734** on the same scripts. It completed **11/16** short conversations, **9/16** medium ones and **3/16** lasting 23–31 turns. Every turn has to pass. One of the three gains came from correctly allowing sold-out items. The other two corrected the order of items without changing the final choice. All 20 previous successes were retained (two-sided sign test, `p = 0.25`).

These scores predate two fixes. The agent now handles negated Chinese price comparisons such as “不能比75美元贵” (at most $75), and direct searches for category aliases such as “trainers” use the same fallback as chat. [Regression tests](tests/test_decisions.py) cover both cases. The replay commands restore the [original implementation](eval/results/inventory/versions/inventory.patch) in a temporary directory so the published scores remain reproducible.

![Complete conversations overall, after filter changes and over 23–31 turns](eval/results/inventory/completion.svg)

Qwen ran once on each of the 734 main turns with no fallback. When we held the earlier conversation fixed and hid the current request from the Qwen encoder, correct returns fell from **200 to 51 of 215**. The rule planner got **52** right with those histories. The executor still had the message and the saved filters. [Controlled replay and memory checks](eval/results/inventory/decisions.md)

Across [12 separate 64-turn histories](eval/results/inventory/histories.md), the planner passed **660/768** turns and passed the last three checks together in **8/12** histories. No 64-turn conversation passed every check. Four replies in this longer test displayed products above the requested limit. A [separate test of price and stock](eval/results/inventory/README.md#changing-price-and-availability-independently) had six such replies out of 240. The [main sample](eval/results/inventory/README.md) had none.

```bash
make -j1 verify-inventory
.venv/bin/python -m eval.inventory --inspect ski-chalet
```

Use `make -j1 eval-inventory REPORT_DIR=backend/.artifacts/run-1` with a fresh output directory to run all six versions sequentially after installing the model and ranker. `make -j1 check-inventory-decisions` repeats individual decisions from identical histories.

The shopper first asks for in-stock bath robes under $78, then looks at in-stock night suits with a $62 cap. What should happen next?

| Last request | Expected search |
|---|---|
| Use only the current limit for robes | Robes at $62 or less |
| Bring back just the original robe budget | Robes below $78, any availability |
| Restore my full robe search | In-stock robes below $78 |
| Set both aside and show me nightdresses | Nightdresses without the earlier budget or stock filters |

<details>
<summary>What if only one category name in the history changes?</summary>

On turn one the shopper asks for in-stock laptop bags up to $70. They look at messenger bags, sports sandals, sunglasses and wallets. On turn six they reopen one search, then change its limit to $89. Twenty product actions and a switch to bangles later, the shopper asks for laptop bags again. All three paths below passed on the [paired intent test](eval/results/limits/README.md).

| Path | Search reopened at turn six | Request at turn 29 | Observed result |
|---|---|---|---|
| `g-524` | Laptop bags | Restore laptop bags and compare items 3 and 2 | Compares those items from in-stock laptop bags up to $89 |
| `g-540` | Laptop bags | Start over with only a $65 limit and compare the same positions | Compares items from a new list without the stock filter |
| `g-544` | Messenger bags | Same final request as `g-524` | Asks for the expired laptop bag settings and keeps the bangle results visible |

Across 24 category groups the updated policy passed **1,034/1,920** paths, up from **699**. Of the 335 gains, 276 came on paths where the previous version had already failed before the last message. Both versions made 5,376 Qwen calls, and both displayed out-of-budget products in 30 replies. The [first failures](eval/results/limits/misses.md) led us to review how the price parser interprets endpoints.

Holding the first 8 or 28 turns fixed, removing the category and position classifiers from the last step reduced completion to **846/1,920**. Removing saved searches and related decision state instead reduced it to **624/1,920**. A search by recency succeeded on 194 of 384 paths with the full service and on none without the saved state. The controls use the same Qwen encoder and live catalog. [Final decisions on matched setups](eval/results/limits/decisions.md)

</details>

<details>
<summary>How does the agent tell search positions from item numbers?</summary>

In “go back to the second search and compare the second and first items,” the two uses of “second” refer to different things. A [classifier over Qwen token states](backend/ordinal.py) identifies the search reference, leaving the other two numbers for the comparison. The executor checks that the selected search exists and that its items can be compared.

On the [first numbered-search test](eval/results/ordinals/README.md), the service passed **782/1,536** paths, up from **598**. On the 220 recency paths where both versions completed the setup, performance rose from **88 to 202**. The [failure report](eval/results/ordinals/misses.md) also showed that 624 paths were lost when the service asked for a price the shopper had already given. We used those errors to improve budget handling before collecting a new sample.

</details>

<details>
<summary>What changes when a shopper reopens a different search halfway through?</summary>

In the [first reopening study](eval/results/reopens/README.md), two 29-turn conversations differ only at turn six. One shopper reopens the search for clutches, the other reopens jackets. Both change the price limit to $99, inspect and compare products for 20 turns, then switch to duffel bags at $75. The last request is identical. Restore the complete clutch search and open its first result.

In `g-035` the service restores in-stock clutches at up to $99 and opens the first item. In `g-051` the clutch settings have expired. The service asks for those settings and keeps the duffel bags on screen. [Inspect both traces](docs/model-policy.md#inspect-a-recorded-decision)

Across 24 groups the updated decoder passed **1,080/1,536** paths (70.3%) and the previous one passed **1,021/1,536** (66.5%) with the same weights. All 59 gains were on histories where both services completed the earlier steps. Each received 4,992 requests, made 4,992 Qwen calls and displayed products outside the expected price range in 11 replies.

Selecting a saved search by recency was difficult. On the 352 paths of this kind with a correct setup, the service recovered the exact category and filters 284 times. Only 186 passed every step. Some plans treated a number in the search history as an extra item to inspect or compare.

</details>

<details>
<summary>Which improvements came from the model and which came from earlier searches?</summary>

In the [swapped-history study](eval/results/bindings/README.md), the shopper names two different categories in turns one and three, then continues with the same requests. Swapping the names changes which search owns the revised price. We evaluated 18 new category triples, each with six endings in English and Chinese. The service passed **1,178/1,728** complete paths (68.2%), up from 464 (26.9%). The paired change was +41.3 percentage points, with a 95% interval of +30.4 to +52.5 from resampling the 18 groups.

The number of correct setups rose from 48 to 112 of 144. An early mistake can spoil all 12 endings that share that history. On [576 paths with correct setups for both services](eval/results/bindings/decisions.md), the final decision passed on 488, up from 464. Removing only the predictions around individual category names cost 36 paths. Removing saved searches and earlier decision state at the last step cost 846.

![Completion on the same 7- and 22-turn paths with four configurations](eval/results/bindings/completion.svg)

Each policy received 3,672 HTTP requests and made 3,672 Qwen calls. The evaluation counted shared prefixes once for cost and price checks. In 14 of 3,384 protected requests the service showed at least one product outside the required price range. Ten followed earlier failures and four came after correct setups.

</details>

<details>
<summary>What changed when three other searches interrupted the first one?</summary>

In the [interruptions study](eval/results/interruptions/README.md), the shopper revisited an earlier category or started a new search after mentioning the same three names. The eleventh policy passed **252/384** complete conversations (65.6%). The preceding filter model passed 127 (33.1%). Both endings passed on 97 of 192 matched histories, languages and styles, up from 24. The 24 category triples were absent from the supervised examples, including active and saved searches, and from earlier evaluation histories.

![Completion after interruptions for the eleventh policy and four controls](eval/results/interruptions/completion.svg)

A [separate 13-turn test](eval/results/interruptions/prices/README.md) swapped two budgets and kept the shopper's request unchanged. Completion rose from 88 to 98 of 192 and eight of 768 protected turns returned an item above the limit. These failures informed the next round of development.

</details>

<details>
<summary>How did the filter model handle four different endings?</summary>

The [earlier evaluation](eval/results/filters/README.md) starts each session empty and tests these four endings on 24 different shopping histories, in English and Chinese, twice per language. Every turn must pass, including tool order, exact filters, product references and prices. We froze the model and scoring code before writing the requests.

**308/384 sessions passed (80.2%).** On the same requests the preceding role model passed 256/384 (66.7%) and the version before topic memory passed 17/384 (4.4%). The filter model gained 62 and lost 10, a change of +13.5 percentage points (95% interval +9.6 to +17.7, resampling 24 histories). The agent passed all four endings for 44 of 96 combinations of history, language and style. Of 76 failed sessions, eight failed before the last turn. The other 68 reached the last turn with the right setup.

![Complete sessions by policy, with separate results for transfers and conversations of at least 12 turns](eval/results/filters/completion.svg)

A forward hook counted 3,550 Qwen calls on 3,552 text turns with no planner fallbacks. The checkout guard misread two English requests to “check out” a category. On five of 3,392 price-protected turns at least one result fell outside the requested range. The model picked the wrong budget source four times and treated a return as a new search once.

Hiding the conversation history from Qwen on the last turn reduced completion to 224/384. Keeping only recent state for both Qwen and the executor reduced it to 149/384. These are authored conversations in a familiar catalog. On the [stricter wording subset](docs/model-policy.md#inspect-a-recorded-decision), every message was new after masking known product types, brands, colors and numbers. Completion rose from 114/192 to 141/192.

A harder [second test](eval/results/triples/README.md) used 24 combinations of three categories absent even from the training examples’ simulated histories. The same frozen model passed **146/384 (38.0%)**, compared with 138 for its predecessor. It passed 100/192 three-turn sessions and 46/192 thirteen-turn sessions. One reused Chinese phrase caused 96 failures while introducing a side trip, before the final decision. The 24 combinations and repeated phrasings limit how far either result can be generalized.

[First missed turn for every failure](eval/results/filters/misses.md) · [Earlier test replays](eval/results/filters/regression.md) · [Inspect the four plans](docs/model-policy.md#inspect-a-recorded-decision)

</details>

<details>
<summary>What changed on the earlier 416 conversations?</summary>

The [earlier study](eval/results/retention/README.md) covered 104 shopping goals. The later policies used its results during development. Groups overlap.

| Same requests, same catalog | All sessions | Category change | Return to an earlier category | 12+ turns |
|---|---:|---:|---:|---:|
| Before topic memory | 93/416 | 16/252 | 0/128 | 5/76 |
| With saved searches | 197/416 | 113/252 | 42/128 | 22/76 |
| With revised planning and search history | 243/416 | 143/252 | 61/128 | 39/76 |
| Earlier category model | 262/416 | 157/252 | 72/128 | 44/76 |
| Filter model | 250/416 | 144/252 | 59/128 | 36/76 |

In the [filter model replay](eval/results/filters/regression.md), the model gained 3 sessions and lost 15 against the preceding policy. On 11 of those losses it transferred the current filters when the shopper wanted to resume an earlier search. On the [separate 17-pair test](eval/results/retention/pairs/README.md) it gained eight and lost none, reaching 40/68. The [three-name test](eval/results/roles/README.md) rose from 129 to 152 of 192. The [budget source test](eval/results/roles/sources.md) rose from 34 to 85 of 96.

</details>

With `make dev-qwen`, try `Show me wallets`, then `Which of these three costs the least?` and `Which has the highest rating?`. The model decides whether to search again, which items to consider and which criterion to use. The service computes the winner from the displayed products. Hover over **Qwen** in the action trace to see the proposed plan.

To try a category change, ask `Find black backpacks in stock below $134`, then `Find wallets in the same color as the backpacks`. The wallets inherit only the color. Ask `Show watches with a $158 limit`, then `Return to backpacks with the filters I had`. The [saved search](docs/model-policy.md#transferring-filters-between-categories) restores black, in stock and below $134, with a fresh list of products.

To test a return by position, start a fresh session and send these five messages. The [decision trace](docs/model-policy.md#what-the-planner-remembers) should show the second most recent saved search, then item three on the newly retrieved belt page. The price limit should be $104, with the stock filter still active.

```text
Show belts under $128 in stock
Now make it under $104
I need jackets under $170
Find wallets below $91
Restore my second most recent saved search and open the third result.
```

After clearing the session, try just the last two requests again. The agent should leave the wallets visible and ask which search to restore.

Try `现货蓝色背包，别超过80美元，没有就试黑色`. When blue has no matches the agent tries black once, preserving availability and price. Without a named alternative it asks before relaxing a filter.

Try `Show me belts, compare the first two and recommend the cheaper one. Then give me details of your pick.` The [four-step example](docs/planner-choice.png) shows the model's plan alongside the comparison and the selected product. The server binds positions to the returned page and passes the cheaper belt to the details step. Opening another item moves the focus while keeping the previous winner addressable on that page.

![The assistant compares two qualifying backpacks and shows the five-dollar difference](docs/agent-comparison.png)

The [local policy](docs/model-policy.md) runs frozen Qwen3-0.6B once per eligible message. The model predicts [which category owns the budget and what stock change to apply](backend/stock_intent.py), [which page and items to inspect](backend/card_scope.py) and [which product fits a description](backend/evidence.py). The [session](backend/dialogue.py) keeps limits and choice criteria for the active list and up to four earlier categories. The executor validates the plan, looks up the chosen filters, retrieves products and computes the requested comparisons or basket.

The [earlier message intervention](eval/results/retention/ablation.md) left 17/416 complete when the final request was hidden from Qwen alone. The executor still had the literal filters and conversation state.

[Compare two browser sessions](eval/results/continuity/README.md#where-memory-mattered) in which only the first choice criterion changes. Both shoppers correct the budget twice. One gets the cheaper of the last two results and the other gets the higher-rated pair.

The [first model-led policy](eval/results/transfer/final/scores.md) completed 77/192 sessions on its original test. The eighth policy completed [160/192](eval/results/retention/regression.md) and the filter model completed [159/192](eval/results/filters/regression.md) after the cases were available for development. The [study log](eval/results/transfer/README.md) records how the earlier version was selected.

The [earlier selective planner](eval/results/decisions/README.md) used three model requests over 245 scripted turns and relied on rules for most actions. On the [same 245 turns](eval/results/inventory/original/scores.md), the latest planner passed 105/105 conversations and ran Qwen on 219 of 234 text turns. Eleven refusals, three read-only requests and one explicit confirmation were handled locally. Eleven uploads used image search. The earlier count tracks generation requests and the new one tracks transformer forwards. The [first new bilingual sample](eval/results/generalization/README.md) exposed a gap between direct and conversational wording. The [26-dialogue regression suite](eval/results/agent-ltr.md) and the [budget checks](eval/results/decisions/README.md#budget-ceilings) document the original deterministic behavior.

In the [earlier photo follow-up benchmark](eval/results/agent-photos.md), the planner changes raised Hit@3 from 37/63 to 57/63 with guarded LambdaMART. Only 41/63 edits returned exclusively relevant cards. This motivated a separate study of how retrieval handles changes of color and price.

See the [decision flow and evaluation protocol](docs/agent.md), [test scenarios](eval/agent_dialogues.jsonl), [rules report](eval/results/agent-local.md) and [LambdaMART report](eval/results/agent-ltr.md).

## When should the agent ask?

Upload `dataset/images/48566.jpg` with `Try Cream instead.` and choose **#2 Bracelet**. The assistant keeps the photo and color. You can also skip, correct the product type in either language, hide a bad match or select a better visual reference.

The [seven-policy experiment](eval/results/clarification.md) replayed 468 new photos through FastAPI with guarded LambdaMART. A simulated shopper picks the intended type when offered and skips otherwise. Success means the first card matches the type and edit within two turns. Utility charges 0.25 per extra turn and 1 for lost context.

| Policy | Questions | First card correct by turn 2 | Hit@3 | Utility |
|---|---:|---:|---:|---:|
| Return results directly | 0 | 393/468 | 433/468 | 0.8397 |
| Low confidence | 73 | 416/468 | 439/468 | 0.8499 |
| Small margin | 76 | 417/468 | 439/468 | 0.8504 |
| High entropy, selected on development data | 64 | 410/468 | 437/468 | 0.8419 |
| Predict first-card error | 61 | 416/468 | 438/468 | 0.8563 |
| Predict recoverable error | 66 | 419/468 | 437/468 | **0.8600** |
| Ask whenever eligible | 466 | 457/468 | 457/468 | 0.7276 |

Predicting whether a question could fix the first card gained **5.56 percentage points** over direct retrieval (95% paired interval +3.41 to +8.14). With exactly 64 questions per strategy in offline replay, this score recovered 26 first cards and entropy recovered 17.

In a separate recovery test, 35 requests had no relevant result in the top three. When the shopper explicitly named the correct type, the agent recovered 35/35 while keeping the photo and filters, up from 13/35 with feedback handling disabled. When the shopper said **Wrong category** and then chose an offered type or skipped, the agent recovered 24/35 in three turns.

See [how the policy was selected and what the simulation assumes](docs/clarification.md). Use `CLARIFICATION_POLICY=gain make dev-ltr` to try the recoverable-error model.

## Keeping the product type during photo edits

Upload `dataset/images/16193.jpg` and ask `Can you find this style in grey?` The earlier policy showed a T-shirt and two shirts. Both local profiles now return three grey sweaters. The predictor infers the type from the photo and honors explicit filters. A request for a different product type takes precedence.

The [ablation](eval/results/category-test.md) uses 402 new out-of-index photos across 21 held-out article types, with the same guarded LambdaMART model throughout.

| Photo policy | Hit@3 | All cards relevant | Wrong type / cards | Empty | nDCG@3 |
|---|---:|---:|---:|---:|---:|
| Earlier three-neighbor consensus | 328/402 | 206/402 | 393/1,062 (37.0%) | 5 | 0.7426 |
| Candidate expansion and reranking | **376/402** | 140/402 | 459/1,195 (38.4%) | 0 | **0.8225** |
| Also restrict by confidence, the local default | 370/402 | **235/402** | **281/1,010 (27.8%)** | 0 | 0.8148 |

The default gained 50 hits and lost eight against the earlier policy. It returned 60 more relevant cards overall. The confidence filter traded six hits for 95 more entirely relevant lists compared with expansion and reranking alone. The [method and failure analysis](docs/visual-category.md) cover the full factorial experiment, [API replay](eval/results/category-api.md) and [masked catalog references](eval/results/category-masked.md). Labels measure type and requested attributes. They cannot distinguish visual quality within a type.

## Learning to rank with LightGBM

The LambdaMART reranker learned from **716 query groups and 30,738 query–product pairs**. Five-fold validation grouped queries by article type. The final comparison used 205 held-out ranking queries over identical candidate pools, plus 21 exact image lookups and nine no-match checks.

| Ordering | nDCG@5 | Hit@3 | MRR@20 | Recall@20 | Exact image at rank 1 |
|---|---:|---:|---:|---:|---:|
| Existing rules | 0.7535 | 183/205 | 0.8525 | 0.7779 | 21/21 |
| Neighbor votes | 0.8053 | 177/205 | 0.8589 | 0.8333 | 18/21 |
| LambdaMART | **0.8226** | 184/205 | **0.8724** | **0.8358** | 14/21 |
| LambdaMART with image safeguards | 0.8154 | **187/205** | 0.8702 | 0.8355 | 21/21 |

The learned pipeline gained **0.0691 nDCG@5** over rules. Voting on a candidate's article type among its query's nearest neighbors already captured much of that gain. The extra 0.0172 over voting had a 95% paired interval spanning zero. The guarded variant preserves exact matches and the three image alternatives originally chosen by rules, then reorders those alternatives.

The evaluation uses metadata-derived judgments and simulated prices and inventory. [Training ablations](eval/results/ltr-dev.md), [held-out results](eval/results/ltr-test.md) and [per-query predictions](eval/results/ltr-predictions.jsonl) include the evidence behind these numbers.

## Serving and performance

The local app uses in-process conversation state and SQLite preferences. The Compose demo shares each conversation and its preferences in Redis. Optimistic commits prevent an older search from restoring a cleared session. With two independent Uvicorn processes alternating turns, both [rules](eval/results/replicas-rules.json) and [guarded LambdaMART](eval/results/replicas-ltr.json) passed all 84 scripted turns.

The API caches text vectors and shares concurrent encodings for identical prompts. On a local four-client workload with 60 distinct queries per 120 requests, throughput increased from **100.5 to 163.6 requests/s**. Median latency fell from 39.48 to 9.52 ms and p95 rose from 46.49 to 49.20 ms. The all-distinct workload showed little change. These measurements use a single API worker, two OpenMP threads, Redis, CLIP and rules. See the [latency report](eval/results/api-redis-omp2.md) and [deployment guide](docs/operations.md) for raw samples, the four-thread comparison and Prometheus monitoring.

## Retrieval baselines

The benchmark contains 697 catalog queries and 148 additional queries with photos absent from the index. Development and test queries target disjoint article types. All systems search the same catalog. The following results use local CLIP ViT-B/32 and metadata-derived labels.

| Held-out ranking task | Cases | Hybrid Hit@3 | Rules Hit@3 | Hybrid nDCG@5 | Rules nDCG@5 |
|---|---:|---:|---:|---:|---:|
| Text search | 100 | 75/100 | 98/100 | 0.5043 | 0.9542 |
| Find alternatives from a catalog image | 21 | 18/21 | 18/21 | 0.4804 | 0.4804 |
| Edit color or budget using a catalog image | 42 | 23/42 | 36/42 | 0.2177 | 0.6341 |
| Find alternatives from an out-of-index photo | 21 | 17/21 | 17/21 | 0.4273 | 0.4273 |
| Edit color using an out-of-index photo | 21 | 3/21 | 14/21 | 0.1096 | 0.6357 |

The rules pipeline adds filters and heuristics to hybrid retrieval. Filters alone reached **0.9576 nDCG@5** on text queries. Adding heuristics helped most on image edits. For the 42 catalog edits, the top three contained at least one relevant item in 36 cases. Every displayed item in the top three met all constraints in only 19 cases. These historical experiments and the LambdaMART training pipeline retain the original three-neighbor policy.

Known reference products are excluded from alternative search. Exact lookups and no-match checks have separate scores. Prices and inventory are simulated. The benchmark measures retrieval on controlled English queries, with no production traffic or conversion data.

See the [catalog test report](eval/results/local-test.md) and [out-of-index test report](eval/results/unseen-test.md) for baselines, paired changes, candidate coverage, latency and reproducibility information. The [original 18 queries](eval/queries.jsonl) remain a separate regression suite.

## Run the tests and lexical benchmark

Use Python 3.11+ from the repository root. This path needs only the checked-in catalog after dependency installation.

```bash
python3 -m venv .venv
source .venv/bin/activate
make install-core
make test
make eval
make eval-agent
make -j1 eval-planner eval-price-limits verify-inventory verify-agent-photos
make verify-ltr verify-category verify-clarification
make verify-personalization
make verify-bundles
make verify-api
```

`make eval` runs three lexical baselines on development queries. `make eval-agent` exercises 22 text dialogues, checks all 394 first-turn text rankings against direct retrieval and replays 296 two-turn edits. `make eval-planner` runs 36 more text dialogues. `make eval-price-limits` sends 60 requests through the chat API. `make verify-inventory verify-agent-photos` recomputes the current planner and photo reports from saved observations. `make verify-ltr` checks the held-out ranking report from saved predictions. `make verify-api` recomputes both service reports from 4,320 saved request timings. These commands require no CLIP weights, LightGBM installation, Kaggle images or API keys.

Run `make -j1 verify-inventory` to check the current study alone. CI runs `make verify-planner` to check it alongside the saved planner, generalization and transfer benchmarks. The optional `make verify-context` target needs [additional historical recordings](docs/model-policy.md#verification).

`make verify-bundles` runs the optimizers and HTTP dialogues again with saved category rankings, then checks the basket metrics. `make verify-category` checks the saved candidate pools, rankings, metrics and API responses using core dependencies. `make verify-clarification` refits the question policies from saved development observations and verifies the recorded decisions, report and chart. The [CI workflow](.github/workflows/retrieval.yml) also checks Redis transactions, native LightGBM training on a small fixture, the frontend, container images and Prometheus rules. For local testing with Redis, see [integration commands](docs/operations.md#measure-across-processes).

## Run the local app

Install Node.js 22.12+ and activate a Python 3.11+ virtual environment. Download [Fashion Product Images (Small)](https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-small) and extract one copy of the data into this layout.

```text
dataset/
├── styles.csv
└── images/
    ├── 1163.jpg
    └── ...
```

```bash
make install
make dev-local
```

The first run downloads CLIP weights and builds text and image indexes. Later runs reuse the cache under `backend/.artifacts/`. Open [the app](http://127.0.0.1:3000/) or [the API explorer](http://127.0.0.1:8000/docs). Use **Clear conversation and preferences** to reset the current session. Local mode uses catalog-based summaries.

With `redis-server` installed, `make dev-redis` starts the same demo with an isolated Redis session store. After training the learned ranker, use `make dev-redis-ltr`. Stopping either command discards the temporary sessions.

## Train and run the learned ranker

After the full installation and dataset setup, run these commands from the repository root.

```bash
make install-ltr
make test-ltr
make train-ltr
make eval-ltr
make test-agent-stack
make eval-agent-local eval-agent-ltr
make eval-planner-local eval-agent-photos
make eval-category
make eval-clarification
make check-agent-search
make dev-ltr
```

`make dev-local` uses the rule-based ranker. `make dev-ltr` starts guarded LambdaMART. Use `make dev-ltr LTR_SERVING=ltr` for the raw ranker. Both profiles apply the photo policy after ranking. Set `VISUAL_CATEGORY_POLICY=legacy` to use the earlier behavior. See [training and evaluation](docs/learning-to-rank.md) for features, artifacts and failure cases.

The **planner** is configured separately. Run `make download-planner` once, `make test-policy` to exercise the pinned model, then `make dev-qwen` to serve Qwen with guarded LambdaMART. The other local launch commands select Qwen when the snapshot and bundled heads are present, unless a planner is explicitly set. Use `LOCAL_PLANNER=rules make dev-local` for the deterministic planner. See [the policy guide](docs/model-policy.md) and [recorded evaluation](eval/results/inventory/README.md).

With Redis installed, `make test-policy-redis` alternates two 14-turn Qwen conversations between independent API workers. They retain one exchange of raw dialogue. The [integration test](tests/test_context_topics.py) checks that the structured state restores earlier searches and decision criteria across workers. Run `make check-inventory-replicas` to [interleave the 734 requests, 12 long histories, 74 description probes and 48 price and availability scripts](docs/operations.md#measure-across-processes) and compare each response with the archived run.

Both profiles include the lightweight feedback heuristic by default. Once the base ranker is trained, run `make train-personalization eval-personalization` and `make dev-personalized` to serve the validation-selected model. To compare without CLIP preference vectors, use `PERSONALIZATION_POLICY=negative make dev-personalized`. The [separate order experiment](docs/personalization.md#historical-orders) uses `make download-retail eval-retail`.

## Run the multimodal benchmark

```bash
make eval-local eval-unseen
make eval-local eval-unseen EVAL_SPLIT=test
make eval-legacy
make eval-debug
```

The first two commands cover development and test respectively. They generate Markdown reports and JSON rows in `backend/.artifacts/eval/`. Use the [methodology](docs/results.md) to reproduce the tracked reports or run a custom comparison.

The bundled catalog is ready for evaluation. `make prepare-catalog` regenerates it using the default seed. `make prepare-catalog-small` and `make prepare-catalog-large` replace the catalog for experiments. Restore the default catalog before running the standard benchmark. If deliberately changing the labels, regenerate them with `make eval-data` and `python -m eval.build_unseen`, then review the differences.

## Optional configurations

- For OpenAI, copy [.env.example](.env.example) to `.env`, set `OPENAI_API_KEY` and `USE_MOCK_OPENAI=false`, then run `make dev`. After local training, `make dev-openai-ltr` combines native tool calling with the existing CLIP indexes and learned ranker. Embeddings, chat and image requests can incur charges. See the [API notes](backend/README.md) for data sent to the provider.
- For Docker Compose, provide the dataset above and run `make docker-up docker-smoke` or `make docker-monitor`. The [local deployment](docs/operations.md#run-the-demo) uses CLIP, Redis and Nginx without an API key. Stop it with `make docker-down`.
- Use `make build-local-indexes` for local CLIP or `make build-indexes` for the configured profile. The two profiles keep separate indexes. A forced `make rebuild-indexes` recomputes all embeddings for the configured profile.
