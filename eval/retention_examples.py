"""Contrast edits, resets, temporal references and product descriptions.

Build bilingual demonstrations from the shopping lexicon. Each pair changes
one decision while keeping the wording or the observed context fixed.
"""

from random import Random

from .context_examples import combine, fill
from .policy_examples import catalog
from .topics_examples import EMPTY, TRANSFER, TopicTurn

# Use a handful of common products for joint demonstrations. Generalisation
# to the other articles must come from the same/different and saved relations.
COMMON = {
    "watches",
    "shirts",
    "backpacks",
    "jackets",
    "jeans",
    "scarves",
    "gloves",
    "formal_shoes",
    "sports_shoes",
    "belts",
    "ties",
    "dresses",
    "wallets",
    "socks",
    "earrings",
    "trousers",
    "handbags",
    "caps",
}
PAIRED = {"earrings", "socks", "gloves", "formal_shoes", "sports_shoes", "sandals", "casual_shoes"}
BROWSE = ("pair", "list", "focus")
ACTIVITY = (
    EMPTY,
    ("Something for my brother. ", "买来给弟弟的，"),
    ("I have a trip coming up. ", "过几天要去旅游，"),
    ("For the party, ", "周末聚会上用，"),
    ("Before I forget, ", "趁我还记得，"),
    ("For a present, ", "拿来当礼物，"),
)


def emit(mode, message, route, goal="list", scope="", **fields):
    for part in message:
        yield TopicTurn(mode, part.strip(), route, goal, scope, **fields)


def changes(rng, items):
    """A repeat of an active noun needn't switch topics or imply inheritance."""
    narrow = (
        ("{p} that are available right now, please.", "{p}排除缺货的。"),
        ("With the {p}, hide anything that's sold out.", "{p}只留下有库存的吧。"),
        ("For the {p} I want items in stock only.", "{p}我只要能马上发货的现货。"),
        ("{p}: can we stick to the black ones?", "{p}就看黑的吧。"),
        ("I'd like the {p} to be under ${n}.", "我对{p}的要求是不到{n}美元。"),
        ("Make the maximum for {p} ${n}, inclusive.", "{p}最多能接受{n}美金，{n}也行。"),
        ("Only {p} below ${n}, without the out-of-stock ones.", "{p}只要低于{n}美元的，有货才看。"),
        ("I only want {p} I can get in white.", "{p}就筛成白色的。"),
    )
    release = (
        ("Forget the price cap on the {p}.", "{p}不用再管价格了。"),
        ("Don't restrict the color of the {p} anymore.", "{p}这次颜色无所谓。"),
        ("{p} can be out of stock after all.", "{p}卖光了的也能接受。"),
        ("Remove the filter on stock for the {p}.", "{p}不需要限制库存。"),
        ("Let's do {p} in any color for under ${n}.", "{p}颜色不限，价格控制在{n}美元以内。"),
    )
    another = (
        ("Continue a page further in the {p} results.", "把{p}的结果再往后翻一页。"),
        ("Another batch of {p} at those prices, please.", "这个价钱范围里的{p}换下一组吧。"),
        ("More {p} that meet my requirements, next screen.", "往后看同样符合条件的{p}。"),
        ("Go on to the next page of those {p}.", "接着翻到后面一页{p}。"),
    )
    shared = [x for x in items if x[0] in COMMON]
    for _ in range(528):
        p, other = rng.sample(shared, 2)
        n = str(rng.randrange(39, 180))
        mode = rng.choice(BROWSE)
        prefix = rng.choice(ACTIVITY)
        args = {"p": p[1:3], "n": (n, n)}
        prior = rng.choice(("price", "", "rating"))
        message = combine(prefix, fill(rng.choice(narrow), **args))
        for route, active in (("edit", p[0]), ("new", other[0])):
            yield from emit(mode, message, route, active=active, criterion=prior)
        for route, patterns in (("edit", release), ("next", another)):
            message = combine(prefix, fill(rng.choice(patterns), **args))
            yield from emit(mode, message, route, active=p[0], criterion=prior)


