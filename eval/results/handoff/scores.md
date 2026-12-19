# Context and multi-step shopping plans

The backend and weights were frozen before the [new shopping requests](../../handoff_tasks.jsonl). Each goal has a direct and a conversational ending in English and Chinese. Each session starts empty. The products are familiar and the requests, prices and inventory are synthetic.

## Complete sessions

| Group | Previous Qwen | Third context policy | Third adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- | --- |
| Broad | 67/256 | 145/256 | 150/256 | 152/256 | 118/256 | 143/256 |
| Contrasts | 8/96 | 49/96 | 53/96 | 61/96 | 24/96 | 30/96 |
| Longer programs | 0/64 | 38/64 | 39/64 | 42/64 | 30/64 | 35/64 |
| All sessions | 75/416 | 232/416 | 242/416 | 255/416 | 172/416 | 208/416 |
| All en | 45/208 | 119/208 | 123/208 | 129/208 | 88/208 | 106/208 |
| All zh | 30/208 | 113/208 | 119/208 | 126/208 | 84/208 | 102/208 |
| All direct | 44/208 | 131/208 | 137/208 | 147/208 | 100/208 | 118/208 |
| All conversational | 31/208 | 101/208 | 105/208 | 108/208 | 72/208 | 90/208 |
| All multi-turn sessions | 37/296 | 159/296 | 169/296 | 183/296 | 100/296 | 136/296 |
| At least three turns | 20/200 | 113/200 | 113/200 | 123/200 | 73/200 | 91/200 |
| At least two final tools | 10/132 | 83/132 | 88/132 | 93/132 | 55/132 | 64/132 |
| Four final tools | 0/20 | 7/20 | 8/20 | 11/20 | 7/20 | 9/20 |
| All four forms of a goal | 5/104 | 26/104 | 28/104 | 27/104 | 16/104 | 22/104 |
| Both histories correct | 1/48 | 19/48 | 23/48 | 27/48 | 7/48 | 12/48 |

The broad group includes 64 shopping goals in the same eight families as the [previous test](../transfer/final/scores.md). The two challenge groups measure different skills. Each contrast repeats the same ending with different preceding turns. The last row counts a pair only when both full sessions pass. Longer programs require at least three tools on the last turn. Every tool, setup turn, filter, reference, choice group, winner and annotated state must pass. An unnecessary extra operation fails a session.

## Broad group

| Group | Previous Qwen | Third context policy | Third adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- | --- |
| priority | 4/32 | 25/32 | 25/32 | 24/32 | 18/32 | 19/32 |
| dialogue | 6/32 | 16/32 | 20/32 | 19/32 | 12/32 | 19/32 |
| reference | 5/32 | 19/32 | 19/32 | 22/32 | 16/32 | 21/32 |
| compound | 6/32 | 26/32 | 26/32 | 26/32 | 18/32 | 25/32 |
| revision | 7/32 | 11/32 | 11/32 | 12/32 | 11/32 | 13/32 |
| limits | 15/32 | 17/32 | 17/32 | 17/32 | 17/32 | 17/32 |
| recovery | 13/32 | 20/32 | 21/32 | 21/32 | 15/32 | 18/32 |
| indirect | 11/32 | 11/32 | 11/32 | 11/32 | 11/32 | 11/32 |
| en | 39/128 | 80/128 | 82/128 | 82/128 | 63/128 | 77/128 |
| zh | 28/128 | 65/128 | 68/128 | 70/128 | 55/128 | 66/128 |
| direct | 39/128 | 83/128 | 86/128 | 86/128 | 68/128 | 79/128 |
| conversational | 28/128 | 62/128 | 64/128 | 66/128 | 50/128 | 64/128 |
| Multiple turns | 29/164 | 95/164 | 100/164 | 103/164 | 69/164 | 94/164 |
| 3+ turns | 12/108 | 64/108 | 64/108 | 66/108 | 48/108 | 58/108 |
| Choice | 10/56 | 44/56 | 44/56 | 43/56 | 33/56 | 37/56 |
| 2+ requested tools | 10/40 | 33/40 | 33/40 | 33/40 | 22/40 | 29/40 |
| All four forms | 4/64 | 15/64 | 16/64 | 17/64 | 11/64 | 16/64 |

