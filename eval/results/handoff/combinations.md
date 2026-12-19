# Which decision combinations are new?

Exploratory breakdown of the [same sessions](scores.md) by expected action sequences. The reference set contains 584 goals from the earlier bilingual suite, six transfer suites and earlier context studies. The grouping uses task labels only.

| Group | Goals | Previous Qwen | Third context policy | Context policy | No model history | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| New decision combinations | 48 | 11/192 | 112/192 | 119/192 | 65/192 | +56.2 | +47.3 to +65.1 |
| Of those, new tool sequences | 17 | 1/68 | 31/68 | 37/68 | 13/68 | +52.9 | +38.3 to +65.8 |
| Previously represented combinations | 56 | 64/224 | 120/224 | 136/224 | 107/224 | +32.1 | +22.4 to +41.7 |

A decision combination records the ordered tools for each turn, any pending question, criterion, ordered positions and references to a winner, other product, similar item or cheaper alternative. Changing the wording, product type, colors, price or photo alone cannot create a new combination. A new tool sequence must also differ after dropping everything except the ordered tool names and turn boundaries.

The second row is a subset of the first. The last two columns compare the full context policy with Previous Qwen. Intervals use 10,000 paired bootstrap samples over goals, keeping each contrast together within the group. These are small subsets of simulated tasks. A sequence absent from the earlier evaluations could still occur in the training curriculum.

## Goals with new tool sequences

`after-turning-the-page`, `after-two-caps`, `another-photo-vote`, `birthday-on-friday`, `ceiling-lifted`, `one-goal-two-repairs-a`, `one-goal-two-repairs-b`, `replace-a-color-and-compare`, `reuse-the-method-with-new-finalists-a`, `reuse-the-method-with-new-finalists-b`, `set-prices-aside`, `try-a-fresh-row`, `turn-and-read`, `two-hurdles-before-inspection`, `two-uniforms`, `uniform-request-changes`, `weekend-switch`

## Other goals with new decision combinations

`another-look-at-the-rack`, `cover-the-team`, `currency-and-an-open-step-b`, `different-rack`, `dinner-service`, `dress-for-the-podium`, `first-and-last-images`, `middle-against-which-a`, `next-socks-in-line-a`, `numbers-on-two-tabs`, `pick-another-way-on-a-new-page-a`, `pick-another-way-on-a-new-page-b`, `pick-on-the-old-basis-a`, `pick-on-the-old-basis-b`, `price-matters-again`, `price-or-prestige`, `price-was-too-low`, `replacement-color-same-request-a`, `replacement-color-same-request-b`, `rethink-the-delivery`, `revised-gift-list`, `runner-up-color`, `shoe-to-tote`, `sunday-choice`, `swap-the-contender`, `the-plainer-wallet`, `the-second-mentioned-a`, `the-second-mentioned-b`, `wardrobe-budget`, `winner-from-before`, `your-original-order`
