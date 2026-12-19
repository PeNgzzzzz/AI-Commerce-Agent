# Context and multi-step shopping plans

The backend and weights were frozen before the [new shopping requests](../../grounding_tasks.jsonl). Each goal has a direct and a conversational ending in English and Chinese. Each session starts empty. The products are familiar and the requests, prices and inventory are synthetic.

## Complete sessions

| Group | Previous Qwen | Fourth context policy | Fourth adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- | --- |
| Broad | 67/256 | 133/256 | 139/256 | 148/256 | 116/256 | 135/256 |
| Contrasts | 12/96 | 61/96 | 65/96 | 65/96 | 17/96 | 29/96 |
| Longer programs | 0/64 | 33/64 | 34/64 | 36/64 | 24/64 | 31/64 |
| All sessions | 79/416 | 227/416 | 238/416 | 249/416 | 157/416 | 195/416 |
| All en | 50/208 | 108/208 | 114/208 | 121/208 | 76/208 | 91/208 |
| All zh | 29/208 | 119/208 | 124/208 | 128/208 | 81/208 | 104/208 |
| All direct | 47/208 | 135/208 | 144/208 | 145/208 | 91/208 | 110/208 |
| All conversational | 32/208 | 92/208 | 94/208 | 104/208 | 66/208 | 85/208 |
| All multi-turn sessions | 43/296 | 167/296 | 177/296 | 187/296 | 95/296 | 133/296 |
| At least three turns | 33/228 | 130/228 | 140/228 | 148/228 | 84/228 | 113/228 |
| At least two final tools | 11/132 | 80/132 | 81/132 | 83/132 | 49/132 | 58/132 |
| Four final tools | 0/20 | 12/20 | 12/20 | 9/20 | 6/20 | 8/20 |
| All four forms of a goal | 4/104 | 25/104 | 30/104 | 30/104 | 14/104 | 20/104 |
| Both histories correct | 3/48 | 27/48 | 29/48 | 27/48 | 4/48 | 10/48 |

The broad group includes 64 shopping goals in the same eight families as the [previous test](../transfer/final/scores.md). The two challenge groups measure different skills. Each contrast repeats the same ending with different preceding turns. The last row counts a pair only when both full sessions pass. Longer programs require at least three tools on the last turn. Every tool, setup turn, filter, reference, choice group, winner and annotated state must pass. An unnecessary extra operation fails a session.

## Broad group

| Group | Previous Qwen | Fourth context policy | Fourth adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- | --- |
| priority | 2/32 | 22/32 | 27/32 | 26/32 | 16/32 | 17/32 |
| dialogue | 9/32 | 21/32 | 22/32 | 25/32 | 15/32 | 25/32 |
| reference | 6/32 | 13/32 | 13/32 | 17/32 | 11/32 | 14/32 |
| compound | 7/32 | 22/32 | 22/32 | 22/32 | 21/32 | 23/32 |
| revision | 6/32 | 14/32 | 14/32 | 13/32 | 13/32 | 14/32 |
| limits | 12/32 | 14/32 | 14/32 | 15/32 | 15/32 | 15/32 |
| recovery | 15/32 | 17/32 | 17/32 | 20/32 | 15/32 | 17/32 |
| indirect | 10/32 | 10/32 | 10/32 | 10/32 | 10/32 | 10/32 |
| en | 43/128 | 61/128 | 64/128 | 71/128 | 57/128 | 64/128 |
| zh | 24/128 | 72/128 | 75/128 | 77/128 | 59/128 | 71/128 |
| direct | 42/128 | 79/128 | 83/128 | 88/128 | 66/128 | 78/128 |
| conversational | 25/128 | 54/128 | 56/128 | 60/128 | 50/128 | 57/128 |
| Multiple turns | 31/164 | 90/164 | 96/164 | 104/164 | 72/164 | 91/164 |
| 3+ turns | 21/128 | 77/128 | 83/128 | 88/128 | 62/128 | 75/128 |
| Choice | 12/56 | 40/56 | 45/56 | 44/56 | 34/56 | 37/56 |
| 2+ requested tools | 11/40 | 28/40 | 28/40 | 28/40 | 25/40 | 27/40 |
| All four forms | 4/64 | 17/64 | 18/64 | 19/64 | 13/64 | 17/64 |

## Paired change from each comparator to the context policy

