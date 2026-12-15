# Next-basket recommendation on UCI Online Retail

Source · Daqing Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This report publishes derived aggregate metrics and anonymous hit positions. The underlying archive remains local.

Of 541,909 lines, 396,337 pass the sale filter. They form 18,310 baskets for 4,334 shoppers. Require numeric customer and invoice, positive quantity and unit price, and a five-digit stock code with up to two optional letters. Merge invoices within the same customer-minute and count each SKU once. Returns are excluded. These are purchases from a UK retailer with many wholesale buyers. They supply no fashion feedback or click labels.

## Temporal protocol

At midnight on the first day of each month, freeze the historical catalog and all features. Predict each active shopper’s first basket during that month. Include future-only items in the recall and ideal-DCG denominators. Compute binary nDCG and recall per shopper, then average. Warm shoppers have at least one earlier basket. The task is conditional on purchasing during the month.

| Month | Role | Earlier baskets | Available SKUs | Ranking groups |
|---|---|---:|---:|---:|
| 2011-04 | Fit | 4,670 | 2,877 | 849 |
| 2011-06 | Fit | 7,351 | 3,108 | 987 |
| 2011-08 | Fit | 10,043 | 3,332 | 930 |
| 2011-09 | Validation | 11,306 | 3,388 | 1,259 |
| 2011-11 | Test | 14,909 | 3,607 | 1,660 |
| 2011-12 | Audit · first 7 days | 17,538 | 3,651 | 515 |

Each main training group ranks the full historical catalog. Skip groups with no known positive. The sampled diagnostic uses the same history features with known positives, previous purchases, the 64 most popular items and 192 random items. Every evaluation ranks the full historical catalog. All LambdaMART models use 48 trees and seed 731. No user or product identifier enters the features. Global features use historical frequency, age and price. History adds purchase counts, rates and price affinity. Recency adds the latest basket, time since last purchase and 30-day half-life counts. Neighbors adds historical basket cosine with a zero diagonal and shrinkage of 5. Ties use 30-day basket frequency, then SKU.

Select **neighbors** on validation warm nDCG@10. The negative control permutes histories among warm shoppers in the same prior basket-count stratum (1, 2, 3, 4 or 5+). The donor differs for every warm shopper. Cold inputs remain unchanged.

The initial sampled run underperformed the repeat baseline. September and November results were inspected before adding full-catalog training. The December 1–7 audit was reserved for the revised protocol. No parameters were fitted on these later months.

## Held-out month

The test covers 1,337 returning and 323 first-time shoppers. 232 of 41,347 target items were unavailable at the cutoff.

| Policy | Valid warm nDCG@10 | Test warm nDCG@10 | Warm Recall@10 | Warm Hit@10 | Cold nDCG@10 | All nDCG@10 |
|---|---:|---:|---:|---:|---:|---:|
| 30-day popularity | 0.0989 | 0.1042 | 0.0525 | 0.5280 | 0.0876 | 0.1010 |
| Repeat count | 0.3226 | 0.2956 | 0.1842 | 0.7996 | 0.0876 | 0.2551 |
| Decayed repeats | 0.3053 | 0.2809 | 0.1769 | 0.7651 | 0.0876 | 0.2433 |
| Item–item cosine | 0.2095 | 0.1790 | 0.0953 | 0.5797 | 0.0876 | 0.1612 |
| Sampled · global + history | 0.2786 | 0.2711 | 0.1532 | 0.7539 | 0.0374 | 0.2256 |
| LambdaMART · global | 0.0900 | 0.0933 | 0.0521 | 0.5423 | 0.0868 | 0.0920 |
| + purchase history | 0.3216 | 0.3037 | 0.1882 | 0.8040 | 0.0849 | 0.2611 |
| + recency | 0.3237 | 0.3094 | 0.1918 | 0.8227 | 0.0854 | 0.2658 |
| + basket neighbors | 0.3246 | 0.3096 | 0.1927 | 0.8085 | 0.0907 | 0.2670 |
| Selected · shuffled history | 0.0472 | 0.0507 | 0.0240 | 0.2939 | 0.0907 | 0.0585 |