## Paired change from each comparator to the context policy

| Comparator | Group | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | Broad | 67 | 85 | 0 | 104 | +33.2 | +25.0 to +41.8 |
| Previous Qwen | Contrasts | 7 | 54 | 1 | 34 | +55.2 | +40.6 to +69.8 |
| Previous Qwen | Longer programs | 0 | 42 | 0 | 22 | +65.6 | +53.1 to +78.1 |
| Previous Qwen | All sessions | 74 | 181 | 1 | 160 | +43.3 | +36.1 to +50.0 |
| Previous Qwen | Multi-turn | 36 | 147 | 1 | 112 | +49.3 | +41.2 to +57.2 |
| Previous Qwen | 2+ final tools | 10 | 83 | 0 | 39 | +62.9 | +51.7 to +73.4 |
| Third context policy | Broad | 141 | 11 | 4 | 100 | +2.7 | -0.8 to +7.0 |
| Third context policy | Contrasts | 46 | 15 | 3 | 32 | +12.5 | +1.0 to +24.0 |
| Third context policy | Longer programs | 36 | 6 | 2 | 20 | +6.2 | -3.1 to +15.6 |
| Third context policy | All sessions | 223 | 32 | 9 | 152 | +5.5 | +1.7 to +9.7 |
| Third context policy | Multi-turn | 152 | 31 | 7 | 106 | +8.1 | +2.8 to +13.7 |
| Third context policy | 2+ final tools | 80 | 13 | 3 | 36 | +7.6 | +0.8 to +15.0 |
| Third adapter, new executor | Broad | 146 | 6 | 4 | 100 | +0.8 | -1.6 to +3.1 |
| Third adapter, new executor | Contrasts | 50 | 11 | 3 | 32 | +8.3 | -1.0 to +18.8 |
| Third adapter, new executor | Longer programs | 37 | 5 | 2 | 20 | +4.7 | -3.1 to +14.1 |
| Third adapter, new executor | All sessions | 233 | 22 | 9 | 152 | +3.1 | +0.0 to +6.4 |
| Third adapter, new executor | Multi-turn | 162 | 21 | 7 | 106 | +4.7 | +0.7 to +9.1 |
| Third adapter, new executor | 2+ final tools | 85 | 8 | 3 | 36 | +3.8 | -0.8 to +9.1 |
| No model history | Broad | 117 | 35 | 1 | 103 | +13.3 | +7.0 to +20.3 |
| No model history | Contrasts | 24 | 37 | 0 | 35 | +38.5 | +21.9 to +56.2 |
| No model history | Longer programs | 30 | 12 | 0 | 22 | +18.8 | +7.8 to +31.2 |
| No model history | All sessions | 171 | 84 | 1 | 160 | +20.0 | +13.6 to +26.5 |
| No model history | Multi-turn | 99 | 84 | 1 | 112 | +28.0 | +19.9 to +36.6 |
| No model history | 2+ final tools | 55 | 38 | 0 | 39 | +28.8 | +16.4 to +41.4 |
| Scene label only | Broad | 142 | 10 | 1 | 103 | +3.5 | +0.0 to +7.4 |
| Scene label only | Contrasts | 30 | 31 | 0 | 35 | +32.3 | +13.5 to +53.1 |
| Scene label only | Longer programs | 35 | 7 | 0 | 22 | +10.9 | +3.1 to +20.3 |
| Scene label only | All sessions | 207 | 48 | 1 | 160 | +11.3 | +5.4 to +17.9 |
| Scene label only | Multi-turn | 135 | 48 | 1 | 112 | +15.9 | +7.9 to +24.7 |
| Scene label only | 2+ final tools | 64 | 29 | 0 | 39 | +22.0 | +9.4 to +35.3 |

These intervals use 10,000 paired bootstrap draws over goals, keeping all forms and both histories of each contrast together. They describe variation in the authored sample. They cannot estimate the production conversion rate.

## What changed in the challenge groups

