"""Reserve unseen category triples and check counterfactual histories before any inference."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from itertools import chain, combinations

import numpy as np

from backend.constraints import CatalogVocabulary, _words
from backend.context_policy import CHECKPOINT
from backend.embeddings import load_catalog
from backend.shopping_language import normalize
from scripts import inspect_roles as audit

from . import interruption_protocol as earlier
from . import return_decisions, revisits
from .context_policy_report import ProgramExpected
from .context_protocol import RETENTION, SOURCE, normalized
from .dataset import load_queries
from .eval_agent import eligible
from .generalization import expand, sha
from .intent_examples import intent_batches
from .ownership_examples import owner_batches
from .planner_benchmark import planner_digest
from .policy_examples import catalog
from .train_binding import fingerprint, source_cues, training_data

TASKS = SOURCE / "binding_tasks.jsonl"
DEVELOPMENT = SOURCE / "binding_development.json"
ARCHIVE = SOURCE / "results" / "bindings"
PROTOCOL = ARCHIVE / "protocol.json"
COUNT = 18
LENGTHS = (7, 22)
FAMILIES = ("left", "right", "new", "rank", "saved", "current")
BLOCK = len(FAMILIES) * len(LENGTHS) * 2
ARMS = ("parent", "context", "no-spans", "recent-only")
REPLAYS = {
    **{name: (path, earlier.ARCHIVE / name, cls) for name, (path, _, cls) in earlier.REPLAYS.items()},
    **{
        ("returns" if key == "main" else key): (
            path,
            earlier.ARCHIVE if key == "main" else earlier.ARCHIVE / key,
            ProgramExpected,
        )
        for key, (path, _) in return_decisions.SAMPLES.items()
    },
    "revisits": (revisits.TASKS, revisits.ARCHIVE, ProgramExpected),
}


def signature():
    parent = json.loads(earlier.PROTOCOL.read_bytes())
    weights = earlier.ARCHIVE / "versions" / CHECKPOINT.name
    if sha(weights) != parent["context_sha256"]:
        raise ValueError("Parent checkpoint changed")
    with np.load(weights, allow_pickle=False) as old, np.load(CHECKPOINT, allow_pickle=False) as new:
        if (
            new["span.parent"].item() != sha(weights)
            or new["span.seeds"].tolist() != parent["readout_seeds"]
            or new["owner.seeds"].tolist() != parent["readout_seeds"]
            or new["span.epochs"].item() != new["owner.epochs"].item()
            or any(not np.array_equal(new[k], old[k]) for k in old.files)
        ):
            raise ValueError("The existing readouts must stay frozen")
        examples = int(new["span.examples"])
        key = new["span.training_sha256"].item()
        owners = int(new["owner.examples"])
        owner_key = new["owner.training_sha256"].item()
        epochs = int(new["span.epochs"])
    files = set(parent["study_sha256"]) | {
        "revisits.py",
        "return_decisions.py",
        "binding_protocol.py",
        DEVELOPMENT.name,
        "binding_study.py",
        "branch_replay.py",
        "train_binding.py",
        "ownership_examples.py",
        "results/returns/versions/returns.patch",
        "results/returns/versions/context_policy.npz",
    }
    return {
        **{
            k: parent[k]
            for k in (
                "profile",
                "model",
                "revision",
                "runner_sha256",
                "scorer_sha256",
                "readout_sha256",
                "catalog_sha256",
                "readout_seeds",
            )
            if k in parent
        },
        "code_sha256": {k: sha(SOURCE.parent / k) for k in parent["code_sha256"]},
        "study_sha256": {k: sha(SOURCE / k) for k in sorted(files)},
        "planner_sha256": planner_digest(),
        "context_sha256": sha(CHECKPOINT),
        "span_training_sha256": key,
        "span_examples": examples,
        "owner_examples": owners,
        "owner_training_sha256": owner_key,
        "epochs": epochs,
        "parent": sha(earlier.PROTOCOL),
        "revisit": sha(revisits.PROTOCOL),
        "replays": {k: sha(path) for k, (path, _, _) in REPLAYS.items()},
        "audit": {
            name: sha(SOURCE.parent / "scripts" / name)
            for name in (
                "inspect_roles.py",
                "check_topic_triples.py",
                "replay_filter_release.py",
                "plot_planner.py",
                "inspect_planner.py",
            )
        },
        "arms": list(ARMS),
        "families": list(FAMILIES),
        "lengths": list(LENGTHS),
        "count": COUNT,
    }


def candidates(*, extra_scripts=(), extra_requests=()):
    """Exclude entire previously seen conversations, including unselected mentions."""
    products = load_catalog()
    vocabulary = CatalogVocabulary(products)
    categories = sorted(k for k, *_ in catalog())
    prices = {}
    for key in categories:
        items = [p for p in products if p["subcategory"] == key]
        all_prices = sorted(p["price"] for p in items)
        in_stock = sorted(p["price"] for p in items if p["inventory_status"] == "in_stock")
        prices[key] = (all_prices[2], in_stock[2], all_prices[-1])
    seen = audit.training_groups(chain(RETENTION.batches(), intent_batches(), owner_batches()), vocabulary)[
        -1
    ]
    all_groups = set(combinations(categories, 3))
    unseen = all_groups - audit.combinations_seen(seen, 3)
    pool = unseen - audit.combinations_seen(earlier.prior_triples(vocabulary), 3)
    # Group the new development requests by regression test. Exclude even
    # co-mentions that occurred in different utterances of one test.
    for group in chain(json.loads(DEVELOPMENT.read_text()), extra_requests):
        mentioned = audit.members(
            vocabulary.topics[m]
            for text in group
            for m in vocabulary.topic_pattern.findall(_words(normalize(text)))
        )
        pool.difference_update(combinations(sorted(mentioned), 3))
    # Include the full dialogue, even mentions not selected as filters.
    for source in chain((entry[0] for entry in REPLAYS.values()), extra_scripts):
        for script in load_queries(source):
            mentioned = set()
            for turn in [*script["setup"], script["probe"]]:
                mentioned.update(turn.get("filters", {}).get("subcategories", []))
                for lang in ("en", "zh"):
                    words = turn.get(lang, "")
                    for text in [words] if isinstance(words, str) else words:
                        mentioned.update(
                            vocabulary.topics[m]
                            for m in vocabulary.topic_pattern.findall(_words(normalize(text)))
                        )
            pool.difference_update(combinations(sorted(audit.members(mentioned)), 3))
    return categories, prices, len(all_groups), len(unseen), pool


def reserve():
    categories, prices, possible, unseen, pool = candidates()
    eligible = len(pool)
    groups, spoken, all_types = [], Counter(), Counter()
    for i in range(COUNT):

        def tie(items, index=i):
            return hashlib.sha256(f"binding/{index}/{items}".encode()).digest()

        triple = min(pool, key=lambda t: (sum(spoken[k] for k in t), tie(t)))
        pool.remove(triple)
        spoken.update(triple)
        # Keep the selected triple. Assign its two early searches so the
        # saved and current budgets can actually change which items qualify.
        names = sorted(triple, key=tie)
        pos = variant(i, "saved")
        floor = max(prices[item][1] for item in names[:2])
        if prices[names[pos]][2] < floor + 8:
            names[:2] = reversed(names[:2])
        top = prices[names[pos]][2]
        if top < floor + 8:
            raise ValueError("Not enough distinct feasible ceilings for the two histories")
        extra = sorted(set(categories) - set(triple), key=lambda k: (all_types[k], tie(k)))
        live = next(k for k in extra[2:] if i % 4 < 2 or prices[k][0] < top - 4)
        names.extend([*extra[:2], live])
        groups.append(names)
        all_types.update(names)
    return {
        "groups": groups,
        "possible": possible,
        "unseen": unseen,
        "eligible": eligible,
        "spoken": len(spoken),
        "categories": len(all_types),
    }


def check_training(protocol):
    cues = {}
    for key in ("span", "owner"):
        batches, examples = training_data(owner=key == "owner")
        if (
            len(examples) != protocol[key + "_examples"]
            or fingerprint(examples) != protocol[key + "_training_sha256"]
        ):
            raise ValueError(f"Changed {key} training data")
        if key == "owner":
            cues = {q: positions for q, positions in source_cues(batches).items() if q in examples}
    return {"cue_examples": len(cues), "cue_sha256": fingerprint(cues)}


def prior_text(mask):
    past, forms = revisits.wording()
    texts = [t["say"] for c in expand(load_queries(revisits.TASKS)) for t in c["turns"]]
    texts.extend(chain.from_iterable(json.loads(DEVELOPMENT.read_text())))
    texts.extend(row.message for _, batch in owner_batches() for row, _ in batch)
    past.update(map(normalized, texts))
    forms.update(map(mask, texts))
    return past, forms


def variant(index, family):
    """Both histories keep the same two subjects, action and word order in the final request."""
    if family == "rank":
        # With the active page excluded, the two early searches occupy slots 3 and 4.
        return (2, 1, 1)[index % 3]
    return {"left": 0, "right": 1, "new": index // 6, "saved": index % 2, "current": index % 2}[family]


def mention(text, term, language):
    """Do not treat a word inside 'bring' as a reference to a ring."""
    noun = re.escape(term)
    return re.search(rf"(?<!\w){noun}(?!\w)" if language == "en" else noun, text, re.IGNORECASE)


def check_inspections(turns):
    for turn in turns:
        if "filters" in turn:
            continue
        operation = turn["tools"]
        if operation not in ("get_product_details", "compare_products", "choose_product"):
            raise ValueError("Only product inspections or decisions may separate searches")
        check_operation(turn, operation)


def check_operation(turn, operation):
    counts = {"get_product_details": 1, "compare_products": 2}
    if len(turn.get("select", [])) != counts.get(operation, 0):
        raise ValueError("Check the number of required product references")
    choosing = operation == "choose_product"
    if choosing != ("priority" in turn) or len(turn.get("among", [])) != (2 if choosing else 0):
        raise ValueError("A choice needs two candidates and a criterion")


def matching_edits(first, swapped):
    """The same revision now applies to the other opening category."""
    edit = first[1]
    other = first[2]["filters"]["subcategories"]
    expected = {**edit, "filters": {**edit["filters"], "subcategories": other}}
    return swapped[1] == expected


def check_group(group, names, index, labels):
    if len(group) != BLOCK or len({row["contrast"] for row in group}) != 1:
        raise ValueError("Expected six endings on each of four histories")
    a, b, _, d, e, f = names
    setup, final = {}, {}
    for i, row in enumerate(group):
        history, position = divmod(i, len(FAMILIES))
        length, swap, family = LENGTHS[history // 2], history % 2, FAMILIES[position]
        turns, probe = row["setup"], row["probe"]
        if (
            row["family"] != family
            or len(turns) != length - 1
            or turns != setup.setdefault((length, swap), turns)
        ):
            raise ValueError("The six probes must share the same history")
        slots = [j for j, t in enumerate(turns, 1) if "filters" in t]
        if slots != [1, 2, 3, 4, 5 if length == 7 else 12, length - 1]:
            raise ValueError("Unexpected shopping interruptions")
        check_inspections(turns)
        before = [turns[k - 1] for k in slots]
        if [t["tools"] for t in before] != ["search_products", "refine_search"] + ["search_products"] * 4:
            raise ValueError("Each interruption must be a separate search")
        filters = [t["filters"] for t in before]
        prices = [t["max_price"] for t in filters]
        if len(set(prices)) != 6 or not all(x > 0 for x in prices):
            raise ValueError("The two named searches need distinct price histories")
        if (prices[0] < prices[1]) != (index % 2 == 0):
            raise ValueError("Alternate price increases and decreases")
        high = index % 4 < 2
        if not (prices[-1] > max(prices[1:3]) if high else prices[-1] < min(prices[1:3])):
            raise ValueError("Use a current ceiling above or below both saved ceilings")
        order = (names[swap], names[swap], names[1 - swap], d, e, f)
        for j, (item, price) in enumerate(zip(order, prices, strict=True)):
            if filters[j] != earlier.budgets.filters(item, price, stock=j < 2):
                raise ValueError("Unexpected source or stock requirement")
        if family == "rank":
            target = filters[variant(index, family)]
        else:
            requested = names[variant(index, family)]
            previous = filters[1 if requested == order[0] else 2]
            if family == "new":
                target = {"subcategories": [requested]}
            elif family in {"current", "saved"}:
                source = previous if family == "saved" else filters[-1]
                target = earlier.budgets.filters(requested, source["max_price"], stock=False)
            else:
                target = previous
        if probe["filters"] != target:
            raise ValueError("Incorrect target, stale price or stock transfer")
        # Keep the same operation in each saved/current transfer pair.
        operation = earlier.ACTIONS[(index + min(position, 4)) % 4]
        if probe["tools"] != "search_products" + operation:
            raise ValueError("Uneven follow-up operation assignment")
        check_operation(probe, operation.strip())
        body = {key: value for key, value in probe.items() if key not in ("filters", "protect")}
        if body != final.setdefault(family, body):
            raise ValueError("The same request must be scored against both possible histories")
        if family == "current" and any(
            body.get(k) != final["saved"].get(k) for k in ("select", "among", "priority", "tools")
        ):
            raise ValueError("Changing the source cannot change the follow-up")
        for lang, pos in (("en", 0), ("zh", 1)):
            texts = probe[lang]
            if len(texts) != 2 or len(set(texts)) != 2:
                raise ValueError("Supply two distinct paraphrases per language")
            for text in texts:
                remaining = text
                if family in {"saved", "current"}:
                    if not mention(remaining, labels[requested][pos], lang):
                        raise ValueError("A budget transfer must identify the returning category")
                    continue
                for j in earlier.ORDER[index % 6]:
                    match = mention(remaining, labels[names[j]][pos], lang)
                    if family == "rank":
                        if match:
                            raise ValueError("An ordinal cannot name its target")
                    else:
                        if not match:
                            raise ValueError("Missing or reordered category")
                        remaining = remaining[match.end() :]

    for swap in range(2):
        short, long = (setup[length, swap] for length in LENGTHS)
        if short != [long[i] for i in (0, 1, 2, 3, 11, 20)]:
            raise ValueError("Shortening the history must only omit inspections")
        for i in (0, 2):
            for pos, lang in enumerate(("en", "zh")):
                turn = short[i]
                name = turn["filters"]["subcategories"][0]
                term = labels[name][pos]
                other = labels[b if name == a else a][pos]
                if term not in turn[lang] or turn[lang].replace(term, other) != setup[7, 1 - swap][i][lang]:
                    raise ValueError("Swap the category names without changing the question")
            if {**short[i]["filters"], "subcategories": []} != {
                **setup[7, 1 - swap][i]["filters"],
                "subcategories": [],
            }:
                raise ValueError("The two price histories must be fixed across swaps")
    if not matching_edits(setup[22, 0], setup[22, 1]) or setup[22, 0][3:] != setup[22, 1][3:]:
        raise ValueError("Only the names in turns one and three may change")


def validate(protocol):
    scripts = load_queries(TASKS)
    labels = {k: (en, zh) for k, en, zh, *_ in catalog()}
    if (
        len({row["id"] for row in scripts}) != len(scripts)
        or len(scripts) != BLOCK * COUNT
        or len({row["contrast"] for row in scripts}) != COUNT
        or len(protocol["groups"]) != COUNT
    ):
        raise ValueError("Incomplete or duplicate contrasts")
    for i, names in enumerate(protocol["groups"]):
        check_group(scripts[BLOCK * i : BLOCK * (i + 1)], names, i, labels)
    products = load_catalog()
    for row in scripts:
        earlier.check_script(row, products)
    price_pairs = 0
    for saved, current in zip(
        (s for s in scripts if s["family"] == "saved"),
        (s for s in scripts if s["family"] == "current"),
        strict=True,
    ):
        a, b = (s["probe"]["filters"] for s in (saved, current))
        if saved["setup"] != current["setup"] or not any(
            eligible(p, a) != eligible(p, b) for p in products
        ):
            raise ValueError("Changing the requested budget source must affect catalog eligibility")
        price_pairs += 1
    mask = earlier.wording_mask(CatalogVocabulary(products), labels)
    past, forms = prior_text(mask)
    cases = expand(scripts)
    messages = {t["say"] for c in cases for t in c["turns"]}
    probes = {c["turns"][-1]["say"] for c in cases}
    prefixes = {tuple(t["say"] for t in c["turns"][:-1]) for c in cases}
    if len(prefixes) != COUNT * 2 * len(LENGTHS) * 2:
        raise ValueError("Expected distinct setup texts for each group, language, swap and length")
    if len(probes) != COUNT * len(FAMILIES) * 4:
        raise ValueError("Each group requires its own set of bilingual probes")
    if collisions := sorted(s for s in messages if normalized(s) in past or mask(s) in forms):
        raise ValueError(f"Repeated wording in {len(collisions)} requests: {collisions[:5]}")
    return {
        "task_sha256": sha(TASKS),
        "price_pairs": price_pairs,
        "episodes": len(cases),
        "setups": len(prefixes),
        "requests": len(cases) + sum(map(len, prefixes)),
        "turns": sum(len(c["turns"]) for c in cases),
        "protected": sum(bool(t.get("protect")) for c in cases for t in c["turns"]),
        "prior_messages": len(past),
        "messages": len(messages),
        "endings": len(probes),
        "masked_endings": len(set(map(mask, probes))),
    }
