# Does Qwen use the final request?

This exploratory replay is separate from the [planned conditions](scores.md). Only the last shopper message in the Qwen prompt becomes an empty string. The scene label, structured state, features derived from literal slots, decoder, validation and retrieval keep their actual inputs. The setup plans, compact responses, history digests and model routing must match exactly.

Qwen processed 406/416 final turns. Restoring the message changed 406 public plans. The public plan omits the inferred product type and proposed price operator. All sessions count, including direct actions and failed setup turns.

| Group | Blank message | Full message | Gained | Lost | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| All sessions | 41/416 | 255/416 | 218 | 4 | +51.4 | +43.9 to +58.6 |
| Multi-turn | 22/296 | 183/296 | 163 | 2 | +54.4 | +45.7 to +62.5 |
| Two or more final tools | 0/132 | 93/132 | 93 | 0 | +70.5 | +60.9 to +79.7 |
| Three or more final tools | 0/64 | 42/64 | 42 | 0 | +65.6 | +53.1 to +78.1 |
| Final choice | 0/164 | 110/164 | 110 | 0 | +67.1 | +57.3 to +75.7 |

The intervals use 10,000 paired draws over shopping goals, grouping both histories of each contrast. The blank prompt is artificial. This measures sensitivity to the text entering the transformer within this particular trained system. It does not compare Qwen to a different encoder.
