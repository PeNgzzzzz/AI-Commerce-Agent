# Category pairs outside the active training context

This additional test is separate from the [main study](../README.md). For each synthetic training row we took the union of the active category and all category names detected in the request. We excluded every unordered pair in any such union and every pair present in the filter labels of a single earlier evaluation goal, including the main and routing sets. All 17 remaining pairs are [included](../../../retention_pairs.jsonl). The lexical check expands broad family names and can miss paraphrases. All 17 pairs occur if we also include randomly sampled inactive categories in training. No product category is new.

Each dialogue starts by choosing in category A, borrows one filter for B, chooses by the other criterion, changes page and returns to A. The last turn asks for A’s earlier criterion after it has left the transcript. The first four columns count complete prefixes once per pair and language. Only the last request has two phrasings. The final column counts complete sessions with both phrasings scored separately.

| Policy | Initial choice (2) | Transfer (3) | Detour (11) | Return (12) | Full (13) |
| --- | --- | --- | --- | --- | --- |
| sixth-context | 19/34 | 0/34 | 0/34 | 0/34 | 0/68 |
| seventh-context | 29/34 | 29/34 | 18/34 | 17/34 | 24/68 |
| context | 29/34 | 29/34 | 23/34 | 19/34 | 32/68 |
| without-history | 29/34 | 29/34 | 23/34 | 19/34 | 0/68 |

The without-history control hides the model’s history on the last turn. The executor keeps its full state. The full policy gained 11 sessions and lost 3 against the seventh policy. The paired change was +11.8 pp (95% interval -1.5 to +25.0 pp across 17 pairs). This sample uses a single action sequence. Its results describe that particular stress test.

## Complete sessions per category pair

| Pair | sixth-context | seventh-context | context | without-history |
| --- | --- | --- | --- | --- |
| tshirts-boxers | 0/4 | 2/4 | 3/4 | 0/4 |
| salwar-churidar | 0/4 | 0/4 | 0/4 | 0/4 |
| lounge_shorts-dupatta | 0/4 | 0/4 | 2/4 | 0/4 |
| ring-dupatta | 0/4 | 2/4 | 3/4 | 0/4 |
| dupatta-track_pants | 0/4 | 2/4 | 2/4 | 0/4 |
| handbags-mufflers | 0/4 | 2/4 | 4/4 | 0/4 |
| heels-sarees | 0/4 | 0/4 | 0/4 | 0/4 |
| innerwear_vests-salwar | 0/4 | 1/4 | 1/4 | 0/4 |
| jeans-night_suits | 0/4 | 1/4 | 0/4 | 0/4 |
| jewellery_set-sports_shoes | 0/4 | 1/4 | 3/4 | 0/4 |
| tunics-jewellery_set | 0/4 | 2/4 | 2/4 | 0/4 |
| kurtas-nightdress | 0/4 | 0/4 | 0/4 | 0/4 |
| laptop_bag-nightdress | 0/4 | 3/4 | 4/4 | 0/4 |
| mufflers-track_pants | 0/4 | 2/4 | 2/4 | 0/4 |
| night_suits-stockings | 0/4 | 0/4 | 2/4 | 0/4 |
| shoe_accessories-ring | 0/4 | 4/4 | 4/4 | 0/4 |
| sunglasses-trunk | 0/4 | 2/4 | 0/4 | 0/4 |
