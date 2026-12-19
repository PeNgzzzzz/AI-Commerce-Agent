"""Contrast a request's page or saved search with the actions to take there.

Within a group we reuse the names, amounts and product positions. An
independent label for the location keeps the product operation meaningful
across a change of page. No message or label is drawn from an evaluation.
"""

from dataclasses import dataclass
from random import Random

from backend.qwen_policy import prompt
from backend.review import OPERATIONS, PLACES

from .context_examples import combine, fill
from .intent_examples import articles
from .transition_examples import MODES


@dataclass(frozen=True)
class Example:
    state: str
    message: str
    place: str
    operation: str


PAGES = (
    (("", ""), ("Turn the page and ", "翻一页再")),
    (("On this page ", "就在这一页，"), ("On the next page ", "去下一页，")),
    (("Among these {x}, ", "眼前这组{x}，"), ("Bring up another group of {x}, then ", "再出一批{x}，接着")),
    (
        ("On page two where we are, ", "已经翻到第二页了，"),
        ("Can we go to page two and ", "能不能翻到第二页，顺便"),
    ),
    (("For the {x} you just loaded, ", "在刚翻出来的{x}里，"), ("Load more {x} and ", "往下翻些{x}再")),
    (("Staying on the current list, ", "先不往后翻，"), ("Go forward one page to ", "往后挪一页，帮我")),
    (
        ("Of the {x} on screen, ", "现在屏幕上的{x}，"),
        ("Get the next three {x} and ", "给我接下来三款{x}，然后"),
    ),
    (("Before we move on, ", "翻页之前，"), ("After you move to the next group, ", "到下一组之后，")),
    (
        ("I like this selection. ", "这批挺好的，"),
        ("None of these. Could you page ahead and ", "这页先跳过，翻过去再"),
    ),
    (
        ("Given the revised budget, ", "用新预算搜到的这些，"),
        ("With the revised limit, show one more batch and ", "按调好的预算再来一页，接着"),
    ),
)

PAIRS = (
    ("{a} and {b}", "{a}跟{b}"),
    ("{a} versus {b}", "{a}和{b}"),
    ("the two at the end", "靠后的两件"),
    ("the outside two", "最两边那两个"),
    ("the first two pairs", "开头两双"),
    ("the second option and its left neighbor", "第二个和它左边那件"),
    ("the first and the one beside it", "排头的和旁边那一款"),
    ("the last and the item just before it", "最后那个跟前一个"),
    ("the two at the top", "顶部两款"),
    ("the pair in the middle and the one at the bottom", "中间那双和最末那双"),
)
COMPARE = (
    ("compare {group}", "对比{group}"),
    ("tell me how {group} compare", "给我比比{group}"),
    ("show the differences between {group}", "{group}有哪些区别"),
    ("put {group} side by side", "把{group}放一起比较"),
    ("give me a comparison of {group}", "给{group}做个比较"),
    ("contrast {a} with {b}", "先列{a}再列{b}做对照"),
    ("compare the two options, {a} followed by {b}", "按{a}、{b}这个顺序比较"),
)
DETAILS = (
    ("let me read the full listing for {a}", "说一下{a}的具体情况"),
    ("open {a} in more detail", "我想把{a}点开来仔细看看"),
    ("tell me about {a}", "介绍一下{a}"),
    ("what are the details of the one between the other two?", "两边中间的那个有什么详情？"),
    ("let me have a closer look at {a}", "把{a}的资料展开"),
    ("I would like to check the description of {a}", "我想查{a}的商品介绍"),
    ("can I read up on {a} as well?", "再给我看看{a}的具体信息"),
)

