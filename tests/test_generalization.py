"""Offline checks for matched prompts, held-out labels and complete trace accounting."""

import json
import re
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from backend.embeddings import load_catalog
from eval.dataset import load_queries
from eval.eval_agent import CASES, eligible
from eval.generalization import SAVED, TASKS, expand, sha
from eval.generalization_report import (
    choice_diagnostic,
    paired,
    price_summary,
    read_runs,
    replay,
    review_range,
    variants,
)
from eval.planner_report import SUITES


def canonical(sentence):
    return re.sub(r"[\W_]+", "", sentence.casefold())


class GeneralizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = load_queries(TASKS)
        cls.cases = expand(cls.tasks)
        cls.catalog = {str(p["id"]): p for p in load_catalog()}
        cls.rows = load_queries(SAVED / "selective.jsonl")[1:]

    def test_balanced_design_and_only_the_last_utterance_varies(self):
        self.assertEqual(len({t["id"] for t in self.tasks}), 48)
        self.assertEqual(
            Counter(t["family"] for t in self.tasks),
            dict.fromkeys(("limits", "references", "decisions", "edits", "recovery", "implicit"), 8),
        )
        self.assertEqual(len(self.cases), 192)
        self.assertEqual(sum(len(c["turns"]) for c in self.cases), 332)
        for direct, spoken in zip(self.cases[::2], self.cases[1::2], strict=True):
            self.assertEqual(direct["turns"][:-1], spoken["turns"][:-1])
            a, b = direct["turns"][-1].copy(), spoken["turns"][-1].copy()
            self.assertNotEqual(canonical(a.pop("say")), canonical(b.pop("say")))
            self.assertEqual(a, b)

    def test_no_reused_prompts_or_dialogue_images(self):
        protocol = json.loads((SAVED / "protocol.json").read_text())
        self.assertEqual(protocol["task_sha256"], sha(TASKS))
        prior = []
        for path in [CASES, *SUITES.values()]:
            self.assertEqual(sha(path), protocol["inputs_sha256"][path.name])
            prior.extend(load_queries(path))
        benchmark = TASKS.with_name("benchmark.jsonl")
        self.assertEqual(sha(benchmark), protocol["inputs_sha256"][benchmark.name])
        text = [q["query"] for q in load_queries(benchmark) if q["mode"] == "text"]
        self.assertEqual((len(prior), len(text)), (131, 394))
        old = [t for c in prior for t in c["turns"]]
        new = [t for c in self.cases for t in c["turns"]]
        seen = {canonical(s) for s in text + [t["say"] for t in old if "say" in t]}
        prompts = {canonical(t["say"]) for t in new if "say" in t}
        self.assertEqual(len(prompts), 254)
        self.assertFalse(prompts & seen)
        photos = {t["photo"] for t in new if "photo" in t}
        self.assertEqual(photos, set(protocol["photo_sha256"]))
        self.assertFalse(photos & {t.get("photo") for t in old})

    def test_catalog_supports_the_requested_outcomes(self):
        for task in self.tasks:
            if "primary" in task:
                available = any(eligible(p, task["primary"]) for p in self.catalog.values())
                self.assertEqual(available, task["probe"]["statuses"][0] == "ok", task["id"])
            for turn in [*task["setup"], task["probe"]]:
                slots = turn.get("require") or turn.get("filters")
                if slots and turn["tools"] != "ask_clarification":
                    available = any(eligible(p, slots) for p in self.catalog.values())
                    self.assertEqual(available, not turn.get("empty", False), task["id"])

    def test_reject_missing_duplicate_or_out_of_order_observations(self):
        a, b = self.rows[:2]
        for raw in ([a], [b, a], [a, b, b], [a, {**b, "policy": "local"}]):
            with self.assertRaises(ValueError):
                replay("selective", self.cases[:2], raw, self.catalog)

    def test_mixed_planner_revisions_do_not_form_a_pair(self):
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            local = (SAVED / "local.jsonl").read_bytes()
            (directory / "local.jsonl").write_bytes(local)
            header = load_queries(SAVED / "selective.jsonl")[0]
            header["planner_sha256"] = "other"
            (directory / "selective.jsonl").write_text(json.dumps(header))
            with self.assertRaisesRegex(ValueError, "planner_sha256"):
                read_runs(directory)

    def test_strict_rejection_terminates_only_its_episode(self):
        setup = next(c for c in self.cases if len(c["turns"]) > 1)
        call = next(r["calls"] for r in self.rows if r["calls"])
        bad = {**self.rows[0], "policy": "model", "episode": setup["id"], "calls": call, "response": None}
        good = {**self.rows[0], "policy": "model"}
        a, b = replay("model", [setup, self.cases[0]], [bad, good], self.catalog)
        self.assertFalse(a.passed)
        self.assertFalse(a.setup_ok)
        self.assertTrue(b.passed)
        with self.assertRaisesRegex(ValueError, "recovery"):
            replay("selective", [setup], [{**bad, "policy": "selective"}], self.catalog)

    def test_violation_counts_requests_and_uses_catalog_prices(self):
        case = next(c for c in self.cases if c["id"] == "g-122")
        raw = [row for row in self.rows if row["episode"] == case["id"]]
        result = replay("selective", [case], raw, self.catalog)
        self.assertEqual([p["price"] for p in raw[-1]["response"]["products"]], [130, 137, 130])
        self.assertEqual(price_summary(result), [1, 1, 1, 1])
        # A missing limit with no returned product is a state error only.
        empty = replay("selective", [self.cases[1]], self.rows[1:2], self.catalog)
        self.assertEqual(price_summary(empty), [1, 1, 0, 0])

    def test_sensitivity_only_changes_lower_bound_after_collection(self):
        cases = [c for c in self.cases if c["task"] == "equal-prices"]
        modified = [review_range(c) for c in cases]
        for original, reviewed in zip(cases, modified, strict=True):
            a, *rest = original["turns"]
            b, *other = reviewed["turns"]
            self.assertEqual(rest, other)
            self.assertEqual(a["say"], b["say"])
            for key in ("filters", "protect"):
                self.assertEqual(a[key]["min_price"], 70)
                self.assertEqual(b[key], {**a[key], "min_price": 68})

    def test_pairing_keeps_language_and_setup_fixed(self):
        episodes = replay("selective", self.cases, self.rows, self.catalog)
        pairs = list(variants(episodes, "wording"))
        self.assertEqual(len(pairs), 96)
        for a, b in pairs:
            self.assertEqual(a.case["language"], b.case["language"])
            self.assertEqual([r["response"] for r in a.rows[:-1]], [r["response"] for r in b.rows[:-1]])
        self.assertEqual(paired(pairs)[:4], [18, 2, 51, 25])

    def test_labelled_priority_is_scored_separately_from_model_calls(self):
        local = load_queries(SAVED / "local.jsonl")[1:]
        episodes = replay("local", self.cases, local, self.catalog)
        self.assertEqual(
            choice_diagnostic(SAVED, episodes),
            [["direct", 13, 13, 0, 0, 0, 1], ["conversational", 2, 2, 0, 11, 1, 0]],
        )
        self.assertFalse(any(row["calls"] for row in local))
