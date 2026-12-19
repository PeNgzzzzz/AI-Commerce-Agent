"""Bilingual supervision for the local policy. No dialogue fixture or test labels are inputs."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from random import Random


@dataclass(frozen=True)
class Sample:
    state: str
    message: str
    route: str
    goal: str
    scope: str = ""
    article: str = ""
    bound: str = ""
    treatment: str = "literal"
    recovery: str = ""


def catalog():
    with Path(__file__).with_name("policy_catalog.tsv").open(encoding="utf-8") as stream:
        return list(csv.reader(stream, delimiter="\t"))


# States are facts observed before the shopper speaks.
BROWSING = ("list", "pair", "focus", "photo")
GROUPS = {
    "mentioned": (
        ("#1 and #2", "一号和二号"),
        ("the second and the third", "第二个和第三个"),
        ("items 3 and 1", "第3和第1款"),
        ("#2 versus #1", "第二件跟第一件"),
        ("the first and last", "第一个和最后一个"),
        ("the third and the second", "第三款与第二款"),
        ("the first and third", "第一和第三"),
        ("#3, #2 and #1", "第三、第二和第一件"),
    ),
    "first_two": (
        ("the first two", "前两件"),
        ("the top two matches", "最前面的两款"),
        ("the opening two options", "排头的两个"),
        ("the first couple", "开头那俩"),
    ),
    "last_two": (
        ("the bottom two", "排最后的两个"),
        ("the last pair of results", "后面两件"),
        ("the final two", "末尾那两件"),
        ("the last two", "最后两个"),
    ),
    "outer": (
        ("the two at the ends", "一头一尾"),
        ("the two outer ones", "左右两边的"),
        ("the one at each end", "首尾两款"),
        ("the bookends", "最左和最右两个"),
    ),
    "page": (
        ("every item shown", "这几个都算"),
        ("all three options", "这三个里"),
        ("that entire page", "这一整页"),
        ("everything on screen", "所有结果里"),
        ("the full list", "全部候选"),
        ("all of them", "这批全都要考虑"),
    ),
    "pair": (
        ("those two", "这两款"),
        ("the two we just compared", "刚才比较的两个"),
        ("our pair", "刚才那一对"),
        ("the same pair", "这俩之中"),
    ),
}
SINGLES = {
    "mentioned": (
        ("#1", "第一款"),
        ("option 2", "第二个"),
        ("the 3rd", "第三件"),
        ("item number five", "第五款"),
        ("#8", "第八个"),
        ("the second", "第二条"),
        ("the first one", "第一件"),
        ("product 3", "第3款"),
        ("the third one", "第三双"),
    ),
    "middle": (
        ("the center item", "中间的"),
        ("the middle one", "居中那件"),
        ("the one in between", "正中间那个"),
        ("the option in the middle", "夹在中间那款"),
    ),
    "first": (
        ("the one on the far left", "最左面的"),
        ("the leading result", "排最前面那件"),
        ("the top match", "开头的"),
        ("the very first", "最前头那个"),
    ),
    "last": (
        ("the last option", "最后那款"),
        ("the final match", "排末尾的"),
        ("the far right one", "最右边那个"),
        ("the bottom one", "排在最下面这件"),
    ),
    "former": (
        ("the former", "前者"),
        ("the one we compared first", "刚比较的前一款"),
        ("the first of that pair", "刚才我先说的那个"),
    ),
    "latter": (
        ("the latter", "后者"),
        ("the one we compared second", "刚比较的后一款"),
        ("the second of the pair", "之前我后说的那个"),
    ),
    "focus": (
        ("it", "它"),
        ("that particular one", "就那款"),
        ("the one we just opened", "刚看的那个"),
        ("that same item", "刚刚介绍的这件"),
    ),
}

PAIR_TASKS = {
    "price": (
        ("Of {}, pick the cheapest", "{}挑最便宜的"),
        ("Choose the more affordable one from {}", "{}里面哪个更实惠就选哪个"),
        ("{}: I'd take the one that costs less", "{}我想要价格比较低的"),
        ("Which of {} would do the least damage to my wallet?", "{}哪个更省钱？"),
        ("I care about cost over ratings. Decide between {}", "{}只看价钱不看评分，替我选"),
        ("Save me as much money as possible out of {}", "{}怎么花得少就怎么选"),
        ("Compare {} and tell me which is cheaper", "比较{}，直接推荐更便宜的"),
        ("{} — go with the smallest price tag", "{}选标价最低的"),
        ("I need to spend less. Pick one of {}", "{}预算紧帮我挑个省的"),
    ),
    "rating": (
        ("Which of {} has the best ratings?", "{}里顾客评价最好的是哪件"),
        ("Pick a winner from {} based on stars", "{}给我选星级最高的"),
        ("I'm happy to pay more for better reviews. Choose from {}", "{}贵点没事，口碑好的优先"),
        ("Choose the highest rated out of {}", "{}选评分最高的"),
        ("Among {} go by customer satisfaction", "{}按买家反馈帮我挑一个"),
        ("{}: pick the one people like the most", "{}大家最认可哪个就推荐它"),
        ("{}: ratings first, cost second", "{}评分第一，价钱第二，选一件"),
        ("Compare {} and choose based on the better score", "对比{}并挑打分更高的"),
        ("Select whichever of {} got more stars", "{}谁得分更高我就要谁"),
    ),
    "unsure": (
        ("Help me decide between {}", "{}纠结中，给个建议"),
        ("Which of {} do you recommend?", "{}你推荐买哪一个"),
        ("Make the choice for me out of {}", "{}替我拿个主意"),
        ("{} — what would you buy?", "{}你会怎么选"),
        ("Pick one of {}", "{}选哪个"),
        ("Choose a winner between {}", "{}帮我定一个吧"),
        ("{}: I value both reviews and cost equally", "{}价格和评分都很重要，到底挑哪个"),
    ),
    "compare": (
        ("Compare {}", "比较一下{}"),
        ("How do {} differ?", "{}有什么不一样"),
        ("Could you put {} side by side?", "把{}放到一块儿看看"),
        ("Show me a comparison of {}", "{}对照下"),
        ("Line up {} for me", "{}并排展示"),
        ("Can I see the differences between {}?", "想知道{}差别在哪儿"),
        ("Contrast the specs of {}", "{}的参数对比一下吧"),
    ),
}
ITEM_TASKS = {
    "details": (
        ("How much does {} cost?", "{}卖多少钱"),
        ("Tell me about {}", "我想看{}的详细信息"),
        ("What does {} have for fabric?", "{}是啥面料的"),
        ("What's the price of {}?", "{}的标价呢"),
        ("Is {} available?", "{}还有库存吗"),
        ("Open {}", "展开{}看看"),
        ("What rating did {} get?", "{}有几颗星"),
        ("What would {} set me back?", "{}要花多少钱啊"),
        ("I want the details for {}", "说说{}的情况"),
        ("What is {} made from?", "{}什么材质"),
    ),
    "similar": (
        ("Find something like {}", "找跟{}像的"),
        ("Use {} as a visual reference", "拿{}当参考去找"),
        ("Anything resembling {}?", "有没有和{}款式相近的"),
        ("Show alternatives similar to {}", "按{}给我找同款"),
        ("Same style as {}, more choices", "照着{}的风格再找几个"),
        ("I want others that look like {}", "跟{}长得差不多的还有吗"),
    ),
    "cheaper": (
        ("Find something cheaper than {}", "找个比{}便宜的"),
        ("Can you beat the price of {}?", "比{}价格低的还有吗"),
        ("Show me alternatives below the price of {}", "再找几款，得比{}价格低"),
        ("{} is too expensive, find a less costly option", "{}太贵了，换个实惠的"),
        ("Other suggestions that cost less than {}", "照着{}往下压一点价钱再推荐"),
        ("I need a lower price than {}", "想换一款比{}花钱更少的"),
    ),
}

FOLLOW_UPS = {
    "price": (
        ("Cheapest available please", "便宜的优先"),
        ("Price wins", "看价格决定"),
        ("The cheaper one", "要更划算的"),
        ("Lowest cost", "价低的那个"),
        ("Don't worry about stars, my budget is tight", "别管评分了，钱不多"),
        ("Cost before feedback", "价格比评价要紧"),
        ("Pick the best bargain", "越省越好"),
        ("Select the least expensive", "选低价的"),
        ("Minimize what I pay", "我只想少花钱"),
        ("I can't afford much", "手头紧"),
        ("I'd prefer to save some cash", "这回我想省点钱"),
    ),
    "rating": (
        ("Ratings decide", "评分说了算"),
        ("I want the most stars", "星星最多的"),
        ("Go with better feedback", "口碑好的那一个"),
        ("Highest-rated", "挑高分的"),
        ("Reviews matter more to me than price", "评价比价钱重要"),
        ("I will pay extra if customers liked it more", "顾客打分好贵点也行"),
        ("Customer reviews first", "用户评论优先"),
        ("The better score", "选获好评多的"),
    ),
    "unsure": (
        ("Which would you suggest I get?", "你觉得买哪个"),
        ("Help me choose one", "拿不准，帮我挑"),
        ("What is your top pick?", "哪个更适合我呀"),
        ("Choose for me", "你来决定吧"),
        ("I want both low cost and high ratings", "便宜和高分我都要"),
        ("Lowest price or most stars, I can't tell", "最低价还是最高分？纠结"),
        ("Choose the top rated or the least expensive option", "最高评分或者最便宜的都可以"),
        ("The most affordable and the best reviewed one, please", "想要评价最好同时花费最低的"),
        ("Cost and ratings matter to me in equal measure", "价钱和评分在我这里一样关键"),
        ("Ignore price", "不要只看价格"),
        ("Reviews don't matter", "我不考虑评价"),
    ),
    "more": (
        ("Next page", "翻页吧"),
        ("Let's see some more options", "再多给几款"),
        ("Could you show a different batch?", "能换一批给我看看吗"),
        ("Any others?", "还有其他的吗"),
        ("Keep going", "接着往下翻"),
        ("Move on to the next results", "下一页的结果呢"),
        ("Please show more matches", "继续找，别重复"),
        ("What else do you have?", "除此以外呢"),
        ("Can I scroll down a page?", "往下还有什么"),
        ("More of the same", "再来些类似的选择"),
        ("Let's skip past these, show some fresh ones", "这几个先跳过，我想再看几种别的"),
        ("Anything you haven't shown me yet?", "还有没出现过的新款式不"),
        ("Other options, with the same filters as before", "按原条件往下接着给几件"),
        ("Can we turn the page?", "下一批可以给我看看吗"),
    ),
    "compare": (
        ("Compare them", "对比一下这几款"),
        ("What are the differences?", "有什么区别呢"),
        ("Show the comparison", "看看对比"),
        ("How do they stack up?", "放一起比一下吧"),
    ),
}
CHANGES = (
    ("Only in stock", "现在只看现货"),
    ("Make those black instead", "换成黑色的"),
    ("Let's raise my budget to $86", "把预算加到86美元"),
    ("Keep everything except the color", "唯独颜色不限"),
    ("Actually no more green", "不要绿色了"),
    ("Same thing in blue, if possible", "这些有蓝色的吗"),
    ("No price limit anymore", "价格不设限"),
    ("What about other brands?", "其他牌子也行"),
    ("Change just the brand to Puma", "品牌改成彪马"),
    ("Can you narrow it down to $77 max?", "压到77美元以内吧"),
    ("Only show me ones available right now", "有货的才考虑"),
    ("Cheaper than $72", "要低于72美元的"),
    ("Any shade will work", "对颜色没有要求了"),
    ("I meant red, keep the rest", "我是说红色，其他照旧"),
    ("Forget the brand but stay under $93", "牌子不限，保持93美元以下"),
    ("Keep the previous budget and remove the color constraint", "原来预算不变，颜色随便"),
    ("I could pay up to $115 this time", "这次最多可以出115美元"),
)
LIMITS = {
    "le": (
        ("under or equal to @", "不高于@"),
        ("for @ or less", "@以内"),
        ("capped at @", "上限@"),
        ("@ is all I can afford", "总共就@这么多"),
        ("no more than @", "不能超过@"),
        ("don't go past @", "最多出@"),
        ("avoid prices above @", "超过@的别给我"),
        ("@ is my maximum", "@到顶了"),
        ("@ or cheaper", "@封顶"),
        ("up to @", "@以下"),
        ("I won't spend a cent over @", "一分钱也不能多过@"),
    ),
    "lt": (
        ("below @", "低于@"),
        ("strictly less than @", "必须不到@"),
        ("under @", "比@便宜"),
        ("leave out prices of @ and higher", "@及以上不要"),
        ("@ is already too expensive", "到了@就贵了"),
        ("@ and above is out", "卖@或更贵的都不要"),
        ("cheaper than @", "@也不行，得更低"),
    ),
    "ge": (
        ("at least @", "至少@"),
        ("minimum @", "最低@"),
        ("from @ upwards", "@起步"),
        ("nothing less than @", "不低于@"),
        ("skip prices under @", "低于@的不要"),
        ("@ and above", "@及以上"),
        ("don't show items below @", "不到@就别给我看了"),
    ),
    "gt": (
        ("more than @", "超过@"),
        ("over @", "得高于@"),
        ("strictly above @", "大于@"),
        ("exclude @ or cheaper", "@及以下免了"),
        ("above @, not counting @", "要比@贵，@不算"),
    ),
}


def _curriculum(seed, expanded):
    rng = Random(seed)
    articles = catalog()
    pairs = [(row[1], row[2]) for row in articles]

    def both(
        state, text, route, goal="list", scope="", article="", bound="", treatment="literal", recovery=""
    ):
        for msg in text:
            yield Sample(state, msg, route, goal, scope, article, bound, treatment, recovery)

    for actions, groups in ((PAIR_TASKS, GROUPS), (ITEM_TASKS, SINGLES)):
        for goal, frames in actions.items():
            for scope, names in groups.items():
                for i, frame in enumerate(frames):
                    state = {"former": "pair", "latter": "pair", "pair": "pair", "focus": "focus"}.get(
                        scope, rng.choice(BROWSING)
                    )
                    name = names[i % len(names)]
                    text = tuple(s.format(t) for s, t in zip(frame, name, strict=True))
                    yield from both(state, text, "current", goal, scope)
                    if scope in {"former", "latter", "focus", "pair"} or goal in {"cheaper", "similar"}:
                        continue
                    product = rng.choice(pairs)
                    if i % 2:
                        query = (
                            f"Find {product[0]}, then {text[0].lower()}",
                            f"找些{product[1]}，然后{text[1]}",
                        )
                    else:
                        query = (
                            f"I need black {product[0]} in stock. {text[0]}",
                            f"我想要有货的黑色{product[1]}。{text[1]}",
                        )
                    yield from both(rng.choice(("start", "start", "list")), query, "new", goal, scope)
    for goal, phrases in FOLLOW_UPS.items():
        for words in phrases:
            states = ("list", "pair", "priority") if goal in {"price", "rating", "unsure"} else BROWSING
            for state in states:
                yield from both(state, words, "current", goal, "previous" if goal != "more" else "")
    for change in CHANGES:
        for state in ("list", "focus", "photo", "empty"):
            yield from both(state, change, "edit")
    for i, (key, en, zh, *descriptions) in enumerate(articles):
        yield from both("start", (en, zh), "new", article=key)
        yield from both("start", (f"Show me {en}", f"有没有{zh}"), "new", article=key)
        yield from both("list", (f"New search for {en}", f"重新搜一下{zh}"), "new", article=key)
        yield from both("product", (f"Blue {en}", f"蓝色{zh}"), "edit", article=key)
        if i % 2 == 0:
            yield from both(
                "photo",
                (f"Find {en} in this style using my photo", f"按前面的照片找{zh}"),
                "edit",
                article=key,
            )
        for j in range(0, len(descriptions), 2):
            yield from both("start", descriptions[j : j + 2], "new", article=key, treatment="description")
    for bound, frames in LIMITS.items():
        for en, zh in frames:
            for state in ("start", "list", "photo", "empty"):
                amount = str(rng.randint(32, 161))
                price = (en.replace("@", "$" + amount), zh.replace("@", amount + "美元"))
                if state == "start":
                    prod = rng.choice(pairs)
                    yield from both(
                        state,
                        (f"{prod[0]} in stock, {price[0]}", f"想看{prod[1]}，{price[1]}，只要有货的"),
                        "new",
                        bound=bound,
                    )
                else:
                    yield from both(state, price, "edit", bound=bound)
    for state in ("list", "pair", "start"):
        for text in [
            ("Hello there", "你好呀"),
            ("How do I use this?", "这里能做什么呀"),
            ("Thanks for your help", "谢谢你啦"),
            ("Hi!", "嗨"),
            ("Help", "帮忙"),
        ]:
            yield from both(state, text, "current", "help")
    for words in (
        ("I'm shopping", "我想买点东西"),
        ("Something blue in stock", "蓝色的，有现货"),
        ("I can spend $120", "我有120美元的预算"),
        ("Any red ones?", "要红色的"),
        ("Under $90 please", "要不到90美元的"),
        ("Looking for a gift", "买点礼物"),
        ("Please find something", "给我推荐一下"),
        ("Only black, no other colors", "只要黑色的"),
    ):
        yield from both("start", words, "current", "product")
    for name in GROUPS["mentioned"]:
        yield from both("repair", name, "current", "repeat", "mentioned")
        yield from both(
            "repair",
            ("Sorry, I meant " + name[0], "刚才说错了，是" + name[1]),
            "current",
            "repeat",
            "mentioned",
        )

    for key, en, zh, *_ in articles:
        introductory = [
            (f"May I browse a few {en}, please?", f"给我看看几种{zh}行吗"),
            (f"Do you have any {en} available right now?", f"帮我看下还有哪些{zh}有货"),
            (f"Show different {en} for me to consider.", f"先来一页{zh}吧"),
            (f"I'd love to get some blue {en}.", f"有蓝色的{zh}可以推荐吗"),
        ]
        for message in rng.sample(introductory, 2):
            yield from both("start", message, "new")
        yield from both("product", (f"Actually I need {en}", f"我说的是{zh}呀"), "edit")
        yield from both("list", (f"Now look for {en} with the same budget", f"保留预算，换成搜{zh}"), "new")
        yield from both(
            "photo",
            (f"From the photo, {en} in black please", f"用我刚才的图搜黑色{zh}"),
            "edit",
        )
    for bound, frames in LIMITS.items():
        for en, zh in frames:
            amount = str(rng.randint(25, 130))
            a = en.replace("@", "$" + amount)
            b = zh.replace("@", amount + "美元")
            yield from both(
                "start",
                (f"Can I browse what you have {a}?", f"我的要求是{b}，先看看吧"),
                "current",
                "product",
                bound=bound,
            )
            for _ in range(2):
                name = rng.choice(pairs)
                yield from both(
                    "start",
                    (f"Looking for {name[0]}, {a}, in black.", f"黑色{name[1]}，价钱{b}"),
                    "new",
                    bound=bound,
                )
    for noun in rng.sample(pairs, 16):
        for prefix in ("white", "blue", "grey"):
            yield from both(
                "list",
                (f"Now {prefix} instead, same {noun[0]}", f"{noun[1]}还是一样的要求，换{prefix}"),
                "edit",
            )
    for scope, contexts in (
        (
            "page",
            (
                (
                    "include everyone, even the one outside our comparison",
                    "把没比较到的也放回来，三个一起看",
                ),
                ("reconsider the entire selection", "不局限之前的范围，把全部的都算进来"),
                ("give every item on this page a chance", "这一页的都放进候选里"),
            ),
        ),
        (
            "pair",
            (("restrict it to the original two", "还是之前那两个里面"), ("just these two", "仅限刚才那俩")),
        ),
    ):
        for en, zh in contexts:
            for goal in ("price", "rating", "unsure"):
                for action in rng.sample(FOLLOW_UPS[goal], 3):
                    yield from both(
                        "pair", (en + ". " + action[0], zh + "，" + action[1]), "current", goal, scope
                    )

    # Resolutions of incomplete tool arguments. Only the pending field is given to Qwen.
    for goal in ("details", "similar", "cheaper", "compare"):
        names = GROUPS["mentioned"] if goal == "compare" else SINGLES["mentioned"]
        for i, (en, zh) in enumerate(names):
            for forms in [(en, zh), (f"Sorry, {en} please", f"指的是{zh}"), (f"I mean {en}.", f"就{zh}吧")]:
                yield from both("need_" + goal, forms, "current", goal, "mentioned")
            if goal != "compare":
                yield from both("need_" + goal, (f"#{i + 1}", f"第{i + 1}个"), "current", goal, "mentioned")
    for state in ("start", "photo", "list", "focus"):
        for words in [
            ("Please use my upload as the reference again", "回到刚才上传的图来搜"),
            ("Can you go back to the picture I sent you?", "按我发给你的那张图片重新来一次"),
            ("I need similar results to my original image", "我想要跟上传的原图类似的商品"),
            ("Look for something like the photo I sent, under $94", "就找跟我的照片长得像的，94美元以下"),
            (
                "Use the original photo, not any of these suggestions",
                "我指的是我上传过的图片，不是这些选项",
            ),
            ("From my picture, but black and in stock", "我发过来的照片，黑色有货的"),
        ]:
            yield from both(state, words, "current", "photo")

    # Search + operation, compare relative positions and inspect results after an edit.
    for scope, names in [
        (
            "outer",
            (
                ("the first and the last", "最前面与最后面的"),
                ("the opening and closing results", "开头和末尾两个"),
                ("the far left and the far right", "左右各一件"),
            ),
        ),
        (
            "mentioned",
            (
                ("#3 and #2", "三号和二号"),
                ("the first and the second", "第一项和第二项"),
                ("the third and first ones", "第三跟第一"),
            ),
        ),
        ("first_two", (("the first two results", "头两件"), ("the top pair", "最前两个"))),
        ("last_two", (("the last two matches", "最后俩"), ("the two at the bottom", "末两双"))),
        ("page", (("all of the results", "一整页"), ("all three, no exclusions", "三个都得看"))),
    ]:
        for goal, actions in PAIR_TASKS.items():
            for (en, zh), (u, v) in zip(names, rng.sample(actions, len(names)), strict=True):
                cmd = (u.format(en), v.format(zh))
                yield from both("pair", cmd, "current", goal, scope)
                prod = rng.choice(pairs)
                yield from both(
                    "start",
                    (f"Show me some {prod[0]} and {cmd[0]}.", f"先搜{prod[1]}再{cmd[1]}"),
                    "new",
                    goal,
                    scope,
                )
                yield from both(
                    "list",
                    (f"Narrow these down to blue. {cmd[0]}", f"条件改为蓝色后{cmd[1]}"),
                    "edit",
                    goal,
                    scope,
                )
    for scope, names in [
        (
            "first",
            (
                ("the result at the very beginning", "打头那一件"),
                ("the top one", "第一行那个"),
                ("the top result", "排在最前的"),
                ("the leading option", "开头那款"),
            ),
        ),
        (
            "last",
            (
                ("the one right at the end", "最末的那个"),
                ("the result at the bottom", "最后那行"),
                ("the one that comes last", "结尾这件"),
                ("the last listing", "排最后的"),
            ),
        ),
        (
            "former",
            (
                ("the first one I mentioned from the two we checked", "刚比较的两个中先说的那个"),
                ("the earlier of that pair", "上次那两件里我先提到的"),
                ("whichever I mentioned first", "我先说的那个"),
            ),
        ),
        (
            "latter",
            (
                ("the one I named second in that comparison", "我们比较的两个里后说的那件"),
                ("the later of the pair", "前面两件里后提到的"),
                ("the one I mentioned last", "我后说的那个"),
            ),
        ),
    ]:
        for goal, actions in ITEM_TASKS.items():
            for (en, zh), (u, v) in zip(names, rng.sample(actions, len(names)), strict=True):
                cmd = (u.format(en), v.format(zh))
                yield from both("pair", cmd, "current", goal, scope)
                if scope in ("first", "last"):
                    yield from both("list", cmd, "current", goal, scope)
    for name in rng.sample(pairs, 18):
        scope = rng.choice(["middle", "last", "first", "mentioned"])
        en, zh = rng.choice(SINGLES[scope])
        yield from both(
            "start",
            (
                f"Search for {name[0]} and show me the details of {en}",
                f"给我几款{name[1]}，详细介绍一下{zh}",
            ),
            "new",
            "details",
            scope,
        )
        scope = rng.choice(["last_two", "first_two", "mentioned", "outer"])
        en, zh = rng.choice(GROUPS[scope])
        yield from both(
            "list", (f"Compare {en} of these {name[0]}", f"比较{zh}{name[1]}"), "current", "compare", scope
        )
        yield from both(
            "list",
            (f"New search, {name[0]}. Compare {en}", f"重新找{name[1]}，再对比{zh}"),
            "new",
            "compare",
            scope,
        )

    colors = [
        ("red", "红色"),
        ("white", "白色"),
        ("green", "绿色"),
        ("blue", "蓝色"),
        ("pink", "粉色"),
        ("brown", "棕色"),
        ("grey", "灰色"),
        ("black", "黑色"),
    ]
    brands = [
        ("Nike", "耐克"),
        ("Puma", "彪马"),
        ("Adidas", "阿迪达斯"),
        ("Reebok", "锐步"),
        ("Fastrack", "Fastrack"),
    ]
    for i, (en, zh) in enumerate(rng.sample(pairs, 48)):
        a, b = rng.sample(brands if i % 3 == 0 else colors, 2)
        cap = rng.randint(45, 102)
        base = (f"{a[0]} {en} under ${cap}", f"低于{cap}美元的{a[1]}{zh}")
        for x, y in rng.sample(
            [
                (f"I want {base[0]}. Failing that, try {b[0]}", f"先找{base[1]}，如果没货，再看{b[1]}"),
                (
                    f"Start with {base[0]}. Only if none turn up, I'm open to {b[0]}",
                    f"优先{base[1]}，找不到合适的才要{b[1]}的",
                ),
                (f"{base[0]}, with {b[0]} as a last resort", f"{base[1]}为主，实在没有就换{b[1]}"),
                (
                    f"My preference is {base[0]}. {b[0]} can be the fallback if {a[0]} isn't available",
                    f"给我找{base[1]}，{a[1]}没得选了，{b[1]}也行",
                ),
                (
                    f"First try {base[0]}. If that doesn't work, {b[0]} is fine",
                    f"想要{base[1]}，不行的话再考虑{b[1]}的",
                ),
                (f"{base[0]}, otherwise {b[0]}", f"{base[1]}，没有的话就{b[1]}"),
            ],
            2,
        ):
            yield from both("start", (x, y), "new", treatment="backup")
        yield from both(
            "start", (f"Either {a[0]} or {b[0]} {en}, any will do", f"{a[1]}或{b[1]}的{zh}都行"), "new"
        )
        yield from both("start", (f"Find {a[0]} {en} without {b[0]}", f"找{a[1]}的{zh}，不要{b[1]}"), "new")
        if i % 3 == 0:
            continue
        yield from both(
            "list",
            (f"I'm done with {a[0]}. Make those {b[0]} now", f"{a[1]}先放一边，改成{b[1]}就好"),
            "edit",
            treatment="change_color",
        )
        yield from both(
            "list",
            (f"Change {a[0]} to {b[0]} and leave all else alone", f"原先的{a[1]}换成{b[1]}，其他都别动"),
            "edit",
            treatment="change_color",
        )
        yield from both(
            "start",
            (
                f"In stock {en} under ${cap}. {a[0]} is a no-go.",
                f"要有货的{zh}，低于{cap}美元，{a[1]}就算了",
            ),
            "new",
            treatment="exclude_color",
        )
        yield from both(
            "start",
            (f"Find {en} that aren't {a[0]}", f"给我搜{zh}，{a[1]}的我不要"),
            "new",
            treatment="exclude_color",
        )
        yield from both("list", (f"No {a[0]} ones", f"不要{a[1]}款"), "edit", treatment="exclude_color")
        yield from both(
            "list",
            (f"Switch to {en}, but keep only the price cap", f"换个商品，想看{zh}，只保留预算"),
            "new",
            treatment="carry_budget",
        )
        yield from both(
            "list",
            (
                f"Now I want {en} with the same spending allowance. Forget the other filters",
                f"现在买{zh}，多少钱还是照旧，别的条件不用了",
            ),
            "new",
            treatment="carry_budget",
        )
        yield from both(
            "list",
            (f"Look for {en} now. Keep my other requirements.", f"改看{zh}，其他要求不变"),
            "new",
            treatment="carry_filters",
        )
    for msg in [
        ("Forget the color, as long as they're available", "颜色不作要求，有货就行"),
        ("Any shade is fine now, stick to my price range", "什么色都可以，价格别变"),
        ("I no longer care about their color", "什么颜色都无所谓"),
        ("Remove the color restriction only", "只取消颜色这一条限制"),
        ("I don't mind the color at all", "现在我对颜色没有偏好了"),
        ("Keep the rest, it doesn't have to be black", "不一定非得黑的，其他要求不变"),
        ("Blue isn't necessary. Any color would work.", "不要求一定是蓝色，其他颜色也都行"),
        ("They can be any colour, if they're still in stock", "只要现货，颜色随意"),
    ]:
        for state in ("list", "photo", "focus", "empty"):
            yield from both(state, msg, "edit", treatment="all_colors")
    for bound, frames in LIMITS.items():
        for en, zh in frames:
            amount = str(rng.randint(29, 129))
            x, y = en.replace("@", "$" + amount), zh.replace("@", amount + "美元")
            yield from both("list", (f"What have you got {x}?", f"那{y}能选什么呢"), "edit", bound=bound)
            yield from both(
                "permission", (f"Actually, {x} please", f"改一下，要求{y}就好"), "edit", bound=bound
            )
    for a in (10, 24, 29, 84, 125):
        for words in [
            (f"Is ${a} enough?", f"{a}美元够不够"),
            (f"${a}", f"{a}美金"),
            (f"around ${a}", f"约{a}美元"),
            (f"For ${a}, roughly", f"大概{a}美元左右"),
        ]:
            yield from both("start", words, "current", "product", bound="none")
    for nxt, phrases in {
        "decline": [
            ("Don't change the limit", "预算不能改"),
            ("My budget is fixed", "上限说死了"),
            ("I won't pay a penny more", "价格不能再加了"),
            ("That's a hard ceiling for me", "预算卡死，一分也不能涨"),
            ("No, keep it", "算了，还是原来的要求"),
            ("Leave everything the way it was", "就按之前的来"),
        ],
        "confirm": [
            ("I don't know yet", "还不确定呢"),
            ("What happens if you relax it?", "去掉这个限制可以吗"),
            ("Maybe", "我先想想吧"),
            ("Why can't you find anything?", "怎么会没有呢"),
            ("Let me think about that", "先等等"),
        ],
    }.items():
        for words in phrases:
            yield from both("permission", words, "current", nxt)

    # Mix state and wording independently of the catalog class. The same expression can
    # be an edit, a new topic or a request for a missing type depending on the session.
    for i, (key, en, zh, *desc) in enumerate(articles):
        a, b = rng.sample(colors, 2)
        cap = rng.randint(25, 142)
        d1, d2 = rng.choice((desc[:2], desc[2:]))
        question = rng.choice(
            [
                (f"I'm looking for {d1}. Can you help?", f"我想找{d2}，有推荐吗"),
                (f"Do you sell anything like this: {d1}?", f"有没有这种东西，{d2}"),
                (f"I need {d1} for a friend", f"给朋友找个东西，{d2}"),
                (f"Is there something I can use? I want {d1}.", f"我不知道叫什么，就是{d2}的那种"),
            ]
        )
        yield from both("start", question, "new", article=key, treatment="description")
        yield from both("start", (f"Can I see some {en}?", f"有{zh}吗"), "new")
        yield from both(
            "photo",
            rng.choice(
                [
                    (
                        f"Using the uploaded picture, get {a[0]} {en}, price ceiling ${cap}",
                        f"照上传的照片搜{a[1]}{zh}，上限{cap}美元",
                    ),
                    (
                        f"Find me {en} in this style but no more than ${cap}",
                        f"还是这张图里的款式，找{zh}，不超过{cap}美元",
                    ),
                    (
                        f"Keep my photo for inspiration. Look for {a[0]} {en} in stock",
                        f"按之前那张图的样子搜现货{a[1]}的{zh}吧",
                    ),
                    (
                        f"I'd like some {en} that look like the image, nothing above ${cap}",
                        f"和刚才图片里相像的{zh}，{cap}美元封顶",
                    ),
                ]
            ),
            "edit",
        )
        yield from both(
            "list",
            rng.choice(
                [
                    (f"Switch to {en}. Same budget, any color.", f"改成搜{zh}，颜色随便，预算跟原来一样"),
                    (f"Keep the spending limit, but this time show {en}", f"钱不变，想改看{zh}"),
                    (f"Try {en} at the previous price ceiling", f"看看{zh}吧，价钱的上限不变，其他不限"),
                ]
            ),
            "new",
            treatment="carry_budget",
        )
        u, v = rng.sample(brands if i % 2 else colors, 2)
        yield from both(
            "start",
            rng.choice(
                [
                    (
                        f"Please show {u[0]} {en} in stock, max ${cap}. If empty try {v[0]}",
                        f"找现货{u[1]}的{zh}，最高{cap}美元，没有再试{v[1]}",
                    ),
                    (
                        f"Any {u[0]} {en}, in stock below ${cap}? Otherwise go for {v[0]}",
                        f"有货的{u[1]}{zh}，预算低于{cap}美元，没找到再换{v[1]}",
                    ),
                    (
                        f"I need {en} in stock up to ${cap}. First {u[0]}, then only if necessary {v[0]}",
                        f"想看有现货的{zh}，预算{cap}美元，第一选择{u[1]}，备选{v[1]}",
                    ),
                    (
                        f"Only in stock and less than ${cap} for {en}. Try {u[0]} but if none are available, go with {v[0]}",
                        f"{zh}，低于{cap}美元，有货的，首选{u[1]}，不得已才选{v[1]}",
                    ),
                ]
            ),
            "new",
            treatment="backup",
        )
        yield from both(
            "start",
            rng.choice(
                [
                    (
                        f"I want {en} in stock, except {a[0]}, max ${cap}",
                        f"搜现货{zh}，{a[1]}排除，上限{cap}美元",
                    ),
                    (
                        f"I need {en} below ${cap}. {a[0]} is out of the question",
                        f"低于{cap}美元的{zh}，{a[1]}的不要",
                    ),
                    (
                        f"Anything but {a[0]}. {en} in stock up to ${cap}",
                        f"{a[1]}不要，想买现货的{zh}，最高{cap}美元",
                    ),
                ]
            ),
            "new",
            treatment="exclude_color",
        )
        yield from both(
            "start",
            (f"{a[0]} {en}, in stock, ${cap} maximum please", f"{a[1]}的{zh}，需要现货，最多{cap}美元"),
            "new",
            bound="le",
        )
        if i < 25:
            yield from both(
                "list",
                (f"First {u[0]}. If nothing, {v[0]}.", f"先{u[1]}，不行再试{v[1]}"),
                "edit",
                treatment="backup",
            )
        if i % 4 == 0:
            yield from both(
                "start",
                (f"My only conditions are in stock and up to ${cap}", f"我想看现货，最多可以付{cap}美元"),
                "current",
                "product",
                bound="le",
            )
            yield from both("product", (f"I'm after {en}, actually", f"我要的是{zh}"), "edit", article=key)
            for state in ("permission", "list"):
                yield from both(
                    state,
                    (
                        f"Let's keep the other restrictions but make the cap ${cap}",
                        f"保留其他要求不变，价钱这次最多{cap}美元",
                    ),
                    "edit",
                    bound="le",
                )
    for u, v in colors:
        for en, zh in [
            (f"Can we see them in {u}?", f"改看{v}的呢"),
            (f"Try {u}, don't change anything else", f"试试{v}，其他都保留"),
        ]:
            for state in ("list", "photo", "permission"):
                yield from both(state, (en, zh), "edit")
    for words in [
        ("Would it allow higher prices?", "这样贵的也会出来吗"),
        ("Could you explain what I have to give up?", "要拿掉什么限制呀"),
        ("Does that mean you'll ignore my budget?", "那样是不是就忽略我的预算了"),
        ("What is the next option?", "还有其他方法不"),
        ("If you lift it, how much more is it?", "万一同意了，多花多少钱呢"),
    ]:
        yield from both("permission", words, "current", "confirm")
    for words in [
        ("Sure, lift the limit", "好的，把上限去掉"),
        ("That's good. Remove the price constraint", "行，把预算取消就行"),
        ("Please drop the price ceiling and keep the rest", "好，只放宽价格其他不动"),
    ]:
        yield from both("permission", words, "edit")
    # Relative scopes in contrasting pairs; vary direction without varying intent.
    for state in ("photo", "list", "pair"):
        for first, last in [
            (
                ("the one at the beginning of the row", "排在开始的"),
                ("the one at the end of the row", "排在末尾的"),
            ),
            (
                ("the selection at the start of this list", "列表最前面那个"),
                ("the selection at the end of this list", "列表最末尾那个"),
            ),
            (
                ("the very first item shown", "最前面展示的款式"),
                ("the very last item shown", "最后面展示的款式"),
            ),
            (("the item right up top", "最上头那款"), ("the item right down the bottom", "最下头那款")),
        ]:
            for goal in ("details", "similar", "cheaper"):
                action = rng.choice(ITEM_TASKS[goal])
                for scope, name in (("first", first), ("last", last)):
                    yield from both(
                        state,
                        tuple(a.format(n) for a, n in zip(action, name, strict=True)),
                        "current",
                        goal,
                        scope,
                    )
    for goal, actions in PAIR_TASKS.items():
        for prefix1, prefix2 in [
            (("the first two items", "前两条"), ("the last two items", "后两条")),
            (("the upper two", "前两双"), ("the bottom two", "最后两双")),
            (("the top two", "前两款"), ("the final two", "后两款")),
        ]:
            for action in rng.sample(actions, 3):
                for scope, name in (("first_two", prefix1), ("last_two", prefix2)):
                    x, y = (a.format(n) for a, n in zip(action, name, strict=True))
                    yield from both(rng.choice(("pair", "photo", "list")), (x, y), "current", goal, scope)
                    p = rng.choice(pairs)
                    yield from both(
                        "start", (f"Find some {p[0]} then {x}", f"找几款{p[1]}，{y}"), "new", goal, scope
                    )
        for action in actions:
            for name in rng.sample(
                [
                    ("this pair of items", "这两件"),
                    ("that pair", "刚刚那两个"),
                    ("the two of them", "这两双"),
                    ("the two we discussed", "刚才那两条里"),
                ],
                2,
            ):
                yield from both(
                    "pair",
                    tuple(a.format(n) for a, n in zip(action, name, strict=True)),
                    "current",
                    goal,
                    "pair",
                )
            for en, zh in [
                ("Include the second one again", "第二个也加回去"),
                ("Bring the last one back", "最后那件别漏了"),
            ]:
                yield from both(
                    "pair",
                    (f"{en}. {action[0].format('all three')}", f"{zh}，{action[1].format('三个里面')}"),
                    "current",
                    goal,
                    "page",
                )

    # If more than one relaxation could work, the question is a model decision.
    # An empty page never confers permission to change the actual filters.
    flexibility = {
        "budget": [
            ("I might be able to pay a little extra", "实在没有的话，价钱可以商量"),
            ("Ask before increasing that limit", "钱不够的话先问我能不能加"),
            ("The price is the least important part", "价钱方面比较灵活"),
        ],
        "brand": [
            ("I could compromise on the label", "牌子可以商量"),
            ("Ask me before trying a different brand", "换品牌前先问问我"),
            ("I'm not married to that manufacturer", "品牌这条可以再考虑"),
        ],
        "color": [
            ("The color has some wiggle room", "颜色要求有商量的余地"),
            ("Price is firm, but ask about a different shade", "价格上限不能动，颜色可以先问我"),
            ("I'd consider changing the color if you ask", "如果没找到，先跟我确认要不要改颜色"),
        ],
        "stock": [
            ("I'm able to wait for a restock", "也可以考虑等补货"),
            ("I could consider preorders if necessary", "需要的话可以先问我要不要预订"),
            ("If need be, ask me about availability", "没有现货可以跟我商量"),
        ],
        "none": [
            ("No substitutions or changes whatsoever", "没有就算了，任何条件都不许改"),
            ("These are all hard requirements", "每条要求都必须满足，没得商量"),
            ("If nothing matches, stop there", "找不到的话就到此为止，不要再问了"),
        ],
    }
    for i, (en, zh) in enumerate(rng.sample(pairs, 36)):
        a, b = rng.sample(colors, 2)
        cap = rng.randint(26, 110)
        brand = rng.choice(brands)
        words = (
            f"In-stock {a[0]} {brand[0]} {en} below ${cap}",
            f"{brand[1]}的{a[1]}{zh}，现货，低于{cap}美元",
        )
        for slot, notes in flexibility.items():
            x, y = rng.choice(notes)
            yield from both(
                "start", (f"{words[0]}. {x}.", f"{words[1]}，{y}。"), "new", bound="lt", recovery=slot
            )
        yield from both("start", words, "new", bound="lt", recovery="budget")
        yield from both("start", (f"{a[0]} {en} in stock", f"现货{a[1]}的{zh}"), "new", recovery="color")
        yield from both("start", (f"{brand[0]} {en}", f"要{brand[1]}的{zh}"), "new", recovery="brand")
        yield from both(
            "start", (f"Do you have {en} in stock?", f"请问有现货的{zh}吗"), "new", recovery="stock"
        )
        yield from both(
            "start",
            (f"Show {en} under ${cap}", f"搜索{zh}，低于{cap}美元"),
            "new",
            bound="lt",
            recovery="budget",
        )
        yield from both(
            "start",
            (f"I can spend ${cap} at most and I need available items", f"预算{cap}美元，有货就行"),
            "current",
            "product",
            bound="le",
        )
        yield from both(
            "start",
            (f"{en} in stock. ${cap} is my spending limit", f"{zh}，有货的，{cap}美元就是能拿出来的全部了"),
            "new",
            bound="le",
            recovery="budget",
        )
        yield from both(
            "list",
            (f"I'm over {a[0]}, please switch to {b[0]}", f"{a[1][0]}的暂时不要了，换{b[1][0]}的看看"),
            "edit",
            treatment="change_color",
        )
        yield from both(
            "start",
            (
                f"{en} in stock up to ${cap}, just not {a[0]}",
                f"找{zh}，要现货，上限{cap}美元，{a[1]}的不考虑",
            ),
            "new",
            treatment="exclude_color",
        )
    for name in GROUPS["mentioned"]:
        for words in [
            ("Which is best between " + name[0] + "?", name[1] + "里的最佳选择是哪一件"),
            ("I want the better of " + name[0], name[1] + "里我想要更好的那件"),
            ("Which one should I take out of " + name[0] + "?", name[1] + "挑一件吧，哪件好啊"),
        ]:
            yield from both("list", words, "current", "unsure", "mentioned")
        yield from both(
            "repair",
            (
                "Actually I meant " + name[0] + ". My preference hasn't changed",
                "指的是" + name[1] + "，上面的标准不变",
            ),
            "current",
            "repeat",
            "mentioned",
        )
    for group in ("list", "photo", "pair"):
        for n in range(1, 6):
            for action in ("cheaper", "similar", "details"):
                en, zh = rng.choice(ITEM_TASKS[action])
                yield from both(
                    group,
                    (en.format(f"option #{n}"), zh.format(f"第{n}款商品")),
                    "current",
                    action,
                    "mentioned",
                )
    for words in [
        ("All the requirements stay. I cannot budge", "所有条件不变，就这样了"),
        ("Please leave that filter exactly as it is", "要求不变，我坚决不加价"),
        ("It's non-negotiable", "死要求，一点也改不了"),
        ("My funds don't stretch that far", "没法多花一分钱"),
    ]:
        yield from both("permission", words, "current", "decline")

    for i, (en, zh) in enumerate(rng.sample(pairs, 42)):
        color, backup = rng.sample(colors, 2)
        cap = rng.randint(24, 140)
        yield from both(
            "start",
            (
                f"{color[0]} {en} in stock, at most ${cap}. If no results try {backup[0]} instead",
                f"{color[1]}{zh}，现货，最多{cap}美元，如果搜不到就换{backup[1]}",
            ),
            "new",
            treatment="backup",
            recovery="budget",
        )
        yield from both(
            "start",
            (
                f"{en} under ${cap}, {color[0]} please and in stock",
                f"看下{color[1]}{zh}，低于{cap}美元的有货的",
            ),
            "new",
            bound="lt",
            recovery="budget",
        )
        yield from both(
            "permission",
            (f"No, adjust it to at most ${cap} instead", f"不，改成最多{cap}美元就行"),
            "edit",
            bound="le",
        )
    for name in [*SINGLES["mentioned"], *SINGLES["focus"]]:
        for action in [
            ("I like the design of {}, but can we go lower on price?", "{}的样子不错，还有价格低一点的吗"),
            ("Can I see something less expensive than {}?", "请找几款比{}更实惠的"),
        ]:
            yield from both(
                "focus",
                tuple(a.format(n) for a, n in zip(action, name, strict=True)),
                "current",
                "cheaper",
                "focus" if name in SINGLES["focus"] else "mentioned",
                recovery="budget",
            )
    for state in ("photo", "list", "pair"):
        for words in [
            ("Something similar to my original upload within $69", "和我最开始传的照片相似，69美元以内"),
            ("Search using the photo I sent earlier under $87", "用我先前发的图找低于87美元的款式"),
        ]:
            yield from both(state, words, "current", "photo")
    for goal, words in zip(
        ("price", "rating", "unsure"),
        [
            ("What matters most is saving, even at a lower rating", "评分不高没关系，我更看重省钱"),
            ("I prefer the one with better reviews even at a higher cost", "宁愿贵也要选评价更好的"),
            ("The lowest price or the highest rating, you decide", "要最便宜的或者评分最高的，你看呢"),
        ],
        strict=True,
    ):
        for state in ("priority", "pair", "list"):
            yield from both(state, words, "current", goal, "previous")

    for state in ("list", "pair", "photo", "focus"):
        for words in [
            ("Show me what's in stock right now", "只显示现在有货的"),
            ("Can I get something available immediately?", "能马上发货的选项呢"),
            ("I only want available stock", "我只考虑现货"),
            ("No change except availability, in stock please", "只改库存条件，给我看有现货的"),
            ("Could you make sure they're in stock?", "能保证都是现货吗"),
        ]:
            yield from both(state, words, "edit")
    for scope, names in SINGLES.items():
        for name in names:
            state = {"focus": "focus", "former": "pair", "latter": "pair"}.get(scope, rng.choice(BROWSING))
            yield from both(
                state,
                (f"May I have the price for {name[0]}?", f"能告诉我{name[1]}卖多少钱吗"),
                "current",
                "details",
                scope,
            )
    for words in [
        ("Get the lowest cost or the top rating", "要价格最低或者评价最高的"),
        ("I can't prioritize either stars or price", "实在想不好评分跟价格哪个更关键"),
        ("I want the best score as well as the best price", "我想评分最高还要价格最低"),
        ("Which is more important, price or stars?", "价钱更重要还是评分啊"),
        ("Choose either the best rated one or the cheapest one", "挑评价最好的或者标价最低的"),
    ]:
        for state in ("list", "priority", "pair"):
            yield from both(state, words, "current", "unsure", "previous")

    if expanded:
        yield from _revisions(rng, pairs, colors, brands, both)


def _revisions(rng, products, colors, brands, both):
    """Contrast edits with fresh searches, and changes of criterion with changes of scope."""
    for i, (en, zh) in enumerate(products):
        other, alt = rng.choice([p for p in products if p != (en, zh)])
        state = rng.choice(BROWSING)
        a, b = rng.sample(colors, 2)
        brand, label = rng.choice(brands)
        amount = rng.randint(24, 175)
        # The same pair of articles can be a correction or a change of subject.
        fixes = [
            (f"I meant {en}, not {other}", f"说错了，我指的是{zh}而不是{alt}"),
            (f"Actually the picture shows {en} rather than {other}", f"照片里明明是{zh}，不是{alt}啊"),
            (f"Please correct the type to {en}", f"品类错了，改回{zh}"),
            (f"You got the category wrong. Those are {en}", f"弄错类别啦，这是{zh}呀"),
            (f"Keep looking with the photo, but use {en}", f"还是照这张图找，类别换成{zh}"),
            (f"Oops, I was asking about {en} instead of {other}", f"我想表达的是{zh}，你理解成{alt}了"),
        ]
        for words in (fixes[i % len(fixes)], fixes[(i + 3) % len(fixes)]):
            yield from both("photo", words, "edit")
        yield from both(state, fixes[i % len(fixes)], "edit")
        yield from both(
            "photo",
            rng.choice(
                [
                    (f"Forget the photo and look up {en} now", f"不用这张图了，另外找{zh}"),
                    (f"New search for {other}, exclude {en}", f"重新搜索{alt}，排除{zh}"),
                    (f"Moving on, I need {en} now", f"下一样我要买的是{zh}"),
                ]
            ),
            "new",
        )
        yield from both(
            state,
            rng.choice(
                [
                    (f"Do you have {en} within that same spending limit?", f"再看看{zh}，预算照旧行吗"),
                    (f"Take the price limit over to {en} only", f"只把上次的价格要求带到{zh}上"),
                    (f"How about {en}? My budget stays put", f"钱还是那么多，这次找{zh}吧"),
                ]
            ),
            "new",
            treatment="carry_budget",
        )
        yield from both(
            state,
            (f"Switch to {en} with every condition carried over", f"想看{zh}，之前的要求一条也别去掉"),
            "new",
            treatment="carry_filters",
        )
        # An excluded brand doesn't negate the color. Switching colors doesn't
        # establish an ordered fallback, even when both colors are mentioned.
        yield from both(
            "start",
            (
                f"I'm looking for {a[0]} {en} under ${amount}, anything but {brand}",
                f"我看中{a[1]}的{zh}，单价低于{amount}美元的，{label}除外",
            ),
            "new",
            bound="lt",
        )
        yield from both(
            "list",
            (
                f"I still need {en}. Replace {a[0]} with {b[0]} for me",
                f"{zh}还是要的，把{a[1]}改为{b[1]}行吧",
            ),
            "edit",
            treatment="change_color",
        )
        yield from both(
            state,
            (
                f"Stick with my other requirements, remove {brand} and show me what's left in {a[0]}",
                f"剩下的条件都要，牌子排除{label}，给我看看{a[1]}的吧",
            ),
            "edit",
        )
        yield from both(
            state,
            (
                f"I was hoping for {a[0]} this time. If that gets no hits, see if {b[0]} works",
                f"这回先查{a[1]}款，实在找不到再改查{b[1]}款也成",
            ),
            "edit",
            treatment="backup",
        )
        yield from both(
            state,
            (
                f"Are there any more {en} besides the ones you've shown already?",
                f"刚刚那批{zh}看过了，能不能翻页看看剩下的呀",
            ),
            "current",
            "more",
        )

    groups = {
        "page": ("all the current matches", "屏幕上所有的候选"),
        "pair": ("the pair from the comparison", "拿出来对比过的那一对"),
        "outer": ("the two left if we ignore the middle one", "去掉中间那项以后余下的两个"),
        "last_two": ("the pair after the first item", "除去头一个以外剩的两个"),
        "first_two": ("the two before the final item", "排除最末一个后剩的两个"),
        "mentioned": ("the third result and the first result", "第三款跟第一款"),
    }
    objectives = {
        "price": [
            ("skip the reviews and find the best deal", "不管好评，花得最少就行"),
            ("which would hurt my wallet the least?", "哪个最不费钱啊"),
            (
                "if I wanted to spend as little as possible, which one should I take?",
                "以省钱为准，帮我决定",
            ),
            ("pick on cost even if customers preferred another one", "评价差点也行，选便宜那件就好"),
        ],
        "rating": [
            ("put price aside and see which has the strongest reviews", "先别算谁便宜，按评分来挑"),
            ("if buyers' opinions were decisive, which one would win?", "论口碑是谁占上风呀"),
            ("go for the one that customers rated highest", "哪个买家打分更高我就想选哪个"),
            ("forget the bargain, I want the most stars", "贵点无所谓，我就想要星星最多的"),
        ],
        "compare": [
            ("how do those stack up against each other?", "它们放一起比较差别在哪里"),
            ("put their key features side by side", "并排列列它们的要点"),
            ("can we see a breakdown of their differences?", "这几个具体区别能比比吗"),
            ("give me a comparison table", "做个对比表给我看看行吗"),
        ],
    }
    for scope, (group, cn) in groups.items():
        for goal, phrases in objectives.items():
            for action, verb in phrases:
                for state in ["pair"] if scope == "pair" else BROWSING:
                    en, zh = rng.choice(products)
                    yield from both(
                        state,
                        (
                            f"Reconsidering those {en}. For {group}, {action}",
                            f"刚才的{zh}我又想了想，就在{cn}里面，{verb}",
                        ),
                        "current",
                        goal,
                        scope,
                    )
                if scope == "pair":
                    continue
                en, zh = rng.choice(products)
                yield from both(
                    "start",
                    (
                        f"Bring up {en} in stock. For {group}, {action}",
                        f"帮我搜点有现货的{zh}，再看看{cn}，{verb}",
                    ),
                    "new",
                    goal,
                    scope,
                )
                color, shade = rng.choice(colors)
                yield from both(
                    rng.choice(BROWSING),
                    (
                        f"Limit it to {color} options and then out of {group}, {action}",
                        f"先筛出{shade}款，筛完以后只看{cn}，{verb}",
                    ),
                    "edit",
                    goal,
                    scope,
                )

    # Model the distinction between naming a new topic and correcting one.
    # Sample alternate types so the transition can be checked on other names.
    for en, zh in products[::2]:
        color, shade = rng.choice(colors)
        for state in BROWSING:
            yield from both(state, (en, zh), "new")
            yield from both(
                state,
                rng.choice(
                    [
                        (f"Let's look at {en} next", f"接下来看一下{zh}"),
                        (f"Get me some {color} {en}", f"给我查查{shade}的{zh}"),
                        (f"Now I need {en} for a trip", f"再找点旅行用的{zh}"),
                    ]
                ),
                "new",
            )
            yield from both(
                state,
                rng.choice(
                    [
                        (f"Actually I meant {en}", f"我是说{zh}才对"),
                        (f"Same filters, it's {en}", f"条件不变，类别更正为{zh}"),
                        (f"Change just the product type to {en}", f"只把种类改成{zh}吧"),
                    ]
                ),
                "edit",
            )
    # An answer can be just an amount. The executor validates it independently.
    for amount in rng.sample(range(15, 196), 24):
        yield from both("budget", (str(amount), f"{amount}美元"), "edit", bound="le")
        yield from both("budget", ("Below $" + str(amount), f"要小于{amount}美元的"), "edit", bound="lt")
        yield from both("budget", (f"At most USD {amount}", f"上限改成{amount}美元"), "edit", bound="le")
    for words in [("No price filter then", "先不限制价格了"), ("Remove the price limit", "取消限价")]:
        yield from both("budget", words, "edit")


def samples(seed=731, *, expanded=True):
    # Keep a stable order, count each state/message only once and catch ambiguous labels.
    seen = {}
    for row in _curriculum(seed, expanded):
        key = row.state, row.message
        if key in seen:
            if seen[key] != row:
                raise ValueError(f"Conflicting supervision for {key!r}")
            continue
        seen[key] = row
        yield row
