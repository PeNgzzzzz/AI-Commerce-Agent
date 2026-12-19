"""Freeze the model before authoring the bilingual follow-up and validate it before inference."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from backend.config import get_settings
from backend.context_policy import CHECKPOINT
from backend.qwen_policy import WEIGHTS

from .dataset import load_queries
from .generalization import expand, sha
from .train_context import curriculum, digest
from .transfer_protocol import (
    ROOT,
    canonical,
    fingerprints,
    prior_inputs,
    validate_tasks,
)
from .transfer_report import FINAL, SUITES

SOURCE = Path(__file__).resolve().parent
ROUTING_TASKS = SOURCE / "topics_routing.jsonl"
THREE_TYPES = SOURCE / "retention_routing.jsonl"
TASKS = SOURCE / "context_tasks.jsonl"
ARCHIVE = SOURCE / "results" / "context"
PROTOCOL = ARCHIVE / "protocol.json"
ARTIFACT = ROOT / "backend" / ".artifacts" / "eval" / "context"
FAMILIES = {
    "priority": 8,
    "dialogue": 8,
    "reference": 8,
    "compound": 8,
    "revision": 8,
    "limits": 8,
    "recovery": 8,
    "indirect": 8,
    "contrast": 24,
    "chain": 16,
}
ARMS = ("previous", "previous-heads", "context", "without-history", "scene-only")
# Counts refer to goals, before crossing two languages and two endings.
# Twelve turns put the first request outside the ten-turn transcript buffer.
TOPIC_MINIMUMS = {
    "Category change": 40,
    "Return to a category": 16,
    "5+ turns": 48,
    "7+ turns": 24,
    "12+ turns": 8,
    "5+ turns and category change": 20,
    "5+ turns within one category": 16,
}
# At least as many goals in every long-session slice as in the previous study.
RETENTION_MINIMUMS = {
    "Category change": 57,
    "Return to a category": 24,
    "5+ turns": 61,
    "7+ turns": 35,
    "12+ turns": 13,
    "5+ turns and category change": 36,
    "5+ turns within one category": 25,
}


def topic_path(turns):
    """Indices and types at the beginning of each disjoint category."""
    previous = frozenset()
    for i, turn in enumerate(turns):
        names = frozenset(turn.get("filters", {}).get("subcategories", ()))
        if names and names.isdisjoint(previous):
            yield i, names
            previous = names


def topic_groups(turns):
    """Determine overlapping groups from expected filters and length alone."""
    path = [names for _, names in topic_path(turns)]
    if len(path) > 1:
        yield "Category change"
    if len(path) > len(set(path)):
        yield "Return to a category"
    for length in (5, 7, 12):
        if len(turns) >= length:
            yield f"{length}+ turns"
    if len(turns) >= 5 and path:
        yield "5+ turns and category change" if len(path) > 1 else "5+ turns within one category"


@dataclass(frozen=True)
class Study:
    """All samples use the same response oracle, families and disjointness checks."""

    name: str

    @property
    def tasks(self):
        if self.name == "roles":
            return SOURCE / "role_contrasts.jsonl"
        return SOURCE / f"{self.name}_tasks.jsonl"

    @property
    def archive(self):
        return SOURCE / "results" / self.name

    @property
    def routing(self):
        return THREE_TYPES if self.retention else ROUTING_TASKS

    @property
    def protocol(self):
        return self.archive / "protocol.json"

    @property
    def arms(self):
        if self.planning:
            prior = STUDIES[STUDIES.index(self) - 1]
            baseline = next(key for key, source in BASELINES.items() if source == prior)
            adapter = next(key for key, source in ADAPTERS.items() if source == prior)
            controls = ("recent-only",) if self.topics else ()
            # Retain a direct comparison with the service before topic memory.
            earlier = ("sixth-context",) if self.retention else ()
            return ("previous", baseline, *earlier, adapter, *ARMS[2:], *controls)
        if self.name == "followup":
            return ("previous", "first-context", *ARMS[1:])
        return ARMS

    @property
    def expanded(self):
        return self.name != "context"

    @property
    def planning(self):
        return self.name == "planning" or self.handoff

    @property
    def handoff(self):
        return self.name == "handoff" or self.grounding

    @property
    def grounding(self):
        return self.name == "grounding" or self.continuity

    @property
    def continuity(self):
        return self.name == "continuity" or self.topics

    @property
    def topics(self):
        return self.name == "topics" or self.retention

    @property
    def retention(self):
        return self.name == "retention"

    @property
    def minimums(self):
        return RETENTION_MINIMUMS if self.retention else TOPIC_MINIMUMS

    def batches(self):
        return curriculum(
            expanded=self.expanded,
            planning=self.planning,
            handoff=self.handoff,
            grounding=self.grounding,
            continuity=self.continuity,
            topics=self.topics,
            retention=self.retention,
        )


INITIAL = Study("context")
FOLLOWUP = Study("followup")
PLANNING = Study("planning")
HANDOFF = Study("handoff")
GROUNDING = Study("grounding")
CONTINUITY = Study("continuity")
TOPICS = Study("topics")
RETENTION = Study("retention")
ROLES = Study("roles")
FILTERS = Study("filters")
INTERRUPTIONS = Study("interruptions")
STUDIES = (INITIAL, FOLLOWUP, PLANNING, HANDOFF, GROUNDING, CONTINUITY, TOPICS, RETENTION)
BASELINES = {
    "first-context": INITIAL,
    "second-context": FOLLOWUP,
    "third-context": PLANNING,
    "fourth-context": HANDOFF,
    "fifth-context": GROUNDING,
    "sixth-context": CONTINUITY,
    "seventh-context": TOPICS,
    "eighth-context": RETENTION,
    "ninth-context": ROLES,
    "tenth-context": FILTERS,
    "eleventh-context": INTERRUPTIONS,
}
ADAPTERS = {key.replace("-context", "-heads"): study for key, study in BASELINES.items() if study.expanded}


def select_study(parser):
    choices = parser.add_mutually_exclusive_group()
    for study in STUDIES[1:]:
        choices.add_argument("--" + study.name, action="store_const", const=study, dest="study")
    args = parser.parse_args()
    return args, args.study or INITIAL


SOURCES = (
    "context_policy_report.py",
    "context_protocol.py",
    "context_examples.py",
    "context_development.json",
    "train_context.py",
    "context_study.py",
    "context_regression.py",
    "policy_regression.py",
    "transfer_report.py",
    "transfer_snapshot.py",
    "generalization_report.py",
    "results/transfer/versions/final.patch",
)


def previous():
    return json.loads((FINAL / "protocol.json").read_text())


def signatures(study=INITIAL):
    result = fingerprints()
    settings = get_settings()
    rows = list(study.batches())
    with np.load(CHECKPOINT, allow_pickle=False) as weights:
        count = sum(len(batch) for _, batch in rows)
        if (
            digest(rows) != str(weights["training_sha256"].item())
            or count != weights["examples"].item()
            or weights["base"].item() != sha(WEIGHTS)
        ):
            raise ValueError("The context checkpoint and its training data disagree")
        result.update(
            context_examples=count,
            context_training_sha256=weights["training_sha256"].item(),
            epochs=int(weights["epochs"]),
            seed=int(weights["seed"]),
        )
        if study.retention:
            result["readout_seeds"] = weights["seeds"].tolist()
    files = list(SOURCES)
    # Each new sample depends on the complete earlier chain of training
    # generators, frozen requests, code deltas and prediction checkpoints.
    for current, earlier in zip(STUDIES[1 : STUDIES.index(study) + 1], STUDIES):
        prefix = f"results/{earlier.name}/versions"
        files.extend(
            (
                f"{current.name}_examples.py",
                f"{prefix}/{earlier.name}.patch",
                f"{prefix}/context_policy.npz",
            )
        )
        key = "initial" if earlier == INITIAL else earlier.name
        result[key + "_sha256"] = sha(earlier.tasks)
        result[key + "_protocol_sha256"] = sha(earlier.protocol)
    if study.planning:
        files.append("context_tokens.py")
    if study.handoff:
        files.extend(("planning_ablation.py", "planning_combinations.py", "policy_ablation.py"))
    if study.topics:
        files.extend(("topics_development.json", "topic_routing.py"))
        result["minimum_goals"] = study.minimums
    if study == TOPICS:
        result["routing_pairs"] = 8
    if study.retention:
        files.extend((ROUTING_TASKS.name, "service.py"))
        result["routing_pairs"] = 12
    result.update(
        arms=list(study.arms),
        previous_sha256=previous()["planner_sha256"],
        context_sha256=sha(CHECKPOINT),
        ranker_sha256=sha(settings.ltr_model_dir / "model.txt"),
        engine=settings.vector_engine,
        clip=settings.clip_model_name,
        study_sha256={file: sha(SOURCE / file) for file in files},
        earlier_sha256={source.name: sha(source) for source, *_ in SUITES.values()},
        planned_families=FAMILIES,
    )
    return result


def normalized(text):
    return re.sub(r"\d+", "#", canonical(text))


def validate_routing(prior, ids):
    """Matched single-item transfers and genuine two-item shopping lists."""
    from backend.embeddings import load_catalog

    rows = load_queries(ROUTING_TASKS)
    if (
        len(rows) != 16
        or len({t["id"] for t in rows} - ids) != 16
        or len({t["contrast"] for t in rows}) != 8
    ):
        raise ValueError("Expected eight fresh pairs")
    catalog = load_catalog()
    seen = set()
    for group in (rows[::2], rows[1::2]):
        validate_tasks(group, expanded=True)
    for single, both in zip(rows[::2], rows[1::2], strict=True):
        if (
            single["contrast"] != both["contrast"]
            or len(single["setup"]) != 1
            or single["setup"] != both["setup"]
        ):
            raise ValueError("Routing histories must match")
        start = single["setup"][0]
        left, right = single["probe"], both["probe"]
        types = [*start["filters"]["subcategories"], *left["filters"]["subcategories"]]
        source, retained = (
            {k: v for k, v in row["filters"].items() if k != "subcategories"} for row in (start, left)
        )
        if (
            (single["family"], both["family"]) != ("transfer", "bundle")
            or start["tools"] != "search_products"
            or left["tools"] != "search_products"
            or len(types) != 2
            or len(set(types)) != 2
            or not retained
            or source == retained
            or any(source.get(k) != v for k, v in retained.items())
            or set(right["items"]) != set(types)
            or len(right["items"]) != 2
            or right["filters"]
            or right["tools"] != "plan_bundle search_candidates optimize_bundle"
        ):
            raise ValueError("Invalid routing contrast")
        low = sum(
            min(
                p["price"]
                for p in catalog
                if p["subcategory"] == name and p["inventory_status"] == "in_stock"
            )
            for name in types
        )
        if low > right["total_cap"]:
            raise ValueError("Infeasible bundle")
        for lang in ("en", "zh"):
            for phrase in (start[lang], *left[lang], *right[lang]):
                key = normalized(phrase)
                if key in prior or key in seen:
                    raise ValueError(f"Repeated routing phrase {phrase!r}")
                seen.add(key)
    return {"routing_sha256": sha(ROUTING_TASKS), "routing_messages": len(seen)}


def validate_three_types(prior, ids, *, source=THREE_TYPES, extended=False):
    """Match a single target against buying all three types in the same mention order."""
    from backend.embeddings import load_catalog

    from .policy_examples import catalog as lexicon

    rows = load_queries(source)
    count = 24 if extended else 12
    if (
        len(rows) != count * 2
        or len({t["id"] for t in rows} - ids) != len(rows)
        or len({t["contrast"] for t in rows}) != count
    ):
        raise ValueError(f"Expected {count} fresh three-category contrasts")
    for group in (rows[::2], rows[1::2]):
        validate_tasks(group, expanded=True)
    catalog = load_catalog()
    # Use literal catalog names. Running the service's parser here could
    # select tasks based on its ability to interpret them before the test.
    labels = {key: {"en": en, "zh": zh} for key, en, zh, *_ in lexicon()}
    seen, triples = set(), set()
    counts = Counter()
    roles = ("first", "middle", "last")
    lengths = (1, 2, 5, 12) if extended else (1, 2)
    if extended:
        triples.update(frozenset(t["probe"]["items"]) for t in load_queries(THREE_TYPES)[1::2])
    for single, bundle in zip(rows[::2], rows[1::2], strict=True):
        setup = single["setup"]
        left, right = single["probe"], bundle["probe"]
        items = right["items"]
        if (
            single["contrast"] != bundle["contrast"]
            or setup != bundle["setup"]
            or len(setup) not in lengths
            or any(t["tools"] != "search_products" for t in setup[:2])
            or (not extended and set(items) & set(setup[-1]["filters"]["subcategories"]))
            or len(items) != 3
            or len(set(items)) != 3
            or frozenset(items) in triples
            or single["family"] not in roles
            or left["filters"]["subcategories"] != [items[roles.index(single["family"])]]
            or (len(setup) in (2, 12) and left["filters"] != setup[0]["filters"])
            or left["tools"] != "search_products"
            or bundle["family"] != "bundle"
            or right["filters"]
            or right["tools"] != "plan_bundle search_candidates optimize_bundle"
        ):
            raise ValueError(f"Invalid contrast in {single['id']}")
        active = next(t["filters"]["subcategories"] for t in reversed(setup) if "filters" in t)
        if extended:
            if set(active) & set(left["filters"]["subcategories"]):
                raise ValueError("The target must be different from the current search")
            if len(setup) in (1, 5):
                if any(
                    t.get("filters", {}).get("subcategories") == left["filters"]["subcategories"]
                    for t in setup
                ):
                    raise ValueError("A new category must be absent from the history")
            elif not set(left["filters"]).difference({"subcategories"}):
                raise ValueError("The return must recover an observable earlier filter")
            counts[single["family"], len(setup), bool(set(items) & set(active))] += 1
        counts[single["family"], len(setup)] += 1
        triples.add(frozenset(items))
        low = sum(
            min(
                p["price"]
                for p in catalog
                if p["subcategory"] == name and p["inventory_status"] == "in_stock"
            )
            for name in items
        )
        if low > right["total_cap"]:
            raise ValueError("Infeasible bundle")
        for lang in ("en", "zh"):
            words = [*left[lang], *right[lang]]
            for word in words:
                normalized_text = canonical(word)
                pos = [normalized_text.find(canonical(labels[key][lang])) for key in items]
                if not 0 <= pos[0] < pos[1] < pos[2]:
                    raise ValueError(f"Unmatched mention order in {single['id']} {lang}")
            for phrase in [*(t[lang] for t in setup), *words]:
                key = normalized(phrase)
                if key in prior or key in seen:
                    raise ValueError(f"Repeated routing phrase {phrase!r}")
                seen.add(key)
    for role in roles:
        for length in lengths:
            if counts[role, length] != 2 or (
                extended and any(counts[role, length, active] != 1 for active in (True, False))
            ):
                raise ValueError(f"Unbalanced category contexts for {role}, length {length}")
    return {"routing_sha256": sha(source), "routing_messages": len(seen)}


def validate(tasks, *, recorded_photos=None, study=INITIAL):
    """No calls to the planner or ranker. Each contrast contains two histories for one identical probe."""
    if Counter(t["family"] for t in tasks) != FAMILIES or len({t["id"] for t in tasks}) != len(tasks):
        raise ValueError("Unexpected family distribution or duplicate goal")
    earlier = [r for source, *_ in SUITES.values() for r in load_queries(source)]
    for prior_study in STUDIES[: STUDIES.index(study)]:
        earlier.extend(load_queries(prior_study.tasks))
    if study.retention:
        earlier.extend(load_queries(ROUTING_TASKS))
    if {r["id"] for r in earlier} & {t["id"] for t in tasks}:
        raise ValueError("Repeated earlier goal")
    # Members of a contrast share the exact final utterance by construction.
    # All other normalized messages must be fresh.
    paired = {}
    for t in tasks:
        if t["family"] == "contrast":
            paired.setdefault(t["contrast"], []).append(t)
        elif "contrast" in t:
            raise ValueError("Unexpected repeated-message group")
    if set(paired) & {t["id"] for t in tasks}:
        raise ValueError("A pair name cannot also be a task ID")
    for key, group in paired.items():
        if len(group) != 2 or not all(t["setup"] for t in group) or group[0]["setup"] == group[1]["setup"]:
            raise ValueError(f"Missing distinct histories for {key}")
        left, right = (t["probe"] for t in group)
        if any(left[k] != right[k] for k in ("en", "zh")) or left == right:
            raise ValueError(f"Contrast {key} requires identical wording and distinct labels")
    right_ids = {b["id"] for a, b in paired.values()}
    for side in (False, True):
        validate_tasks([t for t in tasks if (t["id"] in right_ids) == side], expanded=True)
    prior, photos = prior_inputs()
    prior.update(json.loads((SOURCE / "context_development.json").read_text()))
    if study.topics:
        prior.update(json.loads((SOURCE / "topics_development.json").read_text()))
    prior.update(row.message for _, batch in study.batches() for row, ctx in batch)
    for case in expand(earlier):
        for turn in case["turns"]:
            if "say" in turn:
                prior.add(turn["say"])
            if "photo" in turn:
                photos.add(str(turn["photo"]))
    old = {normalized(m) for m in prior}
    seen = {}
    pictures = {}
    for task in tasks:
        group = task.get("contrast", task["id"])
        probe = task["probe"]
        if task["family"] == "chain" and len(probe["tools"].split()) < 3:
            raise ValueError(f"Short compound request {group}")
        for index, turn in enumerate([*task["setup"], probe]):
            if "photo" in turn:
                pid = turn["photo"]
                path = ROOT / "dataset" / "images" / (pid + ".jpg")
                # Regrading public response records needs only the bundled
                # catalog. Live runs always require the original image bytes.
                if path.is_file() or recorded_photos is None:
                    photo = sha(path)
                else:
                    photo = recorded_photos[pid]
                if pid in photos or photo in pictures.values():
                    raise ValueError(f"Duplicate photo for {group}")
                pictures[pid] = photo
            tools = turn["tools"].split()
            if ("choose_product" in tools) != ("priority" in turn):
                raise ValueError(f"Missing or spurious choice in {group}")
            if "priority" in turn and len(turn.get("among", [])) < 2:
                raise ValueError(f"Missing candidate subset in {group}")
            if turn.get("refer") not in {None, "winner", "other"}:
                raise ValueError(f"Invalid dynamic reference in {group}")
            if "refer" in turn and ("select" in turn or tools != ["get_product_details"]):
                raise ValueError(f"Invalid reference labels in {group}")
            if "get_product_details" in tools and not (
                "select" in turn or "refer" in turn or "priority" in turn
            ):
                raise ValueError(f"Missing target in {group}")
            if "compare_products" in tools and not ("select" in turn or "priority" in turn):
                raise ValueError(f"Missing comparison group in {group}")
            for lang in ("en", "zh"):
                words = turn.get(lang, [])
                for i, s in enumerate(words if isinstance(words, list) else [words]):
                    key = normalized(s)
                    where = (group, lang, i, -1 if turn is probe else index)
                    if key in old or (key in seen and seen[key] != where):
                        raise ValueError(f"Previously seen prompt in {task['id']}: {s!r}")
                    seen[key] = where
    cases = expand(tasks)
    coverage = {}
    if study.topics:
        counts = Counter(group for task in tasks for group in topic_groups([*task["setup"], task["probe"]]))
        if any(counts[k] < n for k, n in study.minimums.items()):
            raise ValueError(f"Insufficient cross-category or long-dialogue coverage: {counts}")
        coverage["topic_goals"] = dict(counts)
        check = validate_three_types if study.retention else validate_routing
        coverage.update(check(old | set(seen), {t["id"] for t in [*tasks, *earlier]}))
    return {
        **coverage,
        "goals": len(tasks),
        "episodes": len(cases),
        "contrasts": len(paired),
        "distinct_messages": len(seen),
        "planned_turns": sum(len(c["turns"]) for c in cases),
        "photo_sha256": pictures,
        "task_sha256": sha(study.tasks),
        "prior_templates": len(old),
    }


def freeze(study):
    """Two phases prevent the harness from treating later replays as fresh evidence."""
    study.archive.mkdir(parents=True, exist_ok=True)
    if not study.protocol.exists():
        if study.tasks.exists() or (study.topics and study.routing.exists()):
            raise ValueError("First freeze the code, then author tasks")
        payload = signatures(study)
        if study.retention:
            from scripts.check_topic_pairs import TASKS as pair_tasks
            from scripts.check_topic_pairs import reserve

            if pair_tasks.exists():
                raise ValueError("Reserve pairs before authoring the category test")
            payload["pair_selection"] = reserve()
        payload["frozen_utc"] = datetime.now(UTC).isoformat()
    else:
        payload = json.loads(study.protocol.read_text())
        if "tasks_frozen_utc" in payload:
            raise ValueError("Protocol already closed")
        if any(payload[k] != v for k, v in signatures(study).items()):
            raise ValueError("Model or scoring code changed after the first freeze")
        payload.update(validate(load_queries(study.tasks), study=study))
        payload["tasks_frozen_utc"] = datetime.now(UTC).isoformat()
    study.protocol.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(study.protocol, payload.get("episodes", "model frozen"))


if __name__ == "__main__":
    _, study = select_study(argparse.ArgumentParser(description=__doc__))
    freeze(study)
