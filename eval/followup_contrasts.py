"""Minimal pairs for references to a revised search or a recently displayed page."""

from random import Random

from .context_examples import combine, fill
from .intent_examples import articles
from .transition_examples import MODES, actions

# A mention of the old limit can identify a whole search or just one
# field. Each row keeps the category and the time of the edit constant.
AFTER_EDIT = (
    (
        (
            "Resume my {x} results as they stood after the change of limit",
            "接着查调整过上限的那次{x}，要求照旧",
        ),
        (
            "Use only the limit on {x} after I changed it, leave all else off",
            "接着查{x}，只用调整过的那个上限",
        ),
    ),
    (
        (
            "Redo that {x} search with everything as it was when I corrected the price",
            "我修正过价钱的{x}搜索，整套照搬过来",
        ),
        (
            "Redo the {x} search with the price I corrected and no other filters",
            "重查{x}，只拿我修正过的价钱，其余不带",
        ),
    ),
    (
        ("Get me back to {x} including the last budget adjustment", "把{x}的搜索调回最近调整完预算的状态"),
        ("Get me {x} using just the last adjusted budget", "把{x}调出来，条件仅用最近调整过的预算"),
    ),
    (
        (
            "For {x} I'd like the version after the change in what I could spend",
            "我想看更改过花费上限以后搜的那版{x}",
        ),
        (
            "For {x} I'd like only the updated cap on what I could spend",
            "看{x}，花费上限用改过的，其他就不要了",
        ),
    ),
    (
        (
            "Repeat the whole {x} search from when I raised the cap",
            "我提高最高价时那次{x}，原封不动再来一次",
        ),
        ("Repeat just the raised price cap from my {x} search", "再查{x}，提高后的最高价留下，其他都算了"),
    ),
    (
        (
            "I lowered the budget for {x}. Can I have that whole list back?",
            "回来搜{x}，降价后的所有偏好都要",
        ),
        ("I lowered the budget for {x}. Can we keep only that amount?", "回来搜{x}，降过的预算之外都不要"),
    ),
    (
        (
            "Recreate the last set of filters for {x}, including the new price",
            "看看{x}，按最后那版含新价格的完整筛选来",
        ),
        (
            "Keep just the new price from the last set of filters for {x}",
            "看看{x}，最后那版筛选只保留新价格",
        ),
    ),
    (
        ("Use the settings we had for {x} after my budget edit", "调出我改了预算以后的{x}搜索"),
        ("Use only the amount we had for {x} after my budget edit", "重开{x}，单用我改了预算以后的金额"),
    ),
)

# Repeat the amount in all three alternatives. A replacement price might
# revise the destination, start over, or accompany a transfer from this list.
WITH_AMOUNT = (
    (
        ("Return to my old {x} list but put the upper bound at {p}", "回到先前的{x}列表，最高价改成{p}"),
        ("Replace my old {x} list with a clean search up to {p}", "之前的{x}列表不算，单搜不超过{p}的"),
        (
            "Take the filters from this list over to {x} but put the upper bound at {p}",
            "把本页的条件转到{x}，最高价改成{p}",
        ),
    ),
    (
        (
            "My previous filters for {x} should stay except for the limit of {p}",
            "原来搜{x}的要求都在，除了限价换成{p}",
        ),
        (
            "My previous filters for {x} should go. Set just a limit of {p}",
            "原来搜{x}的要求都撤掉，只限价{p}",
        ),
        ("Use this page's brand for {x} with a limit of {p}", "搜{x}，品牌沿用此页的，限价{p}"),
    ),
    (
        (
            "When reopening {x}, all I want changed is the ceiling to {p}",
            "重开{x}搜索时，仅将上限调整为{p}",
        ),
        ("When looking for {x} again, all I want is a ceiling of {p}", "再搜{x}时，仅需要上限{p}"),
        (
            "When switching to {x}, move the current filters over with a ceiling of {p}",
            "换成{x}时带上正在用的条件，上限调为{p}",
        ),
    ),
    (
        ("Raise the spending limit on the saved {x} search to {p}", "把存下的{x}搜索恢复，预算提高到{p}"),
        (
            "Ignore the saved {x} search and set a spending limit of {p}",
            "不用存下的{x}搜索了，预算设为{p}就好",
        ),
        (
            "For {x} copy the saved color but set a spending limit of {p}",
            "找{x}，只取存下的颜色，预算设为{p}",
        ),
    ),
    (
        (
            "Take me to {x} again with the old filters, lowering my budget to {p}",
            "再带我回{x}，照旧筛选，预算降到{p}",
        ),
        (
            "Take me to {x} again without the old filters, just a budget of {p}",
            "再带我回{x}，无须旧筛选，只需预算{p}",
        ),
        (
            "Take me to {x} with the same availability as here and a budget of {p}",
            "再带我回{x}，库存跟这里一样，预算{p}",
        ),
    ),
    (
        (
            "Leave my earlier search for {x} alone apart from a new maximum of {p}",
            "除了上限换到{p}，其余按上次挑{x}那样来",
        ),
        (
            "Leave my earlier search for {x} behind. The new maximum of {p} is enough",
            "只用上限{p}，其余上次挑{x}的条件都忽略",
        ),
        ("Keep the current color and use a new maximum of {p} for {x}", "保留当下的颜色给{x}，上限换到{p}"),
    ),
)

