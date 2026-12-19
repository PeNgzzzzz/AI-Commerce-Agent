# Shopping conversations with separate histories

Each of the [24 scripts](../../chat_tasks.jsonl) starts a new session. The test includes 10 English conversations, 10 Chinese conversations and 4 that switch languages. Each script has a different opening. No two scripts are translations of each other. These scripts use familiar categories and tasks. We checked all 210 requests against 281,579 earlier messages for exact and masked wording matches. This check cannot rule out similar meanings or overlap with pretraining.

The [original design](design.json) fixed the scripts, annotations and scoring for [continuity](../continuity/README.md), [reviews](../reviews/README.md) and [transitions](../transitions/README.md). Before running the scripts we added the [current version](../boundaries/README.md) to the [protocol](protocol.json). All four see the same messages in order. The runner continues after errors without supplying correct answers. Each turn must pass the [tool, reference, filter and product checks](../../context_policy_report.py) and preserve the annotated price limit. One failed turn fails the session.

| Service | Complete | 3–5 turns | 7–8 turns | 13–16 turns | Correct turns | Qwen calls | Planner failures | Over budget |
|---|---|---|---|---|---|---|---|---|
| continuity | 1/24 | 1/8 | 0/8 | 0/8 | 115/210 | 194 | 0 | 14 |
| reviews | 13/24 | 6/8 | 5/8 | 2/8 | 169/210 | 210 | 0 | 5 |
| transitions | 13/24 | 6/8 | 5/8 | 2/8 | 169/210 | 210 | 0 | 5 |
| boundaries | 14/24 | 6/8 | 6/8 | 2/8 | 180/210 | 210 | 0 | 4 |

## Where did each conversation first fail?

Each cell shows the first failed turn and checks, or a pass for the entire conversation. The over-budget column above counts actual replies that include any product beyond the expected limit, including replies after an earlier error.

| Script | Language | Turns | Continuity | Reviews | Transitions | Boundaries |
|---|---|---|---|---|---|---|
| cabinet | zh | 4 | 3 · tool_sequence, context, cards, constraints, protected | Pass | Pass | Pass |
| checkout | en | 5 | Pass | 5 · context | 5 · context | 5 · context |
| studio | zh | 3 | 2 · tool_sequence, context, cards, constraints, protected | Pass | Pass | Pass |
| station | en | 4 | 4 · context, constraints | Pass | Pass | Pass |
| rainout | zh | 4 | 3 · context, cards, constraints | Pass | Pass | Pass |
| reception | en | 4 | 3 · tool_sequence, context, cards, constraints, protected | Pass | Pass | Pass |
| vacation | mixed | 4 | 3 · context, protected | Pass | Pass | Pass |
| commute | mixed | 3 | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints |
| ceremony | zh | 7 | 7 · context, constraints, protected | 7 · context, constraints, protected | 7 · context, constraints, protected | 7 · context, constraints, protected |
| campus | en | 8 | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| daytrip | zh | 7 | 5 · tool_sequence, context, cards, constraints, protected | Pass | Pass | Pass |
| season | en | 7 | 2 · tool_sequence, context, cards, constraints | Pass | Pass | Pass |
| birthday | zh | 8 | 6 · tool_sequence, context, cards, constraints, protected | Pass | Pass | Pass |
| returning | en | 8 | 3 · tool_sequence, context, cards, constraints, protected | Pass | Pass | Pass |
| pair | mixed | 7 | 6 · tool_sequence, context, cards, constraints, protected | Pass | Pass | Pass |
| travel | mixed | 8 | 6 · context, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | Pass |
| move | zh | 15 | 11 · context | Pass | Pass | Pass |
| office | en | 16 | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| weekend | zh | 15 | 3 · tool_sequence, decision, context | 7 · context | 7 · context | 7 · context |
| reunion | en | 13 | 2 · tool_sequence, context, cards, constraints, protected | 2 · tool_sequence, context, cards, constraints, protected | 2 · tool_sequence, context, cards, constraints, protected | 2 · tool_sequence, context, cards, constraints, protected |
| interview | zh | 15 | 10 · tool_sequence, context, cards, constraints, protected | 10 · tool_sequence, context, cards, constraints, protected | 10 · tool_sequence, context, cards, constraints, protected | 10 · tool_sequence, context, cards, constraints, protected |
| gallery | en | 14 | 4 · tool_sequence, context, cards, constraints, protected | 4 · tool_sequence, context, cards, constraints, protected | 4 · tool_sequence, context, cards, constraints, protected | 4 · tool_sequence, context, cards, constraints, protected |
| commencement | zh | 15 | 12 · context, protected | Pass | Pass | Pass |
| errands | en | 16 | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected | 7 · tool_sequence, context, cards, constraints, protected |

Regrade the [recordings](protocol.json) with `python -m eval.chat_sessions --verify`. Run the policies again with `make eval-chat` from the repository root and choose a new `REPORT_DIR` for repeat runs. The [larger study](../boundaries/README.md) measures paired changes on different, shared histories. Its denominators are separate.
