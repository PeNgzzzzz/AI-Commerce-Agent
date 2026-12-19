"""Customer-facing text comes from the same catalog rows as the cards."""

from __future__ import annotations

from .dialogue import Conversation
from .shopping_language import Request, display_term

_QUESTIONS = {
    "topic": (
        "I can't link that search to a saved filter. Which product and filters should I use?",
        "我没能确认要沿用哪次搜索的条件。请告诉我想找的品类和要保留的条件。",
    ),
    "bundle": ("Which budget or item should I change?", "要调整预算还是商品条件？"),
    "photo": ("Please upload the photo you want to use.", "请先上传要参考的原图。"),
    "product": (
        "What are you shopping for? Try backpacks or running shoes.",
        "想找什么商品？比如双肩包或跑鞋。",
    ),
    "budget": (
        "What price range in USD should I use? Please use at most two decimal places.",
        "请确认美元价格范围，金额最多保留两位小数。",
    ),
    "color": ("Which color should I keep?", "想保留哪种颜色？"),
    "brand": ("Which brand should I keep?", "想保留哪个品牌？"),
    "reject": ("Which item should I hide?", "想隐藏哪一款？"),
    "priority": (
        "Should I pick the lowest price or the highest rating?",
        "想优先选价格最低的，还是评分最高的？",
    ),
    "compare": ("Which two or three different items should I compare?", "想比较哪两款或三款不同的商品？"),
    "details": ("Which item should I look up?", "想了解哪一款？"),
    "similar": ("Which item should I use as the visual reference?", "想找哪一款的相似商品？"),
    "cheaper": ("Which item's price should I use as the limit?", "想找比哪一款更便宜的商品？"),
}
_RELAX = {
    "budget": ("remove the price limits", "取消价格限制"),
    "color": ("try any color", "取消颜色限制"),
    "brand": ("try any brand", "取消品牌限制"),
    "stock": ("include other stock statuses", "包括其他库存状态"),
}


def question(request: Request, state: Conversation, field: str) -> str:
    if field == "preference":
        from .memory import describe_pair

        return describe_pair(request)
    if field == "category":
        options = ", ".join(
            f"#{i} {name.replace('_', ' ')}" for i, name in enumerate(state.search.options, 1)
        )
        prompt = request.say(
            "Which product type should I look for? I'll keep the other filters.",
            "想找哪种商品？我会保留其他筛选条件。",
        )
        if options:
            prompt += request.say(
                f" Choose {options}, or type another type.", f" 可选 {options}，也可以输入其他品类。"
            )
        return prompt
    if field.startswith("relax_"):
        return no_results(request, field.removeprefix("relax_"))
    question = request.say(*_QUESTIONS[field])
    if field == "priority" and state.compared:
        group = ", ".join(f"#{pos}" for pos in state.compared)
        return request.say(
            f"Among {group}, should I prioritize price or rating?",
            f"在 {group} 中选，你更看重价格还是评分？",
        )
    if field == "compare" and state.pending_choice and len(state.visible) > 1:
        question = request.say("Which items should I choose between?", "希望我从哪几款中选？")
    if field in {"details", "compare", "cheaper", "similar", "reject"}:
        n = len(state.visible)
        if not n:
            return request.say(
                "I need a list of matches first. What should I find?", "当前没有可选商品，想先找什么？"
            )
        if n == 1 and field == "compare":
            return request.say(
                "Only one item matches. Which filter should I change?", "只有一款符合条件，要调整哪个条件？"
            )
        question += request.say(f" Choose from #1 to #{n}.", f" 可以选择第 1 到第 {n} 款。")
    return question


def no_results(request: Request, slot: str | None) -> str:
    if slot:
        en, zh = _RELAX[slot]
        return request.say(
            f"No items match all the filters. Should I {en} and keep the rest?",
            f"暂时没有同时满足这些条件的商品。要{zh}，保留其他条件吗？",
        )
    return request.say(
        "No matches found. What would you like to change?", "暂时没有匹配的商品，想调整什么条件？"
    )


def specifications(request: Request, product: dict, *, include_price: bool) -> str:
    stock = {
        "in_stock": ("It’s in stock.", "目前有货。"),
        "low_stock": ("Stock is low.", "库存较少。"),
        "preorder": ("It’s available for preorder.", "目前可以预订。"),
    }.get(product.get("inventory_status"), ("Stock is unknown.", "库存未知。"))
    amount = f"${product['price']:.2f}"
    price = request.say(f"It costs {amount}. ", f"售价 {amount}。") if include_price else ""
    material = product.get("material")
    detail = request.say(f" The listed material is {material}.", f"材质为 {material}。") if material else ""
    return price + request.say(*stock) + detail


def describe(request: Request, position: int, product: dict) -> str:
    label = f"#{position} {product['name']}"
    return label + request.say(". ", "。") + specifications(request, product, include_price=True)


