# Context and multi-step shopping plans

The backend and weights were frozen before the [new shopping requests](../../topics_tasks.jsonl). Each goal has a direct and a conversational ending in English and Chinese. Each session starts empty. The products are familiar and the requests, prices and inventory are synthetic.

## Complete sessions

| Group | Previous Qwen | Sixth context policy | Sixth adapter, new executor | Context policy | No model history | Scene label only | Recent state only |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Broad | 36/256 | 68/256 | 77/256 | 155/256 | 106/256 | 114/256 | 102/256 |
| Contrasts | 0/96 | 0/96 | 0/96 | 58/96 | 42/96 | 38/96 | 6/96 |
| Longer programs | 0/64 | 31/64 | 32/64 | 44/64 | 24/64 | 28/64 | 33/64 |
| Category change | 6/228 | 10/228 | 19/228 | 144/228 | 99/228 | 96/228 | 54/228 |
| Return to a category | 1/96 | 1/96 | 1/96 | 55/96 | 30/96 | 22/96 | 10/96 |
| 5+ turns | 0/244 | 22/244 | 22/244 | 132/244 | 72/244 | 72/244 | 33/244 |
| 7+ turns | 0/140 | 9/140 | 9/140 | 63/140 | 30/140 | 27/140 | 20/140 |
| 12+ turns | 0/52 | 0/52 | 0/52 | 19/52 | 7/52 | 7/52 | 2/52 |
| 5+ turns and category change | 0/144 | 0/144 | 0/144 | 85/144 | 51/144 | 48/144 | 12/144 |
| 5+ turns within one category | 0/100 | 22/100 | 22/100 | 47/100 | 21/100 | 24/100 | 21/100 |
| All sessions | 36/416 | 99/416 | 109/416 | 257/416 | 172/416 | 180/416 | 141/416 |
| All en | 18/208 | 48/208 | 52/208 | 130/208 | 89/208 | 93/208 | 66/208 |
| All zh | 18/208 | 51/208 | 57/208 | 127/208 | 83/208 | 87/208 | 75/208 |
| All direct | 19/208 | 55/208 | 58/208 | 131/208 | 96/208 | 96/208 | 75/208 |
| All conversational | 17/208 | 44/208 | 51/208 | 126/208 | 76/208 | 84/208 | 66/208 |
| All multi-turn sessions | 11/364 | 58/364 | 68/364 | 216/364 | 131/364 | 139/364 | 100/364 |
| At least three turns | 4/348 | 48/348 | 56/348 | 203/348 | 121/348 | 131/348 | 87/348 |
| At least two final tools | 4/128 | 44/128 | 45/128 | 87/128 | 44/128 | 47/128 | 50/128 |
| Four final tools | 0/28 | 15/28 | 16/28 | 22/28 | 12/28 | 11/28 | 17/28 |
| All four forms of a goal | 6/104 | 15/104 | 16/104 | 36/104 | 17/104 | 21/104 | 17/104 |
| Both histories correct | 0/48 | 0/48 | 0/48 | 28/48 | 20/48 | 18/48 | 2/48 |

The broad group includes 64 shopping goals in the same eight families as the [previous test](../transfer/final/scores.md). The two challenge groups measure different skills. Each contrast repeats the same ending with different preceding turns. The last row counts a pair only when both full sessions pass. Longer programs require at least three tools on the last turn. Every tool, setup turn, filter, reference, choice group, winner and annotated state must pass. An unnecessary extra operation fails a session. Category changes require disjoint product types in the expected filters. A return revisits an earlier type after a change. These groups can overlap. Length counts every turn, including setup failures.

## Decisions after a correct setup in both versions

| Step | Eligible sessions | Both setups passed | Sixth policy | Current policy |
| --- | --- | --- | --- | --- |
| Last turn of 5+ turns | 244 | 132 | 18/132 | 108/132 |
| Last turn of 7+ turns | 140 | 48 | 9/48 | 39/48 |
| Last turn of 12+ turns | 52 | 6 | 0/6 | 6/6 |
| First category change | 228 | 204 | 176/204 | 194/204 |
| First return | 96 | 60 | 1/60 | 50/60 |

