"""Revisit a category, revise its limit and test which search survives four more switches."""

import argparse
import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from itertools import chain, combinations
from pathlib import Path

from backend.constraints import CatalogVocabulary, _words
from backend.context_policy import CHECKPOINT
from backend.embeddings import load_catalog
from backend.shopping_language import normalize
from scripts import inspect_roles as audit

from . import interruption_protocol as prior
from . import return_decisions as ending
from .context_policy_report import ProgramExpected, check_intervention, grouped_delta
from .context_protocol import INTERRUPTIONS, RETENTION, SOURCE, normalized
from .context_study import packed, run
from .dataset import load_queries
from .generalization import expand, sha
from .generalization_report import fraction, table
from .intent_examples import intent_batches
from .interruption_study import misses
from .planner_benchmark import planner_digest
from .policy_examples import catalog
from .role_study import grade
from .transfer_report import totals

TASKS = SOURCE / "revisits.jsonl"
ARCHIVE = SOURCE / "results" / "revisits"
PROTOCOL = ARCHIVE / "protocol.json"
COUNT = 12
ARMS = ("eleventh-context", ending.ARM, "context", "recent-only")


def signature():
    parent = json.loads(prior.PROTOCOL.read_text())
    if (
        planner_digest() != parent["planner_sha256"]
        or sha(CHECKPOINT) != parent["context_sha256"]
        or any(sha(path) != parent[key] for path, key in ending.SAMPLES.values())
    ):
        raise ValueError("The model, executor and preceding samples must remain frozen")
    return {
        "parent": sha(prior.PROTOCOL),
        "source": sha(Path(__file__)),
        "intervention": ending.intervention(parent),
        "selection": {path.name: sha(path) for path in (Path(prior.__file__), Path(audit.__file__))},
        "arms": list(ARMS),
    }


def reserve():
    vocab = CatalogVocabulary(load_catalog())
    names = sorted(k for k, *_ in catalog())
    seen = audit.training_groups(chain(RETENTION.batches(), intent_batches()), vocab)[-1]
    excluded = audit.combinations_seen(seen, 3) | audit.combinations_seen(prior.prior_triples(vocab), 3)
    for path, _ in ending.SAMPLES.values():
        for row in load_queries(path):
            mentioned = set()
            for turn in [*row["setup"], row["probe"]]:
                mentioned.update(turn.get("filters", {}).get("subcategories", []))
                for lang in ("en", "zh"):
                    value = turn[lang]
                    for text in [value] if isinstance(value, str) else value:
                        mentioned.update(
                            vocab.topics[m] for m in vocab.topic_pattern.findall(_words(normalize(text)))
                        )
            excluded.update(combinations(sorted(audit.members(mentioned)), 3))
    pool = set(combinations(names, 3)) - excluded
    size = len(pool)
    final, all_types = Counter(), Counter()
    groups = []
    for i in range(COUNT):

        def tie(items, index=i):
            return hashlib.sha256(f"revisit/{index}/{items}".encode()).digest()

        triple = min(pool, key=lambda t: (sum(final[k] for k in t), tie(t)))
        pool.remove(triple)
        final.update(triple)
        a, b, g = sorted(triple, key=tie)
        rest = sorted(set(names) - set(triple), key=lambda k: (all_types[k], tie(k)))[:4]
        group = [a, b, *rest, g]
        groups.append(group)
        all_types.update(group)
    return {"eligible": size, "groups": groups, "target_types": len(final), "categories": len(all_types)}


def wording():
    products = load_catalog()
    vocab = CatalogVocabulary(products)
    labels = {k: (en, zh) for k, en, zh, *_ in catalog()}
    mask = prior.wording_mask(vocab, labels)
    past, _ = prior.parent.prior()
    forms, _ = audit.prior_forms(mask, {str(p["id"]): p for p in products}, vocab)
    for _, batch in intent_batches():
        for text, _ in batch:
            past.add(normalized(text.message))
            forms.add(mask(text.message))
    additions = json.loads((SOURCE / "category_development.json").read_text())
    for path in (
        prior.ROLES.tasks,
        prior.SOURCES,
        prior.parent.TASKS,
        prior.earlier.TASKS,
        prior.OLDER_TASKS,
        prior.OLDER_PRICES,
        *(p for p, _ in ending.SAMPLES.values()),
    ):
        additions.extend(t["say"] for e in expand(load_queries(path)) for t in e["turns"])
    past.update(map(normalized, additions))
    forms.update(map(mask, additions))
    forms.update(mask(s) for s in past if prior.HAN.search(s))
    return past, forms