CHOOSE = {
    "price": (
        (
            ("which of {group} would cost me less?", "{group}哪个省钱？"),
            ("tell me which is cheaper", "指出哪个便宜"),
        ),
        (
            ("give me the cheaper one out of {group}", "{group}里挑价钱更低的"),
            ("pick by the lower price", "按低价选一个"),
        ),
        (
            ("between {a} and {b}, how do I spend less?", "{a}和{b}挑哪个能少花点？"),
            ("pick the more affordable one", "把价格低的那款选出来"),
        ),
        (
            ("looking at {group}, pick one by price", "在{group}里面按价格挑一件"),
            ("which would save me money?", "再选出省钱那件"),
        ),
        (
            ("choose the less expensive of {group}", "{group}按便宜的来选"),
            ("select the less expensive item", "从中选出便宜点的那个"),
        ),
        (
            ("in a comparison of {group}, which has the lower price?", "{group}相比，谁的价格更低？"),
            ("go with the lower cost", "再告诉我选哪个花钱少"),
        ),
    ),
    "rating": (
        (
            ("which is rated higher out of {group}?", "{group}哪个评价分更高？"),
            ("then pick by rating", "按评分选一个"),
        ),
        (
            ("choose the higher rated one between {a} and {b}", "按打分在{a}和{b}之间选高的"),
            ("tell me which one rates better", "再选评分更好的"),
        ),
        (
            ("for {group}, decide on star ratings", "{group}根据评分挑一下"),
            ("choose the higher rated one", "挑评价得分更高的那件"),
        ),
        (
            ("would {a} or {b} win on rating?", "如果按评分，{a}还是{b}好点？"),
            ("choose based on their ratings", "从里面按评价分挑一个"),
        ),
        (
            ("of {group}, pick the one with the better rating", "{group}按评分选优"),
            ("tell me which one wins on stars", "告诉我哪个评分占优"),
        ),
        (
            ("when you compare ratings on {group}, who's ahead?", "{group}评分相比哪个更好？"),
            ("also pick the winner on ratings", "最后推荐评分高的那个"),
        ),
    ),
}


def coordinates(rng, name):
    first, last = rng.sample(range(1, 4), 2)

    def at(i):
        return rng.choice(
            (
                (f"option {i}", f"第{i}个"),
                (f"#{i}", f"{i}号"),
                (f"the {('first', 'second', 'third')[i - 1]} one", f"第{'一二三'[i - 1]}款"),
                (f"number {i}", f"排第{i}的"),
            )
        )

    values = {"a": at(first), "b": at(last), "x": name}
    values["group"] = fill(rng.choice(PAIRS), **values)
    return values


def programs(rng, values):
    comparison = fill(rng.choice(COMPARE), **values)
    yield "details", fill(rng.choice(DETAILS), **values)
    yield "compare", comparison
    for goal, forms in CHOOSE.items():
        question, tail = rng.choice(forms)
        yield goal, fill(question, **values)
        join = rng.choice(((" and ", "，"), (". Then ", "，然后"), (", then ", "，接着")))
        yield "compare_" + goal, combine(comparison, join, tail)


