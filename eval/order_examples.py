"""Change the address of an operation without changing the product or amount.

Every displayed position occurs with past and current decisions. The same
category can be a return, a reset, the recipient of a transfer or an edit.
The addresses of earlier criteria are supervised without revealing whether
that criterion was price or rating.
"""

from random import Random

from backend.temporal import ORDER_FIELDS

from .condition_examples import labelled_batches
from .context_examples import fill
from .intent_examples import articles
from .pointer_examples import Example
from .transition_examples import MODES

# Each column is a plausible modifier of the same action, including
# cases where the noun separating "next" and "page" is itself a product.
VIEWS = (
    (("on this {x} screen", "这屏{x}中"), ("on the next {x} screen", "下一屏{x}中")),
    (("on the {x} page you just opened", "现在这页的{x}"), ("on the following {x} page", "下一页的{x}")),
    (
        ("in the {x} results already loaded", "当前页面{x}里"),
        ("in a further set of {x} results", "后面一页{x}里"),
    ),
    (("here among these {x}", "当前这批{x}"), ("one page ahead among the {x}", "下一批{x}")),
    (("on this new page", "刚出来的新页"), ("on the page after this one", "这页的下一页")),
    (
        ("from the {x} listings in front of us", "眼前这屏{x}"),
        ("from the {x} listings one page on", "再往后一屏{x}"),
    ),
    (
        ("in the batch we switched to earlier", "早就翻好的这一页"),
        ("in the batch you'll load when you advance", "翻到后面那一页时"),
    ),
    (
        ("on the page before we move again", "继续翻之前的这一页"),
        ("on my next page of {x}", "再给我一页{x}，在那一页"),
    ),
    (("on my latest page", "现在显示的这组"), ("on a page beyond this", "接着往下翻一页，在那里")),
    (
        ("from our fresh set of {x}", "刚换来的这批{x}"),
        ("from our following set of {x}", "请再给一组{x}，从里面"),
    ),
)

ACTIONS = (
    (("Stay here with {x} and ", "留在这批{x}，"), ("Get more {x} for me and ", "再来一批{x}，")),
    (("On the {x} I can see, ", "眼下的{x}里，"), ("Fetch a new set of {x} and ", "继续往下刷{x}，")),
    (("Now that you've turned a page, ", "已经翻页了，"), ("Once you turn another page, ", "翻过一页再")),
    (
        ("Having paged ahead already, ", "上轮翻完以后，现在"),
        ("Please page ahead, then ", "这回先翻一页，接下来"),
    ),
    (
        ("Use the new page already here and ", "用眼前这页"),
        ("Move on to the following {x} results and ", "把{x}的下页翻开，顺便"),
    ),
    (("Stay on these results. Please ", "先别换页，请"), ("One more page please. Then ", "多给我一页，再")),
)

