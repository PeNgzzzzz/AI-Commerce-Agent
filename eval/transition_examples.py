"""Paired page instructions and switches with the shopping action held fixed."""

from random import Random

from .context_examples import combine, fill
from .intent_examples import articles
from .review_examples import JOINS, OPEN_PICK, PAIRS, PICK, SHORT_PICK
from .review_examples import Instruction as Turn
from .role_examples import ROLES
from .scheduled_examples import postponed_searches

# The same words for paging, history and comparisons can occur in either
# member of a pair. Only their timing changes.
PAGES = (
    (
        ("Stay on this page for now and ", "暂时留在当前页，"),
        ("Move to the next page and ", "切到下一页，"),
    ),
    (
        ("Before you show me more results, ", "在显示更多结果之前，"),
        ("Once you've got more results, ", "显示更多结果后，"),
    ),
    (
        ("While we're on the same list, ", "趁还在同一页，"),
        ("On the next list of results, ", "到了下一批结果再"),
    ),
    (("From these options please ", "从眼前这些选项里，"), ("From the next set please ", "从下一组里，")),
    (("No need to turn the page. ", "不需要翻页，"), ("Turn the page first. ", "先翻页，再")),
    (
        ("Stick to the results on screen. ", "就用屏幕上这批商品，"),
        ("Show a new page of results and ", "再显示一页结果并"),
    ),
    (("Let's stay here. ", "我们还看这一批。"), ("Let's go on to the next page. ", "我们往后翻一页。")),
    (
        ("Before moving to the next page, ", "先别去下一页，"),
        ("After moving to the next page, ", "等去到下一页，"),
    ),
    (("On the page we already have, ", "用现成的页面，"), ("On the following page, ", "用后面一页，")),
    (
        ("Keep the page we're viewing. ", "当前这一页先别动，"),
        ("Load another page for me and ", "再加载一页，然后"),
    ),
    (("With these results ", "就这份结果，"), ("With the next results ", "换到接下来的结果，")),
    (
        ("No more pages for now. Please ", "暂时不要更多商品，请"),
        ("More choices please. Then ", "再来一批可选商品，然后"),
    ),
    (("", ""), ("Show me more, then ", "换一批，接下去")),
)
OPEN = (
    ("show me all the information you have for {a}", "把{a}的资料都拿来看看"),
    ("expand {a}", "点开{a}"),
    ("what can you tell me about {a}?", "{a}有什么特点，能介绍吗？"),
    ("bring up {a} so I can have a good look", "调出{a}给我瞧瞧"),
    ("pull up all the information on {a}", "把{a}的信息展开一下"),
    ("I'd like to know everything about {a}", "想听听{a}的详细介绍"),
    ("can we have a closer look at {a}?", "咱们能仔细看看{a}吗？"),
    ("open the full entry for {a}", "进入{a}的商品页"),
    ("take me to {a}", "给我看看{a}"),
    ("give me the details for {a}", "帮我看看{a}具体的详情"),
    ("could I read about {a}?", "请问{a}怎么样？详细讲讲"),
    ("show me {a} by itself", "单独展示{a}"),
)
TABLE = (
    ("put {a} and {b} in a side-by-side table", "并列看看{a}跟{b}"),
    ("compare {a} against {b}", "{a}和{b}做下比较"),
    ("list the differences between {a} and {b}", "列出{a}与{b}的差异"),
    ("tell me how {a} measures up to {b}", "拿{a}跟{b}比比"),
    ("I want to see {a} next to {b}", "我想对比下{a}还有{b}"),
    ("what sets {a} apart from {b}?", "{a}相比{b}有什么不同？"),
    ("can I see a comparison for {a} and {b}?", "给我做个{a}和{b}的对比表好吗？"),
)
DECIDE = {
    "price": (
        ("get me whichever costs less out of {a} and {b}", "帮我选{a}跟{b}里不那么贵的"),
        ("between {a} and {b} I'd take the less costly item", "{a}跟{b}我想挑花钱少的那个"),
        ("please select the cheaper of {a} and {b}", "请从{a}和{b}里定个比较便宜的"),
        ("pick the lower price between {a} and {b}", "给我从{a}和{b}选少花点钱的"),
        ("which of {a} or {b} saves more? Choose it", "{a}或{b}哪个比较划算？选标价低的"),
        ("recommend one of {a} and {b} using lowest price", "按最低价在{a}和{b}中推荐一款"),
    ),
    "rating": (
        ("of {a} and {b} recommend the one people rated higher", "{a}与{b}里推荐买家打分高的一件"),
        ("choose by rating between {a} and {b}", "{a}跟{b}帮我按口碑打分挑一个"),
        ("I want whichever has more stars of {a} and {b}", "{a}和{b}我想要星数高的那个"),
        ("select the better reviewed item out of {a} and {b}", "请从{a}和{b}选用户评价好些的"),
        ("which has the higher score, {a} or {b}? Pick that", "{a}和{b}里哪个评分高我就挑哪个"),
        ("for {a} and {b} use the highest customer rating", "{a}和{b}想挑更受好评的，你替我选一下"),
    ),
    "unsure": (
        ("choose one of {a} and {b} for me", "{a}和{b}帮我挑一个"),
        ("which is the best, {a} or {b}?", "{a}和{b}哪件适合我？"),
        ("recommend either {a} or {b}", "从{a}跟{b}之间给我推荐个"),
        ("between {a} and {b}, which should I take?", "{a}与{b}我最好定哪一个？"),
    ),
}
LINKS = ((". Then ", "。接下来"), (". On that list, ", "。再在那张表里"), (", and please ", "，麻烦顺便"))
MODES = ("list", "pair", "focus")


