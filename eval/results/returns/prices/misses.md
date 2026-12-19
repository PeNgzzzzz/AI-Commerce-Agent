# First missed turn in each unsuccessful session

Each incomplete session counts once. These labels describe the earliest observed failure. A missing or unexpected question takes priority over a tool mismatch. For a matching first tool we check the category and filters before follow-up actions. The first example in input order illustrates each group. The last column of the detailed table includes out-of-range products from later turns too.

| Stage | Observed mismatch | Sessions | First example | Request | Expected | Plan | Executed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Setup | Different follow-up tools | 8 | g-017 | On another note, could you show me your selection of shoe accessories? | search_products | treatment=literal goal=details | search_products → get_product_details |
| Ending | Different availability filter | 8 | g-049 | Try bangles again on the budget we're using right now. No other filters, availability is open. | search_products | treatment=carry_budget_stock goal=list | search_products |
| Setup | Unexpected question about budget | 8 | g-097 | Change the budget on this list to $95, everything else stays. | refine_search | treatment=literal goal=list | ask_clarification |
| Ending | Different price bound | 2 | g-132 | 请重新给我找鞋配件，现在结果里的预算就是我想带过去的唯一条件。 | search_products | treatment=carry_budget source=saved goal=list | search_products |

## All incomplete sessions

| ID | Script | Language | Style | First miss | Checks | Outside on turns |
| --- | --- | --- | --- | --- | --- | --- |
| g-017 | ceiling-02-current-low | en | direct | 7 | tool_sequence | — |
| g-018 | ceiling-02-current-low | en | conversational | 7 | tool_sequence | — |
| g-021 | ceiling-02-saved-low | en | direct | 7 | tool_sequence | — |
| g-022 | ceiling-02-saved-low | en | conversational | 7 | tool_sequence | — |
| g-025 | ceiling-02-current-high | en | direct | 7 | tool_sequence | — |
| g-026 | ceiling-02-current-high | en | conversational | 7 | tool_sequence | — |
| g-029 | ceiling-02-saved-high | en | direct | 7 | tool_sequence | — |
| g-030 | ceiling-02-saved-high | en | conversational | 7 | tool_sequence | — |
| g-049 | ceiling-04-current-low | en | direct | 16 | context | — |
| g-057 | ceiling-04-current-high | en | direct | 16 | context | — |
| g-082 | ceiling-06-current-low | en | conversational | 16 | context | — |
| g-084 | ceiling-06-current-low | zh | conversational | 16 | context | — |
| g-088 | ceiling-06-saved-low | zh | conversational | 16 | context | — |
| g-090 | ceiling-06-current-high | en | conversational | 16 | context | — |
| g-092 | ceiling-06-current-high | zh | conversational | 16 | context | — |
| g-096 | ceiling-06-saved-high | zh | conversational | 16 | context | — |
| g-097 | ceiling-07-current-low | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-098 | ceiling-07-current-low | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-101 | ceiling-07-saved-low | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-102 | ceiling-07-saved-low | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-105 | ceiling-07-current-high | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-106 | ceiling-07-current-high | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-109 | ceiling-07-saved-high | en | direct | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-110 | ceiling-07-saved-high | en | conversational | 2 | tool_sequence, context, cards, constraints, protected | — |
| g-132 | ceiling-09-current-low | zh | conversational | 16 | context | — |
| g-140 | ceiling-09-current-high | zh | conversational | 16 | context, constraints, protected | 16 |
