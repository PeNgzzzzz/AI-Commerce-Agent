# Which input does the shopping policy use?

Exploratory intervention on the published [second suite](scores.md). Each session starts from scratch. Every setup plan, displayed slate and compact setup response must match the original run. Only the text entering the frozen transformer on the final turn changes. The HTTP request, validation, decoding constraints, retrieval and arithmetic still use the actual input.

The model handled 121/128 final turns. One run replaces the shopper's message with the empty string. Another replaces the prior-state label with `start` (73 effective changes). Explicit local controls remain in every denominator.

| Encoder input | Sessions | Given correct setup | Multi-turn | Choice | Ask criterion |
| --- | --- | --- | --- | --- | --- |
| Full input | 73/128 | 73/118 | 50/76 | 23/32 | 2/4 |
| Hide final message | 15/128 | 15/118 | 12/76 | 4/32 | 0/4 |
| Reset state label | 57/128 | 57/118 | 34/76 | 16/32 | 2/4 |

## Changes when restoring the original input

| Intervention | Changed public plans | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Hide final message | 121 | 14 | 59 | 1 | 54 | +45.3 | +33.6 to +57.0 |
| Reset state label | 49 | 57 | 16 | 0 | 55 | +12.5 | +5.5 to +20.3 |

The last two columns compare the full input with each masked run, resampling shopping goals 10,000 times. The exposed plan omits the predicted type and monetary operator. Masked inputs are artificial. This test measures dependence on the model's inputs within this system. It cannot establish superiority to another encoder trained on the same labels.