PAIRS = (
    ("the top two", "最前头那两个"),
    ("the final two", "排最后的两个"),
    ("numbers 1 and 3", "一号和三号"),
    ("the last and the first", "最后和开头那两件"),
    ("the first and middle entries", "第一和中间那两个"),
    ("#2 and #3", "第2项与第3项"),
    ("the second one and the first one", "第二个和第一个"),
    ("entries three and two", "第三和第二款"),
    ("the first two suggestions", "第一对和第二对"),
    ("the middle and first ones", "中间那件和开头那件"),
    ("the end ones", "首尾两款"),
    ("items 3 and 1", "第三件与首件"),
)
SINGLES = (
    ("the top listing", "开头的款式"),
    ("the second one", "第二个"),
    ("the item between the other two", "夹在另外两个中间的那款"),
    ("the bottom one", "垫底那件"),
    ("the central entry", "正中的那个"),
    ("my last option", "末尾那个"),
)
BASIS = {
    "first": (
        ("what mattered when we first picked {x}", "最先选{x}时考虑的因素"),
        ("my initial way of choosing", "开头那一次挑选的标准"),
        ("my very earliest preference for {x}", "最早挑{x}时用过的办法"),
        ("the factor from our first decision", "第一次做决定那会儿的考虑"),
        ("my preference before I switched to price", "改成按价格之前的那个标准"),
        ("the criterion from before I changed to ratings", "改用星级以前的选法"),
        ("how I chose my original {x}", "最初选{x}那次的依据"),
        ("the priority that came first for me", "我最先用过的挑法"),
        ("my old criterion rather than my new one", "最初那套标准，不用最新的"),
        ("the way I picked the first time round", "头一回做选择的想法"),
    ),
    "latest": (
        ("what mattered when we last picked {x}", "上次选{x}时考虑的因素"),
        ("my current way of choosing", "刚刚那次挑选的标准"),
        ("my most recent preference for {x}", "上回挑{x}时用过的办法"),
        ("the factor from our last decision", "最后做决定那会儿的考虑"),
        ("my preference after I switched from price", "不再按价格之后的那个标准"),
        ("the criterion after I stopped going by ratings", "换掉按星级的要求之后的选法"),
        ("how I chose my latest {x}", "最近选{x}那次的依据"),
        ("the priority I used most recently", "我最后用过的挑法"),
        ("my latest criterion rather than my initial one", "最新那套标准，不用最初的"),
        ("the way I picked the previous time round", "上一回做选择的想法"),
    ),
    "price": (
        ("the lowest cost", "标价低的优先"),
        ("spending as little as possible", "少掏一点钱"),
        ("the smaller total on the receipt", "最后付款时金额较少"),
        ("avoiding the expensive option", "贵的那件排除"),
        ("price instead of my old preference", "改成省钱，不用老标准"),
        ("price, which now comes first", "价格现在最优先"),
        ("how much I'll save today", "今天能省多少钱"),
    ),
    "rating": (
        ("customer feedback scores", "买家给的星数高"),
        ("the higher customer rating", "顾客打分要高"),
        ("the number of stars first", "星级放第一"),
        ("ratings ahead of cost", "评分优先于价格"),
        ("reviews instead of my last preference", "改看评价，不用原来那套"),
        ("the better user review average", "买家平均分更高"),
        ("which is better reviewed overall", "总体口碑更好"),
    ),
}
SELECT = (
    ("make a choice between {items} based on {how}", "按{how}在{items}中推荐一件"),
    ("pick one of {items}, using {how}", "{items}选哪个按{how}决定"),
    ("use {how} to select a winner out of {items}", "用{how}来选{items}里的一个"),
    ("decide on {items} by {how}", "{items}里按{how}选一个"),
    ("look at {items} and go by {how} to make the call", "{items}做个决定，依据是{how}"),
    ("choose by {how} when looking at {items}", "怎么选就看{how}，从{items}里挑一件"),
)
UNSPECIFIED = (
    ("which of {items} is best", "{items}你觉得哪件更好"),
    ("advise me between {items}", "{items}选一件给我"),
    ("decide on one out of {items}", "帮我拿主意，{items}二选一"),
    ("pick the winner between {items} without using my old rule", "{items}里选一件，别用以前的偏好"),
)
INSPECT = (
    ("pull up the product listing for {one}", "把{one}的说明打开"),
    ("tell me everything about {one}", "给我说说{one}的详细情况"),
    ("inspect {one} in full", "我想了解{one}"),
    ("compare {items} for me", "帮忙对比{items}"),
    ("look for differences between {items}", "看看{items}有什么不同"),
    ("contrast {items} there", "把{items}摆一起看看"),
)
# In each row either the point in time or the noun next to the
# constraint changes. Price belongs to a list, not to a token position.
REVISITS = {
    "resume": (
        ("Show my {x} after the last decrease to the allowance.", "回到我降过预算后的那批{x}里面。"),
        ("I want my {x} back with all the terms we reached.", "我还想看看最后定下条件的那批{x}。"),
        ("I'd like to check my saved {x} as they stood after the edit.", "恢复我改过条件后的{x}列表。"),
        ("Review the {x} from just after the amount went up.", "把上调过金额后显示的{x}找回来。"),
        (
            "I revised the price range for {x} earlier. Let's load those results.",
            "先前{x}调过限价，请调出调过的那些。",
        ),
        (
            "Pull up {x} just as I left their price and stock settings.",
            "打开{x}，用走之前设好的金额和库存条件。",
        ),
        ("Reopen the list for {x} with its latest filters intact.", "取回原有的{x}，最后的筛选不要改。"),
        (
            "Get my earlier {x} after the change I made to their stock filter.",
            "把那次我改完库存筛选的{x}拿出来。",
        ),
        ("Can we go back to the {x} as I last adjusted them?", "是不是能调回最后调整后的那份{x}？"),
        ("Restore my {x} at the point where I raised the cap.", "我提高上限后那次{x}你再给我一次。"),
    ),
    "revise": (
        (
            "Change my previous requirements for {x}. Now I can pay up to ${a}.",
            "上回{x}的要求要改，价格按{a}美元以内来查。",
        ),
        (
            "For the {x} I asked about earlier, revise the maximum to ${a}.",
            "我先前那些{x}现在上限改为{a}美元。",
        ),
        ("Amend my old {x} search to stay below ${a}.", "之前{x}那次搜索调整成低于{a}美元。"),
        (
            "Update my original {x} list, putting the ceiling at ${a}.",
            "最初搜的{x}更新一下，现在顶多{a}美元。",
        ),
        (
            "Change that former selection of {x} to a ${a} maximum.",
            "我之前挑的{x}需要变动，金额限制到{a}美元。",
        ),
        (
            "Go back to {x} and this time cut their limit to ${a}.",
            "回头改下{x}那边的条件，价格降到{a}美元以内。",
        ),
        ("Reopen {x}. Increase what I can spend to ${a}.", "再找找早先的{x}，预算升到{a}美元。"),
        (
            "Keep my previous {x} search but set the price to under ${a}.",
            "还是之前那份{x}，只是价位变为不到{a}美元。",
        ),
    ),
    "fresh": (
        ("Start over on {x}, with an unrelated budget of ${a}.", "重新开始找{x}，预算另算{a}美金。"),
        (
            "Forget my old criteria for {x}. I have ${a} for a separate search.",
            "清空我上回对{x}的条件，单独找{a}美元以内的。",
        ),
        ("An entirely new list of {x} please, under ${a}.", "请另起一份全新的{x}清单，要不到{a}美元。"),
        ("I need {x} for a different person, at most ${a}.", "另一个人需要{x}，最多{a}美元。"),
        ("Let's start another search. {x} up to ${a}.", "换个任务，{x}只要不超过{a}美元。"),
        (
            "No relation to the earlier {x} search. Find some below ${a}.",
            "不接着原来那份{x}了，新找价格低于{a}美元的。",
        ),
    ),
    "saved": (
        ("For {x}, borrow only the amount from the earlier {x} search.", "给{x}只留上次查{x}时用的金额。"),
        ("Show {x} with just their own most recent limit.", "给我看{x}，只承接它自己最近的金额限制。"),
        ("Bring only the {x} allowance into the new list of {x}.", "新搜{x}，单用之前给{x}立的预算。"),
        (
            "I need {x} again with the price from my last visit to them and nothing else.",
            "又要{x}，仅套上回对它们的价钱要求。",
        ),
        (
            "Look at {x} again. Use the revised ceiling I gave for that item alone.",
            "再看{x}，只用专门给那一类调过的上限。",
        ),
    ),
    "active": (
        (
            "For {x}, borrow only the amount from the page in front of me.",
            "给{x}只留面前这页正在用的金额。",
        ),
        ("Show {x} with just the limit that applies here.", "给我看{x}，只承接现在这边的金额限制。"),
        ("Take today's active price filter into the list of {x}.", "新搜{x}，单用当前搜索的预算。"),
        (
            "I need {x} again with the price from this screen and nothing else.",
            "又要{x}，仅套眼前这批的价钱要求。",
        ),
        (
            "Look at {x} again. Use the revised ceiling for the category I'm on.",
            "再看{x}，只用刚才给当前品类调过的上限。",
        ),
    ),
    "transfer": (
        ("My {x} need to fit the revised {y} allowance.", "我想找{x}，得符合之前给{y}调过的经费。"),
        ("Change to {x} but keep the ceiling I set for {y}.", "换到{x}，带着给{y}设过的上限。"),
        ("With only the amount for {x}, move to {y}.", "只拿{x}的价钱要求来找{y}。"),
        ("Borrow just the {x} price limit for my new {y} list.", "把{x}的最终预算拿来新搜{y}。"),
    ),
    "edit": (
        ("Revise the amount on these to ${a}.", "手上这些预算改成{a}美元。"),
        ("Take this one down to a maximum of ${a}.", "这边的限价减少到{a}美元。"),
        ("The prices on this page should be under ${a}.", "现在这页的得不到{a}美元。"),
        ("Can we tweak this search to stay below ${a}?", "当前这些能不能改成低于{a}美元？"),
        ("I'm changing my mind. Anything here up to ${a}.", "我改主意了，这批要不超过{a}美元的。"),
    ),
    "other": (
        ("What did we decide to spend the last time we saw {x}?", "上回看{x}的时候说过打算花多少钱？"),
        ("What is the first thing on my saved list?", "我的记录里最早的是哪一项？"),
        ("Do you remember the condition I lifted?", "你还记得我取消的是哪个条件吗？"),
        ("What did the {x} cost back then?", "那些{x}之前标价多少？"),
        ("I'd like help narrowing down my search.", "想听下怎么缩小搜索范围的建议。"),
    ),
}
STOCK = (
    ("", ""),
    (" Require inventory.", "要求现货。"),
    (" I still want in-stock options only.", "还是只需要当前有货的。"),
    (" Include out-of-stock items too.", "有货没货我都看。"),
    (" Keep availability unrestricted.", "库存继续不限。"),
)


