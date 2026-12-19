"""Identify the pre-task source and validate held-out dialogues before any planner sees them."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np

from backend.embeddings import load_catalog
from backend.qwen_policy import REVISION, WEIGHTS

from .build_queries import CATALOG
from .dataset import load_queries
from .eval_agent import CASES, eligible
from .generalization import LANGUAGES, PROFILE, WORDING, expand, sha
from .generalization import TASKS as PRIOR
from .planner_benchmark import planner_digest
from .planner_report import SUITES
from .policy_examples import samples
from .price_limits import cases as price_cases
from .transfer import ARMS, TASKS

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [
    CASES,
    *SUITES.values(),
    PRIOR,
    *(
        PRIOR.with_name(x + ".jsonl")
        for x in ("benchmark", "queries", "category_edits", "clarification_edits", "unseen")
    ),
]


def fingerprints():
    training = [vars(row) for row in samples()]
    digest = hashlib.sha256(json.dumps(training, sort_keys=True).encode()).hexdigest()
    with np.load(WEIGHTS, allow_pickle=False) as data:
        if digest != data["training_sha256"].item():
            raise ValueError("Rebuild the readout from the declared curriculum")
    return {
        "profile": PROFILE,
        "arms": list(ARMS),
        "planner_sha256": planner_digest(),
        "runner_sha256": sha(TASKS.with_name("transfer.py")),
        "readout_sha256": sha(WEIGHTS),
        "revision": REVISION,
        "training_sha256": digest,
        "training_examples": len(training),
        "scorer_sha256": sha(TASKS.with_name("eval_agent.py")),
        "catalog_sha256": sha(CATALOG),
        "inputs_sha256": {path.name: sha(path) for path in SOURCES},
        "code_sha256": {
            str(p.relative_to(ROOT)): sha(p)
            for p in sorted(
                [
                    *ROOT.glob("backend/*.py"),
                    *(
                        TASKS.with_name(name)
                        for name in (
                            "train_policy.py",
                            "policy_examples.py",
                            "policy_catalog.tsv",
                            "planner_benchmark.py",
                            "planner_models.py",
                            "price_limits.py",
                            "generalization.py",
                            "transfer_protocol.py",
                        )
                    ),
                ]
            )
        },
    }


def canonical(text):
    return re.sub(r"[\W_]+", "", text.casefold())


def prior_inputs(*, expanded=True):
    seen = {canonical(s.message) for s in samples(expanded=expanded)}
    catalog = {str(p["id"]): p for p in load_catalog()}
    seen.update(canonical(turn["say"]) for turn, _ in price_cases(catalog))
    photos = set()
    for path in SOURCES:
        rows = load_queries(path)
        for case in expand(rows) if path == PRIOR else rows:
            for turn in case.get("turns", [case]):
                if text := turn.get("say") or turn.get("query"):
                    seen.add(canonical(text))
                for field in ("photo", "external_image_id", "image_id"):
                    if turn.get(field):
                        photos.add(str(turn[field]))
    return seen, photos


def validate_tasks(tasks, *, expanded=False):
    """No planner, APIs or text retrieval. Verify labels against the unranked catalog only."""
    cases = expand(tasks)
    prior, photos = prior_inputs(expanded=expanded)
    templates = {re.sub(r"\d+", "#", text) for text in prior}
    ids = {row["id"] for row in tasks}
    if not tasks or len(ids) != len(tasks) or ids & {r["id"] for r in load_queries(PRIOR)}:
        raise ValueError("Repeated or empty task ID")
    catalog = {str(p["id"]): p for p in load_catalog()}
    sentences = set()
    fresh_photos = set()
    for task in tasks:

        def invalid(reason, label=task["id"]):
            raise ValueError(f"{label}: {reason}")

        for language in LANGUAGES:
            probes = task["probe"][language]
            if not isinstance(probes, list) or len(probes) != len(WORDING):
                invalid("Expected a pair of new probes in both languages")
            for words in probes + [t[language] for t in task["setup"] if "photo" not in t]:
                prompt = canonical(words)
                if not prompt or re.sub(r"\d+", "#", prompt) in templates or prompt in sentences:
                    invalid(f"Duplicate utterance {words!r}")
                sentences.add(prompt)
        if "primary" in task and any(eligible(p, task["primary"]) for p in catalog.values()):
            invalid("A fallback would not be necessary")
        slots = {}
        for turn in [*task["setup"], task["probe"]]:
            if "photo" in turn:
                pid = turn["photo"]
                if pid not in catalog or pid in photos or pid in fresh_photos:
                    invalid("Unavailable or previously used dialogue photo")
                fresh_photos.add(pid)
            slots = turn.get("filters", slots)
            available = [p for p in catalog.values() if eligible(p, slots)]
            required = turn.get("require", {})
            if turn.get("empty"):
                if available:
                    invalid("Expected no inventory")
            elif not any(eligible(p, required) for p in available):
                invalid("Infeasible label")
            if "protect" in turn and any(not eligible(p, turn["protect"]) for p in available):
                invalid("Protected bound disagrees with the requested slots")
            if "priority" in turn and turn["priority"] not in {"price", "rating"}:
                invalid("Unknown criterion")
            for field in ("among", "scope", "select"):
                group = turn.get(field, [])
                if len(group) != len(set(group)) or any(n < 1 or n > min(3, len(available)) for n in group):
                    invalid("Impossible reference")
    return {
        "goals": len(tasks),
        "episodes": len(cases),
        "planned_turns": sum(len(c["turns"]) for c in cases),
        "families": dict(Counter(task["family"] for task in tasks)),
        "distinct_messages": len(sentences),
        "prior_messages": len(prior),
        "photo_ids": sorted(fresh_photos),
    }
