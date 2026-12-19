"""Teach the policy to revise a suspended plan, change tasks or keep the original intent."""

from random import Random

from .context_examples import bilingual, combine, fill
from .followup_examples import CHOICES, END
from .policy_examples import catalog


def repairs(rng, items):
    # No actions or item IDs are copied into the text. The same reply must result in
    # a different goal when an inspection is waiting. Include replacements as hard negatives.
    amounts = (
        ("My mistake. Less than {n} dollars, please.", "刚刚报错了，是少于{n}美金。"),
        ("Let me be clearer, the most I can spend is ${n}.", "具体点说我能出的最高价是{n}美元。"),
        ("Can I correct that to USD {n} at most?", "更正一下，至多{n}美元行吗？"),
        ("Sorry, the ceiling was meant to be below ${n}.", "说错了，预算该是不到{n}美元。"),
        ("What if I stretch that up to ${n}?", "可以再加到{n}美元。"),
        ("Definitely US dollars. I want it under ${n}.", "单位选美元吧，{n}以下不含{n}。"),
        ("Please try again at a maximum of ${n}.", "按不超过{n}美金重新找。"),
        ("Redo it below ${n} and leave the other preferences.", "重来，低于{n}美元，其他都不改。"),
    )
    suffixes = (
        ("", ""),
        (" Go ahead as before.", " 按原计划办。"),
        (" Please finish the rest of the job.", " 剩下的也照原话做完吧。"),
        (" Then carry on where we stopped.", " 然后接着往下办。"),
        (" I still need the answer to my previous question.", " 之前问的我还等你回答呢。"),
        (" Same request as earlier.", " 原先拜托的那些照旧。"),
    )
    for i in range(500):
        _, en, zh, *_ = rng.choice(items)
        state = ("budget", "permission", "product")[i % 3]
        if state == "product":
            correction = rng.choice(
                (
                    ("The item I was talking about was {p}.", "我要买的东西其实是{p}。"),
                    ("Oh, {p}. I forgot to say.", "哎漏了个词，想找{p}。"),
                    ("In case it helps, I’m shopping for {p}.", "补充一下，商品类别是{p}。"),
                    ("I should have mentioned I meant {p}.", "忘提了，搜的是{p}。"),
                )
            )
        else:
            correction = rng.choice(amounts)
        n = str(rng.randrange(49, 180))
        part = fill(correction, p=(en, zh), n=(n, n))
        words = combine(part, rng.choice(suffixes))
        for waiting in (False, True):
            yield from bilingual(state, words, "edit", "resume" if waiting else "list", waiting=waiting)
        if i % 2:
            ending = rng.choice(
                (
                    (" Continue comparing and picking as I asked.", " 接着比，再按之前的要求给我选一个。"),
                    (" Stick with that original selection method.", " 还照先前商量的选法来。"),
                    (" Don’t forget to compare the ones I named.", " 别忘了把之前点名的拿来对照。"),
                    (" Then complete the recommendation from before.", " 然后继续完成上面的推荐。"),
                    (" I still need those item details.", " 那份商品介绍还要，帮忙接着弄。"),
                )
            )
            yield from bilingual(state, combine(part, ending), "edit", "resume", waiting=True)
        if i % 3 == 0:
            replacement = rng.choice(
                (
                    (" Instead I only want to see the list.", " 但先只给我看列表。"),
                    (" Forget the rest, just show the results.", " 后面那些算了，就看搜索结果。"),
                )
            )
            yield from bilingual(state, combine(part, replacement), "edit", "list", waiting=True)
        elif i % 3 == 1:
            # The shopper supplies a replacement scope and criterion.
            key2 = rng.choice(("price", "rating"))
            scope = rng.choice(tuple(END))
            choice = fill(
                (" Change of plan. Of {x}, {c}.", " 改主意了，这次在{x}里{c}。"),
                x=rng.choice(END[scope]),
                c=rng.choice(CHOICES[key2]),
            )
            yield from bilingual(state, combine(part, choice), "edit", key2, scope, waiting=True)
        else:
            topic = fill(
                rng.choice(
                    (
                        ("Never mind that. Start fresh with {p}.", "上一件事先放着，另起一个搜索找{p}。"),
                        (
                            "Please cancel what we were doing and search for {p}.",
                            "刚才那事不用了，改找{p}。",
                        ),
                    )
                ),
                p=(en, zh),
            )
            yield from bilingual(state, topic, "new", "list", waiting=True)