| Policy | Both pass given two valid setups | Valid program setups | Program success given setup | Correct final tool order |
| --- | --- | --- | --- | --- |
| Previous Qwen | 1/20 | 48/64 | 0/48 | 0/64 |
| Third context policy | 19/38 | 54/64 | 38/54 | 45/64 |
| Third adapter, new executor | 23/38 | 54/64 | 39/54 | 46/64 |
| Context policy | 27/40 | 58/64 | 42/58 | 48/64 |
| No model history | 7/40 | 58/64 | 30/58 | 34/64 |
| Scene label only | 12/40 | 58/64 | 35/58 | 41/64 |

Third context policy runs the archived service from the [third sample](../planning/scores.md). Previous Qwen runs the restored service. The third adapter on the new executor uses the earlier Qwen readout and decoder with today's slot validation and service. The history interventions preserve every setup, the full original request, the validator and the actual catalog state. Only the learned policy's final input changes. No model history clears all history features, including the label. Scene label only keeps the old label while removing the richer session fields.

## All turns, including setup

| Policy | Turns | Text using Qwen | Forwards | Fallback or failure | Median text ms | Bound preserved | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | 972 | 930/944 | 930 | 0 | 174.0 | 601/660 | 2/660 |
| Third context policy | 972 | 931/944 | 931 | 0 | 179.1 | 629/660 | 0/660 |
| Third adapter, new executor | 972 | 932/944 | 932 | 0 | 176.1 | 629/660 | 0/660 |
| Context policy | 972 | 932/944 | 932 | 0 | 173.1 | 627/660 | 2/660 |
| No model history | 972 | 932/944 | 932 | 0 | 188.0 | 618/660 | 2/660 |
| Scene label only | 972 | 932/944 | 932 | 0 | 203.3 | 628/660 | 2/660 |

A hook counts Qwen forwards. Timings exclude loading and describe this CPU host. A reply can avoid returning an out-of-bound card by asking a question and still fail the task. Bounds are measured on explicitly annotated turns.

## First failure of every missed context-policy session