def switches(rng, items):
    """Separate replacement, recalling revised filters, and named transfer."""
    independent = (
        (
            "first",
            (
                "Search for {b} under ${n}, independently of the {a}.",
                "搜一下{n}美元以下的{b}，不参照{a}的要求。",
            ),
        ),
        ("last", ("Pause the {a} for a bit and search for black {b}.", "先不管{a}的事了，搜搜黑色的{b}。")),
        ("last", ("Enough of the {a}. I also want {b} in stock.", "{a}先不买了。接着看有库存的{b}。")),
        (
            "first",
            (
                "Now look for {b}, don't copy anything from my {a} search.",
                "现在要{b}，原先{a}的条件都不要套用。",
            ),
        ),
        (
            "last",
            (
                "Forget what I said about {a}. Are there any {b} below ${n}?",
                "先把{a}的条件全忘了，查查看有没有低于{n}美元的{b}？",
            ),
        ),
        (
            "first",
            ("I want white {b}; the {a} can wait till next week.", "想选点白{b}，至于{a}就留到以后再看。"),
        ),
    )
    saved = (
        (
            "Open the {b} results again, including the price adjustment I made.",
            "调出上次的{b}，后来调整过的价格条件也要算上。",
        ),
        ("Can we pick up where I finished shopping for {b}?", "接回前头没找完的{b}好吗？"),
        (
            "Do you remember my earlier {b} requirements? Run that search again.",
            "之前提到的{b}还记得吗？把那个搜索再做一遍。",
        ),
        (
            "Bring the {b} back with my updated limit and all their other conditions.",
            "再搜原先的{b}，按改完的预算及其余所有条件。",
        ),
        (
            "Go back to the {b} as I last had them after the color change.",
            "调回{b}改过颜色之后的搜索条件吧。",
        ),
        (
            "Resume the search for {b} exactly as it ended, not the initial settings.",
            "回到当时的{b}，条件按最终定的来。",
        ),
        (
            "Remember our {b} at the start? I'd like to see those results again.",
            "开始时咱不是看过{b}吗？就照着那会儿的要求重新查一下。",
        ),
        (
            "Find my old {b} with those filters, only make them black now.",
            "把最早的{b}再找出来，唯独颜色改黑。",
        ),
    )
    copy = (
        ("last", ("Keep just the {x} from {a} when you find {b}.", "按{a}那边的{x}查{b}，其他都不带。")),
        ("first", ("For {b} take only the {x} from our {a}.", "{b}的{x}用找{a}时定的，别的不要。")),
        ("first", ("Show {b}, bringing across the {x} I set for {a}.", "搜搜{b}，{x}参考之前那批{a}。")),
        ("last", ("From the {a} I need the {x} carried over to {b}.", "{a}用过的{x}请带到{b}里。")),
        ("last", ("Like the {a} in terms of {x}. Show me {b} now.", "和{a}一样的{x}，这次想找{b}。")),
    )
    items = [x for x in items if x[0] in COMMON]
    for idx in range(704):
        a, b, c = rng.sample(items, 3)
        mode = rng.choice(BROWSE)
        n = str(rng.randrange(36, 190))
        args = {"a": a[1:3], "b": b[1:3], "n": (n, n)}
        prior = rng.choice(("price", "", "rating"))
        fields = {"active": a[0], "criterion": prior, "saved": b[0] if idx % 3 else c[0]}
        entry = rng.choice(ACTIVITY)
        target, pattern = rng.choice(independent)
        yield from emit(
            mode,
            combine(entry, fill(pattern, **args)),
            "new",
            treatment="redirect",
            target=target,
            **fields,
        )
        yield from emit(
            mode, combine(entry, fill(rng.choice(saved), **args)), "new", treatment="recall", **fields
        )
        if idx % 2:
            fields.update(active=c[0], saved=a[0])
        target, pattern = rng.choice(copy)
        for treatment in rng.sample([k for k in TRANSFER if k != "carry_filters"], 2):
            words = fill(pattern, x=rng.choice(TRANSFER[treatment]), **args)
            yield from emit(
                mode, combine(entry, words), "new", treatment=treatment, target=target, **fields
            )


