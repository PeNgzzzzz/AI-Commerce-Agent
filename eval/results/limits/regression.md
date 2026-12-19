# Development replay coverage

This archive contains **3 of 18** planned comparisons against earlier samples. The [main study](README.md) uses its own recorded conversations. These extra replays do not enter its score.

The table counts records in the existing files. Each header matches the planner and task fingerprints in the [study protocol](protocol.json). A row count includes failures and can include shared prefixes for different endings.

| Sample | Conversation IDs | Recorded turns |
| --- | ---: | ---: |
| [bindings](replay/bindings/context.jsonl.gz) | 1,728 | 3,672 |
| [ordinals](replay/ordinals/context.jsonl.gz) | 1,536 | 4,992 |
| [reopens](replay/reopens/context.jsonl.gz) | 1,536 | 4,992 |

## Unrecorded samples

`interruptions`, `budgets`, `triples`, `filters`, `sources`, `targets`, `main`, `pairs`, `original`, `guard`, `returns`, `prices`, `ranks`, `distance`, `revisits`.

The complete `verify-limits` and `verify-planner` targets require the missing files. Use `make -j1 verify-inventory` to check the [current generalization study](../inventory/README.md) independently.
