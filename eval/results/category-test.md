# Photo-edit ablation · held-out test

402 out-of-index photos across 21 article types. The policy was selected on development photos.

The first ten rows use the same guarded LambdaMART model. Legacy uses three-neighbor consensus. None removes that heuristic. E adds eligible neighbors, G limits the pool to a confidence set, and R adjusts ordering using article support. First forces the top prediction with E and R enabled. Rules uses the original rule-based ranker.

| Policy | Edits | Pool hit | Hit@1 | Hit@3 | All relevant | Wrong type / cards | Correct / available slots | Empty | nDCG@3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| legacy | 402 | 370 | 296 | 328 | 206 | 393/1062 (37.0%) | 669/920 (72.7%) | 5 | 0.7426 |
| none | 402 | 387 | 296 | 338 | 142 | 518/1195 (43.3%) | 677/920 (73.6%) | 0 | 0.7514 |
| E | 402 | 401 | 304 | 344 | 157 | 483/1195 (40.4%) | 712/920 (77.4%) | 0 | 0.7909 |
| G | 402 | 373 | 310 | 339 | 254 | 298/1000 (29.8%) | 702/920 (76.3%) | 0 | 0.7849 |
| R | 402 | 387 | 317 | 366 | 133 | 490/1195 (41.0%) | 705/920 (76.6%) | 0 | 0.7835 |
| EG | 402 | 377 | 311 | 338 | 261 | 291/1010 (28.8%) | 719/920 (78.2%) | 0 | 0.7970 |
| ER | 402 | 401 | 325 | 376 | 140 | 459/1195 (38.4%) | 736/920 (80.0%) | 0 | 0.8225 |
| GR | 402 | 373 | 325 | 366 | 236 | 283/1000 (28.3%) | 717/920 (77.9%) | 0 | 0.8053 |
| EGR | 402 | 377 | 325 | 370 | 235 | 281/1010 (27.8%) | 729/920 (79.2%) | 0 | 0.8148 |
| first | 402 | 299 | 299 | 299 | 299 | 166/853 (19.5%) | 687/920 (74.7%) | 35 | 0.7438 |
| rules | 402 | 370 | 244 | 292 | 161 | 521/1062 (49.1%) | 541/920 (58.8%) | 5 | 0.5942 |
| rules+EGR | 402 | 377 | 325 | 370 | 235 | 281/1010 (27.8%) | 729/920 (79.2%) | 0 | 0.8148 |

Pool hit and both Hit columns count edits with at least one relevant item. All relevant requires a nonempty list with every card correct. Available slots sum min(3, eligible products) per edit. Binary nDCG uses the same ideal list. Relevance requires the photo article and the explicit edit. Every candidate passed the explicit color or budget check.

## Paired differences

Changes in percentage points with 95% percentile intervals from 10,000 paired resamples of 21 whole article types (seed 2026). A lower wrong-type share is better. Each comparison against a partial policy adds one component to that policy.

| Change | Hit@3 wins / losses | Hit@3 | All relevant | Wrong share | Correct slots |
|---|---:|---:|---:|---:|---:|
| legacy → EGR | 50 / 8 | +10.4 [+5.7, +15.5] | +7.2 [+2.9, +11.9] | -9.2 [-13.3, -4.7] | +6.5 [+2.0, +10.9] |
| GR → EGR | 4 / 0 | +1.0 [+0.2, +1.9] | -0.2 [-1.1, +0.5] | -0.5 [-1.6, +0.6] | +1.3 [+0.0, +2.9] |
| ER → EGR | 0 / 6 | -1.5 [-3.0, -0.2] | +23.6 [+19.3, +27.9] | -10.6 [-12.9, -8.4] | -0.8 [-1.7, +0.0] |
| EG → EGR | 34 / 2 | +8.0 [+5.2, +10.9] | -6.5 [-9.1, -4.0] | -1.0 [-3.3, +1.5] | +1.1 [-1.7, +3.7] |

## By edit

| Policy | Edits | Pool hit | Hit@1 | Hit@3 | All relevant | Wrong type / cards | Correct / available slots | Empty | nDCG@3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Color · legacy | 201 | 176 | 154 | 171 | 85 | 217/468 (46.4%) | 251/317 (79.2%) | 4 | 0.7885 |
| Color · EGR | 201 | 188 | 170 | 187 | 121 | 130/407 (31.9%) | 277/317 (87.4%) | 0 | 0.8748 |
| Budget · legacy | 201 | 194 | 142 | 157 | 121 | 176/594 (29.6%) | 418/603 (69.3%) | 1 | 0.6968 |
| Budget · EGR | 201 | 189 | 155 | 183 | 114 | 151/603 (25.0%) | 452/603 (75.0%) | 0 | 0.7547 |

## Article prediction before ranking

