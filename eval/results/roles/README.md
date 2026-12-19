# Choosing among three categories

We froze the service and scoring code before writing 24 pairs of bilingual conversations. Each pair has two endings in the same mention order. One asks for a single category, the other for all three with a total cap. Each ending has two wordings per language. A pass requires every setup turn and the exact tools, filters and catalog checks. We also check basket order, stock and total cost. Both means both endings pass for the same language and wording.

| Arm | All | First | Middle | Last | Basket | Both |
| --- | --- | --- | --- | --- | --- | --- |
| Retention | 92/192 | 16/32 | 12/32 | 18/32 | 46/96 | 29/96 |
| New validator, earlier heads | 118/192 | 16/32 | 12/32 | 19/32 | 71/96 | 44/96 |
| Validator + learned roles | 129/192 | 23/32 | 17/32 | 21/32 | 68/96 | 57/96 |
| Final model input without history | 128/192 | 21/32 | 19/32 | 20/32 | 68/96 | 56/96 |

The 2- and 6-turn sessions request a new category. The 3- and 13-turn sessions reopen a filtered search from turn one. Each length and target position has both a named and an unrelated active category. Length and type of request are linked in this design.

| Arm | 2 turns | 3 turns | 6 turns | 13 turns | EN | ZH | Turns with Qwen | Out of bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Retention | 29/48 | 19/48 | 26/48 | 18/48 | 38/96 | 54/96 | 1152 | 2 |
| New validator, earlier heads | 34/48 | 27/48 | 33/48 | 24/48 | 51/96 | 67/96 | 1152 | 2 |
| Validator + learned roles | 36/48 | 32/48 | 38/48 | 23/48 | 57/96 | 72/96 | 1152 | 2 |
| Final model input without history | 34/48 | 32/48 | 37/48 | 25/48 | 55/96 | 73/96 | 1152 | 2 |

The parser-only arm keeps the earlier Qwen readout. The last row removes history from the model input on the final turn only. The executor still has the session. Changes below compare the full new service with each baseline. The 95% interval resamples 24 independent sets of eight linked sessions, retaining both endings.

| Baseline | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- |
| Retention | 44 | 7 | +19.3 | +12.5 to +26.6 |
| New validator, earlier heads | 17 | 6 | +5.7 | +0.5 to +10.9 |

After digit masking and normalization, 432 unique utterances were checked against 168,763 earlier and training forms. In 17/24 pairs, all three categories are absent from the additional position training. All category names exist in the service catalog. This is a focused test following the [first three-type study](../retention/routing.md). The [earlier samples](regression.md) are replays. See the separate [budget source test](sources.md).

## Misses on the full service

| Task | Language | Wording | First miss | Final actions |
| --- | --- | --- | --- | --- |
| first-picnic-basket | en | conversational | 2 | ask_clarification |
| middle-campus-basket | zh | conversational | 2 | ask_clarification |
| middle-travel-single | en | direct | 2 | ask_clarification |
| middle-travel-single | zh | direct | 2 | search_products |
| last-silver-single | en | direct | 1 | search_products |
| last-silver-single | en | conversational | 1 | search_products |
| last-silver-basket | en | direct | 1 | plan_bundle search_candidates optimize_bundle |
| last-silver-basket | en | conversational | 1 | plan_bundle search_candidates optimize_bundle |
| last-running-single | en | direct | 1 | search_products |
| last-running-single | en | conversational | 1 | search_products |
| last-running-basket | en | direct | 1 | ask_clarification |
| last-running-basket | en | conversational | 1 | plan_bundle search_candidates optimize_bundle |
| rewind-ski-single | en | direct | 2 | search_products |
| rewind-ski-single | en | conversational | 2 | search_products |
| rewind-ski-basket | en | direct | 2 | plan_bundle search_candidates optimize_bundle |
| rewind-ski-basket | en | conversational | 2 | plan_bundle search_candidates optimize_bundle |
| rewind-tennis-single | en | direct | 2 | search_products |
| rewind-tennis-single | en | conversational | 2 | search_products |
| rewind-tennis-single | zh | conversational | 3 | search_products |
| rewind-tennis-basket | en | direct | 2 | plan_bundle search_candidates optimize_bundle |
| rewind-tennis-basket | en | conversational | 2 | plan_bundle search_candidates optimize_bundle |
| rewind-tennis-basket | zh | conversational | 3 | ask_clarification |
| rewind-studio-single | zh | conversational | 3 | search_products |
| rewind-cotton-single | zh | direct | 2 | ask_clarification |
| rewind-cotton-single | zh | conversational | 2 | ask_clarification |
| rewind-cotton-basket | en | conversational | 3 | ask_clarification |
| rewind-cotton-basket | zh | direct | 2 | plan_bundle search_candidates optimize_bundle |
| rewind-cotton-basket | zh | conversational | 2 | ask_clarification |
| detour-shore-single | en | direct | 6 | ask_clarification |
| detour-shore-basket | en | direct | 6 | ask_clarification |
| detour-court-single | en | conversational | 6 | search_products |
| detour-court-single | zh | direct | 6 | ask_clarification |
| detour-court-single | zh | conversational | 6 | search_products |
| detour-weekend-single | en | direct | 6 | search_products |
| detour-tropical-single | en | direct | 4 | search_products |
| detour-tropical-single | en | conversational | 4 | search_products |
| detour-tropical-basket | en | direct | 4 | plan_bundle search_candidates optimize_bundle |
| detour-tropical-basket | en | conversational | 4 | plan_bundle search_candidates optimize_bundle |
| club-return-single | en | direct | 6 | search_products |
| club-return-single | en | conversational | 6 | search_products |
| club-return-single | zh | conversational | 13 | search_products |
| club-return-basket | en | direct | 6 | plan_bundle search_candidates optimize_bundle |
| club-return-basket | en | conversational | 6 | plan_bundle search_candidates optimize_bundle |
| cabinet-return-single | en | direct | 1 | search_products |
| cabinet-return-single | en | conversational | 1 | search_products |
| cabinet-return-single | zh | direct | 10 | search_products |
| cabinet-return-single | zh | conversational | 10 | search_products |
| cabinet-return-basket | en | direct | 1 | plan_bundle search_candidates optimize_bundle |
| cabinet-return-basket | en | conversational | 1 | plan_bundle search_candidates optimize_bundle |
| cabinet-return-basket | zh | direct | 10 | plan_bundle search_candidates optimize_bundle |
| cabinet-return-basket | zh | conversational | 10 | plan_bundle search_candidates optimize_bundle |
| rails-return-single | en | direct | 8 | search_products |
| rails-return-single | en | conversational | 8 | search_products |
| rails-return-single | zh | direct | 13 | search_products |
| rails-return-single | zh | conversational | 13 | search_products |
| rails-return-basket | en | direct | 8 | plan_bundle search_candidates optimize_bundle |
| rails-return-basket | en | conversational | 8 | plan_bundle search_candidates optimize_bundle |
| ceramic-return-single | zh | direct | 6 | search_products ask_clarification |
| ceramic-return-single | zh | conversational | 6 | search_products |
| ceramic-return-basket | zh | direct | 6 | plan_bundle search_candidates optimize_bundle |
| ceramic-return-basket | zh | conversational | 6 | plan_bundle search_candidates optimize_bundle |
| indoor-return-basket | zh | conversational | 13 | ask_clarification |
| banquet-return-single | zh | conversational | 13 | search_products |
