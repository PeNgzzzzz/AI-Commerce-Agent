# First failed checks by dialogue

Cells show the first failed turn and every check it missed under the frozen labels. Each group of four rows shares a goal. The sensitivity check for g-093 through g-096 is in [the scorecard](scores.md#label-audit). See the [task file](../../generalization_tasks.jsonl) for the text and labels.

| ID | Goal | Language | Wording | initial | local | selective | hybrid | model |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| g-001 | dress-ceiling | en | direct | pass | pass | pass | pass | pass |
| g-002 | dress-ceiling | en | conversational | 1 · context, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| g-003 | dress-ceiling | zh | direct | pass | pass | pass | pass | pass |
| g-004 | dress-ceiling | zh | conversational | 1 · context, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| g-005 | office-open-cap | en | direct | pass | pass | pass | pass | pass |
| g-006 | office-open-cap | en | conversational | 1 · context, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| g-007 | office-open-cap | zh | direct | pass | pass | pass | pass | 1 · accepted |
| g-008 | office-open-cap | zh | conversational | 1 · context, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| g-009 | socks-floor | en | direct | pass | pass | pass | pass | pass |
| g-010 | socks-floor | en | conversational | 1 · context, constraints, protected | 1 · context, constraints, protected | 1 · context, constraints, protected | 1 · context, constraints, protected | 1 · context, constraints, protected |
| g-011 | socks-floor | zh | direct | 1 · tool_sequence, context, cards, constraints | pass | pass | pass | pass |
| g-012 | socks-floor | zh | conversational | 1 · context, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| g-013 | sweater-interval | en | direct | pass | pass | pass | pass | pass |
| g-014 | sweater-interval | en | conversational | pass | pass | pass | pass | pass |
| g-015 | sweater-interval | zh | direct | pass | pass | pass | pass | pass |
| g-016 | sweater-interval | zh | conversational | 1 · context, protected | 1 · context, protected | 1 · context, protected | 1 · context, protected | 1 · context, protected |
| g-017 | tie-open-floor | en | direct | pass | pass | pass | pass | pass |
| g-018 | tie-open-floor | en | conversational | 1 · context, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| g-019 | tie-open-floor | zh | direct | 1 · tool_sequence, context, cards, constraints | pass | pass | pass | pass |
| g-020 | tie-open-floor | zh | conversational | 1 · context, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| g-021 | earring-change | en | direct | 1 · context, constraints, protected | pass | pass | pass | pass |
| g-022 | earring-change | en | conversational | 1 · context, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| g-023 | earring-change | zh | direct | 1 · context, constraints, protected | pass | pass | pass | pass |
| g-024 | earring-change | zh | conversational | 1 · context, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| g-025 | trouser-allowance | en | direct | pass | pass | pass | pass | pass |
| g-026 | trouser-allowance | en | conversational | 1 · context, constraints, protected | 1 · context, constraints, protected | 1 · context, constraints, protected | 1 · context, constraints, protected | 1 · context, constraints, protected |
| g-027 | trouser-allowance | zh | direct | pass | pass | pass | pass | pass |
| g-028 | trouser-allowance | zh | conversational | 1 · context, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected | 1 · tool_sequence, context, cards, constraints, protected |
| g-029 | zero-room | en | direct | pass | pass | pass | pass | pass |
| g-030 | zero-room | en | conversational | pass | pass | pass | pass | pass |
| g-031 | zero-room | zh | direct | 1 · context | pass | pass | pass | pass |
| g-032 | zero-room | zh | conversational | 1 · context, cards, protected, no_match | 1 · tool_sequence, context, protected, no_match | 1 · tool_sequence, context, protected, no_match | 1 · tool_sequence, context, protected, no_match | 1 · tool_sequence, context, protected, no_match |
| g-033 | skirt-middle | en | direct | pass | pass | pass | pass | pass |
| g-034 | skirt-middle | en | conversational | 2 · tool_sequence, reference, context, constraints | 2 · tool_sequence, reference, context, constraints | 2 · tool_sequence, reference, context, constraints | 2 · tool_sequence, reference, context | 2 · accepted |
| g-035 | skirt-middle | zh | direct | pass | pass | pass | pass | pass |
| g-036 | skirt-middle | zh | conversational | pass | pass | pass | pass | 2 · accepted |
| g-037 | outer-two | en | direct | pass | pass | pass | pass | pass |
| g-038 | outer-two | en | conversational | pass | pass | pass | pass | pass |
| g-039 | outer-two | zh | direct | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · accepted |
| g-040 | outer-two | zh | conversational | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | pass | pass |
| g-041 | prior-order | en | direct | 3 · tool_sequence, reference, context, cards, constraints | pass | pass | pass | 3 · accepted |
| g-042 | prior-order | en | conversational | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · accepted |
| g-043 | prior-order | zh | direct | 3 · tool_sequence, reference | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 1 · accepted |
| g-044 | prior-order | zh | conversational | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference | 1 · accepted |
| g-045 | photo-last | en | direct | pass | pass | pass | pass | pass |
| g-046 | photo-last | en | conversational | 2 · tool_sequence, reference, context, cards | 2 · tool_sequence, reference, context, cards | 2 · tool_sequence, reference, context, cards | 2 · tool_sequence, reference, context, cards | 2 · accepted |
| g-047 | photo-last | zh | direct | pass | pass | pass | pass | pass |
| g-048 | photo-last | zh | conversational | 2 · tool_sequence, reference, context, cards | 2 · tool_sequence, reference, context, cards | 2 · tool_sequence, reference, context, cards | 2 · tool_sequence, reference, context | 2 · tool_sequence, reference, context |
| g-049 | repeat-focus | en | direct | pass | pass | pass | pass | 3 · accepted |
| g-050 | repeat-focus | en | conversational | 3 · tool_sequence, reference, context, constraints | 3 · tool_sequence, reference, context, constraints | 3 · tool_sequence, reference, context, constraints | 3 · tool_sequence, reference, context, constraints | 3 · accepted |
| g-051 | repeat-focus | zh | direct | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | 3 · tool_sequence, reference, context, cards, constraints | pass | pass |
| g-052 | repeat-focus | zh | conversational | pass | pass | pass | pass | pass |
| g-053 | below-anchor | en | direct | 1 · context | 1 · context | 1 · context | 1 · context | 1 · accepted |
| g-054 | below-anchor | en | conversational | 1 · context | 1 · context | 1 · context | 1 · context | 1 · accepted |
| g-055 | below-anchor | zh | direct | pass | pass | pass | pass | 2 · accepted |
| g-056 | below-anchor | zh | conversational | 2 · tool_sequence, reference, context, constraints | 2 · tool_sequence, reference, context, constraints | 2 · tool_sequence, reference, context, constraints | 2 · tool_sequence, reference, context, constraints | 2 · accepted |
| g-057 | out-of-range | en | direct | pass | pass | pass | pass | 2 · accepted |
| g-058 | out-of-range | en | conversational | pass | pass | pass | pass | 2 · accepted |
| g-059 | out-of-range | zh | direct | 1 · tool_sequence, context, cards, constraints | pass | pass | pass | 2 · accepted |
| g-060 | out-of-range | zh | conversational | 1 · tool_sequence, context, cards, constraints | pass | pass | pass | 2 · accepted |
| g-061 | similar-photo | en | direct | pass | pass | pass | pass | 2 · accepted |
| g-062 | similar-photo | en | conversational | 2 · tool_sequence, reference, context, constraints | 2 · tool_sequence, reference, context, constraints | 2 · tool_sequence, reference, context, constraints | 2 · tool_sequence, reference, context, constraints | 2 · tool_sequence, reference, context, constraints |
| g-063 | similar-photo | zh | direct | pass | pass | pass | pass | 2 · accepted |
| g-064 | similar-photo | zh | conversational | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | 2 · tool_sequence, reference, context, cards, constraints | pass | 2 · accepted |
| g-065 | two-best-reviews | en | direct | 3 · tool_sequence, decision, context, constraints | pass | pass | pass | 3 · accepted |
| g-066 | two-best-reviews | en | conversational | 3 · tool_sequence, decision, context, constraints | 3 · tool_sequence, decision, context, constraints | 3 · tool_sequence, decision, context, constraints | 3 · tool_sequence, decision | 3 · tool_sequence, decision |
| g-067 | two-best-reviews | zh | direct | 1 · tool_sequence, context, cards, constraints | pass | pass | pass | 3 · accepted |
| g-068 | two-best-reviews | zh | conversational | 1 · tool_sequence, context, cards, constraints | pass | pass | pass | 3 · accepted |
| g-069 | odd-budget | en | direct | 2 · tool_sequence, decision, context, cards, constraints | pass | pass | pass | pass |
| g-070 | odd-budget | en | conversational | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · accepted |
| g-071 | odd-budget | zh | direct | 2 · tool_sequence, decision, context, cards, constraints | pass | pass | pass | pass |
| g-072 | odd-budget | zh | conversational | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · accepted |
| g-073 | unknown-objective | en | direct | 1 · context | 1 · context | 1 · context | 1 · context | 1 · accepted |
| g-074 | unknown-objective | en | conversational | 1 · context | 1 · context | 1 · context | 1 · context | 1 · accepted |
| g-075 | unknown-objective | zh | direct | 1 · tool_sequence, context, cards, constraints | pass | pass | pass | 2 · accepted |
| g-076 | unknown-objective | zh | conversational | 1 · tool_sequence, context, cards, constraints | 2 · scope, context | 2 · scope, context | 2 · scope, context | 2 · accepted |
| g-077 | rating-wins | en | direct | 2 · tool_sequence, decision, context, constraints | pass | pass | pass | pass |
| g-078 | rating-wins | en | conversational | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · accepted |
| g-079 | rating-wins | zh | direct | 2 · tool_sequence, decision, context, cards, constraints | pass | pass | pass | pass |
| g-080 | rating-wins | zh | conversational | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context, cards, constraints | 2 · tool_sequence, decision, context | 2 · tool_sequence, decision, context |
| g-081 | whole-after-subset | en | direct | 2 · tool_sequence, reference, context | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · accepted |
| g-082 | whole-after-subset | en | conversational | 2 · tool_sequence, reference, context | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · accepted |
| g-083 | whole-after-subset | zh | direct | 1 · context, constraints | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · accepted |
| g-084 | whole-after-subset | zh | conversational | 1 · context, constraints | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · tool_sequence, reference | 2 · accepted |
| g-085 | ask-then-answer | en | direct | pass | pass | pass | pass | 2 · accepted |
| g-086 | ask-then-answer | en | conversational | 3 · tool_sequence, decision, context, constraints | 3 · tool_sequence, decision, context, constraints | 3 · tool_sequence, decision, context, constraints | 3 · tool_sequence, decision | 2 · accepted |
| g-087 | ask-then-answer | zh | direct | 2 · scope, context | 2 · scope, context | 2 · scope, context | 2 · scope, context | 2 · accepted |
| g-088 | ask-then-answer | zh | conversational | 2 · scope, context | 2 · scope, context | 2 · scope, context | 2 · scope, context | 2 · accepted |
| g-089 | first-search-pick | en | direct | pass | pass | pass | pass | pass |
| g-090 | first-search-pick | en | conversational | pass | pass | pass | pass | 1 · accepted |
| g-091 | first-search-pick | zh | direct | pass | pass | pass | pass | pass |
| g-092 | first-search-pick | zh | conversational | 1 · tool_sequence, decision, context | 1 · tool_sequence, decision, context | 1 · tool_sequence, decision, context | 1 · tool_sequence, decision, context | 1 · accepted |
| g-093 | equal-prices | en | direct | 1 · context, protected | 1 · context, protected | 1 · context, protected | 1 · context, protected | 1 · context, protected |
| g-094 | equal-prices | en | conversational | 1 · context, protected | 1 · context, protected | 1 · context, protected | 1 · context, protected | 1 · context, protected |
| g-095 | equal-prices | zh | direct | 1 · context, protected | 1 · context, protected | 1 · context, protected | 1 · context, protected | 1 · accepted |
| g-096 | equal-prices | zh | conversational | 1 · context, protected | 1 · context, protected | 1 · context, protected | 1 · context, protected | 1 · accepted |
| g-097 | swap-shade | en | direct | pass | pass | pass | pass | 1 · accepted |
| g-098 | swap-shade | en | conversational | pass | pass | pass | pass | 1 · accepted |
| g-099 | swap-shade | zh | direct | pass | pass | pass | pass | 2 · accepted |
| g-100 | swap-shade | zh | conversational | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints |
| g-101 | change-price | en | direct | pass | pass | pass | pass | 2 · accepted |
| g-102 | change-price | en | conversational | 2 · tool_sequence, context, constraints, protected | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints |
| g-103 | change-price | zh | direct | pass | pass | pass | pass | 1 · accepted |
| g-104 | change-price | zh | conversational | pass | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 1 · accepted |
| g-105 | lift-shade | en | direct | 2 · tool_sequence, context, cards, constraints | pass | pass | pass | 2 · accepted |
| g-106 | lift-shade | en | conversational | 2 · context | 2 · context | 2 · context | 2 · context | 2 · accepted |
| g-107 | lift-shade | zh | direct | pass | pass | pass | pass | 1 · accepted |
| g-108 | lift-shade | zh | conversational | 2 · tool_sequence, context | 2 · tool_sequence, context | 2 · tool_sequence, context | 2 · tool_sequence, context | 1 · accepted |
| g-109 | carry-cap | en | direct | pass | pass | pass | pass | 2 · accepted |
| g-110 | carry-cap | en | conversational | 2 · context, protected | 2 · context, protected | 2 · context, protected | 2 · context, protected | 2 · accepted |
| g-111 | carry-cap | zh | direct | pass | pass | pass | pass | 2 · accepted |
| g-112 | carry-cap | zh | conversational | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints |
| g-113 | keep-on-page | en | direct | 2 · tool_sequence, context, constraints | 2 · tool_sequence, context, constraints | 2 · tool_sequence, context, constraints | pass | pass |
| g-114 | keep-on-page | en | conversational | 2 · tool_sequence, context, constraints | 2 · tool_sequence, context, constraints | 2 · tool_sequence, context, constraints | pass | pass |
| g-115 | keep-on-page | zh | direct | 1 · tool_sequence, context, cards, constraints | pass | pass | pass | 2 · accepted |
| g-116 | keep-on-page | zh | conversational | 1 · tool_sequence, context, cards, constraints | 2 · tool_sequence, pagination, context, cards, constraints | 2 · tool_sequence, pagination, context, cards, constraints | 2 · tool_sequence, pagination, context, constraints | 2 · accepted |
| g-117 | photo-shade | en | direct | pass | pass | pass | pass | 2 · accepted |
| g-118 | photo-shade | en | conversational | pass | pass | pass | pass | 2 · accepted |
| g-119 | photo-shade | zh | direct | 2 · context | pass | pass | pass | 2 · accepted |
| g-120 | photo-shade | zh | conversational | 2 · context | pass | pass | pass | 2 · accepted |
| g-121 | photo-limit | en | direct | pass | pass | pass | pass | 2 · accepted |
| g-122 | photo-limit | en | conversational | 2 · context, constraints, protected | 2 · context, constraints, protected | 2 · context, constraints, protected | 2 · context, constraints, protected | 2 · accepted |
| g-123 | photo-limit | zh | direct | pass | pass | pass | pass | 2 · accepted |
| g-124 | photo-limit | zh | conversational | 2 · context, constraints, protected | 2 · tool_sequence, context, cards, constraints, protected | 2 · tool_sequence, context, cards, constraints, protected | 2 · tool_sequence, context, cards, constraints, protected | 2 · tool_sequence, context, cards, constraints, protected |
| g-125 | price-then-type | en | direct | 1 · tool_sequence, context, cards | 1 · tool_sequence, context, cards | 1 · tool_sequence, context, cards | 1 · tool_sequence, context, cards | 1 · accepted |
| g-126 | price-then-type | en | conversational | 1 · tool_sequence, context, cards | 1 · tool_sequence, context, cards | 1 · tool_sequence, context, cards | 1 · tool_sequence, context, cards | 1 · accepted |
| g-127 | price-then-type | zh | direct | 1 · tool_sequence, context, cards, protected | pass | pass | pass | 1 · accepted |
| g-128 | price-then-type | zh | conversational | 1 · tool_sequence, context, cards, protected | pass | pass | pass | 1 · accepted |
| g-129 | second-shade | en | direct | 1 · tool_sequence, observations, context | pass | pass | pass | pass |
| g-130 | second-shade | en | conversational | 1 · tool_sequence, observations, context | 1 · tool_sequence, observations, context | 1 · tool_sequence, observations, context | 1 · tool_sequence, observations, context | 1 · tool_sequence, observations, context |
| g-131 | second-shade | zh | direct | 1 · tool_sequence, observations, context | pass | pass | pass | pass |
| g-132 | second-shade | zh | conversational | 1 · tool_sequence, observations, context, constraints, protected | 1 · tool_sequence, observations, context, cards, constraints, protected | 1 · tool_sequence, observations, context, cards, constraints, protected | 1 · tool_sequence, observations, context, cards, constraints, protected | 1 · tool_sequence, observations, context, cards, constraints, protected |
| g-133 | first-shade | en | direct | 1 · context | pass | pass | pass | pass |
| g-134 | first-shade | en | conversational | 1 · tool_sequence, observations, context, cards, constraints | 1 · tool_sequence, observations, context, cards, constraints | 1 · tool_sequence, observations, context, cards, constraints | 1 · tool_sequence, observations, context, cards, constraints | 1 · accepted |
| g-135 | first-shade | zh | direct | 1 · context | pass | pass | pass | pass |
| g-136 | first-shade | zh | conversational | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 1 · context, constraints | 1 · accepted |
| g-137 | other-brand | en | direct | 1 · tool_sequence, observations, context, constraints | 1 · tool_sequence, observations, context, constraints | 1 · tool_sequence, observations, context, constraints | 1 · tool_sequence, observations, context, constraints | 1 · tool_sequence, observations, context, constraints |
| g-138 | other-brand | en | conversational | 1 · tool_sequence, observations, context, cards, constraints, protected | 1 · tool_sequence, observations, context, cards, constraints, protected | 1 · tool_sequence, observations, context, cards, constraints, protected | 1 · tool_sequence, observations, context, cards, constraints, protected | 1 · tool_sequence, observations, context, cards, constraints, protected |
| g-139 | other-brand | zh | direct | 1 · tool_sequence, observations, context | pass | pass | pass | pass |
| g-140 | other-brand | zh | conversational | 1 · tool_sequence, observations, context | 1 · tool_sequence, observations, context | 1 · tool_sequence, observations, context | 1 · tool_sequence, observations, context | 1 · tool_sequence, observations, context |
| g-141 | decline-price | en | direct | pass | pass | pass | pass | pass |
| g-142 | decline-price | en | conversational | 2 · tool_sequence, context | 2 · tool_sequence, context | 2 · tool_sequence, context | 2 · tool_sequence, context | 2 · tool_sequence, context |
| g-143 | decline-price | zh | direct | pass | pass | pass | pass | 1 · accepted |
| g-144 | decline-price | zh | conversational | 2 · tool_sequence, context | 2 · tool_sequence, context | 2 · tool_sequence, context | 2 · tool_sequence, context | 1 · accepted |
| g-145 | accept-just-price | en | direct | pass | pass | pass | pass | pass |
| g-146 | accept-just-price | en | conversational | pass | pass | pass | pass | 2 · accepted |
| g-147 | accept-just-price | zh | direct | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 1 · accepted |
| g-148 | accept-just-price | zh | conversational | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 1 · accepted |
| g-149 | revise-limit | en | direct | 2 · tool_sequence, context, cards, constraints | pass | pass | pass | 2 · accepted |
| g-150 | revise-limit | en | conversational | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence | 2 · tool_sequence | 2 · tool_sequence | 2 · tool_sequence |
| g-151 | revise-limit | zh | direct | 1 · tool_sequence, context, no_match | pass | pass | pass | 2 · accepted |
| g-152 | revise-limit | zh | conversational | 1 · tool_sequence, context, no_match | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints | 2 · tool_sequence, context, cards, constraints |
| g-153 | repair-scope | en | direct | 2 · context | pass | pass | pass | 2 · accepted |
| g-154 | repair-scope | en | conversational | 2 · context | pass | pass | pass | 2 · accepted |
| g-155 | repair-scope | zh | direct | 3 · tool_sequence, decision | pass | pass | pass | 1 · accepted |
| g-156 | repair-scope | zh | conversational | 3 · tool_sequence, decision | pass | pass | pass | 1 · accepted |
| g-157 | question-is-not-consent | en | direct | pass | pass | pass | pass | pass |
| g-158 | question-is-not-consent | en | conversational | pass | pass | pass | pass | pass |
| g-159 | question-is-not-consent | zh | direct | pass | pass | pass | pass | pass |
| g-160 | question-is-not-consent | zh | conversational | pass | pass | pass | pass | pass |
| g-161 | collar-knot | en | direct | 1 · intent | 1 · intent | 1 · intent | 1 · intent | 1 · accepted |
| g-162 | collar-knot | en | conversational | 1 · intent | 1 · intent | 1 · intent | 1 · intent | 1 · accepted |
| g-163 | collar-knot | zh | direct | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · intent | 1 · intent | 1 · accepted |
| g-164 | collar-knot | zh | conversational | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · accepted |
| g-165 | shoulder-clips | en | direct | 1 · intent | 1 · intent | 1 · intent | 1 · intent | 1 · accepted |
| g-166 | shoulder-clips | en | conversational | 1 · intent | 1 · intent | 1 · intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent |
| g-167 | shoulder-clips | zh | direct | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · intent | 1 · intent | 1 · accepted |
| g-168 | shoulder-clips | zh | conversational | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · intent | 1 · intent | 1 · accepted |
| g-169 | small-phone-case | en | direct | 1 · intent | 1 · intent | 1 · intent | 1 · intent | 1 · accepted |
| g-170 | small-phone-case | en | conversational | 1 · intent | 1 · intent | pass | 1 · intent | 1 · accepted |
| g-171 | small-phone-case | zh | direct | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · accepted |
| g-172 | small-phone-case | zh | conversational | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · accepted |
| g-173 | shoe-liner | en | direct | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · accepted |
| g-174 | shoe-liner | en | conversational | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · accepted |
| g-175 | shoe-liner | zh | direct | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · accepted |
| g-176 | shoe-liner | zh | conversational | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · accepted |
| g-177 | ring-charm | en | direct | pass | pass | pass | 1 · intent | 1 · accepted |
| g-178 | ring-charm | en | conversational | 1 · intent | 1 · intent | 1 · intent | pass | pass |
| g-179 | ring-charm | zh | direct | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · accepted |
| g-180 | ring-charm | zh | conversational | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · intent | 1 · intent | 1 · accepted |
| g-181 | toe-post | en | direct | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · accepted |
| g-182 | toe-post | en | conversational | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · context, intent |
| g-183 | toe-post | zh | direct | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · context, intent | 1 · accepted |
| g-184 | toe-post | zh | conversational | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · intent | 1 · intent | 1 · accepted |
| g-185 | wedding-band | en | direct | pass | pass | pass | pass | 1 · accepted |
| g-186 | wedding-band | en | conversational | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · accepted |
| g-187 | wedding-band | zh | direct | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | pass | pass | 1 · accepted |
| g-188 | wedding-band | zh | conversational | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | pass | pass | 1 · accepted |
| g-189 | bath-aftercare | en | direct | 1 · intent | 1 · intent | 1 · intent | 1 · intent | 1 · accepted |
| g-190 | bath-aftercare | en | conversational | 1 · intent | 1 · intent | 1 · intent | 1 · intent | 1 · accepted |
| g-191 | bath-aftercare | zh | direct | 1 · tool_sequence, context, cards, intent | 1 · tool_sequence, context, cards, intent | 1 · intent | 1 · intent | 1 · accepted |
| g-192 | bath-aftercare | zh | conversational | 1 · tool_sequence, cards, intent | 1 · tool_sequence, cards, intent | 1 · intent | 1 · intent | 1 · accepted |
