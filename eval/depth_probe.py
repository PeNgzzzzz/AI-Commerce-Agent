"""Counterfactual checks on early budgets and preferences after 10 or 64 real requests."""

import argparse
import json
import tempfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from backend.embeddings import load_catalog
from eval import chat_sessions as chat
from eval.dataset import load_queries
from eval.eval_agent import eligible
from eval.generalization import sha
from eval.generalization_report import fraction, table
from eval.journeys import (
    ARCHIVE,
    EARLIER,
    TASKS,
    check_pairs,
    named_transfers,
    service,
    time_away,
)

CASES = TASKS.with_name("depth_tasks.jsonl")
REPORT = ARCHIVE.with_name("depth")
SERVICES = ("references", "itineraries")
LENGTHS = (10, 64)
REOPEN = (
    ("Look up {0} again with the filters I gave before.", "按上回说过的条件重新找一下{0}。"),
    ("Bring back the earlier {0} search unchanged.", "请恢复之前的{0}列表，筛选条件保持原样。"),
    ("Return to {0} as we had them last time.", "我们再看{0}吧，上次的要求不变。"),
)
# The same interruptions in both variants test distance without changing the evidence.
ACTIONS = (
    (
        "Compare the first and second results here.",
        "比较一下现在的第一款和第二款。",
        {"tools": "compare_products", "select": [1, 2]},
    ),
    (
        "Open the third item so I can see more.",
        "帮我展开第三款的详细资料。",
        {"tools": "get_product_details", "select": [3]},
    ),
    (
        "Choose the cheaper of #3 and #1.",
        "请在第三款和第一款里挑便宜的。",
        {"tools": "choose_product", "priority": "price", "among": [3, 1]},
    ),
    (
        "Contrast the last item with the second.",
        "帮我对比一下末尾这款和第二款。",
        {"tools": "compare_products", "select": [3, 2]},
    ),
    (
        "Give me the details of the first result.",
        "第一款的具体介绍给我看看。",
        {"tools": "get_product_details", "select": [1]},
    ),
    (
        "Pick the higher rated one out of #1 and #2.",
        "帮我从第一款和第二款里挑评分高的。",
        {"tools": "choose_product", "priority": "rating", "among": [1, 2]},
    ),
    ("Can I see the following page of results?", "再看后一页还有什么吧。", {"tools": "show_more"}),
)


def interval(turns, language):
    """Rotate through four other topics three times, ending on the same topic as the short case."""
    labels = {key: (en, zh) for key, en, zh, *_ in chat.study.catalog()}
    for cycle, order in enumerate(((3, 5, 4, 6), (4, 3, 5, 6), (5, 4, 3, 6))):
        for position, index in enumerate(order):
            start = turns[index]
            (name,) = start["filters"]["subcategories"]
            zh = int(language == "zh" or (language == "mixed" and (cycle + position) % 2 != 0))
            yield dict(start, say=REOPEN[cycle][zh].format(labels[name][zh]))
            offset = cycle + position
            actions = [(offset + i) % 6 for i in range(3)]
            if position in (0, 2):
                actions.insert(1, 6)
            for i in actions:
                *text, fields = ACTIONS[i]
                yield dict(fields, say=text[zh], protect=start["protect"])


def comparable(turns, *, budget):
    """Allow only the affected answer labels to differ when a single instruction changes."""
    out = []
    for i, t in enumerate(turns):
        fields = t.copy()
        if i == (1 if budget else 2):
            fields.pop("say")
        if budget and i in (1, 2, 7, 8, 9):
            for key in ("filters", "protect"):
                if key in fields:
                    fields[key] = dict(fields[key], max_price=None)
        if not budget and i in (2, 9):
            fields.pop("priority")
        out.append(fields)
    return out


