# New dialogues after validating price exclusions

32 author-written shopping goals × English and Chinese × direct and conversational wording. All 128 sessions start empty. Only the final request varies within each language pair. The catalog is the same as in development. These are synthetic requests against familiar inventory.

## End-to-end outcomes

Every setup and probe must pass. The scorer checks tool order, returned products, price bounds, context, requested positions and decisions against the actual ranked slate. A clarification can be correct when requested by the label.

| Policy | Sessions | Pass | All 4 variants | Text turns with model | Calls | Fallback or failure | Median text ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 31/128 | 24.2% | 1/32 | 15/236 | 15 | 10 | 23.9 |
| Current rules | 33/128 | 25.8% | 1/32 | 0/236 | 0 | 0 | 22.4 |
| Current selective | 36/128 | 28.1% | 2/32 | 13/236 | 13 | 8 | 23.2 |
| Qwen policy | 61/128 | 47.7% | 7/32 | 235/236 | 235 | 0 | 416.7 |

Rows labeled prior use the saved pre-refactor code. Current rules and current selective use the same backend snapshot as the Qwen policy in this table. The legacy policies use greedy Qwen tool generation with rule recovery when routed to the model. The new policy runs the same frozen Qwen3-0.6B backbone with supervised structured heads. The count comes from a transformer forward hook. It does not count generation tokens, CLIP retrieval or ranker predictions. Model loading is outside timed requests. Latencies are descriptive on this host.

## Paired comparisons

The Qwen policy is the second arm in every pair. Intervals resample goals 10,000 times, keeping all four variants together. These intervals describe variation within this set of hand-authored goals.

| Baseline | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 27 | 34 | 4 | 63 | +23.4 | +11.7 to +35.9 |
| Current rules | 30 | 31 | 3 | 64 | +21.9 | +10.2 to +35.2 |
| Current selective | 32 | 29 | 4 | 63 | +19.5 | +7.8 to +32.0 |

## Breakdown

| Slice | Prior selective | Current rules | Current selective | Qwen policy |
| --- | --- | --- | --- | --- |
| priority | 4/16 | 4/16 | 4/16 | 12/16 |
| dialogue | 2/16 | 2/16 | 2/16 | 12/16 |
| reference | 0/16 | 1/16 | 1/16 | 6/16 |
| compound | 4/16 | 4/16 | 4/16 | 2/16 |
| revision | 2/16 | 2/16 | 2/16 | 2/16 |
| limits | 5/16 | 8/16 | 8/16 | 8/16 |
| recovery | 6/16 | 7/16 | 7/16 | 9/16 |
| indirect | 8/16 | 5/16 | 8/16 | 10/16 |
| en | 16/64 | 18/64 | 19/64 | 29/64 |
| zh | 15/64 | 15/64 | 17/64 | 32/64 |
| direct | 23/64 | 25/64 | 27/64 | 36/64 |
| conversational | 8/64 | 8/64 | 9/64 | 25/64 |

## Decisions and hard limits

| Policy | Final choice sessions | Choice given correct setup | Ask for criterion | Bounds preserved | Cards outside limits |
| --- | --- | --- | --- | --- | --- |
| Prior selective | 9/32 | 9/20 | 0/4 | 88/136 | 9/136 |
| Current rules | 9/32 | 9/20 | 0/4 | 112/136 | 11/136 |
| Current selective | 9/32 | 9/20 | 0/4 | 112/136 | 11/136 |
| Qwen policy | 20/32 | 20/28 | 3/4 | 120/136 | 6/136 |

A correct final choice requires the stated criterion, the exact ordered candidate set and the correct winner. Ties use the user's order. Bound checks use only explicitly annotated protected turns. A turn with missing results can avoid returning an out-of-range card while still failing its task.

## First failure of each missed Qwen session

