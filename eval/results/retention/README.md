# Cross-category requests and long shopping sessions

**243 of 416 complete sessions passed (58.4%)**, up from 93 (22.4%) on the same requests before topic memory. The biggest change was returning to a product category after browsing something else. Those sessions went from 0/128 to 61/128. On conversations of 12 to 20 turns, the change was 5/76 to 39/76.

This report records the eighth policy as it was before the [subsequent work on category roles](../roles/README.md). The eighth policy first saw these requests after training. The subsequent policy used them for development, so its [replay](../roles/regression.md) is reported separately.

[Main scores](scores.md) · [Tool sequences](combinations.md) · [Three product types](routing.md) · [Held-out pairs](pairs/README.md) · [Message control](ablation.md) · [Regression](regression.md) · [Model](../../../docs/model-policy.md)

## What changed

A shopper can look at bags with a price limit, narrow the search to laptop bags, then browse shoes with a different budget. When they go back to bags, the model has to distinguish three operations. It can start a new search, reopen the earlier one or borrow particular filters for a different item. A request mentioning three product types may also be a shopping list with a shared budget.

The sixth service predates this work. The [seventh](../topics/README.md) introduced four saved searches, learned decisions about individual filters and separate references to earlier comparisons and choices. The eighth service keeps a complete product family and a narrower search under distinct keys. It can select a target at any of three positions, revisits edited filters and separates a physical pair from two results. Model decisions use one frozen Qwen3-0.6B forward pass per eligible turn. The server validates the plan, retrieves fresh inventory, binds positions to the current page and computes prices and winners.

Only successful, eligible text searches are saved in this history. A return can restore the initial and most recent decision criteria. Old positions, winners and comparisons cannot cross pages. The four earlier searches and current search belong to the active session. They do not form a persistent customer profile.

## Test design

The first [freeze](protocol.json) records the training and service hashes, minimum counts for each group, grading code and all eligible category pairs for the separate test. We then wrote [104 new goals](../../retention_tasks.jsonl) and [12 three-type contrasts](../../retention_routing.jsonl). We checked product availability without inspecting result rankings, rejected duplicate wording after text and number normalization, then recorded the test hashes before running any policy on these requests. The [pair protocol](pairs/protocol.json) fixes the additional long dialogues.

Each main goal has two English and two Chinese endings. Setup turns within a language are shared. Twelve pairs of goals use the same last request after different histories and require different outcomes. After text and number normalization, the main sample contained 1,402 distinct messages checked against 158,331 prior forms. The unit of success is a complete session. Every requested operation, product reference and applicable constraint must pass in order. The confidence intervals resample whole goals and keep matched histories together. Subgroups overlap.

These are synthetic requests in the same 74-type catalog and task families as training. The seventh study was used to compare development versions, so its replay is a regression check. The new sample measures generalization within this setting. It cannot establish accuracy on customer traffic or a different catalog.

The [wording audit](../../../scripts/inspect_planner.py) found 125 of 135 directed category changes absent from earlier evaluations. Of 103 unordered pairs of specific types, 15 never occurred together in one training message. Only one was still absent when we also counted the active category, and none when we counted inactive categories. After masking names, colors, brands and numbers, 206 sessions still had new wording on **every** text turn. The sixth, seventh and eighth services passed 50, 95 and 114 of those 206 respectively.

## Full sessions on the same test

| Service | All | Category change | Return | 5+ turns | 7+ turns | 12+ turns |
|---|---:|---:|---:|---:|---:|---:|
| Sixth, before topic memory | 93/416 | 16/252 | 0/128 | 56/304 | 27/196 | 5/76 |
| Seventh, with saved searches | 197/416 | 113/252 | 42/128 | 131/304 | 84/196 | 22/76 |
| Seventh heads, eighth executor | 204/416 | 120/252 | 49/128 | 138/304 | 89/196 | 26/76 |
| Eighth, full service | **243/416** | **143/252** | **61/128** | **173/304** | **111/196** | **39/76** |
| Eighth, recent state only on final turn | 155/416 | 67/252 | 18/128 | 91/304 | 52/196 | 13/76 |
| Eighth, model sees no history on final turn | 176/416 | 107/252 | 38/128 | 115/304 | 68/196 | 29/76 |

