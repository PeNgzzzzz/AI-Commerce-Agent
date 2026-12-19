# Context and multi-step shopping plans

The backend and weights were frozen before the [new shopping requests](../../continuity_tasks.jsonl). Each goal has a direct and a conversational ending in English and Chinese. Each session starts empty. The products are familiar and the requests, prices and inventory are synthetic.

## Complete sessions

| Group | Previous Qwen | Fifth context policy | Fifth adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- | --- |
| Broad | 78/256 | 144/256 | 144/256 | 150/256 | 101/256 | 137/256 |
| Contrasts | 12/96 | 67/96 | 67/96 | 66/96 | 12/96 | 30/96 |
| Longer programs | 0/64 | 47/64 | 49/64 | 47/64 | 34/64 | 37/64 |
| All sessions | 90/416 | 258/416 | 260/416 | 263/416 | 147/416 | 204/416 |
| All en | 56/208 | 131/208 | 133/208 | 132/208 | 76/208 | 104/208 |
| All zh | 34/208 | 127/208 | 127/208 | 131/208 | 71/208 | 100/208 |
| All direct | 53/208 | 149/208 | 149/208 | 146/208 | 83/208 | 116/208 |
| All conversational | 37/208 | 109/208 | 111/208 | 117/208 | 64/208 | 88/208 |
| All multi-turn sessions | 58/296 | 188/296 | 189/296 | 192/296 | 76/296 | 133/296 |
| At least three turns | 44/232 | 139/232 | 140/232 | 140/232 | 63/232 | 106/232 |
| At least two final tools | 6/132 | 99/132 | 101/132 | 104/132 | 57/132 | 62/132 |
| Four final tools | 0/24 | 16/24 | 16/24 | 17/24 | 13/24 | 13/24 |
| All four forms of a goal | 6/104 | 32/104 | 34/104 | 33/104 | 11/104 | 21/104 |
| Both histories correct | 4/48 | 33/48 | 33/48 | 32/48 | 4/48 | 14/48 |

The broad group includes 64 shopping goals in the same eight families as the [previous test](../transfer/final/scores.md). The two challenge groups measure different skills. Each contrast repeats the same ending with different preceding turns. The last row counts a pair only when both full sessions pass. Longer programs require at least three tools on the last turn. Every tool, setup turn, filter, reference, choice group, winner and annotated state must pass. An unnecessary extra operation fails a session.

## Broad group

| Group | Previous Qwen | Fifth context policy | Fifth adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- | --- |
| priority | 12/32 | 18/32 | 18/32 | 15/32 | 9/32 | 12/32 |
| dialogue | 5/32 | 20/32 | 20/32 | 20/32 | 11/32 | 20/32 |
| reference | 13/32 | 21/32 | 21/32 | 27/32 | 18/32 | 24/32 |
| compound | 4/32 | 20/32 | 20/32 | 23/32 | 18/32 | 21/32 |
| revision | 6/32 | 10/32 | 10/32 | 10/32 | 2/32 | 9/32 |
| limits | 9/32 | 10/32 | 10/32 | 10/32 | 10/32 | 10/32 |
| recovery | 13/32 | 28/32 | 28/32 | 28/32 | 16/32 | 24/32 |
| indirect | 16/32 | 17/32 | 17/32 | 17/32 | 17/32 | 17/32 |
| en | 47/128 | 72/128 | 72/128 | 74/128 | 51/128 | 68/128 |
| zh | 31/128 | 72/128 | 72/128 | 76/128 | 50/128 | 69/128 |
| direct | 47/128 | 81/128 | 81/128 | 83/128 | 58/128 | 78/128 |
| conversational | 31/128 | 63/128 | 63/128 | 67/128 | 43/128 | 59/128 |
| Multiple turns | 46/164 | 95/164 | 95/164 | 100/164 | 51/164 | 87/164 |
| 3+ turns | 32/132 | 69/132 | 69/132 | 75/132 | 39/132 | 62/132 |
| Choice | 13/56 | 30/56 | 30/56 | 30/56 | 20/56 | 25/56 |
| 2+ requested tools | 6/40 | 28/40 | 28/40 | 31/40 | 22/40 | 25/40 |
| All four forms | 6/64 | 18/64 | 18/64 | 18/64 | 8/64 | 14/64 |

