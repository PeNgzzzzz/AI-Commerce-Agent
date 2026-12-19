# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 624 | g-001 | Another category for me is high heels. Let's cap that search at $96. | search_products | treatment=redirect target=last goal=list | ask_clarification |
| Ending | Different follow-up tools | 24 | g-113 | Please go back to jeans using the most recent version of my search, including all filters. I'll think about necklaces over the weekend. briefs can go on the list for next week. When you have the list, I'd like a comparison of #2 with #1 on it. | search_products → compare_products | treatment=recall target=first goal=price | search_products → compare_products → choose_product |
| Ending | Different first tool | 24 | g-142 | Open a page of jeggings for me to check out. Only bring along my price cap from the page I have open right now. On that new list, please expand item #2 for me. | search_products → get_product_details | local | read_only |
| Ending | Unexpected question about topic | 22 | g-131 | 男士贴身平角裤先缓一缓再定。想接着逛七分裤了，请沿用我对它最新的所有要求。至于仿牛仔打底裤，我想多考虑一会儿。再列一下这批里面第2个选项和第3个的对比。 | search_products → compare_products | treatment=recall target=last goal=unsure | ask_clarification |
| Ending | Missing clarification for an unavailable search | 20 | g-138 | Open a page of jeggings for me to check out. Apply only the budget on file from when I last looked at that category. | ask_clarification | local | read_only |
| Ending | Unexpected question about compare | 16 | g-070 | Choose the cheaper of item #3 and item #2 once an earlier list is back. Look back through my search history starting with the last one I left and resume the 1st one unchanged. | search_products → choose_product | treatment=recall saved_rank=previous goal=price | search_products → ask_clarification |
| Ending | Different price bound | 11 | g-369 | There's no rush to decide on messenger bags. On churidars, I need a little longer to think. What I'd like back now is the skirts list, with every change to my filters included. | search_products | treatment=redirect target=last goal=details | search_products → get_product_details |
| Ending | Product reference | 6 | g-385 | Let's come to stoles once this is done. Pick up the old jewellery sets search with the full set of filters as I last changed them. There's no rush to decide on sweatshirts. Then show how option #2 compares with #1 on the returned page. | search_products → compare_products | treatment=recall target=middle goal=compare | search_products → compare_products |
| Ending | Unexpected question about priority | 2 | g-081 | Please go back to jeans using the most recent version of my search, including all filters. I'll think about necklaces over the weekend. briefs can go on the list for next week. When you have the list, I'd like a comparison of #2 with #1 on it. | search_products → compare_products | treatment=recall target=first goal=unsure | search_products → ask_clarification |
| Ending | Different category | 2 | g-467 | 印度长衫我改天自己再逛。回头看领带吧，把最近一次搜它时用的全部筛选都恢复。电脑包可以换一天再挑。还请在结果页里面挑一个评分更好的，范围就第2个和第3个。 | search_products → choose_product | treatment=recall target=last goal=rating | search_products → choose_product |
| Ending | Unexpected question about budget | 2 | g-1165 | Let's do a lookup on shoe accessories this time. Please take the maximum price from this open page and nothing else. Once you have the results, choose by rating between items #3 and #1. Higher wins. | search_products → choose_product | treatment=literal goal=rating | ask_clarification |
| Ending | Unexpected question about details | 1 | g-1026 | I haven't made up my mind on duffel bags yet. The search I want to resume is the one for lounge pants. Keep the filters exactly as I last left them. There's plenty of time left to look at accessory gift sets. On that new list, please expand item #1 for me. | search_products → get_product_details | treatment=recall target=middle goal=details | search_products → ask_clarification |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-001 | return-01-9-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-002 | return-01-9-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-003 | return-01-9-0-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-004 | return-01-9-0-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-005 | return-01-9-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-006 | return-01-9-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-007 | return-01-9-0-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-008 | return-01-9-0-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-009 | return-01-9-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-010 | return-01-9-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-011 | return-01-9-0-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-012 | return-01-9-0-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-013 | return-01-9-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-014 | return-01-9-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-015 | return-01-9-0-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-016 | return-01-9-0-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-017 | return-01-9-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-018 | return-01-9-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-019 | return-01-9-1-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-020 | return-01-9-1-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-021 | return-01-9-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-022 | return-01-9-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-023 | return-01-9-1-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-024 | return-01-9-1-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-025 | return-01-9-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-026 | return-01-9-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-027 | return-01-9-1-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-028 | return-01-9-1-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-029 | return-01-9-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-030 | return-01-9-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-031 | return-01-9-1-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-032 | return-01-9-1-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-033 | return-01-29-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-034 | return-01-29-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-035 | return-01-29-0-named | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-036 | return-01-29-0-named | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-037 | return-01-29-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-038 | return-01-29-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-039 | return-01-29-0-rank | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-040 | return-01-29-0-rank | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-041 | return-01-29-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-042 | return-01-29-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-043 | return-01-29-0-saved | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-044 | return-01-29-0-saved | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-045 | return-01-29-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-046 | return-01-29-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-047 | return-01-29-0-active | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-048 | return-01-29-0-active | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-049 | return-01-29-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-050 | return-01-29-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-051 | return-01-29-1-named | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-052 | return-01-29-1-named | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-053 | return-01-29-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-054 | return-01-29-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-055 | return-01-29-1-rank | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-056 | return-01-29-1-rank | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-057 | return-01-29-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-058 | return-01-29-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-059 | return-01-29-1-saved | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-060 | return-01-29-1-saved | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-061 | return-01-29-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-062 | return-01-29-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-063 | return-01-29-1-active | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-064 | return-01-29-1-active | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-070 | return-02-9-0-rank | en | conversational | 9 | tool_sequence, decision, context | — |
| g-081 | return-02-9-1-named | en | direct | 9 | tool_sequence, reference, context | — |
| g-086 | return-02-9-1-rank | en | conversational | 9 | tool_sequence, decision, context | — |
| g-102 | return-02-29-0-rank | en | conversational | 29 | tool_sequence, decision, context | — |
| g-113 | return-02-29-1-named | en | direct | 29 | tool_sequence, reference | — |
| g-114 | return-02-29-1-named | en | conversational | 29 | tool_sequence, reference | — |
| g-115 | return-02-29-1-named | zh | direct | 29 | tool_sequence, reference | — |
| g-118 | return-02-29-1-rank | en | conversational | 29 | tool_sequence, decision, context | — |
| g-131 | return-03-9-0-named | zh | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-138 | return-03-9-0-saved | en | conversational | 9 | tool_sequence, context | — |
| g-142 | return-03-9-0-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-147 | return-03-9-1-named | zh | direct | 9 | tool_sequence, context, cards, protected | 9 |
| g-154 | return-03-9-1-saved | en | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-158 | return-03-9-1-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-163 | return-03-29-0-named | zh | direct | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-164 | return-03-29-0-named | zh | conversational | 29 | tool_sequence, reference | — |
| g-170 | return-03-29-0-saved | en | conversational | 29 | tool_sequence, context | — |
| g-174 | return-03-29-0-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-179 | return-03-29-1-named | zh | direct | 29 | tool_sequence, context, cards, protected | 29 |
| g-186 | return-03-29-1-saved | en | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-190 | return-03-29-1-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-195 | return-04-9-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-196 | return-04-9-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-199 | return-04-9-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-200 | return-04-9-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-203 | return-04-9-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-204 | return-04-9-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-207 | return-04-9-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-208 | return-04-9-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-209 | return-04-9-1-named | en | direct | 9 | tool_sequence, decision, context | — |
| g-210 | return-04-9-1-named | en | conversational | 9 | tool_sequence, decision, context | — |
| g-211 | return-04-9-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-212 | return-04-9-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-215 | return-04-9-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-216 | return-04-9-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-219 | return-04-9-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-220 | return-04-9-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-223 | return-04-9-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-224 | return-04-9-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-227 | return-04-29-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-228 | return-04-29-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-231 | return-04-29-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-232 | return-04-29-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-235 | return-04-29-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-236 | return-04-29-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-239 | return-04-29-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-240 | return-04-29-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-241 | return-04-29-1-named | en | direct | 29 | tool_sequence, decision, context | — |
| g-242 | return-04-29-1-named | en | conversational | 29 | tool_sequence, decision, context | — |
| g-243 | return-04-29-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-244 | return-04-29-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-247 | return-04-29-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-248 | return-04-29-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-251 | return-04-29-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-252 | return-04-29-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-255 | return-04-29-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-256 | return-04-29-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-257 | return-05-9-0-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-258 | return-05-9-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-261 | return-05-9-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-262 | return-05-9-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-265 | return-05-9-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-266 | return-05-9-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-269 | return-05-9-0-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-270 | return-05-9-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-273 | return-05-9-1-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-274 | return-05-9-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-277 | return-05-9-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-278 | return-05-9-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-281 | return-05-9-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-282 | return-05-9-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-285 | return-05-9-1-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-286 | return-05-9-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-289 | return-05-29-0-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-290 | return-05-29-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-293 | return-05-29-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-294 | return-05-29-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-297 | return-05-29-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-298 | return-05-29-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-301 | return-05-29-0-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-302 | return-05-29-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-305 | return-05-29-1-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-306 | return-05-29-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-309 | return-05-29-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-310 | return-05-29-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-313 | return-05-29-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-314 | return-05-29-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-317 | return-05-29-1-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-318 | return-05-29-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-321 | return-06-9-0-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-322 | return-06-9-0-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-323 | return-06-9-0-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-324 | return-06-9-0-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-325 | return-06-9-0-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-326 | return-06-9-0-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-327 | return-06-9-0-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-328 | return-06-9-0-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-329 | return-06-9-0-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-330 | return-06-9-0-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-331 | return-06-9-0-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-332 | return-06-9-0-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-333 | return-06-9-0-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-334 | return-06-9-0-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-335 | return-06-9-0-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-336 | return-06-9-0-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-337 | return-06-9-1-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-338 | return-06-9-1-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-339 | return-06-9-1-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 9 |
| g-340 | return-06-9-1-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-341 | return-06-9-1-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-342 | return-06-9-1-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-343 | return-06-9-1-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-344 | return-06-9-1-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-345 | return-06-9-1-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-346 | return-06-9-1-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-347 | return-06-9-1-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-348 | return-06-9-1-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-349 | return-06-9-1-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-350 | return-06-9-1-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-351 | return-06-9-1-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-352 | return-06-9-1-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-353 | return-06-29-0-named | en | direct | 29 | tool_sequence, context, cards, protected | — |
| g-355 | return-06-29-0-named | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-356 | return-06-29-0-named | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-359 | return-06-29-0-rank | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-360 | return-06-29-0-rank | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-363 | return-06-29-0-saved | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-364 | return-06-29-0-saved | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-367 | return-06-29-0-active | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-368 | return-06-29-0-active | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-369 | return-06-29-1-named | en | direct | 29 | tool_sequence, context, constraints, protected | 29 |
| g-371 | return-06-29-1-named | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 29 |
| g-372 | return-06-29-1-named | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-375 | return-06-29-1-rank | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-376 | return-06-29-1-rank | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-379 | return-06-29-1-saved | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-380 | return-06-29-1-saved | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-383 | return-06-29-1-active | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-384 | return-06-29-1-active | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-385 | return-07-9-0-named | en | direct | 9 | reference | — |
| g-399 | return-07-9-0-active | zh | direct | 9 | context, constraints, protected | 9 |
| g-412 | return-07-9-1-saved | zh | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-417 | return-07-29-0-named | en | direct | 29 | reference | — |
| g-431 | return-07-29-0-active | zh | direct | 29 | context, constraints, protected | 29 |
| g-444 | return-07-29-1-saved | zh | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-451 | return-08-9-0-named | zh | direct | 9 | tool_sequence, context, cards | — |
| g-462 | return-08-9-0-active | en | conversational | 9 | tool_sequence, reference | — |
| g-467 | return-08-9-1-named | zh | direct | 9 | context, constraints, protected | 9 |
| g-478 | return-08-9-1-active | en | conversational | 9 | tool_sequence, reference | — |
| g-479 | return-08-9-1-active | zh | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-510 | return-08-29-1-active | en | conversational | 29 | tool_sequence, reference | — |
| g-511 | return-08-29-1-active | zh | direct | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-515 | return-09-9-0-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-516 | return-09-9-0-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-519 | return-09-9-0-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-520 | return-09-9-0-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-522 | return-09-9-0-saved | en | conversational | 9 | tool_sequence, context | — |
| g-523 | return-09-9-0-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-524 | return-09-9-0-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-525 | return-09-9-0-active | en | direct | 9 | tool_sequence, reference | — |
| g-526 | return-09-9-0-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-527 | return-09-9-0-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | 9 |
| g-528 | return-09-9-0-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-531 | return-09-9-1-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-532 | return-09-9-1-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-535 | return-09-9-1-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-536 | return-09-9-1-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-538 | return-09-9-1-saved | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-539 | return-09-9-1-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-540 | return-09-9-1-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-541 | return-09-9-1-active | en | direct | 9 | tool_sequence, reference | — |
| g-542 | return-09-9-1-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-543 | return-09-9-1-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-544 | return-09-9-1-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-547 | return-09-29-0-named | zh | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-548 | return-09-29-0-named | zh | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-551 | return-09-29-0-rank | zh | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-552 | return-09-29-0-rank | zh | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-554 | return-09-29-0-saved | en | conversational | 29 | tool_sequence, context | — |
| g-555 | return-09-29-0-saved | zh | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-556 | return-09-29-0-saved | zh | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-557 | return-09-29-0-active | en | direct | 29 | tool_sequence, reference | — |
| g-558 | return-09-29-0-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-559 | return-09-29-0-active | zh | direct | 23 | tool_sequence, context, cards, constraints, protected | 29 |
| g-560 | return-09-29-0-active | zh | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-563 | return-09-29-1-named | zh | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-564 | return-09-29-1-named | zh | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-567 | return-09-29-1-rank | zh | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-568 | return-09-29-1-rank | zh | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-570 | return-09-29-1-saved | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-571 | return-09-29-1-saved | zh | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-572 | return-09-29-1-saved | zh | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-573 | return-09-29-1-active | en | direct | 29 | tool_sequence, reference | — |
| g-574 | return-09-29-1-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-575 | return-09-29-1-active | zh | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-576 | return-09-29-1-active | zh | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-577 | return-10-9-0-named | en | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-578 | return-10-9-0-named | en | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-581 | return-10-9-0-rank | en | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-582 | return-10-9-0-rank | en | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-585 | return-10-9-0-saved | en | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-586 | return-10-9-0-saved | en | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-589 | return-10-9-0-active | en | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-590 | return-10-9-0-active | en | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-593 | return-10-9-1-named | en | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-594 | return-10-9-1-named | en | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-597 | return-10-9-1-rank | en | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-598 | return-10-9-1-rank | en | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-601 | return-10-9-1-saved | en | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-602 | return-10-9-1-saved | en | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-605 | return-10-9-1-active | en | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-606 | return-10-9-1-active | en | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-609 | return-10-29-0-named | en | direct | 23 | tool_sequence, context, cards, constraints | — |
| g-610 | return-10-29-0-named | en | conversational | 23 | tool_sequence, context, cards, constraints | — |
| g-613 | return-10-29-0-rank | en | direct | 23 | tool_sequence, context, cards, constraints | — |
| g-614 | return-10-29-0-rank | en | conversational | 23 | tool_sequence, context, cards, constraints | — |
| g-617 | return-10-29-0-saved | en | direct | 23 | tool_sequence, context, cards, constraints | — |
| g-618 | return-10-29-0-saved | en | conversational | 23 | tool_sequence, context, cards, constraints | — |
| g-621 | return-10-29-0-active | en | direct | 23 | tool_sequence, context, cards, constraints | — |
| g-622 | return-10-29-0-active | en | conversational | 23 | tool_sequence, context, cards, constraints | — |
| g-625 | return-10-29-1-named | en | direct | 23 | tool_sequence, context, cards, constraints | — |
| g-626 | return-10-29-1-named | en | conversational | 23 | tool_sequence, context, cards, constraints | — |
| g-629 | return-10-29-1-rank | en | direct | 23 | tool_sequence, context, cards, constraints | — |
| g-630 | return-10-29-1-rank | en | conversational | 23 | tool_sequence, context, cards, constraints | — |
| g-633 | return-10-29-1-saved | en | direct | 23 | tool_sequence, context, cards, constraints | — |
| g-634 | return-10-29-1-saved | en | conversational | 23 | tool_sequence, context, cards, constraints | — |
| g-637 | return-10-29-1-active | en | direct | 23 | tool_sequence, context, cards, constraints | — |
| g-638 | return-10-29-1-active | en | conversational | 23 | tool_sequence, context, cards, constraints | — |
| g-641 | return-11-9-0-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-642 | return-11-9-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-643 | return-11-9-0-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-644 | return-11-9-0-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-645 | return-11-9-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-646 | return-11-9-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-647 | return-11-9-0-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-648 | return-11-9-0-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-649 | return-11-9-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-650 | return-11-9-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-651 | return-11-9-0-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-652 | return-11-9-0-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-653 | return-11-9-0-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-654 | return-11-9-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-655 | return-11-9-0-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-656 | return-11-9-0-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-657 | return-11-9-1-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-658 | return-11-9-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-659 | return-11-9-1-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-660 | return-11-9-1-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-661 | return-11-9-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-662 | return-11-9-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-663 | return-11-9-1-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-664 | return-11-9-1-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-665 | return-11-9-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-666 | return-11-9-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-667 | return-11-9-1-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-668 | return-11-9-1-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-669 | return-11-9-1-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-670 | return-11-9-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-671 | return-11-9-1-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-672 | return-11-9-1-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-673 | return-11-29-0-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-674 | return-11-29-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-675 | return-11-29-0-named | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-676 | return-11-29-0-named | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-677 | return-11-29-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-678 | return-11-29-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-679 | return-11-29-0-rank | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-680 | return-11-29-0-rank | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-681 | return-11-29-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-682 | return-11-29-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-683 | return-11-29-0-saved | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-684 | return-11-29-0-saved | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-685 | return-11-29-0-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-686 | return-11-29-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-687 | return-11-29-0-active | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-688 | return-11-29-0-active | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-689 | return-11-29-1-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-690 | return-11-29-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-691 | return-11-29-1-named | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-692 | return-11-29-1-named | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-693 | return-11-29-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-694 | return-11-29-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-695 | return-11-29-1-rank | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-696 | return-11-29-1-rank | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-697 | return-11-29-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-698 | return-11-29-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-699 | return-11-29-1-saved | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-700 | return-11-29-1-saved | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-701 | return-11-29-1-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-702 | return-11-29-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-703 | return-11-29-1-active | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-704 | return-11-29-1-active | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-705 | return-12-9-0-named | en | direct | 9 | tool_sequence, context, cards, protected | — |
| g-716 | return-12-9-0-saved | zh | conversational | 9 | tool_sequence, decision | — |
| g-721 | return-12-9-1-named | en | direct | 9 | context, constraints, protected | — |
| g-737 | return-12-29-0-named | en | direct | 29 | tool_sequence, context, cards, protected | — |
| g-746 | return-12-29-0-saved | en | conversational | 29 | tool_sequence, decision | — |
| g-753 | return-12-29-1-named | en | direct | 29 | context, constraints, protected | — |
| g-769 | return-13-9-0-named | en | direct | 9 | context, constraints, protected | 9 |
| g-770 | return-13-9-0-named | en | conversational | 9 | tool_sequence, decision | — |
| g-771 | return-13-9-0-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-772 | return-13-9-0-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-775 | return-13-9-0-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-776 | return-13-9-0-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-779 | return-13-9-0-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-780 | return-13-9-0-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-783 | return-13-9-0-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-784 | return-13-9-0-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-785 | return-13-9-1-named | en | direct | 9 | tool_sequence, context, cards, protected | — |
| g-787 | return-13-9-1-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-788 | return-13-9-1-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-791 | return-13-9-1-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-792 | return-13-9-1-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-795 | return-13-9-1-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-796 | return-13-9-1-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-799 | return-13-9-1-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-800 | return-13-9-1-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-801 | return-13-29-0-named | en | direct | 29 | context, constraints, protected | 29 |
| g-802 | return-13-29-0-named | en | conversational | 29 | tool_sequence, decision | — |
| g-803 | return-13-29-0-named | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-804 | return-13-29-0-named | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-807 | return-13-29-0-rank | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-808 | return-13-29-0-rank | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-811 | return-13-29-0-saved | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-812 | return-13-29-0-saved | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-815 | return-13-29-0-active | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-816 | return-13-29-0-active | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-817 | return-13-29-1-named | en | direct | 29 | tool_sequence, context, cards, protected | — |
| g-819 | return-13-29-1-named | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-820 | return-13-29-1-named | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-823 | return-13-29-1-rank | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-824 | return-13-29-1-rank | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-827 | return-13-29-1-saved | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-828 | return-13-29-1-saved | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-831 | return-13-29-1-active | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-832 | return-13-29-1-active | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-835 | return-14-9-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-836 | return-14-9-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-839 | return-14-9-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-840 | return-14-9-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-843 | return-14-9-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-844 | return-14-9-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-847 | return-14-9-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-848 | return-14-9-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-849 | return-14-9-1-named | en | direct | 9 | tool_sequence | — |
| g-851 | return-14-9-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-852 | return-14-9-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-855 | return-14-9-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-856 | return-14-9-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-859 | return-14-9-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-860 | return-14-9-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-863 | return-14-9-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-864 | return-14-9-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-867 | return-14-29-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-868 | return-14-29-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-871 | return-14-29-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-872 | return-14-29-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-875 | return-14-29-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-876 | return-14-29-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-879 | return-14-29-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-880 | return-14-29-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-881 | return-14-29-1-named | en | direct | 29 | tool_sequence | — |
| g-883 | return-14-29-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-884 | return-14-29-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-887 | return-14-29-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-888 | return-14-29-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-891 | return-14-29-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-892 | return-14-29-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-895 | return-14-29-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-896 | return-14-29-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-897 | return-15-9-0-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-898 | return-15-9-0-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-901 | return-15-9-0-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-902 | return-15-9-0-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-905 | return-15-9-0-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-906 | return-15-9-0-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-909 | return-15-9-0-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-910 | return-15-9-0-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-913 | return-15-9-1-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-914 | return-15-9-1-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-917 | return-15-9-1-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-918 | return-15-9-1-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-921 | return-15-9-1-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-922 | return-15-9-1-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-925 | return-15-9-1-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-926 | return-15-9-1-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-929 | return-15-29-0-named | en | direct | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-930 | return-15-29-0-named | en | conversational | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-931 | return-15-29-0-named | zh | direct | 29 | context, constraints | — |
| g-933 | return-15-29-0-rank | en | direct | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-934 | return-15-29-0-rank | en | conversational | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-937 | return-15-29-0-saved | en | direct | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-938 | return-15-29-0-saved | en | conversational | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-941 | return-15-29-0-active | en | direct | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-942 | return-15-29-0-active | en | conversational | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-945 | return-15-29-1-named | en | direct | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-946 | return-15-29-1-named | en | conversational | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-947 | return-15-29-1-named | zh | direct | 29 | tool_sequence, context, cards | — |
| g-949 | return-15-29-1-rank | en | direct | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-950 | return-15-29-1-rank | en | conversational | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-953 | return-15-29-1-saved | en | direct | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-954 | return-15-29-1-saved | en | conversational | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-957 | return-15-29-1-active | en | direct | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-958 | return-15-29-1-active | en | conversational | 12 | tool_sequence, context, cards, constraints, protected | — |
| g-963 | return-16-9-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-964 | return-16-9-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-965 | return-16-9-0-rank | en | direct | 9 | tool_sequence, reference, context | — |
| g-966 | return-16-9-0-rank | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-967 | return-16-9-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-968 | return-16-9-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-969 | return-16-9-0-saved | en | direct | 9 | tool_sequence, decision | — |
| g-970 | return-16-9-0-saved | en | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-971 | return-16-9-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-972 | return-16-9-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-974 | return-16-9-0-active | en | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-975 | return-16-9-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-976 | return-16-9-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-979 | return-16-9-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-980 | return-16-9-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-981 | return-16-9-1-rank | en | direct | 9 | tool_sequence, reference, context | — |
| g-982 | return-16-9-1-rank | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-983 | return-16-9-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-984 | return-16-9-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-986 | return-16-9-1-saved | en | conversational | 9 | tool_sequence, context | — |
| g-987 | return-16-9-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-988 | return-16-9-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-990 | return-16-9-1-active | en | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-991 | return-16-9-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-992 | return-16-9-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-995 | return-16-29-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-996 | return-16-29-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-997 | return-16-29-0-rank | en | direct | 29 | tool_sequence, reference, context | — |
| g-998 | return-16-29-0-rank | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-999 | return-16-29-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1000 | return-16-29-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1001 | return-16-29-0-saved | en | direct | 29 | tool_sequence, decision | — |
| g-1002 | return-16-29-0-saved | en | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1003 | return-16-29-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1004 | return-16-29-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1006 | return-16-29-0-active | en | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-1007 | return-16-29-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1008 | return-16-29-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1011 | return-16-29-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1012 | return-16-29-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1013 | return-16-29-1-rank | en | direct | 29 | tool_sequence, reference, context | — |
| g-1014 | return-16-29-1-rank | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1015 | return-16-29-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1016 | return-16-29-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1018 | return-16-29-1-saved | en | conversational | 29 | tool_sequence, context | — |
| g-1019 | return-16-29-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1020 | return-16-29-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1022 | return-16-29-1-active | en | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-1023 | return-16-29-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1024 | return-16-29-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1025 | return-17-9-0-named | en | direct | 9 | tool_sequence, reference, context | — |
| g-1026 | return-17-9-0-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1057 | return-17-29-0-named | en | direct | 29 | tool_sequence, reference | — |
| g-1058 | return-17-29-0-named | en | conversational | 29 | tool_sequence, reference | — |
| g-1060 | return-17-29-0-named | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-1091 | return-18-9-0-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1092 | return-18-9-0-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1095 | return-18-9-0-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1096 | return-18-9-0-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1099 | return-18-9-0-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1100 | return-18-9-0-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1103 | return-18-9-0-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1104 | return-18-9-0-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1107 | return-18-9-1-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1108 | return-18-9-1-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1111 | return-18-9-1-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1112 | return-18-9-1-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1115 | return-18-9-1-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1116 | return-18-9-1-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1119 | return-18-9-1-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1120 | return-18-9-1-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1123 | return-18-29-0-named | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1124 | return-18-29-0-named | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1127 | return-18-29-0-rank | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1128 | return-18-29-0-rank | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1131 | return-18-29-0-saved | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1132 | return-18-29-0-saved | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1135 | return-18-29-0-active | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1136 | return-18-29-0-active | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1139 | return-18-29-1-named | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1140 | return-18-29-1-named | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1143 | return-18-29-1-rank | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1144 | return-18-29-1-rank | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1147 | return-18-29-1-saved | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1148 | return-18-29-1-saved | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1151 | return-18-29-1-active | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1152 | return-18-29-1-active | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1155 | return-19-9-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1156 | return-19-9-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1159 | return-19-9-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1160 | return-19-9-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1163 | return-19-9-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1164 | return-19-9-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1165 | return-19-9-0-active | en | direct | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1167 | return-19-9-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1168 | return-19-9-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1169 | return-19-9-1-named | en | direct | 9 | tool_sequence, context, cards, protected | — |
| g-1171 | return-19-9-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1172 | return-19-9-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1175 | return-19-9-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1176 | return-19-9-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1179 | return-19-9-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1180 | return-19-9-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1181 | return-19-9-1-active | en | direct | 9 | tool_sequence, decision | — |
| g-1183 | return-19-9-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1184 | return-19-9-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1185 | return-19-29-0-named | en | direct | 29 | context, constraints, protected | 29 |
| g-1187 | return-19-29-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1188 | return-19-29-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1189 | return-19-29-0-rank | en | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1191 | return-19-29-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1192 | return-19-29-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1194 | return-19-29-0-saved | en | conversational | 29 | context | — |
| g-1195 | return-19-29-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1196 | return-19-29-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1197 | return-19-29-0-active | en | direct | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1199 | return-19-29-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1200 | return-19-29-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1201 | return-19-29-1-named | en | direct | 29 | tool_sequence, context, cards, protected | — |
| g-1203 | return-19-29-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1204 | return-19-29-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1205 | return-19-29-1-rank | en | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1207 | return-19-29-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1208 | return-19-29-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1211 | return-19-29-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1212 | return-19-29-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1213 | return-19-29-1-active | en | direct | 29 | tool_sequence, decision | — |
| g-1215 | return-19-29-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1216 | return-19-29-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1217 | return-20-9-0-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1218 | return-20-9-0-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1221 | return-20-9-0-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1222 | return-20-9-0-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1225 | return-20-9-0-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1226 | return-20-9-0-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1229 | return-20-9-0-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1230 | return-20-9-0-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1233 | return-20-9-1-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1234 | return-20-9-1-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1237 | return-20-9-1-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1238 | return-20-9-1-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1241 | return-20-9-1-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1242 | return-20-9-1-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1245 | return-20-9-1-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1246 | return-20-9-1-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1247 | return-20-9-1-active | zh | direct | 9 | tool_sequence, context, cards, constraints | — |
| g-1249 | return-20-29-0-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1250 | return-20-29-0-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1253 | return-20-29-0-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1254 | return-20-29-0-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1257 | return-20-29-0-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1258 | return-20-29-0-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1261 | return-20-29-0-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1262 | return-20-29-0-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1265 | return-20-29-1-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1266 | return-20-29-1-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1269 | return-20-29-1-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1270 | return-20-29-1-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1273 | return-20-29-1-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1274 | return-20-29-1-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1277 | return-20-29-1-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1278 | return-20-29-1-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1279 | return-20-29-1-active | zh | direct | 29 | tool_sequence, context, cards, constraints | — |
| g-1285 | return-21-9-0-rank | en | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1295 | return-21-9-0-active | zh | direct | 9 | tool_sequence, context, protected | — |
| g-1301 | return-21-9-1-rank | en | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1308 | return-21-9-1-saved | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1313 | return-21-29-0-named | en | direct | 29 | tool_sequence, reference, context | — |
| g-1317 | return-21-29-0-rank | en | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1327 | return-21-29-0-active | zh | direct | 29 | tool_sequence, context, protected | — |
| g-1333 | return-21-29-1-rank | en | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1338 | return-21-29-1-saved | en | conversational | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1340 | return-21-29-1-saved | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1343 | return-21-29-1-active | zh | direct | 29 | tool_sequence, context, protected | — |
| g-1354 | return-22-9-0-saved | en | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-1358 | return-22-9-0-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1370 | return-22-9-1-saved | en | conversational | 9 | tool_sequence, context | — |
| g-1373 | return-22-9-1-active | en | direct | 9 | tool_sequence, reference, context | — |
| g-1374 | return-22-9-1-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1386 | return-22-29-0-saved | en | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-1390 | return-22-29-0-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1395 | return-22-29-1-named | zh | direct | 29 | tool_sequence, reference | — |
| g-1402 | return-22-29-1-saved | en | conversational | 29 | tool_sequence, context | — |
| g-1405 | return-22-29-1-active | en | direct | 29 | tool_sequence, reference, context | — |
| g-1406 | return-22-29-1-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1409 | return-23-9-0-named | en | direct | 9 | reference | — |
| g-1410 | return-23-9-0-named | en | conversational | 9 | reference | — |
| g-1411 | return-23-9-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1412 | return-23-9-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1415 | return-23-9-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1416 | return-23-9-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1419 | return-23-9-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1420 | return-23-9-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1423 | return-23-9-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1424 | return-23-9-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1427 | return-23-9-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1428 | return-23-9-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1431 | return-23-9-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1432 | return-23-9-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1435 | return-23-9-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1436 | return-23-9-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1439 | return-23-9-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1440 | return-23-9-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1441 | return-23-29-0-named | en | direct | 29 | reference | — |
| g-1442 | return-23-29-0-named | en | conversational | 29 | reference | — |
| g-1443 | return-23-29-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 9, 10 |
| g-1444 | return-23-29-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 9, 10 |
| g-1447 | return-23-29-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 9, 10 |
| g-1448 | return-23-29-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 9, 10 |
| g-1451 | return-23-29-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 9, 10 |
| g-1452 | return-23-29-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 9, 10 |
| g-1455 | return-23-29-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 9, 10 |
| g-1456 | return-23-29-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 9, 10 |
| g-1459 | return-23-29-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 9, 10 |
| g-1460 | return-23-29-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 9, 10 |
| g-1463 | return-23-29-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 9, 10 |
| g-1464 | return-23-29-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 9, 10 |
| g-1467 | return-23-29-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 9, 10 |
| g-1468 | return-23-29-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 9, 10 |
| g-1470 | return-23-29-1-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1471 | return-23-29-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 9, 10 |
| g-1472 | return-23-29-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 9, 10 |
| g-1473 | return-24-9-0-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1474 | return-24-9-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1475 | return-24-9-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1476 | return-24-9-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1477 | return-24-9-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1478 | return-24-9-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1479 | return-24-9-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1480 | return-24-9-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1481 | return-24-9-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1482 | return-24-9-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1483 | return-24-9-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1484 | return-24-9-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1485 | return-24-9-0-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1486 | return-24-9-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1487 | return-24-9-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1488 | return-24-9-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1489 | return-24-9-1-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1490 | return-24-9-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1491 | return-24-9-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1492 | return-24-9-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1493 | return-24-9-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1494 | return-24-9-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1495 | return-24-9-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1496 | return-24-9-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1497 | return-24-9-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1498 | return-24-9-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1499 | return-24-9-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1500 | return-24-9-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1501 | return-24-9-1-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1502 | return-24-9-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1503 | return-24-9-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1504 | return-24-9-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1505 | return-24-29-0-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1506 | return-24-29-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1507 | return-24-29-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1508 | return-24-29-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1509 | return-24-29-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1510 | return-24-29-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1511 | return-24-29-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1512 | return-24-29-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1513 | return-24-29-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1514 | return-24-29-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1515 | return-24-29-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1516 | return-24-29-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1517 | return-24-29-0-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1518 | return-24-29-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1519 | return-24-29-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1520 | return-24-29-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1521 | return-24-29-1-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1522 | return-24-29-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1523 | return-24-29-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1524 | return-24-29-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1525 | return-24-29-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1526 | return-24-29-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1527 | return-24-29-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1528 | return-24-29-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1529 | return-24-29-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1530 | return-24-29-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1531 | return-24-29-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1532 | return-24-29-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1533 | return-24-29-1-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1534 | return-24-29-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1535 | return-24-29-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1536 | return-24-29-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
