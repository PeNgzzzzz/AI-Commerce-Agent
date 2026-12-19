# Does Qwen use the final request?

This exploratory replay is separate from the [planned conditions](scores.md). Only the last shopper message in the Qwen prompt becomes an empty string. The scene label, structured state, features derived from literal slots, decoder, validation and retrieval keep their actual inputs. The setup plans, compact responses, history digests and model routing must match exactly.

Qwen processed 411/416 final turns. Restoring the message changed 409 public plans. The public plan omits the inferred product type and proposed price operator. All sessions count, including direct actions and failed setup turns.

| Group | Blank message | Full message | Gained | Lost | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| All sessions | 50/416 | 273/416 | 225 | 2 | +53.6 | +45.7 to +61.2 |
| Multi-turn | 27/296 | 189/296 | 163 | 1 | +54.7 | +45.3 to +64.0 |
| Two or more final tools | 4/120 | 89/120 | 85 | 0 | +70.8 | +58.6 to +81.9 |
| Three or more final tools | 0/64 | 49/64 | 49 | 0 | +76.6 | +67.2 to +85.9 |
| Final choice | 0/172 | 132/172 | 132 | 0 | +76.7 | +69.5 to +83.5 |

The intervals use 10,000 paired draws over shopping goals, grouping both histories of each contrast. The blank prompt is artificial. This measures sensitivity to the text entering the transformer within this particular trained system. It does not compare Qwen to a different encoder.
