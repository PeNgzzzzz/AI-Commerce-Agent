# Does Qwen use the final request?

This exploratory replay is separate from the [planned conditions](scores.md). Only the last shopper message in the Qwen prompt becomes an empty string. The scene label, structured state, features derived from literal slots, decoder, validation and retrieval keep their actual inputs. The setup plans, compact responses, history digests and model routing must match exactly.

Qwen processed 410/416 final turns. Restoring the message changed 410 public plans. The public plan omits the inferred product type and proposed price operator. All sessions count, including direct actions and failed setup turns.

| Group | Blank message | Full message | Gained | Lost | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| All sessions | 17/416 | 243/416 | 226 | 0 | +54.3 | +46.7 to +62.0 |
| Multi-turn | 16/384 | 223/384 | 207 | 0 | +53.9 | +45.3 to +62.2 |
| Two or more final tools | 0/104 | 57/104 | 57 | 0 | +54.8 | +42.3 to +67.3 |
| Three or more final tools | 0/64 | 30/64 | 30 | 0 | +46.9 | +32.8 to +62.5 |
| Final choice | 0/144 | 87/144 | 87 | 0 | +60.4 | +49.3 to +72.1 |

The intervals use 10,000 paired draws over shopping goals, grouping both histories of each contrast. The blank prompt is artificial. This measures sensitivity to the text entering the transformer within this particular trained system. It does not compare Qwen to a different encoder.
