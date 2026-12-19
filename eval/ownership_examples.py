"""Contrast possessives and temporal modifiers in requests to reuse a single field."""

from random import Random

from backend.context_policy import Context

from .context_examples import combine, fill
from .intent_examples import articles
from .retention_examples import BROWSE
from .role_examples import AFTER, TransferTurn
from .selective_examples import FIELD, LIMITS, SUBJECT

# Subject, field, word order and follow-up are identical across owners.
# A returning noun alone should carry no evidence about which list to copy.
OWNERS = (
    (("this page's", "当前页上的"), ("their original", "早先挑它时的")),
    (("my present selection's", "眼前结果里的"), ("their updated", "原来为它修改后的")),
    (("the active search's", "现在清单上的"), ("their old", "上回找它用的")),
    (("the current", "目前结果中的"), ("their revised", "给它调过的")),
    (("this batch's", "现在这一屏商品的"), ("their previous", "那回搜索时的")),
    (("our live", "现有页面中的"), ("their last agreed", "那类商品最后敲定的")),
    (("the open list's", "我正在看的那份结果里的"), ("that earlier search's", "之前那份清单中的")),
    (("the newest results'", "眼下结果的"), ("the returning category's", "需要恢复那类的")),
)
PURPOSE = (
    ("just use {setting}", "只套用{setting}"),
    ("{setting} is the one thing to carry", "{setting}这一项搬过来就好"),
    ("all that should apply is {setting}", "我唯一想沿用的是{setting}"),
    ("only {setting} should stay", "留下{setting}就可以了"),
    ("keep {setting}, leave everything else open", "按{setting}来，别的都不管"),
    ("give me only {setting}", "只要{setting}这一条"),
)


def possessives(size=448):
    rng = Random(1204657)
    names = articles()
    for i in range(size):
        name = rng.choice(names)
        mode = rng.choice(BROWSE)
        key = ("budget", "stock", "budget", "brand", "budget", "color")[i % 6]
        field = rng.choice(FIELD[key] + (LIMITS if key == "budget" else ()))
        subject = fill(rng.choice(SUBJECT), x=name[1:])
        phrase, after = rng.choice(PURPOSE), rng.choice(AFTER)
        for label, owner in zip(("current", "saved"), rng.choice(OWNERS), strict=True):
            setting = combine(owner, (" ", ""), field)
            clause = fill(phrase, setting=setting)
            before, tail = (clause, subject) if i % 4 < 2 else (subject, clause)
            for message in combine(before, (", ", "，"), tail, after):
                yield (
                    TransferTurn(mode, message, "new", "list", treatment="carry_" + key, source=label),
                    Context(mode=mode),
                )


# Keep the destination and the comparison request fixed. The new ceiling
# can come from the current results, from that category, or from the user.
TARGETS = (
    ("Could we shop for {x} next", "接下来挑{x}行吗"),
    ("Change the search to {x}", "改搜{x}吧"),
    ("Can you bring up {x} again", "回去继续看{x}可以吗"),
    ("My next stop is {x}", "下一样需要{x}"),
    ("How about some more {x}", "能否再查查{x}"),
    ("While we're here, pull up {x}", "顺便帮忙找{x}"),
    ("I'd like to look for {x}", "我想挑一下{x}"),
    ("Move on to {x}", "换成找{x}吧"),
)
LIMIT_FORM = (
    ("my {field} for this will be {value}", "给它设的{field}是{value}"),
    ("let's use {value} as the {field}", "拿{value}当{field}"),
    ("can we make the {field} {value}", "{field}调成{value}好吗"),
    ("{value} is the only {field} I want", "我想沿用的{field}就{value}这一项"),
    ("for the {field} I'm going with {value}", "{field}就定为{value}"),
)
VALUES = (
    (
        ("the one on the list in front of me", "眼下这批的数额"),
        ("the one I used on them before", "曾经给它定的金额"),
    ),
    (
        ("what I have for this page", "当前这页的金额"),
        ("what we set for those last time", "上次单独给它定的数额"),
    ),
    (("this screen's limit", "正看的这一屏上的限制"), ("their previous limit", "那时它的限制")),
    (
        ("the figure from the active list", "现在这份结果里的数值"),
        ("the figure from their earlier page", "上次查它时的金额"),
    ),
    (("what I have now", "目前用着的数额"), ("what I settled on for them", "之前给它敲定的金额")),
    (
        ("the limit I'm using right here", "现在我看到的这组所用的数字"),
        ("their revised limit", "上次帮它调好的金额"),
    ),
)


