# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 1040 | g-001 | Please make an independent search for duffel bags as well. I have $64 for this part of my shopping. | search_products | treatment=literal goal=list | ask_clarification |
| Setup | Different first tool | 440 | g-041 | Back to the list that's still on display, show a comparison between the listings at #3 and #2. | compare_products | treatment=recall saved_rank=previous goal=compare | search_products → compare_products |
| Setup | Unexpected question about topic | 80 | g-361 | Back to the list that's still on display, choose the one that costs less out of #3 and #1. | choose_product | treatment=recall saved_rank=third goal=price | ask_clarification |
| Setup | Unexpected question about compare | 40 | g-703 | 再看一眼没换过的这批，在第1件和第3件里，给我挑单价低的。 | choose_product | treatment=literal goal=price | show_more → ask_clarification |
| Ending | Unexpected question about topic | 14 | g-007 | 把当前这次排除，从近往远数第一次搜索请原样恢复，带上筛选。就在恢复的那一页，请调出第一款的完整商品描述。 | search_products → get_product_details | treatment=recall saved_rank=unknown goal=details | ask_clarification |
| Ending | Missing clarification for an unavailable search | 10 | g-271 | 给我调份手链的清单看看如何？专门从我过去查这个品类的记录中取出价格上限，其他不留。在这次搜索返回的页面里，把第3款列出来的商品信息都给我看。 | ask_clarification | treatment=carry_budget goal=details | search_products → get_product_details |
| Ending | Unexpected question about budget | 8 | g-419 | 男士贴身平角裤、吊坠都可以下周再买。当下我想看纱丽。这一次搁置存过的条件，重新限价49美元，不要其他限制。 | search_products | treatment=redirect target=last goal=list | ask_clarification |
| Ending | Different price bound | 6 | g-276 | 清单的下一项我想让你展示手链。我这次就要沿用现在这个页面上正生效的最高金额。查到那些结果之后，咱们详细比一下第1款跟第2款。 | search_products → compare_products | treatment=literal goal=rating | search_products → compare_products → choose_product |
| Ending | Unexpected question about compare | 6 | g-1537 | I want to see sunglasses right away. Please leave jeans and track pants alone for now. Make this search independent of all the others. Just keep prices down to $69 or less. As soon as you have a list for me, show me everything listed for item #3. | search_products → get_product_details | treatment=redirect target=first goal=price | search_products → ask_clarification |
| Ending | Unexpected question about details | 4 | g-408 | 在我想找回的那份旧清单上，咱们仔细看看第2款的详情。撇开我正看的搜索，倒着数到第3份结果，全部用回它当时的条件。 | search_products → get_product_details | treatment=recall saved_rank=second goal=details | search_products → ask_clarification |
| Ending | Different first tool | 2 | g-487 | 跳过现在这个页面，按保存的搜索从新到旧选第1份，所有设置都照旧。等那份旧清单重新出现，帮忙说说第3款与第1款之间的差别。 | search_products → compare_products | treatment=literal goal=unsure | show_more |
| Ending | Different category | 2 | g-1768 | 按我要调回的结果里的商品位置，第三款跟第二款这两个你能挑便宜的给我吗？别把这次算进去，按搜索记录从近到远，把第三次照原样打开。 | search_products → choose_product | treatment=recall saved_rank=previous goal=price | search_products → choose_product → get_product_details |
| Ending | Different availability filter | 1 | g-597 | We'll sort out kurtas tomorrow. Can we do accessory gift sets today and leave flip flops until the weekend? Clear everything I had set before. For this request the only limit is $66, inclusive. And within the list you get from that search, looking at item #2 and item #1, go with whichever costs less. | search_products → choose_product | treatment=recall target=middle goal=price | search_products → choose_product |
| Ending | Different follow-up tools | 1 | g-1151 | 给我找点睡裙让我选选好吗？恢复上次选这一类的时候用过的最高价，其他限制我都不要。之后在搜到的清单里，能不能看看第1款对第2款的分项比较？ | search_products → compare_products | treatment=carry_budget source=saved goal=price | search_products → compare_products → choose_product → get_product_details |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-001 | return-01-11-0-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-002 | return-01-11-0-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-005 | return-01-11-0-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-006 | return-01-11-0-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-007 | return-01-11-0-rank | zh | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-009 | return-01-11-0-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-010 | return-01-11-0-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-013 | return-01-11-0-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-014 | return-01-11-0-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-017 | return-01-11-0-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-018 | return-01-11-0-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-021 | return-01-11-1-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-022 | return-01-11-1-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-025 | return-01-11-1-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-026 | return-01-11-1-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-027 | return-01-11-1-rank | zh | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-029 | return-01-11-1-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-030 | return-01-11-1-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-033 | return-01-11-1-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-034 | return-01-11-1-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-037 | return-01-11-1-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-038 | return-01-11-1-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-041 | return-01-31-0-named | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-042 | return-01-31-0-named | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-043 | return-01-31-0-named | zh | direct | 27 | tool_sequence, decision, cards, constraints | — |
| g-044 | return-01-31-0-named | zh | conversational | 27 | tool_sequence, decision, cards, constraints | — |
| g-045 | return-01-31-0-rank | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-046 | return-01-31-0-rank | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-047 | return-01-31-0-rank | zh | direct | 27 | tool_sequence, decision, cards, constraints | — |
| g-048 | return-01-31-0-rank | zh | conversational | 27 | tool_sequence, decision, cards, constraints | — |
| g-049 | return-01-31-0-saved | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-050 | return-01-31-0-saved | en | conversational | 15 | tool_sequence, reference, context, constraints | 31 |
| g-051 | return-01-31-0-saved | zh | direct | 27 | tool_sequence, decision, cards, constraints | — |
| g-052 | return-01-31-0-saved | zh | conversational | 27 | tool_sequence, decision, cards, constraints | — |
| g-053 | return-01-31-0-active | en | direct | 15 | tool_sequence, reference, context, constraints | 31 |
| g-054 | return-01-31-0-active | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-055 | return-01-31-0-active | zh | direct | 27 | tool_sequence, decision, cards, constraints | — |
| g-056 | return-01-31-0-active | zh | conversational | 27 | tool_sequence, decision, cards, constraints | — |
| g-057 | return-01-31-0-fresh | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-058 | return-01-31-0-fresh | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-059 | return-01-31-0-fresh | zh | direct | 27 | tool_sequence, decision, cards, constraints | — |
| g-060 | return-01-31-0-fresh | zh | conversational | 27 | tool_sequence, decision, cards, constraints | — |
| g-061 | return-01-31-1-named | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-062 | return-01-31-1-named | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-063 | return-01-31-1-named | zh | direct | 27 | tool_sequence, decision, cards, constraints | — |
| g-064 | return-01-31-1-named | zh | conversational | 27 | tool_sequence, decision, cards, constraints | — |
| g-065 | return-01-31-1-rank | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-066 | return-01-31-1-rank | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-067 | return-01-31-1-rank | zh | direct | 27 | tool_sequence, decision, cards, constraints | — |
| g-068 | return-01-31-1-rank | zh | conversational | 27 | tool_sequence, decision, cards, constraints | — |
| g-069 | return-01-31-1-saved | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-070 | return-01-31-1-saved | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-071 | return-01-31-1-saved | zh | direct | 27 | tool_sequence, decision, cards, constraints | — |
| g-072 | return-01-31-1-saved | zh | conversational | 27 | tool_sequence, decision, cards, constraints | — |
| g-073 | return-01-31-1-active | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-074 | return-01-31-1-active | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-075 | return-01-31-1-active | zh | direct | 27 | tool_sequence, decision, cards, constraints | — |
| g-076 | return-01-31-1-active | zh | conversational | 27 | tool_sequence, decision, cards, constraints | — |
| g-077 | return-01-31-1-fresh | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-078 | return-01-31-1-fresh | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-079 | return-01-31-1-fresh | zh | direct | 27 | tool_sequence, decision, cards, constraints | — |
| g-080 | return-01-31-1-fresh | zh | conversational | 27 | tool_sequence, decision, cards, constraints | — |
| g-081 | return-02-11-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-082 | return-02-11-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-083 | return-02-11-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-084 | return-02-11-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-085 | return-02-11-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-086 | return-02-11-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-087 | return-02-11-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-088 | return-02-11-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-089 | return-02-11-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-090 | return-02-11-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-091 | return-02-11-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-092 | return-02-11-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-093 | return-02-11-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-094 | return-02-11-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-095 | return-02-11-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-096 | return-02-11-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-097 | return-02-11-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-098 | return-02-11-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-099 | return-02-11-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-100 | return-02-11-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-101 | return-02-11-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-102 | return-02-11-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-103 | return-02-11-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-104 | return-02-11-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-105 | return-02-11-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-106 | return-02-11-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-107 | return-02-11-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-108 | return-02-11-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-109 | return-02-11-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-110 | return-02-11-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-111 | return-02-11-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-112 | return-02-11-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-113 | return-02-11-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-114 | return-02-11-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-115 | return-02-11-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-116 | return-02-11-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-117 | return-02-11-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-118 | return-02-11-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-119 | return-02-11-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-120 | return-02-11-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-121 | return-02-31-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-122 | return-02-31-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-123 | return-02-31-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-124 | return-02-31-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-125 | return-02-31-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-126 | return-02-31-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-127 | return-02-31-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-128 | return-02-31-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-129 | return-02-31-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-130 | return-02-31-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-131 | return-02-31-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-132 | return-02-31-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-133 | return-02-31-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-134 | return-02-31-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-135 | return-02-31-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-136 | return-02-31-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-137 | return-02-31-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-138 | return-02-31-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-139 | return-02-31-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-140 | return-02-31-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-141 | return-02-31-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-142 | return-02-31-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-143 | return-02-31-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-144 | return-02-31-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-145 | return-02-31-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-146 | return-02-31-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-147 | return-02-31-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-148 | return-02-31-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-149 | return-02-31-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-150 | return-02-31-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-151 | return-02-31-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-152 | return-02-31-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-153 | return-02-31-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-154 | return-02-31-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-155 | return-02-31-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-156 | return-02-31-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-157 | return-02-31-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-158 | return-02-31-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-159 | return-02-31-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-160 | return-02-31-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-161 | return-03-11-0-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-162 | return-03-11-0-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-163 | return-03-11-0-named | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-164 | return-03-11-0-named | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-165 | return-03-11-0-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-166 | return-03-11-0-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-167 | return-03-11-0-rank | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-168 | return-03-11-0-rank | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-169 | return-03-11-0-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-170 | return-03-11-0-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-171 | return-03-11-0-saved | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-172 | return-03-11-0-saved | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-173 | return-03-11-0-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-174 | return-03-11-0-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-175 | return-03-11-0-active | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-176 | return-03-11-0-active | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-177 | return-03-11-0-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-178 | return-03-11-0-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-179 | return-03-11-0-fresh | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-180 | return-03-11-0-fresh | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-181 | return-03-11-1-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-182 | return-03-11-1-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-183 | return-03-11-1-named | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-184 | return-03-11-1-named | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-185 | return-03-11-1-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-186 | return-03-11-1-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-187 | return-03-11-1-rank | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-188 | return-03-11-1-rank | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-189 | return-03-11-1-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-190 | return-03-11-1-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-191 | return-03-11-1-saved | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-192 | return-03-11-1-saved | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-193 | return-03-11-1-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-194 | return-03-11-1-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-195 | return-03-11-1-active | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-196 | return-03-11-1-active | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-197 | return-03-11-1-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-198 | return-03-11-1-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-199 | return-03-11-1-fresh | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-200 | return-03-11-1-fresh | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-201 | return-03-31-0-named | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-202 | return-03-31-0-named | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-203 | return-03-31-0-named | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-204 | return-03-31-0-named | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-205 | return-03-31-0-rank | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-206 | return-03-31-0-rank | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-207 | return-03-31-0-rank | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-208 | return-03-31-0-rank | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-209 | return-03-31-0-saved | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-210 | return-03-31-0-saved | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-211 | return-03-31-0-saved | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-212 | return-03-31-0-saved | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-213 | return-03-31-0-active | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-214 | return-03-31-0-active | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-215 | return-03-31-0-active | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-216 | return-03-31-0-active | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-217 | return-03-31-0-fresh | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-218 | return-03-31-0-fresh | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-219 | return-03-31-0-fresh | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-220 | return-03-31-0-fresh | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-221 | return-03-31-1-named | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-222 | return-03-31-1-named | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-223 | return-03-31-1-named | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-224 | return-03-31-1-named | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-225 | return-03-31-1-rank | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-226 | return-03-31-1-rank | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-227 | return-03-31-1-rank | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-228 | return-03-31-1-rank | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-229 | return-03-31-1-saved | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-230 | return-03-31-1-saved | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-231 | return-03-31-1-saved | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-232 | return-03-31-1-saved | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-233 | return-03-31-1-active | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-234 | return-03-31-1-active | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-235 | return-03-31-1-active | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-236 | return-03-31-1-active | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-237 | return-03-31-1-fresh | en | direct | 15 | tool_sequence, reference, context, constraints | — |
| g-238 | return-03-31-1-fresh | en | conversational | 15 | tool_sequence, reference, context, constraints | — |
| g-239 | return-03-31-1-fresh | zh | direct | 30 | tool_sequence, decision, compare_products | — |
| g-240 | return-03-31-1-fresh | zh | conversational | 30 | tool_sequence, decision, compare_products | — |
| g-241 | return-04-11-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-242 | return-04-11-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-245 | return-04-11-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-246 | return-04-11-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-247 | return-04-11-0-rank | zh | direct | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-249 | return-04-11-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-250 | return-04-11-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-251 | return-04-11-0-saved | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-253 | return-04-11-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-254 | return-04-11-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-257 | return-04-11-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-258 | return-04-11-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-261 | return-04-11-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-262 | return-04-11-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-265 | return-04-11-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-266 | return-04-11-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-267 | return-04-11-1-rank | zh | direct | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-269 | return-04-11-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-270 | return-04-11-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-271 | return-04-11-1-saved | zh | direct | 11 | tool_sequence, context, cards | — |
| g-273 | return-04-11-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-274 | return-04-11-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-276 | return-04-11-1-active | zh | conversational | 11 | tool_sequence, reference, context, protected | — |
| g-277 | return-04-11-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-278 | return-04-11-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-281 | return-04-31-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-282 | return-04-31-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-283 | return-04-31-0-named | zh | direct | 18 | tool_sequence, reference, context | — |
| g-284 | return-04-31-0-named | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-285 | return-04-31-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-286 | return-04-31-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-287 | return-04-31-0-rank | zh | direct | 18 | tool_sequence, reference, context | — |
| g-288 | return-04-31-0-rank | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-289 | return-04-31-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-290 | return-04-31-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-291 | return-04-31-0-saved | zh | direct | 18 | tool_sequence, reference, context | — |
| g-292 | return-04-31-0-saved | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-293 | return-04-31-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-294 | return-04-31-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-295 | return-04-31-0-active | zh | direct | 18 | tool_sequence, reference, context | — |
| g-296 | return-04-31-0-active | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-297 | return-04-31-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-298 | return-04-31-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-299 | return-04-31-0-fresh | zh | direct | 18 | tool_sequence, reference, context | — |
| g-300 | return-04-31-0-fresh | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-301 | return-04-31-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-302 | return-04-31-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-303 | return-04-31-1-named | zh | direct | 18 | tool_sequence, reference, context | — |
| g-304 | return-04-31-1-named | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-305 | return-04-31-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-306 | return-04-31-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-307 | return-04-31-1-rank | zh | direct | 18 | tool_sequence, reference, context | — |
| g-308 | return-04-31-1-rank | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-309 | return-04-31-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-310 | return-04-31-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-311 | return-04-31-1-saved | zh | direct | 18 | tool_sequence, reference, context | — |
| g-312 | return-04-31-1-saved | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-313 | return-04-31-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-314 | return-04-31-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-315 | return-04-31-1-active | zh | direct | 18 | tool_sequence, reference, context | — |
| g-316 | return-04-31-1-active | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-317 | return-04-31-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-318 | return-04-31-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-319 | return-04-31-1-fresh | zh | direct | 18 | tool_sequence, reference, context | — |
| g-320 | return-04-31-1-fresh | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-323 | return-05-11-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-324 | return-05-11-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-327 | return-05-11-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-328 | return-05-11-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-331 | return-05-11-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-332 | return-05-11-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-335 | return-05-11-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-336 | return-05-11-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-339 | return-05-11-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-340 | return-05-11-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-343 | return-05-11-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-344 | return-05-11-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-347 | return-05-11-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-348 | return-05-11-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-351 | return-05-11-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-352 | return-05-11-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-355 | return-05-11-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-356 | return-05-11-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-359 | return-05-11-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-360 | return-05-11-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-361 | return-05-31-0-named | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-362 | return-05-31-0-named | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-363 | return-05-31-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-364 | return-05-31-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-365 | return-05-31-0-rank | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-366 | return-05-31-0-rank | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-367 | return-05-31-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-368 | return-05-31-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-369 | return-05-31-0-saved | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-370 | return-05-31-0-saved | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-371 | return-05-31-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-372 | return-05-31-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-373 | return-05-31-0-active | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-374 | return-05-31-0-active | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-375 | return-05-31-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-376 | return-05-31-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-377 | return-05-31-0-fresh | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-378 | return-05-31-0-fresh | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-379 | return-05-31-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-380 | return-05-31-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-381 | return-05-31-1-named | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-382 | return-05-31-1-named | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-383 | return-05-31-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-384 | return-05-31-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-385 | return-05-31-1-rank | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-386 | return-05-31-1-rank | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-387 | return-05-31-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-388 | return-05-31-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-389 | return-05-31-1-saved | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-390 | return-05-31-1-saved | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-391 | return-05-31-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-392 | return-05-31-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-393 | return-05-31-1-active | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-394 | return-05-31-1-active | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-395 | return-05-31-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-396 | return-05-31-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-397 | return-05-31-1-fresh | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-398 | return-05-31-1-fresh | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-399 | return-05-31-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-400 | return-05-31-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-401 | return-06-11-0-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-402 | return-06-11-0-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-404 | return-06-11-0-named | zh | conversational | 11 | tool_sequence, context, cards, protected | — |
| g-405 | return-06-11-0-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-406 | return-06-11-0-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-408 | return-06-11-0-rank | zh | conversational | 11 | tool_sequence, reference, context, constraints, protected | 11 |
| g-409 | return-06-11-0-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | 11 |
| g-410 | return-06-11-0-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-411 | return-06-11-0-saved | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-413 | return-06-11-0-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-414 | return-06-11-0-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-417 | return-06-11-0-fresh | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-418 | return-06-11-0-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-419 | return-06-11-0-fresh | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-421 | return-06-11-1-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-422 | return-06-11-1-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-424 | return-06-11-1-named | zh | conversational | 11 | tool_sequence, context, constraints, protected | 11 |
| g-425 | return-06-11-1-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-426 | return-06-11-1-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-428 | return-06-11-1-rank | zh | conversational | 11 | tool_sequence, reference, context, constraints, protected | 11 |
| g-429 | return-06-11-1-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-430 | return-06-11-1-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-431 | return-06-11-1-saved | zh | direct | 11 | tool_sequence, context, cards, protected | — |
| g-433 | return-06-11-1-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-434 | return-06-11-1-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-436 | return-06-11-1-active | zh | conversational | 11 | tool_sequence, decision, context, cards, constraints | — |
| g-437 | return-06-11-1-fresh | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-438 | return-06-11-1-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-439 | return-06-11-1-fresh | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-441 | return-06-31-0-named | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-442 | return-06-31-0-named | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-444 | return-06-31-0-named | zh | conversational | 31 | tool_sequence, context, cards, protected | — |
| g-445 | return-06-31-0-rank | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-446 | return-06-31-0-rank | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-448 | return-06-31-0-rank | zh | conversational | 31 | tool_sequence, reference, context, constraints, protected | 31 |
| g-449 | return-06-31-0-saved | en | direct | 7 | tool_sequence, decision, context, cards, constraints | 31 |
| g-450 | return-06-31-0-saved | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-451 | return-06-31-0-saved | zh | direct | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-453 | return-06-31-0-active | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-454 | return-06-31-0-active | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-457 | return-06-31-0-fresh | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-458 | return-06-31-0-fresh | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-459 | return-06-31-0-fresh | zh | direct | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-461 | return-06-31-1-named | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-462 | return-06-31-1-named | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-464 | return-06-31-1-named | zh | conversational | 31 | tool_sequence, context, constraints, protected | 31 |
| g-465 | return-06-31-1-rank | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-466 | return-06-31-1-rank | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-468 | return-06-31-1-rank | zh | conversational | 31 | tool_sequence, reference, context, constraints, protected | 31 |
| g-469 | return-06-31-1-saved | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-470 | return-06-31-1-saved | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-471 | return-06-31-1-saved | zh | direct | 31 | tool_sequence, context, cards, protected | — |
| g-473 | return-06-31-1-active | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-474 | return-06-31-1-active | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-476 | return-06-31-1-active | zh | conversational | 31 | tool_sequence, decision, context, cards, constraints | — |
| g-477 | return-06-31-1-fresh | en | direct | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-478 | return-06-31-1-fresh | en | conversational | 7 | tool_sequence, decision, context, cards, constraints | — |
| g-479 | return-06-31-1-fresh | zh | direct | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-481 | return-07-11-0-named | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-482 | return-07-11-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-485 | return-07-11-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-486 | return-07-11-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-487 | return-07-11-0-rank | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-489 | return-07-11-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-490 | return-07-11-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-493 | return-07-11-0-active | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-494 | return-07-11-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-497 | return-07-11-0-fresh | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-498 | return-07-11-0-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-501 | return-07-11-1-named | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-502 | return-07-11-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-505 | return-07-11-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-506 | return-07-11-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-507 | return-07-11-1-rank | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-509 | return-07-11-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-510 | return-07-11-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-513 | return-07-11-1-active | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-514 | return-07-11-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-517 | return-07-11-1-fresh | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-518 | return-07-11-1-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-521 | return-07-31-0-named | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-522 | return-07-31-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-523 | return-07-31-0-named | zh | direct | 12 | tool_sequence, reference, cards, constraints | — |
| g-524 | return-07-31-0-named | zh | conversational | 12 | tool_sequence, reference, cards, constraints | — |
| g-525 | return-07-31-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-526 | return-07-31-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-527 | return-07-31-0-rank | zh | direct | 12 | tool_sequence, reference, cards, constraints | — |
| g-528 | return-07-31-0-rank | zh | conversational | 12 | tool_sequence, reference, cards, constraints | — |
| g-529 | return-07-31-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-530 | return-07-31-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-531 | return-07-31-0-saved | zh | direct | 12 | tool_sequence, reference, cards, constraints | — |
| g-532 | return-07-31-0-saved | zh | conversational | 12 | tool_sequence, reference, cards, constraints | — |
| g-533 | return-07-31-0-active | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-534 | return-07-31-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-535 | return-07-31-0-active | zh | direct | 12 | tool_sequence, reference, cards, constraints | — |
| g-536 | return-07-31-0-active | zh | conversational | 12 | tool_sequence, reference, cards, constraints | — |
| g-537 | return-07-31-0-fresh | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-538 | return-07-31-0-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-539 | return-07-31-0-fresh | zh | direct | 12 | tool_sequence, reference, cards, constraints | — |
| g-540 | return-07-31-0-fresh | zh | conversational | 12 | tool_sequence, reference, cards, constraints | — |
| g-541 | return-07-31-1-named | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-542 | return-07-31-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-543 | return-07-31-1-named | zh | direct | 12 | tool_sequence, reference, context | — |
| g-544 | return-07-31-1-named | zh | conversational | 12 | tool_sequence, reference, context | — |
| g-545 | return-07-31-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-546 | return-07-31-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-547 | return-07-31-1-rank | zh | direct | 12 | tool_sequence, reference, context | — |
| g-548 | return-07-31-1-rank | zh | conversational | 12 | tool_sequence, reference, context | — |
| g-549 | return-07-31-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-550 | return-07-31-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-551 | return-07-31-1-saved | zh | direct | 12 | tool_sequence, reference, context | — |
| g-552 | return-07-31-1-saved | zh | conversational | 12 | tool_sequence, reference, context | — |
| g-553 | return-07-31-1-active | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-554 | return-07-31-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-555 | return-07-31-1-active | zh | direct | 12 | tool_sequence, reference, context | — |
| g-556 | return-07-31-1-active | zh | conversational | 12 | tool_sequence, reference, context | — |
| g-557 | return-07-31-1-fresh | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-558 | return-07-31-1-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-559 | return-07-31-1-fresh | zh | direct | 12 | tool_sequence, reference, context | — |
| g-560 | return-07-31-1-fresh | zh | conversational | 12 | tool_sequence, reference, context | — |
| g-563 | return-08-11-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-564 | return-08-11-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-567 | return-08-11-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-568 | return-08-11-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-571 | return-08-11-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-572 | return-08-11-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-575 | return-08-11-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-576 | return-08-11-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-577 | return-08-11-0-fresh | en | direct | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-579 | return-08-11-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-580 | return-08-11-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-583 | return-08-11-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-584 | return-08-11-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-587 | return-08-11-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-588 | return-08-11-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-591 | return-08-11-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-592 | return-08-11-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-595 | return-08-11-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-596 | return-08-11-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-597 | return-08-11-1-fresh | en | direct | 11 | context | — |
| g-599 | return-08-11-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-600 | return-08-11-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-601 | return-08-31-0-named | en | direct | 28 | tool_sequence, decision, context, constraints | — |
| g-602 | return-08-31-0-named | en | conversational | 28 | tool_sequence, decision, context, constraints | — |
| g-603 | return-08-31-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-604 | return-08-31-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-605 | return-08-31-0-rank | en | direct | 28 | tool_sequence, decision, context, constraints | — |
| g-606 | return-08-31-0-rank | en | conversational | 28 | tool_sequence, decision, context, constraints | — |
| g-607 | return-08-31-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-608 | return-08-31-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-609 | return-08-31-0-saved | en | direct | 28 | tool_sequence, decision, context, constraints | — |
| g-610 | return-08-31-0-saved | en | conversational | 28 | tool_sequence, decision, context, constraints | — |
| g-611 | return-08-31-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-612 | return-08-31-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-613 | return-08-31-0-active | en | direct | 28 | tool_sequence, decision, context, constraints | — |
| g-614 | return-08-31-0-active | en | conversational | 28 | tool_sequence, decision, context, constraints | — |
| g-615 | return-08-31-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-616 | return-08-31-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-617 | return-08-31-0-fresh | en | direct | 28 | tool_sequence, decision, context, constraints | — |
| g-618 | return-08-31-0-fresh | en | conversational | 28 | tool_sequence, decision, context, constraints | — |
| g-619 | return-08-31-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-620 | return-08-31-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-621 | return-08-31-1-named | en | direct | 28 | tool_sequence, decision, context, constraints | — |
| g-622 | return-08-31-1-named | en | conversational | 28 | tool_sequence, decision, context, constraints | — |
| g-623 | return-08-31-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-624 | return-08-31-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-625 | return-08-31-1-rank | en | direct | 28 | tool_sequence, decision, context, constraints | — |
| g-626 | return-08-31-1-rank | en | conversational | 28 | tool_sequence, decision, context, constraints | — |
| g-627 | return-08-31-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-628 | return-08-31-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-629 | return-08-31-1-saved | en | direct | 28 | tool_sequence, decision, context, constraints | — |
| g-630 | return-08-31-1-saved | en | conversational | 28 | tool_sequence, decision, context, constraints | — |
| g-631 | return-08-31-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-632 | return-08-31-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-633 | return-08-31-1-active | en | direct | 28 | tool_sequence, decision, context, constraints | — |
| g-634 | return-08-31-1-active | en | conversational | 28 | tool_sequence, decision, context, constraints | — |
| g-635 | return-08-31-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-636 | return-08-31-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-637 | return-08-31-1-fresh | en | direct | 28 | tool_sequence, decision, context, constraints | — |
| g-638 | return-08-31-1-fresh | en | conversational | 28 | tool_sequence, decision, context, constraints | — |
| g-639 | return-08-31-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-640 | return-08-31-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-641 | return-09-11-0-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-642 | return-09-11-0-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-643 | return-09-11-0-named | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-644 | return-09-11-0-named | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-645 | return-09-11-0-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-646 | return-09-11-0-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-647 | return-09-11-0-rank | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-648 | return-09-11-0-rank | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-649 | return-09-11-0-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-650 | return-09-11-0-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-651 | return-09-11-0-saved | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-652 | return-09-11-0-saved | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-653 | return-09-11-0-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-654 | return-09-11-0-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-655 | return-09-11-0-active | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-656 | return-09-11-0-active | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-657 | return-09-11-0-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-658 | return-09-11-0-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-659 | return-09-11-0-fresh | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-660 | return-09-11-0-fresh | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-661 | return-09-11-1-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-662 | return-09-11-1-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-663 | return-09-11-1-named | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-664 | return-09-11-1-named | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-665 | return-09-11-1-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-666 | return-09-11-1-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-667 | return-09-11-1-rank | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-668 | return-09-11-1-rank | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-669 | return-09-11-1-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | 11 |
| g-670 | return-09-11-1-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | 11 |
| g-671 | return-09-11-1-saved | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-672 | return-09-11-1-saved | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-673 | return-09-11-1-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-674 | return-09-11-1-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-675 | return-09-11-1-active | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-676 | return-09-11-1-active | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-677 | return-09-11-1-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-678 | return-09-11-1-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-679 | return-09-11-1-fresh | zh | direct | 9 | tool_sequence, reference, cards, constraints | — |
| g-680 | return-09-11-1-fresh | zh | conversational | 9 | tool_sequence, reference, cards, constraints | — |
| g-681 | return-09-31-0-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-682 | return-09-31-0-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-683 | return-09-31-0-named | zh | direct | 12 | tool_sequence, decision, cards, constraints | — |
| g-684 | return-09-31-0-named | zh | conversational | 12 | tool_sequence, decision, cards, constraints | — |
| g-685 | return-09-31-0-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-686 | return-09-31-0-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-687 | return-09-31-0-rank | zh | direct | 12 | tool_sequence, decision, cards, constraints | — |
| g-688 | return-09-31-0-rank | zh | conversational | 12 | tool_sequence, decision, cards, constraints | — |
| g-689 | return-09-31-0-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-690 | return-09-31-0-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-691 | return-09-31-0-saved | zh | direct | 12 | tool_sequence, decision, cards, constraints | — |
| g-692 | return-09-31-0-saved | zh | conversational | 12 | tool_sequence, decision, cards, constraints | — |
| g-693 | return-09-31-0-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-694 | return-09-31-0-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-695 | return-09-31-0-active | zh | direct | 12 | tool_sequence, decision, cards, constraints | — |
| g-696 | return-09-31-0-active | zh | conversational | 12 | tool_sequence, decision, cards, constraints | — |
| g-697 | return-09-31-0-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-698 | return-09-31-0-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-699 | return-09-31-0-fresh | zh | direct | 12 | tool_sequence, decision, cards, constraints | — |
| g-700 | return-09-31-0-fresh | zh | conversational | 12 | tool_sequence, decision, cards, constraints | — |
| g-701 | return-09-31-1-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-702 | return-09-31-1-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-703 | return-09-31-1-named | zh | direct | 12 | tool_sequence, decision, context | — |
| g-704 | return-09-31-1-named | zh | conversational | 12 | tool_sequence, decision, context | — |
| g-705 | return-09-31-1-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-706 | return-09-31-1-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-707 | return-09-31-1-rank | zh | direct | 12 | tool_sequence, decision, context | — |
| g-708 | return-09-31-1-rank | zh | conversational | 12 | tool_sequence, decision, context | — |
| g-709 | return-09-31-1-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | 31 |
| g-710 | return-09-31-1-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | 31 |
| g-711 | return-09-31-1-saved | zh | direct | 12 | tool_sequence, decision, context | — |
| g-712 | return-09-31-1-saved | zh | conversational | 12 | tool_sequence, decision, context | — |
| g-713 | return-09-31-1-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-714 | return-09-31-1-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-715 | return-09-31-1-active | zh | direct | 12 | tool_sequence, decision, context | — |
| g-716 | return-09-31-1-active | zh | conversational | 12 | tool_sequence, decision, context | — |
| g-717 | return-09-31-1-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-718 | return-09-31-1-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-719 | return-09-31-1-fresh | zh | direct | 12 | tool_sequence, decision, context | — |
| g-720 | return-09-31-1-fresh | zh | conversational | 12 | tool_sequence, decision, context | — |
| g-721 | return-10-11-0-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-722 | return-10-11-0-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-723 | return-10-11-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-724 | return-10-11-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-725 | return-10-11-0-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-726 | return-10-11-0-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-727 | return-10-11-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-728 | return-10-11-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-729 | return-10-11-0-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-730 | return-10-11-0-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-731 | return-10-11-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-732 | return-10-11-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-733 | return-10-11-0-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-734 | return-10-11-0-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-735 | return-10-11-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-736 | return-10-11-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-737 | return-10-11-0-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-738 | return-10-11-0-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-739 | return-10-11-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-740 | return-10-11-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-741 | return-10-11-1-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-742 | return-10-11-1-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-743 | return-10-11-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-744 | return-10-11-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-745 | return-10-11-1-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-746 | return-10-11-1-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-747 | return-10-11-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-748 | return-10-11-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-749 | return-10-11-1-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-750 | return-10-11-1-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-751 | return-10-11-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-752 | return-10-11-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-753 | return-10-11-1-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-754 | return-10-11-1-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-755 | return-10-11-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-756 | return-10-11-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-757 | return-10-11-1-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-758 | return-10-11-1-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-759 | return-10-11-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-760 | return-10-11-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-761 | return-10-31-0-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-762 | return-10-31-0-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-763 | return-10-31-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-764 | return-10-31-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-765 | return-10-31-0-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-766 | return-10-31-0-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-767 | return-10-31-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-768 | return-10-31-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-769 | return-10-31-0-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-770 | return-10-31-0-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-771 | return-10-31-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-772 | return-10-31-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-773 | return-10-31-0-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-774 | return-10-31-0-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-775 | return-10-31-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-776 | return-10-31-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-777 | return-10-31-0-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-778 | return-10-31-0-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-779 | return-10-31-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-780 | return-10-31-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-781 | return-10-31-1-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-782 | return-10-31-1-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-783 | return-10-31-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-784 | return-10-31-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-785 | return-10-31-1-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-786 | return-10-31-1-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-787 | return-10-31-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-788 | return-10-31-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-789 | return-10-31-1-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-790 | return-10-31-1-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-791 | return-10-31-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-792 | return-10-31-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-793 | return-10-31-1-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-794 | return-10-31-1-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-795 | return-10-31-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-796 | return-10-31-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-797 | return-10-31-1-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-798 | return-10-31-1-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-799 | return-10-31-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-800 | return-10-31-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-801 | return-11-11-0-named | en | direct | 4 | tool_sequence, context, constraints, protected | 4 |
| g-802 | return-11-11-0-named | en | conversational | 4 | tool_sequence, context, constraints, protected | 4 |
| g-803 | return-11-11-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-804 | return-11-11-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-805 | return-11-11-0-rank | en | direct | 4 | tool_sequence, context, constraints, protected | 4 |
| g-806 | return-11-11-0-rank | en | conversational | 4 | tool_sequence, context, constraints, protected | 4 |
| g-807 | return-11-11-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-808 | return-11-11-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-809 | return-11-11-0-saved | en | direct | 4 | tool_sequence, context, constraints, protected | 4 |
| g-810 | return-11-11-0-saved | en | conversational | 4 | tool_sequence, context, constraints, protected | 4 |
| g-811 | return-11-11-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-812 | return-11-11-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-813 | return-11-11-0-active | en | direct | 4 | tool_sequence, context, constraints, protected | 4 |
| g-814 | return-11-11-0-active | en | conversational | 4 | tool_sequence, context, constraints, protected | 4 |
| g-815 | return-11-11-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-816 | return-11-11-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-817 | return-11-11-0-fresh | en | direct | 4 | tool_sequence, context, constraints, protected | 4 |
| g-818 | return-11-11-0-fresh | en | conversational | 4 | tool_sequence, context, constraints, protected | 4 |
| g-819 | return-11-11-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-820 | return-11-11-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-821 | return-11-11-1-named | en | direct | 4 | tool_sequence, context, constraints, protected | 4 |
| g-822 | return-11-11-1-named | en | conversational | 4 | tool_sequence, context, constraints, protected | 4 |
| g-823 | return-11-11-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-824 | return-11-11-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-825 | return-11-11-1-rank | en | direct | 4 | tool_sequence, context, constraints, protected | 4 |
| g-826 | return-11-11-1-rank | en | conversational | 4 | tool_sequence, context, constraints, protected | 4 |
| g-827 | return-11-11-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-828 | return-11-11-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-829 | return-11-11-1-saved | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 11 |
| g-830 | return-11-11-1-saved | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 11 |
| g-831 | return-11-11-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-832 | return-11-11-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-833 | return-11-11-1-active | en | direct | 4 | tool_sequence, context, constraints, protected | 4 |
| g-834 | return-11-11-1-active | en | conversational | 4 | tool_sequence, context, constraints, protected | 4 |
| g-835 | return-11-11-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-836 | return-11-11-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-837 | return-11-11-1-fresh | en | direct | 4 | tool_sequence, context, constraints, protected | 4 |
| g-838 | return-11-11-1-fresh | en | conversational | 4 | tool_sequence, context, constraints, protected | 4 |
| g-839 | return-11-11-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-840 | return-11-11-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-841 | return-11-31-0-named | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-842 | return-11-31-0-named | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-843 | return-11-31-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-844 | return-11-31-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-845 | return-11-31-0-rank | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-846 | return-11-31-0-rank | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-847 | return-11-31-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-848 | return-11-31-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-849 | return-11-31-0-saved | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-850 | return-11-31-0-saved | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-851 | return-11-31-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-852 | return-11-31-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-853 | return-11-31-0-active | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-854 | return-11-31-0-active | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-855 | return-11-31-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-856 | return-11-31-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-857 | return-11-31-0-fresh | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-858 | return-11-31-0-fresh | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-859 | return-11-31-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-860 | return-11-31-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-861 | return-11-31-1-named | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-862 | return-11-31-1-named | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-863 | return-11-31-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-864 | return-11-31-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-865 | return-11-31-1-rank | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-866 | return-11-31-1-rank | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-867 | return-11-31-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-868 | return-11-31-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-869 | return-11-31-1-saved | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10, 31 |
| g-870 | return-11-31-1-saved | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10, 31 |
| g-871 | return-11-31-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-872 | return-11-31-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-873 | return-11-31-1-active | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-874 | return-11-31-1-active | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-875 | return-11-31-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-876 | return-11-31-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-877 | return-11-31-1-fresh | en | direct | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-878 | return-11-31-1-fresh | en | conversational | 4 | tool_sequence, context, constraints, protected | 4, 6, 7, 8, 9, 10 |
| g-879 | return-11-31-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-880 | return-11-31-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-881 | return-12-11-0-named | en | direct | 5 | tool_sequence, context, cards, constraints | 11 |
| g-882 | return-12-11-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-883 | return-12-11-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-884 | return-12-11-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-885 | return-12-11-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-886 | return-12-11-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-887 | return-12-11-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-888 | return-12-11-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-889 | return-12-11-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-890 | return-12-11-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-891 | return-12-11-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-892 | return-12-11-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-893 | return-12-11-0-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-894 | return-12-11-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-895 | return-12-11-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-896 | return-12-11-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-897 | return-12-11-0-fresh | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-898 | return-12-11-0-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-899 | return-12-11-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-900 | return-12-11-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-901 | return-12-11-1-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-902 | return-12-11-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-903 | return-12-11-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-904 | return-12-11-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-905 | return-12-11-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-906 | return-12-11-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-907 | return-12-11-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-908 | return-12-11-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-909 | return-12-11-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-910 | return-12-11-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-911 | return-12-11-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-912 | return-12-11-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-913 | return-12-11-1-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-914 | return-12-11-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-915 | return-12-11-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-916 | return-12-11-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-917 | return-12-11-1-fresh | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-918 | return-12-11-1-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-919 | return-12-11-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-920 | return-12-11-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-921 | return-12-31-0-named | en | direct | 5 | tool_sequence, context, cards, constraints | 31 |
| g-922 | return-12-31-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-923 | return-12-31-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-924 | return-12-31-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-925 | return-12-31-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-926 | return-12-31-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-927 | return-12-31-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-928 | return-12-31-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-929 | return-12-31-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-930 | return-12-31-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-931 | return-12-31-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-932 | return-12-31-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-933 | return-12-31-0-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-934 | return-12-31-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-935 | return-12-31-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-936 | return-12-31-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-937 | return-12-31-0-fresh | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-938 | return-12-31-0-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-939 | return-12-31-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-940 | return-12-31-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-941 | return-12-31-1-named | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-942 | return-12-31-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-943 | return-12-31-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-944 | return-12-31-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-945 | return-12-31-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-946 | return-12-31-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-947 | return-12-31-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-948 | return-12-31-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-949 | return-12-31-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-950 | return-12-31-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-951 | return-12-31-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-952 | return-12-31-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-953 | return-12-31-1-active | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-954 | return-12-31-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-955 | return-12-31-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-956 | return-12-31-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-957 | return-12-31-1-fresh | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-958 | return-12-31-1-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-959 | return-12-31-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-960 | return-12-31-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-961 | return-13-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-962 | return-13-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-963 | return-13-11-0-named | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-964 | return-13-11-0-named | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-965 | return-13-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-966 | return-13-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-967 | return-13-11-0-rank | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-968 | return-13-11-0-rank | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-969 | return-13-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-970 | return-13-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-971 | return-13-11-0-saved | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-972 | return-13-11-0-saved | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-973 | return-13-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-974 | return-13-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-975 | return-13-11-0-active | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-976 | return-13-11-0-active | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-977 | return-13-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-978 | return-13-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-979 | return-13-11-0-fresh | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-980 | return-13-11-0-fresh | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-981 | return-13-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-982 | return-13-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-983 | return-13-11-1-named | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-984 | return-13-11-1-named | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-985 | return-13-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-986 | return-13-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-987 | return-13-11-1-rank | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-988 | return-13-11-1-rank | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-989 | return-13-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-990 | return-13-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-991 | return-13-11-1-saved | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-992 | return-13-11-1-saved | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-993 | return-13-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-994 | return-13-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-995 | return-13-11-1-active | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-996 | return-13-11-1-active | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-997 | return-13-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-998 | return-13-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-999 | return-13-11-1-fresh | zh | direct | 10 | tool_sequence, decision, compare_products | — |
| g-1000 | return-13-11-1-fresh | zh | conversational | 10 | tool_sequence, decision, compare_products | — |
| g-1001 | return-13-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1002 | return-13-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1003 | return-13-31-0-named | zh | direct | 25 | tool_sequence, reference, context | — |
| g-1004 | return-13-31-0-named | zh | conversational | 25 | tool_sequence, reference, context | — |
| g-1005 | return-13-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1006 | return-13-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1007 | return-13-31-0-rank | zh | direct | 25 | tool_sequence, reference, context | — |
| g-1008 | return-13-31-0-rank | zh | conversational | 25 | tool_sequence, reference, context | — |
| g-1009 | return-13-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1010 | return-13-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1011 | return-13-31-0-saved | zh | direct | 25 | tool_sequence, reference, context | — |
| g-1012 | return-13-31-0-saved | zh | conversational | 25 | tool_sequence, reference, context | — |
| g-1013 | return-13-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1014 | return-13-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1015 | return-13-31-0-active | zh | direct | 25 | tool_sequence, reference, context | — |
| g-1016 | return-13-31-0-active | zh | conversational | 25 | tool_sequence, reference, context | — |
| g-1017 | return-13-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1018 | return-13-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1019 | return-13-31-0-fresh | zh | direct | 25 | tool_sequence, reference, context | — |
| g-1020 | return-13-31-0-fresh | zh | conversational | 25 | tool_sequence, reference, context | — |
| g-1021 | return-13-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 28 |
| g-1022 | return-13-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 28 |
| g-1023 | return-13-31-1-named | zh | direct | 25 | tool_sequence, reference, context | — |
| g-1024 | return-13-31-1-named | zh | conversational | 25 | tool_sequence, reference, context | — |
| g-1025 | return-13-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 28 |
| g-1026 | return-13-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 28 |
| g-1027 | return-13-31-1-rank | zh | direct | 25 | tool_sequence, reference, context | — |
| g-1028 | return-13-31-1-rank | zh | conversational | 25 | tool_sequence, reference, context | — |
| g-1029 | return-13-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 28 |
| g-1030 | return-13-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 28 |
| g-1031 | return-13-31-1-saved | zh | direct | 25 | tool_sequence, reference, context | — |
| g-1032 | return-13-31-1-saved | zh | conversational | 25 | tool_sequence, reference, context | — |
| g-1033 | return-13-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 28, 31 |
| g-1034 | return-13-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 28, 31 |
| g-1035 | return-13-31-1-active | zh | direct | 25 | tool_sequence, reference, context | — |
| g-1036 | return-13-31-1-active | zh | conversational | 25 | tool_sequence, reference, context | — |
| g-1037 | return-13-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 28 |
| g-1038 | return-13-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 28 |
| g-1039 | return-13-31-1-fresh | zh | direct | 25 | tool_sequence, reference, context | — |
| g-1040 | return-13-31-1-fresh | zh | conversational | 25 | tool_sequence, reference, context | — |
| g-1043 | return-14-11-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1044 | return-14-11-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1047 | return-14-11-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1048 | return-14-11-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1051 | return-14-11-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1052 | return-14-11-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1055 | return-14-11-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1056 | return-14-11-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1057 | return-14-11-0-fresh | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1059 | return-14-11-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1060 | return-14-11-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1063 | return-14-11-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1064 | return-14-11-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1067 | return-14-11-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1068 | return-14-11-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1071 | return-14-11-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1072 | return-14-11-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1075 | return-14-11-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1076 | return-14-11-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1077 | return-14-11-1-fresh | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1079 | return-14-11-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1080 | return-14-11-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1083 | return-14-31-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1084 | return-14-31-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1087 | return-14-31-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1088 | return-14-31-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1091 | return-14-31-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1092 | return-14-31-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1095 | return-14-31-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1096 | return-14-31-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1097 | return-14-31-0-fresh | en | direct | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-1099 | return-14-31-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1100 | return-14-31-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1103 | return-14-31-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1104 | return-14-31-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1107 | return-14-31-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1108 | return-14-31-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1111 | return-14-31-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1112 | return-14-31-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1115 | return-14-31-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1116 | return-14-31-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1117 | return-14-31-1-fresh | en | direct | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-1119 | return-14-31-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1120 | return-14-31-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1121 | return-15-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1122 | return-15-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1125 | return-15-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1126 | return-15-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1129 | return-15-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1130 | return-15-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1133 | return-15-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1134 | return-15-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1137 | return-15-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1138 | return-15-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1141 | return-15-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1142 | return-15-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1145 | return-15-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1146 | return-15-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1149 | return-15-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1150 | return-15-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1151 | return-15-11-1-saved | zh | direct | 11 | tool_sequence, reference | — |
| g-1153 | return-15-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1154 | return-15-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1157 | return-15-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1158 | return-15-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1161 | return-15-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1162 | return-15-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1163 | return-15-31-0-named | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1164 | return-15-31-0-named | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1165 | return-15-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1166 | return-15-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1167 | return-15-31-0-rank | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1168 | return-15-31-0-rank | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1169 | return-15-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1170 | return-15-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1171 | return-15-31-0-saved | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1172 | return-15-31-0-saved | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1173 | return-15-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1174 | return-15-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1175 | return-15-31-0-active | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1176 | return-15-31-0-active | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1177 | return-15-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1178 | return-15-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1179 | return-15-31-0-fresh | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1180 | return-15-31-0-fresh | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1181 | return-15-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1182 | return-15-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1183 | return-15-31-1-named | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1184 | return-15-31-1-named | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1185 | return-15-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1186 | return-15-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1187 | return-15-31-1-rank | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1188 | return-15-31-1-rank | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1189 | return-15-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1190 | return-15-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1191 | return-15-31-1-saved | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1192 | return-15-31-1-saved | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1193 | return-15-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1194 | return-15-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1195 | return-15-31-1-active | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1196 | return-15-31-1-active | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1197 | return-15-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1198 | return-15-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1199 | return-15-31-1-fresh | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1200 | return-15-31-1-fresh | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1201 | return-16-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1202 | return-16-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1203 | return-16-11-0-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1204 | return-16-11-0-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1205 | return-16-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1206 | return-16-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1207 | return-16-11-0-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1208 | return-16-11-0-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1209 | return-16-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1210 | return-16-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1211 | return-16-11-0-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1212 | return-16-11-0-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1213 | return-16-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1214 | return-16-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1215 | return-16-11-0-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1216 | return-16-11-0-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1217 | return-16-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1218 | return-16-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1219 | return-16-11-0-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1220 | return-16-11-0-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1221 | return-16-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1222 | return-16-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1223 | return-16-11-1-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1224 | return-16-11-1-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1225 | return-16-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1226 | return-16-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1227 | return-16-11-1-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1228 | return-16-11-1-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1229 | return-16-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1230 | return-16-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1231 | return-16-11-1-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1232 | return-16-11-1-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1233 | return-16-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1234 | return-16-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1235 | return-16-11-1-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1236 | return-16-11-1-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1237 | return-16-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1238 | return-16-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1239 | return-16-11-1-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1240 | return-16-11-1-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1241 | return-16-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1242 | return-16-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1243 | return-16-31-0-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 8, 10, 12, 13 |
| g-1244 | return-16-31-0-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 8, 10, 12, 13 |
| g-1245 | return-16-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13, 31 |
| g-1246 | return-16-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13, 31 |
| g-1247 | return-16-31-0-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 8, 10, 12, 13 |
| g-1248 | return-16-31-0-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 8, 10, 12, 13 |
| g-1249 | return-16-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1250 | return-16-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13, 31 |
| g-1251 | return-16-31-0-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 8, 10, 12, 13 |
| g-1252 | return-16-31-0-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 8, 10, 12, 13 |
| g-1253 | return-16-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1254 | return-16-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1255 | return-16-31-0-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 8, 10, 12, 13 |
| g-1256 | return-16-31-0-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 8, 10, 12, 13 |
| g-1257 | return-16-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1258 | return-16-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1259 | return-16-31-0-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 8, 10, 12, 13 |
| g-1260 | return-16-31-0-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 8, 10, 12, 13 |
| g-1261 | return-16-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1262 | return-16-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1263 | return-16-31-1-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10, 12, 13 |
| g-1264 | return-16-31-1-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10, 12, 13 |
| g-1265 | return-16-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13, 31 |
| g-1266 | return-16-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13, 31 |
| g-1267 | return-16-31-1-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10, 12, 13 |
| g-1268 | return-16-31-1-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10, 12, 13 |
| g-1269 | return-16-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1270 | return-16-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1271 | return-16-31-1-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10, 12, 13 |
| g-1272 | return-16-31-1-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10, 12, 13 |
| g-1273 | return-16-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1274 | return-16-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1275 | return-16-31-1-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10, 12, 13 |
| g-1276 | return-16-31-1-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10, 12, 13 |
| g-1277 | return-16-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1278 | return-16-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 9, 10, 11, 12, 13 |
| g-1279 | return-16-31-1-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10, 12, 13 |
| g-1280 | return-16-31-1-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10, 12, 13 |
| g-1281 | return-17-11-0-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1282 | return-17-11-0-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1283 | return-17-11-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1284 | return-17-11-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1285 | return-17-11-0-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1286 | return-17-11-0-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1287 | return-17-11-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1288 | return-17-11-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1289 | return-17-11-0-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1290 | return-17-11-0-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1291 | return-17-11-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1292 | return-17-11-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1293 | return-17-11-0-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1294 | return-17-11-0-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1295 | return-17-11-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1296 | return-17-11-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1297 | return-17-11-0-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1298 | return-17-11-0-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1299 | return-17-11-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1300 | return-17-11-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1301 | return-17-11-1-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1302 | return-17-11-1-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1303 | return-17-11-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1304 | return-17-11-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1305 | return-17-11-1-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1306 | return-17-11-1-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1307 | return-17-11-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1308 | return-17-11-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1309 | return-17-11-1-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1310 | return-17-11-1-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1311 | return-17-11-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1312 | return-17-11-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1313 | return-17-11-1-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1314 | return-17-11-1-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1315 | return-17-11-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1316 | return-17-11-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1317 | return-17-11-1-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1318 | return-17-11-1-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1319 | return-17-11-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1320 | return-17-11-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1321 | return-17-31-0-named | en | direct | 19 | tool_sequence, decision, context, constraints | — |
| g-1322 | return-17-31-0-named | en | conversational | 19 | tool_sequence, decision, context, constraints | — |
| g-1323 | return-17-31-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1324 | return-17-31-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1325 | return-17-31-0-rank | en | direct | 19 | tool_sequence, decision, context, constraints | — |
| g-1326 | return-17-31-0-rank | en | conversational | 19 | tool_sequence, decision, context, constraints | — |
| g-1327 | return-17-31-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1328 | return-17-31-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1329 | return-17-31-0-saved | en | direct | 19 | tool_sequence, decision, context, constraints | — |
| g-1330 | return-17-31-0-saved | en | conversational | 19 | tool_sequence, decision, context, constraints | — |
| g-1331 | return-17-31-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1332 | return-17-31-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1333 | return-17-31-0-active | en | direct | 19 | tool_sequence, decision, context, constraints | — |
| g-1334 | return-17-31-0-active | en | conversational | 19 | tool_sequence, decision, context, constraints | — |
| g-1335 | return-17-31-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1336 | return-17-31-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1337 | return-17-31-0-fresh | en | direct | 19 | tool_sequence, decision, context, constraints | — |
| g-1338 | return-17-31-0-fresh | en | conversational | 19 | tool_sequence, decision, context, constraints | — |
| g-1339 | return-17-31-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1340 | return-17-31-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1341 | return-17-31-1-named | en | direct | 19 | tool_sequence, decision, context, constraints | 31 |
| g-1342 | return-17-31-1-named | en | conversational | 19 | tool_sequence, decision, context, constraints | — |
| g-1343 | return-17-31-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1344 | return-17-31-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1345 | return-17-31-1-rank | en | direct | 19 | tool_sequence, decision, context, constraints | — |
| g-1346 | return-17-31-1-rank | en | conversational | 19 | tool_sequence, decision, context, constraints | — |
| g-1347 | return-17-31-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1348 | return-17-31-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1349 | return-17-31-1-saved | en | direct | 19 | tool_sequence, decision, context, constraints | — |
| g-1350 | return-17-31-1-saved | en | conversational | 19 | tool_sequence, decision, context, constraints | — |
| g-1351 | return-17-31-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1352 | return-17-31-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1353 | return-17-31-1-active | en | direct | 19 | tool_sequence, decision, context, constraints | — |
| g-1354 | return-17-31-1-active | en | conversational | 19 | tool_sequence, decision, context, constraints | — |
| g-1355 | return-17-31-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1356 | return-17-31-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1357 | return-17-31-1-fresh | en | direct | 19 | tool_sequence, decision, context, constraints | — |
| g-1358 | return-17-31-1-fresh | en | conversational | 19 | tool_sequence, decision, context, constraints | — |
| g-1359 | return-17-31-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1360 | return-17-31-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1361 | return-18-11-0-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1362 | return-18-11-0-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1364 | return-18-11-0-named | zh | conversational | 11 | tool_sequence, context, cards, protected | — |
| g-1365 | return-18-11-0-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1366 | return-18-11-0-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1368 | return-18-11-0-rank | zh | conversational | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1369 | return-18-11-0-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1370 | return-18-11-0-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1373 | return-18-11-0-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1374 | return-18-11-0-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1377 | return-18-11-0-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1378 | return-18-11-0-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1381 | return-18-11-1-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1382 | return-18-11-1-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1384 | return-18-11-1-named | zh | conversational | 11 | context, constraints, protected | 11 |
| g-1385 | return-18-11-1-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1386 | return-18-11-1-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1388 | return-18-11-1-rank | zh | conversational | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1389 | return-18-11-1-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1390 | return-18-11-1-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1393 | return-18-11-1-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1394 | return-18-11-1-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1397 | return-18-11-1-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1398 | return-18-11-1-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1401 | return-18-31-0-named | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1402 | return-18-31-0-named | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1403 | return-18-31-0-named | zh | direct | 10 | tool_sequence, reference, cards, constraints | — |
| g-1404 | return-18-31-0-named | zh | conversational | 10 | tool_sequence, reference, cards, constraints | — |
| g-1405 | return-18-31-0-rank | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1406 | return-18-31-0-rank | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1407 | return-18-31-0-rank | zh | direct | 10 | tool_sequence, reference, cards, constraints | — |
| g-1408 | return-18-31-0-rank | zh | conversational | 10 | tool_sequence, reference, cards, constraints | — |
| g-1409 | return-18-31-0-saved | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1410 | return-18-31-0-saved | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1411 | return-18-31-0-saved | zh | direct | 10 | tool_sequence, reference, cards, constraints | — |
| g-1412 | return-18-31-0-saved | zh | conversational | 10 | tool_sequence, reference, cards, constraints | — |
| g-1413 | return-18-31-0-active | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1414 | return-18-31-0-active | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1415 | return-18-31-0-active | zh | direct | 10 | tool_sequence, reference, cards, constraints | — |
| g-1416 | return-18-31-0-active | zh | conversational | 10 | tool_sequence, reference, cards, constraints | — |
| g-1417 | return-18-31-0-fresh | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1418 | return-18-31-0-fresh | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1419 | return-18-31-0-fresh | zh | direct | 10 | tool_sequence, reference, cards, constraints | — |
| g-1420 | return-18-31-0-fresh | zh | conversational | 10 | tool_sequence, reference, cards, constraints | — |
| g-1421 | return-18-31-1-named | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1422 | return-18-31-1-named | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1423 | return-18-31-1-named | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1424 | return-18-31-1-named | zh | conversational | 10 | tool_sequence, reference, context | 31 |
| g-1425 | return-18-31-1-rank | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1426 | return-18-31-1-rank | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1427 | return-18-31-1-rank | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1428 | return-18-31-1-rank | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1429 | return-18-31-1-saved | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1430 | return-18-31-1-saved | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1431 | return-18-31-1-saved | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1432 | return-18-31-1-saved | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1433 | return-18-31-1-active | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1434 | return-18-31-1-active | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1435 | return-18-31-1-active | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1436 | return-18-31-1-active | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1437 | return-18-31-1-fresh | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1438 | return-18-31-1-fresh | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1439 | return-18-31-1-fresh | zh | direct | 10 | tool_sequence, reference, context | — |
| g-1440 | return-18-31-1-fresh | zh | conversational | 10 | tool_sequence, reference, context | — |
| g-1441 | return-19-11-0-named | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1442 | return-19-11-0-named | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1443 | return-19-11-0-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1444 | return-19-11-0-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1445 | return-19-11-0-rank | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1446 | return-19-11-0-rank | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1447 | return-19-11-0-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1448 | return-19-11-0-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1449 | return-19-11-0-saved | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1450 | return-19-11-0-saved | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1451 | return-19-11-0-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1452 | return-19-11-0-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1453 | return-19-11-0-active | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1454 | return-19-11-0-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1455 | return-19-11-0-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1456 | return-19-11-0-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1457 | return-19-11-0-fresh | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1458 | return-19-11-0-fresh | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1459 | return-19-11-0-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1460 | return-19-11-0-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1461 | return-19-11-1-named | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1462 | return-19-11-1-named | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1463 | return-19-11-1-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1464 | return-19-11-1-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1465 | return-19-11-1-rank | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1466 | return-19-11-1-rank | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1467 | return-19-11-1-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1468 | return-19-11-1-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1469 | return-19-11-1-saved | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1470 | return-19-11-1-saved | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1471 | return-19-11-1-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1472 | return-19-11-1-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1473 | return-19-11-1-active | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1474 | return-19-11-1-active | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1475 | return-19-11-1-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1476 | return-19-11-1-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1477 | return-19-11-1-fresh | en | direct | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1478 | return-19-11-1-fresh | en | conversational | 9 | tool_sequence, reference, context, cards, constraints | — |
| g-1479 | return-19-11-1-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1480 | return-19-11-1-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1481 | return-19-31-0-named | en | direct | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1482 | return-19-31-0-named | en | conversational | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1483 | return-19-31-0-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1484 | return-19-31-0-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1485 | return-19-31-0-rank | en | direct | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17, 31 |
| g-1486 | return-19-31-0-rank | en | conversational | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17, 31 |
| g-1487 | return-19-31-0-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1488 | return-19-31-0-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1489 | return-19-31-0-saved | en | direct | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1490 | return-19-31-0-saved | en | conversational | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1491 | return-19-31-0-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1492 | return-19-31-0-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1493 | return-19-31-0-active | en | direct | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1494 | return-19-31-0-active | en | conversational | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1495 | return-19-31-0-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1496 | return-19-31-0-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1497 | return-19-31-0-fresh | en | direct | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1498 | return-19-31-0-fresh | en | conversational | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1499 | return-19-31-0-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1500 | return-19-31-0-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1501 | return-19-31-1-named | en | direct | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1502 | return-19-31-1-named | en | conversational | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1503 | return-19-31-1-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 11, 12, 14, 15, 17 |
| g-1504 | return-19-31-1-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 11, 12, 14, 15, 17 |
| g-1505 | return-19-31-1-rank | en | direct | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17, 31 |
| g-1506 | return-19-31-1-rank | en | conversational | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17, 31 |
| g-1507 | return-19-31-1-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 11, 12, 14, 15, 17 |
| g-1508 | return-19-31-1-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 11, 12, 14, 15, 17 |
| g-1509 | return-19-31-1-saved | en | direct | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1510 | return-19-31-1-saved | en | conversational | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1511 | return-19-31-1-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 11, 12, 14, 15, 17 |
| g-1512 | return-19-31-1-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 11, 12, 14, 15, 17 |
| g-1513 | return-19-31-1-active | en | direct | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1514 | return-19-31-1-active | en | conversational | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1515 | return-19-31-1-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 11, 12, 14, 15, 17 |
| g-1516 | return-19-31-1-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 11, 12, 14, 15, 17 |
| g-1517 | return-19-31-1-fresh | en | direct | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1518 | return-19-31-1-fresh | en | conversational | 10 | tool_sequence, decision, context, constraints, protected | 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1519 | return-19-31-1-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 11, 12, 14, 15, 17 |
| g-1520 | return-19-31-1-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 11, 12, 14, 15, 17 |
| g-1523 | return-20-11-0-named | zh | direct | 11 | tool_sequence, context, cards, protected | 11 |
| g-1537 | return-20-11-0-fresh | en | direct | 11 | tool_sequence, reference, context | — |
| g-1543 | return-20-11-1-named | zh | direct | 11 | context, constraints, protected | — |
| g-1550 | return-20-11-1-saved | en | conversational | 11 | context | — |
| g-1557 | return-20-11-1-fresh | en | direct | 11 | tool_sequence, reference, context | — |
| g-1563 | return-20-31-0-named | zh | direct | 11 | tool_sequence, reference, context | 31 |
| g-1564 | return-20-31-0-named | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1567 | return-20-31-0-rank | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1568 | return-20-31-0-rank | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1571 | return-20-31-0-saved | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1572 | return-20-31-0-saved | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1575 | return-20-31-0-active | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1576 | return-20-31-0-active | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1577 | return-20-31-0-fresh | en | direct | 31 | tool_sequence, reference, context | — |
| g-1579 | return-20-31-0-fresh | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1580 | return-20-31-0-fresh | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1583 | return-20-31-1-named | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1584 | return-20-31-1-named | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1587 | return-20-31-1-rank | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1588 | return-20-31-1-rank | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1590 | return-20-31-1-saved | en | conversational | 31 | context | — |
| g-1591 | return-20-31-1-saved | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1592 | return-20-31-1-saved | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1595 | return-20-31-1-active | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1596 | return-20-31-1-active | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1597 | return-20-31-1-fresh | en | direct | 31 | tool_sequence, reference, context | — |
| g-1599 | return-20-31-1-fresh | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1600 | return-20-31-1-fresh | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1603 | return-21-11-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1604 | return-21-11-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1606 | return-21-11-0-rank | en | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1607 | return-21-11-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1608 | return-21-11-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1611 | return-21-11-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1612 | return-21-11-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1615 | return-21-11-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1616 | return-21-11-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1619 | return-21-11-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1620 | return-21-11-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1623 | return-21-11-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1624 | return-21-11-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1626 | return-21-11-1-rank | en | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1627 | return-21-11-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1628 | return-21-11-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1631 | return-21-11-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1632 | return-21-11-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1635 | return-21-11-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1636 | return-21-11-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1639 | return-21-11-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1640 | return-21-11-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1641 | return-21-31-0-named | en | direct | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1642 | return-21-31-0-named | en | conversational | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1643 | return-21-31-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1644 | return-21-31-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1645 | return-21-31-0-rank | en | direct | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1646 | return-21-31-0-rank | en | conversational | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1647 | return-21-31-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1648 | return-21-31-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1649 | return-21-31-0-saved | en | direct | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1650 | return-21-31-0-saved | en | conversational | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1651 | return-21-31-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1652 | return-21-31-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1653 | return-21-31-0-active | en | direct | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1654 | return-21-31-0-active | en | conversational | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1655 | return-21-31-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1656 | return-21-31-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1657 | return-21-31-0-fresh | en | direct | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1658 | return-21-31-0-fresh | en | conversational | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1659 | return-21-31-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1660 | return-21-31-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1661 | return-21-31-1-named | en | direct | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1662 | return-21-31-1-named | en | conversational | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1663 | return-21-31-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1664 | return-21-31-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1665 | return-21-31-1-rank | en | direct | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1666 | return-21-31-1-rank | en | conversational | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1667 | return-21-31-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1668 | return-21-31-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1669 | return-21-31-1-saved | en | direct | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1670 | return-21-31-1-saved | en | conversational | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1671 | return-21-31-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1672 | return-21-31-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1673 | return-21-31-1-active | en | direct | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1674 | return-21-31-1-active | en | conversational | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1675 | return-21-31-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1676 | return-21-31-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1677 | return-21-31-1-fresh | en | direct | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1678 | return-21-31-1-fresh | en | conversational | 27 | tool_sequence, reference, context, constraints, protected | 27, 28, 29, 30 |
| g-1679 | return-21-31-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1680 | return-21-31-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1681 | return-22-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1682 | return-22-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1683 | return-22-11-0-named | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1684 | return-22-11-0-named | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1685 | return-22-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1686 | return-22-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1687 | return-22-11-0-rank | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1688 | return-22-11-0-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1689 | return-22-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1690 | return-22-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1691 | return-22-11-0-saved | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1692 | return-22-11-0-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1693 | return-22-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1694 | return-22-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1695 | return-22-11-0-active | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1696 | return-22-11-0-active | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1697 | return-22-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1698 | return-22-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1699 | return-22-11-0-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1700 | return-22-11-0-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1701 | return-22-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1702 | return-22-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1703 | return-22-11-1-named | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1704 | return-22-11-1-named | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1705 | return-22-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1706 | return-22-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1707 | return-22-11-1-rank | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1708 | return-22-11-1-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1709 | return-22-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1710 | return-22-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1711 | return-22-11-1-saved | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1712 | return-22-11-1-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1713 | return-22-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1714 | return-22-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1715 | return-22-11-1-active | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1716 | return-22-11-1-active | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1717 | return-22-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1718 | return-22-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1719 | return-22-11-1-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1720 | return-22-11-1-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1721 | return-22-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1722 | return-22-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1723 | return-22-31-0-named | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1724 | return-22-31-0-named | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1725 | return-22-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1726 | return-22-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1727 | return-22-31-0-rank | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1728 | return-22-31-0-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1729 | return-22-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1730 | return-22-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1731 | return-22-31-0-saved | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1732 | return-22-31-0-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1733 | return-22-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1734 | return-22-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1735 | return-22-31-0-active | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1736 | return-22-31-0-active | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1737 | return-22-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1738 | return-22-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1739 | return-22-31-0-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1740 | return-22-31-0-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1741 | return-22-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1742 | return-22-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1743 | return-22-31-1-named | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1744 | return-22-31-1-named | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1745 | return-22-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1746 | return-22-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1747 | return-22-31-1-rank | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1748 | return-22-31-1-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1749 | return-22-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1750 | return-22-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1751 | return-22-31-1-saved | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1752 | return-22-31-1-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1753 | return-22-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1754 | return-22-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1755 | return-22-31-1-active | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1756 | return-22-31-1-active | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1757 | return-22-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1758 | return-22-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1759 | return-22-31-1-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-1760 | return-22-31-1-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-1761 | return-23-11-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1762 | return-23-11-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1763 | return-23-11-0-named | zh | direct | 11 | context, protected | — |
| g-1765 | return-23-11-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1766 | return-23-11-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1768 | return-23-11-0-rank | zh | conversational | 11 | tool_sequence, decision, context, constraints | — |
| g-1769 | return-23-11-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1770 | return-23-11-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1773 | return-23-11-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1774 | return-23-11-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1775 | return-23-11-0-active | zh | direct | 11 | tool_sequence, reference, context | — |
| g-1777 | return-23-11-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1778 | return-23-11-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1781 | return-23-11-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1782 | return-23-11-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1783 | return-23-11-1-named | zh | direct | 11 | tool_sequence, context, cards, protected | — |
| g-1785 | return-23-11-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1786 | return-23-11-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1788 | return-23-11-1-rank | zh | conversational | 11 | tool_sequence, decision, context, constraints | — |
| g-1789 | return-23-11-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1790 | return-23-11-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1793 | return-23-11-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1794 | return-23-11-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1796 | return-23-11-1-active | zh | conversational | 11 | tool_sequence, reference, context | — |
| g-1797 | return-23-11-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1798 | return-23-11-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1801 | return-23-31-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1802 | return-23-31-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1803 | return-23-31-0-named | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1804 | return-23-31-0-named | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1805 | return-23-31-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1806 | return-23-31-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1807 | return-23-31-0-rank | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1808 | return-23-31-0-rank | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1809 | return-23-31-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1810 | return-23-31-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1811 | return-23-31-0-saved | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1812 | return-23-31-0-saved | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1813 | return-23-31-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1814 | return-23-31-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1815 | return-23-31-0-active | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1816 | return-23-31-0-active | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1817 | return-23-31-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1818 | return-23-31-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1819 | return-23-31-0-fresh | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1820 | return-23-31-0-fresh | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1821 | return-23-31-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1822 | return-23-31-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1823 | return-23-31-1-named | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1824 | return-23-31-1-named | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1825 | return-23-31-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1826 | return-23-31-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1827 | return-23-31-1-rank | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1828 | return-23-31-1-rank | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1829 | return-23-31-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1830 | return-23-31-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1831 | return-23-31-1-saved | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1832 | return-23-31-1-saved | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1833 | return-23-31-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1834 | return-23-31-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1835 | return-23-31-1-active | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1836 | return-23-31-1-active | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1837 | return-23-31-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1838 | return-23-31-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1839 | return-23-31-1-fresh | zh | direct | 21 | tool_sequence, reference, context | — |
| g-1840 | return-23-31-1-fresh | zh | conversational | 21 | tool_sequence, reference, context | — |
| g-1841 | return-24-11-0-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1842 | return-24-11-0-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1843 | return-24-11-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1844 | return-24-11-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1845 | return-24-11-0-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1846 | return-24-11-0-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1847 | return-24-11-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1848 | return-24-11-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1849 | return-24-11-0-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1850 | return-24-11-0-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1851 | return-24-11-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1852 | return-24-11-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1853 | return-24-11-0-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1854 | return-24-11-0-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1855 | return-24-11-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1856 | return-24-11-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1857 | return-24-11-0-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1858 | return-24-11-0-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1859 | return-24-11-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1860 | return-24-11-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1861 | return-24-11-1-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1862 | return-24-11-1-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1863 | return-24-11-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1864 | return-24-11-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1865 | return-24-11-1-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1866 | return-24-11-1-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1867 | return-24-11-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1868 | return-24-11-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1869 | return-24-11-1-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1870 | return-24-11-1-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1871 | return-24-11-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1872 | return-24-11-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1873 | return-24-11-1-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1874 | return-24-11-1-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1875 | return-24-11-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1876 | return-24-11-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1877 | return-24-11-1-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1878 | return-24-11-1-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1879 | return-24-11-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1880 | return-24-11-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1881 | return-24-31-0-named | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1882 | return-24-31-0-named | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1883 | return-24-31-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1884 | return-24-31-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1885 | return-24-31-0-rank | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1886 | return-24-31-0-rank | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1887 | return-24-31-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1888 | return-24-31-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1889 | return-24-31-0-saved | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1890 | return-24-31-0-saved | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1891 | return-24-31-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1892 | return-24-31-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1893 | return-24-31-0-active | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1894 | return-24-31-0-active | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1895 | return-24-31-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1896 | return-24-31-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1897 | return-24-31-0-fresh | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1898 | return-24-31-0-fresh | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1899 | return-24-31-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1900 | return-24-31-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1901 | return-24-31-1-named | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1902 | return-24-31-1-named | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1903 | return-24-31-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1904 | return-24-31-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1905 | return-24-31-1-rank | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1906 | return-24-31-1-rank | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1907 | return-24-31-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1908 | return-24-31-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1909 | return-24-31-1-saved | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1910 | return-24-31-1-saved | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1911 | return-24-31-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1912 | return-24-31-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1913 | return-24-31-1-active | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1914 | return-24-31-1-active | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1915 | return-24-31-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1916 | return-24-31-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1917 | return-24-31-1-fresh | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1918 | return-24-31-1-fresh | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-1919 | return-24-31-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1920 | return-24-31-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