def choices(rows=400):
    rng = Random(70712)
    items = articles()
    for i in range(rows):
        x = rng.choice(items)[1:]
        ctx = rng.choice(MODES)
        pair, one = rng.choice(PAIRS), rng.choice(SINGLES)
        views = rng.choice(ACTIONS if i % 3 == 0 else VIEWS)
        pick = rng.choice(SELECT)
        factors = {k: fill(rng.choice(options), x=x) for k, options in BASIS.items()}
        acts = [(k, fill(pick, items=pair, how=words)) for k, words in factors.items()]
        acts += [
            ("unsure", fill(rng.choice(UNSPECIFIED), items=pair)),
            ("other", fill(rng.choice(INSPECT), items=pair, one=one)),
        ]
        for page, phrases in zip(("visible", "advance"), views, strict=True):
            en, zh = fill(phrases, x=x)
            for reason, (action, ask) in acts:
                if i % 3 == 0:
                    pair_text = (f"{en}{action}.", f"{zh}{ask}。")
                elif i % 3 == 1:
                    pair_text = (f"Please {action} {en}.", f"{zh}，请{ask}。")
                else:
                    pair_text = (f"{en.capitalize()}, {action}.", f"{ask}，范围是{zh}。")
                for message in pair_text:
                    yield Example(ctx, message, (page, reason))


def returns(rows=480):
    rng = Random(81067)
    items = articles()
    for _ in range(rows):
        x, y = rng.sample(items, 2)
        a = str(rng.randint(42, 173))
        ctx = rng.choice(MODES)
        inventory = rng.choice(STOCK)
        for scope, options in REVISITS.items():
            phrase = fill(rng.choice(options), x=x[1:], y=y[1:], a=(a, a))
            flag = ("", "") if scope == "other" else inventory
            for request, suffix in zip(phrase, flag, strict=True):
                yield Example(ctx, request + suffix, (scope, "other"))


def dataset():
    return labelled_batches(
        ORDER_FIELDS,
        ("relative_decisions", choices()),
        ("reopened_edits", returns()),
    )