| Comparator | Group | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | Broad | 61 | 87 | 6 | 102 | +31.6 | +22.7 to +41.0 |
| Previous Qwen | Contrasts | 12 | 53 | 0 | 31 | +55.2 | +41.7 to +69.8 |
| Previous Qwen | Longer programs | 0 | 36 | 0 | 28 | +56.2 | +42.2 to +70.3 |
| Previous Qwen | All sessions | 73 | 176 | 6 | 161 | +40.9 | +33.4 to +48.3 |
| Previous Qwen | Multi-turn | 38 | 149 | 5 | 104 | +48.6 | +39.8 to +57.3 |
| Previous Qwen | 2+ final tools | 10 | 73 | 1 | 48 | +54.5 | +43.0 to +66.2 |
| Fourth context policy | Broad | 131 | 17 | 2 | 106 | +5.9 | +2.0 to +10.5 |
| Fourth context policy | Contrasts | 56 | 9 | 5 | 26 | +4.2 | -10.4 to +15.6 |
| Fourth context policy | Longer programs | 29 | 7 | 4 | 24 | +4.7 | -7.8 to +20.3 |
| Fourth context policy | All sessions | 216 | 33 | 11 | 156 | +5.3 | +0.5 to +9.8 |
| Fourth context policy | Multi-turn | 158 | 29 | 9 | 100 | +6.8 | +0.6 to +12.8 |
| Fourth context policy | 2+ final tools | 76 | 7 | 4 | 45 | +2.3 | -3.9 to +10.2 |
| Fourth adapter, new executor | Broad | 137 | 11 | 2 | 106 | +3.5 | +0.4 to +7.0 |
| Fourth adapter, new executor | Contrasts | 59 | 6 | 6 | 25 | +0.0 | -13.5 to +10.4 |
| Fourth adapter, new executor | Longer programs | 30 | 6 | 4 | 24 | +3.1 | -9.4 to +17.2 |
| Fourth adapter, new executor | All sessions | 226 | 23 | 12 | 155 | +2.6 | -1.5 to +6.6 |
| Fourth adapter, new executor | Multi-turn | 167 | 20 | 10 | 99 | +3.4 | -2.3 to +8.7 |
| Fourth adapter, new executor | 2+ final tools | 77 | 6 | 4 | 45 | +1.5 | -4.0 to +8.3 |
| No model history | Broad | 111 | 37 | 5 | 103 | +12.5 | +6.2 to +19.1 |
| No model history | Contrasts | 17 | 48 | 0 | 31 | +50.0 | +32.3 to +66.7 |
| No model history | Longer programs | 24 | 12 | 0 | 28 | +18.8 | +6.2 to +32.8 |
| No model history | All sessions | 152 | 97 | 5 | 162 | +22.1 | +15.1 to +29.3 |
| No model history | Multi-turn | 90 | 97 | 5 | 104 | +31.1 | +22.4 to +39.9 |
| No model history | 2+ final tools | 47 | 36 | 2 | 47 | +25.8 | +12.5 to +39.6 |
| Scene label only | Broad | 132 | 16 | 3 | 105 | +5.1 | +0.8 to +10.2 |
| Scene label only | Contrasts | 28 | 37 | 1 | 30 | +37.5 | +17.7 to +57.3 |
| Scene label only | Longer programs | 30 | 6 | 1 | 27 | +7.8 | -1.6 to +20.3 |
| Scene label only | All sessions | 190 | 59 | 5 | 162 | +13.0 | +6.6 to +20.0 |
| Scene label only | Multi-turn | 128 | 59 | 5 | 104 | +18.2 | +9.8 to +27.2 |
| Scene label only | 2+ final tools | 55 | 28 | 3 | 46 | +18.9 | +5.5 to +33.3 |

These intervals use 10,000 paired bootstrap draws over goals, keeping all forms and both histories of each contrast together. They describe variation in the authored sample. They cannot estimate the production conversion rate.

## What changed in the challenge groups

| Policy | Both pass given two valid setups | Valid program setups | Program success given setup | Correct final tool order |
| --- | --- | --- | --- | --- |
| Previous Qwen | 3/22 | 52/64 | 0/52 | 0/64 |
| Fourth context policy | 27/44 | 56/64 | 33/56 | 44/64 |
| Fourth adapter, new executor | 29/44 | 56/64 | 34/56 | 45/64 |
| Context policy | 27/44 | 58/64 | 36/58 | 47/64 |
| No model history | 4/44 | 58/64 | 24/58 | 29/64 |
| Scene label only | 10/44 | 58/64 | 31/58 | 39/64 |

