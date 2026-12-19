# Regression on earlier requests

These shopping goals were available during development. Use [the new evaluation](scores.md) for generalization. The two versions share the original scorer, catalog, retriever and ranker. Each gain or loss counts a full session.

| Suite | Turns | Previous Qwen | Context policy | Gained | Lost | Qwen / text | Fallback or failure | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| scripts | 245 | 103/105 | 102/105 | 0 | 1 | 219/234 | 0 | 0/56 |
| primary | 476 | 149/256 | 177/256 | 39 | 11 | 446/456 | 0 | 0/136 |
| audit | 228 | 72/128 | 91/128 | 22 | 3 | 210/216 | 0 | 0/136 |
| release | 252 | 57/128 | 80/128 | 26 | 3 | 235/236 | 0 | 0/136 |
| confirm | 228 | 57/128 | 71/128 | 18 | 4 | 208/212 | 0 | 1/136 |
| guard | 104 | 28/64 | 32/64 | 7 | 3 | 100/104 | 0 | 0/104 |
| final | 364 | 77/192 | 156/192 | 79 | 0 | 337/340 | 0 | 0/264 |

## Previous 192-session set

| Group | Previous Qwen | Context policy |
| --- | --- | --- |
| priority | 6/24 | 18/24 |
| dialogue | 12/24 | 21/24 |
| reference | 8/24 | 21/24 |
| compound | 7/24 | 22/24 |
| revision | 9/24 | 21/24 |
| limits | 9/24 | 16/24 |
| recovery | 11/24 | 22/24 |
| indirect | 15/24 | 15/24 |

## First failure for sessions that used to pass

| Suite | Session | Turn | Expected | Observed | Checks |
| --- | --- | --- | --- | --- | --- |
| scripts | denim-in-stock | 2 | refine_search | refine_search compare_products | tool_sequence |
| primary | g-010 | 2 | choose_product | refine_search compare_products choose_product | tool_sequence, decision |
| primary | g-050 | 3 | choose_product | choose_product | decision |
| primary | g-074 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| primary | g-139 | 2 | refine_search | refine_search | context |
| primary | g-147 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| primary | g-156 | 2 | refine_search | search_products | tool_sequence, context |
| primary | g-209 | 2 | ask_clarification | ask_clarification | context, no_match |
| primary | g-211 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
| primary | g-218 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| primary | g-235 | 1 | search_products | search_products choose_product | tool_sequence |
| primary | g-236 | 1 | search_products | search_products get_product_details | tool_sequence |
| audit | g-016 | 2 | choose_product | choose_product | decision |
| audit | g-074 | 2 | show_more | show_more ask_clarification | tool_sequence, context |
| audit | g-103 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-009 | 3 | choose_product | show_more choose_product | tool_sequence, decision, context |
| release | g-057 | 2 | refine_search choose_product | search_products choose_product | tool_sequence, context |
| release | g-128 | 1 | search_products | search_products choose_product | tool_sequence |
| confirm | g-021 | 3 | choose_product | refine_search ask_clarification | tool_sequence, decision, context |
| confirm | g-024 | 3 | choose_product | choose_product | decision |
| confirm | g-057 | 1 | search_products get_product_details | search_products get_product_details | reference |
| confirm | g-128 | 1 | search_products | search_products compare_products | tool_sequence |
| guard | g-021 | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| guard | g-050 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| guard | g-058 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
