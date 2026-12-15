# Basket completion · UCI Online Retail

How well can the other items in a purchase be predicted after revealing one SKU? This is an offline co-purchase task. It has no fashion labels, total budgets or actual browsing events.

For each shopper use the first basket of each evaluation window if it contains at least two distinct SKUs. Reveal one uniformly sampled SKU. Hide all others, including previously unseen targets. Rank the entire pre-cutoff catalog except the revealed item. No future transaction enters any feature.

September selects **Item weight 0.5** by nDCG@10 across 1,225 eligible shoppers. Keep that weight in November and December 1–7. Refresh features as of the start of each month.

| Policy | September nDCG | November nDCG | Recall@10 | Hit@10 | December nDCG |
|---|---:|---:|---:|---:|---:|
| Popular | 0.0916 | 0.0970 | 0.0446 | 0.5047 | 0.1132 |
| Repeat | 0.2497 | 0.2394 | 0.1409 | 0.7175 | 0.2999 |
| Current item | 0.2068 | 0.1868 | 0.0991 | 0.6279 | 0.1869 |
| Item weight 0.25 | 0.2846 | 0.2631 | 0.1581 | 0.7486 | 0.3162 |
| Item weight 0.5 | 0.2897 | 0.2715 | 0.1602 | 0.7922 | 0.3041 |
| Item weight 0.75 | 0.2304 | 0.2039 | 0.1111 | 0.6546 | 0.2078 |
| Shuffled item | 0.0276 | 0.0272 | 0.0107 | 0.1456 | 0.0252 |
| Shuffled weight 0.5 | 0.1686 | 0.1618 | 0.0952 | 0.5843 | 0.2034 |

## Does the observed item help?

Paired nDCG@10 changes and 95% intervals use 2,000 bootstrap samples of shoppers within each window.

### November · 1,607 shoppers, 316 without history

- Current item − Popular · +0.0898 [+0.0782, +0.1011]
- Current item − Shuffled item · +0.1596 [+0.1494, +0.1705]
- Item weight 0.5 − Repeat · +0.0321 [+0.0235, +0.0408]
- Item weight 0.5 − Current item · +0.0846 [+0.0762, +0.0930]
- Item weight 0.5 − Shuffled weight 0.5 · +0.1097 [+0.1014, +0.1185]

### December 1–7 · 492 shoppers, 33 without history

- Current item − Popular · +0.0737 [+0.0510, +0.0966]
- Current item − Shuffled item · +0.1617 [+0.1412, +0.1838]
- Item weight 0.5 − Repeat · +0.0042 [-0.0100, +0.0195]
- Item weight 0.5 − Current item · +0.1172 [+0.1004, +0.1342]
- Item weight 0.5 − Shuffled weight 0.5 · +0.1007 [+0.0852, +0.1165]

## Protocol

- Use the [same snapshots and cleaning](retail.md) as the next-basket experiment. Popularity counts baskets in the last 30 days. Repeat counts previous baskets from the shopper. Current item uses historical SKU co-occurrence cosine with the denominator increased by five.
- Convert positive repeat and similarity scores separately to 10 / (10 + zero-based rank). Blend the two by the stated item weight. Break ties by recent popularity and then SKU. An unknown observed SKU has no item signal. The shuffled control substitutes another shopper’s revealed item within the same window while still excluding the actual revealed item from recommendations.
- Each [observation](basket-completion.jsonl) stores history and anchor-availability flags, hidden counts and ten-bit hit masks. Verification rescores the masks. Fresh inference requires the original archive.
- Source · Daqing Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Results are derived from historical baskets and cannot establish fashion compatibility, conversion or causal effects.
