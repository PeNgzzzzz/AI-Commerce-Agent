"""Contrast short replies, image edits and dependent actions without using dialogue benchmarks."""

from random import Random

from .context_examples import bilingual, combine, fill
from .followup_examples import CHOICES, DESCRIBE, END
from .policy_examples import catalog


def assistance(rng, items):
    """The same short request can refer to a previous pair or the whole page."""
    for lead in (
        ("Can you ", "能不能"),
        ("Please ", "麻烦你"),
        ("", ""),
        ("Could you ", "可以"),
        ("Would you ", "来"),
    ):
        for phrase in (
            ("help me pick", "帮我选吧"),
            ("give me a recommendation", "给个建议"),
            ("help me select", "帮我定一下"),
            ("help me make the choice", "帮我做个决定"),
            ("give me a hand choosing", "替我拿个主意"),
            ("help me decide", "帮忙挑"),
            ("choose for us", "帮我们选一个"),
            ("pick a winner for me", "替我挑出一个"),
            ("suggest one", "推荐一个呗"),
            ("help with the decision", "帮忙做选择"),
        ):
            text = combine(lead, phrase)
            for state in ("pair", "list", "focus", "photo"):
                yield from bilingual(
                    state, text, "current", "unsure", "previous" if state == "pair" else "page"
                )
        for phrase in (
            ("help me use the search controls", "讲讲搜索怎么用"),
            ("show me the help menu", "打开帮助菜单"),
            ("explain what this app can do", "介绍软件功能"),
        ):
            for state in ("pair", "start", "list"):
                yield from bilingual(state, combine(lead, phrase), "current", "help")
    for _ in range(135):
        key, en, zh, *_ = rng.choice(items)
        text = fill(
            rng.choice(
                (
                    (
                        "I'd appreciate a recommendation between the {p} we just compared.",
                        "刚才比较的{p}帮着给点建议。",
                    ),
                    ("Could you help me choose from those {p}?", "这些{p}能帮我挑一下吗？"),
                    (
                        "Having trouble with the {p}. Which one do you recommend?",
                        "{p}看花眼了，你觉得买哪个？",
                    ),
                    ("I need a hand deciding which of the {p} to buy.", "{p}买哪个得请你帮个忙。"),
                )
            ),
            p=(en, zh),
        )
        yield from bilingual("pair", text, "current", "unsure", "previous", active=key)
    for _ in range(185):
        ceiling = str(rng.randint(58, 175))
        words = fill(
            rng.choice(
                (
                    (
                        "Could you search for something blue, in stock, for at most {n} dollars?",
                        "查下蓝色的，有货，最多{n}美元行吗？",
                    ),
                    (
                        "Find me a white one in stock under {n} USD.",
                        "找一下白色的，要有现货，花不到{n}美金。",
                    ),
                    ("Show me anything black for less than {n} dollars.", "想看黑色的，价格低于{n}美元。"),
                    (
                        "I need something in stock. It should be red and no more than {n} dollars.",
                        "得是现货，红色，价钱不超过{n}美金。",
                    ),
                )
            ),
            n=(ceiling, ceiling),
        )
        yield from bilingual("start", words, "current", "product")
        yield from bilingual("list", words, "edit", "list", active=rng.choice(items)[0])


def anchors(rng, items):
    """Contrast anchoring to an upload with resetting and inspecting its result list."""
    keep = (
        ("Match this photo to ", "参照刚才的照片搜"),
        ("Using the image I uploaded, please find ", "照我上传过的图找"),
        ("Find something like my picture among the ", "在图搜结果中筛选"),
        ("I'd like options in the style of my photo. Find ", "沿用照片的风格，查查"),
        ("Use my image to look up ", "用我这张图片查"),
        ("Can you search from the original picture for ", "能根据原图找一下"),
    )
    reset = (
        ("I’m done with that picture. Search afresh for ", "照片先不用了，另外找"),
        ("Ignore the image and run a new search for ", "去掉图片重新搜"),
        ("Start over with no reference image. Show ", "不用参考图，从头看"),
    )
    for _ in range(275):
        _, en, zh, *_ = rng.choice(items)
        state = rng.choice(("photo", "photo", "focus", "pair"))
        part = fill(
            rng.choice(
                (
                    ("black {p} available now", "黑色{p}现货"),
                    ("{p} that you can ship right away", "现在能发货的{p}"),
                    ("white {p} that are in stock", "有货的白色{p}"),
                    ("blue {p}", "蓝色的{p}"),
                    ("{p} in stock, please", "有现货的{p}"),
                )
            ),
            p=(en, zh),
        )
        for route, prefix in (("edit", rng.choice(keep)), ("new", rng.choice(reset))):
            yield from bilingual(state, combine(prefix, part), route, "list", photo=True)
        scope = rng.choice(tuple(END))
        group = rng.choice(END[scope])
        lead = fill(
            rng.choice(
                (
                    ("From the matches to my image, consider {x} and ", "照片搜出来的{x}里，"),
                    ("Of the items you found by photo, take {x}, then ", "就以图搜图找到的{x}，"),
                    ("Looking at {x} from the picture results, ", "图搜这页的{x}，"),
                )
            ),
            x=group,
        )
        goal = rng.choice(("price", "rating"))
        describe = rng.choice((True, False))
        text = combine(lead, rng.choice(CHOICES[goal]), rng.choice(DESCRIBE) if describe else ("", ""))
        yield from bilingual(
            state, text, "current", goal, scope, photo=True, review="details" if describe else "none"
        )


