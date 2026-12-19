"""Teach source/target roles, returning to a search and references to earlier choices.

Only the catalog lexicon and independent shopping phrases are inputs. No saved
episodes, ranker results or evaluation questions are used to generate examples.
"""

from dataclasses import dataclass
from random import Random

from .context_examples import GROUP, ONE, Turn, bilingual, combine, fill
from .followup_examples import CHOICES, COMPARE, DESCRIBE
from .policy_examples import BROWSING, catalog


@dataclass(frozen=True)
class TopicTurn(Turn):
    # Prior category is a session fact. Target is a supervised output only
    # when two distinct named categories have different roles in the request.
    saved: str = ""
    target: str = ""


EMPTY = ("", "")
TRANSFER = {
    "carry_budget": (
        ("price ceiling", "价格上限"),
        ("spending range", "预算区间"),
        ("amount I can spend", "能花的钱数"),
        ("limit on what I'll pay", "最高价要求"),
        ("budget, nothing else", "预算这一项"),
        ("price restrictions alone", "价钱限制"),
    ),
    "carry_color": (
        ("color", "颜色"),
        ("shade", "色调"),
        ("colour requirement", "配色要求"),
        ("color filter only", "颜色这项筛选"),
        ("hue and nothing else", "色系"),
    ),
    "carry_filters": (
        ("set of requirements", "整套要求"),
        ("filters", "筛选条件"),
        ("constraints across the board", "所有限制"),
        ("criteria for searching", "搜索标准"),
        ("conditions in full", "全部条件"),
        ("preferences, every single one", "每一项要求"),
    ),
    "carry_stock": (
        ("stock requirement", "库存要求"),
        ("availability filter only", "有货这个条件"),
        ("stock status", "现货限制"),
    ),
    "carry_brand": (("brand", "品牌"), ("label only", "牌子"), ("brand filter", "品牌筛选")),
    "carry_budget_color": (
        ("spending cap and color", "预算和颜色"),
        ("colour and price range", "配色与价格区间"),
        ("shade and budget only", "颜色、预算两项"),
    ),
    "carry_budget_stock": (
        ("price limit and availability", "价位和现货条件"),
        ("stock requirement and budget", "库存与预算限制"),
        ("budget and in-stock restriction", "预算和有货两个要求"),
    ),
    "carry_color_stock": (
        ("availability and colour", "库存和颜色"),
        ("color and stock filters", "颜色与现货限制"),
        ("shade and availability only", "色系、有货两条"),
    ),
}
# The role label follows the order of mentions, independent of the active search.
SOURCES = (
    ("first", ("For {b}, use the same {f} as for {a}. ", "换成{b}，沿用看{a}时的{f}。")),
    ("first", ("I need {b} with the {f} I specified for {a}. ", "找{b}，{f}按之前挑{a}的来。")),
    ("first", ("Show {b}. Bring over the {f} from {a}. ", "再搜{b}，把{a}那边的{f}带过来。")),
    ("first", ("Try {b} too. Match the {f} from the {a} search. ", "{b}也想看看，{f}跟{a}那次一样。")),
    ("first", ("I'm on to {b} now, copying the {f} from {a}. ", "现在买{b}，照搬{a}的{f}。")),
    ("last", ("Apply my {a} {f} to {b} now. ", "把{a}的{f}搬到{b}上。")),
    ("last", ("The {f} for {a} should also apply to {b}. ", "{a}的{f}，找{b}时也得满足。")),
    ("last", ("As with the {a}, keep the {f} when finding {b}. ", "和搜{a}一样，用同样的{f}查{b}。")),
    ("last", ("Take the {f} I used for {a} and look up {b}. ", "按找{a}时的{f}来一批{b}。")),
    ("last", ("Moving from {a} to {b} but keeping the {f}. ", "从{a}切到{b}吧，保持{f}不变。")),
    ("", ("Switch to {b} but retain the {f}. ", "换看{b}，{f}不动。")),
    ("", ("Same {f}, this time I need {b}. ", "{f}还照旧，这回要{b}。")),
    ("", ("What about {b} with my previous {f}? ", "那{b}呢？{f}照前面的。")),
    ("", ("Could I see some {b}? Carry forward my {f}. ", "还想找点{b}，继续用刚才的{f}。")),
)
NEW = (
    ("first", ("Let's see {b} instead. Forget the {a} request.", "改找{b}，刚才的{a}就算了。")),
    ("first", ("A fresh search for {b}, I'm done with {a}.", "重新搜{b}，{a}先放放。")),
    ("last", ("Leave the {a} for later and pull up some {b}.", "先搁置{a}，现在换成{b}。")),
    ("last", ("We've seen plenty of {a}. Time for {b}.", "{a}已经看够了，接下来试试{b}。")),
    ("", ("Another thing I need is {b}.", "还差一样，帮我搜搜{b}。")),
    ("", ("Moving along, let's look at {b}.", "接着咱们看看{b}吧。")),
    ("", ("Separately, any {b} below ${n}?", "另找点不到{n}美元的{b}。")),
    ("", ("For a different errand, find in-stock {b}.", "另外帮我搜有货的{b}。")),
)
RETURN = (
    ("", ("Bring back my search for {b}. ", "帮我恢复之前搜的{b}。")),
    ("", ("Back to the {b} from before, same filters as then. ", "回到之前的{b}，当时的条件还算。")),
    ("", ("Can we resume browsing {b} where we left off? ", "接着找我们前面看到一半的{b}。")),
    (
        "",
        (
            "Reopen the old {b} results with their original requirements. ",
            "切回那会儿查{b}的要求再搜一遍。",
        ),
    ),
    ("", ("I'd like to return to looking for {b}. ", "我想转回去看看原来的{b}。")),
    ("", ("Let's revisit the {b} search. ", "再回头看一眼之前找的{b}。")),
    (
        "",
        ("Go back to the previous category with its own settings. ", "回上一个品类，还是用它当时的条件。"),
    ),
    ("", ("Restore the search we had just before this one. ", "把前一个搜索恢复一下。")),
    ("last", ("Pause the {a}. Let's go back to our {b} search. ", "暂停看{a}，回去接着找先前的{b}。")),
    ("first", ("Resume checking {b} as before. We can set {a} aside. ", "切回原先的{b}，{a}先不管了。")),
)
RELATIVE = {
    "original": (
        ("choose the way we did the very first time", "用头一次的标准帮我选"),
        ("make your pick by our initial priority", "按最初定的优先级挑一件"),
        ("use the criterion from the first decision", "用第一次做决定的那个依据选"),
        ("return to the original rule to settle this", "回到一开始的标准做推荐"),
        ("choose by my earliest preference", "最早怎么选的就怎么挑"),
        ("go by what mattered to me at the start", "回想我最先在意什么，照那个选"),
        ("decide just as in your first recommendation", "照你第一回推荐时的指标决定"),
        ("use my first selection rule again", "用第一次挑选的标准再选一件"),
    ),
    "reuse": CHOICES["reuse"]
    + (
        ("make the choice based on the most recent priority", "最近一次的选择依据不动，再定一个"),
        ("stick to what you used last time to decide", "依照上一次的标准推荐一个"),
        ("pick using the same deciding factor as before", "照前次的选择标准再来一个"),
        ("choose as you did on the last round", "挑的时候套用上一轮那个准则"),
        ("keep our latest criterion to pick one", "接着按刚才的偏好做选择"),
    ),
    "switch": CHOICES["switch"],
}


