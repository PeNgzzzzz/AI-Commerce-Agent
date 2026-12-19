# Targeted follow-up on mixed filters and choices

16 author-written shopping goals × English and Chinese × direct and conversational wording. All 64 sessions start empty. Only the final request varies within each language pair. The catalog is the same as in development. These are synthetic requests against familiar inventory.

## End-to-end outcomes

Every setup and probe must pass. The scorer checks tool order, returned products, price bounds, context, requested positions and decisions against the actual ranked slate. A clarification can be correct when requested by the label.

| Policy | Sessions | Pass | All 4 variants | Text turns with model | Calls | Fallback or failure | Median text ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 12/64 | 18.8% | 0/16 | 0/104 | 0 | 0 | 21.2 |
| Current rules | 23/64 | 35.9% | 1/16 | 0/104 | 0 | 0 | 21.9 |
| Current selective | 23/64 | 35.9% | 1/16 | 3/104 | 3 | 3 | 22.0 |
| Qwen policy | 27/64 | 42.2% | 1/16 | 100/104 | 100 | 0 | 171.1 |

Rows labeled prior use the saved pre-refactor code. Current rules and current selective use the same backend snapshot as the Qwen policy in this table. The legacy policies use greedy Qwen tool generation with rule recovery when routed to the model. The new policy runs the same frozen Qwen3-0.6B backbone with supervised structured heads. The count comes from a transformer forward hook. It does not count generation tokens, CLIP retrieval or ranker predictions. Model loading is outside timed requests. Latencies are descriptive on this host.

## Paired comparisons

The Qwen policy is the second arm in every pair. Intervals resample goals 10,000 times, keeping all four variants together. These intervals describe variation within this set of hand-authored goals.

| Baseline | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| Prior selective | 12 | 15 | 0 | 37 | +23.4 | +14.1 to +32.8 |
| Current rules | 23 | 4 | 0 | 37 | +6.2 | +0.0 to +14.1 |
| Current selective | 23 | 4 | 0 | 37 | +6.2 | +0.0 to +14.1 |

## Breakdown

| Slice | Prior selective | Current rules | Current selective | Qwen policy |
| --- | --- | --- | --- | --- |
| negated_attribute | 7/16 | 8/16 | 8/16 | 8/16 |
| negated_price | 0/16 | 6/16 | 6/16 | 6/16 |
| mixed_edit | 5/16 | 9/16 | 9/16 | 9/16 |
| mixed_choice | 0/16 | 0/16 | 0/16 | 4/16 |
| en | 8/32 | 15/32 | 15/32 | 17/32 |
| zh | 4/32 | 8/32 | 8/32 | 10/32 |
| direct | 10/32 | 18/32 | 18/32 | 20/32 |
| conversational | 2/32 | 5/32 | 5/32 | 7/32 |

## Decisions and hard limits

| Policy | Final choice sessions | Choice given correct setup | Ask for criterion | Bounds preserved | Cards outside limits |
| --- | --- | --- | --- | --- | --- |
| Prior selective | 0/16 | 0/4 | — | 59/104 | 8/104 |
| Current rules | 0/16 | 0/6 | — | 85/104 | 1/104 |
| Current selective | 0/16 | 0/6 | — | 85/104 | 1/104 |
| Qwen policy | 4/16 | 4/10 | — | 85/104 | 2/104 |

A correct final choice requires the stated criterion, the exact ordered candidate set and the correct winner. Ties use the user's order. Bound checks use only explicitly annotated protected turns. A turn with missing results can avoid returning an out-of-range card while still failing its task.

## First failure of each missed Qwen session

| ID | Goal | Lang | Style | Turn | Expected | Observed | Missed checks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| g-002 | watch-excluding-casio | en | conversational | 1 | search_products | search_products | context, constraints |
| g-004 | watch-excluding-casio | zh | conversational | 1 | search_products | search_products | context, constraints |
| g-006 | belt-no-wallet | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-008 | belt-no-wallet | zh | conversational | 1 | search_products | plan_bundle → search_candidates → optimize_bundle → explain_tradeoff | tool_sequence, context, cards, constraints, protected |
| g-012 | white-gloves-black-rejected | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-014 | jackets-with-two-exceptions | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-015 | jackets-with-two-exceptions | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-016 | jackets-with-two-exceptions | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-018 | upper-inclusive-earring | en | conversational | 1 | search_products | search_products | context, constraints, protected, outside |
| g-019 | upper-inclusive-earring | zh | direct | 1 | search_products | search_products | context, constraints |
| g-020 | upper-inclusive-earring | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-022 | blue-jeans-reject-higher-or-equal | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-024 | blue-jeans-reject-higher-or-equal | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-026 | floor-on-available-shoes | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-028 | floor-on-available-shoes | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-030 | avoid-both-sides-on-sandals | en | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-031 | avoid-both-sides-on-sandals | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-032 | avoid-both-sides-on-sandals | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, cards, constraints, protected |
| g-035 | avoid-black-on-current-leggings | zh | direct | 1 | search_products | search_products | context, cards, constraints |
| g-036 | avoid-black-on-current-leggings | zh | conversational | 1 | search_products | search_products | context, cards, constraints |
| g-044 | narrow-white-trainers-omit-nike | zh | conversational | 2 | refine_search | refine_search | context, constraints |
| g-045 | no-budget-bump-on-available-wallet | en | direct | 1 | search_products | search_products | context |
| g-046 | no-budget-bump-on-available-wallet | en | conversational | 1 | search_products | search_products | context |
| g-047 | no-budget-bump-on-available-wallet | zh | direct | 1 | search_products | ask_clarification | tool_sequence, context, protected, no_match |
| g-048 | no-budget-bump-on-available-wallet | zh | conversational | 1 | search_products | ask_clarification | tool_sequence, context, protected, no_match |
| g-049 | stocked-belt-before-price | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-051 | stocked-belt-before-price | zh | direct | 1 | search_products | search_products | context |
| g-052 | stocked-belt-before-price | zh | conversational | 1 | search_products | search_products | context |
| g-054 | no-middle-rating | en | conversational | 2 | choose_product | choose_product | decision |
| g-055 | no-middle-rating | zh | direct | 2 | choose_product | choose_product | decision |
| g-056 | no-middle-rating | zh | conversational | 2 | choose_product | choose_product | decision |
| g-057 | compared-available-better-value | en | direct | 3 | choose_product | choose_product | decision |
| g-058 | compared-available-better-value | en | conversational | 3 | choose_product | choose_product | decision |
| g-061 | reverse-decision-after-filtering | en | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-062 | reverse-decision-after-filtering | en | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-063 | reverse-decision-after-filtering | zh | direct | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
| g-064 | reverse-decision-after-filtering | zh | conversational | 2 | choose_product | ask_clarification | tool_sequence, decision, context, cards, constraints |
