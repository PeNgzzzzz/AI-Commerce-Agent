"""Counterfactual continuations and composed requests for the shopping policy.

Only the bilingual catalog and the original curriculum are inputs. The same
request can refer to a displayed type, a new type or an open question.
"""

from __future__ import annotations

from dataclasses import dataclass
from random import Random

from .policy_examples import GROUPS, ITEM_TASKS, PAIR_TASKS, SINGLES, Sample, catalog

Pair = tuple[str, str]


@dataclass(frozen=True)
class Turn(Sample):
    # Observable before the current utterance. No action label is used at inference.
    active: str = ""
    criterion: str = ""
    review: str = "none"
    waiting: bool = False
    photo: bool = False
    previous_color: str = ""

    @property
    def comparison(self):
        return "yes" if self.goal == "compare" or self.review in {"compare", "both"} else "no"

    @property
    def description(self):
        return "yes" if self.goal == "details" or self.review in {"details", "both"} else "no"


def combine(*parts: Pair) -> Pair:
    return tuple("".join(s) for s in zip(*parts, strict=True))


def fill(pair: Pair, **values: Pair) -> Pair:
    return tuple(phrase.format(**{key: v[i] for key, v in values.items()}) for i, phrase in enumerate(pair))


GROUP = {
    **GROUPS,
    "first_two": GROUPS["first_two"]
    + (
        ("the first pair on the list", "开头那两样"),
        ("the leading pair", "从前面数的两件"),
        ("places one and two", "排在前头的两种"),
        ("the first two of the three", "当中排前两位的"),
    ),
    "last_two": GROUPS["last_two"]
    + (
        ("the two further down the page", "靠后那俩"),
        ("the trailing pair", "倒数两款"),
        ("the two at the bottom of the page", "排在后头的两件"),
        ("the later two listings", "剩下最后两件"),
        ("results two and three", "后两款"),
    ),
    "outer": GROUPS["outer"]
    + (
        ("the two ends of the row", "最前跟最后"),
        ("the items to either side", "头尾各一款"),
        ("the two flanking the middle", "两边各一个"),
        ("the far ends of the list", "开头末尾各一个"),
    ),
    "page": GROUPS["page"]
    + (
        ("all three on the page", "目前这三样"),
        ("the first three hits", "排在前三的"),
        ("all three including the one we left out", "三个一起包括落下的那个"),
        ("each of the three", "整个页面的三款"),
        ("the full set, including the third", "加上第三件的全部候选"),
    ),
    "mentioned": GROUPS["mentioned"]
    + (
        ("options #2 and #1 in that order", "先第二件再第一件"),
        ("the last and then the first", "最后一个与第一个"),
        ("positions 2 and 3", "第2件、第3件"),
        ("the middle one and the first", "居中那件和第一件"),
        ("the last and the middle one", "最后那款和中间那款"),
        ("the third one followed by the second", "第三和第二"),
    ),
}


ONE = {
    **SINGLES,
    "winner": (
        ("the one you recommended", "你推荐的那件"),
        ("the previous winner", "上次选出来的"),
        ("the one that won earlier", "之前胜出的那一款"),
        ("your earlier pick", "你刚帮我选的那个"),
        ("the result of your choice", "你最早挑中的那款"),
    ),
    "other": (
        ("the other one of the pair", "那对里另一个"),
        ("the other of the two", "刚才那两个里剩下那个"),
        ("the runner-up of those two", "比较过的两款里没选中的那件"),
    ),
    "former": SINGLES["former"]
    + (
        ("the one I named first", "我先报出来的那一款"),
        ("the first in our comparison", "对照中的前一个"),
        ("the earlier one of those two", "我提得靠前的那款"),
    ),
    "latter": SINGLES["latter"]
    + (
        ("the one I named last", "我后报的那个"),
        ("the second from that comparison", "对照中靠后的那款"),
        ("the one I listed second", "后提到的那款"),
    ),
}

INTENT = {
    "price": (
        ("I'd like the least costly out of {x}", "{x}里面挑出开销最少的"),
        ("of {x}, whose price is lowest?", "{x}哪款价钱低就推荐哪款"),
        ("which of {x} is easiest on my bank balance?", "在{x}中选一款最划算的"),
        ("minimize my bill among {x}", "{x}选最省的一个"),
        ("pick for value, lower cost wins among {x}", "{x}只按售价从低往高选一个"),
        ("out of {x} pick whichever costs me less", "{x}里挑价格最低的"),
        ("take {x} and choose by the smaller dollar amount", "请按价格便宜的标准从{x}里帮我定一个"),
        ("pick from {x} on price alone, never mind the stars", "{x}按便宜程度帮我决定，不用考虑分数"),
        ("disregard ratings and choose the most economical of {x}", "评分先放一边，{x}谁便宜听谁的"),
        ("which of {x} would leave the most cash for groceries?", "{x}我只关心少花钱，帮忙挑一下"),
        ("pick by the lowest price from {x}", "就从{x}中选最便宜的吧"),
        ("show me the cheapest of {x}", "从{x}中给我标价最低的那个"),
    ),
    "rating": (
        ("give me the best rated out of {x}", "请从{x}中选顾客评分最高的"),
        ("go with whoever has more stars out of {x}", "看{x}，星多的那个更合我意"),
        ("out of {x} show the one with the highest score", "从{x}里找出得分高的那款"),
        ("base the pick on buyer opinion among {x}", "{x}按用户给的分数选出好的一个"),
        ("who tops the ratings in {x}?", "{x}问问哪个分数排在最前头"),
        ("reviews decide for me between {x}, no need to save money", "{x}看评价排个第一名，价格无所谓"),
        ("choose by feedback among {x} even if it costs extra", "不看价钱，看{x}里谁最受买家欢迎"),
        ("money aside, who in {x} gets the most love from shoppers?", "不计开销，从{x}中推荐口碑最好的"),
        ("pick the highest-rated item in {x}", "{x}按星级高低给我挑一个"),
        ("which one of {x} did people score higher?", "{x}谁的好评多就要谁"),
    ),
    "unsure": (
        ("give me a hand deciding among {x}", "从{x}里面帮我做决定"),
        ("which one of {x} should come home with me?", "{x}到底该买哪款呢"),
        ("I'm stuck on {x}, can you decide?", "{x}看花了眼，能帮忙拿主意吗"),
        ("pick a single option among {x}", "帮我选定{x}中的一个"),
        ("I like {x}, any advice on which to get?", "{x}都看上了，帮我推荐一个"),
    ),
    "compare": (
        ("show {x} side by side", "对比{x}的具体情况"),
        ("compare {x} in the order I gave you", "按我说的顺序把{x}比一下"),
        ("I'd like a comparison for {x}", "给{x}做张对照表"),
        ("what sets {x} apart?", "{x}区别在哪"),
        ("line {x} up against one another", "帮忙把{x}横向比较一下"),
        ("bring up the differences for {x}", "把{x}放一块帮我看看差在哪"),
    ),
    "details": (
        ("show more information on {x}", "介绍一下{x}的细节"),
        ("give me a closer look at {x}", "{x}能展开讲讲吗"),
        ("open the product page of {x}", "点开{x}看看"),
        ("what's the material on {x}?", "我还想知道{x}用了什么料子"),
        ("tell me what {x} costs", "说一下{x}具体卖多少钱"),
        ("explain the specs for {x}", "详细资料给我看看{x}的"),
        ("how was {x} rated?", "{x}打分情况怎么样"),
        ("let me see the details of {x}", "{x}这款的详细信息给我看下"),
    ),
}


