# Context and multi-step shopping plans

The backend and weights were frozen before the [new shopping requests](../../context_tasks.jsonl). Each goal has a direct and a conversational ending in English and Chinese. Each session starts empty. The products are familiar and the requests, prices and inventory are synthetic.

## Complete sessions

| Group | Previous Qwen | Old adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- |
| Broad | 108/256 | 114/256 | 159/256 | 127/256 | 158/256 |
| Contrasts | 24/96 | 25/96 | 55/96 | 23/96 | 43/96 |
| Longer programs | 0/64 | 0/64 | 33/64 | 24/64 | 32/64 |
| All sessions | 132/416 | 139/416 | 247/416 | 174/416 | 233/416 |
| Both histories correct | 7/48 | 7/48 | 22/48 | 4/48 | 17/48 |

The broad group includes 64 shopping goals in the same eight families as the [previous test](../transfer/final/scores.md). The two challenge groups measure different skills. Each contrast repeats the same ending with different preceding turns. The last row counts a pair only when both full sessions pass. Longer programs require at least three tools on the last turn. Every tool, setup turn, filter, reference, choice group, winner and annotated state must pass. An unnecessary extra operation fails a session.

## Broad group

| Group | Previous Qwen | Old adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- |
| priority | 7/32 | 7/32 | 18/32 | 14/32 | 18/32 |
| dialogue | 11/32 | 14/32 | 22/32 | 12/32 | 22/32 |
| reference | 10/32 | 12/32 | 23/32 | 19/32 | 22/32 |
| compound | 14/32 | 15/32 | 20/32 | 18/32 | 20/32 |
| revision | 7/32 | 7/32 | 16/32 | 9/32 | 16/32 |
| limits | 20/32 | 19/32 | 19/32 | 19/32 | 19/32 |
| recovery | 18/32 | 19/32 | 20/32 | 15/32 | 20/32 |
| indirect | 21/32 | 21/32 | 21/32 | 21/32 | 21/32 |
| en | 52/128 | 55/128 | 72/128 | 58/128 | 73/128 |
| zh | 56/128 | 59/128 | 87/128 | 69/128 | 85/128 |
| direct | 65/128 | 71/128 | 98/128 | 82/128 | 98/128 |
| conversational | 43/128 | 43/128 | 61/128 | 45/128 | 60/128 |
| Multiple turns | 49/160 | 56/160 | 96/160 | 64/160 | 95/160 |
| 3+ turns | 17/80 | 22/80 | 46/80 | 30/80 | 45/80 |
| Choice | 15/56 | 16/56 | 28/56 | 22/56 | 28/56 |
| 2+ requested tools | 17/40 | 18/40 | 23/40 | 21/40 | 23/40 |
| All four forms | 7/64 | 7/64 | 11/64 | 8/64 | 11/64 |

## Paired change from each comparator to the context policy

| Comparator | Group | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | Broad | 100 | 59 | 8 | 89 | +19.9 | +12.9 to +27.0 |
| Previous Qwen | Contrasts | 21 | 34 | 3 | 38 | +32.3 | +15.6 to +51.0 |
| Previous Qwen | Longer programs | 0 | 33 | 0 | 31 | +51.6 | +39.1 to +62.5 |
| Old adapter, new executor | Broad | 107 | 52 | 7 | 90 | +17.6 | +10.5 to +24.6 |
| Old adapter, new executor | Contrasts | 21 | 34 | 4 | 37 | +31.2 | +14.6 to +50.0 |
| Old adapter, new executor | Longer programs | 0 | 33 | 0 | 31 | +51.6 | +39.1 to +62.5 |
| No model history | Broad | 125 | 34 | 2 | 95 | +12.5 | +7.4 to +18.4 |
| No model history | Contrasts | 22 | 33 | 1 | 40 | +33.3 | +15.6 to +53.1 |
| No model history | Longer programs | 24 | 9 | 0 | 31 | +14.1 | +3.1 to +26.6 |
| Scene label only | Broad | 157 | 2 | 1 | 96 | +0.4 | -0.8 to +2.0 |
| Scene label only | Contrasts | 43 | 12 | 0 | 41 | +12.5 | +0.0 to +33.3 |
| Scene label only | Longer programs | 30 | 3 | 2 | 29 | +1.6 | -6.2 to +12.5 |

