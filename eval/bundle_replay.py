"""FastAPI bundle dialogues. CI reuses recorded per-type ranks and reruns the controller and solver."""

from __future__ import annotations

import argparse
import hashlib
import json
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from backend import agent
from backend.config import get_settings

from .build_queries import CATALOG
from .bundle_cases import LISTS, check_orders
from .eval_agent import agent_client
from .personalization_metrics import dump_rows, load_rows, publish

CHINESE = {
    "backpacks": "双肩包",
    "belts": "皮带",
    "caps": "帽子",
    "casual_shoes": "休闲鞋",
    "cufflinks": "袖扣",
    "dresses": "连衣裙",
    "duffel_bag": "旅行包",
    "earrings": "耳环",
    "flats": "平底鞋",
    "formal_shoes": "正装鞋",
    "gloves": "手套",
    "handbags": "手提包",
    "heels": "高跟鞋",
    "jackets": "夹克",
    "jeans": "牛仔裤",
    "messenger_bag": "邮差包",
    "scarves": "围巾",
    "shirts": "衬衫",
    "shorts": "短裤",
    "socks": "袜子",
    "sports_shoes": "跑鞋",
    "sunglasses": "太阳镜",
    "sweaters": "毛衣",
    "sweatshirts": "卫衣",
    "ties": "领带",
    "track_pants": "运动裤",
    "trousers": "长裤",
    "tshirts": "T恤",
    "wallets": "钱包",
    "watches": "手表",
}


def scenario(clients, catalog, orders, index, zh):
    key = f"{index:02}-{'zh' if zh else 'en'}"
    articles = LISTS[index].split()
    # Each slot starts unrestricted. All changes in display order are measured against returned IDs.
    pools = [[catalog[pid] for pid in orders[a]] for a in articles]
    cap = sum(max(p["price"] for p in pool) for pool in pools)
    rows = []
    turn = 0

    def post(en, cn, *, expected="ready", stale=False):
        nonlocal turn
        msg = cn if zh else en
        r = clients[len(rows) % len(clients)].post(
            "/chat",
            json={"message": msg, "expected_turn": turn - int(stale)},
            headers={"X-Session-Id": key},
        )
        r.raise_for_status()
        reply = r.json()
        m = reply["agent"]
        b = m.get("bundle", {})
        turn += int(not stale)
        ids = m["visible_ids"]
        tools = [s["name"] for s in m["steps"]]
        locks = [s["position"] for s in b.get("slots", []) if s["locked"]]
        if m["turn"] != turn or b.get("status") != expected or (stale and reply["type"] != "context-sync"):
            raise ValueError(f"Wrong state {key}, {msg}, {reply['response']}")
        if expected == "ready":
            if len(ids) != len(articles) or [p["id"] for p in reply["products"]] != ids:
                raise ValueError("Only complete bundles may reach this page")
            cost = sum(catalog[pid]["price"] for pid in ids)
            if (
                cost != b["total"]
                or cost > b["budget"]
                or b["remaining"] != b["budget"] - cost
                or any(pid not in orders[a] for a, pid in zip(articles, ids, strict=True))
            ):
                raise ValueError(f"Ineligible items or total in {key}")
        elif ids or reply["products"]:
            raise ValueError("Infeasible or cleared state still returned a selection")
        if ("search_candidates" in tools) != (not rows):
            raise ValueError("Unexpected retrieval on a cached edit")
        rows.append(
            [turn, tools, ids, locks, b.get("status"), b.get("budget"), b.get("total"), b.get("minimum")]
        )
        return ids, b, locks

    items = ", ".join(a.replace("_", " ") for a in articles)
    labels = "、".join(CHINESE[a] for a in articles)
    first, info, _ = post(
        f"Plan a bundle with {items}, in stock, at most ${cap} total",
        f"帮我搭配一套{labels}，只要现货，总预算不超过{cap}美元。",
    )
    same, _, locks = post("Lock #1", "锁定第一件")
    if info["budget"] != cap or first != same or locks != [1]:
        raise ValueError(f"Failed to lock the first item in {key}")
    swapped, _, locks = post("Replace #2", "换掉第二件")
    if first[1] == swapped[1] or locks != [1] or first[:1] + first[2:] != swapped[:1] + swapped[2:]:
        raise ValueError(f"Unexpected collateral change in {key}")
    sync, _, locks = post("Unlock #1", "解锁第一件", stale=True)
    if sync != swapped or locks != [1]:
        raise ValueError("Stale unlock changed the list")
    cheap_first = min(p["price"] for p in pools[0])
    pools[0] = [catalog[first[0]]]
    pools[1] = [p for p in pools[1] if p["id"] != first[1]]
    floor = sum(min(p["price"] for p in pool) for pool in pools)
    _, over, _ = post(f"Budget ${floor - 1}", f"预算降到{floor - 1}美元", expected="over_budget")
    _, wait, _ = post("Maybe?", "可以吗？", expected="over_budget")
    if over["minimum"] != floor or over["shortfall"] != 1 or wait != over:
        raise ValueError(f"Budget diagnosis or consent changed in {key}")
    unlocked_floor = floor - catalog[first[0]]["price"] + cheap_first
    proposal = {"positions": [1], "minimum": unlocked_floor} if unlocked_floor <= floor - 1 else None
    if over["unlock_option"] != proposal or not over["slots"][0]["locked"]:
        raise ValueError(f"Incorrect or automatically applied unlock in {key}")
    restored, _, locks = post("Undo edit", "取消修改")
    if restored != swapped or locks != [1]:
        raise ValueError("Did not restore the previous feasible set")
    tight, info, _ = post(f"Budget ${floor}", f"总预算{floor}美元")
    if info["total"] != floor or info["budget"] != floor or tight[0] != first[0] or tight[1] == first[1]:
        raise ValueError("Incorrect tight-budget repair")
    for i, pool in enumerate(pools):
        if catalog[swapped[i]]["price"] == min(p["price"] for p in pool) and tight[i] != swapped[i]:
            raise ValueError("Replaced a minimum-price item unnecessarily")
    retained, _, locks = post("Unlock #1", "解锁第一件")
    if retained != tight or locks:
        raise ValueError("Unlock changed the list")
    post("Start over", "重新开始", expected=None)
    return {"case": key, "trace": rows, "proposed_unlock": proposal}


