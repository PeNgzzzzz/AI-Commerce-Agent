# Context and multi-step shopping plans

The backend and weights were frozen before the [new shopping requests](../../retention_tasks.jsonl). Each goal has a direct and a conversational ending in English and Chinese. Each session starts empty. The products are familiar and the requests, prices and inventory are synthetic.

## Complete sessions

| Group | Previous Qwen | Seventh context policy | Sixth context policy | Seventh adapter, new executor | Context policy | No model history | Scene label only | Recent state only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Broad | 24/256 | 126/256 | 60/256 | 129/256 | 147/256 | 107/256 | 118/256 | 104/256 |
| Contrasts | 0/96 | 42/96 | 21/96 | 48/96 | 66/96 | 49/96 | 50/96 | 35/96 |
| Longer programs | 0/64 | 29/64 | 12/64 | 27/64 | 30/64 | 20/64 | 22/64 | 16/64 |
| Category change | 9/252 | 113/252 | 16/252 | 120/252 | 143/252 | 107/252 | 108/252 | 67/252 |
| Return to a category | 0/128 | 42/128 | 0/128 | 49/128 | 61/128 | 38/128 | 41/128 | 18/128 |
| 5+ turns | 6/304 | 131/304 | 56/304 | 138/304 | 173/304 | 115/304 | 128/304 | 91/304 |
| 7+ turns | 0/196 | 84/196 | 27/196 | 89/196 | 111/196 | 68/196 | 78/196 | 52/196 |
| 12+ turns | 0/76 | 22/76 | 5/76 | 26/76 | 39/76 | 29/76 | 26/76 | 13/76 |
| 5+ turns and category change | 4/192 | 80/192 | 9/192 | 87/192 | 108/192 | 75/192 | 77/192 | 38/192 |
| 5+ turns within one category | 2/112 | 51/112 | 47/112 | 51/112 | 65/112 | 40/112 | 51/112 | 53/112 |
| All sessions | 24/416 | 197/416 | 93/416 | 204/416 | 243/416 | 176/416 | 190/416 | 155/416 |
| All en | 15/208 | 92/208 | 47/208 | 96/208 | 113/208 | 88/208 | 95/208 | 72/208 |
| All zh | 9/208 | 105/208 | 46/208 | 108/208 | 130/208 | 88/208 | 95/208 | 83/208 |
| All direct | 13/208 | 108/208 | 49/208 | 113/208 | 135/208 | 110/208 | 112/208 | 83/208 |
| All conversational | 11/208 | 89/208 | 44/208 | 91/208 | 108/208 | 66/208 | 78/208 | 72/208 |
| All multi-turn sessions | 15/384 | 175/384 | 72/384 | 182/384 | 223/384 | 156/384 | 170/384 | 135/384 |
| At least three turns | 12/368 | 165/368 | 66/368 | 172/368 | 213/368 | 147/368 | 161/368 | 125/368 |
| At least two final tools | 0/104 | 57/104 | 23/104 | 55/104 | 57/104 | 44/104 | 46/104 | 35/104 |
| Four final tools | 0/12 | 6/12 | 1/12 | 6/12 | 7/12 | 5/12 | 5/12 | 2/12 |
| All four forms of a goal | 1/104 | 25/104 | 15/104 | 25/104 | 32/104 | 15/104 | 23/104 | 24/104 |
| Both histories correct | 0/48 | 21/48 | 10/48 | 24/48 | 33/48 | 24/48 | 25/48 | 17/48 |

The broad group includes 64 shopping goals in the same eight families as the [previous test](../transfer/final/scores.md). The two challenge groups measure different skills. Each contrast repeats the same ending with different preceding turns. The last row counts a pair only when both full sessions pass. Longer programs require at least three tools on the last turn. Every tool, setup turn, filter, reference, choice group, winner and annotated state must pass. An unnecessary extra operation fails a session. Category changes require disjoint product types in the expected filters. A return revisits an earlier type after a change. These groups can overlap. Length counts every turn, including setup failures.

## Decisions after a correct setup in both versions

| Step | Eligible sessions | Both setups passed | Sixth policy | Current policy |
| --- | --- | --- | --- | --- |
| Last turn of 5+ turns | 304 | 184 | 131/184 | 147/184 |
| Last turn of 7+ turns | 196 | 112 | 84/112 | 94/112 |
| Last turn of 12+ turns | 76 | 30 | 22/30 | 27/30 |
| First category change | 252 | 218 | 199/218 | 203/218 |
| First return | 128 | 78 | 56/78 | 64/78 |

These counts isolate a single operation. A session contributes to the two rightmost columns only if both versions passed every preceding turn. The eligible count includes earlier failures. The groups overlap. The complete-session table above retains failures at any point in the conversation.

