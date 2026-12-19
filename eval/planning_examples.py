"""Additional bilingual training contrasts for state references and local action cues."""

from random import Random

from .context_examples import bilingual, combine, fill
from .followup_examples import CHOICES, DESCRIBE, END
from .policy_examples import catalog


def multi_step(rng, items):
    # Hold the group, search and preference fixed. Vary whether comparison,
    # recommendation and details were requested. No labels from the evaluation sets.
    starts = {
        "new": (
            ("I'm shopping for {p} for an event. Look under ${v}. ", "活动上用的{p}，想花不到{v}美元，"),
            ("Let's start by finding {p}. ", "麻烦先找一批{p}。"),
            ("Please bring up a selection of {p} in stock. ", "给我挑几款有库存的{p}，"),
        ),
        "edit": (
            ("Keep only {p} in stock. In that new list, ", "先把{p}缩小到能发货的那些，筛好后"),
            ("After limiting these to less than ${v}, ", "先把{v}美元以上的过滤掉，然后"),
            ("Make those black instead. When that's done, ", "颜色换黑色，筛出来之后"),
        ),
        "next": (
            ("I have seen enough here. Turn the page and ", "眼前这些看过了，往后翻一页，"),
            ("Can we go forward to a new set? There I'd like to ", "下批的结果里我想"),
            ("Skip to the next screen, then ", "到下一页以后再"),
        ),
        "current": (
            ("Having seen the collection, ", "这一组看过以后，"),
            ("Actually, ", "改下主意，这次"),
            ("One more favor before I decide. ", "定下来之前还有件事。"),
        ),
    }
    comparisons = (
        ("weigh up {x} side by side", "{x}并排比一比"),
        ("go over the differences between {x}", "先说说{x}哪里不同"),
        ("show me how {x} compare", "展示一下{x}的比较结果"),
        ("give me a comparison of {x}", "给我对照看看{x}"),
        ("take {x} and put them up against each other", "把{x}摆在一起对比一下"),
        ("line up {x} so I can see the difference", "麻烦把{x}放一起讲讲差别"),
        ("make a table comparing {x}", "把{x}排个表比一下"),
        ("compare {x}", "比较{x}"),
    )
    extra = {
        "page": (("the full set of three", "这三样"), ("all the items shown", "每个候选")),
        "outer": (("the two ends of the list", "一头一尾"), ("the outer two", "最上和最下面那俩")),
        "mentioned": (
            ("options 3 and 2", "三号和二号"),
            ("the last and second choices", "末尾那个和第二个"),
        ),
        "first_two": (("the leading two", "前面的两个"), ("the top two listings", "开头两款")),
        "last_two": (("the two down below", "下面的两件"), ("the last two pairs", "后两样")),
    }
    for _ in range(340):
        key, en, zh, *_ = rng.choice(items)
        money = str(rng.randint(63, 159))
        route = rng.choice(tuple(starts))
        scene = (
            rng.choice(("list", "photo", "pair", "focus"))
            if route != "new"
            else rng.choice(("start", "list"))
        )
        start = fill(rng.choice(starts[route]), p=(en, zh), v=(money, money))
        scope = rng.choice(tuple(extra))
        group = rng.choice(extra[scope] + END[scope])
        comparison = fill(rng.choice(comparisons), x=group)
        plain = fill(
            rng.choice((("considering {x}", "看{x}"), ("out of {x}", "{x}里"), ("among {x}", "就{x}"))),
            x=group,
        )
        goal = rng.choice(("price", "rating"))
        choose = rng.choice(
            CHOICES[goal]
            + (
                (
                    ("go with whichever one is cheaper", "少花钱的那款定下来"),
                    ("tell me who wins on price", "谁卖得低就推荐谁"),
                )
                if goal == "price"
                else (
                    ("tell me who got the best reviews", "分数最高的那个给我选出来"),
                    ("choose whoever wins for stars", "顾客给的星更多就挑它"),
                )
            )
        )
        end = rng.choice(
            DESCRIBE
            + (
                (". I'd also like the specs of the winning product", "，完了还想了解一下胜出者的详细信息"),
                (". Please open that item's listing for me", "，拿定主意以后把那款点开"),
                (". What does the description of your pick say?", "。你选中那款的商品介绍说了什么？"),
                (", and then let me read up on the winner", "，再展示它的详情页"),
            )
        )
        previous = key if route != "new" else ""
        yield from bilingual(scene, combine(start, comparison), route, "compare", scope, active=previous)
        for compare, review in ((True, "compare"), (False, "none")):
            body = combine(
                start, comparison if compare else plain, (", then " if compare else ", ", "，"), choose
            )
            yield from bilingual(scene, body, route, goal, scope, active=previous, review=review)
            yield from bilingual(
                scene,
                combine(body, end),
                route,
                goal,
                scope,
                active=previous,
                review="both" if compare else "details",
            )


