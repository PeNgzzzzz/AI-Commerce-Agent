# Tool planning and photo follow-ups

A multi-turn shopping request can fail before ranking starts. A declined budget change can disappear in translation, a reference can point to the wrong item, or the planner can compare products without being asked. This benchmark checks the actions and resulting conversation state through FastAPI.

## Model-led planning

The [current policy](model-policy.md) uses one local Qwen pass to plan each eligible shopping turn. Each study starts with empty sessions. To pass, a session must satisfy every required check at every turn, including intermediate tools, product identities, filters and choices.

### When does the second product name change the price?

The shopper might say “keep the glove budget separate from the wallet budget” or “give gloves the wallet budget.” The [price and stock model](../backend/stock_intent.py) predicts both the target list and which price applies. A [second model](../backend/card_scope.py) predicts the destination page and which items to act on. The [service, scorer and training data](../eval/results/inventory/protocol.json) were frozen before we wrote the [new conversations](../eval/inventory_tasks.jsonl). Each run gets one exchange of raw history, four saved category slots in addition to the active list, and its own earlier results. One wrong turn fails the whole conversation.

The [48 conversations](../eval/inventory_tasks.jsonl) match the earlier sample in languages, lengths and tool sequences for each length band. The wording checks cover 635,427 distinct prior requests. All 65 pairs of product types used for transfers are new in either order relative to 569 earlier pairs. The 215 returns include 60 with a filter change and 17 after at least ten intervening requests. One return also transfers a budget.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Budget transfers | Returns after 10+ requests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Local rules | 0/48 | 0/16 | 0/16 | 0/16 | 197/734 | 0/65 | 0/17 |
| Clauses | 22/48 | 11/16 | 8/16 | 3/16 | 647/734 | 54/65 | 17/17 |
| Evidence | 20/48 | 11/16 | 7/16 | 2/16 | 638/734 | 54/65 | 17/17 |
| Current service with previous weights | 20/48 | 11/16 | 7/16 | 2/16 | 638/734 | 54/65 | 17/17 |
| Add price and stock predictions | 21/48 | 11/16 | 8/16 | 2/16 | 644/734 | 55/65 | 17/17 |
| Full update | 23/48 | 11/16 | 9/16 | 3/16 | 648/734 | 55/65 | 17/17 |

Relative to Evidence, three more conversations passed and none regressed (two-sided sign test, `p = 0.25`). In `ski-chalet` the agent correctly drops the glove stock requirement for jeggings while borrowing the glove budget, which changes the products on the second page. In `minimal-suitcase` and `family-outing` it follows the requested order of the cards. Both services ultimately chose the same items in those two conversations. The gain over Clauses is one conversation and one turn. The current service with the previous weights passed 20 conversations. Adding only the budget and availability model raised that total to 21. The page model brought it to 23.

On transfers, the recipient category alone was correct **60/65** times, down from **61/65**. The full request passed **55/65** times, up from **54/65**. Returns with an edited filter improved from **57/60** to **59/60**. On the earlier sample used for development, the same planner scored **48/48** complete conversations. Its results are excluded from the new score.

In the [controlled replay](../eval/results/inventory/decisions.md), we copied the same history for each decision. Masking just the request for Qwen left the original message and saved filters available to the executor. Correct returns fell from **200/215** to **51/215** and transfers from **55/65** to **0/65**. With the actual message but no inactive category names or preferences in the model input, 192 returns passed. Replacing both new classifiers with the previous checkpoint on these fixed histories also gave 200 correct returns. The three additional successes on returns appeared only in the full run, where earlier decisions can change the saved state.

