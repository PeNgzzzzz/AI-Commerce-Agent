# Retrieval benchmark

Suite `catalog-v1` · test · 193 selected queries · 1200 products · Darwin arm64 · Python 3.14.4

Text model `openai/clip-vit-base-patch32` · Image model `openai/clip-vit-base-patch32` · Vector engine `numpy` · Candidate pool 50 · Warmup on

| Mode | Strategy | Ranked | Hit@3 | MRR@20 | Recall@20 | nDCG@5 | Constraints@3 | Exact@1 | Empty | P50 ms | P95 ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| text | keyword | 100 | 0.7300 | 0.6739 | 0.8726 | 0.5910 | 0.3333 | — | 0.0000 | 0.1910 | 3.9990 |
| text | bm25 | 100 | 0.6400 | 0.5851 | 0.9332 | 0.5194 | 0.2267 | — | 0.0000 | 0.1800 | 4.2390 |
| text | bm25-rules | 100 | 0.9600 | 0.9600 | 0.9508 | 0.9499 | 1.0000 | — | 1.0000 | 0.2400 | 1.0620 |
| text | dense | 100 | 0.5800 | 0.4734 | 0.4993 | 0.3233 | 0.1067 | — | 0.0000 | 15.6450 | 16.3920 |
| text | cross | 100 | 0.5800 | 0.4989 | 0.4961 | 0.3141 | 0.0267 | — | 0.0000 | 15.7010 | 16.2290 |
| text | hybrid | 100 | 0.7500 | 0.6004 | 0.8501 | 0.5043 | 0.1333 | — | 0.0000 | 16.4690 | 20.6110 |
| text | filtered | 100 | 0.9900 | 0.9858 | 0.9564 | 0.9576 | 1.0000 | — | 1.0000 | 16.5000 | 18.7010 |
| text | rules | 100 | 0.9800 | 0.9758 | 0.9557 | 0.9542 | 1.0000 | — | 1.0000 | 16.5080 | 19.5240 |
| image | image | 21 | 0.8571 | 0.7917 | 0.4506 | 0.4804 | — | 1.0000 | — | 28.5790 | 31.3050 |
| image | hybrid | 21 | 0.8571 | 0.7917 | 0.4506 | 0.4804 | — | 1.0000 | — | 28.6690 | 28.8820 |
| image | filtered | 21 | 0.8571 | 0.7917 | 0.4506 | 0.4804 | — | 1.0000 | — | 28.9170 | 31.6110 |
| image | rules | 21 | 0.8571 | 0.7917 | 0.4506 | 0.4804 | — | 1.0000 | — | 29.2980 | 32.7940 |
| multimodal | keyword | 42 | 0.0952 | 0.0873 | 0.1396 | 0.0701 | 0.0476 | — | — | 0.0280 | 3.7700 |
| multimodal | bm25 | 42 | 0.1429 | 0.0846 | 0.1622 | 0.0740 | 0.0238 | — | — | 0.0290 | 4.0720 |
| multimodal | bm25-rules | 42 | 0.1429 | 0.0886 | 0.1681 | 0.0791 | 0.0238 | — | — | 0.0470 | 2.4330 |
| multimodal | dense | 42 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | — | — | 15.7660 | 16.1590 |
| multimodal | image | 42 | 0.6190 | 0.4949 | 0.4914 | 0.2723 | 0.0476 | — | — | 28.5340 | 31.3970 |
| multimodal | hybrid | 42 | 0.5476 | 0.4520 | 0.4972 | 0.2177 | 0.0000 | — | — | 44.8000 | 48.2080 |
| multimodal | filtered | 42 | 0.8095 | 0.6643 | 0.6817 | 0.4605 | 0.2143 | — | — | 45.4130 | 49.1970 |
| multimodal | rules | 42 | 0.8571 | 0.7757 | 0.7108 | 0.6341 | 0.4524 | — | — | 45.1740 | 50.7550 |

