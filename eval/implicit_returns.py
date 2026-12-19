"""Control the effect of a previous, unrelated hard filter on exactly the same description."""

from backend.constraints import CatalogVocabulary
from backend.embeddings import load_catalog
from backend.shopping_language import Request
from eval import chat_sessions as chat
from eval import purpose_probe
from eval.dataset import load_queries
from eval.eval_agent import eligible
from eval.generalization import sha
from eval.generalization_report import fraction, table
from eval.policy_examples import catalog

USES = chat.TASKS.with_name("discourse_uses.jsonl")
TASKS = chat.TASKS.with_name("discourse_context.jsonl")


def scaffold(target, language):
    """All wording around the held-out question is fixed before authoring the questions."""
    zh = language == "zh"
    names = {key: (en, cn)[zh] for key, en, cn, *_ in catalog()}
    origin = "belts" if target == "gloves" else "gloves"
    a, b = names[origin], names[target]
    if zh:
        return origin, (
            f"给我看看有现货的{a}，最多140美元。",
            "最高价调到175美元。",
            f"再打开原来搜{a}的那一页，沿用原来的筛选。",
            f"请恢复上回看{b}时的条件，再搜一次{b}。",
        )
    return origin, (
        f"Show {a} in stock up to $140.",
        "Set the maximum to $175.",
        f"Go back to the earlier search for {a} with its original filters.",
        f"Reopen {b} with the settings I last used for them.",
    )


def controls():
    for key, *_ in catalog():
        for lang in ("en", "zh"):
            yield from scaffold(key, lang)[1]
            yield opening(key, lang)["say"]


def contextual(case):
    target = purpose_probe.label(case)
    lang = case["language"]
    owner, (start, edit, back, restore) = scaffold(target, lang)
    first = {"max_price": 140, "max_inclusive": True}
    revised = {"max_price": 175, "max_inclusive": True}
    saved = {**first, "subcategories": [owner], "in_stock": True}
    return {
        "id": "context-" + case["id"],
        "language": lang,
        "turns": [
            {"say": start, "tools": "search_products", "filters": saved, "protect": first},
            case["turns"][0],
            {
                "say": edit,
                "tools": "refine_search",
                "filters": revised,
                "protect": revised,
                "require": {"subcategories": [target]},
            },
            {"say": back, "tools": "search_products", "filters": saved, "protect": first},
            {
                "say": restore,
                "tools": "search_products",
                "filters": {**revised, "subcategories": [target]},
                "protect": revised,
            },
        ],
    }


def design(*, tasks=None, uses=None):
    tasks = tasks or TASKS
    rows = load_queries(tasks)
    if rows != [contextual(c) for c in load_queries(uses or USES)]:
        raise ValueError("The probes must match the independent questions and fixed prefix")
    products = load_catalog()
    vocabulary = CatalogVocabulary(products)
    for c in rows:
        turns = c["turns"]
        chat.check_script({"setup": turns[:-1], "probe": turns[-1]}, products)
        key = turns[-1]["filters"]["subcategories"][0]
        if Request.parse(turns[-1]["say"], vocabulary, 3, interpret=False).changes.subcategories != {key}:
            raise ValueError(f"Catalog label missing from return in {c['id']}")
    return {"task_sha256": sha(tasks), "turns": len(rows) * 5}


