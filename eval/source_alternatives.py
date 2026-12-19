"""Pair a return, a revised return and an explicit transfer across different filter sources."""

from random import Random

from .context_examples import combine, fill
from .filter_examples import TERMS, two_histories
from .policy_examples import catalog
from .retention_examples import BROWSE, COMMON
from .role_examples import AFTER, TransferTurn

# A user can explicitly change one field of a recovered search or ask to
# preserve just one field. These have opposite consequences for other slots.
RETURN = (
    ("let's pick up shopping for {x} again", "接着上次的要求继续挑{x}"),
    ("restore my former {x} lookup", "恢复先前那一单{x}"),
    ("back to the {x} I tried earlier", "回到一开始看的{x}"),
    ("for {x} return to the filters I used before", "{x}按它原来的筛选再找一轮"),
    ("please resume browsing {x} like we were doing before", "咱们继续上次的{x}搜索"),
    ("show me {x} the way I asked to see them earlier", "{x}照我以前说的那样继续查"),
    ("go back to what I had set up for {x}", "恢复当时选{x}用的全部条件"),
    ("can we resume that earlier list of {x}", "之前查的那些{x}再帮我看一遍"),
)
REVISION = (
    (" with the same filters", "，所有要求不变"),
    (" using the very same settings from last time", "，上次挑它的条件都还留着"),
    (" and keep the criteria I gave back then", "，沿用原先那一套筛选"),
    (" and keep every condition as it was", "，之前的筛选都不要动"),
    (", except take off the color restriction", "，这回去掉颜色要求"),
    (", but forget about stock this time", "，这次不再要求现货"),
    (", changing the color to black", "，只是改找黑色"),
    (" but limit those results to items in stock", "，再加上有货这项"),
    (" but raise the budget to $125", "，预算提高到125美元"),
    (" without imposing the previous brand", "，牌子这次不限制了"),
)
ONE = (
    ("leave only the old {f} from the {x} search", "恢复{x}时只拿回原来的{f}"),
    ("for {x} just take the {f} from the last time we looked for them", "挑{x}只要它之前那份{f}就够"),
    ("bring up {x} at their old {f} alone, nothing else", "回去找{x}，仅保留当时指定的{f}"),
    ("only the original {f} for those {x} should be reapplied", "只恢复当初找{x}用的{f}这一项"),
    ("restrict the returning {x} search to just its old {f}", "{x}那份老条件里，单独还原{f}"),
)
SHARE = (
    ("I need {x} too, same {f} as these", "我还需要{x}，照眼前这批的{f}找"),
    ("now I'd like to find {x} keeping the most recent {f}", "改成找{x}，接着用现在的{f}"),
    ("for the {x} use our {f} from the screen in front of us", "给{x}原样搬来当前这页的{f}"),
    ("use this same {f} for the next thing, {x}", "这套{f}也请用于下一种，要挑{x}"),
    ("carry our live {f} to the next category of {x}", "从现在的结果上拿{f}来挑{x}"),
)


def revision_examples():
    rng = Random(85145)
    articles = [item[:3] for item in catalog() if item[0] in COMMON]
    for _ in range(320):
        target, active = rng.sample(articles, 2)
        mode = rng.choice(BROWSE)
        action = rng.choice(["carry_budget", "carry_color", "carry_brand", "carry_stock"])
        subset = rng.choice(TERMS[action])
        current = rng.choice([action, "carry_filters"])
        suffix = rng.choice(AFTER)
        for label, slot, pattern, term in (
            ("current", current, rng.choice(SHARE), rng.choice(TERMS[current])),
            ("recall", "recall", combine(rng.choice(RETURN), rng.choice(REVISION)), subset),
            ("saved", action, rng.choice(ONE), subset),
        ):
            pair = fill(pattern, x=target[1:], f=term)
            for text in combine(pair, suffix):
                row = TransferTurn(mode, text, "new", "list", treatment=slot, source=label)
                yield from two_histories(row, active[0], target[0])


# The target and the requested fields are identical. The words about
# returning to a category on their own contain no evidence of the donor.
REVISIT = (
    ("back to {x} for a moment", "再帮我看回{x}"),
    ("let's have one more look at {x}", "咱们把{x}再翻出来看下"),
    ("as for those {x} from earlier", "说回刚开始想买的那种{x}"),
    ("I'd like another search for {x}", "我还要重新查一遍{x}"),
    ("could you go to {x} again", "麻烦再回去找找{x}"),
    ("show me some more {x} please", "再推荐一些{x}给我吧"),
    ("can we come back to browsing {x}", "能再接着挑{x}吗"),
    ("try {x} again now", "又想买{x}了"),
)
DONOR = (
    (("on this list", "眼下这张清单用的"), ("on their last list", "当时那张清单用的")),
    (
        ("of what you're showing me now", "现在给我看的这些的"),
        ("of their earlier results", "最早给它们定下的"),
    ),
    (
        ("that apply to the results on screen", "目前这些商品设的"),
        ("that applied to them the first time", "上次看它们时设的"),
    ),
    (("of the current selection", "当前这一组的"), ("of their initial selection", "第一回挑它们的")),
    (
        ("in the search I have open now", "正在看的商品所用的"),
        ("from when I was shopping for those", "原来找它时说过的"),
    ),
    (("of my newest query", "刚刚这次查询的"), ("of that original query", "第一次查询它的")),
    (("from here", "这一页上的"), ("from back then", "原来那次的")),
    (
        ("from what we just pulled up", "刚才筛出来这几款的"),
        ("from our previous look at them", "上回对它们提的"),
    ),
    (("from this latest batch", "最新这批的"), ("from the old batch of those", "当初那批的")),
)
SINGLE = (
    ("this time use only the {f} {from_}", "只用{from_}{f}"),
    ("please carry across just the {f} {from_}", "请把{from_}{f}单独挪过来"),
    ("take the {f} {from_}, and nothing more", "拿{from_}{f}就好，别的忽略"),
    ("let's stick to the {f} {from_} alone", "这次就按{from_}{f}来"),
    ("I only want to keep the {f} {from_}", "只想保留{from_}{f}这一条"),
    ("reapply the {f} {from_} with no additional requirements", "按{from_}{f}查，其他要求都撤掉"),
    ("bring over the {f} {from_}, but leave out the rest", "用{from_}{f}，剩下的别套过来"),
    ("keep just the {f} {from_} unchanged", "只有{from_}{f}不动"),
)


def matched():
    rng = Random(1729)
    names = [a[:3] for a in catalog() if a[0] in COMMON]
    for _ in range(576):
        target, active = rng.sample(names, 2)
        action = rng.choice(
            (
                "carry_budget",
                "carry_budget",
                "carry_budget_stock",
                "carry_color",
                "carry_stock",
                "carry_brand",
            )
        )
        term = rng.choice(TERMS[action])
        mode = rng.choice(BROWSE)
        start = fill(rng.choice(REVISIT), x=target[1:])
        phrase = rng.choice(SINGLE)
        suffix = rng.choice(AFTER)
        for label, modifier in zip(("current", "saved"), rng.choice(DONOR), strict=True):
            clause = fill(phrase, f=term, from_=modifier)
            for text in combine(start, (". ", "，"), clause, suffix):
                row = TransferTurn(mode, text, "new", "list", treatment=action, source=label)
                yield from two_histories(row, active[0], target[0])
