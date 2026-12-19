# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 340 | g-323 | 能展示一下价格低于或等于60美元的现货七分裤吗？ | search_products | treatment=literal goal=list | ask_clarification |
| Setup | Different first tool | 220 | g-123 | 对比表里那两个，哪个比较省钱？给我选那个。 | choose_product | treatment=literal goal=price | compare_products → choose_product |
| Ending | Different follow-up tools | 77 | g-029 | How about tracking down some cufflinks for me? Use the final budget from my own earlier search on those. It's the only condition to bring back. Finally, go by rating and choose the stronger of options #1 and #3 there. | search_products → choose_product | treatment=carry_budget source=saved goal=rating | search_products → choose_product → get_product_details |
| Ending | Unexpected question about topic | 48 | g-048 | 拿第3款跟第1款比较看看，商品要从接下来这份旧搜索里选。从现在的搜索开始往前翻，第1个过往搜索连条件一起恢复。 | search_products → compare_products | treatment=recall saved_rank=unknown goal=compare | ask_clarification |
| Setup | Different price bound | 40 | g-243 | 皮带还想多看一眼，之前的搜索条件全套都用上。 | search_products | treatment=carry_filters goal=list | search_products |
| Ending | Unexpected question about compare | 26 | g-002 | Return to the list I had for bras and apply the latest version of all the filters for that search. I'll leave both casual shoes and cufflinks for another visit. After you find those, can I see the details of option #3 from that page? | search_products → get_product_details | treatment=recall target=first goal=unsure | search_products → ask_clarification |
| Ending | Unexpected question about budget | 24 | g-178 | I'm fine with waiting for mobile pouches. I'd like to start over looking at accessory gift sets. Leave out the earlier filters and use just a spending limit of $66. I can take my time over kurtis. Then compare the items that come up as #1 and #3. | search_products → compare_products | treatment=redirect target=middle goal=price | ask_clarification |
| Ending | Unexpected question about priority | 12 | g-162 | I'm fine with waiting for mobile pouches. I'm thinking again about accessory gift sets. Bring back my whole previous search using the conditions as last revised. I can take my time over kurtis. Then compare the items that come up as #1 and #3. | search_products → compare_products | treatment=recall target=middle goal=unsure | search_products → ask_clarification |
| Ending | Unexpected question about details | 8 | g-349 | My next request is to look through suspenders. I want only the price limit I had last settled on in my search history for this type. After you find those, can I see the details of option #3 from that page? | search_products → get_product_details | treatment=carry_budget source=saved goal=details | search_products → ask_clarification |
| Ending | Different price bound | 5 | g-032 | 我觉得可以开始看袖扣了。这个品类自己的搜索历史里，只沿用最近给它用的那个预算。用这次搜到的清单，再在第1件跟第3件里按评分挑分高的。 | search_products → choose_product | treatment=carry_budget goal=rating | search_products → choose_product |
| Ending | Different availability filter | 3 | g-1139 | 平角内裤给我按新搜索来做，只定50美元的价格上限，原有筛选忘掉吧。钱包我可以再等等。T恤回头得多想想。 | search_products | treatment=recall target=first goal=price | search_products → choose_product |
| Ending | Missing clarification for an unavailable search | 2 | g-184 | 手机包我可以再等等。我又在考虑配饰礼盒，帮我按最后调整的条件恢复先前那次完整的搜索。印度短衫这项不着急。再比较一下查出来的第1件与第3件。 | ask_clarification | treatment=recall target=last goal=compare | search_products → compare_products |
| Ending | Product reference | 2 | g-829 | My next request is to look through lounge shorts. I want the spending limit from my previous search for these, as last updated. No other filters please. Then compare the items that come up as #1 and #2. | search_products → compare_products | treatment=carry_budget source=saved goal=compare | search_products → compare_products |
| Ending | Different category | 2 | g-1206 | Set item #1 and item #3 side by side to compare them when you recover that earlier list. Find the 2nd entry from the top of my search history if it's sorted by most recent use. Reopen it as it was. | search_products → compare_products | treatment=recall saved_rank=previous goal=compare | search_products → compare_products |
| Ending | Unexpected question about product | 1 | g-374 | I'd like to see a few examples of suspenders next. Move the price limit from this open set of results over without any of its other filters. When that's complete, compare the entry at #2 with the one at #3. | search_products → compare_products | treatment=literal goal=compare | ask_clarification |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-002 | return-01-9-0-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-018 | return-01-9-0-fresh | en | conversational | 9 | tool_sequence, reference, context | — |
| g-029 | return-01-9-1-saved | en | direct | 9 | tool_sequence, decision | — |
| g-032 | return-01-9-1-saved | zh | conversational | 9 | context | — |
| g-038 | return-01-9-1-fresh | en | conversational | 9 | tool_sequence, reference, context | — |
| g-042 | return-01-29-0-named | en | conversational | 29 | tool_sequence, reference, context | — |
| g-048 | return-01-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-058 | return-01-29-0-fresh | en | conversational | 29 | tool_sequence, reference, context | — |
| g-068 | return-01-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-069 | return-01-29-1-saved | en | direct | 29 | tool_sequence, decision | — |
| g-072 | return-01-29-1-saved | zh | conversational | 29 | context | — |
| g-078 | return-01-29-1-fresh | en | conversational | 29 | tool_sequence, reference, context | — |
| g-086 | return-02-9-0-rank | en | conversational | 9 | tool_sequence, decision | — |
| g-106 | return-02-9-1-rank | en | conversational | 9 | tool_sequence, decision | — |
| g-123 | return-02-29-0-named | zh | direct | 10 | tool_sequence, decision | — |
| g-124 | return-02-29-0-named | zh | conversational | 10 | tool_sequence, decision | — |
| g-127 | return-02-29-0-rank | zh | direct | 10 | tool_sequence, decision | — |
| g-128 | return-02-29-0-rank | zh | conversational | 10 | tool_sequence, decision | — |
| g-131 | return-02-29-0-saved | zh | direct | 10 | tool_sequence, decision | — |
| g-132 | return-02-29-0-saved | zh | conversational | 10 | tool_sequence, decision | — |
| g-135 | return-02-29-0-active | zh | direct | 10 | tool_sequence, decision | — |
| g-136 | return-02-29-0-active | zh | conversational | 10 | tool_sequence, decision | — |
| g-139 | return-02-29-0-fresh | zh | direct | 10 | tool_sequence, decision | — |
| g-140 | return-02-29-0-fresh | zh | conversational | 10 | tool_sequence, decision | — |
| g-142 | return-02-29-1-named | en | conversational | 29 | tool_sequence, reference | — |
| g-143 | return-02-29-1-named | zh | direct | 10 | tool_sequence, decision | — |
| g-144 | return-02-29-1-named | zh | conversational | 10 | tool_sequence, decision | — |
| g-147 | return-02-29-1-rank | zh | direct | 10 | tool_sequence, decision | — |
| g-148 | return-02-29-1-rank | zh | conversational | 10 | tool_sequence, decision | — |
| g-151 | return-02-29-1-saved | zh | direct | 10 | tool_sequence, decision | — |
| g-152 | return-02-29-1-saved | zh | conversational | 10 | tool_sequence, decision | — |
| g-155 | return-02-29-1-active | zh | direct | 10 | tool_sequence, decision | — |
| g-156 | return-02-29-1-active | zh | conversational | 10 | tool_sequence, decision | — |
| g-159 | return-02-29-1-fresh | zh | direct | 10 | tool_sequence, decision | — |
| g-160 | return-02-29-1-fresh | zh | conversational | 10 | tool_sequence, decision | — |
| g-162 | return-03-9-0-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-163 | return-03-9-0-named | zh | direct | 9 | tool_sequence, reference, context | — |
| g-164 | return-03-9-0-named | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-166 | return-03-9-0-rank | en | conversational | 9 | tool_sequence, decision, context | — |
| g-168 | return-03-9-0-rank | zh | conversational | 9 | tool_sequence, decision | — |
| g-178 | return-03-9-0-fresh | en | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-180 | return-03-9-0-fresh | zh | conversational | 9 | tool_sequence, reference | — |
| g-184 | return-03-9-1-named | zh | conversational | 9 | tool_sequence, context, cards, protected | — |
| g-186 | return-03-9-1-rank | en | conversational | 9 | tool_sequence, decision, context | — |
| g-188 | return-03-9-1-rank | zh | conversational | 9 | tool_sequence, decision | — |
| g-198 | return-03-9-1-fresh | en | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-200 | return-03-9-1-fresh | zh | conversational | 9 | tool_sequence, reference | — |
| g-202 | return-03-29-0-named | en | conversational | 29 | tool_sequence, reference | — |
| g-203 | return-03-29-0-named | zh | direct | 26 | tool_sequence, decision | — |
| g-204 | return-03-29-0-named | zh | conversational | 26 | tool_sequence, decision | — |
| g-206 | return-03-29-0-rank | en | conversational | 29 | tool_sequence, decision, context | — |
| g-207 | return-03-29-0-rank | zh | direct | 26 | tool_sequence, decision | — |
| g-208 | return-03-29-0-rank | zh | conversational | 26 | tool_sequence, decision | — |
| g-211 | return-03-29-0-saved | zh | direct | 26 | tool_sequence, decision | — |
| g-212 | return-03-29-0-saved | zh | conversational | 26 | tool_sequence, decision | — |
| g-215 | return-03-29-0-active | zh | direct | 26 | tool_sequence, decision | — |
| g-216 | return-03-29-0-active | zh | conversational | 26 | tool_sequence, decision | — |
| g-218 | return-03-29-0-fresh | en | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-219 | return-03-29-0-fresh | zh | direct | 26 | tool_sequence, decision | — |
| g-220 | return-03-29-0-fresh | zh | conversational | 26 | tool_sequence, decision | — |
| g-223 | return-03-29-1-named | zh | direct | 26 | tool_sequence, decision | — |
| g-224 | return-03-29-1-named | zh | conversational | 26 | tool_sequence, decision | — |
| g-226 | return-03-29-1-rank | en | conversational | 29 | tool_sequence, decision, context | — |
| g-227 | return-03-29-1-rank | zh | direct | 26 | tool_sequence, decision | — |
| g-228 | return-03-29-1-rank | zh | conversational | 26 | tool_sequence, decision | — |
| g-231 | return-03-29-1-saved | zh | direct | 26 | tool_sequence, decision | — |
| g-232 | return-03-29-1-saved | zh | conversational | 26 | tool_sequence, decision | — |
| g-235 | return-03-29-1-active | zh | direct | 26 | tool_sequence, decision | — |
| g-236 | return-03-29-1-active | zh | conversational | 26 | tool_sequence, decision | — |
| g-238 | return-03-29-1-fresh | en | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-239 | return-03-29-1-fresh | zh | direct | 26 | tool_sequence, decision | — |
| g-240 | return-03-29-1-fresh | zh | conversational | 26 | tool_sequence, decision | — |
| g-243 | return-04-9-0-named | zh | direct | 5 | context | — |
| g-244 | return-04-9-0-named | zh | conversational | 5 | context | — |
| g-247 | return-04-9-0-rank | zh | direct | 5 | context | — |
| g-248 | return-04-9-0-rank | zh | conversational | 5 | context | — |
| g-251 | return-04-9-0-saved | zh | direct | 5 | context | — |
| g-252 | return-04-9-0-saved | zh | conversational | 5 | context | 9 |
| g-254 | return-04-9-0-active | en | conversational | 9 | tool_sequence, reference | — |
| g-255 | return-04-9-0-active | zh | direct | 5 | context | — |
| g-256 | return-04-9-0-active | zh | conversational | 5 | context | — |
| g-259 | return-04-9-0-fresh | zh | direct | 5 | context | — |
| g-260 | return-04-9-0-fresh | zh | conversational | 5 | context | — |
| g-263 | return-04-9-1-named | zh | direct | 5 | context, constraints | — |
| g-264 | return-04-9-1-named | zh | conversational | 5 | context, constraints | — |
| g-267 | return-04-9-1-rank | zh | direct | 5 | context, constraints | — |
| g-268 | return-04-9-1-rank | zh | conversational | 5 | context, constraints | — |
| g-271 | return-04-9-1-saved | zh | direct | 5 | context, constraints | — |
| g-272 | return-04-9-1-saved | zh | conversational | 5 | context, constraints | — |
| g-273 | return-04-9-1-active | en | direct | 9 | tool_sequence, reference | — |
| g-274 | return-04-9-1-active | en | conversational | 9 | tool_sequence, reference | — |
| g-275 | return-04-9-1-active | zh | direct | 5 | context, constraints | — |
| g-276 | return-04-9-1-active | zh | conversational | 5 | context, constraints | — |
| g-279 | return-04-9-1-fresh | zh | direct | 5 | context, constraints | — |
| g-280 | return-04-9-1-fresh | zh | conversational | 5 | context, constraints | — |
| g-283 | return-04-29-0-named | zh | direct | 5 | context | — |
| g-284 | return-04-29-0-named | zh | conversational | 5 | context | — |
| g-287 | return-04-29-0-rank | zh | direct | 5 | context | — |
| g-288 | return-04-29-0-rank | zh | conversational | 5 | context | — |
| g-291 | return-04-29-0-saved | zh | direct | 5 | context | — |
| g-292 | return-04-29-0-saved | zh | conversational | 5 | context | 29 |
| g-294 | return-04-29-0-active | en | conversational | 29 | tool_sequence, reference | — |
| g-295 | return-04-29-0-active | zh | direct | 5 | context | — |
| g-296 | return-04-29-0-active | zh | conversational | 5 | context | — |
| g-299 | return-04-29-0-fresh | zh | direct | 5 | context | — |
| g-300 | return-04-29-0-fresh | zh | conversational | 5 | context | — |
| g-303 | return-04-29-1-named | zh | direct | 5 | context, constraints | — |
| g-304 | return-04-29-1-named | zh | conversational | 5 | context, constraints | — |
| g-307 | return-04-29-1-rank | zh | direct | 5 | context, constraints | — |
| g-308 | return-04-29-1-rank | zh | conversational | 5 | context, constraints | — |
| g-311 | return-04-29-1-saved | zh | direct | 5 | context, constraints | — |
| g-312 | return-04-29-1-saved | zh | conversational | 5 | context, constraints | — |
| g-313 | return-04-29-1-active | en | direct | 29 | tool_sequence, reference | — |
| g-314 | return-04-29-1-active | en | conversational | 29 | tool_sequence, reference | — |
| g-315 | return-04-29-1-active | zh | direct | 5 | context, constraints | — |
| g-316 | return-04-29-1-active | zh | conversational | 5 | context, constraints | — |
| g-319 | return-04-29-1-fresh | zh | direct | 5 | context, constraints | — |
| g-320 | return-04-29-1-fresh | zh | conversational | 5 | context, constraints | — |
| g-323 | return-05-9-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-324 | return-05-9-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-327 | return-05-9-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-328 | return-05-9-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-331 | return-05-9-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-332 | return-05-9-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-335 | return-05-9-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-336 | return-05-9-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-339 | return-05-9-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-340 | return-05-9-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-343 | return-05-9-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-344 | return-05-9-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-347 | return-05-9-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-348 | return-05-9-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-349 | return-05-9-1-saved | en | direct | 9 | tool_sequence, reference, context | — |
| g-351 | return-05-9-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-352 | return-05-9-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-355 | return-05-9-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-356 | return-05-9-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-359 | return-05-9-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-360 | return-05-9-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-363 | return-05-29-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-364 | return-05-29-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-367 | return-05-29-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-368 | return-05-29-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-371 | return-05-29-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-372 | return-05-29-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-374 | return-05-29-0-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-375 | return-05-29-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-376 | return-05-29-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-379 | return-05-29-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-380 | return-05-29-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-383 | return-05-29-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-384 | return-05-29-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-387 | return-05-29-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-388 | return-05-29-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-389 | return-05-29-1-saved | en | direct | 29 | tool_sequence, reference, context | — |
| g-391 | return-05-29-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-392 | return-05-29-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-395 | return-05-29-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-396 | return-05-29-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-399 | return-05-29-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-400 | return-05-29-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-401 | return-06-9-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-402 | return-06-9-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-403 | return-06-9-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-404 | return-06-9-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-405 | return-06-9-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-406 | return-06-9-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-407 | return-06-9-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-408 | return-06-9-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-409 | return-06-9-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-410 | return-06-9-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-411 | return-06-9-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-412 | return-06-9-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-413 | return-06-9-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-414 | return-06-9-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-415 | return-06-9-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-416 | return-06-9-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-417 | return-06-9-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-418 | return-06-9-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-419 | return-06-9-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-420 | return-06-9-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-421 | return-06-9-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-422 | return-06-9-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-423 | return-06-9-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-424 | return-06-9-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-425 | return-06-9-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-426 | return-06-9-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-427 | return-06-9-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-428 | return-06-9-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-429 | return-06-9-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-430 | return-06-9-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-431 | return-06-9-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-432 | return-06-9-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-433 | return-06-9-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-434 | return-06-9-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-435 | return-06-9-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-436 | return-06-9-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-437 | return-06-9-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-438 | return-06-9-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-439 | return-06-9-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-440 | return-06-9-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-441 | return-06-29-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-442 | return-06-29-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-443 | return-06-29-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-444 | return-06-29-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-445 | return-06-29-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-446 | return-06-29-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-447 | return-06-29-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-448 | return-06-29-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-449 | return-06-29-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-450 | return-06-29-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-451 | return-06-29-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-452 | return-06-29-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-453 | return-06-29-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-454 | return-06-29-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-455 | return-06-29-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-456 | return-06-29-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-457 | return-06-29-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-458 | return-06-29-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-459 | return-06-29-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-460 | return-06-29-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-461 | return-06-29-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-462 | return-06-29-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-463 | return-06-29-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-464 | return-06-29-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-465 | return-06-29-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-466 | return-06-29-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-467 | return-06-29-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-468 | return-06-29-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-469 | return-06-29-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-470 | return-06-29-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-471 | return-06-29-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-472 | return-06-29-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-473 | return-06-29-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-474 | return-06-29-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-475 | return-06-29-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-476 | return-06-29-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-477 | return-06-29-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-478 | return-06-29-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-479 | return-06-29-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-480 | return-06-29-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-482 | return-07-9-0-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-486 | return-07-9-0-rank | en | conversational | 9 | tool_sequence, decision | — |
| g-493 | return-07-9-0-active | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-506 | return-07-9-1-rank | en | conversational | 9 | tool_sequence, decision | — |
| g-522 | return-07-29-0-named | en | conversational | 29 | tool_sequence, reference | — |
| g-526 | return-07-29-0-rank | en | conversational | 29 | tool_sequence, decision | — |
| g-528 | return-07-29-0-rank | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-546 | return-07-29-1-rank | en | conversational | 29 | tool_sequence, decision | — |
| g-548 | return-07-29-1-rank | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-569 | return-08-9-0-saved | en | direct | 9 | tool_sequence, reference, context | — |
| g-581 | return-08-9-1-named | en | direct | 9 | tool_sequence, decision | — |
| g-582 | return-08-9-1-named | en | conversational | 9 | tool_sequence, decision | — |
| g-593 | return-08-9-1-active | en | direct | 9 | tool_sequence, reference | — |
| g-596 | return-08-9-1-active | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-603 | return-08-29-0-named | zh | direct | 14 | tool_sequence, decision | — |
| g-604 | return-08-29-0-named | zh | conversational | 14 | tool_sequence, decision | — |
| g-607 | return-08-29-0-rank | zh | direct | 14 | tool_sequence, decision | — |
| g-608 | return-08-29-0-rank | zh | conversational | 14 | tool_sequence, decision | — |
| g-609 | return-08-29-0-saved | en | direct | 29 | tool_sequence, reference, context | — |
| g-611 | return-08-29-0-saved | zh | direct | 14 | tool_sequence, decision | — |
| g-612 | return-08-29-0-saved | zh | conversational | 14 | tool_sequence, decision | — |
| g-615 | return-08-29-0-active | zh | direct | 14 | tool_sequence, decision | — |
| g-616 | return-08-29-0-active | zh | conversational | 14 | tool_sequence, decision | — |
| g-619 | return-08-29-0-fresh | zh | direct | 14 | tool_sequence, decision | — |
| g-620 | return-08-29-0-fresh | zh | conversational | 14 | tool_sequence, decision | — |
| g-621 | return-08-29-1-named | en | direct | 29 | tool_sequence, decision | — |
| g-622 | return-08-29-1-named | en | conversational | 29 | tool_sequence, decision | — |
| g-623 | return-08-29-1-named | zh | direct | 14 | tool_sequence, decision | — |
| g-624 | return-08-29-1-named | zh | conversational | 14 | tool_sequence, decision | — |
| g-627 | return-08-29-1-rank | zh | direct | 14 | tool_sequence, decision | — |
| g-628 | return-08-29-1-rank | zh | conversational | 14 | tool_sequence, decision | — |
| g-631 | return-08-29-1-saved | zh | direct | 14 | tool_sequence, decision | — |
| g-632 | return-08-29-1-saved | zh | conversational | 14 | tool_sequence, decision | — |
| g-635 | return-08-29-1-active | zh | direct | 14 | tool_sequence, decision | — |
| g-636 | return-08-29-1-active | zh | conversational | 14 | tool_sequence, decision | — |
| g-639 | return-08-29-1-fresh | zh | direct | 14 | tool_sequence, decision | — |
| g-640 | return-08-29-1-fresh | zh | conversational | 14 | tool_sequence, decision | — |
| g-645 | return-09-9-0-rank | en | direct | 9 | tool_sequence, context, cards, constraints | — |
| g-647 | return-09-9-0-rank | zh | direct | 9 | tool_sequence, context, cards, constraints | — |
| g-655 | return-09-9-0-active | zh | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-658 | return-09-9-0-fresh | en | conversational | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-665 | return-09-9-1-rank | en | direct | 9 | tool_sequence, context, cards, constraints | — |
| g-667 | return-09-9-1-rank | zh | direct | 9 | tool_sequence, context, cards, constraints | — |
| g-678 | return-09-9-1-fresh | en | conversational | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-683 | return-09-29-0-named | zh | direct | 23 | tool_sequence, decision | — |
| g-684 | return-09-29-0-named | zh | conversational | 23 | tool_sequence, decision | — |
| g-685 | return-09-29-0-rank | en | direct | 29 | tool_sequence, context, cards, constraints | — |
| g-687 | return-09-29-0-rank | zh | direct | 23 | tool_sequence, decision | — |
| g-688 | return-09-29-0-rank | zh | conversational | 23 | tool_sequence, decision | — |
| g-691 | return-09-29-0-saved | zh | direct | 23 | tool_sequence, decision | — |
| g-692 | return-09-29-0-saved | zh | conversational | 23 | tool_sequence, decision | — |
| g-695 | return-09-29-0-active | zh | direct | 23 | tool_sequence, decision | — |
| g-696 | return-09-29-0-active | zh | conversational | 23 | tool_sequence, decision | — |
| g-698 | return-09-29-0-fresh | en | conversational | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-699 | return-09-29-0-fresh | zh | direct | 23 | tool_sequence, decision | — |
| g-700 | return-09-29-0-fresh | zh | conversational | 23 | tool_sequence, decision | — |
| g-703 | return-09-29-1-named | zh | direct | 23 | tool_sequence, decision | — |
| g-704 | return-09-29-1-named | zh | conversational | 23 | tool_sequence, decision | — |
| g-705 | return-09-29-1-rank | en | direct | 29 | tool_sequence, context, cards, constraints | — |
| g-707 | return-09-29-1-rank | zh | direct | 23 | tool_sequence, decision | — |
| g-708 | return-09-29-1-rank | zh | conversational | 23 | tool_sequence, decision | — |
| g-711 | return-09-29-1-saved | zh | direct | 23 | tool_sequence, decision | — |
| g-712 | return-09-29-1-saved | zh | conversational | 23 | tool_sequence, decision | — |
| g-715 | return-09-29-1-active | zh | direct | 23 | tool_sequence, decision | — |
| g-716 | return-09-29-1-active | zh | conversational | 23 | tool_sequence, decision | — |
| g-718 | return-09-29-1-fresh | en | conversational | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-719 | return-09-29-1-fresh | zh | direct | 23 | tool_sequence, decision | — |
| g-720 | return-09-29-1-fresh | zh | conversational | 23 | tool_sequence, decision | — |
| g-721 | return-10-9-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-722 | return-10-9-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-723 | return-10-9-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-724 | return-10-9-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-725 | return-10-9-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-726 | return-10-9-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-727 | return-10-9-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-728 | return-10-9-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-729 | return-10-9-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-730 | return-10-9-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-731 | return-10-9-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-732 | return-10-9-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-733 | return-10-9-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-734 | return-10-9-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-735 | return-10-9-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-736 | return-10-9-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-737 | return-10-9-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-738 | return-10-9-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-739 | return-10-9-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-740 | return-10-9-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-741 | return-10-9-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-742 | return-10-9-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-743 | return-10-9-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-744 | return-10-9-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | 9 |
| g-745 | return-10-9-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-746 | return-10-9-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-747 | return-10-9-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-748 | return-10-9-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-749 | return-10-9-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-750 | return-10-9-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-751 | return-10-9-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-752 | return-10-9-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-753 | return-10-9-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-754 | return-10-9-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-755 | return-10-9-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-756 | return-10-9-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-757 | return-10-9-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-758 | return-10-9-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-759 | return-10-9-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-760 | return-10-9-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-761 | return-10-29-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-762 | return-10-29-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-763 | return-10-29-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-764 | return-10-29-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-765 | return-10-29-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-766 | return-10-29-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-767 | return-10-29-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-768 | return-10-29-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-769 | return-10-29-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-770 | return-10-29-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-771 | return-10-29-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-772 | return-10-29-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-773 | return-10-29-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-774 | return-10-29-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-775 | return-10-29-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-776 | return-10-29-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-777 | return-10-29-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-778 | return-10-29-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-779 | return-10-29-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-780 | return-10-29-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-781 | return-10-29-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-782 | return-10-29-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-783 | return-10-29-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-784 | return-10-29-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | 29 |
| g-785 | return-10-29-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-786 | return-10-29-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-787 | return-10-29-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-788 | return-10-29-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-789 | return-10-29-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-790 | return-10-29-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-791 | return-10-29-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-792 | return-10-29-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-793 | return-10-29-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-794 | return-10-29-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-795 | return-10-29-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-796 | return-10-29-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-797 | return-10-29-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-798 | return-10-29-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-799 | return-10-29-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-800 | return-10-29-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-804 | return-11-9-0-named | zh | conversational | 9 | tool_sequence, context | — |
| g-806 | return-11-9-0-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-808 | return-11-9-0-rank | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-817 | return-11-9-0-fresh | en | direct | 9 | tool_sequence | — |
| g-826 | return-11-9-1-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-828 | return-11-9-1-rank | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-829 | return-11-9-1-saved | en | direct | 9 | reference | — |
| g-837 | return-11-9-1-fresh | en | direct | 9 | tool_sequence | — |
| g-844 | return-11-29-0-named | zh | conversational | 29 | tool_sequence | — |
| g-846 | return-11-29-0-rank | en | conversational | 29 | tool_sequence, reference, context, constraints | — |
| g-857 | return-11-29-0-fresh | en | direct | 29 | tool_sequence | — |
| g-866 | return-11-29-1-rank | en | conversational | 29 | tool_sequence, reference, context, constraints | — |
| g-869 | return-11-29-1-saved | en | direct | 29 | reference | — |
| g-877 | return-11-29-1-fresh | en | direct | 29 | tool_sequence | — |
| g-883 | return-12-9-0-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-884 | return-12-9-0-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-887 | return-12-9-0-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-888 | return-12-9-0-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-890 | return-12-9-0-saved | en | conversational | 9 | tool_sequence, decision | — |
| g-891 | return-12-9-0-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-892 | return-12-9-0-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-895 | return-12-9-0-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-896 | return-12-9-0-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-899 | return-12-9-0-fresh | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-900 | return-12-9-0-fresh | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-903 | return-12-9-1-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-904 | return-12-9-1-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-907 | return-12-9-1-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-908 | return-12-9-1-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-911 | return-12-9-1-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-912 | return-12-9-1-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-913 | return-12-9-1-active | en | direct | 9 | context, protected | — |
| g-914 | return-12-9-1-active | en | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-915 | return-12-9-1-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-916 | return-12-9-1-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-919 | return-12-9-1-fresh | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-920 | return-12-9-1-fresh | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-923 | return-12-29-0-named | zh | direct | 13 | tool_sequence, decision | — |
| g-924 | return-12-29-0-named | zh | conversational | 13 | tool_sequence, decision | — |
| g-927 | return-12-29-0-rank | zh | direct | 13 | tool_sequence, decision | — |
| g-928 | return-12-29-0-rank | zh | conversational | 13 | tool_sequence, decision | — |
| g-931 | return-12-29-0-saved | zh | direct | 13 | tool_sequence, decision | — |
| g-932 | return-12-29-0-saved | zh | conversational | 13 | tool_sequence, decision | — |
| g-935 | return-12-29-0-active | zh | direct | 13 | tool_sequence, decision | — |
| g-936 | return-12-29-0-active | zh | conversational | 13 | tool_sequence, decision | — |
| g-939 | return-12-29-0-fresh | zh | direct | 13 | tool_sequence, decision | — |
| g-940 | return-12-29-0-fresh | zh | conversational | 13 | tool_sequence, decision | — |
| g-941 | return-12-29-1-named | en | direct | 29 | tool_sequence, reference, context | — |
| g-943 | return-12-29-1-named | zh | direct | 13 | tool_sequence, decision | — |
| g-944 | return-12-29-1-named | zh | conversational | 13 | tool_sequence, decision | — |
| g-947 | return-12-29-1-rank | zh | direct | 13 | tool_sequence, decision | — |
| g-948 | return-12-29-1-rank | zh | conversational | 13 | tool_sequence, decision | — |
| g-951 | return-12-29-1-saved | zh | direct | 13 | tool_sequence, decision | — |
| g-952 | return-12-29-1-saved | zh | conversational | 13 | tool_sequence, decision | — |
| g-953 | return-12-29-1-active | en | direct | 29 | context, protected | — |
| g-954 | return-12-29-1-active | en | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-955 | return-12-29-1-active | zh | direct | 13 | tool_sequence, decision | — |
| g-956 | return-12-29-1-active | zh | conversational | 13 | tool_sequence, decision | — |
| g-959 | return-12-29-1-fresh | zh | direct | 13 | tool_sequence, decision | — |
| g-960 | return-12-29-1-fresh | zh | conversational | 13 | tool_sequence, decision | — |
| g-961 | return-13-9-0-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-962 | return-13-9-0-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-965 | return-13-9-0-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-966 | return-13-9-0-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-968 | return-13-9-0-rank | zh | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-969 | return-13-9-0-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-970 | return-13-9-0-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-973 | return-13-9-0-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-974 | return-13-9-0-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-977 | return-13-9-0-fresh | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-978 | return-13-9-0-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-979 | return-13-9-0-fresh | zh | direct | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-981 | return-13-9-1-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-982 | return-13-9-1-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-985 | return-13-9-1-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-986 | return-13-9-1-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-988 | return-13-9-1-rank | zh | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-989 | return-13-9-1-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-990 | return-13-9-1-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-993 | return-13-9-1-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-994 | return-13-9-1-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-997 | return-13-9-1-fresh | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-998 | return-13-9-1-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-999 | return-13-9-1-fresh | zh | direct | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1001 | return-13-29-0-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 11, 13, 14 |
| g-1002 | return-13-29-0-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 11, 13, 14 |
| g-1005 | return-13-29-0-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 11, 13, 14 |
| g-1006 | return-13-29-0-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 11, 13, 14 |
| g-1008 | return-13-29-0-rank | zh | conversational | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-1009 | return-13-29-0-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 11, 13, 14 |
| g-1010 | return-13-29-0-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 11, 13, 14 |
| g-1013 | return-13-29-0-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 11, 13, 14 |
| g-1014 | return-13-29-0-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 11, 13, 14 |
| g-1017 | return-13-29-0-fresh | en | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 11, 13, 14 |
| g-1018 | return-13-29-0-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 11, 13, 14 |
| g-1019 | return-13-29-0-fresh | zh | direct | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1021 | return-13-29-1-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1022 | return-13-29-1-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1025 | return-13-29-1-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1026 | return-13-29-1-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1028 | return-13-29-1-rank | zh | conversational | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-1029 | return-13-29-1-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1030 | return-13-29-1-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1033 | return-13-29-1-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1034 | return-13-29-1-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1037 | return-13-29-1-fresh | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1038 | return-13-29-1-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1039 | return-13-29-1-fresh | zh | direct | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1047 | return-14-9-0-rank | zh | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1049 | return-14-9-0-saved | en | direct | 9 | tool_sequence, reference, context | — |
| g-1050 | return-14-9-0-saved | en | conversational | 9 | tool_sequence, reference | — |
| g-1057 | return-14-9-0-fresh | en | direct | 9 | tool_sequence | — |
| g-1058 | return-14-9-0-fresh | en | conversational | 9 | tool_sequence | — |
| g-1059 | return-14-9-0-fresh | zh | direct | 9 | tool_sequence | — |
| g-1060 | return-14-9-0-fresh | zh | conversational | 9 | tool_sequence | — |
| g-1062 | return-14-9-1-named | en | conversational | 9 | tool_sequence, context | — |
| g-1063 | return-14-9-1-named | zh | direct | 9 | tool_sequence, context | — |
| g-1067 | return-14-9-1-rank | zh | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1077 | return-14-9-1-fresh | en | direct | 9 | tool_sequence | — |
| g-1078 | return-14-9-1-fresh | en | conversational | 9 | tool_sequence | — |
| g-1079 | return-14-9-1-fresh | zh | direct | 9 | tool_sequence | — |
| g-1083 | return-14-29-0-named | zh | direct | 10 | tool_sequence, decision | — |
| g-1084 | return-14-29-0-named | zh | conversational | 10 | tool_sequence, decision | — |
| g-1087 | return-14-29-0-rank | zh | direct | 10 | tool_sequence, decision | — |
| g-1088 | return-14-29-0-rank | zh | conversational | 10 | tool_sequence, decision | — |
| g-1089 | return-14-29-0-saved | en | direct | 29 | tool_sequence, reference, context | — |
| g-1090 | return-14-29-0-saved | en | conversational | 29 | tool_sequence, reference | — |
| g-1091 | return-14-29-0-saved | zh | direct | 10 | tool_sequence, decision | — |
| g-1092 | return-14-29-0-saved | zh | conversational | 10 | tool_sequence, decision | — |
| g-1095 | return-14-29-0-active | zh | direct | 10 | tool_sequence, decision | — |
| g-1096 | return-14-29-0-active | zh | conversational | 10 | tool_sequence, decision | — |
| g-1097 | return-14-29-0-fresh | en | direct | 29 | tool_sequence | — |
| g-1098 | return-14-29-0-fresh | en | conversational | 29 | tool_sequence | — |
| g-1099 | return-14-29-0-fresh | zh | direct | 10 | tool_sequence, decision | — |
| g-1100 | return-14-29-0-fresh | zh | conversational | 10 | tool_sequence, decision | — |
| g-1102 | return-14-29-1-named | en | conversational | 29 | tool_sequence | — |
| g-1103 | return-14-29-1-named | zh | direct | 10 | tool_sequence, decision | — |
| g-1104 | return-14-29-1-named | zh | conversational | 10 | tool_sequence, decision | — |
| g-1107 | return-14-29-1-rank | zh | direct | 10 | tool_sequence, decision | — |
| g-1108 | return-14-29-1-rank | zh | conversational | 10 | tool_sequence, decision | — |
| g-1111 | return-14-29-1-saved | zh | direct | 10 | tool_sequence, decision | — |
| g-1112 | return-14-29-1-saved | zh | conversational | 10 | tool_sequence, decision | — |
| g-1115 | return-14-29-1-active | zh | direct | 10 | tool_sequence, decision | — |
| g-1116 | return-14-29-1-active | zh | conversational | 10 | tool_sequence, decision | — |
| g-1117 | return-14-29-1-fresh | en | direct | 29 | tool_sequence | — |
| g-1118 | return-14-29-1-fresh | en | conversational | 29 | tool_sequence | — |
| g-1119 | return-14-29-1-fresh | zh | direct | 10 | tool_sequence, decision | — |
| g-1120 | return-14-29-1-fresh | zh | conversational | 10 | tool_sequence, decision | — |
| g-1121 | return-15-9-0-named | en | direct | 9 | tool_sequence, context | — |
| g-1124 | return-15-9-0-named | zh | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-1136 | return-15-9-0-active | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1138 | return-15-9-0-fresh | en | conversational | 9 | tool_sequence | — |
| g-1139 | return-15-9-0-fresh | zh | direct | 9 | tool_sequence, context | — |
| g-1150 | return-15-9-1-saved | en | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1156 | return-15-9-1-active | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1158 | return-15-9-1-fresh | en | conversational | 9 | tool_sequence | — |
| g-1159 | return-15-9-1-fresh | zh | direct | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-1161 | return-15-29-0-named | en | direct | 29 | tool_sequence | — |
| g-1163 | return-15-29-0-named | zh | direct | 26 | tool_sequence, decision | — |
| g-1164 | return-15-29-0-named | zh | conversational | 26 | tool_sequence, decision | — |
| g-1167 | return-15-29-0-rank | zh | direct | 26 | tool_sequence, decision | — |
| g-1168 | return-15-29-0-rank | zh | conversational | 26 | tool_sequence, decision | — |
| g-1171 | return-15-29-0-saved | zh | direct | 26 | tool_sequence, decision | — |
| g-1172 | return-15-29-0-saved | zh | conversational | 26 | tool_sequence, decision | — |
| g-1175 | return-15-29-0-active | zh | direct | 26 | tool_sequence, decision | — |
| g-1176 | return-15-29-0-active | zh | conversational | 26 | tool_sequence, decision | — |
| g-1178 | return-15-29-0-fresh | en | conversational | 29 | tool_sequence | — |
| g-1179 | return-15-29-0-fresh | zh | direct | 26 | tool_sequence, decision | — |
| g-1180 | return-15-29-0-fresh | zh | conversational | 26 | tool_sequence, decision | — |
| g-1183 | return-15-29-1-named | zh | direct | 26 | tool_sequence, decision | — |
| g-1184 | return-15-29-1-named | zh | conversational | 26 | tool_sequence, decision | — |
| g-1187 | return-15-29-1-rank | zh | direct | 26 | tool_sequence, decision | — |
| g-1188 | return-15-29-1-rank | zh | conversational | 26 | tool_sequence, decision | — |
| g-1190 | return-15-29-1-saved | en | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1191 | return-15-29-1-saved | zh | direct | 26 | tool_sequence, decision | — |
| g-1192 | return-15-29-1-saved | zh | conversational | 26 | tool_sequence, decision | — |
| g-1195 | return-15-29-1-active | zh | direct | 26 | tool_sequence, decision | — |
| g-1196 | return-15-29-1-active | zh | conversational | 26 | tool_sequence, decision | — |
| g-1198 | return-15-29-1-fresh | en | conversational | 29 | tool_sequence | — |
| g-1199 | return-15-29-1-fresh | zh | direct | 26 | tool_sequence, decision | — |
| g-1200 | return-15-29-1-fresh | zh | conversational | 26 | tool_sequence, decision | — |
| g-1206 | return-16-9-0-rank | en | conversational | 9 | reference, context, constraints | — |
| g-1208 | return-16-9-0-rank | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1212 | return-16-9-0-saved | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1218 | return-16-9-0-fresh | en | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1226 | return-16-9-1-rank | en | conversational | 9 | reference, context, constraints | — |
| g-1228 | return-16-9-1-rank | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1238 | return-16-9-1-fresh | en | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1245 | return-16-29-0-rank | en | direct | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1248 | return-16-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1252 | return-16-29-0-saved | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1258 | return-16-29-0-fresh | en | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1261 | return-16-29-1-named | en | direct | 29 | tool_sequence, reference, context | — |
| g-1263 | return-16-29-1-named | zh | direct | 29 | tool_sequence, reference, context | — |
| g-1265 | return-16-29-1-rank | en | direct | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1268 | return-16-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1278 | return-16-29-1-fresh | en | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1283 | return-17-9-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1284 | return-17-9-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1286 | return-17-9-0-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1287 | return-17-9-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1288 | return-17-9-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1291 | return-17-9-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1292 | return-17-9-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1295 | return-17-9-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1296 | return-17-9-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1299 | return-17-9-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1300 | return-17-9-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1303 | return-17-9-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1304 | return-17-9-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1306 | return-17-9-1-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1307 | return-17-9-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1308 | return-17-9-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1309 | return-17-9-1-saved | en | direct | 9 | tool_sequence, decision, context | — |
| g-1311 | return-17-9-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1312 | return-17-9-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1315 | return-17-9-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1316 | return-17-9-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1319 | return-17-9-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1320 | return-17-9-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1323 | return-17-29-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1324 | return-17-29-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1326 | return-17-29-0-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-1327 | return-17-29-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1328 | return-17-29-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1331 | return-17-29-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1332 | return-17-29-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1335 | return-17-29-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1336 | return-17-29-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1339 | return-17-29-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1340 | return-17-29-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1343 | return-17-29-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1344 | return-17-29-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1346 | return-17-29-1-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-1347 | return-17-29-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1348 | return-17-29-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1349 | return-17-29-1-saved | en | direct | 29 | tool_sequence, decision, context | — |
| g-1351 | return-17-29-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1352 | return-17-29-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1355 | return-17-29-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1356 | return-17-29-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1359 | return-17-29-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1360 | return-17-29-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1365 | return-18-9-0-rank | en | direct | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1366 | return-18-9-0-rank | en | conversational | 9 | tool_sequence, decision | — |
| g-1368 | return-18-9-0-rank | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1381 | return-18-9-1-named | en | direct | 9 | tool_sequence, reference, context | — |
| g-1382 | return-18-9-1-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1385 | return-18-9-1-rank | en | direct | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1386 | return-18-9-1-rank | en | conversational | 9 | tool_sequence, decision | — |
| g-1388 | return-18-9-1-rank | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1397 | return-18-9-1-fresh | en | direct | 9 | tool_sequence, reference | — |
| g-1403 | return-18-29-0-named | zh | direct | 8 | tool_sequence, decision | — |
| g-1404 | return-18-29-0-named | zh | conversational | 8 | tool_sequence, decision | — |
| g-1405 | return-18-29-0-rank | en | direct | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1406 | return-18-29-0-rank | en | conversational | 29 | tool_sequence, decision | — |
| g-1407 | return-18-29-0-rank | zh | direct | 8 | tool_sequence, decision | — |
| g-1408 | return-18-29-0-rank | zh | conversational | 8 | tool_sequence, decision | — |
| g-1411 | return-18-29-0-saved | zh | direct | 8 | tool_sequence, decision | — |
| g-1412 | return-18-29-0-saved | zh | conversational | 8 | tool_sequence, decision | — |
| g-1415 | return-18-29-0-active | zh | direct | 8 | tool_sequence, decision | — |
| g-1416 | return-18-29-0-active | zh | conversational | 8 | tool_sequence, decision | — |
| g-1419 | return-18-29-0-fresh | zh | direct | 8 | tool_sequence, decision | — |
| g-1420 | return-18-29-0-fresh | zh | conversational | 8 | tool_sequence, decision | — |
| g-1421 | return-18-29-1-named | en | direct | 29 | tool_sequence, reference | — |
| g-1422 | return-18-29-1-named | en | conversational | 29 | tool_sequence, reference | — |
| g-1423 | return-18-29-1-named | zh | direct | 8 | tool_sequence, decision | — |
| g-1424 | return-18-29-1-named | zh | conversational | 8 | tool_sequence, decision | — |
| g-1425 | return-18-29-1-rank | en | direct | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1426 | return-18-29-1-rank | en | conversational | 29 | tool_sequence, decision | — |
| g-1427 | return-18-29-1-rank | zh | direct | 8 | tool_sequence, decision | — |
| g-1428 | return-18-29-1-rank | zh | conversational | 8 | tool_sequence, decision | — |
| g-1431 | return-18-29-1-saved | zh | direct | 8 | tool_sequence, decision | — |
| g-1432 | return-18-29-1-saved | zh | conversational | 8 | tool_sequence, decision | — |
| g-1435 | return-18-29-1-active | zh | direct | 8 | tool_sequence, decision | — |
| g-1436 | return-18-29-1-active | zh | conversational | 8 | tool_sequence, decision | — |
| g-1439 | return-18-29-1-fresh | zh | direct | 8 | tool_sequence, decision | — |
| g-1440 | return-18-29-1-fresh | zh | conversational | 8 | tool_sequence, decision | — |
| g-1443 | return-19-9-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1444 | return-19-9-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1447 | return-19-9-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1448 | return-19-9-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1451 | return-19-9-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1452 | return-19-9-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1455 | return-19-9-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1456 | return-19-9-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1458 | return-19-9-0-fresh | en | conversational | 9 | tool_sequence | — |
| g-1459 | return-19-9-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1460 | return-19-9-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1463 | return-19-9-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1464 | return-19-9-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1467 | return-19-9-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1468 | return-19-9-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1471 | return-19-9-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1472 | return-19-9-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 9 |
| g-1475 | return-19-9-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1476 | return-19-9-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1478 | return-19-9-1-fresh | en | conversational | 9 | tool_sequence | — |
| g-1479 | return-19-9-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1480 | return-19-9-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1483 | return-19-29-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1484 | return-19-29-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1486 | return-19-29-0-rank | en | conversational | 29 | tool_sequence, reference | — |
| g-1487 | return-19-29-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1488 | return-19-29-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1491 | return-19-29-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1492 | return-19-29-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1495 | return-19-29-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1496 | return-19-29-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1497 | return-19-29-0-fresh | en | direct | 29 | tool_sequence | — |
| g-1498 | return-19-29-0-fresh | en | conversational | 29 | tool_sequence | — |
| g-1499 | return-19-29-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1500 | return-19-29-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1503 | return-19-29-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1504 | return-19-29-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1506 | return-19-29-1-rank | en | conversational | 29 | tool_sequence, reference | — |
| g-1507 | return-19-29-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1508 | return-19-29-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1511 | return-19-29-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1512 | return-19-29-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 29 |
| g-1515 | return-19-29-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1516 | return-19-29-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1517 | return-19-29-1-fresh | en | direct | 29 | tool_sequence | — |
| g-1518 | return-19-29-1-fresh | en | conversational | 29 | tool_sequence | — |
| g-1519 | return-19-29-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1520 | return-19-29-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1529 | return-20-9-0-saved | en | direct | 9 | tool_sequence, decision, context | — |
| g-1538 | return-20-9-0-fresh | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1563 | return-20-29-0-named | zh | direct | 14 | tool_sequence, decision | — |
| g-1564 | return-20-29-0-named | zh | conversational | 14 | tool_sequence, decision | — |
| g-1567 | return-20-29-0-rank | zh | direct | 14 | tool_sequence, decision | — |
| g-1568 | return-20-29-0-rank | zh | conversational | 14 | tool_sequence, decision | — |
| g-1569 | return-20-29-0-saved | en | direct | 29 | tool_sequence, decision, context | — |
| g-1571 | return-20-29-0-saved | zh | direct | 14 | tool_sequence, decision | — |
| g-1572 | return-20-29-0-saved | zh | conversational | 14 | tool_sequence, decision | — |
| g-1575 | return-20-29-0-active | zh | direct | 14 | tool_sequence, decision | — |
| g-1576 | return-20-29-0-active | zh | conversational | 14 | tool_sequence, decision | — |
| g-1579 | return-20-29-0-fresh | zh | direct | 14 | tool_sequence, decision | — |
| g-1580 | return-20-29-0-fresh | zh | conversational | 14 | tool_sequence, decision | — |
| g-1582 | return-20-29-1-named | en | conversational | 29 | tool_sequence, reference, context | — |
| g-1583 | return-20-29-1-named | zh | direct | 14 | tool_sequence, decision | — |
| g-1584 | return-20-29-1-named | zh | conversational | 14 | tool_sequence, decision | — |
| g-1587 | return-20-29-1-rank | zh | direct | 14 | tool_sequence, decision | — |
| g-1588 | return-20-29-1-rank | zh | conversational | 14 | tool_sequence, decision | — |
| g-1591 | return-20-29-1-saved | zh | direct | 14 | tool_sequence, decision | — |
| g-1592 | return-20-29-1-saved | zh | conversational | 14 | tool_sequence, decision | — |
| g-1595 | return-20-29-1-active | zh | direct | 14 | tool_sequence, decision | — |
| g-1596 | return-20-29-1-active | zh | conversational | 14 | tool_sequence, decision | — |
| g-1599 | return-20-29-1-fresh | zh | direct | 14 | tool_sequence, decision | — |
| g-1600 | return-20-29-1-fresh | zh | conversational | 14 | tool_sequence, decision | — |
| g-1612 | return-21-9-0-saved | zh | conversational | 9 | context | — |
| g-1641 | return-21-29-0-named | en | direct | 29 | tool_sequence, reference, context | — |
| g-1643 | return-21-29-0-named | zh | direct | 23 | tool_sequence, decision | — |
| g-1644 | return-21-29-0-named | zh | conversational | 23 | tool_sequence, decision | — |
| g-1647 | return-21-29-0-rank | zh | direct | 23 | tool_sequence, decision | — |
| g-1648 | return-21-29-0-rank | zh | conversational | 23 | tool_sequence, decision | — |
| g-1651 | return-21-29-0-saved | zh | direct | 23 | tool_sequence, decision | — |
| g-1652 | return-21-29-0-saved | zh | conversational | 23 | tool_sequence, decision | — |
| g-1655 | return-21-29-0-active | zh | direct | 23 | tool_sequence, decision | — |
| g-1656 | return-21-29-0-active | zh | conversational | 23 | tool_sequence, decision | — |
| g-1659 | return-21-29-0-fresh | zh | direct | 23 | tool_sequence, decision | — |
| g-1660 | return-21-29-0-fresh | zh | conversational | 23 | tool_sequence, decision | — |
| g-1663 | return-21-29-1-named | zh | direct | 23 | tool_sequence, decision | — |
| g-1664 | return-21-29-1-named | zh | conversational | 23 | tool_sequence, decision | — |
| g-1667 | return-21-29-1-rank | zh | direct | 23 | tool_sequence, decision | — |
| g-1668 | return-21-29-1-rank | zh | conversational | 23 | tool_sequence, decision | — |
| g-1671 | return-21-29-1-saved | zh | direct | 23 | tool_sequence, decision | — |
| g-1672 | return-21-29-1-saved | zh | conversational | 23 | tool_sequence, decision | — |
| g-1675 | return-21-29-1-active | zh | direct | 23 | tool_sequence, decision | — |
| g-1676 | return-21-29-1-active | zh | conversational | 23 | tool_sequence, decision | — |
| g-1679 | return-21-29-1-fresh | zh | direct | 23 | tool_sequence, decision | — |
| g-1680 | return-21-29-1-fresh | zh | conversational | 23 | tool_sequence, decision | — |
| g-1688 | return-22-9-0-rank | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1697 | return-22-9-0-fresh | en | direct | 9 | tool_sequence, reference | — |
| g-1698 | return-22-9-0-fresh | en | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1701 | return-22-9-1-named | en | direct | 9 | tool_sequence, reference, context | — |
| g-1702 | return-22-9-1-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-1703 | return-22-9-1-named | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1708 | return-22-9-1-rank | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1714 | return-22-9-1-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1717 | return-22-9-1-fresh | en | direct | 9 | tool_sequence, reference | — |
| g-1718 | return-22-9-1-fresh | en | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1728 | return-22-29-0-rank | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1738 | return-22-29-0-fresh | en | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1741 | return-22-29-1-named | en | direct | 29 | tool_sequence, reference | — |
| g-1742 | return-22-29-1-named | en | conversational | 29 | tool_sequence, reference | — |
| g-1743 | return-22-29-1-named | zh | direct | 29 | tool_sequence, reference | — |
| g-1748 | return-22-29-1-rank | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1753 | return-22-29-1-active | en | direct | 29 | context, protected | — |
| g-1754 | return-22-29-1-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1758 | return-22-29-1-fresh | en | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1780 | return-23-9-0-fresh | zh | conversational | 9 | context | — |
| g-1805 | return-23-29-0-rank | en | direct | 29 | tool_sequence, decision | — |
| g-1813 | return-23-29-0-active | en | direct | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1820 | return-23-29-0-fresh | zh | conversational | 29 | context | — |
| g-1825 | return-23-29-1-rank | en | direct | 29 | tool_sequence, decision | — |
| g-1840 | return-23-29-1-fresh | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1853 | return-24-9-0-active | en | direct | 9 | tool_sequence, reference | — |
| g-1864 | return-24-9-1-named | zh | conversational | 9 | tool_sequence, decision | — |
| g-1873 | return-24-9-1-active | en | direct | 9 | tool_sequence, reference | — |
| g-1883 | return-24-29-0-named | zh | direct | 13 | tool_sequence, decision | — |
| g-1884 | return-24-29-0-named | zh | conversational | 13 | tool_sequence, decision | — |
| g-1887 | return-24-29-0-rank | zh | direct | 13 | tool_sequence, decision | — |
| g-1888 | return-24-29-0-rank | zh | conversational | 13 | tool_sequence, decision | — |
| g-1891 | return-24-29-0-saved | zh | direct | 13 | tool_sequence, decision | — |
| g-1892 | return-24-29-0-saved | zh | conversational | 13 | tool_sequence, decision | — |
| g-1895 | return-24-29-0-active | zh | direct | 13 | tool_sequence, decision | — |
| g-1896 | return-24-29-0-active | zh | conversational | 13 | tool_sequence, decision | — |
| g-1899 | return-24-29-0-fresh | zh | direct | 13 | tool_sequence, decision | — |
| g-1900 | return-24-29-0-fresh | zh | conversational | 13 | tool_sequence, decision | — |
| g-1903 | return-24-29-1-named | zh | direct | 13 | tool_sequence, decision | — |
| g-1904 | return-24-29-1-named | zh | conversational | 13 | tool_sequence, decision | — |
| g-1907 | return-24-29-1-rank | zh | direct | 13 | tool_sequence, decision | — |
| g-1908 | return-24-29-1-rank | zh | conversational | 13 | tool_sequence, decision | — |
| g-1911 | return-24-29-1-saved | zh | direct | 13 | tool_sequence, decision | — |
| g-1912 | return-24-29-1-saved | zh | conversational | 13 | tool_sequence, decision | — |
| g-1913 | return-24-29-1-active | en | direct | 29 | tool_sequence, reference | — |
| g-1915 | return-24-29-1-active | zh | direct | 13 | tool_sequence, decision | — |
| g-1916 | return-24-29-1-active | zh | conversational | 13 | tool_sequence, decision | — |
| g-1919 | return-24-29-1-fresh | zh | direct | 13 | tool_sequence, decision | — |
| g-1920 | return-24-29-1-fresh | zh | conversational | 13 | tool_sequence, decision | — |
