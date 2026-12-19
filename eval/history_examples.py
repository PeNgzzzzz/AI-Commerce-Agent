"""Learn distance in saved-search order separately from positions on a result page."""

from dataclasses import dataclass
from random import Random

from backend.constraints import Constraints
from backend.context_policy import Context

from .context_examples import combine, fill, instruction
from .intent_examples import TimedTurn, articles
from .retention_examples import BROWSE
from .scheduled_examples import CARDS, GROUPS, ON_PAGE, ProgramTurn


@dataclass(frozen=True)
class SavedTurn(ProgramTurn):
    history: str = ""


@dataclass(frozen=True)
class PageTurn(TimedTurn):
    # Only negative supervision for the saved-search selector.
    history: str = "page"


RANKS = (
    ("previous", ("first", "一"), ("one", "一"), ("1", "1")),
    ("second", ("second", "二"), ("two", "两"), ("2", "2")),
    ("third", ("third", "三"), ("three", "三"), ("3", "3")),
    ("fourth", ("fourth", "四"), ("four", "四"), ("4", "4")),
    ("unknown", ("fifth", "五"), ("five", "五"), ("5", "5")),
    ("unknown", ("sixth", "六"), ("six", "六"), ("6", "6")),
)
ORDERED = (
    ("the {n} most recent category I left", "倒数第{n}个我离开的品类"),
    ("my {n} most recently saved search", "倒数第{n}次存下来的搜索"),
    ("the category from {k} switches back", "往前数{k}个品类的那次筛选"),
    ("the search {k} categories before the current one", "从当前这类往前推{k}类的那份搜索"),
    ("my {n} saved query counting backwards", "从后往前第{n}个已保存的查询"),
    ("the {n} one on my saved searches, newest first", "之前的搜索从新到旧排第{n}位的那个"),
    ("the category I was on {k} changes ago", "前{k}个品类里最早的那类"),
    ("number {d} in recent searches with the latest one first", "倒数第{d}个存下的品类"),
    ("the {n} latest search I set aside", "最近放下的那几类里从新数第{n}项"),
    ("the {n} last search I left", "上{d}个品类"),
    ("the search from {k} topics ago", "{k}次切换以前搜的那类东西"),
)
SPECIAL = {
    "previous": (
        ("the category I was just on", "上一个品类"),
        ("the most recent search I put on hold", "刚才离开的搜索"),
        ("the query immediately before this", "上一次的查询"),
        ("my last saved category", "前一类的筛选"),
    ),
    "second": (
        ("the search before the last one I saved", "上上一个品类"),
        ("the category before the previous category", "上上次的搜索"),
        ("the next-to-last category on hold", "倒数第二个搁下来的搜索"),
        ("the second newest stored search", "上上个种类"),
    ),
    "oldest": (
        ("the earliest search that's still saved", "保存下来的搜索里最早的那次"),
        ("the oldest of the categories on hold", "仍然保留着的最久的品类"),
        ("my least recent saved query", "记下的最早一次查询"),
        ("the earliest of the searches you're keeping for me", "还存着的查询里最老的那份"),
        ("the oldest topic you still have", "目前保留的最早那类"),
    ),
    "unknown": (
        ("one of my saved searches", "之前存的某一个搜索"),
        ("a previous category, but I forget which", "原来一个品类，忘了是哪个"),
        ("some search from before", "之前随便哪一次搜索"),
        ("an old search somewhere in my history", "记录里以前的一次查询"),
        ("the query I used a long time ago", "很久以前的某个搜索"),
        ("a category from at least seven searches ago", "至少七次切换之前的品类"),
    ),
}
RETURN = (
    ("Can you reopen {x} as it was", "麻烦按原样重新打开{x}"),
    ("Could I go back to {x}", "我能不能回到{x}"),
    ("I'd like to pick up {x} again", "我想接着看{x}"),
    ("Show me {x} with all its settings", "恢复{x}，要求全部保留"),
    ("Let's resume {x} please", "再看一下{x}吧"),
    ("Restore {x}", "把{x}调出来"),
    ("Back to {x} now", "现在切回{x}"),
    ("Help me get {x} back on screen", "帮忙把{x}找回来"),
)
ON_CURRENT = (
    ("Open the {n} result from this list", "把列表上的第{n}款展开"),
    ("Can you get details about the {n} one", "看看第{n}个的细节"),
    ("Bring up item {d} on this screen", "我就想看屏幕上第{d}件"),
    ("Back to the {n} option please", "再回去看看第{n}项商品"),
    ("Could we check the {n} product again", "能不能再查一下第{n}个选项"),
    ("Return to my {n} selection on this page", "回到当前这批我选过的第{n}款"),
    ("Look at the {n} card in this saved search", "打开这次查询里的第{n}张卡片"),
    ("Can I see the price of the {n} item", "第{n}个商品的价格是多少"),
)
CONTROLS = (
    ("Which one did you pick last time?", "上回你推荐了哪一个？"),
    ("Repeat the first comparison.", "恢复刚开始对比的那两件。"),
    ("Use my original criterion and choose again", "照最初的标准再给我选一次"),
    ("Reopen the last result I asked you about", "返回上次展开的那件商品"),
    ("Use the earlier price limit, now in blue", "用刚才的限价，现在要蓝色"),
    ("Keep my previous settings but change it to black", "沿用上次的筛选，换成黑色"),
    ("Show another page from this search", "这次搜索给我看下一批"),
    ("Forget all the earlier searches", "清掉之前所有搜索"),
    ("Use the last two items for the comparison", "对比倒数两件"),
    ("Take me back to the last item", "回到最后那件商品"),
    ("More from this category and compare the first two", "这一类再给一批，比较头两款"),
    ("Show me the same filters but raise the limit to $118", "条件不变，单价上调到118美元"),
)


