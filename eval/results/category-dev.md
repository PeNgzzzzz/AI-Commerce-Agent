# Photo-edit ablation · development

890 out-of-index photos across 49 article types. Used for policy selection.

The first ten rows use the same guarded LambdaMART model. Legacy uses three-neighbor consensus. None removes that heuristic. E adds eligible neighbors, G limits the pool to a confidence set, and R adjusts ordering using article support. First forces the top prediction with E and R enabled. Rules uses the original rule-based ranker.

| Policy | Edits | Pool hit | Hit@1 | Hit@3 | All relevant | Wrong type / cards | Correct / available slots | Empty | nDCG@3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| legacy | 890 | 823 | 624 | 698 | 430 | 968/2415 (40.1%) | 1447/2094 (69.1%) | 16 | 0.7088 |
| none | 890 | 861 | 632 | 718 | 313 | 1200/2657 (45.2%) | 1457/2094 (69.6%) | 0 | 0.7198 |
| E | 890 | 884 | 640 | 723 | 335 | 1150/2657 (43.3%) | 1507/2094 (72.0%) | 0 | 0.7422 |
| G | 890 | 823 | 664 | 721 | 558 | 719/2251 (31.9%) | 1532/2094 (73.2%) | 0 | 0.7545 |
| R | 890 | 861 | 693 | 790 | 300 | 1110/2657 (41.8%) | 1547/2094 (73.9%) | 0 | 0.7695 |
| EG | 890 | 830 | 665 | 717 | 566 | 717/2276 (31.5%) | 1559/2094 (74.5%) | 0 | 0.7634 |
| ER | 890 | 884 | 706 | 805 | 320 | 1047/2657 (39.4%) | 1610/2094 (76.9%) | 0 | 0.7983 |
| GR | 890 | 823 | 702 | 780 | 507 | 698/2251 (31.0%) | 1553/2094 (74.2%) | 0 | 0.7763 |
| EGR | 890 | 830 | 706 | 785 | 513 | 688/2276 (30.2%) | 1588/2094 (75.8%) | 0 | 0.7879 |
| first | 890 | 662 | 662 | 662 | 662 | 433/2003 (21.6%) | 1570/2094 (75.0%) | 57 | 0.7438 |
| rules | 890 | 823 | 480 | 620 | 328 | 1257/2415 (52.0%) | 1158/2094 (55.3%) | 16 | 0.5498 |
| rules+EGR | 890 | 830 | 706 | 785 | 513 | 688/2276 (30.2%) | 1588/2094 (75.8%) | 0 | 0.7879 |

Pool hit and both Hit columns count edits with at least one relevant item. All relevant requires a nonempty list with every card correct. Available slots sum min(3, eligible products) per edit. Binary nDCG uses the same ideal list. Relevance requires the photo article and the explicit edit. Every candidate passed the explicit color or budget check.

## Paired differences

Changes in percentage points with 95% percentile intervals from 10,000 paired resamples of 49 whole article types (seed 2026). A lower wrong-type share is better. Each comparison against a partial policy adds one component to that policy.

| Change | Hit@3 wins / losses | Hit@3 | All relevant | Wrong share | Correct slots |
|---|---:|---:|---:|---:|---:|
| legacy → EGR | 113 / 26 | +9.8 [+6.4, +13.2] | +9.3 [+4.1, +14.7] | -9.9 [-13.3, -6.3] | +6.7 [+3.4, +10.1] |
| GR → EGR | 7 / 2 | +0.6 [-0.2, +1.5] | +0.7 [+0.1, +1.4] | -0.8 [-1.5, -0.1] | +1.7 [+0.7, +2.8] |
| ER → EGR | 0 / 20 | -2.2 [-3.2, -1.3] | +21.7 [+17.9, +25.6] | -9.2 [-11.4, -7.2] | -1.1 [-1.5, -0.6] |
| EG → EGR | 77 / 9 | +7.6 [+4.9, +10.6] | -6.0 [-8.5, -3.6] | -1.3 [-3.6, +0.9] | +1.4 [-1.0, +3.9] |

## By edit