def expand(pair, length):
    a, b = pair
    left, right = (c["turns"] for c in pair)
    varied = a["field"]
    budget = varied == "budget"
    edits = [i for i, (x, y) in enumerate(zip(left, right, strict=True)) if x["say"] != y["say"]]
    if (
        len(left) != 10
        or edits != [1 if budget else 2]
        or a["field"] != b["field"]
        or a["language"] != b["language"]
        or comparable(left, budget=budget) != comparable(right, budget=budget)
        or (left[1]["filters"]["max_price"] != right[1]["filters"]["max_price"]) != budget
        or (left[2]["priority"] != right[2]["priority"]) == budget
    ):
        raise ValueError("Each pair must differ in one early instruction")
    for case in pair:
        ts = case["turns"]
        members = [ts[i]["filters"]["subcategories"][0] for i in (0, 3, 4, 5, 6)]
        if (
            len(set(members)) != 5
            or not ts[1]["filters"].get("in_stock")
            or ts[1]["filters"]["max_price"] >= ts[0]["filters"]["max_price"]
            or ts[1]["filters"]["subcategories"] != [members[0]]
            or ts[7].get("budget_from") != members[0]
            or ts[7]["filters"]["subcategories"] != [members[1]]
            or ts[8]["filters"] != ts[1]["filters"]
            or ts[9]["priority"] != ts[2]["priority"]
        ):
            raise ValueError("Inconsistent donor, revised filters or earlier choice")
        gap = list(interval(ts, case["language"])) if length == 64 else []
        full = ts[:7] + gap + ts[7:]
        if len(full) != length or list(time_away(full))[-1] != (length - 2, length - 5):
            raise ValueError("Incorrect elapsed history before restoring the donor")
        if [i for i, _ in named_transfers(full)] != [length - 3]:
            raise ValueError("Expected one use of a saved budget")
        yield dict(case, id=case["id"] + "-" + str(length), turns=full)


def build(path):
    inputs = load_queries(CASES)
    if Counter((c["field"], c["language"]) for c in inputs) != {
        (field, lang): 4 for field in ("budget", "priority") for lang in chat.LANGUAGES
    }:
        raise ValueError("Expected two matched pairs per change and language")
    products = load_catalog()
    cases = [
        c for length in LENGTHS for i in range(0, len(inputs), 2) for c in expand(inputs[i : i + 2], length)
    ]
    if len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Repeated session")
    for c in cases:
        turns = [chat.inventory_step(t) for t in c["turns"]]
        chat.check_script({"setup": turns[:-1], "probe": turns[-1]}, products)
        for t in turns:
            if "filters" in t:
                filters = t["filters"]
            if t["tools"] == "show_more" and sum(eligible(p, filters) for p in products) < 6:
                raise ValueError("Not enough products for another page")
    prior = [c for file in (*EARLIER, TASKS) for c in load_queries(file)]
    check_pairs(inputs[::2], prior, products)
    path.write_text("".join(json.dumps(c, ensure_ascii=False, separators=(",", ":")) + "\n" for c in cases))
    return {
        "versions": {k: chat.protocol("itineraries")["versions"][k] for k in SERVICES},
        "memory_turn_limit": 1,
        "protocol_sha256": sha(ARCHIVE / "protocol.json"),
        "generator_sha256": sha(Path(__file__)),
        "inputs_sha256": sha(CASES),
        "task_sha256": sha(path),
        "sessions": len(cases),
        "pairs": len(inputs) // 2,
        "requests": sum(len(c["turns"]) for c in cases),
    }


def ending(episode):
    return all(row["passed"] for row in episode.rows[-3:])


def variations(runs):
    rows = []
    for name, run in runs.items():
        short, long = ([e for e in run if len(e.rows) == length] for length in LENGTHS)
        both = Counter((ending(a), ending(b)) for a, b in zip(short, long, strict=True))
        if [e.case["id"].removesuffix("-10") for e in short] != [
            e.case["id"].removesuffix("-64") for e in long
        ]:
            raise ValueError("Mismatched short and long cases")
        rows.append([name, both[True, True], both[True, False], both[False, True], both[False, False]])
    return table(["Service", "Both lengths", "Only 10", "Only 64", "Neither"], rows)


