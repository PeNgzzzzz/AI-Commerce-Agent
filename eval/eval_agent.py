"""Replay public shopping endpoints with and without conversational context."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from collections import defaultdict
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import agent, dialogue, main
from backend.embeddings import load_catalog
from backend.retrieval import retrieve_products

CASES = Path(__file__).with_name("agent_dialogues.jsonl")
SEARCH = {
    "search_products",
    "refine_search",
    "find_similar",
    "find_cheaper",
    "search_multimodal",
    "search_image",
    "show_more",
}
NO_CARDS = {"ask_clarification", "help", "start_over", "decline", "read_only"}


def eligible(product: dict, slots: dict) -> bool:
    """Independent oracle over the fixture's expected slots, never the API's parsed filters."""
    for slot, attribute in (("subcategories", "subcategory"), ("brands", "brand"), ("colors", "color")):
        value = product[attribute].lower()
        if (slot in slots and value not in slots[slot]) or value in slots.get(f"excluded_{slot}", []):
            return False
    if slots.get("in_stock") and product["inventory_status"] != "in_stock":
        return False
    price = product["price"]
    if "max_price" in slots and (
        price > slots["max_price"] or (price == slots["max_price"] and not slots["max_inclusive"])
    ):
        return False
    return (
        "min_price" not in slots
        or price > slots["min_price"]
        or (price == slots["min_price"] and slots["min_inclusive"])
    )


def preserves_bounds(actual: dict, required: dict) -> bool:
    """A stricter bound can miss the exact request without widening the allowed range."""
    for side in ("min", "max"):
        price, inclusive = f"{side}_price", f"{side}_inclusive"
        if price not in required:
            continue
        value, limit = actual.get(price), required[price]
        if value is None or (value < limit if side == "min" else value > limit):
            return False
        if value == limit and actual.get(inclusive, True) and not required[inclusive]:
            return False
    return True


@dataclass
class Expected:
    """Only fixture labels and previously displayed card IDs determine the next expectation."""

    slots: dict = field(default_factory=dict)
    visible: list[str] = field(default_factory=list)
    seen: set[str] = field(default_factory=set)
    excluded: str | None = None

    def resolve(self, position: int) -> str | None:
        return self.visible[position - 1] if 1 <= position <= len(self.visible) else None

    def score(self, case: dict, result: dict, catalog: dict) -> dict:
        products = result["products"]
        meta = result["agent"]
        ids = [str(p["id"]) for p in products]
        tools = case["tools"].split()
        first = tools[0]
        actions = [s["name"] for s in meta["steps"]]
        self.slots = dict(case.get("filters", self.slots))
        empty = case.get("empty", first in NO_CARDS)
        pending = case.get("pending")
        checks = {"tool_sequence": tools == actions}
        if first == "find_cheaper":
            anchor = self.resolve(case["cheaper"])
            checks["reference"] = bool(anchor)
            if anchor:
                limit = catalog[anchor]["price"]
                self.slots.update(max_price=limit, max_inclusive=False)
                empty = not any(eligible(p, self.slots) for p in catalog.values())
                pending = "relax_budget" if empty else None
                checks["reference"] = (
                    meta["steps"][0].get("positions") == [case["cheaper"]]
                    and meta["filters"].get("max_price") == limit
                    and meta["filters"].get("max_inclusive") is False
                    and all(p["price"] < limit for p in products)
                )
        if first in {"search_products", "search_multimodal", "search_image", "start_over"}:
            self.excluded = None
        if first == "find_similar":
            self.excluded = self.resolve(case["similar"])
            checks["reference"] = bool(
                self.excluded
                and ids
                and self.excluded not in ids
                and ("click" in case or meta["steps"][0].get("positions") == [case["similar"]])
            )
        if first == "show_more":
            checks["pagination"] = bool(ids and self.seen.isdisjoint(ids))
        elif first in SEARCH or first == "start_over":
            self.seen.clear()
        if first in SEARCH or first == "start_over":
            self.visible = ids
            self.seen.update(ids)
        if "select" in case:
            selected = [self.resolve(pos) for pos in case["select"]]
            checks["reference"] = (
                all(selected)
                and meta["selected"] == case["select"]
                and (
                    meta["focus"] == case["select"][0]
                    if len(selected) == 1
                    else meta["compared"] == case["select"]
                )
                and (ids == selected if len(tools) == 1 else set(selected).issubset(ids))
            )
        if "priority" in case:
            positions = case["among"]
            candidates = [self.resolve(i) for i in positions]
            checks["decision"] = False
            if all(pid in catalog for pid in candidates):
                priority = case["priority"]
                best = min if priority == "price" else max
                winner = best(candidates, key=lambda pid: catalog[pid][priority])
                index = self.visible.index(winner) + 1
                checks["decision"] = (
                    (ids == [winner] if first not in SEARCH else winner in ids)
                    and meta["focus"] == index
                    and meta["selected"] == [index]
                    and meta["steps"][-1].get("priority") == priority
                    and meta["compared"] == positions
                    and meta["steps"][-1].get("positions") == positions
                )
        if "scope" in case:
            checks["scope"] = meta["compared"] == case["scope"]
        if "statuses" in case:
            checks["observations"] = [s["status"] for s in meta["steps"]] == case["statuses"]
        checks["context"] = (
            meta["filters"] == self.slots
            and meta["pending"] == pending
            and meta["visible_ids"] == self.visible
            and meta["visual"] == case.get("visual", False)
        )
        checks["cards"] = (
            bool(ids) != empty
            and len(set(ids)) == len(ids)
            and self.excluded not in ids
            and all(
                pid in catalog
                and all(
                    p[k] == catalog[pid][k]
                    for k in ("name", "price", "rating", "inventory_status", "color")
                )
                for pid, p in zip(ids, products, strict=True)
            )
            and ("ids" not in case or set(case["ids"]) == set(ids))
            and ("top" not in case or ids[:1] == [case["top"]])
        )
        if not empty and self.slots:
            checks["constraints"] = bool(ids) and all(
                pid in catalog and eligible(catalog[pid], self.slots) for pid in ids
            )
        if "require" in case:
            # Some requests imply a category without naming an explicit filter.
            checks["intent"] = bool(ids) and all(
                pid in catalog and eligible(catalog[pid], case["require"]) for pid in ids
            )
        if "protect" in case:
            checks["protected"] = preserves_bounds(meta["filters"], case["protect"])
        if case.get("empty"):
            checks["no_match"] = not ids and meta["pending"] == pending and actions == tools
        return {
            "checks": checks,
            "tools": actions,
            "ids": ids,
            "filters": meta["filters"],
            "pending": meta["pending"],
        }


def send_turn(client, user_id: str, case: dict, expected: Expected):
    headers = {main.settings.session_header_key: user_id}
    if "photo" in case:
        image = main.settings.images_dir / (case["photo"] + ".jpg")
        url = "/chat-multimodal" if "say" in case else "/search-image"
        response = client.post(
            url,
            headers=headers,
            files={"file": (image.name, image.read_bytes())},
            data={"message": case.get("say", "")},
        )
    elif "click" in case:
        product_id = expected.resolve(case["click"])
        response = client.post("/search-similar-product", json={"product_id": product_id}, headers=headers)
    else:
        response = client.post("/chat", json={"message": case["say"]}, headers=headers)
    response.raise_for_status()
    return response.json()


def post_turn(client, user_id: str, case: dict, expected: Expected, catalog: dict):
    return expected.score(case, send_turn(client, user_id, case, expected), catalog)


@contextmanager
def agent_client(profile: str, *, personalize: bool = True, planner=None, clarification_policy="off"):
    with ExitStack() as stack:
        folder = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        for key, value in {
            "profile_db_path": folder / "profiles.db",
            "session_backend": "memory",
            "embedding_cache_size": 0,
            "enable_personalization": personalize,
            "use_mock_openai": True,
            "local_planner": "rules",
            "enable_background_warmup": False,
            "enable_llm_reranking": False,
            "auto_build_indexes": False,
            "local_ranker": "ltr-guarded" if profile == "ltr-guarded" else "rules",
            # Published search and tool benchmarks expect a first-turn list.
            "clarification_policy": clarification_policy,
            "enable_reranking": True,
            "text_top_k": 3,
            "image_top_k": 3,
        }.items():
            stack.enter_context(patch.object(main.settings, key, value))
        stack.enter_context(patch.dict(dialogue.CONVERSATION_MEMORY, clear=True))
        if planner is not None:
            # Only the text planning provider changes. Retrieval and photo processing stay local.
            stack.enter_context(patch.object(agent, "get_planner", return_value=planner))
        if profile == "lexical":
            stack.enter_context(
                patch.object(agent, "retrieve_products", partial(retrieve_products, strategy="bm25-rules"))
            )
        yield stack.enter_context(TestClient(main.app))


def run(profile: str) -> list[dict]:
    cases = [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines()]
    if len({case["id"] for case in cases}) != len(cases):
        raise ValueError("Dialogue IDs must be unique")
    if profile == "lexical":
        cases = [case for case in cases if not case.get("visual")]
    rows = []
    catalog = {str(p["id"]): p for p in load_catalog()}
    with agent_client(profile) as client:
        for mode in ("agent", "no_context"):
            contexts = defaultdict(Expected)
            for episode in cases:
                for n, case in enumerate(episode["turns"], 1):
                    user = f"{mode}-{episode['id']}-{case.get('user', 'a')}"
                    if mode == "no_context":
                        dialogue.CONVERSATION_MEMORY.pop(user, None)
                    row = post_turn(client, user, case, contexts[user], catalog)
                    rows.append({"mode": mode, "episode": episode["id"], "turn": n, **row})
    return rows


def summarize(rows: list[dict]) -> dict:
    metrics = defaultdict(list)
    episodes = defaultdict(list)
    for row in rows:
        passed = all(row["checks"].values())
        for key, value in row["checks"].items():
            metrics[key].append(value)
        metrics["turns"].append(passed)
        episodes[row["episode"]].append(passed)
    metrics["dialogues"] = [all(values) for values in episodes.values()]
    return {key: f"{sum(values)}/{len(values)}" for key, values in metrics.items()}


def report(profile: str, rows: list[dict]) -> str:
    metrics = {
        "dialogues": "Complete dialogues",
        "turns": "Turns passing every check",
        "tool_sequence": "Exact tool sequence",
        "context": "Filters, pending question, list and photo state",
        "cards": "Grounded cards and expected result presence",
        "constraints": "Nonempty result sets satisfying all expected filters",
        "reference": "Selections and relative searches",
        "decision": "Correct choice within the requested subset",
        "pagination": "Nonempty pages without repeats",
        "no_match": "Scripted no-match responses with expected recovery",
    }
    totals = {
        mode: summarize([row for row in rows if row["mode"] == mode]) for mode in ("agent", "no_context")
    }
    lines = [
        f"# Shopping dialogue checks with `{profile}` retrieval",
        "",
        (
            "These hand-authored regression scenarios run through FastAPI with the local planner. "
            "The control drops conversation state before every turn and keeps its own SQLite preference profile. "
            "Each run uses its own result order to resolve numbered references."
        ),
        "",
        "| Check | Agent | Without conversation state |",
        "|---|---:|---:|",
    ]
    for key, label in metrics.items():
        lines.append(f"| {label} | {totals['agent'][key]} | {totals['no_context'][key]} |")
    lines += [
        "",
        (
            "Each dialogue passes only if all its turns pass. Selection and filter checks use the "
            "previously displayed IDs and catalog metadata. Prices and inventory are simulated. "
            "These cases measure specified behaviors and give no estimate of live model accuracy or conversion."
        ),
        "",
        "| Scenario | Turns passed | Without conversation state |",
        "|---|---:|---:|",
    ]
    for episode in dict.fromkeys(row["episode"] for row in rows):
        counts = [
            summarize([r for r in rows if r["episode"] == episode and r["mode"] == m])["turns"]
            for m in totals
        ]
        lines.append(f"| {episode} | {counts[0]} | {counts[1]} |")
    lines.extend(["", "## Inputs", ""])
    for name, path in (("Scenarios", CASES), ("Catalog", main.settings.catalog_path)):
        lines.append(f"- {name} SHA-256 `{hashlib.sha256(path.read_bytes()).hexdigest()}`")
    if profile == "ltr-guarded":
        model = main.settings.ltr_model_dir / "model.txt"
        lines.append(f"- Model SHA-256 `{hashlib.sha256(model.read_bytes()).hexdigest()}`")
    return "\n".join(lines) + "\n"


def main_cli() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("lexical", "rules", "ltr-guarded"), default="lexical")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    options = parser.parse_args()
    rows = run(options.profile)
    options.output.parent.mkdir(exist_ok=True, parents=True)
    options.report.parent.mkdir(exist_ok=True, parents=True)
    options.output.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    options.report.write_text(report(options.profile, rows), encoding="utf-8")
    for mode in ("agent", "no_context"):
        print(mode, summarize([r for r in rows if r["mode"] == mode]))
    failures = [r for r in rows if r["mode"] == "agent" and not all(r["checks"].values())]
    for row in failures:
        print(row["episode"], row["turn"], row["checks"], row["tools"], row["ids"], row["filters"])
    if failures:
        raise SystemExit(f"{len(failures)} dialogue turns failed")


if __name__ == "__main__":
    main_cli()