def coordinated(rng, items):
    """Keep group and criterion fixed while crossing the two optional operations."""
    for _ in range(490):
        key, en, zh, *_ = rng.choice(items)
        state = rng.choice(("list", "pair", "focus"))
        scope = rng.choice(("mentioned", "mentioned", *END))
        middle = (
            ("the middle and first entries", "中间和打头的"),
            ("the bottom item and the middle one", "最下边那款与居中的"),
            ("the middle one and the last one", "正中的跟最后的"),
            ("numbers three and two", "三号跟二号"),
            ("two and one on the page", "二号跟一号"),
            ("the top one and the one in the middle", "排最前的跟中间那个"),
        )
        x = rng.choice(END[scope] + middle if scope == "mentioned" else END[scope])
        goal = rng.choice(("price", "rating"))
        activity = rng.choice(
            (
                ("edit", ("Leave just the ones in stock. ", "把没货的过滤掉，")),
                ("edit", ("Make those black instead. ", "这次改黑色，")),
                ("new", fill(("Find some {p} for me. ", "我想买{p}，搜一下，"), p=(en, zh))),
                ("current", ("I'm ready to decide. ", "准备定了，")),
                ("next", ("Skip this page and go on to the next. ", "先往后翻一页，")),
            )
        )
        route, lead = activity
        active = rng.choice([p[0] for p in items if p[0] != key]) if route == "new" else key
        compare = fill(
            rng.choice(
                (
                    ("compare {x}, then ", "把{x}对比一下，"),
                    ("can you put {x} next to each other and ", "拿{x}摆到一块比比，再"),
                    ("line up {x} for a comparison, ", "对照看看{x}有什么区别，"),
                    ("let me see how {x} compare. Then ", "帮忙比较一下{x}，之后"),
                    ("give me a side-by-side view of {x}. Please ", "将{x}并排给我看下差别，然后"),
                )
            ),
            x=x,
        )
        only = fill(
            rng.choice(
                (
                    ("of {x}, ", "就{x}，"),
                    ("consider only {x}, then ", "只考虑{x}，"),
                    ("looking at {x}, ", "范围是{x}，"),
                )
            ),
            x=x,
        )
        choice = rng.choice(
            CHOICES[goal]
            + (
                (
                    ("settle on the smaller price tag", "给我挑个少掏钱的"),
                    ("pick the budget option", "拿花费最少的"),
                    ("go for the one that saves the most", "帮我选更省的"),
                )
                if goal == "price"
                else (
                    ("choose the one that did best with reviewers", "选大家评价分更高的"),
                    ("give me your pick based on the highest star count", "哪个星多替我选哪个"),
                    ("decide according to the higher customer score", "给我留下口碑评分最高的"),
                )
            )
        )
        detail = rng.choice(
            DESCRIBE
            + (
                (". Then read out the full entry for the winner", "，再给我展开说说留下的那个"),
                (" and let me have a closer look at the one you settle on", "，选出的那个还得讲讲具体信息"),
            )
        )
        for review, prefix, suffix in (
            ("none", only, ("", "")),
            ("compare", compare, ("", "")),
            ("details", only, detail),
            ("both", compare, detail),
        ):
            yield from bilingual(
                state,
                combine(lead, prefix, choice, suffix),
                route,
                goal,
                scope,
                active=active,
                review=review,
            )


def continuity_batches():
    rng = Random(31607)
    items = catalog()
    for generate in (assistance, anchors, coordinated):
        yield "continuity/" + generate.__name__, list(dict.fromkeys(generate(rng, items)))