def instruction(rng, goal, group):
    if rng.random() < 0.24:
        form = rng.choice((PAIR_TASKS | ITEM_TASKS)[goal])
        return tuple(s.format(x) for s, x in zip(form, group, strict=True))
    return fill(rng.choice(INTENT[goal]), x=group)


def _orders(rng, items):
    """Vary filters, task order, clause boundary and candidate set independently."""
    colors = (("blue", "蓝色"), ("grey", "灰色"), ("white", "白色"), ("red", "红色"), ("black", "黑色"))
    joint = (
        (", then ", "，再"),
        (". Now ", "。然后"),
        (" and ", "并"),
        ("; on that list ", "，在结果中"),
        (". Once they're on screen, ", "。出来之后就"),
        (", and from the new results, ", "，从新列表里"),
    )
    search = (
        ("Find {p} in stock for less than {a}", "帮我查价钱低于{a}的现货{p}"),
        ("Show available {c} {p} up to {a}", "找一下{a}以内有货的{c}{p}"),
        ("Can you pull up three {p} under {a}?", "来三件不到{a}的{p}"),
        ("I'd like to see {p} for {a} or less", "我想看不超过{a}的{p}"),
        ("I have {a} for {p} in {c}", "想买{c}{p}，预算{a}"),
        ("I'm after {p} you have on hand", "{p}只找可以直接发货的"),
        ("Search for several {p} in {c} that are in stock", "搜几款现货的{c}{p}"),
        ("Bring me three choices of {p}", "想先看三款{p}"),
        ("Look for {c} {p} below {a}", "查看{c}的{p}，要低于{a}"),
        ("Start a search for {p} costing at most {a}", "先帮我筛{p}，上限是{a}"),
        ("Show {p} that cost less than {a} and are available now", "我想找有现货且低于{a}的{p}"),
        ("I need {p} that aren't over {a} in {c}", "想找{c}的{p}，{a}封顶"),
    )
    change = (
        ("Narrow those to {c}", "改成只看{c}"),
        ("Cap my budget at {a} this time", "这次上限改成{a}"),
        ("Can you keep just the ones in stock?", "把没货的滤掉"),
        ("Now make it {c}, still in stock", "还是只看有货的，换成{c}"),
        ("Filter that page to below {a}", "原来的结果重新筛到低于{a}"),
        ("Keep the other requirements but make the limit {a}", "其他条件不动，预算调整为{a}"),
        ("Switch the color of the {p} to {c}", "{p}就看{c}的吧"),
        ("Use only {p} under {a}", "只留下不到{a}的{p}"),
        ("From the picture, pick out {c} ones", "按上传图片找{c}款"),
        ("Show me something at most {a} instead", "再筛一下，最多{a}"),
        ("Drop the color restriction", "这回取消颜色限制"),
        ("Only {c} would work for me now", "颜色这次还是要{c}"),
    )
    forward = (
        ("Go to the following page", "往后翻一页"),
        ("Bring up another batch of {p}", "再来一批{p}"),
        ("Page forward once", "翻一页"),
        ("Show the next three matches", "接着看下三件"),
        ("Fetch more like these without repeating any", "继续给我没展示过的"),
        ("Next page please", "下一页吧"),
    )
    for route, n in (("new", 1120), ("edit", 960), ("current", 740), ("next", 530)):
        for i in range(n):
            key, en, zh, *_ = rng.choice(items)
            active = rng.choice(items)[0] if route == "new" else key
            state = rng.choice(("list", "pair", "focus", "photo"))
            if route == "new" and rng.random() < 0.77:
                state, active = "start", ""
            if route == "current":
                state = rng.choice(("list", "pair", "focus", "priority"))
            amt = str(rng.randint(19, 165))
            params = {"p": (en, zh), "c": rng.choice(colors), "a": ("$" + amt, amt + "美元")}
            goal = rng.choice(("price", "rating", "unsure", "compare", "details", "price", "rating"))
            choices = ONE if goal == "details" else GROUP
            names = [
                k for k in choices if k not in ("pair", "winner", "other", "focus", "former", "latter")
            ]
            scope = rng.choice(names)
            name = rng.choice(choices[scope])
            if route == "current" and i % 2:
                name = combine(name, (" of the " + en, zh))
            task = instruction(rng, goal, name)
            before = fill(
                rng.choice({"new": search, "edit": change, "next": forward, "current": forward}[route]),
                **params,
            )
            review = "none"
            if route == "current":
                message = task
            else:
                message = combine(before, rng.choice(joint), task)
            if i % 10 == 0 and route != "current":
                # The first clause alone requests no operation on the new page.
                yield from bilingual(
                    state,
                    before,
                    "current" if route == "next" else route,
                    "more" if route == "next" else "list",
                    active=active,
                )
            yield from bilingual(state, message, route, goal, scope, active=active, review=review)


def bilingual(state, words, route, goal, scope="", **other):
    for message in words:
        yield Turn(state, message, route, goal, scope, **other)