## Paired change from each comparator to the context policy

| Comparator | Group | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | Broad | 71 | 79 | 7 | 99 | +28.1 | +19.1 to +37.5 |
| Previous Qwen | Contrasts | 12 | 54 | 0 | 30 | +56.2 | +39.6 to +72.9 |
| Previous Qwen | Longer programs | 0 | 47 | 0 | 17 | +73.4 | +59.4 to +84.4 |
| Previous Qwen | All sessions | 83 | 180 | 7 | 146 | +41.6 | +33.7 to +49.3 |
| Previous Qwen | Multi-turn | 51 | 141 | 7 | 97 | +45.3 | +35.3 to +55.0 |
| Previous Qwen | 2+ final tools | 5 | 99 | 1 | 27 | +74.2 | +62.1 to +84.3 |
| Fifth context policy | Broad | 136 | 14 | 8 | 98 | +2.3 | -2.0 to +7.0 |
| Fifth context policy | Contrasts | 58 | 8 | 9 | 21 | -1.0 | -14.6 to +10.4 |
| Fifth context policy | Longer programs | 42 | 5 | 5 | 12 | +0.0 | -10.9 to +9.4 |
| Fifth context policy | All sessions | 236 | 27 | 22 | 131 | +1.2 | -3.1 to +5.4 |
| Fifth context policy | Multi-turn | 169 | 23 | 19 | 85 | +1.4 | -4.5 to +7.0 |
| Fifth context policy | 2+ final tools | 94 | 10 | 5 | 23 | +3.8 | -2.4 to +10.0 |
| Fifth adapter, new executor | Broad | 136 | 14 | 8 | 98 | +2.3 | -2.0 to +7.0 |
| Fifth adapter, new executor | Contrasts | 58 | 8 | 9 | 21 | -1.0 | -14.6 to +10.4 |
| Fifth adapter, new executor | Longer programs | 44 | 3 | 5 | 12 | -3.1 | -12.5 to +6.2 |
| Fifth adapter, new executor | All sessions | 238 | 25 | 22 | 131 | +0.7 | -3.6 to +5.0 |
| Fifth adapter, new executor | Multi-turn | 170 | 22 | 19 | 85 | +1.0 | -4.9 to +6.7 |
| Fifth adapter, new executor | 2+ final tools | 96 | 8 | 5 | 23 | +2.3 | -4.2 to +8.6 |
| No model history | Broad | 101 | 49 | 0 | 106 | +19.1 | +12.5 to +26.2 |
| No model history | Contrasts | 12 | 54 | 0 | 30 | +56.2 | +36.5 to +75.0 |
| No model history | Longer programs | 33 | 14 | 1 | 16 | +20.3 | +4.7 to +39.1 |
| No model history | All sessions | 146 | 117 | 1 | 152 | +27.9 | +20.2 to +35.7 |
| No model history | Multi-turn | 75 | 117 | 1 | 103 | +39.2 | +29.7 to +48.4 |
| No model history | 2+ final tools | 56 | 48 | 1 | 27 | +35.6 | +18.5 to +51.6 |
| Scene label only | Broad | 136 | 14 | 1 | 105 | +5.1 | +1.6 to +9.8 |
| Scene label only | Contrasts | 30 | 36 | 0 | 30 | +37.5 | +16.7 to +60.4 |
| Scene label only | Longer programs | 37 | 10 | 0 | 17 | +15.6 | +3.1 to +31.2 |
| Scene label only | All sessions | 203 | 60 | 1 | 152 | +14.2 | +7.5 to +21.6 |
| Scene label only | Multi-turn | 132 | 60 | 1 | 103 | +19.9 | +11.0 to +29.9 |
| Scene label only | 2+ final tools | 62 | 42 | 0 | 28 | +31.8 | +14.5 to +48.6 |

These intervals use 10,000 paired bootstrap draws over goals, keeping all forms and both histories of each contrast together. They describe variation in the authored sample. They cannot estimate the production conversion rate.