## Broad group

| Group | Previous Qwen | Seventh context policy | Sixth context policy | Seventh adapter, new executor | Context policy | No model history | Scene label only | Recent state only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| priority | 2/32 | 21/32 | 13/32 | 21/32 | 23/32 | 4/32 | 4/32 | 17/32 |
| dialogue | 0/32 | 15/32 | 4/32 | 15/32 | 18/32 | 14/32 | 16/32 | 10/32 |
| reference | 0/32 | 14/32 | 4/32 | 17/32 | 20/32 | 16/32 | 18/32 | 10/32 |
| compound | 0/32 | 28/32 | 11/32 | 28/32 | 26/32 | 24/32 | 24/32 | 19/32 |
| revision | 0/32 | 4/32 | 0/32 | 4/32 | 8/32 | 5/32 | 6/32 | 1/32 |
| limits | 4/32 | 7/32 | 4/32 | 7/32 | 11/32 | 9/32 | 10/32 | 6/32 |
| recovery | 1/32 | 15/32 | 7/32 | 15/32 | 18/32 | 17/32 | 18/32 | 18/32 |
| indirect | 17/32 | 22/32 | 17/32 | 22/32 | 23/32 | 18/32 | 22/32 | 23/32 |
| en | 15/128 | 57/128 | 29/128 | 59/128 | 69/128 | 56/128 | 60/128 | 50/128 |
| zh | 9/128 | 69/128 | 31/128 | 70/128 | 78/128 | 51/128 | 58/128 | 54/128 |
| direct | 13/128 | 70/128 | 33/128 | 72/128 | 83/128 | 65/128 | 70/128 | 58/128 |
| conversational | 11/128 | 56/128 | 27/128 | 57/128 | 64/128 | 42/128 | 48/128 | 46/128 |
| Multiple turns | 15/236 | 113/236 | 47/236 | 116/236 | 135/236 | 95/236 | 106/236 | 92/236 |
| 3+ turns | 12/224 | 105/224 | 41/224 | 108/224 | 126/224 | 88/224 | 98/224 | 83/224 |
| Choice | 2/56 | 41/56 | 22/56 | 41/56 | 43/56 | 23/56 | 24/56 | 32/56 |
| 2+ requested tools | 0/40 | 28/40 | 11/40 | 28/40 | 27/40 | 24/40 | 24/40 | 19/40 |
| All four forms | 1/64 | 19/64 | 10/64 | 19/64 | 18/64 | 8/64 | 14/64 | 17/64 |

## Paired change from each comparator to the context policy

