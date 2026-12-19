"""Check distinct interventions and source controls before drafting new cases."""

import unittest
from collections import Counter
from copy import deepcopy
from types import SimpleNamespace

from backend.review import CHECKPOINT
from eval import condition_examples, condition_probe, conditions, temporal_examples
from eval.generalization import sha
from eval.retention_examples import COMMON


class TestContrasts(unittest.TestCase):
    def test_new_training_varies_stock_independently_of_price(self):
        examples = list(condition_examples.contrasts(100))
        labels = Counter(t.labels for t in examples)
        for source in ("active", "saved", "to_first", "to_last", "resume", "edit"):
            for stock in ("release", "require", "keep", "other"):
                self.assertGreater(labels[source, stock], 0)

    def test_control_only_replaces_the_checkpoint(self):
        with conditions.service(conditions.CONTROL) as previous:
            old = previous / "backend/data/review_policy.npz"
            self.assertEqual(sha(old), conditions.chat.protocol(conditions.PREVIOUS)["review_sha256"])
            self.assertNotEqual(sha(old), sha(CHECKPOINT))
            for name in conditions.CHANGES:
                self.assertEqual(sha(previous / name), sha(conditions.TASKS.parents[1] / name))

    def test_the_abandoned_pilot_stays_in_the_exclusion_set(self):
        from backend.qwen_policy import prompt

        _, deployed = condition_examples.dataset()
        _, pilot = condition_examples.dataset(include_pilot=True)
        self.assertTrue(deployed.keys() < pilot.keys())
        self.assertTrue(all(pilot[k] == v for k, v in deployed.items()))
        self.assertEqual(set(pilot), {prompt(r.state, r.message) for r in condition_examples.contrasts()})

    def test_temporal_labels_distinguish_location_from_preference(self):
        examples = list(temporal_examples.contrasts(10))
        labels = Counter(t.labels for t in examples)
        for location in ("visible", "advance", "saved"):
            for criterion in ("first", "latest", "price", "rating", "unsure", "other"):
                self.assertGreater(labels[location, criterion], 0)

    def test_count_only_the_first_change_even_when_it_is_a_tie(self):
        def history(*entries):
            return SimpleNamespace(
                case={"id": "a"},
                rows=[{"plan": plan, "response": reply, "passed": ok} for plan, reply, ok in entries],
            )

        good = (1, 1, True)
        bad = (2, 2, False)
        same_result = (3, 1, True)
        old = history(good, good, bad)
        later = history(good, same_result, good)
        self.assertEqual(conditions.first_change([old], [later]), [1, 0, 0, 1])
        self.assertEqual(
            conditions.first_change(
                [old, old, old], [old, history(good, good, good), history(good, bad, good)]
            ),
            [2, 1, 1, 0],
        )
        with self.assertRaises(ValueError):
            conditions.first_change([old], [history(good, (1, 1, False), bad)])

    def test_timing_control_removes_only_timing(self):
        import numpy as np

        with conditions.service(conditions.NO_TIME) as isolated:
            backup = isolated / "backend/data/review_policy.npz"
            self.assertFalse(backup.samefile(CHECKPOINT))
            with (
                np.load(backup, allow_pickle=False) as ablated,
                np.load(CHECKPOINT, allow_pickle=False) as full,
            ):
                expected = {k for k in full.files if not k.startswith("timing")}
                self.assertEqual(set(ablated.files), expected)
                self.assertIn("conditions", ablated.files)
                self.assertNotIn("timing_count", ablated.files)
                self.assertTrue(all(np.array_equal(full[k], ablated[k]) for k in expected))

    def setUp(self):
        self.assertNotIn("target", COMMON)
        self.products = [
            {
                "id": f"{kind}-{i}",
                "subcategory": kind,
                "brand": "a",
                "price": p,
                "color": "red",
                "inventory_status": "in_stock" if i < 4 else "preorder",
            }
            for kind in ("target", "other")
            for i, p in enumerate((1, 2, 3, 4, 2))
        ]

        def step(say, kind, price, stock=True):
            bound = {"max_price": price, "max_inclusive": True}
            fields = {"subcategories": [kind], **bound}
            if stock:
                fields["in_stock"] = True
            return {"say": say, "tools": "search_products", "filters": fields, "protect": bound}

        self.quad = []
        for index, (key, available) in enumerate(condition_probe.VARIANTS):
            clauses = [key, "+" if available else "-"]
            amount = 3 if key == "saved" else 4
            self.quad.append(
                {
                    "id": str(index),
                    "family": "sample",
                    "language": "en",
                    "clauses": clauses,
                    "basis": key,
                    "available": available,
                    "turns": [
                        step("start", "target", 3),
                        step("other", "other", 4),
                        step("".join(clauses), "target", amount, available),
                        step("restore", "other", 4),
                        step("final", "target", amount, available),
                    ],
                }
            )

    def test_inventory_labels_wording_and_history_must_agree(self):
        target, unique = condition_probe.validate(self.quad, self.products)
        self.assertEqual((target, len(unique)), ("target", 8))
        with self.assertRaises(ValueError):
            condition_probe.validate(
                self.quad, [p for p in self.products if p["inventory_status"] == "in_stock"]
            )
        for i in (0, 1, 2, 3, 4):
            edited = deepcopy(self.quad)
            edited[2]["turns"][i]["say"] += " changed"
            with self.assertRaises(ValueError):
                condition_probe.validate(edited, self.products)
        for i in (2, 4):
            edited = deepcopy(self.quad)
            edited[0]["turns"][i]["filters"]["max_price"] = 4
            with self.assertRaises(ValueError):
                condition_probe.validate(edited, self.products)

    def test_an_incorrect_product_cannot_get_credit_for_a_missing_stock_flag(self):
        episodes = []
        for c in self.quad:
            rows = [
                {
                    "passed": True,
                    "calls": [{}],
                    "outside": False,
                    "response": {"agent": {"filters": t["filters"]}},
                }
                for t in c["turns"]
            ]
            episodes.append(SimpleNamespace(case=c, rows=rows, passed=True))
        self.assertEqual(condition_probe.measures(episodes), ([4] * 7 + [0, 20], [1] * 5))
        episodes[1].rows[2]["response"]["agent"]["filters"] = {}
        episodes[1].rows[2]["passed"] = False
        episodes[1].passed = False
        self.assertEqual(condition_probe.measures(episodes), ([3] * 6 + [4, 0, 20], [1, 0, 1, 1, 0]))
