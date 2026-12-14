from __future__ import annotations

import unittest
from contextlib import ExitStack
from unittest.mock import patch

import numpy as np

from backend import retrieval
from backend.constraints import Constraints
from backend.ltr_features import FeatureIndex
from backend.visual_category import CategoryIndex, CategoryPolicy, Prediction


def product(i, article, color="Black", **options):
    return {
        "id": str(i),
        "subcategory": article,
        "color": color,
        "price": 50,
        "inventory_status": "in_stock",
        "brand": "A",
        **options,
    }


class CategoryTests(unittest.TestCase):
    def test_excluded_reference_is_equivalent_to_refitting_without_its_row(self):
        rng = np.random.default_rng(342)
        images, text = rng.normal(size=(2, 8, 5))
        products = [product(i, a) for i, a in enumerate("aaabbbcd")]
        index = CategoryIndex(products, images, text)
        for i in range(len(products)):
            keep = np.arange(len(products)) != i
            refit = CategoryIndex(products[:i] + products[i + 1 :], images[keep], text[keep])
            for vector in (images[i], rng.normal(size=5)):
                actual = index.predict(vector, str(i))
                expected = refit.predict(vector)
                self.assertFalse(actual.exact)
                self.assertEqual(list(actual.support), list(expected.support))
                np.testing.assert_allclose(
                    list(actual.support.values()), list(expected.support.values()), atol=1e-12
                )
        self.assertTrue(index.predict(images[0]).exact)

    def test_exact_match_and_conflicting_duplicates(self):
        v = np.array([[1, 0], [1, 0], [0, 1]])
        items = [product("a", "bag"), product("b", "hat"), product("c", "shoe")]
        index = CategoryIndex(items, v, v)
        self.assertEqual(index.predict([1, 0]), Prediction({"bag": 0.5, "hat": 0.5}, False))
        self.assertEqual(index.predict([2, 0], "a"), Prediction({"hat": 1.0}, True))
        self.assertEqual(index.predict([0, 1]).article, "shoe")
        self.assertIsNone(CategoryIndex(items[:1], v[:1], v[:1]).predict([1, 0], "a"))

    def test_malformed_alignment_and_vectors(self):
        products = [product(0, "hat"), product(1, "bag")]
        v = np.eye(2)
        index = CategoryIndex(products, v, v)
        for invalid in ([0, 0], [np.inf, 1], [np.nan, 1], [[0, 1]], [1, 2, 3]):
            with self.assertRaises(ValueError):
                index.predict(invalid)
        for invalid in (v[:1], np.array([[1, np.nan], [0, 1]])):
            with self.assertRaises(ValueError):
                CategoryIndex(products, invalid, v)
        with self.assertRaises(ValueError):
            CategoryIndex([products[0]] * 2, v, v)

    def test_gate_conditions_on_eligible_types_and_preserves_all_filters(self):
        items = [
            product(0, "hat"),
            product(1, "hat", "White"),
            product(2, "hat", brand="B"),
            product(3, "hat", price=80),
            product(4, "hat", inventory_status="sold_out"),
            product(5, "hat"),
            product(6, "bag", "Blue"),
            product(7, "shoe"),
            product(8, "belt"),
        ]
        filters = Constraints(
            colors=frozenset({"black"}),
            brands=frozenset({"a"}),
            max_price=80,
            max_inclusive=False,
            in_stock=True,
        )
        v = np.eye(len(items))
        index = CategoryIndex(items, v, v)
        prediction = Prediction({"hat": 0.54, "bag": 0.23, "shoe": 0.14, "belt": 0.09}, False)
        derived, seeds = index.route(prediction, v[0], filters, "0", CategoryPolicy())
        self.assertEqual(derived.subcategories, {"hat", "shoe"})
        self.assertEqual(seeds, ["5", "7"])
        self.assertFalse(filters.subcategories)
        self.assertTrue(all(filters.matches(items[int(i)]) for i in seeds))
        unconstrained, expanded = index.route(prediction, v[0], filters, "0", CategoryPolicy(gate="off"))
        self.assertEqual(filters, unconstrained)
        self.assertEqual(expanded, ["5", "7", "8"])

    def test_unavailable_guess_keeps_explicit_filters_exact_anchor_can_abstain(self):
        products = [product(0, "bag"), product(1, "shoe", "White")]
        v = np.eye(2)
        index = CategoryIndex(products, v, v)
        filters = Constraints(colors=frozenset({"white"}))
        guess = Prediction({"bag": 0.98, "shoe": 0.02}, False)
        actual, seeds = index.route(guess, v[0], filters, None, CategoryPolicy())
        self.assertEqual((actual, seeds), (filters, ["1"]))
        for prediction, policy in [
            (index.predict(v[0]), CategoryPolicy()),
            (guess, CategoryPolicy(gate="first")),
        ]:
            actual, seeds = index.route(prediction, v[0], filters, None, policy)
            self.assertEqual(actual.subcategories, {"bag"})
            self.assertEqual(seeds, [])
            self.assertFalse(any(actual.matches(p) for p in products))

    def test_reranking_is_stable_within_type_and_preserves_input(self):
        rows = [product(i, key, match_debug={"old": i}) for i, key in enumerate("baaca")]
        pred = Prediction({"a": 0.67, "b": 0.27, "c": 0.06}, False)
        ranked = pred.rerank(rows)
        self.assertEqual([p["id"] for p in ranked], ["1", "2", "0", "4", "3"])
        self.assertEqual(ranked[0]["match_debug"]["article_support"], 0.67)
        self.assertEqual(ranked[2]["match_debug"]["pre_article_rank"], 1)
        self.assertEqual(rows[1]["match_debug"], {"old": 1})
        self.assertEqual(pred.rerank([]), [])


