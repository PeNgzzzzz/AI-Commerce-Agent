# Development replay coverage

This archive contains **8 of 15** planned comparisons against earlier samples. The [main study](README.md) uses its own recorded conversations. These extra replays do not enter its score.

The table counts records in the existing files. Each header matches the planner and task fingerprints in the [study protocol](protocol.json). A row count includes failures and can include shared prefixes for different endings.

| Sample | Conversation IDs | Recorded turns |
| --- | ---: | ---: |
| [budgets](replay/budgets/context.jsonl.gz) | 192 | 2,496 |
| [guard](replay/guard/context.jsonl.gz) | 64 | 104 |
| [interruptions](replay/interruptions/context.jsonl.gz) | 384 | 3,456 |
| [original](replay/original/context.jsonl.gz) | 192 | 364 |
| [pairs](replay/pairs/context.jsonl.gz) | 68 | 884 |
| [sources](replay/sources/context.jsonl.gz) | 96 | 704 |
| [targets](replay/targets/context.jsonl.gz) | 192 | 1,152 |
| [triples](replay/triples/context.jsonl.gz) | 384 | 3,072 |

## Unrecorded samples

`filters`, `main`, `returns`, `prices`, `ranks`, `distance`, `revisits`.

The complete `verify-bindings` and `verify-planner` targets require the missing files. Use `make -j1 verify-inventory` to check the [current generalization study](../inventory/README.md) independently.