def search_distances(size=192):
    """Show the same ordinal with different memory sizes, including unavailable positions."""
    rng = Random(81467)
    catalog = articles()
    for i in range(size):
        name, *past = rng.sample(catalog, 5)
        mode = rng.choice(BROWSE)
        ctx = Context(
            mode=mode,
            size=3,
            filters=Constraints(subcategories=frozenset({name[0]})),
            topics=tuple((p[0], "", "") for p in past[: i % 5]),
        )
        phrase, selector = rng.choice(RETURN), rng.choice(ORDERED)
        operation = rng.choice(("list", "list", "list", "compare", "details", "rating", "price"))
        tail = ("", "")
        if operation != "list":
            options = CARDS if operation == "details" else GROUPS
            tail = combine(rng.choice(ON_PAGE), instruction(rng, operation, rng.choice(options)))
            tail = (
                tail[0]
                .replace("tops the ratings", "leads the ratings")
                .replace("my wallet", "my finances"),
                tail[1],
            )
        for label, n, k, d in (*RANKS[:4], rng.choice(RANKS[4:])):
            reference = fill(selector, n=n, k=k, d=d)
            if label in SPECIAL and i % 3 == 0:
                reference = rng.choice(SPECIAL[label])
            for text in combine(fill(phrase, x=reference), tail):
                yield SavedTurn(mode, text, "new", operation, treatment="recall", history=label), ctx
        for label in ("oldest", "unknown"):
            for text in combine(fill(phrase, x=rng.choice(SPECIAL[label])), tail):
                yield SavedTurn(mode, text, "new", operation, treatment="recall", history=label), ctx
        current = rng.choice(ON_CURRENT)
        for _, n, k, d in RANKS[:4]:
            for text in fill(current, n=n, k=k, d=d):
                yield PageTurn(mode, text, "current", "details"), ctx
        for text in rng.choice(CONTROLS):
            yield PageTurn(mode, text, "current", "list"), ctx


