"""Counterfactual price, inventory and target clauses on the training vocabulary.

Change one clause at a time in each language. Rejection means do not
infer an absolute product price. It is not a negative numeric bound.
"""

from random import Random

from backend.clauses import FIELDS

from .condition_examples import compose, labelled_batches
from .context_examples import fill
from .intent_examples import articles
from .pointer_examples import Example
from .transition_examples import MODES

# The maximum may be an allocation, a revision or a price per item.
# Do not treat the mere presence of currency as evidence of a limit.
MONEY = {
    "le": (
        ("I'm budgeting ${a} apiece.", "单件预算按{a}美元算。"),
        ("An allowance of ${a} per item.", "给这项的额度是{a}美元。"),
        ("My highest bid is ${a}.", "出价不能高于{a}美元。"),
        ("For each, I can spend ${a}.", "每件我能花{a}美元。"),
        ("Set aside ${a} for this.", "最多给这类留{a}美金。"),
        ("I've got ${a} per unit.", "每样就给{a}美元的预算。"),
        ("Use a ${a} ceiling for now.", "限价定在{a}美元。"),
        ("My remaining allowance is ${a}.", "剩的预算有{a}美元。"),
        ("Set my spend limit at ${a}.", "单价最高{a}美元，含本数。"),
        ("Tighten my maximum to ${a}.", "最高金额降到{a}美金。"),
        ("I have ${a} left to spend.", "我能出的最高价是{a}美元。"),
        ("Move my spending limit down to ${a}.", "把这项的预算下调至{a}美元。"),
        ("Make it up to ${a} now.", "单价缩到{a}美元以内。"),
        ("My allowance per item went down to ${a}.", "每件最高出到{a}美金就行。"),
        ("I can pay ${a} at most.", "上限按{a}美金看。"),
        ("Cut the amount to ${a}.", "开销压到{a}美元。"),
        ("Only the amount changes, to ${a}.", "最高花费换成{a}美元。"),
        ("Lower the allowed price to ${a}.", "最高只能接受{a}美元。"),
    ),
    "lt": (
        ("Be sure to stay strictly below ${a}.", "我只出低于{a}美元的价钱。"),
        ("Even ${a} would cost too much.", "到{a}美元就太贵。"),
        ("Keep the spend under ${a}.", "费用不能达到{a}美元。"),
        ("The amount needs to come in below ${a}.", "改到不足{a}美元。"),
        ("The ceiling is ${a}, exclusive.", "把单价减到{a}美元以下，不能含{a}。"),
        ("Go below ${a} this time.", "单价要不到{a}美元。"),
        ("Make it less than ${a} each.", "每个都要少于{a}美元。"),
    ),
    "ge": (
        ("My starting price is ${a}.", "能接受的最低价是{a}美金。"),
        ("I want to spend at least ${a}.", "至少要花到{a}美元。"),
        ("A minimum of ${a} this time.", "这次下限按{a}美元来。"),
        ("Set the floor at ${a}.", "最低得出到{a}美元。"),
    ),
    "gt": (
        ("Keep the price strictly over ${a}.", "这次要价钱高于{a}美元。"),
        ("I need an amount above ${a}.", "价格必须超过{a}美金。"),
        ("More than ${a} a piece, please.", "每个都贵过{a}美元才行。"),
        ("At ${a} it's still too cheap.", "才{a}美元太便宜了。"),
    ),
    "reject": (
        ("The shipping allowance is ${a}.", "我能付的运费是{a}美元。"),
        ("I don't agree to the ${a} ceiling.", "没同意把预算调到{a}美金。"),
        ("Reduce the amount by ${a}.", "我打算把花费减少{a}美元。"),
        ("I once spent ${a}.", "我上回买花掉了{a}美金。"),
        ("My discount is ${a} on each.", "单件折扣有{a}美金。"),
        ("If I had ${a} per item.", "假如每件可以花{a}美元。"),
        ("Was ${a} the limit we had?", "之前最高是不是按{a}美元算的？"),
        ("It used to be ${a} before tax.", "上次没含税是{a}美金。"),
        ("I'd put the total at roughly ${a}.", "大概每单{a}美元。"),
        ("Why would I set aside ${a}?", "怎么要留到{a}美元呢？"),
        ("For ${a} off I would reconsider.", "能便宜{a}美元我再考虑。"),
        ("The down payment is ${a}.", "预付款{a}美元。"),
        ("Keep it at ${a} exactly.", "只要正好{a}美元的。"),
        ("Do not lower it to ${a}.", "不是调成{a}美金。"),
        ("I'm thinking about ${a}.", "我还在考虑{a}美元行不行。"),
    ),
}
REQUEST = {
    "new": (
        ("Another search, this time {x}.", "另列一下{x}。"),
        ("We also need {x}.", "空下来再找点{x}。"),
        ("Give me a new list of {x}.", "新开一栏{x}。"),
        ("Any options for {x}?", "有哪些{x}能挑？"),
        ("Look for {x} separately.", "我想另查{x}。"),
        ("Pick out some {x} for a trip.", "出门用的{x}搜一下。"),
        ("For work, can I browse {x}?", "上班用，想查{x}。"),
    ),
    "revise": (
        ("Let's revise the ones already here.", "把手头这些调整一下。"),
        ("Stay with this selection.", "还是要这批。"),
        ("For these, revise my filters.", "对眼前这组改一下筛选。"),
        ("Change the amount on this page.", "当前这个清单要改限价。"),
        ("Just amend what you showed me.", "刚才列出来的那些调一下。"),
        ("Use the following on these instead.", "给我按这个改一下这几款。"),
    ),
    "restore": (
        ("Revisit {x} with my changes.", "再看原来调过的{x}。"),
        ("For {x}, go back to where we stopped.", "{x}还原到最后一次。"),
        ("Please bring my {x} back.", "前面存的{x}给我调回去。"),
        ("Return to my last {x} search.", "恢复我最后那组{x}。"),
        ("Restore the revised {x} selection.", "切回改过条件的{x}。"),
        ("Reopen the earlier results for {x}.", "拉回我之前筛的{x}。"),
        ("I'd like my saved {x} again.", "我要原先保存的{x}清单。"),
    ),
}
STOCK = {
    "release": (
        ("Allow any level of stock.", "库存有无都可以。"),
        ("Don't use a stock requirement.", "不对库存做限制。"),
        ("Whether in stock or not.", "有货没货都列出来。"),
        ("Remove the old availability clause.", "请撤掉现货这项限制。"),
        ("Turn off the stock filter.", "库存这条筛选关掉。"),
        ("Disregard stock for this search.", "这边不用沿用有货要求。"),
        ("This time I don't require stock.", "现货不用带过去。"),
        ("Stock can be ignored here.", "现货这个限制就不继承了。"),
        ("No stock limit, please.", "无论有没有货都找。"),
        ("Take the in-stock requirement off.", "库存也不设门槛。"),
        ("Leave availability out of it.", "现货这点不套用。"),
        ("Don't make availability a condition.", "库存这条不用管。"),
    ),
    "require": (
        ("Stock is mandatory for this.", "库存一定得有。"),
        ("Only what's in stock, please.", "只能放进来现货。"),
        ("Make sure you have stock available.", "确定在库有货才给我。"),
        ("Limit the results to stock on hand.", "只要现货里的选择。"),
        ("Stocked items only.", "现货才列出来。"),
        ("Make availability mandatory.", "给我加个库存要求。"),
        ("Keep requiring stock.", "依旧必须有货。"),
        ("Ready from stock, please.", "库存不够的不要。"),
        ("Don't include items that are sold out.", "没有货的就不显示。"),
        ("Don't lift the stock filter.", "不能去掉现货要求。"),
    ),
    "keep": (
        ("Leave the stock setting alone.", "原来的库存设置不动。"),
        ("Use the same availability policy.", "把库存要求一并用上。"),
        ("Carry that stock condition too.", "库存那条也照搬。"),
        ("Don't change the stock setting.", "库存条件请别动。"),
        ("Keep whatever I asked about stock.", "现货要求跟着走。"),
    ),
    "other": (
        ("That's for the trip tomorrow.", "明天出门用。"),
        ("While I discuss the rest.", "其他的稍后再决定。"),
        ("With no change to the colour.", "颜色别动就行。"),
        ("Do we have to require stock?", "是不是一定要有货？"),
        ("Not certain about removing stock.", "还没决定是否放开库存。"),
        ("", ""),
        ("", ""),
        ("", ""),
    ),
}