def tail(rng, goal, scope, review):
    group = rng.choice(GROUP[scope])
    options = RELATIVE[goal] if goal in RELATIVE else CHOICES[goal]
    prefix = (
        rng.choice(COMPARE)
        if review in {"compare", "both"}
        else rng.choice(
            (("Among {x}, ", "从{x}里面，"), ("Out of {x}, ", "在{x}当中，"), ("Taking {x}, ", "就{x}，"))
        )
    )
    suffix = rng.choice(DESCRIBE) if review in {"details", "both"} else EMPTY
    return combine(fill(prefix, x=group), rng.choice(options), suffix)


def shopping(rng, items):
    # Contrast the same nouns in a replacement, borrowing a slot, reopening
    # a saved topic, and shopping for multiple things within one total.
    for i in range(480):
        a, b, c = rng.sample(items, 3)
        n = str(rng.randrange(60, 300))
        terms = {"a": a[1:3], "b": b[1:3], "c": c[1:3], "n": (n, n)}
        state = rng.choice(BROWSING)
        criterion = rng.choice(("price", "rating", ""))
        for treatment in ("new", "recall", *rng.sample(list(TRANSFER), 4)):
            if treatment == "new":
                target, pattern = rng.choice(NEW)
                treatment = "redirect" if target else "literal"
            elif treatment == "recall":
                target, pattern = rng.choice(RETURN)
            else:
                target, pattern = rng.choice(SOURCES)
                terms["f"] = rng.choice(TRANSFER[treatment])
            words = fill(pattern, **terms)
            goal, scope, review = "list", "", "none"
            if rng.random() < 0.28:
                goal = rng.choice(
                    ("price", "rating", "reuse", "original")
                    if treatment == "recall"
                    else ("price", "rating")
                )
                scope = rng.choice(("first_two", "last_two", "outer", "page", "mentioned"))
                review = rng.choice(("none", "compare", "details", "both"))
                words = combine(words, tail(rng, goal, scope, review))
            # The reference category can be inactive. Sometimes both are
            # in session history, so order cannot be inferred from recency.
            active, saved = rng.choice(((a[0], b[0]), (c[0], a[0]), (a[0], ""))) if target else (a[0], c[0])
            if treatment == "recall":
                active, saved = a[0], b[0]
            for msg in words:
                yield TopicTurn(
                    state,
                    msg.strip(),
                    "new",
                    goal,
                    scope,
                    treatment=treatment,
                    review=review,
                    active=active,
                    saved=saved,
                    target=target,
                    criterion=criterion,
                )


def lists(rng, items):
    for i in range(630):
        a, b, c, d = rng.sample(items, 4)
        n = str(rng.randrange(90, 420))
        terms = {"a": a[1:3], "b": b[1:3], "c": c[1:3], "d": d[1:3], "n": (n, n)}
        words = fill(
            rng.choice(
                (
                    ("Pick {a} and {b} for ${n} in total", "选{a}和{b}，合计不超过{n}美元"),
                    (
                        "I need both {a} and {b}. A maximum of ${n} together.",
                        "要{a}和{b}两件，总共{n}美元以内。",
                    ),
                    (
                        "Find {a} plus {b} plus {c} with a shared budget of ${n}.",
                        "一起找{a}加{b}加{c}，总预算{n}美元。",
                    ),
                    (
                        "Build a set of {a}, {b}, {c} and {d} under ${n}",
                        "搭一套{a}、{b}、{c}和{d}，不到{n}美元",
                    ),
                    ("I need {a} and {b}", "想买{a}和{b}"),
                    ("Shop for {a} and {b}, both in black", "找黑色的{a}和{b}各一件"),
                    ("One of each, {a}, {b} and {c}, at most ${n}.", "{a}、{b}和{c}各一个，最多{n}美元。"),
                    ("Put together {a} and {b} for less than ${n}.", "给我把{a}和{b}配起来，低于{n}美元。"),
                    ("Show {a} and matching {b} for ${n} or less", "找能搭配的{a}跟{b}，不超{n}美元"),
                )
            ),
            **terms,
        )
        state = rng.choice(("start", "start", *BROWSING))
        active = rng.choice((a[0], b[0], c[0])) if state != "start" else ""
        yield from bilingual(state, words, "new", "bundle", active=active)
        # No shared shopping list for examples or alternatives.
        single = fill(
            rng.choice(
                (
                    ("Could I get {b} under ${n}?", "低于{n}美元的{b}可以看看吗"),
                    ("Do you have {b} in blue?", "你们有蓝色的{b}吗"),
                    ("Find {b}, nothing above ${n}.", "想看{b}，别高于{n}美元。"),
                    ("I need some {b} to wear with my {a}", "给我找能配我那件{a}的{b}"),
                    ("Find {b} to go with my {a}", "想用{b}来配我的{a}"),
                )
            ),
            **terms,
        )
        yield from bilingual(state, single, "new", "list", active=c[0] if active else "")


PAGES = (
    ("Bring up a new page of matches. ", "给我换一页新的结果。"),
    ("Another batch, please. ", "再翻一批吧。"),
    ("Fetch more options and ", "继续往下翻一页，然后"),
    ("Turn the page for me. ", "翻过去看看下一页，"),
    ("On the next set of results, ", "下一组里，"),
    ("Move on to another screenful. ", "再给一屏没看过的。"),
    ("I'd like to see the following page. ", "往后再看一页吧。"),
)
EDITS = (
    ("Keep only in-stock options. ", "只留还有库存的，"),
    ("Now narrow this to brown and ", "调整到棕色之后，"),
    ("Try black instead. ", "换黑色再找找。"),
    ("Set my limit at ${n}. ", "改成最多花{n}美金。"),
)
GROUPS = {
    "opening": (
        ("the group from our first comparison", "最初对比的那组"),
        ("the two we compared at the start", "开头拿来比过的那两个"),
        ("the original comparison group on this page", "这页第一次横向对照的那几款"),
        ("the items in the earliest comparison", "最早比较过的那些"),
        ("the pair we first put side by side", "一开始并排看过的两件"),
    ),
    "selection": (
        ("the group you picked from", "上次选出赢家的那组"),
        ("the items you made a recommendation between", "你上次做推荐时用的那几件"),
        ("those in your last decision", "你最近一次挑选的候选"),
        ("the candidates for the last pick", "决出上回胜者的那批"),
        ("the ones you chose between before", "你上次从中挑了一款的那组"),
    ),
    "pair": GROUP["pair"]
    + (
        ("the two in the latest comparison", "最近作对比的那两件"),
        ("our most recently compared pair", "最后一次比过的两款"),
        ("the pair we just looked at together", "刚才摆在一起比较的两件"),
    ),
    "previous": (
        ("the current shortlist", "这组选项"),
        ("the same candidates we were discussing", "刚讨论过的这一组"),
        ("that group we looked at", "我们看的那组"),
    ),
}