| Signal | Coverage | Correct when applied |
|---|---:|---:|
| Nearest image | 402/402 | 273/402 (67.9%) |
| Unanimous nearest three | 172/402 | 152/172 (88.4%) |
| Image centroid | 402/402 | 277/402 (68.9%) |
| Description centroid | 402/402 | 221/402 (55.0%) |
| Ridge | 402/402 | 290/402 (72.1%) |
| Both centroids | 402/402 | 263/402 (65.4%) |
| Ridge + image centroid | 402/402 | 291/402 (72.4%) |
| Ridge + description centroid | 402/402 | 297/402 (73.9%) |
| Fused top 1 | 402/402 | 299/402 (74.4%) |
| Fused top 3 | 402/402 | 385/402 (95.8%) |
| Fused top 1 at ≥0.8 confidence | 215/402 | 192/215 (89.3%) |
| Gate kept one type | 239/402 | 221/239 (92.5%) |
| Gate kept multiple types | 128/402 | 121/128 (94.5%) |

Exact image anchors 0/402. The confidence gate stayed open on 35 edits. The last two rows use explicit filters to determine which types are feasible.

## Failure analysis

Of 32 missed edits, 25 lacked a relevant candidate, including 25 where the gate excluded the correct article. The other 7 had a relevant candidate below rank three.

Edits that lost a legacy hit include boxers.photo-16, lounge_pants.photo-06, messenger_bag.photo-01, mobile_pouch.photo-02, mobile_pouch.photo-04, mobile_pouch.photo-06, mobile_pouch.photo-13, mufflers.photo-15.

Switching from rules to LambdaMART underneath EGR changed the ordered IDs on 191 edits and the ordered article types on 0. Binary labels cannot distinguish two eligible items of the same type.

### Results by article

Each cell compares legacy → EGR.

| Article | Edits | Hit@3 | All relevant | Wrong / returned |
|---|---:|---:|---:|---:|
| bath_robe | 2 | 2 → 2 | 2 → 2 | 0/5 → 0/5 |
| boxers | 20 | 16 → 18 | 12 → 12 | 20/50 → 16/49 |
| bra | 20 | 19 → 19 | 18 → 19 | 3/52 → 1/50 |
| bracelet | 20 | 16 → 17 | 9 → 11 | 24/54 → 18/49 |
| briefs | 20 | 15 → 17 | 12 → 14 | 16/45 → 10/46 |
| camisoles | 20 | 17 → 19 | 13 → 12 | 12/52 → 13/53 |
| clutches | 20 | 11 → 19 | 3 → 8 | 36/55 → 20/51 |
| cufflinks | 20 | 19 → 20 | 14 → 16 | 13/50 → 6/47 |
| flats | 20 | 14 → 19 | 1 → 5 | 37/54 → 27/48 |
| flip_flops | 20 | 16 → 18 | 13 → 14 | 18/54 → 12/53 |
| kurta_sets | 20 | 17 → 20 | 11 → 14 | 18/56 → 8/51 |
| laptop_bag | 20 | 12 → 17 | 7 → 7 | 29/54 → 25/54 |
| lounge_pants | 20 | 15 → 18 | 7 → 8 | 25/54 → 18/47 |
| messenger_bag | 20 | 13 → 16 | 5 → 5 | 35/58 → 23/51 |
| mobile_pouch | 20 | 18 → 15 | 4 → 3 | 24/60 → 33/59 |
| mufflers | 20 | 18 → 18 | 10 → 11 | 19/55 → 14/49 |
| night_suits | 20 | 16 → 19 | 10 → 8 | 21/53 → 17/54 |
| sarees | 20 | 20 → 20 | 17 → 19 | 4/52 → 2/50 |
| shirts | 20 | 19 → 20 | 15 → 17 | 10/52 → 4/49 |
| sweaters | 20 | 16 → 19 | 4 → 11 | 29/56 → 13/52 |
| watches | 20 | 19 → 20 | 19 → 19 | 0/41 → 1/43 |

## Local retrieval timing

One warm call per edit and policy in rotating order, with an existing photo vector and cached text vector. Times include candidate generation and ranking. They exclude CLIP encoding and HTTP.

| Policy | p50 ms | p95 ms |
|---|---:|---:|
| legacy | 1.99 | 4.73 |
| EGR | 2.49 | 4.12 |

## Reproduction

- [Ordered cards and pools](category-test.jsonl) · [Method](../../docs/visual-category.md)
- CLIP openai/clip-vit-base-patch32 with numpy, LightGBM 4.7.0
- Model SHA-256 `aa705f2d48c02df152d1dae8b8f6c944629ccb93b70771a9b23cb7106de5d0d8`
- Photo fixture SHA-256 `191b8b6eb4c7cf26785a58f3aae5b6ffaaac88a7f61c25a73ca47abd89be5904`

The catalog contains labeled examples of all types. Tuning and test queries target disjoint types. Judgments use catalog metadata and simulated prices. They do not assess subjective style or sales.
