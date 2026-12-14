# Retrieval benchmark

Suite `unseen.jsonl` · test · 42 selected queries · 1200 products · Darwin arm64 · Python 3.14.4

Text model `openai/clip-vit-base-patch32` · Image model `openai/clip-vit-base-patch32` · Vector engine `numpy` · Candidate pool 50 · Warmup on

| Mode | Strategy | Ranked | Hit@3 | MRR@20 | Recall@20 | nDCG@5 | Constraints@3 | Exact@1 | Empty | P50 ms | P95 ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| image | image | 21 | 0.8095 | 0.6827 | 0.4324 | 0.4273 | — | — | — | 28.5770 | 30.3890 |
| image | hybrid | 21 | 0.8095 | 0.6827 | 0.4324 | 0.4273 | — | — | — | 28.4810 | 29.0960 |
| image | filtered | 21 | 0.8095 | 0.6827 | 0.4324 | 0.4273 | — | — | — | 28.4970 | 29.6410 |
| image | rules | 21 | 0.8095 | 0.6827 | 0.4324 | 0.4273 | — | — | — | 29.0430 | 29.3580 |
| multimodal | image | 21 | 0.1429 | 0.1692 | 0.4413 | 0.1119 | 0.0000 | — | — | 28.5590 | 30.3150 |
| multimodal | hybrid | 21 | 0.1429 | 0.1702 | 0.5032 | 0.1096 | 0.0000 | — | — | 44.9860 | 45.3250 |
| multimodal | filtered | 21 | 0.2857 | 0.2641 | 0.5349 | 0.1656 | 0.0000 | — | — | 44.7060 | 45.6120 |
| multimodal | rules | 21 | 0.6667 | 0.6497 | 0.7381 | 0.6357 | 0.5238 | — | — | 44.9650 | 45.9270 |

## Paired nDCG@5 changes

| Transition | Mode | Queries | Wins / ties / losses | Mean change | 95% bootstrap interval |
|---|---|---:|---:|---:|---:|
| hybrid → filtered | image | 21 | 0 / 21 / 0 | +0.0000 | [0.0000, 0.0000] |
| hybrid → filtered | multimodal | 21 | 5 / 16 / 0 | +0.0560 | [0.0026, 0.1430] |
| filtered → rules | image | 21 | 0 / 21 / 0 | +0.0000 | [0.0000, 0.0000] |
| filtered → rules | multimodal | 21 | 14 / 7 / 0 | +0.4701 | [0.2890, 0.6532] |
| hybrid → rules | image | 21 | 0 / 21 / 0 | +0.0000 | [0.0000, 0.0000] |
| hybrid → rules | multimodal | 21 | 14 / 7 / 0 | +0.5261 | [0.3419, 0.7007] |

## Rules by task

| Task | Cases | Hit@3 | Recall@K | nDCG@5 | Constraints@3 | Hard negative@3 ↓ |
|---|---:|---:|---:|---:|---:|---:|
| unseen-color | 21 | 0.6667 | 0.7381 | 0.6357 | 0.5238 | 0.0000 |
| unseen-similar | 21 | 0.8095 | 0.4324 | 0.4273 | — | — |

## Candidate coverage and ranking errors for rules

| Mode | Ranked | Pool hit | Pool recall | Ideal pool nDCG@5 | Actual nDCG@5 | No positive in pool | Positive outside top 3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| image | 21 | 1.0000 | 0.6775 | 0.9789 | 0.4273 | 0 | 4 |
| multimodal | 21 | 0.9048 | 0.9048 | 0.9048 | 0.6357 | 2 | 5 |

The pool is captured after filtering and before reranking. The last two columns partition Hit@3 misses. The ideal ordering uses labels only for diagnosis.

Ranked counts exclude exact identification and no-match diagnostics. Only compare rows within the same mode. Timings measure retrieval, including query encoding, on this machine. See [methodology](../../docs/results.md).

- Versions · numpy 2.5.5, Pillow 13.0.0, faiss-cpu 1.16.1, transformers 5.27.1, torch 2.15.0, openai 3.68.0
- Catalog SHA-256 `6869f5b5d46823a3db858c42bf26e2f13867b9bc7d1e07d950ec8e524d28af82`
- Suite SHA-256 `6707f9ac5c4a3368115ae24a5caf2a2abd1f161f20eef8b159ea23b4e22f6632`
- Python source SHA-256 `c8cecc0c60be27424f1b3d8d057427c1b71f1294284ee55c0a1f833eea73fc47`
