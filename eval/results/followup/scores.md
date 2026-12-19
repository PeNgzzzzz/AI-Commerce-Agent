# Context and multi-step shopping plans

The backend and weights were frozen before the [new shopping requests](../../followup_tasks.jsonl). Each goal has a direct and a conversational ending in English and Chinese. Each session starts empty. The products are familiar and the requests, prices and inventory are synthetic.

## Complete sessions

| Group | Previous Qwen | First context policy | Old adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- | --- |
| Broad | 93/256 | 138/256 | 111/256 | 147/256 | 125/256 | 144/256 |
| Contrasts | 15/96 | 41/96 | 25/96 | 59/96 | 27/96 | 40/96 |
| Longer programs | 0/64 | 30/64 | 0/64 | 35/64 | 27/64 | 35/64 |
| All sessions | 108/416 | 209/416 | 136/416 | 241/416 | 179/416 | 219/416 |
| All multi-turn sessions | 58/296 | 135/296 | 82/296 | 162/296 | 100/296 | 140/296 |
| At least three turns | 35/176 | 76/176 | 54/176 | 100/176 | 64/176 | 89/176 |
| At least two final tools | 6/120 | 59/120 | 12/120 | 66/120 | 46/120 | 57/120 |
| Four final tools | 0/12 | 3/12 | 0/12 | 5/12 | 3/12 | 5/12 |
| All four forms of a goal | 9/104 | 19/104 | 11/104 | 23/104 | 10/104 | 20/104 |
| Both histories correct | 3/48 | 19/48 | 8/48 | 29/48 | 12/48 | 20/48 |

The broad group includes 64 shopping goals in the same eight families as the [previous test](../transfer/final/scores.md). The two challenge groups measure different skills. Each contrast repeats the same ending with different preceding turns. The last row counts a pair only when both full sessions pass. Longer programs require at least three tools on the last turn. Every tool, setup turn, filter, reference, choice group, winner and annotated state must pass. An unnecessary extra operation fails a session.

## Broad group

| Group | Previous Qwen | First context policy | Old adapter, new executor | Context policy | No model history | Scene label only |
| --- | --- | --- | --- | --- | --- | --- |
| priority | 11/32 | 17/32 | 12/32 | 19/32 | 18/32 | 20/32 |
| dialogue | 8/32 | 17/32 | 12/32 | 23/32 | 14/32 | 23/32 |
| reference | 3/32 | 6/32 | 6/32 | 8/32 | 6/32 | 7/32 |
| compound | 4/32 | 19/32 | 10/32 | 21/32 | 17/32 | 20/32 |
| revision | 8/32 | 16/32 | 10/32 | 12/32 | 12/32 | 11/32 |
| limits | 15/32 | 16/32 | 17/32 | 16/32 | 16/32 | 16/32 |
| recovery | 15/32 | 19/32 | 15/32 | 19/32 | 13/32 | 18/32 |
| indirect | 29/32 | 28/32 | 29/32 | 29/32 | 29/32 | 29/32 |
| en | 52/128 | 69/128 | 60/128 | 81/128 | 73/128 | 79/128 |
| zh | 41/128 | 69/128 | 51/128 | 66/128 | 52/128 | 65/128 |
| direct | 52/128 | 79/128 | 64/128 | 87/128 | 78/128 | 86/128 |
| conversational | 41/128 | 59/128 | 47/128 | 60/128 | 47/128 | 58/128 |
| Multiple turns | 43/164 | 77/164 | 57/164 | 84/164 | 62/164 | 81/164 |
| 3+ turns | 20/84 | 39/84 | 29/84 | 44/84 | 35/84 | 44/84 |
| Choice | 14/60 | 31/60 | 20/60 | 37/60 | 35/60 | 37/60 |
| 2+ requested tools | 6/40 | 21/40 | 12/40 | 23/40 | 19/40 | 22/40 |
| All four forms | 8/64 | 14/64 | 9/64 | 13/64 | 7/64 | 13/64 |

## Paired change from each comparator to the context policy

