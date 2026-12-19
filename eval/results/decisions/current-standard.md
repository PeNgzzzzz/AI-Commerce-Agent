# Planner comparison with ltr-guarded retrieval

43 scripted dialogues · 107 planned turns · Qwen/Qwen3-0.6B · Darwin arm64 · Python 3.14.4

Completion requires every turn to pass the expected tool, state and card checks. Regression covers known failures. Challenge covers additional phrasings and task combinations. Transfer was written after those fixes and is a regression set once inspected. These authored scenarios do not estimate real-world conversion.

| Policy | Slice | Complete dialogues | Passed / attempted turns | Exact tool sequence | Extra questions | Missing or weaker bounds / checked |
|---|---|---:|---:|---:|---:|---:|
| local | all | 43/43 | 107/107 | 107/107 | 0 | 0/18 |
| local | regression | 13/13 | 31/31 | 31/31 | 0 | 0/5 |
| local | challenge | 16/16 | 40/40 | 40/40 | 0 | 0/5 |
| local | transfer | 14/14 | 36/36 | 36/36 | 0 | 0/8 |
| model | all | 9/43 | 55/89 | 55/89 | 0 | 0/7 |
| model | regression | 5/13 | 20/28 | 20/28 | 0 | 0/5 |
| model | challenge | 2/16 | 19/33 | 19/33 | 0 | 0/1 |
| model | transfer | 2/14 | 16/28 | 16/28 | 0 | 0/1 |
| hybrid | all | 43/43 | 107/107 | 107/107 | 0 | 0/18 |
| hybrid | regression | 13/13 | 31/31 | 31/31 | 0 | 0/5 |
| hybrid | challenge | 16/16 | 40/40 | 40/40 | 0 | 0/5 |
| hybrid | transfer | 14/14 | 36/36 | 36/36 | 0 | 0/8 |
| selective | all | 43/43 | 107/107 | 107/107 | 0 | 0/18 |
| selective | regression | 13/13 | 31/31 | 31/31 | 0 | 0/5 |
| selective | challenge | 16/16 | 40/40 | 40/40 | 0 | 0/5 |
| selective | transfer | 14/14 | 36/36 | 36/36 | 0 | 0/8 |

Model and hybrid use the same tool schema and validation. Model stops the dialogue at the first rejected plan. Hybrid recovers locally. Each policy gets fresh sessions. Uploads, read-only refusals and explicit consent decisions bypass model routing. Rejections count as failed turns.

Selective calls the model at most once for an unresolved product description. Explicit edits, choices and follow-up actions stay local. Only actual proposals enter tool-name accuracy. All model policies use state-dependent tool lists. The server validates candidate scope and filters.

| Policy | Model turns / attempted | Calls | After search | Local recoveries |
|---|---:|---:|---:|---:|
| local | 0/107 | 0 | 0 | 0 |
| model | 72/89 | 97 | 25 | 0 |
| hybrid | 89/107 | 115 | 26 | 40 |
| selective | 0/107 | 0 | 0 | 0 |

## Calls and latency

| Policy | Proposed tool names correct | Invalid outputs | Provider errors | Rejected turns | Fallback / model turns | Input / cached / output tokens | P50 / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| local | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 29.85 / 73.98 |
| model | 70/97 | 0 | 0 | 34 | 0/72 | 64580 / 0 / 1534 | 4497.24 / 8173.53 |
| hybrid | 82/115 | 0 | 0 | 0 | 40/89 | 79453 / 0 / 1808 | 3579.77 / 6752.65 |
| selective | — | 0 | 0 | 0 | — | 0 / 0 / 0 | 22.71 / 50.06 |

Proposal accuracy scores names before validation, including finish after search. A malformed or missing proposal is a miss. Invalid outputs count parsing failures. A well-formed call can still fail argument or action validation. Executed tools are scored separately. Price bounds are checked only on annotated responses. A missing limit or a wider permitted interval fails the bound check. Extra questions count turns with an unexpected clarification.

