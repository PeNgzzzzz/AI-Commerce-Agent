# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 1440 | g-003 | 麻烦给长款上衣开个没有旧条件的新页面。超过48美元的就别显示了。 | search_products | treatment=literal goal=list | ask_clarification |
| Setup | Different availability filter | 160 | g-721 | Show me your selection of camisoles up to $57. Leave out sold-out styles. | search_products | treatment=literal goal=list | search_products |
| Setup | Different first tool | 40 | g-243 | 有哪些浴袍现在就能下单？只看现货，最贵到76美元。 | search_products | local | read_only |
| Setup | Unexpected question about topic | 40 | g-961 | Let's check stock for t shirts too. My budget there tops out at $57. | search_products | treatment=carry_budget_stock target=first goal=list | ask_clarification |
| Setup | Different category | 40 | g-1841 | I could make $76 work as the new limit. Let's update the cap alone. | refine_search | treatment=literal goal=list | refine_search |
| Ending | Unexpected question about topic | 28 | g-002 | For this search I need jewellery sets alone. Don't spend time on tunics or sweatshirts yet. Keep everything I'd set on my most recent search for that category. On the list you get for me, please pull up the full product page for item #1. | search_products → get_product_details | treatment=carry_filters goal=details | ask_clarification |
| Ending | Unexpected question about budget | 12 | g-018 | For this search I need jewellery sets alone. Don't spend time on tunics or sweatshirts yet. Please clear its saved filters out of this search. Just keep the cost within $62. On the list you get for me, please pull up the full product page for item #1. | search_products → get_product_details | treatment=redirect target=first goal=details | ask_clarification |
| Ending | Unexpected question about compare | 2 | g-669 | Put together a list of lounge shorts for me, please. Look up the amount I last said I'd pay for that category and use only that as a ceiling. On the list you get for me, please walk me through the listing for item #3 in detail. | search_products → get_product_details | treatment=carry_budget source=saved goal=rating | search_products → ask_clarification |
| Ending | Different price bound | 2 | g-894 | It's time to look at rings again. Use the maximum price on the list we're leaving, with nothing else carried over or restored. | search_products | treatment=carry_budget source=saved goal=list | search_products |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-002 | return-01-11-0-named | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-003 | return-01-11-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-004 | return-01-11-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-006 | return-01-11-0-rank | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-007 | return-01-11-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-008 | return-01-11-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-011 | return-01-11-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-012 | return-01-11-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-015 | return-01-11-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-016 | return-01-11-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-017 | return-01-11-0-fresh | en | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-018 | return-01-11-0-fresh | en | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-019 | return-01-11-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-020 | return-01-11-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-023 | return-01-11-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-024 | return-01-11-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-026 | return-01-11-1-rank | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-027 | return-01-11-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-028 | return-01-11-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-031 | return-01-11-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-032 | return-01-11-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-035 | return-01-11-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-036 | return-01-11-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-037 | return-01-11-1-fresh | en | direct | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-038 | return-01-11-1-fresh | en | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-039 | return-01-11-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-040 | return-01-11-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-042 | return-01-31-0-named | en | conversational | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-043 | return-01-31-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-044 | return-01-31-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-046 | return-01-31-0-rank | en | conversational | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-047 | return-01-31-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-048 | return-01-31-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-051 | return-01-31-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-052 | return-01-31-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-055 | return-01-31-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-056 | return-01-31-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-057 | return-01-31-0-fresh | en | direct | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-058 | return-01-31-0-fresh | en | conversational | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-059 | return-01-31-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-060 | return-01-31-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-063 | return-01-31-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-064 | return-01-31-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | 31 |
| g-066 | return-01-31-1-rank | en | conversational | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-067 | return-01-31-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-068 | return-01-31-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-071 | return-01-31-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-072 | return-01-31-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-075 | return-01-31-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-076 | return-01-31-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-077 | return-01-31-1-fresh | en | direct | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-078 | return-01-31-1-fresh | en | conversational | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-079 | return-01-31-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-080 | return-01-31-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-081 | return-02-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-082 | return-02-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-083 | return-02-11-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-084 | return-02-11-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-085 | return-02-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-086 | return-02-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-087 | return-02-11-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-088 | return-02-11-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-089 | return-02-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-090 | return-02-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-091 | return-02-11-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-092 | return-02-11-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-093 | return-02-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-094 | return-02-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-095 | return-02-11-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-096 | return-02-11-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-097 | return-02-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-098 | return-02-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-099 | return-02-11-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-100 | return-02-11-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-101 | return-02-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-102 | return-02-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-103 | return-02-11-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-104 | return-02-11-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-105 | return-02-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-106 | return-02-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-107 | return-02-11-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-108 | return-02-11-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-109 | return-02-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-110 | return-02-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-111 | return-02-11-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-112 | return-02-11-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-113 | return-02-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-114 | return-02-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-115 | return-02-11-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-116 | return-02-11-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-117 | return-02-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-118 | return-02-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-119 | return-02-11-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-120 | return-02-11-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-121 | return-02-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-122 | return-02-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-123 | return-02-31-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-124 | return-02-31-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-125 | return-02-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-126 | return-02-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-127 | return-02-31-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-128 | return-02-31-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-129 | return-02-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-130 | return-02-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-131 | return-02-31-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-132 | return-02-31-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-133 | return-02-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-134 | return-02-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-135 | return-02-31-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-136 | return-02-31-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-137 | return-02-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-138 | return-02-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-139 | return-02-31-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-140 | return-02-31-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-141 | return-02-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-142 | return-02-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-143 | return-02-31-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-144 | return-02-31-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-145 | return-02-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-146 | return-02-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-147 | return-02-31-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-148 | return-02-31-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-149 | return-02-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-150 | return-02-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-151 | return-02-31-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-152 | return-02-31-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-153 | return-02-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-154 | return-02-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-155 | return-02-31-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-156 | return-02-31-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-157 | return-02-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-158 | return-02-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-159 | return-02-31-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-160 | return-02-31-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-161 | return-03-11-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-162 | return-03-11-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-163 | return-03-11-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-164 | return-03-11-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-165 | return-03-11-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-166 | return-03-11-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-167 | return-03-11-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-168 | return-03-11-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-169 | return-03-11-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-170 | return-03-11-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-171 | return-03-11-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-172 | return-03-11-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-173 | return-03-11-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-174 | return-03-11-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-175 | return-03-11-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-176 | return-03-11-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-177 | return-03-11-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-178 | return-03-11-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-179 | return-03-11-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-180 | return-03-11-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-181 | return-03-11-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-182 | return-03-11-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-183 | return-03-11-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-184 | return-03-11-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-185 | return-03-11-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-186 | return-03-11-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-187 | return-03-11-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-188 | return-03-11-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-189 | return-03-11-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-190 | return-03-11-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-191 | return-03-11-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-192 | return-03-11-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-193 | return-03-11-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-194 | return-03-11-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-195 | return-03-11-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-196 | return-03-11-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-197 | return-03-11-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-198 | return-03-11-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-199 | return-03-11-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-200 | return-03-11-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-201 | return-03-31-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-202 | return-03-31-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-203 | return-03-31-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 18, 19, 21 |
| g-204 | return-03-31-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 18, 19, 21 |
| g-205 | return-03-31-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-206 | return-03-31-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-207 | return-03-31-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 18, 19, 21 |
| g-208 | return-03-31-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 18, 19, 21 |
| g-209 | return-03-31-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-210 | return-03-31-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-211 | return-03-31-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 18, 19, 21 |
| g-212 | return-03-31-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 18, 19, 21 |
| g-213 | return-03-31-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-214 | return-03-31-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-215 | return-03-31-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 18, 19, 21 |
| g-216 | return-03-31-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 18, 19, 21 |
| g-217 | return-03-31-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-218 | return-03-31-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-219 | return-03-31-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 18, 19, 21 |
| g-220 | return-03-31-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 18, 19, 21 |
| g-221 | return-03-31-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-222 | return-03-31-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-223 | return-03-31-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-224 | return-03-31-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-225 | return-03-31-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-226 | return-03-31-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-227 | return-03-31-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-228 | return-03-31-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-229 | return-03-31-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-230 | return-03-31-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-231 | return-03-31-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-232 | return-03-31-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-233 | return-03-31-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-234 | return-03-31-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-235 | return-03-31-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-236 | return-03-31-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-237 | return-03-31-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-238 | return-03-31-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-239 | return-03-31-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-240 | return-03-31-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-241 | return-04-11-0-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-242 | return-04-11-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-243 | return-04-11-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-244 | return-04-11-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-245 | return-04-11-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-246 | return-04-11-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-247 | return-04-11-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-248 | return-04-11-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-249 | return-04-11-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-250 | return-04-11-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-251 | return-04-11-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-252 | return-04-11-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-253 | return-04-11-0-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-254 | return-04-11-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-255 | return-04-11-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-256 | return-04-11-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-257 | return-04-11-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-258 | return-04-11-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-259 | return-04-11-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-260 | return-04-11-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-261 | return-04-11-1-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-262 | return-04-11-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-263 | return-04-11-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-264 | return-04-11-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-265 | return-04-11-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-266 | return-04-11-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-267 | return-04-11-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-268 | return-04-11-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-269 | return-04-11-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-270 | return-04-11-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-271 | return-04-11-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-272 | return-04-11-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-273 | return-04-11-1-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-274 | return-04-11-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-275 | return-04-11-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-276 | return-04-11-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-277 | return-04-11-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-278 | return-04-11-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-279 | return-04-11-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-280 | return-04-11-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-281 | return-04-31-0-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-282 | return-04-31-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-283 | return-04-31-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-284 | return-04-31-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-285 | return-04-31-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-286 | return-04-31-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-287 | return-04-31-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-288 | return-04-31-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-289 | return-04-31-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-290 | return-04-31-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-291 | return-04-31-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-292 | return-04-31-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-293 | return-04-31-0-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-294 | return-04-31-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-295 | return-04-31-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-296 | return-04-31-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-297 | return-04-31-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-298 | return-04-31-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-299 | return-04-31-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-300 | return-04-31-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-301 | return-04-31-1-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-302 | return-04-31-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-303 | return-04-31-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-304 | return-04-31-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-305 | return-04-31-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-306 | return-04-31-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-307 | return-04-31-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-308 | return-04-31-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-309 | return-04-31-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-310 | return-04-31-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-311 | return-04-31-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-312 | return-04-31-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-313 | return-04-31-1-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-314 | return-04-31-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-315 | return-04-31-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-316 | return-04-31-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-317 | return-04-31-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-318 | return-04-31-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-319 | return-04-31-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-320 | return-04-31-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-321 | return-05-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-322 | return-05-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-325 | return-05-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-326 | return-05-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-329 | return-05-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-330 | return-05-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-333 | return-05-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-334 | return-05-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-337 | return-05-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-338 | return-05-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-341 | return-05-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-342 | return-05-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-345 | return-05-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-346 | return-05-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-349 | return-05-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-350 | return-05-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-352 | return-05-11-1-saved | zh | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-353 | return-05-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-354 | return-05-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-357 | return-05-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-358 | return-05-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-361 | return-05-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-362 | return-05-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-365 | return-05-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-366 | return-05-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-369 | return-05-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-370 | return-05-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-373 | return-05-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-374 | return-05-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-377 | return-05-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-378 | return-05-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-381 | return-05-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-382 | return-05-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-385 | return-05-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-386 | return-05-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-389 | return-05-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-390 | return-05-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-392 | return-05-31-1-saved | zh | conversational | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-393 | return-05-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-394 | return-05-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-397 | return-05-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-398 | return-05-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-401 | return-06-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-402 | return-06-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-403 | return-06-11-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-404 | return-06-11-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-405 | return-06-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-406 | return-06-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-407 | return-06-11-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-408 | return-06-11-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-409 | return-06-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-410 | return-06-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-411 | return-06-11-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-412 | return-06-11-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-413 | return-06-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-414 | return-06-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-415 | return-06-11-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-416 | return-06-11-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-417 | return-06-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-418 | return-06-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-419 | return-06-11-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-420 | return-06-11-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-421 | return-06-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-422 | return-06-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-423 | return-06-11-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-424 | return-06-11-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-425 | return-06-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-426 | return-06-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-427 | return-06-11-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-428 | return-06-11-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-429 | return-06-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-430 | return-06-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-431 | return-06-11-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-432 | return-06-11-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-433 | return-06-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-434 | return-06-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-435 | return-06-11-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-436 | return-06-11-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-437 | return-06-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-438 | return-06-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-439 | return-06-11-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-440 | return-06-11-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-441 | return-06-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-442 | return-06-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-443 | return-06-31-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-444 | return-06-31-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-445 | return-06-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-446 | return-06-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-447 | return-06-31-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-448 | return-06-31-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-449 | return-06-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-450 | return-06-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-451 | return-06-31-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-452 | return-06-31-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-453 | return-06-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-454 | return-06-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-455 | return-06-31-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-456 | return-06-31-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-457 | return-06-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-458 | return-06-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-459 | return-06-31-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-460 | return-06-31-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-461 | return-06-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 31 |
| g-462 | return-06-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 31 |
| g-463 | return-06-31-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-464 | return-06-31-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-465 | return-06-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-466 | return-06-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-467 | return-06-31-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-468 | return-06-31-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-469 | return-06-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-470 | return-06-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-471 | return-06-31-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-472 | return-06-31-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-473 | return-06-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-474 | return-06-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-475 | return-06-31-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-476 | return-06-31-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-477 | return-06-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-478 | return-06-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-479 | return-06-31-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-480 | return-06-31-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-481 | return-07-11-0-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-482 | return-07-11-0-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-483 | return-07-11-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-484 | return-07-11-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-485 | return-07-11-0-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-486 | return-07-11-0-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-487 | return-07-11-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-488 | return-07-11-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-489 | return-07-11-0-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-490 | return-07-11-0-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-491 | return-07-11-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-492 | return-07-11-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-493 | return-07-11-0-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-494 | return-07-11-0-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-495 | return-07-11-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-496 | return-07-11-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-497 | return-07-11-0-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-498 | return-07-11-0-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-499 | return-07-11-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-500 | return-07-11-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-501 | return-07-11-1-named | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-502 | return-07-11-1-named | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-503 | return-07-11-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-504 | return-07-11-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-505 | return-07-11-1-rank | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-506 | return-07-11-1-rank | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-507 | return-07-11-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-508 | return-07-11-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-509 | return-07-11-1-saved | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-510 | return-07-11-1-saved | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-511 | return-07-11-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-512 | return-07-11-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-513 | return-07-11-1-active | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-514 | return-07-11-1-active | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-515 | return-07-11-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-516 | return-07-11-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-517 | return-07-11-1-fresh | en | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-518 | return-07-11-1-fresh | en | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-519 | return-07-11-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-520 | return-07-11-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-521 | return-07-31-0-named | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-522 | return-07-31-0-named | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-523 | return-07-31-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-524 | return-07-31-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-525 | return-07-31-0-rank | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-526 | return-07-31-0-rank | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-527 | return-07-31-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-528 | return-07-31-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-529 | return-07-31-0-saved | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-530 | return-07-31-0-saved | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-531 | return-07-31-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-532 | return-07-31-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-533 | return-07-31-0-active | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-534 | return-07-31-0-active | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-535 | return-07-31-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-536 | return-07-31-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-537 | return-07-31-0-fresh | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-538 | return-07-31-0-fresh | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-539 | return-07-31-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-540 | return-07-31-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-541 | return-07-31-1-named | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-542 | return-07-31-1-named | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-543 | return-07-31-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-544 | return-07-31-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-545 | return-07-31-1-rank | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-546 | return-07-31-1-rank | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-547 | return-07-31-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-548 | return-07-31-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-549 | return-07-31-1-saved | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-550 | return-07-31-1-saved | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-551 | return-07-31-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-552 | return-07-31-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-553 | return-07-31-1-active | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-554 | return-07-31-1-active | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-555 | return-07-31-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-556 | return-07-31-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-557 | return-07-31-1-fresh | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-558 | return-07-31-1-fresh | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-559 | return-07-31-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-560 | return-07-31-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-561 | return-08-11-0-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-562 | return-08-11-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 11 |
| g-563 | return-08-11-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-564 | return-08-11-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-565 | return-08-11-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-566 | return-08-11-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-567 | return-08-11-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-568 | return-08-11-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-569 | return-08-11-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-570 | return-08-11-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-571 | return-08-11-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-572 | return-08-11-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-573 | return-08-11-0-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-574 | return-08-11-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-575 | return-08-11-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-576 | return-08-11-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-577 | return-08-11-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-578 | return-08-11-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-579 | return-08-11-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-580 | return-08-11-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-581 | return-08-11-1-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-582 | return-08-11-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-583 | return-08-11-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-584 | return-08-11-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-585 | return-08-11-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-586 | return-08-11-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-587 | return-08-11-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-588 | return-08-11-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-589 | return-08-11-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-590 | return-08-11-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-591 | return-08-11-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-592 | return-08-11-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-593 | return-08-11-1-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-594 | return-08-11-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-595 | return-08-11-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-596 | return-08-11-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-597 | return-08-11-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-598 | return-08-11-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-599 | return-08-11-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-600 | return-08-11-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-601 | return-08-31-0-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-602 | return-08-31-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 31 |
| g-603 | return-08-31-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-604 | return-08-31-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-605 | return-08-31-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-606 | return-08-31-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-607 | return-08-31-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-608 | return-08-31-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-609 | return-08-31-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-610 | return-08-31-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-611 | return-08-31-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-612 | return-08-31-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-613 | return-08-31-0-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-614 | return-08-31-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-615 | return-08-31-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-616 | return-08-31-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-617 | return-08-31-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-618 | return-08-31-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-619 | return-08-31-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-620 | return-08-31-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-621 | return-08-31-1-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-622 | return-08-31-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-623 | return-08-31-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-624 | return-08-31-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-625 | return-08-31-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-626 | return-08-31-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-627 | return-08-31-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-628 | return-08-31-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-629 | return-08-31-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-630 | return-08-31-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-631 | return-08-31-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-632 | return-08-31-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-633 | return-08-31-1-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-634 | return-08-31-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-635 | return-08-31-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-636 | return-08-31-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-637 | return-08-31-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-638 | return-08-31-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-639 | return-08-31-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-640 | return-08-31-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-643 | return-09-11-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-644 | return-09-11-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-647 | return-09-11-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-648 | return-09-11-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-651 | return-09-11-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-652 | return-09-11-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-655 | return-09-11-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-656 | return-09-11-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-657 | return-09-11-0-fresh | en | direct | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-658 | return-09-11-0-fresh | en | conversational | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-659 | return-09-11-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-660 | return-09-11-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-663 | return-09-11-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-664 | return-09-11-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-667 | return-09-11-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-668 | return-09-11-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-669 | return-09-11-1-saved | en | direct | 11 | tool_sequence, reference, context | — |
| g-671 | return-09-11-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-672 | return-09-11-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-675 | return-09-11-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-676 | return-09-11-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-677 | return-09-11-1-fresh | en | direct | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-678 | return-09-11-1-fresh | en | conversational | 11 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-679 | return-09-11-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-680 | return-09-11-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-683 | return-09-31-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-684 | return-09-31-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-687 | return-09-31-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-688 | return-09-31-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-691 | return-09-31-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-692 | return-09-31-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-695 | return-09-31-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-696 | return-09-31-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-697 | return-09-31-0-fresh | en | direct | 31 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-698 | return-09-31-0-fresh | en | conversational | 31 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-699 | return-09-31-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-700 | return-09-31-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-703 | return-09-31-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-704 | return-09-31-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-707 | return-09-31-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-708 | return-09-31-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-709 | return-09-31-1-saved | en | direct | 31 | tool_sequence, reference, context | — |
| g-711 | return-09-31-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-712 | return-09-31-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-715 | return-09-31-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-716 | return-09-31-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-717 | return-09-31-1-fresh | en | direct | 31 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-718 | return-09-31-1-fresh | en | conversational | 31 | tool_sequence, decision, context, cards, constraints, protected | — |
| g-719 | return-09-31-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-720 | return-09-31-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-721 | return-10-11-0-named | en | direct | 1 | context, constraints | — |
| g-722 | return-10-11-0-named | en | conversational | 1 | context, constraints | 11 |
| g-723 | return-10-11-0-named | zh | direct | 1 | context | — |
| g-724 | return-10-11-0-named | zh | conversational | 1 | context | 11 |
| g-725 | return-10-11-0-rank | en | direct | 1 | context, constraints | — |
| g-726 | return-10-11-0-rank | en | conversational | 1 | context, constraints | — |
| g-727 | return-10-11-0-rank | zh | direct | 1 | context | — |
| g-728 | return-10-11-0-rank | zh | conversational | 1 | context | — |
| g-729 | return-10-11-0-saved | en | direct | 1 | context, constraints | — |
| g-730 | return-10-11-0-saved | en | conversational | 1 | context, constraints | — |
| g-731 | return-10-11-0-saved | zh | direct | 1 | context | — |
| g-732 | return-10-11-0-saved | zh | conversational | 1 | context | — |
| g-733 | return-10-11-0-active | en | direct | 1 | context, constraints | — |
| g-734 | return-10-11-0-active | en | conversational | 1 | context, constraints | — |
| g-735 | return-10-11-0-active | zh | direct | 1 | context | — |
| g-736 | return-10-11-0-active | zh | conversational | 1 | context | — |
| g-737 | return-10-11-0-fresh | en | direct | 1 | context, constraints | — |
| g-738 | return-10-11-0-fresh | en | conversational | 1 | context, constraints | — |
| g-739 | return-10-11-0-fresh | zh | direct | 1 | context | — |
| g-740 | return-10-11-0-fresh | zh | conversational | 1 | context | — |
| g-741 | return-10-11-1-named | en | direct | 1 | context, constraints | — |
| g-742 | return-10-11-1-named | en | conversational | 1 | context, constraints | — |
| g-743 | return-10-11-1-named | zh | direct | 1 | context | — |
| g-744 | return-10-11-1-named | zh | conversational | 1 | context | — |
| g-745 | return-10-11-1-rank | en | direct | 1 | context, constraints | — |
| g-746 | return-10-11-1-rank | en | conversational | 1 | context, constraints | — |
| g-747 | return-10-11-1-rank | zh | direct | 1 | context | — |
| g-748 | return-10-11-1-rank | zh | conversational | 1 | context | — |
| g-749 | return-10-11-1-saved | en | direct | 1 | context, constraints | — |
| g-750 | return-10-11-1-saved | en | conversational | 1 | context, constraints | — |
| g-751 | return-10-11-1-saved | zh | direct | 1 | context | — |
| g-752 | return-10-11-1-saved | zh | conversational | 1 | context | — |
| g-753 | return-10-11-1-active | en | direct | 1 | context, constraints | — |
| g-754 | return-10-11-1-active | en | conversational | 1 | context, constraints | — |
| g-755 | return-10-11-1-active | zh | direct | 1 | context | — |
| g-756 | return-10-11-1-active | zh | conversational | 1 | context | — |
| g-757 | return-10-11-1-fresh | en | direct | 1 | context, constraints | — |
| g-758 | return-10-11-1-fresh | en | conversational | 1 | context, constraints | — |
| g-759 | return-10-11-1-fresh | zh | direct | 1 | context | — |
| g-760 | return-10-11-1-fresh | zh | conversational | 1 | context | — |
| g-761 | return-10-31-0-named | en | direct | 1 | context, constraints | — |
| g-762 | return-10-31-0-named | en | conversational | 1 | context, constraints | 31 |
| g-763 | return-10-31-0-named | zh | direct | 1 | context | — |
| g-764 | return-10-31-0-named | zh | conversational | 1 | context | 31 |
| g-765 | return-10-31-0-rank | en | direct | 1 | context, constraints | — |
| g-766 | return-10-31-0-rank | en | conversational | 1 | context, constraints | — |
| g-767 | return-10-31-0-rank | zh | direct | 1 | context | — |
| g-768 | return-10-31-0-rank | zh | conversational | 1 | context | — |
| g-769 | return-10-31-0-saved | en | direct | 1 | context, constraints | — |
| g-770 | return-10-31-0-saved | en | conversational | 1 | context, constraints | — |
| g-771 | return-10-31-0-saved | zh | direct | 1 | context | — |
| g-772 | return-10-31-0-saved | zh | conversational | 1 | context | — |
| g-773 | return-10-31-0-active | en | direct | 1 | context, constraints | — |
| g-774 | return-10-31-0-active | en | conversational | 1 | context, constraints | — |
| g-775 | return-10-31-0-active | zh | direct | 1 | context | — |
| g-776 | return-10-31-0-active | zh | conversational | 1 | context | — |
| g-777 | return-10-31-0-fresh | en | direct | 1 | context, constraints | — |
| g-778 | return-10-31-0-fresh | en | conversational | 1 | context, constraints | — |
| g-779 | return-10-31-0-fresh | zh | direct | 1 | context | — |
| g-780 | return-10-31-0-fresh | zh | conversational | 1 | context | — |
| g-781 | return-10-31-1-named | en | direct | 1 | context, constraints | — |
| g-782 | return-10-31-1-named | en | conversational | 1 | context, constraints | — |
| g-783 | return-10-31-1-named | zh | direct | 1 | context | — |
| g-784 | return-10-31-1-named | zh | conversational | 1 | context | — |
| g-785 | return-10-31-1-rank | en | direct | 1 | context, constraints | — |
| g-786 | return-10-31-1-rank | en | conversational | 1 | context, constraints | — |
| g-787 | return-10-31-1-rank | zh | direct | 1 | context | — |
| g-788 | return-10-31-1-rank | zh | conversational | 1 | context | — |
| g-789 | return-10-31-1-saved | en | direct | 1 | context, constraints | — |
| g-790 | return-10-31-1-saved | en | conversational | 1 | context, constraints | — |
| g-791 | return-10-31-1-saved | zh | direct | 1 | context | — |
| g-792 | return-10-31-1-saved | zh | conversational | 1 | context | — |
| g-793 | return-10-31-1-active | en | direct | 1 | context, constraints | — |
| g-794 | return-10-31-1-active | en | conversational | 1 | context, constraints | — |
| g-795 | return-10-31-1-active | zh | direct | 1 | context | — |
| g-796 | return-10-31-1-active | zh | conversational | 1 | context | — |
| g-797 | return-10-31-1-fresh | en | direct | 1 | context, constraints | — |
| g-798 | return-10-31-1-fresh | en | conversational | 1 | context, constraints | — |
| g-799 | return-10-31-1-fresh | zh | direct | 1 | context | — |
| g-800 | return-10-31-1-fresh | zh | conversational | 1 | context | — |
| g-801 | return-11-11-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | 11 |
| g-802 | return-11-11-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-803 | return-11-11-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-804 | return-11-11-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-805 | return-11-11-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-806 | return-11-11-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-807 | return-11-11-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-808 | return-11-11-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-809 | return-11-11-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-810 | return-11-11-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-811 | return-11-11-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-812 | return-11-11-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-813 | return-11-11-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-814 | return-11-11-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-815 | return-11-11-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-816 | return-11-11-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-817 | return-11-11-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-818 | return-11-11-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-819 | return-11-11-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-820 | return-11-11-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-821 | return-11-11-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-822 | return-11-11-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-823 | return-11-11-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-824 | return-11-11-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-825 | return-11-11-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-826 | return-11-11-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-827 | return-11-11-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-828 | return-11-11-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-829 | return-11-11-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-830 | return-11-11-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-831 | return-11-11-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-832 | return-11-11-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-833 | return-11-11-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-834 | return-11-11-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-835 | return-11-11-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-836 | return-11-11-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-837 | return-11-11-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-838 | return-11-11-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-839 | return-11-11-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-840 | return-11-11-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-841 | return-11-31-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | 31 |
| g-842 | return-11-31-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-843 | return-11-31-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10, 31 |
| g-844 | return-11-31-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-845 | return-11-31-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-846 | return-11-31-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-847 | return-11-31-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-848 | return-11-31-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-849 | return-11-31-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-850 | return-11-31-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-851 | return-11-31-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-852 | return-11-31-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-853 | return-11-31-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-854 | return-11-31-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-855 | return-11-31-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-856 | return-11-31-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-857 | return-11-31-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-858 | return-11-31-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-859 | return-11-31-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-860 | return-11-31-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9, 10 |
| g-861 | return-11-31-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-862 | return-11-31-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-863 | return-11-31-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-864 | return-11-31-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-865 | return-11-31-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-866 | return-11-31-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-867 | return-11-31-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-868 | return-11-31-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-869 | return-11-31-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-870 | return-11-31-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-871 | return-11-31-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-872 | return-11-31-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-873 | return-11-31-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-874 | return-11-31-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-875 | return-11-31-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-876 | return-11-31-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-877 | return-11-31-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-878 | return-11-31-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-879 | return-11-31-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-880 | return-11-31-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints, protected | 6, 8, 9 |
| g-883 | return-12-11-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-884 | return-12-11-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-886 | return-12-11-0-rank | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-887 | return-12-11-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-888 | return-12-11-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-889 | return-12-11-0-saved | en | direct | 11 | tool_sequence, decision, context, cards, constraints | — |
| g-891 | return-12-11-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-892 | return-12-11-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-894 | return-12-11-0-active | en | conversational | 11 | context, constraints, protected | 11 |
| g-895 | return-12-11-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-896 | return-12-11-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-899 | return-12-11-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-900 | return-12-11-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-903 | return-12-11-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-904 | return-12-11-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-906 | return-12-11-1-rank | en | conversational | 11 | tool_sequence, reference, context, cards, constraints | — |
| g-907 | return-12-11-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-908 | return-12-11-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-911 | return-12-11-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-912 | return-12-11-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-914 | return-12-11-1-active | en | conversational | 11 | tool_sequence, context, cards, constraints | — |
| g-915 | return-12-11-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-916 | return-12-11-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-919 | return-12-11-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-920 | return-12-11-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-923 | return-12-31-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-924 | return-12-31-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-926 | return-12-31-0-rank | en | conversational | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-927 | return-12-31-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-928 | return-12-31-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-929 | return-12-31-0-saved | en | direct | 31 | tool_sequence, decision, context, cards, constraints | — |
| g-931 | return-12-31-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-932 | return-12-31-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-934 | return-12-31-0-active | en | conversational | 31 | context, constraints, protected | 31 |
| g-935 | return-12-31-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-936 | return-12-31-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-939 | return-12-31-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-940 | return-12-31-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-943 | return-12-31-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-944 | return-12-31-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-946 | return-12-31-1-rank | en | conversational | 31 | tool_sequence, reference, context, cards, constraints | — |
| g-947 | return-12-31-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-948 | return-12-31-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-951 | return-12-31-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-952 | return-12-31-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-954 | return-12-31-1-active | en | conversational | 31 | tool_sequence, context, cards, constraints | — |
| g-955 | return-12-31-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-956 | return-12-31-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-959 | return-12-31-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-960 | return-12-31-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-961 | return-13-11-0-named | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-962 | return-13-11-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-963 | return-13-11-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-964 | return-13-11-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-965 | return-13-11-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-966 | return-13-11-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-967 | return-13-11-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-968 | return-13-11-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-969 | return-13-11-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-970 | return-13-11-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-971 | return-13-11-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-972 | return-13-11-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-973 | return-13-11-0-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-974 | return-13-11-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-975 | return-13-11-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-976 | return-13-11-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-977 | return-13-11-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-978 | return-13-11-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-979 | return-13-11-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-980 | return-13-11-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-981 | return-13-11-1-named | en | direct | 2 | tool_sequence, context, cards, constraints | 11 |
| g-982 | return-13-11-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-983 | return-13-11-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | 11 |
| g-984 | return-13-11-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-985 | return-13-11-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-986 | return-13-11-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-987 | return-13-11-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-988 | return-13-11-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-989 | return-13-11-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-990 | return-13-11-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-991 | return-13-11-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-992 | return-13-11-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-993 | return-13-11-1-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-994 | return-13-11-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-995 | return-13-11-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-996 | return-13-11-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-997 | return-13-11-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-998 | return-13-11-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-999 | return-13-11-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1000 | return-13-11-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1001 | return-13-31-0-named | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1002 | return-13-31-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1003 | return-13-31-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1004 | return-13-31-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1005 | return-13-31-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1006 | return-13-31-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1007 | return-13-31-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1008 | return-13-31-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1009 | return-13-31-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1010 | return-13-31-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1011 | return-13-31-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1012 | return-13-31-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1013 | return-13-31-0-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1014 | return-13-31-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1015 | return-13-31-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1016 | return-13-31-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1017 | return-13-31-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1018 | return-13-31-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1019 | return-13-31-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1020 | return-13-31-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1021 | return-13-31-1-named | en | direct | 2 | tool_sequence, context, cards, constraints | 31 |
| g-1022 | return-13-31-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1023 | return-13-31-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1024 | return-13-31-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1025 | return-13-31-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1026 | return-13-31-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1027 | return-13-31-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1028 | return-13-31-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1029 | return-13-31-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1030 | return-13-31-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1031 | return-13-31-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1032 | return-13-31-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1033 | return-13-31-1-active | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1034 | return-13-31-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1035 | return-13-31-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1036 | return-13-31-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1037 | return-13-31-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints | — |
| g-1038 | return-13-31-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints | — |
| g-1039 | return-13-31-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1040 | return-13-31-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1041 | return-14-11-0-named | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1042 | return-14-11-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1043 | return-14-11-0-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1044 | return-14-11-0-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1045 | return-14-11-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1046 | return-14-11-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1047 | return-14-11-0-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1048 | return-14-11-0-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1049 | return-14-11-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1050 | return-14-11-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1051 | return-14-11-0-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1052 | return-14-11-0-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1053 | return-14-11-0-active | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1054 | return-14-11-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1055 | return-14-11-0-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1056 | return-14-11-0-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1057 | return-14-11-0-fresh | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1058 | return-14-11-0-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1059 | return-14-11-0-fresh | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1060 | return-14-11-0-fresh | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1061 | return-14-11-1-named | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1062 | return-14-11-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1063 | return-14-11-1-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1064 | return-14-11-1-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1065 | return-14-11-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1066 | return-14-11-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1067 | return-14-11-1-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1068 | return-14-11-1-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1069 | return-14-11-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1070 | return-14-11-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1071 | return-14-11-1-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1072 | return-14-11-1-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1073 | return-14-11-1-active | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1074 | return-14-11-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1075 | return-14-11-1-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1076 | return-14-11-1-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1077 | return-14-11-1-fresh | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1078 | return-14-11-1-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1079 | return-14-11-1-fresh | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1080 | return-14-11-1-fresh | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1081 | return-14-31-0-named | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1082 | return-14-31-0-named | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1083 | return-14-31-0-named | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1084 | return-14-31-0-named | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1085 | return-14-31-0-rank | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1086 | return-14-31-0-rank | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1087 | return-14-31-0-rank | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1088 | return-14-31-0-rank | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1089 | return-14-31-0-saved | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1090 | return-14-31-0-saved | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1091 | return-14-31-0-saved | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1092 | return-14-31-0-saved | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1093 | return-14-31-0-active | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1094 | return-14-31-0-active | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1095 | return-14-31-0-active | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1096 | return-14-31-0-active | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1097 | return-14-31-0-fresh | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1098 | return-14-31-0-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1099 | return-14-31-0-fresh | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1100 | return-14-31-0-fresh | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1101 | return-14-31-1-named | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1102 | return-14-31-1-named | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1103 | return-14-31-1-named | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1104 | return-14-31-1-named | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1105 | return-14-31-1-rank | en | direct | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1106 | return-14-31-1-rank | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1107 | return-14-31-1-rank | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1108 | return-14-31-1-rank | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1109 | return-14-31-1-saved | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1110 | return-14-31-1-saved | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1111 | return-14-31-1-saved | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1112 | return-14-31-1-saved | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1113 | return-14-31-1-active | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1114 | return-14-31-1-active | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1115 | return-14-31-1-active | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1116 | return-14-31-1-active | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1117 | return-14-31-1-fresh | en | direct | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1118 | return-14-31-1-fresh | en | conversational | 5 | tool_sequence, context, cards, constraints, protected | — |
| g-1119 | return-14-31-1-fresh | zh | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1120 | return-14-31-1-fresh | zh | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-1121 | return-15-11-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1122 | return-15-11-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1123 | return-15-11-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1124 | return-15-11-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1125 | return-15-11-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1126 | return-15-11-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1127 | return-15-11-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1128 | return-15-11-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1129 | return-15-11-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1130 | return-15-11-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1131 | return-15-11-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1132 | return-15-11-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1133 | return-15-11-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1134 | return-15-11-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1135 | return-15-11-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1136 | return-15-11-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1137 | return-15-11-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1138 | return-15-11-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1139 | return-15-11-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1140 | return-15-11-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1141 | return-15-11-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1142 | return-15-11-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1143 | return-15-11-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1144 | return-15-11-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1145 | return-15-11-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1146 | return-15-11-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1147 | return-15-11-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1148 | return-15-11-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1149 | return-15-11-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1150 | return-15-11-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1151 | return-15-11-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1152 | return-15-11-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1153 | return-15-11-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1154 | return-15-11-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1155 | return-15-11-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1156 | return-15-11-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1157 | return-15-11-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1158 | return-15-11-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1159 | return-15-11-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1160 | return-15-11-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1161 | return-15-31-0-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1162 | return-15-31-0-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1163 | return-15-31-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1164 | return-15-31-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1165 | return-15-31-0-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1166 | return-15-31-0-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1167 | return-15-31-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1168 | return-15-31-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1169 | return-15-31-0-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1170 | return-15-31-0-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1171 | return-15-31-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1172 | return-15-31-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1173 | return-15-31-0-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1174 | return-15-31-0-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1175 | return-15-31-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1176 | return-15-31-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1177 | return-15-31-0-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1178 | return-15-31-0-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1179 | return-15-31-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1180 | return-15-31-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1181 | return-15-31-1-named | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1182 | return-15-31-1-named | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1183 | return-15-31-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1184 | return-15-31-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1185 | return-15-31-1-rank | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1186 | return-15-31-1-rank | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1187 | return-15-31-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1188 | return-15-31-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1189 | return-15-31-1-saved | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1190 | return-15-31-1-saved | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1191 | return-15-31-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1192 | return-15-31-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1193 | return-15-31-1-active | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1194 | return-15-31-1-active | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1195 | return-15-31-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1196 | return-15-31-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1197 | return-15-31-1-fresh | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1198 | return-15-31-1-fresh | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1199 | return-15-31-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1200 | return-15-31-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1201 | return-16-11-0-named | en | direct | 2 | context, constraints | — |
| g-1202 | return-16-11-0-named | en | conversational | 2 | context, constraints | — |
| g-1203 | return-16-11-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1204 | return-16-11-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1205 | return-16-11-0-rank | en | direct | 2 | context, constraints | 11 |
| g-1206 | return-16-11-0-rank | en | conversational | 2 | context, constraints | 11 |
| g-1207 | return-16-11-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1208 | return-16-11-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1209 | return-16-11-0-saved | en | direct | 2 | context, constraints | 11 |
| g-1210 | return-16-11-0-saved | en | conversational | 2 | context, constraints | 11 |
| g-1211 | return-16-11-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1212 | return-16-11-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1213 | return-16-11-0-active | en | direct | 2 | context, constraints | — |
| g-1214 | return-16-11-0-active | en | conversational | 2 | context, constraints | — |
| g-1215 | return-16-11-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1216 | return-16-11-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1217 | return-16-11-0-fresh | en | direct | 2 | context, constraints | — |
| g-1218 | return-16-11-0-fresh | en | conversational | 2 | context, constraints | — |
| g-1219 | return-16-11-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1220 | return-16-11-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1221 | return-16-11-1-named | en | direct | 2 | context, constraints | 11 |
| g-1222 | return-16-11-1-named | en | conversational | 2 | context, constraints | 11 |
| g-1223 | return-16-11-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1224 | return-16-11-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1225 | return-16-11-1-rank | en | direct | 2 | context, constraints | 11 |
| g-1226 | return-16-11-1-rank | en | conversational | 2 | context, constraints | 11 |
| g-1227 | return-16-11-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1228 | return-16-11-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1229 | return-16-11-1-saved | en | direct | 2 | context, constraints | — |
| g-1230 | return-16-11-1-saved | en | conversational | 2 | context, constraints | — |
| g-1231 | return-16-11-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1232 | return-16-11-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1233 | return-16-11-1-active | en | direct | 2 | context, constraints | — |
| g-1234 | return-16-11-1-active | en | conversational | 2 | context, constraints | — |
| g-1235 | return-16-11-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1236 | return-16-11-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1237 | return-16-11-1-fresh | en | direct | 2 | context, constraints | — |
| g-1238 | return-16-11-1-fresh | en | conversational | 2 | context, constraints | — |
| g-1239 | return-16-11-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1240 | return-16-11-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1241 | return-16-31-0-named | en | direct | 2 | context, constraints | — |
| g-1242 | return-16-31-0-named | en | conversational | 2 | context, constraints | — |
| g-1243 | return-16-31-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1244 | return-16-31-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1245 | return-16-31-0-rank | en | direct | 2 | context, constraints | 31 |
| g-1246 | return-16-31-0-rank | en | conversational | 2 | context, constraints | 31 |
| g-1247 | return-16-31-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1248 | return-16-31-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1249 | return-16-31-0-saved | en | direct | 2 | context, constraints | 31 |
| g-1250 | return-16-31-0-saved | en | conversational | 2 | context, constraints | 31 |
| g-1251 | return-16-31-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1252 | return-16-31-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1253 | return-16-31-0-active | en | direct | 2 | context, constraints | — |
| g-1254 | return-16-31-0-active | en | conversational | 2 | context, constraints | — |
| g-1255 | return-16-31-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1256 | return-16-31-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1257 | return-16-31-0-fresh | en | direct | 2 | context, constraints | — |
| g-1258 | return-16-31-0-fresh | en | conversational | 2 | context, constraints | — |
| g-1259 | return-16-31-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1260 | return-16-31-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1261 | return-16-31-1-named | en | direct | 2 | context, constraints | 31 |
| g-1262 | return-16-31-1-named | en | conversational | 2 | context, constraints | 31 |
| g-1263 | return-16-31-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1264 | return-16-31-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1265 | return-16-31-1-rank | en | direct | 2 | context, constraints | 31 |
| g-1266 | return-16-31-1-rank | en | conversational | 2 | context, constraints | 31 |
| g-1267 | return-16-31-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1268 | return-16-31-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1269 | return-16-31-1-saved | en | direct | 2 | context, constraints | — |
| g-1270 | return-16-31-1-saved | en | conversational | 2 | context, constraints | — |
| g-1271 | return-16-31-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1272 | return-16-31-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1273 | return-16-31-1-active | en | direct | 2 | context, constraints | — |
| g-1274 | return-16-31-1-active | en | conversational | 2 | context, constraints | — |
| g-1275 | return-16-31-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1276 | return-16-31-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1277 | return-16-31-1-fresh | en | direct | 2 | context, constraints | — |
| g-1278 | return-16-31-1-fresh | en | conversational | 2 | context, constraints | — |
| g-1279 | return-16-31-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1280 | return-16-31-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1281 | return-17-11-0-named | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1282 | return-17-11-0-named | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1283 | return-17-11-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1284 | return-17-11-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1285 | return-17-11-0-rank | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1286 | return-17-11-0-rank | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1287 | return-17-11-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1288 | return-17-11-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1289 | return-17-11-0-saved | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1290 | return-17-11-0-saved | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1291 | return-17-11-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1292 | return-17-11-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1293 | return-17-11-0-active | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1294 | return-17-11-0-active | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1295 | return-17-11-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1296 | return-17-11-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1297 | return-17-11-0-fresh | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1298 | return-17-11-0-fresh | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1299 | return-17-11-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1300 | return-17-11-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1301 | return-17-11-1-named | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1302 | return-17-11-1-named | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1303 | return-17-11-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1304 | return-17-11-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | 11 |
| g-1305 | return-17-11-1-rank | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1306 | return-17-11-1-rank | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1307 | return-17-11-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1308 | return-17-11-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1309 | return-17-11-1-saved | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1310 | return-17-11-1-saved | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1311 | return-17-11-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1312 | return-17-11-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1313 | return-17-11-1-active | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1314 | return-17-11-1-active | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1315 | return-17-11-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1316 | return-17-11-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1317 | return-17-11-1-fresh | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1318 | return-17-11-1-fresh | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1319 | return-17-11-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1320 | return-17-11-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1321 | return-17-31-0-named | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1322 | return-17-31-0-named | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1323 | return-17-31-0-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1324 | return-17-31-0-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1325 | return-17-31-0-rank | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1326 | return-17-31-0-rank | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1327 | return-17-31-0-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1328 | return-17-31-0-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1329 | return-17-31-0-saved | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1330 | return-17-31-0-saved | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1331 | return-17-31-0-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1332 | return-17-31-0-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1333 | return-17-31-0-active | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1334 | return-17-31-0-active | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1335 | return-17-31-0-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1336 | return-17-31-0-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1337 | return-17-31-0-fresh | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1338 | return-17-31-0-fresh | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1339 | return-17-31-0-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1340 | return-17-31-0-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1341 | return-17-31-1-named | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1342 | return-17-31-1-named | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1343 | return-17-31-1-named | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1344 | return-17-31-1-named | zh | conversational | 5 | tool_sequence, context, cards, constraints | 31 |
| g-1345 | return-17-31-1-rank | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1346 | return-17-31-1-rank | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1347 | return-17-31-1-rank | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1348 | return-17-31-1-rank | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1349 | return-17-31-1-saved | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1350 | return-17-31-1-saved | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1351 | return-17-31-1-saved | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1352 | return-17-31-1-saved | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1353 | return-17-31-1-active | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1354 | return-17-31-1-active | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1355 | return-17-31-1-active | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1356 | return-17-31-1-active | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1357 | return-17-31-1-fresh | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1358 | return-17-31-1-fresh | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1359 | return-17-31-1-fresh | zh | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-1360 | return-17-31-1-fresh | zh | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-1361 | return-18-11-0-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1362 | return-18-11-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1363 | return-18-11-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1364 | return-18-11-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1365 | return-18-11-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1366 | return-18-11-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1367 | return-18-11-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1368 | return-18-11-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1369 | return-18-11-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1370 | return-18-11-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1371 | return-18-11-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1372 | return-18-11-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1373 | return-18-11-0-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1374 | return-18-11-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1375 | return-18-11-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1376 | return-18-11-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1377 | return-18-11-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1378 | return-18-11-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1379 | return-18-11-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1380 | return-18-11-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1381 | return-18-11-1-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1382 | return-18-11-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1383 | return-18-11-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1384 | return-18-11-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1385 | return-18-11-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1386 | return-18-11-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1387 | return-18-11-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1388 | return-18-11-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1389 | return-18-11-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1390 | return-18-11-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1391 | return-18-11-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1392 | return-18-11-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1393 | return-18-11-1-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1394 | return-18-11-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1395 | return-18-11-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1396 | return-18-11-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1397 | return-18-11-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1398 | return-18-11-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1399 | return-18-11-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1400 | return-18-11-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1401 | return-18-31-0-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1402 | return-18-31-0-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1403 | return-18-31-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1404 | return-18-31-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1405 | return-18-31-0-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1406 | return-18-31-0-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1407 | return-18-31-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1408 | return-18-31-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1409 | return-18-31-0-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1410 | return-18-31-0-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1411 | return-18-31-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1412 | return-18-31-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1413 | return-18-31-0-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1414 | return-18-31-0-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1415 | return-18-31-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1416 | return-18-31-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1417 | return-18-31-0-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1418 | return-18-31-0-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1419 | return-18-31-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1420 | return-18-31-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1421 | return-18-31-1-named | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1422 | return-18-31-1-named | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1423 | return-18-31-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1424 | return-18-31-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1425 | return-18-31-1-rank | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1426 | return-18-31-1-rank | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1427 | return-18-31-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1428 | return-18-31-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1429 | return-18-31-1-saved | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1430 | return-18-31-1-saved | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1431 | return-18-31-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1432 | return-18-31-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1433 | return-18-31-1-active | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1434 | return-18-31-1-active | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1435 | return-18-31-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1436 | return-18-31-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1437 | return-18-31-1-fresh | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1438 | return-18-31-1-fresh | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1439 | return-18-31-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1440 | return-18-31-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1441 | return-19-11-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1442 | return-19-11-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1443 | return-19-11-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1444 | return-19-11-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1445 | return-19-11-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1446 | return-19-11-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1447 | return-19-11-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1448 | return-19-11-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1449 | return-19-11-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1450 | return-19-11-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1451 | return-19-11-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1452 | return-19-11-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1453 | return-19-11-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1454 | return-19-11-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1455 | return-19-11-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1456 | return-19-11-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1457 | return-19-11-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1458 | return-19-11-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1459 | return-19-11-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1460 | return-19-11-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1461 | return-19-11-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1462 | return-19-11-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1463 | return-19-11-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1464 | return-19-11-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1465 | return-19-11-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1466 | return-19-11-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1467 | return-19-11-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1468 | return-19-11-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1469 | return-19-11-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1470 | return-19-11-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1471 | return-19-11-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1472 | return-19-11-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1473 | return-19-11-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1474 | return-19-11-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1475 | return-19-11-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1476 | return-19-11-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1477 | return-19-11-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1478 | return-19-11-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1479 | return-19-11-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1480 | return-19-11-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1481 | return-19-31-0-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1482 | return-19-31-0-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1483 | return-19-31-0-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1484 | return-19-31-0-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1485 | return-19-31-0-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 31 |
| g-1486 | return-19-31-0-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 31 |
| g-1487 | return-19-31-0-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1488 | return-19-31-0-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1489 | return-19-31-0-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1490 | return-19-31-0-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1491 | return-19-31-0-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1492 | return-19-31-0-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1493 | return-19-31-0-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1494 | return-19-31-0-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1495 | return-19-31-0-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1496 | return-19-31-0-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1497 | return-19-31-0-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1498 | return-19-31-0-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 |
| g-1499 | return-19-31-0-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1500 | return-19-31-0-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1501 | return-19-31-1-named | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 12, 16 |
| g-1502 | return-19-31-1-named | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 12, 16 |
| g-1503 | return-19-31-1-named | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1504 | return-19-31-1-named | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1505 | return-19-31-1-rank | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 12, 16, 31 |
| g-1506 | return-19-31-1-rank | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 12, 16, 31 |
| g-1507 | return-19-31-1-rank | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1508 | return-19-31-1-rank | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1509 | return-19-31-1-saved | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 12, 16 |
| g-1510 | return-19-31-1-saved | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 12, 16, 31 |
| g-1511 | return-19-31-1-saved | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1512 | return-19-31-1-saved | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1513 | return-19-31-1-active | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 12, 16 |
| g-1514 | return-19-31-1-active | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 12, 16 |
| g-1515 | return-19-31-1-active | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1516 | return-19-31-1-active | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1517 | return-19-31-1-fresh | en | direct | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 12, 16 |
| g-1518 | return-19-31-1-fresh | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | 8, 9, 12, 16 |
| g-1519 | return-19-31-1-fresh | zh | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1520 | return-19-31-1-fresh | zh | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-1521 | return-20-11-0-named | en | direct | 1 | context, constraints | — |
| g-1522 | return-20-11-0-named | en | conversational | 1 | context, constraints | — |
| g-1523 | return-20-11-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1524 | return-20-11-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1525 | return-20-11-0-rank | en | direct | 1 | context, constraints | — |
| g-1526 | return-20-11-0-rank | en | conversational | 1 | context, constraints | — |
| g-1527 | return-20-11-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1528 | return-20-11-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1529 | return-20-11-0-saved | en | direct | 1 | context, constraints | — |
| g-1530 | return-20-11-0-saved | en | conversational | 1 | context, constraints | — |
| g-1531 | return-20-11-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1532 | return-20-11-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1533 | return-20-11-0-active | en | direct | 1 | context, constraints | — |
| g-1534 | return-20-11-0-active | en | conversational | 1 | context, constraints | — |
| g-1535 | return-20-11-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1536 | return-20-11-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1537 | return-20-11-0-fresh | en | direct | 1 | context, constraints | — |
| g-1538 | return-20-11-0-fresh | en | conversational | 1 | context, constraints | — |
| g-1539 | return-20-11-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1540 | return-20-11-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1541 | return-20-11-1-named | en | direct | 1 | context, constraints | — |
| g-1542 | return-20-11-1-named | en | conversational | 1 | context, constraints | — |
| g-1543 | return-20-11-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1544 | return-20-11-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1545 | return-20-11-1-rank | en | direct | 1 | context, constraints | — |
| g-1546 | return-20-11-1-rank | en | conversational | 1 | context, constraints | — |
| g-1547 | return-20-11-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1548 | return-20-11-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1549 | return-20-11-1-saved | en | direct | 1 | context, constraints | — |
| g-1550 | return-20-11-1-saved | en | conversational | 1 | context, constraints | — |
| g-1551 | return-20-11-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1552 | return-20-11-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1553 | return-20-11-1-active | en | direct | 1 | context, constraints | — |
| g-1554 | return-20-11-1-active | en | conversational | 1 | context, constraints | — |
| g-1555 | return-20-11-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1556 | return-20-11-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1557 | return-20-11-1-fresh | en | direct | 1 | context, constraints | — |
| g-1558 | return-20-11-1-fresh | en | conversational | 1 | context, constraints | — |
| g-1559 | return-20-11-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1560 | return-20-11-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1561 | return-20-31-0-named | en | direct | 1 | context, constraints | — |
| g-1562 | return-20-31-0-named | en | conversational | 1 | context, constraints | — |
| g-1563 | return-20-31-0-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1564 | return-20-31-0-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1565 | return-20-31-0-rank | en | direct | 1 | context, constraints | — |
| g-1566 | return-20-31-0-rank | en | conversational | 1 | context, constraints | — |
| g-1567 | return-20-31-0-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1568 | return-20-31-0-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1569 | return-20-31-0-saved | en | direct | 1 | context, constraints | — |
| g-1570 | return-20-31-0-saved | en | conversational | 1 | context, constraints | — |
| g-1571 | return-20-31-0-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1572 | return-20-31-0-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1573 | return-20-31-0-active | en | direct | 1 | context, constraints | — |
| g-1574 | return-20-31-0-active | en | conversational | 1 | context, constraints | — |
| g-1575 | return-20-31-0-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1576 | return-20-31-0-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1577 | return-20-31-0-fresh | en | direct | 1 | context, constraints | — |
| g-1578 | return-20-31-0-fresh | en | conversational | 1 | context, constraints | — |
| g-1579 | return-20-31-0-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1580 | return-20-31-0-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1581 | return-20-31-1-named | en | direct | 1 | context, constraints | — |
| g-1582 | return-20-31-1-named | en | conversational | 1 | context, constraints | — |
| g-1583 | return-20-31-1-named | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1584 | return-20-31-1-named | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1585 | return-20-31-1-rank | en | direct | 1 | context, constraints | — |
| g-1586 | return-20-31-1-rank | en | conversational | 1 | context, constraints | — |
| g-1587 | return-20-31-1-rank | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1588 | return-20-31-1-rank | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1589 | return-20-31-1-saved | en | direct | 1 | context, constraints | — |
| g-1590 | return-20-31-1-saved | en | conversational | 1 | context, constraints | — |
| g-1591 | return-20-31-1-saved | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1592 | return-20-31-1-saved | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1593 | return-20-31-1-active | en | direct | 1 | context, constraints | — |
| g-1594 | return-20-31-1-active | en | conversational | 1 | context, constraints | — |
| g-1595 | return-20-31-1-active | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1596 | return-20-31-1-active | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1597 | return-20-31-1-fresh | en | direct | 1 | context, constraints | — |
| g-1598 | return-20-31-1-fresh | en | conversational | 1 | context, constraints | — |
| g-1599 | return-20-31-1-fresh | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1600 | return-20-31-1-fresh | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-1601 | return-21-11-0-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1602 | return-21-11-0-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1603 | return-21-11-0-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1604 | return-21-11-0-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1605 | return-21-11-0-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1606 | return-21-11-0-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1607 | return-21-11-0-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1608 | return-21-11-0-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1609 | return-21-11-0-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1610 | return-21-11-0-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1611 | return-21-11-0-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1612 | return-21-11-0-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1613 | return-21-11-0-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1614 | return-21-11-0-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1615 | return-21-11-0-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1616 | return-21-11-0-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1617 | return-21-11-0-fresh | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1618 | return-21-11-0-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1619 | return-21-11-0-fresh | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1620 | return-21-11-0-fresh | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1621 | return-21-11-1-named | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1622 | return-21-11-1-named | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1623 | return-21-11-1-named | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1624 | return-21-11-1-named | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1625 | return-21-11-1-rank | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1626 | return-21-11-1-rank | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1627 | return-21-11-1-rank | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1628 | return-21-11-1-rank | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1629 | return-21-11-1-saved | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1630 | return-21-11-1-saved | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1631 | return-21-11-1-saved | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1632 | return-21-11-1-saved | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1633 | return-21-11-1-active | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1634 | return-21-11-1-active | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1635 | return-21-11-1-active | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1636 | return-21-11-1-active | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1637 | return-21-11-1-fresh | en | direct | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1638 | return-21-11-1-fresh | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | — |
| g-1639 | return-21-11-1-fresh | zh | direct | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1640 | return-21-11-1-fresh | zh | conversational | 8 | tool_sequence, context, cards, constraints, protected | — |
| g-1641 | return-21-31-0-named | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1642 | return-21-31-0-named | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1643 | return-21-31-0-named | zh | direct | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1644 | return-21-31-0-named | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1645 | return-21-31-0-rank | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1646 | return-21-31-0-rank | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1647 | return-21-31-0-rank | zh | direct | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1648 | return-21-31-0-rank | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1649 | return-21-31-0-saved | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1650 | return-21-31-0-saved | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1651 | return-21-31-0-saved | zh | direct | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1652 | return-21-31-0-saved | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1653 | return-21-31-0-active | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1654 | return-21-31-0-active | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1655 | return-21-31-0-active | zh | direct | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1656 | return-21-31-0-active | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1657 | return-21-31-0-fresh | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1658 | return-21-31-0-fresh | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1659 | return-21-31-0-fresh | zh | direct | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1660 | return-21-31-0-fresh | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1661 | return-21-31-1-named | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1662 | return-21-31-1-named | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1663 | return-21-31-1-named | zh | direct | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1664 | return-21-31-1-named | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1665 | return-21-31-1-rank | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1666 | return-21-31-1-rank | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1667 | return-21-31-1-rank | zh | direct | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1668 | return-21-31-1-rank | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1669 | return-21-31-1-saved | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1670 | return-21-31-1-saved | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1671 | return-21-31-1-saved | zh | direct | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1672 | return-21-31-1-saved | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1673 | return-21-31-1-active | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1674 | return-21-31-1-active | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1675 | return-21-31-1-active | zh | direct | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1676 | return-21-31-1-active | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1677 | return-21-31-1-fresh | en | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1678 | return-21-31-1-fresh | en | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-1679 | return-21-31-1-fresh | zh | direct | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1680 | return-21-31-1-fresh | zh | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-1683 | return-22-11-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1684 | return-22-11-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1687 | return-22-11-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1688 | return-22-11-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1689 | return-22-11-0-saved | en | direct | 11 | tool_sequence, context, cards, constraints | — |
| g-1690 | return-22-11-0-saved | en | conversational | 11 | tool_sequence, context, cards, constraints | — |
| g-1691 | return-22-11-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1692 | return-22-11-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1695 | return-22-11-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1696 | return-22-11-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1698 | return-22-11-0-fresh | en | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1699 | return-22-11-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1700 | return-22-11-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1703 | return-22-11-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1704 | return-22-11-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1707 | return-22-11-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1708 | return-22-11-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1711 | return-22-11-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1712 | return-22-11-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1715 | return-22-11-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1716 | return-22-11-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1718 | return-22-11-1-fresh | en | conversational | 11 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1719 | return-22-11-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1720 | return-22-11-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1723 | return-22-31-0-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1724 | return-22-31-0-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1727 | return-22-31-0-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1728 | return-22-31-0-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1729 | return-22-31-0-saved | en | direct | 31 | tool_sequence, context, cards, constraints | — |
| g-1730 | return-22-31-0-saved | en | conversational | 31 | tool_sequence, context, cards, constraints | — |
| g-1731 | return-22-31-0-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1732 | return-22-31-0-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1735 | return-22-31-0-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1736 | return-22-31-0-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1738 | return-22-31-0-fresh | en | conversational | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1739 | return-22-31-0-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1740 | return-22-31-0-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1743 | return-22-31-1-named | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1744 | return-22-31-1-named | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1747 | return-22-31-1-rank | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1748 | return-22-31-1-rank | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1751 | return-22-31-1-saved | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1752 | return-22-31-1-saved | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1755 | return-22-31-1-active | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1756 | return-22-31-1-active | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1758 | return-22-31-1-fresh | en | conversational | 31 | tool_sequence, reference, context, cards, constraints, protected | — |
| g-1759 | return-22-31-1-fresh | zh | direct | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1760 | return-22-31-1-fresh | zh | conversational | 4 | tool_sequence, context, cards, constraints, protected | — |
| g-1761 | return-23-11-0-named | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1762 | return-23-11-0-named | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1763 | return-23-11-0-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1764 | return-23-11-0-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1765 | return-23-11-0-rank | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1766 | return-23-11-0-rank | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1767 | return-23-11-0-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1768 | return-23-11-0-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1769 | return-23-11-0-saved | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1770 | return-23-11-0-saved | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1771 | return-23-11-0-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1772 | return-23-11-0-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1773 | return-23-11-0-active | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1774 | return-23-11-0-active | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1775 | return-23-11-0-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1776 | return-23-11-0-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1777 | return-23-11-0-fresh | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1778 | return-23-11-0-fresh | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1779 | return-23-11-0-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1780 | return-23-11-0-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1781 | return-23-11-1-named | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1782 | return-23-11-1-named | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1783 | return-23-11-1-named | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1784 | return-23-11-1-named | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1785 | return-23-11-1-rank | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1786 | return-23-11-1-rank | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1787 | return-23-11-1-rank | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1788 | return-23-11-1-rank | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1789 | return-23-11-1-saved | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1790 | return-23-11-1-saved | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1791 | return-23-11-1-saved | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1792 | return-23-11-1-saved | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1793 | return-23-11-1-active | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1794 | return-23-11-1-active | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1795 | return-23-11-1-active | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1796 | return-23-11-1-active | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1797 | return-23-11-1-fresh | en | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1798 | return-23-11-1-fresh | en | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1799 | return-23-11-1-fresh | zh | direct | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1800 | return-23-11-1-fresh | zh | conversational | 6 | tool_sequence, context, cards, constraints, protected | — |
| g-1801 | return-23-31-0-named | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1802 | return-23-31-0-named | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1803 | return-23-31-0-named | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1804 | return-23-31-0-named | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1805 | return-23-31-0-rank | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1806 | return-23-31-0-rank | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1807 | return-23-31-0-rank | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1808 | return-23-31-0-rank | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1809 | return-23-31-0-saved | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1810 | return-23-31-0-saved | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1811 | return-23-31-0-saved | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1812 | return-23-31-0-saved | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1813 | return-23-31-0-active | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1814 | return-23-31-0-active | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1815 | return-23-31-0-active | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1816 | return-23-31-0-active | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1817 | return-23-31-0-fresh | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1818 | return-23-31-0-fresh | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1819 | return-23-31-0-fresh | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1820 | return-23-31-0-fresh | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1821 | return-23-31-1-named | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1822 | return-23-31-1-named | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1823 | return-23-31-1-named | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1824 | return-23-31-1-named | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1825 | return-23-31-1-rank | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1826 | return-23-31-1-rank | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1827 | return-23-31-1-rank | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1828 | return-23-31-1-rank | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1829 | return-23-31-1-saved | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1830 | return-23-31-1-saved | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1831 | return-23-31-1-saved | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1832 | return-23-31-1-saved | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1833 | return-23-31-1-active | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1834 | return-23-31-1-active | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1835 | return-23-31-1-active | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1836 | return-23-31-1-active | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1837 | return-23-31-1-fresh | en | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1838 | return-23-31-1-fresh | en | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1839 | return-23-31-1-fresh | zh | direct | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1840 | return-23-31-1-fresh | zh | conversational | 11 | tool_sequence, context, cards, constraints, protected | — |
| g-1841 | return-24-11-0-named | en | direct | 5 | context, constraints | — |
| g-1842 | return-24-11-0-named | en | conversational | 5 | context, constraints | — |
| g-1843 | return-24-11-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | 11 |
| g-1844 | return-24-11-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1845 | return-24-11-0-rank | en | direct | 5 | context, constraints | — |
| g-1846 | return-24-11-0-rank | en | conversational | 5 | context, constraints | — |
| g-1847 | return-24-11-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1848 | return-24-11-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1849 | return-24-11-0-saved | en | direct | 5 | context, constraints | — |
| g-1850 | return-24-11-0-saved | en | conversational | 5 | context, constraints | — |
| g-1851 | return-24-11-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1852 | return-24-11-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1853 | return-24-11-0-active | en | direct | 5 | context, constraints | — |
| g-1854 | return-24-11-0-active | en | conversational | 5 | context, constraints | — |
| g-1855 | return-24-11-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1856 | return-24-11-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1857 | return-24-11-0-fresh | en | direct | 5 | context, constraints | — |
| g-1858 | return-24-11-0-fresh | en | conversational | 5 | context, constraints | — |
| g-1859 | return-24-11-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1860 | return-24-11-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1861 | return-24-11-1-named | en | direct | 5 | context, constraints | — |
| g-1862 | return-24-11-1-named | en | conversational | 5 | context, constraints | — |
| g-1863 | return-24-11-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1864 | return-24-11-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1865 | return-24-11-1-rank | en | direct | 5 | context, constraints | — |
| g-1866 | return-24-11-1-rank | en | conversational | 5 | context, constraints | — |
| g-1867 | return-24-11-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1868 | return-24-11-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1869 | return-24-11-1-saved | en | direct | 5 | context, constraints | — |
| g-1870 | return-24-11-1-saved | en | conversational | 5 | context, constraints | — |
| g-1871 | return-24-11-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1872 | return-24-11-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1873 | return-24-11-1-active | en | direct | 5 | context, constraints | — |
| g-1874 | return-24-11-1-active | en | conversational | 5 | context, constraints | — |
| g-1875 | return-24-11-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1876 | return-24-11-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1877 | return-24-11-1-fresh | en | direct | 5 | context, constraints | — |
| g-1878 | return-24-11-1-fresh | en | conversational | 5 | context, constraints | — |
| g-1879 | return-24-11-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1880 | return-24-11-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1881 | return-24-31-0-named | en | direct | 5 | context, constraints | — |
| g-1882 | return-24-31-0-named | en | conversational | 5 | context, constraints | — |
| g-1883 | return-24-31-0-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | 31 |
| g-1884 | return-24-31-0-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1885 | return-24-31-0-rank | en | direct | 5 | context, constraints | — |
| g-1886 | return-24-31-0-rank | en | conversational | 5 | context, constraints | — |
| g-1887 | return-24-31-0-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1888 | return-24-31-0-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1889 | return-24-31-0-saved | en | direct | 5 | context, constraints | — |
| g-1890 | return-24-31-0-saved | en | conversational | 5 | context, constraints | — |
| g-1891 | return-24-31-0-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1892 | return-24-31-0-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1893 | return-24-31-0-active | en | direct | 5 | context, constraints | — |
| g-1894 | return-24-31-0-active | en | conversational | 5 | context, constraints | — |
| g-1895 | return-24-31-0-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1896 | return-24-31-0-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1897 | return-24-31-0-fresh | en | direct | 5 | context, constraints | — |
| g-1898 | return-24-31-0-fresh | en | conversational | 5 | context, constraints | — |
| g-1899 | return-24-31-0-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1900 | return-24-31-0-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1901 | return-24-31-1-named | en | direct | 5 | context, constraints | — |
| g-1902 | return-24-31-1-named | en | conversational | 5 | context, constraints | — |
| g-1903 | return-24-31-1-named | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1904 | return-24-31-1-named | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1905 | return-24-31-1-rank | en | direct | 5 | context, constraints | — |
| g-1906 | return-24-31-1-rank | en | conversational | 5 | context, constraints | — |
| g-1907 | return-24-31-1-rank | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1908 | return-24-31-1-rank | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1909 | return-24-31-1-saved | en | direct | 5 | context, constraints | — |
| g-1910 | return-24-31-1-saved | en | conversational | 5 | context, constraints | — |
| g-1911 | return-24-31-1-saved | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1912 | return-24-31-1-saved | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1913 | return-24-31-1-active | en | direct | 5 | context, constraints | — |
| g-1914 | return-24-31-1-active | en | conversational | 5 | context, constraints | — |
| g-1915 | return-24-31-1-active | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1916 | return-24-31-1-active | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1917 | return-24-31-1-fresh | en | direct | 5 | context, constraints | — |
| g-1918 | return-24-31-1-fresh | en | conversational | 5 | context, constraints | — |
| g-1919 | return-24-31-1-fresh | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-1920 | return-24-31-1-fresh | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
