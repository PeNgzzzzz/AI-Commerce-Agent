# Broad test with clarification for ambiguous budgets

32 author-written shopping goals × English and Chinese × direct and conversational wording. All 128 sessions start empty. Only the final request varies within each language pair. The catalog is the same as in development. These are synthetic requests against familiar inventory.

## End-to-end outcomes

Every setup and probe must pass. The scorer checks tool order, returned products, price bounds, context, requested positions and decisions against the actual ranked slate. A clarification can be correct when requested by the label.

| Policy | Sessions | Pass | All 4 variants | Text turns with model | Calls | Fallback or failure | Median text ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 25/128 | 19.5% | 0/32 | 16/212 | 16 | 11 | 21.7 |
| Current rules | 31/128 | 24.2% | 0/32 | 0/212 | 0 | 0 | 22.1 |
| Current selective | 32/128 | 25.0% | 0/32 | 15/212 | 15 | 10 | 22.7 |
| Qwen policy | 58/128 | 45.3% | 2/32 | 208/212 | 208 | 0 | 162.5 |

Rows labeled prior use the saved pre-refactor code. Current rules and current selective use the same backend snapshot as the Qwen policy in this table. The legacy policies use greedy Qwen tool generation with rule recovery when routed to the model. The new policy runs the same frozen Qwen3-0.6B backbone with supervised structured heads. The count comes from a transformer forward hook. It does not count generation tokens, CLIP retrieval or ranker predictions. Model loading is outside timed requests. Latencies are descriptive on this host.

## Paired comparisons

The Qwen policy is the second arm in every pair. Intervals resample goals 10,000 times, keeping all four variants together. These intervals describe variation within this set of hand-authored goals.

| Baseline | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 21 | 37 | 4 | 66 | +25.8 | +14.8 to +36.7 |
| Current rules | 26 | 32 | 5 | 65 | +21.1 | +9.4 to +32.8 |
| Current selective | 27 | 31 | 5 | 65 | +20.3 | +8.6 to +32.0 |

## Breakdown

| Slice | Prior selective | Current rules | Current selective | Qwen policy |
| --- | --- | --- | --- | --- |
| priority | 0/16 | 0/16 | 0/16 | 6/16 |
| dialogue | 2/16 | 5/16 | 5/16 | 9/16 |
| reference | 3/16 | 3/16 | 3/16 | 7/16 |
| compound | 6/16 | 6/16 | 6/16 | 5/16 |
| revision | 2/16 | 2/16 | 2/16 | 5/16 |
| limits | 5/16 | 9/16 | 9/16 | 9/16 |
| recovery | 3/16 | 3/16 | 3/16 | 8/16 |
| indirect | 4/16 | 3/16 | 4/16 | 9/16 |
| en | 14/64 | 16/64 | 16/64 | 34/64 |
| zh | 11/64 | 15/64 | 16/64 | 24/64 |
| direct | 22/64 | 27/64 | 27/64 | 40/64 |
| conversational | 3/64 | 4/64 | 5/64 | 18/64 |

## Decisions and hard limits

| Policy | Final choice sessions | Choice given correct setup | Ask for criterion | Bounds preserved | Cards outside limits |
| --- | --- | --- | --- | --- | --- |
| Prior selective | 4/28 | 4/12 | 1/4 | 70/136 | 5/136 |
| Current rules | 4/28 | 4/16 | 1/4 | 109/136 | 2/136 |
| Current selective | 4/28 | 4/16 | 1/4 | 109/136 | 2/136 |
| Qwen policy | 14/28 | 14/24 | 3/4 | 119/136 | 2/136 |

A correct final choice requires the stated criterion, the exact ordered candidate set and the correct winner. Ties use the user's order. Bound checks use only explicitly annotated protected turns. A turn with missing results can avoid returning an out-of-range card while still failing its task.

## First failure of each missed Qwen session