Fourth context policy runs the archived service from the [fourth sample](../handoff/scores.md). Previous Qwen runs the restored service. The fourth adapter on the new executor uses the earlier Qwen readout and decoder with today's slot validation and service. The history interventions preserve every setup, the full original request, the validator and the actual catalog state. Only the learned policy's final input changes. No model history clears all history features, including the label. Scene label only keeps the old label while removing the richer session fields.

## All turns, including setup

| Policy | Turns | Text using Qwen | Forwards | Fallback or failure | Median text ms | Bound preserved | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | 1020 | 984/992 | 984 | 0 | 179.3 | 737/804 | 7/804 |
| Fourth context policy | 1020 | 986/992 | 986 | 0 | 194.6 | 775/804 | 4/804 |
| Fourth adapter, new executor | 1020 | 986/992 | 986 | 0 | 199.5 | 780/804 | 0/804 |
| Context policy | 1020 | 986/992 | 986 | 0 | 186.5 | 779/804 | 0/804 |
| No model history | 1020 | 986/992 | 986 | 0 | 203.2 | 770/804 | 0/804 |
| Scene label only | 1020 | 986/992 | 986 | 0 | 181.6 | 779/804 | 0/804 |

A hook counts Qwen forwards. Timings exclude loading and describe this CPU host. A reply can avoid returning an out-of-bound card by asking a question and still fail the task. Bounds are measured on explicitly annotated turns.

## First failure of every missed context-policy session

