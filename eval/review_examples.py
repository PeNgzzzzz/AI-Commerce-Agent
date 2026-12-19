"""Contrast a reference to an existing comparison with a request for another one."""

from dataclasses import dataclass
from random import Random

from .context_examples import combine, fill
from .intent_examples import articles
from .scheduled_examples import CARDS, GROUPS, WINNER

# These nouns can occur in both the one-step and multi-step instructions.
PAIRS = (
    ("the items in our comparison", "我们拿来比较过的那两件"),
    ("the last two you compared", "你最后对比过的两款"),
    ("the products from that side-by-side view", "刚放在一块儿对照的两件"),
    ("the pair on the comparison chart", "对照表里这俩"),
    ("the two in the table", "比较表上的那对"),
    ("the options we already put side by side", "对比过的那一对"),
    ("the items from our latest comparison table", "你给的对比表上的两款"),
    ("that pair of products", "这一对选项"),
    ("both compared options", "前面做了对比的两个选项"),
    ("the options in your comparison", "上张对比表中的两件商品"),
)
COMPARE = (
    ("show a comparison of {x}", "请做个{x}的对比"),
    ("put {x} side by side", "把{x}并列起来看看"),
    ("compare {x}", "对照一下{x}"),
    ("let me compare {x} first", "先给我比较一下{x}"),
    ("make a comparison table for {x}", "给{x}列张对比表"),
    ("give me another comparison of {x}", "帮我再对比一遍{x}"),
)
PICK = {
    "price": (
        ("choose the less expensive one from {x}", "选{x}里花费比较少的那个"),
        ("which of {x} costs less?", "{x}哪一个比较划算？我选便宜的"),
        ("pick the cheaper of {x}", "请为我挑{x}里卖得便宜的"),
        ("select from {x} based on the lowest price", "给我定{x}中标价低的"),
        ("out of {x}, take the one that saves more", "从{x}中选比较省钱的一个"),
        ("choose by price between {x}", "{x}里哪一个更便宜就推荐哪一个"),
    ),
    "rating": (
        ("choose the higher rated item out of {x}", "挑{x}里口碑比较好的"),
        ("which of {x} has the best score?", "我想定{x}中评分比较高的一样"),
        ("take the one with more stars out of {x}", "从{x}里选星数多的"),
        ("pick the better reviewed of {x}", "{x}里哪个评价好些？就挑它"),
        ("from {x}, recommend the one with the higher rating", "{x}中按得分帮我挑得分高的那个"),
        ("select from {x} by customer rating", "选出{x}中买家打分高的那一件"),
    ),
}
LOOKUP = (
    ("Start over on {x}. This time I have a budget of {p}", "重新挑{x}，这次限价{p}"),
    (
        "Let me see {x} from scratch, using only a price limit of {p}",
        "不沿用以前的要求，再查{x}，只限{p}以内",
    ),
    (
        "Open a separate page for {x} up to {p} without any old filters",
        "单独开页看{x}，最高{p}，别的条件全部取消",
    ),
    ("Search for {x} again with {p} as the only ceiling", "再帮我找{x}，只要求价格上限是{p}"),
    ("Show me {x} using the budget from my current results", "看一下{x}，借用现在页面的金额限制"),
    ("Look at {x} with only the last price cap used for those items", "找{x}，只沿用它们自己上次的预算"),
    ("Restore my earlier listing of {x} as I left it", "把先前查{x}的筛选条件全都恢复"),
)
DETAILS = (
    ("open {x}", "打开{x}看看"),
    ("read me the description of {x}", "给我讲讲{x}的详情"),
    ("show more information for {x}", "把{x}的具体介绍发给我看看"),
)
CONNECT = ((". Then ", "。接着"), (", and ", "，再"), (". On that page, ", "。在这页上，"))


@dataclass(frozen=True)
class Instruction:
    state: str
    message: str
    goal: str
    review: str = "none"
    location: str = ""
    address: str = ""
    target: str = ""


