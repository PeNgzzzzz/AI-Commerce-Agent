from __future__ import annotations

import json
import math
import unittest
from unittest.mock import patch

from eval.build_queries import BENCHMARK, CATALOG, LEGACY, build_queries, render
from eval.build_unseen import UNSEEN
from eval.dataset import load_queries, validate_queries
from eval.eval_retrieval import candidate_table, evaluate
from eval.metrics import evaluate_query, paired_comparison, relevance, summarize


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.products = json.loads(CATALOG.read_text(encoding="utf-8"))
        cls.by_id = {p["id"]: p for p in cls.products}

    def test_reproducible_disjoint_splits_and_label_coverage(self):
        queries = load_queries(BENCHMARK)
        validate_queries(queries, self.by_id)
        self.assertEqual(BENCHMARK.read_text(encoding="utf-8"), render(CATALOG))
        self.assertEqual(build_queries(self.products[::-1]), queries)
        self.assertGreaterEqual(len(queries), 300)
        self.assertEqual(len({(q.get("query"), q.get("image_product_id")) for q in queries}), len(queries))
        for split in ("dev", "test"):
            group = [q for q in queries if q["split"] == split]
            self.assertEqual({q["mode"] for q in group}, {"text", "multimodal", "image"})
            self.assertTrue(
                {"exact", "similar", "change-color", "no-match", "exclude", "paraphrase"}
                <= {q["task"] for q in group}
            )
        self.assertEqual(
            {p["subcategory"] for p in self.products}, {q["expected_subcategories"][0] for q in queries}
        )

    def test_unseen_references_and_catalog_splits_are_disjoint(self):
        external = load_queries(UNSEEN)
        validate_queries(load_queries(BENCHMARK) + external, self.by_id)
        self.assertEqual(len({q["pixels_sha256"] for q in external}), len(external))
        self.assertEqual(len(external), 2 * len({p["subcategory"] for p in self.products}))
        row = dict(external[0], external_image_id=self.products[0]["id"])
        with self.assertRaises(ValueError):
            validate_queries([row], self.by_id)

    def test_offline_dev_guard(self):
        queries = [q for q in load_queries(BENCHMARK) if q["mode"] == "text" and q["split"] == "dev"]
        summary = evaluate(queries, self.by_id, 20, "bm25-rules", set())["summary"]
        self.assertGreaterEqual(summary["strict_hit_at_3"], 0.90)
        self.assertGreaterEqual(summary["ndcg_at_5"], 0.90)
        self.assertEqual(summary["no_match_accuracy"], 1)

    def test_stale_and_invalid_annotations_fail_early(self):
        row = {
            "id": "a",
            "split": "dev",
            "mode": "image",
            "image_product_id": "4471",
            "relevance": {"4477": 1},
        }
        for rows in (
            [row, row],
            [dict(row, relevance={"absent": 1})],
            [dict(row, relevance={"4471": 2})],
            [dict(row, negative_product_ids=["4477"])],
            [dict(row, relevance={"4477": 0})],
            [row, dict(row, split="test", id="b")],
            [dict(row, relevance={})],
        ):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                validate_queries(rows, self.by_id)

    def test_legacy_images_are_never_their_own_positives(self):
        queries = load_queries(LEGACY)
        validate_queries(queries, self.by_id)
        self.assertEqual(len(queries), 18)
        for q in queries:
            self.assertNotIn(q.get("image_product_id"), relevance(q))

    def test_debug_does_not_issue_another_search_or_pass_gold_filters(self):
        q = {
            "id": "change",
            "mode": "multimodal",
            "image_product_id": "4471",
            "query": "like this in black",
            "relevance": {"4477": 1},
            "constraints": {"color": "Black"},
        }
        payload = {k: [] for k in ("candidate_pool", "heuristic_reranked", "llm_reranked", "final_results")}
        with (
            patch("eval.eval_retrieval.retrieve_products_debug", return_value=payload) as retrieve,
            patch("eval.eval_retrieval.load_query_image", return_value=object()),
        ):
            result = evaluate([q], self.by_id, 20, "rules", {"change"})
        retrieve.assert_called_once()
        self.assertEqual(retrieve.call_args.kwargs["exclude_id"], "4471")
        self.assertNotIn("constraints", retrieve.call_args.kwargs)
        self.assertEqual(len(result["debug_dumps"]), 1)
        self.assertEqual(result["rows"][0]["miss_stage_at_3"], "candidate")


