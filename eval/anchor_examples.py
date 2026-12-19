"""Matched shopping-list and product-card references for the category readout."""

from dataclasses import dataclass
from random import Random

from backend.constraints import Constraints
from backend.context_policy import Context

from .context_examples import combine, fill
from .intent_examples import TimedTurn, articles
from .retention_examples import BROWSE


@dataclass(frozen=True)
class AnchorTurn(TimedTurn):
    anchor: str = ""


RANK = (("first", "第一"), ("second", "第二"), ("third", "第三"), ("last", "最后一"))
ERRANDS = (
    ("For the {n} thing on our list, look for {x}", "我们清单上{n}样要找{x}"),
    ("The {n} errand is to find {x}", "{n}个任务，麻烦查{x}"),
    ("Can we start the {n} search? Show me {x}", "能先开始{n}次搜索吗？给我列{x}"),
    ("As my {n} purchase I'd like {x}", "{n}件准备买的是{x}"),
    ("I wrote down {x} as the {n} item on my list", "我写的清单里{n}项为{x}"),
    ("My {n} stop today is {x}", "今天{n}站打算看{x}"),
    ("For our {n} order, bring up {x}", "我们{n}笔订单得查一下{x}"),
    ("Let's tackle the {n} item on the shopping list, {x}", "看一下购物单的{n}类，也就是{x}"),
    ("We're on the {n} item now. Can we shop for {x}", "该轮到{n}项了，能看看{x}吗"),
    ("I'd like {x} for the {n} part of the order", "我{n}个需要选的是{x}"),
    ("On my {n} trip through the store I need {x}", "进店要办的{n}件事就是找{x}"),
    ("One more thing. Make {x} my {n} search", "还得再逛逛。{n}次先搜{x}"),
    ("I have a {n} task in mind, show me {x}", "{n}个打算是看看{x}"),
    ("I need to get {x} for the {n} person", "给{n}位朋友买{x}"),
    ("The {n} type I have to look at is {x}", "{n}种要看的是{x}"),
    ("My {n} pick for a category is {x}", "我{n}样想找点{x}"),
)
FILTERS = (
    ("", ""),
    (" in stock", "，要有库存"),
    (" for under ${p}", "，低于{p}美元"),
    (" at most ${p} each", "，一件最多{p}美元"),
    (" below ${p}, in stock only", "，要有货并且低于{p}美元"),
)
INSPECT = (
    (". Open the {n} option", "，打开第{n}款详情"),
    (". Tell me about the {n} product on that page", "，这一页第{n}件给我介绍一下"),
    (". Can I read more about the {n} match?", "。多讲讲其中第{n}个好吗？"),
    (". Pull up the {n} product description", "，展开第{n}个结果的说明"),
    (". Show details for the {n} card", "，看一下第{n}款的详细资料"),
    (". Expand result number {num}", "，请展开第{num}件"),
    (". What is the {n} one like?", "，第{n}件怎么样"),
)
PLAIN = (
    ("List a few {x}", "给我搜几件{x}"),
    ("Any ideas for {x}", "想看一些{x}的推荐"),
    ("Could you help me look up {x}", "能不能查一下{x}"),
    ("I'd like to browse {x}", "我想看看{x}"),
    ("Time for a fresh look at {x}", "新搜一批{x}"),
)
UNRELATED = (
    (". Choose the lowest price from the first two.", "，帮我在前两个里挑价格低的。"),
    (". Compare the second and third options.", "，我想比较第二件和第三件。"),
    (". Which one has the highest rating?", "，哪件得分最高？"),
    (". Show me the choices for my family.", "，让我家里人看看有啥可选的。"),
    (".", "。"),
    (". I'd like some suggestions.", "，给点建议。"),
)


