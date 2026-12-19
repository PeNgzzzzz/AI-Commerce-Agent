"""Independent bilingual target positions with counterfactual browsing histories.

Keep the three nouns, the order, and the displayed category constant across
alternative intentions. Also show each instruction with an unrelated page.
The distractors have no correlation with the position of the desired noun.
"""

from dataclasses import dataclass
from random import Random

from backend.constraints import Constraints
from backend.context_policy import Context

from .context_examples import combine, fill
from .policy_examples import catalog
from .retention_examples import ACTIVITY, BROWSE, COMMON
from .topics_examples import TopicTurn

# Split predicates at the product, so subjects as well as objects can win.
NEW = (
    ("I'd like to try {x} now", "我眼下就想挑{x}"),
    ("please pull up {x}", "这会儿请列出{x}"),
    ("start fresh on {x}", "这回从头找{x}"),
    ("can you get me some {x}", "能给我找几个{x}吗"),
    ("let's concentrate on {x} instead", "咱们改成看{x}吧"),
    ("the only thing I need today is {x}", "今天唯一要买的是{x}"),
    ("switch over to {x}", "转到{x}去看看"),
    ("{x} are next on my list", "{x}才是我现在要看的"),
    ("{x} are what I'm looking for", "{x}正是我想找的"),
    ("{x} come first today", "{x}今天优先安排"),
    ("{x} are the ones to show me now", "{x}眼下先给我看看"),
    ("only {x} for the moment", "目前只考虑{x}"),
)
AGAIN = (
    ("let's return to my earlier {x} search", "咱们回到前面查的{x}吧"),
    ("bring up {x} with the old filters", "照之前的筛选重新找{x}"),
    ("continue looking for the same {x} as earlier", "接着看刚才那批{x}"),
    ("could you go back to {x}", "能不能接回前头的{x}"),
    ("let me revisit the {x} I was browsing", "请让我再看下原来搜的{x}"),
    ("restore the previous search for {x}", "帮我还原上回查{x}的条件"),
    ("pick up where we left off with {x}", "继续前面没看完的{x}"),
    ("{x} are the ones to reopen", "{x}用之前的条件再来一遍"),
    ("{x} please, just as we had them before", "{x}还按最早那次的要求来搜"),
    ("{x} with my previous settings please", "{x}给我恢复之前的设置"),
)
DEFER = (
    ("{x} can wait until the weekend", "{x}等周末再说"),
    ("put {x} on hold", "搁置一下{x}"),
    ("leave the {x} alone for now", "先放一放{x}"),
    ("I'll look at {x} tomorrow", "明天再挑{x}"),
    ("we can do {x} some other time", "{x}下回再看也行"),
    ("{x} aren't urgent", "{x}这事不着急"),
    ("put off the {x} for another day", "把{x}推到改天吧"),
    ("let's park {x}", "暂时搁下{x}好了"),
    ("I've had my fill of {x}", "{x}我已经看够了"),
    ("we'll get to {x} later on", "回头才轮到{x}"),
    ("the {x} are for next month", "{x}是下个月的事"),
    ("I'm through with the {x}", "{x}就到这吧"),
    ("pause {x} for a bit", "缓一缓再看{x}"),
    ("{x} are for another occasion", "{x}留到别的场合"),
)
BREAK = ((". ", "。"), (", ", "，"), (", but ", "，不过"), (" — ", "，"), (" and ", "，还有"))
AND = ((" and ", "和"), (" plus ", "跟"), (" or ", "、"), (" as well as ", "还有"))
ROLES = ("first", "middle", "last")


def statements(rng, names, request, position):
    chunks = []
    joint = rng.random() < 0.5 and position != 1
    for index, item in enumerate(names):
        if joint and ((position == 0 and index == 2) or (position == 2 and index == 1)):
            continue
        if chunks:
            chunks.append(rng.choice(BREAK))
        if index != position and joint:
            item = combine(item, rng.choice(AND), names[index + 1])
        chunks.append(fill(rng.choice(request if index == position else DEFER), x=item))
    return combine(*chunks)


def role_batch(size=480):
    rng = Random(32079)
    memory = Random(32080)
    articles = [row[:3] for row in catalog() if row[0] in COMMON]
    for _ in range(size):
        sample = rng.sample(articles, 4)
        mode = rng.choice(BROWSE)
        worlds = []
        # The live page may be a distractor, the desired type or a fourth category.
        for active in (sample[-1][0], memory.choice(sample[:-1])[0]):
            other = [x[0] for x in sample if x[0] != active]
            saved = memory.sample(other, memory.randrange(4))
            worlds.append(
                Context(
                    mode=mode,
                    size=3,
                    filters=Constraints(subcategories=frozenset({active})),
                    topics=tuple((key, "", "") for key in saved),
                )
            )
        names = [row[1:] for row in sample[:3]]
        lead = rng.choice((*ACTIVITY, ("", ""), ("", ""), ("", "")))
        for treatment, request in (("redirect", NEW), ("recall", AGAIN)):
            for position, target in enumerate(ROLES):
                pair = combine(lead, statements(rng, names, request, position), (".", "。"))
                for message in pair:
                    row = TopicTurn(mode, message, "new", "list", treatment=treatment, target=target)
                    for ctx in worlds:
                        yield row, ctx


