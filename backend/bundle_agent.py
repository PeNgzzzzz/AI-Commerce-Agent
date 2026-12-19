"""Local shopping-list tools. Only the request thread mutates the conversation."""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from dataclasses import replace
from math import sqrt

from . import memory, taste
from .bundle import Bundle, Offer, Plan, Selection, cents, make_offer, solve, total
from .bundle_language import Ambiguous, parse
from .config import get_settings
from .constraints import Constraints
from .dialogue import Conversation

# Shared across requests, not a pool per shopper. Workers only retrieve immutable catalog rows.
_workers = ThreadPoolExecutor(max_workers=4, thread_name_prefix="bundle")
settings = get_settings()


def rank_article(article, retrieve, catalog):
    constraints = Constraints(subcategories=frozenset({article}), in_stock=True)
    params = {} if settings.clip_text_enabled else {"strategy": "bm25-rules"}
    products = retrieve(
        query=article.replace("_", " "),
        constraints=constraints,
        top_k=settings.rerank_candidate_pool_size,
        **params,
    )
    # A ranker's truncated list cannot establish that a budget is impossible.
    # Append any remaining in-stock SKUs deterministically, including the cheapest.
    order = dict.fromkeys(str(p["id"]) for p in products if constraints.matches(p))
    for pid, p in catalog.items():
        if constraints.matches(p):
            order[pid] = None
    return tuple(order)


def search_candidates(plan, retrieve, catalog):
    jobs = {
        s.article: _workers.submit(copy_context().run, rank_article, s.article, retrieve, catalog)
        for s in plan.slots
        if not s.order
    }
    slots = tuple(s if s.order else replace(s, order=jobs[s.article].result()) for s in plan.slots)
    return replace(plan, slots=slots), len(jobs)


def offers(plan: Plan, catalog, profile=None):
    """Apply the same eligibility, rank and profile transforms for live and replayed lists."""
    pools = []
    profile = profile or {}
    policy = settings.personalization_policy
    now = profile.get("_now", time.time())
    dislikes = {
        str(p["id"])
        for e, p in taste.opinions(profile, catalog, now)
        if e["kind"] == "dislike" and now - e["at"] <= 14 * 86400
    }
    for slot in plan.slots:
        products = [catalog[pid] for pid in slot.order if plan.accepts(slot, catalog[pid])]
        ordered = (
            taste.rerank(
                products, profile, catalog, policy=policy, mode="text", use_clip=settings.clip_text_enabled
            )
            if profile
            else products
        )
        ranks = {str(p["id"]): i for i, p in enumerate(products, 1)}
        saved = taste.preference(profile, slot.article)
        pool = []
        for i, p in enumerate(ordered, 1):
            pid = str(p["id"])
            rank = ranks[pid]
            # Compare within-category ranks. Raw tree scores from separate queries
            # have no common scale. Saved choices and explicit rejections carry more weight.
            personal = round(100 / sqrt(i)) - round(100 / sqrt(rank))
            personal += 120 * len(taste.explicit_matches(p, saved))
            personal -= 300 * (pid in dislikes)
            pool.append(make_offer(p, rank, plan, personal=personal))
        pools.append(sorted(pool, key=lambda o: ranks[o.pid]))
    return pools


def unlock_option(plan, catalog):
    """Find the smallest set of locks blocking a valid plan, without applying the edit."""
    locks = tuple(s.locked for s in plan.slots)
    if not any(locks) or plan.budget is None:
        return None
    # Zero utility breaks ties between equally small repairs by total price.
    trial = replace(plan, slots=tuple(replace(s, locked=None) for s in plan.slots))
    pools = [[Offer(catalog[pid], cents(catalog[pid]["price"]), 0) for pid in s.order] for s in trial.slots]
    result = solve(trial, pools, keep=locks, coordinated=False)
    if not result:
        return None
    positions = [
        i for i, (lock, o) in enumerate(zip(locks, result, strict=True), 1) if lock and lock != o.pid
    ]
    return {"positions": positions, "minimum": sum(o.price for o in result) / 100} if positions else None