SEARCHES = {
    "restore": (
        ("Could I get back to {x} exactly as I had them?", "之前的{x}那套要求原封不动地再用一遍"),
        ("Please give me my old {x} search with all settings", "我想把当时{x}那项连着所有条件找回来"),
        ("For {x}, reopen the full list after the last change", "换回{x}，要最后修改过的那套筛选"),
        (
            "Repeat my {x} search with the revised budget still in place",
            "{x}按调完价格上限以后的所有要求再搜搜",
        ),
        ("Try {x} again as they were when we cut my allowance", "再去查一遍{x}，沿用降价以后那整套要求"),
        (
            "Remember the {x} budget I changed? Get the whole search back",
            "我之前调整过{x}的金额，照那次所有条件找",
        ),
        (
            "Restore the {x} query with its most recent price and availability settings",
            "回到{x}，用最后确定的预算和其他原要求",
        ),
        (
            "Switch back to {x}, same conditions including my last price correction",
            "接着找{x}，条件按最后一次更新的来",
        ),
        (
            "Recreate the {x} results from when I last adjusted the limit",
            "再挑一次{x}，恢复改过预算的整套条件",
        ),
    ),
    "revise": (
        ("Back to {x}, same stock setting but {limit} this time", "还是要{x}，库存保持不变，这次{limit}"),
        ("Revisit {x} and adjust only the price to {limit}", "重搜{x}，就把价格改到{limit}"),
        (
            "On my earlier {x} list keep the availability filter and make it {limit}",
            "继续挑原来那次{x}，保留现货筛选，金额换成{limit}",
        ),
        (
            "Can we repeat the {x} search with the new limit of {limit}?",
            "把{x}那项调出来，预算现在换成{limit}",
        ),
        (
            "Please look at {x} again. I still need stock and want {limit}",
            "回过头来搜{x}，库存要求还在，单价改为{limit}",
        ),
        (
            "Run the old {x} search again, except they must be {limit} now",
            "再开{x}那次搜索，其余条件照旧，只改成{limit}",
        ),
        (
            "Lower my ceiling on {x} to {limit} without touching the other filters",
            "再查一下{x}，降为{limit}，别的都别动",
        ),
        (
            "Open up my {x} search again and change the maximum to {limit}. Keep the rest",
            "再回到{x}，这一次{limit}，别的还是和以前一样",
        ),
    ),
    "saved_price": (
        (
            "Try {x} again with just their old price limit, no need for stock",
            "按{x}上回的金额重新找{x}，不限制库存",
        ),
        ("Find {x} again on their own budget alone", "把之前{x}的预算单独拿来再查{x}"),
        (
            "New selection of {x} retaining only the price I asked for last time",
            "再看看{x}，只保留这类商品自己的预算",
        ),
        (
            "Return to {x} at the same limit as before, ignoring their availability",
            "{x}再搜搜，价位照它原先的，先去掉库存要求",
        ),
        (
            "Show {x} on their previous budget but drop the in-stock restriction",
            "再挑{x}，原预算还要，不过现货这一条撤掉",
        ),
        (
            "Use just my last {x} budget for another search for them",
            "继续查{x}，原来多少钱还是多少钱，别的全不要",
        ),
    ),
    "active_price": (
        (
            "Use only the spending limit on this page for a search for {x}",
            "按当前这页的预算另外找{x}，只带价格",
        ),
        ("Find me {x} at the price limit I'm using right now", "用正在看的这个价格上限去找{x}"),
        (
            "Search for {x} with only this list's budget, regardless of stock",
            "再查{x}，只借手上这页的金额限制，不用现货",
        ),
        ("Put this same ceiling on {x}, and no other filter", "搜一遍{x}，直接用现在的限额就行"),
        ("Transfer only today's active price ceiling to {x}", "今天正看的这页只转预算过去，找{x}"),
    ),
    "fresh": (
        ("A separate item on my list is {x}, {limit}", "我打算另找{x}，{limit}"),
        ("For a different errand, find {x} in stock {limit}", "再分开帮忙挑{x}，有货，{limit}"),
        ("First on the shopping list are {x}. Show me options {limit}", "清单第一项是{x}，单独按{limit}查"),
        ("The last item I need is {x}, {limit}", "我的最后一项是{x}，想看{limit}的"),
        ("Could we start a fresh search for {x} available now {limit}?", "重新开始搜{x}，{limit}的现货"),
        (
            "This is for another order. Get me {x} {limit}, in stock only",
            "下一单还需要{x}，{limit}并且有库存",
        ),
        ("We're buying several {x} at {limit} per item", "我想买几款{x}，每款{limit}"),
    ),
}

ADVANCE = (
    ("Do you have a second page of {x} I can see?", "我想接着翻到{x}第二页看看"),
    ("I'm not sure about these {x}. Could we see more?", "这组{x}先不决定，往后翻一页"),
    ("Bring up page two for the {x}", "{x}再给一页我看看"),
    ("Time for another batch of {x} at those settings", "按刚才恢复的条件换一批{x}吧"),
    ("Let's go further down this {x} list, please", "现在这页{x}没有特别中意的，下一组呢"),
    ("I'd like one further page of {x} at this new budget", "这个新预算下还想再看一页{x}"),
    ("None of these {x} look right. Show the next three", "这批{x}没挑中，接下来三款帮我列一下"),
    ("Can I get the next group in the {x} search we just reopened?", "才找回来的{x}清单再翻一页"),
    ("I am curious about the next page of {x}", "翻到{x}后面一页去吧"),
    ("Please keep looking for other {x}. Go on to the next page", "现在这批{x}跳过，我要看下一批"),
    ("Let me browse additional {x} at this price", "还想看这个价位的其他{x}，下一页吧"),
)
OTHER = (
    ("The {x} search I ran two searches back", "要往回数第二次的{x}搜索"),
    ("Search {x} with all the filters from this page", "用手头这页所有条件搜{x}"),
    ("Ignore the previous budget for {x}", "取消之前{x}的预算"),
    ("Take {x} off the current list", "当前列表排除{x}"),
    ("Find {x} in the same color as these", "找和它们同色的{x}"),
    ("Look up {x} matching the brand on this page", "用这页的品牌挑{x}"),
    ("Show me {x} with a higher rating than the first one", "找比第一款评分高的{x}"),
    ("Look for {x} below the price of the second item", "找比第二个便宜的{x}"),
    ("Why did we reject that last group of {x}?", "刚才最后一批{x}为什么没选上？"),
    ("Choose from the {x} we compared before and open the winner", "之前比过的那两款{x}选完再打开详情"),
)