def decisions(rng, items):
    # Cross the age of the *criterion* with the age of the *candidate
    # group*. Previously a single "last interaction" conflated the two.
    for i in range(710):
        key, en, zh, *_ = rng.choice(items)
        n = str(rng.randrange(48, 170))
        route = rng.choice(("current", "current", "current", "next", "edit"))
        state = "pair" if route == "current" else rng.choice(("list", "focus", "pair"))
        prefix = {"current": EMPTY, "next": rng.choice(PAGES), "edit": rng.choice(EDITS)}[route]
        prefix = fill(prefix, n=(n, n))
        if route == "current" and rng.random() < 0.23:
            prefix = fill(
                rng.choice(
                    (
                        ("Still on those {p}, ", "继续看刚才的{p}，"),
                        ("About the {p} we were considering, ", "说回刚刚看的{p}，"),
                    )
                ),
                p=(en, zh),
            )
        scopes = ("first_two", "outer", "last_two", "page", "mentioned")
        if route == "current":
            scopes += (*GROUPS, *GROUPS)
        scope = rng.choice(scopes)
        review = rng.choice(("none", "none", "compare", "details", "both"))
        before = rng.choice(("price", "rating"))
        words = rng.choice(GROUPS[scope] if scope in GROUPS else GROUP[scope])
        lead = fill(
            rng.choice(
                COMPARE
                if review in {"compare", "both"}
                else (
                    ("Taking {x}, ", "就{x}来说，"),
                    ("This time, for {x}, ", "这次，在{x}中，"),
                    ("Limit this to {x} and ", "只考虑{x}，"),
                    ("Between {x}, ", "从{x}里，"),
                )
            ),
            x=words,
        )
        suffix = rng.choice(DESCRIBE) if review in {"details", "both"} else EMPTY
        for goal in ("original", "reuse", rng.choice(("price", "rating", "switch"))):
            options = RELATIVE[goal] if goal in RELATIVE else CHOICES[goal]
            msg = combine(prefix, lead, rng.choice(options), suffix)
            yield from bilingual(
                state, msg, route, goal, scope, review=review, active=key, criterion=before
            )
        if i % 2:
            compare = fill(
                rng.choice(
                    (
                        ("Compare {x} for me once more", "再把{x}给我比较一次"),
                        ("I need a side-by-side view of {x}", "要看{x}的横向对比"),
                        ("How do {x} compare?", "{x}之间有什么区别？"),
                    )
                ),
                x=words,
            )
            yield from bilingual(
                state, combine(prefix, compare), route, "compare", scope, active=key, criterion=before
            )


def digressions(rng, items):
    anchors = {
        "passed": (
            ("the one you passed over when you chose", "决定时落选的那款"),
            ("the other candidate from your last recommendation", "上次你推荐时没选的那件"),
            ("the runner-up of the pair you chose between", "你之前二选一没挑中的那个"),
            ("the losing option from your last pick", "上回没被选中的那款"),
            ("the one that lost when you decided", "那次做选择被淘汰的那个"),
        ),
        "winner": ONE["winner"]
        + (
            ("the one you recommended earlier on", "上回帮忙选中的那件"),
            ("your pick from before the detour", "前面决定留下的那款"),
            ("the winner of the last decision", "上次胜出的那个"),
        ),
        "focus": (
            ("the most recently opened one", "最近打开过的那件"),
            ("the one I just inspected", "我刚刚问过详情的那个"),
            ("that one we saw the details for", "刚看过商品信息的那款"),
        ),
        "mentioned": ONE["mentioned"],
    }
    for i in range(275):
        key, en, zh, *_ = rng.choice(items)
        before = rng.choice(("price", "rating"))
        lead = fill(
            rng.choice(
                (
                    ("While we're on {p}, ", "还在聊{p}，"),
                    ("One more thing about these {p}. ", "这些{p}我还有个问题。"),
                    ("Before leaving this page, ", "在翻页之前，"),
                    ("Let me check one more thing. ", "还得确认一下，"),
                    EMPTY,
                )
            ),
            p=(en, zh),
        )
        frame = rng.choice(
            (
                ("how about the material of {x}?", "{x}的材质如何？"),
                ("bring up {x} in detail", "给我展开看看{x}的详情"),
                ("read out the entry for {x}", "给我讲讲{x}的具体资料"),
                ("tell me a bit more about {x}", "{x}能再介绍一下吗"),
            )
        )
        for scope, choices in anchors.items():
            words = combine(lead, fill(frame, x=rng.choice(choices)))
            yield from bilingual("pair", words, "current", "details", scope, active=key, criterion=before)
        # These requests have neither an ordinal nor an explicit group.
        for goal in ("reuse", "original", "switch"):
            words = combine(lead, rng.choice(RELATIVE[goal]))
            yield from bilingual("pair", words, "current", goal, "previous", active=key, criterion=before)
        more = fill(
            rng.choice(
                (
                    ("Next set of {p} please", "想继续看看下一组{p}"),
                    ("Can we check out a few more {p}?", "还能再多看一批{p}吗？"),
                    ("Keep going, another page of {p} please", "接着翻一页{p}吧"),
                )
            ),
            p=(en, zh),
        )
        yield from bilingual("pair", more, "next", "list", active=key, criterion=before)


def brief(rng, items):
    """Short instructions, with both mention orders and both categories in memory."""
    options = (
        ("first", ("{b}, matched to the {a} {f}", "{b}按{a}的{f}来")),
        ("first", ("Switch to {b}, using our {a} {f}", "换{b}，照旧用{a}的{f}")),
        ("first", ("{b} with that {f} from {a} please", "{b}也按之前{a}的{f}")),
        ("first", ("{b} should share the {f} for {a}", "给{b}套上{a}的{f}")),
        ("first", ("Look for {b} too, same {f} as {a}", "查查{b}，和{a}一样的{f}")),
        ("last", ("Use the {a} {f} for {b}", "{a}的{f}也用在{b}上")),
        ("last", ("From {a} to {b}, {f} unchanged", "拿{a}的{f}挑挑{b}")),
        ("last", ("My {a} {f}, now for {b}", "照{a}的{f}搜{b}")),
        ("last", ("As for the {a}, same {f} for {b}", "沿用{a}的{f}找{b}")),
        ("last", ("Keep the {f} of {a} but show {b}", "参照{a}的{f}看一下{b}")),
        ("", ("{b}, retaining the prior {f}", "{b}呢，{f}还是那样")),
        ("", ("Same {f} for {b}", "用同一个{f}再挑{b}")),
    )
    new = (
        ("first", ("Time for {b}, the {a} can wait", "要看{b}了，{a}先放着")),
        ("last", ("Enough {a} for now, show {b} instead", "{a}先不看了，想另找{b}")),
        ("last", ("Let's park the {a} and shop for {b}", "{a}搁一下，看看{b}吧")),
        ("first", ("Let's try {b}. Done with those {a}.", "还是改看{b}，{a}等会儿再说")),
        ("last", ("The {a} are sorted. Next up, {b}", "{a}看好了，还有{b}要挑")),
        ("first", ("Need {b} now. I'll get the {a} later.", "先搜{b}，之前的{a}回头再买")),
    )
    names = {
        "carry_budget": (("budget", "预算"), ("price range", "价位"), ("ceiling", "限价")),
        "carry_color": (("color", "颜色"), ("shade", "色系")),
        "carry_filters": (("filters", "条件"), ("requirements", "要求")),
    }
    for i in range(488):
        a, b, c = rng.sample(items, 3)
        state = rng.choice(("list", "pair", "focus", "list"))
        active, saved = rng.choice(((a[0], b[0]), (a[0], ""), (c[0], a[0])))
        for treatment in (*names, "redirect"):
            target, words = rng.choice(new if treatment == "redirect" else options)
            term = rng.choice(names[treatment]) if treatment in names else EMPTY
            for phrase in fill(words, a=a[1:3], b=b[1:3], f=term):
                yield TopicTurn(
                    state,
                    phrase,
                    "new",
                    "list",
                    active=active if target else a[0],
                    saved=saved,
                    treatment=treatment,
                    target=target,
                )


