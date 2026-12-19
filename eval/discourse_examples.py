"""Disentangle recency, relative positions and the direction of a transfer.

Each contrast shares names and state. The extra span readout learns a single
score for each candidate noun. It has no access to the amount or the answer
in a saved topic. All examples use the original 18 training categories.
"""

from random import Random

from backend.constraints import CatalogVocabulary
from backend.context_policy import named_spans
from backend.embeddings import load_catalog
from backend.qwen_policy import prompt

from . import pointer_examples as base
from .context_examples import combine, fill
from .intent_examples import articles
from .pointer_examples import emit
from .transition_examples import MODES

# Keep the noun order fixed while the owner of the limit changes.
MOVES = (
    (
        (
            "From the {x} results take the {p}. Look up {y} at that level.",
            "从之前查{x}的记录拿到{p}，再按它筛{y}。",
        ),
        (
            "For the {x} results change the {p}. Use the level set for {y}.",
            "再筛{x}，它的{p}改用之前查{y}时设定的那个。",
        ),
    ),
    (
        (
            "I need the {p} we agreed upon for {x}. Spend that on {y} instead.",
            "之前为{x}说好的{p}派上用场了，用来挑{y}吧。",
        ),
        (
            "I need to update the {p} for {x}. Use what we agreed upon for {y}.",
            "先前为{x}说好的{p}要改一下，换成挑{y}那次的。",
        ),
    ),
    (
        ("Go by the {p} on {x} and pull up the matching {y}.", "对照{x}调整后的{p}，看看有哪些符合的{y}。"),
        ("Pull up {x} and go by the {p} on {y} for those.", "查一下{x}，对照{y}调整后的{p}。"),
    ),
    (
        ("Treat the {p} for {x} as what I can spend on {y}.", "把{x}最终定的{p}拿来当作买{y}的限额。"),
        ("Find {x} using the {p} that applied when we looked at {y}.", "买{x}改按先前留给{y}的{p}来挑。"),
    ),
    (
        (
            "Use the {p} I put in for {x}. What are my options for {y}?",
            "我在{x}那儿填的{p}，能用来看看{y}有哪些可选吗？",
        ),
        (
            "What are my options for {x}? Use the {p} I put in for {y}.",
            "查查{x}有哪些可选，拿我在{y}那儿填的{p}来用。",
        ),
    ),
    (
        ("Let's put that last {x} {p} towards {y} instead.", "{x}的{p}改拿来找{y}，重新搜一下。"),
        (
            "Let's switch that last {x} {p} over to the one we set on {y}.",
            "{x}改按{y}的{p}重找，之前的不要了。",
        ),
    ),
    (
        (
            "We settled on the {p} for {x}. Search for some {y} with that.",
            "看{x}最后敲定的{p}，现在就按这个找{y}。",
        ),
        ("For {x} search with the {p} we settled on for {y}.", "再找{x}，用我们看{y}时敲定的{p}。"),
    ),
    (
        (
            "Take what I gave you for the {x} {p} and try it with {y}.",
            "取出{x}的{p}当参考，给我列符合要求的{y}。",
        ),
        ("Retry {x} and take what I gave you for the {y} {p}.", "重新列一批{x}，{p}就取{y}那一笔。"),
    ),
    (
        (
            "Please copy the {p} from my search for {x} into a search for {y}.",
            "请复制{x}那条{p}到{y}，看看搜得到哪些。",
        ),
        (
            "Please copy the {p} into my search for {x} from my search for {y}.",
            "请重查{x}，把{y}那组的{p}复制过来。",
        ),
    ),
    (
        (
            "Leave {x} for later. I'm after {y} at the same {p}.",
            "先不看{x}了，换一批{y}，{p}对齐前面那一类。",
        ),
        (
            "Get me some {x} now. Use the same {p} as for {y} earlier.",
            "改看{x}吧，{p}按刚调过的{y}的来算。",
        ),
    ),
    (
        ("Match the {p} from {x} when looking at {y}.", "参照{x}的{p}，替我重新查查{y}。"),
        ("Match the {p} on {x} to the one from {y}.", "替我重新查查{x}，参照{y}的{p}。"),
    ),
    (
        ("What would that final {p} for {x} get me in {y}?", "{x}最后的{p}可以拿来挑哪些{y}？"),
        ("Could I have {x} again, this time with the final {p} for {y}?", "重新挑{x}就按{y}最新那条{p}。"),
    ),
)
LIMITS = base.VALUE_NAMES + (
    ("maximum price", "上限"),
    ("ceiling", "限价"),
    ("latest budget", "预算"),
    ("agreed spending cap", "价格限制"),
    ("price limit", "金额限制"),
    ("budget", "最高价"),
    ("last revised amount", "改过的预算"),
    ("budget limit", "定好的限额"),
)
STOCK = {
    "require": (
        (" It has to be on hand.", "缺货的就别推荐了。"),
        (" Only if it's in stock.", "限定现货。"),
        (" Make sure they're available now.", "这次只能选有货的。"),
        (" Ready to ship only.", "库存要有。"),
        (" Hide products you don't have in stock.", "不接受没货的。"),
    ),
    "release": (
        (" No need to carry over the availability condition.", "不用附带库存要求。"),
        (" It's fine to list sold out items as well.", "没货的款也能列。"),
        (" Don't apply the in-stock restriction.", "现货筛选不用带上。"),
        (" Leave any restriction on stock behind.", "库存这条不要带过来。"),
        (" Don't carry that stock restriction forward.", "取消对现货的限制。"),
        (" Include options that are unavailable too.", "不用再筛有货的。"),
        (" I'm fine with out of stock results.", "现货这条就不需要了。"),
    ),
    "keep": (
        (" Keep the earlier availability filter alongside it.", "库存条件要一并套用。"),
        (" The stock restriction moves as well.", "有货要求也要保留。"),
        (" Bring over the stock requirement too.", "还有之前的库存限制也得带着。"),
        (" Transfer the stock condition without changing it.", "现货限制也跟过去。"),
    ),
    "other": (("", ""),),
}


