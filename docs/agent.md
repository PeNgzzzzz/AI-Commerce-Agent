# Shopping agent

A shopper can start with text or a photo, narrow a list, compare a subset and choose a product. The service keeps the list in the order the shopper saw it. This matters when the ranker changes or when two products have the same price.

## Try a conversation

For the [model-led demo](model-policy.md), start `make dev-qwen` after the [local setup](../README.md#train-and-run-the-learned-ranker). Try `Show me wallets`, `Which of these three costs the least?` and `Which has the highest rating?`. Check the plan on each turn. The last two requests should refer to the same page with different priorities.

For the deterministic example below, use `LOCAL_PLANNER=rules make dev-local` or `LOCAL_PLANNER=rules make dev-ltr` after training. The model can select a different order of operations or a different clarification.

| Shopper | What happens |
|---|---|
| Find black backpacks in stock under $80 excluding Adidas and compare the first two | Search returns two Puma backpacks at $74 and $79. The comparison tool uses that result list. |
| Help me choose | The assistant asks which criterion matters. |
| Lowest price | It selects the $74 item from that pair. |
| How much is it? | The selected product remains in focus. |
| Try blue instead | All other filters remain active. The catalog has no qualifying blue backpack at this price. |
| Yes | The assistant removes the proposed price limit. The remaining filters admit the $92 Wildcraft backpack. |

A second path starts with a photo such as `dataset/images/6536.jpg` and the words `black shorts for running`. Follow with `in stock only` to narrow the results without uploading the photo again.

The rule-based planner recognizes common English shopping terms and a limited Chinese vocabulary. Try `找黑色双肩包，预算不超过80美元`, `只看有货的，不要阿迪达斯`, `对比前两个` and `第二个多少钱`. Product names and attributes come from an English catalog. Prices, ratings, review counts and stock are simulated.

## How a turn works

```mermaid
flowchart LR
    Request[Text and session ID] --> State[Load search and displayed list]
    State -->|Active list edit| Bundle[Validate items, prices and locks]
    Model -->|New bundle| Bundle
    Bundle --> Optimize[Find a complete set under budget]
    Optimize --> Reply
    Optimize --> Ask
    State -->|Shopping request| Model[Qwen or OpenAI plan]
    State -->|Explicit controls| Validate
    Model --> Validate[Validate permissions, slots and positions]
    Validate --> Search[Search or refine]
    Photo[Photo or catalog click] --> Search
    Search --> Observe[Observe actual products]
    Observe -->|Empty and explicit backup| Retry[Try one alternative]
    Retry --> Inspect
    Retry --> Ask
    Observe --> Inspect[Compare, inspect, choose or finish]
    Validate --> Inspect
    Validate --> Ask[Clarify]
    Observe --> Ask
    Inspect -->|Ordered comparison and recommendation| Choose[Select by requested criterion]
    Choose -->|Optional| Details[Describe the winning item]
    Choose --> Reply[Commit and return]
    Details --> Reply
    Inspect --> Reply
    Ask --> Reply
```

The [plan contract](../backend/policy.py) defines a bounded request. [Binding](../backend/plan_execution.py) validates it against actual filters and products. [Execution](../backend/agent.py) calls retrieval, resolves selections, and renders [catalog-backed replies](../backend/shopping_responses.py). A single-product turn can use the current page, search, edit or page forward. The policy can request a comparison, a choice on that subset and a description of the selected product in the same turn. An explicitly ordered color or brand preference permits a second retrieval only when the first produces no matches. The service commits the resulting list once. An incomplete search can keep its [remaining steps](model-policy.md#when-a-search-pauses) through more than one correction. The model can resume the plan or replace it. A refusal cancels the saved steps. Resolving an invalid reference requires another shopper turn.

For a [shopping bundle](bundles.md), the model first distinguishes buying multiple products from [borrowing filters](model-policy.md#transferring-filters-between-categories) for one product. The local controller validates a proposed list and handles edits. It can search up to four types concurrently. It reuses the ordered IDs on a budget or color change. Type `背包和钱包，总预算180美元`, then `背包别动，钱包换成棕色`. Failed edits keep a rollback target and an explicit question about what to change.

| Operation | Input and effect |
|---|---|
| `search_products` | Starts a search. The model can transfer a subset of filters from another category or restore a saved search. A return retrieves a new page and clears all old positions. |
| `refine_search` | Merges an edit with the current filters. Updates to a single slot preserve the others. |
| `try_alternative` | After an empty search, try the second color or brand named by the shopper. Preserve the other slots, rejected items and any photo. |
| `show_more` | Advances through the ranked candidate pool, omitting already displayed IDs. |
| `find_cheaper` | Applies a strict upper bound from a displayed product's price. An unqualified “cheaper” uses the focused item or the first result. |
| `find_similar` | Uses a selected product photo and excludes that product from results. |
| `get_product_details` | Looks up one displayed position and stores the focus. |
| `compare_products` | Checks two or three distinct positions and remembers that subset. The original list retains its numbering. |
| `choose_product` | Selects by lowest price or highest rating within the comparison group or current list. Ties follow the group's order. |
| `ask_clarification` | Requests a missing item, corrected constraint, valid position or decision criterion. |
| `confirm_category` / `skip_clarification` | Apply a type by position or name, or keep the original photo search unchanged. |
| `correct_attribute` | Apply a specific correction while preserving the other active constraints and image. |
| `reject_results` | Hide the rejected IDs during this search and refill the page. |
| `refine_visual_reference` | Use the preferred card's image as the reference and exclude its ID. |
| `plan_bundle` / `search_candidates` | Parse two to four requested types and rank the types that lack a cached order. |
| `lock_item` / `unlock_item` / `replace_item` | Resolve the prior SKU for each position. A locked SKU cannot be replaced. |
| `add_item` / `remove_item` / `replan_bundle` | Apply a list edit, new budget or filter to the previous plan. |
| `optimize_bundle` / `explain_tradeoff` | Find a complete feasible set, compare it with its minimum price or explain a conflict. |
| `choose_cheapest` / `restore_bundle` | Use the lowest-price eligible set or restore the last feasible state after a failed edit. |

Photo uploads enter through `search_image` or `search_multimodal`. The UI can also supply a catalog ID directly for **Search Similar**. The model only receives numbered positions. A request for checkout gets a read-only response. No tool places orders or changes inventory.

After a bare upload, a request such as “Find a similar alternative for at most $80” edits the uploaded photo. “Similar to #2” switches to the second card and excludes its ID. A pronoun with several candidates and no focus requires clarification. The conversation stores only the active visual embedding. After a switch to a card, a request for the original upload prompts for the photo again.

### Decisions and model routing

With `PLANNER_ROUTING=model`, a [structured policy](model-policy.md) chooses a search, edit or operation on the current page. It can request a comparison, details, a decision or a clarification as part of a search. The policy never receives an answer from the rule planner. A malformed plan or provider outage leaves the session unchanged and returns `fallback=policy`.

The local model can separate the category to act on now from two others mentioned in the same request. It also chooses between reopening a past search, bringing over selected fields and starting fresh. For example, “I'll come back to gloves later. Look for socks before I go back to hats” opens a new search for socks. A request for the revised price of an older search can use its latest saved value after several intervening searches. In the [three-category comparison](../eval/results/switches/README.md), changing one request in the middle of a conversation changes which search survives. The [earlier binding study](../eval/results/bindings/README.md) changes which category received the price edit and keeps the final request identical. See the earlier [matched histories](../eval/results/returns/README.md), [budget switches](../eval/results/returns/prices/README.md), [position references](../eval/results/returns/ranks/README.md) and [40-turn test](../eval/results/returns/distance/README.md).

A new spending limit can accompany either a fresh search or a return. Suppose the shopper saved red jackets in stock up to $129 and then looked at socks. “Use my earlier jacket filters with the maximum changed to $91” should keep red and in stock. “Start over for jackets with just a $91 limit” should keep neither. A [classifier](../backend/review.py) reads the same Qwen token states as the other decisions. The server applies the new amount, validates the saved filters and asks if a requested search has expired. [Tests](../tests/test_switches.py)

Suppose a shopper set a $90 limit on jackets in stock, lowered it to $70 and then searched for socks up to $20. These requests all name jackets and lead to different searches.

| Request | Expected limit | Availability |
|---|---:|---|
| “Reopen the jacket search as it stood after the price change.” | $70 | In stock |
| “For jackets, keep just the price limit from my last jacket search.” | $70 | Any |
| “For jackets, borrow just the price limit on this page.” | $20 | Any |

The [planner](model-policy.md) scores the destination, operation and source from one Qwen pass. The executor looks up the actual search and fills in its confirmed values. If the requested record has expired, it asks for clarification. [Tests for revised filters](../tests/test_renewals.py) include ambiguous model predictions and returns with a transcript limited to one exchange.

“Look for gloves on the scarf budget” and “Use the scarf budget to find gloves” name the same destination and source in different orders. The [two-category classifier](../eval/direction_examples.py) scores both roles from the existing Qwen token states. For a price-only request the executor copies the actual bound and whether it is inclusive. Availability stays behind. [Tests](../tests/test_references.py) check the effect of conflicting predictions, changes of page and repeated edits when only one previous exchange is available as raw text.

For “compare the last pair to the one before it, then pick the cheaper of the two,” the [request model](../backend/review.py) scores both the page and the sequence of actions. An outstanding question about price can delay the comparison. The [continuation](../backend/plan_execution.py) keeps relative positions, so a short page produced after the answer still has the right order. If the service just asked which search the shopper meant, a numbered card alone cannot authorize removing that search’s budget. [Examples and checks](../tests/test_itineraries.py)

The [grounding classifier](../backend/grounding.py) distinguishes “reuse the last limit for scarves” from “look for scarves with the budget on screen”. Only the former can restore the initial and latest priorities stored for scarves. Both apply fresh explicit filter edits. The [executor](../backend/plan_execution.py) rechecks the source and never borrows an unrelated price if the requested record is missing. A [separate audit](../eval/results/pointers/decisions.md) reads saved filters and both priorities immediately before each return.

For example, “Compare #3 and #1” stores the two positions in that order. “Pick the cheaper of those two” requests the minimum price within the pair. “Find something cheaper than #1” instead requests a search with an exclusive upper bound. The model chooses the action, criterion and group. The server resolves the group against the actual list, computes the winner and reports the margin or tie. A missing criterion can trigger a question. A repair can reuse a pending priority.

“Pick the cheaper one from that comparison” refers to the pair already on screen. “Compare them again and pick the cheaper one” also requests a new comparison. A [learned classifier](../backend/review.py) scores the possible steps from the same Qwen pass. A correct winner with an extra or missing comparison fails the [end-to-end check](planner-evaluation.md#model-led-planning). The same classifier scores whether item numbers refer to the page now on screen or to a requested next page. For a return with two numbers, the [position model](../backend/ordinal.py) also checks which number refers to a search and which refers to a product.

The active search tracks the products the shopper has already seen. A request such as “open the second item on the page you just showed” can use that state to stay on a later page. Opening a different category starts a new list. A return restores its filters and decision criteria and runs the query again. The item numbers then refer to the fresh results.

When a shopper gives an ordered alternative, the policy can propose `backup`. The executor needs two distinct, permitted values in the same slot and an empty first result before trying the second. The [price validator](../backend/prices.py) intersects limits and checks open and closed endpoints. An unsupported or ambiguous amount can trigger clarification. Retrieved products are checked again before display.

For offline inference run `make download-planner` once, then `make dev-qwen` after [training the ranker](learning-to-rank.md). `make dev-local` selects the cached Qwen provider when available. `LOCAL_PLANNER=rules make dev-local` explicitly selects deterministic planning. `PLANNER_ROUTING=selective` and `PLANNER_ROUTING=always` reproduce the earlier rule-gated strategies for comparison. The [historical benchmark](planner-evaluation.md) describes their behavior.

If the remote text encoder fails, text-only searches fall back to BM25 plus filters and rules. Multimodal searches keep the CLIP photo vector and the requested filters. The UI marks the degraded path.

Use `make dev-openai-ltr` to combine the live planner with CLIP and a trained ranker. This requires an API key and can incur charges. See the [data sent to the provider](../backend/README.md#runtime-profiles). The default local demo needs no API key.

### State and recovery

The [feedback handler](../backend/feedback.py) handles category confirmations, rejections and explicit requests to use a preferred card as the new visual reference. Ordinary shopping changes go through the configured policy. A [photo clarification](clarification.md) clears selectable product positions until the shopper answers, skips or starts another search. The UI sends the last observed turn number with either kind of selection.

[Session state](../backend/dialogue.py) holds the active filters, descriptive terms, optional image vector, visible page, seen IDs, focus, comparison group and pending question. Filter edits use the [shopping vocabulary](../backend/shopping_language.py). A missing position prompts for clarification. An empty result clears selectable positions. Before offering to remove a filter, the service checks whether that single change would admit a catalog item. A shopper can decline or supply a different condition.

The service remembers up to four inactive text searches. When leaving a page with visible results and an identifiable category, it saves that category's filters and its first and latest selection criteria. An unresolved price change stays with its category, including when the shopper leaves again before seeing any results. It removes the old price and preserves the other filters. [Returning to that search](model-policy.md#what-the-planner-remembers) makes it active again and prompts for the missing price. Switching pages clears earlier positions, comparisons and selections. A new search for the same category can replace its saved criteria. A request to restore an unavailable search requires clarification. Photo searches clear this history. A request can also refer to a search by recency. For example, `Restore my second most recent saved search and open the third result.` addresses two different lists. The server reopens the second saved search before looking up item three.

The [implicit search tests](../tests/test_discourse.py) exercise a change of category based on use. A shopper can browse gloves with a price cap, describe a different product without naming it, and then set a new price. The service stores the implied category only when all the displayed products match that prediction. A later named return can restore that category with the new cap. A question about the displayed items should leave their filters in place.

The [price and availability tests](../tests/test_conditions.py) check that a budget transfer keeps the original inclusive or exclusive limit. Shoppers can change stock independently of price. For example, they can return to a prior search, borrow the current price cap and drop the stock requirement for that search alone. If the agent cannot finish a requested price change, the earlier limit remains unavailable for transfers, including after another category switch or a server restart with shared storage.

The [clause tests](../tests/test_clauses.py) check that a failed price edit stays with the affected category. A return can update one side of an older price range without erasing the other side. The [attribute examples](../eval/attribute_examples.py) pair descriptions of new purchases with references to the current page. The evaluator scores the proposed category, the products shown and the entire sequence independently.

[Instruction tests](../tests/test_evidence.py) change one model output at a time to check how page, comparison, choice and inventory proposals interact. Saved searches distinguish an inventory limit that was explicitly lifted from a setting the shopper never specified. Unresolved transfers do not create lists or change their order. The [long-history audit](../eval/results/evidence/histories.md) follows the stored state after every intervening request.

[Budget and page tests](../tests/test_inventory.py) vary the predicted owner independently of the destination, including when the older amount is missing or unresolved. They also exercise inventory refusals, actions on a different page and the distinction between a request for a recommendation and permission to buy. When the user points to two valid cards without saying how to choose, the model can ask a follow-up. It can also distinguish a reference to a comparison from a request to repeat it. The [display audit](../eval/results/inventory/README.md#what-did-the-shopper-actually-see) compares catalog prices and inventory to both the expected limits and those chosen by the service.

The server checks consent against the original reply before the vocabulary translation can discard a negation. “不可以” declines, “可以吗？” keeps the question open and “同意” accepts the proposed change. A revised range replaces both endpoints. “Price first” chooses within the comparison group, while “price of the first one” inspects item 1.

The local service serializes requests and resets for each session. [Redis deployments](operations.md#session-lifecycle) check that the session did not change during a turn before committing. The browser supplies the last acknowledged turn number. If an earlier request finishes after cancellation, the next text request refreshes the list without acting on a stale position. The [API contract](../backend/README.md#continuing-a-conversation) also describes expiry and the difference between starting over and deleting saved preferences.

## Learning across visits

The [memory controller](../backend/memory.py) processes explicit bilingual commands after checking the acknowledged turn and before model planning. It handles `Compare styles`, `Prefer #2`, `Select #1`, `Why #1?`, and commands to manage preferences. Saved preferences and activity summaries stay out of the planner transcript. A new conversation has its own product numbers even when the shopper opts into a shared browser profile. See the [memory walkthrough](personalization.md) and [cross-session replay](../eval/results/memory.md).

## Reproduce the checks

| Command | Prerequisites and scope |
|---|---|
| `make eval-agent` | Core dependencies and the checked-in catalog. Runs 22 text scenarios with BM25 plus rules and checks ranking parity and two-turn edits. |
| `make eval-agent-local` | Local setup with images and CLIP. Runs all 26 scenarios with the production rules pipeline. |
| `make test-policy` | Exercises the serving contract and the local Qwen provider. Requires the cached checkpoint. |
| `make -j1 verify-inventory` | Rescore the [six services](../eval/results/inventory/README.md), auxiliary samples and state audits. |
| `make -j1 eval-inventory` | Record the 734 main requests per service and the separate probes. |
| `make -j1 check-inventory-decisions` | Change one input at a time and trace the 64-turn histories. |
| `make -j1 check-inventory-replicas` | Replay the main, long, category and price samples on alternating workers. |
| `make -j1 verify-evidence` | Rescore [six services](../eval/results/evidence/README.md), the separate samples and two decision audits. |
| `make -j1 eval-evidence` | Record 734 requests per service plus the independent samples and development replay. |
| `make -j1 check-evidence-decisions` | Replay the same histories, change one decision input and check state retention over 64 turns. |
| `make -j1 check-evidence-replicas` | Replay the main, long, category-switch and transfer samples on alternating workers. |
| `make -j1 verify-clauses` | Rescore [six services](../eval/results/clauses/README.md), the separate probes and the [decision audit](../eval/results/clauses/decisions.md). |
| `make -j1 eval-clauses` | Record 734 requests per service, followed by paired histories, category probes and development replay. |
| `make -j1 check-clause-decisions` | Intervene on one input or set of weights at a time from identical histories. |
| `make -j1 check-clauses-replicas` | Replay four samples on alternating workers sharing one private Redis instance. |
| `make -j1 verify-conditions` | Regrade [seven services](../eval/results/conditions/README.md) on the main sample, the separate probes and saved-state checks. |
| `make -j1 eval-conditions` | Record 734 main requests per service, then the paired histories, probes and earlier development sample. |
| `make -j1 check-condition-decisions` | Run [single-step interventions](../eval/results/conditions/decisions.md) from the same stored history. |
| `make -j1 check-conditions-replicas` | Reproduce four panels on alternating workers with Redis. |
| `make verify-discourse` | Check [all recorded outcomes](../eval/results/discourse/README.md), the evaluation design and the saved-state audit. |
| `make -j1 eval-discourse` | Record six services on 734 requests each, followed by the long-history, implicit product and continuation probes and previous development scripts. |
| `make -j1 check-discourse-decisions` | Replay returns from identical earlier histories and intervene on a single decision. |
| `make -j1 check-discourse-replicas` | Compare alternating requests to two workers sharing Redis with the saved archive. |
| `make verify-pointers` | Regrade [the pointers conversations](../eval/results/pointers/README.md) and checks of the stored filters and decision criteria. |
| `make -j1 eval-pointers` | Run six versions sequentially on 734 requests each, replay older scripts and run three services on [12 matched 64-turn histories](../eval/pointer_pairs.jsonl) and [74 independent descriptions](../eval/purpose_tasks.jsonl). |
| `make -j1 check-pointer-decisions` | Repeat individual returns and transfers while varying the model input, classifier or planner. |
| `make -j1 check-pointer-replicas` | Compare two workers using one Redis store against recorded replies. |
| `make verify-itineraries` | Regrade [48 shopping conversations](../eval/results/itineraries/README.md), the saved searches and the controlled repeats from identical histories. |
| `make -j1 eval-itineraries` | Run seven versions in sequence on 734 requests each. The separate replay of the development scripts uses three versions. |
| `make check-itinerary-replicas` | Alternate the same sessions across two workers sharing one private Redis store and compare each response to the recording. |
| `make verify-depth` | Check [12 pairs](../eval/results/depth/README.md) with one changed early request at lengths 10 and 64. Use `make -j1 eval-depth` to rerun both versions. |
| `make verify-context` | Regrade the [broad studies](../eval/results/retention/README.md), [three-name contrasts](../eval/results/roles/README.md), [filter sources](../eval/results/filters/README.md), [held-out triples](../eval/results/triples/README.md), [interruptions](../eval/results/interruptions/README.md) and [revised searches](../eval/results/returns/README.md). Check the earlier replays. |
| `make verify-navigation` | Regrade [36 conversations with returns](../eval/results/navigation/README.md) across all five configurations. |
| `make verify-switches` | Recalculate the [category and page results](../eval/results/switches/README.md), controls, first errors and two development replays. |
| `make verify-detours` | Regrade [24 new conversations](../eval/results/detours/README.md) that start with different histories. |
| `make verify-boundaries` | Regrade the [earlier budget source study](../eval/results/boundaries/README.md) and its [development replay](../eval/results/boundaries/regression.md). |
| `make verify-chat` | Check the [24 conversations with independent histories](../eval/results/chat/README.md), including the original annotations, all four services and the recorded replies. |
| `make verify-transitions` | Verify the [page transition study](../eval/results/transitions/README.md), frozen inputs, checkpoint, both services used for comparison, three final-turn controls and development replay. |
| `make verify-reviews` | Check the previous [comparison and return study](../eval/results/reviews/README.md), its reserved groups, both controls, earlier versions and development replay. |
| `make verify-intervals` | Regrade the [price comparison](../eval/results/intervals/README.md), verify the frozen sample and check the replay of the preceding study. |
| `make verify-limits` | Regrade the [paired intent study](../eval/results/limits/README.md), its two final-turn interventions and eighteen development samples. |
| `make verify-ordinals` | Restore the [numbered search study](../eval/results/ordinals/README.md) and verify its action traces and seventeen earlier samples. |
| `make verify-reopens` | Verify all eight studies, including the [first reopening sample](../eval/results/reopens/README.md) with its archived service. |
| `make eval-navigation` | Run the five configurations on [different histories of 5 to 31 turns](../eval/navigation_tasks.jsonl) in sequence. |
| `make eval-reopens` | Run all five configurations on the [category and page scripts](../eval/switch_tasks.jsonl) and replay the preceding sample and earlier conversations. |
| `make eval-detours` | Compare the two services on the [new independent scripts](../eval/detour_tasks.jsonl). |
| `make eval-boundaries` | Run all seven configurations on the [earlier budget and category scripts](../eval/boundary_tasks.jsonl) and replay the preceding page transition study. |
| `make eval-chat` | Run the four versions in sequence on the [separate conversations](../eval/chat_tasks.jsonl). |
| `make eval-transitions` | Run all six configurations on the [page transition scripts](../eval/transition_tasks.jsonl) and replay the preceding comparison study. |
| `make eval-reviews` | Run the archived comparison model, the previous release, the previous release with updated price validation and two final-turn interventions on the [comparison scripts](../eval/review_tasks.jsonl). Replay the price study separately. |
| `make eval-intervals` | Restore the price study and run the three services on its [9- and 29-turn scripts](../eval/interval_tasks.jsonl), plus one development replay. |
| `make eval-limits` | Run the paired intent service, two earlier services, two final-turn interventions and eighteen development samples. |
| `make eval-ordinals` | Run the archived ordinal study with its original controls and seventeen earlier samples. |
| `make eval-reopen-pilot` | Rerun the first reopening study and its sixteen regression samples. |
| `make check-navigation-replicas` | Replay 534 turns from 36 separate histories across two servers with a shared Redis session store. |
| `make check-reopen-replicas` | Start each 31-turn path in the category and page study from an empty session and alternate two API workers sharing Redis. |
| `make check-boundary-replicas` | Replay the earlier budget and category study across two API workers. |
| `make check-transition-replicas` | Replay the archived page transition study across two API workers. |
| `make check-review-replicas` | Run the earlier 31-turn comparison paths across two API workers with the archived service. |
| `make check-interval-replicas` | Replay the 29-turn paths from the price study using its archived service on two workers. |
| `make check-limit-replicas` | Run the archived service on the 29-turn paths in the paired intent study with two workers. |
| `make train-review` | Refit the model that scores actions, optional steps, locations, ordinal roles, categories and budget sources. Compare all arrays with the serving checkpoint. |
| `make train-ordinals` | Refit the search and product position classifiers into a separate file and check each array against the serving weights. |
| `make verify-bindings` | Check the [paired histories](../eval/results/bindings/README.md) and training fingerprints offline. |
| `make eval-bindings` | Run two services and two final-turn controls on 7- and 22-turn paths. Replay the earlier samples separately. |
| `make check-binding-replicas` | Start each 22-turn path from an empty session and alternate two API workers using a private Redis instance. |
| `make train-binding` | Restore the training parser, retrain the per-mention predictions into a separate file and compare every array with the serving checkpoint. |
| `make eval-returns` | Run six configurations on the 4- and 16-turn comparison, five on the budget swaps and four each on history rotations and 40-turn histories, then replay ten earlier samples. Repeat the four samples with [the previous decision layers on the last turn only](../eval/results/returns/last-turn.md). |
| `make check-return-replicas` | Replay the 672 earlier 16- or 40-turn conversations across two workers while retaining one raw exchange per session. |
| `make eval-revisits` | Test whether revisiting an earlier category changes which search survives four more switches. Compare two services and two final-turn interventions on [22-turn sessions](../eval/results/revisits/README.md). |
| `make check-revisit-replicas` | Alternate workers on all 192 of the 22-turn sessions, verifying the last Redis write as each shopper finishes. |
| `make eval-interruptions` | Reproduce the eleventh release on 3- and 15-turn conversations, revised 13-turn budgets and eight earlier samples. |
| `make check-interruption-replicas` | Alternate workers on the 15-turn and revised-budget conversations with one raw exchange retained in Redis. |
| `make train-intent` | Retrain the category decisions from the filter checkpoint into a separate file and compare every array with the archived return model. |
| `make eval-triples` | Restore the filter release and replay matched three-turn and thirteen-turn requests for 24 groups of products absent as triples from the training observations. |
| `make eval-filters` | Restore the filter release and replay the four-way comparison using 24 histories, six model configurations and separate regression suites. |
| `make eval-roles` | Test three-category intent and recovering a budget using the retention service, its heads with current validation, the updated model and a final-turn history control. Recheck the main retention, routing and 17-pair samples separately. |
| `make eval-retention` | Test the [eighth sample](../eval/results/retention/README.md) with the original model-led, sixth, seventh and working services, the seventh adapter on the working executor, three history interventions and a blank message. Includes the earlier three-type routing test. Requires the local model, photos, CLIP indexes and guarded ranker. |
| `make eval-topics` | Run the current service and controls on the [seventh sample](../eval/results/topics/README.md), including single-item versus two-item requests. |
| `make check-topic-replicas` and `make check-triple-replicas` | [Interleave the longest recorded dialogues](operations.md#measure-across-processes) across two local Qwen workers sharing an isolated Redis server. |
| `make eval-continuity` | Run the current build and controls on the [sixth sample](../eval/results/continuity/README.md). |
| `make eval-grounding` | Run the current build and controls on the [fifth sample](../eval/results/grounding/README.md). |
| `make eval-handoff` | Run the current build and controls on the [fourth sample](../eval/results/handoff/README.md), including the third policy and its adapter. |
| `make eval-planning` | Run the current build and controls on the [third sample](../eval/results/planning/README.md), including the second policy and its adapter. |
| `make eval-followup` | Run the current policy and five controls on the [second sample](../eval/results/followup/README.md). |
| `make eval-context` | Run the current build and four controls on the [first sample](../eval/results/context/README.md). |
| `make eval-context-regression` | Replay earlier shopping sets and 245 scripted turns with the current planner. |
| `make eval-transfer` | Runs the current policies on all six [bilingual evaluation sets](../eval/results/transfer/README.md), then checks input dependence and the original 245 turns. |
| `make verify-transfer` | Re-scores saved outcomes offline with the catalog. |
| `make eval-agent-ltr` | Also requires the trained model. Runs the same scenarios with guarded LambdaMART. |
| `make verify-clarification` | Core dependencies. Rebuilds the policy and scores from saved observations. |
| `make eval-clarification` | Local CLIP, dataset and trained LambdaMART. Replays feedback and seven question policies. |
| `make eval-price-limits` | Checks 60 bilingual requests through the public chat endpoint using lexical retrieval. |
| `make eval-planner-paraphrases` | Compares local and selective category interpretation on all 24 indirect descriptions with the trained ranker. |
| `make eval-planner-decisions eval-planner-validation` | Runs the added decision and validation suites with cached Qwen, CLIP and guarded LambdaMART. |
| `make eval-planner` | Runs the text subset of the additional bilingual planner scenarios with core dependencies. |
| `make verify-planner verify-agent-photos` | Rescores the saved model calls and photo edits offline. |
| `make eval-planner-local eval-agent-photos` | Runs the full planner suite and photo edits with local images, CLIP and a trained ranker. |
| `make check-agent-search` | Checks direct retrieval against the HTTP agent with both local rankers. |
| `make verify-bundles` | Repeats the [constraint experiments](../eval/results/bundles.md) and [480 HTTP requests](../eval/results/bundle-replay.md) with saved rankings and verifies the independent basket report. |
| `make test-agent-stack` | Runs native LightGBM, the SDK transport test and mocked function calls over real CLIP and LambdaMART. |
| `make test-all` | Adds Redis transaction, conflict, expiry and reset tests to the model stack. |
| `make check-replicas check-replicas-ltr` | Replays all 26 scenarios across two independent API processes with a shared Redis server. |

Reports and JSON traces default to `backend/.artifacts/eval/`. To regenerate the checked-in dialogue summaries, use `make eval-agent eval-agent-local eval-agent-ltr REPORT_DIR=eval/results`. Browser verification is described in the [frontend guide](../frontend/README.md#optional-browser-test).

### Dialogue replay

The [runner](../eval/eval_agent.py) submits [hand-authored turns](../eval/agent_dialogues.jsonl) through FastAPI using a temporary profile database. It checks exact tool order, pending questions, the active filter set, card attributes and references to previously displayed IDs. Each scenario must pass every turn. The control discards in-process conversation state before every request and retains a separate SQLite preference profile.

| Run | Complete scenarios | Passing turns | References | Constrained result sets |
|---|---:|---:|---:|---:|
| [BM25 plus rules, text only](../eval/results/agent-lexical.md) | 22/22 | 72/72 | 18/18 | 55/55 |
| [CLIP with rules](../eval/results/agent-local.md) | 26/26 | 84/84 | 23/23 | 65/65 |
| [CLIP with guarded LambdaMART](../eval/results/agent-ltr.md) | 26/26 | 84/84 | 23/23 | 65/65 |
| Either CLIP configuration without conversation state | 6/26 | 33/84 | 3/23 | 22/65 |

These behavior checks measure dependence on conversation state. The [planner benchmark](planner-evaluation.md) separately tests real Qwen inference, rejected plans and local recovery. The OpenAI SDK test uses an in-memory HTTP transport. No paid model was evaluated.

### Search regression checks

The [search check](../eval/agent_search.py) disables personalization, submits each of the 394 text queries in its own session and compares ordered IDs for the top three with direct retrieval. Both local rankers returned identical lists to their respective direct calls on all 394 queries. On the 100 held-out positive queries, Hit@3 was 98/100 for rules and 99/100 for guarded LambdaMART. Both returned empty lists for all nine held-out no-match cases.

Relative to the previous direct search, shared usage clues changed the order for two development descriptions about gym luggage and keeping fingers warm. The test split retained the same hit counts. This parity check verifies routing consistency with the deterministic planner. With selective Qwen enabled, a separate run changed only the laptop bag, scarf and wallet paraphrases, adding relevant cards in each case. It passed all 296 edits. A [separate category check](../eval/results/decisions/README.md#category-interpretation) measures relevance when Qwen is enabled.

One miss persists in both configurations. “A wrap to put on after a shower” fails to retrieve a bath robe in the first three results. The learned ranker recovers the wristwatch paraphrase that the rules pipeline misses. Matching direct retrieval preserves its remaining errors as well.

For 296 color, stock, budget, exclusion and no-match queries, the check also moves the named article into the first turn and replaces it with “ones” in the second. Both rankers passed 212/212 development and 84/84 test edits. The check requires a search followed by a refinement, then a nonempty subset of the allowed IDs or an empty result where expected. These templated edits reuse the existing benchmark. They do not measure open-ended dialogue quality.
