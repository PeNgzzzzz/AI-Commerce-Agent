"""Pre-register a bilingual test at the limit of the four-search session memory."""

import hashlib
import json
import re
from collections import Counter
from itertools import chain, combinations
from pathlib import Path

import numpy as np

from backend.constraints import CatalogVocabulary, _words
from backend.context_policy import CHECKPOINT
from backend.embeddings import load_catalog
from backend.shopping_language import _ZH, _ZH_ITEMS, normalize
from scripts import check_topic_triples as earlier
from scripts import inspect_roles as audit

from . import distant_edits as distance
from . import filter_study as parent
from . import revised_budgets as budgets
from . import saved_ranks as ranks
from .context_policy_report import ProgramExpected
from .context_protocol import INTERRUPTIONS, RETENTION, ROLES, SOURCE, normalized
from .dataset import load_queries
from .eval_agent import eligible
from .generalization import expand, sha
from .intent_examples import intent_batches
from .policy_examples import catalog
from .role_study import SOURCES
from .train_context import digest

PREVIOUS = INTERRUPTIONS.archive
OLDER_TASKS = SOURCE / "interruptions.jsonl"
OLDER_PRICES = SOURCE / "revised_budgets.jsonl"
TASKS = SOURCE / "return_tasks.jsonl"
ARCHIVE = SOURCE / "results" / "returns"
PROTOCOL = ARCHIVE / "protocol.json"
ARMS = ("tenth-context", "eleventh-context", "eleventh-heads", "context", "without-history", "recent-only")
REPLAYS = {
    "interruptions": (OLDER_TASKS, PREVIOUS, ProgramExpected),
    "budgets": (OLDER_PRICES, PREVIOUS / "prices", ProgramExpected),
    "triples": (earlier.TASKS, PREVIOUS / "triples", ProgramExpected),
    "filters": (parent.TASKS, PREVIOUS / "filters", ProgramExpected),
    **{name: (src, PREVIOUS / name, cls) for name, (src, _, cls) in parent.OLDER.items()},
}
COUNT = 24
LENGTHS = (4, 16)
ORDER = earlier.ORDER
ACTIONS = earlier.ACTIONS
HAN = re.compile("[\\u4e00-\\u9fff]")


def signature():
    base = parent.freeze()
    batches = list(intent_batches())
    key, size = digest(batches), sum(len(batch) for _, batch in batches)
    weights = parent.ARCHIVE / "versions" / CHECKPOINT.name
    if sha(weights) != json.loads(parent.PROTOCOL.read_text())["context_sha256"]:
        raise ValueError("Expected the previous release")
    with np.load(CHECKPOINT, allow_pickle=False) as model, np.load(weights, allow_pickle=False) as old:
        if (
            model["intent.training_sha256"].item() != key
            or model["intent.examples"].item() != size
            or model["intent.parent"].item() != sha(weights)
            or model["intent.seeds"].tolist() != base["readout_seeds"]
            or any(not np.array_equal(model[k], old[k]) for k in old.files)
        ):
            raise ValueError("The intent data or frozen networks changed")
    before = json.loads(INTERRUPTIONS.protocol.read_text())
    historical = PREVIOUS / "versions" / CHECKPOINT.name
    if sha(historical) != before["context_sha256"]:
        raise ValueError("Interrupted-search checkpoint changed")
    reservation_checks(before)
    files = (
        SOURCE / "anchor_examples.py",
        SOURCE / "selective_examples.py",
        SOURCE / "scheduled_examples.py",
        SOURCE / "history_examples.py",
        SOURCE / "saved_ranks.py",
        SOURCE / "distant_edits.py",
        SOURCE / "category_development.json",
        PREVIOUS / "versions/interruptions.patch",
        historical,
        Path(__file__),
        SOURCE / "interruption_study.py",
        SOURCE / "revised_budgets.py",
        SOURCE / "intent_examples.py",
        SOURCE / "source_alternatives.py",
        parent.ARCHIVE / "versions/filters.patch",
        weights,
    )
    base["study_sha256"].update({str(p.relative_to(SOURCE)): sha(p) for p in files})
    return {
        **base,
        "intent_examples": size,
        "intent_training_sha256": key,
        "selection_code": {
            p.name: sha(p)
            for p in (
                Path(earlier.__file__),
                Path(audit.__file__),
                SOURCE.parent / "scripts/inspect_planner.py",
            )
        },
        "previous_protocol": sha(INTERRUPTIONS.protocol),
        "previous_filters": sha(parent.PROTOCOL),
        "previous_triples": sha(earlier.PROTOCOL),
        "arms": list(ARMS),
        "price_arms": list(budgets.ARMS),
        "rank_arms": list(ranks.ARMS),
        "distance_arms": list(distance.ARMS),
        "distance_length": distance.LENGTH,
        "price_length": budgets.LENGTH,
        "intent_seeds": base["readout_seeds"],
        "replays": {k: sha(src) for k, (src, _, _) in REPLAYS.items()},
        "lengths": list(LENGTHS),
        "families": ["restore", "switch"],
        "clusters": COUNT,
        "min_programs": COUNT * 3,
        "matched_order": COUNT,
    }