def report(independent, conversations, latest, *, tasks=TASKS):
    steps, paired, issues = [], [], []
    names = {key for key, *_ in catalog()}
    for version, episodes in conversations.items():
        rows = [e.rows[1] for e in episodes]
        correct = leaked = gained = lost = both = missed = 0
        for e, plain, row in zip(episodes, independent[version], rows, strict=True):
            proposal = row["article"]
            if (proposal is None) != (not row["plan"]) or (proposal and proposal not in names):
                raise ValueError("Expected a model decision and optional catalog label")
            if e.case != contextual(plain.case):
                raise ValueError("Unpaired descriptions")
            target = purpose_probe.label(plain.case)
            correct += proposal == target
            filters = row["response"]["agent"]["filters"]
            leaked += bool(filters.get("in_stock") or filters.get("max_price") == 140)
            gained += row["passed"] and not plain.passed
            lost += not row["passed"] and plain.passed
            both += row["passed"] and plain.passed
            missed += not row["passed"] and not plain.passed
            if version == latest and not e.passed:
                failures = [i for i, r in enumerate(e.rows, 1) if not r["passed"]]
                issues.append([e.case["id"], target, proposal or "—", ", ".join(map(str, failures))])
        steps.append(
            [
                version,
                fraction(episodes),
                *(sum(e.rows[i]["passed"] for e in episodes) for i in range(5)),
                sum(r["outside"] for e in episodes for r in e.rows),
                sum(len(r["calls"]) for e in episodes for r in e.rows),
            ]
        )
        paired.append(
            [version, correct, sum(r["checks"]["intent"] for r in rows), leaked, both, lost, gained, missed]
        )
    return "\n\n".join(
        (
            "## Same description after an unrelated search",
            (
                f"These [five-turn probes](../../{tasks.name}) reuse the 74 new descriptions. Only turn 2 is new wording. "
                "The fixed steps were used in development. First ask for gloves in stock up to $140 (belts for the glove question). "
                "Then describe a different product, change its limit to $175, return to the original search, and reopen the described product by name. "
                "Turn 3 must still show only the intended product, without a literal category filter. Turn 5 must restore its own edited budget."
            ),
            table(
                [
                    "Service",
                    "Complete",
                    "Start",
                    "Switch",
                    "Edit",
                    "Original",
                    "Reopen",
                    "Over budget",
                    "Qwen calls",
                ],
                steps,
            ),
            (
                "Each step counts passes out of 74, including earlier errors. The next table compares the identical question alone and on turn 2. "
                "The first two counts require a correct category proposal or only correct products on turn 2. "
                "Old filters counts replies with the previous stock flag or price, including clarification replies that keep the old page. "
                "The final four columns partition the 74 questions by full turn success. These scripted probes share a prefix and are excluded from the main score."
            ),
            table(
                [
                    "Service",
                    "Proposed",
                    "Products",
                    "Old filters",
                    "Both",
                    "Alone only",
                    "After setup only",
                    "Neither",
                ],
                paired,
            ),
            table(["Incomplete probe", "Target", "Proposed on turn 2", "Missed turns"], issues)
            if issues
            else "All five steps passed for the full update.",
        )
    )


STAY = TASKS.with_name("discourse_stay.jsonl")
ACTIONS = ("refine_search", "show_more", "choose_product")


def opening(key, lang):
    names = {k: (en, zh)[lang == "zh"] for k, en, zh, *_ in catalog()}
    noun = names[key]
    text = f"Show {noun} in stock up to $160." if lang == "en" else f"请搜有现货的{noun}，最多160美元。"
    limit = {"max_price": 160, "max_inclusive": True}
    return {
        "say": text,
        "tools": "search_products",
        "filters": {**limit, "subcategories": [key], "in_stock": True},
        "protect": limit,
    }


def stay_design(sources, prompts, *, tasks=STAY):
    """Only the second request is held out. It must not explicitly name the category."""
    import re
    from collections import Counter
    from itertools import chain

    rows = load_queries(tasks)
    products = load_catalog()
    vocabulary = CatalogVocabulary(products)
    earlier = [c for path in sources for c in load_queries(path)]
    if len({c["id"] for c in rows} - {c["id"] for c in earlier}) != 24 or len(rows) != 24:
        raise ValueError("Expected 24 new continuation probes")
    if Counter((c["language"], c["turns"][-1]["tools"]) for c in rows) != {
        (lang, act): 4 for lang in ("en", "zh") for act in ACTIONS
    }:
        raise ValueError("Unbalanced continuation probes")
    used = set()
    for c in rows:
        first, probe = c["turns"]
        (key,) = first["filters"]["subcategories"]
        if first != opening(key, c["language"]) or key in used:
            raise ValueError("Expected a standard opening and distinct products")
        used.add(key)
        raw = probe["say"]
        if (c["language"] == "zh") != bool(re.search(r"[\u3400-\u9fff]", raw)) or Request.parse(
            raw, vocabulary, 3, interpret=False
        ).changes.subcategories:
            raise ValueError(f"Unexpected language or category cue in {raw}")
        expected = {"say": raw, "tools": probe["tools"], "protect": first["protect"]}
        if probe["tools"] == "refine_search":
            limit = {"max_price": probe["filters"]["max_price"], "max_inclusive": True}
            if not 1 <= limit["max_price"] < 160:
                raise ValueError("The edit should tighten the upper limit")
            expected.update(protect=limit, filters={**first["filters"], **limit})
        elif probe["tools"] == "choose_product":
            if probe["priority"] not in {"price", "rating"} or len(probe["among"]) != 2:
                raise ValueError("Expected a choice from two cards")
            expected.update(priority=probe["priority"], among=probe["among"])
        elif sum(eligible(p, first["filters"]) for p in products) < 6:
            raise ValueError("No second full page for that product")
        if probe != expected:
            raise ValueError("Inconsistent probe")
        chat.check_script({"setup": [first], "probe": probe}, products)
    past = chat.novelty(
        [{"turns": [c["turns"][-1]]} for c in rows],
        products,
        extra=chain(prompts, (t["say"] for c in earlier for t in c["turns"])),
    )
    return {"task_sha256": sha(tasks), "prior_messages": past, "turns": 2 * len(rows)}


