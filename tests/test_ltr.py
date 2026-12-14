from __future__ import annotations

import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from backend import retrieval
from backend.ltr import Ranker, score_order
from backend.ltr_features import FEATURE_NAMES, SIGNALS, FeatureIndex
from eval.augment_ltr import training_photos
from eval.eval_ltr import compare_one, compare_rows
from eval.ltr_data import (
    FOLDS,
    Pool,
    development_hash,
    fold_ids,
    fold_indices,
    save_examples,
)
from eval.train_ltr import fit


def product(pid, sub):
    return {"id": pid, "subcategory": sub, "name": sub, "match_debug": dict.fromkeys(SIGNALS, 0)}


def example(article, **overrides):
    query = {
        "id": article,
        "expected_subcategories": [article],
        "task": "similar",
        "split": "dev",
        "mode": "image",
        "relevance": {article: 2},
        **overrides,
    }
    return Pool(query, [article, "negative"], np.zeros((2, len(FEATURE_NAMES)), dtype="float32"))


class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.products = [product("0", "shoes"), product("1", "bags"), product("2", "shoes")]
        images = np.array([[1, 0], [0.8, 0.6], [0, 1]], dtype="float32")
        self.index = FeatureIndex(self.products, images, images)
        self.vectors = {"text": [0, 1], "image": [1, 0]}

    def test_masked_neighborhood_and_both_embedding_channels(self):
        x = self.index.matrix("shoes", self.products[1:], self.vectors, "0")
        self.assertEqual(x.shape, (2, len(FEATURE_NAMES)))
        self.assertEqual(len(FEATURE_NAMES), len(set(FEATURE_NAMES)))
        np.testing.assert_allclose(x[:, FEATURE_NAMES.index("text_to_image_cos")], [0.6, 1])
        np.testing.assert_allclose(x[:, FEATURE_NAMES.index("image_to_image_cos")], [0.8, 0])
        np.testing.assert_allclose(x[:, FEATURE_NAMES.index("article_best_cos")], [0.8, 0])
        np.testing.assert_allclose(x[:, FEATURE_NAMES.index("article_mean_cos")], [0.8, 0])
        expected = 1 / (1 + 1 / np.sqrt(2))
        np.testing.assert_allclose(
            x[:, FEATURE_NAMES.index("neighbor_subcategory")], [expected, 1 - expected]
        )
        np.testing.assert_allclose(x[:, FEATURE_NAMES.index("title_overlap")], [0, 1])
        with self.assertRaisesRegex(ValueError, "Reference leaked"):
            self.index.matrix("", self.products, self.vectors, "0")

    def test_empty_absent_and_invalid_features(self):
        self.assertEqual(self.index.matrix("", [], {}, None).shape, (0, len(FEATURE_NAMES)))
        x = self.index.matrix("", self.products, {"image": [1, 0]}, None)
        self.assertTrue((x[:, FEATURE_NAMES.index("has_text")] == 0).all())
        self.assertTrue((x[:, FEATURE_NAMES.index("text_to_image_cos")] == 0).all())
        with self.assertRaisesRegex(ValueError, "Invalid LTR"):
            self.index.matrix("", self.products, {"image": [np.nan, 0]}, None)
        with self.assertRaisesRegex(ValueError, "align"):
            FeatureIndex(self.products, np.ones((3, 2)), np.ones((4, 2)))

    def test_stage_reuses_query_vectors_and_preserves_rules(self):
        products = self.products
        index = retrieval.LexicalIndex(products)
        with (
            patch.object(retrieval.settings, "use_mock_openai", True),
            patch.object(retrieval.settings, "local_ranker", "ltr-guarded"),
            patch.object(retrieval.settings, "enable_reranking", True),
            patch.object(retrieval, "get_lexical_index", return_value=index),
            patch.object(retrieval, "get_image_embedding", return_value=[1, 0]) as encode,
            patch.object(retrieval, "find_similar_products_by_image", return_value=products),
            patch("backend.ltr_features.feature_index", return_value=self.index),
            patch("backend.ltr.get_ranker") as ranker,
        ):
            ranker.return_value.rerank.side_effect = lambda items, *args, **kwargs: list(reversed(items))
            report = retrieval.retrieve_products_debug(mode="image", image=object(), exclude_id="0")
            encode.assert_called_once()
            self.assertTrue(ranker.return_value.rerank.call_args.kwargs["guarded"])
            self.assertEqual([p["id"] for p in report["candidate_pool"]], ["1", "2"])
            self.assertEqual([p["id"] for p in report["heuristic_reranked"]], ["1", "2"])
            self.assertEqual([p["id"] for p in report["final_results"]], ["2", "1"])
            baseline = retrieval.retrieve_products_debug(
                mode="image", image=object(), exclude_id="0", strategy="rules"
            )
            self.assertEqual(baseline["final_results"], report["heuristic_reranked"])
            ranker.assert_called_once()
        with (
            patch.object(retrieval.settings, "use_mock_openai", False),
            self.assertRaisesRegex(ValueError, "local CLIP"),
        ):
            retrieval.retrieve_products("shoes", strategy="ltr")


