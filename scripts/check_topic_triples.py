"""Matched short and long sessions on triples absent even from simulated training history."""

import argparse
import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from itertools import chain, combinations, permutations
from pathlib import Path

from backend.constraints import CatalogVocabulary, _words
from backend.embeddings import load_catalog
from backend.shopping_language import normalize
from eval import filter_study as base
from eval.context_policy_report import (
    ProgramExpected,
    check_intervention,
    grouped_delta,
)
from eval.context_protocol import (
    CONTINUITY,
    RETENTION,
    ROLES,
    ROUTING_TASKS,
    STUDIES,
    SUITES,
    normalized,
)
from eval.context_study import packed, run
from eval.dataset import load_queries
from eval.eval_agent import eligible
from eval.filter_examples import filter_batches
from eval.generalization import expand, sha
from eval.generalization_report import fraction, table
from eval.policy_examples import catalog
from eval.role_study import REPLAYS, SOURCES, grade
from eval.transfer_protocol import PRIOR, canonical
from eval.transfer_protocol import SOURCES as ORIGINAL_INPUTS
from eval.transfer_report import totals

from . import inspect_roles as audit

TASKS = base.TASKS.with_name("novel_triples.jsonl")
ARCHIVE = base.ARCHIVE.with_name("triples")
PROTOCOL = ARCHIVE / "protocol.json"
ARMS = ("sixth-context", "ninth-context", "context", "without-history", "recent-only")
ORDER = list(permutations(range(3)))
ACTIONS = ("", " get_product_details", " compare_products", " choose_product")
COUNT = 24


def earlier_groups(vocab):
    """Conservatively combine all labels and language variants in an earlier goal."""
    paths = (
        PRIOR,
        *(s[0] for s in SUITES.values()),
        *(s.tasks for s in STUDIES),
        ROUTING_TASKS,
        RETENTION.routing,
        REPLAYS["pairs"][0],
        ROLES.tasks,
        SOURCES,
        base.TASKS,
    )
    for path in set(paths).union(ORIGINAL_INPUTS):
        for case in load_queries(path):
            turns = [*case["setup"], case["probe"]] if path in paths else case.get("turns", [case])
            names = set()
            for t in turns:
                names.update(t.get("filters", {}).get("subcategories", []))
                names.update(t.get("items", []))
                for field in ("en", "zh", "say", "query"):
                    values = t.get(field) or []
                    for text in [values] if isinstance(values, str) else values:
                        names.update(
                            vocab.topics[m] for m in vocab.topic_pattern.findall(_words(normalize(text)))
                        )
            yield audit.members(names)


def selection():
    vocab = CatalogVocabulary(load_catalog())
    groups = audit.training_groups(chain(RETENTION.batches(), filter_batches()), vocab)
    all_triples = set(combinations(sorted(k for k, *_ in catalog()), 3))
    unobserved = all_triples - audit.combinations_seen(groups[-1], 3)
    pool = unobserved - audit.combinations_seen(earlier_groups(vocab), 3)
    distinct = len(pool)
    # Prefer broad coverage, and break ties independently of outcomes.
    counts, chosen = Counter(), []
    for _ in range(COUNT):
        item = min(
            pool,
            key=lambda group: (
                sum(counts[k] for k in group),
                hashlib.sha256("/".join(group).encode()).digest(),
            ),
        )
        counts.update(item)
        pool.remove(item)
        chosen.append(sorted(item, key=lambda k: hashlib.sha256((k + " " + item[0]).encode()).digest()))
    return {
        "possible": len(all_triples),
        "unobserved": len(unobserved),
        "eligible": distinct,
        "triples": chosen,
        "categories": len(counts),
    }


def signature():
    return {
        "base": sha(base.PROTOCOL),
        "scorer": sha(Path(__file__)),
        "audit": sha(Path(audit.__file__)),
        "arms": list(ARMS),
    }


