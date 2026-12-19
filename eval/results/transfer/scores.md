# Model-led shopping decisions on a fresh bilingual suite

64 author-written shopping goals × English and Chinese × direct and conversational wording. All 256 sessions start empty. Only the final request varies within each language pair. The catalog is the same as in development. These are synthetic requests against familiar inventory.

## End-to-end outcomes

Every setup and probe must pass. The scorer checks tool order, returned products, price bounds, context, requested positions and decisions against the actual ranked slate. A clarification can be correct when requested by the label.

| Policy | Sessions | Pass | All 4 variants | Text turns with model | Calls | Fallback or failure | Median text ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 69/256 | 27.0% | 2/64 | 16/456 | 16 | 8 | 19.7 |
| Prior always + fallback | 71/256 | 27.7% | 3/64 | 412/456 | 566 | 231 | 3373.8 |
| Current rules | 69/256 | 27.0% | 2/64 | 0/456 | 0 | 0 | 20.2 |
| Current selective | 70/256 | 27.3% | 2/64 | 14/456 | 14 | 6 | 19.8 |
| Qwen policy | 143/256 | 55.9% | 11/64 | 446/456 | 446 | 0 | 159.6 |

Rows labeled prior use the saved pre-refactor code. Current rules and current selective use the same backend snapshot as the Qwen policy in this table. The legacy policies use greedy Qwen tool generation with rule recovery when routed to the model. The new policy runs the same frozen Qwen3-0.6B backbone with supervised structured heads. The count comes from a transformer forward hook. It does not count generation tokens, CLIP retrieval or ranker predictions. Model loading is outside timed requests. Latencies are descriptive on this host.

## Paired comparisons

The Qwen policy is the second arm in every pair. Intervals resample goals 10,000 times, keeping all four variants together. These intervals describe variation within this set of hand-authored goals.

| Baseline | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 57 | 86 | 12 | 101 | +28.9 | +21.1 to +36.7 |
| Prior always + fallback | 57 | 86 | 14 | 99 | +28.1 | +19.9 to +36.3 |
| Current rules | 58 | 85 | 11 | 102 | +28.9 | +21.1 to +36.7 |
| Current selective | 58 | 85 | 12 | 101 | +28.5 | +20.7 to +36.3 |

## Breakdown

| Slice | Prior selective | Prior always + fallback | Current rules | Current selective | Qwen policy |
| --- | --- | --- | --- | --- | --- |
| priority | 4/32 | 4/32 | 4/32 | 4/32 | 17/32 |
| dialogue | 9/32 | 9/32 | 9/32 | 9/32 | 19/32 |
| reference | 6/32 | 10/32 | 6/32 | 6/32 | 21/32 |
| compound | 9/32 | 9/32 | 9/32 | 9/32 | 13/32 |
| revision | 9/32 | 9/32 | 9/32 | 9/32 | 17/32 |
| limits | 13/32 | 13/32 | 13/32 | 13/32 | 15/32 |
| recovery | 14/32 | 14/32 | 15/32 | 15/32 | 23/32 |
| indirect | 5/32 | 3/32 | 4/32 | 5/32 | 18/32 |
| en | 38/128 | 38/128 | 38/128 | 38/128 | 79/128 |
| zh | 31/128 | 33/128 | 31/128 | 32/128 | 64/128 |
| direct | 57/128 | 57/128 | 56/128 | 57/128 | 85/128 |
| conversational | 12/128 | 14/128 | 13/128 | 13/128 | 58/128 |

## Decisions and hard limits

| Policy | Final choice sessions | Choice given correct setup | Ask for criterion | Bounds preserved | Cards outside limits |
| --- | --- | --- | --- | --- | --- |
| Prior selective | 14/60 | 14/44 | 4/20 | 104/136 | 5/136 |
| Prior always + fallback | 14/60 | 14/44 | 4/20 | 103/136 | 5/136 |
| Current rules | 14/60 | 14/46 | 4/20 | 105/136 | 4/136 |
| Current selective | 14/60 | 14/46 | 4/20 | 105/136 | 4/136 |
| Qwen policy | 33/60 | 33/54 | 9/20 | 120/136 | 4/136 |

