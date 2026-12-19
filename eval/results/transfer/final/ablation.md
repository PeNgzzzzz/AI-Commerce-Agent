# Which input does the shopping policy use?

Exploratory intervention on the published [final suite](scores.md). Each session starts from scratch. Every setup plan, displayed slate and compact setup response must match the original run. Only the text entering the frozen transformer on the final turn changes. The HTTP request, validation, decoding constraints, retrieval and arithmetic still use the actual input.

The model handled 188/192 final turns. One run replaces the shopper's message with the empty string. Another replaces the prior-state label with `start` (110 effective changes). Explicit local controls remain in every denominator.

| Encoder input | Sessions | Given correct setup | Multi-turn | Choice | Ask criterion |
| --- | --- | --- | --- | --- | --- |
| Full input | 77/192 | 77/164 | 44/112 | 16/44 | 1/4 |
| Hide final message | 11/192 | 11/164 | 6/112 | 0/44 | 0/4 |
| Reset state label | 75/192 | 75/164 | 42/112 | 16/44 | 1/4 |

## Changes when restoring the original input

| Intervention | Changed public plans | Both pass | Gained | Lost | Both fail | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Hide final message | 188 | 7 | 70 | 4 | 111 | +34.4 | +23.4 to +45.3 |
| Reset state label | 70 | 74 | 3 | 1 | 114 | +1.0 | -1.0 to +3.1 |

The last two columns compare the full input with each masked run, resampling shopping goals 10,000 times. The exposed plan omits the predicted type and monetary operator. Masked inputs are artificial. This test measures dependence on the model's inputs within this system. It cannot establish superiority to another encoder trained on the same labels.
