# When should a shopping agent ask for the product type?

A shopper can point at a photo and say “Try Cream instead.” The agent knows the requested color. It still has to decide whether it can identify the product or should spend another turn asking. A second decision matters when a shopper spots a mistake. Which parts of the search should survive the correction?

[Seven-policy results](../eval/results/clarification.md) · [Audit queries](../eval/clarification_edits.jsonl) · [API observations](../eval/results/clarification-audit.jsonl) · [Fitted parameters](../backend/data/clarification.json)

## Try three conversations

Start with the [local app](../README.md#run-the-local-app) and the bundled catalog. Use a fresh session for each example. Prices, ratings and stock are simulated.

| Setup and request | What to try | What to check |
|---|---|---|
| Default `make dev-local` or `make dev-ltr`. Upload `dataset/images/48566.jpg` with `Try Cream instead.` | Choose **#2 Bracelet** or type `第二个`. | The color and original photo stay active. The only result is cream bracelet `35133`. Repeat the upload and choose **Show results anyway** to get the original list. |
| Same setup. Upload `22679.jpg` with `Can you find this style in blue?` | Say `不是双肩包，我要的是斜挎包` or `I meant a messenger bag, not a backpack.` | The predictor assigned 92% support to backpacks. The correction overrides that prediction, keeps blue and the photo, and excludes backpacks. |
| `CLARIFICATION_POLICY=gain make dev-ltr`. Upload `17737.jpg` with `This look in Brown, please.` | Choose **#3 Flats**. | The direct list contained flip-flops and sandals. With a confirmed type, all three cards are brown flats. |

| A question replaces the product list | The next turn shows the confirmed type |
|---|---|
| ![Type options and a skip button under the original photo and cream filter](clarification-question.png) | ![A cream bracelet after the second type was selected](clarification-result.png) |

## What happens in one turn

1. [Retrieval](../backend/retrieval.py) computes the [adaptive category distribution](visual-category.md) and the regular ranked list once. The [question policy](../backend/clarification.py) observes the two together. No extra CLIP call or text model is needed to decide.
2. The agent takes up to three types ranked by visual support among catalog products satisfying the explicit constraints. It uses the distribution before automatic category filtering so a plausible alternative can survive a confident mistake. At least two feasible choices are required for a proactive question. Text searches, known image matches, named target types, paging and comparisons bypass this decision.
3. On a question, the agent retains the current search, image vector and constraints. It clears old product positions, focus and comparison state. Only `agent.category_options` can be selected by number. A stale `expected_turn` refreshes the UI without applying the selection.
4. The shopper chooses a type, names another one or skips. Only confirmed types become filters. Skipping reuses the original search. A flag prevents a second automatic question for that reference. The shopper can still ask to correct it or start over.

The [feedback handler](../backend/feedback.py) runs before model planning. `Wrong category` and `品类不对` request a type. An explicit correction changes the affected filters directly. `Hide #2` and `这些都不喜欢` suppress the rejected IDs for this search. `I like #2` or `第二个比较接近` uses that card's photo and excludes the card. A new search clears the exclusions. Showing a card alone adds no positive preference. The UI uses the ordinary [chat API and session preconditions](../backend/README.md#continuing-a-conversation) for these actions.

## Policy selection

The benchmark fixes local CLIP, guarded LambdaMART, a 50-item candidate pool, adaptive category handling and the top three result slots. It varies when to ask. The serving modes are set with `CLARIFICATION_POLICY`.

| Mode | When to ask |
|---|---|
| `off` | Return the ranked list. Explicit corrections remain available. |
| `confidence` | Low support for the most likely type. |
| `margin` | Small difference between the two leading probabilities. |
| `entropy` | High entropy across all types. The fitted cutoff is 1.7065754 nats. |
| `learned` | High estimated probability that the first card has the wrong type. |
| `gain` | High estimated probability that the first type is wrong **and** the intended type appears among the choices. |
| `always` | Ask on every eligible edit. |

The two logistic models use identical inputs. Alongside confidence, margin and entropy, they observe the first card's share of feasible category support, agreement among the five nearest images and whether the first three cards span multiple types. Identifiers and target labels never enter the features. The [trainer](../eval/clarification_model.py) standardizes within each training fold, fits L2-regularized logistic regression and exports plain coefficients. The report includes smaller feature sets and calibration metrics. Only the two full models and three simple scores compete for the default.

Five folds partition the **890 development photos by 49 article types**. On each training fold the threshold admits at most 20% of requests, with tied boundary scores kept together. Validation estimates the benefit as one point per recoverable first-card mistake, less 0.25 per question. The fraction on unseen data can differ. Entropy earned 51 potential gains for 178 questions, a net 6.5. The gain model earned 50 for 176, a net 6.0. **Entropy remains the development choice.** The final audit measures generalization without changing the policy or thresholds.

## What the experiment measures

- The [fixture builder](../eval/build_category_edits.py) checks image IDs and decoded pixels against catalog, training and previous evaluation photos. A 402-photo regression set reuses the previous category experiment. A further 468 photos across 19 held-out types use six new English templates, 236 color edits and 232 price limits. The new images are disjoint from previous sets. The audit reuses the held-out type pool.
- [FastAPI replay](../eval/clarification_replay.py) starts independent sessions for each policy. Before deciding, the agent receives only the photo and request. The shopper chooses by number if the intended type is offered, otherwise skips. The evaluator checks that direct results match across strategies and that skipping restores the original ordered IDs, visual state and filters. The main comparison allows two user turns and no unsolicited corrections.
- [Scoring](../eval/clarification_metrics.py) requires a retained photo and explicit edit. First-card success, at least one hit in the top three and a nonempty entirely correct list measure different outcomes. Utility subtracts 0.25 for each extra turn and 1 for lost context. These weights express a trade-off, with no claim about conversion. Intervals pair the same requests and resample entire article types 5,000 times.
- In the independent recovery experiment both branches receive `Not X, Y instead.` after the same wrong first card. The control bypasses feedback routing. Success requires the corrected type, retained photo and original constraint, and a nonempty list of entirely relevant items. A separate three-turn branch gives only `Wrong category` or `品类不对` before choosing or skipping. The two recovery counts overlap.

![First-card success at matched question budgets](../eval/results/clarification-frontier.svg)

## Reading the results

With frozen thresholds, the gain model asked 66 questions. **26 fixed the first card**, 32 concerned an already correct first card and eight lacked the right option. It raised first-card success from 393 to 419 out of 468, while Hit@3 rose from 433 to 437. Much of the value came from moving the right product type to the front. At an equal budget of 64 questions the gain score recovered 26 first cards, compared with 23 for first-card error and 17 for entropy. This equal-budget comparison ranks the whole batch offline.

The gain model had the highest measured utility. Its advantage over the first-card error model was small and the paired utility interval included zero. The results depend on cooperation. At the chosen turn cost, the gain model needs shoppers to select the correct option about 63.5% of the time when it is available to break even with direct retrieval. This calculation assumes everyone else skips. It does not model a wrong click or abandonment.

Among the 35 complete top-three misses, a shopper naming the intended type enabled recovery in 35 cases, compared with 13 in the control. A generic complaint followed by a choice recovered 24. In the other 11, the intended type was missing from the choices. Seven of those photos were lounge pants or night suits. One example is `lounge_pants.audit-08`, where the options were leggings, jeggings and patiala. Expanding or diversifying the choices would test a different part of the system.

These are controlled simulations. Catalog labels measure type, color and budget. They cannot establish within-type visual fidelity, shopper satisfaction, live model behavior or conversion. The first-turn text templates are in English. Chinese feedback is covered by the separate replay and interaction tests.

## Reproduce

With just [core dependencies](../README.md#run-the-tests-and-lexical-benchmark), verify the saved inputs, refit the policy, check recorded decisions and regenerate the metrics and figure in memory.

```bash
make verify-clarification
```

For an independent replay, install the local dependencies and dataset and [train guarded LambdaMART](../README.md#train-and-run-the-learned-ranker). From the repository root run

```bash
make eval-clarification
```

This checks the image split, replays development sessions, fits the model, replays the regression and audit sets, then writes observations, model, chart and report under `backend/.artifacts/eval/`. `make train-clarification` runs just the development steps. Set `REPORT_DIR` to isolate another run. Use `CLARIFICATION_MODEL_PATH` to try its generated `clarification-model.json` without overwriting the bundled model. The earlier one-turn photo and planner benchmarks explicitly disable proactive questions so the original measurements remain comparable.
