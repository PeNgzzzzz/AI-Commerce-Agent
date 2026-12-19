"""Factorial training dialogues for independent actions and their addresses.

Only the original 18 training nouns enter the instruction examples. A
change to one clause should leave unrelated labels intact. The separate
category head reuses labelled product descriptions across the catalogue.
"""

from random import Random

from backend.evidence import FIELDS

from .clause_examples import MONEY, WORDS
from .condition_examples import compose, labelled_batches
from .context_examples import fill
from .intent_examples import articles
from .pointer_examples import Example
from .transition_examples import MODES

OPEN = (
    ("What {x} do you sell for a trade fair?", "参加展销会想用{x}，有哪些？"),
    ("The first thing on the list is {x}.", "采购清单第一样要找{x}。"),
    ("Show me your selection of {x} for our visitors.", "请帮来访的人先查下{x}。"),
    ("Let me look at {x} for our class.", "替我们班看看{x}吧。"),
    ("I need several {x} for our trip.", "旅行得添几件{x}，帮我挑一批。"),
    ("Moving on. Get some {x} for the staff.", "换个话题，给店里的员工找{x}。"),
    ("One more expense to plan for is {x}.", "还要单独拿一笔钱买{x}。"),
    ("Our dance group wants a look at {x}.", "我们舞蹈团想买{x}，给我找几款。"),
    ("We have {x} on the supply list.", "要补一批{x}，能挑到哪些？"),
)
EDIT = (
    ("Can you amend my {x} results?", "把之前的{x}筛选改一下。"),
    ("One correction on these {x}.", "调整下这页{x}的条件。"),
    ("For these same {x}, the figure has changed.", "{x}这边数字改了。"),
    ("The new arrangement for the {x} is this.", "就刚才这批{x}，换下要求。"),
    ("We need to revise that search for {x}.", "这组{x}得改下搜法。"),
)
BUDGETS = (
    ("We can allocate ${a} per piece.", "每款我都留出了{a}美金。"),
    ("There's ${a} available for each one.", "我为这一项预留了{a}美元。"),
    ("I'm setting ${a} aside per unit.", "每件的额度现在定为{a}美元。"),
    ("We allow ${a} per item. Can you show me what's available?", "我们留了单件{a}美元的预算。"),
    ("Only ${a} each is approved.", "限价要调到{a}美元。"),
    ("The maximum I was given is ${a}.", "单价最多能出到{a}美元。"),
    ("There's a ${a} cap on each one.", "每件最多{a}美元，含本数。"),
    ("I have ${a} per pair. What can you offer?", "预算每样{a}美金。"),
    ("We will allow ${a} per unit for this.", "这项预算为每件{a}美元。"),
    ("We're putting ${a} aside for each item.", "我们准备了{a}美金买一件。"),
    ("I have ${a} to spend on each.", "最高价要降到{a}美元。"),
)
REFUSALS = (
    ("I used to be allowed ${a} each.", "去年每款能给{a}美金。"),
    ("I'm not ready to commit to ${a}.", "我还没答应每件{a}美金。"),
    ("Can we afford to allow ${a} per unit?", "我能为这项准备{a}美元吗？"),
    ("Could we set ${a} aside for tax?", "手续费预留了{a}美金。"),
    ("Perhaps ${a} per month would be enough.", "假如每周有{a}美元呢？"),
    ("The cart total was ${a}.", "上次买这些一共花了{a}美金。"),
)
RETURN = {
    "restore": (
        ("Pull up my previous results for {x} again.", "把我上次找的那批{x}再列出来。"),
        ("Another look at {x}, the way we had them.", "重新看看那次的{x}，就按当时的条件。"),
        ("Let's pick up the earlier {x} search.", "继续之前搜{x}的那一页。"),
        ("Back to where we left off with {x}.", "前面{x}那组照旧找回来。"),
    ),
    "own": (
        ("Reopen {x} with the {p} we agreed on for them.", "重新找{x}，价格用它自己的{p}。"),
        ("Give {x} another try with their revised {p}.", "再搜{x}，按之前给它改过的{p}。"),
        ("Keep what I set for {x} as the {p} when we go back.", "接着看{x}，之前订的{p}照旧。"),
    ),
    "active": (
        ("Apply this page's {p} to {x} instead.", "把当前这一页的{p}单独给{x}用。"),
        ("Use just the {p} from here for my {x} search.", "再看{x}，就从这里带上{p}。"),
        ("Get me {x} using only the {p} we've got on screen.", "{x}用眼前这组的{p}就好。"),
    ),
    "to_first": (
        ("Add {x} to my search using just the {p} for {y}.", "新添{x}，先借{y}的{p}筛一批。"),
        ("I want {x}, priced within the {p} assigned to {y}.", "我要看{x}，参照{y}的{p}找。"),
        ("Use for {x} the {p} of our latest {y} search.", "给{x}套用{y}更新完的{p}。"),
        ("Can we set the {x} {p} equal to that of the {y}?", "{x}暂时比照{y}的{p}来。"),
        ("Show {x} to match them, with the {p} from {y}.", "再添些{x}，先按{y}的{p}选。"),
        (
            "For another group, {x} should use just the {p} I settled on for {y}.",
            "另一组要{x}，只照搬{y}的{p}。",
        ),
    ),
    "to_last": (
        ("Let the {p} for {x} also be the {p} for {y}.", "先前{x}的{p}请借给{y}用。"),
        ("Take the {p} we revised for {x} and look at {y}.", "照着{x}重新定的{p}，挑几款{y}。"),
        ("From the {x} search move only the {p} to a list of {y}.", "用{x}这批的{p}另找{y}。"),
        ("Copy just my {x} {p} over and find {y} for me.", "只把{x}用的{p}转过去，另外买{y}。"),
        ("The {p} on my old {x} results should apply to {y}.", "之前搜{x}定过的{p}，这次给{y}用。"),
    ),
}
STOCK = {
    "release": (
        ("Drop the requirement about stock.", "不用非得有库存了。"),
        ("We are willing to look at unavailable options.", "没库存的我也能接受。"),
        ("Without filtering for stock please.", "别再管有没有库存。"),
        ("Don't limit the list to items in stock.", "用不着每件都得有现货。"),
        ("We're fine if these are sold out.", "没货的款也可以看看。"),
        ("We can wait for a restock.", "现在接受缺货的。"),
        ("Let me include out-of-stock items.", "没有现货的也没关系。"),
        ("Forget that rule about availability.", "库存限制取消吧。"),
        ("We accept sold-out options this time.", "没有现货也可以列。"),
        ("In stock or not, I want to see them.", "不要求有现货。"),
        ("Sold-out listings are okay as well.", "包括现在没货的。"),
        ("Remove the previous stock condition.", "缺货的也没问题。"),
    ),
    "require": (
        ("We can't wait for a restock.", "不能接受没库存的。"),
        ("Keep the list limited to items in stock.", "只考虑现在还有库存的。"),
        ("Only include what's available.", "只查有库存的。"),
        ("One more thing, we need these in stock.", "再加一条，必须有现货。"),
        ("Out-of-stock options are unacceptable.", "我们不接受缺货的。"),
        ("Don't include any sold-out items.", "不要把缺货的算上。"),
        ("Just those that are ready to ship.", "得要有现货的。"),
    ),
    "keep": (
        ("Keep the stock requirement.", "原来的库存条件照搬。"),
        ("Don't waive my stock filter.", "不要取消库存筛选。"),
        ("Keep using the same availability condition.", "库存那项也保留。"),
    ),
    "other": (
        ("", ""),
        ("I'll ask about stock later.", "有货没货以后再问。"),
        ("I haven't decided whether to lift the stock filter.", "是否取消库存要求还没想好。"),
        ("I'll check on delivery tomorrow.", "明天我再问送货。"),
    ),
}