def validate(protocol):
    rows = load_queries(TASKS)
    if len(rows) != 4 * COUNT:
        raise ValueError("Expected four scripts for every triple")
    earlier, ids = base.prior()
    previous = load_queries(base.TASKS)
    ids.update(t["id"] for t in previous)
    earlier.update(normalized(t["say"]) for e in expand(previous) for t in e["turns"])
    products = load_catalog()
    labels = {k: (en, zh) for k, en, zh, *_ in catalog()}
    for i, (a, b, c) in enumerate(protocol["triples"]):
        group = rows[4 * i : 4 * i + 4]
        short, long = group[0]["setup"], group[2]["setup"]
        if (
            len(short) != 2
            or len(long) != 12
            or short != [long[0], long[-1]]
            or group[1]["setup"] != short
            or group[3]["setup"] != long
            or group[0]["probe"] != group[2]["probe"]
            or group[1]["probe"] != group[3]["probe"]
            or len({t["contrast"] for t in group}) != 1
        ):
            raise ValueError("Unmatched histories or endings")
        first, last = (s["filters"] for s in short)
        if (
            first["subcategories"] != [a]
            or last["subcategories"] != [b]
            or first["max_price"] == last["max_price"]
            or not first["in_stock"]
            or group[0]["probe"]["filters"] != first
            or group[1]["probe"]["filters"] != {"subcategories": [c]}
        ):
            raise ValueError("Invalid filter source or fresh target")
        detour = [t["filters"]["subcategories"][0] for t in long[1:-1] if "filters" in t]
        if len(detour) != 2 or len({a, b, c, *detour}) != 5:
            raise ValueError("Expected two distinct intervening searches")
        order = [(a, b, c)[j] for j in ORDER[i % 6]]
        for n, task in enumerate(group):
            final = task["probe"]
            if (
                task["id"] in ids
                or task["family"] != ("switch" if n % 2 else "restore")
                or final["tools"] != "search_products" + ACTIONS[i // 6]
            ):
                raise ValueError("Unexpected task or follow-up")
            ids.add(task["id"])
            if any(
                final.get(k) != group[0]["probe"].get(k) for k in ("priority", "among", "select", "scope")
            ):
                raise ValueError("The follow-up differs across intents")
            for j, lang in enumerate(("en", "zh")):
                if len(final[lang]) != 2 or len({normalized(m) for m in final[lang]}) != 2:
                    raise ValueError("Expected two phrasings")
                for msg in final[lang]:
                    pos = -1
                    for name in order:
                        pos = canonical(msg).find(canonical(labels[name][j]), pos + 1)
                        if pos < 0:
                            raise ValueError(f"Unexpected category order in {msg}")
            active = {}
            for t in (*task["setup"], final):
                tools = t["tools"].split()
                if (tools[0] == "search_products") != ("filters" in t):
                    raise ValueError("A search requires fresh filter labels")
                if "choose_product" in tools and (
                    t.get("priority") not in {"rating", "price"} or not t.get("among")
                ):
                    raise ValueError("A choice needs a criterion and candidates")
                if any(k in tools for k in ("compare_products", "get_product_details")) and not t.get(
                    "select"
                ):
                    raise ValueError("Expected explicit product references")
                for key in ("select", "among"):
                    refs = t.get(key, [])
                    if len(set(refs)) != len(refs) or any(n not in (1, 2, 3) for n in refs):
                        raise ValueError("Invalid reference")
                if "filters" in t:
                    active = t["filters"]
                    if sum(eligible(p, active) for p in products) < 3:
                        raise ValueError(f"Insufficient products for {active}")
                if t.get("protect", {}) != {
                    k: v for k, v in active.items() if k in ("max_price", "max_inclusive")
                }:
                    raise ValueError("Price protection changed")
    if len({t["contrast"] for t in rows}) != COUNT:
        raise ValueError("Duplicate triple")
    episodes = expand(rows)
    messages = {t["say"] for e in episodes for t in e["turns"]}
    if duplicates := sorted(m for m in messages if normalized(m) in earlier):
        raise ValueError(f"Repeated earlier wording {duplicates[:10]}")
    return {
        "task_sha256": sha(TASKS),
        "messages": len(messages),
        "previous_forms": len(earlier),
        "episodes": len(episodes),
        "turns": sum(len(c["turns"]) for c in episodes),
    }


def report(folder, protocol, reference):
    scores, common = {}, {}
    for arm in ARMS:
        previous = CONTINUITY if arm == "sixth-context" else ROLES
        scores[arm] = grade(
            folder, arm, TASKS, ProgramExpected, reference, protocol["sealed"], common, previous=previous
        )
    for arm in ("without-history", "recent-only"):
        check_intervention(scores["context"], scores[arm], arm)
    summary, changes, operations, comparisons = [], [], [], []
    for arm, rows in scores.items():
        short = [e for e in rows if len(e.rows) == 3]
        long = [e for e in rows if len(e.rows) == 13]
        old = [e for e in rows if e.case["family"] == "restore"]
        new = [e for e in rows if e.case["family"] == "switch"]
        if len(rows) != 384 or not len(short) == len(long) == len(old) == len(new):
            raise ValueError("Imbalanced sample")
        for a, b in zip(old, new, strict=True):
            if [r["response"] for r in a.rows[:-1]] != [r["response"] for r in b.rows[:-1]]:
                raise ValueError("Mismatched prefix")
        both = sum(a.passed and b.passed for a, b in zip(old, new, strict=True))
        summary.append(
            [
                arm,
                fraction(rows),
                fraction(old),
                fraction(new),
                fraction(short),
                fraction(long),
                f"{both}/192",
            ]
        )
        matched = list(zip(short, long, strict=True))
        if any(a.case["turns"][-1] != b.case["turns"][-1] for a, b in matched):
            raise ValueError("Mismatched probe")
        pair = [(a, b) for a, b in matched if a.setup_ok and b.setup_ok]
        changes.append(
            [
                arm,
                sum(a.passed and not b.passed for a, b in matched),
                sum(b.passed and not a.passed for a, b in matched),
                sum(not b.setup_ok for b in long),
                fraction([a for a, _ in pair]),
                fraction([b for _, b in pair]),
            ]
        )
        counts = totals(rows)
        operations.append(
            [
                arm,
                *[
                    fraction([e for e in rows if e.case["turns"][-1]["tools"] == "search_products" + x])
                    for x in ACTIONS
                ],
                f"{counts['with_call']}/{counts['text']}",
                counts["fallback"],
                f"{counts['outside']}/{counts['protected']}",
            ]
        )
        if arm != "context":
            d = grouped_delta(rows, scores["context"], TASKS)
            comparisons.append([arm, d[1], d[2], d[-2], d[-1]])
    return (
        "\n\n".join(
            [
                "# Three categories never grouped together in the training examples",
                (
                    f"Of {protocol['possible']:,} possible unordered triples, {protocol['unobserved']} never appeared together in a training example "
                    f"even when including its active and saved categories. Removing earlier evaluation goals left {protocol['eligible']}. "
                    f"We selected 24 covering {protocol['categories']} catalog types. The [selection code](../../../scripts/check_topic_triples.py) "
                    "prefers less frequent types among those selected so far and breaks ties by hash. We froze the model and selection "
                    "before writing the requests. This additional test follows the [four endings](../filters/README.md) with the same frozen model."
                ),
                (
                    "Each shopper looks at A with a price limit and a stock requirement, then B with a different price limit. "
                    "The last turn mentions A, B and C in the same order for both requests. One reopens A and the other searches for C. "
                    "The three positions rotate. The short script has three turns. The long version inserts ten turns including two "
                    "other searches before B. The final request and expected answer are identical across lengths. Each ending appears "
                    "in two English and two Chinese phrasings. Every turn has to pass. The Both column requires success on both endings in one language, length and style."
                ),
                table(
                    ["Policy", "All", "Restore A", "Switch to C", "3 turns", "13 turns", "Both"], summary
                ),
                "## What changed after the detour?",
                (
                    "Short only and Long only count matched requests completed at just one length. Earlier misses count long scripts "
                    "that failed before the final turn. The last two columns require both histories to pass up to the last turn. "
                    "The intervening activity changes what the assistant must remember. This comparison cannot isolate elapsed time."
                ),
                table(
                    [
                        "Policy",
                        "Short only",
                        "Long only",
                        "Earlier misses",
                        "Short after correct setup",
                        "Long after correct setup",
                    ],
                    changes,
                ),
                "## Final request and price checks",
                (
                    "Each final operation covers six triples, one per mention order. The extra operation follows a search. "
                    "Forward hooks count turns that used Qwen. Outside counts turns with any product outside a protected range."
                ),
                table(
                    [
                        "Policy",
                        "Search only",
                        "Details",
                        "Compare",
                        "Choose",
                        "Qwen turns",
                        "Fallback",
                        "Outside",
                    ],
                    operations,
                ),
                "## Full service against each baseline",
                (
                    "The uncertainty interval uses 10,000 paired bootstrap draws over 24 triples, keeping each group of 16 sessions intact. "
                    "The two controls change the final turn only. One removes history from the model input and the other keeps recent state only for both model and executor."
                ),
                table(["Baseline", "Gained", "Lost", "Change (pp)", "95% interval (pp)"], comparisons),
                (
                    f"The [tasks](../../novel_triples.jsonl) contain {protocol['messages']:,} distinct utterances across {protocol['turns']:,} turns per policy. "
                    "We screened wording against earlier requests and training examples after removing punctuation and masking digits. "
                    "The category check uses the catalog vocabulary, expands family names and includes incidental mentions. "
                    "It can miss paraphrases. Individual product types, pairs and request patterns may be familiar. "
                    "The training audit covers this project's supervised examples. Qwen pretraining is outside its scope. [Protocol](protocol.json)."
                ),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    op = parser.add_mutually_exclusive_group(required=True)
    op.add_argument("--reserve", action="store_true")
    op.add_argument("--seal", action="store_true")
    op.add_argument("--run", choices=[*ARMS, "all"])
    op.add_argument("--verify", action="store_true")
    op.add_argument("--report", action="store_true")
    parser.add_argument("--dir", type=Path, default=ARCHIVE)
    args = parser.parse_args()
    reference = json.loads(base.PROTOCOL.read_text())
    stamp = signature()
    if args.reserve:
        if TASKS.exists() or PROTOCOL.exists():
            parser.error("Reserve unseen triples before writing tasks")
        if any(reference[k] != v for k, v in base.freeze().items()):
            raise ValueError("Expected the frozen service")
        reserved = selection()
        ARCHIVE.mkdir(exist_ok=True)
        with PROTOCOL.open("x") as f:
            json.dump({**stamp, **reserved, "frozen": datetime.now(UTC).isoformat()}, f, indent=2)
            f.write("\n")
        return
    protocol = json.loads(PROTOCOL.read_text())
    if any(protocol[k] != v for k, v in stamp.items()):
        raise ValueError("Changed protocol or scorer")
    if args.seal:
        if "sealed" in protocol:
            parser.error("Already sealed")
        protocol.update(validate(protocol), sealed=datetime.now(UTC).isoformat())
        PROTOCOL.write_text(json.dumps(protocol, indent=2) + "\n")
        return
    if sha(TASKS) != protocol["task_sha256"] or datetime.fromisoformat(
        protocol["sealed"]
    ) <= datetime.fromisoformat(protocol["frozen"]):
        raise ValueError("Changed study tasks or invalid chronology")
    folder = args.dir.resolve()
    if folder.is_relative_to(ARCHIVE.parent.resolve()) and folder != ARCHIVE.resolve():
        parser.error("Keep additional replays outside the published samples")
    if args.run:
        for arm in ARMS if args.run == "all" else [args.run]:
            if packed(folder, arm).exists():
                parser.error("Cannot overwrite a run")
            run(folder, arm, TASKS)
        return
    if args.verify and any(protocol[k] != v for k, v in {**selection(), **validate(protocol)}.items()):
        raise ValueError("Changed coverage or validation")
    text = report(folder, protocol, reference)
    dest = folder / "README.md"
    if args.verify:
        if text != dest.read_text():
            raise ValueError("Report differs from the recorded decisions")
    else:
        dest.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
