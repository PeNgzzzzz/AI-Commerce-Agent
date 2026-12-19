# Shopping interface

The React and Vite client sends text, image and combined queries to FastAPI. Run `make dev-local` from the repository root after installing dependencies and preparing the dataset. The local UI opens at [127.0.0.1:3000](http://127.0.0.1:3000/).

Model-led replies show the provider next to the executed actions. Hover over its name to inspect the proposed route, goal, scope, filter treatment, target category position and optional review steps. **Reopened search** marks a fresh query using that category's saved filters. Check the filter chips to see which conditions are active. A selection also shows its criterion and candidate positions. A reply that compares and recommends retains both the comparison table and a marked card for the chosen item. If planning fails, the UI displays a retry warning.

The UI numbers products in search order, shows the executed actions and active filters, and offers follow-ups for the latest response. Try **Compare the first two**, **Help me choose** and **Lowest price**. The table compares price, rating, color, availability, material and use cases. Details and comparisons keep the original result numbering.

For a [shopping bundle](../docs/bundles.md), try **A backpack, running shoes and a cap for $300 total**. Use **Lock #1**, **Replace #3** and **Edit budget**. **Compare** previews a cheaper set when available. A failed edit shows the minimum cost or conflicting conditions. **Undo edit** restores the previous feasible plan. The [panel](src/components/BundlePanel.jsx) displays the server's prices and sends edits as ordinary chat messages.

For a [photo clarification](../docs/clarification.md), choose a numbered product type, type a correction or select **Show results anyway**. Try **Wrong category** after receiving a list. The thumbs-up button uses the chosen product as the new visual reference. Thumbs-down hides it for this search. These controls are active on the latest results and send ordinary chat messages with the current turn number.

Open **Preferences** to save a color, brand or budget, check what was learned, pause personalization or enter gift mode. **Compare styles** presents two randomized options from the same product type. Under **More details**, use **Select**, **Why** or **Less like this**. A dislike carries into future searches. **Hide** affects this search only.

Stop cancels the browser request and suppresses late replies. Server inference may finish after a cancellation. Chat, upload and similar-product requests send the last acknowledged turn. If the server has moved on, the UI refreshes the list before applying another position. Each tab keeps a random session ID in `sessionStorage`.

**Remember on this browser** starts a new chat, generates a separate random key in `localStorage` and attaches it as `X-Memory-Key`. Use it only in a private browser profile. The key allows other tabs on the same origin to access the saved preferences. **Clear and disconnect** resets the server profile before removing the local key. Clearing site storage directly can leave the server record until expiry. See [storage and controls](../docs/personalization.md).

## Standalone development

```bash
npm ci
npm run lint
npm run build
npm run dev
```

The default backend is `http://localhost:8000`. Set `VITE_BACKEND_URL` to override it. Include the corresponding frontend origin in the backend's `ALLOWED_ORIGINS`.

The [Compose build](../docs/operations.md#run-the-demo) uses `VITE_BACKEND_URL=/api`. [Nginx](nginx.conf) forwards API requests and product image URLs to the backend on the same origin. Run `make docker-smoke` from the repository root after startup.

## Checking a decision

Try `Find watches and pick the highest rated of the first and last`. The three cards retain the original numbering. Only the chosen card shows **Selected for rating**. The server supplies the selected position and criterion. To see the whole decision, try `Show me belts, compare the first two and recommend the cheaper one. Then give me details of your pick.` With the local context policy the table shows both candidates. The selected card highlights the server's choice and keeps its original number.

Try `现货蓝色背包，别超过80美元，没有就试黑色`. **Tried your second choice** appears only after an empty first search. An **Interpreted as** label identifies an inferred product type separately from the shopper's filters.

## Optional browser test

Start `make dev-qwen` with the [local model and ranker](../docs/model-policy.md) or `LOCAL_PLANNER=rules make dev-local` with the bundled 1,200-product catalog. From a second terminal at the repository root with the project virtual environment active, run

```bash
export PLAYWRIGHT_BROWSERS_PATH="$PWD/.venv/browsers"
python -m pip install playwright
python -m playwright install chromium --only-shell
python scripts/smoke_ui.py
```

With `make dev-qwen`, use `SMOKE_PLANNER=qwen python scripts/smoke_ui.py` to check the live provider and its plan in the UI. Add `--decisions-only` to stop after the desktop and mobile decisions. The default run continues through all workflows.

The test uses an isolated Chromium context and blocks external requests. It checks actual text results, an excluded category chip, a new tab's session, comparison, price and rating decisions, a conditional color retry, a declined budget change in Chinese, similar-item exclusion, memory reset, mobile photo refinements, stale-turn recovery and the Stop button. It covers bundle replacements, budget failure and rollback, a type correction, both feedback buttons and choosing or skipping an ambiguous type. Use the default `entropy` policy. It also runs against `make dev-ltr` with the bundled catalog and a trained ranker.
