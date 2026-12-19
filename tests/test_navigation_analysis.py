"""Keep descriptive diagnostics separate from the frozen per-conversation grade."""

import hashlib
import json
import unittest
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

from scripts.inspect_navigation import changes, counts


class NavigationArchiveTests(unittest.TestCase):
    def test_comparison_checks_both_items_and_the_winner(self):
        from backend.embeddings import load_catalog
        from eval.comparison_audit import canonical_turn, originals
        from eval.context_policy_report import ProgramExpected
        from eval.transfer_report import replay

        catalog = {str(p["id"]): p for p in load_catalog()}
        run = originals("navigation")["navigation"]

        def check(case, rows):
            return replay("qwen", [case], rows, catalog, expectation=ProgramExpected)[0].passed

        for name in ("wedding-guest", "menswear"):
            e = next(e for e in run if e.case["id"] == name)
            self.assertEqual([k for k, ok in e.rows[-1]["checks"].items() if not ok], ["reference"])
            turns = [canonical_turn(t) for t in e.case["turns"]]
            self.assertNotIn("select", turns[-1])
            self.assertIn("select", e.case["turns"][-1])
            pair = turns[-1]["among"]
            with self.assertRaises(ValueError):
                canonical_turn({**turns[-1], "select": pair[::-1]})

            case = {**e.case, "turns": turns}
            self.assertTrue(check(case, e.rows))
            for fault in ("wrong winner", "swapped comparison", "swapped cards", "missing comparison"):
                with self.subTest(session=name, fault=fault):
                    rows = deepcopy(e.rows)
                    output = rows[-1]["response"]
                    meta = output["agent"]
                    if fault == "wrong winner":
                        loser = next(i for i in pair if i != meta["focus"])
                        meta.update(selected=[loser], focus=loser)
                    elif fault == "swapped comparison":
                        meta["steps"][0]["positions"] = pair[::-1]
                    elif fault == "swapped cards":
                        output["products"].reverse()
                    else:
                        meta["steps"].pop(0)
                    self.assertFalse(check(case, rows))

    def test_http_header_repair_only_renamed_sessions(self):
        root = Path(__file__).resolve().parents[1] / "eval"
        archive = root / "results/navigation"
        first = json.loads((archive / "header/first.json").read_bytes())
        fixed = json.loads((archive / "protocol.json").read_bytes())
        mapping = json.loads((archive / "header/aliases.json").read_bytes())["original_to_ascii"]
        self.assertLess(first["sealed"], fixed["sealed"])
        keys = {"task_sha256", "sealed"}
        self.assertEqual(
            {k: v for k, v in first.items() if k not in keys},
            {k: v for k, v in fixed.items() if k not in keys},
        )
        text = (root / "navigation_tasks.jsonl").read_bytes()
        self.assertEqual(hashlib.sha256(text).hexdigest(), fixed["task_sha256"])
        ids = [json.loads(line)["id"] for line in text.splitlines()]
        self.assertEqual(len(set(ids)), fixed["episodes"])
        self.assertTrue(all(i.isascii() for i in ids))
        for old, new in mapping.items():
            self.assertIn(new, ids)
            text = text.replace(f'{{"id":"{new}",'.encode(), f'{{"id":"{old}",'.encode())
        self.assertEqual(hashlib.sha256(text).hexdigest(), first["task_sha256"])


class NavigationAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.a = {"filters": {"subcategories": ["wallets"], "max_price": 81}}
        self.edit = {"filters": {"subcategories": ["wallets"], "max_price": 72}}
        self.b = {"filters": {"subcategories": ["socks"], "max_price": 23}}

    def test_return_uses_last_revision_and_counts_product_turns_as_elapsed(self):
        turns = [self.a, self.edit, self.b, *([{}] * 17), self.edit, self.b, self.a]
        self.assertEqual(
            list(changes(turns)),
            [
                (2, ("New category",)),
                (20, ("Return", "Same filters", "Return on turn 21+")),
                (21, ("Return", "Same filters", "Return on turn 21+")),
                (22, ("Return", "Changed filters", "Return on turn 21+")),
            ],
        )

    def test_old_filters_on_clarification_do_not_count_as_a_successful_search(self):
        def row(turn, passed=True, tool="search_products"):
            agent = {**turn, "steps": [{"name": tool, "status": "ok"}]}
            return {"passed": passed, "response": {"agent": agent}}

        case = {"turns": [self.a, self.b, self.edit, self.b]}
        one = SimpleNamespace(case=case, rows=[row(t) for t in case["turns"]])
        two = SimpleNamespace(
            case=case,
            rows=[row(self.a), row(self.b), row(self.a, False), row(self.b, False, "ask_clarification")],
        )
        scores = counts({"one": [one], "two": [two]})
        self.assertEqual(scores["Return", "two"], {"total": 2, "category": 1, "filters": 0, "passed": 0})
        self.assertEqual(scores["Return", "one"]["passed"], 2)
        self.assertEqual(scores["Return after all services passed earlier turns", "one"]["total"], 1)
        self.assertEqual(scores["Return after all services passed earlier turns", "two"]["total"], 1)
        with self.assertRaises(ValueError):
            counts({"one": [one], "two": []})
