# Regression on earlier requests

These shopping goals were available during development. Use [the new evaluation](scores.md) for generalization. The two versions share the original scorer, catalog, retriever and ranker. Each gain or loss counts a full session.

| Suite | Turns | Previous Qwen | Context policy | Gained | Lost | Qwen / text | Fallback or failure | Outside bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| first-context | 940 | 247/416 | 333/416 | 93 | 7 | 905/912 | 0 | 0/680 |
| second-context | 936 | 241/416 | 330/416 | 101 | 12 | 902/908 | 0 | 0/696 |
| third-context | 936 | 273/416 | 334/416 | 71 | 10 | 906/908 | 0 | 0/636 |
| fourth-context | 972 | 255/416 | 307/416 | 57 | 5 | 935/944 | 0 | 0/660 |
| fifth-context | 1020 | 249/416 | 304/416 | 64 | 9 | 989/992 | 0 | 0/804 |
| sixth-context | 1060 | 263/416 | 309/416 | 52 | 6 | 1018/1024 | 0 | 0/804 |
| seventh-context | 2376 | 257/416 | 326/416 | 79 | 10 | 2352/2356 | 0 | 0/1880 |
| scripts | 245 | 103/105 | 103/105 | 0 | 0 | 219/234 | 0 | 0/56 |
| primary | 476 | 149/256 | 195/256 | 57 | 11 | 451/456 | 0 | 0/136 |
| audit | 228 | 72/128 | 97/128 | 26 | 1 | 214/216 | 0 | 0/136 |
| release | 252 | 57/128 | 88/128 | 35 | 4 | 236/236 | 0 | 0/136 |
| confirm | 228 | 57/128 | 79/128 | 25 | 3 | 208/212 | 0 | 0/136 |
| guard | 104 | 28/64 | 39/64 | 12 | 1 | 101/104 | 0 | 1/104 |
| final | 364 | 77/192 | 160/192 | 86 | 3 | 338/340 | 0 | 0/264 |

## Previous 192-session set

| Group | Previous Qwen | Context policy |
| --- | --- | --- |
| priority | 6/24 | 20/24 |
| dialogue | 12/24 | 23/24 |
| reference | 8/24 | 22/24 |
| compound | 7/24 | 23/24 |
| revision | 9/24 | 18/24 |
| limits | 9/24 | 16/24 |
| recovery | 11/24 | 22/24 |
| indirect | 15/24 | 16/24 |

## First failure for sessions that used to pass

