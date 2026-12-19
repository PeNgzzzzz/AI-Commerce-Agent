"""Ground category actions and targets separately from the follow-up operation."""

from dataclasses import dataclass
from random import Random

from backend.constraints import Constraints
from backend.context_policy import Context

from .context_examples import combine, fill
from .policy_examples import catalog
from .retention_examples import BROWSE, COMMON
from .role_examples import AFTER, AGAIN, AND, BREAK, DEFER, NEW, ROLES, TransferTurn


@dataclass(frozen=True)
class TimedTurn(TransferTurn):
    independent: str = ""


# Vary the mention of an earlier task independently of what the shopper
# wants done with the next category. Both requests can interrupt a task.
BEFORE = (
    ("Before getting back to my other errands, ", "回到手头的事以前，"),
    ("One thing before we resume shopping for the rest. ", "接着往下买别的之前，"),
    ("Before we pick up that other search again, ", "在继续前面的搜索之前，"),
    ("Let's take a break from this. ", "前面的我想先暂停一下，"),
    ("Another thing before I finish with the list, ", "把购物单里的其它东西买完之前，"),
    ("Hang on, first ", "等一下，咱们先"),
    ("As long as we're here, ", "既然已经看到这儿了，"),
    ("While I make up my mind about that, ", "趁我考虑刚刚那几个的功夫，"),
    ("If we're done with the last thing, ", "上回要办的事告一段落了，"),
    ("One quick detour. ", "插进来一件小事，"),
    ("I'll get back to these later. ", "先前的话题我等会再接着说，"),
    ("Ahead of my next stop, ", "开始下一项之前，"),
    ("Before anything else, ", "在处理别的事之前先"),
    ("Can we do one other thing first? ", "先搁一下原来的话题，顺便"),
    ("Before I return to my earlier choices, ", "在回去看刚才选的商品以前，"),
    ("Before carrying on, ", "接着挑之前，"),
    ("", ""),
)
BROWSE_OTHER = (
    ("let me see some {x}", "给我瞧瞧{x}"),
    ("could you browse {x} separately", "帮我另查一下{x}"),
    ("get me a listing for {x}", "列几款{x}吧"),
    ("start a separate search for {x}", "另开一个{x}的搜索"),
    ("can I take a look at {x} please", "再查点{x}给我看看吧"),
    ("move on to {x}", "接下来看看{x}"),
    ("show me your selection of {x}", "还想看看你们这里有什么{x}"),
    ("open a new list of {x}", "重新开一页看{x}"),
    ("help me look for {x} instead", "先换成帮我找找{x}吧"),
    ("focus on finding {x} for now", "现在只看{x}就行"),
    ("I want to look at {x} on their own", "我想单独搜一搜{x}"),
    ("it's time for {x}", "这回轮到{x}啦"),
)
RETURN_TO = (
    ("bring back the settings for {x}", "帮我把看{x}时那一套设置找回来"),
    ("repeat my original query for {x}", "把最初搜{x}那次再做一遍"),
    ("return to the choices I had for {x}", "恢复早先那批{x}"),
    ("find the {x} with my last conditions still in place", "按上回留着的筛选再看{x}"),
    ("put me back on my first {x} results", "切回最早那页{x}给我看看"),
    ("reopen that list of {x} we started with", "把上次那份{x}调出来"),
    ("resume my earlier search for {x}", "接着我之前找过的{x}往下挑"),
    ("restore my old filters on {x}", "用之前针对{x}的条件搜一轮"),
    (
        "{x} with those settings I specified for them please",
        "{x}按原来的那套要求查一遍",
    ),
    ("let's pick up the {x} where I stopped", "回到当初那批{x}继续看"),
    ("please recover my search for {x} from before", "帮我恢复先前搜{x}时的设定"),
    ("show me the earlier list for {x} again", "回到前一次的{x}结果"),
)
EXTRA = (
    (
        ". Compare options one and two from the new page.",
        "，把查出来的第1款和第2款比一比。",
    ),
    (". Then can I have details on the second one?", "。接下来把第二件的介绍调出来。"),
    (". I'll also need information about the first one.", "，再看看排第一的详情。"),
    (". Put the first two results next to each other.", "，还有帮我比较一下头两样。"),
    (". Of the top two, make the pick on price.", "，前两款哪个便宜选哪个。"),
    (
        ". Select the highest rated option on that page.",
        "，挑出这三件里评分最好的给我。",
    ),
    (
        ". For that search, show me what the last result is like.",
        "。结果中最后一个请给我详细看看。",
    ),
    (
        ". I'd like a comparison of the second and third results.",
        "。再给我对比一下第二件和第三件。",
    ),
    (
        ". Choose the cheaper of the first pair and open its details.",
        "，在前两件中帮我选出便宜的那件并打开详情。",
    ),
    (".", "。"),
    (" please.", "吧。"),
)


