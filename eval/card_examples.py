"""Hold the displayed positions fixed while changing the page or decision date."""

from random import Random

from backend.card_scope import FIELDS

from .condition_examples import labelled_batches
from .context_examples import fill
from .intent_examples import articles
from .pointer_examples import Example
from .transition_examples import MODES

PAGES = {
    "visible": (
        ("On the {x} list in front of us,", "显示着的{x}这一页，"),
        ("On this first screen of {x},", "第一屏{x}里面，"),
        ("Working from the current {x} results,", "手上这页{x}就可以，"),
        ("Of the {x} you have just brought up,", "刚调出来这些{x}，"),
        ("From this latest batch of {x},", "最新那组{x}里面，"),
        ("On the page I just switched to,", "翻出来的这一屏里，"),
        ("Looking at the options right here,", "看现在的页面，"),
        ("Before we go to any other page,", "先别急着换页面，"),
    ),
    "advance": (
        ("Show me further choices for {x} and then", "多给几样{x}，再到那页"),
        ("Give me some more {x} and on that next screen", "麻烦再换批{x}，然后拿新结果"),
        ("Page ahead on the {x} search and", "继续往后翻{x}，再"),
        ("Please load another group of {x} and", "再拉一屏新的{x}，接下来"),
        ("Move past these results first and", "跳过目前这些，在下一批"),
        ("Could I see a fresh batch? On it please", "麻烦再来页别的，在新屏上"),
        ("Go one page farther. On the next list", "再往后看一屏，然后针对新的那页"),
        ("List some other possibilities and", "给我没看过的那组，再从新的里面"),
    ),
}
POINTS = (
    ("first", ("the first item in this list", "第一项")),
    ("penultimate", ("the item above the bottom one", "排最后那件上面的一个")),
    ("last", ("the one furthest down", "排最下面的那款")),
    ("first", ("the one right at the top", "最上头那款")),
    ("middle", ("the one that sits in the center", "在正中间的")),
    ("second", ("the entry immediately below number one", "排在第一件后边那一件")),
    ("last", ("the product in the bottom spot", "最下边一个")),
    ("third", ("the listing in third place", "第三位的产品")),
    ("first", ("the one you put in front of the others", "打头的那款")),
)
GROUPS = (
    ("first", "second", ("the top two on display", "上面那两款")),
    ("first", "second", ("the upper pair of options", "上头两条")),
    ("first", "second", ("the two higher on the page", "靠上那两个")),
    ("first", "second", ("the first and the item below it", "第一件跟下面紧接的那件")),
    ("first", "second", ("the two items before the last one", "最末那件之前的两件")),
    ("first", "second", ("the two {x} above the last one", "最后一件上面的两件{x}")),
    ("second", "third", ("the two {x} beneath the first", "第一件下面的两个{x}")),
    ("second", "third", ("the second and third items here", "第二种和第三种")),
    ("penultimate", "last", ("the pair at the bottom", "下面两种")),
    ("penultimate", "last", ("the lower two options", "下边那两样")),
    ("penultimate", "last", ("the two at the foot of that page", "靠下面那两件")),
    ("penultimate", "last", ("the lower pair of entries", "底下那两个")),
    ("first", "last", ("the top and the bottom entries", "最上和最下的两种")),
    ("first", "last", ("the one at the top and the one at the bottom", "排在最上面的跟最底下的")),
    ("first", "last", ("the ones right at either end", "最前和最后的两件")),
    ("first", "last", ("the first and the bottom item", "第一件跟最下头那个")),
    ("last", "first", ("the one at the bottom and the one at the top", "最下面那项和最上面那项")),
    ("last", "first", ("the end and start of this page", "最末尾的和最前头的")),
    ("second", "first", ("number two and number one here", "第二款和开头那款")),
    ("third", "first", ("number three and number one from the list", "第三位跟头一个")),
    ("third", "second", ("positions three and two", "第三个和第二个")),
    ("middle", "first", ("the center item and the one just above it", "中间这款和上头相邻的")),
    ("middle", "first", ("the middle {x} and the ones directly above", "中间的{x}跟挨在它上面的那款")),
    ("middle", "last", ("the middle item and the one right under it", "中间跟下面紧邻那款")),
    ("last", "penultimate", ("the final listing and the one just before it", "最末那款和紧挨在它上面的")),
)
FACTS = (
    ("give me more information about {p}.", "关于{p}，请具体介绍。"),
    ("let me read more on {p}.", "我想对{p}了解得更深入一点。"),
    ("how can I see further details for {p}?", "能点开{p}的资料多看看吗？"),
    ("show me the full specs for {p}.", "请显示{p}的全部商品信息。"),
    ("can I find out a bit more about {p}?", "给我看看{p}的详细介绍好吗？"),
    ("bring up further information on {p}.", "具体说说{p}的资料吧。"),
)
OPTIONS = {
    "price": (
        ("which would you recommend to keep spending down?", "挑选时尽量节省，帮我定一个。"),
        ("please pick for me with saving money as the priority.", "给我选个价格低的就好。"),
        ("recommend the one that will cost me less.", "请挑花费较少的那个推荐给我。"),
        ("could you choose the cheaper item?", "能不能从中挑便宜那件？"),
    ),
    "rating": (
        ("recommend whichever has a higher star score.", "想要打分好一点的，给个推荐。"),
        ("choose one with the better customer rating.", "按评价选出更好的那一项。"),
        ("please pick the stronger one by rating.", "挑这当中得分高的那款吧。"),
        ("which one would you suggest if reviews come first?", "优先考虑星级，推荐更高的一件。"),
    ),
    "initial": (
        ("please choose using my very first decision about {x}.", "用头一次挑{x}时的标准替我选一件。"),
        (
            "settle on one by the earliest criterion for this item.",
            "沿用我最开头给这类做决定时的偏好挑一个。",
        ),
        ("recommend one according to the rule I started with.", "按最初的判断标准帮我定一件。"),
    ),
    "prior": (
        ("pick one by my latest decision rule for {x}.", "照最近一次给{x}定的标准选出一件。"),
        ("apply the most recent criterion and decide for me.", "请沿用最后一次选择时的标准推荐。"),
        ("choose based on what I prioritized last time.", "麻烦按上次的选择原则定一件。"),
    ),
}

