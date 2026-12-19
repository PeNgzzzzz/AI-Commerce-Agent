"""Compositional bilingual examples with an annotated role for each literal ordinal."""

from dataclasses import dataclass
from itertools import chain
from random import Random

from backend.ordinal import GOALS, ROLES, mentions
from backend.qwen_policy import prompt

from .context_examples import combine, fill
from .history_examples import RANKS, SPECIAL, TASKS
from .retention_examples import BROWSE

# Ordinal pairs need no names, prices, search histories or product IDs.
# A row pairs an ordinal search with an independent operation on its results.
SEARCH = (
    ("the {n} newest search I parked", "按时间从晚到早第{n}个暂停的查询"),
    ("my {n} most recent search", "最近搜过的品类里倒数第{n}个"),
    ("number {d} among the searches I've left, counting back from now", "离开过的品类从后往前第{d}个"),
    ("the {n} prior query in reverse chronological order", "之前的查询按倒序第{n}次"),
    ("the {n} search back from here", "从正在看的这页向前数第{n}份搜索"),
    ("the {n} category on hold by recency", "先前搁置的品类第{n}新的那一个"),
    ("my recent searches in descending date order, entry {d}", "此前搜索按时间倒排第{d}条"),
    ("the {n} most recently closed search", "倒数第{n}份关掉的搜索"),
    ("the {n} of the previous categories, going backwards", "从刚离开的开始数第{n}项"),
    ("search {d} in order of how recently I left it", "照离开时间从近到远，第{d}次查询"),
)
OPEN = (
    ("Show {x} again", "再翻出{x}"),
    ("Get the old results of {x} back", "把{x}按原条件找回来"),
    ("Can we continue with {x}?", "能接着看{x}吗？"),
    ("I'd like the settings I used on {x}", "我想沿用{x}的要求看一看"),
    ("Go back to {x} with my filters", "切回{x}并且保留所有的筛选"),
    ("Restore {x} from my history", "历史里请恢复{x}"),
)
SEQUENCE = (
    ("Put earlier searches in order from new to old. ", "把以前查的按时间从晚到早排。"),
    ("Most recent first, excluding the current results, ", "不算现在这批，从最近的开始，"),
    ("Starting at the last search I put away, ", "从最后放下的搜索算起，"),
    ("Looking at my past queries in reverse time order, ", "查询历史按逆时间顺序，"),
    ("Think of my past categories with the newest first. ", "先前查过的品类从近期往前，"),
    ("Take the queries I suspended, starting with the newest. ", "先前暂停的搜索按最新到最早，"),
)
POINT = (
    ("I want the {n} one as it was", "我要第{n}个，条件照旧"),
    ("pull up the {n} one for me", "调回第{n}份"),
    ("bring me back to entry {d}", "把第{d}条重新打开"),
    ("reopen the {n} one with the original settings", "请按当时的要求打开第{n}项"),
    ("can you return to number {d}?", "可以切回第{d}个吗？"),
)
CARDS = (
    ("the {n} product", "第{n}款商品"),
    ("the {n} option", "第{n}个选择"),
    ("result #{d}", "第{d}条结果"),
    ("item {d}", "第{d}件"),
    ("#{d}", "第{d}个"),
    ("the {n} one", "第{n}项"),
    ("the {n} listing", "第{n}条"),
)
LINK = (
    (". From that list, ", "。在那批结果里，"),
    (". Could you also ", "。然后能否"),
    (", and then ", "，接下来"),
    (". After reopening it, ", "。回来之后，"),
    (". For the results you get, ", "。搜好再"),
)
CURRENT = (
    ("Keep me in this search. ", "继续看现在这次搜索。"),
    ("Right here in these search results, ", "就当前这批结果，"),
    ("I haven't finished with this category. ", "先别换品类，"),
    ("Just within this search, ", "在本次查询里面，"),
)
PLAIN = (
    ("I want my most recent query again", "我想再看刚刚离开的品类"),
    ("Go back one search and keep the same restrictions", "回到前一份查询，要求不动"),
    ("The latest previous search is the one I'd like you to restore", "麻烦恢复最近保存的那次搜索"),
    ("Can I return to my last category?", "之前最后看的品类可以再打开吗？"),
)


@dataclass(frozen=True)
class Example:
    state: str
    message: str
    rank: str
    goal: str
    roles: tuple[int, ...]
    source: str = ""


def example(mode, rank, goal, *parts, source=""):
    for i in range(2):
        text, tagged = "", []
        for role, pair in parts:
            piece = pair[i]
            for start, end, n in mentions(piece):
                tagged.append((len(text) + start, len(text) + end, n, ROLES.index(role)))
            text += piece
        if mentions(text) != [row[:3] for row in tagged]:
            raise ValueError("Clause boundary changes a coordinate")
        yield Example(mode, text, rank, goal, tuple(row[-1] for row in tagged), source)


def item(rng, index):
    _, n, _, d = RANKS[index]
    return fill(rng.choice(CARDS), n=n, d=d)


def operation(rng, goal):
    if goal == "list":
        return ("", "")
    left, right = rng.sample(range(3), 2)
    ref = item(rng, left)
    if goal != "details":
        second = item(rng, right)
        ref = (ref[0] + " and " + second[0], ref[1] + "和" + second[1])
    return fill(rng.choice(TASKS[goal]), x=ref)