These intervals use 10,000 paired bootstrap draws over goals, keeping all forms and both histories of each contrast together. They describe variation in the authored sample. They cannot estimate the production conversion rate.

## What changed in the challenge groups

| Policy | Both pass given two valid setups | Valid program setups | Program success given setup | Correct final tool order |
| --- | --- | --- | --- | --- |
| Previous Qwen | 7/16 | 54/64 | 0/54 | 0/64 |
| Old adapter, new executor | 7/20 | 56/64 | 0/56 | 0/64 |
| Context policy | 22/32 | 60/64 | 33/60 | 35/64 |
| No model history | 4/32 | 60/64 | 24/60 | 26/64 |
| Scene label only | 17/32 | 60/64 | 32/60 | 34/64 |

Previous Qwen runs the restored service. The old adapter on the new executor uses the earlier Qwen readout and decoder with today's slot validation and service. The history interventions preserve every setup, the full original request, the validator and the actual catalog state. Only the learned policy's final input changes. No model history clears all history features, including the label. Scene label only keeps the old label while removing the richer session fields.

## All turns, including setup

| Policy | Turns | Text using Qwen | Forwards | Fallback or failure | Median text ms | Bound preserved | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | 940 | 895/912 | 895 | 0 | 171.5 | 640/680 | 4/680 |
| Old adapter, new executor | 940 | 895/912 | 895 | 0 | 188.8 | 642/680 | 5/680 |
| Context policy | 940 | 895/912 | 895 | 0 | 188.8 | 644/680 | 5/680 |
| No model history | 940 | 895/912 | 895 | 0 | 192.0 | 626/680 | 4/680 |
| Scene label only | 940 | 895/912 | 895 | 0 | 191.0 | 644/680 | 5/680 |

A hook counts Qwen forwards. Timings exclude loading and describe this CPU host. A reply can avoid returning an out-of-bound card by asking a question and still fail the task. Bounds are measured on explicitly annotated turns.

## First failure of every missed context-policy session

