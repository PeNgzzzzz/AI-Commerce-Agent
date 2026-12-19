# Replaying the five development suites

Each replay follows inspection of the original results. A–E share the same trained heads. F adds training examples and updates validation. The frozen Qwen backbone, ranker and scorer are unchanged. The [final suite](../final/scores.md) uses new requests on version F.

| Suite and version | Sessions | Forwards | Budget questions | Bounds preserved | Turns outside bounds |
| --- | --- | --- | --- | --- | --- |
| A · first attempt | 143/256 | 446 | 12 | 120/136 | 4/136 |
| A · replay with B | 144/256 | 446 | 22 | 119/136 | 0/136 |
| A · replay with C | 144/256 | 446 | 21 | 119/136 | 1/136 |
| A · replay with D | 144/256 | 446 | 26 | 121/136 | 0/136 |
| A · replay with E | 144/256 | 446 | 26 | 121/136 | 0/136 |
| A · replay with F | 149/256 | 446 | 25 | 121/136 | 0/136 |
| B · first attempt | 73/128 | 209 | 12 | 119/136 | 3/136 |
| B · replay with C | 76/128 | 209 | 9 | 125/136 | 0/136 |
| B · replay with D | 76/128 | 209 | 9 | 125/136 | 0/136 |
| B · replay with E | 76/128 | 209 | 9 | 125/136 | 0/136 |
| B · replay with F | 72/128 | 209 | 11 | 125/136 | 0/136 |
| C · first attempt | 61/128 | 235 | 13 | 120/136 | 6/136 |
| C · replay with D | 61/128 | 235 | 19 | 122/136 | 0/136 |
| C · replay with E | 61/128 | 235 | 19 | 122/136 | 0/136 |
| C · replay with F | 57/128 | 235 | 20 | 122/136 | 0/136 |
| D · first attempt | 58/128 | 208 | 23 | 119/136 | 2/136 |
| D · replay with E | 58/128 | 208 | 25 | 119/136 | 0/136 |
| D · replay with F | 57/128 | 208 | 25 | 118/136 | 0/136 |
| E · first attempt | 27/64 | 100 | 13 | 85/104 | 2/104 |
| E · replay with F | 28/64 | 100 | 17 | 85/104 | 0/104 |

Budget questions count all responses with a pending budget clarification. A question can prevent a price violation and still fail the requested action. A stricter or equal stored limit passes the preservation check. The episode also requires exact filters.

## Sessions with a pass change or a price violation