def _continuations(rng, items):
    # A short response can answer a question, change scope or specify an entirely new request.
    context_actions = {
        "price": (
            ("Cost is the deciding factor here", "这次看谁价格低"),
            ("Whichever means spending fewer dollars", "总之付钱少就对了"),
            ("Choose the one that saves more", "这两个帮我挑省钱的"),
            ("Spend as little as possible", "价格越低我越想要"),
            ("Price, regardless of the reviews", "价低优先，顾客评分先别管"),
            ("The lower of the two prices wins", "看哪一个价格更低吧"),
            ("Pick based only on cost", "我最在乎的还是性价比，选便宜的"),
        ),
        "rating": (
            ("I want to maximize the user score", "我想选打分最高的那个"),
            ("Other shoppers' reviews should decide", "参考顾客的评价来决定"),
            ("Whoever has the higher rating wins", "商家标的星数多的胜出"),
            ("Ignore price for now, take the most stars", "贵一点无所谓，口碑决定"),
            ("Customer satisfaction above cost", "要的是评价高，不追求低价"),
            ("Pick based only on the average score", "只比用户给的分数"),
            ("Reviews are my only consideration", "就靠顾客的评分定吧"),
        ),
    }
    for goal, texts in context_actions.items():
        for message in texts:
            for prefix in (
                ("", ""),
                ("Okay. ", "好，"),
                ("For the earlier comparison only, ", "还按比较过的范围，"),
            ):
                for state in ("priority", "pair"):
                    yield from bilingual(state, combine(prefix, message), "current", goal, "previous")

    for scope, names in ONE.items():
        state = {
            "former": "pair",
            "latter": "pair",
            "focus": "focus",
            "winner": "pair",
            "other": "pair",
        }.get(scope, "list")
        for i in range(40):
            key, en, zh, *_ = rng.choice(items)
            obj = rng.choice(names)
            if i % 3 == 0:
                obj = combine(obj, (" of the " + en, zh))
            goal = rng.choice(("details", "cheaper", "similar"))
            item = (
                instruction(rng, goal, obj)
                if goal == "details"
                else tuple(s.format(x) for s, x in zip(rng.choice(ITEM_TASKS[goal]), obj, strict=True))
            )
            criterion = rng.choice(("price", "rating")) if scope in {"winner", "other"} else ""
            yield from bilingual(state, item, "current", goal, scope, active=key, criterion=criterion)

    for i in range(210):
        key, en, zh, *_ = rng.choice(items)
        name = rng.choice(GROUP["mentioned"])
        task = fill(
            rng.choice(
                (
                    ("Compare these {p} for me, {x}", "这几款{p}帮我对比{x}"),
                    ("For the {p} that are already here, line up {x}", "先在当前{p}中并排看看{x}"),
                    ("Could you compare {x} from the {p}?", "我想知道{x}这几款{p}的区别"),
                    ("Of the {p} can you put {x} alongside one another?", "对照看一眼{p}里面的{x}"),
                )
            ),
            p=(en, zh),
            x=name,
        )
        yield from bilingual(
            rng.choice(("list", "focus", "pair")), task, "current", "compare", "mentioned", active=key
        )
        name = rng.choice(ONE["mentioned"])
        for goal in ("details", "similar", "cheaper"):
            task = tuple(s.format(x) for s, x in zip(rng.choice(ITEM_TASKS[goal]), name, strict=True))
            if i % 2 == 0:
                task = combine(("About the " + en + ", ", "刚才的" + zh + "，"), task)
            else:
                task = combine(task, (" in the " + en + " results", "，从刚才的" + zh + "里"))
            yield from bilingual(
                rng.choice(("list", "pair", "focus")), task, "current", goal, "mentioned", active=key
            )

    for scope, groups in {
        "with_focus": (
            ("that one and #3", "刚看的和第三款"),
            ("the one I just opened and the last result", "刚点开的与末尾那件"),
            ("it and the second one", "它和第二个"),
            ("the one in focus and #1", "刚才那款和第一个"),
            ("the one you just showed me and the middle one", "刚看过详情的那个和中间那件"),
            ("that and the third option", "它和第三件"),
        ),
        "except": (
            ("all but #2", "去掉第二个之后的两件"),
            ("the two left if we skip #1", "不算第一件的另外两款"),
            ("the rest except the last one", "排除最后一款以外的"),
            ("the others without the middle one", "中间那个除外的其他"),
            ("the ones apart from the third", "剔除第三款剩下那俩"),
        ),
        "remaining": (
            ("the ones left after we drop your pick", "除了推荐那件以外的两款"),
            ("the two that didn't win", "刚才没胜出的两件"),
            ("the rest excluding the winner", "你选的那款先不算，剩余两件"),
            ("everything except the previous choice", "不要刚才挑中的，另外两个"),
        ),
        "pair": GROUP["pair"]
        + (
            ("the two of the latest comparison", "最后一次比较的两款"),
            ("just the recent matchup", "最后提到的这一对"),
            ("the most recent pair we considered", "刚刚对比过的那对"),
            ("the two we last reviewed together", "最近做对照的那两个"),
        ),
    }.items():
        for n in range(128):
            goal = rng.choice(("price", "rating", "compare", "unsure"))
            group = rng.choice(groups)
            state = "focus" if scope == "with_focus" else "list" if scope == "except" else "pair"
            criterion = rng.choice(("price", "rating")) if scope == "remaining" else ""
            yield from bilingual(
                state, instruction(rng, goal, group), "current", goal, scope, criterion=criterion
            )

    for goal in ("price", "rating", "compare", "unsure"):
        for i in range(55):
            extra = rng.choice(
                (
                    ("Put #3 back into consideration. ", "把第三件也加进来，"),
                    ("Don't leave the first out anymore. ", "刚才第一款没看，这回也算上，"),
                    ("I'm reconsidering #2 as well. ", "第二件我又感兴趣了，也加上，"),
                    ("Put the middle one back. ", "加上中间那件，"),
                    ("Let the third one compete too. ", "第三件给它个机会，"),
                )
            )
            text = combine(extra, instruction(rng, goal, rng.choice(GROUP["page"])))
            yield from bilingual("pair", text, "current", goal, "page")


def _reuse(rng, items, *, relative=False):
    # Identical words in sessions with different prior objectives lead to
    # different winners. The task is learned, only the resulting arithmetic is fixed.
    repeats = (
        ("Use the same criterion again on {x}", "还是同一个标准，帮忙从{x}再选一次"),
        ("Apply the previous deciding factor to {x}", "把上次的选择依据用在{x}上"),
        ("Decide on {x} by that same standard", "按刚才的规则挑{x}"),
        ("Do the same for {x} please", "对{x}也照刚才的办法选吧"),
        ("Repeat that choice, this time from {x}", "照之前的做法，这次换成从{x}里挑"),
        ("Pick from {x} without changing the priority", "偏好不变，改从{x}中选"),
        ("Keep my earlier priority for {x}", "{x}就照我先前的偏好选"),
        ("Choose as you did earlier but now consider {x}", "照旧选一个，把范围换成{x}"),
    )
    opposite = (
        ("Switch to the other criterion for {x}", "换另外一个标准，在{x}中选"),
        ("Pick by the opposite priority on {x}", "这回反过来，按另一个指标选{x}"),
        ("Now use the other deciding factor among {x}", "{x}改用另一个选择依据"),
        ("Use the criterion we didn't use before to pick from {x}", "上次没用的那个标准来选{x}"),
    )
    for i in range(370):
        scope = rng.choice(("page", "first_two", "last_two", "mentioned", "outer", "pair"))
        swap = i % 3 == 0
        task = fill(rng.choice(opposite if swap else repeats), x=rng.choice(GROUP[scope]))
        route = "current"
        if i % 4 == 0 and scope != "pair":
            route = rng.choice(("next", "edit"))
            task = combine(
                rng.choice(
                    (("On the following page, ", "翻页之后，"), ("Get another page. ", "看下一批，"))
                )
                if route == "next"
                else rng.choice(
                    (
                        ("After changing to black, ", "帮我换成黑色，再"),
                        ("First filter to those in stock. ", "先筛到只剩下现货，再"),
                        ("Limit it to $108. ", "控制在108美元以内，"),
                    )
                ),
                task,
            )
        for before in ("price", "rating", ""):
            goal = "unsure" if not before else before
            if before and swap:
                goal = "price" if before == "rating" else "rating"
            if relative:
                goal = "switch" if swap else "reuse"
            yield from bilingual("pair", task, route, goal, scope, criterion=before)
    for index in range(56):
        name = rng.choice(ONE["mentioned"])
        words = combine(
            rng.choice(
                (("I meant ", "我说的是"), ("Try ", "换"), ("Actually, ", "改成"), ("Sorry, ", "抱歉，"))
            ),
            name,
        )
        for goal in ("similar", "details", "cheaper"):
            yield from bilingual("need_" + goal, words, "current", goal, "mentioned")
        group = rng.choice(GROUP["mentioned"])
        words = combine(
            rng.choice((("I meant ", "我说的是"), ("Sorry, it was ", "抱歉，应该是"), ("Use ", "改看"))),
            group,
        )
        yield from bilingual("repair", words, "current", "repeat", "mentioned")
        yield from bilingual("need_compare", words, "current", "compare", "mentioned")