# The word "next" by itself is insufficient. Contrast a page already
# delivered, an instruction to move, and a reference to the current list.
PAGES = (
    (
        ("On the page you just moved me to, ", "用刚刚翻到的这组，"),
        ("Move me to another page and ", "再翻到后面那组，"),
        ("Without turning the page, ", "先别翻页，"),
    ),
    (
        ("We are on the next page now. Please ", "下一组已经出来了，请"),
        ("Please bring up the next page and ", "请调出下一组，再"),
        ("Before going on to the next page, ", "去下一组以前，"),
    ),
    (
        ("Among these new results after the page change, ", "翻完页后新显示的结果里面，"),
        ("Find more results on the next page and ", "往后翻出更多结果，然后"),
        ("Among the results we already have, ", "在已经有的结果里，"),
    ),
    (
        ("Looking at the new batch you've brought up, ", "就你新调出的这批，"),
        ("Bring up a new batch first, then ", "先调出新一批，再"),
        ("Sticking with the present batch, ", "就这批先不换，"),
    ),
    (
        ("Now that you've flipped the page, ", "既然已经翻过来了，那就"),
        ("Flip the page one more time and ", "再翻一次过去，再"),
        ("Don't flip the page yet, ", "还不用接着往后翻，先"),
    ),
    (
        ("On this new page, ", "在这一页新结果里，"),
        ("On a new page after this one, ", "在这页继续往后翻一页，"),
        ("On this same page, ", "就在这一页里，"),
    ),
)


TRAILING_PAGE = (
    (
        (" on the page you've brought up", "，只看你刚翻出来的页面"),
        (" on the following page once you get there", "，要先翻到后面那页再做"),
        (" on this list while it's open", "，就用没动过的这一页"),
    ),
    (
        (" from this fresh batch on screen", "，范围是我们翻到的这批"),
        (" from a fresh batch after this one", "，但请先换到后一批"),
        (" from the batch in front of me", "，范围是面前这些"),
    ),
    (
        (" here on the new page", "，我指的是已经加载好的新一页"),
        (" when you turn the page again", "，我希望你先继续往后翻一页"),
        (" before you turn the page", "，这次不用翻到新一页"),
    ),
)