def prior_triples(vocab):
    yield from earlier.earlier_groups(vocab)
    # Include direct development probes and literal requests from service tests.
    for text in json.loads((SOURCE / "category_development.json").read_text()):
        yield audit.members(vocab.topics[m] for m in vocab.topic_pattern.findall(_words(normalize(text))))
    for row in chain(*(load_queries(path) for path in (earlier.TASKS, OLDER_TASKS, OLDER_PRICES))):
        names = set()
        for turn in [*row["setup"], row["probe"]]:
            names.update(turn.get("filters", {}).get("subcategories", []))
            for lang in ("en", "zh"):
                for text in [turn[lang]] if isinstance(turn[lang], str) else turn[lang]:
                    names.update(
                        vocab.topics[m] for m in vocab.topic_pattern.findall(_words(normalize(text)))
                    )
        yield audit.members(names)


def reserve():
    vocab = CatalogVocabulary(load_catalog())
    groups = audit.training_groups(chain(RETENTION.batches(), intent_batches()), vocab)
    all_triples = set(combinations(sorted(k for k, *_ in catalog()), 3))
    unseen = all_triples - audit.combinations_seen(groups[-1], 3)
    earlier_groups = list(prior_triples(vocab))
    pool = unseen - audit.combinations_seen(earlier_groups, 3)
    size = len(pool)
    counts, chosen = Counter(), []
    for _ in range(COUNT):
        group = min(
            pool, key=lambda g: (sum(counts[k] for k in g), hashlib.sha256(" ".join(g).encode()).digest())
        )
        pool.remove(group)
        counts.update(group)
        chosen.append(sorted(group, key=lambda k: hashlib.sha256((k + "/" + group[0]).encode()).digest()))
    return {
        "price_pairs": budgets.reserve(),
        "rank_groups": ranks.reserve(chain(groups[-1], earlier_groups)),
        "possible": len(all_triples),
        "unobserved": len(unseen),
        "eligible": size,
        "triples": chosen,
        "categories": len(counts),
    }


def check_script(row, products):
    active = {}
    for t in [*row["setup"], row["probe"]]:
        tools = t["tools"].split()
        if (tools[0] in {"search_products", "refine_search"}) != ("filters" in t):
            raise ValueError("A search needs exact labels")
        if "filters" in t:
            active = t["filters"]
            if sum(eligible(p, active) for p in products) < 3:
                raise ValueError(f"Insufficient inventory for {active}")
        if t.get("protect", {}) != {k: v for k, v in active.items() if k in ("max_price", "max_inclusive")}:
            raise ValueError("Expected protection on every priced turn")
        if "choose_product" in tools and (
            t.get("priority") not in {"rating", "price"} or not t.get("among")
        ):
            raise ValueError("A choice requires a criterion and candidates")
        if {"compare_products", "get_product_details"}.intersection(tools) and not t.get("select"):
            raise ValueError("An inspection needs product references")
        for key in ("select", "among"):
            ids = t.get(key, [])
            if len(ids) != len(set(ids)) or any(n not in (1, 2, 3) for n in ids):
                raise ValueError("Invalid reference")