# Reuse an operation verbatim, changing only whether it applies to the
# visible products or the results of a particular earlier search.
RELATIVE = (
    ("the {n} search back from here", "从现在往回数第{n}次的查询"),
    ("the {n} previous search in order of recency", "之前查过的品类里从最近开始数第{n}个"),
    ("my {n} most recent earlier topic", "刚才搁置的搜索按时间倒序的第{n}条"),
    ("a search from {k} category changes earlier", "往前{k}次换品类时留的那份查询"),
    ("the search we left {k} switches ago", "倒回去{k}类时看到的结果"),
    ("my {n} newest search apart from this one", "不算现在这一类，从近到远第{n}类"),
    ("number {d} on the saved list in reverse time order", "刚才保存的里面从新到旧的第{d}项"),
    ("the category from {k} searches ago", "前面查的那些里面最近的第{n}个品类"),
)
NEAR = (
    (
        ("the category just before this one", "上一类东西"),
        ("the search immediately before the current list", "才关掉的那个搜索"),
        ("the one I put aside most recently", "上回刚换掉的品类"),
    ),
    (
        ("the search before last", "上上次查的那类东西"),
        ("our last but one category on hold", "比上一个品类还早一个的搜索"),
        ("the saved search immediately before the latest saved one", "上次之前那一份查询"),
        ("my second most recent search on hold", "存下来的倒数第二条"),
    ),
)
EXTRA = (
    ("Can we run {x} again with all the settings intact", "按原来的要求重新查{x}"),
    ("Take me to {x} and restore its filters", "回去看{x}，原先的限制都还要"),
    ("Bring up the results of {x} again", "我想把{x}再翻出来看看"),
    ("I could use another look at {x}", "想想还是接着看{x}吧"),
)
VISIBLE = (
    ("Here on this same page, ", "就这次查询的结果，"),
    ("Of the results from the current search, ", "就在正在看的这个品类里，"),
    ("Using the results I am looking at, ", "根据面前显示的这几件，"),
    ("Before I go back to a previous category, ", "切回上个品类之前，先"),
    ("Keep this search open and ", "暂时不回到别的搜索，接着"),
    ("Don't reopen any other search. Just ", "不用恢复前面的任何筛选，就"),
)
CARD_ACTIONS = (
    ("Go back to the {n} item I saw in this search", "回到我刚看过的第{n}件商品"),
    ("Reopen result {d} in this category", "这次查到的第{d}个商品再展开"),
    ("Revisit the {n} listing from this batch", "我想重看当前搜索里的第{n}项结果"),
    ("This time I want to see the {n} one again", "这次再看一下第{n}件的介绍"),
    ("Show the {n} product from the results we have", "这页的第{n}个选项帮我再找出来"),
)


def matched_distances(size=192):
    rng = Random(41393)
    products = articles()
    for i in range(size):
        active, *past = rng.sample(products, 5)
        mode = rng.choice(BROWSE)
        context = Context(
            mode=mode,
            size=3,
            filters=Constraints(subcategories=frozenset({active[0]})),
            topics=tuple((p[0], "", "") for p in past[: i % 5]),
            compared=(1, 3) if mode == "pair" else (),
            focus=2 if mode == "focus" else None,
        )
        request = rng.choice(EXTRA)
        order = rng.choice(RELATIVE)
        op = rng.choice(("compare", "price", "details", "rating"))
        choice = rng.choice(CARDS if op == "details" else GROUPS)
        task = instruction(rng, op, choice)
        task = (
            task[0].replace("tops the ratings", "has the best rating").replace("my wallet", "my finances"),
            task[1],
        )
        follow = combine(rng.choice(ON_PAGE), task)
        for j, (label, n, k, d) in enumerate((*RANKS[:5], ("oldest", None, None, None))):
            if label == "oldest":
                ref = rng.choice(SPECIAL[label])
            elif j < 2 and i % 2:
                ref = rng.choice(NEAR[j])
            else:
                ref = fill(order, n=n, k=k, d=d)
            goal, extra = ("list", ("", "")) if i % 3 == 0 else (op, follow)
            for message in combine(fill(request, x=ref), extra):
                yield SavedTurn(mode, message, "new", goal, treatment="recall", history=label), context
        for prefix in rng.sample(VISIBLE, 2):
            for message in combine(prefix, task):
                yield PageTurn(mode, message, "current", op), context
        card = rng.choice(CARD_ACTIONS)
        for _, n, k, d in RANKS[:4]:
            for message in fill(card, n=n, k=k, d=d):
                yield PageTurn(mode, message, "current", "details"), context


