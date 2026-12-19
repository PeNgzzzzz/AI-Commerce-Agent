"""Change one value source or one availability instruction at a time.

The product words come from the same 18-type vocabulary as the earlier
reference training. No evaluation transcripts, product IDs or saved prices
are used. Switch the instructions while keeping names and scene unchanged.
"""

from random import Random

from backend.conditions import FIELDS
from backend.qwen_policy import prompt

from .context_examples import combine, fill
from .intent_examples import articles
from .pointer_examples import Example
from .transition_examples import MODES

PRICES = (
    ("budget", "预算"),
    ("upper bound", "最高限价"),
    ("amount", "金额"),
    ("maximum price", "最高价"),
    ("price range", "价格区间"),
    ("cap", "价格上限"),
    ("limit", "限额"),
    ("spending limit", "花费上限"),
    ("price ceiling", "价位"),
    ("limit on the price", "价格限制"),
    ("allowance", "额度"),
    ("price", "价钱"),
)

STOCK = {
    "require": (
        ("Also, I only want goods in stock.", "另外只能给我有货的。"),
        ("Add an in-stock filter this time.", "这回加一条只选现货。"),
        ("With one extra condition, they must be available now.", "得添个要求，有库存才考虑。"),
        ("Make immediate availability a requirement.", "新条件是必须有现货。"),
        ("This time without any sold-out items.", "缺货款这次别放进来。"),
        ("Add stock availability to the requirements.", "补一条库存条件，只给能发货的。"),
        ("Please make sure these are in stock as well.", "此外给我筛掉没货的。"),
        ("And filter for in-stock options.", "再限定下有货。"),
        ("Only options you have on hand right now.", "我急着要，只看现货。"),
    ),
    "release": (
        ("Ignore whether the goods are available.", "至于库存就无所谓了。"),
        ("This time I can wait for a restock.", "哪怕暂时没货也无所谓。"),
        ("No need to import the stock constraint.", "可别把库存条件带过来。"),
        ("Forget the previous availability rule.", "前头那条现货要求别沿用了。"),
        ("Leave out the stock requirement.", "把库存限制去掉就行。"),
        ("For this list omit the availability condition.", "不用照搬现货筛选这部分。"),
        ("The stock restriction can be left behind.", "不要连那项库存要求也复制过来。"),
        ("Let it include sold-out items.", "没有现货的款也接受。"),
        ("Regardless of current stock.", "现在有货没货我都看。"),
        ("Even if there is nothing on hand right now.", "预售和断货的一样可以。"),
        ("It's fine if they're out of stock.", "别再按库存筛了。"),
    ),
    "keep": (
        ("Carry over the stock requirement too.", "一并保留库存条件。"),
        ("Bring its availability filter across as well.", "再沿用之前对现货的要求。"),
        ("Don't remove the stock filter.", "不允许拿掉库存限制。"),
        ("Include the previous stock condition.", "也要和那会儿的现货条件一致。"),
        ("The stock restriction should stay the same.", "有货这项请保留原设置。"),
        ("Preserve the stock filter along with it.", "现货要求也照抄过去。"),
    ),
    "other": (
        ("", ""),
        ("You can show me three.", "给三种选项就行。"),
        ("I will check the material later.", "材质我一会儿再挑。"),
        ("I can decide about stock later.", "现货筛选还没想好。"),
        ("Would removing the stock filter help?", "去掉现货要求会更好吗？"),
        ("I can pick a color later.", "颜色一会儿再考虑。"),
    ),
}