Nearest-rank latencies include FastAPI TestClient, planning, local retrieval and state updates for every attempted turn, including failures. They exclude loading the language model and network transport to the storefront. The first retrieval can include CLIP startup. Early termination changes the request mix.

- model used 7,346.0 tokens per completed dialogue, including failed work.
- hybrid used 1,889.8 tokens per completed dialogue, including failed work.
- Qwen used CPU float32, 4 threads, greedy decoding, thinking disabled and a 128-token output limit. Local inference incurred no API charges. Compute costs are excluded.
- Model revision `c1899de289a04d12100db370d81485cdf75e47ca`, Transformers 5.27.1, PyTorch 2.15.0.
- The template prefills the opening tool tag and JSON name key. Qwen generates the function name and all arguments.

## First failing turn by dialogue

| Scenario | local | model | hybrid | selective |
|---|---|---|---|---|
| decline-zh-1 | pass | pass | pass | pass |
| decline-zh-2 | pass | pass | pass | pass |
| decline-zh-3 | pass | pass | pass | pass |
| decline-en | pass | pass | pass | pass |
| confirm-or-ask | pass | pass | pass | pass |
| negated-article | pass | 2 · plan rejected | pass | pass |
| price-range | pass | 2 · plan rejected | pass | pass |
| price-range-zh | pass | 2 · plan rejected | pass | pass |
| price-priority | pass | 2 · plan rejected | pass | pass |
| rating-priority | pass | 2 · plan rejected | pass | pass |
| original-photo | pass | 2 · plan rejected | pass | pass |
| edit-upload | pass | 2 · plan rejected | pass | pass |
| ambiguous-reference | pass | 2 · plan rejected | pass | pass |
| correct-then-inspect | pass | 2 · plan rejected | pass | pass |
| reverse-decision | pass | 2 · plan rejected | pass | pass |
| category-shift | pass | 2 · plan rejected | pass | pass |
| contrast-zh | pass | 1 · plan rejected | pass | pass |
| deny-revise | pass | 2 · plan rejected | pass | pass |
| negative-price | pass | pass | pass | pass |
| catalog-paraphrase | pass | 1 · plan rejected | pass | pass |
| preference-scope | pass | 3 · plan rejected | pass | pass |
| new-reference | pass | 2 · plan rejected | pass | pass |
| repair-zh | pass | 2 · plan rejected | pass | pass |
| mixed-language | pass | 2 · plan rejected | pass | pass |
| do-not-buy | pass | pass | pass | pass |
| stock-and-budget | pass | 2 · plan rejected | pass | pass |
| photo-focus-zh | pass | 3 · plan rejected | pass | pass |
| photo-without-upload | pass | 2 · plan rejected | pass | pass |
| photo-product-switch | pass | 2 · plan rejected | pass | pass |
| denim-in-stock | pass | 2 · plan rejected | pass | pass |
| zh-budget-on-hold | pass | 1 · plan rejected | pass | pass |
| next-page-focus | pass | 2 · plan rejected | pass | pass |
| cash-and-cards | pass | 1 · plan rejected | pass | pass |
| zh-last-item | pass | 1 · plan rejected | pass | pass |
| middle-belt | pass | pass | pass | pass |
| reuse-budget | pass | 2 · plan rejected | pass | pass |
| keep-color-revise-budget | pass | 3 · plan rejected | pass | pass |
| rating-tiebreak | pass | 2 · plan rejected | pass | pass |
| exclude-two | pass | 1 · plan rejected | pass | pass |
| bilingual-decision | pass | 3 · plan rejected | pass | pass |
| back-to-card | pass | pass | pass | pass |
| uploaded-vs-selection | pass | 3 · plan rejected | pass | pass |
| zh-photo-refine | pass | 2 · plan rejected | pass | pass |

[Replay observations](current-standard.jsonl)
