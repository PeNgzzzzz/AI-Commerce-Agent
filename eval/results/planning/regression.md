# Regression on earlier requests

These shopping goals were available during development. Use [the new evaluation](scores.md) for generalization. The two versions share the original scorer, catalog, retriever and ranker. Each gain or loss counts a full session.

| Suite | Turns | Previous Qwen | Context policy | Gained | Lost | Qwen / text | Fallback or failure | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| first-context | 940 | 247/416 | 316/416 | 78 | 9 | 898/912 | 0 | 0/680 |
| second-context | 936 | 241/416 | 306/416 | 84 | 19 | 894/908 | 0 | 0/696 |
| scripts | 245 | 103/105 | 102/105 | 0 | 1 | 219/234 | 0 | 0/56 |
| primary | 476 | 149/256 | 186/256 | 48 | 11 | 447/456 | 0 | 0/136 |
| audit | 228 | 72/128 | 87/128 | 22 | 7 | 210/216 | 0 | 0/136 |
| release | 252 | 57/128 | 83/128 | 30 | 4 | 235/236 | 0 | 0/136 |
| confirm | 228 | 57/128 | 75/128 | 23 | 5 | 207/212 | 0 | 0/136 |
| guard | 104 | 28/64 | 34/64 | 9 | 3 | 100/104 | 0 | 0/104 |
| final | 364 | 77/192 | 158/192 | 84 | 3 | 336/340 | 0 | 0/264 |

## Previous 192-session set

| Group | Previous Qwen | Context policy |
| --- | --- | --- |
| priority | 6/24 | 21/24 |
| dialogue | 12/24 | 22/24 |
| reference | 8/24 | 22/24 |
| compound | 7/24 | 23/24 |
| revision | 9/24 | 19/24 |
| limits | 9/24 | 15/24 |
| recovery | 11/24 | 21/24 |
| indirect | 15/24 | 15/24 |

## First failure for sessions that used to pass

| Suite | Session | Turn | Expected | Observed | Checks |
| --- | --- | --- | --- | --- | --- |
| first-context | g-048 | 3 | ask_clarification | ask_clarification | scope |
| first-context | g-096 | 4 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| first-context | g-117 | 2 | refine_search compare_products | refine_search compare_products choose_product | tool_sequence, reference |
| first-context | g-132 | 3 | refine_search | refine_search | context, constraints |
| first-context | g-145 | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| first-context | g-224 | 2 | refine_search | refine_search try_alternative | tool_sequence |
| first-context | g-271 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| first-context | g-305 | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| first-context | g-309 | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| second-context | g-018 | 4 | choose_product | choose_product | decision |
| second-context | g-077 | 4 | get_product_details | choose_product get_product_details | tool_sequence |
| second-context | g-084 | 3 | get_product_details | get_product_details | reference |
| second-context | g-134 | 2 | refine_search | refine_search | context |
| second-context | g-152 | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |
| second-context | g-224 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-284 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| second-context | g-288 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| second-context | g-289 | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-290 | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-293 | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-294 | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-323 | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-324 | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-327 | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-354 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| second-context | g-388 | 2 | show_more compare_products choose_product | show_more compare_products choose_product | decision, compare_products |
| second-context | g-404 | 3 | compare_products choose_product get_product_details | compare_products choose_product get_product_details | decision, compare_products |
| second-context | g-407 | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |
| scripts | edit-upload | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, intent |
| primary | g-009 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| primary | g-029 | 2 | choose_product | compare_products choose_product | tool_sequence, decision |
| primary | g-050 | 3 | choose_product | choose_product | decision |
| primary | g-072 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| primary | g-078 | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |
| primary | g-147 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| primary | g-156 | 2 | refine_search | search_products | tool_sequence, context |
| primary | g-177 | 1 | search_products | search_products ask_clarification | tool_sequence, context |
| primary | g-209 | 2 | ask_clarification | ask_clarification | context, no_match |
| primary | g-211 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
| primary | g-218 | 2 | refine_search | decline | tool_sequence, context, cards, constraints |
| audit | g-016 | 2 | choose_product | choose_product | decision |
| audit | g-043 | 1 | search_products | search_products compare_products | tool_sequence |
| audit | g-044 | 1 | search_products | search_products compare_products | tool_sequence |
| audit | g-071 | 2 | refine_search | refine_search ask_clarification | tool_sequence, context |
| audit | g-074 | 2 | show_more | show_more choose_product | tool_sequence |
| audit | g-076 | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| audit | g-103 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-010 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| release | g-030 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| release | g-057 | 2 | refine_search choose_product | search_products choose_product | tool_sequence, context |
| release | g-079 | 2 | refine_search | refine_search ask_clarification | tool_sequence, context |
| confirm | g-018 | 2 | ask_clarification | ask_clarification | scope, context |
| confirm | g-021 | 3 | choose_product | search_products ask_clarification | tool_sequence, decision, context |
| confirm | g-024 | 3 | choose_product | choose_product | decision |
| confirm | g-032 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| confirm | g-089 | 1 | search_products | search_products | context, constraints |
| guard | g-021 | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| guard | g-033 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| guard | g-053 | 2 | choose_product | choose_product | decision |
| final | g-046 | 2 | refine_search | refine_search | context, constraints |
| final | g-103 | 3 | search_products | search_products | context |
| final | g-162 | 1 | search_products | search_products | context, cards, no_match |
