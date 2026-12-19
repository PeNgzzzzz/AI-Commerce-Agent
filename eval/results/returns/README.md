# Returning to a revised search after three interruptions

The new policy completed **318/384** entire sessions. The [previous policy](../interruptions/README.md) completed **302/384** on the same inputs. Each of 24 category triples has two possible endings, two history lengths and four phrasings per ending. Every turn must pass. The oracle checks tool order, filters, visible products, references and choices. Both requires success on the return and the switch with the same setup, language and style.

| Policy | Completed | Restore A | Switch to C | Both | 4 turns | 16 turns |
| --- | --- | --- | --- | --- | --- | --- |
| tenth-context | 202/384 | 129/192 | 73/192 | 57/192 | 104/192 | 98/192 |
| eleventh-context | 302/384 | 148/192 | 154/192 | 130/192 | 155/192 | 147/192 |
| eleventh-heads | 304/384 | 148/192 | 156/192 | 132/192 | 156/192 | 148/192 |
| context | 318/384 | 154/192 | 164/192 | 144/192 | 163/192 | 155/192 |
| without-history | 256/384 | 131/192 | 125/192 | 99/192 | 131/192 | 125/192 |
| recent-only | 154/384 | 0/192 | 154/192 | 0/192 | 79/192 | 75/192 |

The shopper looks for A in stock with a price limit, revises that limit and then searches for B with a different budget. The final request mentions A, B and C. It either reopens A with the updated price and original stock requirement or starts a new search for C. The longer script inserts three other categories and nine inspections or decisions before B. A then occupies the oldest of four saved slots, one switch away from eviction. The two endings use the same noun order and operation. Every operation covers all six orders.

## What failed during the detour?

The full model reached the final turn with every earlier step correct in 172 long sessions. The trace showed A in slot four in 172 of them. Among those, exact final filters matched in 79/86 returns and 80/86 switches. A correct filter set can still be followed by a wrong comparison or choice.

The first column counts long sessions that failed before the final request. The remaining columns compare only pairs that reached that request correctly at both lengths. The final words and expected answer stay fixed. Longer scripts also add opportunities for errors, so the raw completion gap cannot measure forgetting on its own.

| Policy | Earlier failures | Short, matched | Long, matched | Short only | Long only |
| --- | --- | --- | --- | --- | --- |
| tenth-context | 20 | 98/172 | 98/172 | 0 | 0 |
| eleventh-context | 20 | 147/172 | 147/172 | 0 | 0 |
| eleventh-heads | 20 | 148/172 | 148/172 | 0 | 0 |
| context | 20 | 155/172 | 155/172 | 0 | 0 |
| without-history | 20 | 125/172 | 125/172 | 0 | 0 |
| recent-only | 20 | 75/172 | 75/172 | 0 | 0 |

| Policy | English | Chinese | Search | Details | Compare | Choose |
| --- | --- | --- | --- | --- | --- | --- |
| tenth-context | 88/192 | 114/192 | 78/96 | 32/96 | 50/96 | 42/96 |
| eleventh-context | 136/192 | 166/192 | 86/96 | 72/96 | 86/96 | 58/96 |
| eleventh-heads | 138/192 | 166/192 | 86/96 | 74/96 | 86/96 | 58/96 |
| context | 142/192 | 176/192 | 88/96 | 78/96 | 90/96 | 62/96 |
| without-history | 116/192 | 140/192 | 82/96 | 60/96 | 76/96 | 38/96 |
| recent-only | 74/192 | 80/192 | 40/96 | 42/96 | 46/96 | 26/96 |

A hook counts actual transformer passes. The local checkout and session controls can complete turns before the model. Outside counts protected turns with at least one product outside the requested price bounds. All four requires both phrasings in both languages to pass for a given triple, length and ending.

| Policy | Qwen turns | Calls | Fallbacks | Outside | All four |
| --- | --- | --- | --- | --- | --- |
| tenth-context | 3840/3840 | 3840 | 0 | 0/1344 | 16/96 |
| eleventh-context | 3840/3840 | 3840 | 0 | 0/1344 | 46/96 |
| eleventh-heads | 3840/3840 | 3840 | 0 | 0/1344 | 48/96 |
| context | 3840/3840 | 3840 | 0 | 0/1344 | 53/96 |
| without-history | 3840/3840 | 3840 | 0 | 0/1344 | 26/96 |
| recent-only | 3840/3840 | 3840 | 0 | 0/1344 | 23/96 |

## Paired comparisons

Gained and lost compare the full policy with each row. The 95% intervals resample whole triples, keeping all 16 related sessions together. The estimates describe this scripted sample. Reused wording across triples can make the intervals optimistic.

| Compared with | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- |
| tenth-context | 120 | 4 | +30.2 | +22.4 to +38.0 |
| eleventh-context | 20 | 4 | +4.2 | +1.6 to +6.8 |
| eleventh-heads | 18 | 4 | +3.6 | +1.0 to +6.2 |
| without-history | 64 | 2 | +16.1 | +9.9 to +22.9 |
| recent-only | 164 | 0 | +42.7 | +38.5 to +46.9 |

The tenth model is the service from the [earlier three-name test](../triples/README.md). The eleventh ran the [interruptions study](../interruptions/README.md). Eleventh-heads keeps the previous decision layers and weights on the current parser, state handling and retrieval. Comparing that row with the full service isolates the change to the learned decisions and their decoding. Without history masks the final model input. Recent only also removes the additional state from the executor on that turn. Both interventions preserve earlier responses and model routing.

## How new are these requests?

We froze the model, scoring and selection before writing [these scripts](../../return_tasks.jsonl). Of 64,824 category triples, 510 were absent from the supervised examples even when including active and saved categories. Removing earlier evaluation combinations left 454. The [selection](../../interruption_protocol.py) favors broad coverage and breaks ties by hash. The 24 selected triples cover 69 types in the existing catalog.

We checked 694 distinct requests against 227,678 earlier forms after punctuation and number normalization. The final requests also passed an additional check masking known product types, colors, brands and amounts (192 distinct masked forms). In 384/384 sessions every turn passed this stronger check. For each of the three intervening searches, each masked wording could occur in at most three of the 24 histories per language. This measures recombination and phrasing in one simulated shop. It does not establish performance with real customers or a new catalog.

The wording check keeps the words around Chinese catalog terms. The retrieval tokenizer can erase these clauses. We also screened against all additional training and development examples and all earlier interruption and budget requests. Model pretraining is outside the scope of these checks.

After sealing the inputs, an existing unit test exposed a budget-state error in the executor. We kept the [initial protocol](pre-repair.json), applied the [repair](budget.patch) and reran all configurations. The [before and after check](repair.md) compares every turn of the full policy. The checkpoint, questions, expected answers, scoring and category selection stayed fixed.

[Revised price test](prices/README.md) · [40-turn stress test](distance/README.md) · [Saved searches by position](ranks/README.md) · [Frozen protocol](protocol.json) · [First failure per session](misses.md) · [Development replays](regression.md)
