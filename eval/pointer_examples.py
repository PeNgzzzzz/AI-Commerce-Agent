"""Bilingual minimal pairs for catalog filters, card coordinates and choice criteria.

Only use the small training vocabulary. Sample names, selectors and operations
independently. No held-out scripts or previous service traces enter the generator.
"""

from dataclasses import dataclass
from random import Random

from backend.grounding import HEADS
from backend.qwen_policy import prompt

from .context_examples import combine, fill
from .intent_examples import articles
from .transition_examples import MODES


@dataclass(frozen=True)
class Example:
    state: str
    message: str
    labels: tuple[str, ...]


ORDINAL = {
    "first": ("first", "一"),
    "second": ("second", "二"),
    "third": ("third", "三"),
}
WORDS = {
    "first": ("one", "一"),
    "second": ("two", "二"),
    "third": ("three", "三"),
}
ENDPOINTS = {
    "first": (
        ("the {item} on top", "开头那{u}"),
        ("the very first", "头一{u}"),
        ("the one at the start", "最前边的"),
        ("the {item} in the lead", "排最前的"),
        ("the initial entry", "最上方那{u}"),
        ("the one at the head of the list", "排头那个"),
        ("the top {item}", "第一{u}"),
        ("the {item} at the very top", "排在首位的"),
    ),
    "last": (
        ("the last {item}", "最后一{u}"),
        ("the very last one", "末尾那{u}"),
        ("the one at the bottom", "排在最后的"),
        ("the final {item}", "排最末的"),
        ("the one at the end", "最下面的"),
        ("the {item} at the very end", "最底下那{u}"),
        ("the bottom entry on the page", "倒数第一{u}"),
        ("the {item} that comes last", "最靠后的"),
        ("the {item} shown last", "末尾的"),
        ("the {item} at the foot of this list", "排在末位的"),
        ("the one that ends the list", "最后的那{u}"),
        ("the {item} in last place", "最末一{u}"),
    ),
    "middle": (
        ("the one between those two", "中间的那个"),
        ("the {item} in the middle", "中间那{u}"),
        ("the middle {item}", "正中的"),
        ("the {item} in the center", "排在中间的"),
        ("the {item} between the others", "正中间那{u}"),
        ("the {item} in the centre", "居中那{u}"),
    ),
    "penultimate": (
        ("the penultimate {item}", "倒数第二{u}"),
        ("the second to last", "倒数第二个"),
        ("the next to last {item}", "从后数第二{u}"),
    ),
}
BEFORE = (
    ("the {item} before it", "它前面的那{u}"),
    ("the one above it", "它上面的"),
    ("the preceding one", "前面紧挨着的那{u}"),
    ("the one directly ahead of it", "排在它前面的"),
    ("the previous {item}", "前一{u}"),
    ("the {item} just before that", "上一{u}"),
    ("its immediate predecessor", "紧挨着它上面的"),
    ("the one immediately above that one", "上一个"),
    ("the {item} right before it", "它之前那{u}"),
    ("the one just above that", "它前头的"),
    ("the one to its left", "比它靠前一个的"),
    ("the one listed before it", "排它上面的那{u}"),
    ("the one right above it on this page", "紧靠它前面的那{u}"),
)
AFTER = (
    ("the one after it", "它后面的那{u}"),
    ("the {item} underneath it", "它下面那个"),
    ("the {item} directly below that one", "排在它下面的"),
    ("the one right after it", "后一{u}"),
    ("the next {item}", "下一{u}"),
    ("the one that follows it", "它之后的"),
    ("the one immediately following that", "紧接着那{u}"),
    ("the {item} that comes next", "后面那{u}"),
    ("the one just below it", "紧跟着的那{u}"),
    ("the one to its right", "它后面紧挨着的那个"),
)
NEIGHBORS = (
    ("first", "second", AFTER),
    ("second", "third", AFTER),
    ("second", "first", BEFORE),
    ("third", "second", BEFORE),
    ("last", "penultimate", BEFORE),
)
GROUPS = {
    ("first", "second"): (
        ("the first two", "头两{u}"),
        ("the two leading {items}", "前两{u}"),
        ("the two at the top", "最上面两{u}"),
        ("the top two {items}", "排头的两{u}"),
    ),
    ("penultimate", "last"): (
        ("the bottom two", "后两{u}"),
        ("the last two {items}", "最后两{u}"),
        ("the two at the end", "最末两{u}"),
        ("the final two {items}", "排后面的两{u}"),
    ),
    ("first", "last"): (
        ("the outer {items}", "两端的那两{u}"),
        ("the {items} on either end", "首尾这两{u}"),
        ("the two ends of this list", "一头一尾"),
        ("the top and bottom {items}", "最前和最后那两{u}"),
    ),
}
ITEMS = ("one", "item", "option", "pair", "choice", "entry", "card", "set", "result", "product", "listing")
UNITS = "件款条只双套对枚副顶个盒"
PAIRS = (
    ("first", "second"),
    ("first", "third"),
    ("second", "first"),
    ("second", "third"),
    ("third", "first"),
    ("third", "second"),
    ("first", "last"),
    ("last", "first"),
    ("second", "last"),
    ("last", "second"),
    ("last", "penultimate"),
    ("penultimate", "last"),
)


def point(rng, label, values):
    if label not in ORDINAL or (label == "first" and rng.random() < 0.38):
        return fill(rng.choice(ENDPOINTS[label]), **values)
    num = str(tuple(ORDINAL).index(label) + 1)
    return fill(
        rng.choice(
            (
                ("the {p} {item}", "第{p}{u}"),
                ("{item} {word}", "第{p}个"),
                ("#{n}", "#{n}"),
                ("the {item} shown {p}", "排第{p}的那{u}"),
                ("the {item} in position {n}", "排在第{p}位的"),
                ("the {p} one", "排第{p}的"),
                ("{item} number {word}", "第{n}{u}"),
                ("the {p}", "第{p}"),
                ("{item} {n}", "{p}号"),
                ("the {item} listed {p}", "第{p}个选项"),
            )
        ),
        p=ORDINAL[label],
        word=WORDS[label],
        n=(num, num),
        **values,
    )


def pair(rng, values, i):
    if i % 5 == 0:
        (a, b), options = rng.choice(list(GROUPS.items()))
        return a, b, fill(rng.choice(options), **values)
    if i % 5 in (1, 2):
        a, b, options = rng.choice(NEIGHBORS)
        end = fill(rng.choice(options), **values)
    else:
        a, b = rng.choice(PAIRS)
        end = point(rng, b, values)
    join = rng.choice(
        ((" and ", "和"), (" versus ", "跟"), (" against ", "与"), (" or ", "还是"), (" and ", "、"))
    )
    return a, b, combine(point(rng, a, values), join, end)