In the [12 groups of four conversations](../eval/inventory_source.jsonl), the target was correct on 44/48 for both services. At the edit, correct price and availability together rose from 28/48 to 34/48. Both return turns passed in 26/48, up from 23/48. Complete conversations increased from 21/48 to 24/48. Only 3/12 sets passed all four variants, up from two. Six of 240 replies still showed products above the requested limit, all in requests that borrowed the active amount or reopened that saved result. The [catalog audit](../eval/results/inventory/README.md#what-did-the-shopper-actually-see) also found 37 main replies with a different active limit, up from 35. No main reply displayed a product above the requested amount. Four included unavailable items when the shopper required stock.

Each Qwen version handled the 17 returns after ten or more intervening turns. In the long scripts, the full update passed 369 of 424 turns and only three entire conversations. For example, in `winter-ball` the shopper asks for cufflinks “just those with inventory”. The search preserved the price but missed the stock restriction. Continuing with an incorrect filter can fail later turns even if the agent recalls exactly what it saved.

On the [paired 64-turn scripts](../eval/inventory_pairs.jsonl) correct turns rose from 642 to 660 out of 768, but neither version passed a complete script. Both passed the last three turns in 8/12 scripts. In two of three budget pairs, both endings passed. The same held for two of three priority pairs.

The [memory trace](../eval/results/inventory/histories.md) distinguishes an incorrect starting record from a lost one. All 12 records were correct when first stored. Eight retained the amended budget and both choice criteria at every one of the 58 checks and then passed all three ending turns. The initial list disappeared from saved searches before the transfer in the other four histories.

| Product descriptions | Complete, previous → full |
| --- | --- |
| [One request per product type](../eval/inventory_uses.jsonl) | 70/74 → 70/74 |
| [Same description after another category and before a return](../eval/inventory_context.jsonl) | 69/74 → 69/74 |
| [Switch with a price restriction](../eval/inventory_priced.jsonl) | 68/74 → 69/74 |
| [Stay on the original list](../eval/inventory_stay.jsonl) | 22/24 → 23/24 |

Evidence and the current model predicted the intended type for 70/74 descriptions. Both models confused a request for a necklace with a bracelet, identified kurtis as kurtas and classified two kinds of shorts as capri pants. When the request included a price, the revised service passed one additional conversation using the earlier checkpoint. The page model recovered one additional continuation. The continuation set produced no false category switches for either version.

The [main report](../eval/results/inventory/README.md) also lists first failures and paired wins and losses. Every category occurs in earlier training for product descriptions, and Qwen may have seen the vocabulary during pretraining. Novelty covers these instructions, category combinations and session histories within the fixed catalog. The description probes share text. The price and long-history variants deliberately share context. Their scores have separate denominators. None enter the 48-conversation total.

Run `make -j1 verify-inventory` to rescore the archived service and controls. Run `.venv/bin/python -m eval.inventory --inspect ski-chalet` for one conversation. Add `--version evidence` for the preceding service or `--version old-weights` to use that checkpoint under the current service.

### Who owns the budget after the shopper switches categories?

In the [instruction and category study](../eval/results/evidence/README.md), each service received the [same 48 new scripts](../eval/evidence_tasks.jsonl) with 734 requests across 74 product categories. A session kept one raw exchange and up to four inactive categories. We froze the [service, training inputs and scorer](../eval/results/evidence/protocol.json) before writing the scripts. Wording checks covered 575,987 earlier inputs, including generated training requests. The 65 named budget transfers use different category pairs, with no pair found in either order in previous dialogue samples. The catalog and base model are shared across experiments. We compare the versions on this batch. The preceding batch has the same distribution of languages and lengths, counts by broad action, and stock-filter counts within each length band. No complete tool sequence repeats from that batch. This batch has 216 returns instead of 200 and 218 strict upper bounds instead of 194 among searches and edits. For the comparison below we replayed every service on the current batch.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Budget transfers | Returns after 10+ requests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Local rules | 0/48 | 0/16 | 0/16 | 0/16 | 200/734 | 0/65 | 0/17 |
| Conditions | 18/48 | 8/16 | 7/16 | 3/16 | 649/734 | 50/65 | 15/17 |
| Clauses | 22/48 | 8/16 | 7/16 | 7/16 | 643/734 | 47/65 | 15/17 |
| Current code with previous weights | 23/48 | 8/16 | 7/16 | 8/16 | 648/734 | 48/65 | 15/17 |
| Add instruction predictions | 22/48 | 8/16 | 7/16 | 7/16 | 646/734 | 48/65 | 15/17 |
| Full update | 22/48 | 8/16 | 7/16 | 7/16 | 646/734 | 48/65 | 15/17 |

The update traded two complete gains for two losses against Clauses. It passed three more turns. The same update passed 45/48 on the preceding scripts used during development. Keeping the old weights on the new service passed 23/48 on the fresh sample. The instruction model changed eight first decisions, gaining one and losing four at that point. The product classifier changed no decisions on these named requests. The [results](../eval/results/evidence/README.md) show little evidence of better whole conversations in this comparison.

The [controlled replay](../eval/results/evidence/decisions.md) restarted each decision with the same conversation and profile. The service passed 193/216 returns. Hiding the message from Qwen reduced that to 49/216, hiding inactive topics gave 188/216, and using the local planner gave 50/216. For budget transfers the respective scores were 48/65, 0/65, 48/65 and 0/65. Disabling just the two new predictions left both scores unchanged. Among 194 returns with exact saved filters, nine still failed. The stored first and latest criteria were both correct for 100/110 returns with a prior choice. Qwen handled 730 main requests. Four intercepted requests all failed, including a shopping question mistaken for a preference update.

Across the twelve 64-turn scripts, both versions passed 692/768 turns and neither passed a whole script. The number of correct three-step endings went from 4/12 to 6/12. On three of the six paired histories both endings passed. The revised filters and both criteria were correct at turn 5 in all twelve scripts, and in ten at every checkpoint through turn 62. Four of those ten still missed part of the ending.

When the shopper described a product without naming its category, standalone success rose from 66/74 to 69/74. Across five turns that included a detour and a return, success rose from 64/74 to 67/74. With an explicit limit it rose from 63/74 to 67/74. All 24 requests to continue on the same list passed for both services.

On the [price and stock contrasts](../eval/evidence_source.jsonl), 21/48 scripts passed, up from 18/48. The complete service resolved the target for 44, its price for 30 and its availability for 38. All four variants passed in two of twelve families. The service displayed products above the requested cap on 12/240 replies, up from 10/240. The main sample had zero such replies. A transfer can pick a valid amount from the wrong search.

These panels answer separate questions. All 74 categories occur in supervision. The [independent requests](../eval/evidence_uses.jsonl) use new wording, while the [five-turn scripts](../eval/evidence_context.jsonl) and [requests with a price](../eval/evidence_priced.jsonl) reuse those same descriptions. The [follow-ups](../eval/evidence_stay.jsonl) check whether the agent mistakenly opens a different category. The [state audit](../eval/results/evidence/histories.md) compares the saved category, price, availability and two selection criteria at 58 checkpoints per script. Each of the six [paired histories](../eval/evidence_pairs.jsonl) has two variants with the same ending. These panels overlap, so each has its own denominator. The complete-session score excludes the 64-turn probes and the development replay.

Use `make -j1 verify-evidence` to check the [saved conversations](../eval/evidence_tasks.jsonl), probes and [controlled replay](../eval/results/evidence/decisions.md). Run `python -m eval.evidence --inspect supper-auction` to examine one conversation, then add `--version clauses`, `--version old-weights` or `--version instruction-only` to compare decisions.

### Can an unnamed request change the category while preserving earlier searches?

In the [clauses study](../eval/results/clauses/README.md), each service received the same 48 scripts, totalling 734 requests across 74 product categories. A session kept one raw exchange and up to four inactive categories. We froze the [service, training inputs and scorer](../eval/results/clauses/protocol.json) before writing the scripts. Wording checks covered 552,742 earlier inputs, including generated training requests. The 65 named budget transfers use different category pairs, with no pair found in either order in previous dialogue samples. The catalog and base model are shared across experiments. These hand-written scripts measure within-catalog transfer.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Budget transfers | Returns after 10+ requests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Local rules | 0/48 | 0/16 | 0/16 | 0/16 | 185/734 | 0/65 | 0/21 |
| Discourse | 14/48 | 8/16 | 5/16 | 1/16 | 629/734 | 60/65 | 20/21 |
| Conditions | 18/48 | 9/16 | 6/16 | 3/16 | 647/734 | 60/65 | 21/21 |
| Current service with conditions weights | 18/48 | 9/16 | 6/16 | 3/16 | 650/734 | 60/65 | 21/21 |
| Current service without attribute predictions | 19/48 | 9/16 | 8/16 | 2/16 | 651/734 | 58/65 | 21/21 |
| Full update | 19/48 | 9/16 | 8/16 | 2/16 | 651/734 | 58/65 | 21/21 |

Complete conversations went from 18/48 to 19/48. Three improved and two regressed (paired sign test, p = 1). On turn 8 of `morning-duty`, the agent restored both the $88 sweater limit and the stock requirement. On turn 13 of `bike-post`, it kept the right $71 maximum on phone pouches but retained a stock filter the shopper had removed. The longest band fell from three complete conversations to two. Two responses showed products outside the requested price interval, down from four.

In the [controlled replay](../eval/results/clauses/decisions.md), hiding the shopper’s message from the model reduced correct budget transfers from 58/65 to 0/65 and returns from 181/200 to 38/200. Hiding saved topics from the model alone left the executor’s stored data available. It passed 179 returns. Before 189 returns the service already had the intended filters in storage. On 11 of those requests the reply still failed. A correct saved record leaves a separate decision about which fields to use.

None of the 12 histories of 64 turns passed end to end. Correct turns fell from 570 to 560 out of 768. In both versions four histories passed all three final requests, covering two of six pairs. On the prior 48 development conversations the new service passed 47. That result did not carry over to the new batch.

The attribute classifier changed no main conversation. Adding it to the same service increased correct standalone descriptions from 64 to 65, complete five-turn conversations from 62 to 64, and successful priced descriptions from 55 to 59 out of 74. All 24 stay-on-page checks passed with or without it.

On the [independent price and stock changes](../eval/clauses_source.jsonl), completed scripts fell from 32/48 to 30/48. Both versions applied the right price on 43 third turns. The stock decision fell from 37/48 to 34/48. These errors motivated separating price ownership from permission to change the inventory filter.

These panels answer separate questions. All 74 categories occur in supervision. The [independent requests](../eval/clauses_uses.jsonl) use new wording, while the [five-turn scripts](../eval/clauses_context.jsonl) and [requests with a price](../eval/clauses_priced.jsonl) reuse those same descriptions. The [follow-ups](../eval/clauses_stay.jsonl) check whether the agent mistakenly opens a different category. Each of the six [paired histories](../eval/clauses_pairs.jsonl) has two variants with the same ending. Counts across these panels are correlated and are never pooled.

Use `make -j1 verify-clauses` to check the [saved conversations](../eval/clauses_tasks.jsonl), probes and [controlled replay](../eval/results/clauses/decisions.md). Run `python -m eval.clauses --inspect morning-duty` to examine one conversation, then add `--version conditions`, `--version old-weights` or `--version without-attributes` to compare decisions.

### Can the shopper keep one price and change availability?

In the [conditions study](../eval/results/conditions/README.md), each service received the same 48 scripts, totalling 734 requests across 74 product categories. A session kept one raw exchange and up to four inactive categories. We froze the [service, training inputs and scorer](../eval/results/conditions/protocol.json) before writing the scripts. Wording checks covered 509,273 earlier inputs, including generated training requests. The 65 named budget transfers use different category pairs, with no pair found in either order in previous dialogue samples. The catalog and base model are shared across experiments. These hand-written scripts measure within-catalog transfer.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Budget transfers | Returns after 10+ requests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Local rules | 0/48 | 0/16 | 0/16 | 0/16 | 163/734 | 0/65 | 3/21 |
| References | 6/48 | 6/16 | 0/16 | 0/16 | 508/734 | 45/65 | 15/21 |
| Pointers | 18/48 | 11/16 | 7/16 | 0/16 | 590/734 | 50/65 | 18/21 |
| Discourse | 19/48 | 12/16 | 7/16 | 0/16 | 616/734 | 53/65 | 19/21 |
| Current service with discourse weights | 20/48 | 12/16 | 7/16 | 1/16 | 620/734 | 54/65 | 19/21 |
| Current service without page and time predictions | 20/48 | 12/16 | 7/16 | 1/16 | 622/734 | 54/65 | 19/21 |
| Full update | 21/48 | 12/16 | 8/16 | 1/16 | 623/734 | 54/65 | 19/21 |

Complete sessions increased from 19 to 21 (39.6% to 43.8%). Both changes favored the update. With just two changes, the two-sided exact paired test gives p = 0.50. In [club-regatta](../eval/conditions_tasks.jsonl), distinguishing a forthcoming page from the visible one let the agent open the correct tracksuit. The improvement in `arts-open-day` came from letting a reference to an earlier choice reach the planner. It already worked with the older weights. Qwen ran on 731 of 734 requests with no fallback. Two clarifications and a read-only response bypassed the model. On the main sample the update displayed no products outside the specified price interval, down from two affected turns.

The [fixed-history replay](../eval/results/conditions/decisions.md) isolates a single decision from the consequences of earlier mistakes. The full service passed 54 of 65 transfers and 167 of 195 returns. With the message hidden from Qwen, those counts fell to 0 and 40. The executor still saw the words and the stored searches. Hiding only inactive categories from the model reduced successful returns to 156. For 74 returns after a fully correct prefix, all 74 saved records had the expected filters and 66 requests passed. Eight failures therefore occurred despite correct saved filters.

The [64-turn histories](../eval/conditions_pairs.jsonl) exposed a setback. Both services missed at least one turn in every script. The update passed 670 of 768 turns, up from 666, but only 8 of 12 three-turn endings passed, down from 10. A successful return after a distraction is insufficient to establish that the earlier decision survived. Two over-budget recommendations followed the same failed price change in the two variants of `writers-residence`.

When shoppers described a product by its use, 66 of 74 standalone requests passed for both services. After an unrelated search, 59 of 74 full dialogues passed for each. With a new price added to the description, 58 of 74 passed, up from 54. Both services kept the original category on all 24 control dialogues.

The [price and stock experiment](../eval/conditions_source.jsonl) varied the source of the limit and the availability requirement independently in 12 groups of four. Complete scripts rose from 22 to 28 of 48. On the intervention turn, 48 targets, 46 prices and 34 inventory settings were correct. Both fields were right together in 32 cases. Only four groups passed in all four variants.

These panels answer separate questions. All 74 categories occur in supervision. The [independent requests](../eval/conditions_uses.jsonl) use new wording, while the [five-turn scripts](../eval/conditions_context.jsonl) and [requests with a price](../eval/conditions_priced.jsonl) reuse those same descriptions. The [follow-ups](../eval/conditions_stay.jsonl) check whether the agent mistakenly opens a different category. Each of the six [paired histories](../eval/conditions_pairs.jsonl) has two variants with the same ending. Counts across these panels are correlated and are never pooled.

Use `make -j1 verify-conditions` to check the [saved conversations](../eval/conditions_tasks.jsonl), probes and [controlled replay](../eval/results/conditions/decisions.md). Run `python -m eval.conditions --inspect club-regatta` to examine one conversation, then add `--version discourse`, `--version old-weights` or `--version without-timing` to compare decisions.

### Can the shopper change categories by describing a use and still return to an earlier choice?

In the [discourse study](../eval/results/discourse/README.md), each service received the same 48 scripts, totalling 734 requests across 74 product categories. A session kept one raw exchange and up to four inactive categories. We froze the [service, training inputs and scorer](../eval/results/discourse/protocol.json) before writing the scripts. Wording checks covered 433,684 earlier inputs, including generated training requests. The 61 named budget transfers use different category pairs, with no pair found in either order in previous dialogue samples. The catalog and base model are shared across experiments. These hand-written scripts measure within-catalog transfer.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Budget transfers | Returns after 10+ requests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Local rules | 0/48 | 0/16 | 0/16 | 0/16 | 184/734 | 0/61 | 1/37 |
| References | 9/48 | 6/16 | 2/16 | 1/16 | 547/734 | 43/61 | 23/37 |
| Itineraries | 14/48 | 10/16 | 3/16 | 1/16 | 576/734 | 46/61 | 25/37 |
| Pointers | 24/48 | 14/16 | 7/16 | 3/16 | 649/734 | 54/61 | 31/37 |
| Current service with pointers weights | 26/48 | 14/16 | 8/16 | 4/16 | 663/734 | 55/61 | 31/37 |
| Full update | 28/48 | 14/16 | 9/16 | 5/16 | 666/734 | 53/61 | 31/37 |

The update gained six complete conversations and lost two against pointers (two-sided sign test p = 0.289). Against the same code with the earlier weights it gained five and lost three. Correct returns rose from 160/186 to 165/186, but named transfers fell from 54/61 to 53/61. There were 731 Qwen passes in 734 requests, no fallback and no reply with a product outside the requested price bounds in the main test.

In the [single-decision replays](../eval/results/discourse/decisions.md) every repeat matched its original response. Hiding the current message from Qwen reduced correct budget transfers to 0/61 and correct returns to 21/186. Hiding the saved topics from the model alone reduced returns to 155/186. Decisions still had access to the current page, and the executor could still read saved values. Of the 186 returns, 173 had exactly the expected saved filters before the request, including 13 failed returns. The original and most recent choice criteria were both present and correct in 98/101 applicable histories.

On the twelve 64-turn histories the update passed 602/768 turns, up from 553/768 for pointers. It passed all three final requests in 8/12 histories, up from 7/12. None of the histories passed every turn. Both variants of four of the six pairs ended correctly. Products exceeded the intended budget in 27 replies, up from 24. One mistaken edit can affect many later replies.

On the shared catalog, 67/74 descriptions passed alone and 65/74 passed the full five-turn sequence after a different search, compared with 63 and 0 for pointers. Six responses to the description still carried an earlier filter. With a new maximum in the same request, 62/74 passed after the detour. Of 24 requests that should continue the original search, 22 passed. Neither release switched categories on these controls.

These panels answer separate questions. All 74 categories occur in supervision. The [independent requests](../eval/discourse_uses.jsonl) use new wording, while the [five-turn scripts](../eval/discourse_context.jsonl) and [requests with a price](../eval/discourse_priced.jsonl) reuse those same descriptions. The [follow-ups](../eval/discourse_stay.jsonl) check whether the agent mistakenly opens a different category. Each of the six [paired histories](../eval/discourse_pairs.jsonl) has two variants with the same ending. Counts across these panels are correlated and are never pooled.

Use `make -j1 verify-discourse` to check the [saved conversations](../eval/discourse_tasks.jsonl), probes and [controlled replay](../eval/results/discourse/decisions.md). Run `python -m eval.discourse --inspect team-retreat` to examine one conversation, then add `--version pointers` or `--version old-weights` to compare decisions.

### Can a long conversation preserve both the price source and the choice criterion?

In the [new study](../eval/results/pointers/README.md), each service received the same 48 scripts, totalling 734 requests across 74 product categories. A session kept one raw exchange and up to four inactive categories. We froze the [model and scorer](../eval/results/pointers/protocol.json) before writing the scripts. Wording checks covered 392,457 earlier inputs, including generated training requests. The 47 named budget transfers use different category pairs, with no pair found in either order in previous dialogue samples. The catalog and base model are shared across experiments. These hand-written scripts measure within-catalog transfer.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Budget transfers | Returns after 10+ requests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Local rules | 0/48 | 0/16 | 0/16 | 0/16 | 193/734 | 0/47 | 0/40 |
| References | 11/48 | 4/16 | 5/16 | 2/16 | 547/734 | 28/47 | 24/40 |
| Itineraries | 15/48 | 7/16 | 6/16 | 2/16 | 569/734 | 29/47 | 24/40 |
| Update without the two added classifiers | 15/48 | 7/16 | 6/16 | 2/16 | 570/734 | 29/47 | 24/40 |
| Full update | 22/48 | 10/16 | 10/16 | 2/16 | 613/734 | 33/47 | 27/40 |

Against itineraries, eight conversations changed from incomplete to complete and one went the other way (two-sided paired sign test, p = 0.039). Both completed just 2 of the 16 longest scripts. Both versions made one Qwen forward pass per request without fallback. Products exceeded the requested price interval on two turns for pointers and one for itineraries.

The [replay](../eval/results/pointers/decisions.md) shows why a return can still fail with correct memory. The stored filters matched on 182 of 198 returns, including 20 failed turns. The original and most recent criteria both matched on 93 of 116 returns to a category with an earlier choice. Restoring the same state each time, the full model passed 162 returns, the version without the two extra classifiers passed 157, and hiding the message from Qwen left just three. The local planner also passed three.

In a separate set of six paired histories, the shopper changes an early price or selection criterion and revisits that search after 58 intervening requests. All three closing requests passed in both histories of five pairs for pointers, compared with three for itineraries. Neither version completed a full 64-turn history. The older, repetitive [depth probes](../eval/results/depth/README.md) informed training decisions and are scored separately.

On 74 independent descriptions without a literal product name, the model proposed the intended type 65 times and passed all checks 64 times. The corresponding counts were 45 and 44 for itineraries. Each type has one question, so single-category accuracy cannot be estimated reliably.

Use `make -j1 verify-pointers` to check the [conversations](../eval/pointer_tasks.jsonl), [matched histories](../eval/pointer_pairs.jsonl), [product descriptions](../eval/purpose_tasks.jsonl) and recorded interventions. Run `python -m eval.pointers --inspect train-platform` to examine the tools and product choices for one conversation. Add `--version itineraries` or `--version without-grounding` to compare decisions.

### Can the agent switch category and still understand the next card request?

The [itineraries study](../eval/results/itineraries/README.md) sealed 48 new conversations after freezing the model and scoring code. They contained 734 distinct requests across 74 catalog categories, including 45 transfers between pairs of categories that had never appeared together in the previous conversation samples. Each service saw only its own earlier responses, with one exchange of raw history. The remaining context came from saved searches, current cards and decision criteria.

| Service | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Budget transfers | Returns after 10+ requests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| References | 3/48 | 3/16 | 0/16 | 0/16 | 508/734 | 30/45 | 32/42 |
| Literal parsing and memory changes | 7/48 | 7/16 | 0/16 | 0/16 | 522/734 | 30/45 | 33/42 |
| Itineraries | 11/48 | 10/16 | 1/16 | 0/16 | 544/734 | 30/45 | 33/42 |
| Itineraries without the earlier direction classifier | 11/48 | 10/16 | 1/16 | 0/16 | 546/734 | 31/45 | 33/42 |

The update gained eight conversations and lost none against references. Seven gains came from short conversations. The agent correctly handled 49 of 74 compound requests and 123 of 167 returns, with 731 Qwen forwards, one rejected proposal and no products outside the requested price interval. The weak result on long conversations persisted even though many individual returns succeeded. Keeping an exact filter record still left the agent with two decisions. It had to identify the right donor and interpret the next request on the retrieved page.

In the [same-history experiment](../eval/results/itineraries/decisions.md), removing the new request classifier reduced correct returns from 123 to 119. Hiding the saved topics from the model gave 112. Masking the text at the Qwen encoder gave 19, and a separate rules-only planner got 21. Both masking controls kept the literal request and the session store available to the executor. The [state audit](../eval/results/itineraries/memory.md) found the exact saved filters before 146 of 167 returns. Of those, 24 still failed on execution. The [recorder](../scripts/record_itinerary_memory.py) checks that the rejected request left the stored conversation unchanged. The [paired study](../eval/results/depth/README.md) varies one early budget or preference at a time, then repeats each history at 10 and 64 turns. The variants reuse requests and are reported separately. Both earlier services failed all 24 long variants. In 346 of the 348 replies that exceeded the intended budget, the stored filters also lacked a category. The first failure in several Chinese and mixed histories came when normalization reduced a named return to a new-search prefix and cleared the session before planning.

Use `make -j1 verify-itineraries verify-depth` to check the archives. Run `python -m eval.journeys --itineraries --inspect tide-pool` for a search where “cap” could refer to a product or a price ceiling.

### Does recognizing the two categories help with the whole conversation?

The [page reference study](../eval/results/references/README.md) tested [48 new conversations](../eval/reference_tasks.jsonl) with 728 requests. The [protocol](../eval/results/references/protocol.json) records the freeze before authoring, the sample seal before inference and the hashes for all seven versions. The scripts use 74 product types. No category sequence repeats across these scripts or matches one of the previous 180. Duplicate checks covered 315,522 earlier messages with the same masking as the saved filter study below.

| Measure | Previous service | With reference handling |
|---|---|---|
| Complete conversations | 12/48 | 12/48 |
| Complete conversations with 23–31 turns | 2/16 | 2/16 |
| Correct turns | 620/728 | 624/728 |
| Correct returns | 132/161 | 135/161 |
| Changed filters on return | 42/56 | 44/56 |
| At least ten requests away | 39/45 | 39/45 |
| Correct target on a named budget transfer | 40/41 | 41/41 |
| Entire named transfer request correct | 37/41 | 38/41 |
| Replies with a product over budget | 4 | 4 |

Both services completed exactly the same conversations. The [previous 48 scripts](../eval/results/references/README.md#development-replay) had helped shape this model. It completed 41 there, up from 25. That improvement did not carry over to the fresh sample. In the 53 returns preceded by identical successful exchanges, both policies passed the same 46 requests.

In the [snapshot audit](../eval/results/references/memory.md), the updated service stored the requested filters before 154 of 161 returns and still missed 20 of those 154. The [decision probe](../eval/results/references/decisions.md) reproduced 135 correct returns using the saved histories. Hiding topics from the planner reduced that to 127. Hiding the message from Qwen or invoking the rules policy directly gave 27 each. These are interventions on the same requests. The executor still had the original text and session state.

Run `make -j1 verify-references` for offline scoring, `make -j1 eval-references` for a new replay and `make -j1 check-reference-decisions check-reference-memory` for the two diagnostics.

### Can a shopper revise an earlier search?

The [saved filter study](../eval/results/renewals/README.md) covers 48 new conversations with 698 requests. We fixed the [five policies, scorer and sampling checks](../eval/results/renewals/protocol.json) before writing the [scripts](../eval/renewal_tasks.jsonl). Each length group has six English, six Chinese and four bilingual conversations. In 38 conversations, the shopper changes filters when returning to a category. The other ten include returns with the same filters.

The scripts use all 74 product types in the existing catalog. We found no repeated category sequence within this set or across the 132 scripts in the four preceding samples. No request repeated another in this sample or one of 304,008 earlier project inputs, even after replacing product types, brands, colors and numbers with placeholders. Similar intents may recur. We did not measure transfer to a new catalog, live traffic or the model’s pretraining data.

| Version on these scripts | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Over budget |
|---|---:|---:|---:|---:|---:|---:|
| Before saved searches | 0/48 | 0/16 | 0/16 | 0/16 | 275/698 | 33 |
| Early category memory | 16/48 | 9/16 | 7/16 | 0/16 | 538/698 | 7 |
| Previous policy | 17/48 | 10/16 | 7/16 | 0/16 | 557/698 | 7 |
| New parser with previous policy | 20/48 | 12/16 | 8/16 | 0/16 | 575/698 | 4 |
| New parser and policy | 25/48 | 13/16 | 11/16 | 1/16 | 594/698 | 3 |

The parser update adds three complete conversations. The [decoder and transition classifier](model-policy.md) add five more. Both steps preserve every previously successful conversation. Individual turns can still regress. Relative to the previous policy, 40 turns improved and three regressed, all three in long conversations. In `quilting-week` an ambiguous category name caused a switch when the shopper wanted to turn the page. The next choice then used the wrong list. In `art-student` a later request failed to recover the saved price. The previous and current services both made 698 Qwen calls with zero planner fallbacks. In a separate development replay on the earlier 48 scripts, the same update moved completion from 24 to 37. We keep the development score separate because errors on those scripts informed these changes.

| Turn check | Previous policy | Parser update only | Full update |
|---|---:|---:|---:|
| Complete a switch to a new category | 100/108 | 100/108 | 100/108 |
| Search the correct category on return | 161/191 | 173/191 | 174/191 |
| Restore the requested filters, including edits | 136/191 | 144/191 | 155/191 |
| Pass every check on the return | 134/191 | 142/191 | 153/191 |
| Pass a return with changed filters | 31/48 | 33/48 | 37/48 |
| Pass a return on turn 21 or later | 31/52 | 33/52 | 34/52 |

In 64 returns the previous and current versions had identical recorded plans, observations and products up to that point and passed all earlier checks. The previous policy got 50 right and the new one got 60 right. Only two of these matched returns came after turn 20. This leaves considerable uncertainty about how well the improvement carries over to long sessions.

In a [controlled replay](../eval/results/renewals/decisions.md) of all 191 returns we copied the actual history before each decision. Hiding the inactive categories and their criteria from Qwen reduced the number of successful returns from 153 to 138. Hiding the latest message from the encoder reduced it to seven. The rule planner alone also got seven right. Each repeat starts from the same state, so these counts measure the immediate decision.

We then read the [saved searches](../eval/results/renewals/memory.md) immediately before each return with the transcript limited to one exchange. The previous version had the intended prior filters in 167 of 191 cases and failed 36 of those turns. The new version had them in 173 cases and failed 22 of those turns. In 89 returns the new service had passed every previous turn. All 89 had the right filters in storage and eight still failed. These records tell us whether the filters were available. A correct record cannot guarantee the right choice of search, edits or follow-up actions.

Of 16 long conversations, 12 first failed within the first 20 turns. Four failed on a comparison, four on a search, three on a page change and one on a refinement. Another three first failed on turns 21–22. The three replies over budget came in two conversations after earlier errors. In `night-shift` a price edit failed on turn 8 and the agent used the old $73 cap instead of $62 on turns 20 and 21. In `quilting-week` the agent returned to stockings without the $56 limit and showed a $76 item.

Use `make verify-renewals` to regrade the archived services and the two diagnostic replays without loading the model. Use `make -j1 eval-renewals REPORT_DIR=backend/.artifacts/run-1` for fresh inference with a local model and ranker. The [operations guide](operations.md) explains how to replay the same conversations across two API processes.

### Which filters survive a return?

We fixed the [three services and scorer](../eval/results/journeys/protocol.json) before writing [48 new conversations](../eval/journey_tasks.jsonl). Each length group has six in English, six in Chinese and four that switch languages. All scripts start from an empty session and switch categories at least twice. The sample covers the 74 product types in the local catalog. We screened all 726 requests against 296,966 earlier project inputs for exact matches and for matches after masking product types, brands, colors and numbers. This tests new wording and histories. The product types are familiar, similar meanings can recur and Qwen pretraining may overlap.

| Policy on the same scripts | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Replies over budget |
|---|---:|---:|---:|---:|---:|---:|
| Before saved searches | 0/48 | 0/16 | 0/16 | 0/16 | 334/726 | 28 |
| Previous search and page model | 18/48 | 11/16 | 7/16 | 0/16 | 602/726 | 10 |
| Revised search and page model | 24/48 | 11/16 | 10/16 | 3/16 | 614/726 | 10 |

The [journeys policy](../eval/results/journeys/README.md) and its immediate predecessor use the same parser, tools, state store, ranker and base Qwen weights. The new model saw 6,634 more examples distinguishing complete returns from transfers, price edits and references to an already displayed page. Both versions made 726 Qwen calls with zero planner fallbacks. Six more conversations passed in full and none of the previously successful ones failed. English improved from 7/18 to 10/18, Chinese from 8/18 to 11/18 and bilingual conversations stayed at 3/12.

| Task | Previous | Revised |
|---|---:|---:|
| Switch to a new category, all turn checks | 125/128 | 125/128 |
| Find the correct category on return | 150/173 | 150/173 |
| Recover the exact requested filters on return | 121/173 | 128/173 |
| Complete a return with unchanged filters | 103/139 | 111/139 |
| Complete a return with changes | 17/34 | 16/34 |
| Complete any return | 120/173 | 127/173 |
| Complete a return on turn 21 or later | 31/52 | 32/52 |

Returns with unchanged filters account for the improvement. At the first error in 14 of the 24 failed conversations, the shopper was returning to an earlier category. Nine of the ten replies that displayed an item outside the requested price range followed a previous mistake. The service continued from its own state throughout. A correct late turn can follow an earlier error. Three requests referred to searches outside the four saved slots. Two correctly triggered clarification. These three requests count toward conversation completion and are excluded from the 173 returns that called for a search. [Per-session results](../eval/results/journeys/README.md)

The preceding 36 conversations became a [development replay](../eval/results/journeys/README.md#development-replay). Completion went from 19 to 23 on that replay with the same [label correction](../eval/results/navigation/audit.md) on both sides. Its scores stay separate from the 48 new scripts.

#### Do the decisions depend on Qwen?

A [supplemental experiment](../scripts/check_journey_decisions.py) repeats each of the 173 category returns from the same preceding conversation and ranking profile. The live service retains one raw exchange. The unmodified run reproduced all 726 recorded responses and the repeated returns matched individually. Each intervention changes one request, then discards the resulting state. These are matched turns within the same 48 scripts. They do not form additional test conversations.

| Intervention on the return | Correct returns | From turn 21 onward | Tool sequences changed |
|---|---:|---:|---:|
| Repeat the unmodified request | 127/173 | 32/52 | 0 |
| Hide saved categories and their criteria from the model only | 126/173 | 29/52 | 6 |
| Hide the request text from the Qwen encoder only | 1/173 | 0/52 | 56 |
| Use the local rules planner | 1/173 | 0/52 | 33 |

The encoder intervention leaves literal slots and the executor's view of the actual request intact. It changed all 173 proposed plans. Two plans can still run the same tool with different filters or references. Hiding saved topics from the model changed 19 plans, losing five correct answers and gaining four. The executor retained the saved filters throughout, so this last result measures how the model uses the extra input. It says little about how well the agent could do without stored searches. Run `./scripts/ltr-python.sh -m scripts.check_journey_decisions --previous` to repeat the experiment.

### Can shoppers return to a category after twenty turns?

All [36 independent conversations](../eval/navigation_tasks.jsonl) switched categories and later returned. Each length group included five English, five Chinese and two bilingual scripts. We fixed [five versions and the scoring procedure](../eval/results/navigation/protocol.json) before scripting. After drafting, we [added a sixth service](../eval/results/navigation/earlier/comparison.json) for historical context. It predates saved searches. Every request in this test came from a task that requires one or more returns. This design tests the missing capability directly and says little about general shopping traffic.

| Service on the same inputs | Complete | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Over budget |
|---|---|---|---|---|---|---|
| Before category memory | 1/36 | 1/12 | 0/12 | 0/12 | 309/534 | 14 |
| Budget source | 19/36 | 10/12 | 6/12 | 3/12 | 477/534 | 0 |
| Search and page | 18/36 | 10/12 | 5/12 | 3/12 | 478/534 | 0 |
| Budget source with the revised parser | 20/36 | 10/12 | 7/12 | 3/12 | 484/534 | 0 |
| Search and page with the revised parser | 19/36 | 10/12 | 6/12 | 3/12 | 485/534 | 0 |
| Require agreement before reinforcing a page advance | 19/36 | 10/12 | 6/12 | 3/12 | 485/534 | 0 |

The last two services produced the same scores. Each ran Qwen on all 534 requests with zero planner fallbacks. The new requirement on page advances resolved the two earlier regression tests, but these scripts showed no additional gain from that change. Only three of twelve long conversations passed. Long histories gave the agent more opportunities to make an error while paging, inspecting products and choosing between them.

Returning to a previous category succeeded on 77/91 requests, including 31/35 from turn 21 onward. The service found the intended category on 86/91 requests. Reapplying identical filters succeeded 61/69 times and returning with changed filters succeeded 16/22 times. It handled 93/94 changes to a new category correctly and asked for clarification in all four cases where the required search had expired. The service before category memory handled 6/91 returns, 2/35 late returns and 81/94 switches to a new category. The [inspection tool](../scripts/inspect_navigation.py) derives the expected history from each script regardless of earlier service failures. A late return can still succeed in a failed conversation.

**Scoring correction.** The [original report](../eval/results/navigation/README.md) counted 17/36. Four requests to compare and select had conflicting labels. `select` required the final selection to include the entire pair. `among` and the catalog check required a single winner. The [post-run audit](../eval/results/navigation/audit.md) applies the same correction to every archived response and checks that every other decision stays unchanged. Two conversations passed after regrading. The same problem affected two requests in the [24-script sample](../eval/results/detours/audit.md). [Negative tests](../tests/test_navigation_analysis.py) still reject a wrong winner, a missing comparison, swapped comparison positions or reordered cards. Later studies reject this label combination before inference.

The first run stopped when the client could not encode Chinese session IDs in an HTTP header. We changed only the IDs and started every service from an empty session. The [mapping](../eval/results/navigation/header/aliases.json) reverses the edit and reconstructs the original task file byte for byte. No conversation text or label changed during this repair.

Use `make verify-navigation` for the frozen and corrected grades. `python -m scripts.inspect_navigation --with-continuity` shows the original counts and the category breakdown. `python -m scripts.inspect_navigation --record-continuity backend/.artifacts/earlier-categories` reruns the additional baseline in a new directory.

### How much do saved searches help when the shopper changes categories?

The [search and page study](../eval/results/switches/README.md) tested 24 new category triples. Each of 192 histories led to ten different endings. The runner sent 5,760 requests per service, saving the actual state before it tried each ending. Ten paths can fail because of a single mistake in their shared history.

| On the same requests | Complete paths | 11 turns | 31 turns | Replies over budget |
|---|---|---|---|---|
| Earlier budget source service | 163/1,920 | 152/960 | 11/960 | 139/5,760 |
| Earlier models with the revised parser | 271/1,920 | 225/960 | 46/960 | 130/5,760 |
| Add the search and page classifier | 266/1,920 | 220/960 | 46/960 | 130/5,760 |
| Remove saved searches and related state for the last decision | 157/1,920 | 132/960 | 25/960 | 117/5,760 |
| Hide the last message only from Qwen | 0/1,920 | 0/960 | 0/960 | 334/5,760 |

The full service gained 123 paths and lost 20 against the earlier service. The paired difference was +5.4 percentage points, with a 95% interval of −0.1 to +11.8 after resampling the 24 groups. Holding the parser fixed, adding the classifier gained 15 paths and lost 20. A single instruction to compare two products was misread as a page change in two histories. This explains all 20 losses. The [subsequent regression test](../tests/test_switches.py) repeats both histories with the live model.

On the [180 paths with successful histories across versions](../eval/results/switches/decisions.md), 54 final requests named three categories and called for a search. The full service returned the right category 50 times, matched all filters 45 times and completed all 45 of those requests. The earlier service found the right category 48 times. Removing saved searches and related state for the final decision reduced the category count to 34. Removing this state reduced overall completion by 5.7 percentage points, with a 95% interval of 3.0 to 8.8.

All 174 paths that passed at 11 turns and failed at 31 failed before the last decision. Across the 96 long histories the service retained all four saved categories in the right order 63 times. Including the exact filters and the first and last selection criteria reduced that count to 32. The earlier service achieved 57 and 26 respectively. Just six long histories passed every step up to the final request. Across both lengths [unnecessary questions about the budget](../eval/results/switches/misses.md) accounted for 104 of the 160 failed histories. Of 130 replies outside the intended price range, 114 followed a previous error.

The local model ran 5,744 times per service. Sixteen requests hit an earlier guard and none used a fallback planner. Hiding the last request from Qwen changed 1,911 of 1,912 proposed plans and 1,525 ordered tool lists. The executor could still see the actual price, category and position literals.

In a [separate sample of 24 new conversations](../eval/results/detours/audit.md), the previous budget model passed **17/24** and the search and page model passed **16/24** after the label correction. Both achieved 188/207 correct turns, 207 Qwen calls and one reply over budget. The original scores were 15/24 each. On the [earlier scripts used for development](../eval/results/switches/regression.md), completion rose from 14/24 to 21/24 and from 385/1,920 to 1,178/1,920. Those gains did not carry over to the two new samples at the same scale.

### How much does each part of the decision contribute?

On the [earlier budget source test](../eval/results/boundaries/README.md), completion rose from **251/1,920 (13.1%) to 385/1,920 (20.1%)**. All 134 changes were gains. The difference was +7.0 percentage points with a paired 95% interval of +2.1 to +12.6. The service made 5,760 Qwen calls in 5,760 actual requests with no planner fallbacks. It displayed an item outside the expected budget in 132 replies, down from 163. Of these 132, 120 followed an earlier error. Eight occurred while setting up the searches and four occurred at the last step after a correct setup.

The [protocol](../eval/results/boundaries/protocol.json) fixed the model, scoring and 24 category groups before we wrote the [new scripts](../eval/boundary_tasks.jsonl). Of 64,824 possible triples, 231 remained after excluding combinations used in training, development and earlier studies. Of those, 185 met the inventory and price requirements. The final requests name 62 types across the 24 groups. The full histories cover all 74. Before inference we replaced two duplicate English requests for details. All 1,968 messages then passed the exact and masked wording checks against 279,821 earlier messages. These checks cover our own inputs. They cannot rule out overlap with Qwen pretraining.

Each group has two histories that differ in a single category mention. That mention changes which search gets a new limit, moves to the front of the session history and can still be restored later. The 31-turn version adds 20 product operations to the 11-turn version. We keep the sequence of searches, the comparison and the final decision fixed. The shopper can name the new target first, between two deferred categories or last. A request can also refer to an earlier search by number, with the item number before or after the search number.

Across both languages, lengths and histories, the service executes 192 distinct setups. Each setup has ten endings, two for each of five tasks. The runner copies the service's actual state before each ending, including any earlier mistakes. That gives 1,920 scored paths and 5,760 actual requests per version. Each of the 480 final messages appears with four histories. A single early error can cost ten paths. We estimate uncertainty by resampling the 24 groups together with all their paths.

| What changed on these same scripts? | Complete paths | Difference |
|---|---|---|
| Use the [previous service](../eval/results/transitions/README.md) | 251 | Reference |
| Retain its decision models and update price and stock parsing | 379 | +128 |
| Add a model for which search supplies the budget | 385 | +6 |
| Use the earlier [comparison model](../eval/results/reviews/README.md) with the same updated parser | 312 | −73 from the full service |

The results separate two effects. Most of the gain over the previous service came from parsing. With the parser fixed, updating the comparison model, category classifier and budget source together added 73 complete paths. On the [matched setups](../eval/results/boundaries/decisions.md) where all four builds passed the earlier turns, 78 final requests named three categories and required a search. The earlier comparison model found the right category in 66 cases. The full service found it in 70 and completed 65, including any requested action. The budget model alone added six paths overall, with a paired interval of 0.0 to +0.7 percentage points.

Only 44/192 setups passed. The [first error](../eval/results/boundaries/misses.md) was an unnecessary budget question in 84 setups and a question about an earlier search in another 26. Once a setup passed, the policy completed 385/440 endings. Removing local category, source and position models reduced this to 260. Removing saved history and related anchors reduced it to 226. Hiding the final request from Qwen alone left zero complete paths. This intervention preserved the words seen by the slot parser and the session. It changed 1,915 proposed plans and 1,509 ordered tool lists. It tests the model's use of the message. It cannot estimate the performance of an independent rules planner.

The short dialogues passed 245/960 paths and the long ones 140/960. Of 105 losses from adding 20 turns, 104 occurred before the last request. We checked all 96 long setups against a separate ordered list of expected searches. The four inactive searches were in the right order in 65 setups and had the right filters and initial and latest decision criteria in 33. All 16 long setups with a fully correct history had exact settings. The [development replay](../eval/results/boundaries/regression.md) reached 1,388/1,920 on the preceding scripts. Of its 1,232 gains, 1,200 followed repairs to earlier steps.

### What happens when each conversation has its own opening?

A [separate study](../eval/results/chat/README.md) uses 24 independent scripts, including ten in English, ten in Chinese and four that change languages. Each starts with an empty session and a different opening. We kept the [original design](../eval/results/chat/design.json) and all 210 annotated requests unchanged, added the fourth service to the [protocol](../eval/results/chat/protocol.json) and reran the wording checks against 281,579 prior messages. All four services received the same requests. A failure counts even if the shopper would probably have corrected it on the next turn.

The budget and category version completed **14/24** dialogues with 180/210 correct turns. The preceding page and category version completed 13/24 with 169/210 turns. Qwen ran once per turn in both. Replies with an item above the limit fell from five to four. Six of eight short and six of eight intermediate dialogues passed, but only two of eight dialogues of 13–16 turns did. The 24 scripts are a separate check on one catalog. We keep them out of the main percentage.

The [first errors](../eval/results/chat/README.md#where-did-each-conversation-first-fail) include carrying stock into a fresh search and failing to interpret a spending cap. Later work on these errors treats all 24 scripts as development data.

### Why did the page and category test fail so early?

In the [transition study](../eval/results/transitions/README.md), the model learned to score each of three product names separately from the action to take. It also learned to locate the page a request refers to and to distinguish a search number from a product number. For example, “compare them before you show more” and “show more and then compare them” require different pages. Both decisions use the same Qwen pass.

We froze the [model and groups](../eval/results/transitions/protocol.json) before writing the [test scripts](../eval/transition_tasks.jsonl). Of 258 unused triples, 212 met the inventory constraints. The 24 selected triples contained 61 named categories. We rewrote one duplicated English phrase before inference and checked 1,968 distinct messages against 276,041 prior messages. The paired 11- and 31-turn paths use the same structure as the comparison study below.

The new model passed **156/1,920 (8.1%)**. The [previous version](../eval/results/reviews/README.md) passed **123/1,920 (6.4%)**. Giving the previous version the transition study's parser left all 5,760 plans and replies unchanged. The model gained 33 paths and lost none, a difference of **+1.7 percentage points** with a 95% paired interval of +0.2 to +4.0 across category groups. With both versions correct up to the last request, the score rose from 123/180 to 137/180. The other 19 gains came from two repaired setups.

Only 20/192 setups passed. The first failure in 144 setups was an unnecessary question about price. Another 16 missed the stock condition. No setup that required a second comparison before choosing reached that choice with a clean history. Of 5,760 actual requests, 5,748 reached Qwen, 12 hit the checkout guard and none fell back to local planning. The service displayed an item outside the expected budget in 124 replies. In 122 cases an earlier turn had failed.

For the 200 endings with a correct setup, the full policy passed 156. Hiding the saved searches and related anchors reduced this to 96. Removing the local category, source and ordinal models reduced it to 103. When we hid the last request from Qwen alone, the explicit fields and session still reached the planner and executor. Only two endings passed. Of 1,912 final requests that reached Qwen across all setups, 1,910 proposed plans changed and 1,446 ordered tool lists changed. This intervention measures reliance on the model's language input. It cannot estimate the performance of a separately designed rules policy.

The two budget violations with correct histories were the same request in a short and a long dialogue. Run `python -m scripts.replay_transitions --inspect g-894` and `python -m scripts.replay_transitions --inspect g-934`. The shopper asked for rings with the budget from the list they were leaving. The plan selected the earlier ring budget of $88 and missed the active limit of $75. Both numbers existed in the session. Verifying that the chosen source existed could not catch this mistake.

On the [development replay](../eval/results/transitions/regression.md), completion rose from 854/1,920 to 1,489/1,920 on the prior comparison scripts. The policy gained 635 paths and lost none. Of the gains, 529 followed repairs to earlier turns. The fresh result above shows the cost of relying on development scores alone.

We preserved the failed test and used the [first failures](../eval/results/transitions/misses.md) for development. The [replay](../eval/results/boundaries/regression.md) tests the parser changes on those same messages. Only separately held-out inputs support a claim about transfer to new wording.

### Can a shopper refer to a comparison and then switch categories?

The [protocol](../eval/results/reviews/protocol.json) fixes the model, scorer and category groups before we write the [dialogues](../eval/review_tasks.jsonl). We started with 64,824 unordered triples from 74 catalog types. After excluding triples seen together in supervised inputs, development cases and earlier studies, 284 remained. Of these, 238 supported both budget edits and the required inventory. The deterministic draw favored less frequent categories. It selected 24 groups with 62 distinct categories in the three-name requests. Across the full histories all 74 types appear.

Each shopper looks at six categories. They revisit one of the first two and change its budget. A paired shopper changes just the category name in the request to revisit it. The new budget must change which items qualify in either history. Later they compare a pair and choose by price or rating. Half the groups ask for another comparison before choosing. The scorer checks the tool sequence, candidate order and winner. A second comparison requested by the shopper must run even when the pair is unchanged.

The short path has 11 turns. Its 31-turn counterpart adds 20 product actions after the edit, including details, comparisons and choices. The last request asks to restore a named search, return by recency, copy the saved budget, use the current budget or start fresh. The two named searches that ask to restore or start fresh use the same three names in the same order and request the same follow-up action. A missing saved search calls for clarification. The agent must still handle a fresh search or a transfer from the active page.

The [wording checks](../eval/reopen_protocol.py) compared the 1,968 distinct requests to 257,806 earlier project messages. The draft contained one repeated English comparison. We rephrased it before inference and repeated the check. No masked expression appears in two groups and all 480 final requests remain distinct after masking. The scenarios are bilingual scripts built from related templates. The holdout covers combinations and wording within the catalog. We have no information on which products Qwen saw during pretraining.

The [runner](../eval/branch_replay.py) starts each of 192 setups from an empty session. It serializes the observed state for ten alternative endings, covering five tasks with two phrasings each. Each configuration makes 5,760 HTTP requests and receives a score on 1,920 paths with 40,320 annotated steps. Any failed setup invalidates all ten associated paths. The [paired estimates](../eval/results/reviews/README.md) resample the 24 category groups together with all their languages, lengths, histories and endings.

Three services isolate the effects of price parsing and the [step classifier](../backend/review.py). The first uses the [preceding service](../eval/results/intervals/README.md), the second changes only the price parser, and the third adds the classifier. Two more tests change just the last decision of the third service. One removes the predictions for category mentions, budget ownership and positions. The other removes the saved searches, first criterion, opening comparison and previous selection from the final turn for both planning and execution. The agent can still see the latest page and comparison. The [replay](../eval/results/reviews/regression.md) of the preceding sample tracks development regressions separately.

The new model completed **854 of 1,920 paths (44.5%)**, up from **817 (42.6%)** in both controls. All 5,760 proposals and API responses matched between the two controls. The step classifier gained 39 paths and lost two, a net improvement of **1.9 percentage points** (paired 95% interval +1.0 to +3.0). Starting fresh accounted for 22 gains. Both losses involved a return by recency. All three services showed products outside the expected price range in 52 responses.

The gains came after setup. All three versions passed the same 106 of 192 setups. Given correct steps up to and including the comparison, each completed 56/58 requests to choose directly and 50/66 requests to compare again before choosing. Among the 96 long setups, 42 first failed during the 20 extra product actions. These failures break all ten endings for the affected setup. In the 340 matched short and long paths with correct setups in both, 274 passed both lengths, three passed only the longer one and none passed only the shorter one. This conditional result describes the easier histories where every intervening action succeeded.

Of 1,060 final requests that followed correct setups, 848 called for a search. The full policy returned the correct category 767 times and the exact category and filters 744 times. Hiding saved searches and related state reduced these counts to 401 and 380, respectively. Removing the local predictions for category, filter source and ordinal roles reduced them to 636 and 617. The [decision report](../eval/results/reviews/decisions.md) also counts the 212 cases where a missing search requires clarification.

Compare [three 31-turn paths](../eval/review_tasks.jsonl) by running the following commands from the project root.

```bash
python -m scripts.replay_reviews --inspect g-1583
python -m scripts.replay_reviews --inspect g-1599
python -m scripts.replay_reviews --inspect g-1563
```

All three shoppers look at dresses initially. In `g-1583`, they return to dresses and raise the budget from $61 to $86. The last instruction asks to restore the search and open item 3. The agent keeps the new limit and stock requirement. In `g-1599` the shopper requests a fresh search capped at $46, so the stock requirement expires. In `g-1563` the shopper previously returned to cufflinks instead. The dress search has fallen out of the four saved slots. The same last instruction as in `g-1583` now leads to a clarification.

### Do price expressions explain the early failures?

In the [price study](../eval/results/intervals/README.md), the previous and updated services used the same weights and decision code. We changed only [price validation](../backend/prices.py). The [protocol](../eval/results/intervals/protocol.json) selected 24 additional groups from the 267 feasible triples among 313 that passed the training and earlier dialogue exclusions. The 1,144 distinct requests had no exact normalized or masked wording match among 249,122 earlier requests. All 480 final requests remained distinct under masking. The [price study scripts](../eval/interval_tasks.jsonl) are the inputs to this run. The scripts link in its frozen report points to the preceding sample.

Each service handled 5,376 HTTP requests with 5,376 local Qwen calls and zero planner fallbacks. The updated validator raised completion from 758 to **1,110 of 1,920 paths**. The difference was +18.3 percentage points, with a paired 95% interval of +9.0 to +28.2 from resampling category groups. All 352 gains came on paths where the previous service had failed during setup. On 920 paths with successful setups on both sides, both completed 758. The number of replies containing products outside the expected price range fell from 40 to 36.

For a longer view, the service before the ordinal classifier completed **498/1,920** on the same sample. The change across the intervening model and validator updates was +31.9 percentage points (paired 95% interval +22.2 to +41.7). On 760 paths where all three services passed the setup, complete final decisions increased from 498 to 625. By recency the count rose from 52 to 110 of 152. For a fresh search it rose from 76 to 110 of 152. This comparison includes several changes to the decoder and validation.

The updated service completed 646 of 960 short paths and 464 of 960 long ones. Comparing the recorded order and settings of four saved searches with the expected history at turn 29, we found an exact match on 84 of the 96 distinct long setups. Only 56 passed every preceding step. The [decision report](../eval/results/intervals/decisions.md) scores the last action after successful setups. On the full service, an expired search triggered the correct clarification on 262 of 264 such requests.

One Chinese choice phrase caused an unnecessary comparison on 22 long setups. The agent picked the right product but also executed an extra tool. Every setup had ten alternative endings, so that one repeated expression cost 220 paths. The [failure log](../eval/results/intervals/misses.md) informed the next classifier and the decision to keep wording separate across groups as well as across samples.

### Can the shopper switch between restoring and starting over?

The [paired intent study](../eval/results/limits/README.md) holds the shopper's history, three named categories, word order, intended category and requested product action constant. One ending asks for the search as last revised. The other starts the same category from scratch with a different price ceiling and no stock restriction. A missing saved search calls for a question in the return case. It must never block a new search. Three other endings refer to a search by recency, borrow just a saved budget or borrow just the active budget.

We [froze the program, checkpoints, scorer and sample](../eval/results/limits/protocol.json) before writing the [requests](../eval/limit_tasks.jsonl). Of 64,824 possible triples, 510 remained after the supervised data exclusions and 337 after excluding earlier evaluation and development histories. The inventory requirements left 291. A deterministic draw balanced coverage across 24 groups, naming 66 product types in the triples and all 74 over the full histories. Each setup starts with six distinct categories and includes one return and one price edit. The two possible histories differ in which earlier category the shopper reopens. A category outside the four saved slots can no longer supply filters.

Each group contributes 80 paths from two histories, two lengths (9 or 29 turns), two languages, five tasks and two phrasings. The long version inserts 20 genuine product actions after the edit. We checked category order, inventory, product references, operators and the expected action sequence before sealing the sample. The 1,164 distinct requests have no exact or masked wording match among 248,005 earlier project requests. All 480 final prompts remain distinct after masking catalog terms and numbers. The check catches reuse of those strings but cannot rule out similar sentence structures or prior exposure in Qwen's pretraining.

The [runner](../eval/branch_replay.py) observes one copy of each of the 192 setups. It restores that observed state for each of ten different final requests. This gives 5,376 HTTP requests per service and 36,480 scored turns including shared steps. Each setup failure counts against all ten paths. We resample whole groups for the paired intervals and also report [the final decision on common successful setups](../eval/results/limits/decisions.md). The [development replays](../eval/results/limits/regression.md) keep the 18 earlier samples separate from the new result.

The updated service passed **1,034/1,920** paths (53.9%), up from **699** (36.4%) for the previous service. The paired gain was 17.4 percentage points (95% interval +9.7 to +25.8). There were 335 gains and zero losses. A total of 276 gains came on paths where the previous service failed an earlier step. On the 920 paths for which these two services completed the setup, the count rose from 699 to 758. Each service made 5,376 Qwen calls and displayed at least one product outside the expected price range in 30 replies.

A question about a price the shopper had supplied was the first failure in 64 of 192 setups, costing 640 paths. For example, the service did not reliably parse inclusive endpoints such as “up to and including” and missed colloquial Chinese comparisons. On the 124 correct setups, 1,034 of the 1,240 final requests passed. We used these failures to improve validation and kept the original recordings unchanged.

### Does a number point to a search or a product?

A shopper can ask to retrieve a saved search, then name one or two products on the page that comes back. Both instructions might contain the same number. The [ordinal study](../eval/results/ordinals/README.md) checks the full sequence, including the earlier price revision, the search that survives in memory and the products selected after retrieval.

The [archived sampler](../scripts/replay_ordinals.py) starts from 64,824 possible triples. The exclusion audit leaves 510 after training, 361 after earlier evaluations and development probes, and 315 after checking inventory and prices. It selects 24 groups, covering 64 categories named in the triples and all 74 across the complete histories. The sampler favors less frequently chosen types and breaks ties by hash. We froze the [model, evaluator and category draw](../eval/results/ordinals/protocol.json) before writing the [dialogues](../eval/ordinal_tasks.jsonl). We checked the expected actions and sealed all scripts before inference.

The design below repeats with new category combinations and wording. Each of four tasks accounts for 384 paths. A quarter of the recency paths only request the earlier search. The remaining 288 also require a product action. Half of those use a product number that matches the search position. Half put the products before the search in the sentence. All four combinations have 72 paths each. Within a request every position uses words or every position uses digits. The [decision table](../eval/results/ordinals/decisions.md) shows the effect of the ordering, separately from the measures conditional on both policies passing the setup.

The policy with ordinal predictions passed **782/1,536** complete paths (50.9%), up from **598** (38.9%). The paired change was +12.0 percentage points, with a 95% interval of +7.6 to +17.1 across the 24 groups. Among 880 paths where both services passed every setup turn, the score rose from 598 to 750. For searches by recency on that subset it rose from 88 to 202 of 220. Twenty of 4,992 requests still returned a product outside the expected budget.

We used these results to improve [price validation](../backend/prices.py) and the [read-only guard](../backend/planning.py). An unnecessary question about price was the first error on 78 of 192 setups, during a search in 62 cases and a budget edit in 16. Each setup failure invalidated eight paths. On 32 final requests the English browsing phrase “for me to check out” triggered the transaction guard before inference. Both services made 4,960 forward passes on 4,992 requests. The [development replays](../eval/results/ordinals/regression.md) cover seventeen earlier samples.

### Which search survives a return?

The shopper asks for two categories in stock, each with its own price ceiling. After some more searches, they reopen one of those first two categories, edit its ceiling, and continue shopping. The two histories differ in just the category named in that middle request. Each history covers six distinct categories. The agent can keep the active search and four others. Only the reopened one of the original two is still available at the end.

In the first study, [24 groups](../eval/results/reopens/protocol.json) come from 64,824 possible triples of product types. The [archived sampler](../scripts/replay_reopens.py) excludes combinations seen in supervised inputs, including active and saved searches, leaving 510. Excluding earlier tests and development scenarios leaves 390. Price and stock checks narrow that pool to 344. The draw favors categories with less coverage and breaks ties by hash. It covers 67 named types and all 74 types when counting the other searches. The [service and sampling protocol](../eval/results/reopens/protocol.json) were frozen before the scripts were written. The final seal records the scripts and expected answers before either service saw them.

| Last request | What must change when the earlier name changes? |
|---|---|
| Name three categories and restore one | Resume with the latest limit and stock filter in one history. Ask for the missing settings in the other. |
| Return by recency | Recover the revised category in either history. The required position ranges from first to third across groups. |
| Bring back just the saved price | Use the revised price without the stock filter, or clarify if that search expired. |
| Use just the current page's price | Keep the active price in both histories, even for a destination that has expired. |

The [9- and 29-turn scripts](../eval/reopen_tasks.jsonl) differ by 20 extra product actions after the price change. These include comparing a pair and choosing within it by reference. The searches and last request stay fixed. Each ending can require further actions on the returned products. The evaluator checks intermediate product identities, tool order, filters, price bounds and choices.

Each group has two histories, two lengths and two languages. Per policy the [runner](../eval/branch_replay.py) sends those 192 setups through the API, restores their observed state for four tasks with two phrasings each and makes a fresh request per ending. The [report](../eval/results/reopens/README.md) grades 1,536 complete paths and counts cost and price violations once per actual request. A setup error affects all eight endings. Resampling uses the 24 groups as the units. The [regression table](../eval/results/reopens/regression.md) keeps all sixteen earlier samples separate.

### Which search owns the price?

A shopper searches for A in stock, changes its budget, then browses B, D, E and F under distinct limits. Now the shopper names A and B together with a third category C. Does the agent reopen the right search or start over? To test the same words against a different history, we swap only the two names in turns one and three. Both histories end on F. The active budget alternates between higher and lower than both saved budgets.

The [sealed scripts](../eval/binding_tasks.jsonl) cover six endings per history. Two restore A or B. One starts a fresh search, sometimes for a category the shopper has already visited. One refers to a saved search by recency. Two transfer only a price limit, varying whether the source is an earlier search or the current page. The final request may also ask for a comparison, a choice or a product description. Each 22-turn script adds 15 product inspections and choices to a matched 7-turn script. The search requests and final wording are unchanged.

The [selection code](../eval/binding_protocol.py) removes triples that co-occur in supervised inputs, active or remembered categories, earlier test conversations and development examples. It also checks wording after masking catalog names and numbers. The service, training fingerprints, scoring code and selected groups are recorded before authoring the test. A second hash fixes all requests and expected answers before inference. The draw assigns the two early categories and the current page to allow meaningful price differences. For every pair of price transfers, changing only the requested source must change whether at least one catalog item is affordable. These checks apply to this repository. The base model's pretraining data are unknown.

A preflight check exposed an incorrect equality test in the fixture validator. Turn two has the same message and amount after a swap, but the expected category follows turn one. We [corrected this check](../eval/results/bindings/validation.patch) before any evaluation requests were sent. The [initial reservation](../eval/results/bindings/initial.json) and [final protocol](../eval/results/bindings/protocol.json) have identical category assignments, models, service code and response scoring. A [test](../tests/test_binding_study.py) compares their shared fields and rejects changes to the amount, message or expected category.

The [runner](../eval/branch_replay.py) executes every distinct history through FastAPI once per policy. It saves the observed session before the final request and restores it with the service codec for each alternative ending. A wrong early answer affects every path that shares it. The trace links each ending to its setup so model calls and price violations can be counted once per real request. The [decision breakdown](../eval/results/bindings/decisions.md) also compares final actions on paths where both versions passed the setup. This separates errors in earlier searches from errors choosing a category, applying filters or acting on the results.

The [comparison](../eval/results/bindings/README.md) includes the preceding service and two interventions applied only at the final decision. One removes the local predictions around category mentions, the other removes the four stored searches and extra reference history. The paired interval resamples all observations for each of 18 category groups together. Two languages, two ways of asking and many endings measure consistency within these groups. They do not create 1,728 independent shoppers.

### Returning to a revised search

The shopper searches for A in stock, revises its price limit and eventually switches to B. A request that mentions A, B and C can ask to reopen A with its latest filters or start a new search for C. Each pair of endings has the same category order and follow-up operation. The main comparison covers all six name orders and four operations. Each history appears in English and Chinese, with a direct and a conversational ending.

| Sample | Sessions | Length | What changes |
|---|---:|---:|---|
| [Three names](../eval/results/returns/README.md) | 384 | 4 or 16 | Insert three other searches and nine inspections or choices. The earlier search moves to the oldest of four saved slots. |
| [Revised price](../eval/results/returns/prices/README.md) | 192 | 16 | Swap the two prices. The final request specifies either the current or revised limit and excludes the old stock filter. |
| [Search order](../eval/results/returns/ranks/README.md) | 192 | 16 | Rotate the four surviving searches without changing the active category or final request. Of 192 sessions, 32 request a fifth inactive search and require clarification. |
| [Longer price histories](../eval/results/returns/distance/README.md) | 96 | 40 | Change only the number on turn two. The shopper makes six more edits to other categories. The price pairs and final requests come from the 16-turn test. |
| [Revisiting and eviction](../eval/results/revisits/README.md) | 192 | 22 | Change which of two categories the shopper reopens on turn four. The same 18 requests follow. Only one of the earlier categories is still available at the end. |

The [initial protocol](../eval/results/returns/pre-repair.json) froze the model, scoring and selection before we wrote the first four samples. During the first runs, an existing regression test exposed an error in how the service remembered an unresolved price change. We [repaired the state handling](../eval/results/returns/budget.patch), preserved the initial responses and reran every comparison with the same requests, answers, checkpoints and scoring. The [turn-by-turn audit](../eval/results/returns/repair.md) measures the impact. The [22-turn draw](../eval/results/revisits/protocol.json) came after the repair and excluded the other four samples.

The eleventh service used its archived code and weights. The `eleventh-heads` control uses the earlier decision layers with the twelfth parser, session state, validation and retrieval. The [last-turn diagnostic](../eval/results/returns/last-turn.md) also runs every earlier decision with the twelfth policy, switching to the older decoder and context weights only at the last request. It verifies that the observations, saved searches, model routing and preceding responses agree. These comparisons help separate a different final decision from an earlier error.

The [category draw](../eval/interruption_protocol.py) removed triples seen together in any single supervised observation, including types in the active and saved searches. It also removed groups from prior evaluation histories. The main sample contributes 24 triples, the 22-turn study another 12. Both use the same 1,200 products. We also checked requests for overlap after replacing numbers and known catalog terms. A new combination can still use familiar vocabulary or closely related phrasing. The protocol cannot check Qwen pretraining.

The scripts require at least three matching items at each planned lookup. This lets the scorer check a choice or a comparison on the returned page. [Empty pages and missing positions](model-policy.md#when-a-search-pauses) have separate regression tests. A price violation means at least one returned product outside the requested bounds. Correct category, exact filters and successful execution are different checks. Some historical replays shared a CPU or paused between turns. Their timings are excluded from performance comparisons.

### Returning to an interrupted search

The [interruptions comparison](../eval/results/interruptions/README.md) holds the target names, their order and the last request fixed while varying the distance to the original search. The English and Chinese scripts use two phrasings. Each of 24 category triples has two possible endings and two lengths, for 384 sessions in total.

- One ending reopens the earliest search, including stock and price. The other starts fresh on a previously unseen category in this conversation.
- The short version has three turns. The long one inserts three searches, each with three operations on the results. By turn 15 the first search occupies the oldest of four saved slots.
- The 24 combinations were absent from supervised examples including their simulated saved searches and from earlier evaluations. The individual categories belong to the existing catalog. The [wording check](../eval/results/interruptions/README.md#how-new-are-these-requests) retains Chinese clauses after masking product names and prices. The [original reservation](../eval/results/interruptions/reservation.json) and [audit correction](../eval/results/interruptions/wording.patch) document the change before any predictions.
- An independent [revised budget test](../eval/results/interruptions/prices/README.md) uses 12 different pairs. The same request must yield different prices when the updated and active limits swap places. Successful recall also requires dropping the stock filter.
- Results include the full-session rate, long and short outcomes restricted to correct prefixes and checks against the requested price. Intervals resample triples or pairs. Wordings overlap between groups, so these estimates apply to the scripted sample.

The eleventh policy passed **252/384** entire sessions. The previous service passed **127/384**. The largest change was on the new category, from 33 to 121 passes out of 192. On the return the score rose from 94 to 131 of 192. On the 15-turn version the score rose from 62 to 122 of 192. The oldest search was still available in every one of the 160 long sessions that reached the final request after a correct setup.

The separate price test was harder. Completion rose from 88 to **98/192**, with eight out-of-range results in 768 protected turns. Of 192 sessions, 64 had already failed before the final request. This prompted further work on list references, missing candidates and the difference between keeping and dropping a filter. The [replays](../eval/results/interruptions/regression.md) also showed two newly out-of-range turns in an earlier sample.

### Earlier versions

Each of the first eight studies uses 104 shopping goals in 416 sessions with different requests. These include identical last messages with different histories and three- or four-tool plans.

| Studies | Additional coverage |
|---|---|
| [Initial context](../eval/results/context/README.md), [follow-up](../eval/results/followup/README.md), [planning](../eval/results/planning/README.md) | Context and compound operations |
| [Handoff](../eval/results/handoff/README.md), [grounding](../eval/results/grounding/README.md), [continuity](../eval/results/continuity/README.md) | Interleaved searches, references and earlier choices |
| [Topics](../eval/results/topics/README.md), [retention](../eval/results/retention/README.md) | Category changes, returns and sessions longer than the ten-exchange window. Separate probes cover [64 shopping-list decisions](../eval/results/topics/routing.md), [96 three-category decisions](../eval/results/retention/routing.md) and [68 long sessions](../eval/results/retention/pairs/README.md) on 17 pairs held out of training requests and active categories. |
| [Category roles](../eval/results/roles/README.md) | 192 three-category conversations and [96 budget-source contrasts](../eval/results/roles/sources.md) |
| [Selective transfers](../eval/results/filters/README.md) | 24 histories of 3 to 16 turns, four endings and four phrasings per ending. A [second test](../eval/results/triples/README.md) held out 24 full triples and inserted ten turns before the same final request. |

The [earliest bilingual experiment](../eval/results/transfer/README.md) compared local rules, selective generation and the first model-led policy. Use `make verify-transfer` to rescore the transfer experiments. The broader `make verify-context` target requires the [remaining archived replays](model-policy.md#verification). The policy names and model-call counts below refer to those earlier experiments.

### What happened to the original 245 turns?

The [updated service](../eval/results/renewals/original/scores.md) ran Qwen on 219 of 234 text turns in the [same four suites](../eval/policy_regression.py). Eleven uploads went directly to image search. The remaining text requests included 11 refusals of a constraint change, three requests covered by the read-only safeguard and one confirmation of a specific change. The [observations](../eval/results/renewals/original/qwen.jsonl) include one transformer forward on every Qwen turn and no planner fallback. The earlier selective service recorded three generation requests.

The updated agent passed 102 of 105 conversations. The previous selective service passed all 105. The new policy chose a product despite two conflicting criteria and missed two descriptions of a category by use. This is a development check. Reproduce it with `./scripts/ltr-python.sh -m eval.policy_regression --dir backend/.artifacts/original-run` using a fresh directory, or regrade with `python -m unittest tests.test_renewal_replays`.

## Historical decision benchmark

The [paired results and raw observations](../eval/results/decisions/README.md) compare the planner at `248a7b3` with the subsequent selective implementation. Both use the same 1,200-item catalog, CLIP checkpoint and guarded LambdaMART weights. Query interpretation changed in the API and direct search. The [first-turn check](agent.md#search-regression-checks) also compares those paths. The original scripts and historical reports remain available below.

| Policy | Who makes the decision |
|---|---|
| Local | The server resolves constraints, shopping actions, position references and unambiguous category clues. |
| Model | Qwen proposes tools and arguments. A rejected plan stops that dialogue. The server retains control of consent, explicit secondary choices, uploads and read-only refusals. |
| Hybrid | The same proposal path can recover locally on rejection. The server reuses the existing search result if the second call fails. |
| Selective | The server handles explicit actions and asks Qwen at most once about a product type. When there are searchable words and no filters, it first looks for supporting evidence in the ranked candidates. |

Across 105 dialogues, the original local planner completed 64, the revised local planner completed 102 and selective routing completed 105. In the selective records, all 24 annotated choices picked the price or rating winner in the specified order. All six alternate searches followed an empty result. All 56 annotated budget bounds were preserved. The [recorded calls](../eval/results/decisions/README.md#model-use-on-the-current-code) show where the model contributed. Each run uses isolated sessions. Timings include shared CPU load, so comparisons focus on task completion and calls.

The two original sets now act as regression tests. The [new baseline](../eval/results/decisions/initial-audit.md) for the 12-dialogue audit was 10/12 local and 8/12 hybrid. The archived audit used earlier code and scored 9/12 and 7/12. The new baseline prevents attributing earlier improvements to this change.

- **Original scripts.** Across [43 development](../eval/results/decisions/current-standard.md) and [12 former audit](../eval/results/decisions/current-audit.md) dialogues, local completion rose from 53/55 to 55/55. The previous hybrid completed 49/55 with 149 calls. The new selective policy resolved all 139 turns locally. These cases demonstrate what the server can handle without model assistance.
- **Decision development.** The [30 scenarios](../eval/planner_decisions.jsonl) cover ten choice and reference tasks, six explicit alternatives, six price tasks and eight indirect descriptions. The [current comparison](../eval/results/decisions/current-decisions.md) measures the gain from 7/30 to 28/30 locally. Two model calls resolved the remaining descriptions about checking the time while cycling and reducing glare while driving.
- **Validation.** The [20 additional dialogues](../eval/planner_validation.jsonl) were written after freezing the first implementation. On [first exposure](../eval/results/decisions/frozen-validation.md) local completed 13/20 and selective 14/20. The failures informed repairs, including clearing one filter while keeping the budget and recognizing ordered priorities. The [rerun](../eval/results/decisions/current-validation.md) is regression coverage. Only local was evaluated for the pre-change baseline on this set.

### How much transfers to unfamiliar requests?

The [matched bilingual test](../eval/results/generalization/README.md) freezes the implementation used for the 105 regression dialogues. Each of 48 new goals has a direct and conversational form in both languages. Under the frozen labels, local completion rose from 54/192 at `248a7b3` to 86/192. Selective routing completed 89/192. A [label audit](../eval/results/generalization/scores.md#label-audit) found a lower bound of 70 where both languages specified 68. Correcting that single goal during replay gives 54, 88 and 91 respectively.

For 14 paired requests with explicit price or rating preferences, selective routing made the right final choice 13 times with direct phrasing and twice with conversational phrasing. The [diagnostic provider](../eval/choice_probe.py) supplied the labelled priority to the full routing policy on the same local setup. Of the 13 missed choices, 11 lacked the selection tool, one proposal failed validation and one used the wrong set of candidates. The diagnostic is separate from the Qwen runs.

### What kept category interpretation from hurting search?

An earlier selective policy could replace an English description with a plausible but incorrect category. It changed “carry my books on both shoulders” from backpacks to messenger bags. On all 24 indirect descriptions from the existing [retrieval benchmark](../eval/benchmark.jsonl), Hit@3 fell from 22/24 with local search to 18/24. This diagnostic includes 20 development and four test queries. It informed the change, so it now measures regression behavior.

A consistent first page needs no model call. On a mixed page, the server considers only product types supported by the retrieved cards and any available use clues. It narrows the list only if the leading type is supported. Otherwise it preserves the original order. A sparse pool can be filled once from the supported type, preserving the original matches. The [replay](../eval/results/decisions/README.md#category-interpretation) recovered 22/24 Hit@3 and raised the number of pages with three relevant items from 18/24 locally to 21/24. It still missed bath robes and earrings.

### How are budget errors counted?

The [60 requests](../eval/price_limits.py) use ten English and ten Chinese phrases for each ceiling on in-stock black backpacks. A passing response must have the expected tools, price direction, inclusivity, color, stock, pending question, catalog fields and result count. The [before and after records](../eval/results/decisions/README.md#budget-ceilings) distinguish reversed limits, missing limits and any request that returned an over-budget card. This grid tests one product slice in depth. It cannot establish accuracy on arbitrary amounts, currencies or product types.

## Historical experiments

The [43 dialogues](../eval/planner_dialogues.jsonl) contain 107 planned turns in English, Chinese and mixed language. Seven dialogues start with a photo. The [original 26-dialogue suite](agent.md#dialogue-replay) remains separate.

| Slice | Dialogues | Turns | How it was used |
|---|---:|---:|---|
| Regression | 13 | 31 | Known issues with consent, price ranges, exclusions, priority and the visual reference. |
| Challenge | 16 | 40 | Additional expressions and task combinations. The local planner initially completed 11/16 during development. |
| Transfer | 14 | 36 | Written after the first two slices. The first pass exposed six more local failures. The same cases were rerun after repairs. |

The [first pass](../eval/results/planner-qwen-first.md) records the original transfer result. The [rerun](../eval/results/planner-qwen.md) measures regression coverage. These scripts were written alongside the implementation. No independent shopper study or production traffic was used. Prices, ratings and inventory are simulated.

A separate [audit](../eval/planner_audit.jsonl) adds 12 new dialogues with 32 turns, including two photo uploads. The [audit run](../eval/results/planner-audit.md) uses the same frozen planner code and model as the rerun. The audit failures were unseen in that archived run. The current version has used them for development. The final two JSONL headers record the planner and reranker hashes for comparison.

| Policy | How a turn is handled |
|---|---|
| Local | The deterministic planner resolves shopping terms, filters, positions and actions. |
| Model | A language model proposes one function at a time. An invalid plan ends the dialogue and counts as a failure. The failed turn never updates the conversation or profile. |
| Hybrid | A rejected proposal falls back to the local action. A rejection after search reuses the existing list. |

All three use fresh sessions, separate SQLite profiles, CLIP retrieval, the same guarded LambdaMART model and up to three visible results. The server checks tool schemas, valid positions and transitions in both model policies. Direct uploads, explicit consent and read-only refusals stay under server control. Model-only here refers to disabling local recovery. The model has no tool for changing catalog prices or placing orders. The server derives budget bounds from the shopper's message.

The [runner](../eval/planner_benchmark.py) uses the same HTTP endpoints and [planner validation](../backend/planning.py) as the application. It substitutes only the text planner. Remote image filtering, remote embeddings and LLM reranking stay off. Prompts contain the shopper's request, bounded conversation history, tool schemas and compact observations. Expected tools, product IDs and judgments stay in the scorer.

### Historical results on 43 development dialogues

| Planner | Complete on first pass | Complete after fixes | Exact tool sequence after fixes | Missing or weaker bounds | Local recoveries / model turns | Median / p95 per turn |
|---|---:|---:|---:|---:|---:|---:|
| Local | 37/43 | 43/43 | 107/107 | 0/18 | — | 22 / 39 ms |
| Qwen without recovery | 5/43 | 5/43 | 28/68 | 0/8 | — | 3,881 / 6,758 ms |
| Qwen with recovery | 28/43 | 41/43 | 103/107 | 0/18 | 68/89 | 3,865 / 6,631 ms |

The local planner completed 8/14 transfer cases on first exposure. The six fixes brought this to 14/14 on replay. The lexical baseline passed 34/36 text dialogues. It missed the two implicit-category tasks that CLIP handled correctly.

Qwen generated a well-formed function call on all 78 attempts without recovery. Only 39/78 function names matched the expected action. In the 26 calls after a search, the model proposed choosing an item 16 times and comparing items 10 times. It never proposed `finish`. Validation ended 38 dialogues early, leaving just eight of the 18 annotated price checks observable.

Hybrid recovered locally on 68 of 89 model-routed turns. It consumed 151,275 input tokens and 2,198 generated tokens across 115 calls. Both remaining failures started when the planner treated an implicit shopping request as general chat. With the lower latency and higher completion rate observed here, local planning remains the default for the demo. This comparison applies to the pinned 0.6B model, tool template, hardware and authored cases.

### Historical results on 12 new dialogues

| Planner | Complete | Passing turns | Exact tool sequence | Missing or weaker bounds | Local recoveries / model turns | Median / p95 per turn |
|---|---:|---:|---:|---:|---:|---:|
| Local | 9/12 | 27/32 | 31/32 | 0/6 | — | 22 / 65 ms |
| Qwen without recovery | 0/12 | 2/15 | 2/15 | — | — | 5,597 / 6,778 ms |
| Qwen with recovery | 7/12 | 25/32 | 30/32 | 0/6 | 22/28 | 3,640 / 6,608 ms |

The gap between 31/32 correct tool sequences and 9/12 completed dialogues shows why checking the resulting state matters. The local planner failed three tasks.

- In `first-or-last` it asked which item to inspect. The shopper needed a choice criterion and wanted only two options considered.
- In `price-of-two` it searched the catalog for cheaper alternatives when the shopper wanted to pick from the comparison group.
- In `weekend-bag` it missed the contrast in “rather than a backpack” and allowed both backpacks and duffel bags.

Hybrid had the same three failures. In `sun-protection` it chose the search tool but returned the wrong product type. In `jeans-card-anchor` it also compared the new list after a request for similar items. The guard against unsolicited comparisons covers plain searches without a position reference. Here the position specified a similarity anchor.

Without recovery, planning stopped before any of the six annotated price checks. Those results are unavailable. The small audit measures transfer to these particular scripts. Future work should reserve fresh cases for any further planner changes.

## Reading the reports

- A dialogue passes only if every planned turn passes. The strict policy stops at the first rejected plan, so its turn and latency denominators can be smaller. A blocked request never counts as a successful follow-up.
- Proposal accuracy checks the function name before validation. A tool call with the right name can still have the wrong arguments. The executed sequence is checked against the expected actions after validation and recovery.
- The [scorer](../eval/eval_agent.py) resolves references against each run's own displayed order. It checks filters, card identity and fields, focus or comparison scope, pending clarification, visual state, pagination and the chosen item. Prompts tagged with `require` demand matching product types even when the shopper does not name a category.
- Only turns explicitly annotated with `protect` enter the price protection metric. Missing bounds, wider intervals and changes from strict to inclusive at the same limit count as violations. A narrower interval still fails the exact filter check. An unexpected clarification counts as one extra question.
- Token totals include unsuccessful work. Cached input is a subset of total input. The API cost estimate charges uncached input, cached input and output separately. It stays unavailable when prices or usage are missing. CPU time and local electricity costs are excluded.
- Timing uses a serial FastAPI test client. It includes planning, retrieval and session updates. It excludes LLM loading and browser transport. The first local search may include CLIP initialization. Compare these timings with the request mix in mind. See [service benchmarks](operations.md) for concurrent HTTP workloads.

### Failure examples

| Request | What happened on the first pass | Repair |
|---|---|---|
| “Put a ceiling of $75 on it” | The previous limit of $90 stayed active. | Interpret the new ceiling as an inclusive maximum and keep stock and article constraints. |
| “Compare the top two” | The catalog matched the article type `tops`. | Resolve the numeric group before matching articles. |
| “比较第一件跟最后一件” | The last position was missing. | Resolve the final item against the current page. A middle item needs a unique center. |
| “Next page please” | The planner started a new search. | Preserve the active list and advance the cursor for polite requests. |
| A plain search followed by an unsolicited comparison | The model created an unintended comparison group. | Reject the extra selection and retain the retrieved page under hybrid recovery. |

## Photo edits

The [photo report](../eval/results/agent-photos.md) pairs responses from commit `4177e89` with the updated local agent. It reuses 42 catalog and 21 out-of-index multimodal test edits as regression scenarios. For each ranker and edit, submit the photo and text together, then in another session send the same text after a bare upload. Two additional variants use a short directive or name the uploaded photo explicitly.

Under guarded LambdaMART, consecutive requests improved from 37/63 to 57/63 hits in the first three cards. They gained 21 hits and lost one. The lost case, `night_suits.change-color`, now has the same ordering as the joint request, which also misses the intended type. Out-of-index hits moved from 18/21 to 19/21. Of 177 returned follow-up cards, 42 have a different article type even though all satisfy the explicit color or price. This planner comparison pins the legacy photo heuristic. The [category study](visual-category.md) revisits these cases and adds independent test photos.

Type errors affected 20/52 cards from out-of-index photos and 22/125 from catalog photos. Color edits account for 34/42 wrong-type cards. For example, `laptop_bag.change-color` returned three wallets. A future ranking experiment should track both Hit@3 and the fraction of cards with the wrong article type on fresh images.

The session stores one active visual vector after the temporary upload is deleted. An explicit reference to the original photo overrides an inspected item. Selecting a product as the new similarity anchor replaces the vector. Asking for the old upload then requests another photo. The API receives image bytes, without a catalog ID, so this is a different task from the offline ranker evaluation that excludes known reference IDs.

## Reproduce

With [core dependencies](../README.md#run-the-tests-and-lexical-benchmark), run the lexical subset and rescore the saved measurements. These commands use no model downloads, images or API keys.

```bash
make eval-planner eval-price-limits
make -j1 verify-inventory verify-agent-photos
```

For real inference, complete the [local setup and LightGBM training](../README.md#train-and-run-the-learned-ranker). Run the model download once with network access. The Qwen runner loads the pinned safetensors revision from the project cache with remote code disabled.

```bash
make eval-planner-local eval-agent-photos
make download-planner
make eval-planner-qwen eval-planner-audit
make eval-planner-decisions eval-planner-validation eval-planner-paraphrases
make eval-generalization
make eval-reopens
make eval-reviews
make eval-intervals
make eval-limits
make eval-ordinals
make eval-reopen-pilot
make eval-bindings
make eval-returns
make eval-revisits
make eval-price-limits-ltr
```

[Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B/tree/c1899de289a04d12100db370d81485cdf75e47ca) in the historical tool-generation benchmark uses CPU float32, greedy decoding with thinking disabled and at most 128 generated tokens per call. The [adapter](../backend/qwen.py) prefills the opening tool tag and the JSON name key to encourage structured output. The model supplies the function name and arguments. A preliminary run without the prefix frequently produced prose instead of calls. The historical generation runs share this prefix. The current [decision layer](model-policy.md#how-the-local-model-works) reads a single Qwen forward pass and scores a structured plan without generating JSON.

Results default to `backend/.artifacts/eval/`. Each JSONL file starts with run metadata and input hashes. Subsequent rows contain call names, token usage, timings and enough public state and catalog fields to [recompute the report](../eval/planner_report.py). Raw prompts, generated prose, API keys, session IDs and photo bytes are omitted. Report verification recomputes metrics from saved observations. A fresh inference run can have different timings and predictions.

Keep fresh measurements in the default artifact directory to preserve the historical reports. The [comparison script](../eval/decision_report.py) checks the recorded suite, catalog, planner, ranker and model identities before regenerating the paired tables. The current planner fingerprint includes the shared retrieval code. The original baseline uses the file list recorded by its own runner. For a shorter trial, use `make eval-planner-qwen PLANNER_ARGS="--limit 3"` with the default output directory.

### Optional paid comparison

Only the explicit OpenAI target below sends text to the configured chat model. It requires `OPENAI_API_KEY` and can incur API charges. The API receives the scripted requests, conversation history, function schemas and shortlists. The benchmark keeps all retrieval and photo processing local. No paid calls were used for the published results.

```bash
make eval-planner-openai PLANNER_ARGS="--limit 3 --max-calls 24"
```

`--limit` selects the first N dialogues. `--max-calls` caps individual planner requests across the selected policies combined. The OpenAI benchmark adds selective routing only with `--include-selective`. SDK retries are disabled. Reaching the cap stops the run and leaves a partial file. Only a complete run replaces the prior JSONL. The cap counts calls, so token spending can vary.

Supply three applicable USD prices per million tokens with `--usd-per-million INPUT CACHED OUTPUT` to estimate API cost. Use numeric prices for the configured model. The runner makes no assumptions about provider pricing.
