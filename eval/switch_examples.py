"""Contrast changes of page and changes of search with the same requested items."""

from dataclasses import dataclass
from random import Random

from backend.qwen_policy import prompt
from backend.review import SWITCHES

from .context_examples import combine, fill
from .intent_examples import articles
from .transition_examples import MODES, RESUME, actions

SUBJECTS = (
    ("I'm considering {x}", "现在考虑{x}"),
    ("How about searching for {x}?", "我们找{x}怎么样？"),
    ("Can we return to shopping for {x}?", "回来接着挑{x}行吗？"),
    ("Another thing I need is {x}", "还有个需求，看看{x}"),
    ("We looked for {x} earlier", "早些时候我们看过{x}"),
    ("I need some ideas for {x}", "我在物色{x}"),
    ("Back to {x} for a moment", "先回到{x}这里"),
    ("Let's look up {x}", "来搜搜{x}吧"),
    ("Give me results for {x}", "请列些{x}给我"),
    ("I'd like a list of {x}", "想让你列个{x}清单"),
    ("Next I'd like to see {x}", "下一个想逛的品类是{x}"),
    ("Look for {x} for a relative", "给家里人找找{x}"),
)
START = (
    ("Treat this as unrelated to the previous searches", "跟之前查的分开处理"),
    ("Start again with none of the earlier preferences", "之前的喜好全不带，重新开始"),
    ("Make a new list from scratch", "另起一份清单，从头选"),
    ("This time I don't want to keep those filters", "这次原有的筛选就不用留了"),
    ("I'd like to reset the search completely", "这类的条件我打算全部重设"),
    ("Use a clean page without the old criteria", "不带旧条件，单开一页"),
    ("Ignore what we set up on the previous visit", "之前看它时设过的要求都作废"),
    ("Forget every saved restriction and begin again", "存过的所有限制都不要，从头开始"),
    ("Don't transfer the filters we have here", "这里用的筛选别带过去"),
    ("A separate search please", "这次请独立搜"),
    ("Use a new search with the past settings cleared out", "清掉旧设置开新搜索"),
    ("That's a different errand", "这是另外一项安排"),
)
REOPEN = RESUME + (
    ("Repeat the original search for them in full", "完全照上次搜它的要求再查"),
    ("Use all the filters from my last look at them", "我上次挑它时的筛选都沿用"),
    ("Open the page I left there with the same settings", "按我在那边留下的设置重开原来那页"),
    ("Restore the last results from that category", "把那个品类之前最后的结果恢复一下"),
    ("Go back to the same criteria I had for those", "回去找那类，带之前给它设的那些要求"),
    ("I want the earlier list with all its criteria", "原来的清单和条件全部调回来"),
    ("Recover that old search and preserve every restriction", "找回它的那次旧搜索，所有要求都留下"),
    ("Continue right where we left that search", "上回那个搜索看到哪里就从哪里继续"),
)
# The source and subset of fields are separate predictions. Here the task
# is to avoid replacing a selective transfer with a reset or a restoration.
BORROW = (
    ("Only take the color from this screen", "只借这里的颜色"),
    ("Give these the same stock restriction as our current search", "库存按现在这一次的要求来"),
    ("Bring over my current restrictions in full", "把当前这类的要求全部带上"),
    ("Reuse only the brand from my previous visit there", "只沿用那边上一次的品牌"),
    ("Keep the shade and the availability filter from here", "这里的颜色和库存筛选保留"),
    ("Keep the stock condition from the page I'm leaving", "跟我要离开的这页一样，只留库存条件"),
    ("Copy only my old color choice from that category", "仅用那个品类上回的颜色要求"),
    ("Transfer all the conditions from what I'm browsing now", "把眼下正在逛的这组的条件全搬过去"),
)
PRICE = (
    ("Please set the maximum price to {p}", "把单价的上限定到{p}"),
    ("I can do up to {p} now", "我现在能花到{p}"),
    ("My new upper limit is {p}", "我新的限价是{p}"),
    ("Stay below {p} each", "每样都要低于{p}"),
    ("The ceiling for this is {p}", "这回用{p}封顶"),
    ("My budget is {p}", "我有{p}预算"),
    ("Nothing above {p}", "超过{p}的就不看了"),
    ("This time at most {p}", "这次最多出{p}"),
    ("I want to spend less than {p}", "想把花费压在{p}以下"),
    ("Use a price floor of {p}", "给个{p}的价格下限"),
)
# Hold the category and replacement amount fixed. A named category may
# keep all its saved filters, start over, or borrow from the open page.
REVISIONS = {
    "restore": (
        ("Change just the limit from my last search there to {p}", "上次那里的筛选只把限额换成{p}"),
        (
            "Bring back my previous criteria with one change, {p} at most",
            "先调出那次的条件，仅把最高金额改成{p}",
        ),
        (
            "Use the same settings as last time for these except for a new ceiling of {p}",
            "还照挑这类时的设置，唯独限价换到{p}",
        ),
        ("I'd like my old list back with a maximum of {p} instead", "恢复这类之前的清单，这次上限定为{p}"),
        ("Reopen that search but replace its budget with {p}", "接着上回筛选的继续看，但预算换成{p}"),
        (
            "Everything from the last visit there still applies apart from the spending limit, which is {p} now",
            "上回定的要求除了价格都一样，现在最高{p}",
        ),
        (
            "Use a limit of {p} and restore all the other settings from that search",
            "限额给到{p}，其他筛选都还原成之前搜它时的",
        ),
        ("Can we keep the old filters on those and go up to {p}?", "那份旧条件能不能保留，最高调整到{p}？"),
        (
            "Back to those results with the budget alone changed to {p}",
            "重开原来那份结果，只把预算调整到{p}",
        ),
    ),
    "fresh": (
        ("My new budget is {p}, discard all other settings", "我的新预算{p}，其余设置清空"),
        (
            "Leave the earlier results alone and give me a separate list up to {p}",
            "不用之前搜的结果，单独查最高{p}的",
        ),
        (
            "A ceiling of {p} should replace every previous requirement",
            "只要一个限价{p}，之前的条件全部取消",
        ),
        ("Show me options priced at {p} or less", "找些价格不超过{p}的"),
        ("Make a new list with just the {p} limit", "这回新找一批，只保留{p}这个新限额"),
        (
            "Do not restore that search, use a new budget of {p} instead",
            "不要恢复那次的条件，改用新预算{p}单独找",
        ),
        ("I have {p} for this purchase", "这次有{p}可以用"),
        ("I'm starting from scratch again, with {p} to spend", "又要重新找了，这回能出到{p}"),
        ("This purchase has its own limit of {p}", "给这项单独定个上限{p}"),
    ),
    "other": (
        (
            "Take the current settings across except for the budget, which should be {p}",
            "把当前这页的条件带过去，只把限额换为{p}",
        ),
        ("Just use the current color and a new maximum price of {p}", "只照眼下这个颜色，最高出{p}"),
        (
            "Keep the settings from this page with only the maximum changed to {p}",
            "沿用现在看到的这页的设置，唯独最高改到{p}",
        ),
        (
            "Use my saved brand for those and a ceiling of {p}, ignore the rest",
            "只要原来给它们挑的品牌，再限价{p}",
        ),
        ("A limit of {p} and the same stock requirement I have here", "预算给{p}，库存和正在看的这批一样"),
        (
            "Use the earlier color and nothing else from that visit, up to {p}",
            "上回只留颜色，单价在{p}以内",
        ),
        (
            "Move everything I'm using here to these with a limit of {p} instead",
            "面前这批的条件都挪过去，最高改成{p}",
        ),
        ("Just the brand on the open page and a new {p} limit", "仅照本页的品牌，新的上限{p}"),
    ),
}

