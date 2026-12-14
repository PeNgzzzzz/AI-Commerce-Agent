# Retrieval benchmark

Suite `catalog-v1` · dev · 504 selected queries · 1200 products · Darwin arm64 · Python 3.14.4

Text model `openai/clip-vit-base-patch32` · Image model `openai/clip-vit-base-patch32` · Vector engine `numpy` · Candidate pool 50 · Warmup on

| Mode | Strategy | Ranked | Hit@3 | MRR@20 | Recall@20 | nDCG@5 | Constraints@3 | Exact@1 | Empty | P50 ms | P95 ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| text | keyword | 269 | 0.6840 | 0.6506 | 0.8161 | 0.5597 | 0.3265 | — | 0.0000 | 0.3220 | 3.4130 |
| text | bm25 | 269 | 0.5688 | 0.5797 | 0.9070 | 0.4926 | 0.2602 | — | 0.0000 | 0.3290 | 3.5450 |
| text | bm25-rules | 269 | 0.9405 | 0.9408 | 0.9417 | 0.9280 | 1.0000 | — | 1.0000 | 0.2690 | 1.0270 |
| text | dense | 269 | 0.5204 | 0.4352 | 0.4060 | 0.2861 | 0.0867 | — | 0.0000 | 15.6500 | 16.2250 |
| text | cross | 269 | 0.6654 | 0.5474 | 0.5007 | 0.3605 | 0.0561 | — | 0.0000 | 15.6280 | 16.1730 |
| text | hybrid | 269 | 0.7546 | 0.6436 | 0.8109 | 0.5128 | 0.1276 | — | 0.0000 | 16.7470 | 20.3660 |
| text | filtered | 269 | 0.9888 | 0.9912 | 0.9646 | 0.9611 | 1.0000 | — | 1.0000 | 16.3740 | 18.4220 |
| text | rules | 269 | 0.9851 | 0.9871 | 0.9618 | 0.9586 | 1.0000 | — | 1.0000 | 16.5030 | 18.5770 |
| image | image | 53 | 0.8679 | 0.8198 | 0.5046 | 0.5259 | — | 1.0000 | — | 28.6370 | 29.0210 |
| image | hybrid | 53 | 0.8679 | 0.8198 | 0.5046 | 0.5259 | — | 1.0000 | — | 28.7010 | 32.5180 |
| image | filtered | 53 | 0.8679 | 0.8198 | 0.5046 | 0.5259 | — | 1.0000 | — | 28.7560 | 32.3200 |
| image | rules | 53 | 0.8679 | 0.8198 | 0.5046 | 0.5259 | — | 1.0000 | — | 29.2770 | 33.0920 |
| multimodal | keyword | 113 | 0.0796 | 0.0796 | 0.1224 | 0.0515 | 0.0270 | — | — | 0.1340 | 3.3490 |
| multimodal | bm25 | 113 | 0.0796 | 0.0842 | 0.1043 | 0.0563 | 0.0450 | — | — | 0.1350 | 3.6770 |
| multimodal | bm25-rules | 113 | 0.0973 | 0.1052 | 0.1333 | 0.0793 | 0.0450 | — | — | 0.2680 | 2.3960 |
| multimodal | dense | 113 | 0.0973 | 0.0925 | 0.0816 | 0.0527 | 0.0180 | — | — | 15.7930 | 16.3340 |
| multimodal | image | 113 | 0.5044 | 0.4138 | 0.4908 | 0.2241 | 0.0270 | — | — | 28.6130 | 29.0570 |
| multimodal | hybrid | 113 | 0.5044 | 0.4098 | 0.4735 | 0.2131 | 0.0000 | — | — | 45.0380 | 50.2930 |
| multimodal | filtered | 113 | 0.7434 | 0.6157 | 0.6323 | 0.4282 | 0.2162 | — | — | 45.1090 | 51.5480 |
| multimodal | rules | 113 | 0.7876 | 0.7323 | 0.7383 | 0.6395 | 0.5045 | — | — | 45.1170 | 50.4340 |

