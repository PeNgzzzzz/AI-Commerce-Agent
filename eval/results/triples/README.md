# Three categories never grouped together in the training examples

Of 64,824 possible unordered triples, 510 never appeared together in a training example even when including its active and saved categories. Removing earlier evaluation goals left 509. We selected 24 covering 67 catalog types. The [selection code](../../../scripts/check_topic_triples.py) prefers less frequent types among those selected so far and breaks ties by hash. We froze the model and selection before writing the requests. This additional test follows the [four endings](../filters/README.md) with the same frozen model.

Each shopper looks at A with a price limit and a stock requirement, then B with a different price limit. The last turn mentions A, B and C in the same order for both requests. One reopens A and the other searches for C. The three positions rotate. The short script has three turns. The long version inserts ten turns including two other searches before B. The final request and expected answer are identical across lengths. Each ending appears in two English and two Chinese phrasings. Every turn has to pass. The Both column requires success on both endings in one language, length and style.

| Policy | All | Restore A | Switch to C | 3 turns | 13 turns | Both |
| --- | --- | --- | --- | --- | --- | --- |
| sixth-context | 0/384 | 0/192 | 0/192 | 0/192 | 0/192 | 0/192 |
| ninth-context | 138/384 | 68/192 | 70/192 | 99/192 | 39/192 | 48/192 |
| context | 146/384 | 93/192 | 53/192 | 100/192 | 46/192 | 41/192 |
| without-history | 118/384 | 86/192 | 32/192 | 84/192 | 34/192 | 28/192 |
| recent-only | 55/384 | 0/192 | 55/192 | 39/192 | 16/192 | 0/192 |

## What changed after the detour?

Short only and Long only count matched requests completed at just one length. Earlier misses count long scripts that failed before the final turn. The last two columns require both histories to pass up to the last turn. The intervening activity changes what the assistant must remember. This comparison cannot isolate elapsed time.

| Policy | Short only | Long only | Earlier misses | Short after correct setup | Long after correct setup |
| --- | --- | --- | --- | --- | --- |
| sixth-context | 0 | 0 | 128 | 0/64 | 0/64 |
| ninth-context | 60 | 0 | 128 | 39/64 | 39/64 |
| context | 54 | 0 | 104 | 46/88 | 46/88 |
| without-history | 50 | 0 | 104 | 34/88 | 34/88 |
| recent-only | 23 | 0 | 104 | 16/88 | 16/88 |

## Final request and price checks

Each final operation covers six triples, one per mention order. The extra operation follows a search. Forward hooks count turns that used Qwen. Outside counts turns with any product outside a protected range.

| Policy | Search only | Details | Compare | Choose | Qwen turns | Fallback | Outside |
| --- | --- | --- | --- | --- | --- | --- | --- |
| sixth-context | 0/96 | 0/96 | 0/96 | 0/96 | 2772/3072 | 0 | 0/1344 |
| ninth-context | 49/96 | 34/96 | 45/96 | 10/96 | 3072/3072 | 0 | 10/1344 |
| context | 56/96 | 30/96 | 27/96 | 33/96 | 3072/3072 | 0 | 0/1344 |
| without-history | 51/96 | 30/96 | 19/96 | 18/96 | 3072/3072 | 0 | 0/1344 |
| recent-only | 26/96 | 9/96 | 10/96 | 10/96 | 3072/3072 | 0 | 0/1344 |

## Full service against each baseline

The uncertainty interval uses 10,000 paired bootstrap draws over 24 triples, keeping each group of 16 sessions intact. The two controls change the final turn only. One removes history from the model input and the other keeps recent state only for both model and executor.

| Baseline | Gained | Lost | Change (pp) | 95% interval (pp) |
| --- | --- | --- | --- | --- |
| sixth-context | 146 | 0 | +38.0 | +31.2 to +45.3 |
| ninth-context | 59 | 51 | +2.1 | -8.1 to +11.7 |
| without-history | 31 | 3 | +7.3 | +3.4 to +11.2 |
| recent-only | 93 | 2 | +23.7 | +20.1 to +27.6 |

The [tasks](../../novel_triples.jsonl) contain 768 distinct utterances across 3,072 turns per policy. We screened wording against earlier requests and training examples after removing punctuation and masking digits. The category check uses the catalog vocabulary, expands family names and includes incidental mentions. It can miss paraphrases. Individual product types, pairs and request patterns may be familiar. The training audit covers this project's supervised examples. Qwen pretraining is outside its scope. [Protocol](protocol.json).
