# LambdaMART development results

610 development queries · 5 folds by article type · 617 additional training photos · LightGBM 4.7.0

Each original development query was scored by a model trained outside its fold. The same folds were used to select hyperparameters. These scores are for model selection.

## Feature and data ablations

| Run | Leaves | Trees | Hit@3 | nDCG@5 | Text nDCG | Image nDCG | Image + text nDCG | Image Hit@3 | Exact@1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rules | — | — | 0.8854 | 0.7709 | 0.9586 | 0.5103 | 0.6333 | 0.8396 | 1.0000 |
| signals | 7 | 12 | 0.9094 | 0.7937 | 0.9784 | 0.5103 | 0.6752 | 0.8396 | 1.0000 |
| cosines | 7 | 48 | 0.9224 | 0.8051 | 0.9784 | 0.5393 | 0.6939 | 0.8679 | 0.9245 |
| full | 7 | 120 | 0.9020 | 0.8336 | 0.9849 | 0.6029 | 0.7359 | 0.7453 | 0.6792 |
| augmented | 7 | 48 | 0.8946 | 0.8418 | 0.9856 | 0.6389 | 0.7385 | 0.7642 | 0.6792 |
| guarded | — | — | 0.9131 | 0.8339 | 0.9856 | 0.5795 | 0.7505 | 0.8396 | 1.0000 |

Signals uses retrieval scores, rule rank and channel flags. Cosines adds four CLIP similarities. Full adds token overlap and catalog neighborhood statistics. Augmented uses all features and extra training photos. Guarded applies the serving policy to the selected model.

Of 610 original queries, 69 were diagnostics and 236 supplied a ranking preference. An additional 480 photo queries supplied preferences. All original ranked queries, including empty or constant-grade pools, count in validation.

## Cross-validation

| Fold | Held-out article types | Validation queries | Original train groups | Augmented train groups | Augmented rows |
|---|---:|---:|---:|---:|---:|
| 1 | 11 | 129 | 191 | 582 | 24630 |
| 2 | 11 | 124 | 189 | 575 | 25033 |
| 3 | 11 | 131 | 174 | 541 | 22977 |
| 4 | 10 | 114 | 188 | 570 | 24548 |
| 5 | 10 | 112 | 191 | 572 | 24662 |

Selected **augmented** with 7 leaves and 48 rounds. The refit used 716 groups and 30,738 candidate rows.

## Largest shares of total split gain

| Feature | Gain share |
|---|---:|
| `neighbor_subcategory` | 71.89% |
| `image_to_text_cos` | 5.24% |
| `hybrid_score` | 4.33% |
| `article_best_cos` | 3.76% |
| `rule_reciprocal_rank` | 3.46% |
| `article_mean_cos` | 2.57% |
| `lexical_score` | 2.11% |
| `intent_seed_score` | 1.44% |
| `text_to_text_cos` | 0.92% |
| `neighbor_color` | 0.82% |

Gain describes this model fit. Correlated features can share signal. See [methodology](../../docs/learning-to-rank.md).

- Development labels SHA-256 `778176c8ecd8dc6f64a683e0a2a897bd8acb5365688e37b6a21b08f7320d5140`
- Extra training data SHA-256 `bb2df1918259dfd17c2fd59935a72cd3a025816f73ea41ed7a19960c0c323a6e`
- Model SHA-256 `aa705f2d48c02df152d1dae8b8f6c944629ccb93b70771a9b23cb7106de5d0d8`