| Policy | Edits | Pool hit | Hit@1 | Hit@3 | All relevant | Wrong type / cards | Correct / available slots | Empty | nDCG@3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Color · legacy | 445 | 406 | 323 | 368 | 184 | 503/1085 (46.4%) | 582/759 (76.7%) | 16 | 0.7629 |
| Color · EGR | 445 | 415 | 367 | 402 | 266 | 315/943 (33.4%) | 628/759 (82.7%) | 0 | 0.8483 |
| Budget · legacy | 445 | 417 | 301 | 330 | 246 | 465/1330 (35.0%) | 865/1335 (64.8%) | 0 | 0.6547 |
| Budget · EGR | 445 | 415 | 339 | 383 | 247 | 373/1333 (28.0%) | 960/1335 (71.9%) | 0 | 0.7275 |

## Article prediction before ranking

| Signal | Coverage | Correct when applied |
|---|---:|---:|
| Nearest image | 890/890 | 555/890 (62.4%) |
| Unanimous nearest three | 354/890 | 312/354 (88.1%) |
| Image centroid | 890/890 | 607/890 (68.2%) |
| Description centroid | 890/890 | 460/890 (51.7%) |
| Ridge | 890/890 | 642/890 (72.1%) |
| Both centroids | 890/890 | 546/890 (61.3%) |
| Ridge + image centroid | 890/890 | 648/890 (72.8%) |
| Ridge + description centroid | 890/890 | 655/890 (73.6%) |
| Fused top 1 | 890/890 | 662/890 (74.4%) |
| Fused top 3 | 890/890 | 830/890 (93.3%) |
| Fused top 1 at ≥0.8 confidence | 460/890 | 420/460 (91.3%) |
| Gate kept one type | 517/890 | 480/517 (92.8%) |
| Gate kept multiple types | 316/890 | 295/316 (93.4%) |

Exact image anchors 0/890. The confidence gate stayed open on 57 edits. The last two rows use explicit filters to determine which types are feasible.

## Failure analysis

Of 105 missed edits, 60 lacked a relevant candidate, including 58 where the gate excluded the correct article. The other 45 had a relevant candidate below rank three.

Edits that lost a legacy hit include capris.photo-02, capris.photo-09, capris.photo-12, dresses.photo-13, dupatta.photo-09, dupatta.photo-20, heels.photo-07, heels.photo-19, innerwear_vests.photo-04, innerwear_vests.photo-18, jackets.photo-04, jeans.photo-05, jeans.photo-12, jewellery_set.photo-14, jewellery_set.photo-17, kurtas.photo-17, nightdress.photo-03, patiala.photo-04, pendant.photo-07, pendant.photo-10, sandals.photo-14, scarves.photo-13, sports_sandals.photo-15, tops.photo-04, trousers.photo-11, trousers.photo-20.

Switching from rules to LambdaMART underneath EGR changed the ordered IDs on 449 edits and the ordered article types on 0. Binary labels cannot distinguish two eligible items of the same type.

### Results by article

Each cell compares legacy → EGR.

