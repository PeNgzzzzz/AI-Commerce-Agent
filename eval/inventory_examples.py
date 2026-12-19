"""Bilingual contrasts for the source of a limit and what may change with it.

Hold the category names, amount and request context fixed while varying
only the instruction about availability. A question, a description of a
prior search and a refusal are separate from permission to lift a filter.
"""

from random import Random

from backend.stock_intent import FIELDS

from .clause_examples import WORDS
from .condition_examples import compose, labelled_batches
from .context_examples import fill
from .intent_examples import articles
from .pointer_examples import Example
from .transition_examples import MODES

REQUESTS = {
    "to_first": (
        ("Show {x} on the {p} from {y}, for this order.", "另外这单想查{x}，照{y}先前的{p}来。"),
        ("Let's use for {x} whatever {p} we gave {y}.", "准备买{x}时借一下给{y}的{p}。"),
        ("For our {x} please reuse the {y} {p}.", "把{x}改成用刚才{y}那份{p}。"),
        ("The {p} I want for {x} is the latest one from {y}.", "请将{x}的{p}改成{y}之前留的数字。"),
        ("Can I have a page of {x} using the {p} on {y}?", "能先按{x}来查，金额照搬{y}的{p}吗？"),
        ("Quote {x} within the {p} we already have for {y}.", "{x}这边沿着给{y}定过的{p}来搜。"),
        ("It's {x} I need now. Apply the {p} from {y}.", "轮到{x}了，拿{y}的{p}再找些来。"),
        ("For a change I'd like {x} limited to the {p} on {y}.", "接着是{x}，你帮忙照{y}的那个{p}筛。"),
    ),
    "to_last": (
        ("The {p} we put on {x} is what I intend to pay for {y}.", "刚才说的{x}那个{p}，也用它来查{y}。"),
        ("Pass the {p} for {x} to a new page of {y}.", "借给{x}的{p}，我这次要看{y}。"),
        ("Keep our {x} {p} for this request about {y}.", "照着{x}上次的{p}往下找{y}。"),
        ("As per the {p} for {x}, give me some {y} instead.", "就用{x}那里定的{p}，换组{y}。"),
        ("We settled the {p} on {x}. Can we try {y} at that amount?", "给{x}的{p}能不能转去买{y}？"),
        (
            "Having settled on a {p} for {x}, I need {y} at that same figure.",
            "从{x}的{p}照搬金额给{y}用吧。",
        ),
        ("The old {x} {p} should get me some {y}. Have a look.", "{x}后来说好的{p}也可以给{y}用，再看看。"),
        (
            "Please put the {x} {p} straight onto the next category, {y}.",
            "先把{x}定好的{p}拿过来，再替我挑{y}。",
        ),
    ),
    "own": (
        ("Go back to {x} on their own {p} from the start.", "还是查{x}，它自己的{p}别跟着当前这组改。"),
        (
            "Keep the {p} for {x} from before we went on to {y}.",
            "我要{x}那份原来的{p}，该数字是在查{y}之前定的。",
        ),
        (
            "Don't use the {p} from {y}. Bring back {x} on their own terms for price.",
            "不要{y}的{p}，调出{x}自己先前的金额来搜。",
        ),
        ("Back to {x}. Their previous {p} suits me.", "回到{x}，按它的老{p}来算就可以。"),
        ("Search for {x} again on the {p} I last gave that category.", "{x}按最近自己那条{p}再找找。"),
    ),
    "active": (
        ("Match the {p} on this page when you look for {x}.", "这次{x}的{p}跟着当前清单来。"),
        (
            "Instead of their old {p}, I'd like {x} using this page's amount.",
            "{x}别沿用自己原先的{p}，改跟当前的。",
        ),
        (
            "Get {x} with the current {p} applied in place of the older one.",
            "新的{x}照眼前这一页的{p}重新限定。",
        ),
        ("Please move this {p} from the ones on display to {x}.", "把目前这些的{p}转给{x}用，找下有哪些。"),
    ),
    "restore": (
        ("Get back the {x} results I looked at earlier today.", "找回今天刚才我看过的那批{x}吧。"),
        (
            "I'd like that {x} screen one more time with my earlier choices.",
            "把{x}按我之前选好的条件再调一调。",
        ),
        ("Let's pick up my search for {x} right where we left it.", "接着照那次搜{x}的条件查一遍。"),
        ("Use my latest settings for another look at {x}.", "再看次{x}，它之前最后那套限制别忘了。"),
    ),
    "new": (
        ("We have to pick out some {x} for the company.", "公司这次得采购几件{x}。"),
        ("Is there a choice of {x} for our day out?", "这回外出我还想挑点{x}带着。"),
        ("Could I look at a few {x} for the festival?", "为了过节，能找几件{x}吗？"),
        ("On to {x} for my next purchase.", "我下一项开支是{x}，帮忙列几种。"),
    ),
    "revise": (
        ("On this search we need a lower spending limit.", "这批单价还是高，得再降一下。"),
        ("I would like to amend the amount for these {x}.", "这组{x}的价格我决定再调一次。"),
        ("Bring back {x} with this adjustment.", "查回原来的{x}，只改一下条件。"),
        ("Let's reconsider how much to pay for the current results.", "手上这批的价格想重新设一下。"),
    ),
    "other": (
        ("Tell me how the two leading {x} compare before I decide.", "选购前先给我比比上头那两个{x}。"),
        ("Read the description of the bottom {x} listing for me.", "帮忙念一下{x}最底下那条的详细说明。"),
        ("A further page of {x} would be useful.", "我还想接着浏览多一页{x}。"),
        (
            "I'd favor the cheaper of the outer two items shown here. Choose one.",
            "当前列表的头尾两个请推荐一个更经济的。",
        ),
    ),
}