def stay_report(runs, *, tasks=STAY):
    rows = []
    for name, episodes in runs.items():
        last = [e.rows[1] for e in episodes]
        rows.append(
            [
                name,
                fraction(episodes),
                *(fraction([e for e in episodes if e.case["turns"][1]["tools"] == k]) for k in ACTIONS),
                sum((r.get("plan") or {}).get("treatment") == "switch_by_use" for r in last),
                sum(
                    r["response"]["agent"]["filters"].get("subcategories")
                    != e.case["turns"][0]["filters"]["subcategories"]
                    for e, r in zip(episodes, last, strict=True)
                ),
                sum(r["outside"] for e in episodes for r in e.rows),
            ]
        )
    return "\n\n".join(
        (
            "## Does a follow-up accidentally change the category?",
            (
                f"The [24 negative controls](../../{tasks.name}) start with a fixed, priced search in stock, followed by a new request about the same results. "
                "Eight lower a cap, eight turn the page and eight select from two items. Each group contains four English and four Chinese requests. "
                "Switch proposals count the new model action on turn 2. Changed or missing counts a category mismatch after turn 2, even when caused by a failure on turn 1."
            ),
            table(
                [
                    "Service",
                    "Complete",
                    "Edit",
                    "Next page",
                    "Select",
                    "Switch proposals",
                    "Changed or missing",
                    "Over budget",
                ],
                rows,
            ),
        )
    )


PRICED = TASKS.with_name("discourse_priced.jsonl")


def with_price(case):
    """Repeat the same switch with an independent, explicitly stated budget."""
    prefix, description, *_ = contextual(case)["turns"]
    extra = " 不超过168美元。" if case["language"] == "zh" else " No more than $168."
    limit = {"max_price": 168, "max_inclusive": True}
    probe = {**description, "say": description["say"] + extra, "filters": limit, "protect": limit}
    return {"id": "priced-" + case["id"], "language": case["language"], "turns": [prefix, probe]}


def priced_design(*, tasks=None, uses=None):
    tasks = tasks or PRICED
    rows = load_queries(tasks)
    if rows != [with_price(c) for c in load_queries(uses or USES)]:
        raise ValueError("The only addition to the product question should be a price limit")
    products = load_catalog()
    for case in rows:
        first, probe = case["turns"]
        chat.check_script({"setup": [first], "probe": probe}, products)
        required = {**probe["require"], **probe["filters"]}
        if sum(eligible(p, required) for p in products) < 3:
            raise ValueError("The priced variant must have enough products")
    return {"task_sha256": sha(tasks), "turns": 2 * len(rows)}


def priced_report(runs, *, tasks=PRICED):
    rows = []
    for name, episodes in runs.items():
        probes = [e.rows[1] for e in episodes]
        rows.append(
            [
                name,
                fraction(episodes),
                sum(
                    p["article"] == e.case["turns"][1]["require"]["subcategories"][0]
                    for p, e in zip(probes, episodes, strict=True)
                ),
                sum(p["checks"]["intent"] for p in probes),
                sum(
                    p["response"]["agent"]["filters"] == e.case["turns"][1]["filters"]
                    for p, e in zip(probes, episodes, strict=True)
                ),
                sum(p["passed"] for p in probes),
                sum(p["outside"] for p in probes),
            ]
        )
    return "\n\n".join(
        (
            "## Switching by use with a new budget",
            (
                f"These [paired variants](../../{tasks.name}) add a $168 upper limit to each description after the same $140 in-stock setup. "
                "They reuse the questions and the fixed price phrase. Each count refers to the 74 second turns, except Complete, which also requires the setup to pass. "
                "A correct response must display only the intended product type and apply the new inclusive price without carrying the old stock filter."
            ),
            table(
                ["Service", "Complete", "Proposed", "Products", "Exact filters", "Switch", "Over budget"],
                rows,
            ),
        )
    )