def cards(rng):
    a, b = rng.sample(range(3), 2)
    template = rng.choice(
        (
            ("#{n}", "第{n}款"),
            ("item #{n}", "第{n}个"),
            ("number {n}", "第{n}号"),
            ("the {k} option", "第{k}件"),
            ("the {k} result", "第{k}条结果"),
            ("product {n}", "第{n}件商品"),
            ("the {k} item", "第{k}个商品"),
        )
    )
    return tuple(
        fill(template, n=(n + 1, n + 1), k=(("first", "second", "third")[n], "一二三"[n])) for n in (a, b)
    )


def actions(rng):
    a, b = cards(rng)
    yield "details", fill(rng.choice(OPEN), a=a)
    yield "compare", fill(rng.choice(TABLE), a=a, b=b)
    for goal, options in DECIDE.items():
        yield goal, fill(rng.choice(options), a=a, b=b)


def pages(size=300):
    """Compare the same card operations before and after paging."""
    rng = Random(62041)
    for _ in range(size):
        mode, pair = rng.choice(MODES), rng.choice(PAGES)
        for goal, words in actions(rng):
            for where, lead in zip(("current", "next"), pair, strict=True):
                for text in combine(lead, words):
                    yield Turn(mode, text, goal, location=where)


REPEAT = (
    ("go over that comparison another time", "再看一遍之前的对比"),
    ("would you compare those same items again?", "能把它们再比较一遍吗？"),
    ("run a new comparison on this pair", "重新给这两个做个比较"),
    ("let me see these two side by side once more", "再展示一次这俩的并排比较"),
    ("do the comparison again", "把对比重新来一回"),
    ("give me a second look at that comparison", "让我再瞧一眼那份对照表"),
    ("repeat the comparison", "重复做一下比较"),
    ("let's have one more comparison of that pair", "还想再比较一下这两件"),
)
NO_REPEAT = (
    ("no need to repeat the comparison", "对比就不必重复了"),
    ("skip a new comparison", "省去重新对比"),
    ("use the comparison I already have", "照着已有的比较结果就行"),
    ("don't compare them again", "别再比第二次了"),
)


