# Shopping decisions across planner versions

Each score links to the report and recorded tool names. A dialogue passes only when every turn passes. The initial runs use the original planner at `248a7b3`. The 20 validation dialogues were written after the first revision was frozen. Their first results are preserved separately. All current runs are regression measurements.

| Dialogue set | Initial local | Initial hybrid | Current local | Model without recovery | Current hybrid | Selective |
|---|---:|---:|---:|---:|---:|---:|
| standard | [43/43](initial-standard.md) | [41/43](initial-standard.md) | [43/43](current-standard.md) | [9/43](current-standard.md) | [43/43](current-standard.md) | [43/43](current-standard.md) |
| audit | [10/12](initial-audit.md) | [8/12](initial-audit.md) | [12/12](current-audit.md) | [1/12](current-audit.md) | [12/12](current-audit.md) | [12/12](current-audit.md) |
| decisions | [7/30](initial-decisions.md) | [4/30](initial-decisions.md) | [28/30](current-decisions.md) | [7/30](current-decisions.md) | [28/30](current-decisions.md) | [30/30](current-decisions.md) |
| validation | [4/20](initial-validation.md) | — | [19/20](current-validation.md) | [4/20](current-validation.md) | [17/20](current-validation.md) | [20/20](current-validation.md) |
| **All dialogues** | 64/105 | — | 102/105 | 21/105 | 100/105 | 105/105 |

On the first validation run, local completed [13/20](frozen-validation.md) and selective completed [14/20](frozen-validation.md). The original code was measured only in local mode on this set. Its hybrid total is omitted.

## Model use on the current code

| Dialogue set | User turns | Hybrid calls | Hybrid recoveries | Selective calls | Selective recoveries | Selective gains / losses vs local |
|---|---:|---:|---:|---:|---:|---:|
| standard | 107 | 115 | 40/89 | 0 | — | +0 / −0 |
| audit | 32 | 35 | 13/28 | 0 | — | +0 / −0 |
| decisions | 60 | 69 | 27/51 | 2 | 0/2 | +2 / −0 |
| validation | 46 | 56 | 15/41 | 1 | 0/1 | +1 / −0 |

Across 245 turns, hybrid made 275 calls and selective made 3.
Selective resolved these additional dialogues over local planning — glare-zh, hands-free-time, wrist-decoration.

Recoveries use model-routed turns as the denominator. Calls include post-search proposals. Gains and losses compare the same dialogue IDs. A skipped call earns no proposal credit. Timings include local computation on a shared machine. Use call counts to compare routing.

## Budget ceilings

Each run exercises 20 English and Chinese phrasings at $70, $74 and $80. These prices cover an empty result, two exact matches at the ceiling and a full page. The last column counts requests with at least one item above the cap.

| Responses | Passed | Reversed | Missing | Over budget |
|---|---:|---:|---:|---:|
| [initial](initial-prices.jsonl) | 27/60 | 24/60 | 9/60 | 33/60 |
| [current](current-prices.jsonl) | 60/60 | 0/60 | 0/60 | 0/60 |

## Category interpretation

All 24 indirect descriptions in the existing [search benchmark](../../benchmark.jsonl) are included. These are separate from the multi-turn scripts. The first selective run prompted the candidate check. A full relevant page needs three distinct relevant IDs.

| Policy | Hit@3 | Full relevant page | Model calls |
|---|---:|---:|---:|
| [Local](before-check-paraphrases.jsonl) | 22/24 | 18/24 | 0 |
| [Selective before candidate check](before-check-paraphrases.jsonl) | 18/24 | 17/24 | 18 |
| [Current selective](current-paraphrases.jsonl) | 22/24 | 21/24 | 3 |

- Selective before candidate check missed backpacks, bath robe, earrings, flip flops, laptop bag, ring.
- Current selective missed bath robe, earrings.

The scenarios use simulated prices, stock and ratings. They measure scripted behavior on this catalog. See the [method and limitations](../../../docs/planner-evaluation.md).
