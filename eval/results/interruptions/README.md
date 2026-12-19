# Switching categories after interruptions

The new policy completed **252/384** entire sessions. The [previous policy](../filters/README.md) completed **127/384** on the same inputs. Each of 24 category triples has two possible endings, two history lengths and four phrasings per ending. Every turn must pass. The oracle checks tool order, filters, visible products, references and choices. Both requires success on the return and the switch with the same setup, language and style.

| Policy | Completed | Restore A | Switch to C | Both | 3 turns | 15 turns |
| --- | --- | --- | --- | --- | --- | --- |
| sixth-context | 0/384 | 0/192 | 0/192 | 0/192 | 0/192 | 0/192 |
| tenth-context | 127/384 | 94/192 | 33/192 | 24/192 | 65/192 | 62/192 |
| context | 252/384 | 131/192 | 121/192 | 97/192 | 130/192 | 122/192 |
| without-history | 213/384 | 130/192 | 83/192 | 62/192 | 109/192 | 104/192 |
| recent-only | 113/384 | 0/192 | 113/192 | 0/192 | 59/192 | 54/192 |

The shopper searches for A with a price limit and a stock requirement, then searches for B with another budget. The final request mentions A, B and C. It either reopens A with its original requirements or starts a new search for C. The longer script inserts three other categories and nine inspections or decisions before B. A then occupies the oldest of four saved slots, one switch away from eviction. The two endings use the same noun order and operation. Every operation covers all six orders.

## What failed during the detour?

The full model reached the final turn with every earlier step correct in 160 long sessions. The trace showed A in slot four in 160 of them. Among those, exact final filters matched in 73/80 returns and 66/80 switches. A correct filter set can still be followed by a wrong comparison or choice.

The first column counts long sessions that failed before the final request. The remaining columns compare only pairs that reached that request correctly at both lengths. The final words and expected answer stay fixed. Longer scripts also add opportunities for errors, so the raw completion gap cannot measure forgetting on its own.

| Policy | Earlier failures | Short, matched | Long, matched | Short only | Long only |
| --- | --- | --- | --- | --- | --- |
| sixth-context | 160 | 0/32 | 0/32 | 0 | 0 |
| tenth-context | 32 | 62/160 | 62/160 | 0 | 0 |
| context | 32 | 122/160 | 122/160 | 0 | 0 |
| without-history | 32 | 104/160 | 104/160 | 0 | 0 |
| recent-only | 32 | 54/160 | 54/160 | 0 | 0 |

| Policy | English | Chinese | Search | Details | Compare | Choose |
| --- | --- | --- | --- | --- | --- | --- |
| sixth-context | 0/192 | 0/192 | 0/96 | 0/96 | 0/96 | 0/96 |
| tenth-context | 65/192 | 62/192 | 56/96 | 31/96 | 14/96 | 26/96 |
| context | 118/192 | 134/192 | 72/96 | 61/96 | 56/96 | 63/96 |
| without-history | 111/192 | 102/192 | 64/96 | 64/96 | 44/96 | 41/96 |
| recent-only | 51/192 | 62/192 | 34/96 | 26/96 | 22/96 | 31/96 |

A hook counts actual transformer passes. The local checkout and session controls can complete turns before the model. Outside counts protected turns with at least one product outside the requested price bounds. All four requires both phrasings in both languages to pass for a given triple, length and ending.

| Policy | Qwen turns | Calls | Fallbacks | Outside | All four |
| --- | --- | --- | --- | --- | --- |
| sixth-context | 3114/3456 | 3114 | 0 | 2/960 | 0/96 |
| tenth-context | 3444/3456 | 3444 | 0 | 0/960 | 12/96 |
| context | 3444/3456 | 3444 | 0 | 0/960 | 26/96 |
| without-history | 3444/3456 | 3444 | 0 | 0/960 | 20/96 |
| recent-only | 3444/3456 | 3444 | 0 | 0/960 | 8/96 |

## Paired comparisons

Gained and lost compare the full policy with each row. The 95% intervals resample whole triples, keeping all 16 related sessions together. The estimates describe this scripted sample. Reused wording across triples can make the intervals optimistic.

| Compared with | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- |
| sixth-context | 252 | 0 | +65.6 | +57.6 to +74.0 |
| tenth-context | 127 | 2 | +32.6 | +25.5 to +39.8 |
| without-history | 54 | 15 | +10.2 | +4.4 to +15.6 |
| recent-only | 139 | 0 | +36.2 | +30.7 to +41.7 |

The sixth model predates saved searches. The tenth is the frozen service used in the [first unseen-triple test](../triples/README.md). Without history masks the final model input. Recent only also removes the additional state from the executor on that turn. Both interventions preserve earlier responses and model routing.

## How new are these requests?

We froze the service, scoring code and selection before writing [these scripts](../../interruptions.jsonl). Of 64,824 category triples, 510 were absent from the supervised examples even when including active and saved categories. Removing earlier evaluation combinations left 483. The [selection](../../interruption_protocol.py) favors broad coverage and breaks ties by hash. The 24 selected triples cover 67 types in the existing catalog.

We checked 490 distinct requests against 189,136 earlier forms after punctuation and number normalization. The final requests also passed an additional check masking known product types, colors, brands and amounts (172 distinct masked forms). In 384/384 sessions every turn passed this stronger check. For each of the three intervening searches, each masked wording could occur in at most three of the 24 histories per language. This measures recombination and phrasing in one simulated shop. It does not establish performance with real customers or a new catalog.

We corrected the Chinese wording check before any test runs. The retrieval tokenizer discarded surrounding clauses, reducing all 24 Chinese phrasings at each interruption to a single category token. Under that lossy check, 67/192 distinct final requests and 44/96 budget requests matched earlier forms. The corrected check masks Chinese catalog terms and numbers while retaining other words in order. The [original draw](reservation.json), planner, inputs and scoring stayed fixed. The [audit change](wording.patch) is recorded separately.

[Revised price test](prices/README.md) · [Frozen protocol](protocol.json) · [First failure per session](misses.md) · [Development replays](regression.md)
