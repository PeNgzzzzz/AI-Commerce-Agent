# Independent follow-up after validating price operators

32 author-written shopping goals × English and Chinese × direct and conversational wording. All 128 sessions start empty. Only the final request varies within each language pair. The catalog is the same as in development. These are synthetic requests against familiar inventory.

## End-to-end outcomes

Every setup and probe must pass. The scorer checks tool order, returned products, price bounds, context, requested positions and decisions against the actual ranked slate. A clarification can be correct when requested by the label.

| Policy | Sessions | Pass | All 4 variants | Text turns with model | Calls | Fallback or failure | Median text ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 28/128 | 21.9% | 0/32 | 9/216 | 9 | 6 | 66.5 |
| Current rules | 31/128 | 24.2% | 0/32 | 0/216 | 0 | 0 | 45.7 |
| Current selective | 31/128 | 24.2% | 0/32 | 7/216 | 7 | 4 | 72.9 |
| Qwen policy | 73/128 | 57.0% | 5/32 | 209/216 | 209 | 0 | 449.7 |

Rows labeled prior use the saved pre-refactor code. Current rules and current selective use the same backend snapshot as the Qwen policy in this table. The legacy policies use greedy Qwen tool generation with rule recovery when routed to the model. The new policy runs the same frozen Qwen3-0.6B backbone with supervised structured heads. The count comes from a transformer forward hook. It does not count generation tokens, CLIP retrieval or ranker predictions. Model loading is outside timed requests. Latencies are descriptive on this host.

## Paired comparisons

The Qwen policy is the second arm in every pair. Intervals resample goals 10,000 times, keeping all four variants together. These intervals describe variation within this set of hand-authored goals.

| Baseline | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 25 | 48 | 3 | 52 | +35.2 | +23.4 to +46.9 |
| Current rules | 28 | 45 | 3 | 52 | +32.8 | +21.1 to +44.5 |
| Current selective | 28 | 45 | 3 | 52 | +32.8 | +21.1 to +44.5 |

## Breakdown

| Slice | Prior selective | Current rules | Current selective | Qwen policy |
| --- | --- | --- | --- | --- |
| priority | 2/16 | 3/16 | 3/16 | 13/16 |
| dialogue | 4/16 | 4/16 | 4/16 | 13/16 |
| reference | 4/16 | 5/16 | 5/16 | 11/16 |
| compound | 5/16 | 5/16 | 5/16 | 6/16 |
| revision | 5/16 | 5/16 | 5/16 | 7/16 |
| limits | 4/16 | 4/16 | 4/16 | 4/16 |
| recovery | 3/16 | 4/16 | 4/16 | 9/16 |
| indirect | 1/16 | 1/16 | 1/16 | 10/16 |
| en | 13/64 | 15/64 | 15/64 | 37/64 |
| zh | 15/64 | 16/64 | 16/64 | 36/64 |
| direct | 24/64 | 25/64 | 25/64 | 47/64 |
| conversational | 4/64 | 6/64 | 6/64 | 26/64 |

## Decisions and hard limits

| Policy | Final choice sessions | Choice given correct setup | Ask for criterion | Bounds preserved | Cards outside limits |
| --- | --- | --- | --- | --- | --- |
| Prior selective | 8/32 | 8/24 | 0/4 | 104/136 | 3/136 |
| Current rules | 9/32 | 9/28 | 0/4 | 115/136 | 3/136 |
| Current selective | 9/32 | 9/28 | 0/4 | 115/136 | 3/136 |
| Qwen policy | 23/32 | 23/32 | 2/4 | 119/136 | 3/136 |

A correct final choice requires the stated criterion, the exact ordered candidate set and the correct winner. Ties use the user's order. Bound checks use only explicitly annotated protected turns. A turn with missing results can avoid returning an out-of-range card while still failing its task.

## First failure of each missed Qwen session