| Comparator | Group | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | Broad | 89 | 58 | 4 | 105 | +21.1 | +13.7 to +28.5 |
| Previous Qwen | Contrasts | 13 | 46 | 2 | 35 | +45.8 | +27.1 to +64.6 |
| Previous Qwen | Longer programs | 0 | 35 | 0 | 29 | +54.7 | +43.8 to +65.6 |
| First context policy | Broad | 127 | 20 | 11 | 98 | +3.5 | -1.6 to +8.6 |
| First context policy | Contrasts | 40 | 19 | 1 | 36 | +18.8 | +6.2 to +31.2 |
| First context policy | Longer programs | 28 | 7 | 2 | 27 | +7.8 | -1.6 to +17.2 |
| Old adapter, new executor | Broad | 105 | 42 | 6 | 103 | +14.1 | +7.8 to +20.7 |
| Old adapter, new executor | Contrasts | 23 | 36 | 2 | 35 | +35.4 | +17.7 to +54.2 |
| Old adapter, new executor | Longer programs | 0 | 35 | 0 | 29 | +54.7 | +43.8 to +65.6 |
| No model history | Broad | 121 | 26 | 4 | 105 | +8.6 | +3.1 to +14.8 |
| No model history | Contrasts | 27 | 32 | 0 | 37 | +33.3 | +14.6 to +52.1 |
| No model history | Longer programs | 26 | 9 | 1 | 28 | +12.5 | +1.6 to +25.0 |
| Scene label only | Broad | 143 | 4 | 1 | 108 | +1.2 | -0.4 to +3.1 |
| Scene label only | Contrasts | 40 | 19 | 0 | 37 | +19.8 | +4.2 to +38.5 |
| Scene label only | Longer programs | 35 | 0 | 0 | 29 | +0.0 | +0.0 to +0.0 |

These intervals use 10,000 paired bootstrap draws over goals, keeping all forms and both histories of each contrast together. They describe variation in the authored sample. They cannot estimate the production conversion rate.

## What changed in the challenge groups

| Policy | Both pass given two valid setups | Valid program setups | Program success given setup | Correct final tool order |
| --- | --- | --- | --- | --- |
| Previous Qwen | 3/20 | 60/64 | 0/60 | 0/64 |
| First context policy | 19/34 | 60/64 | 30/60 | 35/64 |
| Old adapter, new executor | 8/26 | 62/64 | 0/62 | 0/64 |
| Context policy | 29/40 | 62/64 | 35/62 | 40/64 |
| No model history | 12/40 | 62/64 | 27/62 | 29/64 |
| Scene label only | 20/40 | 62/64 | 35/62 | 41/64 |

First context policy runs the archived service from the [first sample](../context/scores.md). Previous Qwen runs the restored service. The old adapter on the new executor uses the earlier Qwen readout and decoder with today's slot validation and service. The history interventions preserve every setup, the full original request, the validator and the actual catalog state. Only the learned policy's final input changes. No model history clears all history features, including the label. Scene label only keeps the old label while removing the richer session fields.

## All turns, including setup

| Policy | Turns | Text using Qwen | Forwards | Fallback or failure | Median text ms | Bound preserved | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | 936 | 895/908 | 895 | 0 | 167.7 | 645/696 | 1/696 |
| First context policy | 936 | 895/908 | 895 | 0 | 174.6 | 652/696 | 3/696 |
| Old adapter, new executor | 936 | 895/908 | 895 | 0 | 264.3 | 652/696 | 2/696 |
| Context policy | 936 | 895/908 | 895 | 0 | 166.9 | 653/696 | 2/696 |
| No model history | 936 | 895/908 | 895 | 0 | 259.5 | 643/696 | 2/696 |
| Scene label only | 936 | 895/908 | 895 | 0 | 303.4 | 653/696 | 2/696 |

A hook counts Qwen forwards. Timings exclude loading and describe this CPU host. A reply can avoid returning an out-of-bound card by asking a question and still fail the task. Bounds are measured on explicitly annotated turns.

## First failure of every missed context-policy session

