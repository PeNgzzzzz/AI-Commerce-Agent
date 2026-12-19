# How well does the planner handle new requests?

On the same 48 shopping goals, selective routing completed **69 of 96 direct requests** and **20 of 96 conversational variants**. Four goals passed in both languages with both wordings. The 105 earlier dialogues were used for development. [They test regressions](../decisions/README.md).

[Full scores](scores.md) · [First failed checks for every dialogue](cases.md) · [Task definitions](../../generalization_tasks.jsonl) · [Frozen protocol](protocol.json)

## What changed with each policy?

| Policy | Completed as recorded | After label audit | Qwen calls |
|---|---:|---:|---:|
| Local at `248a7b3` | 54/192 | 54/192 | 0 |
| Current local | 86/192 | 88/192 | 0 |
| Selective Qwen | 89/192 | 91/192 | 19 |
| Qwen on eligible turns with local recovery | 93/192 | 95/192 | 392 |
| Qwen on eligible turns without recovery | 46/192 | 46/192 | 355 |

All comparisons below use the original labels. One goal (`g-093` through `g-096`) specified a range of 68 to 70 in both languages but its label set the lower bound to 70. The [audit](scores.md#label-audit) replays the original observations with the lower bound corrected and also reports the result with that goal excluded. No agent or prompt was changed.

The new local policy gained 33 dialogues and lost one relative to the original local policy. Of the net gain of 32, direct phrasing accounts for 27. The regression (`g-104`) was a Chinese budget increase from 50 to 72. The newer planner asked for the budget again.

Selective routing called Qwen on 19 of 332 turns. Fifteen calls concerned indirect product descriptions and four concerned a price-first shopping request. Eight calls fell back to the local planner. All three additional successes came from two shopping goals, a phone sleeve (`g-170`) and an engagement ring (`g-187` and `g-188`). The paired gain was 1.6 percentage points, with a goal-level bootstrap interval of 0.0 to 4.2.

Hybrid planning (Qwen on eligible turns with local recovery) gained six dialogues and lost two versus selective routing. Its net gain of 2.1 points has a paired interval of −0.5 to +5.2. It improved position references and pagination. On 133 of 279 model-routed turns it needed local recovery. Without that recovery 113 dialogues stopped on rejected proposals, leaving 292 of 332 turns attempted.

## Can the model correct a missed choice?

On the 32 choice dialogues the local, selective and hybrid policies passed exactly the same 12 cases. Selective routing made zero calls. Hybrid used 106 calls, including setup and post-search calls. The choice check alone, ignoring earlier mistakes, passed on 13/14 direct requests and 2/14 conversational requests with a stated price or rating preference.

The two requests below follow `先搜几双平底鞋给我。` with the same three products in the same order.

| Dialogue | Final request | Selective action | Hybrid proposal and outcome |
|---|---|---|---|
| g-071 | 在第三双和第一双里选便宜的那双。 | Picked item 1 | Chose by price and picked item 1 |
| g-072 | 第三双和第一双二选一，哪个更省钱就要哪个。 | Asked which item to inspect | Proposed comparison, then fell back to the same question |

The [router](../../../backend/planning.py) restricts the available tools using the local interpretation. A choice proposal must agree with the local action. The [executor](../../../backend/agent.py) derives the candidate positions and selects a winner from catalog prices or ratings.

A separate [diagnostic](../../choice_probe.py) replaced the provider on the last turn with a stub that always attempted the labelled priority. The setup matched the local run, including the visible candidates for combined search and choice. This intervention recovered **0 of 13** failed choices. The server omitted `choose_product` in 11 cases. In `g-092` the tool was offered but the proposal was rejected. In `g-087` the selection covered all three products even though the user had named only the first and third. These 28 probes use answer labels and are excluded from the model scores and call counts.

## What a completion score can hide

- **Product type.** On 32 indirect descriptions, at least one of the top three products had the requested type in 4 local and 6 selective responses. The number of nonempty pages with no matching product also rose from 13 to 20. In `g-192` the shopper described a bath robe and received suspenders.
- **Budget.** Of 120 responses with a numeric bound, the original local planner showed an out-of-range price 18 times. Both current local and selective policies did so four times, across 71 responses with cards. These included a reversed floor (`g-010`), a reversed ceiling (`g-026`), a negated upper bound after a photo (`g-122`) and a lost budget across turns (`g-125`). In `g-122` the request excluded prices at or above 130. The three prices were 130, 137 and 130.
- **Wording.** In the 96 selective pairs all preceding responses matched. In 51 pairs only the direct variant passed, in two only the conversational one passed, in 18 both passed and in 25 neither passed. Changing wording cost 51.0 percentage points. The corresponding English to Chinese difference was 3.1 points.

## Design and limits

The implementation was frozen before authoring the tasks. The four current policies share the planner fingerprint from [the 105-dialogue run](../decisions/current-standard.jsonl), a 1,200-product catalog, CLIP and guarded LambdaMART. The task file was frozen before inference. The historical local control and the labelled-priority diagnostic were added after inspecting the first results. Each dialogue uses a fresh session. Repeating local and selective in fresh processes reproduced all 664 recorded turns, excluding timings. The 28 priority probes also reproduced exactly. The [runner](../../generalization.py) sends user text or images through the same FastAPI test client as the prior benchmark. The [scorer](../../eval_agent.py) checks actions, conversation state and catalog-backed results. A rejected proposal with recovery disabled ends that dialogue. The score excludes response prose.

Each of six families has eight authored goals. Each goal has English and Chinese versions with two phrasings of the final turn, making 192 dialogues and 332 planned turns. The 254 distinct normalized texts do not repeat a full turn from the previous 131 dialogues or any of 394 text retrieval queries. The four catalog photos differ from those used in the earlier dialogues. Of 24 types in the new category labels, 20 were absent from the earlier dialogue labels. Broad intents and familiar phrases such as “yes please” can overlap. The same authoring process informed the system and the tests. The 48 goals are the units for uncertainty estimates. These are simulated shopping tasks on a known catalog, with no claim about live traffic or unseen inventory. Future runs on these examples measure regression behavior.

## Reproduce

With [core dependencies](../../../README.md#run-the-tests-and-lexical-benchmark), `make verify-generalization` recomputes [scores](scores.md) and [case results](cases.md) from the saved observations without images, model downloads or API access. `make verify-planner` includes this check.

For new inference, follow the [local setup](../../../docs/planner-evaluation.md#reproduce) for images, CLIP, the trained ranker and the pinned Qwen3-0.6B checkpoint. Run `make eval-generalization`. It writes the four current policies and the diagnostic to `backend/.artifacts/eval/generalization/`. The historical control uses the `248a7b3` backend and its local client with the same fixtures, catalog and weights. The saved trace is rescored with the same checks as the current policies.