# Change only the inventory speech act. A stocking requirement may be
# asserted directly or by excluding unavailable items.
INVENTORY = {
    "require": (
        ("Each result has to be in stock when I order.", "这回每种都要求有现货才看。"),
        ("Please remove the sold-out entries from consideration.", "暂时缺货的先排除在外。"),
        ("I need these in stock for delivery.", "需要这些现在有库存，方便送货。"),
        ("Leave out any listing that's unavailable.", "没货的那部分请你别加进来。"),
        ("No out-of-stock items should appear.", "不许把售罄款也放进来。"),
        ("Only include things that can ship from stock.", "请帮忙筛成手上有货能发的。"),
        ("Restrict the search to what's actually in stock.", "库存要查，只选现在有的。"),
        ("Cut the list to what you have available now.", "仅限于当下有现货的那些。"),
        ("I don't want to see listings that are sold out.", "我不想看没有库存的东西。"),
        ("If you have no stock, leave those items out.", "没库存的话不要给我列出来。"),
        ("Check availability, I need stock on hand.", "帮忙确认一下，只让我看有货的。"),
        ("I can't consider back orders so please require stock.", "等不了补货，要有现货。"),
    ),
    "release": (
        ("Drop the condition about being in stock for these.", "现货这点对这组就不用算了。"),
        ("It doesn't matter whether you have these in stock.", "现在是不是有货都不影响。"),
        ("It's okay if the item is out of stock.", "哪怕没现货也能考虑。"),
        ("Leave the old stock check behind when you search.", "别把那项库存检查顺手搬过来。"),
        ("We won't insist on them being in stock.", "不要求这批都有货。"),
        ("Include any options that have already sold out.", "已经卖光的选项也包含进来吧。"),
        ("I can consider pieces that aren't available right now.", "没库存的款式我也能考虑。"),
        ("I'm waiving the condition that you have them in stock.", "原先非有货才看的条件作废。"),
        ("There's no need for you to check availability on this one.", "对这份结果不必再筛现货。"),
        ("Don't copy the old stock restriction to this search.", "原来的库存要求就先别照抄了。"),
        ("Allow unavailable products on this page too.", "这一页也可以有售完的商品。"),
        ("For inventory, leave that requirement out.", "货源那项就不跟过去了。"),
        (
            "All I want to carry over is the amount, not the in-stock rule.",
            "只沿用数字，不用沿用有库存那条规定。",
        ),
        ("Let me browse both available and unavailable choices.", "现货和没货的我都想翻翻。"),
        ("As to stock on hand, you can ignore that condition.", "有没有库存这一条现在可以不管。"),
        ("The item being sold out is fine with us.", "已经卖完也没什么关系。"),
        ("I'm happy for you to show out-of-stock entries as well.", "也请显示出没有货的那些。"),
        ("In-stock status needn't be checked for this.", "不必查这些是不是有库存。"),
        ("For these, having stock right now is optional.", "不强求现在就能有现货。"),
        ("No need to bring the availability check across.", "库存限制这一点不用跟着变过来。"),
        ("We'll look even if your inventory is empty.", "你这边没有现货也可以给我展示。"),
        ("You can lift the filter that limits it to stock on hand.", "只要有库存这个筛选项可以取消。"),
    ),
    "keep": (
        ("Carry the stock condition forward exactly as before.", "库存方面的筛选要一并保留下来。"),
        ("Keep the requirement about stock the same.", "库存条件跟那时一模一样。"),
        ("Keep my last availability setting as it was.", "用我上次选的现货条件，照旧。"),
        ("Remember to apply the stock check from that search.", "查库存那项记得一起带过去。"),
        ("Stick with my previous choice about stock.", "现货这事还照上一回选的处理。"),
        ("Retain the stock restriction too.", "原先那条库存规定也留着。"),
        ("Transfer the setting for stock on hand as well.", "还要继承先前关于有货的条件。"),
        ("I'll need that very same availability rule here.", "我在这里要同样的库存要求。"),
    ),
    "deny": (
        ("Don't drop the condition about being in stock for these.", "现货这点不可以不管。"),
        ("It isn't okay if the item is out of stock.", "没现货可不行。"),
        ("I have not agreed to let you show sold-out listings.", "我可没答应让你放进没库存的款。"),
        ("You cannot waive the in-stock requirement.", "不能解除必须有货的条件。"),
        ("I never said that availability didn't matter.", "我没说现货无所谓。"),
        ("Please don't let the stock restriction disappear.", "请不要让库存限制消失。"),
        ("I do not consent to lifting my availability filter.", "不允许把我设的有货筛选关掉。"),
        ("Don't just assume unavailable options are fine.", "别觉得没货的东西我也能接受。"),
        ("We can't consider pieces that aren't available right now.", "没库存的款式我不会考虑。"),
        ("You can't lift the filter that limits it to stock on hand.", "只要有库存这个筛选项不能取消。"),
        ("There's no permission to include out-of-stock items.", "我没同意你搜索缺货的。"),
        ("Don't forget the stock requirement when you search.", "别忘了只看现货的要求。"),
        ("I don't want you to skip checking stock.", "现货要求别拿掉，不能漏查。"),
        ("I am not asking you to waive the stock check.", "不是让你把库存要求免掉。"),
    ),
    "ask": (
        ("Would I be able to include the sold-out ones?", "我能把没货的也加进来吗？"),
        ("Can you drop the condition about being in stock?", "有库存这条可以撤掉吗？"),
        ("What happens if we remove that availability filter?", "如果不管现货会怎样？"),
        ("Is it possible to see unavailable items too?", "也可以看售完的商品吗？"),
        ("I might drop the stock requirement tomorrow.", "也许明天我不再要求有货。"),
        (
            "Only if I agree later can you include out-of-stock listings.",
            "等以后我同意你才可以给我看缺货的。",
        ),
        ("Would the list change if there were no stock filter?", "假如库存不设限会有变化吗？"),
        ("I haven't decided whether I want the sold-out items.", "我还没决定要不要看缺货的。"),
    ),
    "mention": (
        ("The original selection was limited to in-stock entries.", "最早那批上面写着有库存。"),
        ("My friend had a stock filter on another search.", "朋友的搜索设了现货要求。"),
        ("The full price is shown even when an item is out of stock.", "就算没库存，原价也会显示。"),
        ("I know we allowed sold-out pieces on the other list.", "我知道上份清单里允许了没货的。"),
        ("The store sometimes gets more stock on Mondays.", "店里平时到周一会补货。"),
        ("Last week I could see unavailable items.", "我上周能看到缺货的商品。"),
        ("A different department doesn't track inventory.", "另一个部门没有库存记录。"),
        ("We left the stock filter off for a different order.", "别的单子我们曾经没加现货要求。"),
    ),
    "none": (
        ("", ""),
        ("Just give me the results for this item.", "只列这类的搜索结果就好。"),
        ("That's a price change only.", "这回我动的只有价位。"),
        ("Keep that ceiling firm.", "上限一定要守住。"),
    ),
}

