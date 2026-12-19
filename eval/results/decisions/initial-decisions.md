# Planner comparison with ltr-guarded retrieval

30 scripted dialogues · 60 planned turns · Qwen/Qwen3-0.6B · Darwin arm64 · Python 3.14.4

Completion requires every turn to pass the expected tool, state and card checks. These development cases cover selection scope, explicit alternatives, implicit goals and bounds. The same prompts are used across policies. These authored scenarios do not estimate real-world conversion.

| Policy | Slice | Complete dialogues | Passed / attempted turns | Exact tool sequence | Extra questions | Missing or weaker bounds / checked |
|---|---|---:|---:|---:|---:|---:|
| local | all | 7/30 | 26/60 | 39/60 | 12 | 14/18 |
| local | scope | 3/10 | 20/31 | 22/31 | 6 | — |
| local | fallback | 0/6 | 1/10 | 5/10 | 0 | 6/8 |
| local | constraints | 0/6 | 1/10 | 8/10 | 1 | 8/9 |
| local | implicit | 4/8 | 4/9 | 4/9 | 5 | 0/1 |
| model | all | 0/30 | 1/31 | 2/31 | 3 | 1/2 |
| model | scope | 0/10 | 0/10 | 0/10 | 0 | — |
| model | fallback | 0/6 | 0/6 | 0/6 | 0 | — |
| model | constraints | 0/6 | 1/7 | 2/7 | 0 | 1/1 |
| model | implicit | 0/8 | 0/8 | 0/8 | 3 | 0/1 |
| hybrid | all | 4/30 | 22/60 | 35/60 | 13 | 14/18 |
| hybrid | scope | 3/10 | 19/31 | 21/31 | 7 | — |
| hybrid | fallback | 0/6 | 1/10 | 5/10 | 0 | 6/8 |
| hybrid | constraints | 0/6 | 1/10 | 8/10 | 1 | 8/9 |
| hybrid | implicit | 1/8 | 1/9 | 1/9 | 5 | 0/1 |

Model and hybrid use the same tool schema and validation. Model stops the dialogue at the first rejected plan. Hybrid recovers locally. Each policy gets fresh sessions. Uploads, read-only refusals and explicit consent decisions bypass model routing. Rejections count as failed turns.

## Calls and latency

| Policy | Proposed tool names correct | Invalid outputs | Provider errors | Rejected turns | Fallback / model turns | Input / cached / output tokens | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| local | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 25.84 / 35.71 |
| model | 23/47 | 0 | 0 | 23 | 0/30 | 55776 / 0 / 939 | 6045.36 / 7540.60 |
| hybrid | 34/75 | 0 | 0 | 0 | 39/58 | 98039 / 0 / 1453 | 4309.18 / 6458.36 |

Proposal accuracy scores names before validation, including finish after search. A malformed or missing proposal is a miss. Invalid outputs count parsing failures. A well-formed call can still fail argument or action validation. Executed tools are scored separately. Price bounds are checked only on annotated responses. A missing limit or a wider permitted interval fails the bound check. Extra questions count turns with an unexpected clarification.

Nearest-rank latencies include FastAPI TestClient, planning, local retrieval and state updates for every attempted turn, including failures. They exclude loading the language model and network transport to the storefront. The first retrieval can include CLIP startup. Early termination changes the request mix.

- hybrid used 24,873.0 tokens per completed dialogue, including failed work.
- Qwen used CPU float32, 4 threads, greedy decoding, thinking disabled and a 128-token output limit. Local inference incurred no API charges. Compute costs are excluded.
- Model revision `c1899de289a04d12100db370d81485cdf75e47ca`, Transformers 5.27.1, PyTorch 2.15.0.
- The template prefills the opening tool tag and JSON name key. Qwen generates the function name and all arguments.

## First failing turn by dialogue

| Scenario | local | model | hybrid |
|---|---|---|---|
| new-list-last | 1 · tool_sequence, decision, context | 1 · plan rejected | 1 · tool_sequence, decision, context |
| new-list-middle | 1 · tool_sequence, reference, context | 1 · plan rejected | 1 · tool_sequence, reference, context |
| preserve-subset-zh | pass | 1 · plan rejected | pass |
| reverse-former | 3 · tool_sequence, reference, context, cards, constraints | 1 · plan rejected | 3 · tool_sequence, reference, context, cards, constraints |
| forget-subset | 3 · tool_sequence, decision, context, constraints | 1 · plan rejected | 3 · tool_sequence, decision |
| repair-criterion | 2 · context | 1 · plan rejected | 2 · context |
| missing-pair | 2 · tool_sequence, context, cards | 1 · plan rejected | 2 · tool_sequence, context, cards |
| contradicting-goals | pass | 1 · plan rejected | pass |
| choose-vs-search | 3 · tool_sequence, decision, context | 1 · plan rejected | 3 · tool_sequence, decision, context |
| pair-after-new-page | pass | 1 · plan rejected | pass |
| empty-then-retry | 1 · tool_sequence, observations, context | 1 · plan rejected | 1 · tool_sequence, observations, context |
| primary-already-fits | 1 · context, constraints, protected | 1 · plan rejected | 1 · context, constraints, protected |
| two-misses | 1 · tool_sequence, observations, context, cards, protected, no_match | 1 · plan rejected | 1 · tool_sequence, observations, context, cards, protected, no_match |
| brand-fallback | 1 · tool_sequence, observations, context, constraints, protected | 1 · plan rejected | 1 · tool_sequence, observations, context, constraints, protected |
| inherit-strict-cap | 2 · tool_sequence, observations, context | 1 · plan rejected | 2 · tool_sequence, observations, context |
| no-implicit-retry | 1 · observations, context, cards, protected, no_match | 1 · plan rejected | 1 · observations, context, cards, protected, no_match |
| strict-vs-at-most | 1 · context, cards, constraints, protected | 1 · plan rejected | 1 · context, cards, constraints, protected |
| context-tail | 1 · context, constraints, protected | 1 · plan rejected | 1 · context, constraints, protected |
| both-bounds | 1 · context, constraints, protected | 1 · plan rejected | 1 · context, constraints, protected |
| correct-ceiling | 1 · context, cards, protected, no_match | 1 · plan rejected | 1 · context, cards, protected, no_match |
| photo-limit | 2 · context, cards, constraints, protected | 2 · context, cards, constraints, protected | 2 · context, cards, constraints, protected |
| refuse-over-budget | 1 · context, cards, protected, no_match | 1 · plan rejected | 1 · context, cards, protected, no_match |
| hands-free-time | 1 · tool_sequence, context, cards, intent | 1 · plan rejected | 1 · tool_sequence, context, cards, intent |
| fasten-trousers | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent |
| warm-fingers | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent |
| glare-zh | 1 · tool_sequence, context, cards, constraints, intent | 1 · tool_sequence, context, cards, constraints, intent | 1 · tool_sequence, context, cards, constraints, intent |
| cards-and-coins | pass | 1 · plan rejected | pass |
| protect-eyes | pass | 1 · tool_sequence, cards, intent | 1 · tool_sequence, cards, intent |
| wrist-english | pass | 1 · tool_sequence, cards, intent | 1 · tool_sequence, cards, intent |
| keep-neck-warm | pass | 1 · tool_sequence, cards, intent | 1 · tool_sequence, cards, intent |

[Replay observations](initial-decisions.jsonl)
