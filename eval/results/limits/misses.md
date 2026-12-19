# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 640 | g-003 | 这次查询的最高价现在调到88美元。 | refine_search | treatment=literal goal=list | ask_clarification |
| Ending | Different follow-up tools | 61 | g-086 | Choose whichever costs less out of item #3 and item #2 using the results I want brought back. Take me to the 1st most recently closed search with its conditions as they were. | search_products → choose_product | treatment=recall saved_rank=previous goal=price | search_products → choose_product → get_product_details |
| Ending | Unexpected question about topic | 40 | g-176 | 可以搜搜长裤，给我看几个可选的款式吗？现在开着的搜索有个限价，就把这项筛选复制过去。接着我想读那页第1个商品的详情。 | search_products → get_product_details | treatment=carry_budget source=unknown goal=details | ask_clarification |
| Setup | Different price bound | 40 | g-1523 | 现在可以接着看太阳镜了，帮我把这个品类的搜索完整还原。 | search_products | treatment=literal goal=list | search_products |
| Ending | Different availability filter | 32 | g-249 | Can we take a look at what's available in lounge shorts? Take just the most recent spending limit saved for that category from my history. From the page you bring up, show me the full listing at #3. | search_products → get_product_details | treatment=carry_budget source=saved goal=details | search_products → get_product_details |
| Ending | Unexpected question about compare | 29 | g-097 | Make a new list of boxer shorts, ignoring the former search settings. Give it just a $50 spending limit. Shopping for jackets can go on hold for now. I can postpone looking for shoe accessories until the weekend. I'd then like a side-by-side comparison of results #3 and #2. | search_products → compare_products | treatment=redirect target=first goal=compare | search_products → ask_clarification |
| Ending | Unexpected question about budget | 12 | g-499 | 斜挎包今天就不做决定了。电脑包请另开一个全新的搜索。就设65美元的预算，之前的条件都不要。要不要运动凉鞋我还没想明白。打开那页之后说说第3款跟第2款有什么不同。 | search_products → compare_products | treatment=redirect target=last goal=price | ask_clarification |
| Ending | Unexpected question about details | 9 | g-572 | 请帮我打开印度紧腿裤的搜索结果。我上次找它们时设过价格上限，只拿最后那个上限来用，其他统统不加。查好后，再详细讲讲结果里面的第3款。 | search_products → get_product_details | treatment=carry_budget source=saved goal=details | search_products → ask_clarification |
| Ending | Unexpected question about priority | 7 | g-102 | Please put me back on the boxer shorts search with its entire filter set, right through my last edit. I still have time to sort out both jackets and shoe accessories later. Then put the results at #3 and #2 side by side for comparison. | search_products → compare_products | treatment=recall target=first goal=unsure | search_products → ask_clarification |
| Ending | Different category | 6 | g-646 | Go back through my searches from the one before this. Bring up the second one, just as I left it. | search_products | treatment=recall saved_rank=previous goal=details | search_products → get_product_details |
| Ending | Choice or candidate group | 6 | g-1366 | Choose by higher rating between item #2 and item #1 from a past search I need again. Go back through my searches from the one before this. Bring up the 3rd one, just as I left it. | search_products → choose_product | treatment=recall saved_rank=third goal=rating | search_products → choose_product |
| Ending | Different price bound | 2 | g-509 | I'd like to shop for messenger bags at this point. The sole filter should be my last budget for this particular kind of product. | search_products | treatment=carry_budget goal=list | search_products |
| Ending | Missing clarification for an unavailable search | 2 | g-1292 | 咱们来查一页项链看看。以前搜这类东西时我最后提的那个价格限制，单用这一条就行。接下来帮我从第2款和第1款中选更省钱的。 | ask_clarification | treatment=literal goal=price | ask_clarification |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-003 | return-01-9-0-named | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-004 | return-01-9-0-named | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-007 | return-01-9-0-rank | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-008 | return-01-9-0-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-011 | return-01-9-0-saved | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-012 | return-01-9-0-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-015 | return-01-9-0-active | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-016 | return-01-9-0-active | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-019 | return-01-9-0-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-020 | return-01-9-0-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-023 | return-01-9-1-named | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-024 | return-01-9-1-named | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-027 | return-01-9-1-rank | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-028 | return-01-9-1-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-031 | return-01-9-1-saved | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-032 | return-01-9-1-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-035 | return-01-9-1-active | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-036 | return-01-9-1-active | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-039 | return-01-9-1-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-040 | return-01-9-1-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-043 | return-01-29-0-named | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-044 | return-01-29-0-named | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-047 | return-01-29-0-rank | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-048 | return-01-29-0-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-051 | return-01-29-0-saved | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-052 | return-01-29-0-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-055 | return-01-29-0-active | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-056 | return-01-29-0-active | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-059 | return-01-29-0-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-060 | return-01-29-0-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-063 | return-01-29-1-named | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-064 | return-01-29-1-named | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-067 | return-01-29-1-rank | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-068 | return-01-29-1-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-071 | return-01-29-1-saved | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-072 | return-01-29-1-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-075 | return-01-29-1-active | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-076 | return-01-29-1-active | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-079 | return-01-29-1-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints | — |
| g-080 | return-01-29-1-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints | — |
| g-086 | return-02-9-0-rank | en | conversational | 9 | tool_sequence, decision | — |
| g-097 | return-02-9-0-fresh | en | direct | 9 | tool_sequence, reference, context | — |
| g-102 | return-02-9-1-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-106 | return-02-9-1-rank | en | conversational | 9 | tool_sequence, decision | — |
| g-117 | return-02-9-1-fresh | en | direct | 9 | tool_sequence, reference, context | — |
| g-126 | return-02-29-0-rank | en | conversational | 29 | tool_sequence, decision | — |
| g-137 | return-02-29-0-fresh | en | direct | 29 | tool_sequence, reference, context | — |
| g-142 | return-02-29-1-named | en | conversational | 29 | tool_sequence, reference | — |
| g-146 | return-02-29-1-rank | en | conversational | 29 | tool_sequence, decision | — |
| g-157 | return-02-29-1-fresh | en | direct | 29 | tool_sequence, reference, context | — |
| g-162 | return-03-9-0-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-164 | return-03-9-0-named | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-165 | return-03-9-0-rank | en | direct | 9 | tool_sequence, decision | — |
| g-166 | return-03-9-0-rank | en | conversational | 9 | tool_sequence, decision | — |
| g-168 | return-03-9-0-rank | zh | conversational | 9 | tool_sequence, decision | — |
| g-176 | return-03-9-0-active | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-178 | return-03-9-0-fresh | en | conversational | 9 | tool_sequence, reference | — |
| g-179 | return-03-9-0-fresh | zh | direct | 9 | tool_sequence, reference | — |
| g-185 | return-03-9-1-rank | en | direct | 9 | tool_sequence, decision | — |
| g-186 | return-03-9-1-rank | en | conversational | 9 | tool_sequence, decision | — |
| g-188 | return-03-9-1-rank | zh | conversational | 9 | tool_sequence, decision | — |
| g-196 | return-03-9-1-active | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-198 | return-03-9-1-fresh | en | conversational | 9 | tool_sequence, reference | — |
| g-202 | return-03-29-0-named | en | conversational | 29 | tool_sequence, reference | — |
| g-203 | return-03-29-0-named | zh | direct | 29 | tool_sequence, reference | — |
| g-204 | return-03-29-0-named | zh | conversational | 29 | tool_sequence, reference | — |
| g-205 | return-03-29-0-rank | en | direct | 29 | tool_sequence, decision | — |
| g-206 | return-03-29-0-rank | en | conversational | 29 | tool_sequence, decision | — |
| g-208 | return-03-29-0-rank | zh | conversational | 29 | tool_sequence, decision | — |
| g-225 | return-03-29-1-rank | en | direct | 29 | tool_sequence, decision | — |
| g-226 | return-03-29-1-rank | en | conversational | 29 | tool_sequence, decision | — |
| g-228 | return-03-29-1-rank | zh | conversational | 29 | tool_sequence, decision | — |
| g-236 | return-03-29-1-active | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-243 | return-04-9-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-244 | return-04-9-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-247 | return-04-9-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-248 | return-04-9-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-249 | return-04-9-0-saved | en | direct | 9 | context | — |
| g-251 | return-04-9-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-252 | return-04-9-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-253 | return-04-9-0-active | en | direct | 9 | context | — |
| g-255 | return-04-9-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-256 | return-04-9-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-259 | return-04-9-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-260 | return-04-9-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-261 | return-04-9-1-named | en | direct | 9 | tool_sequence, decision | — |
| g-263 | return-04-9-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-264 | return-04-9-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-267 | return-04-9-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-268 | return-04-9-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-271 | return-04-9-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-272 | return-04-9-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-273 | return-04-9-1-active | en | direct | 9 | context | — |
| g-275 | return-04-9-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-276 | return-04-9-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-279 | return-04-9-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-280 | return-04-9-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-283 | return-04-29-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-284 | return-04-29-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-287 | return-04-29-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-288 | return-04-29-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-289 | return-04-29-0-saved | en | direct | 29 | context | — |
| g-291 | return-04-29-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-292 | return-04-29-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-293 | return-04-29-0-active | en | direct | 29 | context | — |
| g-295 | return-04-29-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-296 | return-04-29-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-299 | return-04-29-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-300 | return-04-29-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-301 | return-04-29-1-named | en | direct | 29 | tool_sequence, decision | — |
| g-303 | return-04-29-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-304 | return-04-29-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-307 | return-04-29-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-308 | return-04-29-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-311 | return-04-29-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-312 | return-04-29-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-313 | return-04-29-1-active | en | direct | 29 | context | — |
| g-315 | return-04-29-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-316 | return-04-29-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-319 | return-04-29-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-320 | return-04-29-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-321 | return-05-9-0-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-322 | return-05-9-0-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-323 | return-05-9-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-324 | return-05-9-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-325 | return-05-9-0-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-326 | return-05-9-0-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-327 | return-05-9-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-328 | return-05-9-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-329 | return-05-9-0-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-330 | return-05-9-0-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-331 | return-05-9-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-332 | return-05-9-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-333 | return-05-9-0-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-334 | return-05-9-0-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-335 | return-05-9-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-336 | return-05-9-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-337 | return-05-9-0-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-338 | return-05-9-0-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-339 | return-05-9-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-340 | return-05-9-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-341 | return-05-9-1-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-342 | return-05-9-1-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-343 | return-05-9-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-344 | return-05-9-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-345 | return-05-9-1-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-346 | return-05-9-1-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-347 | return-05-9-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-348 | return-05-9-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-349 | return-05-9-1-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-350 | return-05-9-1-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-351 | return-05-9-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-352 | return-05-9-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-353 | return-05-9-1-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-354 | return-05-9-1-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-355 | return-05-9-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-356 | return-05-9-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-357 | return-05-9-1-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-358 | return-05-9-1-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-359 | return-05-9-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-360 | return-05-9-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-361 | return-05-29-0-named | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-362 | return-05-29-0-named | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-363 | return-05-29-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-364 | return-05-29-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-365 | return-05-29-0-rank | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-366 | return-05-29-0-rank | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-367 | return-05-29-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-368 | return-05-29-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-369 | return-05-29-0-saved | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-370 | return-05-29-0-saved | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-371 | return-05-29-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-372 | return-05-29-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-373 | return-05-29-0-active | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-374 | return-05-29-0-active | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-375 | return-05-29-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-376 | return-05-29-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-377 | return-05-29-0-fresh | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-378 | return-05-29-0-fresh | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-379 | return-05-29-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-380 | return-05-29-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-381 | return-05-29-1-named | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-382 | return-05-29-1-named | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-383 | return-05-29-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-384 | return-05-29-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-385 | return-05-29-1-rank | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-386 | return-05-29-1-rank | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-387 | return-05-29-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-388 | return-05-29-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-389 | return-05-29-1-saved | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-390 | return-05-29-1-saved | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-391 | return-05-29-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-392 | return-05-29-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-393 | return-05-29-1-active | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-394 | return-05-29-1-active | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-395 | return-05-29-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-396 | return-05-29-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-397 | return-05-29-1-fresh | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-398 | return-05-29-1-fresh | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-399 | return-05-29-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-400 | return-05-29-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-401 | return-06-9-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-402 | return-06-9-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-403 | return-06-9-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-404 | return-06-9-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-405 | return-06-9-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-406 | return-06-9-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-407 | return-06-9-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-408 | return-06-9-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-409 | return-06-9-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-410 | return-06-9-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-411 | return-06-9-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-412 | return-06-9-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-413 | return-06-9-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-414 | return-06-9-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-415 | return-06-9-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-416 | return-06-9-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-417 | return-06-9-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-418 | return-06-9-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-419 | return-06-9-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-420 | return-06-9-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-421 | return-06-9-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-422 | return-06-9-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-423 | return-06-9-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-424 | return-06-9-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-425 | return-06-9-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-426 | return-06-9-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-427 | return-06-9-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-428 | return-06-9-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-429 | return-06-9-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-430 | return-06-9-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-431 | return-06-9-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-432 | return-06-9-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-433 | return-06-9-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-434 | return-06-9-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-435 | return-06-9-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-436 | return-06-9-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-437 | return-06-9-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-438 | return-06-9-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-439 | return-06-9-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-440 | return-06-9-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-441 | return-06-29-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-442 | return-06-29-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-443 | return-06-29-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-444 | return-06-29-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-445 | return-06-29-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-446 | return-06-29-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-447 | return-06-29-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-448 | return-06-29-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-449 | return-06-29-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-450 | return-06-29-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-451 | return-06-29-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-452 | return-06-29-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-453 | return-06-29-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-454 | return-06-29-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-455 | return-06-29-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-456 | return-06-29-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-457 | return-06-29-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-458 | return-06-29-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-459 | return-06-29-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-460 | return-06-29-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-461 | return-06-29-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-462 | return-06-29-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-463 | return-06-29-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-464 | return-06-29-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-465 | return-06-29-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-466 | return-06-29-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-467 | return-06-29-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-468 | return-06-29-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-469 | return-06-29-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-470 | return-06-29-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-471 | return-06-29-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-472 | return-06-29-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-473 | return-06-29-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-474 | return-06-29-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-475 | return-06-29-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-476 | return-06-29-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-477 | return-06-29-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-478 | return-06-29-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-479 | return-06-29-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-480 | return-06-29-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-481 | return-07-9-0-named | en | direct | 9 | tool_sequence, reference, context | — |
| g-497 | return-07-9-0-fresh | en | direct | 9 | tool_sequence, reference | — |
| g-499 | return-07-9-0-fresh | zh | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-509 | return-07-9-1-saved | en | direct | 9 | context | — |
| g-517 | return-07-9-1-fresh | en | direct | 9 | tool_sequence, reference | — |
| g-519 | return-07-9-1-fresh | zh | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-521 | return-07-29-0-named | en | direct | 29 | tool_sequence, reference | — |
| g-527 | return-07-29-0-rank | zh | direct | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-539 | return-07-29-0-fresh | zh | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-547 | return-07-29-1-rank | zh | direct | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-549 | return-07-29-1-saved | en | direct | 29 | context | — |
| g-559 | return-07-29-1-fresh | zh | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-561 | return-08-9-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-562 | return-08-9-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-565 | return-08-9-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-566 | return-08-9-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-568 | return-08-9-0-rank | zh | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-569 | return-08-9-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-570 | return-08-9-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-572 | return-08-9-0-saved | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-573 | return-08-9-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-574 | return-08-9-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-577 | return-08-9-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-578 | return-08-9-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-581 | return-08-9-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-582 | return-08-9-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-585 | return-08-9-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-586 | return-08-9-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-588 | return-08-9-1-rank | zh | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-589 | return-08-9-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-590 | return-08-9-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-593 | return-08-9-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-594 | return-08-9-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-595 | return-08-9-1-active | zh | direct | 9 | tool_sequence, reference | — |
| g-597 | return-08-9-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-598 | return-08-9-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-601 | return-08-29-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-602 | return-08-29-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-605 | return-08-29-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-606 | return-08-29-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-607 | return-08-29-0-rank | zh | direct | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-608 | return-08-29-0-rank | zh | conversational | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-609 | return-08-29-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-610 | return-08-29-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-612 | return-08-29-0-saved | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-613 | return-08-29-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-614 | return-08-29-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-617 | return-08-29-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-618 | return-08-29-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-621 | return-08-29-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-622 | return-08-29-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-625 | return-08-29-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-626 | return-08-29-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-627 | return-08-29-1-rank | zh | direct | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-628 | return-08-29-1-rank | zh | conversational | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-629 | return-08-29-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-630 | return-08-29-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-633 | return-08-29-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-634 | return-08-29-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-635 | return-08-29-1-active | zh | direct | 29 | tool_sequence, reference | — |
| g-637 | return-08-29-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-638 | return-08-29-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-642 | return-09-9-0-named | en | conversational | 9 | tool_sequence, decision | — |
| g-646 | return-09-9-0-rank | en | conversational | 9 | tool_sequence, context, constraints, protected | 9 |
| g-656 | return-09-9-0-active | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-666 | return-09-9-1-rank | en | conversational | 9 | tool_sequence, context, constraints, protected | 9 |
| g-676 | return-09-9-1-active | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-682 | return-09-29-0-named | en | conversational | 29 | tool_sequence, decision | — |
| g-686 | return-09-29-0-rank | en | conversational | 29 | tool_sequence, context, constraints, protected | 29 |
| g-687 | return-09-29-0-rank | zh | direct | 29 | context, constraints, protected | 29 |
| g-696 | return-09-29-0-active | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-706 | return-09-29-1-rank | en | conversational | 29 | tool_sequence, context, constraints, protected | 29 |
| g-707 | return-09-29-1-rank | zh | direct | 29 | context, constraints, protected | 29 |
| g-716 | return-09-29-1-active | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-729 | return-10-9-0-saved | en | direct | 9 | context | — |
| g-730 | return-10-9-0-saved | en | conversational | 9 | tool_sequence, reference | — |
| g-732 | return-10-9-0-saved | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-733 | return-10-9-0-active | en | direct | 9 | context | — |
| g-737 | return-10-9-0-fresh | en | direct | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-740 | return-10-9-0-fresh | zh | conversational | 9 | tool_sequence | — |
| g-753 | return-10-9-1-active | en | direct | 9 | context | — |
| g-757 | return-10-9-1-fresh | en | direct | 9 | context | — |
| g-769 | return-10-29-0-saved | en | direct | 29 | context | — |
| g-772 | return-10-29-0-saved | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-773 | return-10-29-0-active | en | direct | 29 | context | — |
| g-778 | return-10-29-0-fresh | en | conversational | 29 | tool_sequence | — |
| g-780 | return-10-29-0-fresh | zh | conversational | 29 | tool_sequence | — |
| g-784 | return-10-29-1-named | zh | conversational | 29 | tool_sequence | — |
| g-793 | return-10-29-1-active | en | direct | 29 | context | — |
| g-797 | return-10-29-1-fresh | en | direct | 29 | context | — |
| g-798 | return-10-29-1-fresh | en | conversational | 29 | tool_sequence | — |
| g-800 | return-10-29-1-fresh | zh | conversational | 29 | tool_sequence | — |
| g-814 | return-11-9-0-active | en | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-815 | return-11-9-0-active | zh | direct | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-818 | return-11-9-0-fresh | en | conversational | 9 | tool_sequence | — |
| g-820 | return-11-9-0-fresh | zh | conversational | 9 | tool_sequence, context | — |
| g-830 | return-11-9-1-saved | en | conversational | 9 | tool_sequence, reference, context | — |
| g-832 | return-11-9-1-saved | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-838 | return-11-9-1-fresh | en | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-840 | return-11-9-1-fresh | zh | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-844 | return-11-29-0-named | zh | conversational | 29 | tool_sequence | — |
| g-855 | return-11-29-0-active | zh | direct | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-858 | return-11-29-0-fresh | en | conversational | 29 | tool_sequence | — |
| g-860 | return-11-29-0-fresh | zh | conversational | 29 | tool_sequence, context | — |
| g-870 | return-11-29-1-saved | en | conversational | 29 | tool_sequence, reference, context | — |
| g-872 | return-11-29-1-saved | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-878 | return-11-29-1-fresh | en | conversational | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-880 | return-11-29-1-fresh | zh | conversational | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-890 | return-12-9-0-saved | en | conversational | 9 | tool_sequence, decision | — |
| g-916 | return-12-9-1-active | zh | conversational | 9 | tool_sequence | — |
| g-930 | return-12-29-0-saved | en | conversational | 29 | tool_sequence, decision | — |
| g-956 | return-12-29-1-active | zh | conversational | 29 | tool_sequence | — |
| g-976 | return-13-9-0-active | zh | conversational | 9 | tool_sequence, reference | — |
| g-1041 | return-14-9-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1042 | return-14-9-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1043 | return-14-9-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1044 | return-14-9-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1045 | return-14-9-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1046 | return-14-9-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1047 | return-14-9-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1048 | return-14-9-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1049 | return-14-9-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1050 | return-14-9-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1051 | return-14-9-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1052 | return-14-9-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1053 | return-14-9-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1054 | return-14-9-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1055 | return-14-9-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1056 | return-14-9-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1057 | return-14-9-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1058 | return-14-9-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1059 | return-14-9-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1060 | return-14-9-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1061 | return-14-9-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1062 | return-14-9-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1063 | return-14-9-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1064 | return-14-9-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1065 | return-14-9-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1066 | return-14-9-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1067 | return-14-9-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1068 | return-14-9-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1069 | return-14-9-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1070 | return-14-9-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1071 | return-14-9-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1072 | return-14-9-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1073 | return-14-9-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1074 | return-14-9-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1075 | return-14-9-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1076 | return-14-9-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1077 | return-14-9-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1078 | return-14-9-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1079 | return-14-9-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1080 | return-14-9-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1081 | return-14-29-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1082 | return-14-29-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1083 | return-14-29-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1084 | return-14-29-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1085 | return-14-29-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1086 | return-14-29-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1087 | return-14-29-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1088 | return-14-29-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1089 | return-14-29-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1090 | return-14-29-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1091 | return-14-29-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1092 | return-14-29-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1093 | return-14-29-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1094 | return-14-29-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1095 | return-14-29-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1096 | return-14-29-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1097 | return-14-29-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1098 | return-14-29-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1099 | return-14-29-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1100 | return-14-29-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1101 | return-14-29-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1102 | return-14-29-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1103 | return-14-29-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1104 | return-14-29-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1105 | return-14-29-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1106 | return-14-29-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1107 | return-14-29-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1108 | return-14-29-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1109 | return-14-29-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1110 | return-14-29-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1111 | return-14-29-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1112 | return-14-29-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1113 | return-14-29-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1114 | return-14-29-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1115 | return-14-29-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1116 | return-14-29-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1117 | return-14-29-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1118 | return-14-29-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1119 | return-14-29-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1120 | return-14-29-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1121 | return-15-9-0-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1122 | return-15-9-0-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1123 | return-15-9-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1124 | return-15-9-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1125 | return-15-9-0-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1126 | return-15-9-0-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1127 | return-15-9-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1128 | return-15-9-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1129 | return-15-9-0-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1130 | return-15-9-0-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1131 | return-15-9-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1132 | return-15-9-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1133 | return-15-9-0-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1134 | return-15-9-0-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1135 | return-15-9-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1136 | return-15-9-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1137 | return-15-9-0-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1138 | return-15-9-0-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1139 | return-15-9-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1140 | return-15-9-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1141 | return-15-9-1-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1142 | return-15-9-1-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1143 | return-15-9-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1144 | return-15-9-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1145 | return-15-9-1-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1146 | return-15-9-1-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1147 | return-15-9-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1148 | return-15-9-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1149 | return-15-9-1-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1150 | return-15-9-1-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1151 | return-15-9-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1152 | return-15-9-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1153 | return-15-9-1-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1154 | return-15-9-1-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1155 | return-15-9-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1156 | return-15-9-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1157 | return-15-9-1-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1158 | return-15-9-1-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1159 | return-15-9-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1160 | return-15-9-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1161 | return-15-29-0-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1162 | return-15-29-0-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1163 | return-15-29-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1164 | return-15-29-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1165 | return-15-29-0-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1166 | return-15-29-0-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1167 | return-15-29-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1168 | return-15-29-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1169 | return-15-29-0-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1170 | return-15-29-0-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1171 | return-15-29-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1172 | return-15-29-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1173 | return-15-29-0-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1174 | return-15-29-0-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1175 | return-15-29-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1176 | return-15-29-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1177 | return-15-29-0-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1178 | return-15-29-0-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1179 | return-15-29-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1180 | return-15-29-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1181 | return-15-29-1-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1182 | return-15-29-1-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1183 | return-15-29-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1184 | return-15-29-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1185 | return-15-29-1-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1186 | return-15-29-1-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1187 | return-15-29-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1188 | return-15-29-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1189 | return-15-29-1-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1190 | return-15-29-1-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1191 | return-15-29-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1192 | return-15-29-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1193 | return-15-29-1-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1194 | return-15-29-1-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1195 | return-15-29-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1196 | return-15-29-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1197 | return-15-29-1-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1198 | return-15-29-1-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1199 | return-15-29-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1200 | return-15-29-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1203 | return-16-9-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1204 | return-16-9-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1207 | return-16-9-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1208 | return-16-9-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1211 | return-16-9-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1212 | return-16-9-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1215 | return-16-9-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1216 | return-16-9-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1217 | return-16-9-0-fresh | en | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1218 | return-16-9-0-fresh | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1219 | return-16-9-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1220 | return-16-9-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1222 | return-16-9-1-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1223 | return-16-9-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1224 | return-16-9-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1227 | return-16-9-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1228 | return-16-9-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1231 | return-16-9-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1232 | return-16-9-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1235 | return-16-9-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1236 | return-16-9-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1237 | return-16-9-1-fresh | en | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1238 | return-16-9-1-fresh | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1239 | return-16-9-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1240 | return-16-9-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1243 | return-16-29-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1244 | return-16-29-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1247 | return-16-29-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1248 | return-16-29-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1251 | return-16-29-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1252 | return-16-29-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1255 | return-16-29-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1256 | return-16-29-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1257 | return-16-29-0-fresh | en | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1258 | return-16-29-0-fresh | en | conversational | 29 | tool_sequence, reference, context | — |
| g-1259 | return-16-29-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1260 | return-16-29-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1262 | return-16-29-1-named | en | conversational | 29 | tool_sequence, reference, context | — |
| g-1263 | return-16-29-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1264 | return-16-29-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1267 | return-16-29-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1268 | return-16-29-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1271 | return-16-29-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1272 | return-16-29-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1275 | return-16-29-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1276 | return-16-29-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1277 | return-16-29-1-fresh | en | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1278 | return-16-29-1-fresh | en | conversational | 29 | tool_sequence, reference, context | — |
| g-1279 | return-16-29-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1280 | return-16-29-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1286 | return-17-9-0-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1288 | return-17-9-0-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1292 | return-17-9-0-saved | zh | conversational | 9 | context | — |
| g-1293 | return-17-9-0-active | en | direct | 9 | context | — |
| g-1297 | return-17-9-0-fresh | en | direct | 9 | tool_sequence, reference, context | — |
| g-1306 | return-17-9-1-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1308 | return-17-9-1-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1309 | return-17-9-1-saved | en | direct | 9 | context | — |
| g-1310 | return-17-9-1-saved | en | conversational | 9 | tool_sequence | — |
| g-1312 | return-17-9-1-saved | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1313 | return-17-9-1-active | en | direct | 9 | context | — |
| g-1317 | return-17-9-1-fresh | en | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1323 | return-17-29-0-named | zh | direct | 29 | tool_sequence, reference, context | — |
| g-1324 | return-17-29-0-named | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-1326 | return-17-29-0-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-1328 | return-17-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-1332 | return-17-29-0-saved | zh | conversational | 29 | context | — |
| g-1333 | return-17-29-0-active | en | direct | 29 | context | — |
| g-1337 | return-17-29-0-fresh | en | direct | 29 | tool_sequence, reference, context | — |
| g-1346 | return-17-29-1-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-1348 | return-17-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-1349 | return-17-29-1-saved | en | direct | 29 | context | — |
| g-1350 | return-17-29-1-saved | en | conversational | 29 | tool_sequence | — |
| g-1353 | return-17-29-1-active | en | direct | 29 | context | — |
| g-1357 | return-17-29-1-fresh | en | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1363 | return-18-9-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1364 | return-18-9-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1366 | return-18-9-0-rank | en | conversational | 9 | decision | — |
| g-1367 | return-18-9-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1368 | return-18-9-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1371 | return-18-9-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1372 | return-18-9-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1375 | return-18-9-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1376 | return-18-9-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1379 | return-18-9-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1380 | return-18-9-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1383 | return-18-9-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1384 | return-18-9-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1386 | return-18-9-1-rank | en | conversational | 9 | decision | — |
| g-1387 | return-18-9-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1388 | return-18-9-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1391 | return-18-9-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1392 | return-18-9-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1395 | return-18-9-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1396 | return-18-9-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1399 | return-18-9-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1400 | return-18-9-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1403 | return-18-29-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1404 | return-18-29-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1406 | return-18-29-0-rank | en | conversational | 29 | decision | — |
| g-1407 | return-18-29-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1408 | return-18-29-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1411 | return-18-29-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1412 | return-18-29-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1415 | return-18-29-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1416 | return-18-29-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1419 | return-18-29-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1420 | return-18-29-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1423 | return-18-29-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1424 | return-18-29-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1426 | return-18-29-1-rank | en | conversational | 29 | decision | — |
| g-1427 | return-18-29-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1428 | return-18-29-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1431 | return-18-29-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1432 | return-18-29-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1435 | return-18-29-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1436 | return-18-29-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1439 | return-18-29-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1440 | return-18-29-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1443 | return-19-9-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1444 | return-19-9-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1447 | return-19-9-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1448 | return-19-9-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1451 | return-19-9-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1452 | return-19-9-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1455 | return-19-9-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1456 | return-19-9-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1459 | return-19-9-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1460 | return-19-9-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1463 | return-19-9-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1464 | return-19-9-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1467 | return-19-9-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1468 | return-19-9-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1471 | return-19-9-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1472 | return-19-9-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1475 | return-19-9-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1476 | return-19-9-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1479 | return-19-9-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1480 | return-19-9-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1483 | return-19-29-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1484 | return-19-29-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1487 | return-19-29-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1488 | return-19-29-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1491 | return-19-29-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1492 | return-19-29-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1495 | return-19-29-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1496 | return-19-29-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1498 | return-19-29-0-fresh | en | conversational | 29 | tool_sequence | — |
| g-1499 | return-19-29-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1500 | return-19-29-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1503 | return-19-29-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1504 | return-19-29-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1507 | return-19-29-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1508 | return-19-29-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1511 | return-19-29-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1512 | return-19-29-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1515 | return-19-29-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1516 | return-19-29-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1518 | return-19-29-1-fresh | en | conversational | 29 | tool_sequence | — |
| g-1519 | return-19-29-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1520 | return-19-29-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1523 | return-20-9-0-named | zh | direct | 6 | context, constraints, protected | 6 |
| g-1524 | return-20-9-0-named | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1527 | return-20-9-0-rank | zh | direct | 6 | context, constraints, protected | 6 |
| g-1528 | return-20-9-0-rank | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1530 | return-20-9-0-saved | en | conversational | 9 | decision | — |
| g-1531 | return-20-9-0-saved | zh | direct | 6 | context, constraints, protected | 6 |
| g-1532 | return-20-9-0-saved | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1535 | return-20-9-0-active | zh | direct | 6 | context, constraints, protected | 6 |
| g-1536 | return-20-9-0-active | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1539 | return-20-9-0-fresh | zh | direct | 6 | context, constraints, protected | 6 |
| g-1540 | return-20-9-0-fresh | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1543 | return-20-9-1-named | zh | direct | 6 | context, constraints, protected | 6 |
| g-1544 | return-20-9-1-named | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1547 | return-20-9-1-rank | zh | direct | 6 | context, constraints, protected | 6 |
| g-1548 | return-20-9-1-rank | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1551 | return-20-9-1-saved | zh | direct | 6 | context, constraints, protected | 6 |
| g-1552 | return-20-9-1-saved | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1555 | return-20-9-1-active | zh | direct | 6 | context, constraints, protected | 6 |
| g-1556 | return-20-9-1-active | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1559 | return-20-9-1-fresh | zh | direct | 6 | context, constraints, protected | 6 |
| g-1560 | return-20-9-1-fresh | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1563 | return-20-29-0-named | zh | direct | 6 | context, constraints, protected | 6 |
| g-1564 | return-20-29-0-named | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1567 | return-20-29-0-rank | zh | direct | 6 | context, constraints, protected | 6 |
| g-1568 | return-20-29-0-rank | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1570 | return-20-29-0-saved | en | conversational | 29 | decision | — |
| g-1571 | return-20-29-0-saved | zh | direct | 6 | context, constraints, protected | 6 |
| g-1572 | return-20-29-0-saved | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1575 | return-20-29-0-active | zh | direct | 6 | context, constraints, protected | 6 |
| g-1576 | return-20-29-0-active | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1579 | return-20-29-0-fresh | zh | direct | 6 | context, constraints, protected | 6 |
| g-1580 | return-20-29-0-fresh | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1583 | return-20-29-1-named | zh | direct | 6 | context, constraints, protected | 6 |
| g-1584 | return-20-29-1-named | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1587 | return-20-29-1-rank | zh | direct | 6 | context, constraints, protected | 6 |
| g-1588 | return-20-29-1-rank | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1591 | return-20-29-1-saved | zh | direct | 6 | context, constraints, protected | 6 |
| g-1592 | return-20-29-1-saved | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1595 | return-20-29-1-active | zh | direct | 6 | context, constraints, protected | 6 |
| g-1596 | return-20-29-1-active | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1599 | return-20-29-1-fresh | zh | direct | 6 | context, constraints, protected | 6 |
| g-1600 | return-20-29-1-fresh | zh | conversational | 6 | context, constraints, protected | 6 |
| g-1608 | return-21-9-0-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1617 | return-21-9-0-fresh | en | direct | 9 | tool_sequence, reference, context | — |
| g-1628 | return-21-9-1-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1630 | return-21-9-1-saved | en | conversational | 9 | tool_sequence, decision | — |
| g-1632 | return-21-9-1-saved | zh | conversational | 9 | tool_sequence, decision | — |
| g-1637 | return-21-9-1-fresh | en | direct | 9 | tool_sequence, reference, context | — |
| g-1648 | return-21-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-1657 | return-21-29-0-fresh | en | direct | 29 | tool_sequence, reference, context | — |
| g-1668 | return-21-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-1670 | return-21-29-1-saved | en | conversational | 29 | tool_sequence, decision | — |
| g-1672 | return-21-29-1-saved | zh | conversational | 29 | tool_sequence, decision | — |
| g-1677 | return-21-29-1-fresh | en | direct | 29 | tool_sequence, reference, context | — |
| g-1681 | return-22-9-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1682 | return-22-9-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1683 | return-22-9-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1684 | return-22-9-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1685 | return-22-9-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1686 | return-22-9-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1687 | return-22-9-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1688 | return-22-9-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1689 | return-22-9-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1690 | return-22-9-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1691 | return-22-9-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1692 | return-22-9-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1693 | return-22-9-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1694 | return-22-9-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1695 | return-22-9-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1696 | return-22-9-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1697 | return-22-9-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1698 | return-22-9-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1699 | return-22-9-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1700 | return-22-9-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1701 | return-22-9-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1702 | return-22-9-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1703 | return-22-9-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1704 | return-22-9-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1705 | return-22-9-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1706 | return-22-9-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1707 | return-22-9-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1708 | return-22-9-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1709 | return-22-9-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1710 | return-22-9-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1711 | return-22-9-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1712 | return-22-9-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1713 | return-22-9-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1714 | return-22-9-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1715 | return-22-9-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1716 | return-22-9-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1717 | return-22-9-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1718 | return-22-9-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1719 | return-22-9-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1720 | return-22-9-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1721 | return-22-29-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1722 | return-22-29-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1723 | return-22-29-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1724 | return-22-29-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1725 | return-22-29-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1726 | return-22-29-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1727 | return-22-29-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1728 | return-22-29-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1729 | return-22-29-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1730 | return-22-29-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1731 | return-22-29-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1732 | return-22-29-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1733 | return-22-29-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1734 | return-22-29-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1735 | return-22-29-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1736 | return-22-29-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1737 | return-22-29-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1738 | return-22-29-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1739 | return-22-29-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1740 | return-22-29-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1741 | return-22-29-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1742 | return-22-29-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1743 | return-22-29-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1744 | return-22-29-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1745 | return-22-29-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1746 | return-22-29-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1747 | return-22-29-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1748 | return-22-29-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1749 | return-22-29-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1750 | return-22-29-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1751 | return-22-29-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1752 | return-22-29-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1753 | return-22-29-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1754 | return-22-29-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1755 | return-22-29-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1756 | return-22-29-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1757 | return-22-29-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1758 | return-22-29-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1759 | return-22-29-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1760 | return-22-29-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1762 | return-23-9-0-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1763 | return-23-9-0-named | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1764 | return-23-9-0-named | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1766 | return-23-9-0-rank | en | conversational | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1773 | return-23-9-0-active | en | direct | 9 | context | — |
| g-1777 | return-23-9-0-fresh | en | direct | 9 | context | — |
| g-1779 | return-23-9-0-fresh | zh | direct | 9 | context | — |
| g-1786 | return-23-9-1-rank | en | conversational | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1789 | return-23-9-1-saved | en | direct | 9 | context | — |
| g-1793 | return-23-9-1-active | en | direct | 9 | context | — |
| g-1797 | return-23-9-1-fresh | en | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1799 | return-23-9-1-fresh | zh | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1800 | return-23-9-1-fresh | zh | conversational | 9 | tool_sequence, reference | — |
| g-1801 | return-23-29-0-named | en | direct | 29 | tool_sequence, reference | — |
| g-1803 | return-23-29-0-named | zh | direct | 29 | tool_sequence, reference | — |
| g-1804 | return-23-29-0-named | zh | conversational | 29 | tool_sequence, reference | — |
| g-1806 | return-23-29-0-rank | en | conversational | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1813 | return-23-29-0-active | en | direct | 29 | context | — |
| g-1817 | return-23-29-0-fresh | en | direct | 29 | context | — |
| g-1819 | return-23-29-0-fresh | zh | direct | 29 | context | — |
| g-1826 | return-23-29-1-rank | en | conversational | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1829 | return-23-29-1-saved | en | direct | 29 | context | — |
| g-1833 | return-23-29-1-active | en | direct | 29 | context | — |
| g-1837 | return-23-29-1-fresh | en | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1839 | return-23-29-1-fresh | zh | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1846 | return-24-9-0-rank | en | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-1852 | return-24-9-0-saved | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1860 | return-24-9-0-fresh | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1866 | return-24-9-1-rank | en | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-1876 | return-24-9-1-active | zh | conversational | 9 | tool_sequence, reference | — |
| g-1880 | return-24-9-1-fresh | zh | conversational | 9 | tool_sequence, decision, context | — |
| g-1886 | return-24-29-0-rank | en | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-1892 | return-24-29-0-saved | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1900 | return-24-29-0-fresh | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1901 | return-24-29-1-named | en | direct | 29 | tool_sequence, decision | — |
| g-1906 | return-24-29-1-rank | en | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-1920 | return-24-29-1-fresh | zh | conversational | 29 | tool_sequence, decision, context | — |
