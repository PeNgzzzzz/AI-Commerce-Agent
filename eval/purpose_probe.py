"""Measure unnamed product requests separately from the category switching conversations."""

import re
from collections import Counter
from itertools import chain

from backend.constraints import CatalogVocabulary, Constraints
from backend.context_policy import named_spans
from backend.embeddings import load_catalog
from backend.shopping_language import Request
from eval import chat_sessions as chat
from eval.dataset import load_queries
from eval.generalization import sha
from eval.generalization_report import fraction, table
from eval.policy_examples import catalog

TASKS = chat.TASKS.with_name("purpose_tasks.jsonl")


def label(case):
    (turn,) = case["turns"]
    (key,) = turn["require"]["subcategories"]
    if turn != {
        "say": turn["say"],
        "tools": "search_products",
        "filters": {},
        "require": {"subcategories": [key]},
    }:
        raise ValueError("An implicit request may specify only the intended category")
    return key


def check(case, vocabulary):
    expected = label(case)
    text = case["turns"][0]["say"]
    req = Request.parse(text, vocabulary, 0, interpret=False)
    if (
        not re.fullmatch(r"[a-z][a-z0-9-]{1,55}", case["id"])
        or case["language"] not in {"en", "zh"}
        or (case["language"] == "zh") != bool(re.search(r"[\u3400-\u9fff]", text))
        or req.changes != Constraints()
        or req.clear
        or req.carry
        or req.invalid_budget
        or req.refs
        or named_spans(text, vocabulary)
    ):
        raise ValueError(
            f"Expected a description without literal filters, product names or positions in {case['id']}"
        )
    return expected


def design(sources, prompts, *, tasks=TASKS):
    cases = load_queries(tasks)
    products = load_catalog()
    vocabulary = CatalogVocabulary(products)
    previous = [c for p in sources for c in load_queries(p)]
    ids = {c["id"] for c in previous}
    if (
        len({c["id"] for c in cases} - ids) != len(cases)
        or Counter(check(c, vocabulary) for c in cases) != Counter(k for k, *_ in catalog())
        or Counter(c["language"] for c in cases) != {"en": 37, "zh": 37}
    ):
        raise ValueError("Expected a unique, new query for every catalog category")
    prior = chat.novelty(
        cases, products, extra=chain(prompts, (t["say"] for c in previous for t in c["turns"]))
    )
    return {"task_sha256": sha(tasks), "requests": len(cases), "prior_messages": prior}


def report(runs, latest, *, tasks=TASKS):
    names = {k for k, *_ in catalog()}
    scores = []
    failures = []
    for version, episodes in runs.items():
        rows = [e.rows[0] for e in episodes]
        correct = []
        for e, row in zip(episodes, rows, strict=True):
            proposed = row["article"]
            if (proposed is None) != (not row["plan"]) or (proposed and proposed not in names):
                raise ValueError("Expected only a catalog label from an observed model decision")
            answer = label(e.case)
            correct.append(proposed == answer)
            if version == latest and (not e.passed or not correct[-1]):
                checks = ", ".join(k for k, v in row["checks"].items() if not v)
                failures.append([e.case["id"], answer, proposed or "—", checks or "Passed"])
        scores.append(
            [
                version,
                f"{sum(correct)}/{len(episodes)}",
                f"{sum(r['checks']['intent'] for r in rows)}/{len(episodes)}",
                fraction(episodes),
                *(fraction([e for e in episodes if e.case["language"] == lang]) for lang in ("en", "zh")),
                sum(len(r["calls"]) for r in rows),
                sum(r["response"]["agent"]["fallback"] in {"planner", "policy"} for r in rows),
            ]
        )
    return "\n\n".join(
        [
            "## Recognizing a product from its use",
            (
                f"These [74 separate requests](../../{tasks.name}) give one description per catalog category, with 37 in each language. "
                "They were written after the freeze. The literal filter parser and the name matcher find no category. "
                "These categories are known to the model. The test measures new descriptions of known goods."
            ),
            (
                "The recorder observes the category on the model proposal without changing the public response. "
                "The product check requires at least one result and every returned item in the intended category. "
                "A complete pass also requires a search with the expected tool, session state and product facts. "
                "The English and Chinese columns count complete passes. The questions are independent of the dialogue scores."
            ),
            table(
                [
                    "Service",
                    "Proposed category",
                    "Returned products",
                    "Complete",
                    "English",
                    "Chinese",
                    "Qwen calls",
                    "Fallbacks",
                ],
                scores,
            ),
            "### Missed proposals or final responses for the full update",
            table(["Request", "Expected", "Proposed", "Response checks missed"], failures)
            if failures
            else "No misses.",
        ]
    )
