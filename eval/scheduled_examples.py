"""Counterfactual three-category tasks with and without a follow-up on the new page."""

from dataclasses import dataclass
from random import Random

from backend.constraints import Constraints
from backend.context_policy import Context

from .anchor_examples import OPEN, SEPARATE
from .context_examples import combine, fill, instruction
from .intent_examples import TimedTurn, articles
from .retention_examples import BROWSE
from .role_examples import ROLES


@dataclass(frozen=True)
class ProgramTurn(TimedTurn):
    @property
    def operation(self):
        return self.goal

    @property
    def compare_next(self):
        return self.comparison if self.goal in {"rating", "price"} else ""

    @property
    def open_next(self):
        return self.description if self.goal in {"rating", "price"} else ""


# Move the two deferred tasks around the same immediate instruction.
# The placeholder keeps both the action and its object together.
SCHEDULE = (
    (
        ("{now}. I can finish looking at {y} and {z} afterwards", "{now}，{y}和{z}我晚些再挑完"),
        ("{now} before I decide about {y} or {z}", "{now}，看完再处理{y}和{z}的事"),
        ("{now}. I can get back to {y} later. The {z} can wait too", "{now}。{y}过会儿再说，{z}也不急"),
    ),
    (
        (
            "before I get back to {y}, {now}. We can deal with {z} later",
            "接着挑{y}之前，{now}。至于{z}，之后再看",
        ),
        (
            "I'm taking a break from {y}. For the time being {now}. Save {z} for afterwards",
            "{y}我想缓缓。眼下{now}。{z}留到后面",
        ),
        ("put {y} aside for me and {now} before returning to {z}", "帮我搁下{y}，{now}，之后再接着看{z}"),
    ),
    (
        ("I'll finish shopping for {y} and {z} later. For now {now}", "{y}和{z}还得再想想，现在{now}"),
        ("before revisiting {y} or {z}, {now}", "先不继续挑{y}和{z}，{now}"),
        ("let's leave {y} alone and put {z} off too. First {now}", "{y}先放下，{z}也等等。先{now}"),
    ),
)
ON_PAGE = (
    (". On that new page ", "。在这次查到的结果里，"),
    (". When those come up ", "。出来之后"),
    (". As part of this search please ", "。查完这一批，麻烦再"),
    (". With the results I'm asking for right now, ", "。针对这回要查的选项，"),
    (" and then ", "，接下来"),
    (". While we're there ", "。顺便把这一页翻出来后，"),
)
CARDS = (
    ("the first match", "第一件"),
    ("item two", "第二款"),
    ("the third option", "第3个"),
    ("the last listing", "最后一样"),
)
GROUPS = (
    ("numbers one and two", "一号和二号"),
    ("the second and third matches", "第二款与第三款"),
    ("the first two products", "头两件"),
    ("#1 and #3", "第1个和第3个"),
    ("options 2 and 1", "第二件和第一件"),
)
WINNER = (
    (". Include details for your pick", "。还请看看选中那款的详情"),
    (" and open the winner's card", "，再把胜出那件打开"),
    (", then tell me about the chosen product", "，选完了再给我讲一下那件"),
)


def scheduled_tasks(size=180):
    rng = Random(54470)
    products = articles()
    for i in range(size):
        active, target, other, *older = rng.sample(products, 6)
        mode, pos = rng.choice(BROWSE), i % 3
        saved = [p[0] for p in older[: rng.randrange(4)]]
        if i % 4:
            saved.insert(rng.randrange(len(saved) + 1), target[0])
        context = Context(
            mode=mode,
            size=3,
            filters=Constraints(subcategories=frozenset({active[0]})),
            topics=tuple((key, "", "") for key in saved),
        )
        y, z = rng.sample([active[1:], other[1:]], 2)
        order, where = rng.choice(SCHEDULE[pos]), rng.choice(ON_PAGE)
        group = rng.choice(GROUPS)
        steps = [
            ("list", "none", ("", "")),
            ("compare", "none", combine(where, instruction(rng, "compare", group))),
            ("details", "none", combine(where, instruction(rng, "details", rng.choice(CARDS)))),
            ("unsure", "none", combine(where, instruction(rng, "unsure", group))),
        ]
        for goal in ("price", "rating"):
            review = rng.choice(("none", "none", "none", "details", "compare", "both"))
            contrast = review in {"compare", "both"}
            clause = instruction(rng, goal, ("that pair", "这两件") if contrast else group)
            # Avoid a fourth catalog noun from a figurative reference in the
            # shared choice templates. The schedule supplies all three types.
            clause = (
                clause[0]
                .replace("tops the ratings", "leads the ratings")
                .replace("my wallet", "my finances"),
                clause[1],
            )
            if contrast:
                clause = combine(instruction(rng, "compare", group), (", and ", "，然后"), clause)
            if review in {"details", "both"}:
                clause = combine(clause, rng.choice(WINNER))
            steps.append((goal, review, combine(where, clause)))
        for treatment, alternatives in (("recall", OPEN), ("redirect", SEPARATE)):
            immediate = fill(rng.choice(alternatives), x=target[1:])
            request = fill(order, now=immediate, y=y, z=z)
            for goal, review, step in steps:
                for message in combine(request, step):
                    yield (
                        ProgramTurn(
                            mode,
                            message,
                            "new",
                            goal,
                            treatment=treatment,
                            review=review,
                            target=ROLES[pos],
                        ),
                        context,
                    )


