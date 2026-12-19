# Which decision combinations are new?

Exploratory breakdown of the [same sessions](scores.md) by expected action sequences. The reference set contains 480 goals from the earlier bilingual suite, six transfer suites and earlier context studies. The grouping uses task labels only.

| Group | Goals | Previous Qwen | Second context policy | Context policy | No model history | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| New decision combinations | 48 | 16/192 | 101/192 | 131/192 | 79/192 | +59.9 | +50.5 to +68.9 |
| Of those, new tool sequences | 10 | 3/40 | 27/40 | 35/40 | 23/40 | +80.0 | +67.5 to +92.5 |
| Previously represented combinations | 56 | 84/224 | 122/224 | 142/224 | 117/224 | +25.9 | +18.1 to +33.5 |

A decision combination records the ordered tools for each turn, any pending question, criterion, ordered positions and references to a winner, other product, similar item or cheaper alternative. Changing the wording, product type, colors, price or photo alone cannot create a new combination. A new tool sequence must also differ after dropping everything except the ordered tool names and turn boundaries.

The second row is a subset of the first. The last two columns compare the full context policy with Previous Qwen. Intervals use 10,000 paired bootstrap samples over goals, keeping each contrast together within the group. These are small subsets of simulated tasks. A sequence absent from the earlier evaluations could still occur in the training curriculum.

## Goals with new tool sequences

`at-the-dance`, `beyond-what-i-tried`, `budget-repair-keeps-the-verb-a`, `contrast-then-choose`, `lighter-travel`, `looking-beyond-the-first-page`, `one-constraint-travels`, `only-available-ones`, `read-the-next-candidates`, `two-changes-to-the-pool`

## Other goals with new decision combinations

`a-different-verb-for-the-same-number-a`, `a-test-for-another-pair-a`, `a-test-for-another-pair-b`, `all-three-on-display`, `alternative-rule-on-another-page-a`, `alternative-rule-on-another-page-b`, `another-line-same-vote`, `budget-repair-keeps-the-verb-b`, `colleague-retirement`, `come-back-to-the-verdict`, `concert-on-the-lawn`, `decide-from-photo`, `deferred-steps-for-the-trip`, `earlier-rule-after-a-question-a`, `earlier-rule-after-a-question-b`, `farewell-fund`, `image-corner-items`, `last-minute-flight`, `leather-for-the-office`, `matching-the-daypack`, `night-class`, `one-position-back-a`, `one-position-back-b`, `one-spot-further`, `open-card-and-the-last-a`, `open-card-and-the-last-b`, `order-reverses-the-answer-a`, `redraw-the-line`, `resume-which-two-a`, `reversal-for-weekend`, `second-row-discount`, `silver-pair-detour`, `spend-the-grant`, `the-one-left-behind`, `tight-shipping-deadline`, `two-different-straps`, `two-good-numbers`, `two-sides-of-center`
