# Regression on earlier requests

These shopping goals were available during development. Use [the new evaluation](scores.md) for generalization. The two versions share the original scorer, catalog, retriever and ranker. Each gain or loss counts a full session.

| Suite | Turns | Previous Qwen | Context policy | Gained | Lost | Qwen / text | Fallback or failure | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| first-context | 940 | 247/416 | 318/416 | 79 | 8 | 905/912 | 0 | 0/680 |
| second-context | 936 | 241/416 | 324/416 | 100 | 17 | 902/908 | 0 | 0/696 |
| third-context | 936 | 273/416 | 327/416 | 67 | 13 | 906/908 | 0 | 0/636 |
| fourth-context | 972 | 255/416 | 283/416 | 43 | 15 | 934/944 | 0 | 0/660 |
| fifth-context | 1020 | 249/416 | 289/416 | 56 | 16 | 990/992 | 0 | 0/804 |
| sixth-context | 1060 | 263/416 | 308/416 | 51 | 6 | 1018/1024 | 0 | 0/804 |
| scripts | 245 | 103/105 | 103/105 | 0 | 0 | 219/234 | 0 | 0/56 |
| primary | 476 | 149/256 | 183/256 | 48 | 14 | 451/456 | 0 | 0/136 |
| audit | 228 | 72/128 | 91/128 | 23 | 4 | 214/216 | 0 | 0/136 |
| release | 252 | 57/128 | 83/128 | 31 | 5 | 236/236 | 0 | 0/136 |
| confirm | 228 | 57/128 | 79/128 | 25 | 3 | 208/212 | 0 | 0/136 |
| guard | 104 | 28/64 | 37/64 | 10 | 1 | 103/104 | 0 | 0/104 |
| final | 364 | 77/192 | 161/192 | 86 | 2 | 338/340 | 0 | 0/264 |

## Previous 192-session set

| Group | Previous Qwen | Context policy |
| --- | --- | --- |
| priority | 6/24 | 21/24 |
| dialogue | 12/24 | 23/24 |
| reference | 8/24 | 21/24 |
| compound | 7/24 | 23/24 |
| revision | 9/24 | 19/24 |
| limits | 9/24 | 16/24 |
| recovery | 11/24 | 22/24 |
| indirect | 15/24 | 16/24 |

## First failure for sessions that used to pass