AMOUNTS = {
    "lt": (
        ("The upper boundary is ${a}, exclusive.", "金额上限是{a}美元，不包括上限本身。"),
        ("Anything from ${a} upward is too much.", "到了{a}美元或者更贵都不考虑。"),
        ("Make ${a} the cutoff but leave that exact price out.", "最多只能接近{a}美元，不要到这个数。"),
        ("I need it to come in below ${a} including any markdown.", "给我不到{a}美元的，刚好这个钱不行。"),
        ("A full ${a} would be too high, stay below it.", "只能低于{a}美元，等于它的也不要。"),
        ("Please keep each item strictly under ${a}.", "我说的限制不含{a}美元，只要以下的。"),
    ),
    "le": (
        ("My upper boundary is ${a}, inclusive.", "价格到{a}美元为止，刚好等于也行。"),
        ("${a} is as high as I'd be willing to go.", "我愿意花的最高数额是{a}美元。"),
        ("The most I could put toward each item is ${a}.", "单件的天花板调成{a}美元，可以取到。"),
        ("Make ${a} my upper price for each.", "每样的开销定为{a}美元以内。"),
        ("${a} would be my maximum this time.", "这次最高愿意给{a}美元。"),
        ("Don't let the cost exceed ${a} per unit.", "按每件不高于{a}美元来算。"),
    ),
    "ge": (("Start the price range at ${a} per item.", "价格从{a}美元起步。"),),
    "gt": (("Please price this above ${a}, excluding that amount.", "请确保单价要大于{a}美元。"),),
    "reject": (
        ("There was a ${a} fee for delivery last month.", "上个月送货费花了{a}美元。"),
        ("I've already spent ${a} on my other order.", "我给其他订单付过{a}美元。"),
        ("I haven't decided whether I can pay ${a}.", "我没决定能否付得起{a}美元。"),
        ("The last price I saw in the window was ${a}.", "之前橱窗上有标价{a}美元。"),
    ),
}