A correct final choice requires the stated criterion, the exact ordered candidate set and the correct winner. Ties use the user's order. Bound checks use only explicitly annotated protected turns. A turn with missing results can avoid returning an out-of-range card while still failing its task.

## First failure of each missed Qwen session

| ID | Goal | Lang | Style | Turn | Expected | Observed | Missed checks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| g-001 | sandal-trip-spending | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-006 | wrist-by-reception | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-008 | wrist-by-reception | zh | conversational | 2 | choose_product | choose_product | decision |
| g-012 | reversed-price-tie | zh | conversational | 2 | choose_product | choose_product | decision |
| g-015 | skip-center-top-stars | zh | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-016 | skip-center-top-stars | zh | conversational | 2 | choose_product | choose_product | decision |
| g-018 | pair-score-only | en | conversational | 3 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-020 | pair-score-only | zh | conversational | 3 | choose_product | choose_product | decision |
| g-021 | carry-two-before-cost | en | direct | 3 | choose_product | choose_product | decision |
| g-023 | carry-two-before-cost | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-024 | carry-two-before-cost | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-027 | reopen-all-after-comparison | zh | direct | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-028 | reopen-all-after-comparison | zh | conversational | 2 | compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-030 | bottom-pair-economy | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards |
| g-032 | bottom-pair-economy | zh | conversational | 2 | choose_product | choose_product | decision |
| g-035 | undecided-sweaters | zh | direct | 2 | ask_clarification | ask_clarification | scope, context |
| g-036 | undecided-sweaters | zh | conversational | 2 | ask_clarification | ask_clarification | scope, context |
| g-038 | uncertain-priority-photo | en | conversational | 2 | ask_clarification | ask_clarification | scope |
| g-039 | uncertain-priority-photo | zh | direct | 2 | ask_clarification | ask_clarification | scope, context |
| g-040 | uncertain-priority-photo | zh | conversational | 2 | ask_clarification | ask_clarification | scope |
| g-043 | two-incompatible-objectives | zh | direct | 1 | search_products | search_products → compare_products | tool_sequence |
| g-044 | two-incompatible-objectives | zh | conversational | 1 | search_products | search_products → compare_products | tool_sequence |
| g-045 | no-goal-after-comparison | en | direct | 3 | ask_clarification | ask_clarification | scope |
| g-046 | no-goal-after-comparison | en | conversational | 3 | ask_clarification | ask_clarification | context |
| g-047 | no-goal-after-comparison | zh | direct | 3 | ask_clarification | ask_clarification | context |
| g-055 | resolve-ambiguous-to-price | zh | direct | 2 | ask_clarification | ask_clarification | scope, context |
| g-056 | resolve-ambiguous-to-price | zh | conversational | 2 | ask_clarification | ask_clarification | scope, context |
| g-061 | change-mind-about-rating | en | direct | 3 | choose_product | choose_product | decision |
| g-066 | earlier-of-reversed-comparison | en | conversational | 3 | get_product_details | get_product_details | reference |
| g-067 | earlier-of-reversed-comparison | zh | direct | 3 | get_product_details | get_product_details | reference |
| g-075 | reuse-opened-item | zh | direct | 2 | get_product_details | refine_search → get_product_details | tool_sequence, reference |
| g-076 | reuse-opened-item | zh | conversational | 2 | get_product_details | refine_search → get_product_details | tool_sequence, reference |
| g-081 | new-page-no-stale-index | en | direct | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-082 | new-page-no-stale-index | en | conversational | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-083 | new-page-no-stale-index | zh | direct | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-084 | new-page-no-stale-index | zh | conversational | 2 | show_more | ask_clarification | tool_sequence, pagination, context, cards, constraints |
| g-085 | lower-than-focus-no-resort | en | direct | 3 | find_cheaper | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-087 | lower-than-focus-no-resort | zh | direct | 3 | find_cheaper | find_similar | tool_sequence, reference, context, cards |
| g-091 | photo-neighbor-no-self | zh | direct | 2 | find_similar | refine_search | tool_sequence, reference, cards |
| g-097 | combined-slate-reviews | en | direct | 1 | search_products choose_product | search_products → choose_product | decision |
| g-098 | combined-slate-reviews | en | conversational | 1 | search_products choose_product | search_products → ask_clarification | tool_sequence, decision, context, constraints |
| g-099 | combined-slate-reviews | zh | direct | 1 | search_products choose_product | search_products → choose_product | decision |
| g-100 | combined-slate-reviews | zh | conversational | 1 | search_products choose_product | search_products → choose_product | context, constraints |
| g-103 | dress-cap-plus-choice | zh | direct | 1 | search_products choose_product | search_products | tool_sequence, decision |
| g-104 | dress-cap-plus-choice | zh | conversational | 1 | search_products choose_product | search_products → choose_product | context |
| g-107 | duffel-combined-compare | zh | direct | 1 | search_products compare_products | search_products → ask_clarification | tool_sequence, reference, context |
| g-108 | duffel-combined-compare | zh | conversational | 1 | search_products compare_products | search_products → compare_products | reference |
| g-110 | anchored-detail-in-new-slate | en | conversational | 1 | search_products get_product_details | search_products | tool_sequence, reference |
| g-114 | compound-ask-for-preference | en | conversational | 1 | search_products ask_clarification | ask_clarification | tool_sequence, scope, context, cards, constraints |
| g-117 | edit-then-two-best | en | direct | 2 | refine_search compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-118 | edit-then-two-best | en | conversational | 2 | refine_search compare_products | refine_search | tool_sequence, reference, context, constraints |
| g-120 | edit-then-two-best | zh | conversational | 2 | refine_search compare_products | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-121 | filter-then-best-cost | en | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-122 | filter-then-best-cost | en | conversational | 2 | refine_search choose_product | choose_product | tool_sequence, decision, context |
| g-123 | filter-then-best-cost | zh | direct | 2 | refine_search choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-125 | replace-old-menu-and-inspect | en | direct | 3 | search_products get_product_details | search_products | tool_sequence, reference |
| g-126 | replace-old-menu-and-inspect | en | conversational | 3 | search_products get_product_details | ask_clarification | tool_sequence, reference, context, cards, constraints |
| g-128 | replace-old-menu-and-inspect | zh | conversational | 3 | search_products get_product_details | plan_bundle → search_candidates → optimize_bundle → explain_tradeoff | tool_sequence, reference, context, cards, constraints |
| g-129 | blue-to-black-jeans | en | direct | 2 | refine_search | search_products | tool_sequence, context, constraints, protected |
| g-131 | blue-to-black-jeans | zh | direct | 2 | refine_search | refine_search | context, constraints |
| g-132 | blue-to-black-jeans | zh | conversational | 2 | refine_search | refine_search | context, constraints |
| g-135 | move-ceiling-only | zh | direct | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-136 | move-ceiling-only | zh | conversational | 2 | refine_search | refine_search | context |
| g-137 | remove-one-dimension | en | direct | 2 | refine_search | refine_search | context |
| g-138 | remove-one-dimension | en | conversational | 2 | refine_search | refine_search | context, protected |
| g-140 | remove-one-dimension | zh | conversational | 2 | refine_search | refine_search | context, protected |
| g-142 | transfer-budget-to-jewelry | en | conversational | 2 | search_products | search_products | context |
| g-143 | transfer-budget-to-jewelry | zh | direct | 2 | search_products | search_products | context, protected |
| g-144 | transfer-budget-to-jewelry | zh | conversational | 2 | search_products | search_products | context, protected |
| g-146 | stock-after-color | en | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-148 | stock-after-color | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-158 | remove-brand-not-budget | en | conversational | 2 | refine_search | refine_search | context |
| g-160 | remove-brand-not-budget | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-162 | penny-below | en | conversational | 1 | search_products | search_products | context, constraints, protected, outside |
| g-166 | include-cutoff-sneakers | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-167 | include-cutoff-sneakers | zh | direct | 1 | search_products | search_products | context |
| g-168 | include-cutoff-sneakers | zh | conversational | 1 | search_products | search_products | context, constraints |
| g-170 | floor-stocked-gloves | en | conversational | 1 | search_products | search_products | context, constraints, protected, outside |
| g-172 | floor-stocked-gloves | zh | conversational | 1 | search_products | search_products | context, constraints, protected, outside |
| g-174 | open-lower-closed-upper | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-176 | open-lower-closed-upper | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-178 | inclusive-narrow-window | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-180 | inclusive-narrow-window | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-182 | decimal-ceiling-with-no-blue | en | conversational | 1 | search_products | search_products | context, constraints |
| g-184 | decimal-ceiling-with-no-blue | zh | conversational | 1 | search_products | search_products | context, constraints |
| g-185 | no-black-with-strict-cap | en | direct | 1 | search_products | search_products | context, constraints |
| g-186 | no-black-with-strict-cap | en | conversational | 1 | search_products | search_products | context, constraints |
| g-187 | no-black-with-strict-cap | zh | direct | 1 | search_products | search_products | context, constraints |
| g-190 | exclusive-floor-no-ceiling | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-192 | exclusive-floor-no-ceiling | zh | conversational | 1 | search_products | search_products | context, constraints, protected, outside |
| g-194 | purple-or-white-gloves | en | conversational | 1 | search_products try_alternative | ask_clarification | tool_sequence, observations, context, cards, constraints, protected |
| g-196 | purple-or-white-gloves | zh | conversational | 1 | search_products try_alternative | search_products → try_alternative | context |
| g-204 | brand-second-choice-shoes | zh | conversational | 1 | search_products try_alternative | search_products | tool_sequence, observations, context |
| g-209 | clarify-not-accept | en | direct | 2 | ask_clarification | refine_search | tool_sequence, context, no_match |
| g-210 | clarify-not-accept | en | conversational | 2 | ask_clarification | decline | tool_sequence, context, no_match |
| g-214 | negotiate-distinct-ceiling | en | conversational | 2 | refine_search | decline | tool_sequence, context, cards, constraints |
| g-215 | negotiate-distinct-ceiling | zh | direct | 2 | refine_search | decline | tool_sequence, context, cards, constraints |
| g-216 | negotiate-distinct-ceiling | zh | conversational | 2 | refine_search | ask_clarification | tool_sequence, context, cards, constraints |
| g-219 | authorize-only-asked-slot | zh | direct | 2 | refine_search | refine_search | context, cards, constraints |
| g-232 | protect-work-computer | zh | conversational | 1 | search_products | search_products | intent |
| g-233 | extra-height | en | direct | 1 | search_products | search_products | intent |
| g-238 | brim-and-crown | en | conversational | 1 | search_products | search_products | intent |
| g-242 | one-piece-garment | en | conversational | 1 | search_products | search_products | intent |
| g-243 | one-piece-garment | zh | direct | 1 | search_products | search_products | intent |
| g-244 | one-piece-garment | zh | conversational | 1 | search_products | search_products | intent |
| g-246 | night-coordinates | en | conversational | 1 | search_products | search_products | intent |
| g-248 | night-coordinates | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, cards, intent |
| g-249 | slim-leg-layer | en | direct | 1 | search_products | search_products | context, cards, intent |
| g-250 | slim-leg-layer | en | conversational | 1 | search_products | search_products | context, cards, intent |
| g-251 | slim-leg-layer | zh | direct | 1 | search_products | search_products | intent |
| g-252 | slim-leg-layer | zh | conversational | 1 | search_products | search_products | intent |
| g-254 | notch-and-neck | en | conversational | 1 | search_products | search_products | intent |
| g-255 | notch-and-neck | zh | direct | 1 | search_products | search_products | intent |
