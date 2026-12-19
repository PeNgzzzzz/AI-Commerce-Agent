"""Teach the switch classifier which search or page owns the requested operation.

Every group shares its mode, catalog noun, amount and optional card action.
Only the relation to the previous search or page changes.
"""

from random import Random

from .context_examples import combine, fill
from .intent_examples import articles
from .transition_examples import MODES, actions

# Each reference to the same product can be an old list, a fresh search
# or a transfer of the screen's filters. A new amount is compatible with all three.
SCOPES = (
    (
        (
            "My {x} search again please, changing nothing except the cap to {p}",
            "再看我的{x}查询，只把限额变为{p}",
        ),
        (
            "Search for {x} again please, using no filter except the cap of {p}",
            "再看{x}，以前的都作废，只要限额{p}",
        ),
        (
            "This search again but for {x}, changing nothing except the cap to {p}",
            "照眼前这次的条件改搜{x}，只把限额变为{p}",
        ),
    ),
    (
        (
            "Take me back to {x}. Same settings, new upper price of {p}",
            "切回{x}那份，条件照旧，新的最高单价是{p}",
        ),
        (
            "Take me back to {x}. New settings, upper price of {p} only",
            "切回{x}，重新设条件，最高单价{p}就行",
        ),
        (
            "Take me back to {x}. This page's settings, new upper price of {p}",
            "切回{x}，套用眼前这页的要求，最高单价{p}",
        ),
    ),
    (
        ("Find {x} as before with my limit moved to {p}", "还是按原来那套找{x}，价格上限调整到{p}"),
        ("Find {x} from scratch with a limit of {p}", "从零开始找{x}，价格上限设为{p}"),
        (
            "Find {x} on the current terms with my limit moved to {p}",
            "用当前品类的条件找{x}，价格上限调整到{p}",
        ),
    ),
    (
        (
            "I'd like {x} back. Edit the price on that search to at most {p}",
            "找回{x}的清单，在那上面把最高价降至{p}",
        ),
        ("I'd like {x} back. Clear that search and use at most {p}", "再找{x}，旧清单清空，只限最高价{p}"),
        (
            "I'd like {x} back. Copy our current filters with a maximum of {p}",
            "再找{x}，复制正在看的条件，最高价降至{p}",
        ),
    ),
    (
        (
            "Keep the old setup for {x} apart from a new ceiling of {p}",
            "原来给{x}定的上限改成{p}，其他维持",
        ),
        ("Replace the old setup for {x} with just a ceiling of {p}", "原来给{x}定的限制换成只限{p}"),
        (
            "Apply the setup from here to {x} apart from a new ceiling of {p}",
            "让{x}沿用现在这套，除了上限改成{p}",
        ),
    ),
    (
        ("Previous {x} query again. Allow up to {p} instead", "重开原来的{x}，最高改到{p}，其余按老样子"),
        ("A separate {x} query. Allow up to {p} instead", "独立开一项{x}，只要求不高于{p}"),
        ("Use these same filters for {x}. Allow up to {p} instead", "把这页的筛选搬到{x}，最高改到{p}"),
    ),
)
REOPEN = (
    (
        ("That same {x} search once more", "再调一下原样的{x}搜索"),
        ("A totally separate search for {x} this time", "这回另起一项搜{x}"),
        ("Use this same search for {x} instead", "这回用当前搜索的条件找{x}"),
    ),
    (
        ("Pull up the earlier list of {x} for me", "我还想用最早那份{x}清单"),
        ("Pull up a clean list of {x} for me", "我想全新开一份{x}清单"),
        ("Pull all these filters over to a list of {x} for me", "把当前这些要求转到一份{x}清单"),
    ),
    (
        ("Same {x} query I had before, thanks", "之前的{x}查法照用，谢谢"),
        ("New {x} query without my earlier filters, thanks", "新的{x}查询，不用之前的条件，谢谢"),
        ("Same query as this one, only for {x}, thanks", "照正在查的条件再查{x}，谢谢"),
    ),
    (
        ("Bring back my {x} short list without changing the search", "重开我当时的{x}短名单，条件不动"),
        ("Make another {x} short list without any of the constraints", "给我另开{x}短名单，无任何限制"),
        (
            "Make a {x} short list without changing the filters on this screen",
            "就现在的过滤条件开{x}短名单",
        ),
    ),
    (
        ("Could we check my earlier {x} results again?", "能再查一下当初看的{x}吗？"),
        ("Could we check for {x} independently?", "能单独新查{x}吗？"),
        ("Could we check for {x} with all the filters shown here?", "能照这儿展示的全部条件查{x}吗？"),
    ),
)
AMENDED = (
    (
        (
            "Retrieve the full {x} search, including the last change to the spending limit",
            "调回整份{x}查询，带上后来改过的金额",
        ),
        ("Retrieve only the spending limit from the revised {x} search", "从改过的{x}查询中只拿金额限制"),
        ("For {x}, take only the spending limit from what's on screen", "给{x}只借用屏幕上这类的金额限制"),
    ),
    (
        (
            "I'd like all my {x} preferences back from when we cut the budget",
            "要回当时给{x}压低预算后的整套偏好",
        ),
        ("I'd like just my reduced budget back for {x}", "只要上次给{x}压低后的预算，其他不要"),
        ("I'd like just this screen's revised budget for {x}", "只把这页改过的预算用于{x}"),
    ),
    (
        (
            "Open {x} at the point where we raised the ceiling, with everything included",
            "把提高限额以后的{x}那一项完整打开",
        ),
        (
            "Open {x} with the higher ceiling that we set for them and nothing else",
            "打开{x}，用当时给它提高后的限额就够了",
        ),
        ("Open {x} with the ceiling of this category and nothing else", "打开{x}，只用当前品类的限额"),
    ),
    (
        (
            "Run the amended {x} search in full, with the new limit in effect",
            "把改了价格上限的{x}查询整个重新执行",
        ),
        (
            "Run a {x} search keeping just the amended limit from that search",
            "找{x}，只保留那次修改后的价格上限",
        ),
        (
            "Run a {x} search keeping just the amended limit from this page",
            "找{x}，只保留当前页面修改后的价格上限",
        ),
    ),
)

