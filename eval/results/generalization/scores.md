# Paired generalization scores

A pass requires every planned turn to satisfy all applicable checks. Each goal appears in English and Chinese with two wordings of the final request. All tables use the frozen labels unless marked otherwise. [First failed checks](cases.md).

| Policy | Complete | EN direct | EN conversational | ZH direct | ZH conversational | Goals passing 4/4 |
| --- | --- | --- | --- | --- | --- | --- |
| initial | 54/192 | 25/48 | 9/48 | 16/48 | 4/48 | 1 |
| local | 86/192 | 35/48 | 10/48 | 33/48 | 8/48 | 4 |
| selective | 89/192 | 35/48 | 11/48 | 34/48 | 9/48 | 4 |
| hybrid | 93/192 | 35/48 | 12/48 | 35/48 | 11/48 | 4 |
| model | 46/192 | 20/48 | 6/48 | 17/48 | 3/48 | 1 |

## Goal families

| Family | initial | local | selective | hybrid | model | Selective calls | Hybrid calls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| limits | 13/32 | 18/32 | 18/32 | 18/32 | 17/32 | 0 | 38 |
| references | 14/32 | 17/32 | 17/32 | 20/32 | 9/32 | 0 | 91 |
| decisions | 4/32 | 12/32 | 12/32 | 12/32 | 6/32 | 0 | 106 |
| edits | 13/32 | 18/32 | 18/32 | 20/32 | 2/32 | 4 | 69 |
| recovery | 8/32 | 19/32 | 19/32 | 19/32 | 11/32 | 0 | 39 |
| implicit | 2/32 | 2/32 | 5/32 | 4/32 | 1/32 | 15 | 49 |

## Model use

A model turn can include a second call after search. A rejection without recovery ends that dialogue. The last column counts dialogues with the expected actions throughout, ignoring all other checks.

| Policy | Attempted turns | Model turns | Calls | Local recoveries | Rejections | Tools only |
| --- | --- | --- | --- | --- | --- | --- |
| initial | 332 | 0 | 0 | 0 | 0 | 98 |
| local | 332 | 0 | 0 | 0 | 0 | 115 |
| selective | 332 | 19 | 19 | 8 | 0 | 124 |
| hybrid | 332 | 279 | 392 | 133 | 0 | 128 |
| model | 292 | 245 | 355 | 0 | 113 | 50 |

## Paired differences

Wins and losses are for the second condition. The interval is the central 95% of 10,000 bootstrap draws of whole goals with replacement (seed 48192). All variants of a goal move together. Differences and intervals are in percentage points. This measures sensitivity to the sampled goals, with no estimate of the distribution of live requests.

| Comparison | Both pass | Wins | Losses | Both fail | Difference | Interval |
| --- | --- | --- | --- | --- | --- | --- |
| initial → local | 53 | 33 | 1 | 105 | +16.7 | +9.9 to +24.0 |
| local → selective | 86 | 3 | 0 | 103 | +1.6 | +0.0 to +4.2 |
| local → hybrid | 85 | 8 | 1 | 98 | +3.6 | +1.0 to +7.3 |
| local → model | 41 | 5 | 45 | 101 | -20.8 | -30.2 to -12.5 |
| selective → hybrid | 87 | 6 | 2 | 97 | +2.1 | -0.5 to +5.2 |
| initial direct → conversational | 12 | 1 | 29 | 54 | -29.2 | -40.6 to -18.8 |
| local direct → conversational | 17 | 1 | 51 | 27 | -52.1 | -63.5 to -40.6 |
| selective direct → conversational | 18 | 2 | 51 | 25 | -51.0 | -63.5 to -38.5 |
| hybrid direct → conversational | 21 | 2 | 49 | 24 | -49.0 | -61.5 to -36.5 |
| model direct → conversational | 7 | 2 | 30 | 57 | -29.2 | -42.7 to -16.7 |
| selective EN → ZH | 33 | 10 | 13 | 40 | -3.1 | -13.5 to +7.3 |

## Final request after successful setup

One-turn requests have an empty setup. A failed setup is excluded only in this table. A rejected final action counts as a failure. A turn can fail several checks. For example, incorrect filters can fail both context and price protection.

