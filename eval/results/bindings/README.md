# Which category owns these filters?

We swap the categories introduced in turns 1 and 3. Turn 2 revises a price. All later requests and the last page stay fixed. The final question can reopen one of the two saved searches, start fresh, select a saved search by recency or transfer just one of two competing price ceilings. A complete session requires every tool, hard filter, product reference, choice and protected price check to pass.

The [protocol](protocol.json) fixes 18 groups drawn from 410 eligible triples, with 54 named types and 74 across the histories. The triples were absent from the local supervised examples and prior samples. The protocol checks all messages against 234,860 earlier requests, including a second comparison after masking names and values. The [scripts](../../binding_tasks.jsonl) contain 944 distinct messages and 432 distinct final requests (432 masked forms). Each ending appears in both histories and at both lengths.

## 1,728 dialogue paths from 144 distinct histories

![Whole-session completion by policy and dialogue length](completion.svg)

| Policy | Complete | Rate | 7 turns | 22 turns | English | Chinese | Qwen calls | Fallbacks | Outside budget |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 464/1728 | 26.9% | 232/864 | 232/864 | 392/864 | 72/864 | 3672 | 0 | 18/3384 |
| context | 1178/1728 | 68.2% | 589/864 | 589/864 | 532/864 | 646/864 | 3672 | 0 | 14/3384 |
| no-spans | 1142/1728 | 66.1% | 571/864 | 571/864 | 508/864 | 634/864 | 3672 | 0 | 18/3384 |
| recent-only | 332/1728 | 19.2% | 166/864 | 166/864 | 160/864 | 172/864 | 3672 | 0 | 8/3384 |

Each policy received 3,672 HTTP requests. Each exact setup ran once, including any errors. Each sibling ending started from the observed state restored with the session codec. The 25,056 scored turns across paths include shared setups. Qwen calls come from a forward hook. Calls, fallbacks, clarifications and price violations count each real request only once. Outside budget counts any protected turn that exposed a product beyond its expected limit.

The parent runs the [previous release](../returns/README.md) in a restored copy. The no-spans control omits the per-mention readouts on the last turn. Recent-only removes the extra session memory at the last decision. All controls use the same catalog, ranker, processor and scoring code.

## Paired changes for the current policy against each control

| Control | Gains | Losses | Difference (pp) | 95% cluster interval (pp) |
| --- | --- | --- | --- | --- |
| parent | 714 | 0 | +41.3 | +30.4 to +52.5 |
| no-spans | 36 | 0 | +2.1 | +0.5 to +3.9 |
| recent-only | 846 | 0 | +49.0 | +39.7 to +57.3 |

The interval resamples the 18 category groups 10,000 times, keeping both languages, wordings, histories, lengths and tasks together. These are scripted contrasts on one catalog. The expanded sessions share inputs and do not estimate the success rate on independent user conversations.

## Complete sessions by final request

| Policy | Restore A | Restore B | Fresh | By recency | Saved price | Active price |
| --- | --- | --- | --- | --- | --- | --- |
| parent | 80/288 | 72/288 | 76/288 | 68/288 | 80/288 | 88/288 |
| context | 200/288 | 180/288 | 188/288 | 192/288 | 206/288 | 212/288 |
| no-spans | 184/288 | 172/288 | 180/288 | 192/288 | 202/288 | 212/288 |
| recent-only | 0/288 | 0/288 | 184/288 | 0/288 | 0/288 | 148/288 |

Fresh includes looking up a previously visited category without old filters and opening a third category. The two price transfers retain only the ceiling from the requested source. In all 72 pairs of histories before language expansion, changing the source changes which catalog items are affordable. The scorer checks the exact price even if the top three results would be identical.

## Matched histories and state checks

| Policy | Distinct setups passed | Complete given setup | Outside before any prior miss | Outside after a miss | All four phrasings passed |
| --- | --- | --- | --- | --- | --- |
| parent | 48/144 | 464/576 | 0/1556 | 18/1828 | 12/432 |
| context | 112/144 | 1178/1344 | 4/2788 | 10/596 | 156/432 |
| no-spans | 112/144 | 1142/1344 | 8/2788 | 10/596 | 144/432 |
| recent-only | 112/144 | 332/1344 | 8/2788 | 0/596 | 32/432 |

There are 12 endings per distinct history and language. The archive links each sibling to its executed setup. A budget failure is counted in the first column of price violations if all earlier turns passed. Later violations include cascading failures. Each group of four phrasings contains two English and two Chinese versions of one task.

| Policy | Both changed answers | Both invariant answers | 22-turn setups passed | Complete given setup | Four exact saved searches | Price questions |
| --- | --- | --- | --- | --- | --- | --- |
| parent | 150/576 | 82/288 | 288 | 232/288 | 288/288 | 586 |
| context | 388/576 | 200/288 | 672 | 589/672 | 670/672 | 114 |
| no-spans | 374/576 | 196/288 | 672 | 571/672 | 670/672 | 112 |
| recent-only | 0/576 | 166/288 | 672 | 166/672 | 670/672 | 52 |

The first two columns count pairs where both full sessions passed, split by whether the expected final filters change when we swap the categories. The remaining diagnostics separate failures before the last turn from the final decision. We reconstruct the four saved searches from the script, checking order, all filter values and first and latest choice criteria against the recorded state before masking. Price questions count all turns.

The [decision breakdown](decisions.md) compares short and long sessions and isolates category selection, filter recovery and follow-up actions on common successful setups. The [first failures](misses.md) include transcripts of the failing requests and every affected ID. The [earlier replays](regression.md) are development checks and are excluded from these totals.
