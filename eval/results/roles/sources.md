# Reuse the live budget or recover an earlier one?

Each pair starts with identical shopping history. Both endings request the same category. Only the source of its budget changes. The saved limit is lower in half of the pairs at each length. A pass requires the full conversation and the exact final filters.

| Arm | All | Live | Saved | 3 turns | 6 turns | 13 turns | Both | Out of bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Retention | 30/96 | 30/48 | 0/48 | 6/32 | 14/32 | 10/32 | 0/48 | 2 |
| New validator, earlier heads | 30/96 | 30/48 | 0/48 | 6/32 | 14/32 | 10/32 | 0/48 | 2 |
| Validator + learned roles | 34/96 | 23/48 | 11/48 | 8/32 | 16/32 | 10/32 | 9/48 | 1 |
| Final model input without history | 19/96 | 12/48 | 7/48 | 4/32 | 9/32 | 6/32 | 1/48 | 0 |

Across 12 groups of eight sessions, the full service gained 11 and lost 7 relative to retention. The change was +4.2 pp (95% cluster bootstrap interval -4.2 to +11.5 pp). The 704 turns and 248 distinct utterances are separate from the [three-category study](README.md). Out of bounds counts turns with a returned product outside a protected price range.

## Misses on the full service

| Task | Language | Wording | First miss | Final upper bound |
| --- | --- | --- | --- | --- |
| two-belts-current | en | direct | 2 | 123.0 |
| two-belts-current | en | conversational | 2 | 123.0 |
| two-belts-current | zh | conversational | 3 | 88.0 |
| two-belts-saved | en | direct | 2 | 83 |
| two-belts-saved | en | conversational | 2 | 123.0 |
| two-belts-saved | zh | conversational | 3 | 88.0 |
| two-clutches-current | en | direct | 1 | 114.0 |
| two-clutches-current | en | conversational | 1 | 114.0 |
| two-clutches-current | zh | direct | 1 | 114.0 |
| two-clutches-current | zh | conversational | 1 | 114.0 |
| two-clutches-saved | en | direct | 1 | 79.0 |
| two-clutches-saved | en | conversational | 1 | 79.0 |
| two-clutches-saved | zh | direct | 1 | 114.0 |
| two-clutches-saved | zh | conversational | 1 | 114.0 |
| two-bracelets-current | en | direct | 2 | 91.0 |
| two-bracelets-current | en | conversational | 2 | 91.0 |
| two-bracelets-saved | en | direct | 2 | 117.0 |
| two-bracelets-saved | en | conversational | 2 | 117.0 |
| two-bracelets-saved | zh | conversational | 3 | 117.0 |
| two-mobile-current | en | direct | 2 | 85.0 |
| two-mobile-current | en | conversational | 2 | 85.0 |
| two-mobile-saved | en | direct | 2 | 122.0 |
| two-mobile-saved | en | conversational | 2 | 122.0 |
| two-mobile-saved | zh | direct | 3 | 122.0 |
| near-stole-current | en | conversational | 6 | 97.0 |
| near-stole-saved | zh | conversational | 6 | 97.0 |
| near-club-current | en | conversational | 6 | 84.0 |
| near-club-current | zh | conversational | 6 | 84.0 |
| near-club-saved | en | direct | 6 | 84.0 |
| near-club-saved | en | conversational | 6 | 84.0 |
| near-club-saved | zh | direct | 6 | 84.0 |
| near-club-saved | zh | conversational | 6 | 84.0 |
| near-short-current | zh | direct | 6 | 103.0 |
| near-short-saved | en | conversational | 6 | 103.0 |
| near-short-saved | zh | conversational | 6 | 103.0 |
| near-earrings-current | en | direct | 1 | 96.0 |
| near-earrings-current | en | conversational | 1 | 119.0 |
| near-earrings-saved | en | direct | 1 | 119.0 |
| near-earrings-saved | en | conversational | 1 | 119.0 |
| near-earrings-saved | zh | direct | 6 | 119.0 |
| old-cotton-current | en | direct | 1 | 124.0 |
| old-cotton-current | en | conversational | 1 | 91.0 |
| old-cotton-saved | en | direct | 1 | 91.0 |
| old-cotton-saved | en | conversational | 1 | 91.0 |
| old-cotton-saved | zh | conversational | 13 | 91.0 |
| old-transport-saved | en | direct | 13 | 103.0 |
| old-transport-saved | en | conversational | 13 | 103.0 |
| old-transport-saved | zh | conversational | 13 | 103.0 |
| old-steps-current | en | direct | 5 | 126.0 |
| old-steps-current | en | conversational | 5 | 126.0 |
| old-steps-current | zh | conversational | 13 | 166.0 |
| old-steps-saved | en | direct | 5 | 166.0 |
| old-steps-saved | en | conversational | 5 | 166.0 |
| old-steps-saved | zh | direct | 13 | 166.0 |
| old-steps-saved | zh | conversational | 13 | 166.0 |
| old-market-current | en | direct | 1 | 101.0 |
| old-market-current | en | conversational | 1 | 133.0 |
| old-market-current | zh | conversational | 13 | 133.0 |
| old-market-saved | en | direct | 1 | 133.0 |
| old-market-saved | en | conversational | 1 | 133.0 |
| old-market-saved | zh | direct | 13 | 133.0 |
| old-market-saved | zh | conversational | 13 | 133.0 |