def _programs(rng, items):
    # Additional display requests are independent of the ranking criterion.
    compare = (
        ("compare {x} side by side", "先将{x}进行对比"),
        ("make a comparison of {x}", "做一张{x}的比较表"),
        ("show me how {x} differ", "看看{x}之间有什么区别"),
        ("line up {x}", "先把{x}放在一起比一比"),
        ("put {x} in a comparison table", "把{x}列出来作个对照"),
        ("contrast {x} for me", "请帮我比较{x}"),
    )
    choose = {
        "price": (
            ("recommend the one with the lower price", "再推荐售价低的那件"),
            ("pick the cheapest", "选最便宜的那个"),
            ("tell me which will save the most money", "告诉我哪种最省钱"),
            ("select the one with the smallest price tag", "按价钱从低到高选第一个"),
            ("choose based on cost", "帮我挑个价格低的吧"),
        ),
        "rating": (
            ("pick the best reviewed one", "推荐评分更高的"),
            ("choose based on user scores", "再按评价高低替我挑一个"),
            ("tell me which has the highest rating", "挑出得分最好的"),
            ("select the one with more stars", "看星级谁高就定谁"),
            ("recommend the best rated", "再选出评价最高的"),
        ),
    }
    detail = (
        (", then show me the winner's details", "，并展开胜出那款的详情"),
        (". Tell me what the one you picked is made of", "。告诉我选中的是什么材料"),
        (" and include the specs of your pick", "，还要你所选那件的详细资料"),
        (". Please open the winning item afterwards", "。完了把挑好的那一款打开"),
        (", plus give me the details of that item", "，最后介绍一下推荐的那款"),
        (", and let me know its price and availability", "，顺便报一下它的售价和库存状态"),
    )
    for i in range(1150):
        key, en, zh, *_ = rng.choice(items)
        route = rng.choice(("new", "edit", "current", "current", "next"))
        state, active = ("start", "") if route == "new" else (rng.choice(("list", "focus", "pair")), key)
        goal = rng.choice(("price", "rating"))
        scope = rng.choice(("mentioned", "page", "first_two", "last_two", "outer"))
        group = rng.choice(GROUP[scope])
        prefix = {
            "new": rng.choice(
                (
                    (f"Find three {en} under $132. ", f"搜低于132美元的{zh}，"),
                    (f"Show me in-stock {en}, ", f"给我找有货的{zh}，"),
                    (f"Search for {en} and ", f"查一下{zh}，然后"),
                    (f"Pull up some black {en}. ", f"先看下黑色的{zh}。"),
                )
            ),
            "current": ("", ""),
            "next": rng.choice(
                (("Next page, ", "下一页，"), ("Fetch another batch and ", "再翻一批，然后"))
            ),
            "edit": rng.choice(
                (
                    ("Filter to black, then ", "筛到只剩黑色，再"),
                    ("Below $85 please. ", "价格换成低于85美元。"),
                    ("Keep the ones in stock and ", "只看有货的，然后"),
                )
            ),
        }[route]
        review = rng.choice(("compare", "details", "both", "compare", "details"))
        if review == "details":
            basic = instruction(rng, goal, group)
        else:
            first = fill(rng.choice(compare), x=group)
            basic = combine(
                first,
                rng.choice(((" and then ", "，"), (". Next ", "。之后"), (", ", "，然后"))),
                rng.choice(choose[goal]),
            )
            if i % 5 == 0:
                yield from bilingual(state, combine(prefix, first), route, "compare", scope, active=active)
        task = combine(prefix, basic)
        if review != "compare":
            if review == "details" and i % 3 == 0:
                yield from bilingual(state, task, route, goal, scope, active=active)
            task = combine(task, rng.choice(detail))
        yield from bilingual(state, task, route, goal, scope, active=active, review=review)


def _contrasts(rng, items):
    for i in range(450):
        key, en, zh, *_ = rng.choice(items)
        other = rng.choice([row[0] for row in items if row[0] != key])
        state = rng.choice(("list", "pair", "focus"))
        price = rng.randint(36, 164)
        edit = rng.choice(
            (
                (f"Show me {en} under ${price}", f"给我看看低于{price}美元的{zh}"),
                (f"Only the {en} that are in stock please", f"只看有库存的{zh}"),
                (f"What about black {en}?", f"那黑色{zh}呢"),
                (f"Can we see {en} in blue?", f"给我换成蓝色的{zh}看看"),
            )
        )
        if i % 2 == 0:
            scope = rng.choice(("first_two", "last_two", "page", "outer", "mentioned"))
            goal = rng.choice(("price", "compare", "rating", "unsure"))
            edit = combine(edit, (". ", "，"), instruction(rng, goal, rng.choice(GROUP[scope])))
        else:
            scope, goal = "", "list"
        yield from bilingual(state, edit, "edit", goal, scope, active=key)
        yield from bilingual(state, edit, "new", goal, scope, active=other)
        for form, policy in (
            (
                rng.choice(
                    (
                        (
                            f"Keep only our previous price limit for the {en}.",
                            f"改找{zh}，只保留原来的限价",
                        ),
                        (
                            f"How about {en}? Same spending cap, forget all the rest",
                            f"换{zh}，花的钱一样，别的要求不要了",
                        ),
                        (f"Switch to {en} carrying just the budget", f"换到{zh}，只带上次的预算"),
                        (f"Now {en}. Keep the cost constraints alone.", f"接下来{zh}只沿用之前的价格限制"),
                    )
                ),
                "carry_budget",
            ),
            (
                rng.choice(
                    (
                        (
                            f"Switch to {en} under exactly the same conditions",
                            f"把之前的条件全部应用到{zh}上",
                        ),
                        (f"Use those same filters for {en}", f"再来看看{zh}，保留刚才的所有要求"),
                        (
                            f"Change the category to {en}. Bring every filter along",
                            f"按刚才全部的筛选项换成{zh}",
                        ),
                    )
                ),
                "carry_filters",
            ),
        ):
            if rng.random() < 0.45:
                yield from bilingual(state, form, "new", "list", active=other, treatment=policy)

    for i in range(190):
        key, en, zh, *_ = rng.choice(items)
        state = rng.choice(("list", "pair", "focus"))
        yield from bilingual(
            state,
            rng.choice(
                (
                    (f"Show the next page of {en}", f"翻到{zh}的下一页看一下"),
                    (f"Any more {en}? Keep the same filters", f"{zh}再看下一批，条件别改"),
                    (f"Next several {en} with no repeats", f"再上一页没出现过的{zh}"),
                    (f"Move forward in the {en} results", f"{zh}继续往后翻"),
                )
            ),
            "current",
            "more",
            active=key,
        )
        price = str(rng.randint(50, 141))
        for state, words in (
            ("budget", ("up to $" + price + " please", "没说清楚，最多" + price + "美元")),
            ("product", (f"Ah, I meant {en}", f"忘记说了，是{zh}")),
            (
                "permission",
                (f"Make that under ${price}, keep everything else", f"别的照旧，改成低于{price}美元"),
            ),
        ):
            for waiting in (True, False):
                yield from bilingual(state, words, "edit", "resume" if waiting else "list", waiting=waiting)
        for pending in ("product", "budget", "permission"):
            yield from bilingual(
                pending,
                (f"Start a different search for {en}", f"另外新找{zh}"),
                "new",
                "list",
                waiting=True,
            )


