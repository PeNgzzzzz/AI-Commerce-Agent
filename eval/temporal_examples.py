"""Contrast which list a request concerns and when a decision was made.

The cards, their order and their product type remain fixed when changing
the time reference. A training label addresses a decision, never its value.
"""

from random import Random

from backend.temporal import FIELDS

from .condition_examples import core_contrasts as price_requests
from .condition_examples import labelled_batches
from .context_examples import combine, fill
from .intent_examples import articles
from .pointer_examples import Example
from .transition_examples import MODES

# The same noun can occur in the same place on both sides. In particular
# the word "new" can describe a page already on screen.
PAGES = {
    "visible": (
        ("Within the new {x} list you just gave me, ", "在刚刚给出的这页{x}里，"),
        ("Now that we've advanced one page, ", "这已经是新一页了，"),
        ("On the page of {x} I am viewing, ", "就在现在这页{x}上，"),
        ("Use the next page you just opened for me and ", "按你已经翻到的下一页，"),
        ("Before moving to another page of {x}, ", "还不要往下翻{x}，先"),
        ("Stay on this set of results and ", "停在这组结果，"),
        ("Without going to a different page, ", "不翻页，在当前这组里"),
        ("Go by the newly loaded list and ", "用刚出来的这批，"),
        ("Keep this screen and ", "继续看屏幕这页，"),
        ("From the fresh page of {x} that just came up, ", "用新刷出来的这页{x}，"),
    ),
    "advance": (
        ("Get another list of {x} with the same filters, then ", "按条件翻一页{x}，翻过来再"),
        ("After you advance one page, ", "帮忙往后翻页，然后"),
        ("On the following page of {x}, ", "往后看新一页{x}，在那儿"),
        ("Go a page further and ", "请再给下一批，在新的一页"),
        ("After moving to another page of {x}, ", "再往下翻一页{x}再"),
        ("Continue one page ahead and ", "再向后翻到新一批，"),
        ("Move to a different page first, then ", "先去下一页，再"),
        ("Bring up another batch with the same settings and ", "麻烦换到后面一组，然后"),
        ("Browse one more screenful, then ", "翻到后面那一屏，接着"),
        ("Please page forward in the {x} results and ", "同样要求看下一页{x}，再"),
    ),
    "saved": (
        ("Resume the search for {x} and ", "继续上回的{x}查询，再"),
        ("Reopen my saved {x} and ", "重开之前那份{x}结果，顺便"),
        ("Use the settings I left on {x}, and ", "用{x}原来的条件重新查一遍，然后"),
        ("Go back to my old list of {x} and ", "把{x}的搜索恢复成上次的样子，再"),
        ("Repeat my earlier {x} search and ", "按当时那套筛选再看{x}，接着"),
    ),
}

PRIORITY = {
    "first": (
        ("the original criterion I used", "头一次做决定的依据"),
        ("the basis of my earliest pick", "起初选的时候看的指标"),
        ("what we prioritized the first time I made a choice", "最早推荐时用的要求"),
        ("the standard for my initial decision", "第一次作选择时的标准"),
        ("what mattered to me at the very beginning", "刚开始最看重的那项"),
        ("the rule from my first ever selection", "最初决定买哪个时的标准"),
        ("whatever led to my very first choice", "我头一回选款的出发点"),
        ("the preference I went by originally", "一开始作决定时所用的偏好"),
        ("the factor we started out with", "最先选商品时用的条件"),
        ("my initial priority, before I changed it", "改主意之前的那条标准"),
    ),
    "latest": (
        ("the last criterion I used", "最近一次做决定的依据"),
        ("the basis of my most recent pick", "上一次选的时候看的指标"),
        ("what we prioritized the last time I made a choice", "最近推荐时用的要求"),
        ("the standard for my most recent decision", "最后一次作选择时的标准"),
        ("what mattered at the end", "最后最看重的那项"),
        ("the rule from my last selection", "上回决定买哪个时的标准"),
        ("whatever led to my most recent choice", "前一回选款的出发点"),
        ("the preference I last went by", "最近作决定时所用的偏好"),
        ("the factor we finished with", "最后选商品时用的条件"),
        ("my latest priority, after I changed it", "改主意之后的那条标准"),
    ),
    "price": (
        ("the smaller cost", "较低的费用"),
        ("saving money", "少花钱"),
        ("the lower price tag", "低价"),
        ("minimizing my total outlay", "省钱"),
        ("whichever costs less", "价格更实惠"),
        ("the best price", "更低的标价"),
    ),
    "rating": (
        ("the higher star score", "较高的用户评分"),
        ("customer feedback scores", "用户的评分"),
        ("the better review stars", "更高的评价分数"),
        ("maximizing the review rating", "顾客打分高"),
        ("whichever buyers rate higher", "买家给分更高"),
        ("the best rating", "更高的星级"),
    ),
}