These counts isolate a single operation. A session contributes to the two rightmost columns only if both versions passed every preceding turn. The eligible count includes earlier failures. The groups overlap. The complete-session table above retains failures at any point in the conversation.

## Broad group

| Group | Previous Qwen | Sixth context policy | Sixth adapter, new executor | Context policy | No model history | Scene label only | Recent state only |
| --- | --- | --- | --- | --- | --- | --- | --- |
| priority | 0/32 | 8/32 | 8/32 | 14/32 | 0/32 | 0/32 | 7/32 |
| dialogue | 0/32 | 0/32 | 0/32 | 11/32 | 5/32 | 5/32 | 2/32 |
| reference | 0/32 | 4/32 | 4/32 | 19/32 | 11/32 | 16/32 | 6/32 |
| compound | 0/32 | 8/32 | 8/32 | 24/32 | 12/32 | 15/32 | 9/32 |
| revision | 0/32 | 0/32 | 0/32 | 20/32 | 16/32 | 16/32 | 11/32 |
| limits | 8/32 | 11/32 | 13/32 | 16/32 | 16/32 | 15/32 | 16/32 |
| recovery | 5/32 | 6/32 | 13/32 | 20/32 | 17/32 | 16/32 | 20/32 |
| indirect | 23/32 | 31/32 | 31/32 | 31/32 | 29/32 | 31/32 | 31/32 |
| en | 18/128 | 31/128 | 35/128 | 80/128 | 52/128 | 57/128 | 47/128 |
| zh | 18/128 | 37/128 | 42/128 | 75/128 | 54/128 | 57/128 | 55/128 |
| direct | 19/128 | 37/128 | 40/128 | 81/128 | 59/128 | 62/128 | 55/128 |
| conversational | 17/128 | 31/128 | 37/128 | 74/128 | 47/128 | 52/128 | 47/128 |
| Multiple turns | 11/220 | 40/220 | 49/220 | 128/220 | 79/220 | 87/220 | 75/220 |
| 3+ turns | 4/208 | 34/208 | 41/208 | 118/208 | 69/208 | 81/208 | 65/208 |
| Choice | 0/64 | 12/64 | 12/64 | 36/64 | 10/64 | 13/64 | 16/64 |
| 2+ requested tools | 4/48 | 13/48 | 13/48 | 31/48 | 16/48 | 15/48 | 13/48 |
| All four forms | 6/64 | 10/64 | 11/64 | 20/64 | 13/64 | 15/64 | 13/64 |

## Paired change from each comparator to the context policy