# Per-item requests and joint purchases both mention money. Only the
# former belong to this readout. Broader plans stay with the main policy.
OPENINGS = (
    (
        ("We need several {x}. Each one can cost up to ${n}.", "得配几件{x}，每件至多{n}美元。"),
        ("We need several {x} together for a total of ${n}.", "得配几件{x}，全部加起来不超过{n}美元。"),
    ),
    (
        (
            "Help me pick out {x} for the group at ${n} or less each.",
            "帮我们小组挑几款{x}，单价不超过{n}美元。",
        ),
        ("Help me put together {x} and {y} for ${n} in total.", "配一套{x}和{y}，总价不超过{n}美元。"),
    ),
    (
        (
            "To complete the look, show {x} under ${n} per item.",
            "这身打扮还得搭点{x}，每个预算低于{n}美元。",
        ),
        (
            "Complete the look with {x} and {y} for under ${n} together.",
            "搭配一身，有{x}和{y}，预算共{n}美元。",
        ),
    ),
    (
        (
            "Shop for matching {x}. The price for one must be below ${n}.",
            "要选几样{x}搭配服装，一样不能到{n}美元。",
        ),
        (
            "Shop for matching {x} and {y}. Combined budget ${n}.",
            "想把{x}和{y}凑成同色一套，整套{n}美元以内。",
        ),
    ),
    (
        (
            "I have ${n} per person to spend on {x}. Could you list some?",
            "每人给{n}美元的额度，想挑几款{x}看看。",
        ),
        (
            "I have ${n} for two different items. Pair {x} with {y}.",
            "两件一起可以花{n}美元，给配一套{x}和{y}。",
        ),
    ),
)


def bilingual(state, text, place, operation):
    for line in text:
        yield Example(state, line.strip(), place, operation)


def opening_examples(count):
    rng = Random(270423)
    names = articles()
    for _ in range(count):
        (_, en, zh), (_, second, other) = rng.sample(names, 2)
        amount = str(rng.randint(45, 170))
        for (location, action), phrase in zip(
            (("fresh", "list"), ("other", "other")), rng.choice(OPENINGS), strict=True
        ):
            for text in fill(phrase, x=(en, zh), y=(second, other), n=(amount, amount)):
                yield Example("start", text, location, action)


