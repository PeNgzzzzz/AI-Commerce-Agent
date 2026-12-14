# Tool planning and photo follow-ups

A multi-turn shopping request can fail before ranking starts. A declined budget change can disappear in translation, a reference can point to the wrong item, or the planner can compare products without being asked. This benchmark checks the actions and resulting conversation state through FastAPI.

## Experimental setup

The [43 dialogues](../eval/planner_dialogues.jsonl) contain 107 planned turns in English, Chinese and mixed language. Seven dialogues start with a photo. The [original 26-dialogue suite](agent.md#dialogue-replay) remains separate.

| Slice | Dialogues | Turns | How it was used |
|---|---:|---:|---|
| Regression | 13 | 31 | Known issues with consent, price ranges, exclusions, priority and the visual reference. |
| Challenge | 16 | 40 | Additional expressions and task combinations. The local planner initially completed 11/16 during development. |
| Transfer | 14 | 36 | Written after the first two slices. The first pass exposed six more local failures. The same cases were rerun after repairs. |

The [first pass](../eval/results/planner-qwen-first.md) records the original transfer result. The [rerun](../eval/results/planner-qwen.md) measures regression coverage. These scripts were written alongside the implementation. No independent shopper study or production traffic was used. Prices, ratings and inventory are simulated.

A separate [audit](../eval/planner_audit.jsonl) adds 12 new dialogues with 32 turns, including two photo uploads. The [audit run](../eval/results/planner-audit.md) uses the same frozen planner code and model as the rerun. No audit failures were used to tune this version. The final two JSONL headers record the planner and reranker hashes for comparison.

| Policy | How a turn is handled |
|---|---|
| Local | The deterministic planner resolves shopping terms, filters, positions and actions. |
| Model | A language model proposes one function at a time. An invalid plan ends the dialogue and counts as a failure. The failed turn never updates the conversation or profile. |
| Hybrid | A rejected proposal falls back to the local action. A rejection after search reuses the existing list. |

All three use fresh sessions, separate SQLite profiles, CLIP retrieval, the same guarded LambdaMART model and up to three visible results. The server checks tool schemas, valid positions and transitions in both model policies. Direct uploads, explicit consent and read-only refusals stay under server control. Model-only here refers to disabling local recovery. The model has no tool for changing catalog prices or placing orders. The server derives budget bounds from the shopper's message.

The [runner](../eval/planner_benchmark.py) uses the same HTTP endpoints and [planner validation](../backend/planning.py) as the application. It substitutes only the text planner. Remote image filtering, remote embeddings and LLM reranking stay off. Prompts contain the shopper's request, bounded conversation history, tool schemas and compact observations. Expected tools, product IDs and judgments stay in the scorer.

## Results on the 43 development dialogues

| Planner | Complete on first pass | Complete after fixes | Exact tool sequence after fixes | Missing or weaker bounds | Local recoveries / model turns | Median / p95 per turn |
|---|---:|---:|---:|---:|---:|---:|
| Local | 37/43 | 43/43 | 107/107 | 0/18 | — | 22 / 39 ms |
| Qwen without recovery | 5/43 | 5/43 | 28/68 | 0/8 | — | 3,881 / 6,758 ms |
| Qwen with recovery | 28/43 | 41/43 | 103/107 | 0/18 | 68/89 | 3,865 / 6,631 ms |

The local planner completed 8/14 transfer cases on first exposure. The six fixes brought this to 14/14 on replay. The lexical baseline passed 34/36 text dialogues. It missed the two implicit-category tasks that CLIP handled correctly.

Qwen generated a well-formed function call on all 78 attempts without recovery. Only 39/78 function names matched the expected action. In the 26 calls after a search, the model proposed choosing an item 16 times and comparing items 10 times. It never proposed `finish`. Validation ended 38 dialogues early, leaving just eight of the 18 annotated price checks observable.

Hybrid recovered locally on 68 of 89 model-routed turns. It consumed 151,275 input tokens and 2,198 generated tokens across 115 calls. Both remaining failures started when the planner treated an implicit shopping request as general chat. With the lower latency and higher completion rate observed here, local planning remains the default for the demo. This comparison applies to the pinned 0.6B model, tool template, hardware and authored cases.

## Results on 12 new dialogues

| Planner | Complete | Passing turns | Exact tool sequence | Missing or weaker bounds | Local recoveries / model turns | Median / p95 per turn |
|---|---:|---:|---:|---:|---:|---:|
| Local | 9/12 | 27/32 | 31/32 | 0/6 | — | 22 / 65 ms |
| Qwen without recovery | 0/12 | 2/15 | 2/15 | — | — | 5,597 / 6,778 ms |
| Qwen with recovery | 7/12 | 25/32 | 30/32 | 0/6 | 22/28 | 3,640 / 6,608 ms |

The gap between 31/32 correct tool sequences and 9/12 completed dialogues shows why checking the resulting state matters. The local planner failed three tasks.

- In `first-or-last` it asked which item to inspect. The shopper needed a choice criterion and wanted only two options considered.
- In `price-of-two` it searched the catalog for cheaper alternatives when the shopper wanted to pick from the comparison group.
- In `weekend-bag` it missed the contrast in “rather than a backpack” and allowed both backpacks and duffel bags.

Hybrid had the same three failures. In `sun-protection` it chose the search tool but returned the wrong product type. In `jeans-card-anchor` it also compared the new list after a request for similar items. The guard against unsolicited comparisons covers plain searches without a position reference. Here the position specified a similarity anchor.

Without recovery, planning stopped before any of the six annotated price checks. Those results are unavailable. The small audit measures transfer to these particular scripts. Future work should reserve fresh cases for any further planner changes.

## Reading the reports

- A dialogue passes only if every planned turn passes. The strict policy stops at the first rejected plan, so its turn and latency denominators can be smaller. A blocked request never counts as a successful follow-up.
- Proposal accuracy checks the function name before validation. A tool call with the right name can still have the wrong arguments. The executed sequence is checked against the expected actions after validation and recovery.
- The [scorer](../eval/eval_agent.py) resolves references against each run's own displayed order. It checks filters, card identity and fields, focus or comparison scope, pending clarification, visual state, pagination and the chosen item. Prompts tagged with `require` demand matching product types even when the shopper does not name a category.
- Only turns explicitly annotated with `protect` enter the price protection metric. Missing bounds, wider intervals and changes from strict to inclusive at the same limit count as violations. A narrower interval still fails the exact filter check. An unexpected clarification counts as one extra question.
- Token totals include unsuccessful work. Cached input is a subset of total input. The API cost estimate charges uncached input, cached input and output separately. It stays unavailable when prices or usage are missing. CPU time and local electricity costs are excluded.
- Timing uses a serial FastAPI test client. It includes planning, retrieval and session updates. It excludes LLM loading and browser transport. The first local search may include CLIP initialization. Compare these timings with the request mix in mind. See [service benchmarks](operations.md) for concurrent HTTP workloads.

### Failure examples

| Request | What happened on the first pass | Repair |
|---|---|---|
| “Put a ceiling of $75 on it” | The previous limit of $90 stayed active. | Interpret the new ceiling as an inclusive maximum and keep stock and article constraints. |
| “Compare the top two” | The catalog matched the article type `tops`. | Resolve the numeric group before matching articles. |
| “比较第一件跟最后一件” | The last position was missing. | Resolve the final item against the current page. A middle item needs a unique center. |
| “Next page please” | The planner started a new search. | Preserve the active list and advance the cursor for polite requests. |
| A plain search followed by an unsolicited comparison | The model created an unintended comparison group. | Reject the extra selection and retain the retrieved page under hybrid recovery. |

## Photo edits

The [photo report](../eval/results/agent-photos.md) pairs responses from commit `4177e89` with the updated local agent. It reuses 42 catalog and 21 out-of-index multimodal test edits as regression scenarios. For each ranker and edit, submit the photo and text together, then in another session send the same text after a bare upload. Two additional variants use a short directive or name the uploaded photo explicitly.

Under guarded LambdaMART, consecutive requests improved from 37/63 to 57/63 hits in the first three cards. They gained 21 hits and lost one. The lost case, `night_suits.change-color`, now has the same ordering as the joint request, which also misses the intended type. Out-of-index hits moved from 18/21 to 19/21. Of 177 returned follow-up cards, 42 have a different article type even though all satisfy the explicit color or price. This planner comparison pins the legacy photo heuristic. The [category study](visual-category.md) revisits these cases and adds independent test photos.

Type errors affected 20/52 cards from out-of-index photos and 22/125 from catalog photos. Color edits account for 34/42 wrong-type cards. For example, `laptop_bag.change-color` returned three wallets. A future ranking experiment should track both Hit@3 and the fraction of cards with the wrong article type on fresh images.

The session stores one active visual vector after the temporary upload is deleted. An explicit reference to the original photo overrides an inspected item. Selecting a product as the new similarity anchor replaces the vector. Asking for the old upload then requests another photo. The API receives image bytes, without a catalog ID, so this is a different task from the offline ranker evaluation that excludes known reference IDs.

## Reproduce

With [core dependencies](../README.md#run-the-tests-and-lexical-benchmark), run the lexical subset and rescore the saved measurements. These commands use no model downloads, images or API keys.

```bash
make eval-planner
make verify-planner verify-agent-photos
```

For real inference, complete the [local setup and LightGBM training](../README.md#train-and-run-the-learned-ranker). Run the model download once with network access. The Qwen runner loads the pinned safetensors revision from the project cache with remote code disabled.

```bash
make eval-planner-local eval-agent-photos
make download-planner
make eval-planner-qwen eval-planner-audit
```

[Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B/tree/c1899de289a04d12100db370d81485cdf75e47ca) uses CPU float32, greedy decoding with thinking disabled and at most 128 generated tokens per call. The [adapter](../eval/planner_models.py) prefills the opening tool tag and the JSON name key to encourage structured output. The model supplies the function name and arguments. A preliminary run without the prefix frequently produced prose instead of calls. Both reported comparisons use the same prefix.

Results default to `backend/.artifacts/eval/`. Each JSONL file starts with run metadata and input hashes. Subsequent rows contain call names, token usage, timings and enough public state and catalog fields to [recompute the report](../eval/planner_report.py). Raw prompts, generated prose, API keys, session IDs and photo bytes are omitted. Report verification recomputes metrics from saved observations. A fresh inference run can have different timings and predictions.

`make eval-planner-qwen eval-planner-audit eval-agent-photos REPORT_DIR=eval/results` replaces the current reports after rerunning inference. The first-pass planner trace and original photo results remain fixed historical measurements. For a shorter trial, use `make eval-planner-qwen PLANNER_ARGS="--limit 3"` with the default output directory.

### Optional paid comparison

Only the explicit OpenAI target below sends text to the configured chat model. It requires `OPENAI_API_KEY` and can incur API charges. The API receives the scripted requests, conversation history, function schemas and shortlists. The benchmark keeps all retrieval and photo processing local. No paid calls were used for the published results.

```bash
make eval-planner-openai PLANNER_ARGS="--limit 3 --max-calls 24"
```

`--limit` selects the first N dialogues. `--max-calls` caps individual planner requests across both model policies combined. SDK retries are disabled. Reaching the cap stops the run and leaves a partial file. Only a complete run replaces the prior JSONL. The cap counts calls, so token spending can vary.

Supply three applicable USD prices per million tokens with `--usd-per-million INPUT CACHED OUTPUT` to estimate API cost. Use numeric prices for the configured model. The runner makes no assumptions about provider pricing.
