# Context and multi-step shopping plans

The backend and weights were frozen before the [new shopping requests](../../planning_tasks.jsonl). Each goal has a direct and a conversational ending in English and Chinese. Each session starts empty. The products are familiar and the requests, prices and inventory are synthetic.

## Complete sessions

| Group | Previous Qwen | Second context policy | Second adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- | --- |
| Broad | 85/256 | 141/256 | 149/256 | 163/256 | 138/256 | 159/256 |
| Contrasts | 15/96 | 47/96 | 51/96 | 61/96 | 22/96 | 34/96 |
| Longer programs | 0/64 | 35/64 | 38/64 | 49/64 | 36/64 | 47/64 |
| All sessions | 100/416 | 223/416 | 238/416 | 273/416 | 196/416 | 240/416 |
| All en | 67/208 | 121/208 | 127/208 | 139/208 | 99/208 | 123/208 |
| All zh | 33/208 | 102/208 | 111/208 | 134/208 | 97/208 | 117/208 |
| All direct | 54/208 | 131/208 | 138/208 | 156/208 | 113/208 | 137/208 |
| All conversational | 46/208 | 92/208 | 100/208 | 117/208 | 83/208 | 103/208 |
| All multi-turn sessions | 50/296 | 145/296 | 157/296 | 189/296 | 112/296 | 156/296 |
| At least three turns | 36/184 | 95/184 | 100/184 | 122/184 | 80/184 | 99/184 |
| At least two final tools | 11/120 | 69/120 | 75/120 | 89/120 | 60/120 | 78/120 |
| Four final tools | 0/16 | 5/16 | 7/16 | 11/16 | 10/16 | 11/16 |
| All four forms of a goal | 7/104 | 19/104 | 23/104 | 31/104 | 17/104 | 27/104 |
| Both histories correct | 5/48 | 19/48 | 22/48 | 28/48 | 9/48 | 17/48 |

The broad group includes 64 shopping goals in the same eight families as the [previous test](../transfer/final/scores.md). The two challenge groups measure different skills. Each contrast repeats the same ending with different preceding turns. The last row counts a pair only when both full sessions pass. Longer programs require at least three tools on the last turn. Every tool, setup turn, filter, reference, choice group, winner and annotated state must pass. An unnecessary extra operation fails a session.

## Broad group

| Group | Previous Qwen | Second context policy | Second adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- | --- |
| priority | 7/32 | 18/32 | 19/32 | 26/32 | 21/32 | 23/32 |
| dialogue | 5/32 | 21/32 | 21/32 | 17/32 | 16/32 | 18/32 |
| reference | 4/32 | 9/32 | 9/32 | 15/32 | 14/32 | 14/32 |
| compound | 9/32 | 24/32 | 27/32 | 28/32 | 21/32 | 28/32 |
| revision | 11/32 | 13/32 | 13/32 | 16/32 | 12/32 | 16/32 |
| limits | 14/32 | 16/32 | 16/32 | 16/32 | 16/32 | 16/32 |
| recovery | 11/32 | 16/32 | 20/32 | 21/32 | 14/32 | 20/32 |
| indirect | 24/32 | 24/32 | 24/32 | 24/32 | 24/32 | 24/32 |
| en | 56/128 | 77/128 | 79/128 | 86/128 | 69/128 | 82/128 |
| zh | 29/128 | 64/128 | 70/128 | 77/128 | 69/128 | 77/128 |
| direct | 48/128 | 82/128 | 85/128 | 94/128 | 78/128 | 91/128 |
| conversational | 37/128 | 59/128 | 64/128 | 69/128 | 60/128 | 68/128 |
| Multiple turns | 35/164 | 80/164 | 87/164 | 100/164 | 75/164 | 96/164 |
| 3+ turns | 21/96 | 50/96 | 51/96 | 63/96 | 53/96 | 59/96 |
| Choice | 11/60 | 37/60 | 39/60 | 46/60 | 36/60 | 42/60 |
| 2+ requested tools | 11/40 | 28/40 | 31/40 | 32/40 | 24/40 | 31/40 |
| All four forms | 6/64 | 16/64 | 19/64 | 20/64 | 15/64 | 18/64 |

## Paired change from each comparator to the context policy

