# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 32 | g-033 | Switch to shopping for T-shirts. My budget for that is $70. | search_products | treatment=carry_budget goal=list | ask_clarification |
| Setup | Unexpected question about topic | 8 | g-081 | Switch to shopping for jeggings. My budget for that is $73. | search_products | treatment=carry_budget source=unknown goal=list | ask_clarification |
| Ending | Unexpected question about details | 4 | g-068 | 之前的搜索从最新的那份算第一份，调出第二份给我看里面第三款的详情。 | search_products → get_product_details | treatment=recall saved_rank=second goal=details | search_products → ask_clarification |
| Ending | Product reference | 4 | g-150 | Open the third search back, counting the one I just left as number one. Compare #2 and #3 on it. | search_products → compare_products | treatment=recall saved_rank=third goal=compare | search_products → compare_products |
| Ending | Unexpected question about topic | 2 | g-052 | 切回当前这次之前的上一次查询，再打开那里的第二个商品看看。 | search_products → get_product_details | treatment=recall saved_rank=unknown goal=details | ask_clarification |
| Ending | Different category | 2 | g-146 | Open the last search I left. Put its results #2 and #3 side by side. | search_products → compare_products | treatment=recall saved_rank=second goal=compare | search_products → compare_products |
| Ending | Different first tool | 2 | g-148 | 打开我刚离开的那份查询，把里面的第2项和第3项放在一起比较。 | search_products → compare_products | treatment=literal goal=compare | compare_products |
| Ending | Unexpected question about compare | 2 | g-166 | Count my saved searches from the newest and open the fourth one. Compare the first and third results. | search_products → compare_products | treatment=recall saved_rank=fourth goal=compare | search_products → ask_clarification |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-033 | saved-03-oldest-base | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-034 | saved-03-oldest-base | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-037 | saved-03-unknown-base | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-038 | saved-03-unknown-base | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-041 | saved-03-oldest-rotate | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-042 | saved-03-oldest-rotate | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-045 | saved-03-unknown-rotate | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-046 | saved-03-unknown-rotate | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-049 | saved-04-previous-base | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-050 | saved-04-previous-base | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-052 | saved-04-previous-base | zh | conversational | 16 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-053 | saved-04-third-base | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 16 |
| g-054 | saved-04-third-base | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-057 | saved-04-previous-rotate | en | direct | 11 | tool_sequence, context, cards, constraints, protected | 16 |
| g-058 | saved-04-previous-rotate | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | 16 |
| g-060 | saved-04-previous-rotate | zh | conversational | 16 | tool_sequence, reference, context, cards, constraints | — |
| g-061 | saved-04-third-rotate | en | direct | 11 | tool_sequence, context, cards, constraints, protected | 16 |
| g-062 | saved-04-third-rotate | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | 16 |
| g-068 | saved-05-second-base | zh | conversational | 16 | tool_sequence, reference, context | — |
| g-072 | saved-05-fourth-base | zh | conversational | 16 | tool_sequence, reference, context | — |
| g-076 | saved-05-second-rotate | zh | conversational | 16 | tool_sequence, reference, context | — |
| g-080 | saved-05-fourth-rotate | zh | conversational | 16 | tool_sequence, reference, context | — |
| g-081 | saved-06-oldest-base | en | direct | 8 | tool_sequence, context, cards, constraints, protected | 16 |
| g-082 | saved-06-oldest-base | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | 16 |
| g-085 | saved-06-unknown-base | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-086 | saved-06-unknown-base | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-089 | saved-06-oldest-rotate | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 4, 16 |
| g-090 | saved-06-oldest-rotate | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 4, 16 |
| g-093 | saved-06-unknown-rotate | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 4 |
| g-094 | saved-06-unknown-rotate | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 4 |
| g-129 | saved-09-oldest-base | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 16 |
| g-130 | saved-09-oldest-base | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 16 |
| g-133 | saved-09-unknown-base | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-134 | saved-09-unknown-base | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-137 | saved-09-oldest-rotate | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-138 | saved-09-oldest-rotate | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-141 | saved-09-unknown-rotate | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-142 | saved-09-unknown-rotate | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-146 | saved-10-previous-base | en | conversational | 16 | context, constraints | — |
| g-148 | saved-10-previous-base | zh | conversational | 16 | tool_sequence, reference, context, constraints | — |
| g-150 | saved-10-third-base | en | conversational | 16 | reference | — |
| g-154 | saved-10-previous-rotate | en | conversational | 16 | context, constraints | — |
| g-156 | saved-10-previous-rotate | zh | conversational | 16 | tool_sequence, reference, context, constraints | — |
| g-158 | saved-10-third-rotate | en | conversational | 16 | reference | — |
| g-162 | saved-11-second-base | en | conversational | 16 | reference | — |
| g-166 | saved-11-fourth-base | en | conversational | 16 | tool_sequence, reference, context | — |
| g-170 | saved-11-second-rotate | en | conversational | 16 | reference | — |
| g-174 | saved-11-fourth-rotate | en | conversational | 16 | tool_sequence, reference, context | — |
| g-177 | saved-12-oldest-base | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-178 | saved-12-oldest-base | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-181 | saved-12-unknown-base | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-182 | saved-12-unknown-base | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-185 | saved-12-oldest-rotate | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-186 | saved-12-oldest-rotate | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-189 | saved-12-unknown-rotate | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-190 | saved-12-unknown-rotate | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
