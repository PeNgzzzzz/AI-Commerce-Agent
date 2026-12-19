# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 24 | g-177 | Change the budget on this list to $73, everything else stays. | refine_search | treatment=literal goal=list | ask_clarification |
| Setup | Different follow-up tools | 8 | g-121 | On another note, could you show me your selection of belts? | search_products | treatment=literal goal=details | search_products → get_product_details |
| Ending | Unexpected question about topic | 8 | g-162 | Before we look for wallets, I'd like to resume my adjusted casual shoes search. I can pause T-shirts. Open the details of #1 from that search as well. | search_products → get_product_details | treatment=recall target=first goal=details | ask_clarification |
| Ending | Unexpected question about budget | 8 | g-296 | 袖扣我还在考虑，袜子也先暂停，这会儿单独挑一下电脑包。查完头两件哪件价格低，就帮我选哪件。 | search_products → choose_product | treatment=redirect target=last goal=price | ask_clarification |
| Ending | Other filter | 4 | g-007 | 吊带背心那边不用动，印度灯笼裤也放一放。重新单独给我查凉鞋吧。 | search_products | treatment=redirect target=last goal=list | search_products |
| Ending | Different price bound | 4 | g-018 | Let's pick up duffel bags at the point I left off. I haven't decided on bangles or flats yet. | search_products | treatment=redirect target=first goal=list | search_products |
| Ending | Unexpected question about details | 4 | g-129 | This is enough on track pants. I'd like my updated dupattas list back first and ties later. After that search, give me details on the first option. | search_products → get_product_details | treatment=recall target=middle goal=details | search_products → ask_clarification |
| Ending | Unexpected question about compare | 4 | g-227 | 看过毛衣了，请恢复上次找家居短裤用的最后条件。长筒袜等下再逛。找到后比较第三款和第一款。 | search_products → compare_products | treatment=recall target=middle goal=compare | search_products → ask_clarification |
| Ending | Choice or candidate group | 2 | g-354 | jackets can come last. Let's resume the last search I had for patiala pants instead of carrying on with briefs. I'd like you to select whichever is cheaper out of #2 and #1. | search_products → choose_product | treatment=recall target=middle goal=price | search_products → choose_product |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-007 | return-01-switch-4 | zh | direct | 4 | context | — |
| g-015 | return-01-switch-16 | zh | direct | 16 | context | — |
| g-018 | return-02-restore-4 | en | conversational | 4 | context, constraints, protected | — |
| g-026 | return-02-restore-16 | en | conversational | 16 | context, constraints, protected | — |
| g-055 | return-04-switch-4 | zh | direct | 4 | context | — |
| g-063 | return-04-switch-16 | zh | direct | 16 | context | — |
| g-084 | return-06-restore-4 | zh | conversational | 4 | context, constraints, protected | — |
| g-092 | return-06-restore-16 | zh | conversational | 16 | context, constraints, protected | — |
| g-121 | return-08-restore-16 | en | direct | 11 | tool_sequence | — |
| g-122 | return-08-restore-16 | en | conversational | 11 | tool_sequence | — |
| g-125 | return-08-switch-16 | en | direct | 11 | tool_sequence | — |
| g-126 | return-08-switch-16 | en | conversational | 11 | tool_sequence | — |
| g-129 | return-09-restore-4 | en | direct | 4 | tool_sequence, reference, context | — |
| g-137 | return-09-restore-16 | en | direct | 16 | tool_sequence, reference, context | — |
| g-146 | return-10-restore-4 | en | conversational | 4 | tool_sequence, reference, context | — |
| g-154 | return-10-restore-16 | en | conversational | 16 | tool_sequence, reference, context | — |
| g-162 | return-11-restore-4 | en | conversational | 4 | tool_sequence, reference, context, cards, constraints | — |
| g-170 | return-11-restore-16 | en | conversational | 16 | tool_sequence, reference, context, cards, constraints | — |
| g-177 | return-12-restore-4 | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-178 | return-12-restore-4 | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-181 | return-12-switch-4 | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-182 | return-12-switch-4 | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-185 | return-12-restore-16 | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-186 | return-12-restore-16 | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-189 | return-12-switch-16 | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-190 | return-12-switch-16 | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-227 | return-15-restore-4 | zh | direct | 4 | tool_sequence, reference, context | — |
| g-235 | return-15-restore-16 | zh | direct | 16 | tool_sequence, reference, context | — |
| g-258 | return-17-restore-4 | en | conversational | 4 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-266 | return-17-restore-16 | en | conversational | 16 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-274 | return-18-restore-4 | en | conversational | 4 | tool_sequence, reference, context, cards, constraints | — |
| g-282 | return-18-restore-16 | en | conversational | 16 | tool_sequence, reference, context, cards, constraints | — |
| g-296 | return-19-switch-4 | zh | conversational | 4 | tool_sequence, decision, context, cards, constraints | — |
| g-297 | return-19-restore-16 | en | direct | 7 | tool_sequence | — |
| g-298 | return-19-restore-16 | en | conversational | 7 | tool_sequence | — |
| g-301 | return-19-switch-16 | en | direct | 7 | tool_sequence | — |
| g-302 | return-19-switch-16 | en | conversational | 7 | tool_sequence | — |
| g-304 | return-19-switch-16 | zh | conversational | 16 | tool_sequence, decision, context, cards, constraints | — |
| g-321 | return-21-restore-4 | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-322 | return-21-restore-4 | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-325 | return-21-switch-4 | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-326 | return-21-switch-4 | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-327 | return-21-switch-4 | zh | direct | 4 | tool_sequence, decision, context, cards, constraints | — |
| g-329 | return-21-restore-16 | en | direct | 15 | tool_sequence, context, cards, constraints, protected | — |
| g-330 | return-21-restore-16 | en | conversational | 15 | tool_sequence, context, cards, constraints, protected | — |
| g-333 | return-21-switch-16 | en | direct | 15 | tool_sequence, context, cards, constraints, protected | — |
| g-334 | return-21-switch-16 | en | conversational | 15 | tool_sequence, context, cards, constraints, protected | — |
| g-335 | return-21-switch-16 | zh | direct | 16 | tool_sequence, decision, context, cards, constraints | — |
| g-337 | return-22-restore-4 | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-338 | return-22-restore-4 | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-341 | return-22-switch-4 | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-342 | return-22-switch-4 | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-345 | return-22-restore-16 | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-346 | return-22-restore-16 | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-349 | return-22-switch-16 | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-350 | return-22-switch-16 | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-354 | return-23-restore-4 | en | conversational | 4 | decision | — |
| g-355 | return-23-restore-4 | zh | direct | 4 | tool_sequence, decision, context, cards, constraints | — |
| g-357 | return-23-switch-4 | en | direct | 4 | tool_sequence, decision, context, cards, constraints | — |
| g-359 | return-23-switch-4 | zh | direct | 4 | tool_sequence, decision, context, cards, constraints | — |
| g-362 | return-23-restore-16 | en | conversational | 16 | decision | — |
| g-363 | return-23-restore-16 | zh | direct | 16 | tool_sequence, decision, context, cards, constraints | — |
| g-365 | return-23-switch-16 | en | direct | 16 | tool_sequence, decision, context, cards, constraints | — |
| g-367 | return-23-switch-16 | zh | direct | 16 | tool_sequence, decision, context, cards, constraints | — |
| g-370 | return-24-restore-4 | en | conversational | 4 | tool_sequence, decision, context | — |
| g-378 | return-24-restore-16 | en | conversational | 16 | tool_sequence, decision, context | — |