# A second named list can be a donor or a contrast. Teach the two
# resulting addresses even when both names and the stock clause stay fixed.
# Each entry asks for x. Some clauses introduce y first.
REFERENCES = (
    (
        (
            "Give me {x} with their own {p}, irrespective of what we chose for {y}.",
            "继续选{x}，照自己的{p}，跟{y}无关。",
        ),
        (
            "Give me {x} with their {p} replaced by what we chose for {y}.",
            "继续选{x}，把自己的{p}换成给{y}定的。",
        ),
    ),
    (
        (
            "Revisit {x}. Their {p} dates back to our discussion before {y}.",
            "翻到{x}，照查{y}以前设的那份{p}。",
        ),
        (
            "Revisit {x}. Their {p} should match what we decided when discussing {y}.",
            "翻到{x}，照查{y}时新设的那份{p}。",
        ),
    ),
    (
        (
            "Bring up {x}. I mean the {p} we left on those, as opposed to {y}.",
            "调出{x}吧，要它自己那笔{p}，不用{y}那笔。",
        ),
        (
            "Bring up {x}. I mean the {p} we left on {y}, as opposed to their own.",
            "调出{x}吧，别用它自己的{p}，要{y}那笔。",
        ),
    ),
    (
        (
            "We looked at {y} last. For {x}, keep their separate {p}.",
            "刚刚看了{y}，接下来买{x}时各用各的{p}。",
        ),
        (
            "We looked at {y} last. For {x}, apply that very same {p}.",
            "刚刚看了{y}，接下来买{x}时跟它用相同的{p}。",
        ),
    ),
    (
        (
            "Leave the {y} {p} alone and find {x} using their earlier figure.",
            "别管{y}的{p}，去查{x}自己之前的数能买哪些。",
        ),
        (
            "Take the {y} {p} over to {x}, replacing their earlier figure.",
            "拿{y}的{p}去查{x}，把它自己之前的数字顶掉。",
        ),
    ),
    (
        (
            "Keep the {y} {p} out of my {x} search. Use the one saved there.",
            "不参考{y}的{p}，再看{x}，照它最后单独定的。",
        ),
        (
            "Bring the {y} {p} into my {x} search. Don't use the one saved there.",
            "参考{y}的{p}，再看{x}，别照它最后单独定的。",
        ),
    ),
    (
        (
            "For {x}, use the last {p} I gave you for {x}. Put the {y} order aside.",
            "选{x}时按我最近给{x}设的{p}，{y}的先搁置。",
        ),
        (
            "For {x}, use the last {p} I gave you for {y}. Put the old {x} figure aside.",
            "选{x}时按我最近给{y}设的{p}，{x}的先搁置。",
        ),
    ),
    (
        (
            "Find {x} as we left them before switching to {y}. I want that original {p}.",
            "找回{x}，用换去{y}之前商量好的原{p}。",
        ),
        (
            "Find {x} as if we had given them the {y} {p}. Ignore their old one.",
            "找回{x}，改按后来商量好的{y}那一份{p}。",
        ),
    ),
    (
        (
            "Treat {y} as a separate purchase. Quote {x} using their own {p}.",
            "把{y}当成单独一项，看看{x}自己原定的{p}够买什么。",
        ),
        (
            "Treat {y} as the reference. Quote {x} using the {p} from that purchase.",
            "参照{y}，看看{x}按参照那项的{p}够买什么。",
        ),
    ),
    (
        (
            "When we left {y} I wanted to revisit {x} on the {p} they already had.",
            "看完{y}再看{x}，照它本身的{p}就好。",
        ),
        ("When we left {y} I wanted to reuse that {p} on {x}.", "看完{y}再看{x}，用刚才那组的{p}就好。"),
    ),
)