RANKS = (
    ("first", "第一", "one", "一", "1"),
    ("second", "第二", "two", "二", "2"),
    ("third", "第三", "three", "三", "3"),
)


def explicit(rng, items):
    """Physical pairs and pairs of listings are different things."""
    descriptions = (
        ("What are the specs of {x}?", "能说下{x}的具体参数吗？"),
        ("Zoom in on {x} for me.", "放大看看{x}的介绍吧。"),
        ("What can you tell me about {x} in detail?", "详细说说{x}是什么样的？"),
        ("May I see the product page for {x}?", "打开一下{x}的商品信息。"),
        ("Let me have a close look at {x}.", "想仔细看一看{x}这项。"),
    )
    comparisons = (
        ("Show how {x} differ before we choose.", "先看看{x}的区别再说。"),
        ("Set {x} side by side to start with.", "先把{x}放一起做对比。"),
        ("Can I see a comparison for {x} first?", "先帮我对比下{x}行吗？"),
        ("Let's go over the differences between {x}.", "请介绍一下{x}有什么不同。"),
        ("Compare {x}, keeping that order.", "比较{x}，顺序别变。"),
    )
    picks = {
        "rating": (
            ("Out of {x}, pick whichever scored higher.", "{x}里选评价更高的那个。"),
            ("Select the one with better reviews from {x} first.", "先从{x}里选评分高的。"),
            ("Which of {x} gets the best ratings?", "{x}里口碑最好的哪一个？"),
        ),
        "price": (
            ("Start by picking whichever of {x} costs less.", "先在{x}中挑更实惠的那款。"),
            ("Could you select the cheaper option between {x}?", "帮我在{x}里挑便宜的？"),
            ("From {x}, I'd take the one that saves more money.", "{x}要省钱的话选哪个。"),
        ),
    }
    pairs = [p for p in items if p[0] in PAIRED]
    for i in range(760):
        key, en, zh, *_ = rng.choice(pairs if i % 2 else items)
        unit = ("pair of ", rng.choice(("副", "双", "款"))) if key in PAIRED else ("", "款")
        a, b = rng.sample(RANKS, 2)
        lead = rng.choice(ACTIVITY)
        mode = rng.choice(BROWSE)
        fields = {"active": key, "criterion": rng.choice(("", "rating", "price"))}
        one = (f"the {a[0]} {unit[0]}{en}", f"{a[1]}{unit[1]}{zh}")
        group = rng.choice(
            (
                (f"{en} {a[2]} and {b[2]}", f"{zh}{a[3]}和{zh}{b[3]}"),
                (f"the {en} in slots {a[4]} and {b[4]}", f"{zh}的{a[4]}号与{b[4]}号"),
                (f"the {a[0]} and {b[0]} {unit[0]}{en}", f"{a[1]}{unit[1]}跟{b[1]}{unit[1]}{zh}"),
                (f"{en} #{a[4]} and #{b[4]}", f"排在{a[1]}和{b[1]}的{zh}"),
                (f"{a[2]} and {b[2]} from these {en}", f"{zh}里面第{a[4]}和第{b[4]}个"),
            )
        )
        goal = rng.choice(tuple(picks))
        for action, patterns, x in (
            ("details", descriptions, one),
            ("compare", comparisons, group),
            (goal, picks[goal], group),
        ):
            words = combine(lead, fill(rng.choice(patterns), x=x))
            yield from emit(mode, words, "current", action, "mentioned", **fields)


