# Agent memory · cross-session replay

84 scripted dialogues across 1,512 FastAPI chat requests. Each of 21 held-out article types uses four independent conversation IDs per policy. Tab-only profiles are separate. The other modes use a common random browser key and the same guarded base ranker. Only product IDs and checks are retained.

Save the least frequent catalog color for the type, breaking ties alphabetically. Search again in another tab and ask why the first card appeared. Request a different common color, enter gift mode, select an item and return to personal shopping. Pause and resume. Dislike the first card, open a third tab, then erase preferences and repeat the original query in a fourth tab.

| Mode | Saved color first | Reason shown | Override honored | Gift isolated | Pause and resume | Disliked item absent | Clear restores baseline |
|---|---:|---:|---:|---:|---:|---:|---:|
| tab | 0/21 | 0/21 | 21/21 | 21/21 | 21/21 | 0/21 | 21/21 |
| profile | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| negative | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |
| visual | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 | 21/21 |

These are contract checks on controlled inputs. Explicit saved colors and recently disliked IDs use deterministic rules. Use the [ranking ablation](personalization.md) to evaluate inferred preferences on unseen items. A color can rank first by chance in tab-only mode. No personal data, live users or purchase outcomes enter this replay.
