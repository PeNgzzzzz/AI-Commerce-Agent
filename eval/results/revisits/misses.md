# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 152 | g-003 | 下一样看看半身裙，也要有货，不过这次最高72美元。 | search_products | treatment=literal goal=list | ask_clarification |
| Ending | Unexpected question about topic | 2 | g-014 | I can wait on suspenders. Could I have another look at skirts with the filters I had, now that I've seen the jackets? | search_products | treatment=carry_filters goal=list | ask_clarification |
| Ending | Other filter | 1 | g-160 | 想再看一下原来找到的纱丽，用它最后一次的条件行不行？皮带看得够多了，短裤也等等。 | search_products | treatment=recall target=first goal=list | search_products |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-003 | revisit-01-1-1 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-004 | revisit-01-1-1 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-007 | revisit-01-1-2 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-008 | revisit-01-1-2 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-011 | revisit-01-2-1 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-012 | revisit-01-2-1 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-014 | revisit-01-2-2 | en | conversational | 22 | tool_sequence, context, cards, constraints, protected | — |
| g-015 | revisit-01-2-2 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-016 | revisit-01-2-2 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-017 | revisit-02-1-1 | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 22 |
| g-018 | revisit-02-1-1 | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 15, 16, 17, 22 |
| g-019 | revisit-02-1-1 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-020 | revisit-02-1-1 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-021 | revisit-02-1-2 | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 15, 16, 17 |
| g-022 | revisit-02-1-2 | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 15, 16, 17 |
| g-023 | revisit-02-1-2 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-024 | revisit-02-1-2 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-025 | revisit-02-2-1 | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 15, 16, 17 |
| g-026 | revisit-02-2-1 | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 15, 16, 17 |
| g-027 | revisit-02-2-1 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-028 | revisit-02-2-1 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-029 | revisit-02-2-2 | en | direct | 2 | tool_sequence, context, cards, constraints, protected | 15, 16, 17 |
| g-030 | revisit-02-2-2 | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | 15, 16, 17 |
| g-031 | revisit-02-2-2 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-032 | revisit-02-2-2 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-033 | revisit-03-1-1 | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-034 | revisit-03-1-1 | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-035 | revisit-03-1-1 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-036 | revisit-03-1-1 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-037 | revisit-03-1-2 | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-038 | revisit-03-1-2 | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-039 | revisit-03-1-2 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-040 | revisit-03-1-2 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-041 | revisit-03-2-1 | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-042 | revisit-03-2-1 | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-043 | revisit-03-2-1 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-044 | revisit-03-2-1 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-045 | revisit-03-2-2 | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-046 | revisit-03-2-2 | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-047 | revisit-03-2-2 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-048 | revisit-03-2-2 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-052 | revisit-04-1-1 | zh | conversational | 22 | tool_sequence, context, cards, constraints | — |
| g-065 | revisit-05-1-1 | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-066 | revisit-05-1-1 | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-067 | revisit-05-1-1 | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-068 | revisit-05-1-1 | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-069 | revisit-05-1-2 | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-070 | revisit-05-1-2 | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-071 | revisit-05-1-2 | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-072 | revisit-05-1-2 | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-073 | revisit-05-2-1 | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-074 | revisit-05-2-1 | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-075 | revisit-05-2-1 | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-076 | revisit-05-2-1 | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-077 | revisit-05-2-2 | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-078 | revisit-05-2-2 | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-079 | revisit-05-2-2 | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-080 | revisit-05-2-2 | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-081 | revisit-06-1-1 | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-082 | revisit-06-1-1 | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-083 | revisit-06-1-1 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-084 | revisit-06-1-1 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-085 | revisit-06-1-2 | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-086 | revisit-06-1-2 | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-087 | revisit-06-1-2 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-088 | revisit-06-1-2 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-089 | revisit-06-2-1 | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-090 | revisit-06-2-1 | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-091 | revisit-06-2-1 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-092 | revisit-06-2-1 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-093 | revisit-06-2-2 | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-094 | revisit-06-2-2 | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-095 | revisit-06-2-2 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-096 | revisit-06-2-2 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-099 | revisit-07-1-1 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-100 | revisit-07-1-1 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-103 | revisit-07-1-2 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-104 | revisit-07-1-2 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-107 | revisit-07-2-1 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-108 | revisit-07-2-1 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-111 | revisit-07-2-2 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-112 | revisit-07-2-2 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-113 | revisit-08-1-1 | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-114 | revisit-08-1-1 | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-115 | revisit-08-1-1 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-116 | revisit-08-1-1 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-117 | revisit-08-1-2 | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-118 | revisit-08-1-2 | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-119 | revisit-08-1-2 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-120 | revisit-08-1-2 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-121 | revisit-08-2-1 | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-122 | revisit-08-2-1 | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-123 | revisit-08-2-1 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-124 | revisit-08-2-1 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-125 | revisit-08-2-2 | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-126 | revisit-08-2-2 | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-127 | revisit-08-2-2 | zh | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-128 | revisit-08-2-2 | zh | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-129 | revisit-09-1-1 | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-130 | revisit-09-1-1 | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-131 | revisit-09-1-1 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-132 | revisit-09-1-1 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-133 | revisit-09-1-2 | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-134 | revisit-09-1-2 | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-135 | revisit-09-1-2 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-136 | revisit-09-1-2 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-137 | revisit-09-2-1 | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-138 | revisit-09-2-1 | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-139 | revisit-09-2-1 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-140 | revisit-09-2-1 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-141 | revisit-09-2-2 | en | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-142 | revisit-09-2-2 | en | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-143 | revisit-09-2-2 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-144 | revisit-09-2-2 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-145 | revisit-10-1-1 | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-146 | revisit-10-1-1 | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-149 | revisit-10-1-2 | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-150 | revisit-10-1-2 | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-153 | revisit-10-2-1 | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-154 | revisit-10-2-1 | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-157 | revisit-10-2-2 | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-158 | revisit-10-2-2 | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-160 | revisit-10-2-2 | zh | conversational | 22 | context | — |
| g-161 | revisit-11-1-1 | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-162 | revisit-11-1-1 | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-163 | revisit-11-1-1 | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-164 | revisit-11-1-1 | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-165 | revisit-11-1-2 | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-166 | revisit-11-1-2 | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-167 | revisit-11-1-2 | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-168 | revisit-11-1-2 | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-169 | revisit-11-2-1 | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-170 | revisit-11-2-1 | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-171 | revisit-11-2-1 | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-172 | revisit-11-2-1 | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-173 | revisit-11-2-2 | en | direct | 5 | tool_sequence, context, cards, constraints | — |
| g-174 | revisit-11-2-2 | en | conversational | 5 | tool_sequence, context, cards, constraints | — |
| g-175 | revisit-11-2-2 | zh | direct | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-176 | revisit-11-2-2 | zh | conversational | 14 | tool_sequence, context, cards, constraints, protected | — |
| g-177 | revisit-12-1-1 | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-178 | revisit-12-1-1 | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-179 | revisit-12-1-1 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-180 | revisit-12-1-1 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-181 | revisit-12-1-2 | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-182 | revisit-12-1-2 | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-183 | revisit-12-1-2 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-184 | revisit-12-1-2 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-185 | revisit-12-2-1 | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-186 | revisit-12-2-1 | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-187 | revisit-12-2-1 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-188 | revisit-12-2-1 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-189 | revisit-12-2-2 | en | direct | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-190 | revisit-12-2-2 | en | conversational | 18 | tool_sequence, context, cards, constraints, protected | — |
| g-191 | revisit-12-2-2 | zh | direct | 1 | tool_sequence, context, cards, constraints, protected | — |
| g-192 | revisit-12-2-2 | zh | conversational | 1 | tool_sequence, context, cards, constraints, protected | — |