def references(rng, items):
    """Show an object from a past decision, even when the noun mentions a criterion."""
    labels = {
        "winner": (
            ("the {p} you chose for the price", "当时因为价格选中的那款{p}"),
            ("the {p} picked on ratings", "你参考评价选出来的{p}"),
            ("the {p} you went for", "上次看中的那件{p}"),
            ("the {p} that beat the other option", "之前赢了的那款{p}"),
            ("your winning {p} from earlier", "前一轮定下来的{p}"),
            ("the {p} you thought was the better deal", "你刚刚认为更划算的{p}"),
            ("that {p} selection of yours", "你已经选定的{p}"),
        ),
        "passed": (
            ("the {p} that lost out on price", "因价格而被淘汰的{p}"),
            ("the {p} we turned down", "二选一之后我们放弃的{p}"),
            ("the {p} you skipped over", "上轮选的时候跳过的{p}"),
            ("the {p} that didn't make the cut", "没入选的{p}"),
            ("the {p} that lost to the one you picked", "输给你推荐款的那个{p}"),
            ("the rejected {p} from that decision", "你之前淘汰的那件{p}"),
            ("the {p} you set aside when choosing", "挑完后被留在一旁的{p}"),
        ),
    }
    templates = (
        ("Please bring up the product info for {x}.", "能把{x}的资料拿给我看看吗？"),
        ("Can I see the description of {x} as well?", "能再看看{x}的商品描述吗？"),
        ("Tell me all about {x}.", "介绍一下{x}的详情。"),
        ("Show {x} in more detail.", "想详细了解{x}。"),
        ("I'd like to look into {x}.", "请展示一下{x}。"),
        ("Take me to the page for {x}.", "给我打开{x}的详情页。"),
    )
    for _ in range(578):
        key, en, zh, *_ = rng.choice(items)
        frame = rng.choice(templates)
        criterion = rng.choice(("rating", "price"))
        for scope, options in labels.items():
            x = fill(rng.choice(options), p=(en, zh))
            yield from emit(
                "pair", fill(frame, x=x), "current", "details", scope, active=key, criterion=criterion
            )


