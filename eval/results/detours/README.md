# Shopping conversations with separate histories

Each of the [24 scripts](../../detour_tasks.jsonl) starts a new session. The test includes 10 English conversations, 10 Chinese conversations and 4 that switch languages. Each script has a different opening. No two scripts are translations of each other. These scripts use familiar categories and tasks. We checked all 207 requests against 291,104 earlier messages for exact and masked wording matches. This check cannot rule out similar meanings or overlap with pretraining.

We fixed the [protocol](protocol.json) after freezing the two services and before running either on these requests. Each script changes category. The [earlier service](../boundaries/README.md) and the [updated service](../switches/README.md) see identical requests. We keep the actual history after each error. Every turn must pass the [tool, reference, filter and product checks](../../context_policy_report.py) and preserve the annotated price limit. One failed turn fails the session. These are simulated conversations on the same catalog.

| Service | Complete | 3–5 turns | 7–8 turns | 13–16 turns | Correct turns | Qwen calls | Planner failures | Over budget |
|---|---|---|---|---|---|---|---|---|
| boundaries | 15/24 | 5/8 | 6/8 | 4/8 | 186/207 | 207 | 0 | 1 |
| switches | 15/24 | 6/8 | 6/8 | 3/8 | 186/207 | 207 | 0 | 1 |

On the same scripts the updated service gained 1 complete conversations and lost 1. Each conversation contributes one result. This small sample does not estimate performance on real traffic.

## Where did each conversation first fail?

Each cell shows the first failed turn and checks, or a pass for the entire conversation. The over-budget column above counts actual replies that include any product beyond the expected limit, including replies after an earlier error.

| Script | Language | Turns | Boundaries | Switches |
|---|---|---|---|---|
| practice | zh | 4 | 3 · tool_sequence, context, cards, constraints, protected | 3 · tool_sequence, context, cards, constraints, protected |
| concert | en | 4 | Pass | Pass |
| boxes | mixed | 4 | Pass | Pass |
| packing | zh | 3 | 2 · tool_sequence, context, cards, constraints, protected | Pass |
| leather | en | 5 | 2 · tool_sequence, context, cards, constraints, protected | 2 · tool_sequence, context, cards, constraints, protected |
| party | mixed | 4 | Pass | Pass |
| gathering | zh | 4 | Pass | Pass |
| rain | en | 4 | Pass | Pass |
| spring | zh | 8 | 3 · tool_sequence, context | 3 · tool_sequence, context |
| rotation | en | 7 | Pass | Pass |
| birthday | mixed | 8 | Pass | Pass |
| outfit | en | 7 | 2 · reference | 2 · reference |
| booth | zh | 7 | Pass | Pass |
| rides | en | 8 | Pass | Pass |
| classes | zh | 7 | Pass | Pass |
| layers | mixed | 8 | Pass | Pass |
| weekaway | en | 15 | Pass | 9 · tool_sequence, reference, context |
| wedding | zh | 13 | 6 · tool_sequence, context, cards, constraints, protected | 6 · tool_sequence, context, cards, constraints, protected |
| studio-day | en | 15 | 14 · tool_sequence, context, cards, constraints, protected | 14 · tool_sequence, context, cards, constraints, protected |
| nightshift | zh | 14 | Pass | Pass |
| relocation | en | 14 | Pass | Pass |
| flight | zh | 13 | 3 · tool_sequence, context, cards, constraints, protected | 3 · tool_sequence, context, cards, constraints, protected |
| marathon | en | 16 | Pass | Pass |
| summer | zh | 15 | 13 · reference | 8 · tool_sequence, reference, context |

Regrade the [recordings](protocol.json) with `python -m eval.chat_sessions --detours --verify`. Run the policies again with `make eval-detours` from the repository root and choose a new `REPORT_DIR` for repeat runs. The [larger study](../switches/README.md) measures paired changes on different, shared histories. Its denominators are separate.