SINGLE = {
    "saved": (
        ("For {x} use the {p} I settled on for them.", "我当时选{x}用的{p}再用一次。"),
        ("Let's check {x} again at their earlier {p}.", "重新给我看看{x}，先前设的{p}别改。"),
        ("Reopen {x} on its own {p}.", "切回{x}吧，{p}照它本来的算。"),
        ("Keep the {p} from the last time we shopped for {x}.", "按上回给{x}留的{p}找。"),
        ("Back to {x}, with the {p} from that search.", "我又想看{x}了，那时的{p}照旧。"),
        ("Apply my old {p} for {x} to a new set of those.", "之前查{x}时的{p}不调整，重查一轮。"),
        ("Pick up {x} again without touching their {p}.", "重新搜{x}，{p}还是之前定下的。"),
        ("With the {p} I last gave for {x}, what can I see?", "沿用前面那个{p}再找一次{x}。"),
        ("Use only the {p} saved for {x}.", "只恢复{x}上次的{p}。"),
        ("For {x} stick with my earlier {p}.", "还是去查{x}，{p}就不动了。"),
    ),
    "active": (
        ("This list's {p} will do for {x}.", "用眼下这批的{p}查{x}。"),
        ("I'm switching to {x} with the {p} on screen.", "换到{x}，带上当前页面的{p}。"),
        ("Use the {p} we have right here for {x}.", "拿现在这组的{p}筛一下{x}。"),
        ("Find {x} for me at the {p} of the items I'm looking at now.", "按我正看的这些的{p}查{x}。"),
        ("Use this {p} instead of the one we previously had for {x}.", "之前{x}的{p}作废，这回用本页的。"),
        ("Move only the current {p} across to {x}.", "只把这一页的{p}转给{x}。"),
        ("Bring up {x} on the {p} of this page.", "让{x}改用这组在用的{p}。"),
    ),
    "resume": (
        ("Reopen my earlier search for {x}.", "先前那轮{x}恢复原样。"),
        ("Start with my previous {x} settings.", "把{x}上回的条件调回来。"),
        ("Bring back the filters I used for {x} last.", "用最晚那次的筛选再查一回{x}。"),
        ("Continue from where we left {x}.", "接着前面那次{x}的查询找。"),
        ("Use my last {x} settings including the {p}.", "恢复{x}全部筛选，{p}也不要变。"),
        ("Restart the saved {x} search as it was.", "{x}按原来的条件再看看。"),
    ),
    "fresh": (
        ("Give me a separate list of {x} under ${a}.", "我还想查{x}，不能达到{a}美金。"),
        ("For the same event also find {x} at up to ${a}.", "同个活动还需要{x}，不超过{a}美元。"),
        ("I'm after {x} within ${a} for the same trip.", "这趟还得找{x}，{p}设为{a}美元。"),
        ("As a new search, look for {x} at less than ${a}.", "单独找点{x}，价钱小于{a}美元。"),
        ("Also looking at {x}. I can spend up to ${a}.", "还缺几款{x}，最多花{a}美元。"),
        ("Let's see {x}, capped at ${a} each.", "先翻翻{x}，{a}美元封顶。"),
    ),
}

