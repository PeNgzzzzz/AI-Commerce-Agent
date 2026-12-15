"""Protocol tests that require neither remote datasets nor locally trained models."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from eval import (
    feedback_cases,
    preference_report,
    retail_benchmark,
    retail_data,
    retail_report,
)
from eval.build_queries import CATALOG
from eval.personalization_metrics import interval


class FeedbackCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = {str(p["id"]): p for p in json.loads(CATALOG.read_text())}
        cls.split = feedback_cases.partitions(cls.catalog)

    def test_disjoint_users_articles_and_time_prefixes(self):
        owners = set()
        seen_articles = set()
        for split, articles in self.split.items():
            with self.subTest(split=split):
                self.assertTrue(seen_articles.isdisjoint(articles))
                seen_articles.update(articles)
                shoppers = set()
                for article in articles:
                    histories = {}
                    for c in feedback_cases.cases(self.catalog, article):
                        self.assertTrue(set(c.prefix).isdisjoint(c.pool))
                        self.assertTrue(c.positives and c.positives < set(c.pool))
                        self.assertTrue(all(pid in c.prefix and days > 0 for days, _, pid, _ in c.events))
                        days = [e[0] for e in c.events]
                        self.assertEqual(days, sorted(days, reverse=True))
                        if c.step:
                            previous = histories.get(c.shopper, ())
                            self.assertEqual(c.events[: len(previous)], previous)
                        histories[c.shopper] = c.events
                        shoppers.add(c.shopper)
                self.assertTrue(owners.isdisjoint(shoppers))
                owners.update(shoppers)
        self.assertEqual(seen_articles, {p["subcategory"] for p in self.catalog.values()})

    def test_swapping_preserves_candidate_pool_scenario_horizon_and_donor(self):
        cases = list(feedback_cases.cases(self.catalog, self.split["test"][0]))
        donors = {}
        for c, d in feedback_cases.shuffled(cases):
            self.assertNotEqual(c.shopper, d.shopper)
            self.assertEqual((c.step, c.scenario, c.pool), (d.step, d.scenario, d.pool))
            self.assertEqual(donors.setdefault(c.shopper, d.shopper), d.shopper)

    def test_no_op_permutation_metrics_and_tamper_detection(self):
        c = next(feedback_cases.cases(self.catalog, self.split["test"][0]))
        best = sorted(range(len(c.pool)), key=lambda i: c.pool[i] not in c.positives)
        order = "".join(map(str, best))
        self.assertEqual(preference_report.metrics(c, order)[:3], (1, 1, 1))
        self.assertEqual(preference_report.metrics(c, order[::-1])[2], 0)
        with self.assertRaises(ValueError):
            preference_report.metrics(c, order[:-1] + order[0])
        with self.assertRaises(ValueError):
            preference_report.resolve(self.catalog, [], self.split["test"])

    def test_intervals_resample_whole_groups(self):
        self.assertEqual(interval([1, -1, 1, -1], ["a", "a", "b", "b"]), "+0.0000 [+0.0000, +0.0000]")
        with self.assertRaises(ValueError):
            interval([1, float("nan")], ["a", "b"])


class RetailProtocol(unittest.TestCase):
    def test_discovery_protects_top_eight_and_does_not_repeat_seen_products(self):
        top = list(range(10))
        seen = {1, 7, 8, 9, 10}
        mixed = retail_benchmark.reserve_two(top, list(range(20)), seen)
        self.assertEqual(mixed, [*range(8), 11, 12])
        self.assertEqual(retail_benchmark.reserve_two(top, list(range(20)), set()), top)
        self.assertEqual(retail_benchmark.hit_masks(mixed, {1, 11, 15}, seen), [2, 256])

    def test_inconsistent_or_overlapping_hit_masks_cannot_pass_replay(self):
        path = Path("eval/results/retail.jsonl")
        rows = [json.loads(s) for s in path.read_text().splitlines()]
        rows[1]["hits"]["history"] = [1, 1]
        with self.assertRaisesRegex(ValueError, "hit positions"):
            retail_report.check(rows)

    def test_archive_mismatch_rejected_before_parsing(self):
        with tempfile.TemporaryDirectory() as d:
            archive = Path(d) / "sales.zip"
            archive.write_bytes(b"not the original archive")
            with self.assertRaisesRegex(ValueError, "checksum"):
                retail_data.load_baskets(archive)

    def test_purchase_filter_deduplication_and_simultaneous_invoices(self):
        sale = {"A": "536365", "B": "85123a", "D": "6", "E": "40513.35138888889", "F": "2.55", "G": "17850"}
        rows = [sale, sale, {**sale, "A": "536366", "B": "71500"}]
        rows.extend(
            {**sale, k: v} for k, v in [("A", "C536365"), ("B", "POST"), ("D", "-2"), ("F", "0"), ("G", "")]
        )
        baskets, counts = retail_data.group_sales(rows)
        self.assertEqual(counts, {"customers": 1, "rows": 8, "sale_rows": 3, "baskets": 1})
        self.assertEqual(baskets[0].items, {"85123A": 2.55, "71500": 2.55})
        self.assertNotEqual(baskets[0].customer, 17850)

    @unittest.skipUnless(importlib.util.find_spec("scipy"), "Install the optional LTR dependencies")
    def test_future_data_cannot_change_catalog_base_features_price_or_cooccurrence(self):
        start, end = retail_benchmark.window(retail_benchmark.TEST)
        basket = retail_data.Basket
        past = [basket(start - 2, 1, {"a": 1, "b": 2}), basket(start - 1, 2, {"a": 1, "c": 5})]
        future = [
            basket(start, 1, {"a": 100, "d": 9}),
            basket(start + 1, 1, {"b": 10000}),
            basket(end, 2, {"a": 1}),
            basket(start + 3, 3, {"d": 1}),
        ]
        s = retail_benchmark.Snapshot(past + future, retail_benchmark.TEST)
        other = retail_benchmark.Snapshot(past + [basket(start, 1, {"z": 3})], retail_benchmark.TEST)
        self.assertEqual(s.users, [1, 3])
        self.assertEqual(len(s.target[1].items), 2)
        self.assertEqual(s.labels(1), {s.ids["a"]})
        self.assertFalse(s.labels(3))
        self.assertEqual(s.ids, other.ids)
        self.assertEqual(s.observed(1), {s.ids["a"], s.ids["b"]})
        np.testing.assert_array_equal(s.similarity, other.similarity)
        np.testing.assert_array_equal(s.features(1, s.items), other.features(1, s.items))
        self.assertFalse(np.any(s.similarity.diagonal()))
        self.assertFalse(np.any(s.features(3, s.items)[:, len(retail_benchmark.GLOBAL) :]))

    def test_unknown_skus_stay_in_both_metric_denominators(self):
        row = {"hits": {"popular": [1, 0]}, "total": 2, "known": 1}
        ndcg, recall, hit = retail_report.metrics(row, "popular")
        self.assertAlmostEqual(ndcg, 1 / (1 + 1 / np.log2(3)))
        self.assertEqual((recall, hit), (0.5, 1))

    def test_audit_is_a_separate_seven_day_window(self):
        begin, end = retail_benchmark.window(retail_benchmark.AUDIT)
        self.assertEqual(retail_benchmark.window(retail_benchmark.TEST)[1], begin)
        self.assertEqual(end - begin, 7 * retail_data.DAY)