| ID | Goal | A · first attempt | A · replay with B | A · replay with C | A · replay with D | A · replay with E | A · replay with F | Turns outside bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| g-002 | sandal-trip-spending | pass | pass | pass | pass | pass | turn 2 · ask_clarification · product | 0 → 0 → 0 → 0 → 0 → 0 |
| g-008 | wrist-by-reception | turn 2 · choose_product · no question | turn 2 · choose_product · no question | turn 2 · choose_product · no question | turn 2 · choose_product · no question | turn 2 · choose_product · no question | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-021 | carry-two-before-cost | turn 3 · choose_product · no question | turn 3 · choose_product · no question | turn 3 · choose_product · no question | turn 3 · choose_product · no question | turn 3 · choose_product · no question | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-022 | carry-two-before-cost | pass | pass | pass | pass | pass | turn 3 · choose_product · no question | 0 → 0 → 0 → 0 → 0 → 0 |
| g-040 | uncertain-priority-photo | turn 2 · ask_clarification · priority | turn 2 · ask_clarification · priority | turn 2 · ask_clarification · priority | turn 2 · ask_clarification · priority | turn 2 · ask_clarification · priority | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-045 | no-goal-after-comparison | turn 3 · ask_clarification · priority | turn 3 · ask_clarification · priority | turn 3 · ask_clarification · priority | turn 3 · ask_clarification · priority | turn 3 · ask_clarification · priority | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-061 | change-mind-about-rating | turn 3 · choose_product · no question | turn 3 · choose_product · no question | turn 3 · choose_product · no question | turn 3 · choose_product · no question | turn 3 · choose_product · no question | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-088 | lower-than-focus-no-resort | pass | pass | pass | pass | pass | turn 2 · search_products → get_product_details · no question | 0 → 0 → 0 → 0 → 0 → 0 |
| g-092 | photo-neighbor-no-self | pass | pass | pass | pass | pass | turn 2 · show_more · no question | 0 → 0 → 0 → 0 → 0 → 0 |
| g-094 | overflow-no-fabricated-product | pass | pass | pass | pass | pass | turn 2 · refine_search → ask_clarification · details | 0 → 0 → 0 → 0 → 0 → 0 |
| g-103 | dress-cap-plus-choice | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-107 | duffel-combined-compare | turn 1 · search_products → ask_clarification · compare | turn 1 · search_products → ask_clarification · compare | turn 1 · search_products → ask_clarification · compare | turn 1 · search_products → ask_clarification · compare | turn 1 · search_products → ask_clarification · compare | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-108 | duffel-combined-compare | turn 1 · search_products → compare_products · no question | turn 1 · search_products → compare_products · no question | turn 1 · search_products → compare_products · no question | turn 1 · search_products → compare_products · no question | turn 1 · search_products → compare_products · no question | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-117 | edit-then-two-best | turn 2 · ask_clarification · product | turn 2 · ask_clarification · product | turn 2 · ask_clarification · product | turn 2 · ask_clarification · product | turn 2 · ask_clarification · product | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-121 | filter-then-best-cost | turn 2 · ask_clarification · product | turn 2 · ask_clarification · product | turn 2 · ask_clarification · product | turn 2 · ask_clarification · product | turn 2 · ask_clarification · product | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-122 | filter-then-best-cost | turn 2 · choose_product · no question | turn 2 · choose_product · no question | turn 2 · choose_product · no question | turn 2 · choose_product · no question | turn 2 · choose_product · no question | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-140 | remove-one-dimension | turn 2 · refine_search · no question | pass | pass | pass | pass | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-145 | stock-after-color | pass | pass | pass | pass | pass | turn 2 · ask_clarification · product | 0 → 0 → 0 → 0 → 0 → 0 |
| g-153 | photo-monetary-edit | pass | pass | pass | pass | pass | turn 2 · search_products · no question | 0 → 0 → 0 → 0 → 0 → 0 |
| g-162 | penny-below | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | 1 → 0 → 0 → 0 → 0 → 0 |
| g-164 | penny-below | pass | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 0 → 0 → 0 → 0 → 0 → 0 |
| g-170 | floor-stocked-gloves | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | 1 → 0 → 0 → 0 → 0 → 0 |
| g-172 | floor-stocked-gloves | turn 1 · search_products · no question | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 1 → 0 → 0 → 0 → 0 → 0 |
| g-178 | inclusive-narrow-window | turn 1 · ask_clarification · budget | pass | pass | pass | pass | pass | 0 → 0 → 0 → 0 → 0 → 0 |
| g-180 | inclusive-narrow-window | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · search_products · no question | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 0 → 0 → 1 → 0 → 0 → 0 |
| g-188 | no-black-with-strict-cap | pass | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 0 → 0 → 0 → 0 → 0 → 0 |
| g-192 | exclusive-floor-no-ceiling | turn 1 · search_products · no question | pass | pass | pass | pass | pass | 1 → 0 → 0 → 0 → 0 → 0 |
| g-209 | clarify-not-accept | turn 2 · refine_search · relax_budget | turn 2 · refine_search · relax_budget | turn 2 · refine_search · relax_budget | turn 2 · refine_search · relax_budget | turn 2 · refine_search · relax_budget | pass | 0 → 0 → 0 → 0 → 0 → 0 |

| ID | Goal | B · first attempt | B · replay with C | B · replay with D | B · replay with E | B · replay with F | Turns outside bounds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| g-022 | resolve-in-favor-of-savings | pass | pass | pass | pass | turn 3 · ask_clarification · budget | 0 → 0 → 0 → 0 → 0 |
| g-063 | price-of-top-shoe | pass | pass | pass | pass | turn 1 · search_products → ask_clarification · compare | 0 → 0 → 0 → 0 → 0 |
| g-076 | unseen-jeans-within-budget | turn 2 · ask_clarification · priority | turn 2 · ask_clarification · priority | turn 2 · ask_clarification · priority | turn 2 · ask_clarification · priority | pass | 0 → 0 → 0 → 0 → 0 |
| g-081 | negative-upper-dress | turn 1 · search_products · no question | pass | pass | pass | pass | 1 → 0 → 0 → 0 → 0 |
| g-083 | negative-upper-dress | turn 1 · ask_clarification · budget | pass | pass | pass | pass | 0 → 0 → 0 → 0 → 0 |
| g-089 | exclude-low-end-stock | turn 1 · search_products · no question | pass | pass | pass | pass | 1 → 0 → 0 → 0 → 0 |
| g-090 | exclude-low-end-stock | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | turn 1 · search_products · no question | 1 → 0 → 0 → 0 → 0 |
| g-104 | what-could-change | pass | pass | pass | pass | turn 2 · refine_search · relax_budget | 0 → 0 → 0 → 0 → 0 |
| g-107 | refuse-higher-bill | pass | pass | pass | pass | turn 2 · ask_clarification · relax_budget | 0 → 0 → 0 → 0 → 0 |
| g-108 | refuse-higher-bill | pass | pass | pass | pass | turn 2 · ask_clarification · relax_budget | 0 → 0 → 0 → 0 → 0 |

