"""Contrast which search supplies a constraint with which constraints survive."""

from random import Random

from backend.constraints import Constraints
from backend.context_policy import TRANSFER_SLOTS, Context

from .context_examples import combine, fill
from .intent_examples import TimedTurn, articles
from .retention_examples import BROWSE
from .role_examples import AFTER

FIELD = {
    "budget": (
        ("price ceiling", "价格上限"),
        ("maximum price", "最高单价"),
        ("budget", "预算"),
        ("spending limit", "金额限制"),
        ("price range", "价格区间"),
        ("upper limit on cost", "价钱上限"),
        ("price restriction", "限价"),
    ),
    "stock": (
        ("stock status", "库存情况"),
        ("availability requirement", "现货要求"),
        ("in-stock requirement", "有货的要求"),
        ("stock filter", "库存筛选"),
    ),
    "color": (("shade", "色调"), ("color filter", "颜色筛选"), ("colour", "颜色")),
    "brand": (("brand", "品牌"), ("label", "牌子"), ("brand requirement", "品牌要求")),
}
SUBJECT = (
    ("I need to see {x} again", "再找找{x}"),
    ("I'd like to revisit {x}", "我打算回头看{x}"),
    ("could we try a different search for {x}", "能重新查一下{x}吗"),
    ("time for another pass through {x}", "又轮到挑{x}了"),
    ("let's get some more options for {x}", "我还是想看几款{x}"),
    ("one more round of {x} please", "返回{x}那里再选一次"),
)
SOURCES = (
    (("from the search still open", "刚刚这一页的"), ("from the last search for those", "上次找它时的")),
    (("from this page right here", "这批商品现在的"), ("from their final settings", "它之前最终定的")),
    (("from our present list", "当前清单的"), ("that we settled on for them", "之前给它们定好的")),
    (
        ("from the results I'm on", "我正看的结果的"),
        ("from the update we made to their search", "上回找它们时更新过的"),
    ),
    (("from my active filters", "目前生效的"), ("from that search after the edits", "当时修改之后的")),
    (
        ("from what we have on screen", "眼前这一屏的"),
        ("from the revised search for them", "给这个品类调整后的"),
    ),
    (
        ("from the most recent page", "最新一页沿用的"),
        ("that I changed for those earlier", "上次选它时改过的"),
    ),
    (("from here on this screen", "现在屏幕上用的"), ("from those earlier results", "原先那份结果的")),
)
ONLY = (
    ("apply just the {a} {source}", "只照搬{source}{a}"),
    ("bring across the {a} {source} alone", "仅保留{source}{a}一项"),
    ("all I want is the {a} {source}", "我就需要{source}{a}"),
    ("copy only the {a} {source}", "只移过来{source}{a}"),
    ("one condition, the {a} {source}", "一个条件就行，也就是{source}{a}"),
)
DISCARD = (
    ("forget the {b}", "{b}这次无所谓"),
    ("skip the {b} this time", "不必考虑{b}"),
    ("I no longer care about the {b}", "{b}怎么都行"),
    ("leave the {b} out of it", "{b}不再限制"),
    ("I can be flexible on the {b}", "{b}方面我不挑"),
    ("drop the {b}", "撤掉{b}"),
)
BOTH = (
    ("copy both the {a} and the {b} {source}", "照搬{source}{a}和{b}"),
    ("use the {a} as well as the {b} {source}", "按{source}{a}以及{b}来"),
    ("I want the {a} and the {b} together {source}", "{source}{a}跟{b}两项都得留着"),
)