CHOICES = (
    ("select one of {items} based on {priority}.", "请按{priority}，从{items}里挑一个。"),
    ("using {priority}, choose between {items}.", "在{items}之间做决定，依据是{priority}。"),
    ("pick from {items}, going by {priority}.", "请从{items}里面选，还是按{priority}来。"),
    ("recommend one of {items}. Go by {priority}.", "就以{priority}为准，在{items}中定一个。"),
    ("use {priority} to decide on one of {items}.", "{items}这两件拿{priority}来决定选谁。"),
)

OTHER = (
    ("compare {items} for me.", "帮我看看{items}的区别。"),
    ("give me specifics about the {one} card.", "排{one}的商品，我要了解具体细节。"),
    ("open the product information for the {one} item.", "点开{one}件的资料。"),
    ("show the {one} item in detail.", "详细说下{one}件的情况。"),
)

PAGING = (
    (
        "Continue my {x} results with one more page under the same price filter.",
        "我想再往下翻翻{x}，价位还是一样。",
    ),
    ("Page through to the following results for {x}.", "保持{x}条件，继续往后浏览一页。"),
    ("Keep this budget while moving a page forward.", "在这个价钱限制下，再翻一批出来。"),
    ("Can I browse a page further in {x}?", "{x}还能再往后翻一页吗？"),
    ("Go ahead another page with identical filters on {x}.", "同样的条件再给一页{x}吧。"),
    ("Proceed one page in the {x} results with the price cap unchanged.", "最高价别动，翻到下一批{x}。"),
)

NUMBERS = (("first", "第一"), ("second", "第二"), ("third", "第三"), ("last", "最后"))
PAIRS = (
    ("items one and three", "第一件和第三件"),
    ("the second and third positions", "第二项跟第三项"),
    ("the first and the middle", "第一件和中间的"),
    ("the last and the one above it", "末尾那件和它上面那件"),
    ("the leading two", "打头的两件"),
    ("the last two results", "最后两项"),
    ("the third and first cards", "第三款和第一款"),
    ("options two and one", "第二件和第一件"),
)