def report(runs):
    overall, pairs = [], []
    for name, run in runs.items():
        for length in LENGTHS:
            group = [e for e in run if len(e.rows) == length]
            rows = [r for e in group for r in e.rows]
            overall.append(
                [
                    name,
                    length,
                    fraction(group),
                    *(sum(e.rows[i]["passed"] for e in group) for i in (-3, -2, -1)),
                    sum(ending(e) for e in group),
                    sum(r["passed"] for r in rows),
                    len(rows),
                    sum(len(r["calls"]) for r in rows),
                    sum(r["outside"] for r in rows),
                ]
            )
            for key in ("budget", "priority"):
                joint = Counter(
                    (ending(a), ending(b))
                    for a, b in zip(group[::2], group[1::2], strict=True)
                    if a.case["field"] == key
                )
                pairs.append(
                    [
                        name,
                        length,
                        key,
                        joint[True, True],
                        joint[True, False] + joint[False, True],
                        joint[False, False],
                    ]
                )
    return (
        "\n\n".join(
            [
                "# Can an early correction still change the answer on turn 64?",
                (
                    "The [12 pairs](../../depth_tasks.jsonl) change just one request. In six pairs the shopper changes "
                    "the amount on turn 2. In six the shopper chooses by price or rating on turn 3. Each language group "
                    "has two of each. The shopper visits four other categories, filling the saved searches. The last "
                    "three messages are identical within each pair. They ask to borrow only the revised price for a "
                    "different category, restore the donor with its own availability constraint and choose by its "
                    "earlier criterion. The checks include the requested criterion even when the winners coincide."
                ),
                (
                    "Each short case runs again from an empty session with 54 intervening requests. The "
                    "[generator](../../depth_probe.py) cycles through the other categories, asking to compare, choose, "
                    "read details and change pages. It reuses wording on purpose. There are 5 or 59 intervening requests "
                    "between the first decision and restoring its category. Neither service receives more than one raw "
                    "exchange. A mistake stays in the history. These are controlled variations of 12 scripts, separate "
                    "from the [48 independent conversations](../itineraries/README.md)."
                ),
                "## Out of 24 sessions at each length",
                table(
                    [
                        "Service",
                        "Length",
                        "All steps",
                        "Borrow",
                        "Restore",
                        "Choose",
                        "All three",
                        "Correct turns",
                        "Turns",
                        "Qwen calls",
                        "Over budget",
                    ],
                    overall,
                ),
                "## Did the same ending survive a longer conversation?",
                "This counts each of the 24 opening histories once. The ending passes when all three final turns pass.",
                variations(runs),
                "## Both histories have to work",
                (
                    "A history passes this diagnostic when the last three requests all pass. An earlier failure can "
                    "still affect these answers. Each row covers six pairs. Full-session success above requires every "
                    "intervening turn as well."
                ),
                table(["Service", "Length", "Changed field", "Both", "One", "Neither"], pairs),
                (
                    "The [protocol](protocol.json) fixes the two versions, the source scripts and the full expanded "
                    "requests before replay. The source and target pairs do not occur together in a request from any "
                    "of the seven previous conversation samples. Run `make verify-depth` to regrade these recordings "
                    "or `make -j1 eval-depth` to run both services in sequence."
                ),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--seal", action="store_true")
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--run", type=Path)
    args = parser.parse_args()
    protocol = REPORT / "protocol.json"
    with tempfile.TemporaryDirectory() as tmp:
        tasks = Path(tmp) / "depth.jsonl"
        design = build(tasks)
        if args.seal:
            if REPORT.exists():
                parser.error("Cannot change an existing study")
            REPORT.mkdir()
            design["sealed"] = datetime.now(UTC).isoformat()
            with protocol.open("x") as f:
                json.dump(design, f, indent=2)
                f.write("\n")
            return
        meta = json.loads(protocol.read_bytes())
        if meta != dict(design, sealed=meta["sealed"]) or datetime.fromisoformat(
            meta["sealed"]
        ) <= datetime.fromisoformat(chat.protocol("itineraries")["sealed"]):
            raise ValueError("Changed scripts, services or protocol")
        folder = args.run or REPORT
        if args.run:
            if folder.exists() or folder.resolve().is_relative_to(ARCHIVE.parent):
                parser.error("Use an unused folder outside the archive")
            chat.record(folder, SERVICES, tasks, service)
        runs = chat.grade(folder, meta, versions=SERVICES, tasks=tasks)
        text = report(runs)
        dest = folder / "README.md"
        if args.run:
            dest.write_text(text)
        elif dest.read_text() != text:
            raise ValueError("Depth report does not match the recordings")
        print(text)


if __name__ == "__main__":
    main()
