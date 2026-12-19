# Comparing two products and selecting one

This is a post-run review of the [original scores](README.md). All services received the same requests as before. We regraded the saved responses without running any model again.

The label `select` required both products to remain selected after `choose_product`. The decision check required exactly one winner. The two requirements contradicted each other. The [audit](../../comparison_audit.py) removes that duplicate label only where it names the same ordered pair as `among`. The original [scorer](../../context_policy_report.py) still checks the order of both tools, the two displayed products and comparison positions, and the winner calculated from price or rating. Every other check must match the original grade.

The affected requests were `outfit` turn 2, `summer` turn 13.

| Service | Original | Regraded | 3–5 turns | 7–8 turns | 13–16 turns | Correct turns | Qwen calls | Over budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| boundaries | 15/24 | 17/24 | 5/8 | 7/8 | 5/8 | 188/207 | 207 | 1 |
| switches | 15/24 | 16/24 | 6/8 | 7/8 | 3/8 | 188/207 | 207 | 1 |

The length and turn columns use the corrected labels. The following conversations changed from failing to passing.

| Service | Changed conversations |
| --- | --- |
| boundaries | outfit, summer |
| switches | outfit |

Reproduce both sets of scores with `make verify-detours`.