def articles():
    return [row[:3] for row in catalog() if row[0] in COMMON]


def timing(size=624):
    rng = Random(4701)
    candidates = articles()
    for _ in range(size):
        target, active, previous = rng.sample(candidates, 3)
        mode = rng.choice(BROWSE)
        lead, suffix = rng.choice(BEFORE), rng.choice(EXTRA + AFTER[:2])
        for label, phrase in (
            ("yes", rng.choice(BROWSE_OTHER + NEW)),
            ("no", rng.choice(RETURN_TO + AGAIN)),
        ):
            for message in combine(lead, fill(phrase, x=target[1:]), suffix):
                row = TimedTurn(
                    mode,
                    message,
                    "new",
                    "list",
                    treatment="redirect" if label == "yes" else "recall",
                    independent=label,
                )
                for topics in ((), ((previous[0], "", ""),), ((target[0], "", ""),)):
                    yield (
                        row,
                        Context(
                            mode=mode,
                            size=3,
                            filters=Constraints(subcategories=frozenset({active[0]})),
                            topics=topics,
                        ),
                    )


LATER = (
    ("I'll come back to {x}", "等一会再接着挑{x}"),
    ("hold off on {x} for a minute", "{x}放在后面再安排"),
    ("before I get around to {x}", "看{x}之前还有件事"),
    ("deal with {x} after that", "{x}排到后头再弄"),
    ("I can go back to {x} later", "回头再继续看{x}"),
    ("I'd rather save {x} for next time", "{x}想留着下次再看"),
    ("let the {x} wait", "先把{x}的事缓缓"),
    ("come back to {x} afterwards", "{x}过后再说"),
    ("leave {x} to the end", "{x}最后处理"),
    ("I'll leave {x} for tomorrow", "{x}明天再来一轮"),
)


def with_followup(rng, names, position, action):
    clauses = []
    group = position != 1 and rng.random() < 0.55
    for i, item in enumerate(names):
        if group and ((position == 0 and i == 2) or (position == 2 and i == 1)):
            continue
        if clauses:
            clauses.append(rng.choice(BREAK))
        if group and i != position:
            item = combine(item, rng.choice(AND), names[i + 1])
        predicate = rng.choice(action if i == position else LATER + DEFER)
        clauses.append(fill(predicate, x=item))
    return combine(*clauses)


def linked(size=672):
    """Cross every noun position and action with unrelated operations and prior views."""
    rng = Random(278172)
    memory = Random(278173)
    candidates = articles()
    for _ in range(size):
        sample = rng.sample(candidates, 4)
        keys = [item[0] for item in sample]
        names = [item[1:] for item in sample[:3]]
        mode = rng.choice(BROWSE)
        lead = rng.choice((("", ""), ("", ""), rng.choice(BEFORE)))
        suffix = rng.choice(EXTRA + AFTER[3:])
        unrelated = Context(
            mode=mode,
            size=3,
            filters=Constraints(subcategories=frozenset({keys[-1]})),
            topics=tuple((key, "", "") for key in memory.sample(keys[:3], memory.randrange(4))),
        )
        for action, predicates in (
            ("redirect", BROWSE_OTHER + NEW),
            ("recall", RETURN_TO + AGAIN),
        ):
            for position, target in enumerate(ROLES):
                active, saved = memory.sample([key for key in keys[:3] if key != keys[position]], 2)
                remembered = [saved] if action == "redirect" else [keys[position]]
                if memory.randrange(2):
                    remembered.append(keys[-1])
                    memory.shuffle(remembered)
                related = Context(
                    mode=mode,
                    size=3,
                    filters=Constraints(subcategories=frozenset({active})),
                    topics=tuple((key, "", "") for key in remembered),
                )
                pair = combine(lead, with_followup(rng, names, position, predicates), suffix)
                for message in pair:
                    row = TimedTurn(mode, message, "new", "list", treatment=action, target=target)
                    yield row, unrelated
                    yield row, related