Relative to the sixth service, 155 sessions started passing and five regressed. The paired improvement was **36.1 percentage points** (95% bootstrap interval +28.2 to +44.2). Against the seventh service the gain was 11.1 points (53 gained, seven lost). Changing only the learned heads with the same eighth executor added 9.4 points (46 gained, seven lost). The model weights and service versions are recorded in the [protocol](protocol.json).

![Completion rates for three releases and final-turn controls](completion.svg)

### What the controls mean

The recent-state control removes saved categories, the initial criterion, opening comparison and last decision group from the model and executor on the final request. **88 previously passing sessions failed**, including 43 of the 61 completed returns. With executor state intact, removing history only from the final model call left 176/416 complete. Keeping the scene label alone raised this to 190/416. [Blanking the last message](ablation.md) inside Qwen left 17/416 complete, even with the literal slot features, history and executor still available. These are interventions at different points in the service. Their effects cannot be added together.

The local transformer ran on **2,798 of 2,808 text turns**, with no policy fallback. There were 20 image inputs. The server handled 10 text turns directly. Counts come from forward hooks on Qwen, independently of the number of downstream operations.

### What still failed

The full version passed 2,465/2,828 individual turns (87.2%). It finished 113/208 English and 130/208 Chinese sessions. Only 32 of the 104 goals passed in all four forms. In the longest group, 30 of the 37 failed sessions broke before the last turn. A correct final response cannot repair an earlier wrong comparison, filter or choice in this metric.

On **11 of 2,084** price-protected turns, at least one returned item was outside the requested range. Ten came from a missed lower bound and later operations in `guard-inclusive`. The remaining turn in `denim-cap` copied the active search's budget when the shopper intended the earlier one. A further violation occurred on the older [guard suite](regression.md) with two excluded endpoints. These failures are included in the recorded results.

### Two independent checks

- [17 category pairs](pairs/README.md) were absent from training requests plus their active category. The eighth policy completed 32/68 thirteen-turn sessions, compared with 24/68 for the seventh and 0/68 for the sixth. Hiding history from the model on the last turn reduced the eighth policy to 0/68. All 17 pairs did occur if randomly sampled inactive topics were included.
- [Three named types](routing.md) tested whether to focus on one category or build a basket. The eighth policy passed 44/96, compared with 20/96 for the seventh. Only **2/16** middle targets passed. This motivated [the next evaluation](../roles/README.md), which uses fresh conversations and separately tests which budget to reuse.

The [two-worker check](../../../docs/operations.md#measure-across-processes) reproduced all 1,092 turns across 76 interleaved long sessions with a single raw exchange retained per shopper. Each worker had access to the same Redis session. This measures consistency, including the reproduction of incorrect decisions.

## Reproduce the checks

From the project root, after installing the core dependencies, use the commands below to regrade saved responses. For step-by-step inspection, add a session ID from the [failure table](scores.md#first-failure-of-every-missed-context-policy-session) to the inspector.

```bash
make verify-planner
python -m scripts.inspect_planner --topics --arm sixth-context --arm seventh-context --arm context
python -m scripts.inspect_planner --overlap --arm sixth-context --arm seventh-context --arm context
```

For a fresh run with the working service, follow the [local setup](../../../README.md#run-the-local-app) and run `make eval-retention`. Use `make eval-roles` to compare the updated service with the archived eighth policy and replay all three samples here. The [replica check](../../../docs/operations.md#measure-across-processes) needs Redis. Live evaluations write to `backend/.artifacts/eval` by default. The archived observations stay available for comparison.