# With one product noun the price can be its own or the active one.
# With two, vary which noun is the donor using the same price vocabulary.
WORDS = (
    ("budget", "预算"),
    ("revised allowance", "修改后的预算"),
    ("allocation", "额度"),
    ("last price limit", "之前的价格上限"),
    ("price ceiling", "限额"),
    ("amount set aside", "那笔钱"),
    ("adjusted maximum", "最新的最高价"),
    ("spending limit", "消费上限"),
    ("reduced cap", "压低后的限价"),
)
OWNERS = {
    "own": (
        ("Show {x} again on their original {p}.", "{x}调回来，用它本来的{p}。"),
        ("Use the {p} those {x} had earlier.", "我要{x}自己之前定下的{p}。"),
        ("Check {x} at the {p} I left them with.", "换回{x}时沿用上次给它的{p}。"),
        ("Back to {x} at their own {p}.", "回头找{x}，原先那一项的{p}就行。"),
        ("Let's return to {x} with the {p} we agreed on for them.", "恢复{x}，拿它那次自己的{p}。"),
    ),
    "active": (
        ("Show {x} with the {p} applied to these results.", "{x}也查，用眼前的{p}。"),
        ("Use the current page's {p} to show me {x}.", "借正在看的商品的{p}查{x}。"),
        ("Check {x} at the {p} from what I see here.", "换回{x}时借用我面前这批的{p}。"),
        ("Back to {x} but use the present search's {p}.", "回头找{x}，照当前这一项的{p}来。"),
        ("Can I see {x} at the {p} we're using right now?", "{x}按这页显示的{p}处理吧。"),
    ),
    "to_first": (
        ("Search for {x} and borrow only the {p} given to {y}.", "找{x}，只借给{y}定的{p}。"),
        ("I'd like {x} too within the {p} for {y}.", "想给{x}照用{y}的{p}。"),
        ("For {x} reuse nothing except the {p} from {y}.", "再查{x}，只取{y}的{p}。"),
        ("Give me {x} at the same {p} as my {y}.", "{x}按{y}那次的{p}就行。"),
        ("Let {x} inherit just the {p} of {y}.", "把{x}换成用{y}的{p}。"),
    ),
    "to_last": (
        ("The {p} assigned to {x} should work for {y} too.", "当时给{x}的{p}用到{y}。"),
        ("With the {p} on {x} as my only limit, show {y}.", "照{x}的{p}筛一组{y}。"),
        ("Take only the {p} from {x} and use it on {y}.", "仅借用{x}那份{p}来挑{y}。"),
        ("On the {p} I just set for {x}, could we check {y}?", "我刚调过{x}的{p}，用那个金额找{y}。"),
        ("Reuse the {p} on {x} when finding {y}.", "参照{x}那边的{p}查询{y}。"),
    ),
}


