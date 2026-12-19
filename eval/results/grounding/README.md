# Fifth evaluation of multi-turn shopping plans

[Scores and first failures](scores.md) · [New combinations](combinations.md) · [Message intervention](ablation.md) · [Regression](regression.md) · [Next evaluation](../continuity/README.md)

The fifth policy learned from 85,437 bilingual examples. The last 5,484 contrast a new product search with a reference to the current page, a change of category with a change of filters, and an inspection with a return to an earlier decision. A product family such as “shoes” can refer to an existing list of flats. A new search proposal using that name alone cannot remove the active budget.

The [protocol](protocol.json) records the model freeze, then a separate freeze for the [new requests](../../grounding_tasks.jsonl) before inference. Each of 104 shopping goals has a direct and a conversational ending in English and Chinese. The 416 sessions contain 1,020 turns and seven previously unused dialogue photos. Each session starts empty. All conditions use the same 1,200 simulated products, prices, inventory and ranker.

## Complete sessions

![Whole-session completion against prior versions and input interventions](completion.svg)

| Measure | Original model-led Qwen | Fourth policy | Fifth policy |
| --- | ---: | ---: | ---: |
| Full sample | 79/416 | 227/416 | 249/416 |
| Eight original families | 67/256 | 133/256 | 148/256 |
| Multiple turns | 43/296 | 167/296 | 187/296 |
| Two or more tools on the final turn | 11/132 | 80/132 | 83/132 |
| Both multiple turns and multiple final tools | 0/84 | 48/84 | 50/84 |
| Three or more final tools | 0/64 | 33/64 | 36/64 |
| Four final tools | 0/20 | 12/20 | 9/20 |
| Both histories with the same ending | 3/48 | 27/48 | 27/48 |
| All four forms of a goal | 4/104 | 25/104 | 30/104 |

Relative to the [fourth policy](../handoff/README.md), the fifth gained 5.3 percentage points overall (paired 95% bootstrap interval +0.5 to +9.8) and 6.8 points on multi-turn sessions (+0.6 to +12.8). The change on requests for at least two tools was +2.3 points (−3.9 to +10.2). The count for four tools fell. The bootstrap keeps all forms of a goal and both halves of a contrast together.

Half of the goals had a [decision combination](combinations.md) absent from the prior 688 bilingual evaluation goals. The fifth policy completed 138/208 sessions in that group, including 49/80 whose sequence of tools across turns was also new. The labels ignore changes to wording, products, prices and images when deciding which combinations are new. Individual actions and their combinations can still overlap the training curriculum.

## What depended on the model

- Running the fourth adapter on the fifth executor gave 238/416. The change from updating the executor was +2.6 points (+0.7 to +5.3). Updating the learned adapter added a further 2.6 points (−1.5 to +6.6). Only the first interval excludes zero.
- Removing model history on the last turn reduced multi-turn completion to 95/296. Keeping just the scene label recovered 133/296. On contrasting histories these controls passed 4/48 and 10/48 pairs respectively. The executor kept the full session and request.
- Hiding only the final message inside Qwen gave 47/416 overall and 6/132 for two or more requested tools. The slot parser and executor saw the original message. None of the 64 long programs passed with this intervention.
- There were 986 transformer calls during 992 text turns and 28 direct uploads. No planner calls failed or fell back to rules. Concurrent runs shared CPU resources. Of 804 turns with a protected price limit, 779 kept the bound and none returned out-of-range cards. The fourth policy had four out-of-range turns on these requests.

In `g-259` and `g-263`, a shopper looked up white sports shoes, chose among all three, asked about shoe 1, then compared 3 and 2. Both conversations ended with “在刚比较的两双鞋中，沿用我起初的标准选择。” The earlier preference for ratings led to 3. The earlier preference for a low price led to 2. Inspect the two recorded plans with `python -m scripts.inspect_planner --study grounding g-259 g-263`.

## Remaining errors

A miss on any step fails the session. In `g-389` the policy filtered the caps, picked the higher rated item within the right pair and opened its details. It skipped the requested comparison. In `g-337` only one of two positions survived a currency correction and an empty search. The shopper had to clarify again. Of 167 failed sessions, 34 had already failed before the final turn. The fifth policy passed 145/208 direct requests and 104/208 conversational ones.

The [regression replay](regression.md) passed 156 of the original 192 sessions, up from 77. That sample was available for development. Three of the 105 older scripted dialogues regressed. A short request for a recommendation triggered general help in two sessions. A third lost the reference image during a filter change. The recommendation error reproduced in the existing browser test. These failures motivated a [separate revision](../continuity/README.md).
