# New dialogues with the expanded Qwen policy

48 author-written shopping goals × English and Chinese × direct and conversational wording. All 192 sessions start empty. Only the final request varies within each language pair. The catalog is the same as in development. These are synthetic requests against familiar inventory.

## End-to-end outcomes

Every setup and probe must pass. The scorer checks tool order, returned products, price bounds, context, requested positions and decisions against the actual ranked slate. A clarification can be correct when requested by the label.

| Policy | Sessions | Pass | All 4 variants | Text turns with model | Calls | Fallback or failure | Median text ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 37/192 | 19.3% | 0/48 | 14/340 | 14 | 8 | 21.7 |
| Current rules | 45/192 | 23.4% | 1/48 | 0/340 | 0 | 0 | 22.1 |
| Current selective | 47/192 | 24.5% | 1/48 | 16/340 | 16 | 9 | 22.3 |
| Initial Qwen heads | 78/192 | 40.6% | 5/48 | 336/340 | 336 | 0 | 161.8 |
| Qwen policy | 77/192 | 40.1% | 6/48 | 336/340 | 336 | 0 | 165.3 |

The initial heads use the original 9,447 training examples with the final executor. The Qwen policy uses the extended set of 12,755. All other source and model files in this pair match. The [input ablation](ablation.md) separately tests which signals the expanded policy uses on the last turn.

Rows labeled prior use the saved pre-refactor code. Current rules and current selective use the same backend snapshot as the Qwen policy in this table. The legacy policies use greedy Qwen tool generation with rule recovery when routed to the model. The new policy runs the same frozen Qwen3-0.6B backbone with supervised structured heads. The count comes from a transformer forward hook. It does not count generation tokens, CLIP retrieval or ranker predictions. Model loading is outside timed requests. Latencies are descriptive on this host.

## Paired comparisons

The Qwen policy is the second arm in every pair. Intervals resample goals 10,000 times, keeping all four variants together. These intervals describe variation within this set of hand-authored goals.

| Baseline | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 30 | 47 | 7 | 108 | +20.8 | +12.5 to +29.7 |
| Current rules | 40 | 37 | 5 | 110 | +16.7 | +8.3 to +25.5 |
| Current selective | 40 | 37 | 7 | 108 | +15.6 | +7.8 to +24.0 |
| Initial Qwen heads | 73 | 4 | 5 | 110 | -0.5 | -3.1 to +2.1 |

## Breakdown

| Slice | Prior selective | Current rules | Current selective | Initial Qwen heads | Qwen policy |
| --- | --- | --- | --- | --- | --- |
| priority | 1/24 | 1/24 | 1/24 | 5/24 | 6/24 |
| dialogue | 7/24 | 8/24 | 8/24 | 12/24 | 12/24 |
| reference | 7/24 | 7/24 | 7/24 | 9/24 | 8/24 |
| compound | 6/24 | 7/24 | 7/24 | 7/24 | 7/24 |
| revision | 2/24 | 3/24 | 3/24 | 9/24 | 9/24 |
| limits | 8/24 | 10/24 | 10/24 | 9/24 | 9/24 |
| recovery | 3/24 | 8/24 | 8/24 | 12/24 | 11/24 |
| indirect | 3/24 | 1/24 | 3/24 | 15/24 | 15/24 |
| en | 22/96 | 26/96 | 27/96 | 37/96 | 37/96 |
| zh | 15/96 | 19/96 | 20/96 | 41/96 | 40/96 |
| direct | 29/96 | 35/96 | 35/96 | 49/96 | 48/96 |
| conversational | 8/96 | 10/96 | 12/96 | 29/96 | 29/96 |

## Decisions and hard limits

