"""Identify the requested category separately from a named source of filters.

Each group uses the same two catalog nouns in the same order. Both nouns
serve as the target of a price transfer and of a return in different rows.
A fifth utterance mentions the same pair without requesting either operation.
"""

from random import Random

from backend.qwen_policy import prompt
from backend.review import DIRECTIONS

from .context_examples import combine, fill
from .intent_examples import articles
from .switch_examples import Request
from .transition_examples import MODES, actions

LIMITS = (
    ("spending limit", "消费上限"),
    ("budget", "预算"),
    ("price ceiling", "最高价"),
    ("price range", "价位"),
    ("maximum price", "价格上限"),
    ("limit", "限额"),
)
BORROW = (
    (
        ("Search for {a} using just the {p} on {b}", "帮我找{a}，只用{b}的{p}"),
        ("Reuse just the {p} on {a} to search for {b}", "帮我用{a}的{p}找{b}，其他都不用"),
    ),
    (
        ("For {a}, take the {p} from the {b} list and nothing else", "再看{a}，{p}照{b}那份就好"),
        ("From the {a} list take just the {p} over to {b}", "从{a}那份把{p}单独带到{b}"),
    ),
    (
        ("Back to {a}, but borrow only the {p} I had for {b}", "重看{a}，这回只借{b}那边定的{p}"),
        ("Borrow only the {p} I had for {a} when we go back to {b}", "借用{a}那边定的{p}再看{b}，其他不带"),
    ),
    (
        ("Try {a} on the same {p} as {b}, no other constraints", "想再查{a}，单独沿用{b}的{p}"),
        ("Apply the same {p} as {a} to {b}, no other constraints", "按{a}的{p}查{b}，别的要求都算了"),
    ),
    (
        ("Could you look up {a} and copy only the {p} of those {b}?", "再开一项{a}，{p}用{b}的就好"),
        (
            "Could you copy only the {p} of those {a} when looking up {b}?",
            "把{a}的{p}复制过去再开一项{b}，只要这一项",
        ),
    ),
    (
        (
            "The {a} list needs another run. Only bring the {p} over from {b}",
            "再跑一次{a}吧，仅带过来{b}那次的{p}",
        ),
        (
            "The {a} list has the {p} I need. Transfer that alone and retry {b}",
            "上次查{a}的{p}正好，拿这条重搜{b}",
        ),
    ),
    (
        (
            "Look for {a} again within the {p} we set on {b}, nothing more",
            "找{a}，只要不超之前看{b}时定的{p}",
        ),
        (
            "Use the {p} we set on {a} for another look at {b}, nothing more",
            "只在之前看{a}定的{p}里挑{b}吧",
        ),
    ),
)
RECOVER = (
    (
        (
            "Put the search for {a} back the way it was before we looked at {b}",
            "把{a}那套条件恢复成看{b}之前的样子",
        ),
        ("Set {a} aside and put the search for {b} back the way it was", "先放着{a}，原样调出那份{b}搜索"),
    ),
    (
        (
            "I meant my old list of {a}, the one with its own {p}, not {b}",
            "我还要之前的{a}，用它自己的{p}和其他条件，{b}先搁着",
        ),
        (
            "That was it for {a}. Go back to {b} with its own {p} and other filters",
            "{a}先看到这儿，换回{b}，它原来的{p}和其他要求都保留",
        ),
    ),
    (
        (
            "Restore all the criteria for {a}. We can finish {b} later",
            "按当时的所有条件重查{a}，{b}之后再说",
        ),
        (
            "We can finish {a} later. Restore all the criteria for {b}",
            "{a}之后再说，按当时的所有条件重查{b}",
        ),
    ),
    (
        (
            "Could I have my {a} search back as it was when we moved on to {b}?",
            "还想接着看{a}，照换到{b}前的要求重开",
        ),
        (
            "Could we pause {a} now and resume that earlier search for {b}?",
            "先停一下{a}，帮忙重开之前那份{b}搜索",
        ),
    ),
    (
        ("Resume my {a} list in full and leave {b} for tomorrow", "把当时{a}那一项完整找回来，{b}留到明天"),
        ("Leave {a} for tomorrow and resume my {b} list in full", "{a}留到明天，把当时{b}那一项完整找回来"),
    ),
)
OTHER = (
    ("Keep only the color of {a} in a search for {b}", "用{a}的颜色再找{b}，其他别带"),
    ("I'd like {a} in the same brand as {b}", "我找{a}，要和{b}同一个牌子"),
    ("Skip {a} and start over with a fresh search for {b}", "{a}先跳过，{b}从头开始重新查"),
    ("Do you have both {a} and {b}?", "有没有{a}和{b}两种商品？"),
    ("I have a single {p} for {a} and {b} together", "{a}和{b}这两种加起来共用一份{p}"),
    ("Use every filter on {a} when you look for {b}", "把挑{a}的时候所有条件都复制给{b}"),
    ("I need {a} at a lower price than {b}", "我需要的{a}得比{b}便宜"),
)