class RetrievalCategoryTests(unittest.TestCase):
    def setUp(self):
        self.items = [
            product(0, "hats", "White"),
            product(1, "bags"),
            product(2, "shoes"),
            product(3, "belts"),
            product(4, "hats"),
            product(5, "hats", price=80),
            product(6, "hats", inventory_status="sold_out"),
        ]
        self.v = np.eye(len(self.items))
        self.index = CategoryIndex(self.items, self.v, self.v)
        stack = self.enterContext(ExitStack())
        for key, value in {
            "use_mock_openai": True,
            "use_local_text_embeddings": False,
            "local_ranker": "rules",
            "enable_reranking": True,
            "enable_llm_reranking": False,
            "visual_category_policy": "adaptive",
        }.items():
            stack.enter_context(patch.object(retrieval.settings, key, value))
        stack.enter_context(
            patch.object(retrieval, "get_lexical_index", return_value=retrieval.LexicalIndex(self.items))
        )
        stack.enter_context(patch.object(retrieval, "load_catalog", return_value=self.items))
        stack.enter_context(
            patch.object(retrieval, "find_similar_products_by_image", return_value=self.items[:4])
        )
        stack.enter_context(
            patch.object(retrieval, "find_similar_products_by_text", return_value=self.items[1:4])
        )
        stack.enter_context(patch.object(retrieval, "get_text_embedding", return_value=self.v[1]))
        self.encode = stack.enter_context(
            patch.object(retrieval, "get_image_embedding", return_value=self.v[0])
        )
        self.lookup = stack.enter_context(
            patch.object(retrieval, "category_index", return_value=self.index)
        )

    def test_default_pulls_an_eligible_item_outside_both_top_lists(self):
        filters = Constraints(max_price=70, in_stock=True, colors=frozenset({"black"}))
        args = {"query": "a version", "mode": "multimodal", "image": object(), "constraints": filters}
        result = retrieval.retrieve_products_debug(**args)
        self.encode.assert_called_once()
        self.assertEqual(result["visual_category"]["allowed"], ["hats"])
        self.assertEqual([p["id"] for p in result["final_results"]], ["4"])
        self.assertTrue(result["final_results"][0]["match_debug"]["article_seed"])
        self.assertEqual(filters.subcategories, frozenset())
        with patch.object(retrieval.settings, "visual_category_policy", "legacy"):
            old = retrieval.retrieve_products_debug(**args)
            self.assertNotIn("visual_category", old)
            self.assertNotIn("4", [p["id"] for p in old["candidate_pool"]])
        self.lookup.assert_called_once()

    def test_policy_skips_new_targets_intents_and_unrelated_modes(self):
        for text, mode in [
            ("black bags", "multimodal"),
            ("black, no hats", "multimodal"),
            ("black for running", "multimodal"),
            ("like this", "multimodal"),
            ("black", "image"),
            ("under $70", "text"),
        ]:
            retrieval.retrieve_products_debug(query=text, image_embedding=self.v[0], mode=mode)
        retrieval.retrieve_products_debug(query="black", mode="multimodal")
        with patch.object(retrieval.settings, "use_mock_openai", False):
            retrieval.retrieve_products_debug(query="black", mode="multimodal", image_embedding=self.v[0])
        self.lookup.assert_not_called()
        self.encode.assert_not_called()

    def test_negative_color_and_price_lower_bound_trigger_the_same_policy(self):
        for text in ("not white", "over $60"):
            result = retrieval.retrieve_products_debug(
                query=text, image_embedding=self.v[0], mode="multimodal"
            )
            self.assertTrue(result["visual_category"]["exact"])
            self.assertTrue(result["final_results"])
            for item in result["final_results"]:
                self.assertEqual(item["subcategory"], "hats")
                self.assertNotEqual(item["color"], "White")

    def test_frozen_ltr_runs_before_the_article_adjustment(self):
        features = FeatureIndex(self.items, self.v, self.v)
        with (
            patch.object(retrieval.settings, "local_ranker", "ltr-guarded"),
            patch("backend.ltr_features.feature_index", return_value=features),
            patch("backend.ltr.get_ranker") as model,
        ):
            model.return_value.rerank.side_effect = lambda products, *a, **kw: list(reversed(products))
            result = retrieval.retrieve_products_debug(
                query="black",
                image_embedding=self.v[0],
                mode="multimodal",
                category_policy=CategoryPolicy(gate="off"),
            )
            self.assertTrue(model.return_value.rerank.call_args.kwargs["guarded"])
            prior = result["ltr_reranked"]
            expected = self.index.predict(self.v[0]).rerank(prior)[:3]
            self.assertEqual(result["final_results"], expected)
            self.assertTrue(all("article_score" not in p["match_debug"] for p in prior))

    def test_reserved_slots_do_not_change_normalized_scores_or_reintroduce_exclusions(self):
        scores = {str(i): 6 - i for i in range(6)}
        args = (scores, {}, {}, {}, 3, 0, 1, 0, Constraints(in_stock=True), "5", {})
        base = retrieval._merge_candidates(*args)
        result = retrieval._merge_candidates(*args, reserved=("4", "5", "6"))
        self.assertEqual([p["id"] for p in result], ["0", "1", "4"])
        self.assertEqual(base[:2], result[:2])
        # The original fusion range, including the low score of the excluded row, is [1, 6].
        self.assertEqual(result[-1]["match_debug"]["base_hybrid_score"], (2 - 1) / (6 - 1))