PREFERENCES = {
    "price": (
        ("pick the less expensive option", "挑价格更低的"),
        ("go for the cheaper one", "便宜的就行，你来定"),
        ("which would save me money?", "怎么选更省钱？"),
        ("choose by lowest cost", "帮我选花销小的"),
        ("choose what costs less", "选实惠的"),
        ("where would I pay less?", "选个能省点钱的"),
        ("take the more affordable one", "挑售价低的"),
        ("choose by price", "按价格来选一个"),
        ("choose the lighter hit to my wallet", "留下花费少的那个"),
    ),
    "rating": (
        ("pick the one with more stars", "挑星级高的"),
        ("keep whichever is rated higher", "谁评价分高就选谁"),
        ("which has the better rating?", "看大家的评分选哪个好？"),
        ("select by rating", "按顾客评分挑一个"),
        ("choose the better reviewed one", "替我选个得分高的"),
        ("let customer ratings decide", "按打分留一个"),
        ("go with the higher score", "选用户给分高的"),
        ("choose by star rating", "评分高的优先，给个推荐"),
    ),
    "prior": (
        ("use the same criterion as before to choose", "照之前的标准选一个"),
        ("decide like we did earlier", "你按刚才挑选的依据给个建议"),
        ("use my last preference here", "还是用我前面的偏好来定吧"),
        ("repeat my earlier choice criterion on {items}", "请按之前选{x}的标准来选"),
        ("make the call the same way we did last time", "参考我上次做决定的理由推荐"),
        ("stick to what mattered before and pick one", "老规矩，你看该选哪个"),
        ("follow my previous {items} preference and recommend one", "按当时对{x}的要求替我定一个"),
    ),
    "initial": (
        ("choose according to my original criterion", "用一开始的优先级给我选"),
        ("use my initial choice rule on {items}", "照最开始选{x}的偏好挑一个"),
        ("pick one as you did at the very beginning", "按最初挑的时候的依据推荐一个"),
        ("apply the original preference I had for {items}", "按我第一回选{x}的标准来定"),
    ),
}
COMPARISONS = (
    ("compare {p}", "对比一下{p}"),
    ("show how {p} differ", "看看{p}有什么差别"),
    ("put {p} side by side", "把{p}放到一起比较"),
    ("line up {p} for comparison", "帮我比较{p}"),
    ("I want to contrast {p}", "我想把{p}对照一下"),
    ("how do {p} stack up?", "{p}比起来怎么样？"),
    ("show me a comparison of {p}", "给我做个{p}的对比"),
)
DETAILS = (
    ("show me the details of {p}", "看看{p}的详情"),
    ("let me read about {p}", "想单独看{p}的介绍"),
    ("what can you tell me about {p}?", "{p}具体是什么样的？"),
    ("open {p} please", "请点开{p}"),
    ("expand the listing for {p}", "展开{p}的详细资料"),
    ("tell me more about {p}", "{p}能详细讲讲吗"),
)
FRAMES = {
    "visible": (
        ("", ""),
        ("On this page, ", "这页里，"),
        ("Here on {x}, ", "就这批{x}，"),
        ("Among these {x}, ", "这些{x}里面，"),
        ("On the new page, ", "新一页上，"),
        ("For these results, ", "在眼前这些里，"),
        ("Can you ", "能不能"),
        ("Now for {x}, ", "{x}这里，"),
        ("On the page you just showed me, ", "刚翻过来这页里，"),
        ("About the {x} you showed just now, ", "刚才给我看的{x}，"),
    ),
    "next": (
        ("Show another page and ", "再来一页然后"),
        ("Move forward a page and ", "往后翻页再"),
        ("Let's see more {x}, then ", "换一批{x}之后，"),
        ("Get the next set and ", "接着看下一组，顺便"),
        ("Skip these results. On the following page ", "这批不太合适，翻一页去"),
        ("Advance the {x} results, then ", "继续翻一页{x}，接着"),
        ("I'd like another page. Please ", "我想往后翻一次，再帮我"),
    ),
    "restore": (
        ("Reopen {x} as before and ", "把{x}按原先条件找回来再"),
        ("Return to my earlier {x} and ", "回到之前的{x}，然后"),
        ("Use the original {x} filters, then ", "重新搜{x}，老条件，接着"),
        ("Search for {x} on the most recent settings. Then ", "按上次最后的条件重找{x}，然后"),
    ),
}


def emit(mode, message, location, goal="list", before="other", stock="other", left="none", right="none"):
    for text in message:
        yield Example(mode, text.strip(), (location, goal, before, stock, left, right))