# The same nouns can describe a complete saved search, a partial transfer
# or a requirement imposed independently. Balance those readings even
# when the noun closest to the search verb is the stock reference.
RETURN_FIELDS = (
    (
        "restore",
        "keep",
        (
            (
                "Retrieve my saved {x} results, including the {p} and the stock setting.",
                "找回上次的{x}，保留当时的{p}和库存条件。",
            ),
            (
                "I'd like the {x} selection after we amended the {p}. Keep that availability filter.",
                "调出我改完{p}的{x}清单，库存限制也别动。",
            ),
            (
                "Reopen the {x} page with both the old availability policy and the revised {p}.",
                "再看那批{x}，用它原来的库存设置和后来定的{p}。",
            ),
            (
                "Back to the {x} with all the same conditions, {p} and availability included.",
                "把{x}的全部筛选还原，{p}跟库存都算。",
            ),
            (
                "We changed the {p} for {x}. Pull those results up, same stock filter as then.",
                "我把{x}那笔{p}改过，恢复那份筛选，现货照旧。",
            ),
            (
                "The old {x} search with my latest {p} and inventory preference, please.",
                "我要我上一次搜{x}那样的{p}和现货设置，全都给我恢复。",
            ),
        ),
    ),
    (
        "restore",
        "require",
        (
            (
                "Show me the available {x} from the search where I adjusted the {p}.",
                "调完{p}再查的那些{x}，请重新列出有货的。",
            ),
            (
                "Reopen my {x} results with my old {p}, still only items in stock.",
                "翻回原来的{x}，在改过的{p}下依然只查现货。",
            ),
            (
                "Bring back those in-stock {x} I found after the change in {p}.",
                "先前由我改了{p}搜的现货{x}请再显示一遍。",
            ),
            (
                "Restore the {x} list including my {p}. I still require stock.",
                "请把{x}的{p}还原成改动后的设置，依然要有库存。",
            ),
            (
                "I changed that {p} earlier. Return to the in-stock {x} I got then.",
                "之前调整了{p}，想重新浏览那组有货的{x}。",
            ),
        ),
    ),
    (
        "restore",
        "release",
        (
            (
                "Reopen my {x} results at the revised {p}, with no stock requirement this time.",
                "把改过{p}的{x}还原，唯独不限制库存。",
            ),
            (
                "Restore all of my {x} settings including that {p}, but skip the stock filter.",
                "恢复{x}的所有筛选，{p}也要，库存这个要求免了。",
            ),
            (
                "Back to those {x} we got with my {p}. Include sold-out options as well.",
                "先前按{p}查到的{x}再给我一份，这回没货的也显示。",
            ),
        ),
    ),
    (
        "active",
        "require",
        (
            (
                "Use today's {p} from this list instead of the one for {x}, only in stock.",
                "回到{x}，改用眼下的{p}，仅要现货。",
            ),
            (
                "Apply the {p} of the things on screen to {x}. Require stock.",
                "换回{x}，需要有货，{p}就取自我现在看的这页。",
            ),
        ),
    ),
    (
        "active",
        "keep",
        (
            (
                "Go back to {x}, borrowing both the {p} and stock settings from the current page.",
                "换到{x}，{p}和库存设置全按我正在看的这一类来。",
            ),
            ("Apply this page's availability policy and {p} to {x}.", "把这页的库存要求和{p}都套到{x}上。"),
        ),
    ),
    (
        "active",
        "release",
        (
            (
                "Instead of their own {p}, find {x} at the current one and ignore stock.",
                "查一批{x}，用屏幕上这份{p}替代它自己的，不带库存要求。",
            ),
            (
                "From these results to {x}, take the {p} but don't apply the availability clause.",
                "把手上这组的{p}用来找{x}，这回不用搬现货条件。",
            ),
        ),
    ),
    (
        "own",
        "release",
        (
            (
                "Pull up {x} on their own {p} alone, regardless of availability.",
                "恢复{x}那次单独定的{p}，有货没货都给我看。",
            ),
            (
                "Just the {p} we saved for {x}, without the requirement for stock.",
                "重新查{x}的时候只要它最后的{p}，取消现货要求。",
            ),
        ),
    ),
    (
        "own",
        "require",
        (
            (
                "Find {x} with just the {p} from their earlier search. Add an availability filter.",
                "再查{x}，只保留之前给它的{p}，外加有货。",
            ),
            ("Use the {p} we left on {x}. Now require stock.", "先前查{x}时设的{p}再用上，只给我看现货。"),
        ),
    ),
    (
        "stock_only",
        "keep",
        (
            ("For {x}, take only the stock setting from this page.", "{x}另查一次，从这页仅借库存要求。"),
            ("Move to {x} and use just the in-stock restriction.", "给我换成{x}，只沿用现货限制。"),
            ("Bring across the availability setting alone for {x}.", "这组库存筛选单独复制给{x}。"),
        ),
    ),
    (
        "other",
        "other",
        (
            ("Which of my two {x} choices was in stock?", "我选的两种{x}哪款当时有货？"),
            ("What did I set for the {p} when I looked at {x}?", "我之前看{x}的{p}设成多少来着？"),
            ("About my {x}, is that in stock at this {p}?", "{x}现在能按这个{p}买到现货吗？"),
        ),
    ),
)