def examples(size=384):
    rng = Random(442123)
    for i in range(size):
        mode, goal = rng.choice(BROWSE), GOALS[i % len(GOALS)]
        task = operation(rng, goal)
        connect = rng.choice(LINK)
        direct, lead, point, opener = map(rng.choice, (SEARCH, SEQUENCE, POINT, OPEN))
        tail = () if goal == "list" else (("other", connect), ("card", task))
        for j, (rank, n, _, d) in enumerate(RANKS[:5]):
            ref = fill(direct, n=n, d=d)
            if i % 3 == 0:
                parts = (("other", lead), ("search", fill(point, n=n, d=d)))
            elif i % 3 == 1 and tail:
                parts = (("card", task), ("other", (" using ", "，用的是")), ("search", ref))
                yield from example(mode, rank, goal, *parts)
                continue
            else:
                parts = (("search", fill(opener, x=ref)),)
            yield from example(mode, rank, goal, *parts, *tail)
            if j == i % 4 and tail:
                # Same search and items, but the shopper defers the return.
                yield from example(
                    mode,
                    "page",
                    goal,
                    ("other", ("Before going back to ", "在切换到")),
                    ("other", ref),
                    ("other", (", stay here and ", "之前，先在这页")),
                    ("card", task),
                )
        for key in ("previous", "second", "unknown", "oldest"):
            spec = rng.choice(PLAIN) if key == "previous" else fill(opener, x=rng.choice(SPECIAL[key]))
            yield from example(mode, key, goal, ("search" if key == "second" else "other", spec), *tail)
        if tail:
            yield from example(mode, "page", goal, ("other", rng.choice(CURRENT)), ("card", task))
        # The same words can refer to a result from this search.
        _, n, _, d = RANKS[i % 4]
        yield from example(
            mode, "page", "details", ("other", rng.choice(CURRENT)), ("card", fill(point, n=n, d=d))
        )


PRESENT = (
    ("from the results I've got open", "从我眼前这页取得的"),
    ("used on this batch right now", "手上这一批的"),
    ("on the list I'm browsing", "此时浏览的清单上用的"),
    ("from what you're showing now", "目前展示的这些商品的"),
    ("in effect on this very page", "现在这个页面的"),
    ("that applies here at the moment", "这会儿这边生效的"),
)
PAST = (
    ("from the last time I shopped for that type", "上回挑这一类时用的"),
    ("last used for that category", "这个品类最后一次的"),
    ("from my earlier search for those products", "当初找那种商品的"),
    ("that I changed for those previously", "那时候给它调过的"),
    ("on their own saved page", "它自己那页保存的"),
    ("that we decided on for them earlier", "之前给它们商量好的"),
)
LIMIT = (
    ("take only the price limit {s}", "只用{s}价格上限"),
    ("I need just the top price {s}", "我只需要{s}限价"),
    ("use the spending cap {s} and nothing else", "保留{s}预算，别的都不用"),
    ("keep a single filter, the price ceiling {s}", "只搬一个条件，就是{s}最高价"),
    ("the only setting to copy is the budget {s}", "只继承{s}预算这一条"),
)
RESTORE = (
    ("reuse the entire search for {x}, with all my changes", "继续先前的{x}搜索，也要保留改过的条件"),
    ("go back to {x} as we last left them", "再看一次{x}，保留上回走之前的全部设置"),
    ("reopen {x} with every revision I've made", "重开上次查过的{x}，所有改动照用"),
    ("restore the filters I last chose for {x}", "把上回选{x}的条件原样调出来"),
)
FRESH = (
    ("find {x} without earlier settings", "不要带之前的筛选，单独找{x}"),
    ("start again on {x} and ignore all my past changes", "重新搜{x}，忽略先前的全部修改"),
    ("leave old settings behind and look through {x}", "先前的设置都作废，查一下{x}"),
    ("a new search for {x} with no restrictions", "另开一个不限条件的{x}搜索"),
)


def named_examples(size=336):
    """Hold the product, order and follow-up fixed and vary only the filter instruction."""
    from .intent_examples import BROWSE_OTHER, RETURN_TO, articles
    from .ownership_examples import TARGETS

    rng = Random(109342)
    types = articles()
    for i in range(size):
        mode = rng.choice(BROWSE)
        x = rng.choice(types)[1:]
        subject = fill(rng.choice(TARGETS + BROWSE_OTHER), x=x)
        shape = rng.choice(LIMIT)
        ops = GOALS[i % len(GOALS)]
        ask = operation(rng, ops)
        if ops in ("price", "rating") and i % 3 == 0:
            # A comparison before the choice or an inspection afterwards
            # must remain distinct from a single decision.
            if i % 2:
                ask = combine(("Compare the options, then ", "先比较选项，接着"), ask)
            else:
                ask = combine(ask, (" and open the winning item", "，再展开选中那一款"))
            ops = "sequence"
        tail = () if ops == "list" else (("other", rng.choice(LINK)), ("card", ask))
        n = rng.randrange(17, 158)
        amount = (f"set my price limit at ${n}", f"预算设定为{n}美元")
        clauses = {
            "current": fill(shape, s=rng.choice(PRESENT)),
            "saved": fill(shape, s=rng.choice(PAST)),
            "literal": amount,
            "other": rng.choice(
                (
                    ("keep just the brand", "只沿用品牌"),
                    ("only available stock", "只限现货"),
                    ("same color only", "只保留颜色"),
                    ("copy everything on this page", "照用这页全部条件"),
                )
            ),
        }
        for label, clause in clauses.items():
            pair = (subject, clause) if i % 2 else (clause, subject)
            request = combine(pair[0], (". ", "。"), pair[1])
            yield from example(mode, "", ops, ("other", request), *tail, source=label)
        for label, forms in (("recall", RESTORE + RETURN_TO), ("redirect", FRESH)):
            request = fill(rng.choice(forms), x=x)
            yield from example(mode, "", ops, ("other", request), *tail, source=label)


def training_data():
    unique = {}
    for row in chain(examples(), named_examples()):
        text = prompt(row.state, row.message)
        if unique.setdefault(text, row) != row:
            raise ValueError("Inconsistent ordinal supervision")
    return list(unique.values())