def check_group(group, names, index, labels):
    if [row["family"] for row in group] != ["retained", "evicted", "evicted", "retained"]:
        raise ValueError("Each named target must be retained once and evicted once")
    first = group[0]["setup"]
    if len({r["contrast"] for r in group}) != 1 or len(first) != 21:
        raise ValueError("Expected four endings on two 22-turn histories")
    pages = [t["filters"] for t in first if t["tools"] == "search_products"]
    if [p["subcategories"] for p in pages] != [[k] for k in (*names[:3], names[0], *names[3:])]:
        raise ValueError("Different category draw")
    if [i for i, t in enumerate(first, 1) if "filters" in t] != [1, 2, 3, 4, 5, 6, 10, 14, 18]:
        raise ValueError("Expected four switches after revising the price")
    if first[4]["tools"] != "refine_search" or not all(p.get("in_stock") for p in pages[:2]):
        raise ValueError("The earlier searches need price and inventory constraints")
    revised = first[4]["filters"]["max_price"]
    if len({revised, *(p["max_price"] for p in pages)}) != 8:
        raise ValueError("Expected different prices for all searches and the revision")
    for i, row in enumerate(group):
        saved, target = divmod(i, 2)
        setup, probe = row["setup"], row["probe"]
        if setup != group[2 * saved]["setup"] or setup[:3] != first[:3] or setup[5:] != first[5:]:
            raise ValueError("Only the revisited search can change")
        if (
            setup[3]["tools"] != "search_products"
            or setup[4]["tools"] != "refine_search"
            or setup[3]["filters"] != pages[saved]
            or setup[4]["filters"]
            != {
                **pages[saved],
                "max_price": revised,
            }
        ):
            raise ValueError("Reopen and edit the selected search")
        for lang_index, lang in enumerate(("en", "zh")):
            term = labels[names[saved]][lang_index]
            if (
                setup[4][lang] != first[4][lang]
                or term not in setup[3][lang]
                or setup[3][lang].replace(term, "_")
                != first[3][lang].replace(labels[names[0]][lang_index], "_")
            ):
                raise ValueError("Only turn four may have different wording")
            if (
                len(set(probe[lang])) != 2
                or probe[lang] != group[target]["probe"][lang]
                or set(probe[lang]) & set(group[1 - target]["probe"][lang])
            ):
                raise ValueError("Identical requests must address both histories")
            for text in probe[lang]:
                at = 0
                for pos in prior.ORDER[index % 6]:
                    term = normalized(labels[names[(0, 1, -1)[pos]]][lang_index])
                    at = normalized(text).find(term, at)
                    if at < 0:
                        raise ValueError(f"Unexpected noun order in {text}")
                    at += len(term)
        if target == saved:
            if probe["tools"] != "search_products" or probe["filters"] != setup[4]["filters"]:
                raise ValueError("Expected the surviving search with the revised limit")
        elif probe["tools"] != "ask_clarification" or probe.get("pending") != "topic" or "filters" in probe:
            raise ValueError("An evicted search requires clarification")


def validate(protocol):
    products = load_catalog()
    labels = {k: (en, zh) for k, en, zh, *_ in catalog()}
    mask = prior.wording_mask(CatalogVocabulary(products), labels)
    scripts = load_queries(TASKS)
    if (
        len(scripts) != 4 * COUNT
        or len({r["id"] for r in scripts}) != len(scripts)
        or len({r["contrast"] for r in scripts}) != COUNT
    ):
        raise ValueError("Missing or duplicate contrasts")
    for i, names in enumerate(protocol["groups"]):
        check_group(scripts[4 * i : 4 * i + 4], names, i, labels)
    for row in scripts:
        prior.check_script(row, products)
    past, forms = wording()
    cases = expand(scripts)
    requests = {t["say"] for e in cases for t in e["turns"]}
    probes = {e["turns"][-1]["say"] for e in cases}
    if repeated := sorted(s for s in requests if normalized(s) in past or mask(s) in forms):
        raise ValueError(f"Prior wording found in {len(repeated)} requests: {repeated[:6]}")
    return {
        "task": sha(TASKS),
        "episodes": len(cases),
        "turns": sum(len(e["turns"]) for e in cases),
        "messages": len(requests),
        "prior_forms": len(past),
        "endings": len(probes),
        "masked_endings": len(set(map(mask, probes))),
    }


