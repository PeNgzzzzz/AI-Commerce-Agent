"""Freeze category histories in which one intervening return determines what survives."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from contextlib import contextmanager
from itertools import chain, permutations

import numpy as np

from backend.constraints import CatalogVocabulary
from backend.embeddings import load_catalog
from backend.ordinal import CHECKPOINT as ORDINAL
from backend.review import CHECKPOINT as REVIEW

from . import binding_protocol as previous
from .binding_protocol import SOURCE, check_inspections, check_operation, mention
from .context_protocol import normalized
from .dataset import load_queries
from .eval_agent import eligible
from .generalization import expand, sha
from .interruption_protocol import check_script, wording_mask
from .policy_examples import catalog
from .revised_budgets import filters

COUNT = 24
CONTROLS = {"parser": "boundaries"}
ARMS = ("parent", *CONTROLS, "context", "recent-only", "without-message")
LENGTHS = (11, 31)
FAMILIES = ("named", "rank", "saved", "active", "fresh")
ACTIONS = ("", "get_product_details", "compare_products", "choose_product")
BASE_TASKS = SOURCE / "boundary_tasks.jsonl"
BASE_ARCHIVE = SOURCE / "results/boundaries"
BASE_PROTOCOL = BASE_ARCHIVE / "protocol.json"
BRANCHED = {
    "bindings": (previous.TASKS, previous.PROTOCOL),
    "reopens": (SOURCE / "reopen_tasks.jsonl", SOURCE / "results/reopens/protocol.json"),
    "ordinals": (SOURCE / "ordinal_tasks.jsonl", SOURCE / "results/ordinals/protocol.json"),
    "limits": (SOURCE / "limit_tasks.jsonl", SOURCE / "results/limits/protocol.json"),
    "intervals": (SOURCE / "interval_tasks.jsonl", SOURCE / "results/intervals/protocol.json"),
    "reviews": (SOURCE / "review_tasks.jsonl", SOURCE / "results/reviews/protocol.json"),
    "transitions": (SOURCE / "transition_tasks.jsonl", SOURCE / "results/transitions/protocol.json"),
    "boundaries": (BASE_TASKS, BASE_PROTOCOL),
}
REPLAYS = ("boundaries", "chat")
TASKS = SOURCE / "switch_tasks.jsonl"
CHAT_TASKS = SOURCE / "chat_tasks.jsonl"
DEVELOPMENT = tuple(
    SOURCE / f"{name}_development.json"
    for name in ("reopen", "ordinal", "limit", "interval", "review", "transition", "boundary", "switch")
)
ARCHIVE = SOURCE / "results/switches"
PROTOCOL = ARCHIVE / "protocol.json"


@contextmanager
def price_control(tag):
    """Compare the older action model with identical price and availability handling."""
    from scripts.replay_filter_release import supply_inputs

    from .transfer_snapshot import snapshot

    with snapshot(CONTROLS[tag]) as root:
        supply_inputs(SOURCE, root / "eval")
        (root / "scripts").symlink_to(SOURCE.parent / "scripts", target_is_directory=True)
        for name in ("backend/prices.py", "backend/shopping_language.py"):
            shutil.copyfile(SOURCE.parent / name, root / name)

        def run(code, *args):
            return subprocess.run(
                [sys.executable, "-c", code, *args],
                cwd=root,
                check=True,
                env=dict(os.environ, PYTHONPATH=".", PYTHONDONTWRITEBYTECODE="1"),
                stdout=None if args else subprocess.PIPE,
                text=True,
            )

        yield run


def signature():
    earlier = json.loads(previous.PROTOCOL.read_bytes())
    parent = json.loads(BASE_PROTOCOL.read_bytes())
    result = previous.signature()
    result["code_sha256"]["backend/ordinal.py"] = sha(SOURCE.parent / "backend/ordinal.py")
    result["code_sha256"]["backend/review.py"] = sha(SOURCE.parent / "backend/review.py")
    changed = {
        name for name, digest in parent["code_sha256"].items() if digest != result["code_sha256"].get(name)
    }
    if (
        changed
        != {
            "backend/prices.py",
            "backend/shopping_language.py",
            "backend/context_policy.py",
            "backend/review.py",
        }
        or parent["code_sha256"].keys() != result["code_sha256"].keys()
    ):
        raise ValueError(f"Unexpected changes to the earlier service: {changed}")
    digests = {result["planner_sha256"], parent["planner_sha256"]}
    for tag in CONTROLS:
        with price_control(tag) as run:
            digest = run(
                "from eval.planner_benchmark import planner_digest; print(planner_digest())"
            ).stdout.strip()
        result[f"{tag}_sha256"] = digest
        digests.add(digest)
    if len(digests) != len(CONTROLS) + 2:
        raise ValueError("Expected separate builds for all three versions")
    for key in ("context_sha256", "readout_sha256", "runner_sha256", "scorer_sha256", "catalog_sha256"):
        if result[key] != earlier[key] or result[key] != parent[key]:
            raise ValueError(f"The two services must share {key}")
    for name in (
        "reopen_study.py",
        "policy_ablation.py",
        "reopen_protocol.py",
        "train_ordinals.py",
        "train_review.py",
        "review_examples.py",
        "transition_examples.py",
        "source_examples.py",
        "switch_examples.py",
        "results/boundaries/versions/boundaries.patch",
        "results/boundaries/versions/review_policy.npz",
        "results/chat/protocol.json",
        "results/transitions/versions/review_policy.npz",
        "chat_tasks.jsonl",
        "chat_sessions.py",
        "results/chat/design.json",
        "results/chat/versions/design.py.txt",
        "results/transitions/versions/transitions.patch",
        "results/reviews/versions/reviews.patch",
        "results/reviews/versions/review_policy.npz",
        "results/intervals/versions/intervals.patch",
        "ordinal_examples.py",
        *(p.name for p in DEVELOPMENT),
        "results/limits/versions/limits.patch",
        "results/ordinals/versions/ordinals.patch",
        "results/reopens/versions/reopens.patch",
        "results/bindings/versions/bindings.patch",
    ):
        result["study_sha256"][name] = sha(SOURCE / name)
    for name in (
        "replay_bindings.py",
        "replay_reopens.py",
        "replay_ordinals.py",
        "replay_limits.py",
        "replay_intervals.py",
        "replay_reviews.py",
        "replay_transitions.py",
        "replay_boundaries.py",
        "check_topic_replicas.py",
    ):
        result["audit"][name] = sha(SOURCE.parent / "scripts" / name)
    result["ordinal_sha256"] = sha(ORDINAL)
    with np.load(ORDINAL, allow_pickle=False) as data:
        if (
            data["parent"].item() != result["context_sha256"]
            or data["ordinal.seeds"].tolist() != result["readout_seeds"]
        ):
            raise ValueError("Ordinal readout belongs to another model")
        result["ordinal"] = {
            k: data[k].item() for k in ("examples", "training_sha256", "mentions", "epochs")
        }
    if result["ordinal_sha256"] != parent["ordinal_sha256"]:
        raise ValueError("The comparison must retain the frozen ordinal checkpoint")
    reviews = json.loads(BRANCHED["reviews"][1].read_bytes())
    if sha(SOURCE / "results/reviews/versions/review_policy.npz") != reviews["review_sha256"]:
        raise ValueError("Choice checkpoint for the parser control changed")
    result["review_sha256"] = sha(REVIEW)
    archived = BASE_ARCHIVE / "versions/review_policy.npz"
    if sha(archived) != parent["review_sha256"]:
        raise ValueError("Archived decision models changed")
    with np.load(archived, allow_pickle=False) as prior, np.load(REVIEW, allow_pickle=False) as current:
        if any(not np.array_equal(prior[k], current[k]) for k in prior.files):
            raise ValueError("The new model must retain all earlier weights and metadata")
    with np.load(REVIEW, allow_pickle=False) as data:
        if (
            data["parent"].item() != result["ordinal_sha256"]
            or data["review.seeds"].tolist() != result["readout_seeds"]
            or data["noun.seeds"].tolist() != result["readout_seeds"]
            or data["origin.seeds"].tolist() != result["readout_seeds"]
            or data["switch.seeds"].tolist() != result["readout_seeds"]
        ):
            raise ValueError("Review readout belongs to another model")
        result["review"] = {
            k: data[k].item()
            for k in (
                "examples",
                "training_sha256",
                "programs",
                "locations",
                "addresses",
                "targets",
                "target_sha256",
                "origins",
                "origin_sha256",
                "switches",
                "switch_sha256",
                "epochs",
            )
        }
    for name, (path, metadata) in BRANCHED.items():
        result["replays"][name] = sha(path)
        result[name] = sha(metadata)
        if result["replays"][name] != json.loads(metadata.read_bytes())["task_sha256"]:
            raise ValueError(f"Earlier tasks changed for {name}")
    result.update(count=COUNT, arms=list(ARMS), lengths=list(LENGTHS), families=list(FAMILIES))
    return result


def rank(index):
    """Number of category changes after editing the reopened search."""
    return 1 + (index // 2) % 3


def operation(index, family):
    # Every positional return also names a product. The four other
    # tasks each exercise all operations for both targets at each distance.
    if family == "rank":
        return ACTIONS[1 + (index // 6 + index % 2 + rank(index) - 1) % 3]
    return ACTIONS[(index // 6 + index % 2 + rank(index) + FAMILIES.index(family)) % 4]


def choice(index):
    """The same pair is referenced again. Half the groups request a new comparison."""
    pair = list(((1, 2), (3, 1), (2, 3))[index % 3])
    repeat = (index // 2 + index % 2 + index // 12) % 2
    return (
        {"tools": "compare_products", "select": pair},
        {
            "tools": ("compare_products " if repeat else "") + "choose_product",
            "priority": ("price", "rating")[(index // 3) % 2],
            "among": pair,
        },
    )


def order(index):
    """Rotate the named target through all three positions twice per six groups."""
    a = index % 2
    target = (index // 2 + index // 6) % 3
    distractors = [1 - a, 2] if (index // 6) % 2 else [2, 1 - a]
    distractors.insert(target, a)
    return distractors


def reserved_chats():
    """Exclude every prompt and topic combination in the separately frozen conversations."""
    expected = json.loads((SOURCE / "results/chat/design.json").read_bytes())
    if sha(CHAT_TASKS) != expected["task_sha256"]:
        raise ValueError("Changed conversation input")
    return [[t["say"] for t in c["turns"]] for c in load_queries(CHAT_TASKS)]


def reserve():
    from backend.context_policy import named_spans

    from .train_ordinals import dataset, fingerprint

    batches, examples = dataset()
    with np.load(ORDINAL, allow_pickle=False) as weights:
        if (
            len(examples) != int(weights["examples"])
            or fingerprint(examples) != weights["training_sha256"].item()
        ):
            raise ValueError("Ordinal training inputs changed")
        if sum(len(r.roles) for _, batch in batches for r, _ in batch) != int(weights["mentions"]):
            raise ValueError("Ordinal label count changed")
    from .source_examples import dataset as origin_dataset
    from .switch_examples import dataset as switch_dataset
    from .train_review import categories as category_labels
    from .train_review import dataset as review_dataset

    reviews, plans = review_dataset()
    nouns = category_labels(reviews)
    source_batches, origins = origin_dataset()
    switch_batches, switches = switch_dataset()
    with np.load(REVIEW, allow_pickle=False) as data:
        if (
            len(plans) != int(data["examples"])
            or fingerprint(plans) != data["training_sha256"].item()
            or len(nouns) != int(data["targets"])
            or fingerprint(nouns) != data["target_sha256"].item()
            or len(origins) != int(data["origins"])
            or fingerprint(origins) != data["origin_sha256"].item()
            or len(switches) != int(data["switches"])
            or fingerprint(switches) != data["switch_sha256"].item()
            or any(
                sum(label[i] >= 0 for _, label in plans.values()) != int(data[field])
                for i, field in enumerate(("programs", "locations", "addresses"), 1)
            )
        ):
            raise ValueError("Review training inputs changed")
    # Reuse the earlier scheduled and numbered inputs. Audit every new
    # page instruction, including categories named only to put them off.
    requests = [group for path in DEVELOPMENT for group in json.loads(path.read_bytes())]
    requests.extend(reserved_chats())
    products = load_catalog()
    vocabulary = CatalogVocabulary(products)
    # New examples carry a scene label only. Separately enforce that
    # their text cannot supply a category pair or triple.
    if any(
        len(named_spans(row.message, vocabulary)) != int(bool(row.source))
        for _, batch in batches
        for row, _ in batch
    ):
        raise ValueError("Unexpected product mention in ordinal training")
    requests.extend([row.message] for _, batch in batches for row, _ in batch)
    for tag, batch in source_batches:
        if tag == "sources":
            for row, _ in batch:
                if len(named_spans(row.message, vocabulary)) != 1:
                    raise ValueError("A budget contrast needs exactly one category")
                requests.append([row.message])
    for _, batch in switch_batches:
        for row, _ in batch:
            count = len(named_spans(row.message, vocabulary))
            if count != int(row.transition not in ("current", "next")):
                raise ValueError("A switch training row must have one named target or a page operation")
            requests.append([row.message])
    for name, batch in reviews:
        if name in {"scheduled", "ordinals"}:
            continue
        for row, _ in batch:
            count = len(named_spans(row.message, vocabulary))
            allowed = (3,) if row.target else (0, 1)
            if count not in allowed:
                raise ValueError(f"Unexpected article count in {name}: {row.message}")
            requests.append([row.message])
    categories, prices, possible, unseen, pool = previous.candidates(
        extra_scripts=tuple(path for path, _ in BRANCHED.values()), extra_requests=requests
    )
    highest = {
        name: max(
            p["price"] for p in products if p["subcategory"] == name and p["inventory_status"] == "in_stock"
        )
        for name in categories
    }

    def limits(a, b):
        return int(max(prices[a][1], prices[b][1])), int(min(highest[a], highest[b]))

    # Each of the first two stock-constrained searches needs two feasible
    # ceilings which actually admit different products. The same price edit
    # must work whichever of the two is reopened.
    choices = {
        triple: [(a, b, c) for a, b, c in permutations(triple) if limits(a, b)[0] + 6 < limits(a, b)[1]]
        for triple in pool
    }
    choices = {t: orders for t, orders in choices.items() if orders}
    available = len(choices)
    groups, spoken, used = [], Counter(), Counter()
    for i in range(COUNT):

        def tie(key, i=i):
            return hashlib.sha256(f"switches/{i}/{key}".encode()).digest()

        triple = min(choices, key=lambda t: (sum(spoken[k] for k in t), tie(t)))
        a, b, c = min(choices.pop(triple), key=tie)
        lo, _ = limits(a, b)
        hi = int(max(prices[a][2], prices[b][2]))
        rest = sorted(set(categories) - set(triple), key=lambda k: (used[k], tie(k)))
        d, e = rest[:2]
        increasing = (i // 6 + i % 2) % 2 == 0
        f = next(k for k in rest[2:] if not increasing or prices[k][0] <= lo + 3)
        first, second, changed, active = (
            (lo, lo + 1, hi, lo + 3) if increasing else (hi, hi + 1, lo + 1, max(hi + 3, int(prices[f][0])))
        )
        names = [a, b, c, d, e, f]
        caps = [
            first,
            second,
            *(int(prices[k][0]) + 3 + (i + j) % 7 for j, k in enumerate((c, d, e))),
            active,
        ]
        # Keep the same three names and the same destination. A new
        # explicit budget must differ from both prior searches and edits.
        lower = int(prices[names[i % 2]][0])
        fresh = next(k for k in range(lower + 2, lower + 12) if k not in {*caps, changed})
        groups.append({"names": names, "caps": caps, "revised": changed, "fresh": fresh})
        spoken.update(triple)
        used.update(names)
    return {
        "groups": groups,
        "possible": possible,
        "unseen": unseen,
        "eligible": len(pool),
        "feasible": available,
        "spoken": len(spoken),
        "categories": len(used),
    }


def schedule(group, index, returned):
    """Derive the entire search ledger from the reserved prices and the sole change of name."""
    names = group["names"]
    sequence = [
        filters(k, cap, stock=j < 2) for j, (k, cap) in enumerate(zip(names, group["caps"], strict=True))
    ]
    pos = len(names) - rank(index)
    selected = sequence[returned]
    sequence[pos:pos] = [selected, {**selected, "max_price": group["revised"]}]
    return pos, sequence


def expected(group, index, returned, family):
    if family == "fresh":
        return filters(group["names"][index % 2], group["fresh"], stock=False)
    if family == "rank":
        selected = returned
    else:
        selected = index % 2 if family == "named" else 1 - index % 2
        if selected != returned and family != "active":
            return None
    price = group["caps"][-1] if family == "active" else group["revised"]
    return filters(group["names"][selected], price, stock=family in ("rank", "named"))


def check_probe(probe, group, index, returned, family, labels):
    target = expected(group, index, returned, family)
    if target is None:
        if probe.get("pending") != "topic" or probe["tools"] != "ask_clarification" or "filters" in probe:
            raise ValueError("A missing saved search must require clarification")
        check_operation(probe, "")
    else:
        action = operation(index, family)
        if probe.get("filters") != target or probe["tools"].split() != ["search_products", *action.split()]:
            raise ValueError("Wrong target, price source or follow-up")
        check_operation(probe, action)
    for j, lang in enumerate(("en", "zh")):
        if not isinstance(probe[lang], list) or len(probe[lang]) != 2:
            raise ValueError("Provide two phrasings for each language")
        for text in probe[lang]:
            if family in {"named", "fresh"}:
                if family == "fresh":
                    amounts = re.findall(r"\$(\d+)" if lang == "en" else r"(\d+)美元", text)
                    if amounts != [str(group["fresh"])]:
                        raise ValueError("New limit missing or wrong")
                start = 0
                for pos in order(index):
                    word = labels[group["names"][pos]][j]
                    match = mention(text[start:], word, lang)
                    if not match:
                        raise ValueError(f"Wrong category order in {text}")
                    start += match.end()
            elif family != "rank" and not mention(text, labels[group["names"][1 - index % 2]][j], lang):
                raise ValueError(f"Missing transfer target in {text}")


def check_group(rows, group, i, labels):
    setups = {}
    queries = {}
    named = {}
    for row, (length, returned, family) in zip(rows, combinations_for_group(), strict=True):
        stable = f"return-{i + 1:02}"
        if (
            row["contrast"] != stable
            or row["id"] != f"{stable}-{length}-{returned}-{family}"
            or row["family"] != family
            or len(row["setup"]) != length - 1
        ):
            raise ValueError("Incorrect layout or duplicate task")
        steps = row["setup"]
        probe = row["probe"]
        if steps != setups.setdefault((length, returned), steps):
            raise ValueError("Endings must share the complete setup")
        if any(probe[lang] != queries.setdefault((family, lang), probe[lang]) for lang in ("en", "zh")):
            raise ValueError("Only an earlier name may change, never the last request")
        check_probe(probe, group, i, returned, family, labels)
        if family == "named":
            named[length, returned] = probe
        if family == "fresh" and returned == i % 2:
            restore = named[length, returned]
            if any(probe.get(k) != restore.get(k) for k in ("tools", "select", "among", "priority")):
                raise ValueError("Only the filter instruction may change the requested action")

    for length in LENGTHS:
        for which in (0, 1):
            pos, ledger = schedule(group, i, which)
            setup = setups[length, which]
            for step, expected_step in zip(setup[-2:], choice(i), strict=True):
                if {k: v for k, v in step.items() if k not in {"en", "zh", "protect"}} != expected_step:
                    raise ValueError("The choice must refer to the same pair with the scheduled review")
            searches = [t for t in setup[:-2] if "filters" in t]
            if (
                searches + setup[-2:] != setups[LENGTHS[0], which]
                or setup[: pos + 2] != searches[: pos + 2]
            ):
                raise ValueError("Insert inspections only after the edit and preserve the searches")
            if [s["filters"] for s in searches] != ledger:
                raise ValueError("Wrong history, inventory or price revision")
            for j, t in enumerate(searches):
                if t["tools"] != ("refine_search" if j == pos + 1 else "search_products"):
                    raise ValueError("A price change must update the reopened search")
            check_inspections(setup[:-2])
            if length == LENGTHS[-1]:
                inspections = Counter(t["tools"] for t in setup[:-2] if "filters" not in t)
                if min(inspections[k] for k in ACTIONS[1:]) < 3:
                    raise ValueError("Long histories require decisions, comparisons and inspections")
        for j, (x, y) in enumerate(zip(setups[length, 0], setups[length, 1], strict=True)):
            for k, lang in enumerate(("en", "zh")):
                if not isinstance(x[lang], str) or not isinstance(y[lang], str):
                    raise TypeError("Share one setup per language and history")
                if j == pos:
                    a, b = (labels[name][k] for name in group["names"][:2])
                    if (
                        not mention(x[lang], a, lang)
                        or not mention(y[lang], b, lang)
                        or x[lang].replace(a, "_") != y[lang].replace(b, "_")
                    ):
                        raise ValueError("The intervention must change only the category name")
                elif x[lang] != y[lang]:
                    raise ValueError("Detected additional wording change")
            if j not in (pos, pos + 1) and x != y:
                raise ValueError("Inspections and other searches must keep identical labels")


def combinations_for_group():
    for length in LENGTHS:
        for returned in (0, 1):
            for family in FAMILIES:
                yield length, returned, family


def coordinates(text, language):
    """Independent annotation check, without invoking the planner's position parser."""
    words = ("first", "second", "third") if language == "en" else ("第一", "第二", "第三")
    pattern = r"\b(?:first|second|third)\b|\d+" if language == "en" else r"第[一二三]|\d+"
    raw = re.findall(pattern, text.casefold())
    return [(int(x), True) if x.isdecimal() else (words.index(x) + 1, False) for x in raw]