| Session | Goal | Language | Wording | Turn | Expected | Observed | Missed checks | Passed before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| g-004 | late-show | zh | conversational | 3 | choose_product | choose_product | decision |  |
| g-007 | camera-pouch | zh | direct | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-010 | unforced-return | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-011 | unforced-return | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-012 | unforced-return | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-020 | new-decision-after-details | zh | conversational | 4 | choose_product | choose_product | decision |  |
| g-022 | under-the-tree | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-025 | new-finalists | en | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-026 | new-finalists | en | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-027 | new-finalists | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-028 | new-finalists | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-030 | skip-the-leading-one | en | conversational | 2 | choose_product | search_products choose_product | tool_sequence, decision, context, constraints, protected |  |
| g-032 | skip-the-leading-one | zh | conversational | 2 | choose_product | choose_product | decision |  |
| g-035 | desert-island | zh | direct | 1 | search_products | search_products | context |  |
| g-036 | desert-island | zh | conversational | 1 | search_products | search_products | context |  |
| g-040 | gift-pick-after-compare | zh | conversational | 3 | ask_clarification | ask_clarification | scope |  |
| g-043 | customer-vote | zh | direct | 1 | search_products | search_products | context, constraints |  |
| g-044 | customer-vote | zh | conversational | 1 | search_products | search_products | context, constraints |  |
| g-048 | smallest-bill | zh | conversational | 3 | choose_product | choose_product | decision |  |
| g-052 | mystery-delivery | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-054 | one-word-category | en | conversational | 2 | refine_search | refine_search | context, constraints |  |
| g-056 | one-word-category | zh | conversational | 2 | refine_search | refine_search | context |  |
| g-065 | reverse-the-cards | en | direct | 1 | search_products | search_products | context |  |
| g-066 | reverse-the-cards | en | conversational | 1 | search_products | search_products | context |  |
| g-067 | reverse-the-cards | zh | direct | 1 | search_products | search_products | context |  |
| g-068 | reverse-the-cards | zh | conversational | 1 | search_products | search_products | context |  |
| g-069 | follow-one-visual | en | direct | 3 | find_similar | find_similar | context |  |
| g-070 | follow-one-visual | en | conversational | 3 | find_similar | find_similar | context |  |
| g-071 | follow-one-visual | zh | direct | 3 | find_similar | find_similar | context |  |
| g-072 | follow-one-visual | zh | conversational | 3 | find_similar | find_similar | context |  |
| g-073 | neighboring-hangers | en | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-074 | neighboring-hangers | en | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-075 | neighboring-hangers | zh | direct | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-076 | neighboring-hangers | zh | conversational | 3 | compare_products | compare_products | reference |  |
| g-079 | after-the-race | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-080 | after-the-race | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-081 | surprise-loser | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-082 | surprise-loser | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-085 | replace-the-center | en | direct | 1 | search_products | search_products | context, constraints |  |
| g-086 | replace-the-center | en | conversational | 1 | search_products | search_products | context, constraints |  |
| g-087 | replace-the-center | zh | direct | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-088 | replace-the-center | zh | conversational | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-089 | invisible-candidate | en | direct | 1 | search_products | search_products | context |  |
| g-090 | invisible-candidate | en | conversational | 1 | search_products | search_products | context |  |
| g-094 | reset-the-numbers | en | conversational | 4 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-096 | reset-the-numbers | zh | conversational | 4 | compare_products | show_more | tool_sequence, reference, cards, constraints |  |
| g-100 | concert-bag | zh | conversational | 1 | search_products choose_product | search_products ask_clarification | tool_sequence, decision, context, constraints |  |
| g-102 | another-office | en | conversational | 1 | search_products get_product_details | search_products get_product_details | context, constraints |  |
| g-104 | another-office | zh | conversational | 1 | search_products get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints, protected |  |
| g-106 | trail-shopping | en | conversational | 1 | search_products compare_products | search_products ask_clarification | tool_sequence, reference, context |  |
| g-107 | trail-shopping | zh | direct | 1 | search_products compare_products | search_products choose_product | tool_sequence, reference | yes |
| g-108 | trail-shopping | zh | conversational | 1 | search_products compare_products | search_products ask_clarification | tool_sequence, reference, context |  |
| g-112 | pool-party | zh | conversational | 1 | search_products choose_product | search_products choose_product | context, constraints |  |
| g-117 | skip-the-familiar | en | direct | 2 | show_more get_product_details | ask_clarification | tool_sequence, pagination, reference, context, cards, constraints |  |
| g-118 | skip-the-familiar | en | conversational | 2 | show_more get_product_details | ask_clarification | tool_sequence, pagination, reference, context, cards, constraints |  |
| g-120 | skip-the-familiar | zh | conversational | 2 | show_more get_product_details | show_more | tool_sequence, reference |  |
| g-124 | boots-to-neckties | zh | conversational | 2 | search_products choose_product | search_products choose_product | decision |  |
| g-129 | replacement-at-checkin | en | direct | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-130 | replacement-at-checkin | en | conversational | 2 | search_products | search_products | context | yes |
| g-132 | replacement-at-checkin | zh | conversational | 2 | search_products | search_products | context, constraints |  |
| g-133 | wider-palette | en | direct | 2 | refine_search | refine_search | context |  |
| g-135 | wider-palette | zh | direct | 2 | refine_search | refine_search | context |  |
| g-136 | wider-palette | zh | conversational | 2 | refine_search | refine_search | context |  |
| g-140 | photo-to-gift | zh | conversational | 3 | search_products | search_products | context, constraints |  |
| g-141 | only-stock-can-go | en | direct | 2 | refine_search | refine_search | context |  |
| g-142 | only-stock-can-go | en | conversational | 2 | refine_search | refine_search | context |  |
| g-143 | only-stock-can-go | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-144 | only-stock-can-go | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-145 | borrow-the-shade | en | direct | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-146 | borrow-the-shade | en | conversational | 2 | search_products | search_products | context, constraints |  |
| g-147 | borrow-the-shade | zh | direct | 2 | search_products | search_products | context, constraints |  |
| g-148 | borrow-the-shade | zh | conversational | 2 | search_products | search_products | context, constraints |  |
| g-151 | lower-the-ceiling | zh | direct | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-154 | persistent-photo-stock | en | conversational | 3 | refine_search | refine_search compare_products | tool_sequence | yes |
| g-157 | swap-travel-pieces | en | direct | 2 | search_products | refine_search | tool_sequence |  |
| g-159 | swap-travel-pieces | zh | direct | 2 | search_products | refine_search | tool_sequence |  |
| g-160 | swap-travel-pieces | zh | conversational | 2 | search_products | search_products | context, constraints |  |
| g-162 | window-for-a-friend | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-166 | gift-card-floor | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-168 | gift-card-floor | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-169 | savings-language | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-172 | savings-language | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-173 | inclusive-start | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-177 | last-word-on-boots | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-178 | last-word-on-boots | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-179 | last-word-on-boots | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-180 | last-word-on-boots | zh | conversational | 1 | search_products | search_products ask_clarification | tool_sequence, context | yes |
| g-182 | one-amount-only | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-184 | one-amount-only | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-185 | international-shopping | en | direct | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-187 | international-shopping | zh | direct | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-188 | international-shopping | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-192 | zone-not-a-number | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-198 | weekday-uniform | en | conversational | 1 | search_products try_alternative | search_products try_alternative | context |  |
| g-199 | weekday-uniform | zh | direct | 1 | search_products try_alternative | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |  |
| g-202 | a-bit-more-for-luggage | en | conversational | 2 | refine_search | refine_search | context, cards, constraints |  |
| g-205 | no-limit-after-all | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-206 | no-limit-after-all | en | conversational | 2 | refine_search | refine_search | context, cards, constraints |  |
| g-207 | no-limit-after-all | zh | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-208 | no-limit-after-all | zh | conversational | 2 | refine_search | refine_search | context, cards, constraints |  |
| g-209 | peak-season | en | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-210 | peak-season | en | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-211 | peak-season | zh | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-212 | peak-season | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-215 | not-ready-for-new-color | zh | direct | 2 | ask_clarification | decline | tool_sequence, context, no_match |  |
| g-216 | not-ready-for-new-color | zh | conversational | 2 | ask_clarification | decline | tool_sequence, context, no_match |  |
| g-232 | through-the-loops | zh | conversational | 1 | search_products | search_products | intent |  |
| g-242 | something-for-the-chain | en | conversational | 1 | search_products | search_products get_product_details | tool_sequence, intent |  |
| g-252 | commuter-padding | zh | conversational | 1 | search_products | search_products | intent |  |
| g-259 | stitching-aside-a | zh | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-260 | stitching-aside-a | zh | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-263 | stitching-aside-b | zh | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-264 | stitching-aside-b | zh | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-266 | invert-single-priority-a | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-267 | invert-single-priority-a | zh | direct | 2 | choose_product | choose_product | decision |  |
| g-268 | invert-single-priority-a | zh | conversational | 2 | choose_product | choose_product | decision |  |
| g-270 | invert-single-priority-b | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-271 | invert-single-priority-b | zh | direct | 2 | choose_product | choose_product | decision |  |
| g-272 | invert-single-priority-b | zh | conversational | 2 | choose_product | choose_product | decision | yes |
| g-274 | travel-with-priority-a | en | conversational | 4 | choose_product | show_more ask_clarification | tool_sequence, decision, context |  |
| g-276 | travel-with-priority-a | zh | conversational | 4 | choose_product | show_more choose_product | tool_sequence, decision, context |  |
| g-278 | travel-with-priority-b | en | conversational | 4 | choose_product | show_more ask_clarification | tool_sequence, decision, context |  |
| g-280 | travel-with-priority-b | zh | conversational | 4 | choose_product | show_more choose_product | tool_sequence, decision, context |  |
| g-291 | order-outlasts-a-detour-a | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, cards, constraints |  |
| g-292 | order-outlasts-a-detour-a | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, cards, constraints |  |
| g-295 | order-outlasts-a-detour-b | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, cards, constraints |  |
| g-296 | order-outlasts-a-detour-b | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, cards, constraints |  |
| g-297 | uninspected-options-a | en | direct | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints | yes |
| g-298 | uninspected-options-a | en | conversational | 3 | compare_products | search_products compare_products | tool_sequence, reference, context, constraints, protected, outside |  |
| g-299 | uninspected-options-a | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-300 | uninspected-options-a | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-301 | uninspected-options-b | en | direct | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-302 | uninspected-options-b | en | conversational | 3 | compare_products | search_products compare_products | tool_sequence, reference, context, constraints, protected, outside |  |
| g-303 | uninspected-options-b | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-304 | uninspected-options-b | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-306 | what-comes-first-a | en | conversational | 3 | compare_products | compare_products | reference |  |
| g-310 | what-comes-first-b | en | conversational | 3 | compare_products | compare_products | reference |  |
| g-328 | recover-which-operation-b | zh | conversational | 3 | find_similar | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-337 | finish-after-increasing-a | en | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-338 | finish-after-increasing-a | en | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-339 | finish-after-increasing-a | zh | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-340 | finish-after-increasing-a | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-341 | finish-after-increasing-b | en | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-342 | finish-after-increasing-b | en | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-343 | finish-after-increasing-b | zh | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-344 | finish-after-increasing-b | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-356 | hiking-time | zh | conversational | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, context, compare_products |  |
| g-358 | train-ride | en | conversational | 1 | search_products choose_product get_product_details | search_products choose_product | tool_sequence, context, constraints, decision |  |
| g-360 | train-ride | zh | conversational | 1 | search_products choose_product get_product_details | search_products compare_products choose_product get_product_details | tool_sequence, context, constraints, decision, get_product_details |  |
| g-362 | for-the-reception | en | conversational | 1 | search_products compare_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-363 | for-the-reception | zh | direct | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |  |
| g-364 | for-the-reception | zh | conversational | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, context, compare_products |  |
| g-366 | award-day | en | conversational | 1 | search_products compare_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-368 | award-day | zh | conversational | 1 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product get_product_details | context, constraints |  |
| g-372 | festival-trip | zh | conversational | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-374 | festive-table | en | conversational | 1 | search_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, get_product_details |  |
| g-379 | walk-around-town | zh | direct | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-380 | walk-around-town | zh | conversational | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, decision, compare_products |  |
| g-384 | coffee-shop | zh | conversational | 2 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |  |
| g-390 | dress-code | en | conversational | 2 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product get_product_details | context, constraints, decision |  |
| g-392 | dress-code | zh | conversational | 2 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product get_product_details | decision, compare_products |  |
| g-394 | warm-up | en | conversational | 2 | refine_search choose_product get_product_details | refine_search choose_product | tool_sequence, context, constraints, get_product_details |  |
| g-396 | warm-up | zh | conversational | 2 | refine_search choose_product get_product_details | refine_search choose_product get_product_details | context, constraints, decision, get_product_details |  |
| g-397 | one-page-further | en | direct | 1 | search_products | search_products compare_products | tool_sequence |  |
| g-398 | one-page-further | en | conversational | 1 | search_products | search_products compare_products | tool_sequence |  |
| g-402 | leaving-the-center | en | conversational | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, cards, constraints, decision, compare_products, get_product_details |  |
| g-405 | packing-lunch | en | direct | 3 | compare_products choose_product get_product_details | choose_product | tool_sequence, decision, compare_products, get_product_details |  |
| g-406 | packing-lunch | en | conversational | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |  |
| g-408 | packing-lunch | zh | conversational | 3 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |  |
| g-410 | different-fabric | en | conversational | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |  |
| g-411 | different-fabric | zh | direct | 3 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |  |
| g-412 | different-fabric | zh | conversational | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |  |
| g-414 | off-to-the-movies | en | conversational | 2 | search_products compare_products choose_product | ask_clarification | tool_sequence, context, cards, constraints, protected, decision |  |
| g-415 | off-to-the-movies | zh | direct | 2 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-416 | off-to-the-movies | zh | conversational | 2 | search_products compare_products choose_product | ask_clarification | tool_sequence, context, cards, constraints, protected, decision |  |