def score(folder, protocol):
    parent = json.loads(prior.PROTOCOL.read_text())
    common, scores = {}, {}
    for arm in ARMS:
        scores[arm] = grade(
            folder, arm, TASKS, ProgramExpected, parent, protocol["sealed"], common, previous=INTERRUPTIONS
        )
    full = scores["context"]
    check_intervention(full, scores["recent-only"], "recent-only")
    ending.compare(folder, TASKS, parent)
    return scores


def report(scores, protocol):
    summary, paired, languages, compliance = [], [], [], []
    for arm, rows in scores.items():
        ready = [e for e in rows if e.setup_ok]
        retained, evicted = (
            [e for e in rows if e.case["family"] == key] for key in ("retained", "evicted")
        )
        pairs = []
        for i in range(0, len(rows), 16):
            a, b = rows[i : i + 8], rows[i + 8 : i + 16]
            for x, y in zip(a, b, strict=True):
                if x.case["turns"][-1]["say"] != y.case["turns"][-1]["say"]:
                    raise ValueError("Unmatched final requests")
                pairs.append((x, y))
        identical = [
            (a, b)
            for a, b in pairs
            if a.setup_ok
            and b.setup_ok
            and [r["response"] for r in a.rows[5:-1]] == [r["response"] for r in b.rows[5:-1]]
        ]

        def both(group):
            return f"{sum(a.passed and b.passed for a, b in group)}/{len(group)}"

        summary.append(
            [arm, fraction(rows), fraction(retained), fraction(evicted), both(pairs), both(identical)]
        )
        languages.append(
            [
                arm,
                len(rows) - len(ready),
                fraction(ready),
                *[
                    fraction([e for e in rows if e.case[field] == k])
                    for field, k in (
                        ("language", "en"),
                        ("language", "zh"),
                        ("wording", "direct"),
                        ("wording", "conversational"),
                    )
                ],
            ]
        )
        t = totals(rows)
        compliance.append(
            [
                arm,
                f"{t['with_call']}/{t['text']}",
                t["calls"],
                t["fallback"],
                f"{t['outside']}/{t['protected']}",
            ]
        )
        if arm != "context":
            d = grouped_delta(rows, scores["context"], TASKS)
            paired.append([arm, d[1], d[2], d[-2], d[-1]])
    ready = [e for e in scores["context"] if e.setup_ok]
    correct = 0
    for episode in ready:
        turns = episode.case["turns"]
        history = episode.rows[-1].get("history")
        expected = [turns[n - 1]["filters"]["subcategories"][0] for n in (14, 10, 6, 4)]
        correct += bool(history and history["session"]["topics"] == expected)
    return (
        "\n\n".join(
            [
                "# Does reopening a search move it ahead of older ones?",
                (
                    "This extra test was reserved after the [budget repair](../returns/repair.md). The two 22-turn histories "
                    "differ in a single request. After browsing A, B and C, the shopper reopens A or B on turn four and "
                    "revises its limit on turn five. Four more categories follow. The last request mentions A, B and the "
                    "active category. The shopper wants either A or B with the filters it had. All 22 turns must pass."
                ),
                (
                    "The four inactive slots should now hold the three most recent side trips and the search reopened on turn four. "
                    "The other search has expired. Retained requires a fresh search with the updated price and original stock condition. "
                    "Evicted requires a question about the missing category while keeping the active filters and visible list. "
                    "Both requires success on the same request after both histories. Identical also restricts the denominator to pairs "
                    "with correct setups and identical compact API responses from turn 6 through turn 21."
                ),
                table(["Policy", "Complete", "Retained", "Evicted", "Both", "Both, identical"], summary),
                (
                    f"The full service reached the last request with {len(ready)} correct setups. The four saved categories "
                    f"were in the expected order in {correct} of those cases. A correct order alone cannot establish that the "
                    "model interpreted the final request correctly."
                ),
                table(
                    [
                        "Policy",
                        "Earlier failures",
                        "Final after correct setup",
                        "English",
                        "Chinese",
                        "Direct",
                        "Conversational",
                    ],
                    languages,
                ),
                table(["Policy", "Qwen turns", "Calls", "Fallbacks", "Outside price"], compliance),
                table(["Compared with", "Gained", "Lost", "Change (pp)", "95% interval (pp)"], paired),
                (
                    "Eleventh-context runs the previous service. Earlier-ending uses the current service and only changes the "
                    "decision weights and decoder at the last request. Recent-only removes earlier searches and extended memory "
                    "from both model and executor for that request. All policies share the catalog and inputs. "
                    "Intervals resample the 12 groups. Repeated language and the small number of groups limit generalization."
                ),
                (
                    f"After excluding the supervised observations and earlier studies, {protocol['eligible']} triples were available. "
                    f"The sampler chose 12 involving {protocol['target_types']} types in the final requests. Together the histories "
                    f"include {protocol['categories']} catalog types. The probes cover all six noun orders, twice each. "
                    f"All {protocol['messages']:,} distinct requests passed the wording checks, including masking catalog attributes "
                    f"and numbers. They include {protocol['endings']} final requests ({protocol['masked_endings']} distinct after masking). "
                    "This is a scripted test in the same shop. It includes no new categories or customer logs."
                ),
                "[Protocol](protocol.json) · [Requests](../../revisits.jsonl) · [First missed turns](misses.md) · [Source](../../revisits.py)",
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=ARCHIVE)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reserve", action="store_true")
    mode.add_argument("--seal", action="store_true")
    mode.add_argument("--run", choices=(*ARMS, "all"))
    mode.add_argument("--report", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    folder = args.dir.resolve()
    if folder.is_relative_to(ARCHIVE.parent.resolve()) and folder != ARCHIVE.resolve():
        parser.error("Keep recordings separate from previous studies")
    frozen = signature()
    if args.reserve:
        if TASKS.exists() or PROTOCOL.exists():
            parser.error("Choose categories before writing any new requests")
        current = {**frozen, **reserve()}
        ARCHIVE.mkdir(exist_ok=True)
        with PROTOCOL.open("x") as f:
            json.dump({**current, "frozen": datetime.now(UTC).isoformat()}, f, indent=2)
            f.write("\n")
        return
    protocol = json.loads(PROTOCOL.read_text())
    if any(protocol[k] != v for k, v in frozen.items()):
        raise ValueError("Code or model changed since the draw")
    parent = json.loads(prior.PROTOCOL.read_text())
    if datetime.fromisoformat(parent["sealed"]) >= datetime.fromisoformat(protocol["frozen"]):
        raise ValueError("Expected a new draw after the price repair")
    if args.seal:
        if "sealed" in protocol:
            parser.error("Already sealed")
        protocol.update(validate(protocol), sealed=datetime.now(UTC).isoformat())
        PROTOCOL.write_text(json.dumps(protocol, indent=2) + "\n")
        return
    if sha(TASKS) != protocol["task"] or datetime.fromisoformat(
        protocol["sealed"]
    ) <= datetime.fromisoformat(protocol["frozen"]):
        raise ValueError("Changed requests or invalid dates")
    if args.run:
        for arm in ARMS if args.run == "all" else [args.run]:
            if packed(folder, arm).exists():
                parser.error("Cannot overwrite recordings")
            if arm == ending.ARM:
                ending.collect(folder, expand(load_queries(TASKS)), protocol["task"], parent)
            else:
                run(folder, arm, TASKS)
        return
    if args.verify and any(protocol[k] != v for k, v in {**reserve(), **validate(protocol)}.items()):
        raise ValueError("Changed priorities, categories or scripts")
    scores = score(folder, protocol)
    for name, body in (("README.md", report(scores, protocol)), ("misses.md", misses(scores["context"]))):
        path = folder / name
        if args.verify:
            if path.read_text() != body:
                raise ValueError("Changed " + name)
        else:
            path.write_text(body)
        print(body)


if __name__ == "__main__":
    main()
