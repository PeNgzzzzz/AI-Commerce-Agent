# Regression on earlier requests

These shopping goals were available during development. Use [the new evaluation](scores.md) for generalization. The two versions share the original scorer, catalog, retriever and ranker. Each gain or loss counts a full session.

| Suite | Turns | Previous Qwen | Context policy | Gained | Lost | Qwen / text | Fallback or failure | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| first-context | 940 | 247/416 | 317/416 | 80 | 10 | 899/912 | 0 | 0/680 |
| second-context | 936 | 241/416 | 325/416 | 94 | 10 | 898/908 | 0 | 0/696 |
| third-context | 936 | 273/416 | 320/416 | 60 | 13 | 905/908 | 0 | 0/636 |
| fourth-context | 972 | 255/416 | 283/416 | 40 | 12 | 932/944 | 0 | 0/660 |
| fifth-context | 1020 | 249/416 | 285/416 | 47 | 11 | 987/992 | 0 | 0/804 |
| scripts | 245 | 103/105 | 103/105 | 0 | 0 | 219/234 | 0 | 0/56 |
| primary | 476 | 149/256 | 188/256 | 50 | 11 | 448/456 | 0 | 0/136 |
| audit | 228 | 72/128 | 89/128 | 20 | 3 | 210/216 | 0 | 0/136 |
| release | 252 | 57/128 | 82/128 | 32 | 7 | 235/236 | 0 | 0/136 |
| confirm | 228 | 57/128 | 78/128 | 25 | 4 | 207/212 | 0 | 0/136 |
| guard | 104 | 28/64 | 34/64 | 8 | 2 | 100/104 | 0 | 0/104 |
| final | 364 | 77/192 | 159/192 | 84 | 2 | 336/340 | 0 | 0/264 |

## Previous 192-session set

| Group | Previous Qwen | Context policy |
| --- | --- | --- |
| priority | 6/24 | 21/24 |
| dialogue | 12/24 | 22/24 |
| reference | 8/24 | 22/24 |
| compound | 7/24 | 23/24 |
| revision | 9/24 | 20/24 |
| limits | 9/24 | 16/24 |
| recovery | 11/24 | 20/24 |
| indirect | 15/24 | 15/24 |

## First failure for sessions that used to pass