def selective_transfers(size=384):
    """Same two fields, same subject and history. Vary the donor and subset separately."""
    rng = Random(91382)
    products = articles()
    for i in range(size):
        target, active, *earlier = rng.sample(products, 6)
        mode = rng.choice(BROWSE)
        topics = [p[0] for p in earlier[: i % 4]]
        # Keep requests valid training examples even when the source has
        # expired. The executor has to clarify instead of changing the donor.
        if i % 5:
            topics.insert(rng.randrange(len(topics) + 1), target[0])
        context = Context(
            mode=mode,
            size=3,
            filters=Constraints(subcategories=frozenset({active[0]})),
            topics=tuple((key, "", "") for key in topics),
        )
        first, second = rng.sample(TRANSFER_SLOTS, 2) if i % 2 else ("budget", "stock")
        a, b = (rng.choice(FIELD[k]) for k in (first, second))
        subject = fill(rng.choice(SUBJECT), x=target[1:])
        keep, drop, both = rng.choice(ONLY), rng.choice(DISCARD), rng.choice(BOTH)
        suffix = rng.choice(AFTER)
        full = "_".join(k for k in TRANSFER_SLOTS if k in (first, second))
        for source, modifier in zip(("current", "saved"), rng.choice(SOURCES), strict=True):
            for key, clause, negative in (
                (first, fill(keep, a=a, source=modifier), fill(drop, b=b)),
                (second, fill(keep, a=b, source=modifier), fill(drop, b=a)),
                (full, fill(both, a=a, b=b, source=modifier), ("", "")),
            ):
                parts = [clause]
                if negative[0]:
                    parts = [clause, (", ", "，"), negative]
                    if i % 3 == 0:
                        parts.reverse()
                for text in combine(subject, (". ", "，"), *parts, suffix):
                    row = TimedTurn(
                        mode, text, "new", "list", treatment="carry_" + key, source=source, independent="no"
                    )
                    yield row, context


# Keep the nouns in the same order. Sometimes the user explicitly
# dismisses the second constraint instead of asking to carry it over.
LIMITS = (
    ("ceiling", "价格天花板"),
    ("maximum", "上限金额"),
    ("limit per product", "每件最多能花的钱"),
    ("total I'd spend per item", "单件花费的上限"),
    ("price cap", "最高价"),
    ("highest price", "最高能出的价"),
    ("cost limit", "单价限制"),
    ("maximum amount", "金额上限"),
)
REQUIRED = (
    ("apply the {a} {source} only", "单独按{source}{a}来找"),
    ("take the {a} {source} and that's it", "沿用{source}{a}就好"),
    ("the {a} {source} is my only requirement", "我只有{source}{a}这一个要求"),
    ("use the {a} {source} with nothing else carried over", "除了{source}{a}，其余要求都拿掉"),
    ("all I need is the {a} {source}", "继续用{source}{a}即可"),
)
OPTIONAL = (
    ("the {b} can vary", "{b}没有要求"),
    ("it doesn't matter what the {b} is", "{b}什么样都可以"),
    ("don't worry about the {b}", "{b}随意"),
    ("there is no restriction on the {b}", "这回{b}我都接受"),
    ("make no assumptions about the {b}", "不再依据{b}来筛选"),
    ("I'm OK with any {b}", "没有必要管{b}"),
)
TRANSFER = (
    (
        ("from the page I'm on at the moment", "目前我正看的这批的"),
        ("we last set for them", "原来给它们最后设定的"),
    ),
    (("that applies to this batch", "手上这几个用的"), ("I ended up with for those", "那时调整好的")),
    (
        ("I have in force right now", "这会儿用的"),
        ("I changed to during that earlier search", "之前那一轮更新以后的"),
    ),
    (
        ("that's in use here", "现在这组的"),
        ("on the final version of that earlier query", "之前那个品类最后用到的"),
    ),
    (
        ("from the current category", "现在这类商品的"),
        ("on the search we edited for them", "专门为它们更改后的"),
    ),
)