# Keep the requested product, action and search ordinal fixed. The same
# search can be the source of the results or an errand the shopper defers.
SCOPES = (
    (
        ("On {x}, {op}", "用{x}的结果，{op}"),
        ("Before we move to {x}, {op} on this page", "进入{x}之前，先在这页{op}"),
    ),
    (
        ("{op} using the results of {x}", "{op}，用的是{x}的结果"),
        ("{op} on the current set before resuming {x}", "{op}，就在本页，待会儿才回到{x}"),
    ),
    (
        ("{op}. I mean from {x}", "{op}，我是说{x}里的"),
        ("{op} here. Leave {x} for later", "{op}，先只看这次，{x}放到后面"),
    ),
    (
        ("Go back to {x} and {op}", "切回{x}，帮我{op}"),
        ("No need to go back to {x}. Stay here and {op}", "不用切回{x}，留下来{op}"),
    ),
    (
        ("Can you {op} from {x}?", "能不能{op}，商品要从{x}里面找"),
        ("Can you {op} from this page instead of {x}?", "能不能{op}，就在本页，别去{x}"),
    ),
    (
        ("I mean {x}. Please {op}", "我想看{x}，请{op}"),
        ("I mean this page, not {x}. Please {op}", "就说这一页，{x}先不重新搜，麻烦{op}"),
    ),
)
ORDER_PHRASES = (
    ("the category we visited {k} searches back", "前面换过的品类里往回数第{n}类"),
    ("the {n} last product search", "上次往前数的第{n}个品类"),
    ("my {n} most recent saved category", "早先用过的搜索从近到远数第{n}份"),
    ("the search I left {k} changes back", "往前推{k}次切换的那类"),
    ("{d} on the list of earlier categories, most recent first", "已经关掉的查询按时间从晚到早排第{d}条"),
    ("the category from {k} steps back in my searches", "算上刚刚离开的那个，倒数第{n}个品类"),
)
SHORT = (
    (("the previous category", "刚才那个品类"), ("my preceding search", "上一个搜索")),
    (
        ("the saved search before the most recent one", "倒数第二次存的查询"),
        ("my last-but-one search", "上上回查过的品类"),
    ),
)
SINGLE = (
    ("result #1", "第一个结果"),
    ("the second one", "第2件商品"),
    ("option 3", "第三样"),
)
PAIR = (
    ("items one and three", "第一件和第三件"),
    ("the last two", "后两项"),
    ("the first and last results", "最前面和最后面的商品"),
    ("#2 and #1", "第2个和第1个"),
)
TASKS = {
    "details": (("show the details for {x}", "打开{x}的详情"), ("show me {x}", "点开{x}看看")),
    "compare": (
        ("compare {x} please", "对比{x}"),
        ("show the differences between {x}", "看看{x}有什么不同"),
    ),
    "price": (
        ("pick the cheaper of {x}", "看{x}哪个价格低"),
        ("tell me which of {x} costs less", "从{x}中挑个更便宜的"),
    ),
    "rating": (
        ("pick the better reviewed of {x}", "选出{x}里评价高的"),
        ("tell me which of {x} rates higher", "看看{x}哪个评分更高"),
    ),
}


