# Which decision combinations are new?

Exploratory breakdown of the [same sessions](scores.md) by expected action sequences. The reference set contains 688 goals from the earlier bilingual suite, six transfer suites and earlier context studies. The grouping uses task labels only.

| Group | Goals | Previous Qwen | Fourth context policy | Context policy | No model history | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| New decision combinations | 52 | 16/208 | 117/208 | 138/208 | 69/208 | +58.7 | +48.7 to +67.9 |
| Of those, new tool sequences | 20 | 3/80 | 44/80 | 49/80 | 23/80 | +57.5 | +42.1 to +71.1 |
| Previously represented combinations | 52 | 63/208 | 110/208 | 111/208 | 88/208 | +23.1 | +14.6 to +31.4 |

A decision combination records the ordered tools for each turn, any pending question, criterion, ordered positions and references to a winner, other product, similar item or cheaper alternative. Changing the wording, product type, colors, price or photo alone cannot create a new combination. A new tool sequence must also differ after dropping everything except the ordered tool names and turn boundaries.

The second row is a subset of the first. The last two columns compare the full context policy with Previous Qwen. Intervals use 10,000 paired bootstrap samples over goals, keeping each contrast together within the group. These are small subsets of simulated tasks. A sequence absent from the earlier evaluations could still occur in the training curriculum.

## Goals with new tool sequences

`back-to-the-first-test-a`, `back-to-the-first-test-b`, `back-to-the-shortlist`, `copy-the-cut`, `correct-twice-then-compare`, `inspect-the-photo-finalists`, `new-favorites-old-goal`, `next-page-best-value`, `open-the-winner-on-camera`, `photo-corners`, `picture-detail-neighbor`, `preference-after-a-cut-a`, `preference-after-a-cut-b`, `relaxation-after-the-conversion`, `revisit-an-old-result`, `spend-a-little-less`, `sunglass-fit`, `the-same-rules`, `try-in-another-color`, `two-clarifications`

## Other goals with new decision combinations

`a-different-shortlist-now`, `birthday-studs`, `branch-back-out`, `conference-lunch`, `day-out-with-the-camera`, `does-it-come-for-less`, `fair-price-different-finish-a`, `fair-price-different-finish-b`, `find-the-right-color-and-finish`, `finish-my-shortlist-a`, `first-named-not-focused-a`, `first-named-not-focused-b`, `flat-shoes-with-an-aside`, `for-the-hour-hand`, `ignore-price-or-recommend-b`, `keep-the-color-limit-a`, `keep-the-color-limit-b`, `later-the-same-night-a`, `later-the-same-night-b`, `next-possibilities`, `on-the-river`, `one-too-far`, `opposite-criterion-same-positions-a`, `opposite-criterion-same-positions-b`, `ready-for-the-trip`, `road-bag-order`, `side-by-side-after-a-detour`, `snow-on-the-horizon`, `switch-from-stars`, `tell-me-who-liked-them`, `the-one-we-passed-on`, `turn-the-display`