| ID | Goal | C · first attempt | C · replay with D | C · replay with E | C · replay with F | Turns outside bounds |
| --- | --- | --- | --- | --- | --- | --- |
| g-006 | omit-the-middle-match | pass | pass | pass | turn 2 · choose_product · no question | 0 → 0 → 0 → 0 |
| g-011 | return-to-the-whole-list | pass | pass | pass | turn 2 · refine_search → compare_products · no question | 0 → 0 → 0 → 0 |
| g-012 | return-to-the-whole-list | pass | pass | pass | turn 2 · refine_search → compare_products · no question | 0 → 0 → 0 → 0 |
| g-026 | priority-needed-after-new-photo | pass | pass | pass | turn 2 · ask_clarification · priority | 0 → 0 → 0 → 0 |
| g-028 | priority-needed-after-new-photo | pass | pass | pass | turn 2 · ask_clarification · priority | 0 → 0 → 0 → 0 |
| g-057 | new-photo-pair-and-rate | turn 2 · search_products → choose_product · no question | turn 2 · search_products → choose_product · no question | turn 2 · search_products → choose_product · no question | pass | 0 → 0 → 0 → 0 |
| g-070 | carry-the-filters-to-wristwear | turn 2 · search_products · no question | turn 2 · ask_clarification · budget | turn 2 · ask_clarification · budget | turn 2 · ask_clarification · budget | 1 → 0 → 0 → 0 |
| g-072 | carry-the-filters-to-wristwear | turn 2 · search_products · no question | turn 2 · ask_clarification · budget | turn 2 · ask_clarification · budget | turn 2 · ask_clarification · budget | 1 → 0 → 0 → 0 |
| g-086 | expense-policy-limit | turn 1 · search_products · no question | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 1 → 0 → 0 → 0 |
| g-089 | clear-low-price-exclusion | turn 1 · search_products · no question | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 1 → 0 → 0 → 0 |
| g-091 | clear-low-price-exclusion | turn 1 · search_products · no question | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 1 → 0 → 0 → 0 |
| g-092 | clear-low-price-exclusion | turn 1 · search_products · no question | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 1 → 0 → 0 → 0 |

| ID | Goal | D · first attempt | D · replay with E | D · replay with F | Turns outside bounds |
| --- | --- | --- | --- | --- | --- |
| g-001 | honor-latest-comparison | pass | pass | turn 4 · choose_product · no question | 0 → 0 → 0 |
| g-048 | use-photo-to-find-a-specific-look | pass | pass | turn 2 · ask_clarification · compare | 0 → 0 → 0 |
| g-053 | query-opposite-positions | turn 1 · search_products · no question | turn 1 · search_products · no question | pass | 0 → 0 → 0 |
| g-060 | material-of-new-middle | turn 1 · search_products → ask_clarification · details | turn 1 · search_products → ask_clarification · details | pass | 0 → 0 → 0 |
| g-076 | retain-ceiling-during-switch | turn 2 · ask_clarification · budget | turn 2 · ask_clarification · budget | pass | 0 → 0 → 0 |
| g-078 | deeper-with-two-filters | pass | pass | turn 2 · compare_products · no question | 0 → 0 → 0 |
| g-090 | premium-belt-no-low-prices | turn 1 · search_products · no question | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 1 → 0 → 0 |
| g-096 | sandal-budget-between-neighbors | turn 1 · search_products · no question | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 1 → 0 → 0 |
| g-100 | stocked-choice-keeps-priority | pass | pass | turn 1 · ask_clarification · budget | 0 → 0 → 0 |

| ID | Goal | E · first attempt | E · replay with F | Turns outside bounds |
| --- | --- | --- | --- | --- |
| g-018 | upper-inclusive-earring | turn 1 · search_products · no question | turn 1 · ask_clarification · budget | 1 → 0 |
| g-047 | no-budget-bump-on-available-wallet | turn 1 · ask_clarification · budget | turn 1 · ask_clarification · budget | 1 → 0 |
| g-058 | compared-available-better-value | turn 3 · choose_product · no question | pass | 0 → 0 |
