# Shopping bundles under a shared budget

The shopper asks for two to four different product types and a total in USD. The agent selects one in-stock SKU per type. An edit keeps as many untouched items as possible. A lock is binding even when it makes the request impossible.

[Solver results and ablations](../eval/results/bundles.md) · [Bilingual HTTP replay](../eval/results/bundle-replay.md) · [Historical basket completion](../eval/results/basket-completion.md) · [API fields](../backend/README.md#shopping-bundles)

## Try it

Start [the local app](../README.md#run-the-local-app) and open a fresh chat. Select **A backpack, running shoes and a cap for $300 total**. Try **Lock #1**, **Replace #3**, **Edit budget** and **Compare**. Re-optimizing all items respects locks and the current filters. The screenshot uses guarded LambdaMART with an empty profile.

![Three in-stock products costing $288 with $12 left and an alternative that saves $35](shopping-bundle.png)

This second example uses the bundled 1,200-product catalog. Start a new search before the first message.

| Shopper | What the agent does |
|---|---|
| 帮我找一个黑色双肩包和一个棕色钱包，两件总价不超过150美元，都要有货。 | Binds black to the backpack and brown to the wallet. The set costs $149. |
| 背包别动，钱包换成黑色，总价降到140美元以内。 | Locks the original $74 backpack, replaces only the wallet and returns a $135 set. |
| 预算再降10美元 | Keeps the lock and both color requirements. The minimum is $135 and the shortfall is $5. The response contains no purchasable set. |
| 取消修改 | Restores the two displayed IDs, the lock and the $140 cap. |

Further controls work in text or through the [bundle panel](../frontend/src/components/BundlePanel.jsx).

| Intent | Example | Effect |
|---|---|---|
| Require a relationship | `same color, different brands` | Enforces equality of catalog colors and distinct brands. The converse, `same brand, different colors`, is supported too. |
| Express a preference | `prefer black, exclude Adidas and Puma` | Adds a soft preference for black and excludes both brands throughout the set. `尽量同色` rewards matching colors. `必须同色` requires them. |
| Lower a price | `Make #2 cheaper, keep everything else` | Requires a strict decrease in item 2's price and locks the remaining items. |
| Control individual limits | `#2 under $70`, then `#2 any price` | Sets or clears the second item's ceiling. The total budget remains in force. Use `each` to label a per-item limit in an initial list. |
| Edit the list | `Add a cap`, `Replace the wallet with a watch`, `Remove #3` | Changes one type at a time. Only newly introduced types need retrieval. |
| Edit the cap | `Lower my budget by $20` or `Budget $200` | Applies a relative change or an absolute ceiling. A standalone number also answers a missing-budget question. |
| Explore alternatives | `Compare bundles`, `Use cheapest bundle`, `Show recommended bundle` | Explains savings, switches to a lowest-price set or ranks all eligible combinations again. |
| Resolve a conflict | `Unlock #1 and #3` or `Undo edit` | Explicitly lifts the named locks or rolls back the current failed edit. |

## What runs on each turn

1. **Interpret the request.** The [local parser](../backend/bundle_language.py) resolves numbered references against the server's acknowledged display. It separates item clauses before binding colors and brands. A phrase such as `backpacks or wallets` stays in single-product search. On a fresh request the model distinguishes a new shopping list from a [single-product transfer](model-policy.md#transferring-filters-between-categories). Edits to an active list use the local controller. A model cannot change a lock, raise a budget or accept a suggestion.
2. **Retrieve candidates.** The [controller](../backend/bundle_agent.py) uses up to four concurrent type searches from a shared worker pool. Each worker can read the catalog. Only the request thread changes the session. A type's ranked list is extended with any omitted in-stock IDs in catalog order so truncation cannot create a false budget failure. Follow-ups reuse those rankings and recompute eligibility and preference features.
3. **Diagnose feasibility.** Integer cents keep the boundary exact. `Budget $149` permits $149.00. `Under $149` permits at most $148.99. A minimum-cost pass ignores only the shared ceiling. An empty item pool, incompatible relationships, a missing budget and a price shortfall have separate responses. No partial list is presented as a solution.
4. **Choose a set.** For a new list the [solver](../backend/bundle.py) maximizes the joint score below. After an edit it first minimizes changes to previous SKUs that the shopper did not ask to replace. It then maximizes joint score, minimizes cost and breaks remaining ties by product IDs. Locked SKUs always stay fixed. Explicitly swapped SKUs remain excluded from that slot.
5. **Explain and recover.** A failed edit retains the last feasible state for one rollback. A separate hypothetical solve can release locks with all other constraints intact. It first minimizes the number of locks that must change, then total cost. A suggestion appears only if the resulting set fits the cap. The original plan remains in effect until a shopper sends an edit. A stale turn returns the current state without committing.

The [conversation record](../backend/dialogue.py) stores typed constraints, product IDs, per-type order and an optional rollback target. These stay in the session, separate from [cross-visit preferences](personalization.md). Displaying a bundle records impressions when memory is active. A swap does not imply a long-term dislike. Gift mode suppresses personalized scoring and profile writes.

### Score and search

For each eligible item, start with `round(100 / sqrt(rank))` within its type. Explicit soft color and brand matches add 200 points each. The profile adjusts this score by the difference in reciprocal-square-root rank after feedback reranking, adds 120 per matching saved field and subtracts 300 for a recent explicit dislike. These are transparent design weights. They have no probability or currency interpretation.

For each unordered item pair, add 12 points for matching color, 10 for matching style, 6 for a shared use case and 4 for the same season. An explicitly preferred color or brand relationship adds 50 per conforming pair. A hard relationship still has to hold regardless of the score. Raw scores from separate retrieval queries never have to be comparable.

Branch and bound prunes a prefix if the cheapest remaining items exceed the cap, if unavoidable replacements already exceed the best solution, or if the optimistic score and price bounds cannot improve the result. The score bound uses the best item score per remaining type and at most 32 base points plus the requested relationship bonuses per unfinished pair. The worst case grows as the product of the candidate counts. The current size limit makes exact checks practical for this catalog.

## What the ablation measures

[24 fixed lists](../eval/bundle_cases.py) contain eight examples each of two, three and four products. Each list gets 16 budget and relationship conditions. The base budget is the sum of the cheapest in-stock choices before cross-item constraints. Conditions include a one-cent shortfall, exact equality, strict bounds, distinct brands and same-color requirements. Each item has a simulated saved brand or color sampled uniformly from values in stock, independently of ranking. All methods receive the same pools and prices. The experiment fixes guarded LambdaMART and the lightweight profile policy.

Of 384 initial requests, 347 admit a complete set. Each feasible initial result from policy F supplies a common starting display for one more request. These 347 edits include a forced swap, a locked swap, a new color or a cap $5 below the displayed total. Of those, 261 are feasible. This measures a single repair from a common state. The [separate HTTP test](../eval/results/bundle-replay.md) exercises longer conversations.

| Comparison | Observation |
|---|---|
| Independent top 1 → greedy remaining budget | Solved 79 → 159 of the 347 feasible initial requests. |
| Top 3 plus cheapest → full additive dynamic programming | Solved 331 → 347. A cheap SKU per type is sufficient for an isolated spending cap. Cross-item rules make the rest of the catalog relevant. |
| Add saved preferences | Mean preference match increased from 17.0% to 61.4%. Both methods solved the same requests. The metric rewards a feature used by the score. |
| Add pairwise coordination | Mean agreement on the source usage label increased from 71.7% to 74.8%. That label is correlated with style and use cases. |
| Width-eight beam → beam with a minimum budget reserve | Solved 258 → 346. The stronger beam reached the maximum joint score on 343 requests. Exact search reached it on all 347. |
| Global optimization → preserve untouched items | Both solved 261 edits. The number changing more untouched items than necessary dropped from 30 to 0. Mean score fell 7.28 points and preference match fell from 50.6% to 49.0%. |

**Where the beam fails.** In case `13.14`, a dress, flats and earrings must share a color within $240. Multiple high-scoring black pairs displace the white dress and flats before the last step. No black earrings are in stock. The exact solver keeps the white combination of $49, $90 and $63, totaling **$202**.

**Why preserve an item.** In `11.12.color` the shopper changes a scarf. Global optimization also exchanges a $66 black jacket for a $67 pink jacket to gain two points. The default keeps the jacket and gloves. Some edits genuinely need collateral changes. In 108 of the 261 feasible edits every solution must change at least one untouched item.

[Independent enumeration](../eval/bundle_methods.py) checks the minimum cost, best joint score and least possible number of replacements on all 731 cases. [A separate mixed integer program](../eval/bundle_milp.py) checks 48 initial cases during generation. Each item has a binary selection variable. Pair variables have matching row and column sums so they activate exactly when both SKUs are selected. This tests the search implementation on the same pools and scoring function.

The [report](../eval/results/bundles.md) includes a second coverage sweep over 2,701 pairs of product types, paired intervals from 2,000 resamples of whole list templates and solver-only timing. Some templates share products. The task generator, simulated inventory and authored objective limit what can be inferred about shopper satisfaction.

## Independent check on historical orders

[Basket completion](../eval/results/basket-completion.md) uses the same cleaned UCI Online Retail baskets as the [next-basket study](../eval/results/retail.md). For the first qualifying observation per shopper and window, reveal one uniformly chosen item in the first basket if it has at least two distinct SKUs. Hold out all other items, including ones that cannot be recommended because they were unseen before the cutoff. Compute popularity, repeats and co-purchases strictly before each monthly cutoff.

September selected equal weights on historical repeat counts and the observed item's co-purchase neighbors after rank normalization. In November, this blend increased nDCG@10 from 0.2394 to 0.2715 on 1,607 eligible shoppers. The paired 95% interval for the change was [+0.0235, +0.0408]. In December 1–7 the change on 492 shoppers was +0.0042 [−0.0100, +0.0195]. The report also tests shuffled observed items. These data provide no direct test of the fashion budget solver, online conversion or shopper consent.

## Reproduce

With Python 3.11+ in a virtual environment, run the lightweight checks from the repository root.

```bash
make install-core
make test verify-bundles
```

Verification reruns every policy, enumeration and the multi-turn FastAPI scenarios against recorded type rankings. It checks saved MILP optima, rebuilds the SVG and tables in memory and rescores anonymized purchase hit masks. It uses stored timing samples and requires no weights, image files or order archive.

For fresh inference, follow the [dataset and local installation steps](../README.md#run-the-local-app). The first pair of commands builds the ranker and runs the optimizer and HTTP experiments. The last pair downloads the independent retail archive and runs basket completion.

```bash
make install-ltr train-ltr
make eval-bundles
make download-retail
make eval-basket-completion
```

Outputs default to `backend/.artifacts/eval/`. To refresh the published observations, add `REPORT_DIR=eval/results` to the evaluation commands. Solver timings vary by machine. The local UI works with rules, trained LambdaMART or the optional personalized profile.

With Redis installed, `make check-bundle-replicas` runs the [same 480 requests across two Uvicorn processes](operations.md#measure-across-processes) using live local retrieval. Each request goes to a different process from the preceding one. All 48 traces matched the single-process run.

## Scope

The catalog is a snapshot. Prices and stock are simulated. There is one unit per named product type, one shared USD cap and no taxes, shipping, quantity discounts, checkout or real inventory reservations. The bilingual parser covers an explicit shopping vocabulary. It does not infer an entire outfit from an occasion or an image alone.
