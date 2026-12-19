"""Contrast similar multi-step requests while holding item type and criterion fixed."""

from random import Random

from .context_examples import GROUP, ONE, bilingual, combine, fill, instruction
from .policy_examples import catalog

COMPARE = (
    ("First compare {x} side by side. ", "先把{x}放一起对比一下，"),
    ("Please compare {x}, ", "比较{x}，"),
    ("I need a table comparing {x}. Then ", "给我一张{x}的比较表，再"),
    ("Line up {x} so I can compare them. ", "并列展示{x}的差别，然后"),
    ("Lay out the differences between {x} and ", "把{x}的区别列一下，然后"),
    ("Compare {x} for me and ", "将{x}做个对照，"),
    ("Make a comparison of {x} and ", "把{x}放一起比一比，再"),
    ("Stack {x} up against one another. ", "{x}帮我横向比较，再"),
)
DESCRIBE = (
    (". Include the details of whatever you choose", "，再打开选中款的商品资料"),
    (". Can you describe your selection?", "，还有，你选的那个能介绍一下吗"),
    (", then tell me what it's made from", "，顺便说说那一件是什么材质的"),
    (", and pull up the specifications for that one", "，把最后选的这款的详情打开"),
    (". Open the winning item too", "，选完我得看你挑的那款的详情"),
    (". Tell me more about your pick afterward", "，推荐完麻烦说下它的材质"),
)
CHOICES = {
    "price": (
        ("pick the one that costs less", "挑价格低的"),
        ("recommend whichever saves money", "再选花钱更少的那种"),
        ("select the cheapest of these", "从里面找最便宜的"),
        ("use the lowest price to decide", "哪个最省钱就定哪个"),
        ("make your recommendation by price", "按价钱最低的推荐"),
    ),
    "rating": (
        ("recommend by highest rating", "按评分高的推荐"),
        ("pick whoever came out ahead in the reviews", "选出星级最高的那款"),
        ("use stars to make your pick", "挑评价好的那件"),
        ("choose the one buyers rated highest", "谁打分高就选谁"),
        ("select the better reviewed item", "选顾客给分更高的那个"),
    ),
    "reuse": (
        ("choose by the criterion from earlier", "按先前的标准定一个"),
        ("pick according to our last decision", "就跟刚才一样挑"),
        ("apply the last priority again", "沿用前面的标准选一个"),
    ),
    "switch": (
        ("choose by the other of our two criteria", "用没用过的那个标准选"),
        ("make your pick by the opposite criterion", "换另外那种选法选一个"),
        ("switch the deciding factor and choose again", "把选择依据换到另一项再挑"),
    ),
}
END = {
    "page": (
        ("the entire page of results", "这一页所有候选"),
        ("all three pairs", "这三双里全部"),
        ("all three matches together", "三款全算上"),
    ),
    "first_two": (("the first couple of options", "排头两件"), ("the first two results", "头两件商品")),
    "last_two": (
        ("the bottom pair", "页面底下那两样"),
        ("the bottom two results", "最末两件"),
        ("the final two matches", "排最后两款"),
    ),
    "outer": (
        ("the first and the final listing", "开头那件和结尾那件"),
        ("the first with the last", "队头和队尾"),
    ),
    "mentioned": (
        ("number two and number one", "二号和一号"),
        ("#3 with #2", "第三与第二"),
        ("option 1 and option 3", "按一、三的顺序"),
    ),
}