def address(role, pattern):
    if role != "own" or "{y}" not in pattern[0]:
        return role
    return "own_first" if pattern[0].index("{x}") < pattern[0].index("{y}") else "own_last"


def two_lists(rows=400):
    rng = Random(71891)
    names = articles()
    for _ in range(rows):
        x, y = rng.sample(names, 2)
        mode = rng.choice(MODES)
        reverse = bool(rng.getrandbits(1))
        words = {"x": x[1:], "y": y[1:], "p": rng.choice(WORDS)}
        terms = [
            (act, rng.choice(INVENTORY[act]))
            for act in ("require", "release", rng.choice(("keep", "none", "deny", "ask", "mention")))
        ]
        for alternatives in rng.sample(REFERENCES, 2):
            for prefix, pattern in zip(("own_", "to_"), alternatives, strict=True):
                side = address("own", pattern).removeprefix("own_")
                stem = fill(pattern, **words)
                for act, clause in terms:
                    for msg in compose(stem, clause, reverse):
                        yield Example(mode, msg, (prefix + side, "none", act))


def matched(rows=216):
    rng = Random(39826)
    names = articles()
    for _ in range(rows):
        x, y = rng.sample(names, 2)
        mode = rng.choice(MODES)
        words = {"x": x[1:], "y": y[1:], "p": rng.choice(WORDS)}
        reverse = bool(rng.getrandbits(1))
        # The same stock wording must work regardless of who owns the amount.
        choices = [(k, rng.choice(v)) for k, v in INVENTORY.items()]
        for role, options in REQUESTS.items():
            pattern = rng.choice(options)
            stem = fill(pattern, **words)
            op = "none"
            if role in {"new", "revise"}:
                op = rng.choice(("le", "lt", "le", "lt", "reject", "ge", "gt"))
                a = str(rng.randint(34, 182))
                stem = compose(stem, fill(rng.choice(AMOUNTS[op]), a=(a, a)), not reverse)
            for act, term in choices:
                for text in compose(stem, term, reverse):
                    yield Example(mode, text, (address(role, pattern), op, act))