| Comparator | Group | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | Broad | 35 | 120 | 1 | 100 | +46.5 | +37.5 to +55.9 |
| Previous Qwen | Contrasts | 0 | 58 | 0 | 38 | +60.4 | +39.6 to +81.2 |
| Previous Qwen | Longer programs | 0 | 44 | 0 | 20 | +68.8 | +54.7 to +82.8 |
| Previous Qwen | Category change | 5 | 139 | 1 | 83 | +60.5 | +49.6 to +70.9 |
| Previous Qwen | Return to a category | 1 | 54 | 0 | 41 | +56.2 | +40.0 to +71.9 |
| Previous Qwen | 5+ turns | 0 | 132 | 0 | 112 | +54.1 | +44.1 to +64.1 |
| Previous Qwen | 7+ turns | 0 | 63 | 0 | 77 | +45.0 | +33.3 to +57.4 |
| Previous Qwen | 12+ turns | 0 | 19 | 0 | 33 | +36.5 | +17.3 to +56.2 |
| Previous Qwen | 5+ turns and category change | 0 | 85 | 0 | 59 | +59.0 | +45.6 to +72.2 |
| Previous Qwen | 5+ turns within one category | 0 | 47 | 0 | 53 | +47.0 | +33.6 to +61.5 |
| Previous Qwen | All sessions | 35 | 222 | 1 | 158 | +53.1 | +45.1 to +61.0 |
| Previous Qwen | Multi-turn | 10 | 206 | 1 | 147 | +56.3 | +47.8 to +64.6 |
| Previous Qwen | 2+ final tools | 3 | 84 | 1 | 40 | +64.8 | +52.4 to +76.5 |
| Sixth context policy | Broad | 61 | 94 | 7 | 94 | +34.0 | +23.4 to +44.5 |
| Sixth context policy | Contrasts | 0 | 58 | 0 | 38 | +60.4 | +39.6 to +81.2 |
| Sixth context policy | Longer programs | 28 | 16 | 3 | 17 | +20.3 | +3.1 to +39.1 |
| Sixth context policy | Category change | 9 | 135 | 1 | 83 | +58.8 | +47.8 to +69.4 |
| Sixth context policy | Return to a category | 1 | 54 | 0 | 41 | +56.2 | +40.0 to +71.9 |
| Sixth context policy | 5+ turns | 17 | 115 | 5 | 107 | +45.1 | +33.3 to +56.6 |
| Sixth context policy | 7+ turns | 8 | 55 | 1 | 76 | +38.6 | +25.8 to +51.6 |
| Sixth context policy | 12+ turns | 0 | 19 | 0 | 33 | +36.5 | +17.3 to +56.2 |
| Sixth context policy | 5+ turns and category change | 0 | 85 | 0 | 59 | +59.0 | +45.6 to +72.2 |
| Sixth context policy | 5+ turns within one category | 17 | 30 | 5 | 48 | +25.0 | +8.9 to +41.7 |
| Sixth context policy | All sessions | 89 | 168 | 10 | 149 | +38.0 | +28.7 to +47.0 |
| Sixth context policy | Multi-turn | 50 | 166 | 8 | 140 | +43.4 | +33.7 to +53.1 |
| Sixth context policy | 2+ final tools | 36 | 51 | 8 | 33 | +33.6 | +16.7 to +50.0 |
| Sixth adapter, new executor | Broad | 70 | 85 | 7 | 94 | +30.5 | +20.7 to +40.6 |
| Sixth adapter, new executor | Contrasts | 0 | 58 | 0 | 38 | +60.4 | +39.6 to +81.2 |
| Sixth adapter, new executor | Longer programs | 29 | 15 | 3 | 17 | +18.8 | +1.6 to +37.5 |
| Sixth adapter, new executor | Category change | 18 | 126 | 1 | 83 | +54.8 | +43.9 to +65.7 |
| Sixth adapter, new executor | Return to a category | 1 | 54 | 0 | 41 | +56.2 | +40.0 to +71.9 |
| Sixth adapter, new executor | 5+ turns | 17 | 115 | 5 | 107 | +45.1 | +33.3 to +56.6 |
| Sixth adapter, new executor | 7+ turns | 8 | 55 | 1 | 76 | +38.6 | +25.8 to +51.6 |
| Sixth adapter, new executor | 12+ turns | 0 | 19 | 0 | 33 | +36.5 | +17.3 to +56.2 |
| Sixth adapter, new executor | 5+ turns and category change | 0 | 85 | 0 | 59 | +59.0 | +45.6 to +72.2 |
| Sixth adapter, new executor | 5+ turns within one category | 17 | 30 | 5 | 48 | +25.0 | +8.9 to +41.7 |
| Sixth adapter, new executor | All sessions | 99 | 158 | 10 | 149 | +35.6 | +26.5 to +44.5 |
| Sixth adapter, new executor | Multi-turn | 60 | 156 | 8 | 140 | +40.7 | +31.2 to +50.3 |
| Sixth adapter, new executor | 2+ final tools | 37 | 50 | 8 | 33 | +32.8 | +15.8 to +49.2 |
| No model history | Broad | 103 | 52 | 3 | 98 | +19.1 | +12.5 to +26.2 |
| No model history | Contrasts | 38 | 20 | 4 | 34 | +16.7 | +2.1 to +31.2 |
| No model history | Longer programs | 22 | 22 | 2 | 18 | +31.2 | +12.5 to +50.0 |
| No model history | Category change | 94 | 50 | 5 | 79 | +19.7 | +11.8 to +28.0 |
| No model history | Return to a category | 28 | 27 | 2 | 39 | +26.0 | +10.9 to +40.6 |
| No model history | 5+ turns | 66 | 66 | 6 | 106 | +24.6 | +15.7 to +34.0 |
| No model history | 7+ turns | 26 | 37 | 4 | 73 | +23.6 | +10.6 to +36.8 |
| No model history | 12+ turns | 7 | 12 | 0 | 33 | +23.1 | +7.7 to +41.7 |
| No model history | 5+ turns and category change | 48 | 37 | 3 | 56 | +23.6 | +12.1 to +35.0 |
| No model history | 5+ turns within one category | 18 | 29 | 3 | 50 | +26.0 | +11.5 to +41.3 |
| No model history | All sessions | 163 | 94 | 9 | 150 | +20.4 | +14.1 to +26.8 |
| No model history | Multi-turn | 122 | 94 | 9 | 139 | +23.4 | +16.4 to +30.6 |
| No model history | 2+ final tools | 40 | 47 | 4 | 37 | +33.6 | +21.2 to +45.3 |
| Scene label only | Broad | 112 | 43 | 2 | 99 | +16.0 | +10.2 to +22.3 |
| Scene label only | Contrasts | 38 | 20 | 0 | 38 | +20.8 | +10.4 to +31.2 |
| Scene label only | Longer programs | 25 | 19 | 3 | 17 | +25.0 | +6.2 to +45.3 |
| Scene label only | Category change | 94 | 50 | 2 | 82 | +21.1 | +13.7 to +28.4 |
| Scene label only | Return to a category | 22 | 33 | 0 | 41 | +34.4 | +23.8 to +45.0 |
| Scene label only | 5+ turns | 70 | 62 | 2 | 110 | +24.6 | +16.8 to +32.8 |
| Scene label only | 7+ turns | 26 | 37 | 1 | 76 | +25.7 | +15.2 to +36.8 |
| Scene label only | 12+ turns | 7 | 12 | 0 | 33 | +23.1 | +7.7 to +38.6 |
| Scene label only | 5+ turns and category change | 48 | 37 | 0 | 59 | +25.7 | +16.0 to +35.7 |
| Scene label only | 5+ turns within one category | 22 | 25 | 2 | 51 | +23.0 | +10.6 to +37.0 |
| Scene label only | All sessions | 175 | 82 | 5 | 154 | +18.5 | +13.0 to +24.3 |
| Scene label only | Multi-turn | 134 | 82 | 5 | 143 | +21.2 | +15.1 to +27.7 |
| Scene label only | 2+ final tools | 43 | 44 | 4 | 37 | +31.2 | +18.5 to +43.8 |
| Recent state only | Broad | 102 | 53 | 0 | 101 | +20.7 | +12.5 to +29.3 |
| Recent state only | Contrasts | 6 | 52 | 0 | 38 | +54.2 | +31.2 to +77.1 |
| Recent state only | Longer programs | 33 | 11 | 0 | 20 | +17.2 | +3.1 to +34.4 |
| Recent state only | Category change | 54 | 90 | 0 | 84 | +39.5 | +26.7 to +52.5 |
| Recent state only | Return to a category | 10 | 45 | 0 | 41 | +46.9 | +27.9 to +66.3 |
| Recent state only | 5+ turns | 33 | 99 | 0 | 112 | +40.6 | +29.1 to +52.3 |
| Recent state only | 7+ turns | 20 | 43 | 0 | 77 | +30.7 | +18.2 to +44.9 |
| Recent state only | 12+ turns | 2 | 17 | 0 | 33 | +32.7 | +15.0 to +53.3 |
| Recent state only | 5+ turns and category change | 12 | 73 | 0 | 59 | +50.7 | +34.7 to +66.7 |
| Recent state only | 5+ turns within one category | 21 | 26 | 0 | 53 | +26.0 | +13.5 to +39.6 |
| Recent state only | All sessions | 141 | 116 | 0 | 159 | +27.9 | +19.4 to +36.7 |
| Recent state only | Multi-turn | 100 | 116 | 0 | 148 | +31.9 | +22.6 to +41.3 |
| Recent state only | 2+ final tools | 50 | 37 | 0 | 41 | +28.9 | +14.2 to +44.5 |