def stated_or_borrowed(size=320):
    rng = Random(512874)
    names = articles()
    for _ in range(size):
        product = rng.choice(names)
        mode = rng.choice(BROWSE)
        field = rng.choice(FIELD["budget"][:4] + LIMITS[:3])
        target = fill(rng.choice(TARGETS), x=product[1:])
        clause, follow = rng.choice(LIMIT_FORM), rng.choice(AFTER)
        amount = rng.randint(37, 173)
        stated = (f"${amount}", f"{amount}美元")
        for source, number in zip(
            ("current", "saved", "literal"), (*rng.choice(VALUES), stated), strict=True
        ):
            price = fill(clause, field=field, value=number)
            for message in combine(target, (". ", "，"), price, follow):
                treatment = "literal" if source == "literal" else "carry_budget"
                yield (
                    TransferTurn(mode, message, "new", "list", treatment=treatment, source=source),
                    Context(mode=mode),
                )


# The field may be the subject of the sentence. Place the cue for its
# owner before or after the action, leaving the other words unchanged.
ORIGIN = (
    (
        ("in the results I'm viewing", "我现在浏览的结果中的"),
        ("on the list I had for those", "之前那一类的结果中的"),
    ),
    (("from the open page", "这页商品的"), ("from our prior search for them", "过去挑这类商品时的")),
    (("shown here at present", "现有结果里的"), ("last set for those", "上次选它用的")),
    (("applied on this page", "这一页所用的"), ("used on that past search", "当时搜索用的")),
    (
        ("from the current results", "当前展示的商品的"),
        ("from their earlier results", "以前那类商品用过的"),
    ),
    (("on the page I still have open", "我眼下正看这批的"), ("we used for those before", "这类之前定的")),
    (("on the list I'm leaving", "正在看的列表里的"), ("for that category last time", "上回查这一类时的")),
    (("in our most recent results", "眼前这些商品的"), ("in the list we made for them", "以前给它存下的")),
    (
        ("in the current selection", "现在所选的"),
        ("from the last visit to that category", "上回看这类时的"),
    ),
    (("on the screen right now", "目前屏幕里的"), ("agreed for them earlier", "那会儿给这类敲定的")),
)
FOCUS = (
    ("the {a} {p} is the only detail to keep", "{p}{a}是唯一要保留的限制"),
    ("it's only the {a} {p} that matters", "{p}{a}才是我在意的那一项"),
    ("the only exception is the {a} {p}, start over on everything else", "{p}{a}还是按原样，其他都重新来"),
    ("the {a} {p} is all I want carried over", "{p}{a}单独沿用一下就够"),
    ("there's just one filter I'd transfer, the {a} {p}", "只有一项想直接带过去，就是{p}{a}"),
    ("the {a} is the one thing to save {p}", "其他随意，{p}{a}这一项拿来接着用"),
    ("keep just one thing for me, the {a} {p}", "帮我只抄下{p}{a}这条限制"),
    ("the {a} {p} should be the sole requirement", "{p}{a}得留下，别的限制都算了"),
)


def focused_fields(size=480):
    rng = Random(161626)
    products = articles()
    for i in range(size):
        mode = rng.choice(BROWSE)
        key = ("budget", "stock", "budget", "color", "budget", "brand")[i % 6]
        field = rng.choice(FIELD[key])
        target = fill(rng.choice(TARGETS + SUBJECT), x=rng.choice(products)[1:])
        phrase, tail = rng.choice(FOCUS), rng.choice(AFTER)
        for source, origin in zip(("current", "saved"), rng.choice(ORIGIN), strict=True):
            cue = fill(phrase, a=field, p=origin)
            left, right = (cue, target) if i % 5 < 2 else (target, cue)
            for message in combine(left, (". ", "，"), right, tail):
                yield (
                    TransferTurn(mode, message, "new", "list", treatment="carry_" + key, source=source),
                    Context(mode=mode),
                )


def owner_batches():
    yield "possessives", list(possessives())
    yield "stated", list(stated_or_borrowed())
    yield "focus", list(focused_fields())