PAGE_CHANGES = (
    (
        ("Let's continue with this set and ", "继续在这组看，"),
        ("Let's continue to the next set and ", "继续去下一组看，"),
    ),
    (
        ("Right before we see a new group, ", "换一批之前，"),
        ("Right after we see a new group, ", "换一批之后，"),
    ),
    (
        ("Keep those options up and ", "接着看眼前这拨，"),
        ("Bring up further options and ", "接着翻到后面那拨，"),
    ),
    (
        ("Still with that same group, ", "仍然在原来的那一组，"),
        ("In the group that follows it, ", "到了后一组，"),
    ),
    (
        ("While the page hasn't changed, ", "页面还没有换的时候，"),
        ("Once the page has changed, ", "页面换了以后，"),
    ),
    (("For this existing list, ", "还是这张清单，"), ("For the upcoming list, ", "在即将看到的新清单上，")),
    (
        ("Before loading any more, ", "加载其他结果以前，"),
        ("Once you've loaded more, ", "加载其他结果以后，"),
    ),
    (
        ("On the open screen please ", "屏幕上现在就显示着的，"),
        ("On the screen that comes next please ", "接下来要显示的那页，"),
    ),
)

HERE_THERE = (
    (
        ("While we stay with these, ", "在这一批继续逛，"),
        ("When we move on from these, ", "翻过这一批后，"),
    ),
    (("On this page, ", "留在本页，"), ("On the following page, ", "到后一页，")),
    (("Before I turn the page, ", "翻页前先"), ("After turning the page, ", "翻了页再")),
    (
        ("Let's keep looking through this group and ", "接着看本组，"),
        ("Let's load a different group and ", "再放出一组，"),
    ),
    (("For the batch I have here, ", "现在这一组里，"), ("For the next batch you show me, ", "下一组里，")),
    (
        ("Keep this same screen up and ", "继续留在本页，"),
        ("Go on to the next screen and ", "去下个页面再"),
    ),
    (
        ("One last thing before you show any more, ", "你接着往下翻之前，"),
        ("Show some more first, then ", "你接着往下翻，之后"),
    ),
    (
        ("Working with what's visible, ", "就在能看到的这些当中，"),
        ("Once there are more options on screen, ", "等你显示新一批时，"),
    ),
    (("Don't move on yet, ", "暂时不要翻到下一页，"), ("Go forward a page and ", "往后翻一页再")),
    (
        ("Stay with the present lineup and ", "按眼下这批接着看，"),
        ("Bring up the next lineup and ", "换下一批来，"),
    ),
)


