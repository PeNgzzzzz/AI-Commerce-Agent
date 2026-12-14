# Photo-edit ablation · catalog regression

42 earlier edits across 21 article types. Each source product was excluded from prediction, expansion, ranking features and results. This is a regression check on known cases.

The first ten rows use the same guarded LambdaMART model. Legacy uses three-neighbor consensus. None removes that heuristic. E adds eligible neighbors, G limits the pool to a confidence set, and R adjusts ordering using article support. First forces the top prediction with E and R enabled. Rules uses the original rule-based ranker.

| Policy | Edits | Pool hit | Hit@1 | Hit@3 | All relevant | Wrong type / cards | Correct / available slots | Empty | nDCG@3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| legacy | 42 | 39 | 30 | 34 | 25 | 33/123 (26.8%) | 90/126 (71.4%) | 1 | 0.7157 |
| none | 42 | 40 | 30 | 34 | 25 | 36/126 (28.6%) | 90/126 (71.4%) | 0 | 0.7157 |
| E | 42 | 40 | 30 | 34 | 28 | 32/126 (25.4%) | 94/126 (74.6%) | 0 | 0.7396 |
| G | 42 | 36 | 31 | 35 | 30 | 29/125 (23.2%) | 96/126 (76.2%) | 0 | 0.7578 |
| R | 42 | 40 | 33 | 36 | 22 | 36/126 (28.6%) | 90/126 (71.4%) | 0 | 0.7354 |
| EG | 42 | 36 | 31 | 34 | 30 | 30/126 (23.8%) | 96/126 (76.2%) | 0 | 0.7578 |
| ER | 42 | 40 | 33 | 36 | 24 | 32/126 (25.4%) | 94/126 (74.6%) | 0 | 0.7607 |
| GR | 42 | 36 | 33 | 36 | 24 | 33/125 (26.4%) | 92/126 (73.0%) | 0 | 0.7481 |
| EGR | 42 | 36 | 33 | 36 | 24 | 32/126 (25.4%) | 94/126 (74.6%) | 0 | 0.7607 |
| first | 42 | 33 | 33 | 33 | 33 | 18/117 (15.4%) | 99/126 (78.6%) | 2 | 0.7857 |
| rules | 42 | 39 | 29 | 36 | 19 | 39/123 (31.7%) | 84/126 (66.7%) | 1 | 0.6708 |
| rules+EGR | 42 | 36 | 33 | 36 | 24 | 32/126 (25.4%) | 94/126 (74.6%) | 0 | 0.7607 |

Pool hit and both Hit columns count edits with at least one relevant item. All relevant requires a nonempty list with every card correct. Available slots sum min(3, eligible products) per edit. Binary nDCG uses the same ideal list. Relevance requires the photo article and the explicit edit. Every candidate passed the explicit color or budget check.

## Paired differences

Changes in percentage points with 95% percentile intervals from 10,000 paired resamples of 21 whole article types (seed 2026). A lower wrong-type share is better. Each comparison against a partial policy adds one component to that policy.

| Change | Hit@3 wins / losses | Hit@3 | All relevant | Wrong share | Correct slots |
|---|---:|---:|---:|---:|---:|
| legacy → EGR | 3 / 1 | +4.8 [-4.8, +16.7] | -2.4 [-16.7, +11.9] | -1.4 [-15.1, +10.7] | +3.2 [-7.1, +15.9] |
| GR → EGR | 0 / 0 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -1.0 [-2.9, +0.0] | +1.6 [+0.0, +4.0] |
| ER → EGR | 0 / 0 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| EG → EGR | 2 / 0 | +4.8 [+0.0, +11.9] | -14.3 [-23.8, -4.8] | +1.6 [-4.0, +7.1] | -1.6 [-7.1, +4.0] |

## By edit

| Policy | Edits | Pool hit | Hit@1 | Hit@3 | All relevant | Wrong type / cards | Correct / available slots | Empty | nDCG@3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Color · legacy | 21 | 19 | 13 | 17 | 10 | 18/60 (30.0%) | 42/63 (66.7%) | 1 | 0.6584 |
| Color · EGR | 21 | 17 | 14 | 17 | 10 | 21/63 (33.3%) | 42/63 (66.7%) | 0 | 0.6725 |
| Budget · legacy | 21 | 20 | 17 | 17 | 15 | 15/63 (23.8%) | 48/63 (76.2%) | 0 | 0.7731 |
| Budget · EGR | 21 | 19 | 19 | 19 | 14 | 11/63 (17.5%) | 52/63 (82.5%) | 0 | 0.8489 |

## Article prediction before ranking