| Comparator | Group | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | Broad | 21 | 126 | 3 | 106 | +48.0 | +39.1 to +57.0 |
| Previous Qwen | Contrasts | 0 | 66 | 0 | 30 | +68.8 | +50.0 to +87.5 |
| Previous Qwen | Longer programs | 0 | 30 | 0 | 34 | +46.9 | +32.8 to +62.5 |
| Previous Qwen | Category change | 8 | 135 | 1 | 108 | +53.2 | +43.8 to +62.5 |
| Previous Qwen | Return to a category | 0 | 61 | 0 | 67 | +47.7 | +36.3 to +59.8 |
| Previous Qwen | 5+ turns | 6 | 167 | 0 | 131 | +54.9 | +46.1 to +63.7 |
| Previous Qwen | 7+ turns | 0 | 111 | 0 | 85 | +56.6 | +45.3 to +67.6 |
| Previous Qwen | 12+ turns | 0 | 39 | 0 | 37 | +51.3 | +35.5 to +69.0 |
| Previous Qwen | 5+ turns and category change | 4 | 104 | 0 | 84 | +54.2 | +43.6 to +64.6 |
| Previous Qwen | 5+ turns within one category | 2 | 63 | 0 | 47 | +56.2 | +40.2 to +72.4 |
| Previous Qwen | All sessions | 21 | 222 | 3 | 170 | +52.6 | +44.9 to +60.4 |
| Previous Qwen | Multi-turn | 14 | 209 | 1 | 160 | +54.2 | +46.0 to +62.1 |
| Previous Qwen | 2+ final tools | 0 | 57 | 0 | 47 | +54.8 | +42.3 to +67.3 |
| Seventh context policy | Broad | 122 | 25 | 4 | 105 | +8.2 | +3.5 to +12.9 |
| Seventh context policy | Contrasts | 42 | 24 | 0 | 30 | +25.0 | +12.5 to +39.6 |
| Seventh context policy | Longer programs | 26 | 4 | 3 | 31 | +1.6 | -6.2 to +10.9 |
| Seventh context policy | Category change | 109 | 34 | 4 | 105 | +11.9 | +5.6 to +18.8 |
| Seventh context policy | Return to a category | 41 | 20 | 1 | 66 | +14.8 | +5.8 to +25.7 |
| Seventh context policy | 5+ turns | 128 | 45 | 3 | 128 | +13.8 | +8.0 to +19.9 |
| Seventh context policy | 7+ turns | 82 | 29 | 2 | 83 | +13.8 | +6.4 to +21.9 |
| Seventh context policy | 12+ turns | 22 | 17 | 0 | 37 | +22.4 | +9.7 to +37.5 |
| Seventh context policy | 5+ turns and category change | 78 | 30 | 2 | 82 | +14.6 | +6.8 to +23.0 |
| Seventh context policy | 5+ turns within one category | 50 | 15 | 1 | 46 | +12.5 | +4.5 to +21.0 |
| Seventh context policy | All sessions | 190 | 53 | 7 | 166 | +11.1 | +6.2 to +16.2 |
| Seventh context policy | Multi-turn | 170 | 53 | 5 | 156 | +12.5 | +7.3 to +17.7 |
| Seventh context policy | 2+ final tools | 52 | 5 | 5 | 42 | +0.0 | -5.8 to +6.7 |
| Sixth context policy | Broad | 58 | 89 | 2 | 107 | +34.0 | +25.4 to +43.0 |
| Sixth context policy | Contrasts | 19 | 47 | 2 | 28 | +46.9 | +25.0 to +69.8 |
| Sixth context policy | Longer programs | 11 | 19 | 1 | 33 | +28.1 | +12.5 to +45.3 |
| Sixth context policy | Category change | 15 | 128 | 1 | 108 | +50.4 | +40.6 to +60.0 |
| Sixth context policy | Return to a category | 0 | 61 | 0 | 67 | +47.7 | +36.3 to +59.8 |
| Sixth context policy | 5+ turns | 55 | 118 | 1 | 130 | +38.5 | +29.5 to +47.9 |
| Sixth context policy | 7+ turns | 26 | 85 | 1 | 84 | +42.9 | +30.9 to +55.1 |
| Sixth context policy | 12+ turns | 5 | 34 | 0 | 37 | +44.7 | +28.9 to +61.8 |
| Sixth context policy | 5+ turns and category change | 8 | 100 | 1 | 83 | +51.6 | +40.6 to +62.5 |
| Sixth context policy | 5+ turns within one category | 47 | 18 | 0 | 47 | +16.1 | +7.1 to +26.0 |
| Sixth context policy | All sessions | 88 | 155 | 5 | 168 | +36.1 | +28.2 to +44.2 |
| Sixth context policy | Multi-turn | 69 | 154 | 3 | 158 | +39.3 | +30.9 to +47.5 |
| Sixth context policy | 2+ final tools | 22 | 35 | 1 | 46 | +32.7 | +20.2 to +45.2 |
| Seventh adapter, new executor | Broad | 125 | 22 | 4 | 105 | +7.0 | +2.7 to +11.3 |
| Seventh adapter, new executor | Contrasts | 48 | 18 | 0 | 30 | +18.8 | +8.3 to +31.2 |
| Seventh adapter, new executor | Longer programs | 24 | 6 | 3 | 31 | +4.7 | -6.2 to +15.6 |
| Seventh adapter, new executor | Category change | 116 | 27 | 4 | 105 | +9.1 | +4.2 to +14.6 |
| Seventh adapter, new executor | Return to a category | 48 | 13 | 1 | 66 | +9.4 | +3.7 to +15.6 |
| Seventh adapter, new executor | 5+ turns | 135 | 38 | 3 | 128 | +11.5 | +6.6 to +16.7 |
| Seventh adapter, new executor | 7+ turns | 87 | 24 | 2 | 83 | +11.2 | +5.4 to +17.0 |
| Seventh adapter, new executor | 12+ turns | 26 | 13 | 0 | 37 | +17.1 | +9.1 to +25.0 |
| Seventh adapter, new executor | 5+ turns and category change | 85 | 23 | 2 | 82 | +10.9 | +5.2 to +17.3 |
| Seventh adapter, new executor | 5+ turns within one category | 50 | 15 | 1 | 46 | +12.5 | +4.5 to +21.0 |
| Seventh adapter, new executor | All sessions | 197 | 46 | 7 | 166 | +9.4 | +5.1 to +13.8 |
| Seventh adapter, new executor | Multi-turn | 177 | 46 | 5 | 156 | +10.7 | +6.2 to +15.2 |
| Seventh adapter, new executor | 2+ final tools | 50 | 7 | 5 | 42 | +1.9 | -4.8 to +9.6 |
| No model history | Broad | 107 | 40 | 0 | 109 | +15.6 | +9.8 to +21.9 |
| No model history | Contrasts | 47 | 19 | 2 | 28 | +17.7 | +4.2 to +31.2 |
| No model history | Longer programs | 18 | 12 | 2 | 32 | +15.6 | +6.2 to +25.0 |
| No model history | Category change | 106 | 37 | 1 | 108 | +14.3 | +8.8 to +20.2 |
| No model history | Return to a category | 38 | 23 | 0 | 67 | +18.0 | +9.7 to +27.3 |
| No model history | 5+ turns | 112 | 61 | 3 | 128 | +19.1 | +12.7 to +25.9 |
| No model history | 7+ turns | 65 | 46 | 3 | 82 | +21.9 | +13.3 to +31.2 |
| No model history | 12+ turns | 27 | 12 | 2 | 35 | +13.2 | +0.0 to +27.9 |
| No model history | 5+ turns and category change | 75 | 33 | 0 | 84 | +17.2 | +10.5 to +24.5 |
| No model history | 5+ turns within one category | 37 | 28 | 3 | 44 | +22.3 | +9.8 to +35.8 |
| No model history | All sessions | 172 | 71 | 4 | 169 | +16.1 | +11.1 to +21.3 |
| No model history | Multi-turn | 152 | 71 | 4 | 157 | +17.4 | +12.1 to +23.0 |
| No model history | 2+ final tools | 42 | 15 | 2 | 45 | +12.5 | +5.8 to +19.2 |
| Scene label only | Broad | 117 | 30 | 1 | 108 | +11.3 | +5.9 to +17.6 |
| Scene label only | Contrasts | 50 | 16 | 0 | 30 | +16.7 | +6.2 to +29.2 |
| Scene label only | Longer programs | 21 | 9 | 1 | 33 | +12.5 | +3.1 to +21.9 |
| Scene label only | Category change | 108 | 35 | 0 | 109 | +13.9 | +8.6 to +19.5 |
| Scene label only | Return to a category | 41 | 20 | 0 | 67 | +15.6 | +7.4 to +25.0 |
| Scene label only | 5+ turns | 126 | 47 | 2 | 129 | +14.8 | +9.0 to +21.2 |
| Scene label only | 7+ turns | 76 | 35 | 2 | 83 | +16.8 | +8.7 to +25.5 |
| Scene label only | 12+ turns | 26 | 13 | 0 | 37 | +17.1 | +5.7 to +29.8 |
| Scene label only | 5+ turns and category change | 77 | 31 | 0 | 84 | +16.1 | +9.6 to +23.3 |
| Scene label only | 5+ turns within one category | 49 | 16 | 2 | 45 | +12.5 | +1.9 to +25.0 |
| Scene label only | All sessions | 188 | 55 | 2 | 171 | +12.7 | +8.0 to +17.7 |
| Scene label only | Multi-turn | 168 | 55 | 2 | 159 | +13.8 | +8.8 to +19.2 |
| Scene label only | 2+ final tools | 44 | 13 | 2 | 45 | +10.6 | +3.8 to +17.3 |
| Recent state only | Broad | 104 | 43 | 0 | 109 | +16.8 | +10.5 to +23.4 |
| Recent state only | Contrasts | 35 | 31 | 0 | 30 | +32.3 | +10.4 to +56.2 |
| Recent state only | Longer programs | 16 | 14 | 0 | 34 | +21.9 | +7.8 to +37.5 |
| Recent state only | Category change | 67 | 76 | 0 | 109 | +30.2 | +20.1 to +40.9 |
| Recent state only | Return to a category | 18 | 43 | 0 | 67 | +33.6 | +21.2 to +47.7 |
| Recent state only | 5+ turns | 91 | 82 | 0 | 131 | +27.0 | +18.1 to +35.9 |
| Recent state only | 7+ turns | 52 | 59 | 0 | 85 | +30.1 | +18.0 to +42.9 |
| Recent state only | 12+ turns | 13 | 26 | 0 | 37 | +34.2 | +16.7 to +54.8 |
| Recent state only | 5+ turns and category change | 38 | 70 | 0 | 84 | +36.5 | +24.5 to +48.9 |
| Recent state only | 5+ turns within one category | 53 | 12 | 0 | 47 | +10.7 | +3.6 to +19.2 |
| Recent state only | All sessions | 155 | 88 | 0 | 173 | +21.2 | +14.3 to +28.7 |
| Recent state only | Multi-turn | 135 | 88 | 0 | 161 | +22.9 | +15.5 to +31.1 |
| Recent state only | 2+ final tools | 35 | 22 | 0 | 47 | +21.2 | +10.6 to +32.7 |

