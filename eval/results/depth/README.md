# Can an early correction still change the answer on turn 64?

The [12 pairs](../../depth_tasks.jsonl) change just one request. In six pairs the shopper changes the amount on turn 2. In six the shopper chooses by price or rating on turn 3. Each language group has two of each. The shopper visits four other categories, filling the saved searches. The last three messages are identical within each pair. They ask to borrow only the revised price for a different category, restore the donor with its own availability constraint and choose by its earlier criterion. The checks include the requested criterion even when the winners coincide.

Each short case runs again from an empty session with 54 intervening requests. The [generator](../../depth_probe.py) cycles through the other categories, asking to compare, choose, read details and change pages. It reuses wording on purpose. There are 5 or 59 intervening requests between the first decision and restoring its category. Neither service receives more than one raw exchange. A mistake stays in the history. These are controlled variations of 12 scripts, separate from the [48 independent conversations](../itineraries/README.md).

## Out of 24 sessions at each length

| Service | Length | All steps | Borrow | Restore | Choose | All three | Correct turns | Turns | Qwen calls | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| references | 10 | 2/24 | 10 | 18 | 14 | 6 | 196 | 240 | 238 | 1 |
| references | 64 | 0/24 | 4 | 4 | 2 | 2 | 626 | 1536 | 1534 | 348 |
| itineraries | 10 | 2/24 | 10 | 18 | 14 | 6 | 198 | 240 | 238 | 1 |
| itineraries | 64 | 0/24 | 4 | 4 | 2 | 2 | 628 | 1536 | 1534 | 348 |

## Did the same ending survive a longer conversation?

This counts each of the 24 opening histories once. The ending passes when all three final turns pass.

| Service | Both lengths | Only 10 | Only 64 | Neither |
| --- | --- | --- | --- | --- |
| references | 2 | 4 | 0 | 18 |
| itineraries | 2 | 4 | 0 | 18 |

## Both histories have to work

A history passes this diagnostic when the last three requests all pass. An earlier failure can still affect these answers. Each row covers six pairs. Full-session success above requires every intervening turn as well.

| Service | Length | Changed field | Both | One | Neither |
| --- | --- | --- | --- | --- | --- |
| references | 10 | budget | 1 | 0 | 5 |
| references | 10 | priority | 2 | 0 | 4 |
| references | 64 | budget | 0 | 0 | 6 |
| references | 64 | priority | 1 | 0 | 5 |
| itineraries | 10 | budget | 1 | 0 | 5 |
| itineraries | 10 | priority | 2 | 0 | 4 |
| itineraries | 64 | budget | 0 | 0 | 6 |
| itineraries | 64 | priority | 1 | 0 | 5 |

The [protocol](protocol.json) fixes the two versions, the source scripts and the full expanded requests before replay. The source and target pairs do not occur together in a request from any of the seven previous conversation samples. Run `make verify-depth` to regrade these recordings or `make -j1 eval-depth` to run both services in sequence.
