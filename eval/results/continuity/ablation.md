# Does Qwen use the final request?

This exploratory replay is separate from the [planned conditions](scores.md). Only the last shopper message in the Qwen prompt becomes an empty string. The scene label, structured state, features derived from literal slots, decoder, validation and retrieval keep their actual inputs. The setup plans, compact responses, history digests and model routing must match exactly.

Qwen processed 400/416 final turns. Restoring the message changed 394 public plans. The public plan omits the inferred product type and proposed price operator. All sessions count, including direct actions and failed setup turns.

| Group | Blank message | Full message | Gained | Lost | Δ pp | 95% interval, pp |
| --- | --- | --- | --- | --- | --- | --- |
| All sessions | 94/416 | 263/416 | 174 | 5 | +40.6 | +32.4 to +49.0 |
| Multi-turn | 82/296 | 192/296 | 114 | 4 | +37.2 | +27.1 to +47.4 |
| Two or more final tools | 37/132 | 104/132 | 67 | 0 | +50.8 | +35.9 to +66.9 |
| Three or more final tools | 7/64 | 47/64 | 40 | 0 | +62.5 | +45.3 to +78.1 |
| Final choice | 17/164 | 99/164 | 82 | 0 | +50.0 | +38.8 to +61.2 |

The intervals use 10,000 paired draws over shopping goals, grouping both histories of each contrast. The blank prompt is artificial. This measures sensitivity to the text entering the transformer within this particular trained system. It does not compare Qwen to a different encoder.