# Identical side trips with or without a request to reinstate the old settings.
# The postponed return can occur on either side of the immediate lookup.
BREAKS = (
    ("I still have a shopping list to finish, but first {x}", "购物清单我还没看完，先{x}"),
    ("before going on with our last search, {x}", "接着查前面的东西之前，{x}"),
    ("I'll come back to this list, for the moment {x}", "这份单子待会再继续，眼下{x}"),
    ("{x} before we go back to the previous section", "先{x}，然后再回去挑之前那些"),
    ("before we finish with those results, {x}", "继续看这份列表前能不能先{x}"),
    ("we'll resume where we left off in a minute. Meanwhile, {x}", "前面没选完的稍等接着挑，现在{x}"),
    ("{x} and leave the rest of this list until later", "{x}，之前的清单等下接着看"),
    ("can we put our last search on hold and {x}", "之前的搜索暂停一下，{x}"),
)
SIDE = (
    ("find a few {x} for me", "帮忙再找几种{x}"),
    ("look up {x} for a minute", "帮我查查{x}"),
    ("do a quick search for {x}", "顺手搜一搜{x}"),
    ("show me a selection of {x}", "让我看几件{x}"),
    ("take a look at {x}", "也看一下{x}吧"),
)
PRIOR = (
    ("{x} with the same filters as the last time we looked at them", "按当时的要求{x}"),
    ("{x} using the settings I had saved for them", "恢复那一类原有的设置再{x}"),
    ("{x} with their previous limits intact", "{x}，用原先查这一类的条件"),
    ("{x} just as I had them set up earlier", "把这类的筛选还原后{x}"),
)


def side_trips(size=288):
    rng = Random(111271)
    products = articles()
    for i in range(size):
        target, active, *past = rng.sample(products, 6)
        mode = rng.choice(BROWSE)
        lead = rng.choice(BREAKS)
        lookup = fill(rng.choice(SIDE), x=target[1:])
        resume = fill(rng.choice(PRIOR), x=lookup)
        for label, task in (("yes", lookup), ("no", resume)):
            for msg in fill(lead, x=task):
                row = TimedTurn(
                    mode,
                    msg,
                    "new",
                    "list",
                    treatment="redirect" if label == "yes" else "recall",
                    independent=label,
                )
                for topics in (past[: i % 5], [*past[: i % 4], target]):
                    yield (
                        row,
                        Context(
                            mode=mode,
                            size=3,
                            filters=Constraints(subcategories=frozenset({active[0]})),
                            topics=tuple((p[0], "", "") for p in topics),
                        ),
                    )


def intent_batches():
    from .filter_examples import filter_batches
    from .source_alternatives import matched, revision_examples

    for name, batch in filter_batches():
        yield (
            name,
            [(row if row.target else TimedTurn(**vars(row), independent="no"), ctx) for row, ctx in batch],
        )
    yield "timing", list(timing())
    yield "linked", list(linked())

    for name, extra in (("revisions", revision_examples), ("paired", matched)):
        yield name, [(TimedTurn(**vars(row), independent="no"), ctx) for row, ctx in extra()]

    from .anchor_examples import numbered_searches, paired_directions

    yield "errands", list(numbered_searches())
    yield "directions", list(paired_directions())

    from .selective_examples import field_owners, implicit_fields, selective_transfers

    yield "selective", list(selective_transfers())

    from .scheduled_examples import postponed_searches, scheduled_tasks

    yield "scheduled", list(scheduled_tasks())

    from .history_examples import (
        matched_distances,
        ordered_references,
        relative_actions,
        search_distances,
    )

    yield "distances", list(search_distances())
    yield "positions", list(matched_distances())
    yield "limits", list(implicit_fields())
    yield "relative", list(relative_actions())
    yield "postponements", list(postponed_searches())
    yield "owners", list(field_owners())
    yield "ordered", list(ordered_references())
    yield "detours", list(side_trips())