@dataclass(frozen=True)
class Request:
    state: str
    message: str
    transition: str


def sentences(*clauses):
    en = " ".join(text if text.endswith(("?", ".")) else text + "." for text, _ in clauses)
    zh = "".join(text if text.endswith(("？", "。")) else text + "。" for _, text in clauses)
    return en, zh


def examples(sets=480, pages=80):
    rng = Random(219032)
    names = articles()
    for i in range(sets):
        mode = rng.choice(MODES)
        subject = fill(rng.choice(SUBJECTS), x=rng.choice(names)[1:])
        amount = rng.randrange(25, 181)
        price = fill(rng.choice(PRICE), p=("$" + str(amount), f"{amount}美元"))
        for role, phrases in (("fresh", START), ("restore", REOPEN), ("other", BORROW)):
            clauses = [subject, rng.choice(phrases)]
            if i % 4:
                clauses.append(price)
            if i % 3 == 1:
                clauses.reverse()
            elif i % 3 == 2:
                clauses[0], clauses[1] = clauses[1], clauses[0]
            for text in sentences(*clauses):
                yield Request(mode, text, role)
    for _ in range(pages):
        mode, pair = rng.choice(MODES), rng.choice(HERE_THERE)
        for _, task in actions(rng):
            for role, page in zip(("current", "next"), pair, strict=True):
                for text in combine(page, task):
                    yield Request(mode, text, role)
    for i in range(288):
        mode = rng.choice(MODES)
        subject = fill(rng.choice(SUBJECTS), x=rng.choice(names)[1:])
        amount = rng.randrange(25, 181)
        for role, frames in REVISIONS.items():
            update = fill(rng.choice(frames), p=("$" + str(amount), f"{amount}美元"))
            clauses = (subject, update) if i % 3 else (update, subject)
            for text in sentences(*clauses):
                yield Request(mode, text, role)
    for pair in PAGE_CHANGES:
        for _ in range(6):
            mode = rng.choice(MODES)
            for _, task in actions(rng):
                for role, page in zip(("current", "next"), pair, strict=True):
                    for text in combine(page, task):
                        yield Request(mode, text, role)


def dataset():
    from .followup_contrasts import contrasts
    from .reference_contrasts import contrasts as references

    labels, batches = {}, []
    for name, requests in (
        ("switches", examples()),
        ("revised", (Request(*row) for row in contrasts())),
        ("references", (Request(*row) for row in references())),
    ):
        batch = []
        for row in requests:
            message = prompt(row.state, row.message)
            label = ([(0, len(row.message.strip()), 0)], [SWITCHES.index(row.transition)])
            if labels.setdefault(message, label) != label:
                raise ValueError("Inconsistent page or search labels")
            batch.append((row, None))
        batches.append((name, batch))
    return batches, labels