| Session | Goal | Language | Wording | Turn | Expected | Observed | Missed checks | Passed before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| g-001 | museum-raincheck | en | direct | 1 | search_products | search_products | context |  |
| g-002 | museum-raincheck | en | conversational | 1 | search_products | search_products | context |  |
| g-006 | swim-lane | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-009 | fair-second-chance | en | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-010 | fair-second-chance | en | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-013 | concert-clutch | en | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-014 | concert-clutch | en | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-015 | concert-clutch | zh | direct | 3 | compare_products | compare_products | reference |  |
| g-016 | concert-clutch | zh | conversational | 3 | compare_products | compare_products | reference |  |
| g-022 | recut-shortlist | en | conversational | 4 | choose_product | choose_product | decision |  |
| g-023 | recut-shortlist | zh | direct | 4 | choose_product | choose_product | decision |  |
| g-026 | after-the-budget-pick | en | conversational | 3 | choose_product | choose_product | decision |  |
| g-030 | change-your-mind | en | conversational | 3 | choose_product | choose_product | decision | yes |
| g-032 | change-your-mind | zh | conversational | 3 | choose_product | find_cheaper | tool_sequence, decision, context, constraints |  |
| g-034 | rainy-walk | en | conversational | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-035 | rainy-walk | zh | direct | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-036 | rainy-walk | zh | conversational | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-037 | soft-corner | en | direct | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-038 | soft-corner | en | conversational | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-041 | photo-without-a-favorite | en | direct | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-042 | photo-without-a-favorite | en | conversational | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-046 | orientation-question | en | conversational | 3 | ask_clarification | ask_clarification | scope | yes |
| g-052 | incomplete-birthday-order | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context |  |
| g-064 | replace-out-of-range-pair | zh | conversational | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-067 | tiny-lettering | zh | direct | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints | yes |
| g-069 | bookmark-the-pick | en | direct | 2 | choose_product | choose_product | decision |  |
| g-070 | bookmark-the-pick | en | conversational | 2 | choose_product | choose_product | decision |  |
| g-076 | photograph-and-focus | zh | conversational | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards |  |
| g-089 | second-choice-on-a-pair | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-090 | second-choice-on-a-pair | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-091 | second-choice-on-a-pair | zh | direct | 1 | search_products | read_only | tool_sequence, context, cards, constraints, protected |  |
| g-092 | second-choice-on-a-pair | zh | conversational | 1 | search_products | read_only | tool_sequence, context, cards, constraints, protected |  |
| g-094 | two-frames-in-reverse | en | conversational | 4 | get_product_details | find_cheaper | tool_sequence, reference, context | yes |
| g-098 | commuter-pack | en | conversational | 1 | search_products choose_product | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, decision, context, cards, constraints, protected |  |
| g-100 | commuter-pack | zh | conversational | 1 | search_products choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints, protected |  |
| g-102 | starlight-buckle | en | conversational | 1 | search_products choose_product | search_products ask_clarification | tool_sequence, decision, context |  |
| g-104 | starlight-buckle | zh | conversational | 1 | search_products choose_product | search_products choose_product | decision | yes |
| g-108 | sewing-check | zh | conversational | 1 | search_products get_product_details | search_products | tool_sequence, reference, context, cards, constraints |  |
| g-112 | side-seat | zh | conversational | 1 | search_products compare_products | search_products choose_product | tool_sequence, reference, context |  |
| g-113 | winter-restock | en | direct | 2 | refine_search choose_product | refine_search choose_product | decision | yes |
| g-116 | winter-restock | zh | conversational | 2 | refine_search choose_product | refine_search choose_product | decision |  |
| g-118 | photo-on-a-budget | en | conversational | 2 | refine_search compare_products | refine_search compare_products | reference, context, constraints, protected, outside |  |
| g-122 | weekend-batch | en | conversational | 2 | show_more get_product_details | ask_clarification | tool_sequence, pagination, reference, context, cards, constraints |  |
| g-126 | desk-budget | en | conversational | 2 | refine_search compare_products | refine_search compare_products | context, constraints |  |
| g-128 | desk-budget | zh | conversational | 2 | refine_search compare_products | refine_search ask_clarification | tool_sequence, reference, context |  |
| g-130 | colour-on-the-same-upload | en | conversational | 3 | refine_search | refine_search | context |  |
| g-133 | hat-to-bag | en | direct | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-134 | hat-to-bag | en | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-136 | hat-to-bag | zh | conversational | 3 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints, protected |  |
| g-140 | two-equal-favourites | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-142 | new-season | en | conversational | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-146 | wrist-to-fingers | en | conversational | 2 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints, protected |  |
| g-148 | wrist-to-fingers | zh | conversational | 2 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints, protected |  |
| g-151 | workout-repeat | zh | direct | 1 | search_products | search_products | context, constraints |  |
| g-152 | workout-repeat | zh | conversational | 1 | search_products | search_products | context, constraints |  |
| g-153 | one-sided-revision | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-155 | one-sided-revision | zh | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-156 | one-sided-revision | zh | conversational | 2 | refine_search | refine_search | context, constraints, protected, outside |  |
| g-157 | relax-just-the-shade | en | direct | 1 | search_products | search_products | context, constraints |  |
| g-158 | relax-just-the-shade | en | conversational | 1 | search_products | search_products | context, constraints |  |
| g-160 | relax-just-the-shade | zh | conversational | 2 | refine_search | refine_search ask_clarification | tool_sequence, context |  |
| g-162 | linen-threshold | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-164 | linen-threshold | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-165 | concert-entry | en | direct | 1 | search_products | search_products | context, constraints, protected, outside |  |
| g-166 | concert-entry | en | conversational | 1 | search_products | search_products | context, constraints, protected, outside |  |
| g-167 | concert-entry | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-168 | concert-entry | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-172 | treat-yourself | zh | conversational | 1 | search_products | search_products | context, constraints, protected, outside | yes |
| g-174 | dotted-line | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-178 | cashmere-ladder | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-180 | cashmere-ladder | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-182 | not-the-cheap-pair | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-184 | not-the-cheap-pair | zh | conversational | 1 | search_products | search_products choose_product | tool_sequence |  |
| g-192 | open-ended-splurge | zh | conversational | 1 | ask_clarification | ask_clarification | context |  |
| g-197 | second-chance-shirt | en | direct | 1 | search_products try_alternative | ask_clarification | tool_sequence, observations, context, cards, constraints |  |
| g-205 | raise-instead-of-waive | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-212 | rare-lens | zh | conversational | 1 | search_products | search_products | context, cards, no_match |  |
| g-213 | hold-off-on-consent | en | direct | 2 | ask_clarification | decline | tool_sequence, context, no_match | yes |
| g-214 | hold-off-on-consent | en | conversational | 2 | ask_clarification | refine_search | tool_sequence, context, no_match |  |
| g-215 | hold-off-on-consent | zh | direct | 2 | ask_clarification | decline | tool_sequence, context, no_match |  |
| g-216 | hold-off-on-consent | zh | conversational | 2 | ask_clarification | decline | tool_sequence, context, no_match |  |
| g-217 | return-to-pick | en | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-218 | return-to-pick | en | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-219 | return-to-pick | zh | direct | 2 | refine_search choose_product | decline | tool_sequence, decision, context, cards, constraints |  |
| g-220 | return-to-pick | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-222 | colour-escape | en | conversational | 2 | refine_search | refine_search | context |  |
| g-226 | buttonhole-finish | en | conversational | 1 | search_products | search_products | intent |  |
| g-230 | night-train | en | conversational | 1 | search_products | search_products | intent |  |
| g-232 | night-train | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, cards, intent |  |
| g-241 | finger-loop | en | direct | 1 | search_products | search_products | intent |  |
| g-242 | finger-loop | en | conversational | 1 | search_products | search_products | intent |  |
| g-243 | finger-loop | zh | direct | 1 | search_products | search_products | intent |  |
| g-246 | carry-the-weekend | en | conversational | 1 | search_products | search_products | intent |  |
| g-248 | carry-the-weekend | zh | conversational | 1 | search_products | search_products | intent |  |
| g-249 | summer-pavement | en | direct | 1 | search_products | search_products | intent |  |
| g-253 | pen-and-paper | en | direct | 1 | search_products | search_products | intent |  |
| g-254 | pen-and-paper | en | conversational | 1 | search_products | search_products | intent |  |
| g-258 | reuse-after-open-a | en | conversational | 4 | choose_product | choose_product | decision | yes |
| g-263 | reuse-after-open-b | zh | direct | 4 | choose_product | choose_product | decision |  |
| g-264 | reuse-after-open-b | zh | conversational | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-265 | reverse-the-test-a | en | direct | 3 | choose_product | choose_product | decision |  |
| g-266 | reverse-the-test-a | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-267 | reverse-the-test-a | zh | direct | 3 | choose_product | choose_product | decision |  |
| g-268 | reverse-the-test-a | zh | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-269 | reverse-the-test-b | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-270 | reverse-the-test-b | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-272 | reverse-the-test-b | zh | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-274 | correct-one-number-a | en | conversational | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-278 | correct-one-number-b | en | conversational | 3 | find_cheaper | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-289 | broken-pair-repair-a | en | direct | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-293 | broken-pair-repair-b | en | direct | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-298 | swap-a-comparison-a | en | conversational | 3 | get_product_details | compare_products | tool_sequence, reference |  |
| g-299 | swap-a-comparison-a | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-300 | swap-a-comparison-a | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-301 | swap-a-comparison-b | en | direct | 2 | compare_products | refine_search compare_products | tool_sequence, reference, context | yes |
| g-302 | swap-a-comparison-b | en | conversational | 2 | compare_products | refine_search compare_products | tool_sequence, reference, context |  |
| g-303 | swap-a-comparison-b | zh | direct | 3 | get_product_details | compare_products | tool_sequence, reference |  |
| g-306 | carry-the-focus-a | en | conversational | 3 | compare_products | find_similar | tool_sequence, reference, context, constraints |  |
| g-310 | carry-the-focus-b | en | conversational | 3 | compare_products | find_similar | tool_sequence, reference, context, cards, constraints |  |
| g-314 | new-pair-not-the-original-a | en | conversational | 4 | choose_product | choose_product | decision |  |
| g-316 | new-pair-not-the-original-a | zh | conversational | 4 | choose_product | find_cheaper | tool_sequence, decision, context, constraints |  |
| g-317 | new-pair-not-the-original-b | en | direct | 3 | compare_products | refine_search ask_clarification | tool_sequence, reference, context |  |
| g-318 | new-pair-not-the-original-b | en | conversational | 3 | compare_products | refine_search ask_clarification | tool_sequence, reference, context |  |
| g-319 | new-pair-not-the-original-b | zh | direct | 3 | compare_products | refine_search compare_products | tool_sequence, reference, context |  |
| g-320 | new-pair-not-the-original-b | zh | conversational | 3 | compare_products | refine_search compare_products | tool_sequence, reference, context |  |
| g-325 | which-question-b | en | direct | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-326 | which-question-b | en | conversational | 2 | ask_clarification | ask_clarification | scope, context |  |
| g-337 | keep-criterion-after-page-a | en | direct | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-338 | keep-criterion-after-page-a | en | conversational | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-339 | keep-criterion-after-page-a | zh | direct | 2 | choose_product | choose_product | decision |  |
| g-340 | keep-criterion-after-page-a | zh | conversational | 2 | choose_product | choose_product | decision |  |
| g-341 | keep-criterion-after-page-b | en | direct | 2 | choose_product | choose_product | decision |  |
| g-342 | keep-criterion-after-page-b | en | conversational | 2 | choose_product | choose_product | decision |  |
| g-343 | keep-criterion-after-page-b | zh | direct | 2 | choose_product | choose_product | decision |  |
| g-344 | keep-criterion-after-page-b | zh | conversational | 2 | choose_product | choose_product | decision |  |
| g-346 | repair-or-open-a | en | conversational | 3 | find_cheaper | find_cheaper | context, constraints |  |
| g-350 | repair-or-open-b | en | conversational | 3 | find_similar | find_similar | reference, context, cards, constraints |  |
| g-352 | repair-or-open-b | zh | conversational | 3 | find_similar | ask_clarification | tool_sequence, reference, context, cards, constraints | yes |
| g-354 | red-eye-flight | en | conversational | 1 | search_products compare_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-356 | red-eye-flight | zh | conversational | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |  |
| g-357 | daily-silver | en | direct | 1 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product | tool_sequence, get_product_details |  |
| g-358 | daily-silver | en | conversational | 1 | search_products compare_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-363 | shoe-box | zh | direct | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-364 | shoe-box | zh | conversational | 1 | search_products compare_products choose_product | search_products compare_products choose_product | decision |  |
| g-366 | linen-week | en | conversational | 1 | search_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, protected, decision |  |
| g-370 | picnic-shade | en | conversational | 1 | search_products choose_product get_product_details | search_products choose_product | tool_sequence, get_product_details |  |
| g-372 | picnic-shade | zh | conversational | 1 | search_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, get_product_details |  |
| g-375 | weekend-leisure | zh | direct | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-376 | weekend-leisure | zh | conversational | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-378 | what-won-at-the-office | en | conversational | 2 | compare_products choose_product get_product_details | refine_search ask_clarification | tool_sequence, context, constraints, decision, compare_products, get_product_details |  |
| g-380 | what-won-at-the-office | zh | conversational | 2 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |  |
| g-381 | no-distraction | en | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-382 | no-distraction | en | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-385 | outer-bags | en | direct | 3 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |  |
| g-387 | outer-bags | zh | direct | 3 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |  |
| g-388 | outer-bags | zh | conversational | 3 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |  |
| g-392 | smaller-hiking-budget | zh | conversational | 2 | refine_search choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, protected, decision |  |
| g-394 | dark-lens-rethink | en | conversational | 2 | refine_search compare_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, compare_products |  |
| g-395 | dark-lens-rethink | zh | direct | 2 | refine_search compare_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, compare_products |  |
| g-396 | dark-lens-rethink | zh | conversational | 2 | refine_search compare_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, compare_products |  |
| g-400 | fresh-set-for-dad | zh | conversational | 3 | show_more compare_products choose_product | show_more choose_product | tool_sequence, compare_products |  |
| g-405 | visual-checklist | en | direct | 2 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |  |
| g-406 | visual-checklist | en | conversational | 2 | refine_search compare_products choose_product | refine_search ask_clarification | tool_sequence, context, decision, compare_products |  |
| g-407 | visual-checklist | zh | direct | 2 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |  |
| g-408 | visual-checklist | zh | conversational | 2 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |  |
| g-409 | same-decision-new-method | en | direct | 1 | search_products | read_only | tool_sequence, context, cards, constraints, protected |  |
| g-410 | same-decision-new-method | en | conversational | 1 | search_products | read_only | tool_sequence, context, cards, constraints, protected |  |
| g-412 | same-decision-new-method | zh | conversational | 4 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |  |
| g-416 | unfinished-brief | zh | conversational | 2 | refine_search compare_products choose_product | refine_search ask_clarification | tool_sequence, context, decision, compare_products |  |