def resume(rng, items):
    """Contrast a topic's own conditions, a fresh start and a transfer from the current page."""
    frames = {
        "recall": (
            ("Let's return to {b} with the filters from back then", "我还是想看回之前的{b}，条件照当时的"),
            ("{b} again, just as I asked you before", "{b}还是按之前那次来吧"),
            ("Restore the {b} query and its preferences", "{b}先前怎么搜的，恢复一下"),
            ("Back to {b}, same conditions they had", "回去看{b}，条件和那会儿一样"),
            ("Let's go back to the {b} and what I wanted for them", "回头再找{b}，记得原来那些要求"),
            ("Show those {b} results from earlier again", "再调出上次的{b}结果"),
            ("Switch back to our old {b} filters", "切回当时{b}自己的筛选条件"),
            ("Let's go back to {b}", "重新回到{b}这边来"),
            ("Reopen my earlier {b} search", "回上回找的{b}"),
            ("I'm back to shopping for {b}", "继续先前的{b}吧"),
            ("Return to the category before this", "返回上个商品类别"),
            ("Back one search, please", "退回上一次的搜索"),
            ("Bring back what we looked for before these", "恢复之前那个品类吧"),
            ("Take me to my preceding search", "切到前面那组商品条件"),
        ),
        "literal": (
            ("Start a separate search for {b}", "另外单独搜搜{b}"),
            ("New topic, show {b} please", "另起一个话题，给我看{b}吧"),
            ("Look for {b} without any filters this time", "这次找{b}，什么要求都没有"),
            ("I also want to see {b}", "还有个事，我需要{b}"),
            ("Show some {b} up to ${v}", "来点{v}美金以内的{b}"),
            ("I need {b} in stock", "还想看有货的{b}"),
        ),
        "carry_filters": (
            ("Keep these same requirements for {b} too", "{b}也得满足眼下这些要求"),
            ("Transfer the current filters to {b}", "把现在这套筛选移到{b}上"),
            ("Look for {b} with all of the filters in force here", "沿用眼下这些条件搜索{b}"),
            (
                "Now give me {b}, retaining each constraint I just gave",
                "现在换成{b}，沿用刚才给你的各项要求",
            ),
        ),
    }
    for i in range(405):
        a, b = rng.sample(items, 2)
        n = str(rng.randrange(70, 180))
        state = rng.choice(("list", "pair", "focus"))
        for treatment, patterns in frames.items():
            words = fill(rng.choice(patterns), b=b[1:3], v=(n, n))
            prior = rng.choice(("price", "rating", ""))
            if treatment == "recall" and i % 3 == 0:
                goal = rng.choice(("reuse", "original", "price", "rating"))
                scope = rng.choice(("first_two", "outer", "page", "last_two"))
                review = rng.choice(("none", "both", "compare", "details"))
                words = combine(words, (". ", "。"), tail(rng, goal, scope, review))
            else:
                goal, scope, review = "list", "", "none"
            for msg in words:
                yield TopicTurn(
                    state,
                    msg,
                    "new",
                    goal,
                    scope,
                    treatment=treatment,
                    active=a[0],
                    saved=b[0],
                    criterion=prior,
                    review=review,
                )


def selective(rng, items):
    """Negating a condition or enumerating a combination changes the transfer."""
    slots = {
        "carry_color": (
            ("color, without the price or stock limits", "颜色，预算和库存不限"),
            ("shade alone, no budget restrictions", "色系，价钱就不设限制了"),
            ("color only, don't worry about availability", "颜色，有没有现货不重要"),
            ("colour, forget what I said about price", "颜色，之前说的金额不用管了"),
        ),
        "carry_budget": (
            ("price range only, forget color or stock", "价格范围，颜色和库存都无所谓"),
            ("limit on spending but any shade is fine", "金额上限，颜色随便"),
            ("budget, regardless of availability", "预算，有货这条不用了"),
        ),
        "carry_stock": (
            ("stock requirement alone, price and shade don't matter", "库存要求，价钱和颜色没要求"),
            ("availability but ignore color", "现货条件，颜色不管了"),
        ),
        "carry_budget_color": (
            ("spending limit and shade, without the stock filter", "预算和配色，库存不限制"),
            ("color and price requirements", "颜色、价格两个条件"),
        ),
        "carry_budget_stock": (
            ("same stock and price limits, any color is fine", "现货和价格条件，颜色不限"),
            ("budget along with the availability filter", "预算以及库存要求"),
        ),
        "carry_color_stock": (
            ("shade and availability only, any price", "颜色和现货要求，预算不限"),
            ("stock condition and color", "库存和颜色两个限制"),
        ),
        "carry_filters": (
            ("filters, including color, budget and availability", "所有条件，包括颜色、预算、库存"),
        ),
        "carry_budget_color_stock": (
            ("stock, price and color requirements", "库存、预算与颜色要求"),
            ("budget, shade and in-stock requirement all at once", "颜色、价格和有货这三个条件"),
            ("whole combination of color, availability and price range", "价位、配色和库存整套要求"),
        ),
    }
    for i in range(232):
        a, b = rng.sample(items, 2)
        state = rng.choice(("list", "pair", "focus"))
        target, frame = rng.choice(
            (
                (
                    "first",
                    ("{b} now. As with the {a}, keep the {f}.", "这次选{b}，跟之前的{a}一样用原来的{f}。"),
                ),
                ("first", ("For {b}, use my {a} {f}.", "想找{b}，沿用{a}的{f}。")),
                (
                    "last",
                    ("Moving from {a} to {b}. Please retain my {f}.", "从{a}换到{b}吧，照旧保留{f}。"),
                ),
                ("first", ("Apply to {b} my {a} {f}.", "换找{b}，要{a}的{f}。")),
                ("", ("Switch to {b}, same {f}.", "换{b}，保留{f}。")),
            )
        )
        for treatment, descriptions in slots.items():
            for text in fill(frame, a=a[1:3], b=b[1:3], f=rng.choice(descriptions)):
                yield TopicTurn(state, text, "new", "list", active=a[0], treatment=treatment, target=target)