### Paired changes in test warm nDCG@10

Percentile 95% intervals resample shoppers in pairs 2,000 times. These descriptive intervals condition on this month and the fitted models.

- neighbors − popular · +0.2054 [+0.1908, +0.2200]
- neighbors − repeat · +0.0140 [+0.0086, +0.0194]
- neighbors − shuffled · +0.2589 [+0.2445, +0.2724]
- history − sampled · +0.0326 [+0.0270, +0.0388]
- history − global · +0.2104 [+0.1967, +0.2242]
- decay − history · +0.0058 [+0.0025, +0.0093]
- neighbors − decay · +0.0002 [-0.0038, +0.0039]

### What changed for returning shoppers?

Recall uses the same top ten. Separate denominators count only shoppers with at least one corresponding target. The last column includes warm shoppers absent as training-group owners, even if their earlier baskets contributed to aggregate statistics.

| Policy | Repeat recall | First-purchase recall | nDCG@10 for shoppers absent from fit |
|---|---:|---:|---:|
| 30-day popularity | 0.0766 | 0.0333 | 0.1019 |
| Repeat count | 0.4323 | 0.0006 | 0.2849 |
| Decayed repeats | 0.4121 | 0.0006 | 0.2704 |
| Item–item cosine | 0.1727 | 0.0310 | 0.1679 |
| Sampled · global + history | 0.3171 | 0.0076 | 0.2388 |
| LambdaMART · global | 0.0815 | 0.0309 | 0.0934 |
| + purchase history | 0.4411 | 0.0021 | 0.2926 |
| + recency | 0.4544 | 0.0009 | 0.2931 |
| + basket neighbors | 0.4470 | 0.0028 | 0.2975 |
| Selected · shuffled history | 0.0330 | 0.0128 | 0.0474 |

Repeat, first-purchase and absent-from-fit group sizes are 1,220, 1,213 and 502. These groups can overlap.

## Forward audit · December 1–7

479 returning shoppers. Same training snapshots and validation-selected policy. Features advance to midnight on December 1. This short holiday window may differ from November.

| Policy | Warm nDCG@10 | Warm Recall@10 | Warm Hit@10 |
|---|---:|---:|---:|
| 30-day popularity | 0.1175 | 0.0544 | 0.5532 |
| Repeat count | 0.3279 | 0.2173 | 0.8184 |
| Decayed repeats | 0.3181 | 0.2177 | 0.8163 |
| Item–item cosine | 0.1888 | 0.1102 | 0.5804 |
| Sampled · global + history | 0.3227 | 0.2028 | 0.8100 |
| LambdaMART · global | 0.0683 | 0.0394 | 0.4927 |
| + purchase history | 0.3463 | 0.2272 | 0.8413 |
| + recency | 0.3480 | 0.2298 | 0.8455 |
| + basket neighbors | 0.3448 | 0.2296 | 0.8351 |
| Selected · shuffled history | 0.0600 | 0.0302 | 0.3194 |

Selected − repeat, paired nDCG@10 change · +0.0169 [+0.0055, +0.0280]

## Exploratory follow-up · two slots for discovery

After inspecting the repeat and first-purchase split, keep the first eight results and fill the last two with the most popular unseen products from the previous 30 days. This post-hoc check uses returning November shoppers only. It does not affect selection or the forward audit.

| Policy | nDCG@10 | Repeat recall | First-purchase recall |
|---|---:|---:|---:|
| neighbors | 0.3096 | 0.4470 | 0.0028 |
| discovery | 0.2891 | 0.3836 | 0.0114 |

Run `make download-retail eval-retail` to recompute. `make verify-personalization` rebuilds this table from anonymous bit masks. The evaluation cannot establish click-through, conversion, causal lift or a benefit to the fashion agent.