PAIRS = (
    ("For the two {x} in your last comparison, {q}", "就刚才放在一起比的那两个{x}，{q}"),
    ("From the pair of options you compared, {q}", "用上一次比较里那两项，{q}"),
    ("Out of those you set side by side, {q}", "只考虑刚才对照的那俩，{q}"),
    ("Within that comparison of {x}, {q}", "对刚才对比的{x}，{q}"),
    ("Of the last two that you evaluated together, {q}", "前面两个作过比较的里面，{q}"),
)

CONTROLS = (
    ("Can I see more {x} in this price range?", "目前这个价位的{x}，我想再看些别的。"),
    ("Compare the current list of {x} with what you found before.", "把这页{x}跟前面那页作比较。"),
    ("I am less sure about the new {x} spending cap.", "我还不确定{x}的金额上限要不要改。"),
    ("Can you tell me more about your store?", "能不能再告诉我些店铺的详情？"),
    ("Return to {x} from the search before the latest one.", "回到倒数第二份清单上的{x}。"),
    ("I'm looking for something else besides these {x}.", "除了眼前这批{x}，我还想找另外一些东西。"),
)


def examples(rows=356):
    rng = Random(51412)
    names = articles()
    for _ in range(rows):
        mode = rng.choice(MODES)
        goods = rng.choice(names)[1:]
        left, right, expression = rng.choice(GROUPS)
        single, point = rng.choice(POINTS)
        pair = fill(expression, x=goods)
        one = fill(point, x=goods)
        details = fill(rng.choice(FACTS), p=one)
        compare = fill(("compare {p} for me.", "把{p}做个对比给我看看。"), p=pair)
        how = rng.choice(("compare", "direct"))
        frame = rng.choice(PAIRS)
        goals = {k: fill(rng.choice(options), x=goods) for k, options in OPTIONS.items()}
        for page, options in PAGES.items():
            context = fill(rng.choice(options), x=goods)
            for message in fill(("{f} {d}", "{f}{d}"), f=context, d=details):
                yield Example(mode, message, (page, "details", "other", single, "none"))
            for message in fill(("{f} {c}", "{f}{c}"), f=context, c=compare):
                yield Example(mode, message, (page, "compare", "other", left, right))
            for goal, phrase in goals.items():
                if how == "compare":
                    address = ("{f} compare {p} and then {q}", "{f}先对比{p}，然后{q}")
                elif page == "visible":
                    address = ("{f} between {p}, {q}", "{f}在{p}之间，{q}")
                else:
                    address = ("{f} consider {p}. Now {q}", "{f}请考虑{p}，{q}")
                for message in fill(address, f=context, p=pair, q=phrase):
                    yield Example(mode, message, (page, goal, how, left, right))
        for goal, phrase in goals.items():
            for message in fill(frame, x=goods, q=phrase):
                yield Example(mode, message, ("compared", goal, "direct", "none", "none"))
        for message in fill(rng.choice(CONTROLS), x=goods):
            yield Example(mode, message, ("other", "other", "other", "other", "other"))