def numbered_searches(size=560):
    """A numbered errand can also ask to open a card with a different number."""
    rng = Random(32159)
    products = articles()
    for i in range(size):
        item, active, earlier = rng.sample(products, 3)
        mode = rng.choice(("start", "list", *BROWSE))
        ctx = Context(mode=mode)
        if mode != "start":
            ctx = Context(
                mode=mode,
                size=3,
                filters=Constraints(subcategories=frozenset({active[0]})),
                topics=tuple((k, "", "") for k in rng.choice(([], [earlier[0]], [item[0]]))),
            )
        cap = str(rng.randint(48, 183))
        limit = fill(rng.choice(FILTERS), p=(cap, cap))
        headline = combine(fill(rng.choice(ERRANDS), n=rng.choice(RANK), x=item[1:]), limit)
        plain = combine(fill(rng.choice(PLAIN), x=item[1:]), limit)
        j = rng.randrange(3)
        ordinal = RANK[j]
        follow = fill(rng.choice(INSPECT), n=(ordinal[0], ordinal[1][1:]), num=(str(j + 1), str(j + 1)))
        for label, pair in (
            ("task", headline),
            ("card", combine(headline if i % 2 else plain, follow)),
            ("other", combine(plain, rng.choice(UNRELATED))),
        ):
            for text in pair:
                yield (
                    AnchorTurn(
                        mode, text.strip(), "new", "details" if label == "card" else "list", anchor=label
                    ),
                    ctx,
                )


# In each contrast, the chosen name, memory layout, follow-up and noun
# order stay fixed while the direction of the search changes.
OPEN = (
    ("use the last settings we had for {x} and bring the results up", "把那次选{x}时的条件拿回来再列一次"),
    ("take me back to {x}, keeping what I asked for then", "先继续之前的{x}，要求跟那次相同"),
    ("I'd like to see the {x} we narrowed down the other day", "我现在得重看当时筛选过的{x}"),
    ("for {x} I'd prefer the exact search I had before", "{x}还是照刚才选它时的条件重新查"),
    ("can I resume browsing {x} without changing that search", "原先{x}那次搜索照旧，再进那一页"),
    ("open our previous {x} results once more as they stood", "把上回{x}的结果按当时原样给我"),
    ("please get the old selection of {x} back on screen", "麻烦把挑过的{x}按那时的设置拿出来"),
    ("I need the earlier filters restored on {x}", "{x}得把之前用过的要求恢复一下"),
)
SEPARATE = (
    ("start over with a separate list for {x}", "眼下新开一个搜索，帮我列{x}"),
    ("my current errand is a brand new search for {x}", "要另选的是{x}，开个新页面"),
    ("I want to begin shopping for {x} with no conditions applied", "现在给我不加条件查些{x}"),
    ("pull up options for {x} as a new task", "先独立查看{x}有哪些结果"),
    ("run a new lookup for {x} without inheriting anything", "我得全新搜{x}，不沿用之前的要求"),
    ("give me my own page for {x} first", "先另起一页找{x}"),
    ("let me browse {x} without referring to the previous list", "别照前一份清单来，这回单独找{x}"),
    ("I need to switch to {x} for a new purchase", "我换个采购目标，马上看{x}吧"),
)
WAIT = (
    ("I'll return to {x} in a couple of days", "{x}回头有空再接着逛"),
    ("we can leave {x} till this afternoon", "下午再挑{x}也行"),
    ("I'm in no hurry to resume looking for {x}", "我不急着继续搜{x}"),
    ("visiting {x} again can wait", "晚些再回来逛{x}"),
    ("we'll finish off the {x} later", "{x}之后再挑完"),
    ("I'd rather handle {x} another day", "{x}那边我明天再处理"),
)


def paired_directions(size=256):
    from .intent_examples import EXTRA
    from .role_examples import ROLES

    rng = Random(9591)
    products = articles()
    for i in range(size):
        items = rng.sample(products, 6)
        names = [p[1:] for p in items[:3]]
        mode = rng.choice(BROWSE)
        for slot, label in enumerate(ROLES):
            others = [p[0] for j, p in enumerate(items[:3]) if j != slot]
            rng.shuffle(others)
            if i % 3 == 0:
                saved = [items[slot][0], others[1]]
            elif i % 3 == 1:
                saved = [others[1]]
            else:
                saved = [p[0] for p in items[3:]] + [items[slot][0]]
            ctx = Context(
                mode=mode,
                size=3,
                filters=Constraints(subcategories=frozenset({others[0]})),
                topics=tuple((k, "", "") for k in saved),
            )
            prefix, suffix = rng.choice((("Okay. ", "那就这样，"), ("", ""))), rng.choice(EXTRA)
            clauses = [fill(rng.choice(WAIT), x=name) for name in names]
            for action, phrases in (("recall", OPEN), ("redirect", SEPARATE)):
                clauses[slot] = fill(rng.choice(phrases), x=names[slot])
                stop = (". ", "。")
                for text in combine(prefix, clauses[0], stop, clauses[1], stop, clauses[2], suffix):
                    yield TimedTurn(mode, text, "new", "list", target=label, treatment=action), ctx