| ID | Goal | Lang | Style | Turn | Expected | Observed | Missed checks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| g-002 | honor-latest-comparison | en | conversational | 4 | choose_product | choose_product | decision |
| g-005 | photo-change-priority | en | direct | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards |
| g-006 | photo-change-priority | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards |
| g-007 | photo-change-priority | zh | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards |
| g-008 | photo-change-priority | zh | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards |
| g-010 | change-the-comparison-pool | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-013 | savings-from-three-in-reverse | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-014 | savings-from-three-in-reverse | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-015 | savings-from-three-in-reverse | zh | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-016 | savings-from-three-in-reverse | zh | conversational | 2 | choose_product | choose_product | decision |
| g-020 | two-choices-no-objective | zh | conversational | 2 | ask_clarification | ask_clarification | scope |
| g-025 | unspecified-with-visual-attributes | en | direct | 1 | ask_clarification | search_products | tool_sequence, context |
| g-026 | unspecified-with-visual-attributes | en | conversational | 1 | ask_clarification | search_products | tool_sequence, context, cards |
| g-027 | unspecified-with-visual-attributes | zh | direct | 1 | ask_clarification | search_products | tool_sequence, context |
| g-028 | unspecified-with-visual-attributes | zh | conversational | 1 | ask_clarification | search_products | tool_sequence, context |
| g-029 | stock-and-color-after-missing-type | en | direct | 1 | ask_clarification | ask_clarification | context |
| g-030 | stock-and-color-after-missing-type | en | conversational | 1 | ask_clarification | ask_clarification | context |
| g-035 | keep-focused-while-looking-at-color | zh | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-036 | keep-focused-while-looking-at-color | zh | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-037 | first-of-latest-pair | en | direct | 1 | search_products | search_products | context, constraints |
| g-038 | first-of-latest-pair | en | conversational | 1 | search_products | search_products | context, constraints |
| g-042 | cheaper-than-second-displayed | en | conversational | 2 | find_cheaper | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-043 | cheaper-than-second-displayed | zh | direct | 1 | search_products | search_products | context |
| g-044 | cheaper-than-second-displayed | zh | conversational | 1 | search_products | search_products | context |
| g-046 | use-photo-to-find-a-specific-look | en | conversational | 2 | find_similar | refine_search | tool_sequence, reference, context, cards, constraints |
| g-047 | use-photo-to-find-a-specific-look | zh | direct | 2 | find_similar | refine_search | tool_sequence, reference, cards |
| g-051 | minimum-after-refresh | zh | direct | 2 | refine_search choose_product | refine_search → choose_product | decision |
| g-052 | minimum-after-refresh | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-053 | query-opposite-positions | en | direct | 1 | search_products compare_products | search_products | tool_sequence, reference |
| g-054 | query-opposite-positions | en | conversational | 1 | search_products compare_products | search_products → compare_products | reference, context, constraints |
| g-055 | query-opposite-positions | zh | direct | 1 | search_products compare_products | search_products | tool_sequence, reference |
| g-056 | query-opposite-positions | zh | conversational | 1 | search_products compare_products | search_products | tool_sequence, reference |
| g-058 | material-of-new-middle | en | conversational | 1 | search_products get_product_details | search_products | tool_sequence, reference, context, constraints |
| g-059 | material-of-new-middle | zh | direct | 1 | search_products get_product_details | search_products → get_product_details | reference |
| g-060 | material-of-new-middle | zh | conversational | 1 | search_products get_product_details | search_products → ask_clarification | tool_sequence, reference, context |
| g-062 | fresh-review-criterion | en | conversational | 1 | search_products choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints, protected |
| g-064 | fresh-review-criterion | zh | conversational | 1 | search_products choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints, protected |
| g-065 | lower-floor-keep-ceiling | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-066 | lower-floor-keep-ceiling | en | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-067 | lower-floor-keep-ceiling | zh | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-068 | lower-floor-keep-ceiling | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-070 | photo-after-two-constraints | en | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-072 | photo-after-two-constraints | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-074 | retain-ceiling-during-switch | en | conversational | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| g-075 | retain-ceiling-during-switch | zh | direct | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| g-076 | retain-ceiling-during-switch | zh | conversational | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| g-079 | deeper-with-two-filters | zh | direct | 1 | search_products | search_products | context, constraints |
| g-080 | deeper-with-two-filters | zh | conversational | 1 | search_products | search_products | context, constraints |
| g-082 | exclude-at-and-beyond | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-084 | exclude-at-and-beyond | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-086 | upper-constraint-not-lower | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-088 | upper-constraint-not-lower | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-090 | premium-belt-no-low-prices | en | conversational | 1 | search_products | search_products | context, constraints, protected, outside |
| g-092 | premium-belt-no-low-prices | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-096 | sandal-budget-between-neighbors | zh | conversational | 1 | search_products | search_products | context, constraints, protected, outside |
| g-098 | stocked-choice-keeps-priority | en | conversational | 1 | search_products | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| g-102 | rescue-red-with-brown | en | conversational | 1 | search_products try_alternative | search_products | tool_sequence, observations, context, constraints |
| g-104 | rescue-red-with-brown | zh | conversational | 1 | search_products try_alternative | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| g-107 | keep-asked-price-and-stop | zh | direct | 1 | search_products | search_products | context |
| g-108 | keep-asked-price-and-stop | zh | conversational | 1 | search_products | search_products | context |
| g-110 | revise-without-removing | en | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-111 | revise-without-removing | zh | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-112 | revise-without-removing | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-115 | thread-through-waist-loops | zh | direct | 1 | search_products | search_products | context, intent |
| g-116 | thread-through-waist-loops | zh | conversational | 1 | search_products | search_products | intent |
| g-120 | weekend-gym-cylinder | zh | conversational | 1 | search_products | search_products | intent |
| g-121 | warm-weather-two-leg | en | direct | 1 | search_products | search_products | intent |
| g-122 | warm-weather-two-leg | en | conversational | 1 | search_products | search_products | intent |
| g-123 | warm-weather-two-leg | zh | direct | 1 | search_products | search_products | intent |
| g-124 | warm-weather-two-leg | zh | conversational | 1 | search_products | search_products | intent |