def transfers(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        a, b = rng.sample(names, 2)
        limit = rng.choice(LIMITS)
        flag = ("require", "release", "other", "other", "release", "keep")[i % 6]
        ending = rng.choice(STOCK[flag])
        for place, template in zip(("first_price", "last_price"), rng.choice(MOVES), strict=True):
            text = fill(template, x=a[1:], y=b[1:], p=limit)
            yield from emit(mode, combine(text, ending), place, stock=flag)


# Change the event time and keep both card coordinates exactly fixed.
WHEN = (
    (
        ("Use the reasoning behind my first {item} decision.", "用我最早一次挑{x}的理由。"),
        ("Use the reasoning behind my last {item} decision.", "用我最近一次挑{x}的理由。"),
    ),
    (
        ("I want to go by my first-ever choice for {x}.", "还是照我开头选{x}的偏好吧。"),
        ("I want to go by the last choice I made for {x}.", "还是照我近期选{x}的偏好吧。"),
    ),
    (
        ("Apply the basis of my initial pick here.", "请利用我头回做选择的标准。"),
        ("Apply the basis of my latest pick here.", "请利用我上回做选择的标准。"),
    ),
    (
        ("Stick to how I chose when we started.", "按最初给我拿主意时的规则。"),
        ("Stick to how I chose on the last occasion.", "按不久前给我拿主意时的规则。"),
    ),
    (
        ("Remember what mattered to me at first.", "参考我刚开始做决定的标准。"),
        ("Remember what mattered to me last time.", "参考我上次做决定的标准。"),
    ),
    (
        ("Follow the very first criterion I used for {x}.", "按照最初买{x}的原则。"),
        ("Follow the criterion I last used for {x}.", "按照后来买{x}用的原则。"),
    ),
    (
        ("Use the approach from our first {item} comparison.", "按第一回选{x}时优先考虑的那项。"),
        ("Use the approach from our last {item} comparison.", "按上一回选{x}时优先考虑的那项。"),
    ),
    (
        ("Default to the preference from the start of this search.", "用从一开始就说过的决策依据。"),
        ("Default to the preference at the end of that search.", "用最后留下的决策依据。"),
    ),
)
WHICH = (
    ("{when} Please settle it between {p}.", "{when}从{p}当中定一个。"),
    ("{p}. Pick one for me. {when}", "{p}你帮我挑一下。{when}"),
    ("Choose between {p}. {when}", "替我选一下{p}中的一个。{when}"),
    ("{when} Which would you recommend out of {p}?", "{when}{p}你建议选哪个？"),
    ("{when} Make the call on {p}.", "{when}{p}请挑一件。"),
)
# No cardinals can be treated as page membership without binding them
# to the visible list. Opposite orders of the same two cards are distinct.
PAIRS = (
    ("last", "first", ("the closing and opening {items}", "收尾和排头的那两{u}")),
    ("first", "last", ("the opening and closing {items}", "排头和收尾的那两{u}")),
    ("first", "last", ("the first {item} and the closing one", "首{u}跟末{u}")),
    ("last", "first", ("the final {item} and the opening one", "末{u}和首{u}")),
    ("first", "last", ("the {item} up front and the one at the end", "头尾的两{u}")),
    ("last", "first", ("the {item} at the end and the one up front", "末位与第一{u}")),
    ("last", "middle", ("the bottom {item} and the central one", "最下面与正中间这{u}")),
    ("middle", "last", ("the central {item} and the bottom one", "当中这个跟最底下那个")),
    ("middle", "first", ("the centre and opening entries", "正中这{u}和头一{u}")),
    ("third", "first", ("the third {item} and the opening one", "排第三的和排在开头的")),
    ("first", "third", ("the opening {item} and the third one", "排在开头的和排第三的")),
    ("last", "penultimate", ("the last two, last one first", "末尾两{u}倒着看")),
    ("last", "penultimate", ("the two at the end in reverse", "最后两{u}从下往上数")),
    ("second", "first", ("the two at the top in reverse", "头两{u}从第二{u}开始")),
    ("first", "second", ("the two leading entries", "最开头的两{u}")),
    ("second", "third", ("the two after the first {item}", "第一{u}之后的两{u}")),
    ("penultimate", "last", ("the two trailing {items}", "排在后头的两{u}")),
)
MOTIVES = {
    "price": (
        ("the better deal on price", "标价更低的"),
        ("the lighter bill", "能省下一些钱的"),
        ("the one with a smaller price tag", "更划算的"),
        ("whichever saves me more money", "省钱的"),
        ("the more affordable one", "花钱少的"),
        ("whoever wins on low cost", "价钱更实惠的"),
        ("whatever is cheaper to buy", "对钱包友好的"),
    ),
    "rating": (
        ("the higher score", "评分更高的"),
        ("the better customer rating", "买家打分高的"),
        ("the one with the higher star count", "星数更多的"),
        ("whichever reviewers rate higher", "顾客评价好的"),
        ("the winner on ratings", "用户给分占优的"),
        ("the one that gets more stars", "星级更高的"),
        ("the higher rated entry", "口碑分较好的"),
    ),
}


def fields(rng, names):
    _, en, zh = rng.choice(names)
    return {
        "item": (en.removesuffix("s"), ""),
        "items": (en, ""),
        "x": (en, zh),
        "u": ("", rng.choice(base.UNITS)),
    }


def preference_time(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        slots = fields(rng, names)
        a, b, p = base.pair(rng, slots, i)
        template = rng.choice(WHICH)
        for goal, phrase in zip(("initial", "prior"), rng.choice(WHEN), strict=True):
            text = fill(template, p=p, when=fill(phrase, **slots))
            yield from emit(mode, text, "visible", goal, "direct", left=a, right=b)


PAGES = (
    (("Use this same page. ", "还是眼前这页，"), ("Go one more page. ", "把页往后翻一次，")),
    (
        ("Use the batch you just gave me. ", "刚才列的这批里，"),
        ("Skip this batch and look ahead. ", "跳过当前这批看后面那页，"),
    ),
    (
        ("On that page you brought up, ", "已翻出的这一页，"),
        ("Once you've gone a page further, ", "再向后翻一页后，"),
    ),
    (
        ("Here on the page we're on, ", "就现在陈列的这些，"),
        ("On the page that follows this one, ", "在接着要翻的那一页里，"),
    ),
    (
        ("With the last page still showing, ", "在还显示着的那页里，"),
        ("With the next page loaded instead, ", "换成下一批之后，"),
    ),
    (
        ("Consider the new page that's open now. ", "只看当前打开的新页面，"),
        ("Turn to another page first. ", "先换到新页面，"),
    ),
)
CHOOSE = (
    (
        ("Of {p} pick {m}.", "{p}谁更好？帮我选{m}。"),
        ("Compare {p} and then pick {m}.", "{p}比较以后帮我选{m}。"),
    ),
    (
        ("I'd like another pick, {m} among {p}.", "{p}按这个再选一次，要{m}。"),
        ("I'd like another comparison of {p}, then pick {m}.", "{p}先给我再比对一次，比完选{m}。"),
    ),
    (
        ("From {p}, I'd opt for {m}. Which is it?", "{p}我想挑{m}。"),
        ("Show me the differences between {p} and opt for {m}.", "{p}列出差别再挑{m}。"),
    ),
    (
        ("Decide between {p}. Go with {m}.", "{p}里请替我定{m}。"),
        ("Lay out {p} side by side before deciding. Go with {m}.", "{p}并排比较一遍，选出{m}。"),
    ),
    (
        ("Give me {m} out of {p}.", "要{m}，只从{p}里面挑。"),
        ("One more comparison of {p} followed by your pick for {m}.", "{p}仔细对比完了，留下{m}。"),
    ),
)
EXTRA = (
    ("another look at the description of {p}", "还在这个页面，细看一下{p}"),
    ("tell me more about {p} in these results", "给我仔细介绍眼前的{p}"),
    ("one more detail check on {p}", "{p}能再展开看下信息吗"),
    ("show the information for {p} once more", "就列表里这个{p}请补充一下详细信息"),
)


def page_focus(rng, count):
    names = articles()
    for i in range(count):
        slots = fields(rng, names)
        mode = rng.choice(MODES)
        if i % 3:
            a, b, raw = rng.choice(PAIRS)
            pair = fill(raw, **slots)
        else:
            a, b, pair = base.pair(rng, slots, i)
        templates = rng.choice(CHOOSE)
        goal = rng.choice(("price", "rating"))
        phrase = rng.choice(MOTIVES[goal])
        simple, compound = (fill(form, p=pair, m=phrase) for form in templates)
        yield from emit(mode, simple, "visible", goal, "direct", left=a, right=b)
        yield from emit(mode, compound, "visible", goal, "compare", left=a, right=b)
        if i % 2:
            compare = fill(rng.choice(base.COMPARISONS), p=pair)
            for location, start in zip(("visible", "next"), rng.choice(PAGES), strict=True):
                yield from emit(mode, combine(start, compare), location, "compare", left=a, right=b)
                step, action = ("direct", simple) if i % 4 == 1 else ("compare", compound)
                yield from emit(mode, combine(start, action), location, goal, step, left=a, right=b)
        else:
            point = rng.choice(("first", "second", "third", "last", "middle"))
            yield from emit(
                mode,
                fill(rng.choice(EXTRA), p=base.point(rng, point, slots)),
                "visible",
                "details",
                left=point,
            )


# A price can stand on its own in a different category, amend a stored
# query or set the active budget. Only an explicit return reuses filters.
LISTS = (
    ("For the same event, what could I get in {x} {p}?", "同个场合再找{x}，{p}。"),
    ("One more thing for this trip. Show {x} {p}.", "出行还想买另一件东西，找{x}，{p}。"),
    ("Next, {x}. Keep it {p} for those please.", "接下来是{x}，这次专门看{p}的。"),
    ("While I'm here, any {x} {p}?", "再单独看看{x}里面{p}的有哪些。"),
    ("Could I get a list of {x} for this too? {p}.", "还要顺便看{x}，单价{p}。"),
    ("Now for a different list, {x} {p}.", "另一项请找{p}的{x}。"),
)
AGAIN = (
    ("Find {x} again the way we had it when I changed the limit.", "我之前改完价的{x}，按那套条件查回来。"),
    ("Would you load my revised {x} results with all filters saved?", "照之前改好的每一条要求搜{x}吧。"),
    (
        "Return to the {x} we left earlier, no changes to price or stock.",
        "回去看看{x}原来的要求，价格库存都不改。",
    ),
    (
        "One more look at {x} please, following the last requirements I gave.",
        "再搜一遍{x}，条件跟当时讲好的一样。",
    ),
    (
        "I meant the {x} options from before. Could we run that search again?",
        "再调出那次{x}的查询，要求就按那时候的。",
    ),
    (
        "Look for {x} using my earlier filters without changing a thing.",
        "{x}再找一回吧，我之前定下的要求都留着。",
    ),
)
STAY = (
    ("Leave the budget as it is.", "预算继续保持不变。"),
    ("Don't touch the price limit.", "价格条件不用动。"),
    ("I want those same prices.", "价钱别变。"),
    ("No change to the ceiling.", "限价放着别动。"),
)


def list_changes(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        slots = fields(rng, names)
        amount = str(rng.randint(57, 195))
        price = fill(rng.choice(base.LIMIT), n=(amount, amount))
        text = fill(rng.choice(LISTS), p=price, **slots)
        flag = ("other", "release", "require")[i % 3]
        yield from emit(mode, combine(text, rng.choice(STOCK[flag])), "search", stock=flag)
        yield from emit(mode, fill(rng.choice(AGAIN), **slots), "restore")
        if i % 2:
            stay = rng.choice(STAY)
            for flag in ("release", "require", "keep"):
                yield from emit(mode, combine(stay, rng.choice(STOCK[flag])), "search", stock=flag)
        else:
            for loc, phrases in (("own_price", base.SAVED_PRICES), ("active_price", base.FROM_HERE)):
                yield from emit(
                    mode,
                    combine(fill(rng.choice(phrases), **slots), rng.choice(STOCK["release"])),
                    loc,
                    stock="release",
                )


# Repetition may apply to the decision, the comparison or the page.
# Use identical card coordinates across page destinations. None of the
# references identify an answer before the chosen page has been fetched.
DESTINATIONS = (
    (
        ("Keep the page in front of us. ", "停留在正显示的这一页，"),
        ("Move forward one page for me. ", "请往后再翻一页，"),
    ),
    (
        ("Here on this screen, ", "就在现在的页面里，"),
        ("On the following screen, ", "等到了后一个页面再来，"),
    ),
    (
        ("From the page we just turned to, ", "刚换过来的这页，"),
        ("Go ahead to the next group of results. ", "再给一组后面的结果，"),
    ),
    (("No need to move on. ", "不要再翻了，"), ("Time for the next page. ", "现在该到下一批了，")),
    (
        ("For the freshly displayed results, ", "仍然用最新显示出来的页面，"),
        ("After paging forward again, ", "换到再后一页，"),
    ),
)
REPEATS = (
    ("I'd like a second opinion on {p}. Please pick {m}.", "{p}我还要个建议，还是帮我挑{m}。"),
    ("Give me one more recommendation from {p} based on {m}.", "再替我从{p}里面定一下，要{m}。"),
    ("Could you make a new choice between {p}, favouring {m}?", "重新在{p}之间做决定，以{m}为准。"),
    ("Of {p}, I need another suggestion. Which is {m}?", "{p}里再推荐一个，哪个是{m}？"),
    ("For a further recommendation, consider {p} and take {m}.", "还想听下你的看法，{p}就留{m}吧。"),
    ("Another vote please, {m} out of {p}.", "再投一票给{p}里的{m}。"),
)
ELABORATE = (
    ("Could you give some more information on {p}?", "我还想知道{p}的其他信息。"),
    ("Let's get a little more detail on {p}.", "{p}的具体情况多讲一点。"),
    ("I'd like to read more about {p}, please.", "想再读一遍{p}的资料。"),
    ("One more thing, can I see the full description for {p}?", "还有，能再看一下{p}的产品说明吗？"),
    ("Tell me more about the particular features of {p}.", "麻烦多说说{p}的具体特点。"),
)
FRONT = (
    ("first", "second", ("both {items} at the front of the list", "最前排的两{u}")),
    ("first", "second", ("the opening pair of listings", "开头那两{u}")),
    ("first", "second", ("the pair leading the results", "排在前两位的")),
    ("first", "last", ("the {item} in front and the one at the back", "起首和收尾的")),
    ("last", "first", ("the {item} in back and the one out front", "排在最尾的跟开头那{u}")),
    ("first", "last", ("the starting and ending entries", "打头跟殿后的两{u}")),
    ("last", "middle", ("the entry at the foot of the page and the central one", "末尾和居中的")),
)
ECONOMY = (
    ("the one that saves more", "能省更多的"),
    ("whichever leaves more cash in my pocket", "能少掏钱的"),
    ("a lower total", "付得少的"),
    ("the least money spent", "最省开销的"),
    ("the lowest bill at the till", "算下来花得最少的"),
    ("the option that's easier on the budget", "没那么贵的"),
)
SCORES = (
    ("whichever gets the strongest reviews", "评论得分更多的"),
    ("a higher mark from customers", "买家分数占优势的"),
    ("the one people score best", "大家打分高的"),
    ("a better star rating", "星级占优的"),
)


def repeated_actions(rng, count):
    names = articles()
    for i in range(count):
        slots = fields(rng, names)
        mode = rng.choice(MODES)
        dest = rng.choice(DESTINATIONS)
        if i % 3 == 1:
            a, b, raw = rng.choice(FRONT)
            pair = fill(raw, **slots)
        else:
            a, b, pair = base.pair(rng, slots, i)
        actions = []
        if i % 4:
            for goal, extras in (("price", ECONOMY), ("rating", SCORES)):
                motive = rng.choice(extras + MOTIVES[goal])
                choice = fill(rng.choice(REPEATS), p=pair, m=motive)
                actions.append((choice, goal, "direct", a, b))
        else:
            actions.append((fill(rng.choice(base.COMPARISONS), p=pair), "compare", "other", a, b))
        point = rng.choice(("first", "second", "third", "last", "middle"))
        text = fill(rng.choice(ELABORATE), p=base.point(rng, point, slots))
        actions.append((text, "details", "other", point, "none"))
        # Omitting the destination is a reference to the visible results.
        for action, goal, step, left, right in actions:
            for location, prefix in zip(("visible", "next"), dest, strict=True):
                if i % 2 and location == "visible":
                    prefix = ("", "")
                yield from emit(mode, combine(prefix, action), location, goal, step, left=left, right=right)


# Comparing just the scores is different from explicitly requesting a
# comparison and then a selection. Keep the final preference unchanged.
DECISIONS = (
    (
        ("Judging {p} against each other, which is {m}?", "就{p}比一比高低，我想选{m}。"),
        (
            "Give me a comparison chart for {p}, then tell me which is {m}.",
            "请把{p}列出来做个对照，再选{m}。",
        ),
    ),
    (
        ("Between {p}, just decide which is {m}.", "{p}只在一项上比，我要{m}。"),
        ("Line up {p} for a comparison before picking {m}.", "{p}并排列出区别，然后挑出{m}。"),
    ),
    (
        ("Considering {p} in comparison, I want {m}.", "只在{p}之间按{m}选。"),
        (
            "Walk me through a comparison of {p} and then recommend {m}.",
            "把{p}综合对比一遍，再给我推荐{m}。",
        ),
    ),
    (
        ("Which of {p} would you suggest for {m}?", "就比较一项，{p}谁是{m}？给个建议。"),
        (
            "Put {p} alongside each other for me and follow up with a pick for {m}.",
            "请先把{p}并排比一下，再推荐{m}。",
        ),
    ),
    (
        ("I want {m} when weighing {p}.", "我想在{p}里比出{m}。"),
        ("Let me see {p} side by side and then take {m}.", "{p}先让我看个整体对比，最后选{m}。"),
    ),
)


def decision_steps(rng, count):
    names = articles()
    for i in range(count):
        slots = fields(rng, names)
        mode = rng.choice(MODES)
        a, b, pair = base.pair(rng, slots, i)
        frames = rng.choice(DECISIONS)
        for goal, extras in (("price", ECONOMY), ("rating", SCORES)):
            motive = rng.choice(extras + MOTIVES[goal])
            for step, template in zip(("direct", "compare"), frames, strict=True):
                action = fill(template, p=pair, m=motive)
                yield from emit(mode, action, "visible", goal, step, left=a, right=b)


# The same number may be a replacement limit for a category, a limit
# on an unrelated search or a reference to a saved search without an edit.
REVISIONS = (
    (
        ("I also need {x} for the occasion, {p}.", "另外还有{x}也是这次要用的，{p}。"),
        (
            "Bring up my {x} again, leave the amount and availability exactly as set.",
            "帮忙再查一查{x}，金额和库存都照原来那样。",
        ),
    ),
    (
        ("Another item on my list is {x}, {p} please.", "还需要买{x}，单独要求{p}。"),
        (
            "Could we revisit that {x} list with the price and stock settings intact?",
            "重新搜之前那批{x}吧，限价和现货要求保留原样。",
        ),
    ),
    (
        ("I'll need {x} as well. The budget for these is {p}.", "还缺{x}，这项预算另定为{p}。"),
        (
            "Use the latest {x} search again, including my last price and stock details.",
            "让{x}按之前我定好的价格和库存要求再搜一次。",
        ),
    ),
    (
        ("What do you have in {x} for that day, {p}?", "那天还得用到{x}，有哪些{p}的？"),
        (
            "Show the same {x} search, keeping all its own price and stock limits.",
            "回到{x}那次的查询，按它当时的标价要求和库存条件。",
        ),
    ),
)
UNRESTRICTED = (
    (" Please include sold-out styles as well.", "没货的也留着。"),
    (" Without the previous in-stock filter.", "不继承有货条件。"),
    (" Skip its stock requirement.", "不用把库存要求一块带上。"),
    (" Even if some are currently out of stock.", "没有现货的也列出来。"),
    (" No restriction on availability this time.", "现货那条限制先撤掉。"),
)


def saved_settings(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        slots = fields(rng, names)
        amount = str(rng.randint(49, 209))
        price = fill(rng.choice(base.LIMIT), n=(amount, amount))
        new, old = rng.choice(REVISIONS)
        yield from emit(mode, fill(new, p=price, **slots), "search")
        yield from emit(mode, fill(old, **slots), "restore", stock="keep")
        suffix = rng.choice(UNRESTRICTED)
        for loc, templates in (("active_price", base.FROM_HERE), ("own_price", base.SAVED_PRICES)):
            intro = fill(rng.choice(templates), **slots)
            yield from emit(mode, combine(intro, suffix), loc, stock="release")


# A shopper can refer to a page switch in the past or ask for one
# now. Balance them within each task and with the same product nouns.
TIME_OF_PAGE = (
    (
        ("We've already changed pages. ", "页面已经翻过来了，"),
        ("Let's change pages now. ", "现在先把页面翻过去，"),
    ),
    (
        ("Do not go ahead yet. On this page, ", "先不往后翻，这一页上，"),
        ("Go ahead one page, and there ", "往后翻一页，就在那里，"),
    ),
    (
        ("With the new results now on my screen, ", "在刚刚换出的这一组结果里，"),
        ("Bring me another page of results and ", "重新翻到下一组结果，然后，"),
    ),
    (
        ("Stay put on this page of {x}. ", "先别动眼下{x}这一页，"),
        ("Page forward for more {x}. ", "把{x}再向后翻一页，"),
    ),
    (
        ("After that last change of page, I'd like to ", "上回换页之后这些里面，"),
        ("After a further change of page, I'd like to ", "等你再换一页之后，"),
    ),
    (
        ("No more pages for the moment, instead ", "暂时别再翻页，现在请"),
        ("One more page please, and then ", "请你往下多翻一页，之后请"),
    ),
    (
        ("Keep the new batch on screen. ", "正显示着的新一批，就这些，"),
        ("Swap these for the next batch. ", "请换成接下来一批，"),
    ),
    (
        ("Before turning another page of {x}, ", "在翻到下一页{x}以前，"),
        ("Turn another page of {x} before you ", "先翻到下一页{x}再来，"),
    ),
    (
        ("While we are still looking at the current {x} results, ", "还看现在给我的{x}清单，"),
        ("Fetch the results after the current {x} and ", "再看看这批{x}后面一批，请"),
    ),
)
DIFFERENCES = (
    ("Line {a} up with {b}, and afterwards choose {m}.", "先按{a}、{b}的顺序对比，再定{m}。"),
    ("Lay {a} next to {b}, then make a recommendation for {m}.", "把{a}和{b}摆在一块比完了，挑个{m}。"),
    ("Contrast {a} with {b}, and finish by choosing {m}.", "要看到{a}和{b}的差别，再用{m}做决定。"),
    ("Show me how {a} stacks up to {b} before picking {m}.", "想知道{a}与{b}比有何不同，看完请留{m}。"),
    ("Compare {a} to {b}. After that, suggest {m}.", "{a}跟{b}，比完再给建议，我喜欢{m}。"),
)
CRITERIA = (
    ("With {a} up against {b}, which is {m}?", "就{a}和{b}较量一下谁是{m}，替我定一个。"),
    ("Pick {m} for me out of {a} versus {b}.", "在{a}跟{b}中替我挑个{m}。"),
    ("Please settle this by picking {m}, {a} or {b}?", "帮我定一下，{a}和{b}之中，选{m}。"),
    ("Which would be {m} if I put {a} up against {b}?", "拿{a}同{b}相比的话，{m}是哪款？替我决定。"),
    ("My choice is between {a} and {b}. Take {m}.", "我就在{a}、{b}里头二选一，按{m}来。"),
)
IN_RETROSPECT = (
    (" As when we started the search for {x}.", "我们刚开始比较{x}的时候也是这样。"),
    (" Just like when we first went over {x}.", "跟第一次看{x}的时候一样。"),
    (" That's what I cared about last time too.", "我上次也是在意这一点。"),
    (" It was also the basis of my initial purchase.", "最早我选的时候也最关注这一点。"),
    (" That's what we went by originally.", "和最开始的考虑一样。"),
)


def page_timing(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        slots = fields(rng, names)
        a, b = rng.choice(base.PAIRS)
        left, right = (base.point(rng, k, slots) for k in (a, b))
        frames = rng.choice(TIME_OF_PAGE)
        criterion = rng.choice(("price", "rating"))
        motive = rng.choice(MOTIVES[criterion])
        choice = fill(rng.choice(CRITERIA), a=left, b=right, m=motive)
        contrast = fill(rng.choice(DIFFERENCES), a=left, b=right, m=motive)
        if i % 2 == 0:
            # An explicitly stated reason wins even if a shopper says
            # it was also their criterion on some earlier occasion.
            action = combine(choice, fill(rng.choice(IN_RETROSPECT), **slots))
            yield from emit(mode, action, "visible", criterion, "direct", left=a, right=b)
        else:
            yield from emit(mode, choice, "visible", criterion, "direct", left=a, right=b)
        yield from emit(mode, contrast, "visible", criterion, "compare", left=a, right=b)
        comparison = fill(rng.choice(base.COMPARISONS), p=combine(left, (" and ", "和"), right))
        detail = fill(rng.choice(base.DETAILS), p=left)
        step = (
            (choice, criterion, "direct")
            if i % 3 == 0
            else ((contrast, criterion, "compare") if i % 3 == 1 else (comparison, "compare", "other"))
        )
        for loc, frame in zip(("visible", "next"), frames, strict=True):
            prefix = fill(frame, **slots)
            yield from emit(mode, combine(prefix, detail), loc, "details", left=a)
            yield from emit(mode, combine(prefix, step[0]), loc, step[1], step[2], left=a, right=b)


OWN_OR_ALL = (
    (
        (
            "Return to the latest {x} results without revising any of the requirements.",
            "回去重新搜最近那次{x}，所有筛选都照旧。",
        ),
        ("Return to the latest {x} results without revising the {p}.", "回去重新搜最近那次{x}，{p}照旧。"),
    ),
    (
        (
            "Let's reopen {x} and stick with the original filters for that search.",
            "再查查{x}，全部要求沿用之前的。",
        ),
        (
            "Let's reopen {x} and stick with the original {p} for that search.",
            "再查查{x}，沿用它之前的{p}。",
        ),
    ),
    (
        (
            "Rerun the search for {x}. Don't change the price or the stock settings.",
            "查回{x}，原来定的库存和价位都别动。",
        ),
        ("Rerun the search for {x}. Don't change the {p}.", "查回{x}，原来定的{p}别动。"),
    ),
    (
        (
            "Revisit the {x} I was looking at. Leave all my earlier criteria in place.",
            "再找之前看中的{x}。请保留全部查询设置。",
        ),
        (
            "Revisit the {x} I was looking at. Leave the earlier {p} in place.",
            "再找之前看中的{x}。请保留当时的{p}。",
        ),
    ),
    (
        (
            "For {x} could I see the previous search with the same filters on price and stock?",
            "{x}再搜给我看看，预算跟库存设置都和它上次一致。",
        ),
        (
            "For {x} could I see another search with that same {p} as last time?",
            "{x}再搜给我看看，{p}和它上次一致。",
        ),
    ),
)
AFTER_RETURN = (
    (" Also show the differences between {p}.", "再展示{p}的差异。"),
    (" Then show how {p} compare.", "再把{p}对比一下。"),
    (" Could I compare {p} there?", "重搜之后能帮我对照{p}吗？"),
    (" After bringing those back, contrast {p} for me.", "搜回来以后比一比{p}。"),
)


def return_actions(rng, count):
    names = articles()
    for i in range(count):
        mode = rng.choice(MODES)
        slots = fields(rng, names)
        a, b, pair = base.pair(rng, slots, i)
        frames = rng.choice(OWN_OR_ALL)
        limit = rng.choice(LIMITS)
        name = fill(frames[0], **slots)
        own = fill(frames[1], p=limit, **slots)
        flag = "release" if i % 2 else "require"
        suffix = rng.choice(UNRESTRICTED if flag == "release" else STOCK["require"])
        yield from emit(mode, name, "restore", stock="keep")
        yield from emit(mode, combine(own, suffix), "own_price", stock=flag)
        action = fill(rng.choice(AFTER_RETURN), p=pair)
        yield from emit(mode, combine(name, action), "restore", "compare", stock="keep", left=a, right=b)
        yield from emit(
            mode, combine(own, suffix, action), "own_price", "compare", stock=flag, left=a, right=b
        )


def additions():
    yield "moving_limits", transfers(Random(427101), 950)
    yield "timed_choices", preference_time(Random(427102), 756)
    yield "page_focus", page_focus(Random(427103), 815)
    yield "list_changes", list_changes(Random(427104), 493)
    yield "repeated_actions", repeated_actions(Random(427105), 362)
    yield "decision_steps", decision_steps(Random(427106), 293)
    yield "saved_settings", saved_settings(Random(427107), 212)
    yield "page_timing", page_timing(Random(427108), 502)
    yield "return_actions", return_actions(Random(427109), 315)


def examples():
    for _, batch in additions():
        yield from batch


def dataset():
    return base.dataset((*base.groups(), *additions()))


def recipient_labels(batches):
    """Compete over aligned mentions, without encoding a preferred noun position."""
    vocabulary = CatalogVocabulary(load_catalog())
    labels = {}
    # Rows labelled by budget owner and by recipient use opposite conventions.
    for _, batch in batches:
        for row, _ in batch:
            if isinstance(row, base.Example):
                target = {"first_price": 1, "last_price": 0}.get(row.labels[0])
            else:
                target = {"first_budget": 0, "last_budget": 1}.get(row.transition)
            if target is None:
                continue
            spans = named_spans(row.message.strip(), vocabulary)
            if len(spans) != 2 or spans[0][2] == spans[1][2]:
                continue
            key = prompt(row.state, row.message)
            entry = (spans, [target])
            if labels.setdefault(key, entry) != entry:
                raise ValueError("Conflicting recipient labels")
    return labels
