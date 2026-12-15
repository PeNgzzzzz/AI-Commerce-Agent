# Personal recommendations and agent memory

A shopper may usually like red backpacks, need a black one today and shop for a friend tomorrow. The app treats those as a saved preference, a search constraint and a separate task. Recent choices can also move products within a shortlist.

[Ranking ablation](../eval/results/personalization.md) · [Cross-session API replay](../eval/results/memory.md) · [Historical orders](../eval/results/retail.md) · [API](../backend/README.md#continuing-a-conversation)

## Try it

Run [the local demo](../README.md#run-the-local-app). Memory starts in the current tab. Choose **Preferences → Remember on this browser** on a private device to start a fresh profile shared by new tabs. Existing anonymous activity stays separate.

| Request or action | Expected behavior |
|---|---|
| `Remember I prefer red backpacks` or `记住我喜欢红色双肩包` | Save red for backpacks. Later explicit changes replace that field. |
| `Remember my budget is $90` | Prefer items up to $90 across types. A search with an explicit price bound filters the catalog first. |
| Open another tab and ask `Show me backpacks` | Reuse the profile. The new tab starts with its own product numbers, filters and photo reference. |
| `Why #1?` or `为什么推荐第一个` | Show the recorded reason for this card. The server can also say that it has no preference reason. |
| `Compare styles` or `二选一` | Show two options of the same type in random order. Choose the original card number or skip. |
| `New search for black backpacks` | Keep the saved color for future visits and return only black backpacks. |
| `Gift mode` or `送礼模式` | Start a fresh search with learning and preference ranking off until `Shopping for myself` or `自己用`. |
| `Show my preferences` or `我的偏好` | Show saved attributes and up to three recent product signals. |
| `Pause memory` and `Resume memory` | Suspend use and updates while keeping preferences available for inspection. |
| `Forget my preferences` or `删除偏好` | Clear stored choices and activity. The next search starts from the base ranker. |
| **Clear and disconnect** | Clear the attached profile and remove the browser key after the server confirms. |

![Two randomized backpack choices retain their original page numbers and offer a skip button](style-choice.png)

The [cross-session test](../eval/memory_replay.py) runs 84 dialogues, 18 requests each. It deliberately saves a rare color on 21 held-out article types. With browser memory on, each type returned that color first in a second tab. All 21 also respected an explicit override, kept gift shopping separate, resumed the prior preference after a pause and restored the original ranking after a clear. Tab-only memory matched the original order in another tab. These are deterministic contract checks.

## What counts as feedback?

The [controller](../backend/memory.py) interprets direct commands before model planning. The server checks the acknowledged turn first and resolves positions against the correct page. It can ask for a clearer command without writing an opinion.

| Signal | Effect |
|---|---|
| Impression, details, comparison, correction or skip | Keep an observation for the active profile. No positive label. |
| Hide one item or reject the whole page | Refill the page, keeping those items out of this search. |
| Find similar | Weak positive reference with weight 0.45. An explicit opinion takes priority. |
| Like, select or win a style comparison | Positive example with weight 1. The other style receives no dislike label. Selection never places an order. |
| Dislike a numbered item | Exclude it now. Negative-aware strategies lower similar items and put an exact recent rejection last within eligible article slots for 14 days. A later explicit choice can reverse it. |
| Saved color, brand or spending limit | Prefer matching items within their type. Article-specific fields override global defaults. Explicit filters remain mandatory. |

Each event retains an episode identifier, turn, timestamp, query digest, ordered product IDs, one-based positions, ranker and policy. Pair votes also preserve display order. A profile holds at most 128 recent events. The ranker resolves the latest explicit opinion per item and uses up to 24 distinct items of the current type. Without browser opt-in, a fresh task drops temporary visual references and style likes. Deliberate selections, votes and saved attributes still apply in the same tab.

The application updates a profile as feedback arrives. Model weights change only during an explicit offline training run. The released preference models train on synthetic choices. The order benchmark and any activity stored by the local app stay separate.

## Why rank preferences separately?

The original profile added category and tag bonuses to a score consumed by the frozen relevance model. Even a constant bonus could move examples across a tree threshold. In a [control experiment](../eval/results/personalization.md#constant-score-and-cold-start-controls), adding 0.08 to every candidate preserved the rule order but changed the ordered top three for 19 of 100 held-out text queries. Relevance nDCG@5 remained 0.9768. Many valid items share a relevance grade, so that metric alone misses the difference.

The [new reranker](../backend/taste.py) runs after filtering, base ranking and photo category handling. It keeps each article type in its original slots. The first image result stays fixed and guarded image results cannot cross the top-three boundary. A blank or constant profile preserves order. Saved choices take priority over inferred interests. A recent rejection of a specific SKU takes precedence over a saved attribute match.

## Fashion experiment

![Feedback ablation on held-out fashion article types](../eval/results/personalization.svg)

The [generator](../eval/feedback_cases.py) divides 74 article types into 43 training, 10 validation and 21 test types. Shopper IDs and products are disjoint across these partitions. Each shopper supplies earlier actions on half the items. The held-out half supplies a preference judgment for every eligible candidate. The latent attribute can be color, brand, style, season, price band or the catalog's gender field. No shopper demographic is collected.

The evaluation fixes the relevance model and compares strategies on the same eligible set. Five additional LambdaMART models use a common feature transform for training and serving. The base learned model uses original rank and agreement in brand, color, price, style, tags and use cases. Successive models add current-episode choices among the last four opinions, a 14-day half-life, negative signals and cosine similarity to weighted positive and negative CLIP image centroids. The centroids use catalog embeddings. A shopper’s uploaded photo stays outside the long-term profile.

- **Intent change.** With only long-term agreement, 38.1% of switch shoppers had a relevant first result after one new choice. Adding current-session features raised that to 79.8% on the same cases.
- **Negative feedback.** Adding dislikes reduced unwanted items from 42.6% to 19.4% of the first three slots in the avoidance group. The paired nDCG@5 change across all scenarios was +0.0525, with a 95% interval of [+0.0383, +0.0663].
- **Visual features.** Validation narrowly selected `visual` over `negative`, 0.9119 versus 0.9118. Test scores were 0.9103 versus 0.9117. The paired difference includes zero. Keep the comparison available and avoid claiming a reliable benefit from the image centroids.
- **Wrong history.** Swap histories between shoppers within the same type, candidate set and scenario. The selected policy falls from 0.9103 to 0.6105 on test. The donor stays fixed throughout an intent switch.

The [report](../eval/results/personalization.md) includes per-scenario scores, pair accuracy, timing boundaries and paired bootstrap intervals clustered by article type. Attributes used to simulate the labels overlap with ranking features. The scores describe this controlled setting. A live test would need independent judgments and exposure data before estimating how shoppers respond to the recommendations.

## Historical orders

The [independent benchmark](../eval/retail_benchmark.py) uses Daqing Chen’s [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository (2015), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It filters the workbook, groups customer-minute purchases, deduplicates SKUs and publishes derived hit positions. The data describes a UK retailer with many wholesale buyers. It provides no labels for the fashion catalog or agent replies.

Freeze all product, popularity, price, co-occurrence and shopper features at the start of a month. Rank every previously available SKU for the next observed basket. Include unseen targets in the metric denominators. The full training run scores 8,608,929 candidate rows across the April, June and August 2011 snapshots. September selects the model. November evaluates 1,337 returning and 323 new shoppers. The December 1–7 audit follows the change from sampled to full-catalog training.

| Finding | Evidence |
|---|---|
| Training candidate selection matters | With the same history features, sampled training scored 0.2711 on November warm nDCG@10. Full-catalog training scored 0.3037. |
| History is useful | The selected model scored 0.3096 against 0.2956 for repeat count. The paired difference was +0.0140 [+0.0086, +0.0194]. It fell to 0.0507 with swapped histories. |
| Neighborhood features are uncertain | Adding basket neighbors to recency changed November nDCG@10 by +0.0002 [−0.0038, +0.0039]. |
| Results carry into a short later period | Among 479 returning shoppers in the December audit, the selected model scored 0.3448 versus 0.3279 for repeat count. |
| Discovery competes with repeat purchases | A post-hoc policy reserving two slots for popular unseen items raised first-purchase recall from 0.0028 to 0.0114 and lowered overall warm nDCG@10 from 0.3096 to 0.2891. |

See the [full temporal protocol](../eval/results/retail.md) for cold-start results, split sizes, uncertainty and repeat versus first-purchase recall. The experiment is conditional on purchasing during each evaluation period. It cannot estimate click-through, conversion or incremental sales.

## Reproduce

Use Python 3.11+ from the repository root. The lightweight path checks stored rankings, temporal hit masks, memory traces, reports and the SVG. It needs neither model weights nor raw order files.

```bash
make install-core
make test verify-personalization
```

For full fashion training, follow the [catalog setup](../README.md#run-the-local-app) and run the following commands. The base and preference models share the same CLIP index. Native model checksums, the catalog, the index manifest, the base model and the feature schema must match at load time.

```bash
make install install-ltr
make train-ltr
make train-personalization
make eval-personalization
make dev-personalized
```

`make dev-local` and `make dev-ltr` default to the lightweight `profile` heuristic. `make dev-personalized` runs `visual` with guarded LambdaMART. To select another learned stage, set `PERSONALIZATION_POLICY` to `learned`, `session`, `decay`, `negative` or `visual`. The `legacy` and `off` settings reproduce the early bonus and unpersonalized controls. Use `make eval-memory` to rerun only the API lifecycle.

The order experiment needs core dependencies, LightGBM and SciPy. It runs independently of the catalog images. `make download-retail` downloads and verifies the pinned [UCI archive](https://archive.ics.uci.edu/dataset/352/online%2Bretail). Offline users can place the original ZIP at `backend/.artifacts/eval/personalization/online-retail.zip`. The full run builds dense similarity and training matrices in memory.

```bash
make install-core install-ltr
make download-retail
make eval-retail
```

Reports default to `backend/.artifacts/eval/`. Set `REPORT_DIR` to a fresh directory to compare two runs. The repository includes [fashion permutations](../eval/results/personalization.jsonl), [API traces](../eval/results/memory.jsonl) and [anonymous retail hit masks](../eval/results/retail.jsonl). The workbook, browser identifiers and user databases stay out of these artifacts.

## Storage and controls

- The browser keeps a per-tab `X-Session-Id` and generates an independent 256-bit `X-Memory-Key` in local storage only after opt-in. Possession of this key gives access to the profile. Use a private browser profile. This demo supplies no account identity or cross-device sync.
- SQLite ignores expired profiles and prunes them on writes. Redis commits the conversation and any shared profile update together. The default tab lifetime is 30 minutes. Opted-in profiles expire 90 days after their last update. The supplied temporary Redis instances lose all state on restart.
- Clearing a shared profile invalidates old lists in other tabs. Existing server-side conversation records age out with their own TTL. Use **Clear and disconnect** before clearing browser storage, as deleting the local key alone leaves the server record until expiry.
- Memory-management commands and their replies stay out of the planner transcript. The active conversation can still contain ordinary shopping text, product details and a short-lived image vector. Query digests are pseudonymous. Restrict access to the stores.