| Comparator | Group | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | Broad | 82 | 81 | 3 | 90 | +30.5 | +22.7 to +38.3 |
| Previous Qwen | Contrasts | 15 | 46 | 0 | 35 | +47.9 | +34.4 to +61.5 |
| Previous Qwen | Longer programs | 0 | 49 | 0 | 15 | +76.6 | +67.2 to +85.9 |
| Previous Qwen | All sessions | 97 | 176 | 3 | 140 | +41.6 | +34.8 to +48.4 |
| Previous Qwen | Multi-turn | 48 | 141 | 2 | 105 | +47.0 | +39.1 to +54.8 |
| Previous Qwen | 2+ final tools | 11 | 78 | 0 | 31 | +65.0 | +56.2 to +74.2 |
| Second context policy | Broad | 134 | 29 | 7 | 86 | +8.6 | +3.1 to +14.5 |
| Second context policy | Contrasts | 46 | 15 | 1 | 34 | +14.6 | +5.2 to +25.0 |
| Second context policy | Longer programs | 33 | 16 | 2 | 13 | +21.9 | +10.9 to +32.8 |
| Second context policy | All sessions | 213 | 60 | 10 | 133 | +12.0 | +7.5 to +16.7 |
| Second context policy | Multi-turn | 137 | 52 | 8 | 99 | +14.9 | +9.1 to +20.8 |
| Second context policy | 2+ final tools | 67 | 22 | 2 | 29 | +16.7 | +9.5 to +24.1 |
| Second adapter, new executor | Broad | 142 | 21 | 7 | 86 | +5.5 | +0.4 to +10.9 |
| Second adapter, new executor | Contrasts | 50 | 11 | 1 | 34 | +10.4 | +3.1 to +17.7 |
| Second adapter, new executor | Longer programs | 36 | 13 | 2 | 13 | +17.2 | +7.8 to +28.1 |
| Second adapter, new executor | All sessions | 228 | 45 | 10 | 133 | +8.4 | +4.5 to +12.5 |
| Second adapter, new executor | Multi-turn | 149 | 40 | 8 | 99 | +10.8 | +5.5 to +16.4 |
| Second adapter, new executor | 2+ final tools | 73 | 16 | 2 | 29 | +11.7 | +5.2 to +18.5 |
| No model history | Broad | 135 | 28 | 3 | 90 | +9.8 | +5.5 to +14.8 |
| No model history | Contrasts | 22 | 39 | 0 | 35 | +40.6 | +21.9 to +59.4 |
| No model history | Longer programs | 36 | 13 | 0 | 15 | +20.3 | +7.8 to +34.4 |
| No model history | All sessions | 193 | 80 | 3 | 140 | +18.5 | +12.3 to +25.0 |
| No model history | Multi-turn | 109 | 80 | 3 | 104 | +26.0 | +18.1 to +34.3 |
| No model history | 2+ final tools | 60 | 29 | 0 | 31 | +24.2 | +13.4 to +34.7 |
| Scene label only | Broad | 158 | 5 | 1 | 92 | +1.6 | -0.4 to +3.9 |
| Scene label only | Contrasts | 34 | 27 | 0 | 35 | +28.1 | +10.4 to +49.0 |
| Scene label only | Longer programs | 47 | 2 | 0 | 15 | +3.1 | +0.0 to +9.4 |
| Scene label only | All sessions | 239 | 34 | 1 | 142 | +7.9 | +2.8 to +13.8 |
| Scene label only | Multi-turn | 155 | 34 | 1 | 106 | +11.1 | +4.0 to +19.0 |
| Scene label only | 2+ final tools | 78 | 11 | 0 | 31 | +9.2 | +0.9 to +18.0 |

These intervals use 10,000 paired bootstrap draws over goals, keeping all forms and both histories of each contrast together. They describe variation in the authored sample. They cannot estimate the production conversion rate.

## What changed in the challenge groups

| Policy | Both pass given two valid setups | Valid program setups | Program success given setup | Correct final tool order |
| --- | --- | --- | --- | --- |
| Previous Qwen | 5/18 | 56/64 | 0/56 | 0/64 |
| Second context policy | 19/34 | 62/64 | 35/62 | 42/64 |
| Second adapter, new executor | 22/38 | 64/64 | 38/64 | 42/64 |
| Context policy | 28/40 | 64/64 | 49/64 | 56/64 |
| No model history | 9/40 | 64/64 | 36/64 | 38/64 |
| Scene label only | 17/40 | 64/64 | 47/64 | 52/64 |

Second context policy runs the archived service from the [second sample](../followup/scores.md). Previous Qwen runs the restored service. The second adapter on the new executor uses the earlier Qwen readout and decoder with today's slot validation and service. The history interventions preserve every setup, the full original request, the validator and the actual catalog state. Only the learned policy's final input changes. No model history clears all history features, including the label. Scene label only keeps the old label while removing the richer session fields.

## All turns, including setup