def compare(request: Request, positions: list[int], products: list[dict]) -> str:
    prices = [p["price"] for p in products]
    low, high = min(prices), max(prices)
    if high == low:
        return request.say(
            f"These options all cost ${low:.2f}. You can compare ratings and stock below.",
            f"这几款都是 ${low:.2f}，可以继续比较评分和库存。",
        )
    if len(products) == 2:
        cheaper, other = positions[prices.index(low)], positions[prices.index(high)]
        return request.say(
            f"#{cheaper} costs ${low:.2f}, which saves you ${high - low:.2f} compared with #{other}.",
            f"第 {cheaper} 款售价 ${low:.2f}，比第 {other} 款便宜 ${high - low:.2f}。",
        )
    winners = " and ".join(f"#{i}" for i, value in zip(positions, prices, strict=True) if value == low)
    return request.say(
        f"The lowest price is ${low:.2f} for {winners}. The highest is ${high:.2f}.",
        f"{winners} 价格最低，为 ${low:.2f}，比最贵的一款便宜 ${high - low:.2f}。",
    )


def choice(request: Request, ranked: list[tuple[int, dict]], priority: str, positions) -> str:
    winner, product = ranked[0]
    group = ", ".join(f"#{i}" for i in positions)
    label = f"#{winner} {product['name']}"
    if len(ranked) == 1:
        return request.say(f"{label} is the only match.", f"目前只有 {label} 符合条件。")
    other, runner_up = ranked[1]
    gap = abs(product[priority] - runner_up[priority])
    if gap == 0:
        value = f"${product['price']:.2f}" if priority == "price" else f"{product['rating']:.1f}/5"
        ties = ", ".join(f"#{i}" for i, p in ranked if p[priority] == product[priority])
        return request.say(
            f"Among {group}, {ties} tie at {value}. I'd pick {label}, the first of the tied options in your list.",
            f"在 {group} 中，{ties} 并列第一（{value}）。按你列出的顺序，我选 {label}。",
        )
    if len(ranked) == 2:
        if priority == "price":
            return request.say(
                f"I’d choose {label} at ${product['price']:.2f}. You save ${gap:.2f} compared with #{other}.",
                f"我推荐 {label}，售价 ${product['price']:.2f}，比 #{other} 便宜 ${gap:.2f}。",
            )
        return request.say(
            f"I’d choose {label}. It scores {product['rating']:.1f}/5, {gap:.1f} points above #{other}.",
            f"我推荐 {label}，评分为 {product['rating']:.1f}/5，比 #{other} 高 {gap:.1f} 分。",
        )
    if priority == "price":
        return request.say(
            f"Among {group}, I'd pick {label} at ${product['price']:.2f}. It costs ${gap:.2f} less than #{other}, the next lowest.",
            f"在 {group} 中，{label} 价格最低，为 ${product['price']:.2f}，比排在第二的 #{other} 省 ${gap:.2f}。",
        )
    return request.say(
        f"Among {group}, I'd pick {label}. Its rating is {product['rating']:.1f}/5, {gap:.1f} above #{other}.",
        f"在 {group} 中，{label} 评分最高，为 {product['rating']:.1f}/5，比 #{other} 高 {gap:.1f} 分。",
    )


def matches(request: Request, products: list[dict]) -> str:
    first = products[0]["name"]
    if len(products) == 1:
        return request.say(f"I found one match, {first}.", f"找到一款匹配商品，{first}。")
    low = min(products, key=lambda product: product["price"])
    return request.say(
        f"Of these {len(products)} options, {low['name']} has the lowest listed price at ${low['price']:.2f}.",
        f"这 {len(products)} 款中，{low['name']} 的价格最低，为 ${low['price']:.2f}。",
    )


def suggestions(request: Request, state: Conversation, kind: str) -> list[str]:
    if state.bundle:
        return []
    if state.pending == "preference":
        return [
            *(request.say(f"Prefer #{i}", f"我喜欢第{i}个") for i in state.pair),
            request.say("No preference", "没偏好"),
        ]
    if state.pending == "category":
        return [
            *(s.replace("_", " ").capitalize() for s in state.search.options),
            request.say("Show results anyway", "先看结果"),
        ]
    if state.pending == "priority":
        return [request.say("Lowest price", "价格优先"), request.say("Highest rating", "评分优先")]
    if state.pending == "topic":
        # An unavailable source is not permission to compare or modify the
        # unrelated page that remains visible. Offer explicit returns only.
        return [
            request.say(
                f"Reopen the {topic.article.replace('_', ' ')} search",
                f"回到之前的{display_term(topic.article)}搜索",
            )
            for topic in state.topics[:2]
        ]
    if (state.pending or "").startswith("relax_"):
        return [request.say("Yes", "可以"), request.say("No", "不用")]
    if not state.search or state.pending == "product":
        return [request.say("Backpacks", "双肩包"), request.say("Running shoes", "跑鞋")]
    if not state.visible:
        edits = []
        if state.filters.max_price is not None or state.filters.min_price is not None:
            edits.append(request.say("Remove budget", "取消预算"))
        if state.filters.colors or state.filters.excluded_colors:
            edits.append(request.say("Any color", "颜色不限"))
        return [*edits, request.say("Start over", "重新开始")]
    options = []
    if state.search.image_embedding is not None and not state.pending:
        options.append(request.say("Wrong category", "品类不对"))
    if kind == "comparison":
        options.append(request.say("Help me choose", "帮我选"))
    if len(state.visible) >= 2 and kind != "comparison":
        options.append(request.say("Compare the first two", "对比前两款"))
    ref = state.focus or 1
    if state.focus is None:
        options.append(request.say("Details for #1", "第一款详情"))
    options.append(request.say(f"Cheaper than #{ref}", f"比第{ref}款便宜"))
    if state.has_more:
        options.append(request.say("Show more", "换一批"))
    return options
