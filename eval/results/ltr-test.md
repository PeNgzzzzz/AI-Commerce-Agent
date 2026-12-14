# Held-out LambdaMART comparison

235 test queries · Darwin arm64 · Python 3.14.4 · numpy · openai/clip-vit-base-patch32 · 50 candidates maximum

All runs used the same ordered candidate pools. The evaluator rejected changes in membership, rule order or repeated predictions. Exact and no-match cases have separate denominators.

## Aggregate scores

| Ordering | Ranked | Hit@1 | Hit@3 | MRR@20 | Recall@20 | nDCG@5 | Constraints@3 | Exact@1 | No-match |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rules | 205 | 0.8049 | 0.8927 | 0.8525 | 0.7779 | 0.7535 | 0.7609 | 1.0000 | 1.0000 |
| votes | 205 | 0.8341 | 0.8634 | 0.8589 | 0.8333 | 0.8053 | 0.8116 | 0.8571 | 1.0000 |
| ltr | 205 | 0.8390 | 0.8976 | 0.8724 | 0.8358 | 0.8226 | 0.8043 | 0.6667 | 1.0000 |
| ltr-guarded | 205 | 0.8293 | 0.9122 | 0.8702 | 0.8355 | 0.8154 | 0.8043 | 1.0000 | 1.0000 |

Votes sorts by weighted neighbor agreement on article type, preserving rule order for ties. LTR uses the fitted LambdaMART scores. Guarded uses the same model with an image top-three boundary, exact-image protection and a rule fallback for activity shifts.

## Results by input

| Slice | Ranked | Ordering | Hit@3 | nDCG@5 | Recall@20 | Satisfied@3 | Pool ceiling |
|---|---:|---|---:|---:|---:|---:|---:|
| catalog text | 100 | rules | 98/100 | 0.9542 | 0.9557 | 1.0000 | 0.9823 |
| catalog text | 100 | votes | 99/100 | 0.9694 | 0.9695 | 1.0000 | 0.9823 |
| catalog text | 100 | ltr | 99/100 | 0.9768 | 0.9695 | 1.0000 | 0.9823 |
| catalog text | 100 | ltr-guarded | 99/100 | 0.9768 | 0.9695 | 1.0000 | 0.9823 |
| catalog image | 21 | rules | 18/21 | 0.4804 | 0.4506 | — | 0.9386 |
| catalog image | 21 | votes | 14/21 | 0.5200 | 0.6129 | — | 0.9386 |
| catalog image | 21 | ltr | 16/21 | 0.5643 | 0.5841 | — | 0.9386 |
| catalog image | 21 | ltr-guarded | 18/21 | 0.5399 | 0.5812 | — | 0.9386 |
| catalog multimodal | 42 | rules | 36/42 | 0.6341 | 0.7108 | 0.4524 | 0.8414 |
| catalog multimodal | 42 | votes | 33/42 | 0.7137 | 0.7446 | 0.6190 | 0.8414 |
| catalog multimodal | 42 | ltr | 34/42 | 0.7195 | 0.7446 | 0.5952 | 0.8414 |
| catalog multimodal | 42 | ltr-guarded | 34/42 | 0.7195 | 0.7446 | 0.5952 | 0.8414 |
| external image | 21 | rules | 17/21 | 0.4273 | 0.4324 | — | 0.9789 |
| external image | 21 | votes | 13/21 | 0.4999 | 0.5585 | — | 0.9789 |
| external image | 21 | ltr | 16/21 | 0.5560 | 0.5644 | — | 0.9789 |
| external image | 21 | ltr-guarded | 17/21 | 0.5100 | 0.5644 | — | 0.9789 |
| external multimodal | 21 | rules | 14/21 | 0.6357 | 0.7381 | 0.5238 | 0.9048 |
| external multimodal | 21 | votes | 18/21 | 0.7982 | 0.8571 | 0.5238 | 0.9048 |
| external multimodal | 21 | ltr | 19/21 | 0.8191 | 0.9048 | 0.5238 | 0.9048 |
| external multimodal | 21 | ltr-guarded | 19/21 | 0.8191 | 0.9048 | 0.5238 | 0.9048 |

## Paired nDCG@5 differences

The interval uses 2,000 paired bootstrap draws over whole article types. Gained and lost counts refer to Hit@3.