These intervals use 10,000 paired bootstrap draws over goals, keeping all forms and both histories of each contrast together. They describe variation in the authored sample. They cannot estimate the production conversion rate.

## What changed in the challenge groups

| Policy | Both pass given two valid setups | Valid program setups | Program success given setup | Correct final tool order |
| --- | --- | --- | --- | --- |
| Previous Qwen | 0/4 | 24/64 | 0/24 | 0/64 |
| Seventh context policy | 21/30 | 50/64 | 29/50 | 44/64 |
| Sixth context policy | 10/28 | 50/64 | 12/50 | 27/64 |
| Seventh adapter, new executor | 24/32 | 50/64 | 27/50 | 38/64 |
| Context policy | 33/38 | 52/64 | 30/52 | 49/64 |
| No model history | 24/38 | 52/64 | 20/52 | 35/64 |
| Scene label only | 25/38 | 52/64 | 22/52 | 35/64 |
| Recent state only | 17/38 | 52/64 | 16/52 | 30/64 |

Seventh context policy runs the archived service from the [seventh sample](../topics/scores.md). Previous Qwen runs the restored service. The seventh adapter on the new executor uses the earlier Qwen readout and decoder with today's slot validation and service. All interventions preserve the setup and final request. No model history clears all final learned history features. Scene label only retains the scene. Both retain the full execution state. Recent state only removes inactive categories, the original criterion, the opening comparison and the prior choice group before the final plan and its execution. The latest criterion, comparison, winner, focus and active filters remain available.