These intervals use 10,000 paired bootstrap draws over goals, keeping all forms and both histories of each contrast together. They describe variation in the authored sample. They cannot estimate the production conversion rate.

## What changed in the challenge groups

| Policy | Both pass given two valid setups | Valid program setups | Program success given setup | Correct final tool order |
| --- | --- | --- | --- | --- |
| Previous Qwen | 0/12 | 34/64 | 0/34 | 0/64 |
| Sixth context policy | 0/22 | 60/64 | 31/60 | 38/64 |
| Sixth adapter, new executor | 0/22 | 62/64 | 32/62 | 41/64 |
| Context policy | 28/34 | 60/64 | 44/60 | 50/64 |
| No model history | 20/34 | 60/64 | 24/60 | 29/64 |
| Scene label only | 18/34 | 60/64 | 28/60 | 36/64 |
| Recent state only | 2/34 | 60/64 | 33/60 | 40/64 |

Sixth context policy runs the archived service from the [sixth sample](../continuity/scores.md). Previous Qwen runs the restored service. The sixth adapter on the new executor uses the earlier Qwen readout and decoder with today's slot validation and service. All interventions preserve the setup and final request. No model history clears all final learned history features. Scene label only retains the scene. Both retain the full execution state. Recent state only removes inactive categories, the original criterion, the opening comparison and the prior choice group before the final plan and its execution. The latest criterion, comparison, winner, focus and active filters remain available.

