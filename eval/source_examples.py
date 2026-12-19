"""Contrast the origin of a price while holding the destination and actions fixed."""

from random import Random

from backend.qwen_policy import prompt
from backend.review import ORIGINS

from .context_examples import combine, fill
from .intent_examples import articles
from .ordinal_examples import GOALS, LINK, Example, operation, training_data
from .ownership_examples import TARGETS, owner_batches
from .retention_examples import BROWSE

# Both halves may mention a previous visit or the most recent search.
# The label depends on which list supplies the requested field.
OWNER_PHRASES = (
    (
        ("for what you just brought up", "来自刚展示那批"),
        ("for those specific products last time", "来自那种商品上次那份清单"),
    ),
    (
        ("from the list I'm on as I ask", "取自我提问时正看的页面"),
        ("from the list for this type on my last visit", "取自这类上次离开前的清单"),
    ),
    (
        ("in use immediately before switching", "照换品类前眼下在看的页面"),
        ("in use when I last picked out that sort of item", "照以前挑这种东西时的设置"),
    ),
    (
        ("on the screen we are looking at together", "来自眼前这个界面"),
        ("on the screen we saved for them", "来自原先给这类保存的页面"),
    ),
    (
        ("assigned to the selection I'm closing", "取自我正要关掉的结果"),
        ("assigned to that selection the last time around", "取自那一类上回的设置"),
    ),
    (
        ("for today's open results", "照现在打开的结果"),
        ("for that category by itself", "照那个品类本身最后一次的设置"),
    ),
    (
        ("we have in effect before the switch", "跟随当前搜索的设置"),
        ("we put in place for them earlier", "跟随之前给这一类定下的设置"),
    ),
    (
        ("from here, where I am browsing now", "取自我现在所在的页面"),
        ("from there, where I browsed them before", "取自之前浏览这类商品的页面"),
    ),
    (
        ("on the list visible to me at present", "照我这会儿看得到的清单"),
        ("on their own latest list", "照它们自己最新一次的清单"),
    ),
    (
        ("last used on the page in front of me", "用手头页面最后生效的条件"),
        ("last used when I looked at this type", "用当时看这类东西时最终确认的条件"),
    ),
    (
        ("from my most recently displayed items", "来自最近刚显示的这一组"),
        ("from the most recent time I asked for that category", "来自上回查这一品类时最终留下的设置"),
    ),
    (
        ("that belongs to our open results", "从还开着的这页抄过来"),
        ("that belongs to their own history", "从那个品类自己的记录里抄过来"),
    ),
)
FIELDS = (
    ("price limit", "限价"),
    ("highest acceptable price", "能接受的最高价"),
    ("budget", "预算"),
    ("maximum spend", "花费上限"),
    ("spending ceiling", "最高预算"),
    ("upper price bound", "价格上限"),
)
CLAUSES = (
    ("use the {field} {origin}, nothing else", "只要{field}，{origin}"),
    ("just keep the {field} {origin}", "仅保留{field}，{origin}"),
    ("only bring along the {field} {origin}", "只带上{field}，{origin}"),
    ("the {field} {origin} is all I need", "其他的都不用，{field}{origin}"),
    ("the only restriction should be the {field} {origin}", "这次只限制{field}，数值{origin}"),
    ("keep the {field} {origin} and clear all the other filters", "其余条件清空，{field}{origin}"),
)


def contrasts(size=320):
    rng = Random(3204705)
    products = articles()
    for i in range(size):
        mode = rng.choice(BROWSE)
        subject = fill(rng.choice(TARGETS), x=rng.choice(products)[1:])
        field, phrase = rng.choice(FIELDS), rng.choice(CLAUSES)
        goal = GOALS[i % len(GOALS)]
        follow = combine(rng.choice(LINK), operation(rng, goal)) if goal != "list" else ("", "")
        for label, origin in zip(("current", "saved"), rng.choice(OWNER_PHRASES), strict=True):
            setting = fill(phrase, field=field, origin=origin)
            left, right = (subject, setting) if i % 2 else (setting, subject)
            for message in combine(left, (". ", "。"), right, follow):
                yield Example(mode, message, "", goal, (), source=label)


def dataset():
    """Reuse role and ordinal examples. Explicit amounts and full recalls are controls."""
    batches = [
        *owner_batches(),
        ("ordinals", [(r, None) for r in training_data()]),
        ("sources", [(r, None) for r in contrasts()]),
    ]
    labels = {}
    for _, batch in batches:
        for row, _ in batch:
            if not row.source or getattr(row, "treatment", "carry_budget") not in {
                "carry_budget",
                "literal",
            }:
                continue
            source = ORIGINS.index(row.source if row.source in ORIGINS else "other")
            text = prompt(row.state, row.message)
            example = ([(0, len(row.message.strip()), 0)], [source])
            if labels.setdefault(text, example) != example:
                raise ValueError("Conflicting budget sources")
    return batches, labels
