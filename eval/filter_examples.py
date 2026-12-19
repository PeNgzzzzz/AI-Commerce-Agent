"""Teach the difference between reopening a search and restoring selected fields."""

from dataclasses import replace
from random import Random

from backend.constraints import CatalogVocabulary, Constraints
from backend.context_policy import Context
from backend.embeddings import load_catalog
from backend.shopping_language import Request

from .context_examples import combine, fill
from .policy_examples import catalog
from .retention_examples import BROWSE, COMMON, retention_batches
from .role_examples import AFTER, TransferTurn, relation_batches
from .topics_examples import TRANSFER, topics_batches

# Match the product, requested slots and follow-up operations. Only the
# relationship with the active results or the earlier search changes.
LIVE = (
    ("when you list {x}, copy over just the {f} from this page", "查{x}，只带上眼前这页的{f}"),
    ("for {x}, take only the {f} from what you just showed", "接着给我看{x}，照搬刚才这批的{f}就行"),
    ("look for {x} too, same {f} as here", "给{x}也套用一下当前的{f}"),
    ("the {f} should stay as it is on screen even for {x}", "换到{x}也照屏幕上这批商品的{f}来"),
    ("try {x} under the {f} from the latest results", "把现在用的{f}转用到{x}那边"),
    ("from the current list, pass only the {f} to {x}", "找{x}吧，就沿用眼下这份清单的{f}"),
)
PAST = (
    ("when you list {x}, retrieve only their old {f}", "查{x}，只拿回上回找它们的{f}"),
    ("for {x}, take just the {f} from our first look at them", "接着给我看{x}，仅用我头回挑它们时的{f}"),
    ("look again for {x} and recover their former {f} alone", "给{x}找回原先那份{f}就够了"),
    ("the only part I want from that {x} search is its {f}", "回到原来看的{x}，当时的条件我只要{f}"),
    ("just the {f} we originally specified for {x} should come back", "把当初挑{x}用过的{f}单独找回来"),
    (
        "go to {x} and restore their own {f} but nothing else",
        "再看{x}吧，沿用上次的{f}，不要那时的其它筛选",
    ),
)
TERMS = {
    **TRANSFER,
    "carry_budget": (
        *TRANSFER["carry_budget"],
        ("price cap", "限价"),
        ("price band", "价位"),
        ("budget", "预算"),
        ("spending limit", "可接受的金额"),
    ),
    "carry_budget_brand": (
        ("brand and price limit", "预算及品牌"),
        ("price cap and brand", "牌子和最高价"),
    ),
    "carry_color_brand": (("brand and shade", "颜色和品牌"),),
    "carry_budget_color_stock": (("availability, color and budget", "预算、现货和颜色"),),
}


def field_pairs():
    """Keep both sources valid training labels even for a missing saved category."""
    rng = Random(66403)
    articles = [row[:3] for row in catalog() if row[0] in COMMON]
    for _ in range(480):
        target, active = rng.sample(articles, 2)
        mode = rng.choice(BROWSE)
        operation = rng.choice([k for k in TERMS if k != "carry_filters"] + ["carry_budget"] * 3)
        slot = rng.choice(TERMS[operation])
        suffix = rng.choice(AFTER)
        for source, templates in (("current", LIVE), ("saved", PAST)):
            words = fill(rng.choice(templates), x=target[1:], f=slot)
            for text in combine(words, suffix):
                turn = TransferTurn(mode, text, "new", "list", treatment=operation, source=source)
                yield from two_histories(turn, active[0], target[0])


def two_histories(turn, active, target):
    for topics in ((), ((target, "", ""),)):
        yield (
            turn,
            Context(
                mode=turn.state,
                size=3,
                filters=Constraints(subcategories=frozenset({active})),
                topics=topics,
            ),
        )


def filter_batches():
    """Reuse the main network's existing prompts without drawing from test inputs."""
    # Restoring every saved filter is a full recall. The saved label is
    # reserved for an explicit subset, so it always has slot supervision.
    for key, batch in relation_batches():
        yield (
            key,
            [
                (replace(row, source="recall"), ctx)
                if row.treatment == "carry_filters" and row.source == "saved"
                else (row, ctx)
                for row, ctx in batch
            ],
        )
    vocabulary = CatalogVocabulary(load_catalog())
    groups = {"current": [], "recall": []}
    for _, rows in topics_batches():
        for row in rows:
            if not (row.treatment.startswith("carry_") or row.treatment == "recall") or row.target:
                continue
            req = Request.parse(row.message, vocabulary, 3, row.state, (), interpret=False)
            names = vocabulary.topic_order(req.text, req.changes.subcategories)
            if len(names) != 1 or names[0] not in COMMON or names[0] == row.active:
                continue
            source = "recall" if row.treatment == "recall" else "current"
            turn = TransferTurn(**vars(row), source=source)
            groups[source].extend(two_histories(turn, row.active, names[0]))
    yield from groups.items()
    yield "fields", list(field_pairs())
    yield "positions", list(previous_positions(vocabulary))

    yield "first", list(first_switches())