def prior_pairs(size=192):
    rng = Random(14381)
    for i in range(size):
        goal = ("price", "rating")[i % 2]
        pair = rng.choice(PAIRS)
        decision = rng.choice(SHORT_PICK[goal]) if i % 4 < 2 else fill(rng.choice(PICK[goal]), x=pair)
        end = rng.choice(OPEN_PICK) if i % 3 == 1 else ("", "")
        prefix = combine(("As for ", "就"), pair, (", ", "，")) if i % 4 < 2 else ("", "")
        join = rng.choice(JOINS)
        for review, words in (
            (False, ("", "")),
            (False, combine(rng.choice(NO_REPEAT), join)),
            (True, combine(rng.choice(REPEAT), join)),
        ):
            steps = ("none", "compare", "details", "both")[int(review) + 2 * bool(end[0])]
            for text in combine(prefix, words, decision, end):
                yield Turn("pair", text, goal, steps, "pair")


FOCUS = (
    (
        ("This time I'm looking for {a}. ", "这轮需要的是{a}。"),
        ("Find me {a}. ", "帮我找{a}。"),
        ("Let me see {a} for now. ", "我打算先看{a}。"),
    ),
    (
        ("{a} only, please. {b} and {c} can wait. ", "现在只搜{a}。{b}和{c}晚点再说。"),
        ("I'm after {a}. I'll revisit {b} later, and {c} too. ", "我想看{a}。过会儿再回去看{b}和{c}。"),
        ("We'll shop for {a} before dealing with {b} or {c}. ", "先挑{a}，{b}和{c}不着急。"),
    ),
    (
        ("Leave {b} for tomorrow. Pull up {a} and put {c} aside. ", "{b}明天再看，查{a}，{c}搁一下。"),
        (
            "I'll get back to {b} in a bit. Show {a} before we revisit {c}. ",
            "一会儿再回去挑{b}。给我看{a}，然后有空再去看{c}。",
        ),
        ("I can put off {b}. Take me to {a}. Hold off on {c} too. ", "{b}缓缓，带我去找{a}，{c}也不急。"),
    ),
    (
        ("Set {b} and {c} aside, just show {a}. ", "先不看{b}和{c}，只查{a}。"),
        ("Before we do more about {b} and {c}, look for {a}. ", "接着看{b}、{c}之前，先帮我查{a}。"),
        ("I'd pass on {b} and {c}. Can you help me find {a}? ", "{b}和{c}先算了。能帮我看看{a}吗？"),
    ),
)
RESUME = (
    ("Use the complete set of filters I had for it on my last visit", "恢复我上回看时的全套条件"),
    ("Restore its search from before in full", "把之前那份查询完整找回来"),
    ("Can you put that search back exactly as it was?", "能把当时的搜索照原样放回来吗？"),
    ("Keep all the filters I left there", "保留那一页上回的全部筛选"),
    ("Take me back to the previous results just as I left them", "带我回到原来那批结果，所有要求照旧"),
    ("I'd like to continue with the same settings as last time", "上次的条件全带上，接着逛"),
    ("Load the saved conditions for this category", "这个品类就用先前存下来的条件"),
    ("Go back to the way it was filtered for me earlier", "还照上回给我筛选的样子来"),
)
FRESH = (
    ("I'll start over and set just a limit of {p}", "重新开始，只定个{p}的上限"),
    ("New search with a maximum of {p} and nothing else", "全新查询，除了最高{p}没别的要求"),
    ("Clear the old settings for this. Now I can spend up to {p}", "先清除原来所有设置，现在只要不超过{p}"),
    ("Begin from scratch with only a new budget of {p}", "从头找，只有一个新预算{p}"),
    ("Please make this a fresh search without the earlier constraints", "另开一页，不继承旧限制"),
    ("Give me a separate selection without using the old search", "单独帮我搜，不沿用之前的搜索"),
    ("No saved conditions please. I'd like to start again", "不要带回保存着的条件，重新来"),
    ("I'd like a completely new search", "要全新的一次搜索"),
)
FIELDS = (
    ("Just the budget we saved on that page", "只用那一页上次保存的价格限制"),
    ("Take only the current price limit across", "只把现在的限价转过去"),
    ("Keep the color from the page we're on", "沿用当前结果的颜色"),
    ("All I want kept is that category's last stock filter", "仅留该类上回的库存条件"),
)