def paired_terms(rows=395):
    rng = Random(370681)
    names = articles()
    for i in range(rows):
        x, y = rng.sample(names, 2)
        a = str(rng.randint(24, 217))
        terms = {"x": x[1:], "y": y[1:], "a": (a, a), "p": rng.choice(WORDS)}
        view = rng.choice(MODES)
        stock = rng.choice(tuple(STOCK))
        ending = rng.choice(STOCK[stock])
        reverse = rng.random() < 0.33
        # Hold category, inventory and price fixed as the address changes.
        for address, options in RETURN.items():
            main = fill(rng.choice(options), **terms)
            for text in compose(main, ending, reverse):
                yield Example(view, text, (address, "list", "other", stock, "none", "none", "none"))
        address = "new" if i % 3 else "revise"
        mode = "start" if address == "new" and i % 2 else view
        lead = fill(rng.choice(OPEN if address == "new" else EDIT), **terms)
        for op, selections in (
            ("le", BUDGETS),
            ("lt", MONEY["lt"]),
            ("reject", REFUSALS),
            ("le", MONEY["le"]),
            (rng.choice(("gt", "ge")), None),
        ):
            amount = fill(rng.choice(selections or MONEY[op]), **terms)
            main = compose(lead, amount, reverse)
            for text in compose(main, ending, not reverse):
                yield Example(mode, text, (address, "list", "other", stock, op, "none", "none"))