def programs(rng, items):
    """A factorial design gives each requested operation a matched negative."""
    for i in range(400):
        key, en, zh, *_ = rng.choice(items)
        price = str(rng.randint(56, 154))
        route = rng.choice(("new", "edit", "current", "next", "new", "edit"))
        state = "start" if route == "new" else rng.choice(("focus", "pair", "list", "photo"))
        active = "" if route == "new" else key
        constraint = {
            "new": (
                ("Search for {p} under ${v}. ", "找低于{v}美元的{p}，"),
                ("Bring up some {p} that are in stock. ", "想看有货的{p}，"),
                ("I'm after {p}, ${v} or less. ", "{p}我只能出到{v}美元，"),
                ("Could you find me some {p}? ", "麻烦先给我搜几款{p}。"),
            ),
            "edit": (
                ("Keep only the ones in stock. ", "重新筛选成现货，"),
                ("Restrict to black and ", "调整为黑色，"),
                ("I can now spend at most ${v}. ", "这次上限是{v}美元，再"),
                ("Filter the results to below ${v}, ", "把预算调整到低于{v}美元，"),
                ("I need you to narrow the choices to blue. ", "改成只给我蓝色。"),
            ),
            "current": (
                ("", ""),
                ("As for these {p}, ", "关于刚才的{p}，"),
                ("One more thing. ", "另外，"),
            ),
            "next": (
                ("Show another page of {p}. ", "再来一页{p}，"),
                ("Load the next batch and ", "翻页后"),
                ("On a fresh page with the same filters, ", "换下一批，条件还不变，"),
            ),
        }
        start = fill(rng.choice(constraint[route]), p=(en, zh), v=(price, price))
        scope = rng.choice(tuple(END))
        group = rng.choice(END[scope] + GROUP[scope])
        criterion = rng.choice(("rating", "price")) if state == "pair" else ""
        goal = (
            rng.choice(("price", "rating", "reuse", "switch"))
            if criterion
            else rng.choice(("price", "rating"))
        )
        pick = rng.choice(CHOICES[goal])
        describe = rng.choice(DESCRIBE)
        align = fill(rng.choice(COMPARE), x=group)
        plain = fill(
            rng.choice(
                (
                    ("Among {x}, ", "就从{x}中"),
                    ("Considering only {x}, ", "只看{x}，"),
                    ("Out of {x}, ", "{x}之间，"),
                )
            ),
            x=group,
        )
        for comparing in (True, False):
            for details in (True, False):
                review = ("none", "compare", "details", "both")[comparing + 2 * details]
                phrase = combine(
                    start, align if comparing else plain, pick, describe if details else ("", "")
                )
                yield from bilingual(
                    state, phrase, route, goal, scope, active=active, criterion=criterion, review=review
                )


def pointers(rng, items):
    for i in range(270):
        key, en, zh, *_ = rng.choice(items)
        scope = rng.choice(tuple(END))
        group = rng.choice(END[scope] + GROUP[scope])
        state = rng.choice(("list", "pair", "focus"))
        for goal, forms in (
            (
                "reuse",
                (
                    ("Same way we chose before, but this time for {x}", "用上回那个准则给{x}选一个"),
                    (
                        "Remember your last recommendation? Choose like that for {x}",
                        "之前你用什么方法选的，就怎么从{x}再挑",
                    ),
                    (
                        "Following the logic of the last page, pick from {x}",
                        "从{x}中照上一页的办法推荐一下",
                    ),
                    ("I'd like to keep deciding that way for {x}", "拿同样的标准在{x}当中做决定"),
                    ("Without changing how you ranked things, pick among {x}", "标准照搬，这一回只考虑{x}"),
                ),
            ),
            (
                "switch",
                (
                    (
                        "We have cost and buyer scores. Use the other one on {x}",
                        "便宜和评分这两条换到另一条，来给{x}挑个好的",
                    ),
                    (
                        "Instead of the last priority use the remaining option, {x}",
                        "刚才的标准不用，按另一种在{x}间替我决定",
                    ),
                    (
                        "Price or stars? Use whichever we skipped last time on {x}",
                        "价格或星级，上次用过的那条换掉，再看{x}",
                    ),
                    (
                        "Try switching to the other factor and decide on {x}",
                        "按相反的衡量标准在{x}中做选择",
                    ),
                ),
            ),
        ):
            phrase = fill(rng.choice(forms), x=group)
            for previous in ("price", "rating"):
                yield from bilingual(state, phrase, "current", goal, scope, active=key, criterion=previous)
    for i in range(168):
        key, en, zh, *_ = rng.choice(items)
        a, b = rng.sample(range(1, 4), 2)
        positions = (str(a) + " and " + str(b), f"{a}号和{b}号")
        ref = fill(
            rng.choice(
                (
                    ("Make that {x} instead", "更正，改成{x}"),
                    ("My mistake. {x} are the correct ones", "我说错了，应该是{x}"),
                    ("The options I meant were {x} of the {p}", "是{x}那两个{p}，我搞错了"),
                    ("I mixed up the numbers. Use {x}", "数字报错了，{x}才对"),
                )
            ),
            x=positions,
            p=(en, zh),
        )
        for mode, goal in (("need_compare", "compare"), ("repair", "repeat")):
            yield from bilingual(mode, ref, "current", goal, "mentioned", active=key)