@dataclass(frozen=True)
class TransferTurn(TopicTurn):
    source: str = ""


CURRENT = (
    ("now show me {x}, keeping this {slot}", "接下来换成{x}，保留现在的{slot}"),
    ("carry the same {slot} over to {x}", "同样的{slot}也用到{x}上"),
    ("keep the {slot} for {x} too", "{x}也保留这个{slot}吧"),
    ("find {x} with the {slot} from this screen", "找{x}，{slot}从当前页面带过去"),
    ("use the {slot} I'm using right now for {x}", "把眼下的{slot}用在{x}上面"),
    ("switch to {x} with only the same {slot}", "换成{x}，仅沿用同样的{slot}"),
    ("even for {x}, stick to the current {slot}", "即使要换到{x}，{slot}也按这页来"),
    ("{x} using the {slot} from these results please", "{x}按这一批的{slot}来搜吧"),
    ("back to {x}, but use today's {slot} from here", "重新看{x}，不过{slot}要照搬当前的"),
    ("{x} now, same {slot}", "换{x}，{slot}不变"),
    ("try {x} instead without changing the {slot}", "{slot}别改了，换{x}来试试"),
    ("use our current {slot} next, even when revisiting {x}", "接着用现在的{slot}重新搜{x}"),
)
SAVED = (
    ("bring back the {slot} I had for {x}", "帮我恢复{x}当初的{slot}"),
    ("for {x}, go by their previous {slot} alone", "搜{x}时只用它们上回的{slot}"),
    ("return to {x} and restore their old {slot}", "回头再挑{x}，还原当时的{slot}"),
    ("let's revisit {x} with just the {slot} we used back then", "接着看{x}，只要那时的{slot}"),
    ("retry {x} with the original {slot} for those", "再找一次{x}，{slot}得用原来那次的"),
    ("{x} again using their own earlier {slot}", "{x}重新来一遍，沿用那时说好的{slot}"),
    ("go back to the {slot} from my first search for {x}", "接回上回找{x}时定的{slot}"),
    (
        "I'd like to resume the old {x} search with only its {slot}",
        "我想接着搜之前的{x}，只保留原来的{slot}",
    ),
    ("{x} please, with the {slot} saved for that category", "想看看{x}，按那个品类原有的{slot}来"),
    ("search {x} again at the {slot} from that time", "重新搜{x}，按先前的{slot}来"),
    ("use that earlier {slot} from when we were looking at {x}", "当时搜{x}用的{slot}给我调回来"),
    ("for {x}, reapply their {slot} from last time", "{x}还照上次找它们的{slot}来挑"),
)
AFTER = (
    (".", "。"),
    (", please.", "，谢谢。"),
    (". Ignore other filters.", "，其它条件不管。"),
    (". Compare #1 and #3.", "，比较一号跟三号。"),
    (" and choose the cheaper of the first two.", "，选头两件中更便宜的。"),
    (". Which scores higher, the second or the third?", "，二号跟三号哪个评价好？"),
    (". Show me item 2 in detail.", "，然后展示第二个的详情。"),
)


def source_batch(size=672):
    """Contrast reusing a constraint from the active page and the target's own history."""
    from .topics_examples import TRANSFER

    rng = Random(9928)
    articles = [row[:3] for row in catalog() if row[0] in COMMON]
    for _ in range(size):
        target, active, other = rng.sample(articles, 3)
        mode = rng.choice(BROWSE)
        ctx = Context(
            mode=mode,
            size=3,
            filters=Constraints(subcategories=frozenset({active[0]})),
            topics=((other[0], "", ""),),
        )
        saved = Context(
            mode=mode,
            size=3,
            filters=ctx.filters,
            topics=((other[0], "", ""), (target[0], "", "")),
        )
        slot = rng.choice(("carry_budget", "carry_color", "carry_stock", "carry_brand", "carry_filters"))
        label = rng.choice(TRANSFER[slot])
        suffix = rng.choice(AFTER)
        for source, phrases in (("current", CURRENT), ("saved", SAVED)):
            words = fill(rng.choice(phrases), x=target[1:], slot=label)
            for text in combine(words, suffix):
                row = TransferTurn(mode, text, "new", "list", treatment=slot, source=source)
                # Both sources must be recognized even if memory is missing.
                yield row, ctx
                yield row, saved


def relation_batches():
    return [("roles", list(role_batch())), ("sources", list(source_batch()))]
