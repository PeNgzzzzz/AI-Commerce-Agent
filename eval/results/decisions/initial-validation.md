# Planner comparison with ltr-guarded retrieval

20 scripted dialogues · 46 planned turns · local planner · Darwin arm64 · Python 3.14.4

Completion requires every turn to pass the expected tool, state and card checks. These prompts were authored after freezing the decision changes. Treat this set as a regression test after inspecting the first run. These authored scenarios do not estimate real-world conversion.

| Policy | Slice | Complete dialogues | Passed / attempted turns | Exact tool sequence | Extra questions | Missing or weaker bounds / checked |
|---|---|---:|---:|---:|---:|---:|
| local | validation | 4/20 | 21/46 | 31/46 | 8 | 6/14 |

## Calls and latency

| Policy | Proposed tool names correct | Invalid outputs | Provider errors | Rejected turns | Fallback / model turns | Input / cached / output tokens | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| local | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 22.56 / 69.76 |

Proposal accuracy scores names before validation, including finish after search. A malformed or missing proposal is a miss. Invalid outputs count parsing failures. A well-formed call can still fail argument or action validation. Executed tools are scored separately. Price bounds are checked only on annotated responses. A missing limit or a wider permitted interval fails the bound check. Extra questions count turns with an unexpected clarification.

Nearest-rank latencies include FastAPI TestClient, planning, local retrieval and state updates for every attempted turn, including failures. They exclude loading the language model and network transport to the storefront. The first retrieval can include CLIP startup. Early termination changes the request mix.

## First failing turn by dialogue

| Scenario | local |
|---|---|
| shirts-opinion | 2 · tool_sequence, context, cards |
| sun-price-zh | 1 · context, cards, constraints, protected |
| denim-new-slate | 2 · reference |
| duplicate-fix | 3 · tool_sequence, decision |
| price-or-score | pass |
| price-seek | 3 · tool_sequence, reference, context, cards |
| ambiguous-winner | pass |
| precise-ceiling | 1 · context, cards, constraints, protected |
| not-too-cheap | 1 · context, constraints, protected |
| lift-one-slot | 3 · context, cards, constraints |
| switch-and-hold | pass |
| backup-for-purple | 1 · tool_sequence, observations, context, cards, constraints, protected |
| stop-on-match | 1 · tool_sequence, observations, context, cards, constraints |
| fallback-after-edit | 2 · tool_sequence, observations, context |
| photo-and-budget | 2 · context, protected |
| formal-cuffs | 1 · intent |
| neck-layer | pass |
| wrist-decoration | 1 · tool_sequence, context, cards, intent |
| gym-luggage | 1 · intent |
| ski-accessories | 1 · tool_sequence, context, cards, intent |

[Replay observations](initial-validation.jsonl)