# Every clause can contain a search verb. Move the timing of the task
# independently of the noun order and of whether each search is fresh.
REOPEN = (
    ("bring back the filters on {x}", "把{x}那次的条件调回来"),
    ("revisit the earlier {x} page as it was", "按原来的筛选继续找{x}"),
    ("resume the saved search for {x}", "继续上次查{x}的搜索"),
    ("use the same settings as before for {x}", "用原有要求重查{x}"),
    ("open {x} with my last edits", "按最后改好的要求再看{x}"),
    ("run the stored query for {x} again", "按当时的设置恢复{x}"),
)
START = (
    ("open a new search for {x}", "重新单独查{x}"),
    ("look for {x} from scratch", "{x}从零开始看"),
    ("get a fresh list of {x}", "新列一页{x}供我挑"),
    ("start another search for {x} with no presets", "全新查一下{x}，先不加条件"),
    ("make a separate list of {x}", "另开一份{x}的选单"),
    ("begin a new lookup for {x}", "新起一个{x}的搜索"),
)
TODAY = (
    ("right now please {op}", "当下就请你{op}"),
    ("for the moment I'd like you to {op}", "目前我要你{op}"),
    ("could we {op} first?", "先帮我{op}好吗？"),
    ("my immediate request is to {op}", "现在要做的是{op}"),
    ("let's {op} while I'm here", "趁现在有空，麻烦{op}"),
)
LATER = (
    ("when we're done I'd like to {op}", "等忙完了我还想{op}"),
    ("I can {op} some other day", "我改天再{op}"),
    ("later on we can {op}", "晚点再{op}"),
    ("there'll be time to {op} afterwards", "待会儿有空再去{op}"),
    ("it can wait until tomorrow to {op}", "可以等到明天再{op}"),
)
# A subordinate temporal clause can precede or follow the main task.
BEFORE = (
    ("{a} before we {b} or {c}", "先{a}，过后再{b}或者{c}"),
    ("before we {a}, {b}. We'll have time to {c} later", "在{a}以前请{b}。以后有空再{c}"),
    ("before we {a} or {b}, please {c}", "{a}和{b}这两件事开始以前，请{c}"),
)


def postponed_searches(size=384):
    """Keep all names in place across three targets, two actions and two histories."""
    rng = Random(17429)
    products = articles()
    for i in range(size):
        names = rng.sample(products, 5)
        mode = rng.choice(BROWSE)
        active, saved = rng.sample(names[:3], 2)
        contexts = (
            Context(
                mode=mode,
                size=3,
                filters=Constraints(subcategories=frozenset({active[0]})),
                topics=((saved[0], "", ""),),
            ),
            Context(
                mode=mode,
                size=3,
                filters=Constraints(subcategories=frozenset({names[-1][0]})),
                topics=tuple((p[0], "", "") for p in rng.sample(names[:4], 4)),
            ),
        )
        verbs = [tuple(fill(rng.choice(v), x=p[1:]) for v in (REOPEN, START)) for p in names[:3]]
        later = [rng.choice(v) for v in verbs]
        now, after = rng.choice(TODAY), rng.sample(LATER, 3)
        goal = rng.choice(("list", "list", "list", "details", "price", "rating", "compare"))
        tail = ("", "")
        if goal != "list":
            cards = rng.choice(CARDS if goal == "details" else GROUPS)
            op = instruction(rng, goal, cards)
            op = (op[0].replace("tops the ratings", "leads on ratings").replace("my wallet", "me"), op[1])
            tail = combine((". On the page you open now, ", "。先在马上打开的这页里，"), op)
        for j, label in enumerate(ROLES):
            for action, immediate in zip(("recall", "redirect"), verbs[j], strict=True):
                clauses = list(later)
                clauses[j] = immediate
                if i % 2:
                    request = fill(BEFORE[j], a=clauses[0], b=clauses[1], c=clauses[2])
                else:
                    a, b, c = [fill(now if j == k else after[k], op=part) for k, part in enumerate(clauses)]
                    request = combine(a, (". ", "。"), b, (". ", "。"), c)
                for msg in combine(request, tail):
                    row = ProgramTurn(
                        mode,
                        msg.replace("?.", "?").replace("？。", "？"),
                        "new",
                        goal,
                        treatment=action,
                        target=label,
                    )
                    for ctx in contexts:
                        yield row, ctx
