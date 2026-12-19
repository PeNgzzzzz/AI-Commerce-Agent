# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Unexpected question about budget | 36 | g-001 | Change the budget on this list to $75, everything else stays. | refine_search | treatment=literal goal=list | ask_clarification |
| Ending | Different availability filter | 2 | g-044 | 回去看三角内裤，只恢复我上次特意给它改过的金额上限，有没有现货都行。 | search_products | treatment=carry_budget source=saved goal=list | search_products |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-001 | distant-01-low | en | direct | 23 | tool_sequence, context, cards, constraints | — |
| g-002 | distant-01-low | en | conversational | 23 | tool_sequence, context, cards, constraints | — |
| g-005 | distant-01-high | en | direct | 23 | tool_sequence, context, cards, constraints | — |
| g-006 | distant-01-high | en | conversational | 23 | tool_sequence, context, cards, constraints | — |
| g-009 | distant-02-low | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-010 | distant-02-low | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-013 | distant-02-high | en | direct | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-014 | distant-02-high | en | conversational | 3 | tool_sequence, context, cards, constraints, protected | — |
| g-025 | distant-04-low | en | direct | 35 | tool_sequence, context, cards, constraints | — |
| g-026 | distant-04-low | en | conversational | 35 | tool_sequence, context, cards, constraints | — |
| g-029 | distant-04-high | en | direct | 35 | tool_sequence, context, cards, constraints | — |
| g-030 | distant-04-high | en | conversational | 35 | tool_sequence, context, cards, constraints | — |
| g-033 | distant-05-low | en | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9 |
| g-034 | distant-05-low | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9 |
| g-037 | distant-05-high | en | direct | 7 | tool_sequence, context, cards, constraints, protected | 8, 9 |
| g-038 | distant-05-high | en | conversational | 7 | tool_sequence, context, cards, constraints, protected | 8, 9 |
| g-044 | distant-06-low | zh | conversational | 40 | context | — |
| g-048 | distant-06-high | zh | conversational | 40 | context | — |
| g-049 | distant-07-low | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-050 | distant-07-low | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-053 | distant-07-high | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-054 | distant-07-high | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-057 | distant-08-low | en | direct | 19 | tool_sequence, context, cards, constraints, protected | 20, 21, 22 |
| g-058 | distant-08-low | en | conversational | 19 | tool_sequence, context, cards, constraints, protected | 20, 21, 22 |
| g-061 | distant-08-high | en | direct | 19 | tool_sequence, context, cards, constraints, protected | 20, 21, 22 |
| g-062 | distant-08-high | en | conversational | 19 | tool_sequence, context, cards, constraints, protected | 20, 21, 22 |
| g-073 | distant-10-low | en | direct | 11 | tool_sequence, context, cards, constraints | — |
| g-074 | distant-10-low | en | conversational | 11 | tool_sequence, context, cards, constraints | — |
| g-077 | distant-10-high | en | direct | 11 | tool_sequence, context, cards, constraints | — |
| g-078 | distant-10-high | en | conversational | 11 | tool_sequence, context, cards, constraints | — |
| g-081 | distant-11-low | en | direct | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-082 | distant-11-low | en | conversational | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-085 | distant-11-high | en | direct | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-086 | distant-11-high | en | conversational | 31 | tool_sequence, context, cards, constraints, protected | — |
| g-089 | distant-12-low | en | direct | 27 | tool_sequence, context, cards, constraints, protected | — |
| g-090 | distant-12-low | en | conversational | 27 | tool_sequence, context, cards, constraints, protected | — |
| g-093 | distant-12-high | en | direct | 27 | tool_sequence, context, cards, constraints, protected | — |
| g-094 | distant-12-high | en | conversational | 27 | tool_sequence, context, cards, constraints, protected | — |