| Slice | Comparison | Queries | Wins / ties / losses | Δ nDCG@5 | 95% interval | Hits gained / lost |
|---|---|---:|---:|---:|---:|---:|
| all | rules → votes | 205 | 44 / 146 / 15 | +0.0518 | [0.0279, 0.0759] | 7 / 13 |
| all | rules → ltr | 205 | 57 / 136 / 12 | +0.0691 | [0.0495, 0.0910] | 8 / 7 |
| all | rules → ltr-guarded | 205 | 55 / 138 / 12 | +0.0619 | [0.0434, 0.0830] | 8 / 4 |
| all | votes → ltr | 205 | 26 / 167 / 12 | +0.0172 | [-0.0034, 0.0387] | 8 / 1 |
| text | rules → votes | 100 | 3 / 96 / 1 | +0.0151 | [-0.0015, 0.0376] | 1 / 0 |
| text | rules → ltr | 100 | 7 / 92 / 1 | +0.0226 | [0.0045, 0.0443] | 1 / 0 |
| text | rules → ltr-guarded | 100 | 7 / 92 / 1 | +0.0226 | [0.0045, 0.0443] | 1 / 0 |
| text | votes → ltr | 100 | 4 / 96 / 0 | +0.0074 | [0.0014, 0.0153] | 0 / 0 |
| image | rules → votes | 42 | 18 / 15 / 9 | +0.0561 | [-0.0145, 0.1279] | 0 / 8 |
| image | rules → ltr | 42 | 27 / 9 / 6 | +0.1063 | [0.0523, 0.1648] | 0 / 3 |
| image | rules → ltr-guarded | 42 | 25 / 11 / 6 | +0.0711 | [0.0301, 0.1105] | 0 / 0 |
| image | votes → ltr | 42 | 17 / 19 / 6 | +0.0502 | [-0.0134, 0.1115] | 5 / 0 |
| multimodal | rules → votes | 63 | 23 / 35 / 5 | +0.1073 | [0.0454, 0.1729] | 6 / 5 |
| multimodal | rules → ltr | 63 | 23 / 35 / 5 | +0.1181 | [0.0638, 0.1767] | 7 / 4 |
| multimodal | rules → ltr-guarded | 63 | 23 / 35 / 5 | +0.1181 | [0.0638, 0.1767] | 7 / 4 |
| multimodal | votes → ltr | 63 | 5 / 52 / 6 | +0.0109 | [-0.0363, 0.0574] | 3 / 1 |

## Paired Hit@3 differences

| Comparison | Δ Hit@3 | 95% interval |
|---|---:|---:|
| rules → votes | -0.0293 | [-0.0634, 0.0048] |
| rules → ltr | +0.0049 | [-0.0244, 0.0335] |
| rules → ltr-guarded | +0.0195 | [-0.0049, 0.0448] |

## Warm retrieval latency

Each query ran 3 times per ordering, rotating the execution order. Percentiles use the median milliseconds per query and include diagnostic cases.

| Mode | Ordering | P50 ms | P95 ms |
|---|---|---:|---:|
| text | rules | 16.25 | 17.64 |
| text | votes | 16.57 | 18.05 |
| text | ltr | 16.71 | 18.08 |
| text | ltr-guarded | 16.68 | 18.20 |
| image | rules | 29.13 | 29.30 |
| image | votes | 29.57 | 29.77 |
| image | ltr | 29.71 | 30.02 |
| image | ltr-guarded | 29.72 | 30.02 |
| multimodal | rules | 44.96 | 47.28 |
| multimodal | votes | 45.36 | 47.50 |
| multimodal | ltr | 45.49 | 47.89 |
| multimodal | ltr-guarded | 45.31 | 48.06 |

See [methodology and limitations](../../docs/learning-to-rank.md).

- Versions · lightgbm 4.7.0, numpy 2.5.5, scipy 1.18.1, transformers 5.27.1, torch 2.15.0 · OMP_NUM_THREADS=4
- Catalog SHA-256 `6869f5b5d46823a3db858c42bf26e2f13867b9bc7d1e07d950ec8e524d28af82`
- benchmark.jsonl SHA-256 `bb42009e79254d6fd6eecf9bb0fe83b4e245f6c5a743689cfa7c1c9479722034`
- unseen.jsonl SHA-256 `6707f9ac5c4a3368115ae24a5caf2a2abd1f161f20eef8b159ea23b4e22f6632`
- Model SHA-256 `aa705f2d48c02df152d1dae8b8f6c944629ccb93b70771a9b23cb7106de5d0d8`
- Ordered candidate pools SHA-256 `8a6617de34fbfbc01bce39b7a823cb332c0185402a600907a669ab906eebe823`
- Python source SHA-256 `d981a3399d27e601c65f399f3de04e155505a3b8d5bf965389e848c1ce11c8a3`
