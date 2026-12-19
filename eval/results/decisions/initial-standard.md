# Planner comparison with ltr-guarded retrieval

43 scripted dialogues · 107 planned turns · Qwen/Qwen3-0.6B · Darwin arm64 · Python 3.14.4

Completion requires every turn to pass the expected tool, state and card checks. Regression covers known failures. Challenge covers additional phrasings and task combinations. Transfer was written after those fixes and is a regression set once inspected. These authored scenarios do not estimate real-world conversion.

| Policy | Slice | Complete dialogues | Passed / attempted turns | Exact tool sequence | Extra questions | Missing or weaker bounds / checked |
|---|---|---:|---:|---:|---:|---:|
| local | all | 43/43 | 107/107 | 107/107 | 0 | 0/18 |
| local | regression | 13/13 | 31/31 | 31/31 | 0 | 0/5 |
| local | challenge | 16/16 | 40/40 | 40/40 | 0 | 0/5 |
| local | transfer | 14/14 | 36/36 | 36/36 | 0 | 0/8 |
| model | all | 5/43 | 28/68 | 28/68 | 0 | 0/8 |
| model | regression | 4/13 | 16/25 | 16/25 | 0 | 0/5 |
| model | challenge | 1/16 | 6/22 | 6/22 | 0 | 0/1 |
| model | transfer | 0/14 | 6/21 | 6/21 | 0 | 0/2 |
| hybrid | all | 41/43 | 103/107 | 103/107 | 2 | 0/18 |
| hybrid | regression | 13/13 | 31/31 | 31/31 | 0 | 0/5 |
| hybrid | challenge | 15/16 | 38/40 | 38/40 | 1 | 0/5 |
| hybrid | transfer | 13/14 | 34/36 | 34/36 | 1 | 0/8 |

Model and hybrid use the same tool schema and validation. Model stops the dialogue at the first rejected plan. Hybrid recovers locally. Each policy gets fresh sessions. Uploads, read-only refusals and explicit consent decisions bypass model routing. Rejections count as failed turns.

## Calls and latency

| Policy | Proposed tool names correct | Invalid outputs | Provider errors | Rejected turns | Fallback / model turns | Input / cached / output tokens | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| local | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 21.05 / 38.14 |
| model | 39/78 | 0 | 0 | 38 | 0/52 | 95218 / 0 / 1461 | 3963.29 / 6819.33 |
| hybrid | 47/115 | 0 | 0 | 0 | 68/89 | 151275 / 0 / 2198 | 3851.28 / 7093.51 |

Proposal accuracy scores names before validation, including finish after search. A malformed or missing proposal is a miss. Invalid outputs count parsing failures. A well-formed call can still fail argument or action validation. Executed tools are scored separately. Price bounds are checked only on annotated responses. A missing limit or a wider permitted interval fails the bound check. Extra questions count turns with an unexpected clarification.

Nearest-rank latencies include FastAPI TestClient, planning, local retrieval and state updates for every attempted turn, including failures. They exclude loading the language model and network transport to the storefront. The first retrieval can include CLIP startup. Early termination changes the request mix.

- model used 19,335.8 tokens per completed dialogue, including failed work.
- hybrid used 3,743.2 tokens per completed dialogue, including failed work.
- Qwen used CPU float32, 4 threads, greedy decoding, thinking disabled and a 128-token output limit. Local inference incurred no API charges. Compute costs are excluded.
- Model revision `c1899de289a04d12100db370d81485cdf75e47ca`, Transformers 5.27.1, PyTorch 2.15.0.
- The template prefills the opening tool tag and JSON name key. Qwen generates the function name and all arguments.

## First failing turn by dialogue

| Scenario | local | model | hybrid |
|---|---|---|---|
| decline-zh-1 | pass | pass | pass |
| decline-zh-2 | pass | pass | pass |
| decline-zh-3 | pass | pass | pass |
| decline-en | pass | 3 · plan rejected | pass |
| confirm-or-ask | pass | pass | pass |
| negated-article | pass | 1 · plan rejected | pass |
| price-range | pass | 1 · plan rejected | pass |
| price-range-zh | pass | 1 · plan rejected | pass |
| price-priority | pass | 2 · plan rejected | pass |
| rating-priority | pass | 2 · plan rejected | pass |
| original-photo | pass | 2 · plan rejected | pass |
| edit-upload | pass | 2 · plan rejected | pass |
| ambiguous-reference | pass | 2 · plan rejected | pass |
| correct-then-inspect | pass | 1 · plan rejected | pass |
| reverse-decision | pass | 1 · plan rejected | pass |
| category-shift | pass | 1 · plan rejected | pass |
| contrast-zh | pass | 1 · plan rejected | pass |
| deny-revise | pass | 2 · plan rejected | pass |
| negative-price | pass | pass | pass |
| catalog-paraphrase | pass | 1 · tool_sequence, cards, intent | 1 · tool_sequence, cards, intent |
| preference-scope | pass | 1 · plan rejected | pass |
| new-reference | pass | 2 · plan rejected | pass |
| repair-zh | pass | 1 · plan rejected | pass |
| mixed-language | pass | 1 · plan rejected | pass |
| do-not-buy | pass | 1 · plan rejected | pass |
| stock-and-budget | pass | 1 · plan rejected | pass |
| photo-focus-zh | pass | 2 · plan rejected | pass |
| photo-without-upload | pass | 1 · plan rejected | pass |
| photo-product-switch | pass | 2 · plan rejected | pass |
| denim-in-stock | pass | 1 · plan rejected | pass |
| zh-budget-on-hold | pass | 3 · plan rejected | pass |
| next-page-focus | pass | 1 · plan rejected | pass |
| cash-and-cards | pass | 1 · tool_sequence, cards, intent | 1 · tool_sequence, cards, intent |
| zh-last-item | pass | 1 · plan rejected | pass |
| middle-belt | pass | 1 · plan rejected | pass |
| reuse-budget | pass | 1 · plan rejected | pass |
| keep-color-revise-budget | pass | 3 · plan rejected | pass |
| rating-tiebreak | pass | 1 · plan rejected | pass |
| exclude-two | pass | 1 · plan rejected | pass |
| bilingual-decision | pass | 1 · plan rejected | pass |
| back-to-card | pass | 1 · plan rejected | pass |
| uploaded-vs-selection | pass | 2 · plan rejected | pass |
| zh-photo-refine | pass | 2 · plan rejected | pass |

[Replay observations](initial-standard.jsonl)