| Suite | Session | Turn | Expected | Observed | Checks |
| --- | --- | --- | --- | --- | --- |
| first-context | g-004 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| first-context | g-048 | 3 | ask_clarification | ask_clarification | scope |
| first-context | g-149 | 3 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| first-context | g-150 | 3 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| first-context | g-199 | 1 | search_products try_alternative | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| first-context | g-224 | 2 | refine_search | refine_search try_alternative | tool_sequence |
| first-context | g-313 | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| first-context | g-393 | 2 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product | tool_sequence, get_product_details |
| second-context | g-018 | 4 | choose_product | choose_product | decision |
| second-context | g-084 | 3 | get_product_details | get_product_details | reference |
| second-context | g-128 | 2 | refine_search choose_product | refine_search choose_product | decision |
| second-context | g-134 | 2 | refine_search | refine_search | context |
| second-context | g-149 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-150 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| second-context | g-197 | 1 | search_products try_alternative | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| second-context | g-218 | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| second-context | g-220 | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| second-context | g-284 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| second-context | g-288 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| second-context | g-312 | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| second-context | g-354 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| second-context | g-388 | 2 | show_more compare_products choose_product | show_more compare_products choose_product | decision, compare_products |
| second-context | g-400 | 2 | show_more choose_product get_product_details | show_more choose_product | tool_sequence, get_product_details |
| second-context | g-404 | 3 | compare_products choose_product get_product_details | show_more compare_products choose_product get_product_details | tool_sequence, context, decision, compare_products |
| second-context | g-407 | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |
| third-context | g-107 | 1 | search_products choose_product | search_products ask_clarification | tool_sequence, decision, context |
| third-context | g-120 | 2 | show_more compare_products | show_more ask_clarification | tool_sequence, reference, context |
| third-context | g-214 | 2 | decline | ask_clarification | tool_sequence, context, no_match |
| third-context | g-238 | 1 | search_products | search_products ask_clarification | tool_sequence, context |
| third-context | g-267 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-268 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-271 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-272 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-361 | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |
| third-context | g-385 | 3 | refine_search compare_products choose_product get_product_details | refine_search compare_products choose_product | tool_sequence, get_product_details |
| third-context | g-408 | 2 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |
| third-context | g-410 | 2 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |
| third-context | g-416 | 2 | refine_search compare_products choose_product | refine_search compare_products | tool_sequence, decision, compare_products |
| fourth-context | g-048 | 3 | choose_product | choose_product | decision |
| fourth-context | g-076 | 3 | find_similar | get_product_details | tool_sequence, reference, context, cards |
| fourth-context | g-095 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| fourth-context | g-112 | 1 | search_products choose_product | search_products ask_clarification | tool_sequence, decision, context |
| fourth-context | g-267 | 4 | choose_product | show_more choose_product | tool_sequence, decision, context |
| fourth-context | g-269 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| fourth-context | g-270 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| fourth-context | g-271 | 4 | choose_product | show_more choose_product | tool_sequence, decision, context |
| fourth-context | g-291 | 3 | get_product_details | find_similar | tool_sequence, reference, context |
| fourth-context | g-295 | 3 | get_product_details | find_similar | tool_sequence, reference, context |
| fourth-context | g-335 | 2 | refine_search | decline | tool_sequence, context, cards, constraints |
| fourth-context | g-356 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| fourth-context | g-380 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| fourth-context | g-398 | 2 | show_more choose_product get_product_details | show_more choose_product get_product_details | decision |
| fourth-context | g-404 | 2 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, decision, compare_products, get_product_details |
| fifth-context | g-001 | 4 | choose_product | choose_product | decision |
| fifth-context | g-062 | 3 | get_product_details | find_similar | tool_sequence, reference, context, cards, constraints |
| fifth-context | g-128 | 3 | refine_search compare_products | refine_search ask_clarification | tool_sequence, reference, context |
| fifth-context | g-151 | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| fifth-context | g-162 | 1 | search_products | search_products ask_clarification | tool_sequence, context |
| fifth-context | g-193 | 1 | search_products | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| fifth-context | g-290 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| fifth-context | g-294 | 3 | get_product_details | get_product_details | reference |
| fifth-context | g-300 | 3 | choose_product | choose_product | decision |
| fifth-context | g-304 | 3 | choose_product | choose_product | decision |
| fifth-context | g-316 | 3 | find_similar | ask_clarification | tool_sequence, reference, context, cards, constraints |
| fifth-context | g-318 | 3 | get_product_details | find_similar | tool_sequence, reference, context |
| fifth-context | g-320 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| fifth-context | g-370 | 1 | search_products choose_product get_product_details | search_products choose_product | tool_sequence, get_product_details |
| fifth-context | g-376 | 1 | search_products compare_products choose_product | search_products ask_clarification | tool_sequence, context, decision, compare_products |
| fifth-context | g-409 | 3 | refine_search choose_product get_product_details | refine_search choose_product | tool_sequence, get_product_details |
| sixth-context | g-066 | 4 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| sixth-context | g-086 | 4 | find_similar | refine_search | tool_sequence, reference, cards |
| sixth-context | g-145 | 3 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| sixth-context | g-359 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| sixth-context | g-385 | 3 | refine_search choose_product get_product_details | refine_search choose_product | tool_sequence, get_product_details |
| sixth-context | g-388 | 3 | refine_search choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, context |
| primary | g-009 | 2 | choose_product | search_products choose_product | tool_sequence, decision, context, constraints |
| primary | g-029 | 2 | choose_product | compare_products choose_product | tool_sequence, decision |
| primary | g-042 | 3 | ask_clarification | choose_product | tool_sequence, context, cards |
| primary | g-050 | 3 | choose_product | choose_product | decision |
| primary | g-078 | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |
| primary | g-122 | 2 | refine_search choose_product | refine_search ask_clarification | tool_sequence, decision, context |
| primary | g-139 | 2 | refine_search | refine_search | context |
| primary | g-157 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| primary | g-159 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| primary | g-177 | 1 | search_products | search_products ask_clarification | tool_sequence, context |
| primary | g-206 | 2 | decline | refine_search | tool_sequence, context, no_match |
| primary | g-209 | 2 | ask_clarification | refine_search | tool_sequence, context, no_match |
| primary | g-211 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
| primary | g-220 | 2 | refine_search | refine_search choose_product | tool_sequence |
| audit | g-028 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| audit | g-074 | 2 | show_more | show_more choose_product | tool_sequence |
| audit | g-076 | 2 | show_more | find_cheaper | tool_sequence, context |
| audit | g-103 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-008 | 2 | choose_product | compare_products choose_product | tool_sequence, decision |
| release | g-030 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| release | g-057 | 2 | refine_search choose_product | search_products choose_product | tool_sequence, context |
| release | g-108 | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| release | g-128 | 1 | search_products | search_products choose_product | tool_sequence |
| confirm | g-012 | 3 | choose_product | choose_product | decision |
| confirm | g-021 | 3 | choose_product | search_products ask_clarification | tool_sequence, decision, context |
| confirm | g-076 | 2 | search_products | search_products | context |
| guard | g-053 | 2 | choose_product | choose_product | decision |
| final | g-120 | 3 | show_more | show_more ask_clarification | tool_sequence, context |
| final | g-167 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