| Session | Goal | Language | Wording | Turn | Expected | Observed | Missed checks | Passed before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| g-006 | conference-lunch | en | conversational | 3 | choose_product | choose_product | decision |  |
| g-009 | revisit-an-old-result | en | direct | 3 | get_product_details | refine_search | tool_sequence, reference, context |  |
| g-010 | revisit-an-old-result | en | conversational | 3 | get_product_details | refine_search | tool_sequence, reference, context |  |
| g-011 | revisit-an-old-result | zh | direct | 4 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-012 | revisit-an-old-result | zh | conversational | 4 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-018 | photo-corners | en | conversational | 3 | choose_product | choose_product | decision |  |
| g-049 | a-bare-constraint-list | en | direct | 1 | ask_clarification | search_products | tool_sequence, context |  |
| g-050 | a-bare-constraint-list | en | conversational | 1 | ask_clarification | ask_clarification | context, protected |  |
| g-051 | a-bare-constraint-list | zh | direct | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-052 | a-bare-constraint-list | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context |  |
| g-057 | two-clarifications | en | direct | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-058 | two-clarifications | en | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-060 | two-clarifications | zh | conversational | 3 | refine_search | refine_search | context, protected |  |
| g-067 | road-bag-order | zh | direct | 1 | search_products | search_products | context, constraints |  |
| g-068 | road-bag-order | zh | conversational | 1 | search_products | search_products | context, constraints |  |
| g-069 | picture-detail-neighbor | en | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |  |
| g-070 | picture-detail-neighbor | en | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |  |
| g-071 | picture-detail-neighbor | zh | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |  |
| g-072 | picture-detail-neighbor | zh | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |  |
| g-074 | the-one-we-passed-on | en | conversational | 4 | get_product_details | get_product_details | reference |  |
| g-075 | the-one-we-passed-on | zh | direct | 4 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-076 | the-one-we-passed-on | zh | conversational | 4 | get_product_details | get_product_details | reference |  |
| g-077 | back-to-the-shortlist | en | direct | 1 | search_products | search_products | context, constraints |  |
| g-078 | back-to-the-shortlist | en | conversational | 1 | search_products | search_products | context, constraints |  |
| g-085 | copy-the-cut | en | direct | 2 | show_more | get_product_details | tool_sequence, pagination, context |  |
| g-086 | copy-the-cut | en | conversational | 2 | show_more | get_product_details | tool_sequence, pagination, context |  |
| g-093 | side-by-side-after-a-detour | en | direct | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints | yes |
| g-096 | side-by-side-after-a-detour | zh | conversational | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-097 | for-the-wardrobe-rail | en | direct | 1 | search_products compare_products | search_products ask_clarification | tool_sequence, reference, context |  |
| g-100 | for-the-wardrobe-rail | zh | conversational | 1 | search_products compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints, protected |  |
| g-109 | course-materials | en | direct | 1 | search_products choose_product | search_products ask_clarification | tool_sequence, decision, context | yes |
| g-110 | course-materials | en | conversational | 1 | search_products choose_product | search_products choose_product | context, constraints |  |
| g-112 | course-materials | zh | conversational | 1 | search_products choose_product | search_products choose_product | context, constraints |  |
| g-116 | next-page-best-value | zh | conversational | 3 | show_more choose_product | show_more choose_product | decision |  |
| g-122 | open-the-winner-on-camera | en | conversational | 2 | choose_product get_product_details | choose_product get_product_details | decision, get_product_details |  |
| g-124 | open-the-winner-on-camera | zh | conversational | 2 | choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, context, decision |  |
| g-125 | sunglass-fit | en | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-126 | sunglass-fit | en | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-130 | share-one-requirement | en | conversational | 3 | search_products | search_products | context, protected |  |
| g-133 | single-shade-matched | en | direct | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-134 | single-shade-matched | en | conversational | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-135 | single-shade-matched | zh | direct | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-136 | single-shade-matched | zh | conversational | 2 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, constraints |  |
| g-140 | the-same-rules | zh | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-141 | white-is-acceptable-too | en | direct | 2 | refine_search | refine_search | context | yes |
| g-142 | white-is-acceptable-too | en | conversational | 2 | refine_search | refine_search | context | yes |
| g-143 | white-is-acceptable-too | zh | direct | 2 | refine_search | refine_search | context |  |
| g-144 | white-is-acceptable-too | zh | conversational | 2 | refine_search | refine_search | context |  |
| g-146 | more-important-than-style | en | conversational | 3 | refine_search | refine_search | context |  |
| g-147 | more-important-than-style | zh | direct | 3 | refine_search | refine_search | context |  |
| g-148 | more-important-than-style | zh | conversational | 3 | refine_search | refine_search | context |  |
| g-150 | return-to-the-full-range | en | conversational | 3 | refine_search | search_products | tool_sequence, context, constraints |  |
| g-152 | return-to-the-full-range | zh | conversational | 3 | refine_search | refine_search | context |  |
| g-154 | closer-to-the-photo | en | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-156 | closer-to-the-photo | zh | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-157 | set-aside-last-photo | en | direct | 3 | search_products | refine_search | tool_sequence, context | yes |
| g-160 | set-aside-last-photo | zh | conversational | 3 | search_products | refine_search | tool_sequence, context |  |
| g-161 | spare-pair-for-the-floor | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-165 | one-dollar-short | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-166 | one-dollar-short | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-167 | one-dollar-short | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-168 | one-dollar-short | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-170 | seventy-onwards | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-172 | seventy-onwards | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-173 | his-anniversary | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-174 | his-anniversary | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-175 | his-anniversary | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-178 | tie-the-receipt | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-180 | tie-the-receipt | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-181 | maximum-on-the-card | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-182 | maximum-on-the-card | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-184 | maximum-on-the-card | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-185 | british-allowance | en | direct | 1 | ask_clarification | search_products | tool_sequence, context |  |
| g-188 | british-allowance | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-202 | room-for-that-watch | en | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-206 | nothing-against-other-colors | en | conversational | 2 | refine_search | refine_search | context, cards, constraints |  |
| g-207 | nothing-against-other-colors | zh | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-208 | nothing-against-other-colors | zh | conversational | 2 | refine_search | refine_search | context, cards, constraints |  |
| g-211 | swap-the-requested-tone | zh | direct | 2 | refine_search | refine_search | context |  |
| g-213 | buy-after-the-holidays | en | direct | 1 | search_products | search_products | context | yes |
| g-214 | buy-after-the-holidays | en | conversational | 1 | search_products | search_products | context |  |
| g-215 | buy-after-the-holidays | zh | direct | 1 | search_products | search_products | context |  |
| g-216 | buy-after-the-holidays | zh | conversational | 1 | search_products | search_products | context |  |
| g-220 | ask-the-band-first | zh | conversational | 2 | ask_clarification | decline | tool_sequence, context, no_match |  |
| g-222 | correct-twice-then-compare | en | conversational | 3 | refine_search compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-224 | correct-twice-then-compare | zh | conversational | 3 | refine_search compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-226 | bare-shoulder-layer | en | conversational | 1 | search_products | search_products | intent |  |
| g-227 | bare-shoulder-layer | zh | direct | 1 | search_products | search_products | intent |  |
| g-228 | bare-shoulder-layer | zh | conversational | 1 | search_products | search_products | context, intent |  |
| g-230 | cables-down-the-front | en | conversational | 1 | search_products | search_products | intent |  |
| g-231 | cables-down-the-front | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, intent |  |
| g-234 | loose-under-trousers | en | conversational | 1 | search_products | search_products | intent |  |
| g-236 | loose-under-trousers | zh | conversational | 1 | search_products | search_products | intent |  |
| g-237 | a-top-layer-against-wind | en | direct | 1 | search_products | search_products | intent |  |
| g-238 | a-top-layer-against-wind | en | conversational | 1 | search_products | plan_bundle search_candidates optimize_bundle explain_tradeoff | tool_sequence, context, cards, intent |  |
| g-239 | a-top-layer-against-wind | zh | direct | 1 | search_products | search_products | intent |  |
| g-242 | with-his-dress-suit | en | conversational | 1 | search_products | search_products | context, intent |  |
| g-243 | with-his-dress-suit | zh | direct | 1 | search_products | search_products | intent |  |
| g-244 | with-his-dress-suit | zh | conversational | 1 | search_products | search_products | intent |  |
| g-245 | stretch-for-yoga | en | direct | 1 | search_products | search_products | intent |  |
| g-246 | stretch-for-yoga | en | conversational | 1 | search_products | search_products | context, cards, intent |  |
| g-248 | stretch-for-yoga | zh | conversational | 1 | search_products | search_products | intent |  |
| g-249 | clasp-at-the-nape | en | direct | 1 | search_products | search_products | intent |  |
| g-250 | clasp-at-the-nape | en | conversational | 1 | search_products | search_products | intent |  |
| g-251 | clasp-at-the-nape | zh | direct | 1 | search_products | search_products | intent |  |
| g-252 | clasp-at-the-nape | zh | conversational | 1 | search_products | search_products | intent |  |
| g-254 | by-the-sea-on-foot | en | conversational | 1 | search_products | search_products | context, intent |  |
| g-256 | by-the-sea-on-foot | zh | conversational | 1 | search_products | search_products | intent |  |
| g-262 | back-to-the-first-test-b | en | conversational | 5 | choose_product | choose_product | decision |  |
| g-266 | opposite-criterion-same-positions-a | en | conversational | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-268 | opposite-criterion-same-positions-a | zh | conversational | 4 | choose_product | show_more choose_product | tool_sequence, decision, context |  |
| g-270 | opposite-criterion-same-positions-b | en | conversational | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-272 | opposite-criterion-same-positions-b | zh | conversational | 4 | choose_product | show_more choose_product | tool_sequence, decision, context |  |
| g-280 | preference-after-a-cut-b | zh | conversational | 4 | choose_product | choose_product | decision |  |
| g-281 | first-named-not-focused-a | en | direct | 2 | compare_products | compare_products | reference |  |
| g-282 | first-named-not-focused-a | en | conversational | 2 | compare_products | compare_products | reference |  |
| g-285 | first-named-not-focused-b | en | direct | 2 | compare_products | compare_products | reference |  |
| g-286 | first-named-not-focused-b | en | conversational | 2 | compare_products | compare_products | reference |  |
| g-287 | first-named-not-focused-b | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-288 | first-named-not-focused-b | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-289 | the-row-up-a | en | direct | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-291 | the-row-up-a | zh | direct | 3 | get_product_details | get_product_details | reference |  |
| g-292 | the-row-up-a | zh | conversational | 3 | get_product_details | get_product_details | reference |  |
| g-293 | the-row-up-b | en | direct | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-296 | the-row-up-b | zh | conversational | 3 | get_product_details | get_product_details | reference |  |
| g-305 | a-wrong-bag-number-a | en | direct | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-309 | a-wrong-bag-number-b | en | direct | 3 | find_cheaper | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-312 | a-wrong-bag-number-b | zh | conversational | 3 | find_cheaper | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-317 | clarify-the-pair-and-resume-b | en | direct | 3 | get_product_details | compare_products | tool_sequence, reference |  |
| g-327 | fair-price-different-finish-b | zh | direct | 2 | refine_search compare_products | refine_search | tool_sequence, reference |  |
| g-328 | fair-price-different-finish-b | zh | conversational | 2 | refine_search compare_products | refine_search | tool_sequence, reference |  |
| g-332 | ignore-price-or-recommend-a | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-336 | ignore-price-or-recommend-b | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-337 | later-the-same-night-a | en | direct | 3 | refine_search choose_product | refine_search ask_clarification | tool_sequence, decision, context |  |
| g-338 | later-the-same-night-a | en | conversational | 3 | refine_search choose_product | refine_search ask_clarification | tool_sequence, decision, context |  |
| g-339 | later-the-same-night-a | zh | direct | 3 | refine_search choose_product | refine_search ask_clarification | tool_sequence, decision, context |  |
| g-340 | later-the-same-night-a | zh | conversational | 3 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-343 | later-the-same-night-b | zh | direct | 3 | refine_search choose_product | refine_search ask_clarification | tool_sequence, decision, context |  |
| g-344 | later-the-same-night-b | zh | conversational | 3 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-353 | back-in-brown | en | direct | 1 | search_products compare_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-354 | back-in-brown | en | conversational | 1 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product get_product_details | decision, compare_products |  |
| g-360 | snow-on-the-horizon | zh | conversational | 1 | search_products choose_product get_product_details | search_products choose_product get_product_details | decision, get_product_details |  |
| g-362 | notepad-in-the-pocket | en | conversational | 1 | search_products compare_products choose_product | search_products compare_products choose_product | context, constraints |  |
| g-364 | notepad-in-the-pocket | zh | conversational | 1 | search_products compare_products choose_product | search_products compare_products choose_product | decision |  |
| g-366 | presentation-tomorrow | en | conversational | 1 | search_products compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, protected, decision |  |
| g-367 | presentation-tomorrow | zh | direct | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |  |
| g-368 | presentation-tomorrow | zh | conversational | 1 | search_products compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, protected, decision |  |
| g-374 | day-out-with-the-camera | en | conversational | 1 | search_products compare_products choose_product | search_products compare_products choose_product | decision, compare_products |  |
| g-378 | check-what-the-party-costs | en | conversational | 1 | search_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
| g-381 | ready-for-the-trip | en | direct | 1 | search_products | search_products | context |  |
| g-382 | ready-for-the-trip | en | conversational | 1 | search_products | search_products | context |  |
| g-383 | ready-for-the-trip | zh | direct | 1 | search_products | search_products | context |  |
| g-384 | ready-for-the-trip | zh | conversational | 1 | search_products | search_products | context |  |
| g-389 | new-shade-and-a-verdict | en | direct | 2 | refine_search compare_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, compare_products |  |
| g-390 | new-shade-and-a-verdict | en | conversational | 2 | refine_search compare_products choose_product get_product_details | refine_search ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-392 | new-shade-and-a-verdict | zh | conversational | 2 | refine_search compare_products choose_product get_product_details | refine_search ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-396 | turn-the-display | zh | conversational | 3 | show_more compare_products choose_product get_product_details | show_more choose_product get_product_details | tool_sequence, compare_products |  |
| g-401 | inspect-the-photo-finalists | en | direct | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, decision, compare_products, get_product_details |  |
| g-402 | inspect-the-photo-finalists | en | conversational | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, decision, compare_products, get_product_details |  |
| g-405 | a-different-shortlist-now | en | direct | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-406 | a-different-shortlist-now | en | conversational | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-408 | a-different-shortlist-now | zh | conversational | 4 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |  |
| g-410 | relaxation-after-the-conversion | en | conversational | 3 | refine_search choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
| g-411 | relaxation-after-the-conversion | zh | direct | 3 | refine_search choose_product get_product_details | refine_search ask_clarification | tool_sequence, context, decision, get_product_details |  |
| g-412 | relaxation-after-the-conversion | zh | conversational | 3 | refine_search choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
| g-413 | find-the-right-color-and-finish | en | direct | 2 | refine_search compare_products choose_product get_product_details | refine_search | tool_sequence, decision, compare_products, get_product_details |  |
| g-415 | find-the-right-color-and-finish | zh | direct | 2 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product get_product_details | context |  |