## All turns, including setup

| Policy | Turns | Text using Qwen | Forwards | Fallback or failure | Median text ms | Bound preserved | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Qwen | 2828 | 2723/2808 | 2723 | 0 | 362.2 | 1709/2084 | 40/2084 |
| Seventh context policy | 2828 | 2798/2808 | 2798 | 0 | 430.9 | 1971/2084 | 15/2084 |
| Sixth context policy | 2828 | 2716/2808 | 2716 | 0 | 355.9 | 1759/2084 | 46/2084 |
| Seventh adapter, new executor | 2828 | 2798/2808 | 2798 | 0 | 358.2 | 1994/2084 | 16/2084 |
| Context policy | 2828 | 2798/2808 | 2798 | 0 | 360.3 | 2012/2084 | 11/2084 |
| No model history | 2828 | 2798/2808 | 2798 | 0 | 393.3 | 2004/2084 | 7/2084 |
| Scene label only | 2828 | 2798/2808 | 2798 | 0 | 427.5 | 2002/2084 | 9/2084 |
| Recent state only | 2828 | 2798/2808 | 2798 | 0 | 427.2 | 1952/2084 | 13/2084 |

A hook counts Qwen forwards. Timings exclude loading and describe this CPU host. A reply can avoid returning an out-of-bound card by asking a question and still fail the task. Bounds are measured on explicitly annotated turns.

## First failure of every missed context-policy session

