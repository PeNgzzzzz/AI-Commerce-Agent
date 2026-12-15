# Shopping agent

A shopper can start with text or a photo, narrow a list, compare a subset and choose a product. The service keeps the list in the order the shopper saw it. This matters when the ranker changes or when two products have the same price.

## Try a conversation

Start `make dev-local` using the [local setup](../README.md#run-the-local-app). The same prompts work with `make dev-ltr` after training. Try the following messages in one tab.

| Shopper | What happens |
|---|---|
| Find black backpacks in stock under $80 excluding Adidas and compare the first two | Search returns two Puma backpacks at $74 and $79. A second call compares the actual results. |
| Help me choose | The assistant asks which criterion matters. |
| Lowest price | It selects the $74 item from that pair. |
| How much is it? | The selected product remains in focus. |
| Try blue instead | All other filters remain active. The catalog has no qualifying blue backpack at this price. |
| Yes | The assistant removes the proposed price limit. The remaining filters admit the $92 Wildcraft backpack. |

A second path starts with a photo such as `dataset/images/6536.jpg` and the words `black shorts for running`. Follow with `in stock only` to narrow the results without uploading the photo again.

The local planner recognizes common English shopping terms and a limited Chinese vocabulary. Try `找黑色双肩包，预算不超过80美元`, `只看有货的，不要阿迪达斯`, `对比前两个` and `第二个多少钱`. Product names and attributes come from an English catalog. Prices, ratings, review counts and stock are simulated.

## How a turn works

```mermaid
flowchart LR
    Request[Text and session ID] --> State[Load search and displayed list]
    State --> Bundle[Parse shopping list or edit locally]
    Bundle --> Optimize[Find a complete set under budget]
    Optimize --> Reply
    Optimize --> Ask
    State --> Plan[Local or OpenAI planner]
    Plan --> Validate[Validate action and arguments]
    Validate --> Search[Search or refine]
    Photo[Photo or catalog click] --> Search
    Search --> Observe[Observe actual products]
    Observe --> Inspect[Compare, inspect, choose or finish]
    Validate --> Inspect
    Validate --> Ask[Clarify]
    Observe --> Ask
    Inspect --> Reply[Commit and return]
    Ask --> Reply
```

[Planning](../backend/planning.py) defines the function schemas, allowed transitions and local decisions. [Execution](../backend/agent.py) calls retrieval, resolves selections, and renders [catalog-backed replies](../backend/shopping_responses.py). A single-product turn permits one retrieval action followed by at most one inspection or question. The controller can also answer from the current list without retrieving again.

For a [shopping bundle](bundles.md), the local controller resolves the list before optional model planning. It can search up to four types concurrently. It reuses the ordered IDs on a budget or color change. Type `背包和钱包，总预算180美元`, then `背包别动，钱包换成棕色`. Failed edits keep a rollback target and an explicit question about what to change.

| Operation | Input and effect |
|---|---|
| `search_products` | Starts a topic with concise search terms. Changing article type starts fresh unless the shopper asks to keep specific filters. |
| `refine_search` | Merges an edit with the current filters. Updates to a single slot preserve the others. |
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

### Native tool calling

The live planner sends function schemas and a compact session summary to Chat Completions. Pydantic rejects extra fields and incorrect argument types. The executor checks positions against the current list and keeps explicit constraints from the shopper's message. A model rewrite can change retrieval terms but cannot remove an explicit price limit.

After a successful search, the service sends a tool observation with the original call ID and the returned list. Only inspection, clarification and finish actions are available in the next model call. Parallel calls, a repeated search, malformed arguments, missing calls and planner timeouts trigger the local planner. A second-step failure reuses the first result. The public trace contains actions, statuses and counts. Model prompts and raw arguments stay out of the browser.

If the remote text encoder fails, text-only searches fall back to BM25 plus filters and rules. Multimodal searches keep the CLIP photo vector and the requested filters. The UI marks the degraded path.

Use `make dev-openai-ltr` to combine the live planner with CLIP and a trained ranker. This requires an API key and can incur charges. See the [data sent to the provider](../backend/README.md#runtime-profiles). The default local demo needs no API key.

### State and recovery

The [feedback handler](../backend/feedback.py) recognizes explicit corrections, preferences and answers locally before calling a planner. These actions require shopper input. A [photo clarification](clarification.md) clears selectable product positions until the shopper answers, skips or starts another search. The UI sends the last observed turn number with either kind of selection.

[Session state](../backend/dialogue.py) holds the active filters, descriptive terms, optional image vector, visible page, seen IDs, focus, comparison group and pending question. Filter edits use the [shopping vocabulary](../backend/shopping_language.py). A missing position prompts for clarification. An empty result clears selectable positions. Before offering to remove a filter, the service checks whether that single change would admit a catalog item. A shopper can decline or supply a different condition.

The server checks consent against the original reply before the vocabulary translation can discard a negation. “不可以” declines, “可以吗？” keeps the question open and “同意” accepts the proposed change. A revised range replaces both endpoints. “Price first” chooses within the comparison group, while “price of the first one” inspects item 1.

The local service serializes requests and resets for each session. [Redis deployments](operations.md#session-lifecycle) check that the session did not change during a turn before committing. The browser supplies the last acknowledged turn number. If an earlier request finishes after cancellation, the next text request refreshes the list without acting on a stale position. The [API contract](../backend/README.md#continuing-a-conversation) also describes expiry and the difference between starting over and deleting saved preferences.

## Learning across visits

The [memory controller](../backend/memory.py) processes explicit bilingual commands after checking the acknowledged turn and before model planning. It handles `Compare styles`, `Prefer #2`, `Select #1`, `Why #1?`, and commands to manage preferences. Saved preferences and activity summaries stay out of the planner transcript. A new conversation has its own product numbers even when the shopper opts into a shared browser profile. See the [memory walkthrough](personalization.md) and [cross-session replay](../eval/results/memory.md).

## Reproduce the checks

| Command | Prerequisites and scope |
|---|---|
| `make eval-agent` | Core dependencies and the checked-in catalog. Runs 22 text scenarios with BM25 plus rules and checks ranking parity and two-turn edits. |
| `make eval-agent-local` | Local setup with images and CLIP. Runs all 26 scenarios with the production rules pipeline. |
| `make eval-agent-ltr` | Also requires the trained model. Runs the same scenarios with guarded LambdaMART. |
| `make verify-clarification` | Core dependencies. Rebuilds the policy and scores from saved observations. |
| `make eval-clarification` | Local CLIP, dataset and trained LambdaMART. Replays feedback and seven question policies. |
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

One miss persists in both configurations. “A wrap to put on after a shower” fails to retrieve a bath robe in the first three results. The learned ranker recovers the wristwatch paraphrase that the rules pipeline misses. Matching direct retrieval preserves its remaining errors as well.

For 296 color, stock, budget, exclusion and no-match queries, the check also moves the named article into the first turn and replaces it with “ones” in the second. Both rankers passed 212/212 development and 84/84 test edits. The check requires a search followed by a refinement, then a nonempty subset of the allowed IDs or an empty result where expected. These templated edits reuse the existing benchmark. They do not measure open-ended dialogue quality.