# Both categories appear in the same order in all four alternatives.
TWO = {
    "to_last": (
        ("Take the {p} of {x} for a list of {y}.", "之前定的{x}的{p}拿来给{y}用。"),
        ("The {p} on {x} is what I can spend for {y}.", "{x}这项的{p}同样适用于{y}，查一轮。"),
        ("Use what I set as the {p} for {x} when looking at {y}.", "套用给{x}改过的{p}挑{y}。"),
        ("With the {p} from {x}, what would you show me for {y}?", "如果照搬{x}的{p}，能看看哪些{y}？"),
        ("From the {x} filter take the {p} and search {y}.", "从{x}那次提取{p}筛一遍{y}。"),
        ("Match the {p} we set on {x} while shopping for {y}.", "给我按{x}当初最后的{p}查查{y}。"),
        ("The {x} {p} is the new limit for {y}.", "把{x}的{p}移到{y}上取代旧值。"),
    ),
    "to_first": (
        ("I need {x} at the {p} set for {y}.", "找{x}，参照{y}原来那笔{p}。"),
        ("For {x}, take the {p} from the last {y} results.", "{x}这里的{p}用{y}的替换。"),
        ("Match {x} to the {p} in the {y} search.", "把{x}重查一遍，{p}改成上次查{y}用的。"),
        ("Can you list {x} using just the old {y} {p}?", "我缺{x}，能按{y}的{p}选吗？"),
        ("Use a different {p} on {x}, the one for {y}.", "{x}把{p}换成{y}那笔，重新查查。"),
        ("The new {p} for {x} is the one I used for {y}.", "给{x}套上给{y}定的{p}。"),
        ("Redo {x} with the amount we used as the {p} for {y}.", "现在看{x}，{p}从{y}那一页拿。"),
    ),
    "resume_first": (
        ("Reopen {x} with its own {p} before going to {y}.", "先恢复{x}和它的{p}，等会儿再说{y}。"),
        ("Use my original search for {x}. Leave {y} alone for a minute.", "继续上次查{x}，{y}先放一放。"),
        ("Can I go back to my {x} settings instead of browsing {y}?", "先看之前设好的{x}，{y}一会儿再看。"),
        ("Back to {x} as they were before we went on to {y}.", "还原{x}到查{y}之前的状态。"),
    ),
    "resume_last": (
        ("Before I browse {x}, show me my last search for {y}.", "在挑{x}之前先重开{y}那次查询。"),
        ("Put {x} on hold. I want {y} back as I had them.", "别急着看{x}，先把{y}的条件还原好。"),
        ("Set {x} aside and get my {y} list at its previous {p}.", "先放下{x}，再查{y}，沿用原来的{p}。"),
        ("I'll do {x} later. Can we see {y} with their own {p}?", "{x}等下再说，先按{y}自己的{p}看一遍。"),
    ),
}

EDIT = (
    ("The {p} for these should be ${a} now.", "现在看这一批，把{p}调到{a}美元。"),
    ("On this page lower the maximum to ${a} for me.", "把本页价格上限往下调整到{a}美元。"),
    ("Can the {p} on the current list be ${a} instead?", "这页的{p}可以换成{a}美元吗？"),
    ("My revised budget here will be ${a}.", "刚才那项金额改为{a}美元。"),
    ("Refine this selection. At most ${a} please.", "我改一下筛选，{a}美金以内。"),
    ("For the ones you've shown me I can pay up to ${a}.", "目前在看的这批最高到{a}美元。"),
    ("I want to adjust what I spend on this list to ${a}.", "把现在的上限调成{a}美元。"),
    ("Tighten the cutoff on this batch to below ${a}.", "这一组再筛一次，单价严格低于{a}美金。"),
    ("Adjust the {p} for the current {x} to ${a} please.", "当前的{x}调一下{p}，改为{a}美元。"),
    ("Edit the maximum on these {x} to ${a} now.", "还看这批{x}，最多考虑{a}美元。"),
)

# These examples mention the same fields without starting a transfer.
CONTROLS = (
    ("Check the {p} of the first {x} item on this page.", "本页{x}排第一的价格帮我核对下。"),
    ("What is the difference in price between the first and third {x}?", "{x}第一件比第三件贵多少？"),
    ("Keep the {p} here and give me another page.", "这组{p}不变，再翻一页。"),
    (
        "I have a limit of ${a} in mind but wait before changing anything.",
        "暂时别改条件，我再想想{a}美元这个预算。",
    ),
    ("Find {x} in the color of {y}.", "给我按{y}的颜色搜{x}。"),
    ("Find {y} in the same brand as {x}.", "看{x}这个牌子的{y}。"),
    ("Which of these {x} costs less, the first or the last?", "这一组{x}里面最前和最后哪个省钱？"),
    ("Check both {x} and {y} for a total of ${a}.", "一起买{x}和{y}能控制在{a}美元以内吗？"),
    ("Is the second of the {x} in stock?", "第二件{x}有现货吗？"),
    ("Pick a pair using the same rule I used for {x}.", "按之前选{x}的标准，从前两款里挑一个。"),
    ("I'm not ready to change the {p} for {x}.", "我还没决定要不要改{x}的{p}。"),
    ("Show three more {x} of that kind.", "同一批{x}再来三件看看。"),
)


def compose(main, condition, reverse):
    """A stock clause can be either side of the lookup, in either language."""
    if not condition[0]:
        return main
    a, b = (condition, main) if reverse else (main, condition)
    return combine(a, (" ", ""), b)


