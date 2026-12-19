# Does Qwen use the final request?

This exploratory replay is separate from the [planned conditions](scores.md). Only the last shopper message in the Qwen prompt becomes an empty string. The scene label, structured state, features derived from literal slots, decoder, validation and retrieval keep their actual inputs. The setup plans, compact responses, history digests and model routing must match exactly.

Qwen processed 414/416 final turns. Restoring the message changed 414 public plans. The public plan omits the inferred product type and proposed price operator. All sessions count, including direct actions and failed setup turns.

| Group | Blank message | Full message | Gained | Lost | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| All sessions | 25/416 | 257/416 | 233 | 1 | +55.8 | +47.8 to +63.6 |
| Multi-turn | 25/364 | 216/364 | 192 | 1 | +52.5 | +43.7 to +61.0 |
| Two or more final tools | 5/128 | 87/128 | 82 | 0 | +64.1 | +52.3 to +75.7 |
| Three or more final tools | 4/64 | 44/64 | 40 | 0 | +62.5 | +46.9 to +78.1 |
| Final choice | 4/152 | 88/152 | 84 | 0 | +55.3 | +44.2 to +65.8 |

The intervals use 10,000 paired draws over shopping goals, grouping both histories of each contrast. The blank prompt is artificial. This measures sensitivity to the text entering the transformer within this particular trained system. It does not compare Qwen to a different encoder.
