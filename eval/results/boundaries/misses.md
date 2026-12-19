# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 840 | g-083 | 还有件别的要买，这回从头看半身裙。价格一直到50美元的都帮我列出来。 | search_products | treatment=literal goal=list | ask_clarification |
| Setup | Unexpected question about topic | 260 | g-321 | Please open a new search for ties with the prior settings cleared. Include options all the way up to $65. | search_products | treatment=recall goal=list | ask_clarification |
| Setup | Different availability filter | 160 | g-323 | 麻烦另外搜搜旅行包。库存得有，单价我最多可以付到74美元。 | search_products | treatment=literal goal=list | search_products |
| Setup | Different price bound | 120 | g-403 | 另外还要看看印度灯笼裤，那边重新开始找。这一项能接受到60美元。 | search_products | treatment=literal goal=list | search_products |
| Setup | Different first tool | 80 | g-683 | 继续看这一批，第2款能不能让我仔细瞧瞧？ | get_product_details | treatment=literal goal=details | show_more |
| Setup | Unexpected question about compare | 20 | g-043 | 继续看这一批，能不能拿第2款跟第3款比一下？ | compare_products | treatment=literal goal=compare | show_more → ask_clarification |
| Ending | Unexpected question about topic | 19 | g-006 | On the page I'm about to ask you to reopen, I'd like a closer look at item #1. From the history excluding this screen, take the 1st latest search and restore its filters. | search_products → get_product_details | treatment=recall saved_rank=unknown goal=details | ask_clarification |
| Ending | Unexpected question about compare | 9 | g-493 | I could use your help looking for kurtis. Use the maximum on my current screen and nothing else, even if the destination has saved filters. Among the items that search turns up, walk me through the specs for item #3. | search_products → get_product_details | treatment=carry_filters goal=rating | search_products → ask_clarification |
| Ending | Unexpected question about budget | 9 | g-900 | 现在帮我找文胸。关于睡衣套装还有浴袍的搜索都先别动。去掉我之前的偏好，就留一条新限价50美元。在那次搜索返回的商品里，请展开第1款的详情部分。 | search_products → get_product_details | treatment=redirect target=first goal=details | ask_clarification |
| Ending | Different category | 6 | g-1126 | Using the positions in the search I want back, show me the full details of item #2. Show the 2nd search in reverse order of visits, excluding the current results. Keep all its filters. | search_products → get_product_details | treatment=recall saved_rank=previous goal=details | search_products → get_product_details |
| Ending | Different price bound | 4 | g-274 | Bring up a list of tunics for me now. Please borrow just the maximum I'm using here before the switch. Forget any other criteria. On the page that brings up, give me a side-by-side view of item #1 and item #2. | search_products → compare_products | treatment=literal goal=compare | search_products → compare_products |
| Ending | Missing clarification for an unavailable search | 4 | g-1130 | I'm ready to look at stoles for a change. Match the maximum from my most recent visit to that category alone. Ignore all other settings. And on the resulting page, lay out the differences between item #1 and item #2. | ask_clarification | treatment=literal goal=price | search_products → compare_products → choose_product |
| Ending | Different availability filter | 2 | g-1150 | I'm ready to look at stoles for a change. Match the maximum from my most recent visit to that category alone. Ignore all other settings. And on the resulting page, lay out the differences between item #1 and item #2. | search_products → compare_products | treatment=recall goal=compare | search_products → compare_products |
| Ending | Different follow-up tools | 2 | g-1442 | Let's deal with shoe accessories today and save any talk of salwars or casual shoes for later. Please repeat my latest search for the category I've chosen, down to the last filter. | search_products | treatment=recall target=first goal=details | search_products → get_product_details |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-006 | return-01-11-0-rank | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-026 | return-01-11-1-rank | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-043 | return-01-31-0-named | zh | direct | 23 | tool_sequence, reference, context | — |
| g-044 | return-01-31-0-named | zh | conversational | 23 | tool_sequence, reference, context | — |
| g-046 | return-01-31-0-rank | en | conversational | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-047 | return-01-31-0-rank | zh | direct | 23 | tool_sequence, reference, context | — |
| g-048 | return-01-31-0-rank | zh | conversational | 23 | tool_sequence, reference, context | — |
| g-051 | return-01-31-0-saved | zh | direct | 23 | tool_sequence, reference, context | — |
| g-052 | return-01-31-0-saved | zh | conversational | 23 | tool_sequence, reference, context | — |
| g-055 | return-01-31-0-active | zh | direct | 23 | tool_sequence, reference, context | — |
| g-056 | return-01-31-0-active | zh | conversational | 23 | tool_sequence, reference, context | — |
| g-059 | return-01-31-0-fresh | zh | direct | 23 | tool_sequence, reference, context | — |
| g-060 | return-01-31-0-fresh | zh | conversational | 23 | tool_sequence, reference, context | — |
| g-063 | return-01-31-1-named | zh | direct | 23 | tool_sequence, reference, context | — |
| g-064 | return-01-31-1-named | zh | conversational | 23 | tool_sequence, reference, context | — |
| g-066 | return-01-31-1-rank | en | conversational | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-067 | return-01-31-1-rank | zh | direct | 23 | tool_sequence, reference, context | — |
| g-068 | return-01-31-1-rank | zh | conversational | 23 | tool_sequence, reference, context | — |
| g-071 | return-01-31-1-saved | zh | direct | 23 | tool_sequence, reference, context | — |
| g-072 | return-01-31-1-saved | zh | conversational | 23 | tool_sequence, reference, context | — |
| g-075 | return-01-31-1-active | zh | direct | 23 | tool_sequence, reference, context | — |
| g-076 | return-01-31-1-active | zh | conversational | 23 | tool_sequence, reference, context | — |
| g-079 | return-01-31-1-fresh | zh | direct | 23 | tool_sequence, reference, context | — |
| g-080 | return-01-31-1-fresh | zh | conversational | 23 | tool_sequence, reference, context | — |
| g-083 | return-02-11-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-084 | return-02-11-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-087 | return-02-11-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-088 | return-02-11-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-091 | return-02-11-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-092 | return-02-11-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-095 | return-02-11-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-096 | return-02-11-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-099 | return-02-11-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-100 | return-02-11-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-103 | return-02-11-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-104 | return-02-11-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-107 | return-02-11-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-108 | return-02-11-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-111 | return-02-11-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-112 | return-02-11-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-114 | return-02-11-1-active | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-115 | return-02-11-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-116 | return-02-11-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-119 | return-02-11-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-120 | return-02-11-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-123 | return-02-31-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-124 | return-02-31-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-127 | return-02-31-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-128 | return-02-31-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-131 | return-02-31-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-132 | return-02-31-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-135 | return-02-31-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-136 | return-02-31-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-139 | return-02-31-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-140 | return-02-31-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-143 | return-02-31-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-144 | return-02-31-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-147 | return-02-31-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-148 | return-02-31-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-151 | return-02-31-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-152 | return-02-31-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-154 | return-02-31-1-active | en | conversational | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-155 | return-02-31-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-156 | return-02-31-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-159 | return-02-31-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-160 | return-02-31-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-161 | return-03-11-0-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-162 | return-03-11-0-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-163 | return-03-11-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-164 | return-03-11-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-165 | return-03-11-0-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-166 | return-03-11-0-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-167 | return-03-11-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-168 | return-03-11-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-169 | return-03-11-0-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-170 | return-03-11-0-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-171 | return-03-11-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-172 | return-03-11-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-173 | return-03-11-0-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-174 | return-03-11-0-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-175 | return-03-11-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-176 | return-03-11-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-177 | return-03-11-0-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-178 | return-03-11-0-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-179 | return-03-11-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-180 | return-03-11-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-181 | return-03-11-1-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-182 | return-03-11-1-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-183 | return-03-11-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-184 | return-03-11-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-185 | return-03-11-1-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-186 | return-03-11-1-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-187 | return-03-11-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-188 | return-03-11-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-189 | return-03-11-1-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-190 | return-03-11-1-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-191 | return-03-11-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-192 | return-03-11-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-193 | return-03-11-1-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-194 | return-03-11-1-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-195 | return-03-11-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-196 | return-03-11-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-197 | return-03-11-1-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-198 | return-03-11-1-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-199 | return-03-11-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-200 | return-03-11-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-201 | return-03-31-0-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-202 | return-03-31-0-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-203 | return-03-31-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-204 | return-03-31-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-205 | return-03-31-0-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-206 | return-03-31-0-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-207 | return-03-31-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-208 | return-03-31-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-209 | return-03-31-0-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-210 | return-03-31-0-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-211 | return-03-31-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-212 | return-03-31-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-213 | return-03-31-0-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-214 | return-03-31-0-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-215 | return-03-31-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-216 | return-03-31-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-217 | return-03-31-0-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-218 | return-03-31-0-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-219 | return-03-31-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-220 | return-03-31-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-221 | return-03-31-1-named | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-222 | return-03-31-1-named | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-223 | return-03-31-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-224 | return-03-31-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-225 | return-03-31-1-rank | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-226 | return-03-31-1-rank | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-227 | return-03-31-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-228 | return-03-31-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-229 | return-03-31-1-saved | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-230 | return-03-31-1-saved | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-231 | return-03-31-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-232 | return-03-31-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-233 | return-03-31-1-active | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-234 | return-03-31-1-active | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-235 | return-03-31-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-236 | return-03-31-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-237 | return-03-31-1-fresh | en | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-238 | return-03-31-1-fresh | en | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-239 | return-03-31-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-240 | return-03-31-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-243 | return-04-11-0-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-244 | return-04-11-0-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-247 | return-04-11-0-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-248 | return-04-11-0-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-251 | return-04-11-0-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-252 | return-04-11-0-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-255 | return-04-11-0-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-256 | return-04-11-0-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-259 | return-04-11-0-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-260 | return-04-11-0-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-263 | return-04-11-1-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-264 | return-04-11-1-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-267 | return-04-11-1-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-268 | return-04-11-1-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-271 | return-04-11-1-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-272 | return-04-11-1-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-274 | return-04-11-1-active | en | conversational | 11 | context, protected | — |
| g-275 | return-04-11-1-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-276 | return-04-11-1-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-279 | return-04-11-1-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-280 | return-04-11-1-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-283 | return-04-31-0-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10 |
| g-284 | return-04-31-0-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10 |
| g-287 | return-04-31-0-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10 |
| g-288 | return-04-31-0-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10 |
| g-291 | return-04-31-0-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10 |
| g-292 | return-04-31-0-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10 |
| g-295 | return-04-31-0-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10 |
| g-296 | return-04-31-0-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10 |
| g-299 | return-04-31-0-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10 |
| g-300 | return-04-31-0-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 8, 9, 10 |
| g-303 | return-04-31-1-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 9, 10 |
| g-304 | return-04-31-1-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 9, 10 |
| g-307 | return-04-31-1-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 9, 10 |
| g-308 | return-04-31-1-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 9, 10 |
| g-311 | return-04-31-1-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 9, 10 |
| g-312 | return-04-31-1-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 9, 10 |
| g-314 | return-04-31-1-active | en | conversational | 31 | context, protected | — |
| g-315 | return-04-31-1-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 9, 10 |
| g-316 | return-04-31-1-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 9, 10 |
| g-319 | return-04-31-1-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 7, 9, 10 |
| g-320 | return-04-31-1-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | 7, 9, 10 |
| g-321 | return-05-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-322 | return-05-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-323 | return-05-11-0-named | zh | direct | 2 | context | — |
| g-324 | return-05-11-0-named | zh | conversational | 2 | context | — |
| g-325 | return-05-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-326 | return-05-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-327 | return-05-11-0-rank | zh | direct | 2 | context | — |
| g-328 | return-05-11-0-rank | zh | conversational | 2 | context | — |
| g-329 | return-05-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-330 | return-05-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-331 | return-05-11-0-saved | zh | direct | 2 | context | — |
| g-332 | return-05-11-0-saved | zh | conversational | 2 | context | — |
| g-333 | return-05-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-334 | return-05-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-335 | return-05-11-0-active | zh | direct | 2 | context | — |
| g-336 | return-05-11-0-active | zh | conversational | 2 | context | — |
| g-337 | return-05-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-338 | return-05-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-339 | return-05-11-0-fresh | zh | direct | 2 | context | — |
| g-340 | return-05-11-0-fresh | zh | conversational | 2 | context | — |
| g-341 | return-05-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-342 | return-05-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-343 | return-05-11-1-named | zh | direct | 2 | context | — |
| g-344 | return-05-11-1-named | zh | conversational | 2 | context | — |
| g-345 | return-05-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-346 | return-05-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-347 | return-05-11-1-rank | zh | direct | 2 | context | — |
| g-348 | return-05-11-1-rank | zh | conversational | 2 | context | — |
| g-349 | return-05-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-350 | return-05-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-351 | return-05-11-1-saved | zh | direct | 2 | context | — |
| g-352 | return-05-11-1-saved | zh | conversational | 2 | context | — |
| g-353 | return-05-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-354 | return-05-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-355 | return-05-11-1-active | zh | direct | 2 | context | — |
| g-356 | return-05-11-1-active | zh | conversational | 2 | context | — |
| g-357 | return-05-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-358 | return-05-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-359 | return-05-11-1-fresh | zh | direct | 2 | context | — |
| g-360 | return-05-11-1-fresh | zh | conversational | 2 | context | — |
| g-361 | return-05-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-362 | return-05-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-363 | return-05-31-0-named | zh | direct | 2 | context | — |
| g-364 | return-05-31-0-named | zh | conversational | 2 | context | — |
| g-365 | return-05-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-366 | return-05-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-367 | return-05-31-0-rank | zh | direct | 2 | context | — |
| g-368 | return-05-31-0-rank | zh | conversational | 2 | context | — |
| g-369 | return-05-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-370 | return-05-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-371 | return-05-31-0-saved | zh | direct | 2 | context | — |
| g-372 | return-05-31-0-saved | zh | conversational | 2 | context | — |
| g-373 | return-05-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-374 | return-05-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-375 | return-05-31-0-active | zh | direct | 2 | context | — |
| g-376 | return-05-31-0-active | zh | conversational | 2 | context | — |
| g-377 | return-05-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-378 | return-05-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-379 | return-05-31-0-fresh | zh | direct | 2 | context | — |
| g-380 | return-05-31-0-fresh | zh | conversational | 2 | context | — |
| g-381 | return-05-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-382 | return-05-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-383 | return-05-31-1-named | zh | direct | 2 | context | — |
| g-384 | return-05-31-1-named | zh | conversational | 2 | context | — |
| g-385 | return-05-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-386 | return-05-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-387 | return-05-31-1-rank | zh | direct | 2 | context | — |
| g-388 | return-05-31-1-rank | zh | conversational | 2 | context | — |
| g-389 | return-05-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-390 | return-05-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-391 | return-05-31-1-saved | zh | direct | 2 | context | — |
| g-392 | return-05-31-1-saved | zh | conversational | 2 | context | — |
| g-393 | return-05-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-394 | return-05-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-395 | return-05-31-1-active | zh | direct | 2 | context | — |
| g-396 | return-05-31-1-active | zh | conversational | 2 | context | — |
| g-397 | return-05-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-398 | return-05-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 12, 13, 14, 15, 16 |
| g-399 | return-05-31-1-fresh | zh | direct | 2 | context | — |
| g-400 | return-05-31-1-fresh | zh | conversational | 2 | context | — |
| g-401 | return-06-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-402 | return-06-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-403 | return-06-11-0-named | zh | direct | 3 | context, constraints, protected | 3 |
| g-404 | return-06-11-0-named | zh | conversational | 3 | context, constraints, protected | 3 |
| g-405 | return-06-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-406 | return-06-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-407 | return-06-11-0-rank | zh | direct | 3 | context, constraints, protected | 3 |
| g-408 | return-06-11-0-rank | zh | conversational | 3 | context, constraints, protected | 3, 11 |
| g-409 | return-06-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-410 | return-06-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-411 | return-06-11-0-saved | zh | direct | 3 | context, constraints, protected | 3 |
| g-412 | return-06-11-0-saved | zh | conversational | 3 | context, constraints, protected | 3 |
| g-413 | return-06-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-414 | return-06-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-415 | return-06-11-0-active | zh | direct | 3 | context, constraints, protected | 3 |
| g-416 | return-06-11-0-active | zh | conversational | 3 | context, constraints, protected | 3 |
| g-417 | return-06-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-418 | return-06-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-419 | return-06-11-0-fresh | zh | direct | 3 | context, constraints, protected | 3 |
| g-420 | return-06-11-0-fresh | zh | conversational | 3 | context, constraints, protected | 3 |
| g-421 | return-06-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-422 | return-06-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-423 | return-06-11-1-named | zh | direct | 3 | context, constraints, protected | 3 |
| g-424 | return-06-11-1-named | zh | conversational | 3 | context, constraints, protected | 3 |
| g-425 | return-06-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-426 | return-06-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-427 | return-06-11-1-rank | zh | direct | 3 | context, constraints, protected | 3 |
| g-428 | return-06-11-1-rank | zh | conversational | 3 | context, constraints, protected | 3, 11 |
| g-429 | return-06-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-430 | return-06-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-431 | return-06-11-1-saved | zh | direct | 3 | context, constraints, protected | 3 |
| g-432 | return-06-11-1-saved | zh | conversational | 3 | context, constraints, protected | 3 |
| g-433 | return-06-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-434 | return-06-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-435 | return-06-11-1-active | zh | direct | 3 | context, constraints, protected | 3 |
| g-436 | return-06-11-1-active | zh | conversational | 3 | context, constraints, protected | 3 |
| g-437 | return-06-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-438 | return-06-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-439 | return-06-11-1-fresh | zh | direct | 3 | context, constraints, protected | 3 |
| g-440 | return-06-11-1-fresh | zh | conversational | 3 | context, constraints, protected | 3 |
| g-441 | return-06-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-442 | return-06-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-443 | return-06-31-0-named | zh | direct | 3 | context, constraints, protected | 3 |
| g-444 | return-06-31-0-named | zh | conversational | 3 | context, constraints, protected | 3 |
| g-445 | return-06-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-446 | return-06-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-447 | return-06-31-0-rank | zh | direct | 3 | context, constraints, protected | 3, 31 |
| g-448 | return-06-31-0-rank | zh | conversational | 3 | context, constraints, protected | 3 |
| g-449 | return-06-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-450 | return-06-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-451 | return-06-31-0-saved | zh | direct | 3 | context, constraints, protected | 3 |
| g-452 | return-06-31-0-saved | zh | conversational | 3 | context, constraints, protected | 3 |
| g-453 | return-06-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-454 | return-06-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-455 | return-06-31-0-active | zh | direct | 3 | context, constraints, protected | 3 |
| g-456 | return-06-31-0-active | zh | conversational | 3 | context, constraints, protected | 3 |
| g-457 | return-06-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-458 | return-06-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-459 | return-06-31-0-fresh | zh | direct | 3 | context, constraints, protected | 3 |
| g-460 | return-06-31-0-fresh | zh | conversational | 3 | context, constraints, protected | 3 |
| g-461 | return-06-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 31 |
| g-462 | return-06-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 31 |
| g-463 | return-06-31-1-named | zh | direct | 3 | context, constraints, protected | 3 |
| g-464 | return-06-31-1-named | zh | conversational | 3 | context, constraints, protected | 3 |
| g-465 | return-06-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-466 | return-06-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-467 | return-06-31-1-rank | zh | direct | 3 | context, constraints, protected | 3, 31 |
| g-468 | return-06-31-1-rank | zh | conversational | 3 | context, constraints, protected | 3 |
| g-469 | return-06-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-470 | return-06-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-471 | return-06-31-1-saved | zh | direct | 3 | context, constraints, protected | 3 |
| g-472 | return-06-31-1-saved | zh | conversational | 3 | context, constraints, protected | 3 |
| g-473 | return-06-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-474 | return-06-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-475 | return-06-31-1-active | zh | direct | 3 | context, constraints, protected | 3 |
| g-476 | return-06-31-1-active | zh | conversational | 3 | context, constraints, protected | 3 |
| g-477 | return-06-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-478 | return-06-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-479 | return-06-31-1-fresh | zh | direct | 3 | context, constraints, protected | 3 |
| g-480 | return-06-31-1-fresh | zh | conversational | 3 | context, constraints, protected | 3 |
| g-483 | return-07-11-0-named | zh | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-484 | return-07-11-0-named | zh | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-487 | return-07-11-0-rank | zh | direct | 8 | tool_sequence, context, cards, constraints | 11 |
| g-488 | return-07-11-0-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints | 11 |
| g-491 | return-07-11-0-saved | zh | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-492 | return-07-11-0-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-493 | return-07-11-0-active | en | direct | 11 | tool_sequence, reference, context | — |
| g-495 | return-07-11-0-active | zh | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-496 | return-07-11-0-active | zh | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-499 | return-07-11-0-fresh | zh | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-500 | return-07-11-0-fresh | zh | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-503 | return-07-11-1-named | zh | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-504 | return-07-11-1-named | zh | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-507 | return-07-11-1-rank | zh | direct | 8 | tool_sequence, context, cards, constraints | 11 |
| g-508 | return-07-11-1-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints | 11 |
| g-511 | return-07-11-1-saved | zh | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-512 | return-07-11-1-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-515 | return-07-11-1-active | zh | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-516 | return-07-11-1-active | zh | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-519 | return-07-11-1-fresh | zh | direct | 8 | tool_sequence, context, cards, constraints | — |
| g-520 | return-07-11-1-fresh | zh | conversational | 8 | tool_sequence, context, cards, constraints | — |
| g-523 | return-07-31-0-named | zh | direct | 18 | tool_sequence, context, cards, constraints | — |
| g-524 | return-07-31-0-named | zh | conversational | 18 | tool_sequence, context, cards, constraints | — |
| g-527 | return-07-31-0-rank | zh | direct | 18 | tool_sequence, context, cards, constraints | 31 |
| g-528 | return-07-31-0-rank | zh | conversational | 18 | tool_sequence, context, cards, constraints | 31 |
| g-531 | return-07-31-0-saved | zh | direct | 18 | tool_sequence, context, cards, constraints | — |
| g-532 | return-07-31-0-saved | zh | conversational | 18 | tool_sequence, context, cards, constraints | — |
| g-533 | return-07-31-0-active | en | direct | 31 | tool_sequence, reference, context | — |
| g-535 | return-07-31-0-active | zh | direct | 18 | tool_sequence, context, cards, constraints | — |
| g-536 | return-07-31-0-active | zh | conversational | 18 | tool_sequence, context, cards, constraints | — |
| g-539 | return-07-31-0-fresh | zh | direct | 18 | tool_sequence, context, cards, constraints | — |
| g-540 | return-07-31-0-fresh | zh | conversational | 18 | tool_sequence, context, cards, constraints | — |
| g-543 | return-07-31-1-named | zh | direct | 18 | tool_sequence, context, cards, constraints | — |
| g-544 | return-07-31-1-named | zh | conversational | 18 | tool_sequence, context, cards, constraints | — |
| g-547 | return-07-31-1-rank | zh | direct | 18 | tool_sequence, context, cards, constraints | 31 |
| g-548 | return-07-31-1-rank | zh | conversational | 18 | tool_sequence, context, cards, constraints | 31 |
| g-551 | return-07-31-1-saved | zh | direct | 18 | tool_sequence, context, cards, constraints | — |
| g-552 | return-07-31-1-saved | zh | conversational | 18 | tool_sequence, context, cards, constraints | — |
| g-555 | return-07-31-1-active | zh | direct | 18 | tool_sequence, context, cards, constraints | — |
| g-556 | return-07-31-1-active | zh | conversational | 18 | tool_sequence, context, cards, constraints | — |
| g-559 | return-07-31-1-fresh | zh | direct | 18 | tool_sequence, context, cards, constraints | — |
| g-560 | return-07-31-1-fresh | zh | conversational | 18 | tool_sequence, context, cards, constraints | — |
| g-561 | return-08-11-0-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 11 |
| g-562 | return-08-11-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-563 | return-08-11-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-564 | return-08-11-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-565 | return-08-11-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-566 | return-08-11-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-567 | return-08-11-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-568 | return-08-11-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-569 | return-08-11-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-570 | return-08-11-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-571 | return-08-11-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-572 | return-08-11-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-573 | return-08-11-0-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-574 | return-08-11-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-575 | return-08-11-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-576 | return-08-11-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-577 | return-08-11-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-578 | return-08-11-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-579 | return-08-11-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-580 | return-08-11-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-581 | return-08-11-1-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-582 | return-08-11-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-583 | return-08-11-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-584 | return-08-11-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-585 | return-08-11-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-586 | return-08-11-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-587 | return-08-11-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-588 | return-08-11-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-589 | return-08-11-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-590 | return-08-11-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-591 | return-08-11-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-592 | return-08-11-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-593 | return-08-11-1-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-594 | return-08-11-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 11 |
| g-595 | return-08-11-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-596 | return-08-11-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-597 | return-08-11-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-598 | return-08-11-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-599 | return-08-11-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-600 | return-08-11-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-601 | return-08-31-0-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 31 |
| g-602 | return-08-31-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-603 | return-08-31-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-604 | return-08-31-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-605 | return-08-31-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-606 | return-08-31-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-607 | return-08-31-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-608 | return-08-31-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-609 | return-08-31-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-610 | return-08-31-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-611 | return-08-31-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-612 | return-08-31-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-613 | return-08-31-0-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-614 | return-08-31-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-615 | return-08-31-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-616 | return-08-31-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-617 | return-08-31-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-618 | return-08-31-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-619 | return-08-31-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-620 | return-08-31-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-621 | return-08-31-1-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-622 | return-08-31-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-623 | return-08-31-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-624 | return-08-31-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-625 | return-08-31-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-626 | return-08-31-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-627 | return-08-31-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-628 | return-08-31-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-629 | return-08-31-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-630 | return-08-31-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-631 | return-08-31-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6, 31 |
| g-632 | return-08-31-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-633 | return-08-31-1-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-634 | return-08-31-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 31 |
| g-635 | return-08-31-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-636 | return-08-31-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-637 | return-08-31-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-638 | return-08-31-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-639 | return-08-31-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-640 | return-08-31-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 6 |
| g-669 | return-09-11-1-saved | en | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-671 | return-09-11-1-saved | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-683 | return-09-31-0-named | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-684 | return-09-31-0-named | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-687 | return-09-31-0-rank | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-688 | return-09-31-0-rank | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-691 | return-09-31-0-saved | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-692 | return-09-31-0-saved | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-695 | return-09-31-0-active | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-696 | return-09-31-0-active | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-699 | return-09-31-0-fresh | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-700 | return-09-31-0-fresh | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-703 | return-09-31-1-named | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-704 | return-09-31-1-named | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-707 | return-09-31-1-rank | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-708 | return-09-31-1-rank | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-709 | return-09-31-1-saved | en | direct | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-711 | return-09-31-1-saved | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-712 | return-09-31-1-saved | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-715 | return-09-31-1-active | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-716 | return-09-31-1-active | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-719 | return-09-31-1-fresh | zh | direct | 27 | tool_sequence, reference, cards, constraints | — |
| g-720 | return-09-31-1-fresh | zh | conversational | 27 | tool_sequence, reference, cards, constraints | — |
| g-721 | return-10-11-0-named | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-722 | return-10-11-0-named | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-723 | return-10-11-0-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-724 | return-10-11-0-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-725 | return-10-11-0-rank | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-726 | return-10-11-0-rank | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-727 | return-10-11-0-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-728 | return-10-11-0-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-729 | return-10-11-0-saved | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-730 | return-10-11-0-saved | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-731 | return-10-11-0-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-732 | return-10-11-0-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-733 | return-10-11-0-active | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-734 | return-10-11-0-active | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-735 | return-10-11-0-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-736 | return-10-11-0-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-737 | return-10-11-0-fresh | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-738 | return-10-11-0-fresh | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-739 | return-10-11-0-fresh | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-740 | return-10-11-0-fresh | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-741 | return-10-11-1-named | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-742 | return-10-11-1-named | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-743 | return-10-11-1-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-744 | return-10-11-1-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-745 | return-10-11-1-rank | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-746 | return-10-11-1-rank | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-747 | return-10-11-1-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-748 | return-10-11-1-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-749 | return-10-11-1-saved | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-750 | return-10-11-1-saved | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-751 | return-10-11-1-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-752 | return-10-11-1-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-753 | return-10-11-1-active | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-754 | return-10-11-1-active | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-755 | return-10-11-1-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-756 | return-10-11-1-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-757 | return-10-11-1-fresh | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-758 | return-10-11-1-fresh | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-759 | return-10-11-1-fresh | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-760 | return-10-11-1-fresh | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-761 | return-10-31-0-named | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-762 | return-10-31-0-named | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-763 | return-10-31-0-named | zh | direct | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-764 | return-10-31-0-named | zh | conversational | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-765 | return-10-31-0-rank | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-766 | return-10-31-0-rank | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-767 | return-10-31-0-rank | zh | direct | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-768 | return-10-31-0-rank | zh | conversational | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-769 | return-10-31-0-saved | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-770 | return-10-31-0-saved | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-771 | return-10-31-0-saved | zh | direct | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-772 | return-10-31-0-saved | zh | conversational | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-773 | return-10-31-0-active | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-774 | return-10-31-0-active | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-775 | return-10-31-0-active | zh | direct | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-776 | return-10-31-0-active | zh | conversational | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-777 | return-10-31-0-fresh | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-778 | return-10-31-0-fresh | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-779 | return-10-31-0-fresh | zh | direct | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-780 | return-10-31-0-fresh | zh | conversational | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-781 | return-10-31-1-named | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-782 | return-10-31-1-named | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-783 | return-10-31-1-named | zh | direct | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-784 | return-10-31-1-named | zh | conversational | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-785 | return-10-31-1-rank | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-786 | return-10-31-1-rank | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-787 | return-10-31-1-rank | zh | direct | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-788 | return-10-31-1-rank | zh | conversational | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-789 | return-10-31-1-saved | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-790 | return-10-31-1-saved | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-791 | return-10-31-1-saved | zh | direct | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-792 | return-10-31-1-saved | zh | conversational | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-793 | return-10-31-1-active | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-794 | return-10-31-1-active | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-795 | return-10-31-1-active | zh | direct | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-796 | return-10-31-1-active | zh | conversational | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-797 | return-10-31-1-fresh | en | direct | 6 | tool_sequence, context, cards, constraints | — |
| g-798 | return-10-31-1-fresh | en | conversational | 6 | tool_sequence, context, cards, constraints | — |
| g-799 | return-10-31-1-fresh | zh | direct | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-800 | return-10-31-1-fresh | zh | conversational | 21 | tool_sequence, context, cards, constraints, protected | — |
| g-801 | return-11-11-0-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | 11 |
| g-802 | return-11-11-0-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-803 | return-11-11-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-804 | return-11-11-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-805 | return-11-11-0-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-806 | return-11-11-0-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-807 | return-11-11-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-808 | return-11-11-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-809 | return-11-11-0-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-810 | return-11-11-0-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-811 | return-11-11-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-812 | return-11-11-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-813 | return-11-11-0-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-814 | return-11-11-0-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-815 | return-11-11-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-816 | return-11-11-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-817 | return-11-11-0-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-818 | return-11-11-0-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-819 | return-11-11-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-820 | return-11-11-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-821 | return-11-11-1-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-822 | return-11-11-1-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-823 | return-11-11-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-824 | return-11-11-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-825 | return-11-11-1-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-826 | return-11-11-1-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-827 | return-11-11-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-828 | return-11-11-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-829 | return-11-11-1-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-830 | return-11-11-1-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-831 | return-11-11-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-832 | return-11-11-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-833 | return-11-11-1-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-834 | return-11-11-1-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-835 | return-11-11-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-836 | return-11-11-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-837 | return-11-11-1-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-838 | return-11-11-1-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-839 | return-11-11-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-840 | return-11-11-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-841 | return-11-31-0-named | en | direct | 23 | tool_sequence, context, cards, constraints, protected | 31 |
| g-842 | return-11-31-0-named | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-843 | return-11-31-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-844 | return-11-31-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-845 | return-11-31-0-rank | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-846 | return-11-31-0-rank | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-847 | return-11-31-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-848 | return-11-31-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-849 | return-11-31-0-saved | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-850 | return-11-31-0-saved | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-851 | return-11-31-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-852 | return-11-31-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-853 | return-11-31-0-active | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-854 | return-11-31-0-active | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-855 | return-11-31-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-856 | return-11-31-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-857 | return-11-31-0-fresh | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-858 | return-11-31-0-fresh | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-859 | return-11-31-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-860 | return-11-31-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-861 | return-11-31-1-named | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-862 | return-11-31-1-named | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-863 | return-11-31-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-864 | return-11-31-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-865 | return-11-31-1-rank | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-866 | return-11-31-1-rank | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-867 | return-11-31-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-868 | return-11-31-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-869 | return-11-31-1-saved | en | direct | 23 | tool_sequence, context, cards, constraints, protected | 31 |
| g-870 | return-11-31-1-saved | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-871 | return-11-31-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-872 | return-11-31-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-873 | return-11-31-1-active | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-874 | return-11-31-1-active | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-875 | return-11-31-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-876 | return-11-31-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-877 | return-11-31-1-fresh | en | direct | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-878 | return-11-31-1-fresh | en | conversational | 23 | tool_sequence, context, cards, constraints, protected | — |
| g-879 | return-11-31-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-880 | return-11-31-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 7, 8, 9, 10 |
| g-881 | return-12-11-0-named | en | direct | 2 | context, constraints | — |
| g-882 | return-12-11-0-named | en | conversational | 2 | context, constraints | — |
| g-885 | return-12-11-0-rank | en | direct | 2 | context, constraints | — |
| g-886 | return-12-11-0-rank | en | conversational | 2 | context, constraints | — |
| g-889 | return-12-11-0-saved | en | direct | 2 | context, constraints | — |
| g-890 | return-12-11-0-saved | en | conversational | 2 | context, constraints | — |
| g-893 | return-12-11-0-active | en | direct | 2 | context, constraints | — |
| g-894 | return-12-11-0-active | en | conversational | 2 | context, constraints | 11 |
| g-897 | return-12-11-0-fresh | en | direct | 2 | context, constraints | — |
| g-898 | return-12-11-0-fresh | en | conversational | 2 | context, constraints | — |
| g-899 | return-12-11-0-fresh | zh | direct | 11 | tool_sequence, reference, context | — |
| g-900 | return-12-11-0-fresh | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-901 | return-12-11-1-named | en | direct | 2 | context, constraints | — |
| g-902 | return-12-11-1-named | en | conversational | 2 | context, constraints | — |
| g-905 | return-12-11-1-rank | en | direct | 2 | context, constraints | — |
| g-906 | return-12-11-1-rank | en | conversational | 2 | context, constraints | — |
| g-909 | return-12-11-1-saved | en | direct | 2 | context, constraints | — |
| g-910 | return-12-11-1-saved | en | conversational | 2 | context, constraints | — |
| g-913 | return-12-11-1-active | en | direct | 2 | context, constraints | — |
| g-914 | return-12-11-1-active | en | conversational | 2 | context, constraints | 11 |
| g-917 | return-12-11-1-fresh | en | direct | 2 | context, constraints | — |
| g-918 | return-12-11-1-fresh | en | conversational | 2 | context, constraints | — |
| g-919 | return-12-11-1-fresh | zh | direct | 11 | tool_sequence, reference, context | — |
| g-920 | return-12-11-1-fresh | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-921 | return-12-31-0-named | en | direct | 2 | context, constraints | — |
| g-922 | return-12-31-0-named | en | conversational | 2 | context, constraints | — |
| g-923 | return-12-31-0-named | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-924 | return-12-31-0-named | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-925 | return-12-31-0-rank | en | direct | 2 | context, constraints | — |
| g-926 | return-12-31-0-rank | en | conversational | 2 | context, constraints | — |
| g-927 | return-12-31-0-rank | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-928 | return-12-31-0-rank | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-929 | return-12-31-0-saved | en | direct | 2 | context, constraints | — |
| g-930 | return-12-31-0-saved | en | conversational | 2 | context, constraints | — |
| g-931 | return-12-31-0-saved | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-932 | return-12-31-0-saved | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-933 | return-12-31-0-active | en | direct | 2 | context, constraints | — |
| g-934 | return-12-31-0-active | en | conversational | 2 | context, constraints | 31 |
| g-935 | return-12-31-0-active | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-936 | return-12-31-0-active | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-937 | return-12-31-0-fresh | en | direct | 2 | context, constraints | — |
| g-938 | return-12-31-0-fresh | en | conversational | 2 | context, constraints | — |
| g-939 | return-12-31-0-fresh | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-940 | return-12-31-0-fresh | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-941 | return-12-31-1-named | en | direct | 2 | context, constraints | — |
| g-942 | return-12-31-1-named | en | conversational | 2 | context, constraints | — |
| g-943 | return-12-31-1-named | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-944 | return-12-31-1-named | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-945 | return-12-31-1-rank | en | direct | 2 | context, constraints | — |
| g-946 | return-12-31-1-rank | en | conversational | 2 | context, constraints | — |
| g-947 | return-12-31-1-rank | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-948 | return-12-31-1-rank | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-949 | return-12-31-1-saved | en | direct | 2 | context, constraints | — |
| g-950 | return-12-31-1-saved | en | conversational | 2 | context, constraints | — |
| g-951 | return-12-31-1-saved | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-952 | return-12-31-1-saved | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-953 | return-12-31-1-active | en | direct | 2 | context, constraints | — |
| g-954 | return-12-31-1-active | en | conversational | 2 | context, constraints | 31 |
| g-955 | return-12-31-1-active | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-956 | return-12-31-1-active | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-957 | return-12-31-1-fresh | en | direct | 2 | context, constraints | — |
| g-958 | return-12-31-1-fresh | en | conversational | 2 | context, constraints | — |
| g-959 | return-12-31-1-fresh | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-960 | return-12-31-1-fresh | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | 18, 19, 20, 21, 22 |
| g-961 | return-13-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-962 | return-13-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-963 | return-13-11-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-964 | return-13-11-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-965 | return-13-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-966 | return-13-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-967 | return-13-11-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-968 | return-13-11-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-969 | return-13-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-970 | return-13-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-971 | return-13-11-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-972 | return-13-11-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-973 | return-13-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-974 | return-13-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-975 | return-13-11-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-976 | return-13-11-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-977 | return-13-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-978 | return-13-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-979 | return-13-11-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-980 | return-13-11-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-981 | return-13-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-982 | return-13-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-983 | return-13-11-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-984 | return-13-11-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-985 | return-13-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-986 | return-13-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-987 | return-13-11-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-988 | return-13-11-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-989 | return-13-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-990 | return-13-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-991 | return-13-11-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-992 | return-13-11-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-993 | return-13-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-994 | return-13-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-995 | return-13-11-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-996 | return-13-11-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-997 | return-13-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-998 | return-13-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-999 | return-13-11-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1000 | return-13-11-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1001 | return-13-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1002 | return-13-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1003 | return-13-31-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1004 | return-13-31-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1005 | return-13-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1006 | return-13-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1007 | return-13-31-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1008 | return-13-31-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1009 | return-13-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1010 | return-13-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1011 | return-13-31-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1012 | return-13-31-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1013 | return-13-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1014 | return-13-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1015 | return-13-31-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1016 | return-13-31-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1017 | return-13-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1018 | return-13-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1019 | return-13-31-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1020 | return-13-31-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1021 | return-13-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1022 | return-13-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1023 | return-13-31-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1024 | return-13-31-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1025 | return-13-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1026 | return-13-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1027 | return-13-31-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1028 | return-13-31-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1029 | return-13-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1030 | return-13-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1031 | return-13-31-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1032 | return-13-31-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1033 | return-13-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1034 | return-13-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1035 | return-13-31-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1036 | return-13-31-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1037 | return-13-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1038 | return-13-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1039 | return-13-31-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1040 | return-13-31-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1041 | return-14-11-0-named | en | direct | 1 | context, constraints | — |
| g-1042 | return-14-11-0-named | en | conversational | 1 | context, constraints | — |
| g-1043 | return-14-11-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1044 | return-14-11-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1045 | return-14-11-0-rank | en | direct | 1 | context, constraints | 11 |
| g-1046 | return-14-11-0-rank | en | conversational | 1 | context, constraints | — |
| g-1047 | return-14-11-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1048 | return-14-11-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1049 | return-14-11-0-saved | en | direct | 1 | context, constraints | — |
| g-1050 | return-14-11-0-saved | en | conversational | 1 | context, constraints | — |
| g-1051 | return-14-11-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1052 | return-14-11-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1053 | return-14-11-0-active | en | direct | 1 | context, constraints | — |
| g-1054 | return-14-11-0-active | en | conversational | 1 | context, constraints | — |
| g-1055 | return-14-11-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1056 | return-14-11-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1057 | return-14-11-0-fresh | en | direct | 1 | context, constraints | — |
| g-1058 | return-14-11-0-fresh | en | conversational | 1 | context, constraints | — |
| g-1059 | return-14-11-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1060 | return-14-11-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1061 | return-14-11-1-named | en | direct | 1 | context, constraints | 11 |
| g-1062 | return-14-11-1-named | en | conversational | 1 | context, constraints | 11 |
| g-1063 | return-14-11-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1064 | return-14-11-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1065 | return-14-11-1-rank | en | direct | 1 | context, constraints | 11 |
| g-1066 | return-14-11-1-rank | en | conversational | 1 | context, constraints | — |
| g-1067 | return-14-11-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1068 | return-14-11-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1069 | return-14-11-1-saved | en | direct | 1 | context, constraints | — |
| g-1070 | return-14-11-1-saved | en | conversational | 1 | context, constraints | — |
| g-1071 | return-14-11-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1072 | return-14-11-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1073 | return-14-11-1-active | en | direct | 1 | context, constraints | — |
| g-1074 | return-14-11-1-active | en | conversational | 1 | context, constraints | — |
| g-1075 | return-14-11-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1076 | return-14-11-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1077 | return-14-11-1-fresh | en | direct | 1 | context, constraints | — |
| g-1078 | return-14-11-1-fresh | en | conversational | 1 | context, constraints | — |
| g-1079 | return-14-11-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1080 | return-14-11-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1081 | return-14-31-0-named | en | direct | 1 | context, constraints | — |
| g-1082 | return-14-31-0-named | en | conversational | 1 | context, constraints | — |
| g-1083 | return-14-31-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1084 | return-14-31-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1085 | return-14-31-0-rank | en | direct | 1 | context, constraints | 31 |
| g-1086 | return-14-31-0-rank | en | conversational | 1 | context, constraints | — |
| g-1087 | return-14-31-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1088 | return-14-31-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1089 | return-14-31-0-saved | en | direct | 1 | context, constraints | — |
| g-1090 | return-14-31-0-saved | en | conversational | 1 | context, constraints | — |
| g-1091 | return-14-31-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1092 | return-14-31-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1093 | return-14-31-0-active | en | direct | 1 | context, constraints | — |
| g-1094 | return-14-31-0-active | en | conversational | 1 | context, constraints | — |
| g-1095 | return-14-31-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1096 | return-14-31-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1097 | return-14-31-0-fresh | en | direct | 1 | context, constraints | — |
| g-1098 | return-14-31-0-fresh | en | conversational | 1 | context, constraints | — |
| g-1099 | return-14-31-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1100 | return-14-31-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1101 | return-14-31-1-named | en | direct | 1 | context, constraints | 31 |
| g-1102 | return-14-31-1-named | en | conversational | 1 | context, constraints | 31 |
| g-1103 | return-14-31-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1104 | return-14-31-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1105 | return-14-31-1-rank | en | direct | 1 | context, constraints | 31 |
| g-1106 | return-14-31-1-rank | en | conversational | 1 | context, constraints | — |
| g-1107 | return-14-31-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1108 | return-14-31-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1109 | return-14-31-1-saved | en | direct | 1 | context, constraints | — |
| g-1110 | return-14-31-1-saved | en | conversational | 1 | context, constraints | — |
| g-1111 | return-14-31-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1112 | return-14-31-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1113 | return-14-31-1-active | en | direct | 1 | context, constraints | — |
| g-1114 | return-14-31-1-active | en | conversational | 1 | context, constraints | — |
| g-1115 | return-14-31-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1116 | return-14-31-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1117 | return-14-31-1-fresh | en | direct | 1 | context, constraints | — |
| g-1118 | return-14-31-1-fresh | en | conversational | 1 | context, constraints | — |
| g-1119 | return-14-31-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1120 | return-14-31-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1122 | return-15-11-0-named | en | conversational | 11 | tool_sequence, context, cards, constraints | — |
| g-1126 | return-15-11-0-rank | en | conversational | 11 | context, constraints | — |
| g-1127 | return-15-11-0-rank | zh | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1128 | return-15-11-0-rank | zh | conversational | 11 | context, constraints | — |
| g-1130 | return-15-11-0-saved | en | conversational | 11 | tool_sequence, context, cards, protected | 11 |
| g-1134 | return-15-11-0-active | en | conversational | 11 | tool_sequence, decision, context, cards, constraints | — |
| g-1136 | return-15-11-0-active | zh | conversational | 11 | tool_sequence, decision, context, cards, constraints | — |
| g-1140 | return-15-11-0-fresh | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1146 | return-15-11-1-rank | en | conversational | 11 | context, constraints | — |
| g-1147 | return-15-11-1-rank | zh | direct | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-1148 | return-15-11-1-rank | zh | conversational | 11 | context, constraints | — |
| g-1150 | return-15-11-1-saved | en | conversational | 11 | context | — |
| g-1160 | return-15-11-1-fresh | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1162 | return-15-31-0-named | en | conversational | 31 | tool_sequence, context, cards, constraints | — |
| g-1163 | return-15-31-0-named | zh | direct | 18 | tool_sequence, reference, context | — |
| g-1164 | return-15-31-0-named | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-1166 | return-15-31-0-rank | en | conversational | 31 | context, constraints | — |
| g-1167 | return-15-31-0-rank | zh | direct | 18 | tool_sequence, reference, context | — |
| g-1168 | return-15-31-0-rank | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-1170 | return-15-31-0-saved | en | conversational | 31 | tool_sequence, context, cards, protected | 31 |
| g-1171 | return-15-31-0-saved | zh | direct | 18 | tool_sequence, reference, context | — |
| g-1172 | return-15-31-0-saved | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-1174 | return-15-31-0-active | en | conversational | 31 | tool_sequence, decision, context, cards, constraints | — |
| g-1175 | return-15-31-0-active | zh | direct | 18 | tool_sequence, reference, context | — |
| g-1176 | return-15-31-0-active | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-1179 | return-15-31-0-fresh | zh | direct | 18 | tool_sequence, reference, context | — |
| g-1180 | return-15-31-0-fresh | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-1183 | return-15-31-1-named | zh | direct | 18 | tool_sequence, reference, context | — |
| g-1184 | return-15-31-1-named | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-1186 | return-15-31-1-rank | en | conversational | 31 | context, constraints | — |
| g-1187 | return-15-31-1-rank | zh | direct | 18 | tool_sequence, reference, context | — |
| g-1188 | return-15-31-1-rank | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-1190 | return-15-31-1-saved | en | conversational | 31 | context | — |
| g-1191 | return-15-31-1-saved | zh | direct | 18 | tool_sequence, reference, context | — |
| g-1192 | return-15-31-1-saved | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-1195 | return-15-31-1-active | zh | direct | 18 | tool_sequence, reference, context | — |
| g-1196 | return-15-31-1-active | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-1199 | return-15-31-1-fresh | zh | direct | 18 | tool_sequence, reference, context | — |
| g-1200 | return-15-31-1-fresh | zh | conversational | 18 | tool_sequence, reference, context | — |
| g-1201 | return-16-11-0-named | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1202 | return-16-11-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1203 | return-16-11-0-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1204 | return-16-11-0-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1205 | return-16-11-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1206 | return-16-11-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1207 | return-16-11-0-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1208 | return-16-11-0-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1209 | return-16-11-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints | 11 |
| g-1210 | return-16-11-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1211 | return-16-11-0-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1212 | return-16-11-0-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1213 | return-16-11-0-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1214 | return-16-11-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1215 | return-16-11-0-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1216 | return-16-11-0-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1217 | return-16-11-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1218 | return-16-11-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1219 | return-16-11-0-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1220 | return-16-11-0-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1221 | return-16-11-1-named | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1222 | return-16-11-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1223 | return-16-11-1-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1224 | return-16-11-1-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1225 | return-16-11-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1226 | return-16-11-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1227 | return-16-11-1-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1228 | return-16-11-1-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1229 | return-16-11-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1230 | return-16-11-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1231 | return-16-11-1-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1232 | return-16-11-1-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1233 | return-16-11-1-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1234 | return-16-11-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1235 | return-16-11-1-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1236 | return-16-11-1-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1237 | return-16-11-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1238 | return-16-11-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1239 | return-16-11-1-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1240 | return-16-11-1-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1241 | return-16-31-0-named | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1242 | return-16-31-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1243 | return-16-31-0-named | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1244 | return-16-31-0-named | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1245 | return-16-31-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1246 | return-16-31-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1247 | return-16-31-0-rank | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1248 | return-16-31-0-rank | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1249 | return-16-31-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints | 31 |
| g-1250 | return-16-31-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1251 | return-16-31-0-saved | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1252 | return-16-31-0-saved | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1253 | return-16-31-0-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1254 | return-16-31-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1255 | return-16-31-0-active | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1256 | return-16-31-0-active | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1257 | return-16-31-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1258 | return-16-31-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1259 | return-16-31-0-fresh | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1260 | return-16-31-0-fresh | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1261 | return-16-31-1-named | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1262 | return-16-31-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1263 | return-16-31-1-named | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1264 | return-16-31-1-named | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1265 | return-16-31-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1266 | return-16-31-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1267 | return-16-31-1-rank | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1268 | return-16-31-1-rank | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1269 | return-16-31-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1270 | return-16-31-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1271 | return-16-31-1-saved | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1272 | return-16-31-1-saved | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1273 | return-16-31-1-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1274 | return-16-31-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1275 | return-16-31-1-active | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1276 | return-16-31-1-active | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1277 | return-16-31-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1278 | return-16-31-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1279 | return-16-31-1-fresh | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1280 | return-16-31-1-fresh | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1281 | return-17-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1282 | return-17-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1283 | return-17-11-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1284 | return-17-11-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1285 | return-17-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1286 | return-17-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1287 | return-17-11-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1288 | return-17-11-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1289 | return-17-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1290 | return-17-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1291 | return-17-11-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1292 | return-17-11-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1293 | return-17-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1294 | return-17-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1295 | return-17-11-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1296 | return-17-11-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1297 | return-17-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1298 | return-17-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1299 | return-17-11-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1300 | return-17-11-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1301 | return-17-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1302 | return-17-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1303 | return-17-11-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | 11 |
| g-1304 | return-17-11-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | 11 |
| g-1305 | return-17-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1306 | return-17-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1307 | return-17-11-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1308 | return-17-11-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1309 | return-17-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1310 | return-17-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1311 | return-17-11-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1312 | return-17-11-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1313 | return-17-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1314 | return-17-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1315 | return-17-11-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1316 | return-17-11-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1317 | return-17-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1318 | return-17-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1319 | return-17-11-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1320 | return-17-11-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1321 | return-17-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1322 | return-17-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1323 | return-17-31-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1324 | return-17-31-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1325 | return-17-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1326 | return-17-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1327 | return-17-31-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1328 | return-17-31-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1329 | return-17-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1330 | return-17-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1331 | return-17-31-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1332 | return-17-31-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1333 | return-17-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1334 | return-17-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1335 | return-17-31-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1336 | return-17-31-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1337 | return-17-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1338 | return-17-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1339 | return-17-31-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1340 | return-17-31-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1341 | return-17-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1342 | return-17-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1343 | return-17-31-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | 31 |
| g-1344 | return-17-31-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | 31 |
| g-1345 | return-17-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1346 | return-17-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1347 | return-17-31-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1348 | return-17-31-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1349 | return-17-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1350 | return-17-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1351 | return-17-31-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1352 | return-17-31-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1353 | return-17-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1354 | return-17-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1355 | return-17-31-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1356 | return-17-31-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1357 | return-17-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1358 | return-17-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1359 | return-17-31-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1360 | return-17-31-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1361 | return-18-11-0-named | en | direct | 4 | context, protected | — |
| g-1362 | return-18-11-0-named | en | conversational | 4 | context, protected | — |
| g-1365 | return-18-11-0-rank | en | direct | 4 | context, protected | 11 |
| g-1366 | return-18-11-0-rank | en | conversational | 4 | context, protected | 11 |
| g-1367 | return-18-11-0-rank | zh | direct | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1369 | return-18-11-0-saved | en | direct | 4 | context, protected | 11 |
| g-1370 | return-18-11-0-saved | en | conversational | 4 | context, protected | 11 |
| g-1373 | return-18-11-0-active | en | direct | 4 | context, protected | — |
| g-1374 | return-18-11-0-active | en | conversational | 4 | context, protected | — |
| g-1377 | return-18-11-0-fresh | en | direct | 4 | context, protected | — |
| g-1378 | return-18-11-0-fresh | en | conversational | 4 | context, protected | — |
| g-1379 | return-18-11-0-fresh | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1381 | return-18-11-1-named | en | direct | 4 | context, protected | 11 |
| g-1382 | return-18-11-1-named | en | conversational | 4 | context, protected | 11 |
| g-1385 | return-18-11-1-rank | en | direct | 4 | context, protected | 11 |
| g-1386 | return-18-11-1-rank | en | conversational | 4 | context, protected | 11 |
| g-1387 | return-18-11-1-rank | zh | direct | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-1389 | return-18-11-1-saved | en | direct | 4 | context, protected | — |
| g-1390 | return-18-11-1-saved | en | conversational | 4 | context, protected | — |
| g-1393 | return-18-11-1-active | en | direct | 4 | context, protected | — |
| g-1394 | return-18-11-1-active | en | conversational | 4 | context, protected | — |
| g-1397 | return-18-11-1-fresh | en | direct | 4 | context, protected | — |
| g-1398 | return-18-11-1-fresh | en | conversational | 4 | context, protected | — |
| g-1399 | return-18-11-1-fresh | zh | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1401 | return-18-31-0-named | en | direct | 4 | context, protected | 6, 7, 10 |
| g-1402 | return-18-31-0-named | en | conversational | 4 | context, protected | 6, 7, 10 |
| g-1403 | return-18-31-0-named | zh | direct | 13 | tool_sequence, decision, context | — |
| g-1404 | return-18-31-0-named | zh | conversational | 13 | tool_sequence, decision, context | — |
| g-1405 | return-18-31-0-rank | en | direct | 4 | context, protected | 6, 7, 10, 31 |
| g-1406 | return-18-31-0-rank | en | conversational | 4 | context, protected | 6, 7, 10, 31 |
| g-1407 | return-18-31-0-rank | zh | direct | 13 | tool_sequence, decision, context | — |
| g-1408 | return-18-31-0-rank | zh | conversational | 13 | tool_sequence, decision, context | — |
| g-1409 | return-18-31-0-saved | en | direct | 4 | context, protected | 6, 7, 10, 31 |
| g-1410 | return-18-31-0-saved | en | conversational | 4 | context, protected | 6, 7, 10, 31 |
| g-1411 | return-18-31-0-saved | zh | direct | 13 | tool_sequence, decision, context | — |
| g-1412 | return-18-31-0-saved | zh | conversational | 13 | tool_sequence, decision, context | — |
| g-1413 | return-18-31-0-active | en | direct | 4 | context, protected | 6, 7, 10 |
| g-1414 | return-18-31-0-active | en | conversational | 4 | context, protected | 6, 7, 10 |
| g-1415 | return-18-31-0-active | zh | direct | 13 | tool_sequence, decision, context | — |
| g-1416 | return-18-31-0-active | zh | conversational | 13 | tool_sequence, decision, context | — |
| g-1417 | return-18-31-0-fresh | en | direct | 4 | context, protected | 6, 7, 10 |
| g-1418 | return-18-31-0-fresh | en | conversational | 4 | context, protected | 6, 7, 10 |
| g-1419 | return-18-31-0-fresh | zh | direct | 13 | tool_sequence, decision, context | — |
| g-1420 | return-18-31-0-fresh | zh | conversational | 13 | tool_sequence, decision, context | — |
| g-1421 | return-18-31-1-named | en | direct | 4 | context, protected | 6, 7, 9, 10, 31 |
| g-1422 | return-18-31-1-named | en | conversational | 4 | context, protected | 6, 7, 9, 10, 31 |
| g-1423 | return-18-31-1-named | zh | direct | 13 | tool_sequence, decision, context | — |
| g-1424 | return-18-31-1-named | zh | conversational | 13 | tool_sequence, decision, context | — |
| g-1425 | return-18-31-1-rank | en | direct | 4 | context, protected | 6, 7, 9, 10, 31 |
| g-1426 | return-18-31-1-rank | en | conversational | 4 | context, protected | 6, 7, 9, 10, 31 |
| g-1427 | return-18-31-1-rank | zh | direct | 13 | tool_sequence, decision, context | — |
| g-1428 | return-18-31-1-rank | zh | conversational | 13 | tool_sequence, decision, context | — |
| g-1429 | return-18-31-1-saved | en | direct | 4 | context, protected | 6, 7, 9, 10 |
| g-1430 | return-18-31-1-saved | en | conversational | 4 | context, protected | 6, 7, 9, 10 |
| g-1431 | return-18-31-1-saved | zh | direct | 13 | tool_sequence, decision, context | — |
| g-1432 | return-18-31-1-saved | zh | conversational | 13 | tool_sequence, decision, context | — |
| g-1433 | return-18-31-1-active | en | direct | 4 | context, protected | 6, 7, 9, 10 |
| g-1434 | return-18-31-1-active | en | conversational | 4 | context, protected | 6, 7, 9, 10 |
| g-1435 | return-18-31-1-active | zh | direct | 13 | tool_sequence, decision, context | — |
| g-1436 | return-18-31-1-active | zh | conversational | 13 | tool_sequence, decision, context | — |
| g-1437 | return-18-31-1-fresh | en | direct | 4 | context, protected | 6, 7, 9, 10 |
| g-1438 | return-18-31-1-fresh | en | conversational | 4 | context, protected | 6, 7, 9, 10 |
| g-1439 | return-18-31-1-fresh | zh | direct | 13 | tool_sequence, decision, context | — |
| g-1440 | return-18-31-1-fresh | zh | conversational | 13 | tool_sequence, decision, context | — |
| g-1442 | return-19-11-0-named | en | conversational | 11 | tool_sequence | — |
| g-1443 | return-19-11-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1444 | return-19-11-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1447 | return-19-11-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1448 | return-19-11-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1451 | return-19-11-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1452 | return-19-11-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1455 | return-19-11-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1456 | return-19-11-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1457 | return-19-11-0-fresh | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1459 | return-19-11-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1460 | return-19-11-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1463 | return-19-11-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1464 | return-19-11-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1467 | return-19-11-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1468 | return-19-11-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1471 | return-19-11-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1472 | return-19-11-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1475 | return-19-11-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1476 | return-19-11-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1477 | return-19-11-1-fresh | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1479 | return-19-11-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1480 | return-19-11-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1482 | return-19-31-0-named | en | conversational | 31 | tool_sequence | — |
| g-1483 | return-19-31-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1484 | return-19-31-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1487 | return-19-31-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1488 | return-19-31-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1491 | return-19-31-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1492 | return-19-31-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1495 | return-19-31-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1496 | return-19-31-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1497 | return-19-31-0-fresh | en | direct | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-1499 | return-19-31-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1500 | return-19-31-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1503 | return-19-31-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1504 | return-19-31-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1507 | return-19-31-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1508 | return-19-31-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1511 | return-19-31-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1512 | return-19-31-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1515 | return-19-31-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1516 | return-19-31-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1517 | return-19-31-1-fresh | en | direct | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-1519 | return-19-31-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1520 | return-19-31-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1521 | return-20-11-0-named | en | direct | 2 | context, constraints, protected | 2 |
| g-1522 | return-20-11-0-named | en | conversational | 2 | context, constraints, protected | 2 |
| g-1523 | return-20-11-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1524 | return-20-11-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1525 | return-20-11-0-rank | en | direct | 2 | context, constraints, protected | 2 |
| g-1526 | return-20-11-0-rank | en | conversational | 2 | context, constraints, protected | 2 |
| g-1527 | return-20-11-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1528 | return-20-11-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1529 | return-20-11-0-saved | en | direct | 2 | context, constraints, protected | 2 |
| g-1530 | return-20-11-0-saved | en | conversational | 2 | context, constraints, protected | 2 |
| g-1531 | return-20-11-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1532 | return-20-11-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1533 | return-20-11-0-active | en | direct | 2 | context, constraints, protected | 2 |
| g-1534 | return-20-11-0-active | en | conversational | 2 | context, constraints, protected | 2 |
| g-1535 | return-20-11-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1536 | return-20-11-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1537 | return-20-11-0-fresh | en | direct | 2 | context, constraints, protected | 2 |
| g-1538 | return-20-11-0-fresh | en | conversational | 2 | context, constraints, protected | 2 |
| g-1539 | return-20-11-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1540 | return-20-11-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1541 | return-20-11-1-named | en | direct | 2 | context, constraints, protected | 2, 6 |
| g-1542 | return-20-11-1-named | en | conversational | 2 | context, constraints, protected | 2, 6 |
| g-1543 | return-20-11-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1544 | return-20-11-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1545 | return-20-11-1-rank | en | direct | 2 | context, constraints, protected | 2, 6 |
| g-1546 | return-20-11-1-rank | en | conversational | 2 | context, constraints, protected | 2, 6 |
| g-1547 | return-20-11-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1548 | return-20-11-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1549 | return-20-11-1-saved | en | direct | 2 | context, constraints, protected | 2, 6 |
| g-1550 | return-20-11-1-saved | en | conversational | 2 | context, constraints, protected | 2, 6 |
| g-1551 | return-20-11-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1552 | return-20-11-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1553 | return-20-11-1-active | en | direct | 2 | context, constraints, protected | 2, 6 |
| g-1554 | return-20-11-1-active | en | conversational | 2 | context, constraints, protected | 2, 6 |
| g-1555 | return-20-11-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1556 | return-20-11-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1557 | return-20-11-1-fresh | en | direct | 2 | context, constraints, protected | 2, 6 |
| g-1558 | return-20-11-1-fresh | en | conversational | 2 | context, constraints, protected | 2, 6 |
| g-1559 | return-20-11-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1560 | return-20-11-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1561 | return-20-31-0-named | en | direct | 2 | context, constraints, protected | 2 |
| g-1562 | return-20-31-0-named | en | conversational | 2 | context, constraints, protected | 2 |
| g-1563 | return-20-31-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1564 | return-20-31-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1565 | return-20-31-0-rank | en | direct | 2 | context, constraints, protected | 2 |
| g-1566 | return-20-31-0-rank | en | conversational | 2 | context, constraints, protected | 2 |
| g-1567 | return-20-31-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1568 | return-20-31-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1569 | return-20-31-0-saved | en | direct | 2 | context, constraints, protected | 2 |
| g-1570 | return-20-31-0-saved | en | conversational | 2 | context, constraints, protected | 2 |
| g-1571 | return-20-31-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1572 | return-20-31-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1573 | return-20-31-0-active | en | direct | 2 | context, constraints, protected | 2 |
| g-1574 | return-20-31-0-active | en | conversational | 2 | context, constraints, protected | 2 |
| g-1575 | return-20-31-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1576 | return-20-31-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1577 | return-20-31-0-fresh | en | direct | 2 | context, constraints, protected | 2 |
| g-1578 | return-20-31-0-fresh | en | conversational | 2 | context, constraints, protected | 2 |
| g-1579 | return-20-31-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1580 | return-20-31-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1581 | return-20-31-1-named | en | direct | 2 | context, constraints, protected | 2, 6 |
| g-1582 | return-20-31-1-named | en | conversational | 2 | context, constraints, protected | 2, 6 |
| g-1583 | return-20-31-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1584 | return-20-31-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1585 | return-20-31-1-rank | en | direct | 2 | context, constraints, protected | 2, 6 |
| g-1586 | return-20-31-1-rank | en | conversational | 2 | context, constraints, protected | 2, 6 |
| g-1587 | return-20-31-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1588 | return-20-31-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1589 | return-20-31-1-saved | en | direct | 2 | context, constraints, protected | 2, 6 |
| g-1590 | return-20-31-1-saved | en | conversational | 2 | context, constraints, protected | 2, 6 |
| g-1591 | return-20-31-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1592 | return-20-31-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1593 | return-20-31-1-active | en | direct | 2 | context, constraints, protected | 2, 6 |
| g-1594 | return-20-31-1-active | en | conversational | 2 | context, constraints, protected | 2, 6 |
| g-1595 | return-20-31-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1596 | return-20-31-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1597 | return-20-31-1-fresh | en | direct | 2 | context, constraints, protected | 2, 6 |
| g-1598 | return-20-31-1-fresh | en | conversational | 2 | context, constraints, protected | 2, 6 |
| g-1599 | return-20-31-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1600 | return-20-31-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1601 | return-21-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1602 | return-21-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1603 | return-21-11-0-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1604 | return-21-11-0-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1605 | return-21-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1606 | return-21-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1607 | return-21-11-0-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1608 | return-21-11-0-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1609 | return-21-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1610 | return-21-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1611 | return-21-11-0-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1612 | return-21-11-0-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1613 | return-21-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1614 | return-21-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1615 | return-21-11-0-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1616 | return-21-11-0-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1617 | return-21-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1618 | return-21-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1619 | return-21-11-0-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1620 | return-21-11-0-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1621 | return-21-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1622 | return-21-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1623 | return-21-11-1-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1624 | return-21-11-1-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1625 | return-21-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1626 | return-21-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1627 | return-21-11-1-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1628 | return-21-11-1-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1629 | return-21-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1630 | return-21-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1631 | return-21-11-1-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1632 | return-21-11-1-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1633 | return-21-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1634 | return-21-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1635 | return-21-11-1-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1636 | return-21-11-1-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1637 | return-21-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1638 | return-21-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1639 | return-21-11-1-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1640 | return-21-11-1-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1641 | return-21-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1642 | return-21-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1643 | return-21-31-0-named | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1644 | return-21-31-0-named | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1645 | return-21-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1646 | return-21-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1647 | return-21-31-0-rank | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1648 | return-21-31-0-rank | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1649 | return-21-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1650 | return-21-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1651 | return-21-31-0-saved | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1652 | return-21-31-0-saved | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1653 | return-21-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1654 | return-21-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1655 | return-21-31-0-active | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1656 | return-21-31-0-active | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1657 | return-21-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1658 | return-21-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1659 | return-21-31-0-fresh | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1660 | return-21-31-0-fresh | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1661 | return-21-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1662 | return-21-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1663 | return-21-31-1-named | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1664 | return-21-31-1-named | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1665 | return-21-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1666 | return-21-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1667 | return-21-31-1-rank | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1668 | return-21-31-1-rank | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1669 | return-21-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1670 | return-21-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1671 | return-21-31-1-saved | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1672 | return-21-31-1-saved | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1673 | return-21-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1674 | return-21-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1675 | return-21-31-1-active | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1676 | return-21-31-1-active | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1677 | return-21-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1678 | return-21-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1679 | return-21-31-1-fresh | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1680 | return-21-31-1-fresh | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1681 | return-22-11-0-named | en | direct | 2 | context, constraints | — |
| g-1682 | return-22-11-0-named | en | conversational | 2 | context, constraints | — |
| g-1685 | return-22-11-0-rank | en | direct | 2 | context, constraints | — |
| g-1686 | return-22-11-0-rank | en | conversational | 2 | context, constraints | — |
| g-1689 | return-22-11-0-saved | en | direct | 2 | context, constraints | — |
| g-1690 | return-22-11-0-saved | en | conversational | 2 | context, constraints | — |
| g-1693 | return-22-11-0-active | en | direct | 2 | context, constraints | — |
| g-1694 | return-22-11-0-active | en | conversational | 2 | context, constraints | — |
| g-1697 | return-22-11-0-fresh | en | direct | 2 | context, constraints | — |
| g-1698 | return-22-11-0-fresh | en | conversational | 2 | context, constraints | — |
| g-1701 | return-22-11-1-named | en | direct | 2 | context, constraints | — |
| g-1702 | return-22-11-1-named | en | conversational | 2 | context, constraints | — |
| g-1705 | return-22-11-1-rank | en | direct | 2 | context, constraints | — |
| g-1706 | return-22-11-1-rank | en | conversational | 2 | context, constraints | — |
| g-1709 | return-22-11-1-saved | en | direct | 2 | context, constraints | 11 |
| g-1710 | return-22-11-1-saved | en | conversational | 2 | context, constraints | — |
| g-1713 | return-22-11-1-active | en | direct | 2 | context, constraints | — |
| g-1714 | return-22-11-1-active | en | conversational | 2 | context, constraints | — |
| g-1717 | return-22-11-1-fresh | en | direct | 2 | context, constraints | — |
| g-1718 | return-22-11-1-fresh | en | conversational | 2 | context, constraints | — |
| g-1721 | return-22-31-0-named | en | direct | 2 | context, constraints | — |
| g-1722 | return-22-31-0-named | en | conversational | 2 | context, constraints | — |
| g-1723 | return-22-31-0-named | zh | direct | 28 | tool_sequence, reference, context | — |
| g-1724 | return-22-31-0-named | zh | conversational | 28 | tool_sequence, reference, context | — |
| g-1725 | return-22-31-0-rank | en | direct | 2 | context, constraints | — |
| g-1726 | return-22-31-0-rank | en | conversational | 2 | context, constraints | — |
| g-1727 | return-22-31-0-rank | zh | direct | 28 | tool_sequence, reference, context | — |
| g-1728 | return-22-31-0-rank | zh | conversational | 28 | tool_sequence, reference, context | — |
| g-1729 | return-22-31-0-saved | en | direct | 2 | context, constraints | — |
| g-1730 | return-22-31-0-saved | en | conversational | 2 | context, constraints | — |
| g-1731 | return-22-31-0-saved | zh | direct | 28 | tool_sequence, reference, context | — |
| g-1732 | return-22-31-0-saved | zh | conversational | 28 | tool_sequence, reference, context | — |
| g-1733 | return-22-31-0-active | en | direct | 2 | context, constraints | — |
| g-1734 | return-22-31-0-active | en | conversational | 2 | context, constraints | — |
| g-1735 | return-22-31-0-active | zh | direct | 28 | tool_sequence, reference, context | — |
| g-1736 | return-22-31-0-active | zh | conversational | 28 | tool_sequence, reference, context | — |
| g-1737 | return-22-31-0-fresh | en | direct | 2 | context, constraints | — |
| g-1738 | return-22-31-0-fresh | en | conversational | 2 | context, constraints | — |
| g-1739 | return-22-31-0-fresh | zh | direct | 28 | tool_sequence, reference, context | — |
| g-1740 | return-22-31-0-fresh | zh | conversational | 28 | tool_sequence, reference, context | — |
| g-1741 | return-22-31-1-named | en | direct | 2 | context, constraints | — |
| g-1742 | return-22-31-1-named | en | conversational | 2 | context, constraints | — |
| g-1743 | return-22-31-1-named | zh | direct | 28 | tool_sequence, reference, context | — |
| g-1744 | return-22-31-1-named | zh | conversational | 28 | tool_sequence, reference, context | — |
| g-1745 | return-22-31-1-rank | en | direct | 2 | context, constraints | — |
| g-1746 | return-22-31-1-rank | en | conversational | 2 | context, constraints | — |
| g-1747 | return-22-31-1-rank | zh | direct | 28 | tool_sequence, reference, context | — |
| g-1748 | return-22-31-1-rank | zh | conversational | 28 | tool_sequence, reference, context | — |
| g-1749 | return-22-31-1-saved | en | direct | 2 | context, constraints | 31 |
| g-1750 | return-22-31-1-saved | en | conversational | 2 | context, constraints | — |
| g-1751 | return-22-31-1-saved | zh | direct | 28 | tool_sequence, reference, context | — |
| g-1752 | return-22-31-1-saved | zh | conversational | 28 | tool_sequence, reference, context | — |
| g-1753 | return-22-31-1-active | en | direct | 2 | context, constraints | — |
| g-1754 | return-22-31-1-active | en | conversational | 2 | context, constraints | — |
| g-1755 | return-22-31-1-active | zh | direct | 28 | tool_sequence, reference, context | — |
| g-1756 | return-22-31-1-active | zh | conversational | 28 | tool_sequence, reference, context | — |
| g-1757 | return-22-31-1-fresh | en | direct | 2 | context, constraints | — |
| g-1758 | return-22-31-1-fresh | en | conversational | 2 | context, constraints | — |
| g-1759 | return-22-31-1-fresh | zh | direct | 28 | tool_sequence, reference, context | — |
| g-1760 | return-22-31-1-fresh | zh | conversational | 28 | tool_sequence, reference, context | — |
| g-1762 | return-23-11-0-named | en | conversational | 11 | context, constraints, protected | 11 |
| g-1763 | return-23-11-0-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1764 | return-23-11-0-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1765 | return-23-11-0-rank | en | direct | 11 | tool_sequence, decision, context | — |
| g-1767 | return-23-11-0-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1768 | return-23-11-0-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1771 | return-23-11-0-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1772 | return-23-11-0-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1775 | return-23-11-0-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1776 | return-23-11-0-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1779 | return-23-11-0-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1780 | return-23-11-0-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1782 | return-23-11-1-named | en | conversational | 11 | tool_sequence, context, cards, protected | — |
| g-1783 | return-23-11-1-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1784 | return-23-11-1-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1785 | return-23-11-1-rank | en | direct | 11 | tool_sequence, decision, context | — |
| g-1787 | return-23-11-1-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1788 | return-23-11-1-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1791 | return-23-11-1-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1792 | return-23-11-1-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1795 | return-23-11-1-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1796 | return-23-11-1-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1799 | return-23-11-1-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1800 | return-23-11-1-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1802 | return-23-31-0-named | en | conversational | 31 | context, constraints, protected | 31 |
| g-1803 | return-23-31-0-named | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1804 | return-23-31-0-named | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1805 | return-23-31-0-rank | en | direct | 31 | tool_sequence, decision, context | — |
| g-1807 | return-23-31-0-rank | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1808 | return-23-31-0-rank | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1811 | return-23-31-0-saved | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1812 | return-23-31-0-saved | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1813 | return-23-31-0-active | en | direct | 31 | tool_sequence, reference, context | — |
| g-1815 | return-23-31-0-active | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1816 | return-23-31-0-active | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1819 | return-23-31-0-fresh | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1820 | return-23-31-0-fresh | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1822 | return-23-31-1-named | en | conversational | 31 | tool_sequence, context, cards, protected | — |
| g-1823 | return-23-31-1-named | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1824 | return-23-31-1-named | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1825 | return-23-31-1-rank | en | direct | 31 | tool_sequence, decision, context | — |
| g-1827 | return-23-31-1-rank | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1828 | return-23-31-1-rank | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1831 | return-23-31-1-saved | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1832 | return-23-31-1-saved | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1835 | return-23-31-1-active | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1836 | return-23-31-1-active | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1839 | return-23-31-1-fresh | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1840 | return-23-31-1-fresh | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1841 | return-24-11-0-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1842 | return-24-11-0-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1843 | return-24-11-0-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1844 | return-24-11-0-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1845 | return-24-11-0-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1846 | return-24-11-0-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1847 | return-24-11-0-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1848 | return-24-11-0-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1849 | return-24-11-0-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1850 | return-24-11-0-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1851 | return-24-11-0-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1852 | return-24-11-0-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1853 | return-24-11-0-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1854 | return-24-11-0-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1855 | return-24-11-0-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1856 | return-24-11-0-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1857 | return-24-11-0-fresh | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1858 | return-24-11-0-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1859 | return-24-11-0-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1860 | return-24-11-0-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1861 | return-24-11-1-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1862 | return-24-11-1-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1863 | return-24-11-1-named | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1864 | return-24-11-1-named | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1865 | return-24-11-1-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1866 | return-24-11-1-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1867 | return-24-11-1-rank | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1868 | return-24-11-1-rank | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1869 | return-24-11-1-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1870 | return-24-11-1-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1871 | return-24-11-1-saved | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1872 | return-24-11-1-saved | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1873 | return-24-11-1-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1874 | return-24-11-1-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1875 | return-24-11-1-active | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1876 | return-24-11-1-active | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1877 | return-24-11-1-fresh | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1878 | return-24-11-1-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1879 | return-24-11-1-fresh | zh | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1880 | return-24-11-1-fresh | zh | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1881 | return-24-31-0-named | en | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1882 | return-24-31-0-named | en | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1883 | return-24-31-0-named | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1884 | return-24-31-0-named | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1885 | return-24-31-0-rank | en | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1886 | return-24-31-0-rank | en | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1887 | return-24-31-0-rank | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1888 | return-24-31-0-rank | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1889 | return-24-31-0-saved | en | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1890 | return-24-31-0-saved | en | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1891 | return-24-31-0-saved | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1892 | return-24-31-0-saved | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1893 | return-24-31-0-active | en | direct | 17 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1894 | return-24-31-0-active | en | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1895 | return-24-31-0-active | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1896 | return-24-31-0-active | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1897 | return-24-31-0-fresh | en | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1898 | return-24-31-0-fresh | en | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1899 | return-24-31-0-fresh | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1900 | return-24-31-0-fresh | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1901 | return-24-31-1-named | en | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1902 | return-24-31-1-named | en | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1903 | return-24-31-1-named | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1904 | return-24-31-1-named | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1905 | return-24-31-1-rank | en | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1906 | return-24-31-1-rank | en | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1907 | return-24-31-1-rank | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1908 | return-24-31-1-rank | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1909 | return-24-31-1-saved | en | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1910 | return-24-31-1-saved | en | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1911 | return-24-31-1-saved | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1912 | return-24-31-1-saved | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1913 | return-24-31-1-active | en | direct | 17 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1914 | return-24-31-1-active | en | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1915 | return-24-31-1-active | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1916 | return-24-31-1-active | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1917 | return-24-31-1-fresh | en | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1918 | return-24-31-1-fresh | en | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1919 | return-24-31-1-fresh | zh | direct | 17 | tool_sequence, context, cards, constraints, protected | — |
| g-1920 | return-24-31-1-fresh | zh | conversational | 17 | tool_sequence, context, cards, constraints, protected | — |
