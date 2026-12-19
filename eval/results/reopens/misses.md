# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ending | Unexpected question about topic | 92 | g-006 | Take the current page out of it. Which search was my most recent? Reopen it with its settings intact. I'd also like to see how result #1 compares with #3 on that page. | search_products → compare_products | treatment=recall saved_rank=unknown goal=unsure | ask_clarification |
| Ending | Different follow-up tools | 81 | g-026 | I'm wondering what you have for jackets. This time could you use only the budget I settled on when I last looked for them? Can you decide between results #2 and #1 for me based on which one costs less? | search_products → choose_product | treatment=carry_budget source=saved goal=price | search_products → choose_product → get_product_details |
| Setup | Unexpected question about budget | 64 | g-259 | 能把这页的预算重新定为76美元吗？ | refine_search | treatment=literal goal=list | ask_clarification |
| Ending | Unexpected question about compare | 45 | g-007 | 只算放在一边的搜索，按最近到最早的顺序，把第一份连同筛选条件调回来。搜好之后，让我看看选项1和选项3的区别。 | search_products → compare_products | treatment=recall saved_rank=previous goal=compare | search_products → ask_clarification |
| Ending | Unexpected question about details | 33 | g-326 | Could you look back through the searches before this page and restore the third most recent one with all its settings? Once you've got the results, open the details for #1. | search_products → get_product_details | treatment=recall saved_rank=third goal=details | search_products → ask_clarification |
| Setup | Unexpected question about topic | 32 | g-385 | I'd like to turn to sweaters in stock. Set my price limit at $48 for those. | search_products | treatment=carry_budget_stock source=unknown goal=list | ask_clarification |
| Setup | Different follow-up tools | 32 | g-451 | 开头先给我看看有库存的睡裙，最高价75美元。 | search_products | treatment=literal goal=details | search_products → get_product_details |
| Ending | Missing clarification for an unavailable search | 15 | g-196 | 领带这边先歇一歇。现在真正想重开的是短裤，要把上一次筛选改动也带上。咱们把手套留到周末挑吧。接下来我只按价格挑，你就给我推荐第2款和第3款里便宜的那个。 | ask_clarification | treatment=redirect target=middle goal=price | ask_clarification |
| Ending | Unexpected question about budget | 12 | g-212 | 领带这边先歇一歇。现在真正想重开的是短裤，要把上一次筛选改动也带上。咱们把手套留到周末挑吧。接下来我只按价格挑，你就给我推荐第2款和第3款里便宜的那个。 | search_products → choose_product | treatment=redirect target=middle goal=price | ask_clarification |
| Ending | Product reference | 12 | g-1222 | Imagine my saved searches ordered newest to oldest. Could we return to the first one just as I left it? Compare product #3 with product #2 once you have that list. | search_products → compare_products | treatment=recall saved_rank=previous goal=compare | search_products → compare_products |
| Ending | Different price bound | 11 | g-281 | Please show me another selection of lounge pants. Restore only that search's own latest budget. With that done, can you pull up the product card for #1 from that list? | search_products → get_product_details | treatment=carry_budget goal=details | search_products → get_product_details |
| Ending | Choice or candidate group | 10 | g-655 | 请再给一批印度长巾让我挑。只套用现在打开的这份清单上的限价。再帮我从找到的第2件和第1件里定一个，分高的优先。 | search_products → choose_product | treatment=carry_budget goal=price | search_products → choose_product |
| Ending | Different first tool | 8 | g-008 | 当前页不算，之前的查询从最近开始第一份是哪一个？按原条件把那份打开。另外我想在新页面看第1个和第3个结果的对比。 | search_products → compare_products | treatment=literal goal=compare | show_more → compare_products |
| Ending | Different category | 6 | g-071 | 恢复最近保存的搜索，上次的全部条件都要。结果出来再告诉我第2款和第1款哪个更便宜。 | search_products → choose_product | treatment=recall saved_rank=second goal=price | search_products → choose_product |
| Ending | Unexpected question about priority | 3 | g-082 | Would you mind reopening my search for mufflers with the conditions I last had for that category? I'm going to give trousers and innerwear vests a bit more thought. Once that's done I'd like to compare #1 against #3 in that batch. | search_products → compare_products | treatment=recall target=first goal=unsure | search_products → ask_clarification |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-006 | return-01-9-0-rank | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-007 | return-01-9-0-rank | zh | direct | 9 | tool_sequence, reference, context | — |
| g-008 | return-01-9-0-rank | zh | conversational | 9 | tool_sequence, context, constraints | — |
| g-016 | return-01-9-0-active | zh | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-022 | return-01-9-1-rank | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-023 | return-01-9-1-rank | zh | direct | 9 | tool_sequence, reference, context | — |
| g-024 | return-01-9-1-rank | zh | conversational | 9 | tool_sequence, context, constraints | — |
| g-026 | return-01-9-1-saved | en | conversational | 9 | tool_sequence, decision | — |
| g-038 | return-01-29-0-rank | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-039 | return-01-29-0-rank | zh | direct | 29 | tool_sequence, reference, context | — |
| g-040 | return-01-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context, constraints | — |
| g-048 | return-01-29-0-active | zh | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-054 | return-01-29-1-rank | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-055 | return-01-29-1-rank | zh | direct | 29 | tool_sequence, reference, context | — |
| g-056 | return-01-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context, constraints | — |
| g-070 | return-02-9-0-rank | en | conversational | 9 | tool_sequence, decision, context | — |
| g-071 | return-02-9-0-rank | zh | direct | 9 | context, constraints | — |
| g-072 | return-02-9-0-rank | zh | conversational | 9 | tool_sequence, decision, context | — |
| g-073 | return-02-9-0-saved | en | direct | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-082 | return-02-9-1-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-086 | return-02-9-1-rank | en | conversational | 9 | tool_sequence, decision, context | — |
| g-087 | return-02-9-1-rank | zh | direct | 9 | context, constraints | — |
| g-088 | return-02-9-1-rank | zh | conversational | 9 | tool_sequence, decision, context | — |
| g-094 | return-02-9-1-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-102 | return-02-29-0-rank | en | conversational | 29 | tool_sequence, decision, context | — |
| g-104 | return-02-29-0-rank | zh | conversational | 29 | tool_sequence, decision, context | — |
| g-105 | return-02-29-0-saved | en | direct | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-114 | return-02-29-1-named | en | conversational | 29 | tool_sequence, reference | — |
| g-116 | return-02-29-1-named | zh | conversational | 29 | tool_sequence, reference | — |
| g-118 | return-02-29-1-rank | en | conversational | 29 | tool_sequence, decision, context | — |
| g-120 | return-02-29-1-rank | zh | conversational | 29 | tool_sequence, decision, context | — |
| g-126 | return-02-29-1-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-130 | return-03-9-0-named | en | conversational | 9 | tool_sequence, reference, context | — |
| g-134 | return-03-9-0-rank | en | conversational | 9 | tool_sequence, decision, context | — |
| g-150 | return-03-9-1-rank | en | conversational | 9 | tool_sequence, decision, context | — |
| g-162 | return-03-29-0-named | en | conversational | 29 | tool_sequence, reference | — |
| g-166 | return-03-29-0-rank | en | conversational | 29 | tool_sequence, decision, context | — |
| g-182 | return-03-29-1-rank | en | conversational | 29 | tool_sequence, decision, context | — |
| g-196 | return-04-9-0-named | zh | conversational | 9 | context | — |
| g-197 | return-04-9-0-rank | en | direct | 9 | tool_sequence | — |
| g-212 | return-04-9-1-named | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-213 | return-04-9-1-rank | en | direct | 9 | tool_sequence | — |
| g-220 | return-04-9-1-saved | zh | conversational | 9 | tool_sequence, context, cards | — |
| g-221 | return-04-9-1-active | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-222 | return-04-9-1-active | en | conversational | 9 | tool_sequence, reference | — |
| g-228 | return-04-29-0-named | zh | conversational | 29 | context | — |
| g-229 | return-04-29-0-rank | en | direct | 29 | tool_sequence | — |
| g-244 | return-04-29-1-named | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-245 | return-04-29-1-rank | en | direct | 29 | tool_sequence | — |
| g-253 | return-04-29-1-active | en | direct | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-257 | return-05-9-0-named | en | direct | 9 | tool_sequence, decision, context | — |
| g-259 | return-05-9-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-260 | return-05-9-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-263 | return-05-9-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-264 | return-05-9-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-267 | return-05-9-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-268 | return-05-9-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-269 | return-05-9-0-active | en | direct | 9 | tool_sequence, reference | — |
| g-270 | return-05-9-0-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-271 | return-05-9-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-272 | return-05-9-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-275 | return-05-9-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-276 | return-05-9-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-279 | return-05-9-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-280 | return-05-9-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-281 | return-05-9-1-saved | en | direct | 9 | context | — |
| g-283 | return-05-9-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-284 | return-05-9-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-285 | return-05-9-1-active | en | direct | 9 | tool_sequence, reference | — |
| g-287 | return-05-9-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-288 | return-05-9-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-289 | return-05-29-0-named | en | direct | 29 | tool_sequence, decision, context | — |
| g-291 | return-05-29-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-292 | return-05-29-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-295 | return-05-29-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-296 | return-05-29-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-299 | return-05-29-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-300 | return-05-29-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-301 | return-05-29-0-active | en | direct | 29 | tool_sequence, reference | — |
| g-302 | return-05-29-0-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-303 | return-05-29-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-304 | return-05-29-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-307 | return-05-29-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-308 | return-05-29-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-311 | return-05-29-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-312 | return-05-29-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-313 | return-05-29-1-saved | en | direct | 29 | context | — |
| g-315 | return-05-29-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-316 | return-05-29-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-317 | return-05-29-1-active | en | direct | 29 | tool_sequence, reference | — |
| g-319 | return-05-29-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-320 | return-05-29-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-326 | return-06-9-0-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-327 | return-06-9-0-rank | zh | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-328 | return-06-9-0-rank | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-330 | return-06-9-0-saved | en | conversational | 9 | tool_sequence, reference | — |
| g-334 | return-06-9-0-active | en | conversational | 9 | tool_sequence, decision | — |
| g-342 | return-06-9-1-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-343 | return-06-9-1-rank | zh | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-344 | return-06-9-1-rank | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-349 | return-06-9-1-active | en | direct | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-350 | return-06-9-1-active | en | conversational | 9 | tool_sequence, decision | — |
| g-352 | return-06-9-1-active | zh | conversational | 9 | context, protected | — |
| g-358 | return-06-29-0-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-359 | return-06-29-0-rank | zh | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-360 | return-06-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-366 | return-06-29-0-active | en | conversational | 29 | tool_sequence, decision | — |
| g-374 | return-06-29-1-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-375 | return-06-29-1-rank | zh | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-376 | return-06-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-381 | return-06-29-1-active | en | direct | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-382 | return-06-29-1-active | en | conversational | 29 | tool_sequence, decision | — |
| g-385 | return-07-9-0-named | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-386 | return-07-9-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-389 | return-07-9-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-390 | return-07-9-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-391 | return-07-9-0-rank | zh | direct | 9 | tool_sequence, decision, context | — |
| g-392 | return-07-9-0-rank | zh | conversational | 9 | tool_sequence, decision, context, constraints | — |
| g-393 | return-07-9-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-394 | return-07-9-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-397 | return-07-9-0-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-398 | return-07-9-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-400 | return-07-9-0-active | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-401 | return-07-9-1-named | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-402 | return-07-9-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-405 | return-07-9-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-406 | return-07-9-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-407 | return-07-9-1-rank | zh | direct | 9 | tool_sequence, decision, context | — |
| g-408 | return-07-9-1-rank | zh | conversational | 9 | tool_sequence, decision, context, constraints | — |
| g-409 | return-07-9-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-410 | return-07-9-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-413 | return-07-9-1-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-414 | return-07-9-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-417 | return-07-29-0-named | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-418 | return-07-29-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-421 | return-07-29-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-422 | return-07-29-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-423 | return-07-29-0-rank | zh | direct | 29 | tool_sequence, decision, context | — |
| g-424 | return-07-29-0-rank | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-425 | return-07-29-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-426 | return-07-29-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-429 | return-07-29-0-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-430 | return-07-29-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-432 | return-07-29-0-active | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-433 | return-07-29-1-named | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-434 | return-07-29-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-437 | return-07-29-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-438 | return-07-29-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-439 | return-07-29-1-rank | zh | direct | 29 | tool_sequence, decision, context | — |
| g-440 | return-07-29-1-rank | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-441 | return-07-29-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-442 | return-07-29-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-445 | return-07-29-1-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-446 | return-07-29-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-451 | return-08-9-0-named | zh | direct | 1 | tool_sequence | — |
| g-452 | return-08-9-0-named | zh | conversational | 1 | tool_sequence | — |
| g-455 | return-08-9-0-rank | zh | direct | 1 | tool_sequence | — |
| g-456 | return-08-9-0-rank | zh | conversational | 1 | tool_sequence | — |
| g-459 | return-08-9-0-saved | zh | direct | 1 | tool_sequence | — |
| g-460 | return-08-9-0-saved | zh | conversational | 1 | tool_sequence | — |
| g-462 | return-08-9-0-active | en | conversational | 9 | tool_sequence, reference | — |
| g-463 | return-08-9-0-active | zh | direct | 1 | tool_sequence | — |
| g-464 | return-08-9-0-active | zh | conversational | 1 | tool_sequence | — |
| g-466 | return-08-9-1-named | en | conversational | 9 | tool_sequence, decision | — |
| g-467 | return-08-9-1-named | zh | direct | 1 | tool_sequence | — |
| g-468 | return-08-9-1-named | zh | conversational | 1 | tool_sequence | — |
| g-471 | return-08-9-1-rank | zh | direct | 1 | tool_sequence | — |
| g-472 | return-08-9-1-rank | zh | conversational | 1 | tool_sequence | — |
| g-475 | return-08-9-1-saved | zh | direct | 1 | tool_sequence | — |
| g-476 | return-08-9-1-saved | zh | conversational | 1 | tool_sequence | — |
| g-477 | return-08-9-1-active | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-478 | return-08-9-1-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-479 | return-08-9-1-active | zh | direct | 1 | tool_sequence | — |
| g-480 | return-08-9-1-active | zh | conversational | 1 | tool_sequence | — |
| g-483 | return-08-29-0-named | zh | direct | 1 | tool_sequence | — |
| g-484 | return-08-29-0-named | zh | conversational | 1 | tool_sequence | — |
| g-487 | return-08-29-0-rank | zh | direct | 1 | tool_sequence | — |
| g-488 | return-08-29-0-rank | zh | conversational | 1 | tool_sequence | — |
| g-491 | return-08-29-0-saved | zh | direct | 1 | tool_sequence | — |
| g-492 | return-08-29-0-saved | zh | conversational | 1 | tool_sequence | — |
| g-495 | return-08-29-0-active | zh | direct | 1 | tool_sequence | — |
| g-496 | return-08-29-0-active | zh | conversational | 1 | tool_sequence | — |
| g-498 | return-08-29-1-named | en | conversational | 29 | tool_sequence, decision | — |
| g-499 | return-08-29-1-named | zh | direct | 1 | tool_sequence | — |
| g-500 | return-08-29-1-named | zh | conversational | 1 | tool_sequence | — |
| g-503 | return-08-29-1-rank | zh | direct | 1 | tool_sequence | — |
| g-504 | return-08-29-1-rank | zh | conversational | 1 | tool_sequence | — |
| g-507 | return-08-29-1-saved | zh | direct | 1 | tool_sequence | — |
| g-508 | return-08-29-1-saved | zh | conversational | 1 | tool_sequence | — |
| g-509 | return-08-29-1-active | en | direct | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-510 | return-08-29-1-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-511 | return-08-29-1-active | zh | direct | 1 | tool_sequence | — |
| g-512 | return-08-29-1-active | zh | conversational | 1 | tool_sequence | — |
| g-580 | return-10-9-0-named | zh | conversational | 9 | tool_sequence, context, cards, protected | — |
| g-581 | return-10-9-0-rank | en | direct | 9 | tool_sequence, reference, context | — |
| g-585 | return-10-9-0-saved | en | direct | 9 | tool_sequence, reference | — |
| g-587 | return-10-9-0-saved | zh | direct | 9 | tool_sequence, reference | — |
| g-589 | return-10-9-0-active | en | direct | 9 | tool_sequence, decision | — |
| g-590 | return-10-9-0-active | en | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-591 | return-10-9-0-active | zh | direct | 9 | tool_sequence, decision | — |
| g-592 | return-10-9-0-active | zh | conversational | 9 | tool_sequence, decision | — |
| g-596 | return-10-9-1-named | zh | conversational | 9 | context, constraints, protected | 9 |
| g-597 | return-10-9-1-rank | en | direct | 9 | tool_sequence, reference, context | — |
| g-605 | return-10-9-1-active | en | direct | 9 | tool_sequence, decision | — |
| g-606 | return-10-9-1-active | en | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-608 | return-10-9-1-active | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-612 | return-10-29-0-named | zh | conversational | 29 | tool_sequence, context, cards, protected | — |
| g-613 | return-10-29-0-rank | en | direct | 29 | tool_sequence, reference, context | — |
| g-617 | return-10-29-0-saved | en | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-621 | return-10-29-0-active | en | direct | 29 | tool_sequence, decision | — |
| g-622 | return-10-29-0-active | en | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-624 | return-10-29-0-active | zh | conversational | 29 | tool_sequence, decision | — |
| g-628 | return-10-29-1-named | zh | conversational | 29 | context, constraints, protected | 29 |
| g-629 | return-10-29-1-rank | en | direct | 29 | tool_sequence, reference, context | — |
| g-637 | return-10-29-1-active | en | direct | 29 | tool_sequence, decision | — |
| g-638 | return-10-29-1-active | en | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-640 | return-10-29-1-active | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-647 | return-11-9-0-rank | zh | direct | 9 | tool_sequence, reference, context | — |
| g-648 | return-11-9-0-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-654 | return-11-9-0-active | en | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-655 | return-11-9-0-active | zh | direct | 9 | decision | — |
| g-656 | return-11-9-0-active | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-663 | return-11-9-1-rank | zh | direct | 9 | tool_sequence, reference, context | — |
| g-664 | return-11-9-1-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-665 | return-11-9-1-saved | en | direct | 9 | tool_sequence, reference | — |
| g-679 | return-11-29-0-rank | zh | direct | 29 | tool_sequence, reference, context | — |
| g-680 | return-11-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-686 | return-11-29-0-active | en | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-687 | return-11-29-0-active | zh | direct | 29 | decision | — |
| g-688 | return-11-29-0-active | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-695 | return-11-29-1-rank | zh | direct | 29 | tool_sequence, reference, context | — |
| g-696 | return-11-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-697 | return-11-29-1-saved | en | direct | 29 | tool_sequence, reference | — |
| g-703 | return-11-29-1-active | zh | direct | 29 | decision | — |
| g-710 | return-12-9-0-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-711 | return-12-9-0-rank | zh | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-712 | return-12-9-0-rank | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-713 | return-12-9-0-saved | en | direct | 9 | tool_sequence, decision | — |
| g-715 | return-12-9-0-saved | zh | direct | 9 | tool_sequence, decision | — |
| g-718 | return-12-9-0-active | en | conversational | 9 | tool_sequence | — |
| g-726 | return-12-9-1-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-727 | return-12-9-1-rank | zh | direct | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-728 | return-12-9-1-rank | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-734 | return-12-9-1-active | en | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-742 | return-12-29-0-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-743 | return-12-29-0-rank | zh | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-744 | return-12-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-745 | return-12-29-0-saved | en | direct | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-747 | return-12-29-0-saved | zh | direct | 29 | tool_sequence, decision | — |
| g-750 | return-12-29-0-active | en | conversational | 29 | tool_sequence | — |
| g-758 | return-12-29-1-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-759 | return-12-29-1-rank | zh | direct | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-760 | return-12-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-761 | return-12-29-1-saved | en | direct | 29 | tool_sequence, context, cards | — |
| g-766 | return-12-29-1-active | en | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-774 | return-13-9-0-rank | en | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-776 | return-13-9-0-rank | zh | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-781 | return-13-9-0-active | en | direct | 9 | tool_sequence, reference | — |
| g-784 | return-13-9-0-active | zh | conversational | 9 | tool_sequence, reference | — |
| g-790 | return-13-9-1-rank | en | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-792 | return-13-9-1-rank | zh | conversational | 9 | tool_sequence, context, cards, constraints, protected | — |
| g-800 | return-13-9-1-active | zh | conversational | 9 | tool_sequence, reference | — |
| g-806 | return-13-29-0-rank | en | conversational | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-808 | return-13-29-0-rank | zh | conversational | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-816 | return-13-29-0-active | zh | conversational | 29 | tool_sequence, reference | — |
| g-822 | return-13-29-1-rank | en | conversational | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-824 | return-13-29-1-rank | zh | conversational | 29 | tool_sequence, context, cards, constraints, protected | — |
| g-832 | return-13-29-1-active | zh | conversational | 29 | tool_sequence, reference | — |
| g-833 | return-14-9-0-named | en | direct | 9 | tool_sequence, context, cards, protected | 9 |
| g-838 | return-14-9-0-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-839 | return-14-9-0-rank | zh | direct | 9 | context, constraints | — |
| g-840 | return-14-9-0-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-841 | return-14-9-0-saved | en | direct | 9 | context | — |
| g-845 | return-14-9-0-active | en | direct | 9 | tool_sequence, decision | — |
| g-846 | return-14-9-0-active | en | conversational | 9 | tool_sequence, decision | — |
| g-849 | return-14-9-1-named | en | direct | 9 | context, protected | — |
| g-854 | return-14-9-1-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-855 | return-14-9-1-rank | zh | direct | 9 | context, constraints | — |
| g-856 | return-14-9-1-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-861 | return-14-9-1-active | en | direct | 9 | tool_sequence, decision | — |
| g-862 | return-14-9-1-active | en | conversational | 9 | tool_sequence, decision | — |
| g-864 | return-14-9-1-active | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-865 | return-14-29-0-named | en | direct | 29 | tool_sequence, context, cards, protected | 29 |
| g-870 | return-14-29-0-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-872 | return-14-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context, constraints | — |
| g-873 | return-14-29-0-saved | en | direct | 29 | context | — |
| g-877 | return-14-29-0-active | en | direct | 29 | tool_sequence, decision | — |
| g-878 | return-14-29-0-active | en | conversational | 29 | tool_sequence, decision | — |
| g-881 | return-14-29-1-named | en | direct | 29 | context, protected | — |
| g-886 | return-14-29-1-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-888 | return-14-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context, constraints | — |
| g-893 | return-14-29-1-active | en | direct | 29 | tool_sequence, decision | — |
| g-894 | return-14-29-1-active | en | conversational | 29 | tool_sequence, decision | — |
| g-896 | return-14-29-1-active | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-902 | return-15-9-0-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-912 | return-15-9-0-active | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-918 | return-15-9-1-rank | en | conversational | 9 | tool_sequence, reference, context | — |
| g-921 | return-15-9-1-saved | en | direct | 9 | tool_sequence, reference | — |
| g-934 | return-15-29-0-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-944 | return-15-29-0-active | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-950 | return-15-29-1-rank | en | conversational | 29 | tool_sequence, reference, context | — |
| g-965 | return-16-9-0-rank | en | direct | 9 | tool_sequence, reference, context | — |
| g-969 | return-16-9-0-saved | en | direct | 9 | tool_sequence, decision | — |
| g-971 | return-16-9-0-saved | zh | direct | 9 | tool_sequence, decision | — |
| g-981 | return-16-9-1-rank | en | direct | 9 | tool_sequence, reference, context | — |
| g-989 | return-16-9-1-active | en | direct | 9 | tool_sequence, context, cards, constraints | — |
| g-997 | return-16-29-0-rank | en | direct | 29 | tool_sequence, reference, context | — |
| g-1001 | return-16-29-0-saved | en | direct | 29 | tool_sequence, decision | — |
| g-1003 | return-16-29-0-saved | zh | direct | 29 | tool_sequence, decision | — |
| g-1013 | return-16-29-1-rank | en | direct | 29 | tool_sequence, reference, context | — |
| g-1021 | return-16-29-1-active | en | direct | 29 | tool_sequence, context, cards, constraints | — |
| g-1028 | return-17-9-0-named | zh | conversational | 9 | context, constraints, protected | 9 |
| g-1031 | return-17-9-0-rank | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1032 | return-17-9-0-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1036 | return-17-9-0-saved | zh | conversational | 9 | tool_sequence, context, cards | — |
| g-1044 | return-17-9-1-named | zh | conversational | 9 | tool_sequence, context, cards, protected | — |
| g-1047 | return-17-9-1-rank | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1048 | return-17-9-1-rank | zh | conversational | 9 | tool_sequence, reference, context | — |
| g-1049 | return-17-9-1-saved | en | direct | 9 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1051 | return-17-9-1-saved | zh | direct | 9 | decision | — |
| g-1060 | return-17-29-0-named | zh | conversational | 29 | context, constraints, protected | 29 |
| g-1063 | return-17-29-0-rank | zh | direct | 29 | tool_sequence, reference, context | — |
| g-1064 | return-17-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-1068 | return-17-29-0-saved | zh | conversational | 29 | tool_sequence, context, cards | — |
| g-1076 | return-17-29-1-named | zh | conversational | 29 | tool_sequence, context, cards, protected | — |
| g-1079 | return-17-29-1-rank | zh | direct | 29 | tool_sequence, reference, context | — |
| g-1080 | return-17-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context | — |
| g-1081 | return-17-29-1-saved | en | direct | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1084 | return-17-29-1-saved | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1094 | return-18-9-0-rank | en | conversational | 9 | decision | — |
| g-1095 | return-18-9-0-rank | zh | direct | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1096 | return-18-9-0-rank | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1105 | return-18-9-1-named | en | direct | 9 | tool_sequence, reference, context | — |
| g-1107 | return-18-9-1-named | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1110 | return-18-9-1-rank | en | conversational | 9 | decision | — |
| g-1111 | return-18-9-1-rank | zh | direct | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1112 | return-18-9-1-rank | zh | conversational | 9 | tool_sequence, decision, context, cards, constraints | — |
| g-1118 | return-18-9-1-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1126 | return-18-29-0-rank | en | conversational | 29 | decision | — |
| g-1127 | return-18-29-0-rank | zh | direct | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1128 | return-18-29-0-rank | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1137 | return-18-29-1-named | en | direct | 29 | tool_sequence, reference, context | — |
| g-1139 | return-18-29-1-named | zh | direct | 29 | tool_sequence, reference | — |
| g-1142 | return-18-29-1-rank | en | conversational | 29 | decision | — |
| g-1143 | return-18-29-1-rank | zh | direct | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1144 | return-18-29-1-rank | zh | conversational | 29 | tool_sequence, decision, context, cards, constraints | — |
| g-1150 | return-18-29-1-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1158 | return-19-9-0-rank | en | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1159 | return-19-9-0-rank | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1160 | return-19-9-0-rank | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1166 | return-19-9-0-active | en | conversational | 9 | tool_sequence | — |
| g-1174 | return-19-9-1-rank | en | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1175 | return-19-9-1-rank | zh | direct | 9 | tool_sequence, reference, context | — |
| g-1176 | return-19-9-1-rank | zh | conversational | 9 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1182 | return-19-9-1-active | en | conversational | 9 | tool_sequence | — |
| g-1187 | return-19-29-0-named | zh | direct | 29 | tool_sequence | — |
| g-1190 | return-19-29-0-rank | en | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1191 | return-19-29-0-rank | zh | direct | 29 | tool_sequence, reference, context | — |
| g-1192 | return-19-29-0-rank | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1198 | return-19-29-0-active | en | conversational | 29 | tool_sequence | — |
| g-1206 | return-19-29-1-rank | en | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1207 | return-19-29-1-rank | zh | direct | 29 | tool_sequence, reference, context | — |
| g-1208 | return-19-29-1-rank | zh | conversational | 29 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1214 | return-19-29-1-active | en | conversational | 29 | tool_sequence | — |
| g-1222 | return-20-9-0-rank | en | conversational | 9 | reference | — |
| g-1223 | return-20-9-0-rank | zh | direct | 9 | context, constraints | — |
| g-1224 | return-20-9-0-rank | zh | conversational | 9 | reference | — |
| g-1226 | return-20-9-0-saved | en | conversational | 9 | tool_sequence, decision | — |
| g-1228 | return-20-9-0-saved | zh | conversational | 9 | tool_sequence, decision | — |
| g-1238 | return-20-9-1-rank | en | conversational | 9 | reference | — |
| g-1239 | return-20-9-1-rank | zh | direct | 9 | context, constraints | — |
| g-1240 | return-20-9-1-rank | zh | conversational | 9 | reference | — |
| g-1249 | return-20-29-0-named | en | direct | 29 | tool_sequence, context, cards, protected | — |
| g-1254 | return-20-29-0-rank | en | conversational | 29 | reference | — |
| g-1256 | return-20-29-0-rank | zh | conversational | 29 | reference | — |
| g-1258 | return-20-29-0-saved | en | conversational | 29 | tool_sequence, decision | — |
| g-1260 | return-20-29-0-saved | zh | conversational | 29 | tool_sequence, decision | — |
| g-1270 | return-20-29-1-rank | en | conversational | 29 | reference | — |
| g-1272 | return-20-29-1-rank | zh | conversational | 29 | reference | — |
| g-1286 | return-21-9-0-rank | en | conversational | 9 | reference | — |
| g-1294 | return-21-9-0-active | en | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-1296 | return-21-9-0-active | zh | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-1302 | return-21-9-1-rank | en | conversational | 9 | reference | — |
| g-1306 | return-21-9-1-saved | en | conversational | 9 | tool_sequence, decision | — |
| g-1314 | return-21-29-0-named | en | conversational | 29 | tool_sequence, reference, context | — |
| g-1318 | return-21-29-0-rank | en | conversational | 29 | reference | — |
| g-1326 | return-21-29-0-active | en | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-1328 | return-21-29-0-active | zh | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-1334 | return-21-29-1-rank | en | conversational | 29 | reference | — |
| g-1349 | return-22-9-0-rank | en | direct | 9 | tool_sequence, decision | — |
| g-1354 | return-22-9-0-saved | en | conversational | 9 | tool_sequence | — |
| g-1365 | return-22-9-1-rank | en | direct | 9 | tool_sequence, decision | — |
| g-1373 | return-22-9-1-active | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1381 | return-22-29-0-rank | en | direct | 29 | tool_sequence, decision | — |
| g-1386 | return-22-29-0-saved | en | conversational | 29 | tool_sequence | — |
| g-1397 | return-22-29-1-rank | en | direct | 29 | tool_sequence, decision | — |
| g-1405 | return-22-29-1-active | en | direct | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1411 | return-23-9-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1412 | return-23-9-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1413 | return-23-9-0-rank | en | direct | 9 | tool_sequence, decision | — |
| g-1415 | return-23-9-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1416 | return-23-9-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1419 | return-23-9-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1420 | return-23-9-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1421 | return-23-9-0-active | en | direct | 9 | tool_sequence, reference, context | — |
| g-1423 | return-23-9-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1424 | return-23-9-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1427 | return-23-9-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1428 | return-23-9-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1429 | return-23-9-1-rank | en | direct | 9 | tool_sequence, decision | — |
| g-1431 | return-23-9-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1432 | return-23-9-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1435 | return-23-9-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1436 | return-23-9-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1437 | return-23-9-1-active | en | direct | 9 | tool_sequence, reference, context | — |
| g-1439 | return-23-9-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1440 | return-23-9-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1443 | return-23-29-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1444 | return-23-29-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1445 | return-23-29-0-rank | en | direct | 29 | tool_sequence, decision | — |
| g-1447 | return-23-29-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1448 | return-23-29-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1451 | return-23-29-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1452 | return-23-29-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1455 | return-23-29-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1456 | return-23-29-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1459 | return-23-29-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-1460 | return-23-29-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-1461 | return-23-29-1-rank | en | direct | 29 | tool_sequence, decision | — |
| g-1463 | return-23-29-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-1464 | return-23-29-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-1467 | return-23-29-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-1468 | return-23-29-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-1471 | return-23-29-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-1472 | return-23-29-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-1478 | return-24-9-0-rank | en | conversational | 9 | tool_sequence | — |
| g-1479 | return-24-9-0-rank | zh | direct | 9 | tool_sequence, context, cards, constraints | — |
| g-1480 | return-24-9-0-rank | zh | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-1481 | return-24-9-0-saved | en | direct | 9 | tool_sequence, reference, context | — |
| g-1489 | return-24-9-1-named | en | direct | 9 | decision | — |
| g-1494 | return-24-9-1-rank | en | conversational | 9 | tool_sequence | — |
| g-1495 | return-24-9-1-rank | zh | direct | 9 | tool_sequence, context, cards, constraints | — |
| g-1496 | return-24-9-1-rank | zh | conversational | 9 | tool_sequence, context, cards, constraints | — |
| g-1497 | return-24-9-1-saved | en | direct | 9 | tool_sequence, context, cards | — |
| g-1501 | return-24-9-1-active | en | direct | 9 | tool_sequence, reference | — |
| g-1502 | return-24-9-1-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1510 | return-24-29-0-rank | en | conversational | 29 | tool_sequence | — |
| g-1511 | return-24-29-0-rank | zh | direct | 29 | tool_sequence, context, cards, constraints | — |
| g-1512 | return-24-29-0-rank | zh | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-1513 | return-24-29-0-saved | en | direct | 29 | tool_sequence, reference, context, cards, constraints | — |
| g-1521 | return-24-29-1-named | en | direct | 29 | decision | — |
| g-1526 | return-24-29-1-rank | en | conversational | 29 | tool_sequence | — |
| g-1527 | return-24-29-1-rank | zh | direct | 29 | tool_sequence, context, cards, constraints | — |
| g-1528 | return-24-29-1-rank | zh | conversational | 29 | tool_sequence, context, cards, constraints | — |
| g-1529 | return-24-29-1-saved | en | direct | 29 | context | — |
| g-1534 | return-24-29-1-active | en | conversational | 29 | tool_sequence, reference, context, cards, constraints | — |