# Vary the recipient independently of the noun adjacent to the price.
# With one category, contrast the price from that search with today's
# active one. A second category can also refer to a postponed request.
ASSIGNMENTS = (
    (
        (
            "saved",
            (
                ("For {x}, use the {p} from that same search again.", "还是查{x}，按那会儿给它设的{p}。"),
                (
                    "Retrieve my {x} results using the revised {p} I saved for those.",
                    "切到{x}吧，{p}用之前给它调整过的。",
                ),
                ("Same {p} as last time on {x}, please.", "继续选{x}，沿用我当时给它定的{p}。"),
                ("Keep their {p} steady and show me {x} again.", "我再看看{x}，关于它的{p}不要变动。"),
                (
                    "Find {x} with the {p} we agreed on when comparing them.",
                    "想看看早先按降低后的{p}查的{x}。",
                ),
                ("Use the {p} I left in my old search for {x}.", "恢复之前调过{p}的那批{x}。"),
            ),
        ),
        (
            "active",
            (
                ("For {x}, use the {p} of the items here instead.", "还是查{x}，按眼前这组的{p}。"),
                (
                    "Retrieve my {x} results using the revised {p} of this page.",
                    "切到{x}吧，{p}用正看的这款的。",
                ),
                ("Give {x} this list's {p}, please.", "继续选{x}，改用我在这组的{p}。"),
                (
                    "Keep the current {p} steady and move on to {x}.",
                    "我再看看{x}，把眼下这边的{p}拿过去用。",
                ),
                ("Find {x} with the {p} that's in effect on screen.", "想看看按目前页面这个{p}查的{x}。"),
                ("Try {x} at the {p} we just applied here.", "照着这页的{p}转去挑{x}。"),
            ),
        ),
    ),
    (
        (
            "to_first",
            (
                ("For {x}, use my {y} {p}.", "这回给{x}的{p}换成原来买{y}时的。"),
                ("Reset the {p} of {x} to the one on {y}.", "看看{x}，{p}就用{y}上次查询的。"),
                ("Shop for {x} within the {p} for {y}.", "{x}那项改成{y}的{p}，再搜一回。"),
                (
                    "Replace the {p} on {x} with the one I set aside for {y}.",
                    "把{x}原先的{p}用{y}那份替代掉。",
                ),
                ("I'd like {x} to have the same {p} as {y}.", "我要看{x}，{p}要和{y}的一样。"),
            ),
        ),
        (
            "to_last",
            (
                ("Use my {x} {p} for {y}.", "用{x}原来的{p}替换买{y}时的。"),
                ("Reset to the {p} of {x} when browsing {y}.", "看看按{x}那边的条件只留下{p}来查的{y}。"),
                ("Within the {p} for {x}, shop for {y}.", "{x}当初的{p}给{y}用，再搜一回。"),
                (
                    "With the {p} for {x}, replace what I set aside for {y}.",
                    "把{x}原先的{p}挪给{y}那边用。",
                ),
                ("The {p} from {x} applies to the new search for {y}.", "{x}的{p}也适用于{y}，搜一次。"),
            ),
        ),
    ),
    (
        (
            "resume_first",
            (
                (
                    "Go back to {x} at the {p} I set prior to opening {y}.",
                    "回去查{x}，{p}照之前的，晚些再挑{y}。",
                ),
                ("Resume my {x} filters for now. I'll check {y} later.", "接上回的{x}搜索，先不看{y}。"),
                (
                    "Pull up the {x} we viewed just before the {y} search.",
                    "想回头看看{x}，就是刚查{y}前搜的那批。",
                ),
            ),
        ),
        (
            "resume_last",
            (
                (
                    "Prior to opening {x}, go back to {y} at the {p} I set.",
                    "晚些再挑{x}，回去查{y}，{p}照之前的。",
                ),
                ("I'll check {x} later. Resume my {y} filters for now.", "先不看{x}，接上回的{y}搜索。"),
                (
                    "Before we get to {x}, bring up my earlier {y} selection.",
                    "还没到挑{x}的时候，先前的{y}再看一轮。",
                ),
            ),
        ),
    ),
)