# Expose the same anchors with or without a separate comparison, including
# questions where "more" is about information rather than another page.
ORDERED = (
    ("first", "third", ("the first and the third {x}", "排第一和第三的{x}")),
    ("third", "second", ("the third {x} and the second one", "第三件{x}跟第二件")),
    ("second", "first", ("numbers two and one", "排第二的和排第一的")),
    ("last", "first", ("the item at the end and the very first one", "排最末的和最前面的")),
    ("middle", "last", ("the middle option and the last one", "中间的与最后那件")),
    ("first", "last", ("the two extremes, top to bottom", "上头一个和最下头一个")),
    ("penultimate", "last", ("the two lowest entries", "下面两款")),
)
OPENINGS = {
    "visible": (
        ("Regarding these {x},", "这些{x}，"),
        ("Looking through {x} right now,", "正看着的{x}，"),
        ("We're picking {x}.", "现在选{x}。"),
        ("Before I move on from this page of {x},", "趁还没翻过这页{x}，"),
    ),
    "advance": (
        ("Look up other {x} and on that page", "再找几个别的{x}，那页"),
        ("Move forward through {x} by another screen, then", "把{x}往下翻一批，接着"),
        ("Skip over these {x} and in the following batch", "{x}跳到下一页以后，"),
        ("Page through once on {x}, then", "换一组{x}的时候，"),
    ),
}
CONTRASTS = (
    (
        ("weigh {p} against one another before you decide. {q}", "先对照{p}给我看，再{q}"),
        ("make a decision between {p}. {q}", "从{p}里直接{q}"),
    ),
    (
        ("I'd like a breakdown of how {p} compare. After that {q}", "把{p}的区别列完以后，{q}"),
        ("I've already compared {p} myself. Now {q}", "我自己对照过{p}了，麻烦{q}"),
    ),
    (
        ("set {p} beside each other and then {q}", "先把{p}摆一块比一下，然后{q}"),
        ("look just at {p} and {q}", "就看{p}，{q}"),
    ),
    (
        ("can you show the differences between {p}? Once you've done that {q}", "能不能对比{p}，再{q}"),
        ("if you had to choose from {p}, {q}", "只考虑{p}，{q}"),
    ),
    (
        ("compare {p} for me before making a recommendation. {q}", "请将{p}做比较，之后再{q}"),
        ("when making a recommendation from {p}, {q}", "要给我推荐的话，{p}里面{q}"),
    ),
)


def page_contrasts(rows=260):
    rng = Random(73551)
    names = articles()
    for _ in range(rows):
        mode = rng.choice(MODES)
        goods = rng.choice(names)[1:]
        single, point = rng.choice(POINTS)
        one = fill(point, x=goods)
        details = fill(rng.choice(FACTS), p=one)
        left, right, phrase = rng.choice(ORDERED)
        pair = fill(phrase, x=goods)
        goal = rng.choice(tuple(OPTIONS))
        metric = fill(rng.choice(OPTIONS[goal]), x=goods)
        joint = rng.choice(CONTRASTS)
        for page, introductions in OPENINGS.items():
            first = fill(rng.choice(introductions), x=goods)
            for message in fill(("{f} {d}", "{f}{d}"), f=first, d=details):
                yield Example(mode, message, (page, "details", "other", single, "none"))
            for how, pattern in zip(("compare", "direct"), joint, strict=True):
                task = fill(pattern, p=pair, q=metric)
                for message in fill(("{f} {t}", "{f}{t}"), f=first, t=task):
                    yield Example(mode, message, (page, goal, how, left, right))


def dataset():
    return labelled_batches(FIELDS, ("card_scope", examples()), ("card_pairs", page_contrasts()))
