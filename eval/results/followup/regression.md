# Regression on earlier requests

These shopping goals were available during development. Use [the new evaluation](scores.md) for generalization. The two versions share the original scorer, catalog, retriever and ranker. Each gain or loss counts a full session.

| Suite | Turns | Previous Qwen | Context policy | Gained | Lost | Qwen / text | Fallback or failure | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| first-context | 940 | 247/416 | 290/416 | 48 | 5 | 898/912 | 0 | 1/680 |
| scripts | 245 | 103/105 | 103/105 | 0 | 0 | 219/234 | 0 | 0/56 |
| primary | 476 | 149/256 | 179/256 | 40 | 10 | 446/456 | 0 | 0/136 |
| audit | 228 | 72/128 | 89/128 | 20 | 3 | 210/216 | 0 | 0/136 |
| release | 252 | 57/128 | 83/128 | 28 | 2 | 235/236 | 0 | 0/136 |
| confirm | 228 | 57/128 | 76/128 | 22 | 3 | 208/212 | 0 | 0/136 |
| guard | 104 | 28/64 | 34/64 | 9 | 3 | 100/104 | 0 | 0/104 |
| final | 364 | 77/192 | 154/192 | 81 | 4 | 337/340 | 0 | 1/264 |

## Previous 192-session set

| Group | Previous Qwen | Context policy |
| --- | --- | --- |
| priority | 6/24 | 20/24 |
| dialogue | 12/24 | 23/24 |
| reference | 8/24 | 22/24 |
| compound | 7/24 | 22/24 |
| revision | 9/24 | 19/24 |
| limits | 9/24 | 14/24 |
| recovery | 11/24 | 19/24 |
| indirect | 15/24 | 15/24 |

## First failure for sessions that used to pass

| Suite | Session | Turn | Expected | Observed | Checks |
| --- | --- | --- | --- | --- | --- |
| first-context | g-028 | 3 | choose_product | choose_product | decision |
| first-context | g-048 | 3 | ask_clarification | ask_clarification | scope |
| first-context | g-144 | 2 | search_products | search_products | context |
| first-context | g-365 | 1 | search_products choose_product get_product_details | search_products choose_product | tool_sequence, get_product_details |
| first-context | g-393 | 2 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product | tool_sequence, get_product_details |
| primary | g-008 | 2 | choose_product | choose_product | decision |
| primary | g-010 | 2 | choose_product | refine_search compare_products choose_product | tool_sequence, decision |
| primary | g-042 | 3 | ask_clarification | ask_clarification | scope |
| primary | g-050 | 3 | choose_product | choose_product | decision |
| primary | g-074 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| primary | g-139 | 2 | refine_search | refine_search | context |
| primary | g-147 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| primary | g-156 | 2 | refine_search | search_products | tool_sequence, context |
| primary | g-209 | 2 | ask_clarification | search_products | tool_sequence, context, no_match |
| primary | g-218 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| audit | g-016 | 2 | choose_product | choose_product | decision |
| audit | g-074 | 2 | show_more | show_more choose_product | tool_sequence |
| audit | g-103 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-079 | 2 | refine_search | refine_search ask_clarification | tool_sequence, context |
| release | g-128 | 1 | search_products | search_products choose_product | tool_sequence |
| confirm | g-018 | 2 | ask_clarification | ask_clarification | scope, context |
| confirm | g-021 | 3 | choose_product | refine_search choose_product | tool_sequence, decision, context |
| confirm | g-024 | 3 | choose_product | choose_product | decision |
| guard | g-021 | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| guard | g-050 | 2 | choose_product | refine_search choose_product | tool_sequence, decision, context |
| guard | g-058 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| final | g-018 | 2 | choose_product | choose_product get_product_details | tool_sequence, decision |
| final | g-118 | 3 | show_more | show_more compare_products | tool_sequence |
| final | g-124 | 1 | search_products | search_products ask_clarification | tool_sequence, context, constraints, protected |
| final | g-167 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