# The same pair of items can require a choice, a comparison, or both.
# Reuse the exact question for both labels so the additional step is
# learned from its clause rather than from the criterion or punctuation.
LEAD_INS = (
    ("Compare {group} first. ", "把{group}先比一下，"),
    ("How do {group} differ? ", "先给我看{group}差在哪。"),
    ("Lay out {group} side by side for me, then ", "先把{group}并排列出来比一比，再"),
    ("Before picking, show the differences between {group}. ", "{group}先做比较，然后"),
    ("I'd like a comparison of {group} too. ", "先比{group}，"),
    ("Let's see how {group} stack up against each other. ", "能把{group}对比一下吗？还想知道"),
    ("Start by contrasting {group}. ", "麻烦对照下{group}的情况，之后"),
)
QUESTIONS = {
    "price": (
        ("Which will save me more?", "这两个选哪个更省钱？"),
        ("Which is easier on my wallet?", "哪一个能少花些？"),
        ("Go with whichever one costs less.", "选更便宜的就行。"),
        ("Can you pick the lower-priced item?", "便宜的那个帮我挑出来。"),
        ("Which of the two costs less?", "这两款里面哪个便宜？"),
        ("Select the cheaper of those two.", "按价钱低的选。"),
    ),
    "rating": (
        ("Which has a better score?", "哪件打分更高？"),
        ("I want whichever one rated higher.", "谁的评分更好就选谁。"),
        ("Can you pick using the review scores?", "给我留评分高的。"),
        ("Which would you select for its higher rating?", "挑一个评价得分更高的给我。"),
        ("Pick the one with more stars.", "星级好的那款挑出来。"),
        ("Whose rating comes out ahead?", "这两款的评分谁占优？"),
    ),
}
SHOWN_OR_NEXT = (
    (
        ("From the additional {x} you loaded, ", "新一页的{x}里，"),
        ("Bring up the following {x} and ", "帮忙再翻一页{x}，"),
    ),
    (("We just turned the page. ", "刚刚已经翻页了，"), ("Would you turn the page and ", "翻完这页之后再")),
    (
        ("Looking at the new set of {x}, ", "现在新的这页{x}，"),
        ("Get a new set of {x}. ", "下一组{x}拿出来后，"),
    ),
    (
        ("Among the next ones you already put on screen, ", "接下来那批已经出来了，"),
        ("From the batch after this, ", "往下再换一批后，"),
    ),
    (("For this second batch, ", "换到这组之后，"), ("Let's try a second batch, then ", "换到第二组去再")),
    (
        ("Before loading anything else, ", "先不用找别的，"),
        ("Please load three more, then ", "另换三件，随后"),
    ),
    (
        ("On the page we moved to, ", "在刚才翻过来的结果里，"),
        ("Show me the following group and ", "转到后面这组去，"),
    ),
)
ADVANCE_ONLY = (
    ("Could we keep paging through the results we came back to?", "这次重新找到的结果还想再翻页看看。"),
    ("Go a bit further through that search. Let's see more.", "按刚才找回的那套条件继续向后翻吧。"),
    ("What else is on the next page at this new limit?", "预算调整完了，再看新条件下的一批。"),
    ("The first batch didn't stand out. Go on to another group.", "第一批都没选中，跳过去看后面一批吧。"),
    ("How about the three results after these?", "这页后面的三个还能看看吗？"),
)
RETURN_SLOTS = {
    "restore": (
        (
            "Can we revisit the full {x} search after all my edits?",
            "再看当时找的{x}，调过以后的各项要求都照搬。",
        ),
        ("Reopen the {x} results using the filters I settled on.", "再把上次选定的{x}条件整套调出来。"),
        ("I'd like my search for {x} back the way I left it.", "{x}还是用我上回查的那一整套条件。"),
        (
            "How about the {x} again? Keep everything including the adjusted limit.",
            "再把{x}查一下，包括调过的金额在内，其他都和原来一致。",
        ),
        (
            "Could you go back to the {x} query from our first outing? Leave it unchanged.",
            "再打开第一次问到的{x}，所有要求都保持。",
        ),
    ),
    "revise": (
        (
            "Reopen the {x} search. As before, I need stock. Change the price to {limit}.",
            "还是原先那批{x}，现货条件保留，限价改成{limit}。",
        ),
        (
            "Could I see the {x} again, except {limit} now?",
            "重查{x}，别的用老条件，单独把钱数改到{limit}。",
        ),
        (
            "Use my previous {x} search but make it {limit}. Nothing else changes.",
            "把{x}的限额换成{limit}再来一遍。其余都不变。",
        ),
    ),
    "saved_price": (
        (
            "Go back to {x} at their former price limit, with no stock requirement.",
            "再看{x}，原来的价位还算数，现货要求撤掉。",
        ),
        (
            "Try my old {x} allowance again, without restricting availability.",
            "再查一次{x}，限价照旧，有没有货都行。",
        ),
        (
            "The {x} still have the same allowance as before. Show them again, price filter only.",
            "{x}按以前给它的限价就好，原先的有货条件拿掉。",
        ),
        (
            "Show me {x} at the budget I set for them earlier, irrespective of stock.",
            "重新找{x}，沿用它们那次的价格上限，库存这条先不管。",
        ),
    ),
    "active_price": (
        (
            "Try {x} at this same price limit, with no stock requirement.",
            "现在这批的价位沿用，去查{x}，不要限制现货。",
        ),
        (
            "Switch to {x}. Carry over today's current budget alone.",
            "回去挑{x}，预算换成眼前这页的，先放开库存。",
        ),
        (
            "Find {x} at the limit on screen, regardless of whether they're in stock.",
            "给{x}用正在看那批的金额，现货要求这次取消。",
        ),
        (
            "Let's look for {x} using only the current budget, skipping availability.",
            "用手头这组的价格上限搜{x}，不设有货限制。",
        ),
    ),
}


