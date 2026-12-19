# Planner comparison with ltr-guarded retrieval

12 scripted dialogues · 32 planned turns · Qwen/Qwen3-0.6B · Darwin arm64 · Python 3.14.4

Completion requires every turn to pass the expected tool, state and card checks. These former audit cases informed the planner changes and now serve as regression tests. These authored scenarios do not estimate real-world conversion.

| Policy | Slice | Complete dialogues | Passed / attempted turns | Exact tool sequence | Extra questions | Missing or weaker bounds / checked |
|---|---|---:|---:|---:|---:|---:|
| local | audit | 12/12 | 32/32 | 32/32 | 0 | 0/6 |
| model | audit | 1/12 | 11/22 | 11/22 | 0 | 0/2 |
| hybrid | audit | 12/12 | 32/32 | 32/32 | 0 | 0/6 |
| selective | audit | 12/12 | 32/32 | 32/32 | 0 | 0/6 |

Model and hybrid use the same tool schema and validation. Model stops the dialogue at the first rejected plan. Hybrid recovers locally. Each policy gets fresh sessions. Uploads, read-only refusals and explicit consent decisions bypass model routing. Rejections count as failed turns.

Selective calls the model at most once for an unresolved product description. Explicit edits, choices and follow-up actions stay local. Only actual proposals enter tool-name accuracy. All model policies use state-dependent tool lists. The server validates candidate scope and filters.

| Policy | Model turns / attempted | Calls | After search | Local recoveries |
|---|---:|---:|---:|---:|
| local | 0/32 | 0 | 0 | 0 |
| model | 19/22 | 26 | 7 | 0 |
| hybrid | 28/32 | 35 | 7 | 13 |
| selective | 0/32 | 0 | 0 | 0 |

## Calls and latency

| Policy | Proposed tool names correct | Invalid outputs | Provider errors | Rejected turns | Fallback / model turns | Input / cached / output tokens | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| local | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 36.02 / 125.53 |
| model | 19/26 | 0 | 0 | 11 | 0/19 | 17234 / 0 / 385 | 4547.97 / 7761.05 |
| hybrid | 26/35 | 0 | 0 | 0 | 13/28 | 24078 / 0 / 524 | 3907.08 / 7025.98 |
| selective | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 31.10 / 79.69 |

Proposal accuracy scores names before validation, including finish after search. A malformed or missing proposal is a miss. Invalid outputs count parsing failures. A well-formed call can still fail argument or action validation. Executed tools are scored separately. Price bounds are checked only on annotated responses. A missing limit or a wider permitted interval fails the bound check. Extra questions count turns with an unexpected clarification.

Nearest-rank latencies include FastAPI TestClient, planning, local retrieval and state updates for every attempted turn, including failures. They exclude loading the language model and network transport to the storefront. The first retrieval can include CLIP startup. Early termination changes the request mix.

- model used 17,619.0 tokens per completed dialogue, including failed work.
- hybrid used 2,050.2 tokens per completed dialogue, including failed work.
- Qwen used CPU float32, 4 threads, greedy decoding, thinking disabled and a 128-token output limit. Local inference incurred no API charges. Compute costs are excluded.
- Model revision `c1899de289a04d12100db370d81485cdf75e47ca`, Transformers 5.27.1, PyTorch 2.15.0.
- The template prefills the opening tool tag and JSON name key. Qwen generates the function name and all arguments.

## First failing turn by dialogue

| Scenario | local | model | hybrid | selective |
|---|---|---|---|---|
| commuter-price | pass | 2 · plan rejected | pass | pass |
| lower-than-first | pass | pass | pass | pass |
| first-or-last | pass | 2 · plan rejected | pass | pass |
| refuse-then-recolor | pass | 3 · plan rejected | pass | pass |
| cart-keeps-page | pass | 1 · plan rejected | pass | pass |
| price-of-two | pass | 1 · plan rejected | pass | pass |
| weekend-bag | pass | 2 · plan rejected | pass | pass |
| sun-protection | pass | 1 · plan rejected | pass | pass |
| repair-eight | pass | 1 · plan rejected | pass | pass |
| same-limit-new-category | pass | 2 · plan rejected | pass | pass |
| sport-cap-photo | pass | 2 · plan rejected | pass | pass |
| jeans-card-anchor | pass | 3 · plan rejected | pass | pass |

[Replay observations](current-audit.jsonl)