def paired_returns(rows=315):
    rng = Random(13723)
    names = articles()
    for _ in range(rows):
        x = rng.choice(names)
        price = rng.choice(WORDS)
        scene = rng.choice(MODES)
        for basis, stock, variants in RETURN_FIELDS:
            for message in fill(rng.choice(variants), x=x[1:], p=price):
                yield Example(scene, message, (basis, "none", stock))


def contrasts(rows=780):
    rng = Random(40932)
    names = articles()
    for i in range(rows):
        x, y = rng.sample(names, 2)
        number = str(rng.randint(28, 214))
        words = {"x": x[1:], "y": y[1:], "a": (number, number), "p": rng.choice(WORDS)}
        mode = rng.choice(MODES)
        reverse = bool(rng.getrandbits(1))
        role = rng.choice(tuple(REQUEST))
        lead = fill(rng.choice(REQUEST[role]), **words)
        stock = rng.choice(tuple(STOCK))
        clause = rng.choice(STOCK[stock])
        # Keep the product and inventory fixed while changing polarity.
        for op, options in MONEY.items():
            price = fill(rng.choice(options), **words)
            request = compose(lead, price, reverse)
            state = "start" if role == "new" and i % 2 else mode
            for message in compose(request, clause, not reverse):
                yield Example(state, message, (role, op, stock))
        # Contrast a new number, a return with no new amount, and a
        # transfer whose owner can be the active or a saved list.
        for basis, options in OWNERS.items():
            search = fill(rng.choice(options), **words)
            for message in compose(search, clause, reverse):
                yield Example(mode, message, (basis, "none", stock))
        # Flip availability independently, even in searches with amounts.
        basis = rng.choice(("restore", "restore", "own", "active", "to_first", "to_last", "new", "revise"))
        phrase = fill(rng.choice({**REQUEST, **OWNERS}[basis]), **words)
        op = "none"
        if basis in ("new", "revise") or (basis == "restore" and i % 3 == 0):
            op = rng.choice(("le", "le", "lt", "reject"))
            phrase = compose(phrase, fill(rng.choice(MONEY[op]), **words), reverse)
        for flag, options in STOCK.items():
            for message in compose(phrase, rng.choice(options), reverse):
                yield Example(mode, message, (basis, op, flag))
        # A generic shopping action cannot bestow a spending limit.
        other = rng.choice(
            (
                ("Which {x} did we choose for the money?", "那会儿挑{x}最后定了哪个价？"),
                ("Can I read the full description of the stock item at #2?", "在售的第二款请让我看详情。"),
                ("What's the stock status of those {x}?", "之前那批{x}还有库存吗？"),
                ("Compare the first two {x} for availability.", "{x}的前两款比较下库存。"),
                ("Are those {x} similar to the last item?", "这批{x}跟刚才最后一款接近吗？"),
                (
                    "Recommend the cheaper of the first and last {x}.",
                    "{x}目前开头和结尾的，帮我选个省钱的。",
                ),
                ("Go to the next page with the existing budget.", "原价钱过滤条件不动，再翻一页。"),
            )
        )
        for message in fill(other, **words):
            yield Example(mode, message, ("other", "none", "other"))


def dataset():
    return labelled_batches(FIELDS, ("clause_contrasts", contrasts()), ("clause_sources", paired_returns()))
