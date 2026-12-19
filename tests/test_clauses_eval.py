"""Independent controls for the three new readouts and their training labels."""

import unittest
from collections import Counter

import numpy as np

from backend.context_policy import ContextReadout
from backend.qwen_policy import prompt
from backend.review import CHECKPOINT
from eval import attribute_examples, clause_examples, clauses
from eval.generalization import sha
from scripts.check_clause_decisions import intervene


class TestTraining(unittest.TestCase):
    def test_clause_binding_does_not_identify_stock_or_the_price_operator(self):
        counts = Counter(x.labels for x in clause_examples.contrasts(160))
        for owner in ("own", "active", "to_first", "to_last"):
            for flag in ("release", "keep", "require", "other"):
                self.assertGreater(counts[owner, "none", flag], 0)
        for basis in ("new", "restore", "revise"):
            for operator in ("lt", "gt", "le", "ge", "reject"):
                self.assertGreater(
                    sum(v for (b, o, _), v in counts.items() if b == basis and o == operator), 0
                )
        returned = Counter(x.labels for x in clause_examples.paired_returns(8))
        for flag in ("release", "keep", "require"):
            self.assertEqual(returned["restore", "none", flag], returned["active", "none", flag])
        self.assertTrue(returned["stock_only", "none", "keep"])

    def test_time_is_independent_of_item_position_and_price(self):
        from backend.temporal import CRITERIA, OPERATIONS
        from eval import order_examples

        names = Counter(x.labels for x in order_examples.choices(20))
        self.assertEqual(
            set(names), {(place, criterion) for criterion in CRITERIA for place in ("visible", "advance")}
        )
        self.assertEqual(set(names.values()), {40})
        scopes = Counter(x.labels for x in order_examples.returns(20))
        self.assertEqual(set(scopes), {(s, "other") for s in OPERATIONS[2:]})
        self.assertEqual(set(scopes.values()), {40})

    def test_category_attributes_have_control_messages_in_each_language(self):
        examples, labels = attribute_examples.dataset()
        self.assertEqual([prompt(x.state, x.message) for x in examples], list(labels))
        totals = Counter(labels.values())
        self.assertEqual(set(totals), set(attribute_examples.FEATURES) | {""})
        self.assertEqual(len(totals), 75)
        self.assertGreater(totals.pop(""), 0)
        self.assertEqual(len(set(totals.values())), 1)
        for name, features in attribute_examples.FEATURES.items():
            for pair in features:
                for phrase in pair:
                    matches = {k for t, k in labels.items() if phrase in t}
                    self.assertIn(name, matches)
                    self.assertIn("", matches)

    def test_load_rejects_a_partial_or_corrupt_classifier(self):
        with np.load(CHECKPOINT, allow_pickle=False) as data:
            limited = {k: data[k] for k in data.files if k.startswith("attribute")}
            baseline = data["purpose_weight"]

        class Arrays(dict):
            @property
            def files(self):
                return list(self)

        self.assertIsNone(ContextReadout._recognizer(Arrays(), baseline, "attribute"))
        bad = Arrays(limited)
        bad["attribute_weight"] = bad["attribute_weight"].copy()
        bad["attribute_weight"][0, 1] = np.nan
        with self.assertRaises(ValueError):
            ContextReadout._recognizer(bad, baseline, "attribute")
        for missing in limited:
            bad = Arrays(limited)
            del bad[missing]
            with self.assertRaises(ValueError):
                ContextReadout._recognizer(bad, baseline, "attribute")


class TestControls(unittest.TestCase):
    def test_same_execution_with_exact_previous_weights(self):
        with clauses.service(clauses.CONTROL) as root:
            path = root / "backend/data/review_policy.npz"
            self.assertFalse(path.samefile(CHECKPOINT))
            self.assertEqual(sha(path), clauses.chat.protocol(clauses.PREVIOUS)["review_sha256"])
            for name in clauses.CHANGES:
                self.assertEqual(sha(root / name), sha(clauses.TASKS.parents[1] / name))

    def test_only_attribute_arrays_are_removed(self):
        with clauses.service(clauses.NO_ATTRIBUTES) as root:
            path = root / "backend/data/review_policy.npz"
            with (
                np.load(CHECKPOINT, allow_pickle=False) as full,
                np.load(path, allow_pickle=False) as result,
            ):
                self.assertEqual(
                    set(full.files) - set(result.files),
                    {"attributes", "attribute_sha256", "attribute_gate", "attribute_weight"},
                )
                self.assertTrue(all(np.array_equal(full[k], result[k]) for k in result.files))
                self.assertIn("clauses", result.files)
                self.assertIn("orders", result.files)

    def test_replay_does_not_modify_the_original_model(self):
        from types import SimpleNamespace

        ctx = SimpleNamespace(clauses=[1], orders=[3], attributes=(1, 2))
        with intervene(ctx, clauses.CONTROL):
            self.assertFalse(ctx.clauses)
            self.assertFalse(ctx.orders)
            self.assertIsNone(ctx.attributes)
        self.assertEqual(ctx.clauses, [1])
        self.assertEqual(ctx.orders, [3])
        self.assertEqual(ctx.attributes, (1, 2))