def relatives(rng, items):
    """Every reference is a relative operation. Execution checks the actual page endpoints."""
    scopes = {
        "previous_neighbor": (
            ("one just before the item I opened", "点开的上面那个"),
            ("entry above it", "紧挨着它上面的那件"),
            ("item immediately preceding this one", "刚说那个前一款"),
        ),
        "next_neighbor": (
            ("entry just after the item I opened", "刚看的下一件"),
            ("one below it", "它下面紧邻的那个"),
            ("item immediately following this one", "这款排在它后头的下一款"),
        ),
        "neighbor_before": (
            ("the item right above and this one", "它上面那款跟它"),
            ("the one directly preceding it and the item I opened", "我点开那个之前一件和点开的这一件"),
            ("the previous item with this item", "前一件和这件"),
        ),
        "neighbor_after": (
            ("this one and its immediate successor", "这个和下面紧接的那个"),
            ("that item and the one right below", "我打开的跟下一款"),
            ("this product with the next one in the list", "这一件和紧跟着的一件"),
        ),
        "unfocused": (
            ("the two we haven't opened", "还没点开的那俩"),
            ("the other items besides this one", "刚看那个以外的另外两个"),
            ("the two remaining after skipping this one", "跳过打开的那件后剩下那两款"),
            ("the rest, leaving out the item you described", "除掉你介绍过的那件还剩下的两样"),
        ),
    }
    for _ in range(140):
        k, en, zh, *_ = rng.choice(items)
        prefix = rng.choice(
            (
                ("Back to the {p}. ", "回到这批{p}，"),
                ("Regarding those {p}, ", "这几款{p}里，"),
                ("For the {p}, ", "我在看这些{p}，"),
            )
        )
        for scope, names in scopes.items():
            if scope.endswith("_neighbor"):
                goal, clause = (
                    "details",
                    rng.choice(
                        (
                            ("open the {x}", "把{x}展开"),
                            ("how much is the {x}?", "{x}的价格是多少？"),
                            ("tell me about the {x}", "说下{x}的特点"),
                        )
                    ),
                )
            else:
                goal, clause = rng.choice(
                    (
                        ("compare", ("show how {x} differ", "帮我对照看看{x}")),
                        ("compare", ("please compare {x}", "{x}比一下")),
                        ("rating", ("select by higher rating between {x}", "{x}谁评价更好就推荐谁")),
                        ("price", ("select the cheaper one between {x}", "{x}谁便宜就选谁")),
                    )
                )
            words = fill(combine(prefix, clause), p=(en, zh), x=rng.choice(names))
            yield from bilingual("focus", words, "current", goal, scope, active=k)