def implicit_fields(size=192):
    rng = Random(70372)
    products = articles()
    for i in range(size):
        target, active, *past = rng.sample(products, 5)
        mode = rng.choice(BROWSE)
        saved = [p[0] for p in past[: i % 4]]
        saved.insert(rng.randrange(len(saved) + 1), target[0])
        context = Context(
            mode=mode,
            size=3,
            filters=Constraints(subcategories=frozenset({active[0]})),
            topics=tuple((key, "", "") for key in saved),
        )
        other = rng.choice(("stock", "stock", "color", "brand"))
        budget, field = rng.choice(LIMITS), rng.choice(FIELD[other])
        subject = fill(rng.choice(SUBJECT), x=target[1:])
        keep, drop, both = rng.choice(REQUIRED), rng.choice(OPTIONAL), rng.choice(BOTH)
        for source, modifier in zip(("current", "saved"), rng.choice(TRANSFER), strict=True):
            clauses = (
                ("budget", fill(keep, a=budget, source=modifier), fill(drop, b=field)),
                (other, fill(drop, b=budget), fill(keep, a=field, source=modifier)),
                ("budget_" + other, fill(both, a=budget, b=field, source=modifier), ("", "")),
            )
            for key, a, b in clauses:
                if i % 2 and b[0]:
                    a, b = b, a
                text = combine(a, (". ", "。"), b) if b[0] else a
                for msg in combine(subject, (". ", "。"), text):
                    yield (
                        TimedTurn(
                            mode,
                            msg,
                            "new",
                            "list",
                            treatment="carry_" + key,
                            source=source,
                            independent="no",
                        ),
                        context,
                    )


# A cue like "come back" can occur in both requests. Move the source
# phrase to either side of the field, and keep the rest fixed within a pair.
OWNERS = (
    (("this screen's {f}", "此刻这一屏的{f}"), ("that old search's {f}", "此前搜它用的{f}")),
    (("the {f} in effect here", "这里正用的{f}"), ("the {f} in effect then", "那时找它用的{f}")),
    (("the current page's {f}", "目前页面上的{f}"), ("that category's previous {f}", "那一类之前用的{f}")),
    (("this latest {f}", "这会儿最新的{f}"), ("their own latest {f}", "上回挑它最后的{f}")),
    (
        ("the {f} from what I see now", "我正看着这组的{f}"),
        ("the {f} from their last results", "之前那批的{f}"),
    ),
    (("the {f} of this batch", "才出来那几件的{f}"), ("the {f} of that earlier batch", "原来那组的{f}")),
    (
        ("the same {f} as this page", "刚查出来这组的{f}"),
        ("the same {f} as their saved page", "它们保存下来的{f}"),
    ),
    (
        ("the {f} on your latest results", "最近给我看的那一组的{f}"),
        ("the {f} we agreed on for them", "之前专门给它定的{f}"),
    ),
)
RETAIN = (
    ("the one thing to use is {field}", "就留{field}这一条"),
    ("stick to {field} only", "只要{field}就行"),
    ("give them {field} but no other conditions", "只取{field}，其余都不需要"),
    ("copy {field} and nothing beyond it", "除了{field}别的都不套用"),
    ("match {field}. That's all", "按{field}来，没别的了"),
)


def field_owners(size=576):
    from .source_alternatives import REVISIT

    rng = Random(72104)
    products = articles()
    for i in range(size):
        target, active, *past = rng.sample(products, 5)
        saved = [p[0] for p in past[: i % 4]]
        saved.insert(rng.randrange(len(saved) + 1), target[0])
        mode = rng.choice(BROWSE)
        context = Context(
            mode=mode,
            size=3,
            filters=Constraints(subcategories=frozenset({active[0]})),
            topics=tuple((k, "", "") for k in saved),
        )
        key = rng.choice(("budget", "budget", "budget", "color", "stock", "brand"))
        field = rng.choice(FIELD[key] + (LIMITS if key == "budget" else ()))
        request = fill(rng.choice(SUBJECT + REVISIT), x=target[1:])
        suffix, keep = rng.choice(AFTER), rng.choice(RETAIN)
        for source, owner in zip(("current", "saved"), rng.choice(OWNERS), strict=True):
            part = fill(keep, field=fill(owner, f=field))
            for msg in combine(request, (". ", "，"), part, suffix):
                yield (
                    TimedTurn(
                        mode, msg, "new", "list", treatment="carry_" + key, source=source, independent="no"
                    ),
                    context,
                )