def public(bundle, catalog):
    selection = bundle.current
    plan = selection.plan
    have = [catalog[pid] for pid in selection.ids]
    low = [catalog[pid] for pid in selection.cheapest]
    minimum = total(low) if low else None
    cost = total(have) if have else None
    if have:
        status = "ready"
    elif bundle.missing:
        status = "unavailable"
    elif not low:
        status = "incompatible"
    elif plan.budget is None:
        status = "needs_budget"
    else:
        status = "over_budget"
    return {
        "status": status,
        "budget": None if plan.budget is None else plan.budget / 100,
        "strict": plan.strict,
        "total": cost / 100 if have else None,
        "remaining": (plan.limit - cost) / 100 if have else None,
        "minimum": minimum / 100 if low else None,
        "shortfall": (minimum - plan.limit) / 100 if status == "over_budget" else None,
        "can_undo": bundle.previous is not None,
        "unlock_option": None if have else unlock_option(plan, catalog),
        "changed": list(bundle.changed),
        "same_color": plan.same_color,
        "same_brand": plan.same_brand,
        "different_colors": plan.different_colors,
        "different_brands": plan.different_brands,
        **{
            k: sorted(getattr(plan, k))
            for k in (
                "prefer_colors",
                "prefer_brands",
                "prefer_matching",
                "prefer_distinct",
                "excluded_brands",
                "excluded_colors",
            )
        },
        "slots": [
            {
                "position": i,
                "article": slot.article,
                "locked": bool(slot.locked),
                "missing": i in bundle.missing,
                "colors": sorted(slot.filters.colors),
                "brands": sorted(slot.filters.brands),
                "max_price": slot.filters.max_price,
                "max_inclusive": slot.filters.max_inclusive,
            }
            for i, slot in enumerate(plan.slots, 1)
        ],
        "cheapest": [{k: p[k] for k in ("id", "name", "price", "image_path")} for p in low]
        if have and selection.cheapest != selection.ids
        else [],
    }


def describe(req, info, action):
    say = req.say
    status, low = info["status"], info["minimum"]
    alternative = ""
    if info["unlock_option"]:
        labels = " and ".join(f"#{i}" for i in info["unlock_option"]["positions"])
        floor = info["unlock_option"]["minimum"]
        alternative = say(
            f" To keep the budget, send “Unlock {labels}”. The new minimum would be ${floor:.2f}.",
            f" 若保留预算，可发送“解锁 {labels.replace(' and ', '和')}”，最低可降到 {floor:.2f} 美元。",
        )
    if status == "needs_budget":
        return say(
            f"The least expensive set costs ${low:.2f}. What's your total budget?",
            f"这套商品最低 {low:.2f} 美元。你的总预算是多少？",
        )
    if status == "over_budget":
        gap = info["shortfall"]
        return say(
            f"The minimum is ${low:.2f}, ${gap:.2f} above the allowed spend.",
            f"满足当前条件最低需要 {low:.2f} 美元，比允许的金额多 {gap:.2f} 美元。",
        ) + (alternative or say(" Change the budget or an item?", "要调整预算还是商品条件？"))
    if status == "unavailable":
        labels = ", ".join(
            f"#{s['position']} {s['article'].replace('_', ' ')}" for s in info["slots"] if s["missing"]
        )
        return say(
            f"No eligible in-stock choice for {labels}.",
            f"{labels} 暂无符合条件的现货。",
        ) + (alternative or say(" Try changing a filter.", "可以调整商品条件。"))
    if status == "incompatible":
        return (
            say(
                "Each slot has stock, but the items cannot meet the shared conditions together.",
                "各品类均有现货，但无法同时满足商品间的搭配条件。",
            )
            + alternative
        )
    cost, margin = info["total"], info["remaining"]
    text = say(
        f"All {len(info['slots'])} items are in stock. Total ${cost:.2f}, with ${margin:.2f} left.",
        f"共 {len(info['slots'])} 件，均有现货。合计 {cost:.2f} 美元，预算还剩 {margin:.2f} 美元。",
    )
    if action == "explain_tradeoff":
        if cost > low:
            text += say(
                f" The least expensive set saves ${cost - low:.2f}. I considered product rank, preferences and coordination.",
                f"最低价组合可少花 {cost - low:.2f} 美元。推荐时综合考虑了单品排名、偏好和搭配。",
            )
        else:
            text += say(" This set also achieves the lowest possible price.", "这是满足条件的最低价组合。")
    if info["changed"]:
        labels = ", ".join(f"#{i}" for i in info["changed"])
        text += say(f" Changed {labels}.", f" 已更换 {labels}。")
    return text