def timelines(rng, items):
    """Age of the criterion and age of the shortlist can be varied independently."""
    which = {
        "pair": (
            ("these {p} we just compared", "这次才比较的那几款{p}"),
            ("the pair in front of us", "眼前这对"),
            ("this side-by-side here", "目前比较的这两件"),
            ("the latest {p} comparison", "刚刚对照的{p}"),
        ),
        "opening": (
            ("the {p} we put up against each other at the beginning", "开头放在一起比的{p}"),
            ("the ones we compared the very first time", "最早比较过的那几个"),
            ("our original comparison, in that order", "第一回比较的那组，顺序按当时的来"),
            ("the items in the earliest comparison", "头一轮对比的那两项"),
        ),
        "selection": (
            ("the set we decided between", "前面选的时候考虑过的这一组"),
            ("the {p} you weighed up when picking a winner", "上次选赢家时参考的{p}"),
            ("the options you judged on the last decision", "上次做决定用的那几项"),
            ("the choices behind that pick", "当时做选择的那个范围"),
        ),
        "mentioned": (
            ("the {p} numbered 3 and 1", "第3和第1项{p}"),
            ("options two and three", "二号和三号"),
            ("the second and first {p}", "排第二和第一的{p}"),
            ("#3 and #2", "3号跟2号"),
        ),
        "page": (
            ("this entire page of {p}", "这页{p}全体"),
            ("all three of the {p} on screen", "屏幕上全部三款{p}"),
            ("everything listed here", "眼前的所有结果"),
        ),
    }
    decisions = {
        "switch": (
            ("decide using the other priority this time", "这次按另一条标准来选"),
            ("pick by reversing what mattered on my last choice", "和上次的选择换个侧重点做决定"),
            ("choose on a different basis from last time", "换掉刚才挑选的依据来挑一个"),
            ("let's switch from our last criterion when we decide", "跟上回换一个标准来做决定"),
            ("go for the opposite of our previous preference", "按上次取舍的另一项偏好帮我定"),
        ),
        "reuse": (
            ("apply my most recent {p} preference to decide", "按照上次选{p}时的偏好做决定"),
            ("make up your mind the same way you did before", "照上次选择的方式做决定"),
            ("pick just as on the last occasion", "按上一轮的取舍方式挑一件"),
            ("do what you did with the last decision", "跟之前选的标准一致再来一次"),
            ("choose using the priority from my last pick", "用上回挑选时的依据选个出来"),
        ),
        "original": (
            ("choose as you did when we first started with {p}", "照我们起先挑{p}时的依据来决定"),
            ("use the way I decided right at the beginning", "按一开始的偏好给我选"),
            ("remember my initial {p} preference and apply it", "就按当初第一回挑{p}的标准选一个"),
            ("base your pick on the very earliest choice I made", "按照我头一次做选择的依据来挑"),
            ("go by the first priority I ever gave you", "请按起初给你的那项优先条件来定"),
        ),
    }
    follow = (
        (" and tell me about the one you select", "再介绍一下挑出的那件"),
        (", then open the winner's page", "然后打开胜者的商品信息"),
        (", and show the details for that choice", "然后展示所选那一件的详情"),
    )
    for i in range(764):
        key, en, zh, *_ = rng.choice(items)
        fields = {"active": key, "criterion": rng.choice(("price", "rating"))}
        scope = rng.choice(tuple(which))
        options = fill(rng.choice(which[scope]), p=(en, zh))
        suffix = rng.choice(follow) if i % 3 == 0 else EMPTY
        review = "details" if suffix != EMPTY else "none"
        framing = rng.choice(
            (
                ("Given {x}, {d}", "请在{x}里，{d}"),
                ("Thinking of {x}, can you {d}", "就{x}而言，能帮我{d}吗"),
                ("Let's take {x} and {d}", "范围是{x}，{d}"),
            )
        )
        for goal, times in decisions.items():
            words = fill(framing, x=options, d=fill(rng.choice(times), p=(en, zh)))
            yield from emit("pair", combine(words, suffix), "current", goal, scope, review=review, **fields)
        if i % 2:
            frame = rng.choice(
                (
                    ("Go over the differences again for {x}.", "再比较一下{x}的区别。"),
                    ("Repeat the comparison for {x}.", "重新对比一下{x}吧。"),
                    ("Show me {x} side by side again.", "再来一次并排对比，范围就是{x}。"),
                )
            )
            yield from emit("pair", fill(frame, x=options), "current", "compare", scope, **fields)


