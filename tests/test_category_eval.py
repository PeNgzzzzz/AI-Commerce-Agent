from __future__ import annotations

import copy
import itertools
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

from backend.constraints import Constraints
from backend.retrieval import LexicalIndex
from backend.visual_category import CategoryPolicy
from eval import build_category_edits as build
from eval import category_benchmark as benchmark
from eval.build_unseen import pixel_digest
from eval.category_report import ARMS, intervals, paired, score
from eval.eval_retrieval import evaluate


class PhotoSelectionTests(unittest.TestCase):
    def test_id_and_decoded_pixels_exclude_index_training_and_prior_photos(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            images = folder / "images"
            images.mkdir()
            # Distinct files containing the same decoded pixels as index / training / prior.
            for i, color in enumerate([10, 30, 60, 10, 30, 60, 100, 130, 130]):
                Image.new("RGB", (4, 4), (color, color, color)).save(images / f"{i}.jpg")
            (folder / "styles.csv").write_text(
                "id,articleType,baseColour\n" + "".join(f"{n},Hats,Red\n" for n in range(9)),
                encoding="utf-8",
            )
            catalog = [
                {
                    "id": "0",
                    "image_path": "images/0.jpg",
                    "price": 45,
                    "color": "Blue",
                    "subcategory": "hats",
                }
            ]

            def ref(i):
                return {"external_image_id": str(i), "pixels_sha256": pixel_digest(images / f"{i}.jpg")}

            with (
                patch.object(
                    build,
                    "load_queries",
                    side_effect=lambda path: {build.UNSEEN: [ref(1)], build.EDITS: [ref(7)]}.get(path, []),
                ),
                patch.object(build, "training_photos", return_value=[ref(2)]),
                patch.object(build, "split_subcategories", return_value={"hats"}),
            ):
                rows = list(build.generate(catalog, folder))
                self.assertEqual(rows, list(build.generate(catalog, folder)))
                audit = list(build.generate(catalog, folder, audit=True))
                # Both 7 and the differently named copy 8 are ineligible for this round.
                self.assertEqual([r["external_image_id"] for r in audit], ["6"])
                self.assertEqual(audit[0]["id"], "hats.audit-01")
                self.assertEqual(audit[0]["query"], "This look in Blue, please.")
            self.assertEqual(len(rows), 2)
            self.assertEqual(
                {r["pixels_sha256"] for r in rows}, {ref(6)["pixels_sha256"], ref(7)["pixels_sha256"]}
            )
            self.assertTrue(all(q["split"] == "test" for q in rows))
            self.assertEqual(rows[0]["constraints"], {"subcategory": "hats", "color": "Blue"})
            self.assertEqual(rows[1]["constraints"], {"subcategory": "hats", "max_price": 45})


class PhotoAblationTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {
            "10": {"id": "10", "subcategory": "hats", "color": "Blue"},
            "20": {"id": "20", "subcategory": "bags", "color": "Blue"},
            "30": {"id": "30", "subcategory": "hats", "color": "Black"},
        }
        self.query = {
            "id": "example",
            "query": "Something similar in blue.",
            "external_image_id": "888",
            "constraints": {"subcategory": "hats", "color": "Blue"},
            "relevance": {"10": 1},
        }
        self.row = {
            "id": "example",
            "prediction": {
                "top": ["hats"],
                "nearest": "hats",
                "ridge": "hats",
                "images": "hats",
                "descriptions": "hats",
                "centroids": "hats",
                "ridge_images": "hats",
                "ridge_descriptions": "hats",
                "consensus": None,
                "exact": False,
                "allowed": ["hats"],
                "confidence": 0.95,
            },
            "pools": {k: [0] for k in ARMS.values()},
            "results": {k: ["10"] for k in ARMS},
            "us": {"legacy": 1274, "EGR": 1888},
        }

    def test_complete_factorial_and_serving_policy(self):
        policies = {benchmark.policy_for(k) for k in ("none", "E", "G", "R", "EG", "ER", "GR", "EGR")}
        self.assertEqual(
            policies,
            {
                CategoryPolicy(e, g, r)
                for e, g, r in itertools.product((True, False), ("off", "confidence"), (True, False))
            },
        )
        self.assertEqual(benchmark.policy_for("EGR"), CategoryPolicy())
        self.assertEqual(benchmark.policy_for("rules+EGR"), CategoryPolicy())
        self.assertEqual(benchmark.policy_for("legacy"), "legacy")

    def test_historical_runner_pins_legacy_and_adaptive_debug_exposes_the_gate(self):
        query = {**self.query, "mode": "multimodal"}
        stages = {k: [] for k in ("candidate_pool", "heuristic_reranked", "llm_reranked", "final_results")}
        with (
            patch("eval.eval_retrieval.load_query_image", return_value=object()),
            patch("eval.eval_retrieval.retrieve_products_debug", return_value=stages) as search,
        ):
            evaluate([query], self.catalog, 20, "rules", set())
            self.assertEqual(search.call_args.kwargs["category_policy"], "legacy")
            stages["visual_category"] = {"allowed": ["bags"]}
            result = evaluate([query], self.catalog, 20, "rules", {"example"}, category_policy="adaptive")
            self.assertEqual(search.call_args.kwargs["category_policy"], CategoryPolicy())
            self.assertEqual(result["debug_dumps"][0]["visual_category"], stages["visual_category"])

    def test_labels_never_enter_retrieval_and_a_changed_pool_fails(self):
        # Every arm sees the parsed color, never the target article or query photo ID.
        prediction = self.row["prediction"]
        calls = []

        def retrieve(**kwargs):
            calls.append(kwargs)
            item = self.catalog["10" if len(calls) == 1 else "20"]
            return {
                "candidate_pool": [item],
                "final_results": [item],
                "visual_category": {"article": "hats", **prediction},
            }

        with (
            patch.object(benchmark, "retrieve_products_debug", side_effect=retrieve),
            patch.object(benchmark, "probes", return_value=prediction),
            patch.object(
                benchmark, "get_lexical_index", return_value=LexicalIndex(list(self.catalog.values()))
            ),
            patch.object(benchmark, "get_text_embedding"),
            self.assertRaisesRegex(ValueError, "ordered pool"),
        ):
            benchmark.compare(self.query, [1, 0], 0, {"10": 0, "20": 1})
        for call in calls:
            self.assertEqual(call["constraints"], Constraints(colors=frozenset({"blue"})))
            self.assertIsNone(call["exclude_id"])

    def test_replay_rejects_unpaired_inconsistent_or_leaked_observations(self):
        self.assertEqual(paired([self.row], [self.query], self.catalog)[0]["EGR"]["hit"], 1)
        with self.assertRaisesRegex(ValueError, "suite order"):
            paired([self.row] * 2, [self.query], self.catalog)
        for key, value, pattern in [
            ("results", {"legacy": ["10"]}, "unpaired"),
            ("results", {**self.row["results"], "E": ["20"]}, "ranking"),
            ("results", {**self.row["results"], "EGR": []}, "ranking"),
            ("pools", {**self.row["pools"], "E": [-1]}, "indices"),
            ("pools", {**self.row["pools"], "G": [1]}, "gate"),
            ("pools", {**self.row["pools"], "legacy": [2]}, "explicit"),
            ("us", {"legacy": 1, "EGR": float("nan")}, "timings"),
        ]:
            with self.subTest(pattern=pattern), self.assertRaisesRegex(ValueError, pattern):
                paired([{**self.row, key: value}], [self.query], self.catalog)
        with self.assertRaisesRegex(ValueError, "reference leaked"):
            paired([self.row], [{**self.query, "image_product_id": "10"}], self.catalog)

    def test_empty_and_short_lists_are_accounted_for_and_resampling_is_paired(self):
        valid = {"10", "12", "14"}
        empty = score([], valid, set())
        partial = score(["10"], valid, {"10"})
        self.assertEqual((empty["strict"], empty["hit"], empty["empty"]), (0, 0, 1))
        self.assertEqual((partial["strict"], partial["correct"], partial["slots"]), (1, 1, 3))
        self.assertLess(partial["ndcg"], 0.5)
        self.assertEqual(score(["10"], {"10"}, {"10"})["ndcg"], 1)
        before = score(["20"], valid, {"20"})
        groups = [self.query, copy.deepcopy(self.query)]
        groups[1]["constraints"]["subcategory"] = "shoes"
        rows = [{"old": before, "new": partial}] * 2
        values = intervals(rows, groups, "old", "new")
        np.testing.assert_allclose(values[:, 0], [100, 100, -100, 100 / 3])
        np.testing.assert_equal(values[:, 0], values[:, 1])