PREFIXES = (
    ("Regarding {x}, ", "关于{x}，"),
    ("Let's focus on {x}. ", "把范围定在{x}。"),
    ("Take {x}. ", "{x}，"),
    ("I only care about {x}. ", "就看{x}。"),
    ("Limit it to {x}. ", "只考虑{x}，"),
    ("We have {x}. ", "前面提到了{x}。"),
)
PREVIEW = (
    ("compare them once more", "把它们重新对比一次"),
    ("compare them", "比较一下"),
    ("first show their comparison", "再给个对比表"),
    ("put them next to each other", "把两件再摆在一起比比"),
    ("I'd like to compare both again", "请把这俩再作个比较"),
    ("show how they differ", "对比一下两样商品"),
    ("give me a fresh comparison", "再比一回"),
    ("line the products up for comparison", "放在一起做比较"),
    ("can I see the comparison again?", "先对照看看这两件好吗？"),
    ("compare both a second time", "这两样请重新比较"),
    ("compare these options again", "两件先并排对比"),
    ("lay them out side by side", "把它们对照一下"),
)
SHORT_PICK = {
    "price": (
        ("pick the one at a lower price", "决定用较便宜的那款"),
        ("choose the cheaper one", "帮我挑价格低的"),
        ("which is less costly?", "哪个比较省？帮我选省的"),
        ("save me some money with your choice", "推荐标价便宜的那个"),
        ("recommend whichever is cheaper", "选一件花销比较小的"),
        ("go for the one costing less", "按便宜来定一件"),
        ("pick the least expensive item", "就选比较便宜的一件吧"),
    ),
    "rating": (
        ("choose whichever is rated higher", "帮忙选分数比较高的一款"),
        ("pick by ratings", "请按用户打分推荐一个"),
        ("please select the one with more stars", "选星级比较好的"),
        ("I'd like the better rated option", "按买家评价推荐一件评价高的"),
        ("who has the higher review score?", "哪个得分比较高？就选那个"),
        ("pick the one with the best customer reviews", "我要评价最好的"),
        ("go with the highest star rating", "挑一款评分高的"),
    ),
}
OPEN_PICK = (
    *WINNER,
    (". Show me its details", "。展开详情看看"),
    (" and tell me more about it", "，选好后展开它的详细信息"),
    (". Open its product details for me", "。打开所选的商品页"),
    (". Describe it for me", "。把介绍也给我看一下"),
    (" and bring up that item's description", "，再把选定的那个介绍一下"),
    (" and pull up the details", "，最后看看它的详情"),
    (". Show whichever one you picked in detail", "。选完以后详细说一下它"),
    (" and open it", "，展开它"),
)
JOINS = (
    (", then ", "，然后"),
    (" and ", "，"),
    (". Afterwards, ", "。再"),
    (", and then ", "，接下来"),
    (". Finally, ", "。最后"),
)


def step_pairs(size=552):
    """Insert a request for comparison, a request for details, or both.

    The entire choice clause, including any pronoun, is byte-identical
    in all four versions. A mention of a comparison may occur in any of them.
    """
    rng = Random(76013)
    for i in range(size):
        goal = ("rating", "price")[i % 2]
        group = rng.choice(PAIRS)
        action = rng.choice(SHORT_PICK[goal])
        linked = rng.choice(
            (
                ("both items", "那两件"),
                ("this pair", "这两个"),
                ("them", "它们"),
                ("the two", "这两个候选"),
                ("that pair", "这两款"),
            )
        )
        lead = fill(rng.choice(PREFIXES), x=group) if i % 4 in (0, 1) else ("", "")
        if i % 4 == 2:
            action = fill(rng.choice(PICK[goal]), x=group)
        if i % 4 == 3 and i % 3:
            action = fill(rng.choice(PICK[goal]), x=linked)
        compare = rng.choice((rng.choice(PREVIEW), fill(rng.choice(COMPARE), x=linked)))
        if i % 4 == 3 and i % 3 == 0:
            compare = fill(rng.choice(COMPARE), x=group)
        prefix = combine(compare, rng.choice(JOINS))
        suffix = rng.choice(OPEN_PICK)
        for step, before, after in (
            ("none", ("", ""), ("", "")),
            ("details", ("", ""), suffix),
            ("compare", prefix, ("", "")),
            ("both", prefix, suffix),
        ):
            for text in combine(lead, before, action, after):
                yield Instruction("pair", text, goal, step)