def switches(size=264):
    """Changing the way back to a category must preserve the operation on it."""
    rng = Random(26223)
    names = articles()
    for i in range(size):
        selected, other, last = rng.sample(names, 3)
        n = rng.randrange(29, 165)
        mode = rng.choice(MODES)
        slot = i % len(FOCUS)
        target = ROLES[slot - 1] if slot else ""
        subject = fill(rng.choice(FOCUS[slot]), a=selected[1:], b=other[1:], c=last[1:])
        lead = [
            ("recall", rng.choice(RESUME)),
            ("redirect", fill(rng.choice(FRESH), p=(f"${n}", f"{n}美元"))),
        ]
        if i % 4 == 0:
            lead.append(("other", rng.choice(FIELDS)))
        available = list(actions(rng))
        for goal, op in [
            ("list", ("", "")),
            available[i % len(available)],
            available[(i + 2) % len(available)],
        ]:
            link = combine(rng.choice(LINKS), op) if goal != "list" else op
            for location, commands in lead:
                for text in combine(subject, commands, link):
                    yield Turn(mode, text, goal, location=location, target=target)


REOPEN = (
    ("Reopen the {r} saved search, counting from the newest down", "从新往旧数，恢复第{r}个已存的查询"),
    ("Go back to the {r} search counting from the last one we left", "上回切走的那页算起，回到第{r}次搜索"),
    ("Ignore this page and take the {r} prior search by recency", "这页除外，从近到远回到第{r}份搜索"),
    ("Give me back the {r} of my earlier searches in reverse time order", "先前的搜索倒着排，恢复第{r}条"),
    (
        "Among searches on hold I'd like the {r}, most recent at the top",
        "只看暂停的那些查询，最新放上面，继续第{r}个",
    ),
    (
        "From the last search I closed count back to the {r} and resume it",
        "从最后关闭的往前找到第{r}次查询，接着找",
    ),
    (
        "Order inactive searches by recency. Bring up the {r} search",
        "不含当前的，找回最近看过的第{r}个搜索",
    ),
)
LATER = (
    ("On the page I'm about to specify, ", "在接下来要说的那页，"),
    ("From an earlier search please ", "拿之前某次的结果帮我"),
    ("On a list you saved, ", "请用你存过的那张清单，"),
    ("When you get that page back, ", "待会儿页面恢复后，"),
)


def saved_pages(size=384):
    """Hold card positions fixed as the address moves to either end."""
    rng = Random(57021)
    for i in range(size):
        n = i % 4
        rank = (
            (str(n + 1) + ("st", "nd", "rd", "th")[n], str(n + 1))
            if i % 8 >= 4
            else (("first", "second", "third", "fourth")[n], "一二三四"[n])
        )
        where = fill(rng.choice(REOPEN), r=rank)
        mode = rng.choice(MODES)
        action = list(actions(rng))
        for goal, op in [action[i % 5], action[(i + 2) % 5]]:
            for address, words in (
                ("first", combine(where, rng.choice(LINKS), op)),
                ("last", combine(rng.choice(LATER), op, (". ", "。"), where)),
            ):
                for text in words:
                    yield Turn(mode, text, goal, location="history", address=address)


# The page can also be specified after the operation. These use the same
# card references, so a classifier cannot identify the page by the numbers.
PAGE_SUFFIXES = (
    (("Use the page I have open.", "用我眼下开着的页面。"), ("Use the next page.", "用下一页的结果。")),
    (
        ("I mean these results here.", "我说的是这里这批结果。"),
        ("I mean the next batch.", "我要的是接下来那批。"),
    ),
    (
        ("Stay on this list to do that.", "就用现在看的清单。"),
        ("Turn the page before doing it.", "先翻页再这么做。"),
    ),
    (
        ("Don't load more items for this.", "不用加载更多款。"),
        ("Load more items first.", "要先加载更多款。"),
    ),
    (
        ("That's before we move on.", "这是换页之前的事。"),
        ("That's after we move on.", "这是换页之后的事。"),
    ),
    (("This page please.", "还在本页。"), ("The page after this one please.", "得往后翻一页。")),
)


def trailing_pages(size=96):
    rng = Random(13179)
    for _ in range(size):
        mode, pair = rng.choice(MODES), rng.choice(PAGE_SUFFIXES)
        for goal, words in actions(rng):
            for where, suffix in zip(("current", "next"), pair, strict=True):
                for message, punctuation, clause in zip(words, (". ", "。"), suffix, strict=True):
                    yield Turn(mode, message.rstrip("?？") + punctuation + clause, goal, location=where)