# Both members refer to a page turn. The temporal relation determines
# whether the card operation belongs to this page or to a future one.
PROGRESS = (
    (
        ("With the new results you just fetched, ", "用你刚才翻出来的新结果，"),
        ("With the new results I want you to fetch next, ", "再翻一页用那批新结果，"),
    ),
    (("We turned the page. Now ", "刚刚已经翻过页了，现在"), ("Turn the page. Then ", "这就翻一页，然后")),
    (
        ("Here on the page we moved to, ", "刚翻来的这页里，"),
        ("On the page after this one, ", "接下来再翻到的下一页里，"),
    ),
    (
        ("From the new page I can see now, ", "已经翻到手的这批里，"),
        ("From a new page you should display next, ", "待会要翻到的那批里，"),
    ),
    (
        ("We've now moved forward, so ", "现在往后翻好了，请在本页"),
        ("Move forward for me, then ", "现在帮我往后翻，再在新一页"),
    ),
    (
        ("From that group you loaded after the page change, ", "翻完页眼前有一组，帮我"),
        ("Load another group by changing pages and ", "帮忙换页加载另一组，再"),
    ),
    (
        ("For this page that came up after the last one, ", "已经转到这一屏了，就这里"),
        ("For one more page after this one, ", "还得再转一屏，转完后"),
    ),
    (
        ("Now that we have another batch, ", "这次翻页拿到的新一批里，"),
        ("Once you get another batch, ", "再翻一次拿到的新一批里，"),
    ),
)


def contrasts():
    rng = Random(75193)
    items = articles()
    for i in range(224):
        state, noun = rng.choice(MODES), rng.choice(items)[1:]
        amount = rng.randint(30, 190)
        for frames, tags in (
            (SCOPES, ("restore", "fresh", "other")),
            (REOPEN, ("restore", "fresh", "other")),
            (AMENDED, ("revision", "saved_price", "current_price")),
        ):
            inspection = rng.choice(list(actions(rng)))[1] if i % 2 else None
            for template, tag in zip(rng.choice(frames), tags, strict=True):
                pair = fill(template, x=noun, p=(f"${amount}", f"{amount}美元"))
                if inspection:
                    pair = combine(pair, (" ", "") if pair[0].endswith("?") else (". ", "，"), inspection)
                for message in pair:
                    yield state, message, tag

    for i in range(112):
        state, noun = rng.choice(MODES), rng.choice(items)[1:]
        pair = rng.choice(PROGRESS)
        for _, operation in actions(rng):
            for clause, tag in zip(pair, ("displayed", "next"), strict=True):
                pair_text = combine(clause, operation)
                if i % 2:
                    pair_text = combine(fill(("For the {x}, ", "关于{x}，"), x=noun), pair_text)
                for message in pair_text:
                    yield state, message, tag
