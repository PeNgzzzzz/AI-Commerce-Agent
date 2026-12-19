# Multi-turn decisions and interrupted shopping plans

[Scores and first failures](scores.md) · [New combinations](combinations.md) · [Message intervention](ablation.md) · [Regression](regression.md) · [How to run it](../../../docs/model-policy.md)

The [next evaluation](../topics/README.md) tests returning to an earlier product type, transferring individual filters and tracking choices over longer conversations. The results below describe the sixth version on its own sample.

A shopper asks the agent to compare two items, choose the cheaper one and open its details. The request needs a currency correction. The corrected budget yields no products. After the shopper agrees to a different limit, can the agent finish the original plan on the new results?

The [sixth policy](../../../docs/model-policy.md#what-the-planner-remembers) keeps an unfinished inspection separate from the current item, prior comparison and last recommendation. It can remember a relative position such as “last” until the page exists. Its two learned review decisions allow a comparison before a choice, a description after it, both or neither. The [last 6,884 training examples](../../continuity_examples.py) also contrast asking for a product recommendation with asking for app help, and refining a photo search with changing topics. The complete training set has 92,321 synthetic rows.

## How to read this test

The [protocol](protocol.json) records two freezes. First we froze the planner, scoring code, training recipe, weights and catalog in an isolated copy while the [fifth study](../grounding/README.md) was finishing. We verified the same fingerprints in the working project. Then we wrote and sealed the [new requests](../../continuity_tasks.jsonl) before running inference. Earlier results informed development. No part of the new sample was used to adjust the policy or change the scoring checks.

- **104 goals, 416 sessions, 1,060 turns.** A new session starts for each English or Chinese request with a direct or conversational ending. Within a language, the two styles share their setup. Twelve pairs of goals deliberately share identical endings after different histories. Every turn must pass, including tool order, selection, references, prices and catalog checks where applicable.
- **638 distinct normalized messages.** The text check ignores punctuation, case, spacing and digit substitutions. It found no repeats against the training and development inputs or earlier evaluations. There were 368 distinct endings. These can still paraphrase familiar tasks. Nine photos were new to these dialogue tests. The 1,200 simulated products, inventory and guarded ranker are shared.
- **44 new decision combinations.** The [sequence analysis](combinations.md) ignores wording, product types, colors, prices and photo identity. For 21 goals, even the sequence of tools and turn boundaries differed from all 792 previous bilingual evaluation goals. Training examples can still teach similar combinations.

## Whole-session completion

![Complete sessions on the same requests for each policy and input intervention](completion.svg)

| Sessions passed | First model-led Qwen | Fifth policy | Sixth policy |
| --- | ---: | ---: | ---: |
| All sessions | 90/416 | 258/416 | 263/416 |
| Original eight task families | 78/256 | 144/256 | 150/256 |
| Two or more turns | 58/296 | 188/296 | 192/296 |
| Two or more final tools | 6/132 | 99/132 | 104/132 |
| Both multiple turns and multiple final tools | 1/84 | 62/84 | 67/84 |
| Three or more final tools | 0/64 | 47/64 | 47/64 |
| Four final tools | 0/24 | 16/24 | 17/24 |
| Both histories with identical endings | 4/48 | 33/48 | 32/48 |
| All four wordings of a goal | 6/104 | 32/104 | 33/104 |

The [first model-led policy](../transfer/final/scores.md) completed 77/192 sessions on its original sample. Its 90/416 here comes from running that archived service on these harder requests. The new policy gained 180 sessions and lost 7 against that baseline. The intervals below use 10,000 paired bootstrap draws. Each draw keeps the four forms of a goal together and groups both histories of a contrast.

| Change against the first model-led policy | Percentage points | 95% paired interval |
| --- | ---: | ---: |
| All sessions | +41.6 | +33.7 to +49.3 |
| Multiple turns | +45.3 | +35.3 to +55.0 |
| Two or more final tools | +74.2 | +62.1 to +84.3 |
| Both multiple turns and multiple final tools | +78.6 | +60.5 to +92.0 |

The combined subset overlaps both rows above it. It includes 21 goals. The new policy also completed **105/176** sessions with new decision combinations and **55/84** with new tool sequences. The first policy passed 19/176 and 12/84 respectively.

The last revision made a smaller difference. On this sample, the fifth policy passed 258 sessions. Its learned adapter on the sixth executor passed 260. The sixth policy passed 263. The change from the complete fifth policy to the sixth was **+1.2 percentage points** (95% interval −3.1 to +5.4). The change for two or more final tools was +3.8 points (−2.4 to +10.0). Neither interval establishes a consistent gain over the fifth policy. The count of correct pairs actually fell by one.

## What did the model use?

Hiding history from the model on the **last turn only** reduced multi-turn completion from 192/296 to 76/296. Providing only the scene label, such as a pending budget question, recovered 133/296. On the 48 matched endings, a pass requires correct completion under both histories. The full model passed **32/48 pairs**, the scene label alone passed **14/48**, and removing model history left **4/48**. Each control kept the original state and request available to the executor.

The [message intervention](ablation.md) replaced only the last message inside the Qwen prompt with an empty string. Session state, slot evidence and execution still used the original inputs. Completion fell from 263/416 to 94/416 overall, from 104/132 to 37/132 for two or more final tools and from 47/64 to 7/64 for three or more. Of the 400 final requests that reached the model, 394 had different public plans. This measures dependence on the text being encoded. It does not compare encoders.

A hook on the local transformer recorded **1,008 forward passes in 1,024 text turns**. Another 36 turns uploaded photos. There were no model failures or fallbacks. The 16 local text actions included 8 shopping lists, 2 clarifications and 6 declines. CPU resources were shared between runs, so the timing column is descriptive.

## Where memory mattered

The simulated shoppers in `g-339` and `g-343` both wanted white sports shoes. Each asked the agent to choose from the **last two** on the page. One asked for a lower price, the other for a higher rating. The first limit needed clarification. The corrected $91 limit returned nothing. Both conversations ended with “提高到低于139美元，继续做之前的选择。”

Qwen proposed `edit` and `resume` for both endings. Both searches produced the same three pairs. The executor recovered the earlier criterion and restricted the choice to positions 2 and 3. The first shopper got pair 3 at $121, even though pair 1 cost $118. The second got pair 2 with 4.9 stars. Removing model history made both sessions ask for the product again. Giving only the scene label produced the right list but no selection. With history available, even the blank-message control resumed successfully here. It still had the corrected budget from the slot parser. The two app sessions below used separate browser profiles. Their plans, products and tool results matched the archived responses on all three turns.

| [`g-339` · Lower price](g-339.png) | [`g-343` · Higher rating](g-343.png) |
| --- | --- |
| ![The shopper asks for the cheaper of the last two white running shoes. Pair 3 wins at $121.](g-339.png) | ![The shopper asks for the higher rated of the last two white running shoes. Pair 2 wins at 4.9 stars.](g-343.png) |

Across all 40 sessions with at least two requested final tools after a budget clarification or a request to relax a filter, completion rose from 0 to 37. That subset is exploratory.

A counterexample comes from `g-399`. After choosing by price, the shopper asked to turn the page, compare 1 and 3 and use the same criterion. The model planned the correct sequence and positions but changed the criterion to rating. It selected the $83 pendant with 4.7 stars over the $74 one with 4.4 stars. All four forms of that goal failed.

Run these commands from the project root after `make install-core`. The [inspector](../../../scripts/inspect_planner.py) uses the archived responses and catalog.

```bash
python -m scripts.inspect_planner --study continuity g-339 g-343 --arm context --arm without-history
python -m scripts.inspect_planner --study continuity g-399 g-169 g-181
python -m scripts.inspect_planner --study continuity --stages --arm previous --arm context
```

## Where sessions first failed

| Sessions | Failed before the final request | Wrong final tool sequence | Correct tools but other checks failed | Passed |
| --- | ---: | ---: | ---: | ---: |
| All 416 | 38 | 74 | 41 | 263 |
| Multi-turn | 38 | 45 | 21 | 192 |
| Two or more final tools | 4 | 19 | 5 | 104 |
| Multi-turn with two or more final tools | 4 | 10 | 3 | 67 |

Each row counts a failed session once. Rows overlap. Direct requests passed 146/208 times and conversational requests 117/208. Five-turn sessions passed only 9/24 times.

- **Scope changes.** Only 10/32 filter and topic revisions passed. Ten final requests reached local shopping-list handling, including cases where the shopper named the previous item only to reuse its budget. In a separate diagnostic replay, disabling that entry point recovered just 1/10. In `g-130` the model correctly proposed a new search with the earlier budget, but both the old laptop bag and the new handbag survived as targets. The diagnostic is excluded from the scores.
- **Monetary exclusions.** The service kept 775/804 annotated price bounds. No items fell outside the annotated bounds on 736 protected turns in multi-turn sessions. Two single-turn requests returned items outside the requested interval. On `g-169` the shopper wanted to exclude prices below $121. The service kept those lower prices. On `g-181` the shopper excluded prices of $112 and above, and the service kept them. Both failures also occurred with the original policy. Allowing a clarification without cards can avoid an out-of-range item and still fail the session.

## Regression and reproduction

On the [older 192-session sample](regression.md#previous-192-session-set), the sixth version completed **159 sessions** versus the original 77. There were 84 gains and 2 losses. On the original 245-turn scripts, the first model-led policy and the sixth policy both completed 103/105 dialogues. The sixth used Qwen on 219/234 text turns. These inputs were available for development.

A second live replay reversed the order of all 416 sessions, keeping turns in order within each session. The same 263 passed. All 1,060 origin labels, public plans, invocation counts, recorded context digests and compact responses matched, excluding timings.

Use `make verify-planner` to check the saved runs without downloading the model or source photos. With the [local inference stack](../../../docs/model-policy.md#run-it-locally), `make eval-continuity` writes a fresh replay under `backend/.artifacts/eval`. The archives remain unchanged. These measurements cover a local model on one simulated catalog. They do not establish performance on new inventories, real customer requests or a remote model.