def three_names(rng, items):
    """Three nouns can request one new search, a saved search, or a basket.

    Keep articles in mention order in both languages. The location of a
    shopping verb or a parenthesis changes the label, not the article order.
    """
    start = {
        "first": (
            ("Right now show me {a}. Both {b} and {c} can wait.", "现在要查{a}，{b}和{c}两个先搁着吧。"),
            (
                "Start fresh with {a}, leaving the {b} and the {c} to one side.",
                "重新找一批{a}，先把{b}和{c}放在旁边。",
            ),
            (
                "All I need is {a} for now. I've put {b} and {c} on hold.",
                "目前只要{a}。我把{b}跟{c}都暂时搁置了。",
            ),
            (
                "It's time to find {a}. Postpone both the {b} and the {c} please.",
                "该买{a}了，{b}和{c}之后再说吧。",
            ),
        ),
        "middle": (
            (
                "The {a} can wait. Let's shop for {b}, and save {c} for later.",
                "{a}暂缓，先找{b}，{c}过阵子再买。",
            ),
            (
                "Enough about {a}. I'll take a look at {b} before going on to {c}.",
                "{a}就此打住，这次要看{b}，{c}过会儿再说。",
            ),
            (
                "Set the {a} aside and show me {b}. The {c} are for tomorrow.",
                "先放下{a}来看看{b}，{c}明天再查。",
            ),
            (
                "I'm done with the {a}. Find me {b} now and forget about {c} for a while.",
                "{a}先到这，现在帮我查{b}，至于{c}过几天再考虑。",
            ),
        ),
        "last": (
            (
                "Leave the {a} and the {b} aside for now. I'd like to see {c}.",
                "{a}和{b}都先放着吧，我想看看{c}。",
            ),
            (
                "Enough about {a} and {b}. Let's go shopping for {c} instead.",
                "{a}跟{b}都先算了，改成找{c}吧。",
            ),
            (
                "We can save {a} and {b} for later. Start over with {c}.",
                "{a}还有{b}改天再聊，另外查一下{c}。",
            ),
            (
                "Pause both searches for {a} and {b}, and find some {c}.",
                "把{a}、{b}两件都暂缓，搜一下{c}。",
            ),
        ),
    }
    recall = {
        "first": (
            (
                "Can we go back to {a}? {b} and {c} will have to wait.",
                "能接着找之前的{a}吗？{b}和{c}稍后再看。",
            ),
            (
                "Restore my filters for {a}. I've had enough of {b} and {c}.",
                "恢复我搜{a}时的条件。{b}和{c}都看够了。",
            ),
        ),
        "middle": (
            (
                "Set aside the {a}. Go back to our {b} search before we look at {c}.",
                "先搁下{a}，恢复上回搜过的{b}，晚点再说{c}。",
            ),
            (
                "We're done with {a}. Resume shopping for {b}. The {c} can wait.",
                "{a}先到这。接回以前的{b}，{c}以后再说。",
            ),
        ),
        "last": (
            (
                "Let's pause both {a} and {b} and revisit our last search for {c}.",
                "先放放{a}跟{b}，回去重新搜原先的{c}。",
            ),
            (
                "The {a} and {b} can wait. Bring back the same {c} as before.",
                "{a}和{b}先不买了。按先前的条件再找{c}。",
            ),
        ),
    }
    together = (
        ("I'd like {a}, {b} and {c} for ${n} in all.", "想买{a}、{b}和{c}，三件合计{n}美元。"),
        ("I need {a} and {b} plus {c}, within a total of ${n}.", "要{a}和{b}再加个{c}，总预算{n}美金。"),
        (
            "Combine {a}, {b} and {c} into a set, under ${n} together.",
            "用{a}、{b}跟{c}配一套，一共不超过{n}美元。",
        ),
        (
            "I'd like one each of {a}, {b} and {c}. Total budget ${n}.",
            "{a}、{b}、{c}各来一件，合起来{n}美元以内。",
        ),
    )
    items = [row for row in items if row[0] in COMMON]
    # Vary the saved search independently. In particular a request to
    # reopen an evicted search must still reach the missing-source check.
    memory = Random(6851)
    for i in range(720):
        a, b, c = rng.sample(items, 3)
        money = str(rng.randrange(225, 442))
        args = {"a": a[1:3], "b": b[1:3], "c": c[1:3], "n": (money, money)}
        state = rng.choice(BROWSE)
        lead = rng.choice(ACTIVITY)
        target = ("first", "middle", "last")[i % 3]
        requested = (a, b, c)[i % 3][0]
        active = rng.choice([x[0] for x in (a, b, c) if x[0] != requested])
        inactive = [x[0] for x in (a, b, c) if x[0] != active]
        history = {
            "active": active,
            "saved": memory.choice(["", *inactive]),
            "criterion": rng.choice(("price", "", "rating")),
        }
        for treatment, frames in (("redirect", start), ("recall", recall)):
            words = combine(lead, fill(rng.choice(frames[target]), **args))
            yield from emit(state, words, "new", treatment=treatment, target=target, **history)
        basket = combine(lead, fill(rng.choice(together), **args))
        yield from emit(state, basket, "new", "bundle", **history)


def retention_batches():
    rng = Random(78497)
    items = catalog()
    for generate in (changes, switches, explicit, references, timelines, three_names):
        yield "retention/" + generate.__name__, list(dict.fromkeys(generate(rng, items)))