| Signal | Coverage | Correct when applied |
|---|---:|---:|
| Nearest image | 42/42 | 30/42 (71.4%) |
| Unanimous nearest three | 16/42 | 14/16 (87.5%) |
| Image centroid | 42/42 | 30/42 (71.4%) |
| Description centroid | 42/42 | 20/42 (47.6%) |
| Ridge | 42/42 | 32/42 (76.2%) |
| Both centroids | 42/42 | 27/42 (64.3%) |
| Ridge + image centroid | 42/42 | 34/42 (81.0%) |
| Ridge + description centroid | 42/42 | 34/42 (81.0%) |
| Fused top 1 | 42/42 | 33/42 (78.6%) |
| Fused top 3 | 42/42 | 37/42 (88.1%) |
| Fused top 1 at ≥0.8 confidence | 23/42 | 21/23 (91.3%) |
| Gate kept one type | 23/42 | 21/23 (91.3%) |
| Gate kept multiple types | 17/42 | 14/17 (82.4%) |

Exact image anchors 0/42. The confidence gate stayed open on 2 edits. The last two rows use explicit filters to determine which types are feasible.

## Failure analysis

Of 6 missed edits, 6 lacked a relevant candidate, including 5 where the gate excluded the correct article. The other 0 had a relevant candidate below rank three.

Edits that lost a legacy hit include bracelet.change-color.

Switching from rules to LambdaMART underneath EGR changed the ordered IDs on 28 edits and the ordered article types on 0. Binary labels cannot distinguish two eligible items of the same type.

### Results by article

Each cell compares legacy → EGR.

| Article | Edits | Hit@3 | All relevant | Wrong / returned |
|---|---:|---:|---:|---:|
| bath_robe | 2 | 2 → 2 | 2 → 2 | 0/6 → 0/6 |
| boxers | 2 | 1 → 1 | 1 → 1 | 3/6 → 3/6 |
| bra | 2 | 2 → 2 | 2 → 2 | 0/6 → 0/6 |
| bracelet | 2 | 2 → 1 | 1 → 1 | 1/6 → 3/6 |
| briefs | 2 | 2 → 2 | 1 → 1 | 1/6 → 1/6 |
| camisoles | 2 | 2 → 2 | 1 → 0 | 1/6 → 3/6 |
| clutches | 2 | 0 → 2 | 0 → 1 | 6/6 → 1/6 |
| cufflinks | 2 | 2 → 2 | 2 → 1 | 0/6 → 2/6 |
| flats | 2 | 2 → 2 | 2 → 1 | 0/6 → 1/6 |
| flip_flops | 2 | 2 → 2 | 2 → 2 | 0/6 → 0/6 |
| kurta_sets | 2 | 2 → 2 | 1 → 2 | 1/6 → 0/6 |
| laptop_bag | 2 | 0 → 0 | 0 → 0 | 6/6 → 6/6 |
| lounge_pants | 2 | 2 → 2 | 2 → 1 | 0/6 → 1/6 |
| messenger_bag | 2 | 1 → 2 | 0 → 0 | 5/6 → 2/6 |
| mobile_pouch | 2 | 2 → 2 | 0 → 0 | 3/6 → 2/6 |
| mufflers | 2 | 2 → 2 | 1 → 2 | 2/6 → 0/6 |
| night_suits | 2 | 1 → 1 | 1 → 0 | 0/3 → 4/6 |
| sarees | 2 | 2 → 2 | 2 → 2 | 0/6 → 0/6 |
| shirts | 2 | 2 → 2 | 2 → 2 | 0/6 → 0/6 |
| sweaters | 2 | 1 → 1 | 0 → 1 | 4/6 → 3/6 |
| watches | 2 | 2 → 2 | 2 → 2 | 0/6 → 0/6 |

## Local retrieval timing

One warm call per edit and policy in rotating order, with an existing photo vector and cached text vector. Times include candidate generation and ranking. They exclude CLIP encoding and HTTP.

| Policy | p50 ms | p95 ms |
|---|---:|---:|
| legacy | 1.86 | 3.91 |
| EGR | 2.21 | 3.99 |

## Reproduction

- [Ordered cards and pools](category-masked.jsonl) · [Method](../../docs/visual-category.md)
- CLIP openai/clip-vit-base-patch32 with numpy, LightGBM 4.7.0
- Model SHA-256 `aa705f2d48c02df152d1dae8b8f6c944629ccb93b70771a9b23cb7106de5d0d8`
- Photo fixture SHA-256 `bb42009e79254d6fd6eecf9bb0fe83b4e245f6c5a743689cfa7c1c9479722034`

The catalog contains labeled examples of all types. Tuning and test queries target disjoint types. Judgments use catalog metadata and simulated prices. They do not assess subjective style or sales.