| Suite | Session | Turn | Expected | Observed | Checks |
| --- | --- | --- | --- | --- | --- |
| first-context | g-018 | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards |
| first-context | g-048 | 3 | ask_clarification | ask_clarification | scope |
| first-context | g-117 | 2 | refine_search compare_products | refine_search compare_products choose_product | tool_sequence, reference |
| first-context | g-150 | 3 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| first-context | g-199 | 1 | search_products try_alternative | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| first-context | g-225 | 1 | search_products | search_products compare_products | tool_sequence |
| first-context | g-227 | 1 | search_products | search_products compare_products | tool_sequence |
| second-context | g-018 | 4 | choose_product | choose_product | decision |
| second-context | g-084 | 3 | get_product_details | get_product_details | reference |
| second-context | g-134 | 2 | refine_search | refine_search | context |
| second-context | g-197 | 1 | search_products try_alternative | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| second-context | g-218 | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| second-context | g-228 | 1 | search_products | search_products | context, intent |
| second-context | g-243 | 1 | search_products | search_products get_product_details | tool_sequence |
| second-context | g-284 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| second-context | g-288 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| second-context | g-354 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| second-context | g-404 | 3 | compare_products choose_product get_product_details | compare_products choose_product get_product_details | decision, compare_products, get_product_details |
| second-context | g-407 | 3 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, constraints, decision, compare_products, get_product_details |
| third-context | g-107 | 1 | search_products choose_product | search_products ask_clarification | tool_sequence, decision, context |
| third-context | g-120 | 2 | show_more compare_products | show_more ask_clarification | tool_sequence, reference, context |
| third-context | g-215 | 2 | decline | ask_clarification | tool_sequence, context, no_match |
| third-context | g-265 | 4 | choose_product | choose_product | decision |
| third-context | g-267 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-268 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-271 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-272 | 4 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| third-context | g-408 | 2 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |
| third-context | g-416 | 2 | refine_search compare_products choose_product | refine_search choose_product | tool_sequence, compare_products |
| fourth-context | g-008 | 3 | choose_product | choose_product get_product_details | tool_sequence, decision |
| fourth-context | g-076 | 3 | find_similar | get_product_details | tool_sequence, reference, context, cards |
| fourth-context | g-112 | 1 | search_products choose_product | search_products ask_clarification | tool_sequence, decision, context |
| fourth-context | g-380 | 1 | search_products compare_products choose_product | search_products choose_product | tool_sequence, compare_products |
| fourth-context | g-404 | 2 | compare_products choose_product get_product_details | ask_clarification | tool_sequence, context, cards, decision, compare_products, get_product_details |
| fifth-context | g-014 | 4 | choose_product | choose_product | decision |
| fifth-context | g-062 | 3 | get_product_details | find_similar | tool_sequence, reference, context, cards, constraints |
| fifth-context | g-128 | 3 | refine_search compare_products | refine_search ask_clarification | tool_sequence, reference, context |
| fifth-context | g-138 | 3 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| fifth-context | g-193 | 1 | search_products | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| fifth-context | g-316 | 3 | find_similar | ask_clarification | tool_sequence, reference, context, cards, constraints |
| fifth-context | g-320 | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| fifth-context | g-370 | 1 | search_products choose_product get_product_details | search_products choose_product | tool_sequence, get_product_details |
| fifth-context | g-376 | 1 | search_products compare_products choose_product | search_products ask_clarification | tool_sequence, context, decision, compare_products |
| sixth-context | g-066 | 4 | get_product_details | get_product_details | reference |
| sixth-context | g-300 | 4 | get_product_details | get_product_details | reference |
| sixth-context | g-304 | 4 | get_product_details | get_product_details | reference |
| sixth-context | g-385 | 3 | refine_search choose_product get_product_details | refine_search choose_product | tool_sequence, get_product_details |
| sixth-context | g-387 | 3 | refine_search choose_product get_product_details | refine_search choose_product get_product_details | decision |
| sixth-context | g-388 | 3 | refine_search choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, context |
| seventh-context | g-028 | 5 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| seventh-context | g-217 | 2 | search_products try_alternative | refine_search try_alternative | tool_sequence, context |
| seventh-context | g-218 | 2 | search_products try_alternative | refine_search try_alternative | tool_sequence, context |
| seventh-context | g-289 | 12 | choose_product | choose_product | decision |
| seventh-context | g-290 | 12 | choose_product | choose_product | decision |
| seventh-context | g-293 | 12 | choose_product | choose_product | decision |
| seventh-context | g-294 | 12 | choose_product | choose_product | decision |
| seventh-context | g-363 | 1 | search_products compare_products choose_product get_product_details | search_products choose_product get_product_details | tool_sequence, compare_products |
| seventh-context | g-400 | 7 | compare_products choose_product get_product_details | choose_product get_product_details | tool_sequence, decision, compare_products |
| seventh-context | g-404 | 5 | search_products compare_products choose_product get_product_details | search_products compare_products choose_product get_product_details | context, protected |
| primary | g-009 | 2 | choose_product | search_products choose_product | tool_sequence, decision, context, constraints |
| primary | g-010 | 2 | choose_product | compare_products choose_product | tool_sequence, decision |
| primary | g-050 | 3 | choose_product | choose_product | decision |
| primary | g-074 | 3 | get_product_details | choose_product get_product_details | tool_sequence, reference |
| primary | g-147 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| primary | g-156 | 2 | refine_search | search_products | tool_sequence, context |
| primary | g-157 | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| primary | g-206 | 2 | decline | refine_search | tool_sequence, context, no_match |
| primary | g-209 | 2 | ask_clarification | ask_clarification | context, no_match |
| primary | g-211 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
| primary | g-236 | 1 | search_products | search_products choose_product | tool_sequence |
| audit | g-074 | 2 | show_more | show_more choose_product | tool_sequence |
| release | g-030 | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| release | g-057 | 2 | refine_search choose_product | search_products choose_product | tool_sequence, context |
| release | g-079 | 2 | refine_search | refine_search ask_clarification | tool_sequence, context |
| release | g-128 | 1 | search_products | search_products choose_product | tool_sequence |
| confirm | g-012 | 3 | choose_product | choose_product | decision |
| confirm | g-021 | 3 | choose_product | search_products choose_product | tool_sequence, decision, context |
| confirm | g-128 | 1 | search_products | search_products compare_products | tool_sequence |
| guard | g-053 | 2 | choose_product | choose_product | decision |
| final | g-103 | 3 | search_products | search_products | context |
| final | g-120 | 3 | show_more | show_more ask_clarification | tool_sequence, context |
| final | g-167 | 2 | ask_clarification | decline | tool_sequence, context, no_match |
