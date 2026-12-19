# Does Qwen use the final request?

This exploratory replay is separate from the [planned conditions](scores.md). Only the last shopper message in the Qwen prompt becomes an empty string. The scene label, structured state, features derived from literal slots, decoder, validation and retrieval keep their actual inputs. The setup plans, compact responses, history digests and model routing must match exactly.

Qwen processed 410/416 final turns. Restoring the message changed 407 public plans. The public plan omits the inferred product type and proposed price operator. All sessions count, including direct actions and failed setup turns.

| Group | Blank message | Full message | Gained | Lost | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| All sessions | 47/416 | 249/416 | 208 | 6 | +48.6 | +40.0 to +57.1 |
| Multi-turn | 30/296 | 187/296 | 161 | 4 | +53.0 | +43.1 to +63.0 |
| Two or more final tools | 6/132 | 83/132 | 77 | 0 | +58.3 | +45.5 to +71.2 |
| Three or more final tools | 0/64 | 36/64 | 36 | 0 | +56.2 | +42.2 to +70.3 |
| Final choice | 0/164 | 111/164 | 111 | 0 | +67.7 | +57.1 to +77.6 |

The intervals use 10,000 paired draws over shopping goals, grouping both histories of each contrast. The blank prompt is artificial. This measures sensitivity to the text entering the transformer within this particular trained system. It does not compare Qwen to a different encoder.