def contrasts():
    rng = Random(2947)
    items = articles()
    for i in range(372):
        state, noun = rng.choice(MODES), rng.choice(items)[1:]
        amount = rng.randint(30, 200)
        price = (f"${amount}", f"{amount}美元")
        for choices, tags in (
            (AFTER_EDIT, ("revision", "saved_price")),
            (WITH_AMOUNT, ("restore", "fresh", "other")),
        ):
            pair = rng.choice(choices)
            suffix = rng.choice(list(actions(rng)))[1] if i % 5 == 0 else None
            for pattern, label in zip(pair, tags, strict=True):
                text = fill(pattern, x=noun, p=price)
                if suffix:
                    text = combine(text, (". Then ", "。再"), suffix)
                for message in text:
                    yield state, message, label
    for i in range(108):
        state = rng.choice(MODES)
        trailing = i % 3 == 0
        frames = rng.choice(TRAILING_PAGE if trailing else PAGES)
        subject = fill(("About those {x}. ", "说到这批{x}，"), x=rng.choice(items)[1:])
        for _, task in actions(rng):
            for frame, tag in zip(frames, ("displayed", "next", "current"), strict=True):
                pair = combine(task, frame) if trailing else combine(frame, task)
                if i % 2 == 1:
                    # Keep both a noun and the same card positions in all alternatives.
                    pair = combine(subject, pair)
                for message in pair:
                    yield state, message, tag

    yield from revisions()


# Hold the product and action fixed. Moving "only" can change which
# fields are updated, which ones are copied, or where the limit comes from.
SUBJECT = (
    ("I need another look at {x}", "想再逛逛{x}"),
    ("Go back to browsing {x}", "再来挑一次{x}"),
    ("About those {x} again", "想继续看{x}这类"),
    ("Find some more {x} for me", "再帮我搜下{x}"),
    ("Pull up the list for {x}", "把{x}的清单列出来"),
    ("Let's consider {x} again", "又想找{x}了"),
)

LIMIT_EDIT = (
    (
        ("Amend only the ceiling on my saved list to {p}", "原先那份只改最高价，定为{p}"),
        ("Replace the saved filters with only a ceiling of {p}", "不要原先那套了，单设最高价{p}"),
        ("Copy the brand here and make the ceiling {p}", "照眼前这个牌子找，最高价{p}"),
    ),
    (
        ("Everything we had except the new maximum is {p}", "以前那一套，只有限额换成{p}"),
        ("None of what we had, my new maximum is {p}", "之前那一套不用了，这次限额{p}"),
        ("Use just the color I'm viewing with a maximum of {p}", "仅用当前的颜色，限额{p}"),
    ),
    (
        ("Keep those filters with just one edit, up to {p}", "原要求只调整一个地方，最多{p}"),
        ("Clear those filters and just use up to {p}", "重新定要求，只要最多{p}"),
        ("Carry over just the stock filter from here, up to {p}", "用这次的库存条件，最多{p}"),
    ),
    (
        ("I only want the price changed on my old search, to {p}", "以前的搜索只把价钱换到{p}"),
        ("I want a different search, only a price limit of {p}", "与以前的搜索无关，光限价{p}"),
        ("On the same terms as today's list up to {p}", "这页的设置搬过去，预算到{p}"),
    ),
    (
        ("Leave my previous choices intact apart from the {p} cap", "上限放到{p}，别的保留以前选的"),
        ("Forget my previous choices and start with a {p} cap", "上限给{p}，以前选的全部不要"),
        ("A {p} cap and the brand from what we're leaving", "上限是{p}，品牌跟要离开这页相同"),
    ),
)

PRICE_ROLE = (
    (
        ("Reinstate the version with the budget I last adjusted", "用最近调完预算那次的全套设置"),
        ("Just the budget I last adjusted for that search", "仅用那次搜索调完的预算，别的随意"),
        ("Just the budget on the screen I'm moving away from", "仅用正要离开的那页的预算"),
    ),
    (
        ("Bring back all the settings from when the cost limit changed", "找出花费上限改好后的所有要求"),
        ("Bring back only the cost limit from those settings", "原来那组要求里只保留花费上限"),
        ("Carry only the cost limit of this active selection", "只沿用手头这批的花费上限"),
    ),
    (
        ("As they were when I made the last budget correction", "就按更正过预算后那版查"),
        ("Only reuse that last corrected budget, nothing else", "只沿用原来更正过的预算，其余都去掉"),
        ("Only reuse this open page's budget, nothing else", "只沿用现在页面的预算，其余不留"),
    ),
    (
        ("The whole search including the lower price I specified later", "恢复我后来降过限价的那次查询"),
        ("The lower price I specified last time and no other filter", "就留我上次降过的限价，其他不筛"),
        ("The price limit in front of me and no other filter", "就留我现在看到的限价，其他不筛"),
    ),
    (
        ("Exactly the way we left it with the increase in budget", "用最后一次加了钱以后的那组筛选"),
        ("Using just the increased budget from that old list", "老清单只借用之前加过的预算"),
        ("Using just the budget from the page we're on instead", "只借用这页在用的预算"),
    ),
)