def replay(root, *, verify, replicas=False):
    path = root / "bundle-replay.jsonl"
    inputs = root / "bundles.jsonl"
    orders = load_rows(inputs)[0]["orders"]
    catalog = {str(p["id"]): p for p in json.loads(CATALOG.read_text())}
    check_orders(orders, catalog)

    def cached(*, query, constraints, top_k, **kwargs):
        (article,) = constraints.subcategories
        if query != article.replace("_", " ") or not constraints.in_stock:
            raise ValueError("Unexpected category lookup")
        return [catalog[pid] for pid in orders[article][:top_k]]

    meta = {
        "catalog": hashlib.sha256(CATALOG.read_bytes()).hexdigest(),
        "orders": hashlib.sha256(json.dumps(orders, sort_keys=True).encode()).hexdigest(),
    }
    with ExitStack() as stack:
        if replicas:
            from .service import local_api

            clients = [stack.enter_context(local_api(ranker="ltr-guarded", shared=True)) for _ in range(2)]
        else:
            clients = [stack.enter_context(agent_client("ltr-guarded", clarification_policy="entropy"))]
            stack.enter_context(patch.object(get_settings(), "personalization_policy", "profile"))
            if verify:
                stack.enter_context(patch.object(agent, "retrieve_products", cached))
        traces = [
            scenario(clients, catalog, orders, i, zh) for i in range(len(LISTS)) for zh in (False, True)
        ]
    if verify or replicas:
        if load_rows(path) != [meta, *traces]:
            raise ValueError("Bundle API replay differs from the recorded responses")
    else:
        dump_rows(path, [meta, *traces])
    n = len(traces)
    total = sum(len(row["trace"]) for row in traces)
    proposed = sum(row["proposed_unlock"] is not None for row in traces)
    summary = f"""# Multi-turn bundle edits · HTTP replay

{n}/{n} scripted dialogues passed. {len(LISTS)} lists in English and Chinese, {total} FastAPI requests, guarded LambdaMART. Each dialogue starts with enough simulated budget for any in-stock choice.

| Check | Passed |
|---|---:|
| All requested types, correct stock, total, cap and remaining amount | {n}/{n} |
| Lock item 1 and replace only item 2 | {n}/{n} |
| Ignore a stale unlock without advancing the turn | {n}/{n} |
| Reduce the budget to one dollar below the independent minimum | {n}/{n} |
| Suggest unlocking only if doing so would resolve the shortfall | {n}/{n} |
| Keep constraints on an ambiguous reply and undo the failed change | {n}/{n} |
| Meet the exact minimum and retain every already-cheapest selection | {n}/{n} |
| Unlock without changing the list, then start over | {n}/{n} |

After the replacement, the independent minimum is the locked price plus each remaining type's lowest available price, excluding the replaced product. Replacing the locked price with the cheapest available price would solve {proposed}/{n} shortfalls. The agent suggested those unlocks and applied none of them. Subsequent edits reuse the same ranked category IDs. Preference scores and hard constraints are reevaluated locally.

These controlled tests measure state transitions and constraint handling. The [solver experiment](bundles.md) compares ranking and repair strategies. [Trace rows](bundle-replay.jsonl) retain turn, tools, visible IDs, locks, status, budget, total and minimum. Verification supplies saved category orders to the same HTTP handlers and runs the dialogue checks again.
"""
    publish(path.with_suffix(".md"), summary, verify=verify or replicas)
    if replicas:
        print(f"Two API processes sharing Redis reproduced {n} dialogues / {total} requests.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dir", type=Path, required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--replicas", action="store_true")
    args = cli.parse_args()
    replay(args.dir, verify=args.verify, replicas=args.replicas)
