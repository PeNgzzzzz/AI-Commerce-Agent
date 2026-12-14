# Photo category consistency through FastAPI

Every variant uses a new session and the actual JPEG upload. Both policies use the same local planner, CLIP indexes and ranker. The historical regression sample is reported separately.

## Out-of-index test photos

| Ranker | Edit | Cases | Hit@1 | Hit@3 | Wins / losses | All relevant | Wrong type / cards |
|---|---|---:|---:|---:|---:|---:|---:|
| rules | joint | 402 | 244 → 325 | 292 → 370 | 88 / 10 | 161 → 235 | 521/1062 → 281/1010 |
| rules | follow | 402 | 244 → 325 | 292 → 370 | 88 / 10 | 161 → 235 | 521/1062 → 281/1010 |
| rules | short | 402 | 232 → 325 | 306 → 370 | 76 / 12 | 164 → 235 | 506/1062 → 281/1010 |
| rules | explicit | 201 | 137 → 155 | 164 → 183 | 27 / 8 | 84 → 114 | 235/594 → 151/603 |
| ltr-guarded | joint | 402 | 296 → 325 | 328 → 370 | 50 / 8 | 206 → 235 | 393/1062 → 281/1010 |
| ltr-guarded | follow | 402 | 296 → 325 | 328 → 370 | 50 / 8 | 206 → 235 | 393/1062 → 281/1010 |
| ltr-guarded | short | 402 | 295 → 325 | 344 → 370 | 39 / 13 | 171 → 235 | 440/1062 → 281/1010 |
| ltr-guarded | explicit | 201 | 143 → 155 | 158 → 183 | 30 / 5 | 121 → 114 | 174/594 → 151/603 |

## Earlier photo regressions

| Ranker | Edit | Cases | Hit@1 | Hit@3 | Wins / losses | All relevant | Wrong type / cards |
|---|---|---:|---:|---:|---:|---:|---:|
| rules | joint | 63 | 43 → 62 | 50 → 62 | 12 / 0 | 34 → 56 | 64/177 → 10/170 |
| rules | follow | 63 | 43 → 62 | 50 → 62 | 12 / 0 | 34 → 56 | 64/177 → 10/170 |
| rules | short | 63 | 39 → 62 | 48 → 62 | 14 / 0 | 34 → 56 | 68/177 → 10/170 |
| rules | explicit | 21 | 17 → 21 | 18 → 21 | 3 / 0 | 15 → 21 | 13/62 → 0/63 |
| ltr-guarded | joint | 63 | 51 → 62 | 57 → 62 | 6 / 1 | 41 → 56 | 42/177 → 10/170 |
| ltr-guarded | follow | 63 | 51 → 62 | 57 → 62 | 6 / 1 | 41 → 56 | 42/177 → 10/170 |
| ltr-guarded | short | 63 | 51 → 62 | 57 → 62 | 6 / 1 | 40 → 56 | 44/177 → 10/170 |
| ltr-guarded | explicit | 21 | 19 → 21 | 20 → 21 | 1 / 0 | 16 → 21 | 8/62 → 0/63 |

### Earlier follow-ups by photo source

On 126/126 ranker and photo pairs, the legacy rerun exactly reproduced all stored tool names, visual flags and ordered cards from the earlier planner comparison.

| Ranker | Source | Cases | Hit@3 | All relevant | Wrong type / cards |
|---|---|---:|---:|---:|---:|
| rules | catalog | 42 | 36 → 42 | 23 → 42 | 37/125 → 0/126 |
| rules | out of index | 21 | 14 → 20 | 11 → 14 | 27/52 → 10/44 |
| ltr-guarded | catalog | 42 | 38 → 42 | 30 → 42 | 22/125 → 0/126 |
| ltr-guarded | out of index | 21 | 19 → 20 | 11 → 14 | 20/52 → 10/44 |

Legacy → adaptive. Joint sends the photo and edit together. Follow repeats the same words after a bare upload. Short sends a minimal color or price edit. Explicit refers back to the uploaded photo on price edits only. These variants reuse photos and must not be added as independent observations.

All runs retained the visual reference, took the expected route and returned no explicit color or budget violations. Joint and follow returned identical ordered IDs on both policies and both rankers. Joint results on the new test photos also matched the direct retrieval ablation.

The earlier suite contains 42 catalog photos. An unambiguous exact CLIP match can anchor their type. The new suite excludes catalog photos. Prices are simulated and relevance comes from catalog metadata.

[Legacy responses](category-api-legacy.jsonl) · [Adaptive responses](category-api-adaptive.jsonl) · [Ablation](category-test.md)
