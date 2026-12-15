# Multi-turn bundle edits · HTTP replay

48/48 scripted dialogues passed. 24 lists in English and Chinese, 480 FastAPI requests, guarded LambdaMART. Each dialogue starts with enough simulated budget for any in-stock choice.

| Check | Passed |
|---|---:|
| All requested types, correct stock, total, cap and remaining amount | 48/48 |
| Lock item 1 and replace only item 2 | 48/48 |
| Ignore a stale unlock without advancing the turn | 48/48 |
| Reduce the budget to one dollar below the independent minimum | 48/48 |
| Suggest unlocking only if doing so would resolve the shortfall | 48/48 |
| Keep constraints on an ambiguous reply and undo the failed change | 48/48 |
| Meet the exact minimum and retain every already-cheapest selection | 48/48 |
| Unlock without changing the list, then start over | 48/48 |

After the replacement, the independent minimum is the locked price plus each remaining type's lowest available price, excluding the replaced product. Replacing the locked price with the cheapest available price would solve 46/48 shortfalls. The agent suggested those unlocks and applied none of them. Subsequent edits reuse the same ranked category IDs. Preference scores and hard constraints are reevaluated locally.

These controlled tests measure state transitions and constraint handling. The [solver experiment](bundles.md) compares ranking and repair strategies. [Trace rows](bundle-replay.jsonl) retain turn, tools, visible IDs, locks, status, budget, total and minimum. Verification supplies saved category orders to the same HTTP handlers and runs the dialogue checks again.
