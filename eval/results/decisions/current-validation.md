# Planner comparison with ltr-guarded retrieval

20 scripted dialogues · 46 planned turns · Qwen/Qwen3-0.6B · Darwin arm64 · Python 3.14.4

Completion requires every turn to pass the expected tool, state and card checks. This is a regression run after examining the first validation results. These authored scenarios do not estimate real-world conversion.

| Policy | Slice | Complete dialogues | Passed / attempted turns | Exact tool sequence | Extra questions | Missing or weaker bounds / checked |
|---|---|---:|---:|---:|---:|---:|
| local | validation | 19/20 | 45/46 | 45/46 | 1 | 0/14 |
| model | validation | 4/20 | 21/37 | 23/37 | 1 | 0/7 |
| hybrid | validation | 17/20 | 43/46 | 45/46 | 1 | 0/14 |
| selective | validation | 20/20 | 46/46 | 46/46 | 0 | 0/14 |

Model and hybrid use the same tool schema and validation. Model stops the dialogue at the first rejected plan. Hybrid recovers locally. Each policy gets fresh sessions. Uploads, read-only refusals and explicit consent decisions bypass model routing. Rejections count as failed turns.

Selective calls the model at most once for an unresolved product description. Explicit edits, choices and follow-up actions stay local. Only actual proposals enter tool-name accuracy. All model policies use state-dependent tool lists. The server validates candidate scope and filters.

| Policy | Model turns / attempted | Calls | After search | Local recoveries |
|---|---:|---:|---:|---:|
| local | 0/46 | 0 | 0 | 0 |
| model | 33/37 | 48 | 15 | 0 |
| hybrid | 41/46 | 56 | 15 | 15 |
| selective | 1/46 | 1 | 0 | 0 |

## Calls and latency

| Policy | Proposed tool names correct | Invalid outputs | Provider errors | Rejected turns | Fallback / model turns | Input / cached / output tokens | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| local | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 28.54 / 55.72 |
| model | 39/48 | 1 | 0 | 13 | 0/33 | 30630 / 0 / 740 | 4325.28 / 8076.43 |
| hybrid | 45/56 | 1 | 0 | 0 | 15/41 | 36765 / 0 / 861 | 4625.92 / 8268.17 |
| selective | 1/1 | 0 | 0 | 0 | 0/1 | 347 / 0 / 15 | 32.96 / 89.51 |

Proposal accuracy scores names before validation, including finish after search. A malformed or missing proposal is a miss. Invalid outputs count parsing failures. A well-formed call can still fail argument or action validation. Executed tools are scored separately. Price bounds are checked only on annotated responses. A missing limit or a wider permitted interval fails the bound check. Extra questions count turns with an unexpected clarification.

Nearest-rank latencies include FastAPI TestClient, planning, local retrieval and state updates for every attempted turn, including failures. They exclude loading the language model and network transport to the storefront. The first retrieval can include CLIP startup. Early termination changes the request mix.

- model used 7,842.5 tokens per completed dialogue, including failed work.
- hybrid used 2,213.3 tokens per completed dialogue, including failed work.
- selective used 18.1 tokens per completed dialogue, including failed work.
- Qwen used CPU float32, 4 threads, greedy decoding, thinking disabled and a 128-token output limit. Local inference incurred no API charges. Compute costs are excluded.
- Model revision `c1899de289a04d12100db370d81485cdf75e47ca`, Transformers 5.27.1, PyTorch 2.15.0.
- The template prefills the opening tool tag and JSON name key. Qwen generates the function name and all arguments.

## First failing turn by dialogue

| Scenario | local | model | hybrid | selective |
|---|---|---|---|---|
| shirts-opinion | pass | 2 · plan rejected | pass | pass |
| sun-price-zh | pass | 1 · plan rejected | pass | pass |
| denim-new-slate | pass | 3 · plan rejected | pass | pass |
| duplicate-fix | pass | 2 · plan rejected | pass | pass |
| price-or-score | pass | 3 · plan rejected | pass | pass |
| price-seek | pass | 3 · plan rejected | pass | pass |
| ambiguous-winner | pass | 2 · plan rejected | pass | pass |
| precise-ceiling | pass | 2 · plan rejected | pass | pass |
| not-too-cheap | pass | pass | pass | pass |
| lift-one-slot | pass | 1 · plan rejected | pass | pass |
| switch-and-hold | pass | 2 · plan rejected | pass | pass |
| backup-for-purple | pass | pass | pass | pass |
| stop-on-match | pass | pass | pass | pass |
| fallback-after-edit | pass | pass | pass | pass |
| photo-and-budget | pass | 2 · plan rejected | pass | pass |
| formal-cuffs | pass | 1 · intent | 1 · intent | pass |
| neck-layer | pass | 1 · plan rejected | pass | pass |
| wrist-decoration | 1 · tool_sequence, context, cards, intent | 1 · plan rejected | pass | pass |
| gym-luggage | pass | 1 · intent | 1 · intent | pass |
| ski-accessories | pass | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | pass |

[Replay observations](current-validation.jsonl)