## What changed in the challenge groups

| Policy | Both pass given two valid setups | Valid program setups | Program success given setup | Correct final tool order |
| --- | --- | --- | --- | --- |
| Previous Qwen | 4/20 | 54/64 | 0/54 | 0/64 |
| Fifth context policy | 33/44 | 64/64 | 47/64 | 53/64 |
| Fifth adapter, new executor | 33/44 | 64/64 | 49/64 | 53/64 |
| Context policy | 32/42 | 64/64 | 47/64 | 52/64 |
| No model history | 4/42 | 64/64 | 34/64 | 38/64 |
| Scene label only | 14/42 | 64/64 | 37/64 | 42/64 |

Fifth context policy runs the archived service from the [fifth sample](../grounding/scores.md). Previous Qwen runs the restored service. The fifth adapter on the new executor uses the earlier Qwen readout and decoder with today's slot validation and service. The history interventions preserve every setup, the full original request, the validator and the actual catalog state. Only the learned policy's final input changes. No model history clears all history features, including the label. Scene label only keeps the old label while removing the richer session fields.

## All turns, including setup

| Policy | Turns | Text using Qwen | Forwards | Fallback or failure | Median text ms | Bound preserved | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | 1060 | 1006/1024 | 1006 | 0 | 240.9 | 735/804 | 4/804 |
| Fifth context policy | 1060 | 1007/1024 | 1007 | 0 | 313.6 | 774/804 | 2/804 |
| Fifth adapter, new executor | 1060 | 1008/1024 | 1008 | 0 | 314.3 | 774/804 | 2/804 |
| Context policy | 1060 | 1008/1024 | 1008 | 0 | 240.0 | 775/804 | 2/804 |
| No model history | 1060 | 1008/1024 | 1008 | 0 | 278.9 | 768/804 | 2/804 |
| Scene label only | 1060 | 1008/1024 | 1008 | 0 | 288.2 | 775/804 | 2/804 |

A hook counts Qwen forwards. Timings exclude loading and describe this CPU host. A reply can avoid returning an out-of-bound card by asking a question and still fail the task. Bounds are measured on explicitly annotated turns.

## First failure of every missed context-policy session

