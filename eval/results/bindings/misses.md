# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 240 | g-099 | 刚才说的预算，能帮我调成101美元吗？ | refine_search | treatment=literal goal=list | ask_clarification |
| Setup | Different availability filter | 96 | g-289 | This time I'm looking for night suits. Let me see what's available up to $50. | search_products | treatment=literal goal=list | search_products |
| Ending | Unexpected question about topic | 68 | g-012 | 能不能重新看下钱包，这次结果不设限制？披肩和配饰礼盒都不急。接着能把第2个商品跟第1个商品对比一下吗？ | search_products → compare_products | treatment=carry_filters goal=compare | ask_clarification |
| Setup | Unexpected question about topic | 48 | g-1633 | Recheck the same search with a new ceiling of $51. | refine_search | treatment=recall saved_rank=unknown goal=list | ask_clarification |
| Ending | Different follow-up tools | 28 | g-210 | Could you find more innerwear vests and copy over just the budget we saved for that category? Could you then compare product #3 with product #1? | search_products → compare_products | treatment=carry_budget source=saved goal=price | search_products → compare_products → choose_product |
| Ending | Unexpected question about compare | 24 | g-014 | If you count back through the searches before this one, can you restore the third one with all its settings? Pick the cheaper of #2 and #3 from that search. | search_products → choose_product | treatment=recall saved_rank=third goal=price | search_products → ask_clarification |
| Ending | Unexpected question about budget | 12 | g-106 | I'd like an unrestricted search for backpacks this time. I can leave camisoles and flip flops for another day. I'd like the one with the lower price between items #3 and #2 there. | search_products → choose_product | treatment=redirect target=first goal=price | ask_clarification |
| Ending | Other filter | 8 | g-487 | 先不用看手拿包。我想重新打开旅行包搜索，带上当时那一整套筛选项。眼下不用管印度长衫。然后对比那批结果中的第3款和第2款。 | search_products → compare_products | treatment=recall goal=compare | search_products → compare_products |
| Ending | Different price bound | 8 | g-492 | 至于手拿包跟旅行包，晚点再说就行。我想重看全部印度长衫，先前的筛选条件都别用。新的结果里，第1个和第2个哪个分更高？ | search_products → choose_product | treatment=recall target=last goal=rating | search_products → choose_product |
| Ending | Unexpected question about details | 8 | g-589 | Bring back my third most recent prior search just as I left it. Could you pull up option #2 in detail once you have them? | search_products → get_product_details | treatment=recall saved_rank=third goal=details | search_products → ask_clarification |
| Ending | Different category | 8 | g-873 | Let me see necklaces with no requirements applied. Set the question of bras aside for a bit. Let's wait on belts. Pick the cheaper of #2 and #1 from that search. | search_products → choose_product | treatment=redirect target=last goal=price | search_products → choose_product |
| Ending | Different availability filter | 2 | g-1675 | 能再帮我找睡衣套装吗？价格上限按之前那一类的搜索的，其他随意。然后让我看看其中第2件的完整详情。 | search_products → get_product_details | treatment=recall goal=details | search_products → get_product_details |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-012 | swap-01-7-0-new | zh | conversational | 7 | tool_sequence, reference, context, cards, constraints | — |
| g-014 | swap-01-7-0-rank | en | conversational | 7 | tool_sequence, decision, context | — |
| g-015 | swap-01-7-0-rank | zh | direct | 7 | tool_sequence, decision, context | — |
| g-036 | swap-01-7-1-new | zh | conversational | 7 | tool_sequence, reference, context, cards, constraints | — |
| g-038 | swap-01-7-1-rank | en | conversational | 7 | tool_sequence, decision, context | — |
| g-039 | swap-01-7-1-rank | zh | direct | 7 | tool_sequence, decision, context | — |
| g-060 | swap-01-22-0-new | zh | conversational | 22 | tool_sequence, reference, context, cards, constraints | — |
| g-062 | swap-01-22-0-rank | en | conversational | 22 | tool_sequence, decision, context | — |
| g-063 | swap-01-22-0-rank | zh | direct | 22 | tool_sequence, decision, context | — |
| g-084 | swap-01-22-1-new | zh | conversational | 22 | tool_sequence, reference, context, cards, constraints | — |
| g-086 | swap-01-22-1-rank | en | conversational | 22 | tool_sequence, decision, context | — |
| g-087 | swap-01-22-1-rank | zh | direct | 22 | tool_sequence, decision, context | — |
| g-099 | swap-02-7-0-left | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-100 | swap-02-7-0-left | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-103 | swap-02-7-0-right | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-104 | swap-02-7-0-right | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-106 | swap-02-7-0-new | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-107 | swap-02-7-0-new | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-108 | swap-02-7-0-new | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-111 | swap-02-7-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-112 | swap-02-7-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-115 | swap-02-7-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-116 | swap-02-7-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-119 | swap-02-7-0-current | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-120 | swap-02-7-0-current | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-123 | swap-02-7-1-left | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-124 | swap-02-7-1-left | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-127 | swap-02-7-1-right | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-128 | swap-02-7-1-right | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-130 | swap-02-7-1-new | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-131 | swap-02-7-1-new | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-132 | swap-02-7-1-new | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-135 | swap-02-7-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-136 | swap-02-7-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-139 | swap-02-7-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-140 | swap-02-7-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-143 | swap-02-7-1-current | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-144 | swap-02-7-1-current | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-147 | swap-02-22-0-left | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-148 | swap-02-22-0-left | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-151 | swap-02-22-0-right | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-152 | swap-02-22-0-right | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-154 | swap-02-22-0-new | en | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-155 | swap-02-22-0-new | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-156 | swap-02-22-0-new | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-159 | swap-02-22-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-160 | swap-02-22-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-163 | swap-02-22-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-164 | swap-02-22-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-167 | swap-02-22-0-current | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-168 | swap-02-22-0-current | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-171 | swap-02-22-1-left | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-172 | swap-02-22-1-left | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-175 | swap-02-22-1-right | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-176 | swap-02-22-1-right | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-178 | swap-02-22-1-new | en | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-179 | swap-02-22-1-new | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-180 | swap-02-22-1-new | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-183 | swap-02-22-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-184 | swap-02-22-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-187 | swap-02-22-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-188 | swap-02-22-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-191 | swap-02-22-1-current | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-192 | swap-02-22-1-current | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-195 | swap-03-7-0-left | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-196 | swap-03-7-0-left | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-198 | swap-03-7-0-right | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-199 | swap-03-7-0-right | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-200 | swap-03-7-0-right | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-203 | swap-03-7-0-new | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-204 | swap-03-7-0-new | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-207 | swap-03-7-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-208 | swap-03-7-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-210 | swap-03-7-0-saved | en | conversational | 7 | tool_sequence, reference | — |
| g-211 | swap-03-7-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-212 | swap-03-7-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-214 | swap-03-7-0-current | en | conversational | 7 | tool_sequence, reference | — |
| g-215 | swap-03-7-0-current | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-216 | swap-03-7-0-current | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-219 | swap-03-7-1-left | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-220 | swap-03-7-1-left | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-222 | swap-03-7-1-right | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-223 | swap-03-7-1-right | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-224 | swap-03-7-1-right | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-227 | swap-03-7-1-new | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-228 | swap-03-7-1-new | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-231 | swap-03-7-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-232 | swap-03-7-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-234 | swap-03-7-1-saved | en | conversational | 7 | tool_sequence, reference | — |
| g-235 | swap-03-7-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-236 | swap-03-7-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-238 | swap-03-7-1-current | en | conversational | 7 | tool_sequence, reference | — |
| g-239 | swap-03-7-1-current | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-240 | swap-03-7-1-current | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-243 | swap-03-22-0-left | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-244 | swap-03-22-0-left | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-246 | swap-03-22-0-right | en | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-247 | swap-03-22-0-right | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-248 | swap-03-22-0-right | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-251 | swap-03-22-0-new | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-252 | swap-03-22-0-new | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-255 | swap-03-22-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-256 | swap-03-22-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-258 | swap-03-22-0-saved | en | conversational | 22 | tool_sequence, reference | — |
| g-259 | swap-03-22-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-260 | swap-03-22-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-262 | swap-03-22-0-current | en | conversational | 22 | tool_sequence, reference | — |
| g-263 | swap-03-22-0-current | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-264 | swap-03-22-0-current | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-267 | swap-03-22-1-left | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-268 | swap-03-22-1-left | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-270 | swap-03-22-1-right | en | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-271 | swap-03-22-1-right | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-272 | swap-03-22-1-right | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-275 | swap-03-22-1-new | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-276 | swap-03-22-1-new | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-279 | swap-03-22-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-280 | swap-03-22-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-282 | swap-03-22-1-saved | en | conversational | 22 | tool_sequence, reference | — |
| g-283 | swap-03-22-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-284 | swap-03-22-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-286 | swap-03-22-1-current | en | conversational | 22 | tool_sequence, reference | — |
| g-287 | swap-03-22-1-current | zh | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-288 | swap-03-22-1-current | zh | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-289 | swap-04-7-0-left | en | direct | 6 | context | — |
| g-290 | swap-04-7-0-left | en | conversational | 6 | context | — |
| g-293 | swap-04-7-0-right | en | direct | 6 | context | — |
| g-294 | swap-04-7-0-right | en | conversational | 6 | context | — |
| g-297 | swap-04-7-0-new | en | direct | 6 | context | — |
| g-298 | swap-04-7-0-new | en | conversational | 6 | context | — |
| g-301 | swap-04-7-0-rank | en | direct | 6 | context | — |
| g-302 | swap-04-7-0-rank | en | conversational | 6 | context | — |
| g-305 | swap-04-7-0-saved | en | direct | 6 | context | — |
| g-306 | swap-04-7-0-saved | en | conversational | 6 | context | — |
| g-309 | swap-04-7-0-current | en | direct | 6 | context | — |
| g-310 | swap-04-7-0-current | en | conversational | 6 | context | — |
| g-313 | swap-04-7-1-left | en | direct | 6 | context | — |
| g-314 | swap-04-7-1-left | en | conversational | 6 | context | — |
| g-317 | swap-04-7-1-right | en | direct | 6 | context | — |
| g-318 | swap-04-7-1-right | en | conversational | 6 | context | — |
| g-321 | swap-04-7-1-new | en | direct | 6 | context | — |
| g-322 | swap-04-7-1-new | en | conversational | 6 | context | — |
| g-325 | swap-04-7-1-rank | en | direct | 6 | context | — |
| g-326 | swap-04-7-1-rank | en | conversational | 6 | context | — |
| g-329 | swap-04-7-1-saved | en | direct | 6 | context | — |
| g-330 | swap-04-7-1-saved | en | conversational | 6 | context | — |
| g-333 | swap-04-7-1-current | en | direct | 6 | context | — |
| g-334 | swap-04-7-1-current | en | conversational | 6 | context | — |
| g-337 | swap-04-22-0-left | en | direct | 21 | context | — |
| g-338 | swap-04-22-0-left | en | conversational | 21 | context | — |
| g-341 | swap-04-22-0-right | en | direct | 21 | context | — |
| g-342 | swap-04-22-0-right | en | conversational | 21 | context | — |
| g-345 | swap-04-22-0-new | en | direct | 21 | context | — |
| g-346 | swap-04-22-0-new | en | conversational | 21 | context | — |
| g-349 | swap-04-22-0-rank | en | direct | 21 | context | — |
| g-350 | swap-04-22-0-rank | en | conversational | 21 | context | — |
| g-353 | swap-04-22-0-saved | en | direct | 21 | context | — |
| g-354 | swap-04-22-0-saved | en | conversational | 21 | context | — |
| g-357 | swap-04-22-0-current | en | direct | 21 | context | — |
| g-358 | swap-04-22-0-current | en | conversational | 21 | context | — |
| g-361 | swap-04-22-1-left | en | direct | 21 | context | — |
| g-362 | swap-04-22-1-left | en | conversational | 21 | context | — |
| g-365 | swap-04-22-1-right | en | direct | 21 | context | — |
| g-366 | swap-04-22-1-right | en | conversational | 21 | context | — |
| g-369 | swap-04-22-1-new | en | direct | 21 | context | — |
| g-370 | swap-04-22-1-new | en | conversational | 21 | context | — |
| g-373 | swap-04-22-1-rank | en | direct | 21 | context | — |
| g-374 | swap-04-22-1-rank | en | conversational | 21 | context | — |
| g-377 | swap-04-22-1-saved | en | direct | 21 | context | — |
| g-378 | swap-04-22-1-saved | en | conversational | 21 | context | — |
| g-381 | swap-04-22-1-current | en | direct | 21 | context | — |
| g-382 | swap-04-22-1-current | en | conversational | 21 | context | — |
| g-386 | swap-05-7-0-left | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-388 | swap-05-7-0-left | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-390 | swap-05-7-0-right | en | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-398 | swap-05-7-0-rank | en | conversational | 7 | tool_sequence, decision, context | — |
| g-410 | swap-05-7-1-left | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-412 | swap-05-7-1-left | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-414 | swap-05-7-1-right | en | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-422 | swap-05-7-1-rank | en | conversational | 7 | tool_sequence, decision, context | — |
| g-434 | swap-05-22-0-left | en | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-436 | swap-05-22-0-left | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-438 | swap-05-22-0-right | en | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-446 | swap-05-22-0-rank | en | conversational | 22 | tool_sequence, decision, context | — |
| g-458 | swap-05-22-1-left | en | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-460 | swap-05-22-1-left | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-462 | swap-05-22-1-right | en | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-470 | swap-05-22-1-rank | en | conversational | 22 | tool_sequence, decision, context | — |
| g-487 | swap-06-7-0-right | zh | direct | 7 | context | — |
| g-492 | swap-06-7-0-new | zh | conversational | 7 | context | — |
| g-511 | swap-06-7-1-right | zh | direct | 7 | context | — |
| g-516 | swap-06-7-1-new | zh | conversational | 7 | context | — |
| g-535 | swap-06-22-0-right | zh | direct | 22 | context | — |
| g-540 | swap-06-22-0-new | zh | conversational | 22 | context | — |
| g-559 | swap-06-22-1-right | zh | direct | 22 | context | — |
| g-564 | swap-06-22-1-new | zh | conversational | 22 | context | — |
| g-589 | swap-07-7-0-rank | en | direct | 7 | tool_sequence, reference, context | — |
| g-590 | swap-07-7-0-rank | en | conversational | 7 | tool_sequence, reference, context | — |
| g-613 | swap-07-7-1-rank | en | direct | 7 | tool_sequence, reference, context | — |
| g-614 | swap-07-7-1-rank | en | conversational | 7 | tool_sequence, reference, context | — |
| g-637 | swap-07-22-0-rank | en | direct | 22 | tool_sequence, reference, context | — |
| g-638 | swap-07-22-0-rank | en | conversational | 22 | tool_sequence, reference, context | — |
| g-661 | swap-07-22-1-rank | en | direct | 22 | tool_sequence, reference, context | — |
| g-662 | swap-07-22-1-rank | en | conversational | 22 | tool_sequence, reference, context | — |
| g-689 | swap-08-7-0-saved | en | direct | 7 | tool_sequence, decision, context | — |
| g-696 | swap-08-7-0-current | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-713 | swap-08-7-1-saved | en | direct | 7 | tool_sequence, decision, context | — |
| g-720 | swap-08-7-1-current | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-737 | swap-08-22-0-saved | en | direct | 22 | tool_sequence, decision, context | — |
| g-744 | swap-08-22-0-current | zh | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-761 | swap-08-22-1-saved | en | direct | 22 | tool_sequence, decision, context | — |
| g-768 | swap-08-22-1-current | zh | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-774 | swap-09-7-0-right | en | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-779 | swap-09-7-0-new | zh | direct | 7 | tool_sequence, reference, context, cards, constraints | — |
| g-786 | swap-09-7-0-saved | en | conversational | 7 | tool_sequence | — |
| g-798 | swap-09-7-1-right | en | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-803 | swap-09-7-1-new | zh | direct | 7 | tool_sequence, reference, context, cards, constraints | — |
| g-810 | swap-09-7-1-saved | en | conversational | 7 | tool_sequence | — |
| g-822 | swap-09-22-0-right | en | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-827 | swap-09-22-0-new | zh | direct | 22 | tool_sequence, reference, context, cards, constraints | — |
| g-834 | swap-09-22-0-saved | en | conversational | 22 | tool_sequence | — |
| g-846 | swap-09-22-1-right | en | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-851 | swap-09-22-1-new | zh | direct | 22 | tool_sequence, reference, context, cards, constraints | — |
| g-858 | swap-09-22-1-saved | en | conversational | 22 | tool_sequence | — |
| g-872 | swap-10-7-0-right | zh | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-873 | swap-10-7-0-new | en | direct | 7 | context, constraints | — |
| g-874 | swap-10-7-0-new | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-878 | swap-10-7-0-rank | en | conversational | 7 | tool_sequence | — |
| g-896 | swap-10-7-1-right | zh | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-897 | swap-10-7-1-new | en | direct | 7 | context, constraints | — |
| g-898 | swap-10-7-1-new | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-902 | swap-10-7-1-rank | en | conversational | 7 | tool_sequence | — |
| g-920 | swap-10-22-0-right | zh | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-921 | swap-10-22-0-new | en | direct | 22 | context, constraints | — |
| g-922 | swap-10-22-0-new | en | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-926 | swap-10-22-0-rank | en | conversational | 22 | tool_sequence | — |
| g-944 | swap-10-22-1-right | zh | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-945 | swap-10-22-1-new | en | direct | 22 | context, constraints | — |
| g-946 | swap-10-22-1-new | en | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-950 | swap-10-22-1-rank | en | conversational | 22 | tool_sequence | — |
| g-964 | swap-11-7-0-left | zh | conversational | 7 | tool_sequence, reference, context, cards, constraints | — |
| g-966 | swap-11-7-0-right | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-968 | swap-11-7-0-right | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-982 | swap-11-7-0-current | en | conversational | 7 | tool_sequence, reference | — |
| g-988 | swap-11-7-1-left | zh | conversational | 7 | tool_sequence, reference, context, cards, constraints | — |
| g-990 | swap-11-7-1-right | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-992 | swap-11-7-1-right | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-1006 | swap-11-7-1-current | en | conversational | 7 | tool_sequence, reference | — |
| g-1012 | swap-11-22-0-left | zh | conversational | 22 | tool_sequence, reference, context, cards, constraints | — |
| g-1014 | swap-11-22-0-right | en | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-1016 | swap-11-22-0-right | zh | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-1030 | swap-11-22-0-current | en | conversational | 22 | tool_sequence, reference | — |
| g-1036 | swap-11-22-1-left | zh | conversational | 22 | tool_sequence, reference, context, cards, constraints | — |
| g-1038 | swap-11-22-1-right | en | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-1040 | swap-11-22-1-right | zh | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-1054 | swap-11-22-1-current | en | conversational | 22 | tool_sequence, reference | — |
| g-1057 | swap-12-7-0-left | en | direct | 7 | tool_sequence, decision | — |
| g-1060 | swap-12-7-0-left | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-1068 | swap-12-7-0-new | zh | conversational | 7 | context | — |
| g-1081 | swap-12-7-1-left | en | direct | 7 | tool_sequence, decision | — |
| g-1084 | swap-12-7-1-left | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-1092 | swap-12-7-1-new | zh | conversational | 7 | context | — |
| g-1105 | swap-12-22-0-left | en | direct | 22 | tool_sequence, decision | — |
| g-1108 | swap-12-22-0-left | zh | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-1116 | swap-12-22-0-new | zh | conversational | 22 | context | — |
| g-1129 | swap-12-22-1-left | en | direct | 22 | tool_sequence, decision | — |
| g-1132 | swap-12-22-1-left | zh | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-1140 | swap-12-22-1-new | zh | conversational | 22 | context | — |
| g-1153 | swap-13-7-0-left | en | direct | 6 | context | — |
| g-1154 | swap-13-7-0-left | en | conversational | 6 | context | — |
| g-1157 | swap-13-7-0-right | en | direct | 6 | context | — |
| g-1158 | swap-13-7-0-right | en | conversational | 6 | context | — |
| g-1161 | swap-13-7-0-new | en | direct | 6 | context | — |
| g-1162 | swap-13-7-0-new | en | conversational | 6 | context | — |
| g-1165 | swap-13-7-0-rank | en | direct | 6 | context | — |
| g-1166 | swap-13-7-0-rank | en | conversational | 6 | context | — |
| g-1169 | swap-13-7-0-saved | en | direct | 6 | context | — |
| g-1170 | swap-13-7-0-saved | en | conversational | 6 | context | — |
| g-1173 | swap-13-7-0-current | en | direct | 6 | context | — |
| g-1174 | swap-13-7-0-current | en | conversational | 6 | context | — |
| g-1177 | swap-13-7-1-left | en | direct | 6 | context | — |
| g-1178 | swap-13-7-1-left | en | conversational | 6 | context | — |
| g-1181 | swap-13-7-1-right | en | direct | 6 | context | — |
| g-1182 | swap-13-7-1-right | en | conversational | 6 | context | — |
| g-1185 | swap-13-7-1-new | en | direct | 6 | context | — |
| g-1186 | swap-13-7-1-new | en | conversational | 6 | context | — |
| g-1189 | swap-13-7-1-rank | en | direct | 6 | context | — |
| g-1190 | swap-13-7-1-rank | en | conversational | 6 | context | — |
| g-1193 | swap-13-7-1-saved | en | direct | 6 | context | — |
| g-1194 | swap-13-7-1-saved | en | conversational | 6 | context | — |
| g-1197 | swap-13-7-1-current | en | direct | 6 | context | — |
| g-1198 | swap-13-7-1-current | en | conversational | 6 | context | — |
| g-1201 | swap-13-22-0-left | en | direct | 21 | context | — |
| g-1202 | swap-13-22-0-left | en | conversational | 21 | context | — |
| g-1205 | swap-13-22-0-right | en | direct | 21 | context | — |
| g-1206 | swap-13-22-0-right | en | conversational | 21 | context | — |
| g-1209 | swap-13-22-0-new | en | direct | 21 | context | — |
| g-1210 | swap-13-22-0-new | en | conversational | 21 | context | — |
| g-1213 | swap-13-22-0-rank | en | direct | 21 | context | — |
| g-1214 | swap-13-22-0-rank | en | conversational | 21 | context | — |
| g-1217 | swap-13-22-0-saved | en | direct | 21 | context | — |
| g-1218 | swap-13-22-0-saved | en | conversational | 21 | context | — |
| g-1221 | swap-13-22-0-current | en | direct | 21 | context | — |
| g-1222 | swap-13-22-0-current | en | conversational | 21 | context | — |
| g-1225 | swap-13-22-1-left | en | direct | 21 | context | — |
| g-1226 | swap-13-22-1-left | en | conversational | 21 | context | — |
| g-1229 | swap-13-22-1-right | en | direct | 21 | context | — |
| g-1230 | swap-13-22-1-right | en | conversational | 21 | context | — |
| g-1233 | swap-13-22-1-new | en | direct | 21 | context | — |
| g-1234 | swap-13-22-1-new | en | conversational | 21 | context | — |
| g-1237 | swap-13-22-1-rank | en | direct | 21 | context | — |
| g-1238 | swap-13-22-1-rank | en | conversational | 21 | context | — |
| g-1241 | swap-13-22-1-saved | en | direct | 21 | context | — |
| g-1242 | swap-13-22-1-saved | en | conversational | 21 | context | — |
| g-1245 | swap-13-22-1-current | en | direct | 21 | context | — |
| g-1246 | swap-13-22-1-current | en | conversational | 21 | context | — |
| g-1254 | swap-14-7-0-right | en | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1267 | swap-14-7-0-saved | zh | direct | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1278 | swap-14-7-1-right | en | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1291 | swap-14-7-1-saved | zh | direct | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1302 | swap-14-22-0-right | en | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1315 | swap-14-22-0-saved | zh | direct | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1326 | swap-14-22-1-right | en | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1339 | swap-14-22-1-saved | zh | direct | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1345 | swap-15-7-0-left | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1346 | swap-15-7-0-left | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1349 | swap-15-7-0-right | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1350 | swap-15-7-0-right | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1353 | swap-15-7-0-new | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1354 | swap-15-7-0-new | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1357 | swap-15-7-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1358 | swap-15-7-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1361 | swap-15-7-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1362 | swap-15-7-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1365 | swap-15-7-0-current | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1366 | swap-15-7-0-current | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1369 | swap-15-7-1-left | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1370 | swap-15-7-1-left | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1373 | swap-15-7-1-right | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1374 | swap-15-7-1-right | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1377 | swap-15-7-1-new | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1378 | swap-15-7-1-new | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1381 | swap-15-7-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1382 | swap-15-7-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1385 | swap-15-7-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1386 | swap-15-7-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1389 | swap-15-7-1-current | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1390 | swap-15-7-1-current | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1393 | swap-15-22-0-left | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1394 | swap-15-22-0-left | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1397 | swap-15-22-0-right | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1398 | swap-15-22-0-right | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1401 | swap-15-22-0-new | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1402 | swap-15-22-0-new | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1405 | swap-15-22-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1406 | swap-15-22-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1409 | swap-15-22-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1410 | swap-15-22-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1413 | swap-15-22-0-current | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1414 | swap-15-22-0-current | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1417 | swap-15-22-1-left | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1418 | swap-15-22-1-left | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1421 | swap-15-22-1-right | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1422 | swap-15-22-1-right | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1425 | swap-15-22-1-new | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1426 | swap-15-22-1-new | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1429 | swap-15-22-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1430 | swap-15-22-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1433 | swap-15-22-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1434 | swap-15-22-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1437 | swap-15-22-1-current | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1438 | swap-15-22-1-current | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1441 | swap-16-7-0-left | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1442 | swap-16-7-0-left | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1443 | swap-16-7-0-left | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1444 | swap-16-7-0-left | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1445 | swap-16-7-0-right | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1446 | swap-16-7-0-right | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1447 | swap-16-7-0-right | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1448 | swap-16-7-0-right | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1449 | swap-16-7-0-new | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1450 | swap-16-7-0-new | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1451 | swap-16-7-0-new | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1452 | swap-16-7-0-new | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1453 | swap-16-7-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1454 | swap-16-7-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1455 | swap-16-7-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1456 | swap-16-7-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1457 | swap-16-7-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1458 | swap-16-7-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1459 | swap-16-7-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1460 | swap-16-7-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1461 | swap-16-7-0-current | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1462 | swap-16-7-0-current | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1463 | swap-16-7-0-current | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1464 | swap-16-7-0-current | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1465 | swap-16-7-1-left | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1466 | swap-16-7-1-left | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1467 | swap-16-7-1-left | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1468 | swap-16-7-1-left | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1469 | swap-16-7-1-right | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1470 | swap-16-7-1-right | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1471 | swap-16-7-1-right | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1472 | swap-16-7-1-right | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1473 | swap-16-7-1-new | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1474 | swap-16-7-1-new | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1475 | swap-16-7-1-new | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1476 | swap-16-7-1-new | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1477 | swap-16-7-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1478 | swap-16-7-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1479 | swap-16-7-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1480 | swap-16-7-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1481 | swap-16-7-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1482 | swap-16-7-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1483 | swap-16-7-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1484 | swap-16-7-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1485 | swap-16-7-1-current | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1486 | swap-16-7-1-current | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1487 | swap-16-7-1-current | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1488 | swap-16-7-1-current | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1489 | swap-16-22-0-left | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1490 | swap-16-22-0-left | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1491 | swap-16-22-0-left | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1492 | swap-16-22-0-left | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1493 | swap-16-22-0-right | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1494 | swap-16-22-0-right | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1495 | swap-16-22-0-right | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1496 | swap-16-22-0-right | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1497 | swap-16-22-0-new | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1498 | swap-16-22-0-new | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1499 | swap-16-22-0-new | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1500 | swap-16-22-0-new | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1501 | swap-16-22-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1502 | swap-16-22-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1503 | swap-16-22-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1504 | swap-16-22-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1505 | swap-16-22-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1506 | swap-16-22-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1507 | swap-16-22-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1508 | swap-16-22-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1509 | swap-16-22-0-current | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1510 | swap-16-22-0-current | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1511 | swap-16-22-0-current | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1512 | swap-16-22-0-current | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1513 | swap-16-22-1-left | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1514 | swap-16-22-1-left | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1515 | swap-16-22-1-left | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1516 | swap-16-22-1-left | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1517 | swap-16-22-1-right | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1518 | swap-16-22-1-right | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1519 | swap-16-22-1-right | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1520 | swap-16-22-1-right | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1521 | swap-16-22-1-new | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1522 | swap-16-22-1-new | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1523 | swap-16-22-1-new | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1524 | swap-16-22-1-new | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1525 | swap-16-22-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1526 | swap-16-22-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1527 | swap-16-22-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1528 | swap-16-22-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1529 | swap-16-22-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1530 | swap-16-22-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1531 | swap-16-22-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1532 | swap-16-22-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1533 | swap-16-22-1-current | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1534 | swap-16-22-1-current | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1535 | swap-16-22-1-current | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1536 | swap-16-22-1-current | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1538 | swap-17-7-0-left | en | conversational | 7 | tool_sequence | — |
| g-1542 | swap-17-7-0-right | en | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1544 | swap-17-7-0-right | zh | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1548 | swap-17-7-0-new | zh | conversational | 7 | context | — |
| g-1550 | swap-17-7-0-rank | en | conversational | 7 | tool_sequence, decision, context | — |
| g-1552 | swap-17-7-0-rank | zh | conversational | 7 | tool_sequence, decision, context | — |
| g-1562 | swap-17-7-1-left | en | conversational | 7 | tool_sequence | — |
| g-1566 | swap-17-7-1-right | en | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1568 | swap-17-7-1-right | zh | conversational | 7 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1572 | swap-17-7-1-new | zh | conversational | 7 | context | — |
| g-1574 | swap-17-7-1-rank | en | conversational | 7 | tool_sequence, decision, context | — |
| g-1576 | swap-17-7-1-rank | zh | conversational | 7 | tool_sequence, decision, context | — |
| g-1586 | swap-17-22-0-left | en | conversational | 22 | tool_sequence | — |
| g-1590 | swap-17-22-0-right | en | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1592 | swap-17-22-0-right | zh | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1596 | swap-17-22-0-new | zh | conversational | 22 | context | — |
| g-1598 | swap-17-22-0-rank | en | conversational | 22 | tool_sequence, decision, context | — |
| g-1600 | swap-17-22-0-rank | zh | conversational | 22 | tool_sequence, decision, context | — |
| g-1610 | swap-17-22-1-left | en | conversational | 22 | tool_sequence | — |
| g-1614 | swap-17-22-1-right | en | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1616 | swap-17-22-1-right | zh | conversational | 22 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1620 | swap-17-22-1-new | zh | conversational | 22 | context | — |
| g-1622 | swap-17-22-1-rank | en | conversational | 22 | tool_sequence, decision, context | — |
| g-1624 | swap-17-22-1-rank | zh | conversational | 22 | tool_sequence, decision, context | — |
| g-1633 | swap-18-7-0-left | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 7 |
| g-1634 | swap-18-7-0-left | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1637 | swap-18-7-0-right | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1638 | swap-18-7-0-right | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1640 | swap-18-7-0-right | zh | conversational | 7 | context, constraints, protected | 7 |
| g-1641 | swap-18-7-0-new | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1642 | swap-18-7-0-new | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1644 | swap-18-7-0-new | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-1645 | swap-18-7-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 7 |
| g-1646 | swap-18-7-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 7 |
| g-1649 | swap-18-7-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1650 | swap-18-7-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1653 | swap-18-7-0-current | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1654 | swap-18-7-0-current | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1657 | swap-18-7-1-left | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1658 | swap-18-7-1-left | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1661 | swap-18-7-1-right | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1662 | swap-18-7-1-right | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1664 | swap-18-7-1-right | zh | conversational | 7 | context, constraints, protected | 7 |
| g-1665 | swap-18-7-1-new | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1666 | swap-18-7-1-new | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1668 | swap-18-7-1-new | zh | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-1669 | swap-18-7-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1670 | swap-18-7-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1673 | swap-18-7-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 7 |
| g-1674 | swap-18-7-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 7 |
| g-1675 | swap-18-7-1-saved | zh | direct | 7 | context | — |
| g-1677 | swap-18-7-1-current | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1678 | swap-18-7-1-current | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1681 | swap-18-22-0-left | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 22 |
| g-1682 | swap-18-22-0-left | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1685 | swap-18-22-0-right | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1686 | swap-18-22-0-right | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1688 | swap-18-22-0-right | zh | conversational | 22 | context, constraints, protected | 22 |
| g-1689 | swap-18-22-0-new | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1690 | swap-18-22-0-new | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1692 | swap-18-22-0-new | zh | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-1693 | swap-18-22-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 22 |
| g-1694 | swap-18-22-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 22 |
| g-1697 | swap-18-22-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1698 | swap-18-22-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1701 | swap-18-22-0-current | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1702 | swap-18-22-0-current | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1705 | swap-18-22-1-left | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1706 | swap-18-22-1-left | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1709 | swap-18-22-1-right | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1710 | swap-18-22-1-right | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1712 | swap-18-22-1-right | zh | conversational | 22 | context, constraints, protected | 22 |
| g-1713 | swap-18-22-1-new | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1714 | swap-18-22-1-new | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1716 | swap-18-22-1-new | zh | conversational | 22 | tool_sequence, decision, context, cards, constraints | — |
| g-1717 | swap-18-22-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1718 | swap-18-22-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1721 | swap-18-22-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 22 |
| g-1722 | swap-18-22-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 22 |
| g-1723 | swap-18-22-1-saved | zh | direct | 22 | context | — |
| g-1725 | swap-18-22-1-current | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1726 | swap-18-22-1-current | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