def core_contrasts(rows=380):
    rng = Random(4654)
    names = articles()
    for i in range(rows):
        x = rng.choice(names)[1:]
        state = rng.choice(MODES)
        pair = rng.choice(PAIRS)
        one = rng.choice(NUMBERS)
        choice = rng.choice(CHOICES)
        probe = rng.choice(OTHER)
        when = rng.randrange(len(PRIORITY["first"]))
        # Change the address of the list independently of the preference.
        j = rng.randrange(len(PAGES["visible"]))
        for page, options in PAGES.items():
            prefix = fill(options[j % len(options)], x=x)
            for key, labels in PRIORITY.items():
                tail = fill(choice, items=pair, priority=labels[when % len(labels)])
                for text in combine(prefix, tail):
                    yield Example(state, text, (page, key))
            for text in combine(prefix, fill(probe, one=one, items=pair)):
                yield Example(state, text, (page, "other"))
            for text in combine(
                prefix, fill(("which of {items} do you recommend?", "{items}你建议选哪件？"), items=pair)
            ):
                yield Example(state, text, (page, "unsure"))
        for key, labels in PRIORITY.items():
            for text in fill(choice, items=pair, priority=labels[when % len(labels)]):
                yield Example(state, text, ("visible", key))
        if i % 3 == 0:
            for key, criterion in (
                ("price", ("cost", "价格低")),
                ("rating", ("the star rating", "评分高")),
            ):
                for text in fill(
                    rng.choice(
                        (
                            (
                                "Judging on {metric}, do you recommend one of {items}?",
                                "从{metric}的角度考虑，{items}买哪个？",
                            ),
                            (
                                "Between {items}, pick the best on {metric}.",
                                "{items}你推荐哪个？选{metric}的那个。",
                            ),
                        )
                    ),
                    metric=criterion,
                    items=pair,
                ):
                    yield Example(state, text, ("visible", key))
        for text in fill(rng.choice(PAGING), x=x):
            yield Example(state, text, ("advance", "other"))
    # Changes of price or inventory alone do not request an inspection.
    for row in price_requests(rows // 4):
        if row.labels[0] not in {"other", "resume", "resume_first", "resume_last"}:
            yield Example(row.state, row.message, ("other", "other"))


# Vary whether "more", "another" or "next" describes the detail or the
# page. The same follow-up action appears with and without a page change.
EXTRA_VIEWS = (
    (
        ("Of the {x} still in view, ", "还在看的这页{x}里，"),
        ("Bring up further {x} first and ", "再查下一屏{x}，然后"),
    ),
    (
        ("Keeping these results, ", "保留上屏这几件，"),
        ("Moving the results ahead a page, ", "把这组结果后移一页，再"),
    ),
    (
        ("Here on this list of {x} ", "就在眼下这一页{x}里，"),
        ("On the next list of {x} ", "等你找到下一页{x}之后，"),
    ),
    (
        ("Staying here after our last page switch, ", "刚才已经往后翻了，就在这里，"),
        ("Please switch to the next page and ", "这次麻烦你往后翻一下再"),
    ),
    (
        ("Within the three cards you just showed me, ", "在你刚给的三项里，"),
        ("Please get the following three items and ", "请再列下三项再"),
    ),
    (
        ("Without changing what is displayed, ", "画面上的结果先不换，"),
        ("Take me ahead by one page, then ", "向后翻一页以后，"),
    ),
    (
        ("Use this batch of {x} and ", "就以这批{x}为准，"),
        ("Find more {x} with the same price conditions and ", "价位照旧，接着翻到下一批{x}，"),
    ),
    (
        ("We are on a newer page now, so ", "现在已经在新一页，请"),
        ("I need to see another page first. Then ", "我想往后多看一页，接着"),
    ),
)
DETAILS = (
    ("tell me more about the {one} listing.", "排{one}那款请多说说。"),
    ("could you say a little more about the {one} option?", "能不能再多介绍点{one}个的情况？"),
    ("bring up more product details for the {one} of these {x}.", "说说{one}个{x}还有哪些细节。"),
    ("expand the information on the {one} item again.", "帮忙再展开{one}件的商品信息。"),
    ("read the full description for the {one} option.", "再介绍一下{one}件的具体情况。"),
    ("let me see some more of the {one} entry's specifications.", "能多说一点{one}件的规格吗？"),
    ("do another comparison of {items}.", "{items}之间再帮我比一比。"),
    ("compare {items} one more time.", "请再做一次{items}的对照。"),
)
DECISIONS = (
    (
        "can you suggest another pick from {items} {reason}?",
        "再替我挑一次，{items}之间{reason}你选哪一个？",
    ),
    ("I'd like your advice once more {reason} between {items}.", "{items}再给点建议，{reason}怎么选？"),
    (
        "{reason}, what would be your recommendation out of {items}?",
        "再看看{items}吧，{reason}到底要哪件？",
    ),
    ("make one more selection from {items}, {reason}.", "在{items}中再帮我选个，{reason}。"),
    ("give me another suggestion {reason} for {items}.", "再推荐一个，{items}之间{reason}。"),
)
FACTORS = {
    "price": (
        ("considering the cost", "考虑开销"),
        ("to save the most", "想省钱"),
        ("on price alone", "只论价格"),
        ("in terms of price", "按价钱"),
        ("by cost", "按花费多少"),
    ),
    "rating": (
        ("considering the review ratings", "考虑评价分数"),
        ("by buyer ratings", "按买家打分"),
        ("on star rating alone", "只论星级"),
        ("in terms of feedback scores", "按评价高低"),
        ("by customer score", "按用户评分表现"),
    ),
    "unsure": (
        ("in general", "总体来说"),
        ("for me", "你觉得"),
        ("this time", "你看"),
        ("for now", "给我个意见"),
        ("as a shopper", "依你看"),
    ),
    "first": (
        ("using our original priority", "用当初选东西时的理由"),
        ("using the very first decision", "按第一次决定的依据"),
        ("the way we first decided", "依据最早一次的偏好"),
        ("based on my first preference", "按最初的想法"),
        ("using the rule we started with", "按起先用的标准"),
    ),
    "latest": (
        ("using our last priority", "照我上回选的时候的理由"),
        ("using the most recent decision", "按最近一次决定的依据"),
        ("the way we decided last", "依据上一次的偏好"),
        ("based on my latest preference", "按最后一次的想法"),
        ("using the last rule we used", "按最近用的标准"),
    ),
}
ADVANCES = (
    ("Browse further into {x} at that price, on to the next results.", "这个价格再翻一页{x}给我。"),
    ("Keep the amount steady and page ahead in {x}.", "别调金额，继续往下翻{x}。"),
    (
        "May I see another screen of {x} with the price range unchanged?",
        "价钱范围先不变，能否来下一屏{x}？",
    ),
    ("Move ahead in the {x} listings and keep the same maximum amount.", "{x}往后再翻，最高花费维持原样。"),
    ("Please carry on one page further, without changing this ceiling.", "维持限额，去后面那一页看看。"),
)


def page_contrasts(rows=310):
    rng = Random(9185)
    names = articles()
    for i in range(rows):
        state = rng.choice(MODES)
        variables = {"x": rng.choice(names)[1:], "one": rng.choice(NUMBERS), "items": rng.choice(PAIRS)}
        current, following = rng.choice(EXTRA_VIEWS)
        detail = fill(rng.choice(DETAILS), **variables)
        choice = rng.choice(DECISIONS)
        j = rng.randrange(5)
        alternatives = [("other", detail)]
        alternatives.extend(
            (key, fill(choice, reason=clauses[j], **variables)) for key, clauses in FACTORS.items()
        )
        for key, action in alternatives:
            # Bare actions use the current screen. Each explicit page
            # qualifier has its counterpart differing only in page intent.
            for page, words in (("visible", ("", "")), ("visible", current), ("advance", following)):
                for text in combine(fill(words, **variables), action):
                    yield Example(state, text, (page, key))
        for text in fill(rng.choice(ADVANCES), **variables):
            yield Example(state, text, ("advance", "other"))


# The action may precede the page reference in the message. Vary the
# tense with the action, category and order of the card numbers fixed.
PAGE_STATUS = (
    (
        ("on the page you advanced to a moment ago", "在你刚才已经翻到的那页"),
        ("after advancing one more page", "再向下翻一整页以后"),
    ),
    (
        ("within the results already on screen for {x}", "在现在显示的{x}中"),
        ("on a page further ahead for {x}", "在{x}的后一页"),
    ),
    (
        ("on the next page you have already loaded", "从已经翻过来的新一页里"),
        ("on the next page you are going to load", "等你再翻到新一页后"),
    ),
    (
        ("here in the new set of {x}", "就在新出来的这屏{x}里"),
        ("after fetching the next set of {x}", "调出下批{x}之后"),
    ),
    (
        ("on this page we just moved to", "在已经给我的新一批里"),
        ("once we move to the following page", "转到下一批以后"),
    ),
    (
        ("on the newly displayed screen", "在当前显示的这个新页面上"),
        ("one screen further along", "再往下翻一屏以后"),
    ),
)
CUES = (
    (
        ("Now that you have gone a page further, ", "现在已经往后翻了一页，请"),
        ("Would you go a page further, then ", "能再翻一页，然后"),
    ),
    (
        ("Can we stay on the screen just opened and ", "能留在刚才那页上，"),
        ("Can we move a screen ahead and ", "能往后再翻一屏，"),
    ),
    (
        ("Stay with the page of {x} you advanced to and ", "在刚翻到的这页{x}中，"),
        ("Advance a page in {x} and ", "再翻一页{x}，然后"),
    ),
    (
        ("Use this new batch under the same budget and ", "用刚才按相同预算给的这组，"),
        ("Load an additional batch under the same budget and ", "同样的预算再来一批，然后"),
    ),
    (
        ("In the {x} results you just skipped ahead to, ", "在新调出来的这页{x}中，"),
        ("Please skip ahead one page of {x} and ", "请换到{x}后一页，然后"),
    ),
    (
        ("Within the next list you already gave us, ", "就看新一页，请"),
        ("Please continue to the next list and ", "麻烦继续看下一批，然后"),
    ),
    (
        ("The latest page is here. Please ", "新换的这一页可以，麻烦"),
        ("Browse another page first, then ", "麻烦接着翻页，翻完后"),
    ),
    (
        ("While we still have this page, ", "还在这一页时，"),
        ("Please browse ahead by a page and ", "麻烦浏览后一页，再"),
    ),
)
ACTIONS = (
    ("other", ("give me all the product information on the {one} listing", "详细介绍排{one}的商品")),
    ("other", ("show the full description for the {one} one", "点开{one}款的完整描述")),
    (
        "other",
        ("show the price and product details of entry number {digit}", "打开编号{digit}的详情和标价"),
    ),
    ("other", ("tell me more about the {one} option", "再多说说{one}个的细节")),
    ("other", ("let me see the differences between {items}", "帮我看{items}的区别")),
    ("other", ("make a side-by-side comparison of {items}", "给{items}做个对照")),
    ("price", ("recommend the less costly one of {items}", "在{items}里挑出更省钱的")),
    ("rating", ("see which of {items} wins on star rating", "看{items}里买家打分更高的是哪个")),
    ("first", ("choose from {items} by the original decision rule", "用第一次选择的要求评判{items}")),
    ("latest", ("choose from {items} by my latest preference", "用最近一次的选择标准挑{items}")),
)
UNCHANGED = (
    ("with the same limit on price.", "价钱还按原来的最高额度。"),
    ("keeping the ceiling intact.", "照原本的价格上限。"),
    ("with this exact price range.", "还是当前价位。"),
    ("without changing the amount I can spend.", "花费限额别动。"),
    ("holding the budget constant.", "照这个预算。"),
)
NEXT = (
    ("Page forward through {x} results, ", "再往后翻一批{x}，"),
    ("Move ahead one page on {x}, ", "麻烦接着往下翻一页{x}，"),
    ("Keep going to the next three {x}, ", "请继续列出下面三件{x}，"),
    ("Show another page of {x}, ", "接着看另一屏{x}，"),
    ("Browse a bit further for {x}, ", "再往后浏览一批{x}，"),
)


def order_contrasts(rows=720):
    rng = Random(1591)
    names = articles()
    for i in range(rows):
        one = rng.randrange(len(NUMBERS))
        params = {
            "x": rng.choice(names)[1:],
            "one": NUMBERS[one],
            "digit": (str(one % 3 + 1),) * 2,
            "items": rng.choice(PAIRS),
        }
        state = rng.choice(MODES)
        criterion, template = rng.choice(ACTIONS)
        action = fill(template, **params)
        position = rng.choice(PAGE_STATUS)
        cue = rng.choice(CUES)
        for loc, prefix, place in zip(("visible", "advance"), cue, position, strict=True):
            prior = fill(prefix, **params)
            after = fill(place, **params)
            for text in (
                *combine(prior, action, (".", "。")),
                *combine(("Could you ", "想请你"), action, (" ", "。请"), after, ("?", "操作。")),
            ):
                yield Example(state, text, (loc, criterion))
        for text in combine(fill(rng.choice(NEXT), **params), rng.choice(UNCHANGED)):
            yield Example(state, text, ("advance", "other"))


def contrasts(rows=380):
    yield from core_contrasts(rows)
    yield from page_contrasts(min(310, rows))
    yield from order_contrasts(min(720, 2 * rows))


def dataset():
    return labelled_batches(
        FIELDS,
        ("time_references", core_contrasts()),
        ("page_word_sense", page_contrasts()),
        ("page_order", order_contrasts()),
    )