| Policy | Turns | Text using Qwen | Forwards | Fallback or failure | Median text ms | Bound preserved | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | 936 | 900/908 | 900 | 0 | 165.4 | 594/636 | 1/636 |
| Second context policy | 936 | 900/908 | 900 | 0 | 169.4 | 604/636 | 1/636 |
| Second adapter, new executor | 936 | 899/908 | 899 | 0 | 179.5 | 611/636 | 1/636 |
| Context policy | 936 | 899/908 | 899 | 0 | 169.7 | 611/636 | 1/636 |
| No model history | 936 | 899/908 | 899 | 0 | 182.4 | 601/636 | 1/636 |
| Scene label only | 936 | 899/908 | 899 | 0 | 192.5 | 611/636 | 1/636 |

A hook counts Qwen forwards. Timings exclude loading and describe this CPU host. A reply can avoid returning an out-of-bound card by asking a question and still fail the task. Bounds are measured on explicitly annotated turns.

## First failure of every missed context-policy session

| Session | Goal | Language | Wording | Turn | Expected | Observed | Missed checks | Passed before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| g-019 | vote-shift | zh | direct | 2 | choose_product | choose_product | decision |  |
| g-020 | vote-shift | zh | conversational | 2 | choose_product | choose_product | decision |  |
| g-023 | another-line-same-vote | zh | direct | 1 | search_products | search_products | context, constraints |  |
| g-024 | another-line-same-vote | zh | conversational | 1 | search_products | search_products | context, constraints |  |
| g-026 | redraw-the-line | en | conversational | 3 | choose_product | choose_product | decision |  |
| g-028 | redraw-the-line | zh | conversational | 3 | choose_product | choose_product | decision |  |
| g-033 | graduation-present | en | direct | 1 | search_products | search_products | context, cards, constraints |  |
| g-034 | graduation-present | en | conversational | 1 | search_products | search_products | context, cards, constraints |  |
| g-036 | graduation-present | zh | conversational | 2 | ask_clarification | ask_clarification | scope |  |
| g-041 | keep-my-change | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-042 | keep-my-change | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-044 | keep-my-change | zh | conversational | 3 | choose_product | choose_product | decision |  |
| g-046 | decide-from-photo | en | conversational | 3 | choose_product | choose_product | decision |  |
| g-052 | unfinished-wishlist | zh | conversational | 1 | ask_clarification | ask_clarification | context, protected |  |
| g-053 | carry-the-color | en | direct | 2 | refine_search | refine_search | context |  |
| g-054 | carry-the-color | en | conversational | 2 | refine_search | refine_search | context |  |
| g-055 | carry-the-color | zh | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-058 | pound-sign-slip | en | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-060 | pound-sign-slip | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-063 | two-good-numbers | zh | direct | 1 | search_products | search_products | context |  |
| g-064 | two-good-numbers | zh | conversational | 1 | search_products | search_products | context |  |
| g-067 | which-one-came-last | zh | direct | 1 | search_products | search_products | context |  |
| g-068 | which-one-came-last | zh | conversational | 1 | search_products | search_products | context |  |
| g-074 | one-spot-further | en | conversational | 3 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-075 | one-spot-further | zh | direct | 1 | search_products | search_products | context, constraints |  |
| g-076 | one-spot-further | zh | conversational | 1 | search_products | search_products | context, constraints |  |
| g-077 | come-back-to-the-verdict | en | direct | 3 | get_product_details | get_product_details | reference |  |
| g-078 | come-back-to-the-verdict | en | conversational | 3 | get_product_details | get_product_details | reference |  |
| g-079 | come-back-to-the-verdict | zh | direct | 1 | search_products | search_products | context |  |
| g-080 | come-back-to-the-verdict | zh | conversational | 1 | search_products | search_products | context |  |
| g-082 | the-one-left-behind | en | conversational | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-084 | the-one-left-behind | zh | conversational | 3 | get_product_details | get_product_details | reference |  |
| g-089 | card-that-isnt-there | en | direct | 1 | search_products | search_products | context |  |
| g-090 | card-that-isnt-there | en | conversational | 1 | search_products | search_products | context |  |
| g-091 | card-that-isnt-there | zh | direct | 1 | search_products | search_products | context |  |
| g-092 | card-that-isnt-there | zh | conversational | 1 | search_products | search_products | context |  |
| g-093 | two-sides-of-center | en | direct | 3 | compare_products | compare_products | reference |  |
| g-095 | two-sides-of-center | zh | direct | 3 | compare_products | compare_products | reference |  |
| g-100 | leather-for-the-office | zh | conversational | 1 | search_products compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints, protected |  |
| g-102 | warm-knits | en | conversational | 1 | search_products get_product_details | search_products get_product_details | context, constraints |  |
| g-110 | throw-in-some-running-pants | en | conversational | 1 | search_products choose_product | search_products choose_product | context, constraints |  |
| g-114 | only-available-ones | en | conversational | 2 | refine_search get_product_details | get_product_details | tool_sequence, context |  |
| g-134 | a-new-matching-item | en | conversational | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-136 | a-new-matching-item | zh | conversational | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-138 | two-options-are-fine | en | conversational | 2 | refine_search | refine_search | context | yes |
| g-140 | two-options-are-fine | zh | conversational | 2 | refine_search | refine_search | context | yes |
| g-142 | replace-one-color | en | conversational | 3 | refine_search | refine_search | context, constraints |  |
| g-144 | replace-one-color | zh | conversational | 3 | refine_search | refine_search | context |  |
| g-145 | no-ceiling-anymore | en | direct | 2 | refine_search | refine_search | context |  |
| g-146 | no-ceiling-anymore | en | conversational | 2 | refine_search | refine_search | context |  |
| g-147 | no-ceiling-anymore | zh | direct | 2 | refine_search | refine_search | context |  |
| g-148 | no-ceiling-anymore | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-149 | lose-the-shade | en | direct | 3 | refine_search | get_product_details | tool_sequence, context |  |
| g-150 | lose-the-shade | en | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-151 | lose-the-shade | zh | direct | 3 | refine_search | refine_search | context |  |
| g-154 | new-budget-same-image | en | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-158 | break-away-from-photo | en | conversational | 3 | search_products | search_products | context, constraints |  |
| g-160 | break-away-from-photo | zh | conversational | 3 | search_products | refine_search | tool_sequence, context, constraints |  |
| g-164 | rebate-window | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-168 | award-range | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-169 | not-that-high | en | direct | 1 | search_products | search_products | context, constraints | yes |
| g-170 | not-that-high | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-172 | not-that-high | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-173 | photo-shoot-fund | en | direct | 1 | search_products | search_products | context, constraints, protected, outside |  |
| g-174 | photo-shoot-fund | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-175 | photo-shoot-fund | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-176 | photo-shoot-fund | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-177 | second-thought-on-timepiece | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-178 | second-thought-on-timepiece | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-179 | second-thought-on-timepiece | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-180 | second-thought-on-timepiece | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-183 | flat-price-souvenir | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-184 | flat-price-souvenir | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-188 | exchange-rate-question | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-200 | two-ideas-for-evening | zh | conversational | 1 | search_products try_alternative | search_products | tool_sequence, observations |  |
| g-201 | a-little-wiggle-room | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-203 | a-little-wiggle-room | zh | direct | 2 | refine_search | decline | tool_sequence, context, cards, constraints |  |
| g-204 | a-little-wiggle-room | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-205 | let-it-go | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-208 | let-it-go | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-216 | count-me-out | zh | conversational | 2 | decline | ask_clarification | tool_sequence, context, no_match |  |
| g-219 | need-to-think-about-it | zh | direct | 2 | ask_clarification | decline | tool_sequence, context, no_match |  |
| g-221 | finish-the-shortlist | en | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-222 | finish-the-shortlist | en | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-224 | finish-the-shortlist | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-226 | no-loops-needed | en | conversational | 1 | search_products | search_products | context, intent |  |
| g-227 | no-loops-needed | zh | direct | 1 | search_products | search_products | intent |  |
| g-229 | school-run-load | en | direct | 1 | search_products | search_products | context, intent |  |
| g-231 | school-run-load | zh | direct | 1 | search_products | search_products | intent |  |
| g-242 | between-feet-and-trainers | en | conversational | 1 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, intent |  |
| g-254 | restore-the-shine | en | conversational | 1 | search_products | search_products | intent |  |
| g-255 | restore-the-shine | zh | direct | 1 | search_products | search_products | intent |  |
| g-256 | restore-the-shine | zh | conversational | 1 | search_products | search_products | intent |  |
| g-258 | earlier-rule-after-a-question-a | en | conversational | 4 | choose_product | choose_product get_product_details | tool_sequence, decision |  |
| g-266 | alternative-rule-on-another-page-a | en | conversational | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-270 | alternative-rule-on-another-page-b | en | conversational | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-274 | a-test-for-another-pair-a | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-278 | a-test-for-another-pair-b | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-284 | scope-for-a-better-score-a | zh | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-288 | scope-for-a-better-score-b | zh | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-291 | order-reverses-the-answer-a | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, cards, constraints |  |
| g-292 | order-reverses-the-answer-a | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, cards, constraints |  |
| g-295 | order-reverses-the-answer-b | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, cards, constraints |  |
| g-296 | order-reverses-the-answer-b | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, cards, constraints |  |
| g-297 | one-position-back-a | en | direct | 1 | search_products | search_products | context |  |
| g-298 | one-position-back-a | en | conversational | 1 | search_products | search_products | context |  |
| g-299 | one-position-back-a | zh | direct | 1 | search_products | search_products | context, cards, constraints |  |
| g-300 | one-position-back-a | zh | conversational | 1 | search_products | search_products | context, cards, constraints |  |
| g-301 | one-position-back-b | en | direct | 1 | search_products | search_products | context |  |
| g-302 | one-position-back-b | en | conversational | 1 | search_products | search_products | context |  |
| g-303 | one-position-back-b | zh | direct | 1 | search_products | search_products | context, cards, constraints |  |
| g-304 | one-position-back-b | zh | conversational | 1 | search_products | search_products | context, cards, constraints |  |
| g-305 | open-card-and-the-last-a | en | direct | 2 | get_product_details | search_products get_product_details | tool_sequence, reference, context, constraints |  |
| g-306 | open-card-and-the-last-a | en | conversational | 2 | get_product_details | search_products get_product_details | tool_sequence, reference, context, constraints |  |
| g-308 | open-card-and-the-last-a | zh | conversational | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-309 | open-card-and-the-last-b | en | direct | 3 | compare_products | compare_products | reference |  |
| g-310 | open-card-and-the-last-b | en | conversational | 3 | compare_products | compare_products | reference |  |
| g-312 | open-card-and-the-last-b | zh | conversational | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-329 | repair-the-anchor-instead-a | en | direct | 3 | find_similar | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-333 | repair-the-anchor-instead-b | en | direct | 3 | find_cheaper | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-341 | budget-repair-keeps-the-verb-b | en | direct | 2 | refine_search compare_products | refine_search | tool_sequence, reference |  |
| g-342 | budget-repair-keeps-the-verb-b | en | conversational | 2 | refine_search compare_products | refine_search | tool_sequence, reference |  |
| g-343 | budget-repair-keeps-the-verb-b | zh | direct | 2 | refine_search compare_products | refine_search | tool_sequence, reference |  |
| g-344 | budget-repair-keeps-the-verb-b | zh | conversational | 2 | refine_search compare_products | refine_search | tool_sequence, reference |  |
| g-345 | resume-which-two-a | en | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-348 | resume-which-two-a | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-349 | resume-which-two-b | en | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-352 | resume-which-two-b | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-355 | concert-on-the-lawn | zh | direct | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-358 | colleague-retirement | en | conversational | 1 | search_products choose_product get_product_details | search_products compare_products choose_product get_product_details | tool_sequence |  |
| g-364 | last-minute-flight | zh | conversational | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |  |
| g-366 | night-class | en | conversational | 1 | search_products compare_products choose_product | search_products compare_products choose_product | context, constraints |  |
| g-368 | night-class | zh | conversational | 1 | search_products compare_products choose_product | search_products ask_clarification | tool_sequence, context, decision, compare_products |  |
| g-374 | two-different-straps | en | conversational | 1 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product get_product_details | context |  |
| g-380 | winter-uniform | zh | conversational | 1 | search_products compare_products choose_product | search_products ask_clarification | tool_sequence, context, decision, compare_products |  |
| g-386 | two-changes-to-the-pool | en | conversational | 3 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product get_product_details | context, constraints |  |
| g-388 | two-changes-to-the-pool | zh | conversational | 3 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product get_product_details | context, constraints |  |
| g-394 | looking-beyond-the-first-page | en | conversational | 2 | show_more compare_products choose_product get_product_details | show_more ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-402 | at-the-dance | en | conversational | 2 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, decision, compare_products, get_product_details |  |
| g-409 | tight-shipping-deadline | en | direct | 2 | refine_search compare_products choose_product | refine_search compare_products choose_product | context |  |
| g-412 | tight-shipping-deadline | zh | conversational | 2 | refine_search compare_products choose_product | compare_products choose_product | tool_sequence, context, decision |  |
| g-413 | deferred-steps-for-the-trip | en | direct | 2 | refine_search compare_products choose_product | refine_search compare_products choose_product | decision, compare_products |  |
| g-415 | deferred-steps-for-the-trip | zh | direct | 2 | refine_search compare_products choose_product | refine_search compare_products choose_product | decision |  |