DELIVERY = (
    (("We've already turned the page, ", "已经翻完页了，"), ("Turn a page and ", "往后翻一页再")),
    (
        ("For the results you loaded next, ", "刚刚翻到的那一页，"),
        ("Load the next results and ", "再翻出一页后"),
    ),
    (
        ("In that extra batch you gave me, ", "多给的这批里，"),
        ("Give me an extra batch and ", "再多给一批，接着"),
    ),
    (
        ("On this page after the last change, ", "这回翻出来的结果里，"),
        ("After the next change of page, ", "再往下翻过一页以后，"),
    ),
)

# Change aspect and word order while keeping the product numbers,
# requested actions and the presence of a page reference constant.
PAGE_TIME = (
    (
        ("Since we have moved forward one screen, ", "我们翻过来的这一页里，"),
        ("Once you move forward another screen, ", "等你再往后翻一页了，"),
    ),
    (
        ("I've moved along to this new list. Could you ", "我刚翻完一页，麻烦"),
        ("I'd like to move along to a new list. Then ", "我想翻到新的一页，之后再"),
    ),
    (
        ("We've gone on to a different page. Let's ", "已经换过一页了，你来"),
        ("Go on to a different page so we can ", "先换一页后我们再"),
    ),
    (
        ("Within the results we got when we went to the next page, ", "在我们新翻到手的那组里，"),
        ("Within the results you'll get by going to the next page, ", "再翻一页后，在新出来的那组里，"),
    ),
    (
        ("As you've already moved us down the list, ", "这里往后翻过了，你帮我"),
        ("As soon as you move us farther down the list, ", "待会儿再翻到下一页了，帮我"),
    ),
    (
        ("The next screen is open. On it, ", "后面这页已经打开，就在这里"),
        ("Get the next screen open. On it, ", "帮我打开后面那页，然后在那边"),
    ),
)


def revisions():
    from .source_examples import contrasts as budget_pairs

    rng = Random(35673)
    items = articles()
    for i in range(300):
        state = rng.choice(MODES)
        subject = fill(rng.choice(SUBJECT), x=rng.choice(items)[1:])
        amount = rng.randint(32, 210)
        follow = rng.choice(list(actions(rng)))[1] if i % 4 == 0 else None
        for frames, labels in (
            (LIMIT_EDIT, ("restore", "fresh", "other")),
            (PRICE_ROLE, ("revision", "saved_price", "current_price")),
        ):
            for frame, label in zip(rng.choice(frames), labels, strict=True):
                detail = fill(frame, p=(f"${amount}", f"{amount}美元"))
                clauses = (detail, subject) if i % 3 == 1 else (subject, detail)
                pair = combine(clauses[0], (". ", "，"), clauses[1])
                if follow:
                    pair = combine(pair, (". Now ", "。接着"), follow)
                for message in pair:
                    yield state, message, label
    for row in budget_pairs():
        yield row.state, row.message, row.source + "_price"
    for _ in range(64):
        state, frames = rng.choice(MODES), rng.choice(DELIVERY)
        for _, task in actions(rng):
            for frame, label in zip(frames, ("displayed", "next"), strict=True):
                for message in combine(frame, task):
                    yield state, message, label
    for i in range(96):
        state, frames = rng.choice(MODES), rng.choice(PAGE_TIME)
        topic = fill(("As for {x}, ", "说回{x}，"), x=rng.choice(items)[1:])
        for _, task in actions(rng):
            for frame, label in zip(frames, ("displayed", "next"), strict=True):
                pair = combine(frame, task)
                if i % 3 == 0:
                    pair = combine(topic, pair)
                for message in pair:
                    yield state, message, label