def suspended(rng, items):
    # An invalid amount affects executability, not what the shopper ultimately wants.
    for _ in range(255):
        _, en, zh, *_ = rng.choice(items)
        n = str(rng.randrange(57, 152))
        money = fill(
            rng.choice(
                (
                    ("under £{n}", "低于{n}英镑"),
                    ("at most €{n}", "至多{n}欧元"),
                    ("roughly ${n}", "大概{n}美金"),
                    ("below ${n}", "价格不到{n}美元"),
                    ("under {n} Canadian dollars", "低于{n}加元"),
                    ("for about USD {n}", "大概{n}美元左右"),
                )
            ),
            n=(n, n),
        )
        start = fill(
            rng.choice(
                (
                    ("I’m looking for {p} {v}. ", "想找{v}的{p}，"),
                    ("For {v} show me some {p}, then ", "麻烦查查{v}的{p}，再"),
                    ("Can you get {p} {v}? Also ", "看看{p}，{v}，然后"),
                )
            ),
            p=(en, zh),
            v=money,
        )
        scope = rng.choice(tuple(END))
        group = rng.choice(END[scope])
        compare = fill(("compare {x}", "对比{x}"), x=group)
        goal = rng.choice(("price", "rating"))
        pick = rng.choice(CHOICES[goal])
        for label, pool, words, review in (
            ("list", "", ("please show the results", "帮我看看有哪些"), "none"),
            (
                "details",
                "mentioned",
                rng.choice(
                    (
                        ("get details on number 1", "把第一件的详情调出来"),
                        ("open the second result", "点开第二个的详细说明"),
                        ("tell me more about result 3", "把第三款给介绍一下"),
                    )
                ),
                "none",
            ),
            ("compare", scope, compare, "none"),
            (goal, scope, combine(compare, (" and ", "再"), pick), "compare"),
        ):
            yield from bilingual("start", combine(start, words), "new", label, pool, review=review)


def followups(rng, items):
    # Distinguish paging from moving focus, and the decision from the product last opened.
    requests = (
        (
            "details",
            "winner",
            ("show me the one you chose before we got sidetracked", "把岔开话题前你选到的那款点开"),
        ),
        ("details", "other", ("bring up the candidate you decided against", "看看二选一里你淘汰的那件")),
        (
            "details",
            "other",
            ("what about the alternative that lost the vote?", "没被推荐的那个也请详细说说"),
        ),
        (
            "details",
            "focus",
            ("what else do we know about the open listing?", "现在打开这个还有别的信息吗"),
        ),
        (
            "details",
            "next_neighbor",
            ("tell me more about the item immediately below this one", "紧接着这个后面的那款请介绍一下"),
        ),
        (
            "details",
            "previous_neighbor",
            ("let me inspect the one right above this one", "往前一格的那款帮我展开"),
        ),
        (
            "compare",
            "with_focus",
            ("put that item up against the final entry", "刚看的放前面，同排最后一位的商品作比较"),
        ),
        (
            "compare",
            "before_focus",
            ("compare the top match with the one that’s open", "第一款跟刚才打开的放一起比一比"),
        ),
        (
            "compare",
            "unfocused",
            ("leave this one out and compare its neighbors", "这个先不要，比较两边那两件"),
        ),
        (
            "compare",
            "unfocused",
            (
                "compare the products one position above and one below this",
                "比较上一款和下一款，当前这件不算",
            ),
        ),
        (
            "details",
            "former",
            ("please show the information on the former of that pair", "把对照那两样的前者介绍给我"),
        ),
        (
            "details",
            "latter",
            ("bring up what was named last in the previous comparison", "对比中后提的那个给我看下资料"),
        ),
        ("details", "mentioned", ("tell me about the features of number two", "跟我说说二号的特点")),
    )
    for i in range(720):
        key, en, zh, *_ = rng.choice(items)
        label, scope, request = rng.choice(requests)
        state = (
            "pair" if scope in {"winner", "other", "former", "latter"} else rng.choice(("pair", "focus"))
        )
        criterion = rng.choice(("price", "rating")) if state == "pair" else ""
        start = fill(
            rng.choice(
                (
                    ("Regarding these {p}, ", "说到这里这批{p}，"),
                    ("I have a question on the {p}. ", "{p}我想再问问，"),
                    ("Before moving on, ", "往下看之前，"),
                    ("While we are here, ", "来都来了，"),
                )
            ),
            p=(en, zh),
        )
        yield from bilingual(
            state, combine(start, request), "current", label, scope, active=key, criterion=criterion
        )
        if i % 4 == 0:
            # Cue words like "the next" can accompany both a page change and an inspection.
            yield from bilingual(
                state,
                combine(
                    start, ("go to the following page and open the first one", "翻一页再看看第一款的详情")
                ),
                "next",
                "details",
                "first",
                active=key,
                criterion=criterion,
            )
        if i % 2 == 0:
            amount = str(rng.randrange(56, 163))
            words = fill(
                rng.choice(
                    (
                        (
                            "Keep this style but only return {p} below ${n}.",
                            "还是这个风格，找低于{n}美元的{p}。",
                        ),
                        (
                            "Other matches to my picture for up to ${n}, please.",
                            "按我上传那张图多找些类似款，上限{n}美元。",
                        ),
                        ("Find something similar for ${n} or less.", "类似款还有吗，别超过{n}美金。"),
                        (
                            "Similar results would be great, as long as they're under ${n}.",
                            "再搜相似的吧，{n}美金以下不含。",
                        ),
                    )
                ),
                p=(en, zh),
                n=(amount, amount),
            )
            yield from bilingual("photo", words, "edit", "list", photo=True)


