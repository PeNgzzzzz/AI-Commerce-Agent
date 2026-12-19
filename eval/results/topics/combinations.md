# Which decision combinations are new?

Exploratory breakdown of the [same sessions](scores.md) by expected action sequences. The reference set contains 896 goals from the earlier bilingual suite, six transfer suites and earlier context studies. The grouping uses task labels only.

| Group | Goals | Previous Qwen | Sixth context policy | Context policy | No model history | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| New decision combinations | 91 | 8/364 | 60/364 | 219/364 | 136/364 | +58.0 | +49.7 to +66.0 |
| Of those, new tool sequences | 81 | 7/324 | 47/324 | 193/324 | 119/324 | +57.4 | +48.4 to +66.2 |
| Previously represented combinations | 13 | 28/52 | 39/52 | 38/52 | 36/52 | +19.2 | +3.8 to +38.5 |

A decision combination records the ordered tools for each turn, any pending question, criterion, ordered positions and references to a winner, other product, similar item or cheaper alternative. Changing the wording, product type, colors, price or photo alone cannot create a new combination. A new tool sequence must also differ after dropping everything except the ordered tool names and turn boundaries.

The second row is a subset of the first. The last two columns compare the full context policy with Previous Qwen. Intervals use 10,000 paired bootstrap samples over goals, keeping each contrast together within the group. These are small subsets of simulated tasks. A sequence absent from the earlier evaluations could still occur in the training curriculum.

## Goals with new tool sequences

`a-different-gift`, `archive-capacity`, `as-you-were`, `back-to-standing-order`, `back-to-training-a`, `back-to-training-b`, `backup-wrap`, `bag-or-belt`, `band-on-tour-a`, `band-on-tour-b`, `belt-again`, `blank-swatch`, `boardwalk-debate-a`, `boardwalk-debate-b`, `bridesmaids-earrings`, `cabin-luggage-a`, `cabin-luggage-b`, `carry-through-detours`, `change-just-one-slot`, `change-maker`, `commute-result`, `commuter-shortlist`, `dark-accessories`, `daypack-budget-cycle`, `debating-a-bag`, `delivery-tomorrow`, `desk-to-gym`, `different-drawer`, `dress-watch-rethink`, `family-and-member`, `first-styling-call-a`, `first-styling-call-b`, `full-price-sweater`, `gallery-week`, `indoor-shuffle`, `keep-only-rejected`, `last-stop`, `locker-label-a`, `locker-label-b`, `matching-leather-a`, `matching-leather-b`, `midweek-exercise`, `missing-suitcase`, `most-recent-amendment-a`, `most-recent-amendment-b`, `new-case-same-label`, `no-photo-for-shoes`, `office-break-a`, `office-break-b`, `one-strap-two-jobs`, `original-versus-latest`, `other-side-of-town`, `photo-to-boardroom`, `present-tense`, `quick-boardroom-check`, `rather-keep-looking`, `reconsider-dress-code`, `recover-blue`, `reject-excess`, `return-fit`, `same-as-school-a`, `same-as-school-b`, `save-for-cards-a`, `save-for-cards-b`, `school-kit`, `second-look-trousers`, `shoe-review-cycle`, `spring-conference`, `street-clothes`, `the-initial-match`, `three-to-two`, `tossup-after-sales`, `try-after-reset`, `update-twice`, `urban-shades-a`, `urban-shades-b`, `wallet-order`, `watch-strap-switch`, `weekday-sunglasses`, `weekend-tie`, `winter-glove-pick`

## Other goals with new decision combinations

`annual-dinner`, `brisk-morning`, `change-currency-when-switching`, `context-from-image`, `floor-sticks`, `jeans-change-one-thing`, `no-meetup`, `rescue-and-compare`, `step-up-denim`, `warm-to-formal`