# On a first switch, "same" can refer to the active page. An explicit
# reference to a particular search still needs that search even when absent.
# Include both cases to avoid learning "no history means always use live".
FIRST = (
    ("search for {x} as well with those {f}", "也要{x}，照刚刚定的{f}找"),
    ("those same {f} apply when you look for {x}", "换到{x}也是一样的{f}"),
    ("try {x} instead, my earlier {f} still apply", "改看{x}，之前讲的{f}继续有效"),
    ("I'll also need {x} and the {f} shouldn't change", "我还差{x}，{f}都别改"),
    ("one more thing, {x} with identical {f}", "还有个{x}也要买，还是这套{f}"),
    ("for the next thing, {x}, maintain my {f} from before", "下一样看{x}，{f}沿用刚才的"),
    ("use those {f} again, this time for {x}", "这次给我搜{x}，要求还是先前的{f}"),
    ("I also want {x} subject to the same old {f}", "顺便找找{x}，{f}跟上面一模一样"),
)
EXPLICIT = (
    ("recover the old {f} belonging to my {x} search", "找回我当时查{x}的{f}"),
    ("reopen {x} using just the previous {f} for those", "重新挑{x}，只用当初给它定的{f}"),
    ("search {x} using only the {f} specific to my old list of them", "搜{x}只继承它之前专用的{f}"),
    ("restore the earlier {f} for {x}", "恢复{x}之前的{f}"),
    ("what can you find for {x} with their first {f} alone", "帮我按第一次给{x}说的{f}来找，其它不算"),
    ("get back the {f} from last time we tried {x}", "把上次看{x}时谈的{f}调出来"),
    ("look at {x} again at their former {f}", "再看{x}，按它自己之前那份{f}来"),
    ("for {x}, just recover their initial {f}", "只把{x}最开始的{f}恢复回来"),
)


def first_switches():
    rng = Random(5739)
    articles = [row[:3] for row in catalog() if row[0] in COMMON]
    for _ in range(384):
        target, active, other = rng.sample(articles, 3)
        mode = rng.choice(BROWSE)
        operation = rng.choice([*TERMS, "carry_budget", "carry_filters", "carry_filters"])
        suffix = rng.choice(AFTER[:4])
        slot = rng.choice(TERMS[operation])
        for label, phrases in (("current", FIRST), ("saved", EXPLICIT)):
            if label == "saved" and operation == "carry_filters":
                label = "recall"
            message = fill(rng.choice(phrases), x=target[1:], f=slot)
            for words in combine(message, suffix):
                row = TransferTurn(mode, words, "new", "list", treatment=operation, source=label)
                # Match an empty stack to an unrelated previous product, or a known target.
                for previous in ("", other[0] if label == "current" else target[0]):
                    yield (
                        row,
                        Context(
                            mode=mode,
                            size=3,
                            filters=Constraints(subcategories=frozenset({active[0]})),
                            topics=((previous, "", ""),) if previous else (),
                        ),
                    )


def previous_positions(vocabulary):
    """Vary the active page independently in the earlier three-category examples."""
    rng = Random(75121)
    for key, rows in retention_batches():
        if key != "retention/three_names":
            continue
        for row in rows:
            if not row.target:
                continue
            req = Request.parse(row.message, vocabulary, 3, row.state, (), interpret=False)
            names = vocabulary.topic_order(req.text, req.changes.subcategories)
            if len(names) != 3:
                raise ValueError("Expected three catalog names")
            for page in (rng.choice(names), rng.choice(sorted(COMMON.difference(names)))):
                others = [key for key in names if key != page]
                saved = rng.sample(others, rng.randrange(len(others) + 1))
                yield (
                    row,
                    Context(
                        mode=row.state,
                        size=3,
                        filters=Constraints(subcategories=frozenset({page})),
                        topics=tuple((key, "", "") for key in saved),
                    ),
                )