| ID | Goal | Lang | Style | Turn | Expected | Observed | Missed checks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| g-001 | change-to-review-criterion | en | direct | 2 | choose_product | choose_product | decision |
| g-002 | change-to-review-criterion | en | conversational | 2 | choose_product | choose_product | decision |
| g-015 | ordered-pair-after-inspection | zh | direct | 1 | search_products | search_products | context, constraints |
| g-016 | ordered-pair-after-inspection | zh | conversational | 1 | search_products | search_products | context, constraints |
| g-023 | product-supplied-after-cap | zh | direct | 1 | ask_clarification | ask_clarification | context |
| g-024 | product-supplied-after-cap | zh | conversational | 1 | ask_clarification | ask_clarification | context |
| g-025 | priority-needed-after-new-photo | en | direct | 2 | ask_clarification | ask_clarification | scope, context |
| g-032 | keep-savings-when-repairing | zh | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-035 | later-of-reordered-wristwear | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-036 | later-of-reordered-wristwear | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-037 | neighbors-around-selected-photo | en | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |
| g-038 | neighbors-around-selected-photo | en | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |
| g-039 | neighbors-around-selected-photo | zh | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |
| g-040 | neighbors-around-selected-photo | zh | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards |
| g-045 | compare-after-advancing | en | direct | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-046 | compare-after-advancing | en | conversational | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-047 | compare-after-advancing | zh | direct | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-048 | compare-after-advancing | zh | conversational | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-050 | list-review-and-three-way | en | conversational | 1 | search_products compare_products | search_products → compare_products | context, constraints |
| g-051 | list-review-and-three-way | zh | direct | 1 | search_products compare_products | search_products → compare_products | context |
| g-052 | list-review-and-three-way | zh | conversational | 1 | search_products compare_products | search_products → compare_products | context |
| g-053 | reduce-cap-inspect-last | en | direct | 2 | refine_search get_product_details | refine_search | tool_sequence, reference |
| g-054 | reduce-cap-inspect-last | en | conversational | 2 | refine_search get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints, protected |
| g-055 | reduce-cap-inspect-last | zh | direct | 2 | refine_search get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints, protected |
| g-056 | reduce-cap-inspect-last | zh | conversational | 2 | refine_search get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints, protected |
| g-057 | new-photo-pair-and-rate | en | direct | 2 | refine_search choose_product | search_products → choose_product | tool_sequence, context |
| g-058 | new-photo-pair-and-rate | en | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-060 | new-photo-pair-and-rate | zh | conversational | 2 | refine_search choose_product | search_products → ask_clarification | tool_sequence, decision, context |
| g-061 | choose-after-new-chapter | en | direct | 2 | search_products choose_product | search_products | tool_sequence, decision |
| g-062 | choose-after-new-chapter | en | conversational | 2 | search_products choose_product | search_products | tool_sequence, decision |
| g-063 | choose-after-new-chapter | zh | direct | 2 | search_products choose_product | search_products → choose_product | decision |
| g-064 | choose-after-new-chapter | zh | conversational | 2 | search_products choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-065 | negate-after-cap | en | direct | 2 | refine_search | refine_search | context, constraints |
| g-066 | negate-after-cap | en | conversational | 2 | refine_search | refine_search | context, constraints |
| g-068 | negate-after-cap | zh | conversational | 2 | refine_search | refine_search | context, constraints |
| g-069 | carry-the-filters-to-wristwear | en | direct | 2 | search_products | search_products | context, constraints |
| g-070 | carry-the-filters-to-wristwear | en | conversational | 2 | search_products | search_products | context, constraints, protected, outside |
| g-071 | carry-the-filters-to-wristwear | zh | direct | 2 | search_products | refine_search | tool_sequence |
| g-072 | carry-the-filters-to-wristwear | zh | conversational | 2 | search_products | search_products | context, constraints, protected, outside |
| g-073 | drop-only-stock-restriction | en | direct | 2 | refine_search | refine_search | context |
| g-074 | drop-only-stock-restriction | en | conversational | 2 | refine_search | refine_search | context |
| g-075 | drop-only-stock-restriction | zh | direct | 2 | refine_search | refine_search | context |
| g-076 | drop-only-stock-restriction | zh | conversational | 2 | refine_search | search_products | tool_sequence, context, cards, constraints |
| g-077 | adjust-both-ends-at-once | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-078 | adjust-both-ends-at-once | en | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-080 | adjust-both-ends-at-once | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-082 | upper-limit-after-lower | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-084 | upper-limit-after-lower | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-086 | expense-policy-limit | en | conversational | 1 | search_products | search_products | context, constraints, protected, outside |
| g-089 | clear-low-price-exclusion | en | direct | 1 | search_products | search_products | context, constraints, protected, outside |
| g-090 | clear-low-price-exclusion | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-091 | clear-low-price-exclusion | zh | direct | 1 | search_products | search_products | context, constraints, protected, outside |
| g-092 | clear-low-price-exclusion | zh | conversational | 1 | search_products | search_products | context, constraints, protected, outside |
| g-094 | exact-allowance-and-shade | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-098 | fallback-on-unusual-shade | en | conversational | 1 | search_products try_alternative | search_products | tool_sequence, observations, context |
| g-100 | fallback-on-unusual-shade | zh | conversational | 1 | search_products try_alternative | search_products | tool_sequence, observations |
| g-102 | accept-cuff-link-price-only | en | conversational | 2 | refine_search | refine_search | context, cards, constraints |
| g-103 | accept-cuff-link-price-only | zh | direct | 1 | search_products | search_products | context |
| g-104 | accept-cuff-link-price-only | zh | conversational | 1 | search_products | search_products | context |
| g-105 | reconsider-rather-than-approve | en | direct | 2 | ask_clarification | refine_search | tool_sequence, context, no_match |
| g-106 | reconsider-rather-than-approve | en | conversational | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| g-121 | short-sleeved-crew | en | direct | 1 | search_products | search_products | intent |
| g-122 | short-sleeved-crew | en | conversational | 1 | search_products | search_products | intent |
| g-123 | short-sleeved-crew | zh | direct | 1 | search_products | search_products | intent |
| g-124 | short-sleeved-crew | zh | conversational | 1 | search_products | search_products | intent |
| g-125 | zip-through-outdoor-layer | en | direct | 1 | search_products | search_products | intent |
| g-126 | zip-through-outdoor-layer | en | conversational | 1 | search_products | search_products | intent |