# Keep earlier decisions and exclusions distinct from the last comparison.
OTHER_GROUPS = (
    ("the options from my opening comparison", "我开头比过的两件"),
    ("the ones you used for your previous recommendation", "你上回推荐时用的那些候选"),
    ("all the results except #{a}", "除了第{a}款之外的那些"),
    ("the item I have open and result #{a}", "正在看的商品和第{a}件"),
    ("all three results on this page", "这页的三样商品"),
    ("the remaining options after taking out my winner", "拿掉选中的款式以后剩下的选项"),
    ("the other items besides #{a}", "排除第{a}个后的其他商品"),
)


def other_scopes(size=288):
    rng = Random(39622)
    for _ in range(size):
        n = rng.randrange(1, 4)
        subject = fill(rng.choice(OTHER_GROUPS), a=(n, n))
        for goal in ("price", "rating"):
            for text in fill(rng.choice(PICK[goal]), x=subject):
                yield Turn("pair", text, goal, location="other")


# Keep every category, the selected page action and the word order fixed.
# Only the shopper's timing changes which of the three nouns is the target.
IMMEDIATE = (
    ("My priority today is {x}", "我今天最想看{x}"),
    ("I'd like to settle on {x} now", "我现在先挑{x}"),
    ("I have time to look at {x} now", "现在正好有时间看{x}"),
    ("only {x} is urgent", "只有{x}比较着急"),
    ("I want to deal with {x} first", "我需要先决定{x}"),
    ("let's make {x} the next thing we look at", "接着就想逛逛{x}"),
    ("as for {x}, now would be good", "至于{x}，我现在就想看"),
    ("{x} is what I'd like to see right away", "{x}才是我要马上找的"),
)
POSTPONE = (
    ("I can wait for {x}", "{x}我可以等等再买"),
    ("we can discuss {x} next month", "下个月再聊{x}"),
    ("{x} can stay on hold", "{x}还可以再放放"),
    ("I'll deal with {x} tomorrow", "明天才会考虑{x}"),
    ("I'm happy to put {x} off", "我不急着买{x}"),
    ("there's no hurry about {x}", "{x}没那么急"),
    ("as for {x}, maybe another day", "说起{x}，等改天吧"),
    ("let's save {x} until later", "咱们过会儿再来看{x}"),
)


def priorities(size=128):
    """One active errand per request, crossed with keeping or clearing that search."""
    rng = Random(87011)
    catalog = articles()
    for i in range(size):
        names = [p[1:] for p in rng.sample(catalog, 3)]
        later = [fill(rng.choice(POSTPONE), x=x) for x in names]
        now = rng.choice(IMMEDIATE)
        mode = rng.choice(MODES)
        limit = rng.randrange(27, 186)
        changes = (
            ("recall", rng.choice(RESUME)),
            ("redirect", fill(rng.choice(FRESH), p=(f"${limit}", f"{limit}美元"))),
        )
        goal, op = [("list", ("", "")), *actions(rng)][i % 6]
        follow = combine(rng.choice(LINKS), op) if goal != "list" else op
        for index, role in enumerate(ROLES):
            clauses = later.copy()
            clauses[index] = fill(now, x=names[index])
            intro = combine(
                clauses[0],
                (", ", "，"),
                clauses[1],
                (", and ", "，"),
                clauses[2],
                (". For the one I want now, ", "。关于我现在要看的那个类别，"),
            )
            for where, change in changes:
                for text in combine(intro, change, follow):
                    yield Turn(mode, text, goal, location=where, target=role)


def transition_batches():
    yield "postponed", list(postponed_searches())
    for name, examples in (
        ("pages", pages),
        ("trailing", trailing_pages),
        ("other-scopes", other_scopes),
        ("repeated", prior_pairs),
        ("switches", switches),
        ("saved-pages", saved_pages),
        ("priorities", priorities),
    ):
        yield name, [(r, None) for r in examples()]