def edits(rng, items):
    for _ in range(220):
        (key, en, zh, *_), (_, new, new_zh, *_) = rng.sample(items, 2)
        for treatment, cues in {
            "carry_budget": (
                ("Keep just the price range", "只有价位沿用原来的"),
                ("I can spend the same amount as before", "预算跟上一件东西一样，其他不管"),
            ),
            "carry_color": (
                ("Use only the same shade as before", "只沿用刚才的颜色"),
                ("Keep the color and forget my other conditions", "颜色照搬其他都清空"),
            ),
            "carry_filters": (
                ("All the previous requirements still apply", "前面提到的条件全部带过来"),
                ("Carry over my filters", "之前的筛选一项都不变"),
            ),
            "literal": (
                ("Start from scratch", "新的不用之前的条件"),
                ("Forget what I wanted earlier", "刚才的条件都不要了"),
            ),
        }.items():
            line = fill(
                rng.choice(
                    (
                        ("New search for {p}. {c}.", "换成看{p}。{c}。"),
                        ("Forget about {old}, switch to {p}. {c}.", "{old}不看啦，换{p}，{c}。"),
                        ("{c}. This time I'm looking for {p}.", "{c}，这回搜{p}。"),
                    )
                ),
                old=(en, zh),
                p=(new, new_zh),
                c=rng.choice(cues),
            )
            yield from bilingual(
                "list", line, "new", "list", active=key, treatment=treatment, previous_color="black"
            )
        for treatment, cues in {
            "add_color": (
                ("add red to the options as well", "还可以是红色的，两种都给我看"),
                ("blue could work too, show both", "蓝色也不错，两个颜色我都要看"),
                ("leave in black but include white", "黑色保留，再加白色"),
                ("can I include green in addition to the original color?", "除了之前的颜色再加上绿色吧"),
            ),
            "change_color": (
                ("change them from black to white", "不要黑色了换白的吧"),
                ("just red this time", "这次只保留红色"),
                ("I'll take blue instead", "改成蓝色的就行"),
            ),
        }.items():
            words = fill(("For the {p}, {c}", "{p}的话，{c}"), p=(en, zh), c=rng.choice(cues))
            yield from bilingual(
                "list", words, "edit", "list", active=key, treatment=treatment, previous_color="black"
            )


def references(rng, items):
    for _ in range(210):
        key, en, zh, *_ = rng.choice(items)
        group = rng.choice(("page", "pair", "first_two", "last_two", "outer", "mentioned"))
        pool = (
            rng.choice(
                (
                    ("the two from before", "前面比的那一对"),
                    ("those finalists", "刚才那两样"),
                    ("the ones in the comparison", "你做比较那两件"),
                )
            )
            if group == "pair"
            else rng.choice(END[group])
        )
        criterion = rng.choice(("price", "rating"))
        for goal in ("reuse", "switch", "price", "rating"):
            proposal = rng.choice(
                CHOICES[goal]
                + {
                    "reuse": (
                        ("decide as on the previous page", "用上页的办法来定"),
                        ("choose by the same measure again", "还按原先的指标推荐"),
                    ),
                    "switch": (
                        ("use the other test out of stars and cost", "评分价格两个标准换另一个没用的"),
                    ),
                    "price": (("go with whichever leaves the most money left", "少花一点钱就那个"),),
                    "rating": (
                        ("pick the one with the most customer stars", "买家打了几颗星就看这个，越高越好"),
                    ),
                }[goal]
            )
            words = fill(
                rng.choice(
                    (
                        ("For these {p}, {c} from {x}.", "看这组{p}，{x}中{c}。"),
                        ("I've narrowed it down to {x}. Can you {c}?", "我的候选只有{x}。能不能{c}？"),
                        ("As far as {x} go, {c}.", "关于{x}，{c}。"),
                    )
                ),
                p=(en, zh),
                c=proposal,
                x=pool,
            )
            yield from bilingual("pair", words, "current", goal, group, active=key, criterion=criterion)
        # Same acknowledgement with and without an interrupted inspection.
        release = fill(
            rng.choice(
                (
                    ("Yes, lift the budget restriction on the {p}.", "好，解除{p}的价格限制。"),
                    ("Go ahead and remove the price cap on {p}.", "行，{p}放开价格限制吧。"),
                    (
                        "Drop the limit on price. Continue with the {p} please.",
                        "去掉限价好了，继续处理刚才的{p}。",
                    ),
                    (
                        "Less than ${v} for the {p} instead, then continue.",
                        "预算改成低于{v}美元，继续找{p}吧。",
                    ),
                )
            ),
            p=(en, zh),
            v=("122", "122"),
        )
        for waiting in (True, False):
            yield from bilingual(
                "permission", release, "edit", "resume" if waiting else "list", active=key, waiting=waiting
            )


def planning_batches():
    rng = Random(78064)
    items = catalog()
    for fn in (multi_step, relatives, edits, references):
        yield "planning/" + fn.__name__, list(fn(rng, items))
