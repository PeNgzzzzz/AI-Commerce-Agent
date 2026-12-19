# Regression on earlier requests

These shopping goals were available during development. Use [the new evaluation](scores.md) for generalization. The two versions share the original scorer, catalog, retriever and ranker. Each gain or loss counts a full session.

| Suite | Turns | Previous Qwen | Context policy | Gained | Lost | Qwen / text | Fallback or failure | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| first-context | 940 | 247/416 | 316/416 | 76 | 7 | 899/912 | 0 | 0/680 |
| second-context | 936 | 241/416 | 319/416 | 93 | 15 | 898/908 | 0 | 0/696 |
| third-context | 936 | 273/416 | 318/416 | 58 | 13 | 905/908 | 0 | 0/636 |
| fourth-context | 972 | 255/416 | 269/416 | 32 | 18 | 932/944 | 0 | 0/660 |
| scripts | 245 | 103/105 | 100/105 | 0 | 3 | 219/234 | 0 | 0/56 |
| primary | 476 | 149/256 | 186/256 | 45 | 8 | 448/456 | 0 | 0/136 |
| audit | 228 | 72/128 | 87/128 | 21 | 6 | 210/216 | 0 | 0/136 |
| release | 252 | 57/128 | 87/128 | 33 | 3 | 235/236 | 0 | 0/136 |
| confirm | 228 | 57/128 | 82/128 | 28 | 3 | 207/212 | 0 | 0/136 |
| guard | 104 | 28/64 | 36/64 | 9 | 1 | 100/104 | 0 | 0/104 |
| final | 364 | 77/192 | 156/192 | 83 | 4 | 336/340 | 0 | 0/264 |

## Previous 192-session set

| Group | Previous Qwen | Context policy |
| --- | --- | --- |
| priority | 6/24 | 20/24 |
| dialogue | 12/24 | 22/24 |
| reference | 8/24 | 20/24 |
| compound | 7/24 | 23/24 |
| revision | 9/24 | 20/24 |
| limits | 9/24 | 16/24 |
| recovery | 11/24 | 20/24 |
| indirect | 15/24 | 15/24 |

## First failure for sessions that used to pass

| Suite | Session | Turn | Expected | Observed | Checks |
| --- | --- | --- | --- | --- | --- |
| first-context | g-008 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| first-context | g-048 | 3 | ask_clarification | ask_clarification | scope |
| first-context | g-144 | 2 | search_products | search_products | context |
| first-context | g-150 | 3 | show_more | search_products | tool_sequence, pagination, context, cards, constraints |
| first-context | g-224 | 2 | refine_search | refine_search try_alternative | tool_sequence |
| first-context | g-313 | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| first-context | g-374 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| second-context | g-018 | 4 | choose_product | choose_product | decision |
| second-context | g-051 | 1 | ask_clarification | search_products | tool_sequence, context |
| second-context | g-077 | 4 | get_product_details | choose_product get_product_details | tool_sequence |
| second-context | g-084 | 3 | get_product_details | get_product_details | reference |
| second-context | g-095 | 4 | compare_products | show_more | tool_sequence, reference, cards, constraints |
| second-context | g-115 | 2 | refine_search compare_products | refine_search compare_products choose_product | tool_sequence, reference |
| second-context | g-134 | 2 | refine_search | refine_search | context |
| second-context | g-218 | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| second-context | g-284 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| second-context | g-288 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| second-context | g-354 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| second-context | g-391 | 2 | refine_search compare_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, compare_products |
| second-context | g-403 | 3 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |
| second-context | g-404 | 3 | compare_products choose_product get_product_details | refine_search compare_products choose_product get_product_details | tool_sequence, decision |
| second-context | g-407 | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |
| third-context | g-051 | 1 | ask_clarification | search_products | tool_sequence, context, cards |
| third-context | g-071 | 3 | find_similar | refine_search | tool_sequence, reference, context, cards |
| third-context | g-265 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-268 | 4 | choose_product | choose_product | decision |
| third-context | g-269 | 2 | choose_product | choose_product | decision |
| third-context | g-271 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-272 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-363 | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |
| third-context | g-376 | 1 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product | tool_sequence, get_product_details |
| third-context | g-387 | 3 | refine_search compare_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, compare_products |
| third-context | g-396 | 2 | show_more compare_products choose_product get_product_details | show_more choose_product get_product_details | tool_sequence, compare_products |
| third-context | g-408 | 2 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |
| third-context | g-410 | 2 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |
| fourth-context | g-074 | 3 | find_similar | ask_clarification | tool_sequence, reference, context, cards, constraints |
| fourth-context | g-083 | 3 | get_product_details | get_product_details | reference |
| fourth-context | g-217 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
| fourth-context | g-219 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
| fourth-context | g-267 | 3 | show_more | show_more ask_clarification | tool_sequence, context |
| fourth-context | g-271 | 3 | show_more | show_more ask_clarification | tool_sequence, context |
| fourth-context | g-275 | 3 | compare_products | show_more compare_products | tool_sequence, reference, context |
| fourth-context | g-276 | 3 | compare_products | show_more compare_products | tool_sequence, reference, context |
| fourth-context | g-279 | 3 | compare_products | show_more compare_products | tool_sequence, reference, context |
| fourth-context | g-280 | 3 | compare_products | show_more compare_products | tool_sequence, reference, context |
| fourth-context | g-311 | 3 | find_cheaper | choose_product | tool_sequence, reference, context |
| fourth-context | g-356 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| fourth-context | g-362 | 1 | search_products compare_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |
| fourth-context | g-374 | 1 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product get_product_details | decision, compare_products |
| fourth-context | g-380 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| fourth-context | g-388 | 3 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product get_product_details | decision, get_product_details |
| fourth-context | g-404 | 2 | compare_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, context, decision, compare_products |
| fourth-context | g-415 | 2 | refine_search compare_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, compare_products |
| scripts | price-priority | 2 | ask_clarification | help | tool_sequence, context |
| scripts | rating-priority | 2 | ask_clarification | help | tool_sequence, context |
| scripts | sport-cap-photo | 2 | refine_search | search_products | tool_sequence, context |
| primary | g-009 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| primary | g-010 | 2 | choose_product | compare_products choose_product | tool_sequence, decision |
| primary | g-029 | 2 | choose_product | compare_products choose_product | tool_sequence, decision |
| primary | g-050 | 3 | choose_product | choose_product | decision |
| primary | g-053 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| primary | g-074 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| primary | g-206 | 2 | decline | refine_search | tool_sequence, context, no_match |
| primary | g-209 | 2 | ask_clarification | ask_clarification | context, no_match |
| audit | g-016 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| audit | g-045 | 3 | find_similar | ask_clarification | tool_sequence, reference, context, cards, constraints |
| audit | g-071 | 2 | refine_search | refine_search ask_clarification | tool_sequence, context |
| audit | g-074 | 2 | show_more | show_more choose_product | tool_sequence |
| audit | g-076 | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| audit | g-103 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-030 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| release | g-108 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-128 | 1 | search_products | search_products choose_product | tool_sequence |
| confirm | g-018 | 2 | ask_clarification | ask_clarification | scope, context |
| confirm | g-021 | 3 | choose_product | search_products choose_product | tool_sequence, decision, context |
| confirm | g-024 | 3 | choose_product | choose_product | decision |
| guard | g-053 | 2 | choose_product | choose_product | decision |
| final | g-064 | 2 | find_cheaper | refine_search ask_clarification | tool_sequence, reference, context, constraints |
| final | g-100 | 3 | refine_search | refine_search | context |
| final | g-154 | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| final | g-167 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
