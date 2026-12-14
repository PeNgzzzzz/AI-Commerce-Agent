# Retrieval benchmark

Suite `unseen.jsonl` · dev · 106 selected queries · 1200 products · Darwin arm64 · Python 3.14.4

Text model `openai/clip-vit-base-patch32` · Image model `openai/clip-vit-base-patch32` · Vector engine `numpy` · Candidate pool 50 · Warmup on

| Mode | Strategy | Ranked | Hit@3 | MRR@20 | Recall@20 | nDCG@5 | Constraints@3 | Exact@1 | Empty | P50 ms | P95 ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| image | image | 53 | 0.8113 | 0.7428 | 0.4890 | 0.4948 | — | — | — | 28.6020 | 29.1220 |
| image | hybrid | 53 | 0.8113 | 0.7428 | 0.4890 | 0.4948 | — | — | — | 28.6810 | 32.6770 |
| image | filtered | 53 | 0.8113 | 0.7428 | 0.4890 | 0.4948 | — | — | — | 28.6210 | 30.2910 |
| image | rules | 53 | 0.8113 | 0.7428 | 0.4890 | 0.4948 | — | — | — | 29.1050 | 30.0140 |
| multimodal | image | 53 | 0.0377 | 0.0854 | 0.4292 | 0.0495 | 0.0000 | — | — | 28.6040 | 29.2570 |
| multimodal | hybrid | 53 | 0.0566 | 0.1371 | 0.6774 | 0.1095 | 0.0000 | — | — | 44.9720 | 50.7210 |
| multimodal | filtered | 53 | 0.3396 | 0.3189 | 0.7214 | 0.2671 | 0.0000 | — | — | 44.7230 | 47.7640 |
| multimodal | rules | 53 | 0.6792 | 0.6396 | 0.7987 | 0.6202 | 0.4151 | — | — | 45.2370 | 45.9990 |

## Paired nDCG@5 changes

| Transition | Mode | Queries | Wins / ties / losses | Mean change | 95% bootstrap interval |
|---|---|---:|---:|---:|---:|
| hybrid → filtered | image | 53 | 0 / 53 / 0 | +0.0000 | [0.0000, 0.0000] |
| hybrid → filtered | multimodal | 53 | 22 / 31 / 0 | +0.1576 | [0.0962, 0.2253] |
| filtered → rules | image | 53 | 0 / 53 / 0 | +0.0000 | [0.0000, 0.0000] |
| filtered → rules | multimodal | 53 | 31 / 22 / 0 | +0.3531 | [0.2490, 0.4594] |
| hybrid → rules | image | 53 | 0 / 53 / 0 | +0.0000 | [0.0000, 0.0000] |
| hybrid → rules | multimodal | 53 | 38 / 15 / 0 | +0.5107 | [0.4073, 0.6174] |

## Rules by task

| Task | Cases | Hit@3 | Recall@K | nDCG@5 | Constraints@3 | Hard negative@3 ↓ |
|---|---:|---:|---:|---:|---:|---:|
| unseen-color | 53 | 0.6792 | 0.7987 | 0.6202 | 0.4151 | 0.0000 |
| unseen-similar | 53 | 0.8113 | 0.4890 | 0.4948 | — | — |

## Candidate coverage and ranking errors for rules

| Mode | Ranked | Pool hit | Pool recall | Ideal pool nDCG@5 | Actual nDCG@5 | No positive in pool | Positive outside top 3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| image | 53 | 1.0000 | 0.6732 | 0.9494 | 0.4948 | 0 | 10 |
| multimodal | 53 | 0.9057 | 0.8742 | 0.8851 | 0.6202 | 5 | 12 |

The pool is captured after filtering and before reranking. The last two columns partition Hit@3 misses. The ideal ordering uses labels only for diagnosis.

Ranked counts exclude exact identification and no-match diagnostics. Only compare rows within the same mode. Timings measure retrieval, including query encoding, on this machine. See [methodology](../../docs/results.md).

- Versions · numpy 2.5.5, Pillow 13.0.0, faiss-cpu 1.16.1, transformers 5.27.1, torch 2.15.0, openai 3.68.0
- Catalog SHA-256 `6869f5b5d46823a3db858c42bf26e2f13867b9bc7d1e07d950ec8e524d28af82`
- Suite SHA-256 `6707f9ac5c4a3368115ae24a5caf2a2abd1f161f20eef8b159ea23b4e22f6632`
- Python source SHA-256 `c8cecc0c60be27424f1b3d8d057427c1b71f1294284ee55c0a1f833eea73fc47`