def contrasts(rows=100):
    rng = Random(64223)
    names = articles()
    for _ in range(rows):
        x, y = rng.sample(names, 2)
        target, source = x[1:], y[1:]
        mode = rng.choice(MODES)
        # Change the direction or speaker without changing the stock cue.
        for role in ("to_first", "to_last", "own", "active"):
            pattern = rng.choice(REQUESTS[role])
            frame = fill(pattern, x=target, y=source, p=rng.choice(WORDS))
            release = rng.choice(INVENTORY["release"])
            for d, clause in (
                ("release", release),
                ("deny", ("I never said this. " + release[0], "我没说过“" + release[1] + "”")),
                (
                    "mention",
                    ("For the last order we said this. " + release[0], "上回的原话是“" + release[1] + "”"),
                ),
                ("require", rng.choice(INVENTORY["require"])),
            ):
                for text in compose(frame, clause, False):
                    yield Example(mode, text, (address(role, pattern), "none", d))


# In a second set the recipient can occur more than once. Contrast
# possession with replacement without relying on first/last mention or
# the adjacent product word. Both languages use the same slot order.
BUDGET_PAIRS = (
    (
        (
            "Find {x} at the {p} from our {x} search. Don't import it from {y}.",
            "再找{x}，按{x}自己设好的{p}，不搬{y}那份。",
        ),
        (
            "Find {x} at the {p} from our {y} search. Don't use the old {x} amount.",
            "再找{x}，按{y}设好的{p}，不用{x}自己那份。",
        ),
    ),
    (
        (
            "Find {x}. Use the {p} I assigned to {x} before we tried {y}.",
            "我要查{x}，{p}拿{x}自己原先设的，那时候还没开始看{y}。",
        ),
        (
            "Find {x}. Use the {p} I assigned to {y} after we tried {x}.",
            "我要查{x}，{p}拿{y}后来设的，那时候已经看过{x}了。",
        ),
    ),
    (
        (
            "Reopen {x}. Keep their {p} from before {y}, as we agreed on {x}.",
            "重开{x}，按开始看{y}以前就说好的{x}的{p}找。",
        ),
        (
            "Reopen {x}. Use the {p} agreed on for {y} to replace what we said for {x}.",
            "重开{x}，按之前说好的{y}的{p}，代替{x}原本定下的数。",
        ),
    ),
    (
        (
            "Go to {x}. Do not copy the {p} for {y} onto that order. Keep its own amount.",
            "去找{x}，不要把{y}的{p}抄到这单，按它本身的数。",
        ),
        (
            "Go to {x}. Copy the {p} for {y} onto that order in place of its own amount.",
            "去找{x}，把{y}的{p}抄到这单，不再用原先的数。",
        ),
    ),
    (
        (
            "I'd like to price {x} with their own {p} rather than the one for {y}.",
            "我打算先买{x}，按它本来的{p}，而不是{y}那一笔。",
        ),
        (
            "I'd like to price {x} with the {p} for {y} rather than their own.",
            "我打算先买{x}，按给{y}定的{p}，而不是它自己的那一笔。",
        ),
    ),
    (
        (
            "The {y} and {x} have different limits. Look for {x} on the second {p}.",
            "{y}和{x}的数字不一样，按后者的{p}去搜{x}。",
        ),
        (
            "The {y} and {x} have different limits. Look for {x} on the first {p}.",
            "{y}和{x}的数字不一样，按前者的{p}去搜{x}。",
        ),
    ),
    (
        (
            "I haven't given up on {y}, but look up {x} using the {p} for {x} alone.",
            "{y}我稍后再看，先找{x}，按给{x}的{p}就行。",
        ),
        (
            "I haven't given up on {y}. Look up {x} using the {p} for {y} alone.",
            "{y}我稍后再看，先找{x}，按给{y}的{p}就行。",
        ),
    ),
    (
        (
            "Having checked {y}, can we see {x} on their separate {p} as originally planned?",
            "查完{y}，能不能用{x}当初单独定的{p}再看一遍？",
        ),
        (
            "Having checked {y}, can we see {x} on exactly the same {p} as those?",
            "查完{y}，能不能让{x}也跟着用一样的{p}再看一遍？",
        ),
    ),
    (
        (
            "I won't import the {y} {p} for {x}. I need to see {x} using their own instead.",
            "不把{y}的{p}用在{x}上。重新搜{x}用它自己那份。",
        ),
        (
            "I'll import the {y} {p} for {x}. I need to see {x} using the imported one instead.",
            "把{y}的{p}用在{x}上。重新搜{x}就用借来的那份。",
        ),
    ),
    (
        (
            "Make a separate purchase from {y}. Show {x} at their original {p}.",
            "单独分开{y}这单，{x}用它以前的{p}再找。",
        ),
        (
            "Match the {p} from the {y} purchase. Show {x} at that amount.",
            "单独记下{y}的{p}，{x}套这笔刚记下的数再找。",
        ),
    ),
)

