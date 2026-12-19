"""Bilingual pairs that separate the page to use from the operations requested on it."""

from random import Random

from .context_examples import bilingual, combine, fill
from .followup_examples import CHOICES, COMPARE, DESCRIBE, END
from .policy_examples import catalog


def routes(rng, items):
    """Hold the utterance constant. Change only the article that was on screen."""
    for _ in range(300):
        (key, en, zh, *_), (other, *_) = rng.sample(items, 2)
        state = rng.choice(("list", "pair", "focus"))
        scope = rng.choice(tuple(END))
        group = rng.choice(END[scope])
        goal = rng.choice(("price", "rating"))
        choice = rng.choice(CHOICES[goal])
        lead = fill(
            rng.choice(
                (
                    ("As for {p}, ", "{p}的话，"),
                    ("Let me decide on {p}. ", "想定一下{p}了，"),
                    ("Can you help with {p}? ", "关于{p}能帮个忙吗？"),
                )
            ),
            p=(en, zh),
        )
        compare = fill(rng.choice(COMPARE), x=group)
        choose = fill(("consider {x} and {c}.", "考虑{x}，{c}。"), x=group, c=choice)
        detail = rng.choice(DESCRIBE)
        review, tail = rng.choice(
            (
                ("none", choose),
                ("compare", combine(compare, choice)),
                ("details", combine(choose, detail)),
                ("both", combine(compare, choice, detail)),
            )
        )
        for route, active in (("new", other), ("current", key)):
            yield from bilingual(
                state, combine(lead, tail), route, goal, scope, active=active, review=review
            )
        change = rng.choice(
            (
                ("Limit that selection to what you have at hand. ", "先只留库存里有的，"),
                ("Narrow those down to white only. ", "在原来那些里筛出白色的，"),
                ("Switch the color to blue. ", "颜色改要蓝色的，"),
            )
        )
        page = rng.choice(
            (
                ("Move on to a different page of those results. ", "先换到后一页，"),
                ("I’ve seen this set. Bring up another batch. ", "这些看过了，再往后找一批，"),
            )
        )
        for route, prefix in (("edit", change), ("next", page)):
            yield from bilingual(
                state, combine(prefix, tail), route, goal, scope, active=key, review=review
            )


def constraints(rng, items):
    """A change of topic can explicitly retain part or all of the previous search."""
    for _ in range(205):
        (old, *_), (_, en, zh, *_) = rng.sample(items, 2)
        mode = rng.choice(("list", "pair", "focus", "photo"))
        lead = fill(
            rng.choice(
                (
                    ("Can we look for {p} as well? ", "再帮我看一下{p}吧，"),
                    ("Moving on to {p}. ", "接着我要找{p}了，"),
                    ("This time I’m in the market for {p}. ", "这次要买的东西是{p}，"),
                )
            ),
            p=(en, zh),
        )
        options = {
            "carry_budget": (
                ("Only the spending ceiling stays the same.", "只是最高花费不变，剩下的重新来。"),
                (
                    "I'll pay the same amount at most. The other requirements are gone.",
                    "钱还是之前那么多，别的不限。",
                ),
            ),
            "carry_color": (
                ("Just keep the old shade and start over otherwise.", "除了用上次的颜色之外就没有要求了。"),
                (
                    "Something to match in color, with no other conditions.",
                    "只想颜色配套，价位库存都无所谓。",
                ),
            ),
            "carry_filters": (
                ("All my earlier constraints still hold.", "之前的每一个条件都有效。"),
                ("Keep the full set of filters in place.", "仍然用上一组筛选要求。"),
            ),
            "literal": (
                ("Forget the whole earlier search.", "先前的要求都作废。"),
                ("A completely fresh selection this time.", "从头来一遍，不继承任何条件。"),
            ),
        }
        for treatment, phrases in options.items():
            message = combine(lead, rng.choice(phrases))
            yield from bilingual(
                mode, message, "new", "list", active=old, treatment=treatment, previous_color="red"
            )


def detours(rng, items):
    """Discussing another item is different from moving to a new page."""
    for _ in range(250):
        key, en, zh, *_ = rng.choice(items)
        lead = fill(
            rng.choice(
                (
                    ("One last question on these {p}. ", "这些{p}最后还有一点想问，"),
                    ("Before I move on from this group of {p}, ", "翻过去之前，关于这批{p}，"),
                    ("While I have these {p} on the screen, ", "趁这几个{p}还在眼前，"),
                )
            ),
            p=(en, zh),
        )
        mode = rng.choice(("list", "pair", "focus"))
        prior = rng.choice(("price", "rating")) if mode == "pair" else ""
        which = rng.choice((("first", "第一"), ("second", "第二"), ("last", "最后一")))
        detail = fill(("can I get a closer look at the {i} one?", "让我先仔细看下{i}款吧。"), i=which)
        for route, part in (
            ("current", detail),
            ("next", combine(("turn to the next page and ", "翻到下页再"), detail)),
        ):
            yield from bilingual(
                mode, combine(lead, part), route, "details", "mentioned", active=key, criterion=prior
            )
        scope = rng.choice(tuple(END))
        goal = rng.choice(tuple(CHOICES))
        request = fill(
            ("back to deciding, {c} out of {x}.", "回到刚才的选择，在{x}里面{c}。"),
            x=rng.choice(END[scope]),
            c=rng.choice(CHOICES[goal]),
        )
        yield from bilingual(
            "pair",
            combine(lead, request),
            "current",
            goal,
            scope,
            active=key,
            criterion=rng.choice(("price", "rating")),
        )


def grounding_batches():
    rng = Random(83011)
    items = catalog()
    for generate in (routes, constraints, detours):
        yield "grounding/" + generate.__name__, list(dict.fromkeys(generate(rng, items)))