| Session | Goal | Language | Wording | Turn | Expected | Observed | Missed checks | Passed before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| g-003 | boutique-compass | zh | direct | 13 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-005 | market-loop | en | direct | 11 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-006 | market-loop | en | conversational | 11 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-017 | lace-crossing | en | direct | 4 | choose_product | choose_product | decision |  |
| g-018 | lace-crossing | en | conversational | 4 | choose_product | choose_product | decision |  |
| g-019 | lace-crossing | zh | direct | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-020 | lace-crossing | zh | conversational | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-022 | midnight-clutch | en | conversational | 7 | choose_product | memory_status | tool_sequence, decision |  |
| g-030 | after-trip | en | conversational | 8 | choose_product | choose_product | decision |  |
| g-033 | transit-circuit | en | direct | 2 | choose_product | refine_search | tool_sequence, decision, context, cards, constraints |  |
| g-034 | transit-circuit | en | conversational | 2 | choose_product | refine_search | tool_sequence, decision, context, cards, constraints |  |
| g-039 | shoes-and-satchel | zh | direct | 4 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-040 | shoes-and-satchel | zh | conversational | 4 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-041 | checkout-notebook | en | direct | 6 | get_product_details | get_product_details | reference |  |
| g-042 | checkout-notebook | en | conversational | 6 | get_product_details | get_product_details | reference |  |
| g-047 | office-and-court | zh | direct | 6 | refine_search | refine_search | context |  |
| g-048 | office-and-court | zh | conversational | 6 | refine_search | refine_search | context |  |
| g-051 | silver-zip | zh | direct | 1 | search_products | search_products | context, cards, constraints |  |
| g-052 | silver-zip | zh | conversational | 1 | search_products | search_products | context, cards, constraints |  |
| g-061 | weave-log | en | direct | 7 | refine_search | refine_search | context |  |
| g-062 | weave-log | en | conversational | 7 | refine_search | refine_search | context |  |
| g-063 | weave-log | zh | direct | 7 | refine_search | refine_search | context |  |
| g-064 | weave-log | zh | conversational | 7 | refine_search | refine_search | context |  |
| g-065 | harbor-earliest | en | direct | 2 | compare_products | compare_products | reference |  |
| g-066 | harbor-earliest | en | conversational | 2 | compare_products | compare_products | reference |  |
| g-076 | wrist-reroute | zh | conversational | 7 | get_product_details | get_product_details | reference |  |
| g-080 | storefront-count | zh | conversational | 7 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-081 | fitness-slip | en | direct | 6 | get_product_details | get_product_details | reference |  |
| g-084 | fitness-slip | zh | conversational | 6 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-086 | runner-card | en | conversational | 5 | compare_products | compare_products choose_product | tool_sequence, reference |  |
| g-088 | runner-card | zh | conversational | 5 | compare_products | choose_product | tool_sequence, reference |  |
| g-093 | dry-run-page | en | direct | 4 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-094 | dry-run-page | en | conversational | 4 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-095 | dry-run-page | zh | direct | 4 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-096 | dry-run-page | zh | conversational | 4 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-103 | companion-abroad | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-104 | companion-abroad | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-105 | gym-shower | en | direct | 2 | get_product_details | read_only | tool_sequence, reference, cards, constraints |  |
| g-106 | gym-shower | en | conversational | 2 | get_product_details | read_only | tool_sequence, reference, cards, constraints |  |
| g-112 | halfway-accessory | zh | conversational | 7 | compare_products choose_product | choose_product | tool_sequence, decision, compare_products |  |
| g-120 | overnight-errand | zh | conversational | 3 | search_products choose_product | search_products choose_product | context, protected |  |
| g-129 | weekday-weekend | en | direct | 5 | search_products | search_products | context, constraints |  |
| g-130 | weekday-weekend | en | conversational | 5 | search_products | search_products | context, constraints |  |
| g-131 | weekday-weekend | zh | direct | 11 | refine_search | refine_search | context |  |
| g-132 | weekday-weekend | zh | conversational | 11 | refine_search | refine_search | context |  |
| g-133 | belt-format | en | direct | 5 | refine_search | refine_search | context |  |
| g-134 | belt-format | en | conversational | 5 | refine_search | refine_search | context |  |
| g-135 | belt-format | zh | direct | 5 | refine_search | refine_search | context |  |
| g-136 | belt-format | zh | conversational | 5 | refine_search | refine_search | context |  |
| g-137 | purple-aisle | en | direct | 7 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-138 | purple-aisle | en | conversational | 7 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-142 | carry-on-no-stock | en | conversational | 6 | search_products | search_products | context |  |
| g-143 | carry-on-no-stock | zh | direct | 4 | show_more | refine_search | tool_sequence, pagination |  |
| g-144 | carry-on-no-stock | zh | conversational | 4 | show_more | refine_search | tool_sequence, pagination |  |
| g-145 | sleeve-ticket | en | direct | 3 | refine_search | refine_search | context |  |
| g-146 | sleeve-ticket | en | conversational | 3 | refine_search | refine_search | context |  |
| g-148 | sleeve-ticket | zh | conversational | 5 | refine_search | refine_search | context |  |
| g-150 | sand-and-sky | en | conversational | 7 | search_products | search_products | context, constraints |  |
| g-152 | sand-and-sky | zh | conversational | 7 | search_products | search_products | context, constraints |  |
| g-153 | textile-desk | en | direct | 3 | search_products | search_products | context |  |
| g-154 | textile-desk | en | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-155 | textile-desk | zh | direct | 3 | search_products | search_products | context |  |
| g-156 | textile-desk | zh | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-157 | tracks-revision | en | direct | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-158 | tracks-revision | en | conversational | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-162 | lace-lower-bound | en | conversational | 6 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-165 | max-or-millinery | en | direct | 7 | search_products compare_products | search_products ask_clarification | tool_sequence, reference, context |  |
| g-167 | max-or-millinery | zh | direct | 7 | search_products compare_products | search_products compare_products | context, protected |  |
| g-168 | max-or-millinery | zh | conversational | 7 | search_products compare_products | search_products compare_products | context, protected |  |
| g-169 | guard-inclusive | en | direct | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-170 | guard-inclusive | en | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-171 | guard-inclusive | zh | direct | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-172 | guard-inclusive | zh | conversational | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-173 | half-dollar-hold | en | direct | 3 | search_products | search_products | context, protected |  |
| g-174 | half-dollar-hold | en | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-176 | half-dollar-hold | zh | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-177 | threshold-reset | en | direct | 5 | refine_search | refine_search | context |  |
| g-178 | threshold-reset | en | conversational | 5 | refine_search | show_more | tool_sequence, context |  |
| g-179 | threshold-reset | zh | direct | 3 | compare_products | compare_products | reference |  |
| g-180 | threshold-reset | zh | conversational | 3 | compare_products | compare_products | reference |  |
| g-181 | inclusive-tote | en | direct | 1 | search_products | search_products | context, constraints |  |
| g-182 | inclusive-tote | en | conversational | 1 | search_products | search_products | context, constraints |  |
| g-184 | inclusive-tote | zh | conversational | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-189 | numeric-parallel | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-190 | numeric-parallel | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected | yes |
| g-192 | numeric-parallel | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-194 | four-shelves | en | conversational | 14 | ask_clarification | memory_status | tool_sequence, context, cards |  |
| g-201 | weekend-undo | en | direct | 5 | start_over | ask_clarification | tool_sequence, context |  |
| g-202 | weekend-undo | en | conversational | 5 | start_over | ask_clarification | tool_sequence, context |  |
| g-203 | weekend-undo | zh | direct | 5 | start_over | ask_clarification | tool_sequence, context |  |
| g-204 | weekend-undo | zh | conversational | 5 | start_over | ask_clarification | tool_sequence, context |  |
| g-205 | two-budgets-later | en | direct | 3 | ask_clarification | ask_clarification | context |  |
| g-206 | two-budgets-later | en | conversational | 3 | ask_clarification | ask_clarification | context |  |
| g-207 | two-budgets-later | zh | direct | 3 | ask_clarification | ask_clarification | context |  |
| g-208 | two-budgets-later | zh | conversational | 3 | ask_clarification | ask_clarification | context |  |
| g-210 | cold-snap-refusal | en | conversational | 3 | decline | refine_search | tool_sequence, context, no_match |  |
| g-212 | cold-snap-refusal | zh | conversational | 3 | decline | refine_search | tool_sequence, context, no_match |  |
| g-214 | stocked-or-nothing | en | conversational | 2 | refine_search | refine_search | context, cards, constraints |  |
| g-215 | stocked-or-nothing | zh | direct | 2 | refine_search | decline | tool_sequence, context, cards, constraints |  |
| g-216 | stocked-or-nothing | zh | conversational | 2 | refine_search | refine_search | context, cards, constraints |  |
| g-227 | photo-reroute | zh | direct | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-228 | photo-reroute | zh | conversational | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |  |
| g-233 | photo-or-colour | en | direct | 3 | get_product_details | show_more get_product_details | tool_sequence, reference, context | yes |
| g-234 | photo-or-colour | en | conversational | 3 | get_product_details | show_more get_product_details | tool_sequence, reference, context |  |
| g-246 | metal-fastener | en | conversational | 1 | search_products | search_products | intent |  |
| g-248 | metal-fastener | zh | conversational | 1 | search_products | search_products ask_clarification | tool_sequence, context | yes |
| g-249 | neck-charm | en | direct | 1 | search_products | search_products | intent |  |
| g-250 | neck-charm | en | conversational | 1 | search_products | search_products | intent |  |
| g-253 | morning-layer | en | direct | 1 | search_products | search_products | intent |  |
| g-258 | canvas-color-a | en | conversational | 16 | search_products | search_products | context, constraints, protected |  |
| g-259 | canvas-color-a | zh | direct | 6 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-260 | canvas-color-a | zh | conversational | 6 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-262 | canvas-color-b | en | conversational | 16 | search_products | search_products | context, constraints, protected |  |
| g-263 | canvas-color-b | zh | direct | 1 | search_products | search_products | context, constraints |  |
| g-264 | canvas-color-b | zh | conversational | 1 | search_products | search_products | context, constraints |  |
| g-265 | copper-memory-a | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-266 | copper-memory-a | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-269 | copper-memory-b | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-270 | copper-memory-b | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-281 | window-history-a | en | direct | 10 | choose_product | choose_product | decision |  |
| g-282 | window-history-a | en | conversational | 10 | choose_product | choose_product | decision |  |
| g-284 | window-history-a | zh | conversational | 13 | compare_products | choose_product | tool_sequence, reference |  |
| g-285 | window-history-b | en | direct | 10 | choose_product | choose_product | decision |  |
| g-286 | window-history-b | en | conversational | 10 | choose_product | choose_product | decision |  |
| g-288 | window-history-b | zh | conversational | 13 | compare_products | choose_product | tool_sequence, reference |  |
| g-297 | wrist-number-a | en | direct | 6 | search_products | search_products | context |  |
| g-298 | wrist-number-a | en | conversational | 6 | search_products | search_products | context |  |
| g-300 | wrist-number-a | zh | conversational | 6 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-301 | wrist-number-b | en | direct | 1 | search_products | search_products | context, constraints |  |
| g-302 | wrist-number-b | en | conversational | 1 | search_products | search_products | context, constraints |  |
| g-304 | wrist-number-b | zh | conversational | 6 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |  |
| g-329 | opening-flats-a | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-330 | opening-flats-a | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-332 | opening-flats-a | zh | conversational | 7 | choose_product | choose_product | decision |  |
| g-333 | opening-flats-b | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-334 | opening-flats-b | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |  |
| g-336 | opening-flats-b | zh | conversational | 7 | choose_product | choose_product | decision |  |
| g-337 | neighboring-pair-a | en | direct | 4 | get_product_details | get_product_details | reference |  |
| g-341 | neighboring-pair-b | en | direct | 4 | get_product_details | get_product_details | reference |  |
| g-353 | shop-visits | en | direct | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-355 | shop-visits | zh | direct | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-362 | rehearsal-wear | en | conversational | 1 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product get_product_details | context |  |
| g-364 | rehearsal-wear | zh | conversational | 1 | search_products compare_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |  |
| g-365 | portable-choice | en | direct | 2 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-366 | portable-choice | en | conversational | 2 | search_products compare_products choose_product | search_products compare_products choose_product | context, constraints |  |
| g-368 | portable-choice | zh | conversational | 2 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |  |
| g-372 | trailside-kit | zh | conversational | 3 | search_products choose_product get_product_details | search_products choose_product | tool_sequence, get_product_details |  |
| g-377 | shelf-transition | en | direct | 1 | search_products | search_products | context |  |
| g-378 | shelf-transition | en | conversational | 1 | search_products | search_products | context |  |
| g-379 | shelf-transition | zh | direct | 5 | show_more compare_products choose_product | ask_clarification | tool_sequence, pagination, context, cards, constraints, decision |  |
| g-383 | workwear-drift | zh | direct | 7 | get_product_details | get_product_details | reference |  |
| g-384 | workwear-drift | zh | conversational | 7 | get_product_details | get_product_details | reference |  |
| g-385 | stacked-sleeves | en | direct | 8 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |  |
| g-387 | stacked-sleeves | zh | direct | 8 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |  |
| g-389 | denim-cap | en | direct | 5 | search_products compare_products choose_product | search_products compare_products choose_product | context, protected |  |
| g-390 | denim-cap | en | conversational | 5 | search_products compare_products choose_product | search_products compare_products choose_product | context, protected |  |
| g-392 | denim-cap | zh | conversational | 5 | search_products compare_products choose_product | search_products compare_products choose_product | context, constraints, protected, outside |  |
| g-393 | upper-pocket | en | direct | 5 | search_products | search_products | context |  |
| g-394 | upper-pocket | en | conversational | 5 | search_products | search_products | context |  |
| g-396 | upper-pocket | zh | conversational | 6 | search_products compare_products choose_product | ask_clarification | tool_sequence, context, cards, constraints, protected, decision |  |
| g-400 | campus-shuffle | zh | conversational | 5 | search_products choose_product get_product_details | search_products choose_product | tool_sequence, get_product_details |  |
| g-403 | fresh-cutoff | zh | direct | 5 | refine_search compare_products choose_product | ask_clarification | tool_sequence, context, cards, constraints, protected, decision |  |
| g-405 | airport-family | en | direct | 3 | refine_search | search_products | tool_sequence |  |
| g-406 | airport-family | en | conversational | 3 | refine_search | search_products | tool_sequence |  |
| g-407 | airport-family | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-408 | airport-family | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |  |
| g-409 | list-interruption | en | direct | 3 | search_products compare_products choose_product | search_products compare_products choose_product | context, constraints |  |
| g-410 | list-interruption | en | conversational | 3 | search_products compare_products choose_product | search_products compare_products choose_product | context, constraints |  |
| g-411 | list-interruption | zh | direct | 3 | search_products compare_products choose_product | search_products compare_products choose_product | context, constraints |  |
| g-412 | list-interruption | zh | conversational | 3 | search_products compare_products choose_product | search_products compare_products choose_product | context, constraints |  |
| g-414 | turntable | en | conversational | 16 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product get_product_details | decision, compare_products |  |
| g-415 | turntable | zh | direct | 9 | get_product_details | get_product_details | reference |  |
| g-416 | turntable | zh | conversational | 9 | get_product_details | get_product_details | reference |  |