def chronology(rng, items):
    # "Next" can order operations on the page already displayed. Only the
    # page request changes in each group of otherwise identical instructions.
    for i in range(350):
        key, en, zh, *_ = rng.choice(items)
        before = rng.choice(("price", "rating"))
        scope = rng.choice(tuple(k for k in GROUP if k != "pair"))
        goal = rng.choice(("price", "rating", "original", "reuse", "switch", "compare"))
        part = (
            tail(rng, goal, scope, "none")
            if goal != "compare"
            else fill(
                rng.choice(
                    (("compare {x}", "请比较{x}"), ("show the differences between {x}", "列一下{x}的不同"))
                ),
                x=rng.choice(GROUP[scope]),
            )
        )
        for route, leads in (
            (
                "current",
                (
                    ("Next, could you ", "接下来能不能"),
                    ("Next up for these {p}, ", "接下来这些{p}，"),
                    ("Before doing anything else, please ", "接着请你"),
                    ("On this new page of {p}, ", "现在这批新{p}里，"),
                    ("Looking at the new results on my screen, ", "刚翻出来的这页里，"),
                    ("Now that we're on this page, ", "就眼下这一页，"),
                    ("Next thing for me, ", "接着呢，"),
                ),
            ),
            (
                "next",
                (
                    ("On a new page of {p}, ", "先翻到新的一页{p}，再"),
                    ("Get the next group of {p} and ", "换下一组{p}，"),
                    ("Turn to another page before you ", "再往后翻页才开始，"),
                    ("Advance to the following group. Then ", "先换下一屏，再"),
                    ("Look for some more {p} and ", "再给一批{p}，然后"),
                ),
            ),
        ):
            prefix = fill(rng.choice(leads), p=(en, zh))
            yield from bilingual(
                "pair", combine(prefix, part), route, goal, scope, active=key, criterion=before
            )

        color = rng.choice((("blue", "蓝色"), ("black", "黑色"), ("white", "白色")))
        group = rng.choice(GROUP["mentioned"])
        words = fill(
            rng.choice(
                (
                    ("Compare {x} among those {c} {p}", "把这些{c}{p}中的{x}拿来对比"),
                    ("Show the differences between {x} in {c}", "把{c}里面{x}的区别列出来"),
                    ("For the {p} in {c}, can I compare {x}?", "这批{c}的{p}，比较一下{x}"),
                )
            ),
            x=group,
            c=color,
            p=(en, zh),
        )
        for prior in (color[0], "red"):
            route = "current" if prior == color[0] else "edit"
            yield from bilingual(
                "pair",
                words,
                route,
                "compare",
                "mentioned",
                active=key,
                criterion=before,
                previous_color=prior,
            )


def anchors(rng, items):
    # Word the same question about the opening group, the latest one, and
    # the group behind a recommendation, in different positions in a sentence.
    groups = {
        "opening": GROUPS["opening"]
        + (
            ("our initial comparison", "最开始的比较"),
            ("the two we compared first", "我们头一次比较的那两个"),
            ("the starting pair I asked to compare", "最初让你对比的那对"),
            ("the very first pair that we compared", "开头比较的那俩"),
            ("our first side-by-side", "第一回并排看的那两件"),
        ),
        "selection": GROUPS["selection"]
        + (
            ("the pair behind your recommendation", "推荐时选过的那两款"),
            ("the options you were choosing between", "你那次做选择的几个选项"),
            ("the two you picked between", "当时让你二选一的那对"),
            ("the options you considered when deciding", "你做决定时考虑的那俩"),
        ),
        "pair": GROUPS["pair"]
        + (
            ("the pair from our most recent comparison", "刚才最新的那次比较里的两项"),
            ("the two we compared last", "最后比对过的两样"),
            ("those two items we just put side by side", "我们最新比较的那两个"),
        ),
    }
    items_by_choice = {
        "passed": (
            ("the one you didn't pick", "你没选的那个"),
            ("the one that didn't win", "那款落选的"),
            ("the item you decided against", "你做选择时没要的那件"),
            ("the other one from the decision", "之前做选择时剩下的一款"),
            ("the runner-up from your recommendation", "先前二选一落选的那件"),
            ("the item that wasn't chosen", "之前没选上的那款"),
        ),
        "winner": (
            ("the one you picked back then", "那件之前定下来的"),
            ("the one you had recommended", "你当时推荐的那件"),
            ("your earlier recommendation", "前头替我挑出来的"),
            ("the option that won earlier", "刚才胜出的商品"),
            ("the one you settled on the other time", "上回选好的那个"),
            ("the one you chose before that comparison", "对比之前选出来的那一款"),
        ),
    }
    for i in range(385):
        key, en, zh, *_ = rng.choice(items)
        criterion = rng.choice(("price", "rating"))
        goal = rng.choice(("price", "rating", "compare", "compare", "reuse"))
        frame = rng.choice(
            (
                ("Looking back at {x}, {c}", "回到{x}，{c}"),
                ("Between {x}, could you {c}?", "就在{x}里，{c}行不行？"),
                ("Please {c} from {x}", "在{x}里面帮我{c}"),
                ("For {x}, {c}", "{x}中{c}"),
            )
        )
        if goal == "compare":
            frame = rng.choice(
                (
                    ("Can I compare {x} again?", "请再比较一遍{x}"),
                    ("Show {x} side by side again", "重新把{x}放一起比一比"),
                    ("Return to {x} for a comparison", "调出{x}重新对比"),
                    ("Let's compare {x}", "对照一下{x}"),
                )
            )
        choice = rng.choice(CHOICES[goal]) if goal != "compare" else EMPTY
        for scope, labels in groups.items():
            words = fill(frame, x=rng.choice(labels), c=choice)
            yield from bilingual("pair", words, "current", goal, scope, active=key, criterion=criterion)
        lead = rng.choice(
            (
                ("Speaking of those {p}, ", "提到这些{p}，"),
                ("One more question about the {p}. ", "关于这几款{p}我还有个问题。"),
                ("Let me go back to something. ", "还有个事情想确认一下，"),
                EMPTY,
            )
        )
        frame = rng.choice(
            (
                ("What do we know about {x}?", "给我说说{x}吧？"),
                ("I'd like to see {x} up close", "{x}，我想仔细看看"),
                ("Read the details on {x} again", "把{x}的详细介绍再展示一下"),
                ("Can we open the listing for {x}?", "能帮我打开{x}的商品信息吗"),
                ("What about {x}?", "{x}呢？"),
            )
        )
        for scope, labels in items_by_choice.items():
            words = fill(combine(lead, frame), p=(en, zh), x=rng.choice(labels))
            yield from bilingual(
                "pair", words, "current", "details", scope, active=key, criterion=criterion
            )