def _revisions(rng, items):
    # Reusing a criterion is distinct from explicitly replacing it. Vary
    # the scope, even when the previous pick is still visible.
    couples = (
        ("both entries in our comparison", "这次比较的两件"),
        ("the pair we discussed a moment ago", "咱俩刚比过的两样"),
        ("the two currently side by side", "现在并排的两条"),
        ("just that last comparison", "最近那一轮对照"),
        ("those very same two", "就这俩"),
        ("the same two again", "还是那一对"),
        ("the more recent of the two comparisons", "比较过两次中第二回的那对"),
        ("the last pair we put together", "最近摆在一起的两个"),
        ("what we most recently compared", "最近一次比较的那两款"),
        ("the two we were just discussing", "刚才说的两种里面"),
    )
    for i in range(570):
        criterion = rng.choice(("price", "rating"))
        scope = rng.choice(("pair", "pair", "pair", "page", "mentioned", "outer", "last_two", "first_two"))
        for goal in ("price", "rating"):
            words = instruction(rng, goal, rng.choice(couples if scope == "pair" else GROUP[scope]))
            prefix = rng.choice(
                (
                    ("Hang on. ", "等等，"),
                    ("Let's start that choice again. ", "再决定一次，"),
                    ("On second thought, ", "我又想了想，"),
                    ("Please revise the choice. ", "换个考虑方式，"),
                    ("Ignore my old preference. ", "不用沿用之前的偏好，"),
                    ("", ""),
                    ("", ""),
                )
            )
            yield from bilingual(
                "pair", combine(prefix, words), "current", goal, scope, criterion=criterion
            )
    for state in ("priority", "list", "pair", "focus"):
        for price, stars in (
            (("the cost", "价钱"), ("the reviews", "口碑")),
            (("price", "价格"), ("star rating", "评分")),
            (("savings", "省钱"), ("the buyer feedback", "买家评价")),
            (("how little it costs", "便宜程度"), ("the score", "得分")),
        ):
            for goal, yes, no in (("price", price, stars), ("rating", stars, price)):
                for phrase in (
                    ("{yes} comes before {no} for me", "对我而言{yes}优先于{no}"),
                    ("{yes} is more important to me than {no}", "我认为{yes}比{no}更重要"),
                    ("Give {yes} more weight than {no}", "{no}不如{yes}重要"),
                    ("Decide on {yes} alone; {no} doesn't matter", "{yes}决定，{no}不重要"),
                    ("{no} is not what matters, go by {yes}", "不看{no}，只要{yes}"),
                    ("I care about {yes}, not {no}", "我更在意{yes}，不考虑{no}"),
                    ("Only consider {yes}, forget {no}", "按{yes}定，别管{no}"),
                    ("Forget about {no}, pick based on {yes}", "{no}不要紧，主要以{yes}为准"),
                    ("{yes} is the deciding factor, {no} isn't", "{yes}最要紧，{no}不算决定因素"),
                ):
                    yield from bilingual(state, fill(phrase, yes=yes, no=no), "current", goal, "previous")
    for i in range(120):
        goal = rng.choice(("compare", "price", "rating", "unsure"))
        point = rng.choice(
            (
                ("item 2", "第二件"),
                ("#3", "第三件"),
                ("the middle one", "中间那个"),
                ("the last option", "最后一款"),
                ("#1", "第一件"),
            )
        )
        focus = rng.choice(
            (
                ("the item I just checked", "刚才打开的那个"),
                ("it", "它"),
                ("the one you described", "刚介绍的那件"),
            )
        )
        for a, b, scope in ((point, focus, "before_focus"), (focus, point, "with_focus")):
            group = combine(a, (" and ", "和"), b)
            yield from bilingual("focus", instruction(rng, goal, group), "current", goal, scope)

    for i in range(330):
        scope = rng.choice(("mentioned", "first", "last", "focus", "former", "latter", "winner", "other"))
        state = (
            "pair"
            if scope in {"former", "latter", "winner", "other"}
            else "focus"
            if scope == "focus"
            else "list"
        )
        priority = rng.choice(("price", "rating")) if state == "pair" else ""
        name = rng.choice(ONE[scope])
        alt = rng.choice(
            (
                ("Is there anything for less than {x} costs?", "比{x}标价更低的别款还有吗"),
                ("Show other results that undercut {x}", "给我找价格低于{x}的别款"),
                (
                    "Could I spend less than I would for {x} on something else?",
                    "找些其他的，售价别达到{x}那么高",
                ),
                ("Search again, but beat the price of {x}", "用{x}的价钱做上限再搜，得低一些"),
                ("I want other options below the price of {x}", "还要其他选择，价钱要比{x}低"),
                (
                    "Anything else cheaper than {x} with the other filters held fixed?",
                    "保留其他要求，比{x}便宜的替代有哪些",
                ),
            )
        )
        yield from bilingual(state, fill(alt, x=name), "current", "cheaper", scope, criterion=priority)


