# Planner comparison with ltr-guarded retrieval

12 scripted dialogues · 32 planned turns · Qwen/Qwen3-0.6B · Darwin arm64 · Python 3.14.4

Completion requires every turn to pass the expected tool, state and card checks. The audit uses separate prompts written after the planner repairs. The code was frozen for this run. These authored scenarios do not estimate real-world conversion.

| Policy | Slice | Complete dialogues | Passed / attempted turns | Exact tool sequence | Extra questions | Missing or weaker bounds / checked |
|---|---|---:|---:|---:|---:|---:|
| local | audit | 9/12 | 27/32 | 31/32 | 0 | 0/6 |
| model | audit | 0/12 | 2/15 | 2/15 | 0 | — |
| hybrid | audit | 7/12 | 25/32 | 30/32 | 0 | 0/6 |

Model and hybrid use the same tool schema and validation. Model stops the dialogue at the first rejected plan. Hybrid recovers locally. Each policy gets fresh sessions. Uploads, read-only refusals and explicit consent decisions bypass model routing. Rejections count as failed turns.

## Calls and latency

| Policy | Proposed tool names correct | Invalid outputs | Provider errors | Rejected turns | Fallback / model turns | Input / cached / output tokens | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| local | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 22.32 / 65.22 |
| model | 6/19 | 0 | 0 | 12 | 0/13 | 23629 / 0 / 385 | 5597.16 / 6770.75 |
| hybrid | 12/34 | 1 | 0 | 0 | 22/28 | 46426 / 0 / 721 | 3640.49 / 6607.51 |

Proposal accuracy scores names before validation, including finish after search. A malformed or missing proposal is a miss. Invalid outputs count parsing failures. A well-formed call can still fail argument or action validation. Executed tools are scored separately. Price bounds are checked only on annotated responses. A missing limit or a wider permitted interval fails the bound check. Extra questions count turns with an unexpected clarification.

Nearest-rank latencies include FastAPI TestClient, planning, local retrieval and state updates for every attempted turn, including failures. They exclude loading the language model and network transport to the storefront. The first retrieval can include CLIP startup. Early termination changes the request mix.

- hybrid used 6,735.3 tokens per completed dialogue, including failed work.
- Qwen used CPU float32, 4 threads, greedy decoding, thinking disabled and a 128-token output limit. Local inference incurred no API charges. Compute costs are excluded.
- Model revision `c1899de289a04d12100db370d81485cdf75e47ca`, Transformers 5.27.1, PyTorch 2.15.0.
- The template prefills the opening tool tag and JSON name key. Qwen generates the function name and all arguments.

## First failing turn by dialogue

| Scenario | local | model | hybrid |
|---|---|---|---|
| commuter-price | pass | 1 · plan rejected | pass |
| lower-than-first | pass | 1 · plan rejected | pass |
| first-or-last | 2 · context | 1 · plan rejected | 2 · context |
| refuse-then-recolor | pass | 1 · plan rejected | pass |
| cart-keeps-page | pass | 1 · plan rejected | pass |
| price-of-two | 3 · tool_sequence, decision, context | 1 · plan rejected | 3 · tool_sequence, decision, context |
| weekend-bag | 1 · context | 1 · plan rejected | 1 · context |
| sun-protection | pass | 1 · plan rejected | 1 · intent |
| repair-eight | pass | 1 · plan rejected | pass |
| same-limit-new-category | pass | 1 · plan rejected | pass |
| sport-cap-photo | pass | 2 · plan rejected | pass |
| jeans-card-anchor | pass | 2 · tool_sequence | 2 · tool_sequence |

[Replay observations](planner-audit.jsonl)