def handle(turn, retrieve, catalog):
    """Return None for single-item shopping. All edits use the acknowledged, server-owned list."""
    req, state = turn.request, turn.state
    current = state.bundle
    try:
        edit = parse(req, current, turn.vocabulary, catalog)
    except Ambiguous as exc:
        if not turn.proposal:
            turn.planner = "local"
        turn.steps.append({"name": "ask_clarification", "status": "needs_input", "field": "bundle"})
        return turn.reply("bundle-clarification", str(exc), state.visible if current else ())
    if edit is None:
        return None

    if not turn.proposal:
        turn.planner = "local"
    prior = None if edit.fresh else current.previous or current.current
    previous_ids = dict(zip((s.article for s in prior.plan.slots), prior.ids)) if prior else {}
    ids = tuple(previous_ids.get(slot.article) for slot in edit.plan.slots) if previous_ids else ()
    if edit.action == "explain_tradeoff":
        turn.steps.append({"name": "explain_tradeoff", "status": "ok"})
        return turn.reply("bundle", describe(req, public(current, catalog), edit.action), state.visible)
    for tool in (*edit.preceding, edit.action):
        if tool != "optimize_bundle":
            turn.steps.append({"name": tool, "status": "ok"})
    plan, searched = search_candidates(edit.plan, retrieve, catalog)
    if searched:
        turn.steps.append({"name": "search_candidates", "status": "ok", "count": searched})
    active = memory.status(state, turn.profile) in {"device", "session"}
    profile = memory.ranking_profile(state, turn.profile) if active else None
    pools = offers(plan, catalog, profile)
    missing = tuple(i for i, pool in enumerate(pools, 1) if not pool)
    minimum = solve(plan, pools, cheapest=True)
    selected = ()
    if minimum and plan.limit is not None and sum(o.price for o in minimum) <= plan.limit:
        keep = tuple(None if j in edit.touched else pid for j, pid in enumerate(ids))
        selected = minimum if edit.action == "choose_cheapest" else solve(plan, pools, keep=keep)
        if not selected or not plan.valid([o.product for o in selected]):
            raise ValueError("Solver did not return a complete feasible bundle")

    chosen = tuple(o.pid for o in selected)
    changed = tuple(
        i
        for i, (a, b) in enumerate(zip(ids, chosen), 1)
        if a != b and (a or (prior and len(prior.ids) == len(chosen)))
    )
    selection = Selection(plan, chosen, tuple(o.pid for o in minimum))
    bundle = Bundle(selection, prior if ids and not chosen else None, changed, missing)
    turn.steps.append(
        {"name": "optimize_bundle", "status": "ok" if chosen else "needs_input", "count": len(chosen)}
    )
    if not chosen:
        turn.steps.append({"name": "explain_tradeoff", "status": "needs_input"})
    if edit.fresh:
        state = Conversation(turn=state.turn, gift=state.gift, episode=state.episode)
    turn.state = replace(
        state,
        bundle=bundle,
        visible=tuple(o.product for o in selected),
        search=None,
        focus=None,
        compared=(),
        winner=None,
        last_priority=None,
        continuation=None,
        pair=(),
        pending=None if chosen else "bundle",
        seen=frozenset(),
        has_more=False,
    )
    answer = describe(req, public(bundle, catalog), edit.action)
    return turn.reply("bundle" if chosen else "bundle-clarification", answer, turn.state.visible)