def _transitions(rng, items):
    for i in range(340):
        key, en, zh, *_ = rng.choice(items)
        state = rng.choice(("photo", "focus", "pair"))
        active = rng.choice([row[0] for row in items if row[0] != key])
        args = {
            "p": (en, zh),
            "c": rng.choice((("black", "黑色"), ("green", "绿色"), ("white", "白色"), ("brown", "棕色"))),
        }
        for frame, route, policy in (
            (
                rng.choice(
                    (
                        (
                            "Continue with the photo but make the category {p}",
                            "图片还要沿用，实际想找的是{p}",
                        ),
                        (
                            "Using the original image, find {c} {p} under $89",
                            "沿用原图，搜不到89美元的{c}{p}",
                        ),
                        (
                            "Correct that to {p}. Same image, shade and budget",
                            "说的是{p}，同一张照片，颜色和预算照旧",
                        ),
                        (
                            "Look for {p} in {c}, using that uploaded picture again",
                            "还是照片里的风格，改看{c}{p}",
                        ),
                        ("Wrong type. The picture should be used for {p}", "照片里明明是{p}，更正一下吧"),
                    )
                ),
                "edit",
                "literal",
            ),
            (
                rng.choice(
                    (
                        ("Set the photo aside, I'd like some {p} now", "不按图找了，现在想看看{p}"),
                        (
                            "Fresh start on {p}, clear the image and all filters",
                            "开启新搜索查{p}，不用之前的图片和条件",
                        ),
                        (
                            "Forget that photo. Show {p} instead, any color",
                            "不再参考图片，下一样想买{p}，什么颜色都行",
                        ),
                        (
                            "Leave that image behind, switch to {c} {p}",
                            "前面的图不用了，想另外看看{c}的{p}",
                        ),
                    )
                ),
                "new",
                "literal",
            ),
            (
                rng.choice(
                    (
                        (
                            "Switch to {p} and keep color, stock, price and all the other restrictions",
                            "改查{p}，沿用之前的颜色、库存与预算",
                        ),
                        (
                            "Same color, budget and availability but I need {p} now",
                            "价钱、颜色、有货的条件全不动，换成{p}",
                        ),
                        (
                            "I also need {p} with all of those requirements",
                            "此外我还需要{p}，全部要求和刚才一样",
                        ),
                        (
                            "Could we take all those constraints to {p}?",
                            "那些条件一条都别落下，再查一下{p}",
                        ),
                        ("How about {p} based on exactly those same criteria?", "刚才怎么筛的就怎么找{p}"),
                    )
                ),
                "new",
                "carry_filters",
            ),
        ):
            yield from bilingual(
                state, fill(frame, **args), route, "list", active=active, treatment=policy, photo=True
            )

    for i in range(265):
        key, en, zh, *_ = rng.choice(items)
        state = rng.choice(("list", "pair", "focus", "photo"))
        prev, new = rng.sample(
            (("blue", "蓝色"), ("black", "黑色"), ("white", "白色"), ("grey", "灰色"), ("green", "绿色")), 2
        )
        for form, policy in (
            (
                rng.choice(
                    (
                        (
                            "Go from {a} to {b} and leave all the other filters alone",
                            "{a}改为{b}，别的都保留",
                        ),
                        (
                            "Change {a} to {b} but don't touch the spending cap",
                            "其他照旧限价不变，把{a}换成{b}",
                        ),
                        ("Keep the stock status but swap {a} for {b}", "库存要求一样，{a}换到{b}"),
                        (
                            "Replace {a} with {b} for the {p}. Retain the original conditions",
                            "{p}颜色由{a}换成{b}，其他要求照旧",
                        ),
                    )
                ),
                "change_color",
            ),
            (
                rng.choice(
                    (
                        (
                            "Look for {a} {p}. If none qualify, then look for {b}",
                            "先要{a}的{p}，没有就试{b}",
                        ),
                        (
                            "I prefer {a}; go for {b} only if {a} has no hits",
                            "我最想要{a}，实在不行才改成{b}",
                        ),
                        (
                            "Try {a}. Failing that, use {b} with the rest unchanged",
                            "优先找{a}，没有合适的再换到{b}",
                        ),
                    )
                ),
                "backup",
            ),
            (
                rng.choice(
                    (
                        ("List {p} in {a} or {b}, either is fine", "{p}要{a}或者{b}都行"),
                        ("Show both {a} and {b} together", "{a}和{b}一起看吧"),
                    )
                ),
                "literal",
            ),
        ):
            yield from bilingual(
                state,
                fill(form, a=prev, b=new, p=(en, zh)),
                "edit",
                "list",
                active=key,
                treatment=policy,
                previous_color=prev[0],
            )

    for i in range(460):
        key, en, zh, *_ = rng.choice(items)
        state = rng.choice(("list", "pair", "focus", "photo"))
        page = fill(
            rng.choice(
                (
                    ("Let me see the next batch of {p}, keep all my limits", "接着上{p}的下一批，要求不变"),
                    (
                        "Change the page of {p} but leave the filters as they were",
                        "不改条件，{p}往后翻一页",
                    ),
                    ("Continue showing me {p} that haven't appeared before", "再来一批之前没见过的{p}"),
                    ("Any more {p} for the same criteria?", "照先前要求继续看{p}，不要重复"),
                    (
                        "Move forward a page; no repeats from the {p} you showed me",
                        "接着往下翻，出现过的{p}不要再上了",
                    ),
                    (
                        "What other {p} are there that meet all my requirements?",
                        "还有符合之前标准的其他{p}吗",
                    ),
                )
            ),
            p=(en, zh),
        )
        yield from bilingual(state, page, "current", "more", active=key)
        if i % 2 == 0:
            scope = rng.choice(("first_two", "outer", "mentioned", "page"))
            goal = rng.choice(("price", "rating", "compare"))
            yield from bilingual(
                state,
                combine(page, (". ", "，再"), instruction(rng, goal, rng.choice(GROUP[scope]))),
                "next",
                goal,
                scope,
                active=key,
            )


