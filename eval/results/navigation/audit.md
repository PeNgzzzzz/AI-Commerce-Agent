# Comparing two products and selecting one

This is a post-run review of the [original scores](README.md). All services received the same requests as before. We regraded the saved responses without running any model again.

The label `select` required both products to remain selected after `choose_product`. The decision check required exactly one winner. The two requirements contradicted each other. The [audit](../../comparison_audit.py) removes that duplicate label only where it names the same ordered pair as `among`. The original [scorer](../../context_policy_report.py) still checks the order of both tools, the two displayed products and comparison positions, and the winner calculated from price or rating. Every other check must match the original grade.

The affected requests were `wedding-guest` turn 5, `menswear` turn 5, `office-wardrobe` turn 10, `interviews` turn 24.

| Service | Original | Regraded | 5–8 turns | 10–15 turns | 23–31 turns | Correct turns | Qwen calls | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| continuity | 0/36 | 1/36 | 1/12 | 0/12 | 0/12 | 309/534 | 509 | 14 |
| boundaries | 17/36 | 19/36 | 10/12 | 6/12 | 3/12 | 477/534 | 534 | 0 |
| switches | 16/36 | 18/36 | 10/12 | 5/12 | 3/12 | 478/534 | 534 | 0 |
| parser | 18/36 | 20/36 | 10/12 | 7/12 | 3/12 | 484/534 | 534 | 0 |
| positions | 17/36 | 19/36 | 10/12 | 6/12 | 3/12 | 485/534 | 534 | 0 |
| navigation | 17/36 | 19/36 | 10/12 | 6/12 | 3/12 | 485/534 | 534 | 0 |

The length and turn columns use the corrected labels. The following conversations changed from failing to passing.

| Service | Changed conversations |
| --- | --- |
| continuity | wedding-guest |
| boundaries | wedding-guest, menswear |
| switches | wedding-guest, menswear |
| parser | wedding-guest, menswear |
| positions | wedding-guest, menswear |
| navigation | wedding-guest, menswear |

The [supplementary comparison](earlier/comparison.json) uses the earlier [service](../continuity/README.md) that preceded category memory. It was added before inference after the scripts were drafted. The other five configurations were fixed before drafting. Every conversation requires a category return. The earlier service lacked this capability, so these results apply specifically to that workload.

The HTTP client rejected a non-ASCII session ID before conversation six in the first run. We changed only the [session IDs](header/aliases.json) and restarted from empty sessions. A [test](../../../tests/test_navigation_analysis.py) reconstructs the [first file hash](header/first.json) from the new IDs. The requests and expected actions are identical.

Reproduce both sets of scores with `make verify-navigation`.
