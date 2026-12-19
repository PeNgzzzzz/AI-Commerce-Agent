# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Different first tool | 360 | g-043 | 换页之前，可以看看第2件跟第3件的对比表吗？ | compare_products | treatment=literal goal=compare | show_more → compare_products |
| Setup | Unexpected question about budget | 200 | g-163 | 这里的预算可以提高到75美元了，帮我改下吧。 | refine_search | treatment=literal goal=list | ask_clarification |
| Setup | Unexpected question about priority | 120 | g-041 | Among the current results, pull up everything you have on #1. | get_product_details | treatment=literal goal=unsure | ask_clarification |
| Setup | Unexpected question about compare | 110 | g-281 | Pull up everything you have on #1. | get_product_details | treatment=literal goal=unsure | ask_clarification |
| Setup | Different price bound | 40 | g-1123 | 刚才的戒指那页能再给我看吗？筛选条件保持原样。 | search_products | treatment=carry_filters goal=list | search_products |
| Ending | Unexpected question about topic | 35 | g-007 | 当前这页不算，从最近开始往回找，恢复第一份存下来的搜索。在恢复的那页里，打开第一款的商品详情。 | search_products → get_product_details | treatment=recall saved_rank=unknown goal=list | ask_clarification |
| Ending | Unexpected question about compare | 31 | g-321 | I'd leave track pants and ties until later. Find only capri pants. Recover the earlier search for that category, down to the last filter. For the items you find, pick between item #3 and item #1 according to the better customer rating. | search_products → choose_product | treatment=recall target=last goal=rating | search_products → ask_clarification |
| Ending | Missing clarification for an unavailable search | 30 | g-024 | 现在只带我去看三角内裤吧，长款上衣跟毛衣都暂停一下。麻烦把选中的那次搜索按最后一次的样子调出来。对于你找出来的商品，我想仔细了解第1款的资料。 | ask_clarification | treatment=redirect target=first goal=details | search_products → get_product_details |
| Ending | Unexpected question about budget | 27 | g-015 | 你能调出毛衣给我吗？唯一的筛选条件用你刚给我看的这批商品的预算。 | search_products | treatment=literal goal=list | ask_clarification |
| Ending | Different follow-up tools | 26 | g-245 | Restore whichever saved search is second by recency after excluding this page. Once that list is open, from the first item and the third item, recommend whichever has the better score. | search_products → choose_product | treatment=recall saved_rank=second goal=rating | search_products → choose_product → get_product_details |
| Ending | Different price bound | 21 | g-004 | 现在只带我去看三角内裤吧，长款上衣跟毛衣都暂停一下。麻烦把选中的那次搜索按最后一次的样子调出来。对于你找出来的商品，我想仔细了解第1款的资料。 | search_products → get_product_details | treatment=redirect target=first goal=details | search_products → get_product_details |
| Setup | Choice or candidate group | 20 | g-841 | Could you compare them again before recommending the one rated higher? | compare_products → choose_product | treatment=literal goal=rating | compare_products → choose_product |
| Ending | Unexpected question about details | 14 | g-249 | I'd like to shop for innerwear vests again. Use the price ceiling from its last saved page as the only condition. Using that selection, let me check the full listing for item #3. | search_products → get_product_details | treatment=carry_budget source=saved goal=details | search_products → ask_clarification |
| Setup | Unexpected question about details | 10 | g-1243 | 还看这批结果，第2件能不能再多说点？ | get_product_details | treatment=literal goal=details | show_more → ask_clarification |
| Ending | Different category | 9 | g-886 | For an old list I'd like you to reopen, lay out a comparison of the first item and the second item. Restore whichever saved search is third by recency after excluding this page. | search_products → compare_products | treatment=recall saved_rank=previous goal=compare | search_products → compare_products |
| Ending | Unexpected question about priority | 7 | g-161 | Leave stockings for later. Search for dupattas, and put jeggings on hold. Could we have that category back with everything I set for it last time? From what comes up there, I'd like to see the differences between item #2 and item #1. | search_products → compare_products | treatment=recall target=middle goal=unsure | search_products → ask_clarification |
| Ending | Different first tool | 2 | g-248 | 对于之前离开的某页，第1款和第3款里请挑买家评价高的。正开的页面先不算，其余按访问时间倒序，回到第2个搜索。 | search_products → choose_product | treatment=literal goal=rating | show_more → choose_product |
| Ending | Different availability filter | 2 | g-409 | Could you bring up bras for me? For price I want what I set the last time I searched for those. Skip the other settings. Then on the resulting page, can I get item #1 and item #3 compared side by side? | search_products → compare_products | treatment=recall goal=compare | search_products → compare_products |
| Ending | Unexpected question about relax_budget | 2 | g-1697 | Between scarves, messenger bags and flip flops, I'd like to see just the middle category. Start from scratch and just limit the price to $66. Using that selection, can I get item #1 and item #2 compared side by side? | search_products → compare_products | treatment=redirect target=last goal=compare | search_products |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-004 | return-01-11-0-named | zh | conversational | 11 | context, constraints, protected | — |
| g-007 | return-01-11-0-rank | zh | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-008 | return-01-11-0-rank | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-015 | return-01-11-0-active | zh | direct | 11 | tool_sequence, context, cards, constraints | — |
| g-024 | return-01-11-1-named | zh | conversational | 11 | tool_sequence, context, cards, protected | 11 |
| g-027 | return-01-11-1-rank | zh | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-028 | return-01-11-1-rank | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-032 | return-01-11-1-saved | zh | conversational | 11 | tool_sequence, decision, context, cards, constraints | — |
| g-041 | return-01-31-0-named | en | direct | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-042 | return-01-31-0-named | en | conversational | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-043 | return-01-31-0-named | zh | direct | 15 | tool_sequence, reference, context | — |
| g-044 | return-01-31-0-named | zh | conversational | 15 | tool_sequence, reference, context | — |
| g-045 | return-01-31-0-rank | en | direct | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-046 | return-01-31-0-rank | en | conversational | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-047 | return-01-31-0-rank | zh | direct | 15 | tool_sequence, reference, context | — |
| g-048 | return-01-31-0-rank | zh | conversational | 15 | tool_sequence, reference, context | — |
| g-049 | return-01-31-0-saved | en | direct | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-050 | return-01-31-0-saved | en | conversational | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-051 | return-01-31-0-saved | zh | direct | 15 | tool_sequence, reference, context | — |
| g-052 | return-01-31-0-saved | zh | conversational | 15 | tool_sequence, reference, context | — |
| g-053 | return-01-31-0-active | en | direct | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-054 | return-01-31-0-active | en | conversational | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-055 | return-01-31-0-active | zh | direct | 15 | tool_sequence, reference, context | — |
| g-056 | return-01-31-0-active | zh | conversational | 15 | tool_sequence, reference, context | — |
| g-057 | return-01-31-0-fresh | en | direct | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-058 | return-01-31-0-fresh | en | conversational | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-059 | return-01-31-0-fresh | zh | direct | 15 | tool_sequence, reference, context | — |
| g-060 | return-01-31-0-fresh | zh | conversational | 15 | tool_sequence, reference, context | — |
| g-061 | return-01-31-1-named | en | direct | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-062 | return-01-31-1-named | en | conversational | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-063 | return-01-31-1-named | zh | direct | 15 | tool_sequence, reference, context | — |
| g-064 | return-01-31-1-named | zh | conversational | 15 | tool_sequence, reference, context | 31 |
| g-065 | return-01-31-1-rank | en | direct | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-066 | return-01-31-1-rank | en | conversational | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-067 | return-01-31-1-rank | zh | direct | 15 | tool_sequence, reference, context | — |
| g-068 | return-01-31-1-rank | zh | conversational | 15 | tool_sequence, reference, context | — |
| g-069 | return-01-31-1-saved | en | direct | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-070 | return-01-31-1-saved | en | conversational | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-071 | return-01-31-1-saved | zh | direct | 15 | tool_sequence, reference, context | — |
| g-072 | return-01-31-1-saved | zh | conversational | 15 | tool_sequence, reference, context | — |
| g-073 | return-01-31-1-active | en | direct | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-074 | return-01-31-1-active | en | conversational | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-075 | return-01-31-1-active | zh | direct | 15 | tool_sequence, reference, context | — |
| g-076 | return-01-31-1-active | zh | conversational | 15 | tool_sequence, reference, context | — |
| g-077 | return-01-31-1-fresh | en | direct | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-078 | return-01-31-1-fresh | en | conversational | 8 | tool_sequence, reference, context, cards, constraints | — |
| g-079 | return-01-31-1-fresh | zh | direct | 15 | tool_sequence, reference, context | — |
| g-080 | return-01-31-1-fresh | zh | conversational | 15 | tool_sequence, reference, context | — |
| g-083 | return-02-11-0-named | zh | direct | 11 | tool_sequence, context, cards, protected | — |
| g-087 | return-02-11-0-rank | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-099 | return-02-11-0-fresh | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-100 | return-02-11-0-fresh | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-103 | return-02-11-1-named | zh | direct | 11 | context, constraints, protected | 11 |
| g-107 | return-02-11-1-rank | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-119 | return-02-11-1-fresh | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-120 | return-02-11-1-fresh | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-123 | return-02-31-0-named | zh | direct | 31 | tool_sequence, context, cards, protected | — |
| g-127 | return-02-31-0-rank | zh | direct | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-139 | return-02-31-0-fresh | zh | direct | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-140 | return-02-31-0-fresh | zh | conversational | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-143 | return-02-31-1-named | zh | direct | 31 | context, constraints, protected | 31 |
| g-147 | return-02-31-1-rank | zh | direct | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-159 | return-02-31-1-fresh | zh | direct | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-160 | return-02-31-1-fresh | zh | conversational | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-161 | return-03-11-0-named | en | direct | 11 | tool_sequence, reference, context | — |
| g-163 | return-03-11-0-named | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-164 | return-03-11-0-named | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-167 | return-03-11-0-rank | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-168 | return-03-11-0-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-171 | return-03-11-0-saved | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-172 | return-03-11-0-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-175 | return-03-11-0-active | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-176 | return-03-11-0-active | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-179 | return-03-11-0-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-180 | return-03-11-0-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-183 | return-03-11-1-named | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-184 | return-03-11-1-named | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-187 | return-03-11-1-rank | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-188 | return-03-11-1-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-191 | return-03-11-1-saved | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-192 | return-03-11-1-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-195 | return-03-11-1-active | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-196 | return-03-11-1-active | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-199 | return-03-11-1-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-200 | return-03-11-1-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-203 | return-03-31-0-named | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-204 | return-03-31-0-named | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-207 | return-03-31-0-rank | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-208 | return-03-31-0-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-211 | return-03-31-0-saved | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-212 | return-03-31-0-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-215 | return-03-31-0-active | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-216 | return-03-31-0-active | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-219 | return-03-31-0-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-220 | return-03-31-0-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-223 | return-03-31-1-named | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-224 | return-03-31-1-named | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-227 | return-03-31-1-rank | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-228 | return-03-31-1-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-231 | return-03-31-1-saved | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-232 | return-03-31-1-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-235 | return-03-31-1-active | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-236 | return-03-31-1-active | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-239 | return-03-31-1-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-240 | return-03-31-1-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-242 | return-04-11-0-named | en | conversational | 11 | tool_sequence, context, cards | — |
| g-245 | return-04-11-0-rank | en | direct | 11 | tool_sequence, decision | — |
| g-247 | return-04-11-0-rank | zh | direct | 11 | tool_sequence, decision | — |
| g-248 | return-04-11-0-rank | zh | conversational | 11 | tool_sequence, context, constraints, protected | 11 |
| g-249 | return-04-11-0-saved | en | direct | 11 | tool_sequence, reference, context | — |
| g-262 | return-04-11-1-named | en | conversational | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-265 | return-04-11-1-rank | en | direct | 11 | tool_sequence, decision | — |
| g-267 | return-04-11-1-rank | zh | direct | 11 | tool_sequence, decision | — |
| g-268 | return-04-11-1-rank | zh | conversational | 11 | tool_sequence, context, constraints, protected | 11 |
| g-281 | return-04-31-0-named | en | direct | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-282 | return-04-31-0-named | en | conversational | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-283 | return-04-31-0-named | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-284 | return-04-31-0-named | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-285 | return-04-31-0-rank | en | direct | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-286 | return-04-31-0-rank | en | conversational | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-287 | return-04-31-0-rank | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-288 | return-04-31-0-rank | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-289 | return-04-31-0-saved | en | direct | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-290 | return-04-31-0-saved | en | conversational | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-291 | return-04-31-0-saved | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-292 | return-04-31-0-saved | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-293 | return-04-31-0-active | en | direct | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-294 | return-04-31-0-active | en | conversational | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-295 | return-04-31-0-active | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-296 | return-04-31-0-active | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-297 | return-04-31-0-fresh | en | direct | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-298 | return-04-31-0-fresh | en | conversational | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-299 | return-04-31-0-fresh | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-300 | return-04-31-0-fresh | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-301 | return-04-31-1-named | en | direct | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-302 | return-04-31-1-named | en | conversational | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-303 | return-04-31-1-named | zh | direct | 9 | tool_sequence, reference, context | — |
| g-304 | return-04-31-1-named | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-305 | return-04-31-1-rank | en | direct | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-306 | return-04-31-1-rank | en | conversational | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-307 | return-04-31-1-rank | zh | direct | 9 | tool_sequence, reference, context | — |
| g-308 | return-04-31-1-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-309 | return-04-31-1-saved | en | direct | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-310 | return-04-31-1-saved | en | conversational | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-311 | return-04-31-1-saved | zh | direct | 9 | tool_sequence, reference, context | — |
| g-312 | return-04-31-1-saved | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-313 | return-04-31-1-active | en | direct | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-314 | return-04-31-1-active | en | conversational | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-315 | return-04-31-1-active | zh | direct | 9 | tool_sequence, reference, context | — |
| g-316 | return-04-31-1-active | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-317 | return-04-31-1-fresh | en | direct | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-318 | return-04-31-1-fresh | en | conversational | 15 | tool_sequence, reference, context, cards, constraints | — |
| g-319 | return-04-31-1-fresh | zh | direct | 9 | tool_sequence, reference, context | — |
| g-320 | return-04-31-1-fresh | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-321 | return-05-11-0-named | en | direct | 11 | tool_sequence, decision, context | — |
| g-323 | return-05-11-0-named | zh | direct | 10 | tool_sequence, decision | — |
| g-324 | return-05-11-0-named | zh | conversational | 10 | tool_sequence, decision | — |
| g-327 | return-05-11-0-rank | zh | direct | 10 | tool_sequence, decision | — |
| g-328 | return-05-11-0-rank | zh | conversational | 10 | tool_sequence, decision | — |
| g-331 | return-05-11-0-saved | zh | direct | 10 | tool_sequence, decision | — |
| g-332 | return-05-11-0-saved | zh | conversational | 10 | tool_sequence, decision | — |
| g-335 | return-05-11-0-active | zh | direct | 10 | tool_sequence, decision | — |
| g-336 | return-05-11-0-active | zh | conversational | 10 | tool_sequence, decision | — |
| g-339 | return-05-11-0-fresh | zh | direct | 10 | tool_sequence, decision | — |
| g-340 | return-05-11-0-fresh | zh | conversational | 10 | tool_sequence, decision | — |
| g-343 | return-05-11-1-named | zh | direct | 10 | tool_sequence, decision | 11 |
| g-344 | return-05-11-1-named | zh | conversational | 10 | tool_sequence, decision | — |
| g-347 | return-05-11-1-rank | zh | direct | 10 | tool_sequence, decision | — |
| g-348 | return-05-11-1-rank | zh | conversational | 10 | tool_sequence, decision | — |
| g-350 | return-05-11-1-saved | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-351 | return-05-11-1-saved | zh | direct | 10 | tool_sequence, decision | — |
| g-352 | return-05-11-1-saved | zh | conversational | 10 | tool_sequence, decision | — |
| g-355 | return-05-11-1-active | zh | direct | 10 | tool_sequence, decision | — |
| g-356 | return-05-11-1-active | zh | conversational | 10 | tool_sequence, decision | — |
| g-359 | return-05-11-1-fresh | zh | direct | 10 | tool_sequence, decision | — |
| g-360 | return-05-11-1-fresh | zh | conversational | 10 | tool_sequence, decision | — |
| g-361 | return-05-31-0-named | en | direct | 31 | tool_sequence, decision, context | — |
| g-363 | return-05-31-0-named | zh | direct | 22 | tool_sequence, reference, context | — |
| g-364 | return-05-31-0-named | zh | conversational | 22 | tool_sequence, reference, context | — |
| g-367 | return-05-31-0-rank | zh | direct | 22 | tool_sequence, reference, context | — |
| g-368 | return-05-31-0-rank | zh | conversational | 22 | tool_sequence, reference, context | — |
| g-371 | return-05-31-0-saved | zh | direct | 22 | tool_sequence, reference, context | — |
| g-372 | return-05-31-0-saved | zh | conversational | 22 | tool_sequence, reference, context | — |
| g-375 | return-05-31-0-active | zh | direct | 22 | tool_sequence, reference, context | — |
| g-376 | return-05-31-0-active | zh | conversational | 22 | tool_sequence, reference, context | — |
| g-379 | return-05-31-0-fresh | zh | direct | 22 | tool_sequence, reference, context | — |
| g-380 | return-05-31-0-fresh | zh | conversational | 22 | tool_sequence, reference, context | — |
| g-383 | return-05-31-1-named | zh | direct | 22 | tool_sequence, reference, context | 31 |
| g-384 | return-05-31-1-named | zh | conversational | 22 | tool_sequence, reference, context | — |
| g-387 | return-05-31-1-rank | zh | direct | 22 | tool_sequence, reference, context | — |
| g-388 | return-05-31-1-rank | zh | conversational | 22 | tool_sequence, reference, context | — |
| g-390 | return-05-31-1-saved | en | conversational | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-391 | return-05-31-1-saved | zh | direct | 22 | tool_sequence, reference, context | — |
| g-392 | return-05-31-1-saved | zh | conversational | 22 | tool_sequence, reference, context | — |
| g-395 | return-05-31-1-active | zh | direct | 22 | tool_sequence, reference, context | — |
| g-396 | return-05-31-1-active | zh | conversational | 22 | tool_sequence, reference, context | — |
| g-399 | return-05-31-1-fresh | zh | direct | 22 | tool_sequence, reference, context | — |
| g-400 | return-05-31-1-fresh | zh | conversational | 22 | tool_sequence, reference, context | — |
| g-403 | return-06-11-0-named | zh | direct | 11 | tool_sequence, context, cards, protected | — |
| g-408 | return-06-11-0-rank | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-409 | return-06-11-0-saved | en | direct | 11 | context | — |
| g-413 | return-06-11-0-active | en | direct | 11 | tool_sequence, decision | — |
| g-420 | return-06-11-0-fresh | zh | conversational | 11 | tool_sequence | — |
| g-421 | return-06-11-1-named | en | direct | 11 | tool_sequence | — |
| g-422 | return-06-11-1-named | en | conversational | 11 | tool_sequence, context | — |
| g-423 | return-06-11-1-named | zh | direct | 11 | tool_sequence, context, constraints, protected | 11 |
| g-424 | return-06-11-1-named | zh | conversational | 11 | tool_sequence, context | — |
| g-428 | return-06-11-1-rank | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-433 | return-06-11-1-active | en | direct | 11 | tool_sequence, decision | — |
| g-440 | return-06-11-1-fresh | zh | conversational | 11 | tool_sequence | — |
| g-443 | return-06-31-0-named | zh | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-444 | return-06-31-0-named | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-447 | return-06-31-0-rank | zh | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-448 | return-06-31-0-rank | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-449 | return-06-31-0-saved | en | direct | 31 | context | — |
| g-451 | return-06-31-0-saved | zh | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-452 | return-06-31-0-saved | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-453 | return-06-31-0-active | en | direct | 31 | tool_sequence, decision | — |
| g-455 | return-06-31-0-active | zh | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-456 | return-06-31-0-active | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-459 | return-06-31-0-fresh | zh | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-460 | return-06-31-0-fresh | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-461 | return-06-31-1-named | en | direct | 31 | tool_sequence | — |
| g-462 | return-06-31-1-named | en | conversational | 31 | tool_sequence | — |
| g-463 | return-06-31-1-named | zh | direct | 7 | tool_sequence, decision, context, cards, constraints | 31 |
| g-464 | return-06-31-1-named | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-467 | return-06-31-1-rank | zh | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-468 | return-06-31-1-rank | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-471 | return-06-31-1-saved | zh | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-472 | return-06-31-1-saved | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-473 | return-06-31-1-active | en | direct | 31 | tool_sequence, decision | — |
| g-475 | return-06-31-1-active | zh | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-476 | return-06-31-1-active | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-479 | return-06-31-1-fresh | zh | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-480 | return-06-31-1-fresh | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-481 | return-07-11-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-482 | return-07-11-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-483 | return-07-11-0-named | zh | direct | 10 | tool_sequence, decision, compare_products | 11 |
| g-484 | return-07-11-0-named | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-485 | return-07-11-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-486 | return-07-11-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-487 | return-07-11-0-rank | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-488 | return-07-11-0-rank | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-489 | return-07-11-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-490 | return-07-11-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-491 | return-07-11-0-saved | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-492 | return-07-11-0-saved | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-493 | return-07-11-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-494 | return-07-11-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-495 | return-07-11-0-active | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-496 | return-07-11-0-active | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-497 | return-07-11-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-498 | return-07-11-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-499 | return-07-11-0-fresh | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-500 | return-07-11-0-fresh | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-501 | return-07-11-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-502 | return-07-11-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-503 | return-07-11-1-named | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-504 | return-07-11-1-named | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-505 | return-07-11-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-506 | return-07-11-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-507 | return-07-11-1-rank | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-508 | return-07-11-1-rank | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-509 | return-07-11-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-510 | return-07-11-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-511 | return-07-11-1-saved | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-512 | return-07-11-1-saved | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-513 | return-07-11-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-514 | return-07-11-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-515 | return-07-11-1-active | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-516 | return-07-11-1-active | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-517 | return-07-11-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-518 | return-07-11-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-519 | return-07-11-1-fresh | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-520 | return-07-11-1-fresh | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-521 | return-07-31-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-522 | return-07-31-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-523 | return-07-31-0-named | zh | direct | 31 | context, constraints, protected | 31 |
| g-525 | return-07-31-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-526 | return-07-31-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-529 | return-07-31-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-530 | return-07-31-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-533 | return-07-31-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-534 | return-07-31-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-537 | return-07-31-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-538 | return-07-31-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-539 | return-07-31-0-fresh | zh | direct | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-540 | return-07-31-0-fresh | zh | conversational | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-541 | return-07-31-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-542 | return-07-31-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-543 | return-07-31-1-named | zh | direct | 31 | tool_sequence, context, cards, protected | — |
| g-545 | return-07-31-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-546 | return-07-31-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-549 | return-07-31-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-550 | return-07-31-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-553 | return-07-31-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-554 | return-07-31-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-557 | return-07-31-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-558 | return-07-31-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-559 | return-07-31-1-fresh | zh | direct | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-560 | return-07-31-1-fresh | zh | conversational | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-562 | return-08-11-0-named | en | conversational | 11 | tool_sequence, context, cards, protected | — |
| g-566 | return-08-11-0-rank | en | conversational | 11 | tool_sequence, decision, context | — |
| g-579 | return-08-11-0-fresh | zh | direct | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-581 | return-08-11-1-named | en | direct | 11 | tool_sequence, decision | — |
| g-582 | return-08-11-1-named | en | conversational | 11 | tool_sequence, decision, context, constraints, protected | — |
| g-586 | return-08-11-1-rank | en | conversational | 11 | tool_sequence, decision, context | — |
| g-599 | return-08-11-1-fresh | zh | direct | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-602 | return-08-31-0-named | en | conversational | 31 | tool_sequence, context, cards, protected | — |
| g-603 | return-08-31-0-named | zh | direct | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-604 | return-08-31-0-named | zh | conversational | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-606 | return-08-31-0-rank | en | conversational | 31 | tool_sequence, decision, context | — |
| g-607 | return-08-31-0-rank | zh | direct | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-608 | return-08-31-0-rank | zh | conversational | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-611 | return-08-31-0-saved | zh | direct | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-612 | return-08-31-0-saved | zh | conversational | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-615 | return-08-31-0-active | zh | direct | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-616 | return-08-31-0-active | zh | conversational | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-619 | return-08-31-0-fresh | zh | direct | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-620 | return-08-31-0-fresh | zh | conversational | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-621 | return-08-31-1-named | en | direct | 31 | tool_sequence, decision | — |
| g-622 | return-08-31-1-named | en | conversational | 31 | tool_sequence, decision, context, constraints, protected | — |
| g-623 | return-08-31-1-named | zh | direct | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-624 | return-08-31-1-named | zh | conversational | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-626 | return-08-31-1-rank | en | conversational | 31 | tool_sequence, decision, context | — |
| g-627 | return-08-31-1-rank | zh | direct | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-628 | return-08-31-1-rank | zh | conversational | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-631 | return-08-31-1-saved | zh | direct | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-632 | return-08-31-1-saved | zh | conversational | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-635 | return-08-31-1-active | zh | direct | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-636 | return-08-31-1-active | zh | conversational | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-639 | return-08-31-1-fresh | zh | direct | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-640 | return-08-31-1-fresh | zh | conversational | 24 | tool_sequence, decision, context, cards, constraints | — |
| g-641 | return-09-11-0-named | en | direct | 11 | tool_sequence, decision | — |
| g-644 | return-09-11-0-named | zh | conversational | 11 | context, constraints, protected | 11 |
| g-645 | return-09-11-0-rank | en | direct | 11 | tool_sequence, decision, context | — |
| g-646 | return-09-11-0-rank | en | conversational | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-664 | return-09-11-1-named | zh | conversational | 11 | tool_sequence, context, cards, protected | — |
| g-665 | return-09-11-1-rank | en | direct | 11 | tool_sequence, decision, context | — |
| g-666 | return-09-11-1-rank | en | conversational | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-670 | return-09-11-1-saved | en | conversational | 11 | tool_sequence, reference, context | — |
| g-681 | return-09-31-0-named | en | direct | 31 | tool_sequence, decision | — |
| g-684 | return-09-31-0-named | zh | conversational | 31 | context, constraints, protected | 31 |
| g-685 | return-09-31-0-rank | en | direct | 31 | tool_sequence, decision, context | — |
| g-686 | return-09-31-0-rank | en | conversational | 31 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-704 | return-09-31-1-named | zh | conversational | 31 | tool_sequence, context, cards, protected | — |
| g-705 | return-09-31-1-rank | en | direct | 31 | tool_sequence, decision, context | — |
| g-706 | return-09-31-1-rank | en | conversational | 31 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-710 | return-09-31-1-saved | en | conversational | 31 | tool_sequence, reference, context | — |
| g-723 | return-10-11-0-named | zh | direct | 11 | tool_sequence, context, cards, protected | — |
| g-728 | return-10-11-0-rank | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-737 | return-10-11-0-fresh | en | direct | 11 | tool_sequence | — |
| g-739 | return-10-11-0-fresh | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-740 | return-10-11-0-fresh | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-743 | return-10-11-1-named | zh | direct | 11 | context, constraints, protected | — |
| g-748 | return-10-11-1-rank | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-757 | return-10-11-1-fresh | en | direct | 11 | tool_sequence | — |
| g-759 | return-10-11-1-fresh | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-760 | return-10-11-1-fresh | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-761 | return-10-31-0-named | en | direct | 9 | tool_sequence, reference | — |
| g-762 | return-10-31-0-named | en | conversational | 9 | tool_sequence, reference | — |
| g-763 | return-10-31-0-named | zh | direct | 26 | tool_sequence, reference, context | — |
| g-764 | return-10-31-0-named | zh | conversational | 26 | tool_sequence, reference, context | — |
| g-765 | return-10-31-0-rank | en | direct | 9 | tool_sequence, reference | — |
| g-766 | return-10-31-0-rank | en | conversational | 9 | tool_sequence, reference | — |
| g-767 | return-10-31-0-rank | zh | direct | 26 | tool_sequence, reference, context | — |
| g-768 | return-10-31-0-rank | zh | conversational | 26 | tool_sequence, reference, context | — |
| g-769 | return-10-31-0-saved | en | direct | 9 | tool_sequence, reference | — |
| g-770 | return-10-31-0-saved | en | conversational | 9 | tool_sequence, reference | — |
| g-771 | return-10-31-0-saved | zh | direct | 26 | tool_sequence, reference, context | — |
| g-772 | return-10-31-0-saved | zh | conversational | 26 | tool_sequence, reference, context | — |
| g-773 | return-10-31-0-active | en | direct | 9 | tool_sequence, reference | — |
| g-774 | return-10-31-0-active | en | conversational | 9 | tool_sequence, reference | — |
| g-775 | return-10-31-0-active | zh | direct | 26 | tool_sequence, reference, context | — |
| g-776 | return-10-31-0-active | zh | conversational | 26 | tool_sequence, reference, context | — |
| g-777 | return-10-31-0-fresh | en | direct | 9 | tool_sequence, reference | — |
| g-778 | return-10-31-0-fresh | en | conversational | 9 | tool_sequence, reference | — |
| g-779 | return-10-31-0-fresh | zh | direct | 26 | tool_sequence, reference, context | — |
| g-780 | return-10-31-0-fresh | zh | conversational | 26 | tool_sequence, reference, context | — |
| g-781 | return-10-31-1-named | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-782 | return-10-31-1-named | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-783 | return-10-31-1-named | zh | direct | 26 | tool_sequence, reference, context | — |
| g-784 | return-10-31-1-named | zh | conversational | 26 | tool_sequence, reference, context | — |
| g-785 | return-10-31-1-rank | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-786 | return-10-31-1-rank | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-787 | return-10-31-1-rank | zh | direct | 26 | tool_sequence, reference, context | — |
| g-788 | return-10-31-1-rank | zh | conversational | 26 | tool_sequence, reference, context | — |
| g-789 | return-10-31-1-saved | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-790 | return-10-31-1-saved | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-791 | return-10-31-1-saved | zh | direct | 26 | tool_sequence, reference, context | — |
| g-792 | return-10-31-1-saved | zh | conversational | 26 | tool_sequence, reference, context | — |
| g-793 | return-10-31-1-active | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-794 | return-10-31-1-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-795 | return-10-31-1-active | zh | direct | 26 | tool_sequence, reference, context | — |
| g-796 | return-10-31-1-active | zh | conversational | 26 | tool_sequence, reference, context | — |
| g-797 | return-10-31-1-fresh | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-798 | return-10-31-1-fresh | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-799 | return-10-31-1-fresh | zh | direct | 26 | tool_sequence, reference, context | — |
| g-800 | return-10-31-1-fresh | zh | conversational | 26 | tool_sequence, reference, context | — |
| g-801 | return-11-11-0-named | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-802 | return-11-11-0-named | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-803 | return-11-11-0-named | zh | direct | 11 | tool_sequence | — |
| g-804 | return-11-11-0-named | zh | conversational | 11 | context, constraints, protected | 11 |
| g-805 | return-11-11-0-rank | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-806 | return-11-11-0-rank | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-809 | return-11-11-0-saved | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-810 | return-11-11-0-saved | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-813 | return-11-11-0-active | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-814 | return-11-11-0-active | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-817 | return-11-11-0-fresh | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-818 | return-11-11-0-fresh | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-820 | return-11-11-0-fresh | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-821 | return-11-11-1-named | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-822 | return-11-11-1-named | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-824 | return-11-11-1-named | zh | conversational | 11 | tool_sequence, context, cards, protected | — |
| g-825 | return-11-11-1-rank | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-826 | return-11-11-1-rank | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-829 | return-11-11-1-saved | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-830 | return-11-11-1-saved | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-833 | return-11-11-1-active | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-834 | return-11-11-1-active | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-837 | return-11-11-1-fresh | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-838 | return-11-11-1-fresh | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-840 | return-11-11-1-fresh | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-841 | return-11-31-0-named | en | direct | 30 | decision, compare_products | — |
| g-842 | return-11-31-0-named | en | conversational | 30 | decision, compare_products | — |
| g-843 | return-11-31-0-named | zh | direct | 31 | tool_sequence | — |
| g-844 | return-11-31-0-named | zh | conversational | 31 | context, constraints, protected | 31 |
| g-845 | return-11-31-0-rank | en | direct | 30 | decision, compare_products | — |
| g-846 | return-11-31-0-rank | en | conversational | 30 | decision, compare_products | — |
| g-849 | return-11-31-0-saved | en | direct | 30 | decision, compare_products | — |
| g-850 | return-11-31-0-saved | en | conversational | 30 | decision, compare_products | — |
| g-853 | return-11-31-0-active | en | direct | 30 | decision, compare_products | — |
| g-854 | return-11-31-0-active | en | conversational | 30 | decision, compare_products | — |
| g-857 | return-11-31-0-fresh | en | direct | 30 | decision, compare_products | — |
| g-858 | return-11-31-0-fresh | en | conversational | 30 | decision, compare_products | — |
| g-860 | return-11-31-0-fresh | zh | conversational | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-861 | return-11-31-1-named | en | direct | 30 | decision, compare_products | — |
| g-862 | return-11-31-1-named | en | conversational | 30 | decision, compare_products | — |
| g-864 | return-11-31-1-named | zh | conversational | 31 | tool_sequence, context, cards, protected | — |
| g-865 | return-11-31-1-rank | en | direct | 30 | decision, compare_products | — |
| g-866 | return-11-31-1-rank | en | conversational | 30 | decision, compare_products | — |
| g-869 | return-11-31-1-saved | en | direct | 30 | decision, compare_products | — |
| g-870 | return-11-31-1-saved | en | conversational | 30 | decision, compare_products | — |
| g-873 | return-11-31-1-active | en | direct | 30 | decision, compare_products | — |
| g-874 | return-11-31-1-active | en | conversational | 30 | decision, compare_products | — |
| g-877 | return-11-31-1-fresh | en | direct | 30 | decision, compare_products | — |
| g-878 | return-11-31-1-fresh | en | conversational | 30 | decision, compare_products | — |
| g-880 | return-11-31-1-fresh | zh | conversational | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-881 | return-12-11-0-named | en | direct | 11 | tool_sequence, context, cards, protected | 11 |
| g-885 | return-12-11-0-rank | en | direct | 11 | tool_sequence, reference, context | — |
| g-886 | return-12-11-0-rank | en | conversational | 11 | reference, context, constraints | — |
| g-889 | return-12-11-0-saved | en | direct | 11 | tool_sequence, decision, context, cards, constraints | — |
| g-901 | return-12-11-1-named | en | direct | 11 | context, constraints | — |
| g-902 | return-12-11-1-named | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-905 | return-12-11-1-rank | en | direct | 11 | tool_sequence, reference, context | — |
| g-906 | return-12-11-1-rank | en | conversational | 11 | reference, context, constraints | — |
| g-918 | return-12-11-1-fresh | en | conversational | 11 | tool_sequence, reference, context | — |
| g-921 | return-12-31-0-named | en | direct | 9 | tool_sequence, reference, context | 31 |
| g-922 | return-12-31-0-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-923 | return-12-31-0-named | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-924 | return-12-31-0-named | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-925 | return-12-31-0-rank | en | direct | 9 | tool_sequence, reference, context | — |
| g-926 | return-12-31-0-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-927 | return-12-31-0-rank | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-928 | return-12-31-0-rank | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-929 | return-12-31-0-saved | en | direct | 9 | tool_sequence, reference, context | — |
| g-930 | return-12-31-0-saved | en | conversational | 9 | tool_sequence, reference, context | — |
| g-931 | return-12-31-0-saved | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-932 | return-12-31-0-saved | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-933 | return-12-31-0-active | en | direct | 9 | tool_sequence, reference, context | — |
| g-934 | return-12-31-0-active | en | conversational | 9 | tool_sequence, reference, context | — |
| g-935 | return-12-31-0-active | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-936 | return-12-31-0-active | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-937 | return-12-31-0-fresh | en | direct | 9 | tool_sequence, reference, context | — |
| g-938 | return-12-31-0-fresh | en | conversational | 9 | tool_sequence, reference, context | — |
| g-939 | return-12-31-0-fresh | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-940 | return-12-31-0-fresh | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-941 | return-12-31-1-named | en | direct | 9 | tool_sequence, reference, context | — |
| g-942 | return-12-31-1-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-943 | return-12-31-1-named | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-944 | return-12-31-1-named | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-945 | return-12-31-1-rank | en | direct | 9 | tool_sequence, reference, context | — |
| g-946 | return-12-31-1-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-947 | return-12-31-1-rank | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-948 | return-12-31-1-rank | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-949 | return-12-31-1-saved | en | direct | 9 | tool_sequence, reference, context | — |
| g-950 | return-12-31-1-saved | en | conversational | 9 | tool_sequence, reference, context | — |
| g-951 | return-12-31-1-saved | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-952 | return-12-31-1-saved | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-953 | return-12-31-1-active | en | direct | 9 | tool_sequence, reference, context | — |
| g-954 | return-12-31-1-active | en | conversational | 9 | tool_sequence, reference, context | — |
| g-955 | return-12-31-1-active | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-956 | return-12-31-1-active | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-957 | return-12-31-1-fresh | en | direct | 9 | tool_sequence, reference, context | — |
| g-958 | return-12-31-1-fresh | en | conversational | 9 | tool_sequence, reference, context | — |
| g-959 | return-12-31-1-fresh | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-960 | return-12-31-1-fresh | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-961 | return-13-11-0-named | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-962 | return-13-11-0-named | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-965 | return-13-11-0-rank | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-966 | return-13-11-0-rank | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-969 | return-13-11-0-saved | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-970 | return-13-11-0-saved | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-973 | return-13-11-0-active | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-974 | return-13-11-0-active | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-977 | return-13-11-0-fresh | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-978 | return-13-11-0-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-980 | return-13-11-0-fresh | zh | conversational | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-981 | return-13-11-1-named | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-982 | return-13-11-1-named | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-985 | return-13-11-1-rank | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-986 | return-13-11-1-rank | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-989 | return-13-11-1-saved | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-990 | return-13-11-1-saved | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-991 | return-13-11-1-saved | zh | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-992 | return-13-11-1-saved | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-993 | return-13-11-1-active | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-994 | return-13-11-1-active | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-997 | return-13-11-1-fresh | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-998 | return-13-11-1-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1000 | return-13-11-1-fresh | zh | conversational | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1001 | return-13-31-0-named | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-1002 | return-13-31-0-named | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1003 | return-13-31-0-named | zh | direct | 16 | tool_sequence, decision, context | — |
| g-1004 | return-13-31-0-named | zh | conversational | 16 | tool_sequence, decision, context | — |
| g-1005 | return-13-31-0-rank | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-1006 | return-13-31-0-rank | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1007 | return-13-31-0-rank | zh | direct | 16 | tool_sequence, decision, context | — |
| g-1008 | return-13-31-0-rank | zh | conversational | 16 | tool_sequence, decision, context | — |
| g-1009 | return-13-31-0-saved | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-1010 | return-13-31-0-saved | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1011 | return-13-31-0-saved | zh | direct | 16 | tool_sequence, decision, context | — |
| g-1012 | return-13-31-0-saved | zh | conversational | 16 | tool_sequence, decision, context | — |
| g-1013 | return-13-31-0-active | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-1014 | return-13-31-0-active | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1015 | return-13-31-0-active | zh | direct | 16 | tool_sequence, decision, context | — |
| g-1016 | return-13-31-0-active | zh | conversational | 16 | tool_sequence, decision, context | — |
| g-1017 | return-13-31-0-fresh | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-1018 | return-13-31-0-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1019 | return-13-31-0-fresh | zh | direct | 16 | tool_sequence, decision, context | — |
| g-1020 | return-13-31-0-fresh | zh | conversational | 16 | tool_sequence, decision, context | — |
| g-1021 | return-13-31-1-named | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-1022 | return-13-31-1-named | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1023 | return-13-31-1-named | zh | direct | 16 | tool_sequence, decision, context | — |
| g-1024 | return-13-31-1-named | zh | conversational | 16 | tool_sequence, decision, context | — |
| g-1025 | return-13-31-1-rank | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-1026 | return-13-31-1-rank | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1027 | return-13-31-1-rank | zh | direct | 16 | tool_sequence, decision, context | — |
| g-1028 | return-13-31-1-rank | zh | conversational | 16 | tool_sequence, decision, context | — |
| g-1029 | return-13-31-1-saved | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-1030 | return-13-31-1-saved | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1031 | return-13-31-1-saved | zh | direct | 16 | tool_sequence, decision, context | — |
| g-1032 | return-13-31-1-saved | zh | conversational | 16 | tool_sequence, decision, context | — |
| g-1033 | return-13-31-1-active | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-1034 | return-13-31-1-active | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1035 | return-13-31-1-active | zh | direct | 16 | tool_sequence, decision, context | — |
| g-1036 | return-13-31-1-active | zh | conversational | 16 | tool_sequence, decision, context | — |
| g-1037 | return-13-31-1-fresh | en | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-1038 | return-13-31-1-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-1039 | return-13-31-1-fresh | zh | direct | 16 | tool_sequence, decision, context | — |
| g-1040 | return-13-31-1-fresh | zh | conversational | 16 | tool_sequence, decision, context | — |
| g-1043 | return-14-11-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1044 | return-14-11-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1046 | return-14-11-0-rank | en | conversational | 11 | tool_sequence, reference, context, constraints | — |
| g-1047 | return-14-11-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1048 | return-14-11-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1050 | return-14-11-0-saved | en | conversational | 11 | tool_sequence, reference, context | — |
| g-1051 | return-14-11-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1052 | return-14-11-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1055 | return-14-11-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1056 | return-14-11-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1059 | return-14-11-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1060 | return-14-11-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1062 | return-14-11-1-named | en | conversational | 11 | tool_sequence | — |
| g-1063 | return-14-11-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1064 | return-14-11-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1066 | return-14-11-1-rank | en | conversational | 11 | tool_sequence, reference, context, constraints | — |
| g-1067 | return-14-11-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1068 | return-14-11-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1071 | return-14-11-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1072 | return-14-11-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1075 | return-14-11-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1076 | return-14-11-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1079 | return-14-11-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1080 | return-14-11-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1083 | return-14-31-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1084 | return-14-31-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1086 | return-14-31-0-rank | en | conversational | 31 | tool_sequence, reference, context, constraints | — |
| g-1087 | return-14-31-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1088 | return-14-31-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1090 | return-14-31-0-saved | en | conversational | 31 | tool_sequence, reference, context | — |
| g-1091 | return-14-31-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1092 | return-14-31-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1095 | return-14-31-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1096 | return-14-31-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1099 | return-14-31-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1100 | return-14-31-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1102 | return-14-31-1-named | en | conversational | 31 | tool_sequence | — |
| g-1103 | return-14-31-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1104 | return-14-31-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1106 | return-14-31-1-rank | en | conversational | 31 | tool_sequence, reference, context, constraints | — |
| g-1107 | return-14-31-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1108 | return-14-31-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1111 | return-14-31-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1112 | return-14-31-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1115 | return-14-31-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1116 | return-14-31-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1119 | return-14-31-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1120 | return-14-31-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1121 | return-15-11-0-named | en | direct | 11 | tool_sequence, context, cards, constraints | — |
| g-1123 | return-15-11-0-named | zh | direct | 5 | context, constraints | — |
| g-1124 | return-15-11-0-named | zh | conversational | 5 | context, constraints | — |
| g-1126 | return-15-11-0-rank | en | conversational | 11 | tool_sequence, reference, context | — |
| g-1127 | return-15-11-0-rank | zh | direct | 5 | context, constraints | — |
| g-1128 | return-15-11-0-rank | zh | conversational | 5 | context, constraints | — |
| g-1131 | return-15-11-0-saved | zh | direct | 5 | context, constraints | — |
| g-1132 | return-15-11-0-saved | zh | conversational | 5 | context, constraints | — |
| g-1135 | return-15-11-0-active | zh | direct | 5 | context, constraints | — |
| g-1136 | return-15-11-0-active | zh | conversational | 5 | context, constraints | — |
| g-1139 | return-15-11-0-fresh | zh | direct | 5 | context, constraints | — |
| g-1140 | return-15-11-0-fresh | zh | conversational | 5 | context, constraints | — |
| g-1141 | return-15-11-1-named | en | direct | 11 | tool_sequence, context, cards, protected | 11 |
| g-1143 | return-15-11-1-named | zh | direct | 5 | context, constraints | 11 |
| g-1144 | return-15-11-1-named | zh | conversational | 5 | context, constraints | — |
| g-1146 | return-15-11-1-rank | en | conversational | 11 | tool_sequence, reference, context | — |
| g-1147 | return-15-11-1-rank | zh | direct | 5 | context, constraints | — |
| g-1148 | return-15-11-1-rank | zh | conversational | 5 | context, constraints | — |
| g-1151 | return-15-11-1-saved | zh | direct | 5 | context, constraints | — |
| g-1152 | return-15-11-1-saved | zh | conversational | 5 | context, constraints | — |
| g-1155 | return-15-11-1-active | zh | direct | 5 | context, constraints | — |
| g-1156 | return-15-11-1-active | zh | conversational | 5 | context, constraints | — |
| g-1159 | return-15-11-1-fresh | zh | direct | 5 | context, constraints | — |
| g-1160 | return-15-11-1-fresh | zh | conversational | 5 | context, constraints | — |
| g-1161 | return-15-31-0-named | en | direct | 31 | tool_sequence, context, cards, constraints | — |
| g-1163 | return-15-31-0-named | zh | direct | 5 | context, constraints | — |
| g-1164 | return-15-31-0-named | zh | conversational | 5 | context, constraints | — |
| g-1166 | return-15-31-0-rank | en | conversational | 31 | tool_sequence, reference, context | — |
| g-1167 | return-15-31-0-rank | zh | direct | 5 | context, constraints | — |
| g-1168 | return-15-31-0-rank | zh | conversational | 5 | context, constraints | — |
| g-1171 | return-15-31-0-saved | zh | direct | 5 | context, constraints | — |
| g-1172 | return-15-31-0-saved | zh | conversational | 5 | context, constraints | — |
| g-1175 | return-15-31-0-active | zh | direct | 5 | context, constraints | — |
| g-1176 | return-15-31-0-active | zh | conversational | 5 | context, constraints | — |
| g-1179 | return-15-31-0-fresh | zh | direct | 5 | context, constraints | — |
| g-1180 | return-15-31-0-fresh | zh | conversational | 5 | context, constraints | — |
| g-1181 | return-15-31-1-named | en | direct | 31 | tool_sequence, context, cards, protected | 31 |
| g-1183 | return-15-31-1-named | zh | direct | 5 | context, constraints | 31 |
| g-1184 | return-15-31-1-named | zh | conversational | 5 | context, constraints | — |
| g-1186 | return-15-31-1-rank | en | conversational | 31 | tool_sequence, reference, context | — |
| g-1187 | return-15-31-1-rank | zh | direct | 5 | context, constraints | — |
| g-1188 | return-15-31-1-rank | zh | conversational | 5 | context, constraints | — |
| g-1191 | return-15-31-1-saved | zh | direct | 5 | context, constraints | — |
| g-1192 | return-15-31-1-saved | zh | conversational | 5 | context, constraints | — |
| g-1195 | return-15-31-1-active | zh | direct | 5 | context, constraints | — |
| g-1196 | return-15-31-1-active | zh | conversational | 5 | context, constraints | — |
| g-1199 | return-15-31-1-fresh | zh | direct | 5 | context, constraints | — |
| g-1200 | return-15-31-1-fresh | zh | conversational | 5 | context, constraints | — |
| g-1202 | return-16-11-0-named | en | conversational | 11 | tool_sequence, context, cards | — |
| g-1217 | return-16-11-0-fresh | en | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1221 | return-16-11-1-named | en | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1222 | return-16-11-1-named | en | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1237 | return-16-11-1-fresh | en | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1241 | return-16-31-0-named | en | direct | 25 | tool_sequence, reference | — |
| g-1242 | return-16-31-0-named | en | conversational | 25 | tool_sequence, reference | — |
| g-1243 | return-16-31-0-named | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1244 | return-16-31-0-named | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1245 | return-16-31-0-rank | en | direct | 25 | tool_sequence, reference | — |
| g-1246 | return-16-31-0-rank | en | conversational | 25 | tool_sequence, reference | — |
| g-1247 | return-16-31-0-rank | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1248 | return-16-31-0-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1249 | return-16-31-0-saved | en | direct | 25 | tool_sequence, reference | — |
| g-1250 | return-16-31-0-saved | en | conversational | 25 | tool_sequence, reference | — |
| g-1251 | return-16-31-0-saved | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1252 | return-16-31-0-saved | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1253 | return-16-31-0-active | en | direct | 25 | tool_sequence, reference | — |
| g-1254 | return-16-31-0-active | en | conversational | 25 | tool_sequence, reference | — |
| g-1255 | return-16-31-0-active | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1256 | return-16-31-0-active | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1257 | return-16-31-0-fresh | en | direct | 25 | tool_sequence, reference | — |
| g-1258 | return-16-31-0-fresh | en | conversational | 25 | tool_sequence, reference | — |
| g-1259 | return-16-31-0-fresh | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1260 | return-16-31-0-fresh | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1261 | return-16-31-1-named | en | direct | 25 | tool_sequence, reference | — |
| g-1262 | return-16-31-1-named | en | conversational | 25 | tool_sequence, reference | — |
| g-1263 | return-16-31-1-named | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-1264 | return-16-31-1-named | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-1265 | return-16-31-1-rank | en | direct | 25 | tool_sequence, reference | — |
| g-1266 | return-16-31-1-rank | en | conversational | 25 | tool_sequence, reference | — |
| g-1267 | return-16-31-1-rank | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-1268 | return-16-31-1-rank | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-1269 | return-16-31-1-saved | en | direct | 25 | tool_sequence, reference | — |
| g-1270 | return-16-31-1-saved | en | conversational | 25 | tool_sequence, reference | — |
| g-1271 | return-16-31-1-saved | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-1272 | return-16-31-1-saved | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-1273 | return-16-31-1-active | en | direct | 25 | tool_sequence, reference | — |
| g-1274 | return-16-31-1-active | en | conversational | 25 | tool_sequence, reference | — |
| g-1275 | return-16-31-1-active | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-1276 | return-16-31-1-active | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-1277 | return-16-31-1-fresh | en | direct | 25 | tool_sequence, reference | — |
| g-1278 | return-16-31-1-fresh | en | conversational | 25 | tool_sequence, reference | — |
| g-1279 | return-16-31-1-fresh | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-1280 | return-16-31-1-fresh | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-1281 | return-17-11-0-named | en | direct | 11 | tool_sequence, reference, context | — |
| g-1286 | return-17-11-0-rank | en | conversational | 11 | tool_sequence, reference, context | — |
| g-1306 | return-17-11-1-rank | en | conversational | 11 | tool_sequence, reference, context | — |
| g-1309 | return-17-11-1-saved | en | direct | 11 | tool_sequence, decision, context, cards, constraints | — |
| g-1321 | return-17-31-0-named | en | direct | 31 | tool_sequence, reference, context | — |
| g-1323 | return-17-31-0-named | zh | direct | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1324 | return-17-31-0-named | zh | conversational | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1326 | return-17-31-0-rank | en | conversational | 31 | tool_sequence, reference, context | — |
| g-1327 | return-17-31-0-rank | zh | direct | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1328 | return-17-31-0-rank | zh | conversational | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1331 | return-17-31-0-saved | zh | direct | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1332 | return-17-31-0-saved | zh | conversational | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1335 | return-17-31-0-active | zh | direct | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1336 | return-17-31-0-active | zh | conversational | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1339 | return-17-31-0-fresh | zh | direct | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1340 | return-17-31-0-fresh | zh | conversational | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1343 | return-17-31-1-named | zh | direct | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1344 | return-17-31-1-named | zh | conversational | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1346 | return-17-31-1-rank | en | conversational | 31 | tool_sequence, reference, context | — |
| g-1347 | return-17-31-1-rank | zh | direct | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1348 | return-17-31-1-rank | zh | conversational | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1349 | return-17-31-1-saved | en | direct | 31 | tool_sequence, decision, context, cards, constraints | — |
| g-1351 | return-17-31-1-saved | zh | direct | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1352 | return-17-31-1-saved | zh | conversational | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1355 | return-17-31-1-active | zh | direct | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1356 | return-17-31-1-active | zh | conversational | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1359 | return-17-31-1-fresh | zh | direct | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1360 | return-17-31-1-fresh | zh | conversational | 25 | tool_sequence, decision, context, cards, constraints | — |
| g-1361 | return-18-11-0-named | en | direct | 11 | tool_sequence, context, cards, protected | — |
| g-1368 | return-18-11-0-rank | zh | conversational | 11 | decision, context, constraints, protected | 11 |
| g-1381 | return-18-11-1-named | en | direct | 11 | context, constraints, protected | 11 |
| g-1388 | return-18-11-1-rank | zh | conversational | 11 | decision, context, constraints, protected | 11 |
| g-1401 | return-18-31-0-named | en | direct | 9 | tool_sequence, reference | — |
| g-1402 | return-18-31-0-named | en | conversational | 9 | tool_sequence, reference | — |
| g-1403 | return-18-31-0-named | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1404 | return-18-31-0-named | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1405 | return-18-31-0-rank | en | direct | 9 | tool_sequence, reference | — |
| g-1406 | return-18-31-0-rank | en | conversational | 9 | tool_sequence, reference | — |
| g-1407 | return-18-31-0-rank | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1408 | return-18-31-0-rank | zh | conversational | 21 | tool_sequence, reference, context | 31 |
| g-1409 | return-18-31-0-saved | en | direct | 9 | tool_sequence, reference | — |
| g-1410 | return-18-31-0-saved | en | conversational | 9 | tool_sequence, reference | — |
| g-1411 | return-18-31-0-saved | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1412 | return-18-31-0-saved | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1413 | return-18-31-0-active | en | direct | 9 | tool_sequence, reference | — |
| g-1414 | return-18-31-0-active | en | conversational | 9 | tool_sequence, reference | — |
| g-1415 | return-18-31-0-active | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1416 | return-18-31-0-active | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1417 | return-18-31-0-fresh | en | direct | 9 | tool_sequence, reference | — |
| g-1418 | return-18-31-0-fresh | en | conversational | 9 | tool_sequence, reference | — |
| g-1419 | return-18-31-0-fresh | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1420 | return-18-31-0-fresh | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1421 | return-18-31-1-named | en | direct | 9 | tool_sequence, reference | 31 |
| g-1422 | return-18-31-1-named | en | conversational | 9 | tool_sequence, reference | — |
| g-1423 | return-18-31-1-named | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1424 | return-18-31-1-named | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1425 | return-18-31-1-rank | en | direct | 9 | tool_sequence, reference | — |
| g-1426 | return-18-31-1-rank | en | conversational | 9 | tool_sequence, reference | — |
| g-1427 | return-18-31-1-rank | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1428 | return-18-31-1-rank | zh | conversational | 21 | tool_sequence, reference, context | 31 |
| g-1429 | return-18-31-1-saved | en | direct | 9 | tool_sequence, reference | — |
| g-1430 | return-18-31-1-saved | en | conversational | 9 | tool_sequence, reference | — |
| g-1431 | return-18-31-1-saved | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1432 | return-18-31-1-saved | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1433 | return-18-31-1-active | en | direct | 9 | tool_sequence, reference | — |
| g-1434 | return-18-31-1-active | en | conversational | 9 | tool_sequence, reference | — |
| g-1435 | return-18-31-1-active | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1436 | return-18-31-1-active | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1437 | return-18-31-1-fresh | en | direct | 9 | tool_sequence, reference | — |
| g-1438 | return-18-31-1-fresh | en | conversational | 9 | tool_sequence, reference | — |
| g-1439 | return-18-31-1-fresh | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1440 | return-18-31-1-fresh | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1442 | return-19-11-0-named | en | conversational | 11 | tool_sequence, context, constraints | — |
| g-1443 | return-19-11-0-named | zh | direct | 11 | tool_sequence, context | — |
| g-1446 | return-19-11-0-rank | en | conversational | 11 | tool_sequence, reference, context | — |
| g-1457 | return-19-11-0-fresh | en | direct | 11 | tool_sequence | — |
| g-1458 | return-19-11-0-fresh | en | conversational | 11 | tool_sequence, context, constraints | — |
| g-1461 | return-19-11-1-named | en | direct | 11 | tool_sequence, context, cards, protected | — |
| g-1462 | return-19-11-1-named | en | conversational | 11 | tool_sequence, context, cards | — |
| g-1466 | return-19-11-1-rank | en | conversational | 11 | tool_sequence, reference, context | — |
| g-1477 | return-19-11-1-fresh | en | direct | 11 | tool_sequence | — |
| g-1478 | return-19-11-1-fresh | en | conversational | 11 | tool_sequence | — |
| g-1481 | return-19-31-0-named | en | direct | 24 | tool_sequence, decision, context | — |
| g-1482 | return-19-31-0-named | en | conversational | 24 | tool_sequence, decision, context | — |
| g-1485 | return-19-31-0-rank | en | direct | 24 | tool_sequence, decision, context | — |
| g-1486 | return-19-31-0-rank | en | conversational | 24 | tool_sequence, decision, context | — |
| g-1489 | return-19-31-0-saved | en | direct | 24 | tool_sequence, decision, context | — |
| g-1490 | return-19-31-0-saved | en | conversational | 24 | tool_sequence, decision, context | — |
| g-1493 | return-19-31-0-active | en | direct | 24 | tool_sequence, decision, context | — |
| g-1494 | return-19-31-0-active | en | conversational | 24 | tool_sequence, decision, context | — |
| g-1497 | return-19-31-0-fresh | en | direct | 24 | tool_sequence, decision, context | — |
| g-1498 | return-19-31-0-fresh | en | conversational | 24 | tool_sequence, decision, context | — |
| g-1501 | return-19-31-1-named | en | direct | 24 | tool_sequence, decision, context | — |
| g-1502 | return-19-31-1-named | en | conversational | 24 | tool_sequence, decision, context | — |
| g-1505 | return-19-31-1-rank | en | direct | 24 | tool_sequence, decision, context | — |
| g-1506 | return-19-31-1-rank | en | conversational | 24 | tool_sequence, decision, context | — |
| g-1509 | return-19-31-1-saved | en | direct | 24 | tool_sequence, decision, context | — |
| g-1510 | return-19-31-1-saved | en | conversational | 24 | tool_sequence, decision, context | — |
| g-1513 | return-19-31-1-active | en | direct | 24 | tool_sequence, decision, context | — |
| g-1514 | return-19-31-1-active | en | conversational | 24 | tool_sequence, decision, context | — |
| g-1517 | return-19-31-1-fresh | en | direct | 24 | tool_sequence, decision, context | — |
| g-1518 | return-19-31-1-fresh | en | conversational | 24 | tool_sequence, decision, context | — |
| g-1524 | return-20-11-0-named | zh | conversational | 11 | tool_sequence, context, cards, protected | 11 |
| g-1526 | return-20-11-0-rank | en | conversational | 11 | tool_sequence, reference, context | — |
| g-1541 | return-20-11-1-named | en | direct | 11 | tool_sequence, reference, context | — |
| g-1543 | return-20-11-1-named | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1544 | return-20-11-1-named | zh | conversational | 11 | context, constraints, protected | — |
| g-1546 | return-20-11-1-rank | en | conversational | 11 | tool_sequence, reference, context | — |
| g-1554 | return-20-11-1-active | en | conversational | 11 | tool_sequence, context, cards, constraints | — |
| g-1561 | return-20-31-0-named | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1562 | return-20-31-0-named | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1564 | return-20-31-0-named | zh | conversational | 31 | tool_sequence, context, cards, protected | 31 |
| g-1565 | return-20-31-0-rank | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1566 | return-20-31-0-rank | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1569 | return-20-31-0-saved | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1570 | return-20-31-0-saved | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1573 | return-20-31-0-active | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1574 | return-20-31-0-active | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1577 | return-20-31-0-fresh | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1578 | return-20-31-0-fresh | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1581 | return-20-31-1-named | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1582 | return-20-31-1-named | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1584 | return-20-31-1-named | zh | conversational | 31 | context, constraints, protected | — |
| g-1585 | return-20-31-1-rank | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1586 | return-20-31-1-rank | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1589 | return-20-31-1-saved | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1590 | return-20-31-1-saved | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1593 | return-20-31-1-active | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1594 | return-20-31-1-active | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1597 | return-20-31-1-fresh | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1598 | return-20-31-1-fresh | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1601 | return-21-11-0-named | en | direct | 10 | tool_sequence, decision, compare_products | 11 |
| g-1602 | return-21-11-0-named | en | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1603 | return-21-11-0-named | zh | direct | 10 | tool_sequence, decision, compare_products | 11 |
| g-1604 | return-21-11-0-named | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1605 | return-21-11-0-rank | en | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1606 | return-21-11-0-rank | en | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1607 | return-21-11-0-rank | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1608 | return-21-11-0-rank | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1609 | return-21-11-0-saved | en | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1610 | return-21-11-0-saved | en | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1611 | return-21-11-0-saved | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1612 | return-21-11-0-saved | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1613 | return-21-11-0-active | en | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1614 | return-21-11-0-active | en | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1615 | return-21-11-0-active | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1616 | return-21-11-0-active | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1617 | return-21-11-0-fresh | en | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1618 | return-21-11-0-fresh | en | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1619 | return-21-11-0-fresh | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1620 | return-21-11-0-fresh | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1621 | return-21-11-1-named | en | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1622 | return-21-11-1-named | en | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1623 | return-21-11-1-named | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1624 | return-21-11-1-named | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1625 | return-21-11-1-rank | en | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1626 | return-21-11-1-rank | en | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1627 | return-21-11-1-rank | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1628 | return-21-11-1-rank | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1629 | return-21-11-1-saved | en | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1630 | return-21-11-1-saved | en | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1631 | return-21-11-1-saved | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1632 | return-21-11-1-saved | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1633 | return-21-11-1-active | en | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1634 | return-21-11-1-active | en | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1635 | return-21-11-1-active | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1636 | return-21-11-1-active | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1637 | return-21-11-1-fresh | en | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1638 | return-21-11-1-fresh | en | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1639 | return-21-11-1-fresh | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1640 | return-21-11-1-fresh | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1641 | return-21-31-0-named | en | direct | 30 | tool_sequence, decision, compare_products | 31 |
| g-1642 | return-21-31-0-named | en | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1643 | return-21-31-0-named | zh | direct | 30 | tool_sequence, decision, compare_products | 31 |
| g-1644 | return-21-31-0-named | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1645 | return-21-31-0-rank | en | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1646 | return-21-31-0-rank | en | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1647 | return-21-31-0-rank | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1648 | return-21-31-0-rank | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1649 | return-21-31-0-saved | en | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1650 | return-21-31-0-saved | en | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1651 | return-21-31-0-saved | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1652 | return-21-31-0-saved | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1653 | return-21-31-0-active | en | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1654 | return-21-31-0-active | en | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1655 | return-21-31-0-active | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1656 | return-21-31-0-active | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1657 | return-21-31-0-fresh | en | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1658 | return-21-31-0-fresh | en | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1659 | return-21-31-0-fresh | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1660 | return-21-31-0-fresh | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1661 | return-21-31-1-named | en | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1662 | return-21-31-1-named | en | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1663 | return-21-31-1-named | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1664 | return-21-31-1-named | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1665 | return-21-31-1-rank | en | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1666 | return-21-31-1-rank | en | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1667 | return-21-31-1-rank | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1668 | return-21-31-1-rank | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1669 | return-21-31-1-saved | en | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1670 | return-21-31-1-saved | en | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1671 | return-21-31-1-saved | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1672 | return-21-31-1-saved | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1673 | return-21-31-1-active | en | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1674 | return-21-31-1-active | en | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1675 | return-21-31-1-active | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1676 | return-21-31-1-active | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1677 | return-21-31-1-fresh | en | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1678 | return-21-31-1-fresh | en | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1679 | return-21-31-1-fresh | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-1680 | return-21-31-1-fresh | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-1681 | return-22-11-0-named | en | direct | 11 | tool_sequence, context, cards, protected | — |
| g-1682 | return-22-11-0-named | en | conversational | 11 | tool_sequence, context, cards, protected | 11 |
| g-1683 | return-22-11-0-named | zh | direct | 7 | tool_sequence, context | 11 |
| g-1684 | return-22-11-0-named | zh | conversational | 7 | tool_sequence, context | — |
| g-1686 | return-22-11-0-rank | en | conversational | 11 | tool_sequence, decision, context | — |
| g-1687 | return-22-11-0-rank | zh | direct | 7 | tool_sequence, context | — |
| g-1688 | return-22-11-0-rank | zh | conversational | 7 | tool_sequence, context | — |
| g-1690 | return-22-11-0-saved | en | conversational | 11 | tool_sequence, context, cards, constraints | — |
| g-1691 | return-22-11-0-saved | zh | direct | 7 | tool_sequence, context | — |
| g-1692 | return-22-11-0-saved | zh | conversational | 7 | tool_sequence, context | — |
| g-1695 | return-22-11-0-active | zh | direct | 7 | tool_sequence, context | — |
| g-1696 | return-22-11-0-active | zh | conversational | 7 | tool_sequence, context | — |
| g-1697 | return-22-11-0-fresh | en | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1699 | return-22-11-0-fresh | zh | direct | 7 | tool_sequence, context | — |
| g-1700 | return-22-11-0-fresh | zh | conversational | 7 | tool_sequence, context | — |
| g-1701 | return-22-11-1-named | en | direct | 11 | tool_sequence, reference, context, constraints, protected | 11 |
| g-1702 | return-22-11-1-named | en | conversational | 11 | tool_sequence, reference, context, protected | — |
| g-1703 | return-22-11-1-named | zh | direct | 7 | tool_sequence, context | 11 |
| g-1704 | return-22-11-1-named | zh | conversational | 7 | tool_sequence, context | — |
| g-1706 | return-22-11-1-rank | en | conversational | 11 | tool_sequence, decision, context | — |
| g-1707 | return-22-11-1-rank | zh | direct | 7 | tool_sequence, context | — |
| g-1708 | return-22-11-1-rank | zh | conversational | 7 | tool_sequence, context | — |
| g-1711 | return-22-11-1-saved | zh | direct | 7 | tool_sequence, context | — |
| g-1712 | return-22-11-1-saved | zh | conversational | 7 | tool_sequence, context | — |
| g-1715 | return-22-11-1-active | zh | direct | 7 | tool_sequence, context | — |
| g-1716 | return-22-11-1-active | zh | conversational | 7 | tool_sequence, context | — |
| g-1717 | return-22-11-1-fresh | en | direct | 11 | context, constraints | — |
| g-1719 | return-22-11-1-fresh | zh | direct | 7 | tool_sequence, context | — |
| g-1720 | return-22-11-1-fresh | zh | conversational | 7 | tool_sequence, context | — |
| g-1721 | return-22-31-0-named | en | direct | 31 | tool_sequence, context, cards, protected | — |
| g-1722 | return-22-31-0-named | en | conversational | 31 | tool_sequence, context, cards, protected | 31 |
| g-1723 | return-22-31-0-named | zh | direct | 10 | tool_sequence, reference, context | 31 |
| g-1724 | return-22-31-0-named | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1726 | return-22-31-0-rank | en | conversational | 31 | tool_sequence, decision, context | — |
| g-1727 | return-22-31-0-rank | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1728 | return-22-31-0-rank | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1730 | return-22-31-0-saved | en | conversational | 31 | tool_sequence, context, cards, constraints | — |
| g-1731 | return-22-31-0-saved | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1732 | return-22-31-0-saved | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1735 | return-22-31-0-active | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1736 | return-22-31-0-active | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1737 | return-22-31-0-fresh | en | direct | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-1739 | return-22-31-0-fresh | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1740 | return-22-31-0-fresh | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1741 | return-22-31-1-named | en | direct | 31 | tool_sequence, reference, context, constraints, protected | 31 |
| g-1742 | return-22-31-1-named | en | conversational | 31 | tool_sequence, reference, context, protected | — |
| g-1743 | return-22-31-1-named | zh | direct | 10 | tool_sequence, reference, context | 31 |
| g-1744 | return-22-31-1-named | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1746 | return-22-31-1-rank | en | conversational | 31 | tool_sequence, decision, context | — |
| g-1747 | return-22-31-1-rank | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1748 | return-22-31-1-rank | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1751 | return-22-31-1-saved | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1752 | return-22-31-1-saved | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1755 | return-22-31-1-active | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1756 | return-22-31-1-active | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1757 | return-22-31-1-fresh | en | direct | 31 | context, constraints | — |
| g-1759 | return-22-31-1-fresh | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1760 | return-22-31-1-fresh | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1762 | return-23-11-0-named | en | conversational | 11 | context, constraints, protected | 11 |
| g-1763 | return-23-11-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1764 | return-23-11-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1765 | return-23-11-0-rank | en | direct | 11 | tool_sequence, decision, context | — |
| g-1767 | return-23-11-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1768 | return-23-11-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1771 | return-23-11-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1772 | return-23-11-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1775 | return-23-11-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1776 | return-23-11-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1779 | return-23-11-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1780 | return-23-11-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1782 | return-23-11-1-named | en | conversational | 11 | tool_sequence, context, cards, protected | — |
| g-1783 | return-23-11-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1784 | return-23-11-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1785 | return-23-11-1-rank | en | direct | 11 | tool_sequence, decision, context | — |
| g-1787 | return-23-11-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1788 | return-23-11-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1791 | return-23-11-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1792 | return-23-11-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1795 | return-23-11-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1796 | return-23-11-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1799 | return-23-11-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1800 | return-23-11-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1802 | return-23-31-0-named | en | conversational | 31 | context, constraints, protected | 31 |
| g-1803 | return-23-31-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1804 | return-23-31-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1805 | return-23-31-0-rank | en | direct | 31 | tool_sequence, decision, context | — |
| g-1807 | return-23-31-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1808 | return-23-31-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1811 | return-23-31-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1812 | return-23-31-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1815 | return-23-31-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1816 | return-23-31-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1819 | return-23-31-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1820 | return-23-31-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1822 | return-23-31-1-named | en | conversational | 31 | tool_sequence, context, cards, protected | — |
| g-1823 | return-23-31-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1824 | return-23-31-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1825 | return-23-31-1-rank | en | direct | 31 | tool_sequence, decision, context | — |
| g-1827 | return-23-31-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1828 | return-23-31-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1831 | return-23-31-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1832 | return-23-31-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1835 | return-23-31-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1836 | return-23-31-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1839 | return-23-31-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1840 | return-23-31-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1841 | return-24-11-0-named | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1842 | return-24-11-0-named | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | 11 |
| g-1844 | return-24-11-0-named | zh | conversational | 11 | tool_sequence, context, cards, protected | 11 |
| g-1845 | return-24-11-0-rank | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1846 | return-24-11-0-rank | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1849 | return-24-11-0-saved | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1850 | return-24-11-0-saved | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1853 | return-24-11-0-active | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1854 | return-24-11-0-active | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1857 | return-24-11-0-fresh | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1858 | return-24-11-0-fresh | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1861 | return-24-11-1-named | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1862 | return-24-11-1-named | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1863 | return-24-11-1-named | zh | direct | 11 | tool_sequence, decision, context, cards, constraints | — |
| g-1864 | return-24-11-1-named | zh | conversational | 11 | context, constraints, protected | — |
| g-1865 | return-24-11-1-rank | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1866 | return-24-11-1-rank | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1869 | return-24-11-1-saved | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1870 | return-24-11-1-saved | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1873 | return-24-11-1-active | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1874 | return-24-11-1-active | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1877 | return-24-11-1-fresh | en | direct | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1878 | return-24-11-1-fresh | en | conversational | 10 | tool_sequence, context, cards, constraints, decision, compare_products | — |
| g-1881 | return-24-31-0-named | en | direct | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1882 | return-24-31-0-named | en | conversational | 18 | tool_sequence, reference, context, cards, constraints | 31 |
| g-1884 | return-24-31-0-named | zh | conversational | 31 | tool_sequence, context, cards, protected | 31 |
| g-1885 | return-24-31-0-rank | en | direct | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1886 | return-24-31-0-rank | en | conversational | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1889 | return-24-31-0-saved | en | direct | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1890 | return-24-31-0-saved | en | conversational | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1893 | return-24-31-0-active | en | direct | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1894 | return-24-31-0-active | en | conversational | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1897 | return-24-31-0-fresh | en | direct | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1898 | return-24-31-0-fresh | en | conversational | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1901 | return-24-31-1-named | en | direct | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1902 | return-24-31-1-named | en | conversational | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1903 | return-24-31-1-named | zh | direct | 31 | tool_sequence, decision, context, cards, constraints | — |
| g-1904 | return-24-31-1-named | zh | conversational | 31 | context, constraints, protected | — |
| g-1905 | return-24-31-1-rank | en | direct | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1906 | return-24-31-1-rank | en | conversational | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1909 | return-24-31-1-saved | en | direct | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1910 | return-24-31-1-saved | en | conversational | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1913 | return-24-31-1-active | en | direct | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1914 | return-24-31-1-active | en | conversational | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1917 | return-24-31-1-fresh | en | direct | 18 | tool_sequence, reference, context, cards, constraints | — |
| g-1918 | return-24-31-1-fresh | en | conversational | 18 | tool_sequence, reference, context, cards, constraints | — |
