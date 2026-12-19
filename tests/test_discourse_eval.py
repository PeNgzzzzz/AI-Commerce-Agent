"""Check the held-out protocol using existing development data only."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from backend.constraints import CatalogVocabulary
from backend.embeddings import load_catalog
from eval import chat_sessions as chat
from eval import description_examples, discourse, purpose_probe
from eval import implicit_returns as probes
from eval.dataset import load_queries
from eval.generalization import sha
from eval.interruption_protocol import wording_mask
from eval.policy_examples import catalog


class TestDescriptionProbes(unittest.TestCase):
    def test_price_and_priority_pairs_have_distinguishable_catalog_outcomes(self):
        from copy import deepcopy

        products = [
            {
                "id": n,
                "price": n,
                "rating": 3 + n / 10,
                "subcategory": "shirts",
                "color": "red",
                "brand": "a",
            }
            for n in range(1, 5)
        ]

        def variant(field, amount):
            limit = {"max_price": amount, "max_inclusive": True}
            return {
                "id": "control",
                "field": field,
                "turns": [{"filters": limit}, {"filters": limit}, {"among": [1, 2]}],
            }

        a, b = variant("budget", 3), variant("budget", 4)
        c = variant("priority", 3)
        discourse.check_effects([a, b, c, c], products)
        for sample in ([a, a], [variant("priority", 4), variant("priority", 4)]):
            with self.assertRaises(ValueError):
                discourse.check_effects(sample, products)
        tied = deepcopy(products)
        tied[1]["rating"] = tied[0]["rating"]
        with self.assertRaises(ValueError):
            discourse.check_effects([c, c], tied)

    def test_visible_effects_require_two_correct_endings_and_comparable_products(self):
        from types import SimpleNamespace

        def example(field, ids, selection, *, passed=True):
            def row(items, ok=True):
                agent = {"visible_ids": list(items), "selected": [selection]}
                return {"passed": ok, "response": {"agent": agent}}

            return SimpleNamespace(case={"field": field}, rows=[row("uvw", passed), row(ids), row(ids)])

        pairs = [
            example("budget", "abc", 1),
            example("budget", "cba", 1),
            example("budget", "abc", 1),
            example("budget", "abd", 1),
            example("priority", "abc", 1),
            example("priority", "abc", 2),
            example("priority", "abc", 1),
            example("priority", "abc", 1),
            example("priority", "abc", 1),
            example("priority", "cab", 2),
            example("priority", "abc", 1),
            example("priority", "abc", 3, passed=False),
        ]
        self.assertEqual(discourse.matched_effects(pairs), (2, 1, 3, 2, 1))

    def test_identical_request_and_separate_filter_histories(self):
        cold = load_queries(purpose_probe.TASKS)
        warm = list(map(probes.contextual, cold))
        with (
            TemporaryDirectory() as work,
            patch.object(probes, "USES", purpose_probe.TASKS),
            patch.object(probes, "TASKS", Path(work) / "paired.jsonl"),
        ):

            def save():
                probes.TASKS.write_text("".join(json.dumps(e) + "\n" for e in warm))

            save()
            self.assertEqual(probes.design(), {"task_sha256": sha(probes.TASKS), "turns": 5 * len(cold)})
            for plain, dialogue in zip(cold, warm, strict=True):
                start, description, edit, back, restore = dialogue["turns"]
                self.assertEqual(description, plain["turns"][0])
                self.assertNotEqual(
                    start["filters"]["subcategories"], description["require"]["subcategories"]
                )
                self.assertNotIn("subcategories", edit["filters"])
                self.assertEqual(start["filters"], back["filters"])
                self.assertEqual(restore["filters"], {**edit["filters"], **description["require"]})
            for i in (1, 2, 4):
                copy = warm[0]
                warm[0] = probes.contextual(cold[0])
                warm[0]["turns"][i] = {**warm[0]["turns"][i], "say": "Some other question"}
                save()
                with self.assertRaises(ValueError):
                    probes.design()
                warm[0] = copy

    def test_priced_variant_retains_exactly_the_same_product_requirement(self):
        cases = load_queries(purpose_probe.TASKS)
        prices = [probes.with_price(c) for c in cases]
        with (
            TemporaryDirectory() as temp,
            patch.object(probes, "USES", purpose_probe.TASKS),
            patch.object(probes, "PRICED", Path(temp) / "price.jsonl"),
        ):

            def save():
                probes.PRICED.write_text("".join(json.dumps(c) + "\n" for c in prices))

            save()
            self.assertEqual(probes.priced_design()["turns"], 2 * len(cases))
            for case, test in zip(cases, prices, strict=True):
                original = case["turns"][0]
                question = test["turns"][1]
                self.assertTrue(question["say"].startswith(original["say"]))
                self.assertEqual(question["require"], original["require"])
                self.assertEqual(question["protect"], question["filters"])
            prices[0]["turns"][1]["filters"]["max_price"] = 140
            save()
            with self.assertRaises(ValueError):
                probes.priced_design()

    def test_descriptions_include_positive_and_negative_examples_in_each_language_context(self):
        rows, labels = description_examples.dataset()
        self.assertEqual(len(rows), len(labels))
        names = {k: (en, zh) for k, en, zh, *_ in catalog()}
        self.assertEqual({key for key in labels.values() if key}, set(names))
        mask = wording_mask(CatalogVocabulary(load_catalog()), names)
        held = {
            mask(t["say"])
            for p in (*discourse.PRIOR, purpose_probe.TASKS)
            for c in load_queries(p)
            for t in c["turns"]
        }
        self.assertFalse(held.intersection(mask(r.message) for r in rows))
        self.assertEqual(
            {(r.state, bool(key)) for r, key in zip(rows, labels.values(), strict=True)},
            {(m, b) for m in description_examples.MODES for b in (True, False)},
        )

    def test_controls_restore_the_exact_parent_weights_and_use_current_code(self):
        from backend.review import CHECKPOINT

        with discourse.service(discourse.CONTROL) as root:
            path = root / "backend/data/review_policy.npz"
            self.assertEqual(sha(path), chat.protocol(discourse.PREVIOUS)["review_sha256"])
            self.assertNotEqual(sha(path), sha(CHECKPOINT))
            for name in discourse.CHANGES:
                self.assertEqual(sha(root / name), sha(discourse.TASKS.parents[1] / name))