# Vary the position of a waiver independently from both addresses.
INVENTORY_SCOPES = {
    "release": (
        ("I accept temporarily unavailable results.", "暂时没货的也愿意看。"),
        ("Products that have sold out are acceptable.", "卖完的那些也接受。"),
        ("Leave the stock requirement behind.", "现货那项别一起搬。"),
        (
            "I'm happy to wait for a restock. Please include sold-out alternatives.",
            "可以等补货，没货的也列给我。",
        ),
        ("This list can include products with no stock.", "有货没货的都请显示出来。"),
    ),
    "require": (
        ("I only want items from stock.", "现货筛选必须留着。"),
        ("Now limit the results to stock on hand.", "只从有库存的商品里挑。"),
        ("Remove every sold-out product.", "把没货的全部删掉。"),
        ("Make sure these are currently available.", "记得要有现货才能放进来。"),
    ),
    "keep": INVENTORY["keep"],
    "none": INVENTORY["none"],
}


def repeated_names(rows=320):
    rng = Random(77103)
    names = articles()
    for _ in range(rows):
        x, y = rng.sample(names, 2)
        mode = rng.choice(MODES)
        words = {"x": x[1:], "y": y[1:], "p": rng.choice(WORDS)}
        reverse = bool(rng.getrandbits(1))
        terms = [(act, rng.choice(choices)) for act, choices in INVENTORY_SCOPES.items()]
        for pattern in rng.sample(BUDGET_PAIRS, 2):
            for operation, clause in zip(("own_", "to_"), pattern, strict=True):
                recipient = address("own", clause).removeprefix("own_")
                for change, term in terms:
                    for msg in compose(fill(clause, **words), term, reverse):
                        yield Example(mode, msg, (operation + recipient, "none", change))


def dataset():
    return labelled_batches(
        FIELDS,
        ("inventory", matched()),
        ("scope", contrasts()),
        ("owner", two_lists()),
        ("repeated", repeated_names()),
    )