def _chains(rng, items):
    """Factorial positives and negatives with the same retrieval, scope and objective."""
    for i in range(540):
        key, en, zh, *_ = rng.choice(items)
        route = rng.choice(("current", "new", "new", "edit", "next"))
        state = "start" if route == "new" else rng.choice(("pair", "list", "focus"))
        active = "" if route == "new" else key
        criterion = rng.choice(("", "price", "rating")) if state == "pair" else ""
        scope = rng.choice(("mentioned", "mentioned", "outer", "page", "first_two", "last_two"))
        group = rng.choice(GROUP[scope])
        price = str(rng.randint(44, 175))
        prefix = rng.choice(
            {
                "current": (("", ""), ("For the current results, ", "就眼下这一页，")),
                "new": (
                    (
                        f"Pull up {en} in stock below ${price}, ",
                        f"先给我看{price}美元以下不含{price}美元的现货{zh}，",
                    ),
                    (f"I'd like some {en} up to ${price}. ", f"我想看{price}美元以内的{zh}。"),
                    (f"Get me three {en} to look at and ", f"来三款{zh}，然后"),
                    (f"Search for {en} for less than ${price} and ", f"搜索价格低于{price}美元的{zh}，"),
                ),
                "next": (
                    ("Next batch please. ", "换一批，"),
                    ("One page further, ", "再翻一页，"),
                    (f"Bring up another page of {en}, ", f"再看下一批{zh}。"),
                ),
                "edit": (
                    (f"Reduce the limit to ${price}. ", f"把预算降到{price}美元。"),
                    ("Leave just the items you can ship right now, ", "筛一下只留现货，"),
                    ("Let's switch to blue. ", "只要蓝色的，"),
                ),
            }[route]
        )
        label = rng.choice(("price", "rating"))
        name = rng.choice(
            {
                "price": (
                    ("cheapest", "最便宜的"),
                    ("less expensive", "标价低的"),
                    ("lowest-priced", "价格最低的"),
                    ("more affordable", "更省钱的"),
                ),
                "rating": (
                    ("top rated", "口碑好的"),
                    ("better rated", "得分高的"),
                    ("highest rated", "评分最高的"),
                    ("best reviewed", "顾客评价最高的"),
                ),
            }[label]
        )
        choose = fill(
            rng.choice(
                (
                    ("choose the {kind} one", "选出{kind}"),
                    ("pick the {kind} option", "给我推荐{kind}那个"),
                    ("go for the {kind} one", "我要{kind}那款"),
                    ("recommend the {kind} item", "帮我挑出{kind}一件"),
                )
            ),
            kind=name,
        )
        inspect = fill(
            rng.choice(
                (
                    ("show how {x} stack up", "先给{x}做个比较"),
                    ("put {x} side by side", "并排比较{x}"),
                    ("compare {x}", "对比{x}"),
                    ("give me a comparison table of {x}", "把{x}列成对比表"),
                    ("show the differences between {x}", "展示{x}的差别"),
                )
            ),
            x=group,
        )
        choose_only = combine(
            fill(
                rng.choice(
                    (
                        ("among {x}, ", "从{x}中"),
                        ("out of {x}, ", "只在{x}之间"),
                        ("considering just {x}, ", "就考虑{x}，"),
                    )
                ),
                x=group,
            ),
            choose,
        )
        details = rng.choice(
            (
                (". Also open the full description for that item", "。还要看它的详情"),
                (" and show me the fabric of the winner", "，再告诉我选出来的是什么材质"),
                (". I'd also like to know what it's made of", "，顺带介绍一下这款的面料"),
                (", then give its price, rating and stock status", "，最后介绍它的价格和库存"),
                (". Open your recommendation so I can see more about it", "。接下来打开推荐款的商品信息"),
                (" and pull up the details of the one you selected", "并显示被选中那款的具体资料"),
                (" and tell me the material and the price of that one", "，顺便说下它多少钱、什么材料"),
                (". Please describe your final choice", "。也说说胜出商品的信息"),
            )
        )
        joined = combine(
            inspect,
            rng.choice(((" and ", "，"), (" and then ", "，然后"), (". After that, ", "。再"))),
            choose,
        )
        if i % 3 == 0:
            yield from bilingual(
                state, combine(prefix, inspect), route, "compare", scope, active=active, criterion=criterion
            )
        for compare, start in ((False, choose_only), (True, joined)):
            for end, show in ((("", ""), False), (details, True)):
                review = ("both" if show else "compare") if compare else ("details" if show else "none")
                yield from bilingual(
                    state,
                    combine(prefix, start, end),
                    route,
                    label,
                    scope,
                    active=active,
                    criterion=criterion,
                    review=review,
                )


def _ellipses(rng, items):
    """Short replies, topic corrections, ordinary searches and edits with a past choice."""
    for i in range(275):
        key, en, zh, *_ = rng.choice(items)
        price = str(rng.randint(32, 177))
        hue = rng.choice(
            (("blue", "蓝色"), ("green", "绿色"), ("brown", "棕色"), ("white", "白色"), ("black", "黑色"))
        )
        inputs = {"p": (en, zh), "c": hue, "a": ("$" + price, price + "美元")}
        for prefix, state, route, goal, other in (
            (
                rng.choice(
                    (
                        (
                            "My budget is {a}. In {c} please. I haven't chosen what to get yet.",
                            "预算{a}，要求{c}，还没说明买什么",
                        ),
                        ("Only {c} ones in stock at most {a}", "只想要现货的{c}，最多{a}"),
                        ("What I want needs to be {c} and below {a}.", "就想买个{c}的，单价不能到{a}"),
                        ("I need something for less than {a} in {c}.", "我想找{c}的东西，低于{a}"),
                        (
                            "At most {a}, must be {c}, and must be available now.",
                            "最高价{a}，{c}现货，类型还没选",
                        ),
                    )
                ),
                "start",
                "current",
                "product",
                {},
            ),
            (
                rng.choice(
                    (
                        ("I was talking about {p} with those requirements", "刚才的条件说的是{p}"),
                        ("That request is for {p}.", "商品类型选{p}"),
                        ("For {p}, keeping those conditions", "保留刚才那些要求，类别是{p}"),
                        ("I'm looking to get {p} actually", "还没说想要的种类，是{p}"),
                    )
                ),
                "product",
                "edit",
                "list",
                {},
            ),
            (
                rng.choice(
                    (
                        (
                            "For the photo, I meant {p}. Preserve my current restrictions",
                            "还是照图搜，条件不改，种类应该是{p}",
                        ),
                        (
                            "Find {p} using the same photo and filters as before",
                            "沿用图片和筛选条件重新找{p}",
                        ),
                        ("The item shown in the image is actually {p}", "图上的其实是{p}，你再按图找找"),
                        (
                            "I wanted {p} — keep that photo and the old budget",
                            "想要的其实是{p}，照片和花费要求不变",
                        ),
                    )
                ),
                "photo",
                "edit",
                "list",
                {},
            ),
            (
                rng.choice(
                    (
                        (
                            "No more photos, new topic: show me {p} in any shade",
                            "不用图片找了，另开一个话题看看{p}，颜色随便",
                        ),
                        (
                            "We're done with the photo. Another thing I need is {p}",
                            "图片任务结束，我另外还要找{p}",
                        ),
                        (
                            "Set my earlier request aside and begin afresh with {p}",
                            "前面看图找的就算结束了，另外看一下{p}",
                        ),
                    )
                ),
                "photo",
                "new",
                "list",
                {},
            ),
            (
                rng.choice(
                    (
                        (
                            "Switch over to {p}, budget and stock and color unchanged",
                            "换到{p}，预算、现货、颜色三项都不变",
                        ),
                        (
                            "Could I get some {p} with all those same filters in effect?",
                            "我还想看下{p}，还是之前的整套标准",
                        ),
                        ("Move every single one of those conditions onto {p}", "接下来搜{p}，条件照搬"),
                    )
                ),
                "list",
                "new",
                "list",
                {"treatment": "carry_filters", "active": rng.choice([x[0] for x in items if x[0] != key])},
            ),
        ):
            yield from bilingual(state, fill(prefix, **inputs), route, goal, **other)
        criterion = rng.choice(("price", "rating"))
        scope = rng.choice(("first_two", "last_two", "page", "outer", "mentioned"))
        compare = instruction(rng, "compare", rng.choice(GROUP[scope]))
        for route, words in (
            (
                "next",
                rng.choice(
                    (
                        ("Jump to the next three. ", "再换三款，然后"),
                        ("One more page, then ", "换到下一页再"),
                        ("More results, ", "换一批只"),
                    )
                ),
            ),
            (
                "edit",
                rng.choice(
                    (
                        (f"Bring the price under ${price}, ", f"先把单价降到低于{price}美元，"),
                        ("Re-run it with only in-stock items. ", "重新筛一下只留现货，"),
                    )
                ),
            ),
            (
                "current",
                rng.choice(
                    (
                        ("Hold on. Just ", "这次先只"),
                        ("Forget the choice. ", "别选了，先"),
                        ("I'd rather ", "先别急着定，"),
                    )
                ),
            ),
        ):
            yield from bilingual(
                "pair", combine(words, compare), route, "compare", scope, active=key, criterion=criterion
            )
        if i % 2 == 0:
            name = rng.choice(("first_two", "last_two", "mentioned", "outer"))
            target = rng.choice(("price", "rating"))
            words = instruction(rng, target, rng.choice(GROUP[name]))
            yield from bilingual(
                "pair",
                combine(("On the next page, ", "翻到下一页后，"), words),
                "next",
                target,
                name,
                active=key,
                criterion=criterion,
            )