RESTRICTIONS = {
    "require": (
        ("Inventory must be available immediately.", "这次急用，得有现货。"),
        ("Stock is now required.", "请再限定一下库存，只能有货。"),
        ("With availability now mandatory.", "还得加一条必须有货。"),
        ("Please also require these to be in stock.", "原先的基础上再要求有现货。"),
        ("Change the stock setting to in stock only.", "把现货也勾上。"),
        ("Now make stock a requirement.", "在这基础上加一项，只要现货。"),
        ("Plus I need something that's in stock.", "另外只要库存充足的。"),
    ),
    "release": (
        ("I'd like to keep availability open.", "库存限制我这次撤了。"),
        ("The earlier stock condition can go.", "原本的现货门槛去掉。"),
        ("I no longer need them to be in stock.", "这轮没必要强求有货。"),
        ("Availability is of no concern.", "不设现货要求。"),
        ("Let the stock status vary.", "库存这一条不做限制。"),
        ("Make sure the stock condition stays behind.", "现货条件这项别跟过去。"),
        ("This time I'll also consider out of stock items.", "缺货的也没问题。"),
    ),
    "keep": (
        ("The stock requirement still stands.", "库存条件继续沿用。"),
        ("No change to the existing availability filter.", "不改现货要求。"),
        ("Keep stock as previously agreed.", "我先前定下的现货要求照旧。"),
        ("Same stock rule that we had before.", "现货标准不作调整。"),
        ("This includes the earlier stock requirement.", "这也包括原来的有货筛选。"),
        ("I still need the old availability restriction.", "原有的库存条件不能漏。"),
        ("Remember to keep the stock condition.", "别忘了留下之前的现货要求。"),
    ),
    "other": STOCK["other"],
}


def assignments(rows):
    rng = Random(4803)
    names = articles()
    for i in range(rows):
        x, y = rng.sample(names, 2)
        params = {"x": x[1:], "y": y[1:], "p": rng.choice(PRICES)}
        state = rng.choice(MODES)
        group = ASSIGNMENTS[i % len(ASSIGNMENTS)]
        index = rng.randrange(len(group[0][1]))
        for reverse in (False, True):
            stock = rng.choice(tuple(RESTRICTIONS))
            clause = rng.choice(RESTRICTIONS[stock])
            for basis, options in group:
                main = fill(options[index], **params)
                for text in compose(main, clause, reverse):
                    yield Example(state, text, (basis, stock))


