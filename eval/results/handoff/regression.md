# Regression on earlier requests

These shopping goals were available during development. Use [the new evaluation](scores.md) for generalization. The two versions share the original scorer, catalog, retriever and ranker. Each gain or loss counts a full session.

| Suite | Turns | Previous Qwen | Context policy | Gained | Lost | Qwen / text | Fallback or failure | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| first-context | 940 | 247/416 | 317/416 | 79 | 9 | 899/912 | 0 | 0/680 |
| second-context | 936 | 241/416 | 309/416 | 83 | 15 | 898/908 | 0 | 0/696 |
| third-context | 936 | 273/416 | 320/416 | 53 | 6 | 905/908 | 0 | 0/636 |
| scripts | 245 | 103/105 | 103/105 | 0 | 0 | 219/234 | 0 | 0/56 |
| primary | 476 | 149/256 | 183/256 | 47 | 13 | 448/456 | 0 | 0/136 |
| audit | 228 | 72/128 | 85/128 | 20 | 7 | 210/216 | 0 | 0/136 |
| release | 252 | 57/128 | 82/128 | 29 | 4 | 235/236 | 0 | 0/136 |
| confirm | 228 | 57/128 | 80/128 | 25 | 2 | 207/212 | 0 | 0/136 |
| guard | 104 | 28/64 | 37/64 | 11 | 2 | 100/104 | 0 | 0/104 |
| final | 364 | 77/192 | 158/192 | 83 | 2 | 336/340 | 0 | 0/264 |

## Previous 192-session set

| Group | Previous Qwen | Context policy |
| --- | --- | --- |
| priority | 6/24 | 21/24 |
| dialogue | 12/24 | 22/24 |
| reference | 8/24 | 21/24 |
| compound | 7/24 | 23/24 |
| revision | 9/24 | 20/24 |
| limits | 9/24 | 15/24 |
| recovery | 11/24 | 21/24 |
| indirect | 15/24 | 15/24 |

## First failure for sessions that used to pass

| Suite | Session | Turn | Expected | Observed | Checks |
| --- | --- | --- | --- | --- | --- |
| first-context | g-008 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| first-context | g-028 | 3 | choose_product | choose_product | decision |
| first-context | g-048 | 3 | ask_clarification | ask_clarification | scope |
| first-context | g-096 | 4 | get_product_details | get_product_details | reference |
| first-context | g-132 | 3 | refine_search | refine_search | context, constraints |
| first-context | g-144 | 2 | search_products | search_products | context |
| first-context | g-145 | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| first-context | g-202 | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| first-context | g-224 | 2 | refine_search | refine_search try_alternative | tool_sequence |
| second-context | g-018 | 4 | choose_product | choose_product | decision |
| second-context | g-024 | 3 | choose_product | choose_product | decision |
| second-context | g-049 | 1 | ask_clarification | search_products | tool_sequence, context |
| second-context | g-077 | 4 | get_product_details | choose_product get_product_details | tool_sequence |
| second-context | g-134 | 2 | refine_search | refine_search | context |
| second-context | g-218 | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| second-context | g-250 | 1 | search_products | search_products get_product_details | tool_sequence |
| second-context | g-283 | 1 | search_products | search_products choose_product | tool_sequence |
| second-context | g-284 | 1 | search_products | search_products choose_product | tool_sequence |
| second-context | g-287 | 1 | search_products | search_products choose_product | tool_sequence |
| second-context | g-288 | 1 | search_products | search_products choose_product | tool_sequence |
| second-context | g-354 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| second-context | g-403 | 3 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |
| second-context | g-404 | 3 | compare_products choose_product get_product_details | compare_products choose_product get_product_details | decision, compare_products, get_product_details |
| second-context | g-407 | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |
| third-context | g-031 | 4 | choose_product | choose_product | decision |
| third-context | g-050 | 1 | ask_clarification | search_products | tool_sequence, context, cards |
| third-context | g-130 | 3 | search_products | search_products | context |
| third-context | g-139 | 2 | refine_search | refine_search | context |
| third-context | g-260 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-264 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| primary | g-009 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| primary | g-029 | 2 | choose_product | compare_products choose_product | tool_sequence, decision |
| primary | g-050 | 3 | choose_product | choose_product | decision |
| primary | g-060 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| primary | g-074 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| primary | g-122 | 2 | refine_search choose_product | refine_search choose_product | decision |
| primary | g-139 | 2 | refine_search | refine_search | context |
| primary | g-156 | 2 | refine_search | search_products | tool_sequence, context |
| primary | g-157 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| primary | g-177 | 1 | search_products | search_products ask_clarification | tool_sequence, context |
| primary | g-179 | 1 | search_products | search_products ask_clarification | tool_sequence, context |
| primary | g-206 | 2 | decline | refine_search | tool_sequence, context, no_match |
| primary | g-209 | 2 | ask_clarification | ask_clarification | context, no_match |
| audit | g-010 | 3 | choose_product | compare_products choose_product | tool_sequence, decision |
| audit | g-016 | 2 | choose_product | choose_product | decision |
| audit | g-017 | 1 | search_products | search_products | context, constraints |
| audit | g-018 | 1 | search_products | search_products | context, constraints |
| audit | g-036 | 3 | get_product_details | choose_product get_product_details | tool_sequence |
| audit | g-076 | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| audit | g-103 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-008 | 2 | choose_product | compare_products choose_product | tool_sequence, decision |
| release | g-030 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| release | g-108 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-128 | 1 | search_products | search_products choose_product | tool_sequence |
| confirm | g-018 | 2 | ask_clarification | ask_clarification | scope, context |
| confirm | g-021 | 3 | choose_product | search_products ask_clarification | tool_sequence, decision, context |
| guard | g-053 | 2 | choose_product | choose_product | decision |
| guard | g-058 | 3 | choose_product | compare_products | tool_sequence, decision |
| final | g-154 | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| final | g-167 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