## Paired nDCG@5 changes

| Transition | Mode | Queries | Wins / ties / losses | Mean change | 95% bootstrap interval |
|---|---|---:|---:|---:|---:|
| bm25 → bm25-rules | multimodal | 113 | 5 / 108 / 0 | +0.0230 | [0.0000, 0.0601] |
| bm25 → bm25-rules | text | 269 | 157 / 112 / 0 | +0.4354 | [0.4062, 0.4646] |
| hybrid → filtered | image | 53 | 0 / 53 / 0 | +0.0000 | [0.0000, 0.0000] |
| hybrid → filtered | multimodal | 113 | 80 / 33 / 0 | +0.2151 | [0.1755, 0.2564] |
| hybrid → filtered | text | 269 | 205 / 64 / 0 | +0.4483 | [0.4153, 0.4830] |
| filtered → rules | image | 53 | 0 / 53 / 0 | +0.0000 | [0.0000, 0.0000] |
| filtered → rules | multimodal | 113 | 60 / 53 / 0 | +0.2113 | [0.1654, 0.2597] |
| filtered → rules | text | 269 | 2 / 264 / 3 | -0.0026 | [-0.0066, 0.0004] |
| hybrid → rules | image | 53 | 0 / 53 / 0 | +0.0000 | [0.0000, 0.0000] |
| hybrid → rules | multimodal | 113 | 96 / 17 / 0 | +0.4264 | [0.3641, 0.4949] |
| hybrid → rules | text | 269 | 206 / 60 / 3 | +0.4457 | [0.4129, 0.4803] |

## Rules by task

| Task | Cases | Hit@3 | Recall@K | nDCG@5 | Constraints@3 | Hard negative@3 ↓ |
|---|---:|---:|---:|---:|---:|---:|
| activity | 7 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| budget | 53 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| change-budget | 53 | 0.7358 | 0.6333 | 0.5406 | 0.4340 | 0.0000 |
| change-color | 53 | 0.8113 | 0.8086 | 0.6908 | 0.5283 | 0.0000 |
| color | 53 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| exclude | 53 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| paraphrase | 20 | 0.8000 | 0.4862 | 0.5374 | — | — |
| similar | 53 | 0.8679 | 0.5046 | 0.5259 | — | — |
| stock | 37 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| style | 53 | 1.0000 | 1.0000 | 0.9643 | — | — |

## Candidate coverage and ranking errors for rules

| Mode | Ranked | Pool hit | Pool recall | Ideal pool nDCG@5 | Actual nDCG@5 | No positive in pool | Positive outside top 3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| image | 53 | 1.0000 | 0.6778 | 0.9237 | 0.5259 | 0 | 7 |
| multimodal | 113 | 0.9735 | 0.7890 | 0.8756 | 0.6395 | 3 | 21 |
| text | 269 | 1.0000 | 0.9806 | 0.9990 | 0.9586 | 0 | 4 |

The pool is captured after filtering and before reranking. The last two columns partition Hit@3 misses. The ideal ordering uses labels only for diagnosis.

Ranked counts exclude exact identification and no-match diagnostics. Only compare rows within the same mode. Timings measure retrieval, including query encoding, on this machine. See [methodology](../../docs/results.md).

- Versions · numpy 2.5.5, Pillow 13.0.0, faiss-cpu 1.16.1, transformers 5.27.1, torch 2.15.0, openai 3.68.0
- Catalog SHA-256 `6869f5b5d46823a3db858c42bf26e2f13867b9bc7d1e07d950ec8e524d28af82`
- Suite SHA-256 `bb42009e79254d6fd6eecf9bb0fe83b4e245f6c5a743689cfa7c1c9479722034`
- Python source SHA-256 `c8cecc0c60be27424f1b3d8d057427c1b71f1294284ee55c0a1f833eea73fc47`