class GroupTests(unittest.TestCase):
    def test_group_split_excludes_validation_articles_and_cross_article_references(self):
        pools = [example(str(i)) for i in range(10)]
        pools.extend(example(str(i), task="train-color") for i in range(10))
        ids = fold_ids(pools)
        source = next(i for i in range(10) if ids[i] != ids[0])
        pools[source].query["image_product_id"] = "0"
        valid_indices = []
        for fold in range(FOLDS):
            train, valid = fold_indices(pools, ids, fold)
            valid_indices.extend(valid)
            self.assertTrue({pools[i].article for i in train}.isdisjoint(pools[i].article for i in valid))
            self.assertTrue(all(not pools[i].training_only for i in valid))
            reserved = set().union(*(pools[i].annotations for i in valid))
            self.assertTrue(all(pools[i].annotations.isdisjoint(reserved) for i in train))
            if fold == ids[0]:
                self.assertNotIn(source, train)
        self.assertEqual(sorted(valid_indices), list(range(10)))

    def test_test_split_blocked_before_training_or_serialization(self):
        pool = example("x", split="test")
        with self.assertRaises(ValueError):
            fold_ids([pool])
        with self.assertRaises(ValueError):
            development_hash([pool.query])
        with self.assertRaises(ValueError):
            save_examples(None, [pool], [0])
        with self.assertRaises(ValueError):
            training_photos({}, [pool.query], None)
        with self.assertRaises(ValueError):
            fit([pool], FEATURE_NAMES, 7, 10)

    def test_uninformative_pools_retained_outside_fitting(self):
        self.assertTrue(example("x").informative)
        for pool in (
            example("x", task="exact"),
            example("x", expect_empty=True),
            example("x", relevance={"x": 1, "negative": 1}),
            example("x", relevance={"missing": 1}),
        ):
            self.assertFalse(pool.informative)
            with self.assertRaises(ValueError):
                fit([pool], FEATURE_NAMES, 7, 10)


class PolicyTests(unittest.TestCase):
    def test_stable_ties_and_image_protection(self):
        x = np.zeros((5, len(FEATURE_NAMES)))
        scores = np.array([0, 1, 1, 4, 5])
        self.assertEqual(score_order(scores, x, "image").tolist(), [4, 3, 1, 2, 0])
        self.assertEqual(score_order(scores, x, "image", guarded=True).tolist(), [1, 2, 0, 4, 3])
        x[0, FEATURE_NAMES.index("image_to_image_cos")] = 1
        self.assertEqual(score_order(scores, x, "image", guarded=True).tolist(), [0, 1, 2, 4, 3])
        x[:, FEATURE_NAMES.index("has_text")] = 1
        self.assertEqual(score_order(scores, x, "multimodal", guarded=True).tolist(), [4, 3, 1, 2, 0])
        x[1, FEATURE_NAMES.index("intent_filter_score")] = 0.5
        self.assertEqual(score_order(scores, x, "multimodal", guarded=True).tolist(), list(range(5)))
        with self.assertRaises(ValueError):
            score_order(np.array([np.nan]), x[:1], "text")

    def test_missing_stale_and_corrupt_models_fail_explicitly(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch("backend.ltr.index_signature", return_value={"schema": 1}),
        ):
            path = Path(folder)
            with self.assertRaisesRegex(FileNotFoundError, "make train-ltr"):
                Ranker(path)
            (path / "model.txt").write_text("invalid")
            (path / "model.json").write_text(json.dumps({"signature": {}}))
            with self.assertRaisesRegex(ValueError, "features changed"):
                Ranker(path)
            (path / "model.json").write_text(
                json.dumps({"signature": {"schema": 1}, "model_sha256": "wrong"})
            )
            with self.assertRaisesRegex(ValueError, "manifest"):
                Ranker(path)

    def test_paired_comparison_rejects_changed_candidates_or_queries(self):
        query = example("a").query
        products = [product("1", "a"), product("2", "b")]
        responses = [
            ({"candidate_pool": order, "heuristic_reranked": order, "final_results": order}, 1)
            for order in (products, products[::-1])
        ]
        with (
            patch("eval.eval_ltr.retrieve", side_effect=responses),
            self.assertRaisesRegex(ValueError, "candidate pool"),
        ):
            compare_one(query, {}, 1, 0)
        with self.assertRaisesRegex(ValueError, "identical queries"):
            compare_rows([{"id": "a"}], [{"id": "b"}])


@unittest.skipUnless(
    os.environ.get("RUN_LTR_INTEGRATION") == "1", "Run make test-ltr with LightGBM installed"
)
class NativeRankerTests(unittest.TestCase):
    def test_native_fit_serialize_and_rerank(self):
        groups = [example(str(i)) for i in range(80)]
        for i, p in enumerate(groups):
            if i % 2:
                p.ids.reverse()
            p.features[:, 0] = np.array(p.labels) / 2
        booster = fit(groups, FEATURE_NAMES, 7, 10)
        data = booster.model_to_string().encode()
        with tempfile.TemporaryDirectory() as folder, patch("backend.ltr.index_signature", return_value={}):
            path = Path(folder)
            (path / "model.txt").write_bytes(data)
            (path / "model.json").write_text(
                json.dumps({"signature": {}, "model_sha256": hashlib.sha256(data).hexdigest()})
            )
            ranker = Ranker(path)
            result = ranker.rerank(
                [product(pid, "A") for pid in groups[1].ids], groups[1].features, "text", guarded=False
            )
            self.assertEqual([p["id"] for p in result], ["1", "negative"])
            self.assertEqual(result[0]["match_debug"]["rule_position"], 2)
            self.assertGreater(result[0]["match_debug"]["ltr_score"], result[1]["match_debug"]["ltr_score"])