# The same comparative noun and adverb can occur together with an
# affirmative, negative or absent request for another comparison.
PAST = (
    ("the two entries in the comparison", "比较表里那两样"),
    ("the pair in the side-by-side listing", "并排作过对照的那两件"),
    ("the things on the comparison chart", "那张对比表内的商品"),
    ("the two from your last table", "上一个表格里这两款"),
    ("both products from that earlier comparison", "刚才比较过的两件"),
    ("the items displayed side by side", "摆在一起比过的这两样"),
    ("the pair we compared before", "先前对比过的两款"),
    ("the ones on the comparison screen", "对比页中的那一对"),
    ("the options in your table", "你列的比较表上那两个"),
)
POLARITY = (
    (
        ("compare the two again", "请再把两个比较一次"),
        ("don't compare the two again", "不用再把两个比较一次"),
    ),
    (("repeat the comparison", "重复做一次对比"), ("skip the repeat comparison", "重复对比就省了")),
    (("give me a new comparison", "重新比一下"), ("no need for a new comparison", "不用重新比")),
    (("first compare them", "先再作比较"), ("don't bother comparing again", "别再作比较")),
    (("show the table again", "再列一回对比表"), ("leave the table out", "不用再列对比表")),
    (("compare them first", "先给我比较一下"), ("no need to compare them", "省去比较这一步")),
)
QUESTIONS = {
    "price": (
        ("which costs less? Get me the cheaper option", "哪款比较便宜？请挑价低的那款"),
        ("which would save me money? Select that one", "哪件比较省？我要花钱少的"),
        ("which is the cheaper one? I want that option", "哪个价钱比较低？就定那个吧"),
        ("which one has a lower price? I'll go with it", "哪个会比较实惠？帮我选便宜的"),
        ("which has the lower price tag? Make that my pick", "哪个花费少一些？替我挑那个"),
    ),
    "rating": (
        ("which gets higher ratings? Choose that one", "哪样评价比较好？我选它"),
        ("which has more stars? I want that one", "哪一款分数比较高？麻烦帮我挑出来"),
        ("which scored better? That's the one to pick", "哪个评分高？推荐那个给我"),
        ("which has stronger reviews? Select the better reviewed item", "顾客比较满意哪款？挑评价好的那款"),
        ("which is rated higher? Go with that one", "哪个星级比较高？就选它"),
    ),
}


def prior_comparisons(size=144):
    rng = Random(13765)
    for i in range(size):
        group = rng.choice(PAST + PAIRS)
        goal = ("price", "rating")[i % 2]
        question = rng.choice(QUESTIONS[goal])
        positive, negative = rng.choice(POLARITY)
        stem = combine(("For ", ""), group, (", ", "，"))
        detail = rng.choice(OPEN_PICK) if i % 3 == 0 else ("", "")
        join = rng.choice(((". ", "，"), (". Next, ", "。"), (", then ", "，然后")))
        for clause, repeat in (
            (("", ""), False),
            (combine(positive, join), True),
            (combine(negative, join), False),
        ):
            tag = ("none", "compare", "details", "both")[int(repeat) + 2 * bool(detail[0])]
            for text in combine(stem, clause, question, detail):
                yield Instruction("pair", text, goal, tag)


def contrasts(size=264):
    """Keep the page, budget, comparison group and decision criterion fixed per block."""
    rng = Random(61723)
    names = articles()
    for i in range(size):
        page = i % 3 == 0
        state = "pair" if page else rng.choice(("list", "pair", "focus"))
        subject = rng.choice(PAIRS if page else GROUPS)
        n = rng.randrange(18, 176)
        lookup = fill(rng.choice(LOOKUP), x=rng.choice(names)[1:], p=(f"${n}", f"{n}美元"))
        setup = ("", "") if page else combine(lookup, rng.choice(CONNECT))
        criterion = ("rating", "price")[i % 2]
        instruction = rng.choice(PICK[criterion])
        before = fill(rng.choice(COMPARE), x=subject)
        decision = fill(instruction, x=subject)
        repeated = combine(before, rng.choice(CONNECT[:2]), fill(instruction, x=("those two", "这两件")))
        after = rng.choice(WINNER)
        steps = [
            ("compare", "none", combine(setup, before)),
            (criterion, "none", combine(setup, decision)),
            (criterion, "details", combine(setup, decision, after)),
            (criterion, "compare", combine(setup, repeated)),
            (criterion, "both", combine(setup, repeated, after)),
        ]
        if not page:
            steps.extend(
                [
                    ("list", "none", lookup),
                    ("details", "none", combine(setup, fill(rng.choice(DETAILS), x=rng.choice(CARDS)))),
                ]
            )
        for goal, review, messages in steps:
            for text in messages:
                yield Instruction(state, text, goal, review, "pair" if page else "")
