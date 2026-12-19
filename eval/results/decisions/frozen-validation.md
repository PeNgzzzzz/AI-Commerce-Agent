# Planner comparison with ltr-guarded retrieval

20 scripted dialogues · 46 planned turns · Qwen/Qwen3-0.6B · Darwin arm64 · Python 3.14.4

Completion requires every turn to pass the expected tool, state and card checks. These prompts were authored after freezing the decision changes. Treat this set as a regression test after inspecting the first run. These authored scenarios do not estimate real-world conversion.

| Policy | Slice | Complete dialogues | Passed / attempted turns | Exact tool sequence | Extra questions | Missing or weaker bounds / checked |
|---|---|---:|---:|---:|---:|---:|
| local | validation | 13/20 | 39/46 | 42/46 | 3 | 0/14 |
| model | validation | 3/20 | 20/37 | 21/37 | 1 | 0/7 |
| hybrid | validation | 13/20 | 39/46 | 42/46 | 3 | 0/14 |
| selective | validation | 14/20 | 40/46 | 43/46 | 2 | 0/14 |

Model and hybrid use the same tool schema and validation. Model stops the dialogue at the first rejected plan. Hybrid recovers locally. Each policy gets fresh sessions. Uploads, read-only refusals and explicit consent decisions bypass model routing. Rejections count as failed turns.

Selective calls the model at most once for an unresolved product description. Explicit edits, choices and follow-up actions stay local. Only actual proposals enter tool-name accuracy. All model policies use state-dependent tool lists. The server validates candidate scope and filters.

| Policy | Model turns / attempted | Calls | After search | Local recoveries |
|---|---:|---:|---:|---:|
| local | 0/46 | 0 | 0 | 0 |
| model | 33/37 | 47 | 14 | 0 |
| hybrid | 41/46 | 55 | 14 | 18 |
| selective | 3/46 | 3 | 0 | 1 |

## Calls and latency

| Policy | Proposed tool names correct | Invalid outputs | Provider errors | Rejected turns | Fallback / model turns | Input / cached / output tokens | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| local | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 24.20 / 67.53 |
| model | 38/47 | 1 | 0 | 15 | 0/33 | 29687 / 0 / 731 | 3285.55 / 5893.40 |
| hybrid | 43/55 | 1 | 0 | 0 | 18/41 | 35895 / 0 / 856 | 2969.54 / 5455.03 |
| selective | 3/3 | 0 | 0 | 0 | 1/3 | 1064 / 0 / 50 | 28.56 / 2269.04 |

Proposal accuracy scores names before validation, including finish after search. A malformed or missing proposal is a miss. Invalid outputs count parsing failures. A well-formed call can still fail argument or action validation. Executed tools are scored separately. Price bounds are checked only on annotated responses. A missing limit or a wider permitted interval fails the bound check. Extra questions count turns with an unexpected clarification.

Nearest-rank latencies include FastAPI TestClient, planning, local retrieval and state updates for every attempted turn, including failures. They exclude loading the language model and network transport to the storefront. The first retrieval can include CLIP startup. Early termination changes the request mix.

- model used 10,139.3 tokens per completed dialogue, including failed work.
- hybrid used 2,827.0 tokens per completed dialogue, including failed work.
- selective used 79.6 tokens per completed dialogue, including failed work.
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
| price-or-score | 4 · tool_sequence, decision, context, cards, constraints | 3 · plan rejected | 4 · tool_sequence, decision, context, cards, constraints | 4 · tool_sequence, decision, context, cards, constraints |
| price-seek | 3 · tool_sequence, reference, context, cards | 3 · plan rejected | 3 · tool_sequence, reference, context, cards | 3 · tool_sequence, reference, context, cards |
| ambiguous-winner | pass | 2 · plan rejected | pass | pass |
| precise-ceiling | pass | 2 · plan rejected | pass | pass |
| not-too-cheap | pass | pass | pass | pass |
| lift-one-slot | 3 · context, cards, constraints | 1 · plan rejected | 3 · context, cards, constraints | 3 · context, cards, constraints |
| switch-and-hold | pass | 2 · plan rejected | pass | pass |
| backup-for-purple | 2 · tool_sequence, reference, context, cards, constraints | 2 · plan rejected | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints |
| stop-on-match | pass | pass | pass | pass |
| fallback-after-edit | pass | pass | pass | pass |
| photo-and-budget | pass | 2 · plan rejected | pass | pass |
| formal-cuffs | 1 · intent | 1 · plan rejected | 1 · intent | 1 · intent |
| neck-layer | pass | 1 · plan rejected | pass | pass |
| wrist-decoration | 1 · tool_sequence, context, cards, intent | 1 · plan rejected | pass | pass |
| gym-luggage | 1 · intent | 1 · intent | 1 · intent | 1 · intent |
| ski-accessories | pass | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | pass |

[Replay observations](frozen-validation.jsonl)
