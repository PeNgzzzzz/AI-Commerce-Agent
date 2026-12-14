# Photo editing through the shopping API

Each cell compares commit `4177e89` with the revised local planner. The same CLIP indexes, ranker and image files were used. Each variant starts a fresh session.

| Ranker | Edit | Cases | Expected route | Asked again | Hit@3 | All returned cards relevant | Wrong type / cards |
|---|---|---:|---:|---:|---:|---:|---:|
| rules | joint | 63 | 63 → 63 | 0 → 0 | 50 → 50 | 34 → 34 | 64/177 → 64/177 |
| rules | follow | 63 | 42 → 63 | 21 → 0 | 29 → 50 | 19 → 34 | 57/115 → 64/177 |
| rules | short | 63 | 63 → 63 | 0 → 0 | 48 → 48 | 34 → 34 | 68/177 → 68/177 |
| rules | explicit | 21 | 0 → 21 | 21 → 0 | 0 → 18 | 0 → 15 | 0/0 → 13/62 |
| ltr-guarded | joint | 63 | 63 → 63 | 0 → 0 | 57 → 57 | 41 → 41 | 42/177 → 42/177 |
| ltr-guarded | follow | 63 | 42 → 63 | 21 → 0 | 37 → 57 | 25 → 41 | 33/115 → 42/177 |
| ltr-guarded | short | 63 | 63 → 63 | 0 → 0 | 57 → 57 | 40 → 40 | 44/177 → 44/177 |
| ltr-guarded | explicit | 21 | 0 → 21 | 21 → 0 | 0 → 20 | 0 → 16 | 0/0 → 8/62 |

Joint sends the photo and the original query together. Follow sends the identical words after an image-only upload. Short uses only the requested color or price. Explicit names the uploaded photo in a single budget template. The explicit rows reuse the 21 budget cases.

A hit needs one relevant card. The stricter metric needs at least one card and no irrelevant cards. A clarification scores zero for immediate retrieval. The expected route retains a visual reference and runs search_multimodal (joint) or refine_search (other variants).

The evaluation uses 63 existing test edits as regression cases, including 21 out-of-index photos. Uploads carry no catalog ID. The offline ranker comparison excludes known references. Metadata judgments and simulated prices do not measure shopper outcomes.

## Paired follow-up results

| Ranker | Gained hits | Lost hits | Out-of-index Hit@3 | Same joint/follow order | Explicit color or price violations |
|---|---:|---:|---:|---:|---:|
| rules | 21 | 0 | 13/21 → 14/21 | 63/63 | 0/177 |
| ltr-guarded | 21 | 1 | 18/21 → 19/21 | 63/63 | 0/177 |

- rules retained the original route and ordered cards on 63/63 joint requests and 63/63 short edits.
- ltr-guarded retained the original route and ordered cards on 63/63 joint requests and 63/63 short edits.

## Revised follow-ups by photo source and edit

Each edit contributes to one source row and one edit row per ranker.

| Ranker | Group | Hit@1 | Hit@3 | All returned cards relevant | Wrong type / cards |
|---|---|---:|---:|---:|---:|
| rules | catalog | 30/42 | 36/42 | 23/42 | 37/125 |
| rules | out of index | 13/21 | 14/21 | 11/21 | 27/52 |
| rules | color | 26/42 | 31/42 | 19/42 | 52/115 |
| rules | price | 17/21 | 19/21 | 15/21 | 12/62 |
| ltr-guarded | catalog | 36/42 | 38/42 | 30/42 | 22/125 |
| ltr-guarded | out of index | 15/21 | 19/21 | 11/21 | 20/52 |
| ltr-guarded | color | 31/42 | 37/42 | 25/42 | 34/115 |
| ltr-guarded | price | 20/21 | 20/21 | 16/21 | 8/62 |

[Original responses](agent-photos-before.jsonl) · [Revised responses](agent-photos.jsonl)