# Examples refer to pages of three. A relative point is left unbound
# until execution checks the number of products actually returned.
PAGES = {
    "visible": (
        ("On that list of {x} you just found,", "刚列出来的这批{x}，"),
        ("Among the {x} we have on screen,", "眼前的{x}里，"),
        ("Looking at the new {x} results here,", "新显示的这组{x}里面，"),
        ("On this new page of {x},", "就在当前这页{x}，"),
        ("For the displayed {x},", "就你展示的{x}，"),
    ),
    "advance": (
        ("Take {x} to another page and", "{x}向后翻一页，然后"),
        ("Go a page further on {x} and", "{x}再看一页，在新的列表里"),
        ("For {x}, go forward one screen and then", "把{x}的结果翻到下页，接下来"),
        ("Turn the page on {x}, then", "{x}先接着往后翻，在翻到的新一屏"),
        ("Bring up more {x} and", "另外显示一页{x}，再"),
    ),
    "restore": (
        ("Go back to the earlier {x} search and", "回到前面看{x}时的那页再"),
        ("Find my old {x} list again and", "调回上次筛出的{x}，然后"),
        ("Reopen {x} with their saved settings, then", "按保存的条件再查{x}，接着"),
    ),
}
ONE = (
    ("middle", ("the one midway down the page", "排正中间的")),
    ("middle", ("the option halfway down this list", "夹在中间那款")),
    ("middle", ("the listing between the other two", "被另两个夹着的那件")),
    ("last", ("the bottom one there", "最下方那款")),
    ("last", ("the one down at the foot of the page", "排得最靠下的那件")),
    ("last", ("the last result over there", "页面末尾那款")),
    ("first", ("the option at the top there", "排头的那件")),
    ("first", ("the one leading this list", "摆第一的那款")),
    ("second", ("the one immediately following number one", "排第一后面那款")),
    ("second", ("the entry behind the first", "紧随头一个的那款")),
    ("second", ("the one just ahead of #3", "在三号前面的那件")),
    ("third", ("the option past the first two", "最前两件之后那款")),
    ("third", ("the one just behind number two", "紧接在二号后面的那款")),
    ("third", ("the one that follows the second", "第二后边那件")),
)
TWO = (
    ("first", "second", ("the leading two", "最前头的两个")),
    ("first", "second", ("the two before number three", "三号之前那两款")),
    ("first", "second", ("number one and the entry just after it", "第一个和它后面那款")),
    ("second", "third", ("the two following the first", "头一个后面的两个")),
    ("second", "third", ("the two that come after number one", "排在一号后面那两件")),
    ("second", "third", ("the second and the one after it", "第二个和排在它后面那个")),
    ("second", "first", ("two and one", "二号和一号")),
    ("third", "second", ("the third and the second", "第三款跟第二款")),
    ("first", "last", ("the outer two options", "一头一尾那两款")),
    ("first", "last", ("the entries at the two ends", "头尾这两个")),
    ("last", "first", ("the bottom and top items", "末尾和开头两款")),
    ("third", "first", ("number three and number one", "三号跟一号")),
)
DETAILS = (
    ("open {one} for me.", "把{one}展开给我读下。"),
    ("let me read up on {one}.", "说说{one}具体是怎样的。"),
    ("tell me the particulars of {one}.", "详细讲讲{one}。"),
    ("show me the specs for {one}.", "列一下{one}的详细信息。"),
    ("pull up the description of {one}.", "点开{one}让我看看细节。"),
)
CRITERIA = {
    "initial": (
        ("by the earliest criterion we used for {x}", "按我最早选{x}的标准"),
        ("as I did before I switched to ratings", "照我改看评分之前的要求"),
        ("the way I did before the change to price", "用我决定按价格选以前的偏好"),
        ("using the original rule I chose for this category", "按起初给这类定的选法"),
        ("on the very first basis we applied", "依照我第一回用的标准"),
    ),
    "prior": (
        ("using my most recent {x} preference", "照最后一次选{x}的标准"),
        ("the same way as on my last choice", "沿用我最近一次的选法"),
        ("by the revised criterion", "根据后来修改过的那个依据"),
        ("according to my updated preference", "依照我上回改完的新要求"),
    ),
    "price": (
        ("by the lower of the two costs", "按价钱低优先"),
        ("by whichever costs less", "照少花钱这个要求"),
        ("on price, to save money", "价格哪个低选哪个"),
        ("based on the lower price", "按更便宜的标准"),
    ),
    "rating": (
        ("by whichever has better reviews", "按买家评价高优先"),
        ("for the higher buyer score", "依照得分高低选高的"),
        ("on ratings, higher is better", "按评分高的优先"),
        ("by what customers rated higher", "照顾客打分高优先"),
    ),
}
PICK = {
    "direct": (
        (
            "I've compared these myself, choose one of {two} {rule}.",
            "我自己已对比过了，{two}里{rule}定一件。",
        ),
        ("pick one of {two} {rule}.", "{rule}，在{two}里帮我挑一个。"),
        ("from {two} make a recommendation {rule}.", "{two}里，{rule}给我推荐一个。"),
        ("choose between {two} {rule}.", "{rule}，把{two}中的一个定下来。"),
    ),
    "compare": (
        ("weigh up {two} and recommend one {rule}.", "先衡量下{two}的区别，再{rule}帮我定一个。"),
        ("compare {two}, then pick a winner {rule}.", "对比{two}，之后{rule}帮我选。"),
        ("show {two} side by side before choosing {rule}.", "先把{two}并排比较，再{rule}做个决定。"),
    ),
}
CONTROLS = (
    ("Can we put together {x} and {y} for ${a} in total?", "我想把{x}和{y}配成一套，合计{a}美金。"),
    ("Can this one be sent tomorrow?", "刚才的那个能明天发货吗？"),
    ("Did the other {x} cost ${a}?", "刚才另外那批{x}要{a}美金吗？"),
    ("Keep both on my list until I know more.", "先把两件都留着再说。"),
    ("Which type would go with my {x}?", "给{x}搭配什么比较好？"),
    ("What was the price I gave you for {x}?", "我给{x}定的预算是多少来着？"),
    ("I don't want to go on to another page.", "我不想接着往后翻了。"),
    ("I haven't decided which end of the {x} list to look at.", "还没想好看{x}这一页的哪一头。"),
    ("What is the total price of these {x}?", "这些{x}总共多少钱？"),
)


