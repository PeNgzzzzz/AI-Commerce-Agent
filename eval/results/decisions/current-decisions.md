# Planner comparison with ltr-guarded retrieval

30 scripted dialogues · 60 planned turns · Qwen/Qwen3-0.6B · Darwin arm64 · Python 3.14.4

Completion requires every turn to pass the expected tool, state and card checks. These development cases cover selection scope, explicit alternatives, implicit goals and bounds. The same prompts are used across policies. These authored scenarios do not estimate real-world conversion.

| Policy | Slice | Complete dialogues | Passed / attempted turns | Exact tool sequence | Extra questions | Missing or weaker bounds / checked |
|---|---|---:|---:|---:|---:|---:|
| local | all | 28/30 | 57/60 | 57/60 | 3 | 0/18 |
| local | scope | 10/10 | 31/31 | 31/31 | 0 | — |
| local | fallback | 6/6 | 10/10 | 10/10 | 0 | 0/8 |
| local | constraints | 6/6 | 10/10 | 10/10 | 0 | 0/9 |
| local | implicit | 6/8 | 6/9 | 6/9 | 3 | 0/1 |
| model | all | 7/30 | 25/48 | 25/48 | 2 | 0/10 |
| model | scope | 1/10 | 12/21 | 12/21 | 0 | — |
| model | fallback | 5/6 | 8/9 | 8/9 | 0 | 0/6 |
| model | constraints | 1/6 | 5/10 | 5/10 | 0 | 0/4 |
| model | implicit | 0/8 | 0/8 | 0/8 | 2 | — |
| hybrid | all | 28/30 | 58/60 | 58/60 | 2 | 0/18 |
| hybrid | scope | 10/10 | 31/31 | 31/31 | 0 | — |
| hybrid | fallback | 6/6 | 10/10 | 10/10 | 0 | 0/8 |
| hybrid | constraints | 6/6 | 10/10 | 10/10 | 0 | 0/9 |
| hybrid | implicit | 6/8 | 7/9 | 7/9 | 2 | 0/1 |
| selective | all | 30/30 | 60/60 | 60/60 | 0 | 0/18 |
| selective | scope | 10/10 | 31/31 | 31/31 | 0 | — |
| selective | fallback | 6/6 | 10/10 | 10/10 | 0 | 0/8 |
| selective | constraints | 6/6 | 10/10 | 10/10 | 0 | 0/9 |
| selective | implicit | 8/8 | 9/9 | 9/9 | 0 | 0/1 |

Model and hybrid use the same tool schema and validation. Model stops the dialogue at the first rejected plan. Hybrid recovers locally. Each policy gets fresh sessions. Uploads, read-only refusals and explicit consent decisions bypass model routing. Rejections count as failed turns.

Selective calls the model at most once for an unresolved product description. Explicit edits, choices and follow-up actions stay local. Only actual proposals enter tool-name accuracy. All model policies use state-dependent tool lists. The server validates candidate scope and filters.

| Policy | Model turns / attempted | Calls | After search | Local recoveries |
|---|---:|---:|---:|---:|
| local | 0/60 | 0 | 0 | 0 |
| model | 40/48 | 57 | 17 | 0 |
| hybrid | 51/60 | 69 | 18 | 27 |
| selective | 2/60 | 2 | 0 | 0 |

## Calls and latency

| Policy | Proposed tool names correct | Invalid outputs | Provider errors | Rejected turns | Fallback / model turns | Input / cached / output tokens | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| local | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 35.33 / 69.97 |
| model | 43/57 | 0 | 0 | 21 | 0/40 | 34372 / 0 / 919 | 4259.03 / 7482.09 |
| hybrid | 51/69 | 0 | 0 | 0 | 27/51 | 43390 / 0 / 1101 | 3288.11 / 5374.82 |
| selective | 2/2 | 0 | 0 | 0 | 0/2 | 716 / 0 / 31 | 21.82 / 39.99 |

Proposal accuracy scores names before validation, including finish after search. A malformed or missing proposal is a miss. Invalid outputs count parsing failures. A well-formed call can still fail argument or action validation. Executed tools are scored separately. Price bounds are checked only on annotated responses. A missing limit or a wider permitted interval fails the bound check. Extra questions count turns with an unexpected clarification.

Nearest-rank latencies include FastAPI TestClient, planning, local retrieval and state updates for every attempted turn, including failures. They exclude loading the language model and network transport to the storefront. The first retrieval can include CLIP startup. Early termination changes the request mix.

- model used 5,041.6 tokens per completed dialogue, including failed work.
- hybrid used 1,589.0 tokens per completed dialogue, including failed work.
- selective used 24.9 tokens per completed dialogue, including failed work.
- Qwen used CPU float32, 4 threads, greedy decoding, thinking disabled and a 128-token output limit. Local inference incurred no API charges. Compute costs are excluded.
- Model revision `c1899de289a04d12100db370d81485cdf75e47ca`, Transformers 5.27.1, PyTorch 2.15.0.
- The template prefills the opening tool tag and JSON name key. Qwen generates the function name and all arguments.

## First failing turn by dialogue

| Scenario | local | model | hybrid | selective |
|---|---|---|---|---|
| new-list-last | pass | pass | pass | pass |
| new-list-middle | pass | 1 · plan rejected | pass | pass |
| preserve-subset-zh | pass | 1 · plan rejected | pass | pass |
| reverse-former | pass | 3 · plan rejected | pass | pass |
| forget-subset | pass | 3 · plan rejected | pass | pass |
| repair-criterion | pass | 2 · plan rejected | pass | pass |
| missing-pair | pass | 2 · plan rejected | pass | pass |
| contradicting-goals | pass | 2 · plan rejected | pass | pass |
| choose-vs-search | pass | 3 · plan rejected | pass | pass |
| pair-after-new-page | pass | 3 · plan rejected | pass | pass |
| empty-then-retry | pass | pass | pass | pass |
| primary-already-fits | pass | pass | pass | pass |
| two-misses | pass | pass | pass | pass |
| brand-fallback | pass | pass | pass | pass |
| inherit-strict-cap | pass | pass | pass | pass |
| no-implicit-retry | pass | 1 · plan rejected | pass | pass |
| strict-vs-at-most | pass | 2 · plan rejected | pass | pass |
| context-tail | pass | 1 · plan rejected | pass | pass |
| both-bounds | pass | 1 · plan rejected | pass | pass |
| correct-ceiling | pass | 2 · plan rejected | pass | pass |
| photo-limit | pass | 2 · plan rejected | pass | pass |
| refuse-over-budget | pass | pass | pass | pass |
| hands-free-time | 1 · tool_sequence, context, cards, intent | 1 · plan rejected | pass | pass |
| fasten-trousers | pass | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | pass |
| warm-fingers | pass | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | pass |
| glare-zh | 1 · tool_sequence, context, cards, constraints, intent | 1 · plan rejected | pass | pass |
| cards-and-coins | pass | 1 · plan rejected | pass | pass |
| protect-eyes | pass | 1 · plan rejected | pass | pass |
| wrist-english | pass | 1 · plan rejected | pass | pass |
| keep-neck-warm | pass | 1 · plan rejected | pass | pass |

[Replay observations](current-decisions.jsonl)