def check_addresses(probe, index):
    slot = rank(index)
    cards = probe.get("select", probe.get("among", []))
    if cards and ((slot in cards) != (index % 2 == 0) or len(set(cards)) != len(cards)):
        raise ValueError("Wrong overlap between product and search coordinates")
    for lang in ("en", "zh"):
        for version, text in enumerate(probe[lang]):
            # Balance both orders and use the same notation for the saved
            # search and cards. A digit-versus-word shortcut cannot separate them.
            digits = bool((index // 6 + version) % 2)
            values = [*cards, slot] if version else [slot, *cards]
            if coordinates(text, lang) != [(n, digits) for n in values]:
                raise ValueError(f"Unmatched order or notation of coordinates in {text}")


def validate(protocol):
    products = load_catalog()
    labels = {k: (en, zh) for k, en, zh, *_ in catalog()}
    rows = load_queries(TASKS)
    width = len(list(combinations_for_group()))
    if len(rows) != width * COUNT or len(protocol["groups"]) != COUNT:
        raise ValueError("Incomplete sample")
    for i, group in enumerate(protocol["groups"]):
        subset = rows[i * width : (i + 1) * width]
        check_group(subset, group, i, labels)
        check_addresses(next(row["probe"] for row in subset if row["family"] == "rank"), i)
        for which in (0, 1):
            pos, ledger = schedule(group, i, which)
            if not any(eligible(p, ledger[pos]) != eligible(p, ledger[pos + 1]) for p in products):
                raise ValueError("Editing either search must change its eligible inventory")
        visible = 1 - i % 2
        a, b = (expected(group, i, visible, f) for f in ("saved", "active"))
        if not any(eligible(p, a) != eligible(p, b) for p in products):
            raise ValueError("Price donors must affect eligibility")
    for row in rows:
        # ProgramExpected checks both intermediate comparison positions
        # and the single winning card. Its "select" denotes the final
        # selection, so only the inventory checker needs the compared pair.
        steps = [
            {**t, "select": t["among"]} if t["tools"] == "compare_products choose_product" else t
            for t in row["setup"]
        ]
        check_script({**row, "setup": steps}, products)
    mask = wording_mask(CatalogVocabulary(products), labels)
    past, forms = previous.prior_text(mask)
    from .ordinal_examples import training_data

    additions = [
        t["say"] for src, _ in BRANCHED.values() for c in expand(load_queries(src)) for t in c["turns"]
    ]
    additions.extend(chain.from_iterable(reserved_chats()))
    for data in DEVELOPMENT:
        additions.extend(chain.from_iterable(json.loads(data.read_text())))
    from .review_examples import contrasts, prior_comparisons, step_pairs
    from .source_examples import contrasts as origin_pairs
    from .switch_examples import examples as switch_pairs
    from .transition_examples import transition_batches

    additions.extend(row.message for _, batch in transition_batches() for row, _ in batch)
    additions.extend(row.message for row in training_data())
    additions.extend(row.message for row in origin_pairs())
    additions.extend(row.message for row in switch_pairs())
    additions.extend(row.message for row in chain(contrasts(), step_pairs(), prior_comparisons()))
    past.update(map(normalized, additions))
    forms.update(map(mask, additions))
    cases = expand(rows)
    messages = {t["say"] for c in cases for t in c["turns"]}
    probes = {c["turns"][-1]["say"] for c in cases}
    prefixes = {tuple(t["say"] for t in c["turns"][:-1]) for c in cases}
    if len(prefixes) != COUNT * 2 * len(LENGTHS) * 2:
        raise ValueError("Expected distinct histories")
    if collisions := sorted(s for s in messages if normalized(s) in past or mask(s) in forms):
        raise ValueError(f"Repeated wording in {len(collisions)} requests: {collisions[:5]}")
    # A single repeated choice in many groups can make one misread
    # phrase look like many independent failures. Keep each setup
    # expression and each ending inside one category group.
    owners = {}
    for row in rows:
        for item in [*row["setup"], row["probe"]]:
            for lang in ("en", "zh"):
                expressions = [item[lang]] if isinstance(item[lang], str) else item[lang]
                for text in expressions:
                    key = mask(text)
                    if owners.setdefault(key, row["contrast"]) != row["contrast"]:
                        raise ValueError(f"Same masked request in two groups: {text}")
    masked = len(set(map(mask, probes)))
    if masked != COUNT * len(FAMILIES) * 4 or masked != len(probes):
        raise ValueError(f"Need distinct endings after masking, found {masked}")
    return {
        "task_sha256": sha(TASKS),
        "episodes": len(cases),
        "setups": len(prefixes),
        "requests": len(cases) + sum(map(len, prefixes)),
        "turns": sum(len(c["turns"]) for c in cases),
        "protected": sum(bool(t.get("protect")) for c in cases for t in c["turns"]),
        "prior_messages": len(past),
        "messages": len(messages),
        "endings": len(probes),
        "masked_endings": masked,
    }