# Alternate the position of the page clause, including after a choice.
# A reference to an earlier preference is independent of a page advance.
TRAILING = {
    "visible": (
        ("in the {x} you just showed me", "就在你刚才展示的{x}里"),
        ("from this set of {x}", "用当前显示的{x}"),
        ("on the current page of {x}", "就看眼前这页{x}"),
        ("here among these {x}", "从这批{x}选"),
        ("in this new group of {x}", "只在刚出来的这批{x}里"),
    ),
    "advance": (
        ("in the batch of {x} after this one", "用再翻一页后的{x}"),
        ("on the following {x} page", "在接下来的新一页{x}里"),
        ("on the page that follows this set of {x}", "用{x}下一屏的结果"),
        ("one page forward on the {x} search", "把{x}的页面再往前翻一次再操作"),
        ("in the next lot of {x} you find me", "另找下一批{x}"),
        ("on the screen after the current batch of {x}", "先翻到{x}后一页再做"),
    ),
    "restore": (
        ("back on my old {x} list", "要回到之前的{x}再做"),
        ("when you return to my original {x} results", "换回那次搜的{x}以后再操作"),
        ("using the saved search for {x}", "把{x}老条件调回来再做"),
    ),
}


def place(sentence, frame, trailing):
    if not trailing:
        return compose(frame, sentence, False)
    en, zh = sentence
    return (
        en[0].upper() + en[1:].rstrip(".") + " " + frame[0] + ".",
        zh.rstrip("。") + "，" + frame[1] + "。",
    )