def cards(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        _, en, zh = rng.choice(names)
        item = rng.choice(ITEMS)
        if rng.random() < 0.22:
            item = en.removesuffix("s")
        fields = {"item": (item, ""), "items": (en, ""), "x": (en, zh), "u": ("", rng.choice(UNITS))}
        a, b, group = pair(rng, fields, i)
        location = rng.choice(("visible", "visible", "visible", "visible", "next", "next", "restore"))
        lead = fill(rng.choice(FRAMES[location]), **fields)
        comp = fill(rng.choice(COMPARISONS), p=group)
        relation = rng.choice(("initial", "prior", "prior"))
        for goal in (rng.choice(("price", "rating")), relation):
            choice = fill(rng.choice(PREFERENCES[goal]), **fields)
            phrase = rng.choice(
                (
                    ("Between {p}, {choice}", "{p}之中，{choice}"),
                    ("For {p}, {choice}", "{p}，{choice}"),
                    ("{p}. Please {choice}", "考虑{p}，{choice}"),
                    ("Of {p}, {choice}", "在{p}里，{choice}"),
                    ("Please {choice}. My options are {p}.", "{choice}，只在{p}之间考虑。"),
                    ("Can you {choice} between {p}?", "请{choice}，考虑的只有{p}。"),
                )
            )
            simple = combine(lead, fill(phrase, p=group, choice=choice))
            yield from emit(mode, simple, location, goal, "direct", left=a, right=b)
            if (i % 2 == 0) == (goal == relation):
                chained = combine(
                    lead,
                    comp,
                    rng.choice(((", then ", "，然后"), (". After that ", "，比较完"), (" and ", "，再"))),
                    choice,
                )
                yield from emit(mode, chained, location, goal, "compare", left=a, right=b)
        yield from emit(mode, combine(lead, comp), location, "compare", left=a, right=b)
        single = rng.choice(("first", "second", "third", "last", "middle", "penultimate"))
        detail = fill(rng.choice(DETAILS), p=point(rng, single, fields))
        yield from emit(mode, combine(lead, detail), location, "details", left=single)


STOCK = {
    "require": (
        (" Only show items available now.", "只要现在有库存的。"),
        (" It has to be in stock.", "库存要有。"),
        (" Available pairs only.", "我只买现货。"),
        (" They need to be on hand.", "要有现货才行。"),
        (" Ready to ship, please.", "没货的先别列出来。"),
        (" You must have them in stock.", "有库存是硬条件。"),
        (" Exclude sold-out items.", "缺货的就不看了。"),
        (" Limit this to available stock.", "只要有货的。"),
        (" I need them available straight away.", "不考虑缺货的。"),
        (" You should have these available.", "筛选有库存。"),
        (" I can't wait for a restock.", "只看现成有货的。"),
        (" From stock, please.", "现货优先，只要有的。"),
        (" Make that in stock only.", "加上现货限制。"),
    ),
    "release": (
        (" Don't filter for stock.", "这回不用筛库存。"),
        (" Stock can be anything.", "库存条件先取消。"),
        (" Include ones that are out of stock.", "没有现货也能接受。"),
        (" Without requiring availability.", "不要求有现货。"),
        (" Back orders are okay.", "货源不做限定。"),
        (" No need for stock on hand.", "有没有货都没关系。"),
        (" Never mind availability.", "不限制库存。"),
        (" Leave stock status open.", "库存就不管了。"),
        (" Even if unavailable.", "就算没货也给我看。"),
        (" Skip the stock filter.", "现货要求拿掉。"),
        (" Whether sold out or not.", "库存条件这次不要了。"),
        (" Lift the availability restriction.", "库存那条先撤掉。"),
        (" Let me see all stock levels.", "别把现货要求也带上。"),
        (" Please drop any in-stock condition.", "不必要求有货。"),
        (" Don't carry over the stock filter.", "不要沿用现货这个限制。"),
        (" Any availability works.", "不用管是不是现货。"),
    ),
    "keep": (
        (" Keep the stock requirement unchanged.", "库存条件按原来的。"),
        (" Leave the availability settings alone.", "库存要求不用改。"),
        (" Same stock status as I had before.", "保留之前的库存限制。"),
        (" Don't remove my stock filter.", "别取消现货条件。"),
        (" With no change to availability.", "库存这点别动。"),
        (" Apply the previous stock rule.", "库存条件照旧。"),
    ),
}
LIMIT = (
    ("under ${n}", "低于{n}美元"),
    ("for at most ${n}", "不超过{n}美元"),
    ("below ${n}", "不到{n}美元"),
    ("up to ${n}", "最多{n}美元"),
    ("for ${n} or less", "{n}美元以内"),
    ("with a limit of ${n}", "{n}美元封顶"),
    ("for less than ${n}", "严格低于{n}美元"),
)
SEARCH = (
    ("Find {x} {price}.", "找{price}的{x}。"),
    ("I'm after {x} {price}.", "我需要{x}，{price}。"),
    ("For my trip can we look for {x} {price}?", "出门想买{x}，{price}的有什么？"),
    ("Next on my list is {x} {price}.", "还有{x}，价格{price}。"),
    ("Let's try {x} {price} this time.", "这次改看{x}，预算{price}。"),
    ("Pull up {x} {price}.", "给我列一些{price}的{x}。"),
    ("Could you source {x} {price}?", "能不能查一下{x}？我只看{price}的。"),
    ("I want a different category. Shop for {x} {price}.", "换一类，我想查{x}，{price}就行。"),
    ("Our allowance works out to {price} on {x}. Show some options.", "要一下{x}列表，{price}就可以。"),
    ("This time it's {x} that I need {price}.", "接着还想看看{price}的{x}。"),
)
STOCKED = (
    ("Please get {x} from stock {price}.", "帮我查{x}的现货，{price}。"),
    ("Find available {x} {price}.", "找一下有货的{x}，价格{price}。"),
    ("Can I see {x} available now {price}?", "预算{price}，只列有现货的{x}吧。"),
    ("Show {x} in stock {price}.", "能搜一下{price}、要有库存的{x}吗？"),
    ("For {x}, bring up what's available {price}.", "{x}想挑一款现货，价格{price}。"),
    ("I'd like {x} {price}, available right away.", "帮我找{x}，{price}，库存得有。"),
    ("Now let's see {x} on hand {price}.", "还有{x}要买，得有货，{price}。"),
)
REVISIT = (
    ("Run the earlier search for {x} with everything I specified.", "把前面那批{x}按原条件再搜搜。"),
    ("Pull up the {x} results we had to begin with.", "请恢复我们最早看的{x}和条件。"),
    ("Can you recover my full {x} search?", "能按最早说的要求再找一遍{x}吗？"),
    ("Back to {x} with my previous filters.", "再调出来{x}，要求照旧。"),
    ("Show {x} the way they were before the switch.", "回到上次的{x}，维持原有范围。"),
    ("Reopen {x} using every setting I ended up with.", "重找{x}，别漏了最后说的限制。"),
    ("Look for {x} with all my changes still in place.", "回去搜{x}，沿用改好后的要求。"),
    ("Back to the {x} options. Use those revised terms.", "想再看{x}，还是用上回修改后的条件。"),
    ("Repeat the search for {x}. No edits.", "把{x}重新找出来，不用改。"),
    ("Bring back the last selection of {x} with its own conditions.", "之前那份{x}的要求都算，重新筛。"),
)
OWN = (
    ("Redo {x} on their own original allowance.", "再搜下{x}，预算还是它原来的。"),
    ("I'm returning to {x} with the limit we settled on.", "重新查{x}，价格用咱们定好的。"),
    ("Revisit {x} at the latest amount I set for them.", "按我给{x}改完之后的金额再找。"),
    ("Find my earlier {x} on that same budget.", "{x}再看一次，原来的限价不要动。"),
    ("Can I get {x} again with only their earlier price restriction?", "只留{x}自个儿的预算再搜一遍。"),
    ("Look for {x} again and leave their price alone.", "再看看上次的{x}，价位不动。"),
    ("Can we resume {x} on their earlier cap?", "请切回{x}，按照上次的价格限制再找。"),
)
ACTIVE = (
    ("Go back to {x} but use the current price limit.", "回去查{x}，这次借用当前这个上限。"),
    ("Find {x} on this page's budget instead of their own.", "搜{x}，价位照现在这页的来，别用它自己的。"),
    ("Shop for {x} using only the active allowance.", "把目前这页的预算用到{x}上搜一下。"),
    ("Give {x} the price rule from the items on screen.", "{x}也查一下，借用眼前这批的限价。"),
)
RESET = (
    ("Start over on {x} {price}. Ignore earlier conditions.", "重开{x}搜索，不管之前的，{price}。"),
    ("Find {x} {price} from scratch.", "重新开始找{x}，只要{price}就行。"),
    ("Forget the old search and give me {x} {price}.", "丢掉之前的条件，只查{price}的{x}。"),
)
# The label names the owner of the money, independent of the target's position.
FIRST_PRICE = (
    ("Using the allowance I set for {x}, search for {y}.", "照{x}的预算去找{y}。"),
    ("Take only the {x} price limit and apply it to {y}.", "拿{x}的限额查{y}，只用预算。"),
    ("Put my old {x} budget toward {y}.", "按前面挑{x}时的价格范围看{y}。"),
    ("With the new spending limit from {x}, try {y} again.", "借用{x}调整后的上限，再找{y}。"),
    ("On the budget from {x} can we find {y}?", "用最初给{x}的限价，换成{y}行不行？"),
    ("Let's reapply the cap on {x} to {y}.", "把{x}的限价用在{y}上，再列一批。"),
    ("Follow the earlier {x} price rule to shop for {y}.", "参考刚才{x}限价帮我搜{y}。"),
    ("Carry the last limit for {x} over to {y} for me.", "就按上次改完的{x}预算把{y}找回来。"),
    ("The {x} limit should replace the old one for {y}.", "先前{x}的上限也用来查一下{y}吧。"),
    ("Under the same budget as {x}, can you list some {y}?", "跟{x}预算一样的{y}有什么选择？"),
)
LAST_PRICE = (
    ("Find {x} using the allowance from {y}.", "找一批{x}，预算借用{y}的。"),
    ("Can you redo {x} with what I set for {y}?", "重找{x}，价格跟前面的{y}一样。"),
    ("Look up {x} on the revised cap for {y}.", "想看{x}，套用{y}修改后的限价。"),
    ("I'd like {x} instead, just use the spending ceiling for {y}.", "请改看{x}，只借{y}的预算。"),
    ("Show {x} at the same price limit as those {y}.", "{x}也查一组，照{y}当时的价格范围就好。"),
    (
        "Can we shop for {x} with the limit from my earlier {y} search?",
        "给我搜下{x}，借用早先定的{y}限额行吗？",
    ),
    ("Pull up {x} again but switch to the budget assigned to {y}.", "恢复{x}，预算换成先前给{y}定的。"),
    ("I'd like to see {x} up to the same amount I allowed for {y}.", "切回{x}，用当时{y}的金额上限。"),
    ("Reapply to {x} the most recent price limit on {y}.", "把{x}的新限价改为{y}上次改过的预算，查一下。"),
    ("Search for {x} on the {y} budget.", "按{x}来搜，只借一下{y}的最高价。"),
)
DECOYS = (
    ("I can decide later whether to buy the {x}.", "我还在考虑{x}值不值得买。"),
    ("Tell me if these are in stock.", "这几个库存有吗？"),
    ("Can you remove my stock requirement?", "可以去掉库存筛选吗？"),
    ("Don't pick a winner for that pair.", "刚才那两个先别挑。"),
    ("What was my last spending cap?", "上次我定了多少预算？"),
    ("Why did you choose that one?", "为什么上次选它？"),
    ("Pick whichever you like.", "你随便推荐一个吧。"),
    ("Give me a pair of {x} and {y} in the same color.", "我想找一套同色的{x}和{y}。"),
    ("Don't go back to the {x}. Keep looking at {y}.", "别找{x}了，继续看{y}。"),
    ("Choose between number four and the fifth one.", "请从第四个和第五个里面选一个。"),
    ("I'll get two {x} on my first trip.", "第一次过去要两件{x}。"),
    ("Keep all three items out of the cart.", "这三件先都别加。"),
    ("Look up my second most recent search.", "恢复倒数第二个搜索。"),
    ("Pick the other one from the pair we compared.", "刚对照过的那两个，我想选另外那个。"),
    ("Bring up the previous winner.", "找出上回选中的那个。"),
)


def filters(rng, count):
    names = articles()
    for i in range(count):
        x, y = rng.sample(names, 2)
        mode = rng.choice(MODES)
        n = str(rng.randint(41, 199))
        slots = {"x": x[1:], "y": y[1:], "price": fill(rng.choice(LIMIT), n=(n, n))}
        intro = rng.choice((mode, "start"))
        search = fill(rng.choice(SEARCH), **slots)
        release = rng.choice(STOCK["release"])
        require = rng.choice(STOCK["require"])
        for flag, ending in (("other", ("", "")), ("require", require), ("release", release)):
            yield from emit(intro, combine(search, ending), "search", stock=flag)
        yield from emit(intro, fill(rng.choice(STOCKED), **slots), "search", stock="require")
        location, phrase = ("restore", REVISIT) if i % 2 == 0 else ("own_price", OWN)
        start = fill(rng.choice(phrase), **slots)
        for flag in ("release", "require" if i % 3 else "keep"):
            yield from emit(mode, combine(start, rng.choice(STOCK[flag])), location, stock=flag)
        if i % 2 == 0:
            yield from emit(mode, start, location)
        secondary, phrases = ("active_price", ACTIVE) if i % 2 else ("reset", RESET)
        yield from emit(mode, fill(rng.choice(phrases), **slots), secondary)
        for label, choices in (("first_price", FIRST_PRICE), ("last_price", LAST_PRICE)):
            prefix = fill(rng.choice(choices), **slots)
            yield from emit(mode, combine(prefix, release), label, stock="release")
            suffix = require if i % 2 else ("", "")
            yield from emit(mode, combine(prefix, suffix), label, stock="require" if i % 2 else "other")
        reject = fill(rng.choice(DECOYS), **slots)
        yield from emit(mode, reject, "other", "other", left="other", right="other")


PAGE = (
    ("Page forward for more {x} please.", "把{x}的结果再翻一页。"),
    ("Can we see another group of {x} after this?", "后面那一页{x}能给我看一下吗？"),
    ("Please turn to the next page of {x}.", "再给我一页符合要求的{x}。"),
    ("Go one page further in these {x}.", "{x}翻到下一批我看看。"),
    ("Nothing here catches my eye. Show more {x}.", "这次的都不满意，下一页{x}吧。"),
    ("I would like to see the next three {x}.", "前面这些先过，再看后面的三个{x}。"),
    ("What else is there one page on from here for {x}?", "还有别的{x}吗？往后翻一页。"),
)
CONTRAST = (
    ("I don't want the first {x} in my history.", "最早搜的{x}先不用。"),
    ("Please tell me if the third of these {x} is in stock.", "这里的第三款{x}是现货吗？"),
    ("I need the previous winner among these {x}.", "上一回挑出来的{x}拿给我看看。"),
    ("Does the second most recent search have any {x}?", "上上次的搜索里有没有{x}？"),
    ("The first {x} were nice but don't buy anything.", "第一批{x}不错，先别下单。"),
    ("Keep searching for {y}, forget about the {x}.", "别切到{x}，接着看{y}。"),
    ("Between the {x} and {y} budgets, what was higher?", "定的{x}和{y}预算哪个高？"),
    ("Which {x} do you like between #2 and #4?", "帮我选{x}，第二款跟第四款哪个好？"),
    ("Can I skip requiring {x} to be in stock?", "我该不该去掉{x}的库存要求？"),
    ("Remove the {x} ceiling? I'm not sure.", "要不取消{x}的限价？我还不确定。"),
)


def interruptions(rng):
    # Include abbreviated paging, non-product ordinals and stock questions.
    names = articles()
    for i in range(700):
        x, y = rng.sample(names, 2)
        fields = {"x": x[1:], "y": y[1:]}
        mode = rng.choice(MODES)
        yield from emit(mode, fill(rng.choice(PAGE), **fields), "next")
        yield from emit(
            mode, fill(rng.choice(CONTRAST), **fields), "other", "other", left="other", right="other"
        )
        n = str(51 + i % 142)
        price = fill(rng.choice(LIMIT), n=(n, n))
        lead = fill(
            rng.choice(
                (
                    ("Set the {x} spending limit {price}.", "把{x}限制到{price}。"),
                    ("Look for {x} again {price}.", "再看一次{x}，改成{price}。"),
                    ("Pull up {x}, this time {price}.", "还是想查{x}，这次看{price}的。"),
                    ("We can now only afford {x} {price}.", "{x}只能买{price}的了。"),
                )
            ),
            price=price,
            **fields,
        )
        flag = ("keep", "require", "release")[i % 3]
        yield from emit(mode, combine(lead, rng.choice(STOCK[flag])), "search", stock=flag)


# In these pairs the product, number and attribute stay fixed. Change
# whether "more" refers to descriptions or to a new group of products.
DESCRIPTIONS = (
    ("Can I have some more information about {p}?", "我想多了解一下{p}。"),
    ("Give me a longer description of {p}.", "麻烦把{p}的说明再展开点。"),
    ("Could we go into more detail on {p}?", "再多说一点{p}的详细情况？"),
    ("More than a short preview please, show the full entry for {p}.", "{p}别只给简介，展开完整资料。"),
    ("I'd like to know more about {p} before moving on.", "接着看其他的之前，想细看一下{p}。"),
    ("There's more to {p} than that. Open its product page.", "关于{p}，再给我看看商品说明页。"),
    ("Pull up more specifics on {p} on this page of {x}.", "再具体介绍下这页{x}里的{p}。"),
    ("I'd like a closer look at {p} before the next page.", "翻下页之前我还想仔细看看{p}。"),
    ("On the last page you gave me, tell me more about {p}.", "刚才翻过来的那页，多讲讲{p}。"),
    ("Let me see the rest of the information on {p}.", "我想读一下{p}剩下的产品介绍。"),
)
TURN = (
    ("From the following batch of {x}, ", "再翻一次{x}，"),
    ("In the next group, ", "下一组翻出来，"),
    ("Go on to the second screen of {x} and ", "打开{x}的第二页，然后"),
    ("One page ahead, ", "向后新翻一页之后，"),
    ("After advancing the list once, ", "这批过掉，换一页之后"),
    ("Can we turn the page of {x}? Then ", "这页{x}往后翻吧，新的一页上"),
    ("I'm ready for another set. This time ", "下一批接着来，这回"),
    ("Pass these by and from the new group ", "先翻到后面那页，然后帮我"),
    ("On the next three results for {x}, ", "再给我三个{x}，顺带"),
    ("Turn to a new page before you ", "先翻往新的一页，随后"),
)
CONTINUE = (
    (
        "More from the same {x} search without changing my budget please.",
        "预算我觉得可以，{x}就按这样再来一组。",
    ),
    ("My price limit on {x} looks right. What three come next?", "{x}这个价位合适，往下三个呢？"),
    ("What else follows these results for {x}?", "要是{x}还有就继续往后给我看看吧。"),
    ("No need to edit the price. Give me a further page of {x}.", "价格先不动，把{x}后面那页调出来。"),
    ("Can I see three further options from these {x} listings?", "看{x}还有没有别的，往后翻三个。"),
    ("I still need {x}. Let's carry on to page two.", "还是{x}，第二页也拉出来看看。"),
    ("Keeping every setting for {x}, I'd like to see another batch.", "条件都不变，继续看下一批{x}。"),
    ("I'd like page two for {x}. Could we move forward once?", "我想接着翻{x}，第二页给我看下。"),
    ("{x} are fine. Who else is in the next group?", "{x}这一批就到这，我想看看紧接着的一页。"),
)
LINKED = (
    ("Show how {p} compare and only then {choice}.", "先比比{p}，等比完了{choice}。"),
    ("A head-to-head for {p}, please. When done, {choice}.", "给{p}做个对照，再帮我{choice}。"),
    ("{p} side by side, after which I'd like you to {choice}.", "{p}先摆出来比比，接下来{choice}。"),
    ("Compare {p}. Once I can see the differences, {choice}.", "先让我比较下{p}，然后你来{choice}。"),
    ("Run a comparison of {p}, then {choice}.", "先比{p}，比完再看{choice}。"),
    ("Can I see {p} matched up? Then please {choice}.", "比一下{p}，看完对照就{choice}。"),
    (
        "Break down the differences between {p}, and after that {choice}.",
        "先说说{p}有啥区别，说完{choice}。",
    ),
)
DECIDE = (
    ("No comparison table for {p}, just {choice}.", "{p}不用比对，直接{choice}。"),
    ("Of {p}, please {choice} without a side-by-side.", "{p}不想看对比表，{choice}就好。"),
    ("Take {p} as the candidates and {choice}.", "{p}二选一，{choice}。"),
    ("Deciding between {p}. Could you {choice}?", "只在{p}里给我{choice}。"),
    ("Given {p}, {choice}.", "在{p}当中，你能{choice}吗？"),
)
SIDE_BY_SIDE = (
    ("Can you contrast {p} within this spending limit?", "在这个限价下，看看{p}有哪些区别。"),
    (
        "For the less expensive choices, I'd like to see {p} side by side.",
        "在便宜的这组里，给我对比一下{p}。",
    ),
    ("Compare {p} on the page with the reduced budget.", "就降过预算这页，把{p}比比。"),
    ("Please compare {p}. I will choose for myself later.", "对比下{p}就好，要哪个我自己挑。"),
    ("In this set with good ratings, can we compare {p}?", "在这批高评分的里面，我想比较{p}。"),
)


def browsing(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        _, en, zh = rng.choice(names)
        item = en.removesuffix("s") if i % 3 == 0 else rng.choice(ITEMS)
        values = {"x": (en, zh), "item": (item, ""), "items": (en, ""), "u": ("", rng.choice(UNITS))}
        single = rng.choice(("first", "second", "third", "middle", "last", "penultimate"))
        p = point(rng, single, values)
        advance = fill(rng.choice(TURN), **values)
        desc = fill(rng.choice(DESCRIPTIONS), p=p, **values)
        yield from emit(mode, desc, "visible", "details", left=single)
        yield from emit(
            mode, combine(advance, fill(rng.choice(DETAILS), p=p)), "next", "details", left=single
        )
        yield from emit(mode, fill(rng.choice(CONTINUE), **values), "next")

        if i % 7:
            a, b, points = pair(rng, values, i)
        else:
            a, b = "first", "last"
            points = fill(
                rng.choice(
                    (
                        ("the two on the outside", "最外头这两{u}"),
                        ("the outside pair of {items}", "最前和最末两{u}"),
                        ("the {items} at opposite ends", "起头和收尾的两{u}"),
                        ("the extreme ends", "最上和最下各一{u}"),
                    )
                ),
                **values,
            )
        location = ("visible", "next", "visible", "next", "restore")[i % 5]
        lead = advance if location == "next" else fill(rng.choice(FRAMES[location]), **values)
        goal = rng.choice(("price", "price", "rating", "rating", "prior", "initial"))
        choice = fill(rng.choice(PREFERENCES[goal]), **values)
        for step, form in (("direct", DECIDE), ("compare", LINKED)):
            body = fill(rng.choice(form), p=points, choice=choice)
            yield from emit(mode, combine(lead, body), location, goal, step, left=a, right=b)
        if i % 2:
            comp = fill(rng.choice(SIDE_BY_SIDE), p=points)
            yield from emit(mode, comp, "visible", "compare", left=a, right=b)
        else:
            yield from emit(
                mode,
                combine(lead, fill(rng.choice(COMPARISONS), p=points)),
                location,
                "compare",
                left=a,
                right=b,
            )


# Cross topic, current page, own price and the whole saved entry must
# remain distinguishable when the same stock request follows all four.
SAVED_FILTERS = (
    (
        "Go back to the start of our chat and rerun my {x} query exactly.",
        "回到开头那组{x}，所有设置照原样恢复。",
    ),
    (
        "For {x} please restore the price as well as everything else.",
        "请重开{x}，价格和其他要求一概照老样子。",
    ),
    (
        "I'd like {x} again from our first search. Keep all the adjustments.",
        "从之前的{x}继续，所有调整都留着。",
    ),
    (
        "Reopen my search for {x} with every change up to the price revision.",
        "找回{x}最后一次改价之后的那套条件。",
    ),
    (
        "Can you load {x} with every filter including the updated limit?",
        "把上次改过限价的{x}整个搜索都调来。",
    ),
    (
        "Take me back to the earlier list of {x}, exactly as we had it.",
        "重新找那批{x}，价格、库存什么的全照旧。",
    ),
    (
        "Use the same price and all other requirements when you reopen {x}.",
        "我想重看{x}，价格还有别的限制都用原来的。",
    ),
    (
        "Recreate the entire search for {x} after that last edit to the allowance.",
        "把调完预算时的{x}完整筛选条件再用一遍。",
    ),
    (
        "Bring back the old {x} list. I want the search from the beginning.",
        "给我再找最开始的{x}，条件全留。",
    ),
    (
        "I need the {x} results again from when we began, same constraints.",
        "再调出一开始找的{x}，筛选不要改。",
    ),
)
SAVED_PRICES = (
    (
        "I still need those {x} from earlier. Use their price restriction again.",
        "之前说的{x}我还要找，同样的价格上限。",
    ),
    (
        "Find the {x} we discussed, just matching the price I set for them.",
        "前面聊过的{x}再来一次，价格限制保持一致。",
    ),
    ("Go back to my {x} order with the same limit we chose for it.", "恢复上回说要的{x}，同一条预算要求。"),
    ("Resume {x} on their revised allowance alone.", "再找一下{x}，只留给它调过的预算。"),
    (
        "Bring up {x} with whatever price ceiling we used there before.",
        "我要再看先前的{x}，跟当时限价相同。",
    ),
    ("For our original {x}, restore only that last amount.", "还要那次的{x}，金额上限照上次的走。"),
    (
        "Recheck those earlier {x} with the same budget as before.",
        "先前找过的{x}重新查一遍，还是那个价格限制。",
    ),
    ("Give me {x} again using their last price range.", "切回前头提到的{x}，价位跟之前一样。"),
)
FROM_HERE = (
    ("Instead, start {x} using the price ceiling on screen right now.", "改找{x}，套用现在列表的上限。"),
    ("Search {x} with the limit of the products I'm viewing.", "换成{x}，预算从当前商品搬过去。"),
    ("Take only the price from this list and search for {x}.", "把这页的限价拿过去查{x}，其他不带。"),
    ("Switch to {x}, keeping this page's budget in place.", "换到{x}，我想保留眼下这一页的预算。"),
    (
        "Back to {x}. Their old limit is wrong so use the one on the screen.",
        "{x}再看看，不用它从前的预算，按当前限价来。",
    ),
    ("Spend the same on {x} as on what's here now.", "目前这一页的价格限制用在{x}上，去搜一下。"),
)
REVISE = (
    (
        "Restore my previous {x} query but change their maximum to {price}.",
        "在我之前的{x}上改一下，限价换成{price}。",
    ),
    (
        "Could we go back to {x} with the spending rule adjusted to {price}?",
        "回头再查那次的{x}，预算调整为{price}。",
    ),
    ("Give me another {x} search like before, now {price}.", "再来一次先前的{x}，这回{price}。"),
    (
        "Time to revisit {x}, keeping all except the price, now {price}.",
        "之前的{x}除了预算都不改，新预算{price}。",
    ),
    ("Back to the earlier {x} please. New allowance {price}.", "重开原来那批{x}吧，新限额{price}。"),
    ("Rerun the {x} search on a revised ceiling, {price}.", "切回以前的{x}，价格上限改为{price}。"),
)
OWNERS = (
    (
        (
            "I set a new allowance for {x}. Run {y} with only that allowance.",
            "给{x}改过限价了，就照那个价格搜{y}。",
        ),
        ("What can the latest {x} budget get me in {y}?", "目前给{x}的预算能买到什么{y}？"),
        ("Use what we budgeted for {x} when finding {y}.", "照当初买{x}准备的钱来给我选{y}。"),
        (
            "Can we reuse the price ceiling from {x} on a new search for {y}?",
            "能拿{x}的最高价格再来看一下{y}吗？",
        ),
        ("The last price ceiling I put on {x} now applies to {y}.", "上次给{x}定的上限现在也用到{y}上。"),
    ),
    (
        (
            "Go back to {x}, but switch the allowance to what I left for {y}.",
            "再找先前的{x}，预算改成当时留给{y}的。",
        ),
        (
            "The new category is {x}. Use only what I had set aside for {y}.",
            "这次要找的是{x}，按上次给{y}留的金额查。",
        ),
        ("I want {x} at the price ceiling you used to find {y}.", "要{x}，价格限制照之前找{y}那次来。"),
        ("Reopen {x} using only the revised spending limit of {y}.", "切回{x}，只复制{y}最新的限价。"),
        (
            "Pull up {x} please with the same allowance I last applied to {y}.",
            "我要查{x}，用最近一次给{y}定的预算。",
        ),
    ),
)
STOCK_CHANGES = {
    "require": (
        (" Stick to the available stock.", "加一个条件，得是现货。"),
        (" Please limit results to what's on hand.", "另加一条库存得充足。"),
        (" Add an in-stock restriction.", "这回加上有货这点。"),
        (" Available to ship immediately please.", "这回只看现成的货。"),
    ),
    "keep": (
        (" Also keep its original availability constraint.", "原先的现货要求要留着。"),
        (" Bring its previous stock rule too.", "还有，把那次的库存条件也带过来。"),
        (" Preserve the stock filter it had.", "当时的有货筛选还算。"),
    ),
    "release": (
        (" Even if they're out of stock.", "没有货也列在这里吧。"),
        (" Please don't limit the results to available stock.", "库存别跟过来。"),
        (" Stock is optional.", "不再有库存限制。"),
        (" Allow unavailable items too.", "没现货的这次也行。"),
    ),
}


def ownership(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        x, y = rng.sample(names, 2)
        n = str(rng.randrange(39, 203))
        slots = {"x": x[1:], "y": y[1:], "price": fill(rng.choice(LIMIT), n=(n, n))}
        flag = ("require", "keep", "release", "other", "require", "release")[i % 6]
        ending = rng.choice(STOCK[flag] + STOCK_CHANGES[flag]) if flag != "other" else ("", "")
        for location, patterns in (
            ("own_price", SAVED_PRICES),
            ("active_price", FROM_HERE),
            ("restore", SAVED_FILTERS),
            ("restore", REVISE),
            ("first_price", OWNERS[0]),
            ("last_price", OWNERS[1]),
        ):
            core = fill(rng.choice(patterns), **slots)
            yield from emit(mode, combine(core, ending), location, stock=flag)
        start = fill(rng.choice(RESET), **slots)
        if flag != "keep":
            yield from emit(mode, combine(start, ending), "reset", stock=flag)


# A mention outside the shopping instruction can be context. Keep
# separate negative examples where an earlier sentence is binding.
SCENES = (
    ("My team wears {color} on stage.", "我们队上台时穿的是{color}。"),
    ("I illustrate children's books in {color} ink.", "我用{color}的墨水给童书画插图。"),
    ("I spend my weekends repairing {color} bicycles.", "我周末专门修{color}的单车。"),
    ("Our dance floor has {color} lights.", "演出场地的灯光是{color}的。"),
    ("I commute on a {color} bus.", "我上班坐{color}的公交车。"),
    ("I painted my stall {color} for an exhibition.", "我给展位刷了层{color}的漆。"),
    ("My job is to photograph {y} for an exhibition.", "我的工作是给展出的{y}拍照。"),
    ("I already have a full drawer of {y}.", "我已经有一抽屉{y}了。"),
    ("I wear {y} during the week.", "平时工作的时候我会穿戴{y}。"),
    ("My day job involves packaging {y}.", "平时我主要负责给{y}打包。"),
    ("We just finished designing the {y} for our club.", "俱乐部的{y}我们已经设计完了。"),
    ("My neighbour collects {color} {y}.", "我邻居喜欢收藏{color}的{y}。"),
)
BINDING = (
    ("I'm specifically looking for {color} ones.", "我这回就想买{color}的。"),
    ("I only wear {color}.", "我只穿{color}的。"),
    ("The color has to be {color}.", "颜色必须是{color}。"),
    ("I'm shopping for a {color} outfit.", "我想买一套{color}的搭配。"),
    ("Please leave out {color} items.", "别给我找{color}的。"),
    ("I'd like the same color as my {color} {y}.", "我想要跟之前的{color}{y}同款颜色。"),
    ("My favorite color is {color}.", "我最喜欢的颜色是{color}。"),
)
COLORS = (
    ("black", "黑色"),
    ("white", "白色"),
    ("green", "绿色"),
    ("red", "红色"),
    ("yellow", "黄色"),
    ("grey", "灰色"),
    ("purple", "紫色"),
    ("blue", "蓝色"),
)


def modifiers(rng, count):
    names = articles()
    for _ in range(count):
        x, y = rng.sample(names, 2)
        n = str(rng.randrange(33, 202))
        fields = {
            "x": x[1:],
            "y": y[1:],
            "price": fill(rng.choice(LIMIT), n=(n, n)),
            "color": rng.choice(COLORS),
        }
        mode = rng.choice(("start", *MODES))
        stocked = rng.choice((True, False))
        ask = fill(rng.choice(STOCKED if stocked else SEARCH), **fields)
        for label, entries in (("separate", SCENES), ("search", BINDING)):
            lead = fill(rng.choice(entries), **fields)
            yield from emit(
                mode, combine(lead, (" ", ""), ask), label, stock="require" if stocked else "other"
            )


# Each row names the same two categories in the same order. Only the
# relation between them changes. Column 1 uses x's budget, column 2 uses y's.
DIRECTION_PAIRS = (
    (
        ("Apply my {x} {limit} to {y} for this search.", "将{x}的{limit}应用在{y}上搜一遍。"),
        ("Apply to my {x} search the {limit} from {y}.", "继续逛{x}，拿{y}的{limit}用一下。"),
    ),
    (
        (
            "Adopt the {x} {limit} in place of the old one on {y}.",
            "套用{x}的{limit}，替换{y}那边的，查一下。",
        ),
        (
            "Change the {x} {limit} to equal the one I gave for {y}.",
            "{x}这次的{limit}改成我给{y}的那个，搜一下。",
        ),
    ),
    (
        ("Apply the {limit} for {x} to my next search for {y}.", "把我选{x}的{limit}用在下面要找的{y}上。"),
        ("Apply to {x} the {limit} I had when shopping for {y}.", "给{x}套用之前买{y}的{limit}。"),
    ),
    (
        (
            "I wrote down a {limit} for {x}. Would it work on {y} too?",
            "搜{x}时记的{limit}，能拿来挑{y}吗？",
        ),
        (
            "Please replace the {limit} for {x} with the one from {y}.",
            "原本{x}的{limit}改成当时给{y}的那个。",
        ),
    ),
    (
        (
            "Using the {limit} on {x}, override the one saved for {y}.",
            "拿{x}的{limit}覆盖{y}现在用的，找找看。",
        ),
        (
            "Override the {limit} on {x} using the one saved for {y}.",
            "重搜{x}，它的{limit}要让位给{y}原来的。",
        ),
    ),
    (
        ("The {limit} I entered for {x} can go on {y} instead.", "在{x}那里填的{limit}转到{y}那边吧。"),
        (
            "The {limit} for {x} should come from what I entered for {y}.",
            "{x}那边的{limit}得用我上次填给{y}的。",
        ),
    ),
    (
        ("Move the {limit} from {x} over to {y}.", "把{limit}从{x}那栏复制给{y}。"),
        ("Move the {limit} to {x} from {y}.", "把{limit}转到{x}，从{y}那边拿。"),
    ),
    (
        (
            "Set the {limit} we used with {x} as the new one for {y}.",
            "之前查{x}时用的{limit}，就按那个给我查{y}。",
        ),
        (
            "Set the {limit} we used with {x} to match my last one for {y}.",
            "把{x}的{limit}设成和{y}以前一样，再查。",
        ),
    ),
    (
        (
            "Let the last {x} {limit} replace what I had for {y}.",
            "让{x}的{limit}取代当时为{y}设的，看看有啥。",
        ),
        ("Let the last {x} search borrow the {limit} from {y}.", "把{x}再找一遍，借用一下{y}的{limit}。"),
    ),
    (
        ("All I need from {x} is the {limit}. Now show {y}.", "{x}那边我就要{limit}这一条，拿来搜{y}。"),
        (
            "All I need for {x} is the {limit} I gave you for {y}.",
            "只按我之前的价格来找{x}，用{y}的{limit}。",
        ),
    ),
)
VALUE_NAMES = (
    ("updated price range", "修改后的价格范围"),
    ("price cap", "最高价"),
    ("latest allowance", "最近的额度"),
    ("revised budget", "新预算"),
    ("upper limit", "金额上限"),
    ("new spending limit", "改过的限额"),
)
INVENTORY = {
    "release": (
        (" These don't have to be available.", "没货也行，不加库存条件。"),
        (" You can include sold-out ones.", "请别额外筛库存。"),
        (" They need not be in stock for this.", "现货要求这次不用了。"),
        (" Do this without filtering by availability.", "无需再查库存。"),
    ),
    "require": (
        (" Exclude any that are out of stock.", "断货的先别列出来。"),
        (" Only include ones ready to ship.", "只列能立即发货的现货商品。"),
        (" I care about availability this time.", "这里我要有库存的。"),
    ),
}


def direction_contrasts(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        x, y = rng.sample(names, 2)
        limit = rng.choice(VALUE_NAMES)
        # Vary the inventory slot independently of the choice of source.
        flag = ("other", "release", "require", "other", "keep")[i % 5]
        stock = rng.choice(STOCK_CHANGES[flag] + INVENTORY.get(flag, ())) if flag != "other" else ("", "")
        forms = rng.choice(DIRECTION_PAIRS)
        for label, form in zip(("first_price", "last_price"), forms, strict=True):
            query = fill(form, x=x[1:], y=y[1:], limit=limit)
            yield from emit(mode, combine(query, stock), label, stock=flag)


# The destination and the inspection are independent labels. Include lists
# already loaded after a turn, which can still be described as "new".
PAGE_STATUS = (
    (
        ("That next page is open now. ", "下一页我已经看到了，"),
        ("Open that next page now. ", "现在帮我翻到下一页，"),
    ),
    (
        ("On the page you just brought up, ", "刚打开的这页上，"),
        ("On the page after the one you just brought up, ", "刚打开这页之后的那页，"),
    ),
    (
        ("On the new page that's on my screen, ", "屏幕上的新一批，"),
        ("On the page after this one, ", "接着换一批，再"),
    ),
    (
        ("Of the results loaded when we turned the page, ", "刚翻过来这里的结果里，"),
        ("Turn the page once more and ", "再往后翻一屏，然后"),
    ),
    (
        ("Now that I can see the next results for {x}, ", "现在{x}的下一批已经在眼前了，"),
        ("I want to see the next results for {x}. ", "我想让你继续给{x}翻页，"),
    ),
)
# Keep direct choices and explicit first steps separate even in compact
# wording. Use both word orders for comparative adjectives.
STEPS = (
    (
        ("given {p}, {choice}", "{p}当中，{choice}"),
        ("start with a comparison of {p}, then {choice}", "先比比{p}，再{choice}"),
    ),
    (
        ("for {p}, just {choice}", "{p}请直接{choice}"),
        ("for {p}, put their specs side by side before you {choice}", "{p}先放一起比一下，然后{choice}"),
    ),
    (
        ("consider {p} and simply {choice}", "从{p}里{choice}"),
        ("compare {p} for me and then {choice}", "给我比一下{p}，比过再{choice}"),
    ),
    (
        ("looking at {p}, {choice}", "看{p}，麻烦你{choice}"),
        ("once you've contrasted {p}, {choice}", "把{p}比较完之后，麻烦你{choice}"),
    ),
)
CENTERS = (
    ("the {item} with an option on either side", "被其他两个夹在中间的那{u}"),
    ("the {item} between its two neighbors", "被两边夹着的那{u}"),
    ("the {item} flanked by the others", "两边都有别的商品的那个"),
    ("the {item} in the middle slot", "夹在另外两{u}当中的那{u}"),
    ("the {item} halfway between the first and last", "最前和最后当中的那{u}"),
    ("the {item} flanked on both sides", "中间夹着的这个"),
)


def page_contrasts(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        _, en, zh = rng.choice(names)
        item = en.removesuffix("s") if i % 2 else rng.choice(ITEMS)
        slots = {"item": (item, ""), "items": (en, ""), "x": (en, zh), "u": ("", rng.choice(UNITS))}
        first, last, group = pair(rng, slots, i)
        goal = rng.choice(tuple(PREFERENCES))
        choice = fill(rng.choice(PREFERENCES[goal]), **slots)
        simple, chain = rng.choice(STEPS)
        loaded, future = rng.choice(PAGE_STATUS)
        body = fill(rng.choice(COMPARISONS), p=group)
        for loc, prefix in (("visible", loaded), ("next", future)):
            intro = fill(prefix, **slots)
            yield from emit(mode, combine(intro, body), loc, "compare", left=first, right=last)
            step, form = ("direct", simple) if i % 2 else ("compare", chain)
            text = combine(intro, fill(form, p=group, choice=choice))
            yield from emit(mode, text, loc, goal, step, left=first, right=last)
        # Change only the ordering of the two operations on a visible list.
        for step, form in (("direct", simple), ("compare", chain)):
            text = fill(form, p=group, choice=choice)
            yield from emit(mode, text, "visible", goal, step, left=first, right=last)
        center = fill(rng.choice(CENTERS), **slots)
        text = fill(rng.choice(DESCRIPTIONS), p=center, **slots)
        yield from emit(mode, text, "visible", "details", left="middle")


# Minimal pairs distinguish the history of a category from that of a
# decision on its products. A previous price and a price-based choice have
# different effects on the search.
REPEATS = (
    (
        (
            "Use the first criterion we tried on {x} to decide: {p}.",
            "在{p}里面按照头一次选{x}的依据替我决定。",
        ),
        (
            "Use the latest criterion we tried on {x} to decide: {p}.",
            "在{p}里面按照上一次选{x}的依据替我决定。",
        ),
    ),
    (
        ("Of {p}, pick by the very first priority I mentioned.", "在{p}之中拿我一开始的偏好来选。"),
        ("Of {p}, pick by the most recent priority I mentioned.", "在{p}之中拿我最近说的偏好来选。"),
    ),
    (
        ("Decide between {p} using the original standard for {x}.", "{p}，就按最早决定{x}的规矩挑吧。"),
        ("Decide between {p} using the current standard for {x}.", "{p}，就按上次决定{x}的规矩挑吧。"),
    ),
    (
        (
            "Go back to how we first chose among {x}. Which of {p}?",
            "参考第一次选{x}的标准，{p}建议买哪个？",
        ),
        ("Go back to how we last chose among {x}. Which of {p}?", "参考前一次选{x}的标准，{p}建议买哪个？"),
    ),
)
FIELDS = (
    (
        (
            "Can we look at {x} again? Keep the last budget and everything else.",
            "再查一回{x}吧，按先前最后说好的预算和全部条件。",
        ),
        (
            "Can we look at {x} again? Keep the last budget and nothing else.",
            "再查一回{x}吧，最后说的预算要，其他不要。",
        ),
    ),
    (
        (
            "Reopen {x} with the last price limit and the rest of the filters intact.",
            "拿上回查{x}时的条件原样再搜一次，包含上次的限价。",
        ),
        (
            "Reopen {x} with the last price limit and the rest of the filters removed.",
            "拿上回查{x}时的限价再搜一次，其他条件去掉。",
        ),
    ),
    (
        (
            "Try {x} again under the previous terms including the spending cap.",
            "回去看{x}吧，价格上限和之前所有的要求都不改。",
        ),
        (
            "Try {x} again under the previous cap, ignoring all other conditions.",
            "回去看{x}吧，上限不要改，之前别的要求全取消。",
        ),
    ),
)


def history_contrasts(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        _, en, zh = rng.choice(names)
        slots = {
            "x": (en, zh),
            "item": (rng.choice(ITEMS), ""),
            "items": (en, ""),
            "u": ("", rng.choice(UNITS)),
        }
        first, last, group = pair(rng, slots, i)
        choices = rng.choice(REPEATS)
        for goal, pattern in zip(("initial", "prior"), choices, strict=True):
            text = fill(pattern, p=group, **slots)
            yield from emit(mode, text, "visible", goal, "direct", left=first, right=last)
        if i % 2:
            forms = rng.choice(FIELDS)
            for label, pattern in zip(("restore", "own_price"), forms, strict=True):
                yield from emit(mode, fill(pattern, **slots), label)
        else:
            for goal, pattern in (
                (
                    "rating",
                    (
                        "Of {p}, choose whoever has comparatively higher ratings.",
                        "{p}里帮我挑评分比较高的。",
                    ),
                ),
                (
                    "price",
                    ("Of {p}, choose whichever costs comparatively less.", "{p}里帮我挑价格比较低的。"),
                ),
            ):
                text = fill(pattern, p=group)
                yield from emit(mode, text, "visible", goal, "direct", left=first, right=last)


def groups():
    # A separate batch per addition preserves the checksums of earlier
    # token shards. Labels and coordinates always come from the current generator.
    rng = Random(810731)
    yield "grounding", (*cards(rng, 1710), *filters(rng, 696), *interruptions(rng))
    yield "page_contrasts", browsing(Random(32819), 523)
    yield "owner_contrasts", ownership(Random(65343), 422)
    yield "modifier_contrasts", modifiers(Random(31587), 424)
    yield "transfer_relations", direction_contrasts(Random(76208), 807)
    yield "page_status", page_contrasts(Random(74132), 361)
    yield "priority_time", history_contrasts(Random(328706), 304)


def examples():
    for _, batch in groups():
        yield from batch


def dataset(sources=None):
    batches, labels = [], {}
    for name, batch in groups() if sources is None else sources:
        rows = []
        for row in batch:
            key = prompt(row.state, row.message)
            values = [
                classes.index(value) for classes, value in zip(HEADS.values(), row.labels, strict=True)
            ]
            item = ([(0, len(row.message), 0)], values)
            if labels.setdefault(key, item) != item:
                raise ValueError(f"Conflicting labels for {row.message!r}")
            rows.append((row, None))
        batches.append((name, rows))
    return batches, labels
