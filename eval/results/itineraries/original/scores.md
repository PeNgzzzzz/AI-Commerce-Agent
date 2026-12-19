# Regression on the original 245 turns

The prior selective policy was developed against these scripts. Both policies use guarded LambdaMART, the same catalog and Qwen backbone. Each complete session must pass every check, including tool order. The archived baseline counts generation requests. The new policy counts transformer forwards on text turns. The total includes eleven image uploads. These scripts influenced development and measure regressions.

| Suite | Turns | Prior sessions | Prior calls | New sessions | Text turns with Qwen | Fallback or failure |
| --- | --- | --- | --- | --- | --- | --- |
| standard | 107 | 43/43 | 0 | 43/43 | 91/100 | 0 |
| audit | 32 | 12/12 | 0 | 12/12 | 28/30 | 0 |
| decisions | 60 | 30/30 | 2 | 29/30 | 56/59 | 0 |
| validation | 46 | 20/20 | 1 | 18/20 | 44/45 | 0 |
| All | 245 | 105/105 | 3 | 102/105 | 219/234 | 0 |

## First failure per missed session

| Suite | ID | Turn | Expected | Observed | Missed checks |
| --- | --- | --- | --- | --- | --- |
| decisions | contradicting-goals | 3 | ask_clarification | choose_product | tool_sequence, context, cards |
| validation | neck-layer | 1 | search_products | search_products | intent |
| validation | wrist-decoration | 1 | search_products | search_products | intent |