| Suite | Session | Turn | Expected | Observed | Checks |
| --- | --- | --- | --- | --- | --- |
| first-context | g-021 | 4 | choose_product | choose_product | decision |
| first-context | g-028 | 3 | choose_product | choose_product | decision |
| first-context | g-096 | 4 | get_product_details | get_product_details | reference |
| first-context | g-132 | 3 | refine_search | refine_search | context, constraints |
| first-context | g-145 | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| first-context | g-150 | 3 | show_more | search_products | tool_sequence, pagination, context, cards, constraints |
| first-context | g-202 | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| first-context | g-224 | 2 | refine_search | refine_search try_alternative | tool_sequence |
| first-context | g-313 | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| first-context | g-359 | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |
| second-context | g-018 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| second-context | g-077 | 4 | get_product_details | choose_product get_product_details | tool_sequence |
| second-context | g-084 | 3 | get_product_details | get_product_details | reference |
| second-context | g-128 | 2 | refine_search choose_product | refine_search choose_product | decision |
| second-context | g-134 | 2 | refine_search | refine_search | context |
| second-context | g-158 | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-218 | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| second-context | g-354 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| second-context | g-403 | 3 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |
| second-context | g-407 | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |
| third-context | g-071 | 3 | find_similar | refine_search | tool_sequence, reference, context, cards |
| third-context | g-081 | 3 | get_product_details | get_product_details | reference |
| third-context | g-107 | 1 | search_products choose_product | search_products ask_clarification | tool_sequence, decision, context |
| third-context | g-120 | 2 | show_more compare_products | show_more ask_clarification | tool_sequence, reference, context |
| third-context | g-126 | 2 | compare_products choose_product | show_more compare_products choose_product | tool_sequence, context, decision |
| third-context | g-214 | 2 | decline | ask_clarification | tool_sequence, context, no_match |
| third-context | g-267 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-268 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-271 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-272 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-387 | 3 | refine_search compare_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, compare_products |
| third-context | g-407 | 2 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |
| third-context | g-410 | 2 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |
| fourth-context | g-006 | 3 | choose_product | get_product_details | tool_sequence, decision |
| fourth-context | g-082 | 3 | get_product_details | get_product_details | reference |
| fourth-context | g-083 | 3 | get_product_details | get_product_details | reference |
| fourth-context | g-145 | 2 | refine_search | refine_search | context |
| fourth-context | g-295 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| fourth-context | g-361 | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |
| fourth-context | g-362 | 1 | search_products compare_products choose_product get_product_details | search_products ask_clarification | tool_sequence, context, decision, compare_products, get_product_details |
| fourth-context | g-374 | 1 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product get_product_details | decision, compare_products |
| fourth-context | g-380 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| fourth-context | g-398 | 2 | show_more choose_product get_product_details | show_more ask_clarification | tool_sequence, context, decision, get_product_details |
| fourth-context | g-404 | 2 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, decision, compare_products, get_product_details |
| fourth-context | g-415 | 2 | refine_search compare_products choose_product get_product_details | refine_search choose_product get_product_details | tool_sequence, compare_products |
| fifth-context | g-014 | 4 | choose_product | choose_product | decision |
| fifth-context | g-048 | 3 | choose_product | choose_product | decision |
| fifth-context | g-073 | 3 | get_product_details | get_product_details | reference |
| fifth-context | g-128 | 3 | refine_search compare_products | refine_search ask_clarification | tool_sequence, reference, context |
| fifth-context | g-132 | 3 | search_products | search_products | context, protected |
| fifth-context | g-260 | 5 | choose_product | choose_product | decision |
| fifth-context | g-264 | 5 | choose_product | choose_product | decision |
| fifth-context | g-316 | 3 | find_similar | ask_clarification | tool_sequence, reference, context, cards, constraints |
| fifth-context | g-320 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| fifth-context | g-355 | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |
| fifth-context | g-376 | 1 | search_products compare_products choose_product | search_products ask_clarification | tool_sequence, context, decision, compare_products |
| primary | g-009 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| primary | g-029 | 2 | choose_product | compare_products choose_product | tool_sequence, decision |
| primary | g-042 | 3 | ask_clarification | choose_product | tool_sequence, context, cards |
| primary | g-050 | 3 | choose_product | choose_product | decision |
| primary | g-053 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| primary | g-072 | 3 | get_product_details | get_product_details | reference |
| primary | g-078 | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |
| primary | g-122 | 2 | refine_search choose_product | refine_search choose_product | decision |
| primary | g-157 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| primary | g-206 | 2 | decline | refine_search | tool_sequence, context, no_match |
| primary | g-209 | 2 | ask_clarification | search_products | tool_sequence, context, no_match |
| audit | g-074 | 2 | show_more | show_more choose_product | tool_sequence |
| audit | g-076 | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| audit | g-103 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-008 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards |
| release | g-030 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| release | g-042 | 3 | find_cheaper | ask_clarification | tool_sequence, reference, context, cards, constraints |
| release | g-057 | 2 | refine_search choose_product | search_products choose_product | tool_sequence, context |
| release | g-079 | 2 | refine_search | refine_search ask_clarification | tool_sequence, context |
| release | g-108 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-128 | 1 | search_products | search_products choose_product | tool_sequence |
| confirm | g-012 | 3 | choose_product | choose_product | decision |
| confirm | g-021 | 3 | choose_product | search_products choose_product | tool_sequence, decision, context |
| confirm | g-022 | 3 | choose_product | choose_product | decision |
| confirm | g-050 | 2 | refine_search choose_product | refine_search choose_product | decision |
| guard | g-033 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| guard | g-053 | 2 | choose_product | choose_product | decision |
| final | g-163 | 1 | search_products | search_products | context, cards, no_match |
| final | g-167 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