## Paired nDCG@5 changes

| Transition | Mode | Queries | Wins / ties / losses | Mean change | 95% bootstrap interval |
|---|---|---:|---:|---:|---:|
| bm25 → bm25-rules | multimodal | 42 | 1 / 41 / 0 | +0.0051 | [0.0000, 0.0153] |
| bm25 → bm25-rules | text | 100 | 60 / 40 / 0 | +0.4304 | [0.3780, 0.4804] |
| hybrid → filtered | image | 21 | 0 / 21 / 0 | +0.0000 | [0.0000, 0.0000] |
| hybrid → filtered | multimodal | 42 | 31 / 11 / 0 | +0.2427 | [0.1698, 0.3144] |
| hybrid → filtered | text | 100 | 78 / 22 / 0 | +0.4533 | [0.4029, 0.5016] |
| filtered → rules | image | 21 | 0 / 21 / 0 | +0.0000 | [0.0000, 0.0000] |
| filtered → rules | multimodal | 42 | 22 / 20 / 0 | +0.1736 | [0.1076, 0.2510] |
| filtered → rules | text | 100 | 0 / 99 / 1 | -0.0034 | [-0.0102, 0.0000] |
| hybrid → rules | image | 21 | 0 / 21 / 0 | +0.0000 | [0.0000, 0.0000] |
| hybrid → rules | multimodal | 42 | 36 / 6 / 0 | +0.4163 | [0.3110, 0.5177] |
| hybrid → rules | text | 100 | 78 / 21 / 1 | +0.4499 | [0.3966, 0.4988] |

## Rules by task

| Task | Cases | Hit@3 | Recall@K | nDCG@5 | Constraints@3 | Hard negative@3 ↓ |
|---|---:|---:|---:|---:|---:|---:|
| budget | 21 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| change-budget | 21 | 0.9048 | 0.6698 | 0.6824 | 0.6190 | 0.0000 |
| change-color | 21 | 0.8095 | 0.7519 | 0.5857 | 0.2857 | 0.0000 |
| color | 21 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| exclude | 21 | 1.0000 | 0.9560 | 0.9685 | 1.0000 | 0.0000 |
| paraphrase | 4 | 0.5000 | 0.1241 | 0.2061 | — | — |
| similar | 21 | 0.8571 | 0.4506 | 0.4804 | — | — |
| stock | 12 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| style | 21 | 1.0000 | 1.0000 | 0.9647 | — | — |

## Candidate coverage and ranking errors for rules

| Mode | Ranked | Pool hit | Pool recall | Ideal pool nDCG@5 | Actual nDCG@5 | No positive in pool | Positive outside top 3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| image | 21 | 1.0000 | 0.6470 | 0.9386 | 0.4804 | 0 | 3 |
| multimodal | 42 | 0.9286 | 0.7446 | 0.8414 | 0.6341 | 3 | 3 |
| text | 100 | 1.0000 | 0.9695 | 0.9823 | 0.9542 | 0 | 2 |

The pool is captured after filtering and before reranking. The last two columns partition Hit@3 misses. The ideal ordering uses labels only for diagnosis.

Ranked counts exclude exact identification and no-match diagnostics. Only compare rows within the same mode. Timings measure retrieval, including query encoding, on this machine. See [methodology](../../docs/results.md).

- Versions · numpy 2.5.5, Pillow 13.0.0, faiss-cpu 1.16.1, transformers 5.27.1, torch 2.15.0, openai 3.68.0
- Catalog SHA-256 `6869f5b5d46823a3db858c42bf26e2f13867b9bc7d1e07d950ec8e524d28af82`
- Suite SHA-256 `bb42009e79254d6fd6eecf9bb0fe83b4e245f6c5a743689cfa7c1c9479722034`
- Python source SHA-256 `c8cecc0c60be27424f1b3d8d057427c1b71f1294284ee55c0a1f833eea73fc47`