def references(rng, items):
    # A material question is an interruption. Pairs of explicit criteria are distinct
    # from a request to preserve or reverse the earlier one.
    for _ in range(260):
        key, en, zh, *_ = rng.choice(items)
        priority = rng.choice(("price", "rating"))
        scope = rng.choice(("page", "first_two", "outer", "last_two", "mentioned"))
        group = rng.choice(END[scope])
        candidates = (
            (
                "reuse",
                ("use the same standard as before the question about material", "还按我问面料前的标准挑"),
            ),
            (
                "switch",
                (
                    "between price and stars use the criterion we haven't used",
                    "价格和评分里选上次没用的指标来决定",
                ),
            ),
            (
                "price",
                (
                    "I'd like you to pick the one with the smallest bill",
                    "用不着管别的，付钱少的你就推荐给我",
                ),
            ),
            (
                "rating",
                (
                    "let the highest number of buyer stars determine the winner",
                    "买家给的星级谁最高就推荐谁",
                ),
            ),
        )
        for goal, words in rng.sample(candidates, 2):
            message = fill(
                rng.choice(
                    (
                        ("For the {p}, focus on {x} now and {c}.", "{p}这回只考虑{x}，{c}。"),
                        ("With {x} from these {p}, {c}.", "刚才那批{p}的{x}拿出来，{c}。"),
                        ("Now restrict it to {x}. Please {c}.", "这次限定{x}，麻烦{c}。"),
                    )
                ),
                p=(en, zh),
                x=group,
                c=words,
            )
            yield from bilingual("pair", message, "current", goal, scope, criterion=priority, active=key)
        proposal = fill(
            rng.choice(
                (
                    ("When choosing my {p}, {c}.", "我选{p}的时候最在意这个，{c}。"),
                    ("It comes down to this for me. Just {c}.", "我最在意的就这条，{c}。"),
                )
            ),
            p=(en, zh),
            c=rng.choice(CHOICES[priority]),
        )
        yield from bilingual("priority", proposal, "current", priority, "previous", active=key)


def handoff_batches():
    rng = Random(74003)
    items = catalog()
    for generate in (repairs, suspended, followups, references):
        unique = list(dict.fromkeys(generate(rng, items)))
        yield "handoff/" + generate.__name__, unique