def core_contrasts(rows=840):
    rng = Random(93150)
    names = articles()
    for i in range(rows):
        a, b = rng.sample(names, 2)
        price = rng.choice(PRICES)
        mode = rng.choice(MODES)
        amount = str(rng.randint(33, 190))
        keys = {"x": a[1:], "y": b[1:], "a": (amount, amount), "p": price}
        for instructions in (SINGLE, TWO):
            # Each set of four changes only the origin of the price.
            stock = rng.choice(tuple(STOCK))
            clause = rng.choice(STOCK[stock])
            reverse = bool(rng.getrandbits(1))
            for source, options in instructions.items():
                main = fill(rng.choice(options), **keys)
                for text in compose(main, clause, reverse):
                    yield Example(mode, text, (source, stock))
            # Fix the search and price, and contrast the stock clauses.
            source = rng.choice(tuple(instructions))
            main = fill(rng.choice(instructions[source]), **keys)
            for stock, options in STOCK.items():
                for text in compose(main, rng.choice(options), reverse):
                    yield Example(mode, text, (source, stock))
        stock = rng.choice(tuple(STOCK))
        for text in compose(
            fill(rng.choice(EDIT), **keys), rng.choice(STOCK[stock]), bool(rng.getrandbits(1))
        ):
            yield Example(mode, text, ("edit", stock))
        for text in fill(CONTROLS[i % len(CONTROLS)], **keys):
            yield Example(mode, text, ("other", "other"))

    yield from assignments(rows + rows // 3)


# A product can receive a bound even when the *other* product is the
# possessive noun next to the amount. Within each column we keep the
# order of the names stable and change who owns the price.
REFERENTS = {
    "saved": (
        ("Show {x} again for the {p} I had on them earlier.", "{x}照早先那个{p}重搜一下。"),
        ("For {x} stick to the same {p} as before on those.", "{x}还是按那次的{p}来。"),
        ("Use their existing {p} when you look up {x} again.", "用之前给它定好的{p}再看看{x}。"),
        ("Another look at {x}, using the {p} from my last visit to them.", "麻烦重新查{x}，用老的{p}。"),
        ("Pick up the {x} list at the {p} I left it at.", "回头再选{x}，{p}按那时候的算。"),
        (
            "For the {x} results, apply the same {p} I used for that item type before.",
            "重查{x}，沿用它当时那份{p}。",
        ),
        ("I'd like {x} at their prior {p}, after my changes.", "帮我按原来修改过的{p}再看一轮{x}吧。"),
        ("Use that earlier {p} I set for {x} to find those again.", "按前一回给它的{p}重新看看{x}。"),
    ),
    "active": (
        ("Show {x} again for the {p} I have on this page instead.", "{x}这次照眼前这个{p}重搜一下。"),
        ("For {x} stick to the same {p} as right here on screen.", "{x}改按现在这份{p}来。"),
        ("Use the displayed list's {p} when you look up {x} again.", "用目前看的这些的{p}再看看{x}。"),
        ("Another look at {x}, using the {p} from my present list.", "麻烦重新查{x}，套上这一组的{p}。"),
        ("Pick up the {x} list at the {p} this other type has now.", "回头再选{x}，{p}按当前的算。"),
        ("For the {x} results, apply the same {p} I am using here.", "重查{x}，{p}改成眼前这批在用的。"),
        ("I'd like {x} at this page's {p}, after my changes.", "帮我按刚在这边修改过的{p}再看一轮{x}吧。"),
        ("Use the {p} on display right now to find {x} again.", "按本页在用的{p}重新看看{x}。"),
    ),
    "to_first": (
        ("Search for {x}. Give them the {p} from {y}.", "{x}的{p}用{y}那份来替换。"),
        ("Move {x} to the same {p} that {y} has.", "把{x}的{p}换成给{y}定的。"),
        ("Change what we're using as the {p} on {x} to match {y}.", "{p}这项让{x}改用之前{y}的。"),
        ("Now give {x} the {p} of {y}.", "{x}改套{y}当时那份{p}。"),
        ("Try {x} on what was the {p} for {y}.", "换成{x}吧，{p}改成上回{y}的。"),
        ("Let the {p} for {x} come from {y}.", "这次想查{x}，借下{y}那边的{p}。"),
        ("I want to use the same {p} for {x} as for {y}.", "给{x}设的{p}用{y}那条覆盖，再查一轮。"),
        ("Switch the {x} search to the {p} from {y} and try again.", "{x}换个{p}，用买{y}那次的再搜一次。"),
    ),
    "to_last": (
        ("Get the {p} from {x}. Use it to search for {y}.", "{x}的{p}用来替换{y}那份。"),
        ("Move the {p} that {x} has over to {y}.", "把{x}的{p}挪给{y}用。"),
        ("Take what we're using as the {p} on {x} and use it for {y}.", "{p}这项按{x}原来的给{y}用。"),
        ("Now give the {p} of {x} to {y}.", "{x}那时的{p}套给{y}。"),
        ("Try what was the {p} for {x} on {y}.", "照{x}的{p}来一批{y}吧。"),
        ("Let the {p} from {x} apply to {y}.", "借下{x}那边的{p}，这次想查{y}。"),
        ("I want to use the same {p} I had on {x} for {y}.", "用给{x}设的{p}覆盖{y}那条，再搜一遍。"),
        (
            "Switch the {p} from {x} over to the {y} search and try again.",
            "把先前{x}的{p}交给{y}，替我再找几款。",
        ),
    ),
}
STOCK_EDITS = {
    "require": (
        ("Stock will be required this time.", "这次必须要有库存。"),
        ("Now add a requirement for stock on hand.", "另加一条现货条件。"),
        ("Make the in-stock restriction mandatory.", "库存需要限定，没货不要。"),
        ("Limit the results to those currently in stock.", "现货那条现在加上。"),
        ("Make availability a requirement now.", "我要有货的才行。"),
    ),
    "keep": (
        ("The stock filter stays in effect.", "保留现货这条。"),
        ("Availability criteria should stay as they were.", "再把那时的现货要求留下。"),
        ("Keep the earlier stock requirement unchanged.", "库存原先怎么筛还怎么筛。"),
        ("Continue with the same in-stock condition.", "现货限制也沿用前面的。"),
        ("Leave the stock setting as before.", "库存那项不要动。"),
    ),
    "release": (
        ("The stock filter no longer applies.", "不再要求有现货。"),
        ("Remove the availability requirement for these.", "库存那项请撤掉。"),
        ("This time lift the stock requirement.", "取消之前的现货要求。"),
        ("Take off the availability restriction.", "请把现货条件撤销。"),
        ("Discard the earlier stock rule.", "把库存那条拿掉再找。"),
    ),
    "other": STOCK["other"],
}

REVISIONS = (
    (
        "Restore the {x} settings from after I changed the {p} and added a stock filter.",
        "恢复{x}那时调完{p}又限定了现货的那套筛选。",
    ),
    ("Use the filters that were saved for {x} after we adjusted my {p}.", "我想重开{x}修改{p}后存的条件。"),
    (
        "Go back to {x} just as it stood after the changes to my {p} and availability.",
        "{x}重查一下，用我之前改完{p}和库存的设置。",
    ),
    (
        "Reopen the old {x} results with the updated {p} and stock settings intact.",
        "沿用先前对{x}改了{p}和现货之后的整套要求。",
    ),
)


def price_pairs(rows=620):
    rng = Random(6234)
    names = articles()
    for i in range(rows):
        x, y = rng.sample(names, 2)
        variables = {"x": x[1:], "y": y[1:], "p": rng.choice(PRICES)}
        state = rng.choice(MODES)
        which = rng.randrange(len(REFERENTS["active"]))
        reverse = bool(rng.getrandbits(1))
        # Make the same stock edit on all four price instructions.
        # For half of the examples repeat with the opposite condition.
        settings = ("require", "release") if i % 2 else ("keep", "other")
        for stock in settings:
            change = rng.choice(STOCK_EDITS[stock])
            for owner, family in REFERENTS.items():
                for text in compose(fill(family[which], **variables), change, reverse):
                    yield Example(state, text, (owner, stock))
        idx = rng.randrange(len(REVISIONS))
        for text in fill(REVISIONS[idx], **variables):
            yield Example(state, text, ("resume", "other" if idx == 1 else "keep"))


def contrasts(rows=840):
    yield from core_contrasts(rows)
    yield from price_pairs(min(620, rows))


def labelled_batches(fields, *groups):
    """Separate input batches so an extra contrast can reuse earlier Qwen feature shards."""
    labels = {}
    batches = []
    for name, rows in groups:
        batch = []
        for row in rows:
            key = prompt(row.state, row.message)
            values = [v.index(k) for v, k in zip(fields, row.labels, strict=True)]
            target = ([(0, len(row.message), 0)], values)
            if key in labels:
                if labels[key] != target:
                    raise ValueError(f"Conflicting supervision in {name}")
                continue
            labels[key] = target
            batch.append((row, None))
        batches.append((name, batch))
    return batches, labels


def dataset(*, include_pilot=False):
    # The larger development candidate did worse on earlier scripts.
    # Retain its extra inputs for duplicate checks on all future studies.
    batches = [("condition_contrasts", core_contrasts())]
    if include_pilot:
        batches.append(("matched_prices", price_pairs()))
    return labelled_batches(FIELDS, *batches)