def references(rng, items):
    for i in range(350):
        key, en, zh, *_ = rng.choice(items)
        a, b = rng.sample(("one", "two", "three"), 2)
        i, j = (("one", "two", "three").index(w) + 1 for w in (a, b))
        name = rng.choice(
            (
                (f"{en} {a} and {b}", f"{zh}第{i}款和第{j}款"),
                (f"{en} {i} and {en} {j}", f"按{i}、{j}的顺序"),
                (f"choices {a} and {b}", f"{i}号在前{j}号在后"),
                (f"result {i} followed by result {j}", f"{zh}先是第{i}件后是第{j}件"),
                (f"position {i} then {j}", f"先{i}再{j}"),
            )
        )
        state = rng.choice(("list", "focus", "pair", "photo"))
        goal = rng.choice(("compare", "compare", "price", "rating", "unsure"))
        yield from bilingual(state, instruction(rng, goal, name), "current", goal, "mentioned", active=key)
        scope = rng.choice(("former", "latter", "winner", "other", "focus", "mentioned"))
        phrase = rng.choice(ONE[scope])
        mode = "pair" if scope in {"former", "latter", "winner", "other"} else "focus"
        prior = rng.choice(("price", "rating")) if scope in {"winner", "other"} else ""
        for text in (
            fill(
                rng.choice(
                    (
                        ("Open {x} for me please", "给我点开{x}的详细介绍"),
                        ("Could we look a bit closer at {x}?", "让我细看一下{x}吧"),
                        (
                            "I've been thinking about {x}. Can you give me the details?",
                            "还是想看看{x}具体的材质和参数",
                        ),
                        ("What material did they use on {x}?", "能说说{x}的面料吗"),
                        ("I want the price and specs of {x}", "想展开{x}看下价格还有详情"),
                    )
                ),
                x=phrase,
            ),
            instruction(rng, "details", phrase),
        ):
            yield from bilingual(mode, text, "current", "details", scope, active=key, criterion=prior)
    for i in range(180):
        key, en, zh, *_ = rng.choice(items)
        group = rng.choice(
            (
                ("what you put in that table", "在刚才做对照的那一组里"),
                ("the two we compared more recently", "我最后一起看过的两个"),
                ("the last pair we considered", "最末一轮比较的那两件"),
                ("the ones from our last comparison", "刚才那对商品"),
                ("the two in the latest table", "更新后并排列出来的那两个"),
            )
        )
        goal = rng.choice(("price", "rating", "unsure"))
        yield from bilingual("pair", instruction(rng, goal, group), "current", goal, "pair", active=key)


def additional_batches():
    for recipe in (programs, pointers, references):
        seen = {}
        for row in recipe(Random(12097), catalog()):
            key = (row.state, row.message, row.criterion, row.active, row.previous_color, row.waiting)
            if seen.setdefault(key, row) != row:
                raise ValueError(f"Conflicting annotations: {key}")
        yield "context/" + recipe.__name__ + "-v2", list(seen.values())
