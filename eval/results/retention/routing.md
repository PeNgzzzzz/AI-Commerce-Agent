# One product or three?

Both endings mention the same three categories in the same order. One asks for a single new or saved search. The other asks for one item of each type within a total budget. Every target position has two new searches and two returns, each with four bilingual variants. These 96 sessions are separate from the [main evaluation](scores.md).

| Version | First | Middle | Last | All three | Both correct | Final Qwen calls |
| --- | --- | --- | --- | --- | --- | --- |
| topics | 0/16 | 0/16 | 0/16 | 20/48 | 0/48 | 96/96 |
| retention | 10/16 | 2/16 | 9/16 | 23/48 | 13/48 | 96/96 |

A pass requires the full setup, exact tools, visible IDs, filters and catalog facts. For a list we also check the three types in order, stock and total cost against the stated cap. The count of pairs keeps language and wording fixed. The column for each position measures all steps through the requested search.

The current service gained 24 sessions and lost 0. The paired change was +25.0 pp (95% interval +14.6 to +34.4 pp, resampling twelve pairs of goals).

## Missed sessions on the current version

| Session | Goal | Language | Wording | First miss | Final actions |
| --- | --- | --- | --- | --- | --- |
| g-001 | weekday-trio-single | en | direct | 1 | search_products |
| g-002 | weekday-trio-single | en | conversational | 1 | search_products |
| g-005 | weekday-trio-basket | en | direct | 1 | plan_bundle search_candidates optimize_bundle |
| g-006 | weekday-trio-basket | en | conversational | 1 | ask_clarification |
| g-007 | weekday-trio-basket | zh | direct | 2 | ask_clarification |
| g-011 | desk-family-single | zh | direct | 2 | search_products |
| g-013 | desk-family-basket | en | direct | 2 | ask_clarification |
| g-014 | desk-family-basket | en | conversational | 2 | plan_bundle search_candidates optimize_bundle explain_tradeoff |
| g-017 | bangle-second-visit-single | en | direct | 3 | ask_clarification |
| g-021 | bangle-second-visit-basket | en | direct | 3 | ask_clarification |
| g-022 | bangle-second-visit-basket | en | conversational | 3 | ask_clarification |
| g-023 | bangle-second-visit-basket | zh | direct | 3 | ask_clarification |
| g-027 | city-purse-single | zh | direct | 2 | ask_clarification |
| g-028 | city-purse-single | zh | conversational | 2 | ask_clarification |
| g-031 | city-purse-basket | zh | direct | 2 | plan_bundle search_candidates optimize_bundle |
| g-032 | city-purse-basket | zh | conversational | 2 | ask_clarification |
| g-034 | indoor-seat-single | en | conversational | 2 | search_products |
| g-035 | indoor-seat-single | zh | direct | 2 | search_products |
| g-037 | indoor-seat-basket | en | direct | 2 | plan_bundle search_candidates optimize_bundle explain_tradeoff |
| g-038 | indoor-seat-basket | en | conversational | 2 | ask_clarification |
| g-041 | city-path-single | en | direct | 2 | search_products |
| g-042 | city-path-single | en | conversational | 2 | search_products |
| g-043 | city-path-single | zh | direct | 2 | search_products |
| g-044 | city-path-single | zh | conversational | 2 | search_products |
| g-045 | city-path-basket | en | direct | 2 | ask_clarification |
| g-046 | city-path-basket | en | conversational | 2 | ask_clarification |
| g-048 | city-path-basket | zh | conversational | 2 | ask_clarification |
| g-049 | train-timetable-single | en | direct | 3 | ask_clarification |
| g-050 | train-timetable-single | en | conversational | 3 | ask_clarification |
| g-051 | train-timetable-single | zh | direct | 3 | ask_clarification |
| g-052 | train-timetable-single | zh | conversational | 3 | search_products |
| g-054 | train-timetable-basket | en | conversational | 3 | ask_clarification |
| g-057 | pool-lane-single | en | direct | 3 | ask_clarification |
| g-058 | pool-lane-single | en | conversational | 3 | ask_clarification |
| g-059 | pool-lane-single | zh | direct | 3 | search_products |
| g-060 | pool-lane-single | zh | conversational | 3 | ask_clarification |
| g-061 | pool-lane-basket | en | direct | 3 | ask_clarification |
| g-064 | pool-lane-basket | zh | conversational | 3 | ask_clarification |
| g-065 | mountain-path-single | en | direct | 2 | search_products |
| g-066 | mountain-path-single | en | conversational | 2 | search_products |
| g-069 | mountain-path-basket | en | direct | 2 | ask_clarification |
| g-079 | cookout-light-basket | zh | direct | 2 | ask_clarification |
| g-081 | evening-recall-single | en | direct | 3 | ask_clarification |
| g-082 | evening-recall-single | en | conversational | 3 | ask_clarification |
| g-084 | evening-recall-single | zh | conversational | 3 | ask_clarification |
| g-085 | evening-recall-basket | en | direct | 3 | ask_clarification |
| g-086 | evening-recall-basket | en | conversational | 3 | ask_clarification |
| g-090 | button-recall-single | en | conversational | 3 | ask_clarification |
| g-092 | button-recall-single | zh | conversational | 3 | ask_clarification |
| g-093 | button-recall-basket | en | direct | 3 | ask_clarification |
| g-094 | button-recall-basket | en | conversational | 3 | ask_clarification |
| g-096 | button-recall-basket | zh | conversational | 3 | ask_clarification |