| Session | Goal | Language | Wording | Turn | Expected | Observed | Missed checks | Passed before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| g-005 | somebody-else-is-paying | en | direct | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-006 | somebody-else-is-paying | en | conversational | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-009 | daypack-after-a-revision | en | direct | 4 | compare_products | refine_search compare_products | tool_sequence, reference |  |
| g-010 | daypack-after-a-revision | en | conversational | 4 | compare_products | refine_search compare_products | tool_sequence, reference | yes |
| g-011 | daypack-after-a-revision | zh | direct | 5 | choose_product | choose_product | decision |  |
| g-013 | next-display-case | en | direct | 3 | show_more | show_more get_product_details | tool_sequence |  |
| g-014 | next-display-case | en | conversational | 3 | show_more | show_more get_product_details | tool_sequence |  |
| g-015 | next-display-case | zh | direct | 3 | show_more | get_product_details | tool_sequence, pagination, context |  |
| g-016 | next-display-case | zh | conversational | 3 | show_more | get_product_details | tool_sequence, pagination, context |  |
| g-017 | side-pockets-only | en | direct | 3 | get_product_details | get_product_details | reference | yes |
| g-018 | side-pockets-only | en | conversational | 3 | get_product_details | get_product_details | reference | yes |
| g-021 | ignore-the-sticker | en | direct | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-023 | ignore-the-sticker | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-024 | ignore-the-sticker | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-025 | the-complete-rail | en | direct | 3 | choose_product | choose_product get_product_details | tool_sequence, decision |  |
| g-029 | leave-out-the-corner | en | direct | 3 | choose_product | refine_search ask_clarification | tool_sequence, decision, context, constraints |  |
| g-030 | leave-out-the-corner | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-034 | wedding-band-stall | en | conversational | 3 | ask_clarification | get_product_details | tool_sequence, context, cards |  |
| g-043 | confirm-a-criterion-after-switching | zh | direct | 2 | refine_search | refine_search | context, constraints |  |
| g-044 | confirm-a-criterion-after-switching | zh | conversational | 2 | refine_search | refine_search | context, constraints |  |
| g-045 | price-before-a-flight | en | direct | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-046 | price-before-a-flight | en | conversational | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-047 | price-before-a-flight | zh | direct | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-048 | price-before-a-flight | zh | conversational | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-050 | no-item-yet | en | conversational | 1 | ask_clarification | search_products | tool_sequence, context |  |
| g-058 | two-budgets-then-one | en | conversational | 3 | refine_search | refine_search | context, cards, constraints |  |
| g-059 | two-budgets-then-one | zh | direct | 2 | ask_clarification | refine_search | tool_sequence, context, cards |  |
| g-060 | two-budgets-then-one | zh | conversational | 2 | ask_clarification | refine_search | tool_sequence, context, cards |  |
| g-061 | numbers-on-the-tags | en | direct | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-069 | holiday-bag-runner-up | en | direct | 4 | get_product_details | get_product_details | reference | yes |
| g-071 | holiday-bag-runner-up | zh | direct | 4 | get_product_details | choose_product | tool_sequence, reference |  |
| g-072 | holiday-bag-runner-up | zh | conversational | 4 | get_product_details | get_product_details | reference |  |
| g-088 | close-to-the-photo-or-the-card | zh | conversational | 4 | find_similar | refine_search | tool_sequence, reference, cards |  |
| g-090 | bag-beyond-view | en | conversational | 3 | ask_clarification | show_more ask_clarification | tool_sequence, context, cards | yes |
| g-098 | kitchen-clock-at-a-glance | en | conversational | 1 | search_products compare_products | search_products ask_clarification | tool_sequence, reference, context |  |
| g-100 | kitchen-clock-at-a-glance | zh | conversational | 1 | search_products compare_products | search_products ask_clarification | tool_sequence, reference, context |  |
| g-106 | first-salary-shopping | en | conversational | 1 | search_products choose_product | search_products ask_clarification | tool_sequence, decision, context |  |
| g-112 | anniversary-shortlist | zh | conversational | 1 | search_products choose_product | search_products ask_clarification | tool_sequence, decision, context |  |
| g-121 | it-will-have-to-be-silver | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints | yes |
| g-122 | it-will-have-to-be-silver | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-123 | it-will-have-to-be-silver | zh | direct | 2 | choose_product | choose_product | decision |  |
| g-124 | it-will-have-to-be-silver | zh | conversational | 2 | choose_product | choose_product | decision |  |
| g-125 | a-different-score-wins | en | direct | 3 | choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, get_product_details |  |
| g-130 | all-but-the-laptop | en | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-132 | all-but-the-laptop | zh | conversational | 3 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints, protected |  |
| g-134 | match-my-footwear | en | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-136 | match-my-footwear | zh | conversational | 3 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints |  |
| g-137 | one-form-two-items | en | direct | 3 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints, protected |  |
| g-138 | one-form-two-items | en | conversational | 3 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints, protected |  |
| g-139 | one-form-two-items | zh | direct | 3 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints, protected |  |
| g-140 | one-form-two-items | zh | conversational | 3 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints, protected |  |
| g-141 | broaden-the-palette | en | direct | 2 | refine_search | refine_search | context |  |
| g-143 | broaden-the-palette | zh | direct | 2 | refine_search | refine_search | context | yes |
| g-144 | broaden-the-palette | zh | conversational | 2 | refine_search | refine_search | context |  |
| g-146 | keep-the-figure-on-the-form | en | conversational | 3 | refine_search | refine_search | context |  |
| g-147 | keep-the-figure-on-the-form | zh | direct | 3 | refine_search | refine_search | context |  |
| g-148 | keep-the-figure-on-the-form | zh | conversational | 3 | refine_search | refine_search | context |  |
| g-149 | start-with-a-wider-range | en | direct | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-151 | start-with-a-wider-range | zh | direct | 3 | refine_search | refine_search | context |  |
| g-152 | start-with-a-wider-range | zh | conversational | 3 | refine_search | refine_search | context |  |
| g-154 | still-from-my-snapshot | en | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-157 | abandon-the-picture | en | direct | 2 | refine_search | refine_search | context |  |
| g-158 | abandon-the-picture | en | conversational | 2 | refine_search | refine_search | context |  |
| g-159 | abandon-the-picture | zh | direct | 2 | refine_search | refine_search | context |  |
| g-160 | abandon-the-picture | zh | conversational | 2 | refine_search | refine_search | context |  |
| g-162 | gift-eligibility | en | conversational | 1 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints, protected |  |
| g-164 | gift-eligibility | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-165 | belt-shade-band | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-166 | belt-shade-band | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-168 | belt-shade-band | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-169 | no-bottom-shelf | en | direct | 1 | search_products | search_products | context, constraints, protected, outside |  |
| g-170 | no-bottom-shelf | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-171 | no-bottom-shelf | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-172 | no-bottom-shelf | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-173 | change-of-mind-while-typing | en | direct | 1 | search_products | search_products | context |  |
| g-174 | change-of-mind-while-typing | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-175 | change-of-mind-while-typing | zh | direct | 1 | search_products | search_products | context |  |
| g-176 | change-of-mind-while-typing | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-178 | same-as-the-display | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-179 | same-as-the-display | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-180 | same-as-the-display | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-181 | cross-off-costly-pairs | en | direct | 1 | search_products | search_products | context, constraints, protected, outside |  |
| g-182 | cross-off-costly-pairs | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-183 | cross-off-costly-pairs | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-184 | cross-off-costly-pairs | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-188 | allowance-from-madrid | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-190 | suggested-spend | en | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-203 | break-the-bank | zh | direct | 2 | refine_search | refine_search | context, cards, constraints |  |
| g-204 | break-the-bank | zh | conversational | 2 | refine_search | refine_search | context, cards, constraints |  |
| g-210 | school-uniform-color | en | conversational | 2 | ask_clarification | refine_search | tool_sequence, context, no_match |  |
| g-213 | use-the-whole-coupon | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-228 | concert-merch | zh | conversational | 1 | search_products | search_products | intent |  |
| g-229 | tiny-charms | en | direct | 1 | search_products | search_products | intent |  |
| g-231 | tiny-charms | zh | direct | 1 | search_products | search_products | intent |  |
| g-232 | tiny-charms | zh | conversational | 1 | search_products | search_products | intent |  |
| g-233 | first-marathon | en | direct | 1 | search_products | search_products | intent |  |
| g-235 | first-marathon | zh | direct | 1 | search_products | search_products | intent |  |
| g-236 | first-marathon | zh | conversational | 1 | search_products | search_products | context |  |
| g-237 | crook-of-the-elbow | en | direct | 1 | search_products | search_products | intent |  |
| g-238 | crook-of-the-elbow | en | conversational | 1 | search_products | search_products | intent |  |
| g-239 | crook-of-the-elbow | zh | direct | 1 | search_products | search_products | intent |  |
| g-240 | crook-of-the-elbow | zh | conversational | 1 | search_products | search_products | intent |  |
| g-242 | one-piece-party | en | conversational | 1 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, intent |  |
| g-244 | one-piece-party | zh | conversational | 1 | search_products | search_products | intent |  |
| g-254 | at-the-office-after-ballet | en | conversational | 1 | search_products | search_products | context, intent |  |
| g-256 | at-the-office-after-ballet | zh | conversational | 1 | search_products | search_products | intent |  |
| g-257 | one-more-round-a | en | direct | 5 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-258 | one-more-round-a | en | conversational | 5 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-259 | one-more-round-a | zh | direct | 5 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-260 | one-more-round-a | zh | conversational | 5 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-261 | one-more-round-b | en | direct | 5 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-262 | one-more-round-b | en | conversational | 5 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-263 | one-more-round-b | zh | direct | 5 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-264 | one-more-round-b | zh | conversational | 5 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-267 | reverse-at-the-checkout-a | zh | direct | 3 | show_more | show_more compare_products | tool_sequence |  |
| g-268 | reverse-at-the-checkout-a | zh | conversational | 3 | show_more | show_more compare_products | tool_sequence |  |
| g-271 | reverse-at-the-checkout-b | zh | direct | 3 | show_more | show_more compare_products | tool_sequence |  |
| g-272 | reverse-at-the-checkout-b | zh | conversational | 3 | show_more | show_more compare_products | tool_sequence |  |
| g-274 | repeat-on-fresh-shoes-a | en | conversational | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-275 | repeat-on-fresh-shoes-a | zh | direct | 2 | choose_product | compare_products choose_product | tool_sequence, decision |  |
| g-276 | repeat-on-fresh-shoes-a | zh | conversational | 2 | choose_product | compare_products choose_product | tool_sequence, decision |  |
| g-278 | repeat-on-fresh-shoes-b | en | conversational | 4 | choose_product | choose_product | decision |  |
| g-299 | last-name-on-the-list-a | zh | direct | 4 | get_product_details | compare_products | tool_sequence, reference |  |
| g-303 | last-name-on-the-list-b | zh | direct | 4 | get_product_details | compare_products | tool_sequence, reference |  |
| g-306 | further-down-the-display-a | en | conversational | 4 | get_product_details | get_product_details | reference |  |
| g-308 | further-down-the-display-a | zh | conversational | 4 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-310 | further-down-the-display-b | en | conversational | 4 | get_product_details | get_product_details | reference |  |
| g-312 | further-down-the-display-b | zh | conversational | 4 | get_product_details | get_product_details | reference |  |
| g-313 | the-cap-committee-a | en | direct | 2 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-314 | the-cap-committee-a | en | conversational | 2 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-317 | the-cap-committee-b | en | direct | 2 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-318 | the-cap-committee-b | en | conversational | 2 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-330 | return-to-the-gift-a | en | conversational | 2 | refine_search choose_product | decline | tool_sequence, decision, context, cards, constraints |  |
| g-332 | return-to-the-gift-a | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-334 | return-to-the-gift-b | en | conversational | 2 | refine_search | decline | tool_sequence, context, cards, constraints |  |
| g-336 | return-to-the-gift-b | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-354 | shades-for-a-road-trip | en | conversational | 1 | search_products compare_products choose_product | search_products compare_products choose_product | decision, compare_products |  |
| g-357 | three-free-hands | en | direct | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-368 | shiny-something | zh | conversational | 1 | search_products choose_product get_product_details | search_products get_product_details | tool_sequence, decision, get_product_details |  |
| g-371 | weather-for-a-sweater | zh | direct | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |  |
| g-375 | groomsmen-accessory | zh | direct | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, context, compare_products |  |
| g-376 | groomsmen-accessory | zh | conversational | 1 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product get_product_details | context |  |
| g-380 | decision-before-dinner | zh | conversational | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, context, constraints, compare_products |  |
| g-382 | last-two-after-color | en | conversational | 3 | refine_search compare_products choose_product | refine_search ask_clarification | tool_sequence, context, decision, compare_products |  |
| g-390 | drop-the-ceiling-before-the-final | en | conversational | 3 | refine_search compare_products choose_product get_product_details | compare_products choose_product get_product_details | tool_sequence, context, decision |  |
| g-392 | drop-the-ceiling-before-the-final | zh | conversational | 3 | refine_search compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
| g-397 | not-the-same-two | en | direct | 3 | show_more compare_products choose_product | show_more ask_clarification | tool_sequence, context, decision, compare_products |  |
| g-398 | not-the-same-two | en | conversational | 3 | show_more compare_products choose_product | show_more choose_product | tool_sequence, decision, compare_products |  |
| g-399 | not-the-same-two | zh | direct | 3 | show_more compare_products choose_product | show_more compare_products choose_product | decision |  |
| g-400 | not-the-same-two | zh | conversational | 3 | show_more compare_products choose_product | show_more compare_products choose_product | decision |  |
| g-402 | move-one-to-the-right | en | conversational | 3 | compare_products choose_product get_product_details | compare_products choose_product get_product_details | decision, compare_products, get_product_details |  |
| g-403 | move-one-to-the-right | zh | direct | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |  |
| g-410 | stretch-and-see-it-through | en | conversational | 2 | refine_search compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