def relative_actions(size=288):
    rng = Random(187142)
    products = articles()
    for i in range(size):
        active, *past = rng.sample(products, 5)
        mode = rng.choice(BROWSE)
        ctx = Context(
            mode=mode,
            size=3,
            filters=Constraints(subcategories=frozenset({active[0]})),
            topics=tuple((p[0], "", "") for p in past[: i % 5]),
            compared=(1, 2) if mode == "pair" else (),
            focus=1 if mode == "focus" else None,
        )
        goal = rng.choice(("details", "compare", "price", "rating"))
        group = rng.choice(CARDS + SINGLE if goal == "details" else GROUPS + PAIR)
        action = fill(rng.choice(TASKS[goal]), x=group)
        restore, stay = rng.choice(SCOPES)
        order = rng.choice(ORDER_PHRASES + RELATIVE)
        addresses = []
        for j, (label, n, k, d) in enumerate(RANKS[:5]):
            ref = rng.choice(SHORT[j]) if j < 2 and i % 2 else fill(order, n=n, k=k, d=d)
            addresses.append((label, ref))
        addresses.append(("oldest", rng.choice(SPECIAL["oldest"])))
        for label, ref in addresses:
            for msg in fill(restore, x=ref, op=action):
                yield SavedTurn(mode, msg, "new", goal, treatment="recall", history=label), ctx
            for msg in fill(stay, x=ref, op=action):
                yield PageTurn(mode, msg, "current", goal), ctx
        for msg in action:
            yield PageTurn(mode, msg, "current", goal), ctx
        for msg in rng.choice(CONTROLS):
            yield PageTurn(mode, msg, "current", "list"), ctx


# Keep the time order and the item number in separate clauses. Replacing
# the ordered searches with products changes what the same ordinal means.
RECENCY = (
    ("Looking at the searches I put aside, newest to oldest, ", "搁下来的查询按从新到旧排，"),
    ("Start with my latest saved search and work back. ", "之前的查询从最近的开始排，"),
    ("Among the categories I left, counting from the most recent, ", "离开的品类从最近开始数，"),
    ("Sort my saved searches by recency. ", "把保存的搜索按时间倒序，"),
    ("Going back from the most recent category on hold, ", "前面那几类从近到远数，"),
    ("Take my earlier searches with the latest first. ", "原先的搜索从新数，"),
    ("In reverse order of when I left each category, ", "我查过的类别往回数，"),
    ("If you count the last search I left as number one, ", "如果刚离开的搜索算第一份，"),
)
ORDINAL = (
    ("reopen the {n} one", "重开第{n}份"),
    ("could you pull number {d} back up", "打开第{d}个"),
    ("I want the {n} one back", "我想回到第{n}个"),
    ("bring up the {n} one again", "恢复第{n}项"),
    ("please open number {d}", "调出第{d}条"),
    ("let's revisit the {n} one", "看第{n}个"),
)
RESULTS = (
    ("In our current list of products, ", "在这次搜索的商品中，"),
    ("Taking just the items on the screen, ", "你现在列出来的几款里，"),
    ("Looking at these options in display order, ", "按这页商品出现的顺序，"),
    ("Staying with the results for this category, ", "接着看这一类的结果，"),
)


def ordered_references(size=192):
    rng = Random(80143)
    products = articles()
    for i in range(size):
        active, *past = rng.sample(products, 5)
        mode = rng.choice(BROWSE)
        ctx = Context(
            mode=mode,
            size=3,
            filters=Constraints(subcategories=frozenset({active[0]})),
            topics=tuple((p[0], "", "") for p in past[: i % 5]),
        )
        lead, page, pick = rng.choice(RECENCY), rng.choice(RESULTS), rng.choice(ORDINAL)
        goal = rng.choice(("list", "list", "details", "compare", "rating", "price"))
        tail = ("", "")
        if goal != "list":
            obj = rng.choice(SINGLE if goal == "details" else PAIR)
            tail = combine((". On those results, ", "。在那里，"), fill(rng.choice(TASKS[goal]), x=obj))
        for label, n, k, d in RANKS[:5]:
            ordinal = fill(pick, n=n, k=k, d=d)
            for msg in combine(lead, ordinal, tail):
                yield SavedTurn(mode, msg, "new", goal, treatment="recall", history=label), ctx
            if label != "unknown":
                for msg in combine(page, ordinal):
                    yield PageTurn(mode, msg, "current", "details"), ctx