| Article | Edits | Hit@3 | All relevant | Wrong / returned |
|---|---:|---:|---:|---:|
| accessory_gift_set | 20 | 20 → 20 | 20 → 20 | 0/49 → 0/49 |
| backpacks | 20 | 20 → 20 | 14 → 20 | 11/54 → 0/44 |
| bangle | 20 | 7 → 16 | 3 → 5 | 39/50 → 31/53 |
| belts | 20 | 20 → 20 | 19 → 20 | 1/44 → 0/44 |
| capris | 20 | 8 → 12 | 2 → 0 | 47/60 → 44/59 |
| caps | 20 | 18 → 20 | 17 → 19 | 8/52 → 1/49 |
| casual_shoes | 20 | 12 → 16 | 4 → 10 | 28/51 → 18/52 |
| dresses | 20 | 15 → 18 | 4 → 5 | 36/60 → 22/53 |
| duffel_bag | 20 | 16 → 20 | 7 → 18 | 25/57 → 3/46 |
| dupatta | 20 | 20 → 18 | 16 → 9 | 4/48 → 17/50 |
| earrings | 20 | 18 → 19 | 10 → 16 | 19/56 → 6/50 |
| formal_shoes | 20 | 20 → 20 | 19 → 20 | 2/56 → 0/54 |
| handbags | 20 | 18 → 18 | 14 → 16 | 11/51 → 9/48 |
| heels | 20 | 15 → 15 | 7 → 6 | 29/58 → 26/53 |
| innerwear_vests | 20 | 18 → 16 | 15 → 14 | 11/54 → 15/54 |
| jackets | 20 | 17 → 19 | 6 → 9 | 27/58 → 18/55 |
| jeans | 20 | 13 → 15 | 11 → 12 | 25/60 → 21/60 |
| jeggings | 4 | 4 → 4 | 2 → 2 | 4/12 → 2/8 |
| jewellery_set | 20 | 19 → 17 | 14 → 14 | 10/50 → 12/49 |
| kurtas | 20 | 12 → 17 | 4 → 4 | 39/58 → 27/54 |
| kurtis | 20 | 13 → 15 | 1 → 2 | 38/56 → 39/56 |
| leggings | 20 | 14 → 17 | 5 → 8 | 31/57 → 21/52 |
| lounge_shorts | 4 | 3 → 3 | 1 → 0 | 6/12 → 7/12 |
| necklace_and_chains | 20 | 16 → 19 | 5 → 16 | 30/60 → 6/48 |
| nightdress | 20 | 16 → 17 | 7 → 8 | 26/60 → 20/52 |
| patiala | 8 | 6 → 6 | 2 → 4 | 12/22 → 10/18 |
| pendant | 20 | 15 → 16 | 7 → 10 | 27/53 → 21/49 |
| ring | 20 | 17 → 19 | 16 → 17 | 11/60 → 5/60 |
| salwar | 2 | 0 → 1 | 0 → 0 | 6/6 → 4/6 |
| sandals | 20 | 13 → 17 | 4 → 7 | 27/50 → 20/51 |
| scarves | 20 | 12 → 15 | 3 → 5 | 37/60 → 29/54 |
| shorts | 20 | 11 → 16 | 4 → 9 | 36/57 → 21/50 |
| skirts | 20 | 14 → 17 | 3 → 12 | 34/56 → 16/52 |
| socks | 20 | 18 → 19 | 16 → 18 | 7/44 → 3/42 |
| sports_sandals | 20 | 19 → 18 | 15 → 14 | 11/57 → 10/54 |
| sports_shoes | 20 | 16 → 17 | 13 → 14 | 11/51 → 12/52 |
| stockings | 2 | 2 → 2 | 2 → 2 | 0/4 → 0/4 |
| stoles | 20 | 17 → 18 | 8 → 8 | 21/51 → 21/54 |
| sunglasses | 20 | 20 → 20 | 20 → 20 | 0/47 → 0/47 |
| suspenders | 10 | 10 → 10 | 10 → 10 | 0/23 → 0/23 |
| sweatshirts | 20 | 14 → 20 | 4 → 10 | 35/60 → 14/52 |
| ties | 20 | 20 → 20 | 19 → 20 | 1/43 → 0/42 |
| tops | 20 | 16 → 19 | 6 → 10 | 28/54 → 16/45 |
| track_pants | 20 | 12 → 17 | 11 → 4 | 25/58 → 24/58 |
| trousers | 20 | 14 → 15 | 9 → 8 | 24/53 → 23/51 |
| trunk | 20 | 18 → 19 | 13 → 12 | 15/54 → 13/50 |
| tshirts | 20 | 14 → 19 | 5 → 12 | 32/57 → 14/50 |
| tunics | 20 | 11 → 17 | 0 → 1 | 46/60 → 35/60 |
| wallets | 20 | 17 → 17 | 13 → 13 | 15/52 → 12/48 |

## Local retrieval timing

One warm call per edit and policy in rotating order, with an existing photo vector and cached text vector. Times include candidate generation and ranking. They exclude CLIP encoding and HTTP.

| Policy | p50 ms | p95 ms |
|---|---:|---:|
| legacy | 2.13 | 4.96 |
| EGR | 2.51 | 4.28 |

## Reproduction

- [Ordered cards and pools](category-dev.jsonl) · [Method](../../docs/visual-category.md)
- CLIP openai/clip-vit-base-patch32 with numpy, LightGBM 4.7.0
- Model SHA-256 `aa705f2d48c02df152d1dae8b8f6c944629ccb93b70771a9b23cb7106de5d0d8`
- Photo fixture SHA-256 `191b8b6eb4c7cf26785a58f3aae5b6ffaaac88a7f61c25a73ca47abd89be5904`

The catalog contains labeled examples of all types. Tuning and test queries target disjoint types. Judgments use catalog metadata and simulated prices. They do not assess subjective style or sales.