| Policy | Final choice sessions | Choice given correct setup | Ask for criterion | Bounds preserved | Cards outside limits |
| --- | --- | --- | --- | --- | --- |
| Prior selective | 9/44 | 9/22 | 0/4 | 185/264 | 3/264 |
| Current rules | 9/44 | 9/22 | 0/4 | 217/264 | 1/264 |
| Current selective | 9/44 | 9/22 | 0/4 | 217/264 | 1/264 |
| Initial Qwen heads | 15/44 | 15/32 | 1/4 | 227/264 | 0/264 |
| Qwen policy | 16/44 | 16/34 | 1/4 | 228/264 | 0/264 |

A correct final choice requires the stated criterion, the exact ordered candidate set and the correct winner. Ties use the user's order. Bound checks use only explicitly annotated protected turns. A turn with missing results can avoid returning an out-of-range card while still failing its task.

## First failure of each missed Qwen session

| ID | Goal | Lang | Style | Turn | Expected | Observed | Missed checks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| g-001 | set-aside-review-as-tiebreaker | en | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-002 | set-aside-review-as-tiebreaker | en | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-003 | set-aside-review-as-tiebreaker | zh | direct | 3 | choose_product | choose_product | decision |
| g-004 | set-aside-review-as-tiebreaker | zh | conversational | 3 | choose_product | choose_product | decision |
| g-005 | bring-third-back-after-pair | en | direct | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-006 | bring-third-back-after-pair | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-008 | bring-third-back-after-pair | zh | conversational | 3 | choose_product | choose_product | decision |
| g-009 | pick-lower-of-first-page-ends | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-010 | pick-lower-of-first-page-ends | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-011 | pick-lower-of-first-page-ends | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-012 | pick-lower-of-first-page-ends | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-013 | reanalyze-stocked-denim | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-014 | reanalyze-stocked-denim | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-016 | reanalyze-stocked-denim | zh | conversational | 3 | choose_product | choose_product | decision |
| g-021 | use-outer-of-revised-choice | en | direct | 4 | choose_product | choose_product | decision |
| g-022 | use-outer-of-revised-choice | en | conversational | 4 | choose_product | refine_search → ask_clarification | tool_sequence, decision, context |
| g-023 | use-outer-of-revised-choice | zh | direct | 1 | search_products | search_products | context, constraints |
| g-024 | use-outer-of-revised-choice | zh | conversational | 1 | search_products | search_products | context, constraints |
| g-025 | clarify-for-two-watches | en | direct | 1 | search_products | search_products | context |
| g-026 | clarify-for-two-watches | en | conversational | 1 | search_products | search_products | context |
| g-028 | clarify-for-two-watches | zh | conversational | 2 | ask_clarification | ask_clarification | scope |
| g-029 | clarification-price-over-pair | en | direct | 3 | choose_product | choose_product | decision |
| g-037 | ask-type-after-two-constraints | en | direct | 1 | ask_clarification | search_products | tool_sequence, context |
| g-038 | ask-type-after-two-constraints | en | conversational | 1 | ask_clarification | search_products | tool_sequence, context |
| g-039 | ask-type-after-two-constraints | zh | direct | 1 | ask_clarification | search_products | tool_sequence, context |
| g-040 | ask-type-after-two-constraints | zh | conversational | 1 | ask_clarification | ask_clarification | context, protected |
| g-041 | supply-article-only-while-waiting | en | direct | 1 | ask_clarification | ask_clarification | context, protected |
| g-042 | supply-article-only-while-waiting | en | conversational | 1 | ask_clarification | ask_clarification | context, protected |
| g-043 | supply-article-only-while-waiting | zh | direct | 1 | ask_clarification | ask_clarification | context, protected |
| g-044 | supply-article-only-while-waiting | zh | conversational | 1 | ask_clarification | ask_clarification | context, protected |
| g-052 | inspect-last-mentioned-not-page-order | zh | conversational | 3 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-053 | detail-after-next-page | en | direct | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-054 | detail-after-next-page | en | conversational | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-055 | detail-after-next-page | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-056 | detail-after-next-page | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-058 | reference-after-image-focus | en | conversational | 3 | compare_products | compare_products | reference |
| g-060 | reference-after-image-focus | zh | conversational | 3 | compare_products | ask_clarification | tool_sequence, reference, context, cards |
| g-062 | cheaper-stocked-anchored | en | conversational | 2 | find_cheaper | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-063 | cheaper-stocked-anchored | zh | direct | 2 | find_cheaper | refine_search | tool_sequence, reference, context, constraints |
| g-065 | unavailable-index-no-substitution | en | direct | 2 | ask_clarification | ask_clarification | context |
| g-067 | unavailable-index-no-substitution | zh | direct | 1 | search_products | search_products | context, constraints |
| g-068 | unavailable-index-no-substitution | zh | conversational | 1 | search_products | search_products | context, constraints |
| g-069 | compare-stated-reverse-while-focused | en | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-070 | compare-stated-reverse-while-focused | en | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-071 | compare-stated-reverse-while-focused | zh | direct | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-072 | compare-stated-reverse-while-focused | zh | conversational | 2 | get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-073 | choose-affordable-available-caps | en | direct | 1 | search_products choose_product | search_products | tool_sequence, decision |
| g-074 | choose-affordable-available-caps | en | conversational | 1 | search_products choose_product | search_products → choose_product | decision, context, constraints |
| g-075 | choose-affordable-available-caps | zh | direct | 1 | search_products choose_product | search_products → ask_clarification | tool_sequence, decision, context |
| g-076 | choose-affordable-available-caps | zh | conversational | 1 | search_products choose_product | search_products | tool_sequence, decision |
| g-078 | both-ends-new-review | en | conversational | 1 | search_products choose_product | search_products → choose_product | decision |
| g-080 | both-ends-new-review | zh | conversational | 1 | search_products choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints, protected |
| g-081 | describe-final-while-listing | en | direct | 1 | search_products get_product_details | search_products → get_product_details | context, constraints |
| g-082 | describe-final-while-listing | en | conversational | 1 | search_products get_product_details | search_products | tool_sequence, reference, context, constraints |
| g-083 | describe-final-while-listing | zh | direct | 1 | search_products get_product_details | search_products | tool_sequence, reference, context |
| g-084 | describe-final-while-listing | zh | conversational | 1 | search_products get_product_details | search_products | tool_sequence, reference, context |
| g-086 | stocked-laptop-bag-compare | en | conversational | 1 | search_products compare_products | search_products → ask_clarification | tool_sequence, reference, context |
| g-089 | narrow-after-unpriced-ties | en | direct | 1 | search_products | search_products | context, constraints |
| g-090 | narrow-after-unpriced-ties | en | conversational | 1 | search_products | search_products | context, constraints |
| g-092 | narrow-after-unpriced-ties | zh | conversational | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-094 | tighten-ceiling-before-comparison | en | conversational | 2 | refine_search compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints, protected |
| g-095 | tighten-ceiling-before-comparison | zh | direct | 2 | refine_search compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints, protected |
| g-096 | tighten-ceiling-before-comparison | zh | conversational | 2 | refine_search compare_products | refine_search → ask_clarification | tool_sequence, reference, context |
| g-102 | leave-visual-mode-cleanly | en | conversational | 3 | search_products | refine_search | tool_sequence, context |
| g-104 | leave-visual-mode-cleanly | zh | conversational | 3 | search_products | refine_search | tool_sequence, context |
| g-105 | revise-color-preserving-ceiling | en | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-106 | revise-color-preserving-ceiling | en | conversational | 2 | refine_search | refine_search | context, constraints |
| g-108 | revise-color-preserving-ceiling | zh | conversational | 2 | refine_search | refine_search | context, constraints |
| g-109 | another-article-carry-all | en | direct | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| g-110 | another-article-carry-all | en | conversational | 2 | search_products | search_products | context, constraints, protected |
| g-111 | another-article-carry-all | zh | direct | 2 | search_products | search_products | context, constraints |
| g-112 | another-article-carry-all | zh | conversational | 2 | search_products | search_products | context, constraints, protected |
| g-113 | only-retain-price-when-switching | en | direct | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| g-114 | only-retain-price-when-switching | en | conversational | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| g-115 | only-retain-price-when-switching | zh | direct | 2 | search_products | refine_search | tool_sequence, context, cards, constraints |
| g-116 | only-retain-price-when-switching | zh | conversational | 2 | search_products | ask_clarification | tool_sequence, context, cards, constraints |
| g-117 | deeper-page-after-narrowing | en | direct | 3 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-119 | deeper-page-after-narrowing | zh | direct | 3 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-121 | exclude-touching-floor-on-frames | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-122 | exclude-touching-floor-on-frames | en | conversational | 1 | search_products | search_products | context |
| g-126 | exact-single-price-allowed | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-127 | exact-single-price-allowed | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-128 | exact-single-price-allowed | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-130 | two-sides-vary-open-bound | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-132 | two-sides-vary-open-bound | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-133 | cap-at-white-shoe-threshold | en | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-134 | cap-at-white-shoe-threshold | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-136 | cap-at-white-shoe-threshold | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-137 | decimal-with-explicit-stock | en | direct | 1 | search_products | search_products | context, constraints |
| g-138 | decimal-with-explicit-stock | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-139 | decimal-with-explicit-stock | zh | direct | 1 | search_products | search_products | context |
| g-140 | decimal-with-explicit-stock | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-142 | ambiguous-money-ask-first | en | conversational | 1 | ask_clarification | ask_clarification | context |
| g-145 | prefer-stocked-silver-not-fallback | en | direct | 1 | search_products | ask_clarification | tool_sequence, observations, context, cards, constraints |
| g-146 | prefer-stocked-silver-not-fallback | en | conversational | 1 | search_products | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| g-147 | prefer-stocked-silver-not-fallback | zh | direct | 1 | search_products | search_products | context, constraints |
| g-148 | prefer-stocked-silver-not-fallback | zh | conversational | 1 | search_products | search_products | context, constraints |
| g-150 | no-purple-stock-try-blue | en | conversational | 1 | search_products try_alternative | search_products → try_alternative | context |
| g-151 | no-purple-stock-try-blue | zh | direct | 1 | search_products try_alternative | search_products → try_alternative | context |
| g-152 | no-purple-stock-try-blue | zh | conversational | 1 | search_products try_alternative | search_products → try_alternative | context |
| g-155 | photo-retain-after-zero | zh | direct | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| g-156 | photo-retain-after-zero | zh | conversational | 3 | decline | ask_clarification | tool_sequence, context, no_match |
| g-160 | substitute-exact-budget-on-empty | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-164 | do-not-drop-color-make-an-offer | zh | conversational | 1 | search_products | search_products | context |
| g-165 | declining-to-authorize-yet | en | direct | 1 | search_products | search_products | context |
| g-166 | declining-to-authorize-yet | en | conversational | 1 | search_products | search_products | context |
| g-171 | two-clips-up-and-over | zh | direct | 1 | search_products | search_products | intent |
| g-172 | two-clips-up-and-over | zh | conversational | 1 | search_products | search_products | intent |
| g-173 | poolside-y-shaped-post | en | direct | 1 | search_products | search_products | context, intent |
| g-174 | poolside-y-shaped-post | en | conversational | 1 | search_products | search_products | intent |
| g-175 | poolside-y-shaped-post | zh | direct | 1 | search_products | search_products | intent |
| g-176 | poolside-y-shaped-post | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, cards, intent |
| g-181 | matching-warmup-separates | en | direct | 1 | search_products | search_products | intent |
| g-184 | matching-warmup-separates | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, cards, intent |
| g-190 | protect-phone-alone | en | conversational | 1 | search_products | search_products | intent |