REUSE = (
    (
        (
            "Take {a} as the destination and {b} as the source of the {p}. Nothing else",
            "{a}只套用{b}的{p}，别的重置",
        ),
        (
            "Take {a} as the source of the {p} and {b} as the destination. Nothing else",
            "{a}的{p}只套用到{b}，别的重置",
        ),
    ),
    (
        (
            "Restart my {a} search using no filter except the {p} we gave {b}",
            "重查{a}，除了{b}那边的{p}，别的都不要",
        ),
        (
            "I only want the {p} we gave {a} when you restart my {b} search",
            "除了{a}那边的{p}，别的都不要，重查{b}",
        ),
    ),
    (
        (
            "Review the {a} results with a different {p}, the one I used on {b}. No extras",
            "查{a}，只设一条，就按当时买{b}的{p}",
        ),
        (
            "The {p} on the {a} results is the only setting I want on {b}",
            "查过的{a}有个{p}，只留这个去找{b}",
        ),
    ),
    (
        (
            "For the {a} options I'm adopting only the {p} previously set for {b}",
            "这批{a}我打算单独沿用{b}当时的{p}",
        ),
        (
            "From the {a} options I'm adopting only the {p} for a new list of {b}",
            "这批{a}我只要沿用{p}，给接下来要找的{b}用",
        ),
    ),
    (
        ("Let's revisit {a}, keeping just the {p} assigned to {b}", "回过头来再挑{a}，只用给{b}定的{p}"),
        ("Keeping just the {p} assigned to {a}, let's revisit {b}", "只用给{a}定的{p}，回过头来再挑{b}"),
    ),
    (
        (
            "Replace all my {a} filters with a single setting, the {b} {p}",
            "把{a}的条件都换掉，只用{b}的{p}搜",
        ),
        (
            "The {a} {p} should replace all my filters on the next search for {b}",
            "把{a}的{p}拿出来，当成再搜{b}唯一的条件",
        ),
    ),
    (
        (
            "Run the {a} query again, carrying across only the {p} from the {b} results",
            "给{a}换个条件重来，只取{b}那次的{p}",
        ),
        (
            "Carry across only the {p} from the {a} results and run the {b} query again",
            "只取{a}那次的{p}，给{b}换个条件重来",
        ),
    ),
)


def examples(size=288):
    rng = Random(73291)
    items = articles()
    # A second batch interchanges source and destination clauses. Keep
    # all five labels even when both verbs and names stay the same.
    for i in range(2 * size):
        state = rng.choice(MODES)
        first, last = rng.sample(items, 2)
        choice = {"a": first[1:], "b": last[1:], "p": rng.choice(LIMITS)}
        variants = (*rng.choice(BORROW if i < size else REUSE), *rng.choice(RECOVER), rng.choice(OTHER))
        task = rng.choice(list(actions(rng)))[1] if i % 4 == 0 else None
        for label, frame in zip(DIRECTIONS, variants, strict=True):
            pair = fill(frame, **choice)
            if task and label != "other":
                pair = combine(pair, (" " if pair[0].endswith("?") else ". ", "，"), task)
            for message in pair:
                yield Request(state, message, label)


def dataset():
    batch, labels = [], {}
    for row in examples():
        key = prompt(row.state, row.message)
        value = ([(0, len(row.message.strip()), 0)], [DIRECTIONS.index(row.transition)])
        if labels.setdefault(key, value) != value:
            raise ValueError("Conflicting labels for a two-category request")
        batch.append((row, None))
    return [("directions", batch)], labels