## All turns, including setup

| Policy | Turns | Text using Qwen | Forwards | Fallback or failure | Median text ms | Bound preserved | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | 2376 | 2271/2356 | 2271 | 0 | 368.4 | 1627/1880 | 23/1880 |
| Sixth context policy | 2376 | 2272/2356 | 2272 | 0 | 279.9 | 1673/1880 | 15/1880 |
| Sixth adapter, new executor | 2376 | 2352/2356 | 2352 | 0 | 287.3 | 1684/1880 | 17/1880 |
| Context policy | 2376 | 2352/2356 | 2352 | 0 | 284.2 | 1815/1880 | 4/1880 |
| No model history | 2376 | 2352/2356 | 2352 | 0 | 287.4 | 1799/1880 | 7/1880 |
| Scene label only | 2376 | 2352/2356 | 2352 | 0 | 267.7 | 1798/1880 | 10/1880 |
| Recent state only | 2376 | 2352/2356 | 2352 | 0 | 385.9 | 1749/1880 | 8/1880 |

A hook counts Qwen forwards. Timings exclude loading and describe this CPU host. A reply can avoid returning an out-of-bound card by asking a question and still fail the task. Bounds are measured on explicitly annotated turns.

## First failure of every missed context-policy session

| Session | Goal | Language | Wording | Turn | Expected | Observed | Missed checks | Passed before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| g-003 | commuter-shortlist | zh | direct | 1 | search_products | search_products | context, protected |  |
| g-004 | commuter-shortlist | zh | conversational | 1 | search_products | search_products | context, protected |  |
| g-005 | dress-watch-rethink | en | direct | 3 | compare_products | compare_products | reference |  |
| g-006 | dress-watch-rethink | en | conversational | 3 | compare_products | compare_products | reference |  |
| g-007 | dress-watch-rethink | zh | direct | 5 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-008 | dress-watch-rethink | zh | conversational | 5 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-010 | weekend-tie | en | conversational | 8 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-015 | shoe-review-cycle | zh | direct | 7 | choose_product | choose_product | decision |  |
| g-016 | shoe-review-cycle | zh | conversational | 7 | choose_product | choose_product | decision |  |
| g-019 | second-look-trousers | zh | direct | 4 | refine_search | find_cheaper | tool_sequence, context |  |
| g-020 | second-look-trousers | zh | conversational | 4 | refine_search | find_cheaper | tool_sequence, context |  |
| g-021 | daypack-budget-cycle | en | direct | 5 | show_more choose_product | show_more choose_product | decision |  |
| g-025 | jeans-change-one-thing | en | direct | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-026 | jeans-change-one-thing | en | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-029 | full-price-sweater | en | direct | 4 | refine_search | choose_product | tool_sequence, context |  |
| g-030 | full-price-sweater | en | conversational | 4 | refine_search | choose_product | tool_sequence, context |  |
| g-031 | full-price-sweater | zh | direct | 4 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-032 | full-price-sweater | zh | conversational | 4 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-034 | gallery-week | en | conversational | 15 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-037 | spring-conference | en | direct | 5 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-038 | spring-conference | en | conversational | 5 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-039 | spring-conference | zh | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-040 | spring-conference | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-043 | carry-through-detours | zh | direct | 11 | show_more | search_products | tool_sequence, pagination |  |
| g-044 | carry-through-detours | zh | conversational | 11 | show_more | search_products | tool_sequence, pagination |  |
| g-045 | update-twice | en | direct | 7 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-046 | update-twice | en | conversational | 7 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-047 | update-twice | zh | direct | 5 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-048 | update-twice | zh | conversational | 5 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-049 | other-side-of-town | en | direct | 5 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-050 | other-side-of-town | en | conversational | 5 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-053 | family-and-member | en | direct | 7 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-055 | family-and-member | zh | direct | 4 | search_products | search_products | context, cards, constraints |  |
| g-056 | family-and-member | zh | conversational | 4 | search_products | search_products | context, cards, constraints |  |
| g-060 | last-stop | zh | conversational | 6 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-061 | change-just-one-slot | en | direct | 5 | search_products | search_products | context, constraints, protected |  |
| g-062 | change-just-one-slot | en | conversational | 5 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-063 | change-just-one-slot | zh | direct | 5 | search_products | search_products | context |  |
| g-064 | change-just-one-slot | zh | conversational | 5 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-065 | bridesmaids-earrings | en | direct | 3 | get_product_details | get_product_details | reference |  |
| g-066 | bridesmaids-earrings | en | conversational | 3 | get_product_details | get_product_details | reference |  |
| g-067 | bridesmaids-earrings | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-068 | bridesmaids-earrings | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-075 | weekday-sunglasses | zh | direct | 7 | compare_products | compare_products | reference |  |
| g-076 | weekday-sunglasses | zh | conversational | 7 | compare_products | compare_products | reference |  |
| g-079 | wallet-order | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-080 | wallet-order | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-081 | winter-glove-pick | en | direct | 4 | get_product_details | get_product_details | reference |  |
| g-082 | winter-glove-pick | en | conversational | 4 | get_product_details | get_product_details | reference |  |
| g-094 | tossup-after-sales | en | conversational | 6 | choose_product | choose_product | decision |  |
| g-095 | tossup-after-sales | zh | direct | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-096 | tossup-after-sales | zh | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-103 | one-strap-two-jobs | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-104 | one-strap-two-jobs | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-107 | watch-strap-switch | zh | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-108 | watch-strap-switch | zh | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-109 | street-clothes | en | direct | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-110 | street-clothes | en | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-118 | desk-to-gym | en | conversational | 4 | search_products choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-127 | the-initial-match | zh | direct | 5 | choose_product get_product_details | choose_product get_product_details | decision, get_product_details |  |
| g-142 | no-meetup | en | conversational | 3 | search_products | search_products | context |  |
| g-145 | as-you-were | en | direct | 3 | search_products | search_products | context |  |
| g-147 | as-you-were | zh | direct | 2 | search_products | search_products | context, constraints, protected, outside |  |
| g-148 | as-you-were | zh | conversational | 2 | search_products | search_products | context, constraints, protected, outside |  |
| g-149 | different-drawer | en | direct | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-150 | different-drawer | en | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-151 | different-drawer | zh | direct | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-152 | different-drawer | zh | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-153 | weekend-swap | en | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-154 | weekend-swap | en | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-155 | weekend-swap | zh | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-156 | weekend-swap | zh | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-161 | step-up-denim | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-162 | step-up-denim | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-167 | change-currency-when-switching | zh | direct | 2 | ask_clarification | ask_clarification | context |  |
| g-170 | reject-excess | en | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-172 | reject-excess | zh | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-173 | floor-sticks | en | direct | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-174 | floor-sticks | en | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-175 | floor-sticks | zh | direct | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-182 | eliminate-the-floor | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-185 | one-number-on-the-receipt | en | direct | 1 | search_products | search_products ask_clarification | tool_sequence, context |  |
| g-186 | one-number-on-the-receipt | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-188 | one-number-on-the-receipt | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-189 | not-the-first-limit | en | direct | 1 | search_products | search_products | context |  |
| g-190 | not-the-first-limit | en | conversational | 1 | search_products | search_products | context |  |
| g-191 | not-the-first-limit | zh | direct | 1 | search_products | search_products | context |  |
| g-192 | not-the-first-limit | zh | conversational | 1 | search_products | search_products | context |  |
| g-200 | archive-capacity | zh | conversational | 7 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-206 | recover-blue | en | conversational | 3 | refine_search | refine_search | context, cards, constraints |  |
| g-208 | recover-blue | zh | conversational | 3 | refine_search | refine_search | context, cards, constraints |  |
| g-210 | rather-keep-looking | en | conversational | 3 | decline | search_products | tool_sequence, context, cards, protected, no_match |  |
| g-211 | rather-keep-looking | zh | direct | 3 | decline | ask_clarification | tool_sequence, context, no_match |  |
| g-214 | rescue-and-compare | en | conversational | 3 | refine_search compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-215 | rescue-and-compare | zh | direct | 3 | refine_search compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-216 | rescue-and-compare | zh | conversational | 3 | refine_search compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-219 | backup-wrap | zh | direct | 2 | search_products try_alternative | refine_search try_alternative | tool_sequence, context | yes |
| g-221 | try-after-reset | en | direct | 3 | start_over | ask_clarification | tool_sequence, context |  |
| g-222 | try-after-reset | en | conversational | 3 | start_over | ask_clarification | tool_sequence, context |  |
| g-224 | try-after-reset | zh | conversational | 5 | ask_clarification | search_products | tool_sequence, context, cards |  |
| g-245 | reinforced-straps | en | direct | 1 | search_products | search_products | intent |  |
| g-281 | cabin-luggage-a | en | direct | 4 | choose_product | choose_product | decision |  |
| g-282 | cabin-luggage-a | en | conversational | 4 | choose_product | choose_product | decision |  |
| g-285 | cabin-luggage-b | en | direct | 4 | choose_product | choose_product | decision |  |
| g-286 | cabin-luggage-b | en | conversational | 4 | choose_product | choose_product | decision |  |
| g-287 | cabin-luggage-b | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-288 | cabin-luggage-b | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-291 | office-break-a | zh | direct | 10 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-292 | office-break-a | zh | conversational | 10 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-295 | office-break-b | zh | direct | 10 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-296 | office-break-b | zh | conversational | 10 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-314 | most-recent-amendment-a | en | conversational | 7 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-315 | most-recent-amendment-a | zh | direct | 7 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-316 | most-recent-amendment-a | zh | conversational | 7 | search_products | choose_product | tool_sequence, context, constraints, protected |  |
| g-318 | most-recent-amendment-b | en | conversational | 7 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-319 | most-recent-amendment-b | zh | direct | 7 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-320 | most-recent-amendment-b | zh | conversational | 7 | search_products | choose_product | tool_sequence, context, constraints, protected |  |
| g-321 | first-styling-call-a | en | direct | 2 | choose_product | choose_product | decision |  |
| g-322 | first-styling-call-a | en | conversational | 2 | choose_product | choose_product | decision |  |
| g-325 | first-styling-call-b | en | direct | 13 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-326 | first-styling-call-b | en | conversational | 13 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-329 | band-on-tour-a | en | direct | 6 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-330 | band-on-tour-a | en | conversational | 6 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-331 | band-on-tour-a | zh | direct | 4 | compare_products | compare_products | reference |  |
| g-332 | band-on-tour-a | zh | conversational | 4 | compare_products | compare_products | reference |  |
| g-333 | band-on-tour-b | en | direct | 6 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-334 | band-on-tour-b | en | conversational | 6 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-335 | band-on-tour-b | zh | direct | 4 | compare_products | compare_products | reference |  |
| g-336 | band-on-tour-b | zh | conversational | 4 | compare_products | compare_products | reference |  |
| g-337 | boardwalk-debate-a | en | direct | 2 | compare_products | compare_products | reference |  |
| g-338 | boardwalk-debate-a | en | conversational | 2 | compare_products | compare_products | reference |  |
| g-339 | boardwalk-debate-a | zh | direct | 8 | compare_products | compare_products choose_product | tool_sequence, reference |  |
| g-341 | boardwalk-debate-b | en | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-342 | boardwalk-debate-b | en | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-343 | boardwalk-debate-b | zh | direct | 8 | compare_products | compare_products choose_product | tool_sequence, reference |  |
| g-345 | same-as-school-a | en | direct | 8 | choose_product get_product_details | choose_product | tool_sequence, get_product_details |  |
| g-347 | same-as-school-a | zh | direct | 8 | choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, get_product_details |  |
| g-349 | same-as-school-b | en | direct | 8 | choose_product get_product_details | choose_product | tool_sequence, get_product_details |  |
| g-351 | same-as-school-b | zh | direct | 8 | choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, get_product_details |  |
| g-356 | sunday-morning | zh | conversational | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-365 | brisk-morning | en | direct | 1 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product | tool_sequence, get_product_details |  |
| g-370 | no-photo-for-shoes | en | conversational | 3 | search_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, context |  |
| g-372 | no-photo-for-shoes | zh | conversational | 3 | search_products choose_product get_product_details | search_products choose_product get_product_details | context, constraints |  |
| g-375 | context-from-image | zh | direct | 2 | refine_search compare_products choose_product | search_products compare_products choose_product | tool_sequence, context |  |
| g-378 | dark-accessories | en | conversational | 4 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product get_product_details | context |  |
| g-379 | dark-accessories | zh | direct | 4 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product get_product_details | context |  |
| g-385 | quick-boardroom-check | en | direct | 5 | search_products compare_products choose_product | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
| g-387 | quick-boardroom-check | zh | direct | 5 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-388 | quick-boardroom-check | zh | conversational | 5 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-393 | midweek-exercise | en | direct | 2 | get_product_details | show_more ask_clarification | tool_sequence, reference, context |  |
| g-394 | midweek-exercise | en | conversational | 2 | get_product_details | show_more ask_clarification | tool_sequence, reference, context |  |
| g-395 | midweek-exercise | zh | direct | 5 | search_products compare_products choose_product get_product_details | search_products choose_product | tool_sequence, compare_products, get_product_details |  |
| g-397 | indoor-shuffle | en | direct | 5 | get_product_details | get_product_details | reference |  |
| g-398 | indoor-shuffle | en | conversational | 5 | get_product_details | get_product_details | reference |  |
| g-399 | indoor-shuffle | zh | direct | 7 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |  |
| g-406 | reconsider-dress-code | en | conversational | 5 | refine_search compare_products choose_product | compare_products choose_product | tool_sequence, context, decision |  |
| g-408 | reconsider-dress-code | zh | conversational | 5 | refine_search compare_products choose_product | choose_product | tool_sequence, context, decision |  |
| g-414 | bag-or-belt | en | conversational | 3 | search_products compare_products choose_product | ask_clarification | tool_sequence, context, cards, constraints, decision |  |
| g-416 | bag-or-belt | zh | conversational | 3 | search_products compare_products choose_product | search_products compare_products choose_product | context, protected |  |
