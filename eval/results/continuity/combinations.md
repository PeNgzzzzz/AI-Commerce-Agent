# Which decision combinations are new?

Exploratory breakdown of the [same sessions](scores.md) by expected action sequences. The reference set contains 792 goals from the earlier bilingual suite, six transfer suites and earlier context studies. The grouping uses task labels only.

| Group | Goals | Previous Qwen | Fifth context policy | Context policy | No model history | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| New decision combinations | 44 | 19/176 | 100/176 | 105/176 | 49/176 | +48.9 | +36.0 to +61.6 |
| Of those, new tool sequences | 21 | 12/84 | 50/84 | 55/84 | 29/84 | +51.2 | +32.1 to +68.5 |
| Previously represented combinations | 60 | 71/240 | 158/240 | 158/240 | 98/240 | +36.2 | +27.1 to +45.5 |

A decision combination records the ordered tools for each turn, any pending question, criterion, ordered positions and references to a winner, other product, similar item or cheaper alternative. Changing the wording, product type, colors, price or photo alone cannot create a new combination. A new tool sequence must also differ after dropping everything except the ordered tool names and turn boundaries.

The second row is a subset of the first. The last two columns compare the full context policy with Previous Qwen. Intervals use 10,000 paired bootstrap samples over goals, keeping each contrast together within the group. These are small subsets of simulated tasks. A sequence absent from the earlier evaluations could still occur in the training curriculum.

## Goals with new tool sequences

`a-different-score-wins`, `all-but-the-laptop`, `close-to-the-photo-or-the-card`, `confirm-a-criterion-after-switching`, `daypack-after-a-revision`, `drop-the-ceiling-before-the-final`, `further-down-the-display-a`, `further-down-the-display-b`, `it-will-have-to-be-silver`, `let-the-photo-guide-us`, `next-after-a-decision`, `one-rack-earlier`, `photo-budget-with-a-choice`, `race-day-turn-the-page`, `reset-the-photo-search`, `reverse-at-the-checkout-a`, `reverse-at-the-checkout-b`, `side-pockets-only`, `the-cap-committee-a`, `the-cap-committee-b`, `the-later-camera-result`

## Other goals with new decision combinations

`anniversary-shortlist`, `concert-shoes`, `foreign-money-and-a-delay`, `gallery-to-garden`, `holiday-bag-runner-up`, `ignore-the-sticker`, `keep-the-figure-on-the-form`, `last-two-after-color`, `leave-out-the-corner`, `move-one-to-the-right`, `next-display-case`, `not-the-same-two`, `one-form-two-items`, `one-more-round-a`, `one-more-round-b`, `repeat-on-fresh-shoes-a`, `repeat-on-fresh-shoes-b`, `return-to-the-selected-watch`, `revisit-the-training-budget-a`, `somebody-else-is-paying`, `stretch-and-see-it-through`, `two-changes-then-open`, `wallet-counter-a`