def page_terms(rows=384):
    rng = Random(30617)
    names = articles()
    for _ in range(rows):
        mode = rng.choice(MODES)
        x, y = rng.sample(names, 2)
        a = str(rng.randint(31, 194))
        left, right, two = rng.choice(TWO)
        single, one = rng.choice(ONE)
        words = {"x": x[1:], "y": y[1:], "one": one, "two": two, "a": (a, a)}
        action = rng.choice(DETAILS)
        earlier = rng.choice(tuple(PICK))
        imperative = rng.choice(PICK[earlier])
        trailing = bool(rng.getrandbits(1))
        for address, frame in (TRAILING if trailing else PAGES).items():
            reference = fill(rng.choice(frame), **words)
            for phrase, op, review, i, j in (
                (action, "details", "other", single, "none"),
                (("compare {two} for me.", "帮我比较下{two}。"), "compare", "other", left, right),
            ):
                for text in place(fill(phrase, **words), reference, trailing):
                    yield Example(mode, text, (address, op, review, "other", "none", i, j))
            # Change the preference while holding the positions and page fixed.
            for goal, choices in CRITERIA.items():
                rule = fill(rng.choice(choices), **words)
                suffix = fill(imperative, rule=rule, **words)
                for text in place(suffix, reference, trailing):
                    yield Example(mode, text, (address, goal, earlier, "other", "none", left, right))
        for text in fill(rng.choice(CONTROLS), **words):
            yield Example(mode, text, ("other", "other", "other", "other", "none", "other", "other"))


def named_products():
    """Keep true product descriptions after excluding page commands.

    Use the two existing curricula, including their priced variants.
    Neither the category sequence nor a test conversation enters the fit.
    """
    from backend.qwen_policy import prompt

    from . import attribute_examples, description_examples

    batches, descriptions = description_examples.groups()
    batches["attributes"], attributes = attribute_examples.dataset()
    if descriptions.keys() & attributes.keys():
        raise ValueError("Training inputs must be unique across category tasks")
    labels = {text: key for text, key in (descriptions | attributes).items() if key}
    return {
        name: [r for r in rows if prompt(r.state, r.message) in labels] for name, rows in batches.items()
    }, labels


def dataset():
    return labelled_batches(FIELDS.values(), ("terms", paired_terms()), ("page_terms", page_terms()))