| Policy | Setup failed | Complete given setup | Rejected | Wrong tools | State errors | Choice errors | Reference errors | Category errors | Weaker bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| initial | 30 | 54/162 | 0 | 67 | 94 | 14 | 14 | 30 | 22 |
| local | 16 | 86/176 | 0 | 67 | 78 | 7 | 13 | 30 | 19 |
| selective | 16 | 89/176 | 0 | 58 | 70 | 7 | 13 | 27 | 19 |
| hybrid | 16 | 93/176 | 0 | 54 | 63 | 7 | 10 | 28 | 19 |
| model | 36 | 46/156 | 78 | 28 | 30 | 2 | 2 | 2 | 17 |

## Choices and category retrieval

Choice checks require the correct product, scope, ordering, criterion and selection on the final turn of the seven decision goals with a stated priority. Earlier errors can still fail the full dialogue. The eighth decision goal requires clarification. Category Hit@3 needs at least one returned item of the requested type. Full success requires every item to match along with the action and state. Wrong type counts nonempty pages with zero hits. No cards includes rejections.

| Policy | Direct choice | Conversational choice | Implicit Hit@3 | Implicit complete | Implicit wrong type | Implicit no cards |
| --- | --- | --- | --- | --- | --- | --- |
| initial | 4/14 | 1/14 | 4/32 | 2/32 | 13 | 15 |
| local | 13/14 | 2/14 | 4/32 | 2/32 | 13 | 15 |
| selective | 13/14 | 2/14 | 6/32 | 5/32 | 20 | 6 |
| hybrid | 13/14 | 2/14 | 5/32 | 4/32 | 20 | 7 |
| model | 6/14 | 0/14 | 1/32 | 1/32 | 1 | 30 |

## Diagnostic with the labelled priority

After the main experiment, a test provider attempted the labelled price or rating choice on the same local setup. This uses no language model. The server still controls the candidate scope and validates every proposal. The last four columns partition the failed local choices by what happened under this intervention.

| Wording | Local correct | Probe correct | Rescued | Tool unavailable | Offered but rejected | Executed but wrong |
| --- | --- | --- | --- | --- | --- | --- |
| direct | 13 | 13 | 0 | 0 | 0 | 1 |
| conversational | 2 | 2 | 0 | 11 | 1 | 0 |

## Price protection

Count each answered turn with an annotated numeric bound once, including repeated setups. Missing or weaker filters can occur even if no cards are returned. A price violation means a displayed catalog price was outside the allowed interval, including an excluded endpoint. Unreached or rejected turns lack a response and are omitted.

| Policy | Bounded responses | Missing or weaker filter | Returned cards | Any price outside |
| --- | --- | --- | --- | --- |
| initial | 120 | 32 | 82 | 18 |
| local | 120 | 25 | 71 | 4 |
| selective | 120 | 25 | 71 | 4 |
| hybrid | 120 | 25 | 71 | 4 |
| model | 77 | 19 | 38 | 2 |

## Label audit

The frozen first turn of `equal-prices` says 68 to 70 in both languages, but its two lower-bound labels say 70. The corrected column changes only those lower bounds to 68 during offline scoring. The last column removes all four variants. Neither check changes any request or response.

| Policy | Frozen | Corrected range | Corrected direct | Corrected conversational | Goal excluded |
| --- | --- | --- | --- | --- | --- |
| initial | 54/192 | 54/192 | 41/96 | 13/96 | 54/188 |
| local | 86/192 | 88/192 | 70/96 | 18/96 | 86/188 |
| selective | 89/192 | 91/192 | 71/96 | 20/96 | 89/188 |
| hybrid | 93/192 | 95/192 | 72/96 | 23/96 | 93/188 |
| model | 46/192 | 46/192 | 37/96 | 9/96 | 46/188 |

## Observation files

| Run | SHA-256 |
| --- | --- |
| [initial](initial.jsonl) | `e9ff1098741135e208901688cb51bbd18990fcfcf6339098220473258b760aca` |
| [local](local.jsonl) | `0846814171ee126d0e9d9dc190a44e67e6097f1ee0f83bf3b146f6b0879bb5de` |
| [selective](selective.jsonl) | `d6c682e875c096b7e2d3790ac63cd06f5843206a9e0aa39a63f1b2eea6257a5c` |
| [hybrid](hybrid.jsonl) | `b9761f4862f1d99db3256b5fe349f011b0d03b374070f5b0ad9d2d83bc85651d` |
| [model](model.jsonl) | `3a02cd115d862b1ab5ecffe60c6747bcb4e83617c0ad6d53c9a828369fbb3a55` |
| [choice-probe](choice-probe.jsonl) | `135123b7d6430f6c8ec03a66d8c005fa0f0d0591d56010fd5e275a284364cf5c` |
