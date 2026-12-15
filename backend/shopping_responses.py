"""Customer-facing text comes from the same catalog rows as the cards."""

from __future__ import annotations

from .dialogue import Conversation
from .shopping_language import Request

_QUESTIONS = {
    "bundle": ("Which budget or item should I change?", "要调整预算还是商品条件？"),
    "photo": ("Please upload the photo you want to use.", "请先上传要参考的原图。"),
    "product": (
        "What are you shopping for? Try backpacks or running shoes.",
        "想找什么商品？比如双肩包或跑鞋。",
    ),
    "budget": (
        "What price range should I use? The current limits conflict.",
        "价格条件有冲突，想要什么价位？",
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


def describe(request: Request, position: int, product: dict) -> str:
    label = f"#{position} {product['name']}"
    price = f"${product['price']:.2f}"
    stock = product.get("inventory_status", "unknown").replace("_", " ")
    material = product.get("material") or "—"
    return request.say(
        f"{label} costs {price}. Catalog availability is {stock}. Material is {material}.",
        f"{label} 售价 {price}，库存状态为 {stock}，材质为 {material}。",
    )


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


def choice(request: Request, winner: int, product: dict, priority: str, positions) -> str:
    group = ", ".join(f"#{i}" for i in positions)
    label = f"#{winner} {product['name']}"
    if priority == "price":
        return request.say(
            f"Among {group}, I'd pick {label} at ${product['price']:.2f}, the lowest price.",
            f"在 {group} 中，推荐 {label}，价格最低，为 ${product['price']:.2f}。",
        )
    return request.say(
        f"Among {group}, I'd pick {label}. Its catalog rating of {product['rating']:.1f}/5 is the highest.",
        f"在 {group} 中，推荐 {label}，评分最高，为 {product['rating']:.1f}/5。",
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