def check_group(group, names, i, labels):
    short, long = group[0]["setup"], group[2]["setup"]
    a, b, c = names
    if (
        (len(short) + 1, len(long) + 1) != LENGTHS
        or short != [long[0], long[1], long[-1]]
        or short != group[1]["setup"]
        or long != group[3]["setup"]
        or group[0]["probe"] != group[2]["probe"]
        or group[1]["probe"] != group[3]["probe"]
        or [row["family"] for row in group] != ["restore", "switch"] * 2
        or len({row["contrast"] for row in group}) != 1
    ):
        raise ValueError("Expected identical short and long endings and matched prefixes")
    opening, first, last = (t["filters"] for t in short)
    detours = [t["filters"]["subcategories"][0] for t in long[2:-1] if "filters" in t]
    if (
        opening["subcategories"] != [a]
        or short[0]["tools"] != "search_products"
        or short[1]["tools"] != "refine_search"
        or opening["max_price"] == first["max_price"]
        or {**opening, "max_price": first["max_price"]} != first
        or first["subcategories"] != [a]
        or last["subcategories"] != [b]
        or not first["in_stock"]
        or opening["max_price"] == last["max_price"]
        or first["max_price"] == last["max_price"]
        or group[0]["probe"]["filters"] != first
        or group[1]["probe"]["filters"] != {"subcategories": [c]}
        or len(detours) != 3
        or len({*names, *detours}) != 6
    ):
        raise ValueError(
            "The oldest search must occupy the fourth saved slot, and the new category must be absent"
        )
    followup = None
    for row in group[:2]:
        final = row["probe"]
        operation = {k: v for k, v in final.items() if k not in {"filters", "en", "zh", "protect"}}
        if final["tools"] != "search_products" + ACTIONS[i // 6] or (followup and followup != operation):
            raise ValueError("Expected the same scheduled action for both targets")
        followup = operation
        for j, lang in enumerate(("en", "zh")):
            if len(final[lang]) != 2 or len({normalized(s) for s in final[lang]}) != 2:
                raise ValueError("Expected two phrasings per language")
            for msg in final[lang]:
                pos = 0
                for k in ORDER[i % 6]:
                    term = normalized(labels[names[k]][j])
                    found = normalized(msg).find(term, pos)
                    if found < 0:
                        raise ValueError(f"Unexpected noun order in {msg}")
                    pos = found + len(term)


def wording_mask(vocab, labels):
    """Keep Chinese clauses that the retrieval tokenizer deliberately discards."""
    entities = {zh.casefold(): "_category_" for _, zh in labels.values()}
    entities.update(dict.fromkeys(_ZH_ITEMS, "_category_"))
    for term, value in _ZH.items():
        if vocab.color_pattern.fullmatch(value):
            entities[term] = "_color_"
        elif vocab.brand_pattern.fullmatch(value):
            entities[term] = "_brand_"
    pattern = re.compile("|".join(map(re.escape, sorted(entities, key=len, reverse=True))))

    def mask(text):
        if not HAN.search(text):
            return audit.phrase_form(vocab, normalize(text))
        # The archive retains canonical inputs, including Chinese, without
        # punctuation. Apply exactly the same mapping to both sides.
        text = pattern.sub(lambda m: entities[m[0]], normalized(text.replace("#", "0")))
        return re.sub(r"[一二三四五六七八九十两百千万]+|#", "_amount_", text)

    return mask


def reservation_checks(protocol):
    """Only the wording audit and its presentation changed before sealing."""
    if "audit_revision" not in protocol:
        return
    before = PREVIOUS / "reservation.json"
    change = protocol["audit_revision"]
    if (
        sha(before) != change["reservation"]
        or sha(PREVIOUS / "wording.patch") != change["patch"]
        or sha(OLDER_TASKS) != change["main"]
        or sha(OLDER_PRICES) != change["prices"]
    ):
        raise ValueError("Changed reservation, wording audit or pre-audit inputs")
    original = json.loads(before.read_text())
    files = original.pop("study_sha256")
    altered = {
        f
        for f in files.keys() | protocol["study_sha256"].keys()
        if files.get(f) != protocol["study_sha256"].get(f)
    }
    if altered != {"interruption_protocol.py", "interruption_study.py"} or any(
        protocol[k] != v for k, v in original.items()
    ):
        raise ValueError("The original draw, planner, metrics and baselines must remain frozen")


def validate(protocol):
    rows = load_queries(TASKS)
    products = load_catalog()
    vocab = CatalogVocabulary(products)
    labels = {k: (en, zh) for k, en, zh, *_ in catalog()}
    if len(rows) != 4 * COUNT or len({r["contrast"] for r in rows}) != COUNT:
        raise ValueError("Unexpected number of scripts")
    for i, names in enumerate(protocol["triples"]):
        check_group(rows[4 * i : 4 * i + 4], names, i, labels)
    for row in rows:
        check_script(row, products)

    def compressed(text):
        return audit.phrase_form(vocab, normalize(text))

    mask = wording_mask(vocab, labels)

    # Vary the framing of interruptions across independent shopping lists.
    # Count once per triple, without re-counting its two endings.
    interruptions = [[t for t in row["setup"][2:-1] if "filters" in t] for row in rows[2::4]]
    styles = {}
    for lang in ("en", "zh"):
        counts = []
        for stage in zip(*interruptions, strict=True):
            forms_at_stage = Counter(mask(t[lang]) for t in stage)
            counts.append(len(forms_at_stage))
            if max(forms_at_stage.values()) > 3:
                raise ValueError("Too many repetitions of one interruption wording")
        styles[lang] = counts

    past, ids = parent.prior()
    forms, _ = audit.prior_forms(compressed, {str(p["id"]): p for p in products}, vocab)
    for _, pairs in intent_batches():
        for row, _ in pairs:
            past.add(normalized(row.message))
            forms.add(compressed(row.message))
    for text in json.loads((SOURCE / "category_development.json").read_text()):
        past.add(normalized(text))
        forms.add(compressed(text))
    for path in (ROLES.tasks, SOURCES, parent.TASKS, earlier.TASKS, OLDER_TASKS, OLDER_PRICES):
        previous = load_queries(path)
        ids.update(t["id"] for t in previous)
        for e in expand(previous):
            for turn in e["turns"]:
                past.add(normalized(turn["say"]))
                forms.add(compressed(turn["say"]))
    # Check all raw Chinese inputs, including supervised messages, before
    # the retrieval vocabulary drops most of the conversational context.
    forms.update(mask(text) for text in past if HAN.search(text))
    prices = budgets.validate(protocol, check_script, products)
    supplemental = load_queries(budgets.TASKS)
    positions = ranks.validate(protocol, check_script, products, vocab)
    history = load_queries(ranks.TASKS)
    long_prices = distance.validate(protocol, check_script, products)
    extended = load_queries(distance.TASKS)
    scripts = rows + supplemental + history + extended
    case_ids = {r["id"] for r in scripts}
    if case_ids & ids or len(scripts) != len(case_ids):
        raise ValueError("Repeated case identifier")
    episodes = expand(rows)
    messages = {t["say"] for e in episodes for t in e["turns"]}
    price_cases, rank_cases = expand(supplemental), expand(history)
    extra = price_cases + rank_cases + expand(extended)
    all_messages = messages | {t["say"] for e in extra for t in e["turns"]}
    if repeated := sorted(m for m in all_messages if normalized(m) in past):
        raise ValueError(f"Repeated previous request {repeated[:5]}")
    prompts = {e["turns"][-1]["say"] for e in episodes}
    all_prompts = prompts | {e["turns"][-1]["say"] for e in extra}
    if repeats := sorted(m for m in all_prompts if mask(m) in forms):
        raise ValueError(f"Repeated earlier final wording after entity masking {repeats[:5]}")
    price_prompts = {e["turns"][-1]["say"] for e in price_cases}
    rank_prompts = {e["turns"][-1]["say"] for e in rank_cases}
    if prompts & price_prompts or rank_prompts & (price_prompts | prompts):
        raise ValueError("Repeated final request across studies")
    return {
        **prices,
        **positions,
        **long_prices,
        "distinct_rank_probes": len(rank_prompts),
        "masked_rank_probes": len({mask(m) for m in rank_prompts}),
        "masked_price_probes": len({mask(m) for m in price_prompts}),
        "all_messages": len(all_messages),
        "task_sha256": sha(TASKS),
        "messages": len(messages),
        "previous_forms": len(past),
        "masked_probes": len({mask(m) for m in prompts}),
        "detour_forms": styles,
        "compressed_probe_matches": sum(compressed(t) in forms for t in prompts),
        "compressed_price_matches": sum(compressed(t) in forms for t in price_prompts),
        "distinct_probes": len(prompts),
        "distinct_price_probes": len(price_prompts),
        "fully_masked_new": sum(all(mask(t["say"]) not in forms for t in e["turns"]) for e in episodes),
        "episodes": len(episodes),
        "turns": sum(len(e["turns"]) for e in episodes),
    }