def linked_examples(count):
    """Vary page and price references independently of the requested follow-up."""
    rng = Random(270422)
    names = articles()
    for _ in range(count):
        state = rng.choice(MODES)
        _, en, zh = rng.choice(names)
        values = coordinates(rng, (en, zh))
        cap = rng.randint(42, 165)
        values["limit"] = rng.choice(
            ((f"under ${cap}", f"低于{cap}美元"), (f"up to ${cap}", f"{cap}美元以内"))
        )

        prefix = fill(
            rng.choice(
                (
                    ("Between {group}, ", "{group}里面，"),
                    ("For {group}, ", "就{group}而言，"),
                    ("Considering {group}, ", "看{group}这两个，"),
                )
            ),
            **values,
        )
        compare = fill(rng.choice(LEAD_INS), **values)
        for goal, items in QUESTIONS.items():
            ask = rng.choice(items)
            for start, operation in ((prefix, goal), (compare, "compare_" + goal)):
                question = ask
                if start[0].rstrip().endswith((",", "then", "and")) and not ask[0].startswith("I "):
                    question = (ask[0][0].lower() + ask[0][1:], ask[1])
                yield from bilingual(state, combine(start, question), "visible", operation)
        action, words = rng.choice(list(programs(rng, values)))
        for place, lead in zip(("visible", "advance"), rng.choice(SHOWN_OR_NEXT), strict=True):
            yield from bilingual(state, combine(fill(lead, **values), words), place, action)
        yield from bilingual(state, rng.choice(ADVANCE_ONLY), "advance", "list")
        yield from bilingual(
            state,
            fill(
                (
                    "I'd like to know more about {a} on this page of {x}.",
                    "这几个{x}里的{a}，想多了解些细节。",
                ),
                **values,
            ),
            "visible",
            "details",
        )
        for place, options in RETURN_SLOTS.items():
            yield from bilingual(state, fill(rng.choice(options), **values), place, "list")
        yield from bilingual(
            state,
            fill(
                (
                    "Is there a further batch of {x} within the revised budget?",
                    "把改好价的{x}再往下翻一批。",
                ),
                **values,
            ),
            "advance",
            "list",
        )


def examples(count=256):
    rng = Random(270421)
    names = articles()

    for i in range(count):
        state = rng.choice(MODES)
        _, en, zh = rng.choice(names)
        values = coordinates(rng, (en, zh))
        n = rng.randint(43, 163)
        values["limit"] = rng.choice(
            (
                (f"below ${n}", f"低于{n}美元"),
                (f"up to ${n}", f"最高{n}美元"),
                (f"under ${n}", f"不到{n}美元"),
                (f"${n} or less", f"{n}美元以内"),
            )
        )
        actions = list(programs(rng, values))
        for op, action in actions:
            prefixes = rng.choice(PAGES)
            if rng.random() < 0.4:
                prefixes = (("", ""), prefixes[1])
            for side, prefix in zip(("visible", "advance"), prefixes, strict=True):
                yield from bilingual(state, combine(fill(prefix, **values), action), side, op)
        for where, choices in SEARCHES.items():
            query = fill(rng.choice(choices), **values)
            yield from bilingual(state, query, where, "list")
            if i % 2 == 0:
                op, action = rng.choice(actions)
                yield from bilingual(state, combine(query, (". Then ", "，接着"), action), where, op)
        for phrase in rng.sample(ADVANCE, 2):
            yield from bilingual(state, fill(phrase, **values), "advance", "list")
        for phrase in rng.sample(OTHER, 2):
            yield from bilingual(state, fill(phrase, **values), "other", "other")

    yield from linked_examples(count)
    yield from opening_examples(count)


def dataset():
    batch, labels = [], {}
    for row in examples():
        key = prompt(row.state, row.message)
        value = ([(0, len(row.message), 0)], [PLACES.index(row.place), OPERATIONS.index(row.operation)])
        if labels.setdefault(key, value) != value:
            raise ValueError(f"Conflicting request labels for {row.message!r}")
        batch.append((row, None))
    return [("requests", batch)], labels