def subsets(rng, items):
    """Move any nonempty subset, varying mention order and explicit releases."""
    labels = {
        "budget": (
            ("budget", "预算"),
            ("price cap", "价格上限"),
            ("price range", "价位"),
            ("spending limit", "限价"),
        ),
        "color": (("color", "颜色"), ("colour", "配色"), ("shade", "色调")),
        "stock": (
            ("availability", "库存"),
            ("stock status", "现货条件"),
            ("in-stock filter", "有货要求"),
            ("availability requirement", "有没有货"),
        ),
        "brand": (("brand", "品牌"), ("label", "牌子"), ("manufacturer", "厂牌")),
    }
    frames = (
        ("last", ("Use my {a} requirements for {b} too, but just {f}", "把{a}的要求也用在{b}上，只要{f}")),
        ("first", ("Time for {b}, with the same {f} as I wanted on {a}", "换成{b}，{f}都和之前的{a}相同")),
        ("last", ("The {a} can wait. Same {f} for some {b}, please", "晚些再看{a}，照着相同的{f}找{b}")),
        ("first", ("For {b}, keep {f} the way we set them for {a}", "查{b}，照我之前搜{a}的要求保留{f}")),
        ("first", ("What about {b}? Copy the {a} settings for {f}", "再来组{b}，和{a}一样的{f}")),
        ("last", ("From the {a} request take {f} across to {b}", "从{a}那次找的条件里拿{f}来查{b}")),
        ("first", ("Show me some {b} matching my {a} on {f}", "帮我找{b}，{a}的{f}都得满足")),
        ("", ("I'd like {b} as well. Don't change {f}", "我还要{b}，{f}都别动")),
        ("", ("Same {f} this time for {b}", "{f}都照旧，接下来是{b}")),
    )
    for i in range(1250):
        a, b, c = rng.sample(items, 3)
        state = rng.choice(("list", "pair", "focus"))
        target, frame = rng.choice(frames)
        active, saved = rng.choice(((a[0], ""), (a[0], b[0]), (c[0], a[0]))) if target else (a[0], c[0])
        slots = list(labels)[: rng.choice((3, 3, 4, 4, 4))]
        order = rng.sample(slots, len(slots))
        for size in range(1, len(slots) + 1):
            names = order[:size]
            selected = [rng.choice(labels[name]) for name in names]
            en = [s[0] for s in selected]
            words = (
                (", ".join(en[:-1]) + rng.choice((" and ", " plus ", " as well as ")) if size > 1 else "")
                + en[-1],
                rng.choice(("、", "和", "跟", "还有", "以及", "，")).join(s[1] for s in selected),
            )
            statement = fill(frame, a=a[1:3], b=b[1:3], f=words)
            if size < len(order) and rng.random() < 0.35:
                drop = rng.choice(labels[order[size]])
                release = fill(
                    rng.choice(
                        (
                            (". No restrictions on {d}.", "。{d}不限。"),
                            (", but ignore the {d}.", "，{d}就不管了。"),
                            (", regardless of {d}.", "，{d}无所谓。"),
                        )
                    ),
                    d=drop,
                )
                statement = combine(statement, release)
            goal, scope, review = "list", "", "none"
            if rng.random() < 0.18:
                goal = rng.choice(("price", "rating"))
                scope = rng.choice(("first_two", "page", "mentioned", "outer", "last_two"))
                review = rng.choice(("both", "compare", "details", "none"))
                statement = combine(statement, (". ", "。"), tail(rng, goal, scope, review))
            treatment = "carry_" + "_".join(s for s in labels if s in names)
            for text in statement:
                yield TopicTurn(
                    state,
                    text,
                    "new",
                    goal,
                    scope,
                    active=active,
                    saved=saved,
                    treatment=treatment,
                    target=target,
                    review=review,
                )


def slates(rng, items):
    """Contrast the entire page with a prefix or suffix, including on a new page."""
    groups = {
        "page": (
            ("everyone on this page of {p}", "整页的{p}"),
            ("all of these {p}", "这一页所有{p}"),
            ("the full row of {p}", "一整排{p}"),
            ("the whole page", "一整页"),
            ("the three {p} here", "这三个{p}"),
            ("all of them", "这批全都算上"),
        ),
        "first_two": (("the top two {p}", "这页开头两款{p}"), ("the first two here", "最前面的两样")),
        "last_two": (("the final two {p}", "末尾那两款{p}"), ("the bottom two", "最后面两件")),
        "outer": (("the first and last {p}", "首尾两款{p}"), ("the outside two", "一头一尾两个")),
    }
    options = {
        "price": (
            ("pick the lowest priced one", "选出标价最低的"),
            ("which is cheaper?", "挑个价钱最便宜的"),
            ("find me the best deal", "帮我选最省的一款"),
        ),
        "rating": (
            ("pick the one buyers scored highest", "找一款用户打分最高的"),
            ("give me the top-rated one", "挑出评价最好的"),
            ("I want the highest star rating", "找出评分最多的那款"),
        ),
    }
    for i in range(530):
        key, en, zh, *_ = rng.choice(items)
        mode = rng.choice(("list", "pair", "focus"))
        criterion = rng.choice(("price", "rating"))
        goal = rng.choice(("price", "rating", "price", "rating", "switch", "reuse", "original"))
        action = rng.choice(RELATIVE[goal] if goal in RELATIVE else options[goal])
        for scope in ("page", rng.choice(("first_two", "last_two", "outer"))):
            section = fill(rng.choice(groups[scope]), p=(en, zh))
            for route, prefix in (
                (
                    "current",
                    rng.choice(
                        (
                            ("First, looking at {x}, ", "先从{x}里"),
                            ("Out of {x}, ", "就从{x}里面"),
                            ("Considering {x} now on screen, ", "眼下{x}，"),
                            ("On the page you just pulled up, taking {x}, ", "刚刚翻到的新一页，{x}中"),
                            ("Looking at the new results here, among {x}, ", "新出来的{x}当中"),
                            ("Before anything else, for {x} ", "先看看{x}，"),
                        )
                    ),
                ),
                ("next", combine(rng.choice(PAGES), ("From {x}, ", "从{x}中"))),
            ):
                review = rng.choice(("none", "none", "details"))
                suffix = rng.choice(DESCRIBE) if review == "details" else EMPTY
                words = combine(fill(prefix, x=section), action, suffix)
                yield from bilingual(
                    mode, words, route, goal, scope, active=key, criterion=criterion, review=review
                )


def mentions(rng, items):
    """Only a replacement color requires a fresh ranking."""
    for i in range(415):
        key, en, zh, *_ = rng.choice(items)
        color = rng.choice((("brown", "棕色"), ("green", "绿色"), ("black", "黑色"), ("blue", "蓝色")))
        lhs, rhs = rng.sample((("first", "第一"), ("second", "第二"), ("third", "第三")), 2)
        mode = rng.choice(("pair", "list", "focus"))
        for goal, frame in (
            (
                "compare",
                rng.choice(
                    (
                        (
                            "Show how the {l} {p} in {c} compares with the {r}",
                            "比一下{c}{p}里的{l}个和{r}个",
                        ),
                        (
                            "Put the {l} {c} option against the {r} {p}",
                            "看看{c}那组里{l}件和{r}件{p}有什么区别",
                        ),
                        ("Compare the {l} one in {c} with the {r} one here", "把{l}款{c}的跟{r}款作比较"),
                        ("How does the {l} {c} one differ from the {r}?", "{l}个{c}的和{r}个怎么个不同法"),
                    )
                ),
            ),
            (
                "details",
                rng.choice(
                    (
                        (
                            "What can you tell me about the {l} {p} in {c} here?",
                            "这页{l}个{c}{p}能介绍一下吗",
                        ),
                        (
                            "Tell me about the {l} of those {c} items on the page",
                            "给我说一下这批{c}的{l}个",
                        ),
                        ("Open the {l} {c} listing", "打开里面{c}的{l}个"),
                    )
                ),
            ),
        ):
            words = fill(frame, l=lhs, r=rhs, c=color, p=(en, zh))
            for current in (color[0], "red"):
                route = "current" if current == color[0] else "edit"
                yield from bilingual(
                    mode, words, route, goal, "mentioned", active=key, previous_color=current
                )