| Session | Goal | Language | Wording | Turn | Expected | Observed | Missed checks | Passed before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| g-001 | dinner-service | en | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-002 | dinner-service | en | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-005 | winter-votes | en | direct | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-007 | winter-votes | zh | direct | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-010 | revised-gift-list | en | conversational | 3 | choose_product | get_product_details | tool_sequence, decision |  |
| g-012 | revised-gift-list | zh | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-020 | different-rack | zh | conversational | 4 | choose_product | choose_product | decision |  |
| g-028 | swap-the-contender | zh | conversational | 3 | choose_product | choose_product | decision |  |
| g-033 | two-uniforms | en | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-034 | two-uniforms | en | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-036 | two-uniforms | zh | conversational | 3 | ask_clarification | ask_clarification | scope, context |  |
| g-039 | sunday-choice | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-040 | sunday-choice | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-045 | cash-on-hand | en | direct | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-046 | cash-on-hand | en | conversational | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-049 | missing-gift | en | direct | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-051 | missing-gift | zh | direct | 1 | ask_clarification | search_products | tool_sequence, context |  |
| g-052 | missing-gift | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context |  |
| g-058 | wrong-unit-in-catalog | en | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-059 | wrong-unit-in-catalog | zh | direct | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-060 | wrong-unit-in-catalog | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-071 | second-to-last | zh | direct | 3 | get_product_details | get_product_details | reference |  |
| g-072 | second-to-last | zh | conversational | 3 | get_product_details | get_product_details | reference |  |
| g-073 | reference-from-a-snapshot | en | direct | 3 | find_similar | find_similar | context |  |
| g-075 | reference-from-a-snapshot | zh | direct | 3 | find_similar | find_similar | context |  |
| g-078 | winner-from-before | en | conversational | 4 | get_product_details | show_more | tool_sequence, reference, cards, constraints |  |
| g-079 | winner-from-before | zh | direct | 1 | search_products | search_products | context, constraints |  |
| g-080 | winner-from-before | zh | conversational | 1 | search_products | search_products | context, constraints |  |
| g-084 | runner-up-color | zh | conversational | 3 | get_product_details | get_product_details | reference |  |
| g-094 | after-turning-the-page | en | conversational | 4 | compare_products | get_product_details | tool_sequence, reference |  |
| g-096 | after-turning-the-page | zh | conversational | 4 | compare_products | compare_products | reference |  |
| g-098 | check-the-clasps | en | conversational | 1 | search_products compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints, protected |  |
| g-100 | check-the-clasps | zh | conversational | 1 | search_products compare_products | search_products compare_products choose_product | tool_sequence, reference |  |
| g-107 | camp-bag | zh | direct | 1 | search_products choose_product | search_products choose_product | context, constraints |  |
| g-108 | camp-bag | zh | conversational | 1 | search_products choose_product | search_products choose_product | context, constraints |  |
| g-113 | replace-a-color-and-compare | en | direct | 3 | refine_search compare_products | refine_search compare_products | context |  |
| g-122 | another-photo-vote | en | conversational | 2 | compare_products choose_product | search_products compare_products choose_product | tool_sequence, context, decision |  |
| g-130 | shoe-to-tote | en | conversational | 3 | search_products | search_products | context |  |
| g-132 | shoe-to-tote | zh | conversational | 3 | search_products | search_products | context, constraints |  |
| g-136 | brother-shopping-too | zh | conversational | 2 | search_products | search_products | context, cards, constraints, protected |  |
| g-137 | weekend-switch | en | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-138 | weekend-switch | en | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-139 | weekend-switch | zh | direct | 3 | refine_search | refine_search | context |  |
| g-140 | weekend-switch | zh | conversational | 3 | refine_search | refine_search | context |  |
| g-142 | headwear-correction | en | conversational | 2 | refine_search | refine_search | context |  |
| g-144 | headwear-correction | zh | conversational | 2 | refine_search | refine_search | context |  |
| g-146 | no-dress-code | en | conversational | 2 | refine_search | refine_search | context |  |
| g-147 | no-dress-code | zh | direct | 2 | refine_search | refine_search | context |  |
| g-149 | ceiling-lifted | en | direct | 3 | refine_search | refine_search | context |  |
| g-150 | ceiling-lifted | en | conversational | 3 | refine_search | decline | tool_sequence, context, cards, constraints |  |
| g-151 | ceiling-lifted | zh | direct | 3 | refine_search | refine_search | context |  |
| g-152 | ceiling-lifted | zh | conversational | 3 | refine_search | refine_search | context |  |
| g-153 | match-while-supplies-last | en | direct | 3 | refine_search | refine_search | context, constraints |  |
| g-154 | match-while-supplies-last | en | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-156 | match-while-supplies-last | zh | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-159 | different-customer | zh | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-160 | different-customer | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-162 | window-for-a-reunion | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-164 | window-for-a-reunion | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-165 | top-shelf-not-today | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-166 | top-shelf-not-today | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-167 | top-shelf-not-today | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-168 | top-shelf-not-today | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-170 | boundary-at-eighty-five | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-171 | boundary-at-eighty-five | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-172 | boundary-at-eighty-five | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-178 | reduced-allowance | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-180 | reduced-allowance | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-182 | costume-account | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-184 | costume-account | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-185 | visitor-from-tokyo | en | direct | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-188 | visitor-from-tokyo | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-201 | still-committed | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-202 | still-committed | en | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-204 | still-committed | zh | conversational | 2 | refine_search | decline | tool_sequence, context, cards, constraints |  |
| g-205 | drop-the-color-only | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-207 | drop-the-color-only | zh | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-208 | drop-the-color-only | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-211 | change-the-shade-after-all | zh | direct | 2 | refine_search | refine_search | context, cards, constraints |  |
| g-215 | will-wait-for-a-sale | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, protected, no_match |  |
| g-216 | will-wait-for-a-sale | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, protected, no_match |  |
| g-218 | need-to-check | en | conversational | 2 | ask_clarification | decline | tool_sequence, context, no_match |  |
| g-221 | two-hurdles-before-inspection | en | direct | 3 | refine_search get_product_details | refine_search ask_clarification | tool_sequence, reference, context |  |
| g-226 | drape-over-the-shoulder | en | conversational | 1 | search_products | search_products | intent |  |
| g-227 | drape-over-the-shoulder | zh | direct | 1 | search_products | search_products | intent |  |
| g-228 | drape-over-the-shoulder | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, intent |  |
| g-229 | no-hinge-or-clasp | en | direct | 1 | search_products | search_products | intent |  |
| g-235 | extra-inches-for-the-ball | zh | direct | 1 | search_products | search_products | intent |  |
| g-238 | sheer-legs | en | conversational | 1 | search_products | search_products | intent |  |
| g-239 | sheer-legs | zh | direct | 1 | search_products | search_products | context, intent |  |
| g-240 | sheer-legs | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, intent |  |
| g-241 | above-the-knee | en | direct | 1 | search_products | search_products | intent |  |
| g-242 | above-the-knee | en | conversational | 1 | search_products | search_products | intent |  |
| g-243 | above-the-knee | zh | direct | 1 | search_products | search_products | intent |  |
| g-244 | above-the-knee | zh | conversational | 1 | search_products | search_products | intent |  |
| g-246 | one-hem | en | conversational | 1 | search_products | search_products | intent |  |
| g-248 | one-hem | zh | conversational | 1 | search_products | search_products | intent |  |
| g-249 | warm-up-together | en | direct | 1 | search_products | search_products | intent |  |
| g-251 | warm-up-together | zh | direct | 1 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, intent |  |
| g-252 | warm-up-together | zh | conversational | 1 | search_products | search_products | context, intent |  |
| g-253 | one-piece-for-bed | en | direct | 1 | search_products | search_products | intent |  |
| g-254 | one-piece-for-bed | en | conversational | 1 | search_products | search_products | intent |  |
| g-255 | one-piece-for-bed | zh | direct | 1 | search_products | search_products | intent |  |
| g-256 | one-piece-for-bed | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, cards, intent |  |
| g-257 | pick-on-the-old-basis-a | en | direct | 3 | get_product_details | show_more ask_clarification | tool_sequence, reference, context |  |
| g-258 | pick-on-the-old-basis-a | en | conversational | 3 | get_product_details | show_more ask_clarification | tool_sequence, reference, context |  |
| g-259 | pick-on-the-old-basis-a | zh | direct | 3 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-260 | pick-on-the-old-basis-a | zh | conversational | 3 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-261 | pick-on-the-old-basis-b | en | direct | 3 | get_product_details | show_more ask_clarification | tool_sequence, reference, context |  |
| g-262 | pick-on-the-old-basis-b | en | conversational | 3 | get_product_details | show_more ask_clarification | tool_sequence, reference, context |  |
| g-263 | pick-on-the-old-basis-b | zh | direct | 3 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-264 | pick-on-the-old-basis-b | zh | conversational | 3 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-268 | pick-another-way-on-a-new-page-a | zh | conversational | 4 | choose_product | show_more choose_product | tool_sequence, decision, context |  |
| g-272 | pick-another-way-on-a-new-page-b | zh | conversational | 4 | choose_product | show_more choose_product | tool_sequence, decision, context |  |
| g-274 | reuse-the-method-with-new-finalists-a | en | conversational | 4 | choose_product | memory_status | tool_sequence, decision |  |
| g-278 | reuse-the-method-with-new-finalists-b | en | conversational | 4 | choose_product | memory_status | tool_sequence, decision |  |
| g-284 | the-second-mentioned-a | zh | conversational | 4 | get_product_details | get_product_details | reference |  |
| g-288 | the-second-mentioned-b | zh | conversational | 4 | get_product_details | get_product_details | reference |  |
| g-289 | next-socks-in-line-a | en | direct | 3 | get_product_details | compare_products | tool_sequence, reference |  |
| g-290 | next-socks-in-line-a | en | conversational | 3 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-293 | next-socks-in-line-b | en | direct | 3 | get_product_details | compare_products | tool_sequence, reference |  |
| g-294 | next-socks-in-line-b | en | conversational | 3 | get_product_details | show_more get_product_details | tool_sequence, reference, context | yes |
| g-297 | middle-against-which-a | en | direct | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-298 | middle-against-which-a | en | conversational | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-317 | a-number-alone-b | en | direct | 2 | ask_clarification | show_more ask_clarification | tool_sequence, context, cards |  |
| g-318 | a-number-alone-b | en | conversational | 2 | ask_clarification | show_more ask_clarification | tool_sequence, context, cards |  |
| g-329 | were-we-making-a-decision-a | en | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-330 | were-we-making-a-decision-a | en | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-332 | were-we-making-a-decision-a | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-333 | were-we-making-a-decision-b | en | direct | 2 | refine_search | decline | tool_sequence, context, cards, constraints |  |
| g-334 | were-we-making-a-decision-b | en | conversational | 2 | refine_search | decline | tool_sequence, context, cards, constraints |  |
| g-336 | were-we-making-a-decision-b | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-337 | one-goal-two-repairs-a | en | direct | 3 | refine_search choose_product | refine_search | tool_sequence, decision |  |
| g-338 | one-goal-two-repairs-a | en | conversational | 3 | refine_search choose_product | refine_search | tool_sequence, decision |  |
| g-346 | replacement-color-same-request-a | en | conversational | 2 | refine_search compare_products | refine_search ask_clarification | tool_sequence, reference, context |  |
| g-348 | replacement-color-same-request-a | zh | conversational | 2 | refine_search compare_products | refine_search ask_clarification | tool_sequence, reference, context |  |
| g-350 | replacement-color-same-request-b | en | conversational | 2 | refine_search compare_products | refine_search ask_clarification | tool_sequence, reference, context |  |
| g-351 | replacement-color-same-request-b | zh | direct | 2 | refine_search compare_products | refine_search ask_clarification | tool_sequence, reference, context |  |
| g-352 | replacement-color-same-request-b | zh | conversational | 2 | refine_search compare_products | refine_search ask_clarification | tool_sequence, reference, context |  |
| g-354 | bag-for-a-conference | en | conversational | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-364 | dress-for-the-podium | zh | conversational | 1 | search_products compare_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-368 | at-the-track | zh | conversational | 1 | search_products compare_products choose_product | search_products ask_clarification | tool_sequence, context, decision, compare_products |  |
| g-376 | return-gift | zh | conversational | 1 | search_products compare_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-378 | cover-the-team | en | conversational | 1 | search_products compare_products choose_product | search_products compare_products choose_product | decision, compare_products |  |
| g-383 | uniform-request-changes | zh | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-384 | uniform-request-changes | zh | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-386 | birthday-on-friday | en | conversational | 3 | refine_search compare_products choose_product get_product_details | search_products compare_products choose_product get_product_details | tool_sequence, context, constraints, protected |  |
| g-392 | match-my-raincoat | zh | conversational | 2 | refine_search choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
| g-393 | try-a-fresh-row | en | direct | 1 | search_products | read_only | tool_sequence, context, cards, constraints, protected |  |
| g-394 | try-a-fresh-row | en | conversational | 1 | search_products | read_only | tool_sequence, context, cards, constraints, protected |  |
| g-396 | try-a-fresh-row | zh | conversational | 3 | show_more compare_products choose_product get_product_details | show_more ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-402 | first-and-last-images | en | conversational | 2 | compare_products choose_product get_product_details | refine_search compare_products choose_product get_product_details | tool_sequence, context, decision |  |
| g-403 | first-and-last-images | zh | direct | 2 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, decision, compare_products, get_product_details |  |
| g-405 | set-prices-aside | en | direct | 2 | choose_product | choose_product | decision |  |
| g-406 | set-prices-aside | en | conversational | 2 | choose_product | choose_product | decision |  |
| g-408 | set-prices-aside | zh | conversational | 3 | compare_products choose_product get_product_details | compare_products choose_product get_product_details | decision, get_product_details |  |
| g-409 | after-two-caps | en | direct | 3 | refine_search compare_products choose_product | refine_search ask_clarification | tool_sequence, context, decision, compare_products |  |
| g-411 | after-two-caps | zh | direct | 3 | refine_search compare_products choose_product | refine_search ask_clarification | tool_sequence, context, decision, compare_products |  |
| g-413 | price-was-too-low | en | direct | 2 | refine_search compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
| g-414 | price-was-too-low | en | conversational | 2 | refine_search compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
| g-416 | price-was-too-low | zh | conversational | 2 | refine_search compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
