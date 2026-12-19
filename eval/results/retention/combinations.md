# Which decision combinations are new?

Exploratory breakdown of the [same sessions](scores.md) by expected action sequences. The reference set contains 1016 goals from the earlier bilingual suite, six transfer suites and earlier context studies. The grouping uses task labels only.

| Group | Goals | Previous Qwen | Seventh context policy | Context policy | No model history | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| New decision combinations | 87 | 11/348 | 161/348 | 202/348 | 140/348 | +54.9 | +46.5 to +63.2 |
| Of those, new tool sequences | 80 | 11/320 | 146/320 | 188/320 | 125/320 | +55.3 | +46.6 to +64.1 |
| Previously represented combinations | 17 | 13/68 | 36/68 | 41/68 | 36/68 | +41.2 | +17.2 to +62.5 |

A decision combination records the ordered tools for each turn, any pending question, criterion, ordered positions and references to a winner, other product, similar item or cheaper alternative. Changing the wording, product type, colors, price or photo alone cannot create a new combination. A new tool sequence must also differ after dropping everything except the ordered tool names and turn boundaries.

The second row is a subset of the first. The last two columns compare the full context policy with Previous Qwen. Intervals use 10,000 paired bootstrap samples over goals, keeping each contrast together within the group. These are small subsets of simulated tasks. A sequence absent from the earlier evaluations could still occur in the training curriculum.

## Goals with new tool sequences

`after-trip`, `airport-family`, `awaiting-criterion-a`, `awaiting-criterion-b`, `belt-format`, `boutique-compass`, `campus-shuffle`, `canvas-color-a`, `canvas-color-b`, `carry-on-no-stock`, `ceremony-two`, `checkout-notebook`, `companion-abroad`, `copper-memory-a`, `copper-memory-b`, `dawn-pendant`, `dry-run-page`, `fitness-slip`, `four-shelves`, `fresh-cutoff`, `gold-first-a`, `gold-first-b`, `guard-inclusive`, `gym-shower`, `halfway-accessory`, `harbor-earliest`, `label-crosslink`, `lace-crossing`, `lace-lower-bound`, `lanyard-memo`, `long-uncertainty`, `market-loop`, `max-or-millinery`, `midnight-clutch`, `mileage-tie`, `museum-itinerary`, `office-and-court`, `opening-flats-a`, `opening-flats-b`, `overnight-errand`, `paperback-paging`, `photo-or-colour`, `photo-reroute`, `purple-aisle`, `range-transfer-a`, `range-transfer-b`, `receipt-priority`, `river-run-a`, `river-run-b`, `rose-gold`, `runner-card`, `sand-and-sky`, `school-availability-a`, `school-availability-b`, `shelf-transition`, `shoes-and-satchel`, `side-pocket`, `silver-zip`, `sleeve-ticket`, `source-without-shade`, `stacked-sleeves`, `storefront-count`, `threshold-reset`, `trailside-kit`, `transit-circuit`, `turntable`, `two-budgets-later`, `two-panes`, `upper-pocket`, `visual-foundation`, `visual-tread`, `weave-log`, `weekday-weekend`, `weekend-undo`, `window-history-a`, `window-history-b`, `workwear-drift`, `wrist-number-a`, `wrist-number-b`, `wrist-reroute`

## Other goals with new decision combinations

`denim-cap`, `list-interruption`, `midweek-audit`, `missing-piece-of-pair`, `portable-choice`, `rehearsal-wear`, `shop-visits`