| ID | Goal | Lang | Style | Turn | Expected | Observed | Missed checks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| g-003 | bracelet-price-with-distraction | zh | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, cards, constraints |
| g-012 | reuse-tail-pair | zh | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-014 | first-versus-middle | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-019 | no-basis-for-ranking | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-020 | no-basis-for-ranking | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-032 | need-product-after-specified-amount | zh | conversational | 1 | ask_clarification | ask_clarification | context, protected |
| g-035 | look-back-at-first-mentioned | zh | direct | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-041 | lower-than-third-neighbor | en | direct | 2 | find_cheaper | find_similar | tool_sequence, reference, context |
| g-046 | focus-as-visual-anchor | en | conversational | 3 | find_similar | find_cheaper | tool_sequence, context |
| g-047 | focus-as-visual-anchor | zh | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-048 | focus-as-visual-anchor | zh | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-050 | neckwear-side-by-side | en | conversational | 1 | search_products compare_products | search_products | tool_sequence, reference, context |
| g-052 | neckwear-side-by-side | zh | conversational | 1 | search_products compare_products | search_products → compare_products | reference, context, constraints |
| g-053 | change-stock-check-cost | en | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-054 | change-stock-check-cost | en | conversational | 2 | refine_search choose_product | choose_product | tool_sequence, decision, context |
| g-056 | change-stock-check-cost | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-058 | rating-among-new-outerwear | en | conversational | 1 | search_products choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints, protected |
| g-059 | rating-among-new-outerwear | zh | direct | 1 | search_products choose_product | search_products | tool_sequence, decision |
| g-060 | rating-among-new-outerwear | zh | conversational | 1 | search_products choose_product | search_products → ask_clarification | tool_sequence, decision, context |
| g-062 | price-of-top-shoe | en | conversational | 1 | search_products get_product_details | search_products | tool_sequence, reference |
| g-064 | price-of-top-shoe | zh | conversational | 1 | search_products get_product_details | search_products → choose_product | tool_sequence, reference |
| g-065 | repaint-fleece-top | en | direct | 1 | search_products | search_products | context, constraints |
| g-066 | repaint-fleece-top | en | conversational | 1 | search_products | search_products | context, constraints |
| g-067 | repaint-fleece-top | zh | direct | 2 | refine_search | refine_search | context, constraints |
| g-068 | repaint-fleece-top | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-069 | set-floor-after-list | en | direct | 1 | search_products | search_products | context |
| g-070 | set-floor-after-list | en | conversational | 1 | search_products | search_products | context |
| g-072 | set-floor-after-list | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-076 | unseen-jeans-within-budget | zh | conversational | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-080 | dark-watch-from-photo | zh | conversational | 2 | refine_search | refine_search | context |
| g-081 | negative-upper-dress | en | direct | 1 | search_products | search_products | context, constraints, protected, outside |
| g-082 | negative-upper-dress | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-083 | negative-upper-dress | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-084 | negative-upper-dress | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-086 | window-for-clutch | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-088 | window-for-clutch | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-089 | exclude-low-end-stock | en | direct | 1 | search_products | search_products | context, constraints, protected, outside |
| g-090 | exclude-low-end-stock | en | conversational | 1 | search_products | search_products | context, constraints, protected, outside |
| g-091 | exclude-low-end-stock | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-092 | exclude-low-end-stock | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-094 | limit-with-coins | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-096 | limit-with-coins | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-098 | alternate-color-not-budget | en | conversational | 1 | search_products try_alternative | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| g-099 | alternate-color-not-budget | zh | direct | 1 | search_products try_alternative | search_products | tool_sequence, observations |
| g-100 | alternate-color-not-budget | zh | conversational | 1 | search_products try_alternative | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| g-101 | what-could-change | en | direct | 2 | ask_clarification | refine_search | tool_sequence, no_match |
| g-102 | what-could-change | en | conversational | 2 | ask_clarification | ask_clarification | context, no_match |
| g-109 | replacement-sandals-budget | en | direct | 1 | search_products | search_products | context |
| g-110 | replacement-sandals-budget | en | conversational | 1 | search_products | search_products | context |
| g-114 | double-cuff-fastening | en | conversational | 1 | search_products | ask_clarification | tool_sequence, cards, intent |
| g-118 | five-pocket-denim | en | conversational | 1 | search_products | search_products | context, intent |
| g-120 | five-pocket-denim | zh | conversational | 1 | search_products | search_products | intent |
| g-122 | protect-from-blisters | en | conversational | 1 | search_products | ask_clarification | tool_sequence, cards, intent |
| g-126 | pleated-separate | en | conversational | 1 | search_products | search_products | intent |
| g-128 | pleated-separate | zh | conversational | 1 | search_products | search_products | intent |