def returning(rng, items):
    for i in range(395):
        a, b = rng.sample(items, 2)
        mode = rng.choice(("pair", "focus", "list"))
        phrases = (
            (
                "recall",
                (
                    "Let's look at those {b} once again, with the filters they had",
                    "再调出原来那些{b}，条件还是它们自己的",
                ),
            ),
            (
                "recall",
                (
                    "Can we see {b} again using the settings from that search?",
                    "按上回的要求再来一组原先的{b}好吗",
                ),
            ),
            ("recall", ("Show me those {b} again", "之前看过的{b}再搜一次")),
            (
                "recall",
                (
                    "Those earlier {b}, please, with their own filters",
                    "还是想看先前的{b}，按那会儿的筛选要求",
                ),
            ),
            ("recall", ("Return to {b}, keeping their limits", "回到上回看{b}那会儿，保留当时的限制")),
            (
                "carry_filters",
                (
                    "Show {b} again, with the requirements from the current search",
                    "重找{b}，用当前这批的条件",
                ),
            ),
            (
                "carry_filters",
                ("Another look at {b}, keeping all the filters I have now", "再查{b}，保留现在这套要求"),
            ),
        )
        for treatment, phrase in rng.sample(phrases, 3):
            words = fill(phrase, b=b[1:3])
            for message in words:
                yield TopicTurn(mode, message, "new", "list", treatment=treatment, active=a[0], saved=b[0])


def composed(rng, items):
    """Keep the topic change fixed while varying the requested last tool."""
    actions = {
        "carry_filters": (
            ("", ("Search for {b} under the very same conditions. ", "改搜{b}，各项条件照旧。")),
            ("", ("Keep all these constraints as you switch to {b}. ", "换一组{b}，要求全部不变。")),
            ("last", ("Use every filter from {a} again for {b}. ", "挑{a}的要求全套用来找{b}。")),
            (
                "first",
                ("I'd like {b} on the same terms as those {a}. ", "还需要{b}，跟{a}同样的所有条件。"),
            ),
        ),
        "redirect": NEW[:4]
        + (
            ("last", ("Put {a} on hold. Show me {b} instead. ", "{a}先搁一边，接下来查{b}。")),
            ("last", ("Enough about the {a}, let's try some {b}. ", "{a}我不挑了，改搜{b}。")),
            ("last", ("Cancel the {a} request, what do you have for {b}? ", "不用找{a}了，看看{b}。")),
            ("first", ("I want {b} instead of the {a}. ", "换个品类看看{b}，{a}就不要了。")),
            ("first", ("Get me some {b}. We can forget the {a}. ", "查一下{b}，不用再看{a}。")),
            (
                "first",
                ("What I'd like now is {b}. The {a} can wait. ", "我先想看点{b}，之前的{a}回头再说。"),
            ),
        ),
        "recall": RETURN
        + (
            ("", ("Fetch my earlier {b} results again. ", "再找回早先看过的{b}。")),
            ("", ("Could we resume my search for {b}? ", "恢复原先找{b}的搜索。")),
            ("", ("Back to the old {b} and their settings. ", "回到原来那批{b}，条件和那次一致。")),
            ("", ("Reopen that earlier search for {b}. ", "又想看{b}了，把上次的条件调回来。")),
        ),
        "literal": NEW[4:6],
    }
    comparisons = (
        ("I'd like to compare {x}", "比较一下{x}"),
        ("What differences are there between {x}?", "让我看看{x}有什么区别"),
        ("Compare {x}", "对照{x}"),
        ("Put {x} beside each other", "把{x}放一起比比"),
        ("Show {x} side by side", "给我看看{x}的对比"),
        ("Make a comparison of {x}", "把{x}拿来比较一下"),
    )
    details = (
        ("Open the listing for {x}", "点开{x}看看商品详情"),
        ("I'd like the details on {x}", "把{x}的详细信息给我"),
        ("Tell me about {x}", "介绍一下{x}的情况"),
        ("What do you know about {x}?", "{x}有什么特点呢"),
        ("Show more information on {x}", "展开{x}的资料"),
    )
    single = (
        ("option #2", "二号"),
        ("the first result", "第一个"),
        ("the last listing", "最后那件"),
        ("the one at the top", "最上面那款"),
        ("the middle one", "中间那款"),
        ("number three", "第三件"),
    )
    explain = DESCRIBE + (
        (" and show me its details", "，并介绍一下它"),
        (". Open that one", "，打开它的详情"),
        (", then describe that one to me", "，然后讲讲你选的这件"),
        (". I'd like more on the winner", "，给我它的具体信息"),
        (" and show the selected result in detail", "，我要看胜出那款的详情"),
    )
    for i in range(1230):
        a, b, c = rng.sample(items, 3)
        treatment = rng.choice(
            (
                "redirect",
                "redirect",
                "recall",
                "recall",
                "carry_filters",
                "carry_budget",
                "carry_color",
                "carry_stock",
                "literal",
            )
        )
        target, frame = rng.choice(actions.get(treatment, SOURCES))
        prefix = fill(frame, a=a[1:3], b=b[1:3], f=rng.choice(TRANSFER.get(treatment, (EMPTY,))))
        # A search price (sometimes in an unsupported currency) is
        # independent of the action to perform on the resulting page.
        if treatment not in ("carry_budget", "carry_filters") and rng.random() < 0.46:
            n = str(rng.randrange(42, 203))
            amount = rng.choice(
                (
                    ("Under ${n}, please. ", "预算不到{n}美元。"),
                    ("Make it below £{n}. ", "要低于{n}英镑的。"),
                    ("Less than €{n}. ", "价格少于{n}欧元。"),
                    ("Stay under ${n}. ", "要求低于{n}美金。"),
                    ("Keep it below C${n}. ", "价钱低于{n}加元。"),
                )
            )
            prefix = combine(prefix, fill(amount, n=(n, n)))
        state = rng.choice(("pair", "list", "focus"))
        prior = rng.choice(("price", "rating", ""))
        active, saved = a[0], b[0]
        if target and treatment.startswith("carry_") and i % 3 == 0:
            active, saved = c[0], a[0]
        scope = rng.choice(
            ("first_two", "last_two", "outer", "page", "mentioned", "mentioned", "mentioned")
        )
        group = rng.choice(GROUP[scope])
        compare = fill(rng.choice(comparisons), x=group)
        inspect = fill(rng.choice(details), x=rng.choice(single))
        choice = (
            rng.choice(("price", "rating", "reuse", "original"))
            if treatment == "recall"
            else rng.choice(("price", "rating"))
        )
        choose = rng.choice(RELATIVE[choice] if choice in RELATIVE else CHOICES[choice])
        direct = fill(("Among {x}, ", "在{x}之中，"), x=group)
        winner = combine(compare, (". Then ", "，然后"), choose)
        extra = rng.choice(explain)
        programs = (
            ("compare", scope, "none", compare),
            ("details", "mentioned", "none", inspect),
            (choice, scope, "none", combine(direct, choose)),
            (choice, scope, "details", combine(direct, choose, extra)),
            (choice, scope, "compare", winner),
            (choice, scope, "both", combine(winner, extra)),
        )
        for goal, where, review, body in (*programs[:2], *rng.sample(programs[2:], 2)):
            for words in combine(prefix, body):
                yield TopicTurn(
                    state,
                    words,
                    "new",
                    goal,
                    where,
                    active=active,
                    saved=saved,
                    target=target,
                    review=review,
                    treatment=treatment,
                    criterion=prior,
                )