class MetricTests(unittest.TestCase):
    def setUp(self):
        self.query = {
            "id": "graded",
            "mode": "text",
            "query": "black shorts",
            "relevance": {"a": 2, "b": 1},
            "constraints": {"color": "Black"},
            "negative_product_ids": ["c"],
        }
        self.a = {"id": "a", "color": "Black", "name": "black shorts"}
        self.b = {"id": "b", "color": "Black", "name": "black shorts"}
        self.c = {"id": "c", "color": "White", "name": "white shorts"}

    def test_ranking_and_constraints(self):
        row = evaluate_query(self.query, [self.c, self.b], 10)
        self.assertEqual(row["strict_hit_at_1"], 0)
        self.assertEqual(row["strict_hit_at_3"], 1)
        self.assertEqual(row["strict_mrr"], 0.5)
        self.assertEqual(row["recall_at_k"], 0.5)
        self.assertAlmostEqual(row["ndcg_at_5"], (1 / math.log2(3)) / (3 + 1 / math.log2(3)))
        self.assertEqual(row["constraint_satisfaction_at_3"], 0)
        self.assertEqual(row["hard_negative_hit_at_3"], 1)
        best = evaluate_query(self.query, [self.a, self.b], 10)
        self.assertEqual(best["ndcg_at_5"], 1)
        self.assertEqual(best["constraint_satisfaction_at_3"], 1)
        self.assertEqual(evaluate_query(self.query, [], 10)["constraint_satisfaction_at_3"], 0)

    def test_missing_labels_and_diagnostics_have_separate_denominators(self):
        rows = [
            evaluate_query(dict(self.query, expected_keywords=["black"]), [self.a], 1),
            evaluate_query(self.query, [], 2),
            evaluate_query(
                {
                    "id": "id",
                    "mode": "image",
                    "image_product_id": "a",
                    "task": "exact",
                    "relevance": {"a": 1},
                },
                [self.a],
                3,
            ),
            evaluate_query({"id": "empty", "mode": "text", "expect_empty": True, "relevance": {}}, [], 100),
        ]
        summary = summarize(rows)
        self.assertEqual(summary["strict_hit_at_3"], 0.5)
        self.assertEqual(summary["denominators"]["strict_hit_at_3"], 2)
        self.assertEqual(summary["semantic_keyword_hit_at_3"], 1)
        self.assertEqual(summary["denominators"]["semantic_keyword_hit_at_3"], 1)
        self.assertIsNone(summary["by_mode"]["image"]["strict_hit_at_3"])
        self.assertEqual(summary["no_match_accuracy"], 1)
        self.assertEqual(summary["exact_hit_at_1"], 1)
        self.assertEqual(summary["p50_latency_ms"], 2)
        self.assertEqual(summary["p95_latency_ms"], 100)

    def test_paired_deltas_use_common_queries_and_article_clusters(self):
        rows = [
            {"id": str(i), "article_group": str(i % 2), "mode": "text", "ndcg_at_5": 0.5} for i in range(4)
        ]
        new = [dict(row, ndcg_at_5=1 if row["article_group"] == "0" else 0) for row in rows]
        new.append({"id": "unpaired"})
        a = paired_comparison(rows, new)["text"]
        self.assertEqual(a["pairs"], 4)
        self.assertEqual(a["groups"], 2)
        self.assertEqual(a["wins"], 2)
        self.assertEqual(a["losses"], 2)
        self.assertEqual(a["ndcg_at_5_delta"], 0)
        self.assertEqual(a["bootstrap_95"], [-0.5, 0.5])

    def test_reject_duplicates_and_source_leakage(self):
        with self.assertRaises(ValueError):
            evaluate_query(self.query, [self.a, self.a], 1)
        with self.assertRaises(ValueError):
            evaluate_query(dict(self.query, image_product_id="c"), [self.c, self.a], 1)
        with self.assertRaisesRegex(ValueError, "candidate pool"):
            evaluate_query(self.query, [self.a], 1, candidate_pool=[self.c])
        with self.assertRaisesRegex(ValueError, "leaked reference"):
            evaluate_query(
                dict(self.query, image_product_id="c"), [self.a], 1, candidate_pool=[self.a, self.c]
            )

    def test_pool_ceiling_and_top_three_miss_partition(self):
        available = [self.c, {"id": "d"}, {"id": "e"}, self.b]
        missed = evaluate_query(self.query, available, 1, candidate_pool=available)
        no_positive = evaluate_query(self.query, [], 1, candidate_pool=[])
        hit = evaluate_query(self.query, [self.a, self.b], 1, candidate_pool=[self.b, self.a])
        self.assertEqual(missed["candidate_hit"], 1)
        self.assertEqual(missed["candidate_recall"], 0.5)
        self.assertAlmostEqual(missed["candidate_ndcg_ceiling_at_5"], 1 / (3 + 1 / math.log2(3)))
        self.assertGreater(missed["candidate_ndcg_ceiling_at_5"], missed["ndcg_at_5"])
        self.assertEqual(no_positive["candidate_ndcg_ceiling_at_5"], 0)
        self.assertEqual(hit["candidate_ndcg_ceiling_at_5"], 1)
        summary = summarize([missed, no_positive, hit])
        self.assertEqual(summary["miss_counts_at_3"], {"candidate": 1, "ranking": 1})
        self.assertEqual(summary["denominators"]["candidate_hit"], 3)
        self.assertIn("| text | 3 | 0.6667 | 0.5000 |", candidate_table({"summary": summary}))