def _minimal_pairs(rng, items):
    """Contrast lookup vs retrieval and the direction of an explicitly revised comparison."""
    for i in range(245):
        scope = rng.choice(
            ("former", "latter", "focus", "winner", "mentioned", "first", "last", "middle", "other")
        )
        state = {
            "former": "pair",
            "latter": "pair",
            "winner": "pair",
            "other": "pair",
            "focus": "focus",
        }.get(scope, "list")
        criterion = rng.choice(("price", "rating")) if scope in {"winner", "other"} else ""
        obj = rng.choice(ONE[scope])
        subject = rng.choice(
            (("the cost of ", "售价"), ("the price of ", "标价"), ("the price tag on ", "价格"))
        )
        cost = (subject[0] + obj[0], obj[1] + "的" + subject[1])
        for goal, forms in (
            (
                "details",
                (
                    ("Can you check {cash}?", "帮我查查{cash}"),
                    ("Please look up {cash}", "我想知道{cash}"),
                    ("How high is {cash}?", "{cash}是多少"),
                    ("Can I see {cash} please?", "列一下{cash}吧"),
                    ("Please tell me {cash}", "麻烦告诉我{cash}吧"),
                ),
            ),
            (
                "cheaper",
                (
                    ("Search for other options at less than {cash}", "按低于{cash}的条件另找几个"),
                    ("Find something below {cash}", "能不能找比{cash}低的"),
                    ("Any alternatives that beat {cash}?", "还有什么比{cash}划算的替代品吗"),
                ),
            ),
        ):
            yield from bilingual(
                state, fill(rng.choice(forms), cash=cost), "current", goal, scope, criterion=criterion
            )
    for i in range(160):
        yes = rng.choice(
            (
                ("rating", "评分"),
                ("the average score", "打分"),
                ("buyer reviews", "用户评价"),
                ("the stars", "星级"),
            )
        )
        no = rng.choice(
            (("the price", "价格"), ("price", "价钱"), ("cost", "费用"), ("money saved", "省钱"))
        )
        state = rng.choice(("priority", "pair", "list"))
        for goal, x, y in (("price", no, yes), ("rating", yes, no)):
            wording = rng.choice(
                (
                    ("Choose using {x}. I put that above {y}", "{x}比{y}更要紧，按这个选"),
                    ("I put {x} above {y}", "相比{y}而言我更看重{x}"),
                    ("{x} matters more than {y} here", "这次{x}比{y}重要多了"),
                    ("My priority here is {x} over {y}", "在我看来{x}排在{y}之前"),
                    ("Go with {x}. {y} isn't what counts", "选{x}有优势的，{y}无所谓"),
                    ("{y} is irrelevant. Base this decision on {x}", "{y}没关系，按{x}来决定"),
                )
            )
            yield from bilingual(state, fill(wording, x=x, y=y), "current", goal, "previous")


def _anchors(rng, items):
    """Short references inspect a card unless they answer an open tool question."""
    for n, (ordinal, number) in enumerate(zip(("first", "second", "third"), "一二三"), 1):
        for name in (
            (f"the {ordinal} one", f"第{number}个"),
            (f"{ordinal} item", f"第{number}样"),
            (f"number {n}", f"{n}号"),
            (f"#{n}", f"第{n}款"),
            (f"the {ordinal} option", f"第{number}件"),
            (f"option {n}", f"编号{n}"),
        ):
            for suffix in (("", ""), (" please", "吧"), (" for me", "给我看看")):
                ref = combine(name, suffix)
                for state in ("list", "photo", "pair", "focus"):
                    yield from bilingual(state, ref, "current", "details", "mentioned")
                for goal in ("similar", "cheaper", "details"):
                    yield from bilingual("need_" + goal, ref, "current", goal, "mentioned")

    # The same candidates can be alternatives with or without an explicit priority.
    colors = (("red", "红色"), ("blue", "蓝色"), ("grey", "灰色"), ("white", "白色"), ("black", "黑色"))
    for _ in range(55):
        a, b = rng.sample(colors, 2)
        active = rng.choice(items)[0]
        state = rng.choice(("photo", "list", "pair", "focus"))
        for treatment, pairs in (
            (
                "literal",
                (
                    ("Either {a} or {b} will do", "{a}或者{b}都可以"),
                    ("I'm open to both {a} and {b} but no other shade", "仅限{a}和{b}这两种颜色"),
                    ("Include {a} and {b} equally", "{a}、{b}一块搜吧"),
                ),
            ),
            (
                "backup",
                (
                    ("My preference is {a}, with {b} as a fallback", "优先挑{a}，{b}当备选"),
                    ("Try {a} before falling back to {b}", "先看{a}，没找到再换成{b}"),
                ),
            ),
        ):
            yield from bilingual(
                state, fill(rng.choice(pairs), a=a, b=b), "edit", "list", active=active, treatment=treatment
            )


def examples(group="orders", seed=4903, *, relative=False):
    seen = {}
    rng = Random(seed)
    recipes = {
        "orders": _orders,
        "continuations": _continuations,
        "reuse": lambda rng, items: _reuse(rng, items, relative=relative),
        "programs": _programs,
        "contrasts": _contrasts,
        "minimal": _minimal_pairs,
        "anchors": _anchors,
    }
    recipes.update(revise=_revisions, transitions=_transitions, chains=_chains, ellipses=_ellipses)
    for row in recipes[group](rng, catalog()):
        key = row.state, row.message, row.active, row.criterion, row.waiting, row.photo, row.previous_color
        if key in seen:
            if seen[key] != row:
                raise ValueError(f"Inconsistent labels {row} vs {seen[key]}")
            continue
        seen[key] = row
        yield row