def criterion_age(rng, items):
    """Keep the group fixed and change just the time reference, then do the reverse."""
    groups = {
        **GROUP,
        **GROUPS,
        "pair": GROUPS["pair"]
        + (
            ("this pair here", "刚刚比的那俩"),
            ("the two we put together just now", "这会儿拿来比较的两个"),
            ("that same pair of options", "刚才那一对选项"),
            ("the last two we compared", "上一次对比的那两个"),
        ),
        "selection": GROUPS["selection"]
        + (
            ("the shortlist you picked a winner from", "上次做决定时考虑的那几件"),
            ("the options from your most recent recommendation", "你上轮推荐时拿来选的几款"),
            ("the candidates in the last round of voting", "上次入围推荐的那些"),
        ),
        "opening": GROUPS["opening"]
        + (
            ("the ones we compared before anything else", "刚开始比的那两款"),
            ("the first group we put next to each other", "最先摆在一起比的那几件"),
            ("the items we put in our original comparison", "第一次拿来对比的那组商品"),
        ),
    }
    criteria = (
        (("my original criterion", "我最开始的衡量标准"), ("my latest criterion", "我最近的衡量标准")),
        (("the first rule I gave you", "头一个选购要求"), ("the last rule I gave you", "最后一个选购要求")),
        (
            ("the priority from your first pick", "第一次挑选时的要求"),
            ("the priority from your last pick", "上回挑选时的要求"),
        ),
        (
            ("our initial choice criterion", "起初做决定的原则"),
            ("our latest choice criterion", "刚做决定的原则"),
        ),
        (
            ("the same logic as in round one", "第一轮用过的标准"),
            ("the same logic as in the last round", "最近一轮用过的标准"),
        ),
        (
            ("what counted on our first decision", "咱们最初看重的那点"),
            ("what counted on our last decision", "咱们上次看重的那点"),
        ),
        (
            ("the standard from the first recommendation", "最早推荐时的标准"),
            ("the standard from the most recent recommendation", "最后一次推荐时的标准"),
        ),
        (
            ("the deciding factor we started with", "最初的决定因素"),
            ("the deciding factor we used last", "上一次的决定因素"),
        ),
        (
            ("the very first preference I gave", "起先我说的偏好"),
            ("the most recent preference I gave", "最近我说的偏好"),
        ),
        (
            ("our first priority for choosing", "第一回定的取舍原则"),
            ("our last priority for choosing", "上一回定的取舍原则"),
        ),
        (
            ("what you based your first choice on", "你最早挑商品的根据"),
            ("what you based your last choice on", "你刚刚挑商品的根据"),
        ),
    )
    forms = (
        ("Use {y} to choose from {x}", "按照{y}来挑{x}"),
        ("Choose one from {x} using {y}", "从{x}里选一个，按{y}办"),
        ("Pick between {x} by {y}", "用{y}在{x}里选"),
        ("Using {y}, which of {x} would you pick?", "依据{y}的话，{x}推荐哪件"),
        ("This time apply {y} to {x} and decide", "这次把{y}用到{x}，定下来吧"),
        ("Settle the choice among {x}. Go with {y}", "替我从{x}里挑，就照{y}来"),
        ("Remember {y}? Do that for {x}", "还记得{y}吗？拿它给{x}选一件"),
        ("Make a recommendation on {x} based on {y}", "{x}按{y}做个推荐"),
        ("Stick with {y} when deciding between {x}", "决定{x}哪件更好时，沿用{y}"),
        ("For {x}, follow {y} as you pick one", "{x}里挑一款，继续用{y}"),
    )
    for i in range(560):
        key, en, zh, *_ = rng.choice(items)
        criterion = rng.choice(("price", "rating"))
        frame = rng.choice(forms)
        times = rng.choice(criteria)
        review = rng.choice(("none", "none", "none", "details"))
        suffix = rng.choice(DESCRIBE) if review == "details" else EMPTY
        prefix = fill(("For these {p}, ", "这些{p}，"), p=(en, zh)) if i % 4 == 0 else EMPTY
        # The initial comparison and latest choice group can each be
        # combined with the initial OR latest priority.
        scopes = (
            rng.choice(("opening", "selection", "pair", "pair")),
            rng.choice(("mentioned", "outer", "first_two", "last_two", "page")),
        )
        for scope in scopes:
            group = rng.choice(groups[scope])
            for goal, age in zip(("original", "reuse"), times, strict=True):
                text = combine(prefix, fill(frame, x=group, y=age), suffix)
                yield from bilingual(
                    "pair", text, "current", goal, scope, active=key, criterion=criterion, review=review
                )


def quantities(rng, items):
    """A pair of shoes is one product. Contrast that with adding a distinct product."""
    units = {
        "双": (
            "formal_shoes",
            "casual_shoes",
            "sports_shoes",
            "flats",
            "heels",
            "sandals",
            "socks",
            "gloves",
        ),
        "副": ("sunglasses", "earrings", "cufflinks"),
        "条": ("necklace_and_chains", "ties", "belts", "scarves", "jeans", "trousers", "skirts"),
        "件": ("shirts", "jackets", "tops", "sweatshirts", "tshirts", "dresses", "sweaters"),
        "个": ("backpacks", "wallets", "handbags", "messenger_bag", "laptop_bag", "duffel_bag", "clutches"),
    }
    labels = {name: unit for unit, names in units.items() for name in names}
    stock = [row for row in items if row[0] in labels]
    for i in range(300):
        a, b, c = rng.sample(stock, 3)
        state = rng.choice(("start", "list", "pair", "focus"))
        active = c[0] if state != "start" else ""
        amount = str(rng.randrange(130, 310))
        lead = rng.choice(
            (
                ("I want", "打算买"),
                ("I'd like", "想挑"),
                ("I'm looking for", "我需要"),
                ("Find me", "找"),
                ("Can we shop for", "给我看看"),
            )
        )
        what = (
            "a pair of " + a[1] if labels[a[0]] in ("双", "副") else "some " + a[1],
            "一" + labels[a[0]] + a[2],
        )
        one = fill(("{w} {a}", "{w}{a}"), w=lead, a=what)
        together = fill(
            (" and {b} together for at most ${n}", "和一{u}{b}，一共不超过{n}美元"),
            b=b[1:3],
            u=("", labels[b[0]]),
            n=(amount, amount),
        )
        yield from bilingual(state, one, "new", "list", active=active)
        yield from bilingual(state, combine(one, together), "new", "bundle", active=active)


def topics_batches():
    rng = Random(61277)
    items = catalog()
    for generate in (
        shopping,
        lists,
        decisions,
        digressions,
        brief,
        resume,
        selective,
        chronology,
        anchors,
        subsets,
        slates,
        mentions,
        returning,
        composed,
        criterion_age,
        quantities,
    ):
        yield "topics/" + generate.__name__, list(dict.fromkeys(generate(rng, items)))
