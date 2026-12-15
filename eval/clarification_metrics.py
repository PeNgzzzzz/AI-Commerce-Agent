"""Replay saved tool observations and score paired two-turn outcomes."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from backend.clarification import Evidence, should_ask

from .build_queries import matches_constraints
from .category_report import load_suite
from .clarification_model import COST
from .clarification_replay import POLICIES, inputs
from .dataset import load_queries


@dataclass(frozen=True)
class Result:
    first: bool
    hit: bool
    strict: bool
    kept: bool


@dataclass(frozen=True)
class Trial:
    article: str
    evidence: Evidence
    direct: Result
    legacy: Result | None
    recovery: Result | None
    answer: Result | None
    asked: tuple[str, ...]
    negative: Result | None = None


def grade(response, query, catalog):
    ids = response["ids"]
    if (
        not isinstance(ids, list)
        or len(ids) > 3
        or len(ids) != len(set(ids))
        or any(i not in catalog for i in ids)
        or type(response["visual"]) is not bool
    ):
        raise ValueError(f"{query['id']}: invalid returned cards")
    conditions = query["constraints"]
    expected = (
        {"colors": [conditions["color"].lower()]}
        if "color" in conditions
        else {"max_price": conditions["max_price"], "max_inclusive": True}
    )
    kept = response["visual"] and all(response["filters"].get(k) == v for k, v in expected.items())
    hits = [i in query["relevance"] for i in ids]
    return Result(bool(hits and hits[0]), any(hits), bool(hits and all(hits)), kept)


def validate(row, q, catalog, params, audit):
    name = q["id"]
    initial = row["direct"]
    direct = grade(initial, q, catalog)
    if (
        row["id"] != name
        or not direct.kept
        or not initial["ids"]
        or initial["tool"] != "search_multimodal"
        or "subcategories" in initial["filters"]
    ):
        raise ValueError(f"{name}: invalid first turn")
    article = q["constraints"]["subcategory"]
    explicit = {k: v for k, v in q["constraints"].items() if k != "subcategory"}
    eligible = {p["subcategory"] for p in catalog.values() if matches_constraints(p, explicit)}
    evidence = Evidence(**row["evidence"])
    types = [catalog[i]["subcategory"] for i in initial["ids"]]
    if (
        len(evidence.options) != min(len(eligible), 3)
        or len(set(evidence.options)) != len(evidence.options)
        or set(evidence.options) - eligible
        or not 0 <= evidence.margin <= evidence.confidence <= 1
        or not 0 <= evidence.entropy <= math.log(len(catalog))
        or not 0 <= evidence.first_share <= 1
        or not 0 <= evidence.agreement <= 1
        or evidence.mixed != int(len(set(types)) > 1)
    ):
        raise ValueError(f"{name}: invalid decision inputs")

    def outcome(key, tool):
        response = row[key]
        result = grade(response, q, catalog)
        if response["tool"] != tool or response["filters"].get("subcategories") != [article]:
            raise ValueError(f"{name}: invalid {key} resolution")
        return result

    keys = {"id", "direct", "evidence"}
    legacy = recovery = answer = negative = None
    if not direct.first:
        keys.update(("legacy", "recovery"))
        old = row["legacy"]
        legacy = outcome("legacy", "refine_search" if old["visual"] else "search_products")
        recovery = outcome("recovery", "correct_attribute")
        for key in ("legacy", "recovery"):
            if row[key]["filters"].get("excluded_subcategories") != [types[0]]:
                raise ValueError(f"{name}: rejection lost")
    asked = ()
    if audit:

        def resolved(key):
            keys.add(key)
            if article in evidence.options:
                return outcome(key, "confirm_category")
            if row[key] != {**initial, "tool": "skip_clarification"}:
                raise ValueError(f"{name}: skipping changed the original response")
            return direct

        keys.add("asked")
        asked = tuple(p for p in POLICIES if should_ask(evidence, p, params))
        if tuple(row["asked"]) != asked:
            raise ValueError(f"{name}: saved policy decisions cannot be reproduced")
        if asked:
            answer = resolved("answer")
            keys.add("skip")
            if row.get("skip") != {**initial, "tool": "skip_clarification"}:
                raise ValueError(f"{name}: skipping changed the original response")
        if not direct.first:
            negative = resolved("negative")
            if asked and row["negative"] != row["answer"]:
                raise ValueError(f"{name}: inconsistent resolutions across question timings")
    if set(row) != keys:
        raise ValueError(f"{name}: missing or unexpected branch")
    for branch in keys - {"id", "evidence", "asked", "legacy"}:
        if any(not matches_constraints(catalog[pid], explicit) for pid in row[branch]["ids"]):
            raise ValueError(f"{name}: explicit filter violation")
    return Trial(article, evidence, direct, legacy, recovery, answer, asked, negative)


def load_trials(folder, split, params):
    header, *rows = load_queries(folder / f"clarification-{split}.jsonl")
    if header["inputs"] != inputs(split) or header["index_sha256"] != params["index_sha256"]:
        raise ValueError(f"{split}: changed model, index or inputs")
    catalog, queries = load_suite(split)
    trials = [validate(r, q, catalog, params, split == "audit") for r, q in zip(rows, queries, strict=True)]
    return header, trials


def calibration(probabilities, labels):
    """Fixed equal-width bins including p=1. Report per-example Brier and weighted ECE."""
    p, y = np.asarray(probabilities), np.asarray(labels, dtype=float)
    if len(p) == 0 or p.shape != y.shape or not np.all((p >= 0) & (p <= 1)):
        raise ValueError("Invalid probabilities")
    bins = np.minimum((p * 10).astype(int), 9)
    ece = np.abs(np.bincount(bins, weights=p - y)).sum() / len(p)
    return float(np.mean((p - y) ** 2)), float(ece)


def outcomes(trials, ask, *, feedback=0.0, corrected=True, acceptance=1.0):
    """Expected rates under a stated propensity for unsolicited corrections.

    Only a wrong first result that has not already cost a question gets a correction.
    A shopper may skip any question. Its full turn cost still applies and the skip
    branch has been checked to reproduce the direct response exactly.
    Retaining the reference and the original filter is required even for chance hits.
    """
    if not (0 <= feedback <= 1 and 0 <= acceptance <= 1):
        raise ValueError("Response probabilities must be between zero and one")
    metrics = []
    for trial, asked in zip(trials, ask, strict=True):
        direct = trial.direct
        extra = float(asked)
        if asked:
            result, weight = trial.answer, acceptance
        elif not direct.first and feedback:
            result = trial.recovery if corrected else trial.legacy
            weight = extra = feedback
        else:
            result, weight = direct, 1.0
        if result is None:
            raise ValueError("No measured response for this branch")
        first, hit, strict = [
            (1 - weight) * getattr(direct, k) + weight * (getattr(result, k) and result.kept)
            for k in ("first", "hit", "strict")
        ]
        violation = weight * (not result.kept)
        utility = first - COST * extra - violation
        metrics.append((first, hit, strict, extra, violation, utility))
    return np.asarray(metrics)


def paired_ci(trials, changes, draws=5000):
    """Bootstrap whole article types, preserving the pairing and unequal type sizes."""
    groups = np.unique([t.article for t in trials], return_inverse=True)[1].reshape(-1)
    sizes = np.bincount(groups)
    totals = np.bincount(groups, weights=changes)
    sample = np.random.default_rng(2026).integers(len(sizes), size=(draws, len(sizes)))
    means = totals[sample].sum(axis=1) / sizes[sample].sum(axis=1)
    return np.quantile(means, [0.025, 0.975])
