# Changing categories and remembering earlier choices

[Session scores](scores.md) · [New sequences](combinations.md) · [One product or two](routing.md) · [Message intervention](ablation.md) · [Regression](regression.md) · [Model design](../../../docs/model-policy.md)

A shopper looking for a wallet mentions a belt. They might want the wallet to match the belt’s color, to cost less than the same limit, or to share a single budget with the belt. Several pages later the shopper may return to belts and ask for a recommendation using the criterion they gave at the start.

The [seventh policy](../../../backend/context_policy.py) learns which item is the target, which constraints to transfer and when to request a shopping list. A search can retain its first and latest decision criteria. The [service](../../../backend/dialogue.py) stores up to four earlier single-category text searches per session. A return retrieves a new list. Positions from a different page cannot identify products on it.

## How we tested generalization

The [protocol](protocol.json) records two freezes. We fixed the model, training data, catalog, scorer and evaluation code before writing the [requests](../../topics_tasks.jsonl). We then checked the labels against unranked inventory and sealed the requests before running the planner. Earlier evaluations informed the design. All compared versions ran on the same 1,200 simulated products with CLIP retrieval and guarded LambdaMART.

- **104 goals, 416 sessions, 2,376 turns.** Each goal has a direct and a conversational ending in English and Chinese. The two styles share their setup within a language. Twelve pairs of goals share an identical ending after different histories. A session passes only if every turn passes, including intermediate actions, positions, filters and product facts. One early failure can invalidate the whole session.
- **57 goals with a category change, 24 with a return.** A change begins when the expected category set is disjoint from the previous one. A return revisits an earlier set. A session that mentions a prior product only as the source of a filter can also be a change. The 61 goals with five or more turns include 36 that change categories and 25 that stay in one. Thirteen goals run for 13 to 15 turns, past the ten-exchange transcript limit.
- **1,180 distinct normalized messages.** The check ignores punctuation, whitespace, case and changes of digits. It found no match against 135,149 earlier templates, including training and development inputs. Five photos were new to the dialogue tests. They are catalog photos, so matching the original item does not test retrieval from real customer images.
- **91 goals with new decision combinations.** For 81 of them even the ordered tools and turn boundaries differed from the 896 earlier bilingual evaluation goals. The [combination analysis](combinations.md) ignores changes to product names, prices, colors, photos and wording. Different goals can share the same combination.

## Whole-session completion

![Complete sessions for the original, sixth and seventh policies and two interventions](completion.svg)

| Scored sessions | Before topic memory | Seventh policy | Seventh policy, recent state only |
| --- | ---: | ---: | ---: |
| All | 99/416 | 257/416 | 141/416 |
| Changed category | 10/228 | 144/228 | 54/228 |
| Returned to a category | 1/96 | 55/96 | 10/96 |
| At least 5 turns | 22/244 | 132/244 | 33/244 |
| At least 7 turns | 9/140 | 63/140 | 20/140 |
| At least 12 turns | 0/52 | 19/52 | 2/52 |
| At least 5 turns with a change | 0/144 | 85/144 | 12/144 |
| At least 5 turns within one category | 22/100 | 47/100 | 21/100 |

The sixth and seventh services completed 23.8% and 61.8% of the same sessions. The seventh gained 168 and lost 10. The paired difference was **+38.0 percentage points** (95% bootstrap interval +28.7 to +47.0, keeping each goal and both sides of a contrast together). Thirty-six of the 104 goals passed all four forms. Individual turns passed 2,046/2,376 times. The full-session score is stricter.

Leaving the sixth decision model in place while updating the execution code raised completion from 99 to 109 sessions. With the seventh decision model on that executor, 257 sessions passed. The second change gained 158 and lost 10 (+35.6 percentage points, paired interval +26.5 to +44.5). It changes the learned outputs, decoder and state available to the model together. It does not isolate the training examples alone.

A switch, a return and a final choice measure different skills. In sessions where both planners had completed every prior turn correctly, the first switch passed 176/204 vs 194/204. At the first return the difference was 1/60 vs 50/60. Restricting the comparison to surviving histories selects easier sessions. For the 52 longest sessions the seventh policy failed before the final message 32 times, then missed the final action order once among the remaining 20 sessions.

Two controls leave the full state available to the executor. Removing all history only from the final model input yielded 172/416 passes. Keeping the scene label alone yielded 180. The full 257 included 94 gains and nine losses against the no-history control.

The **recent state only** intervention keeps the full setup. On the last model decision and its execution it removes previous categories, the initial preference, the first comparison and the prior choice group. The current page, filters, latest preference, latest comparison, focus and winner are still available. The full version gained 116 sessions and lost none against this intervention. These fields changed together, so we cannot credit any single field with that gain.

The local Qwen model processed 2,352 of 2,356 text turns with one forward each and no fallback. There were 20 image turns. In a separate [intervention](ablation.md), clearing only the final shopper message inside Qwen left 25/416 passes. The executor and literal evidence still had the real request. This test measures how much this system relies on the text entering the transformer.

## What was unfamiliar

Of 94 distinct directed category changes, 91 were absent from earlier dialogue tasks. Of the 79 unordered pairs of individual product types, 13 did not occur together in a training request. The 16 goals containing at least one such pair produced 64 sessions. The sixth service completed none and the seventh completed 48. Adding the active product type reduced that number to one. Adding randomly sampled background history reduced it to zero. The lexical audit expands broad product families and can miss a paraphrase. The generalization claim concerns new requests and conversations over a known catalog.

## Failure analysis

The seventh policy returned at least one out-of-range item on **4 of 1,880 turns with an annotated price constraint**. The two distinct errors each occurred in both versions of the same setup. In `g-025` and `g-026`, a lowered spending cap was parsed as a hat, leaving a previous ceiling active. In `g-147` and `g-148`, a product description intervened between a price and the clause excluding the endpoint. A price equal to that endpoint was accepted. Both failures are included in these results.

Other misses included confusing a pair of products with a single pair of gloves, treating the word “first” in a sequence of actions as a product number, and failing to restore an edited budget after changing categories. The [regression report](regression.md) covers older requests that were available during development. On the sixth study's 416 sessions the seventh service passed 308, up from 263 with 51 gains and six losses.

This archive stays fixed. The [next study](../retention/README.md) examines changes motivated by these errors with a new set of requests. Its replay of these 416 sessions is a regression test.

## One product or two

The [separate test](routing.md) has eight pairs of goals, each with four language and style variants. The two histories in a pair are identical. Each ending mentions both products. One asks to borrow only certain filters. The other asks for both products within one budget. A list must contain one available item of each type in order, within the total cap. These sessions are excluded from the 416 above.

| Full sessions or matched pairs | Sixth policy | Seventh policy |
| --- | ---: | ---: |
| Transfer selected filters | 0/32 | 32/32 |
| Get both items | 29/32 | 28/32 |
| Both endings correct for the same setup | 0/32 | 28/32 |
| Final requests reaching Qwen | 9/64 | 64/64 |

The earlier service could start planning a shopping list before calling Qwen. The new model chose single-item search on all 32 transfer requests. Of the 32 requests for both items, it chose a list on 30. On `g-029` and `g-040`, it proposed a single-item search and the service asked for clarification. On `g-022` and `g-056` the model selected a bundle but the list parser could not validate the proposed shopping list. Overall the new policy gained 32 complete sessions and lost one in this test. The 64 sessions share only eight underlying product pairs.
