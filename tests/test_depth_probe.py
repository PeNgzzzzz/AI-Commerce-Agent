import copy
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from eval import depth_probe as probe
from eval.dataset import load_queries
from eval.journeys import time_away


class DepthProbeTests(unittest.TestCase):
    def setUp(self):
        self.inputs = load_queries(probe.CASES)

    def test_same_early_evidence_and_three_final_requests_at_both_lengths(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "requests.jsonl"
            meta = probe.build(path)
            cases = load_queries(path)
        self.assertEqual((meta["pairs"], meta["sessions"], meta["requests"]), (12, 48, 1776))
        self.assertEqual(Counter(len(c["turns"]) for c in cases), {10: 24, 64: 24})
        for small, large in zip(cases[:24], cases[24:], strict=True):
            short, long = small["turns"], large["turns"]
            self.assertEqual(short, long[:7] + long[-3:])
            self.assertEqual(list(time_away(long))[-1], (62, 59))
            distractors = {t["filters"]["subcategories"][0] for t in long[7:-3] if "filters" in t}
            self.assertEqual(distractors, {t["filters"]["subcategories"][0] for t in short[3:7]})
            self.assertEqual(long[1]["filters"], long[-2]["filters"])
            self.assertTrue(long[-2]["filters"]["in_stock"])
            self.assertNotIn("in_stock", long[-3]["filters"])
            self.assertEqual(long[2]["priority"], long[-1]["priority"])

    def test_cannot_change_another_label_or_hint_at_the_expected_answer(self):
        for i in range(0, len(self.inputs), 2):
            for turn, key, value in [
                (9, "say", "Use price."),
                (9, "among", [1, 3, 2]),
                (2, "tools", "compare_products"),
            ]:
                pair = copy.deepcopy(self.inputs[i : i + 2])
                pair[1]["turns"][turn][key] = value
                with self.subTest(pair=i, key=key), self.assertRaises(ValueError):
                    list(probe.expand(pair, 64))

    def test_label_cannot_corrupt_both_variants_in_the_same_way(self):
        for field, key, value in [
            (8, "filters", self.inputs[0]["turns"][0]["filters"]),
            (9, "priority", "price"),
        ]:
            pair = copy.deepcopy(self.inputs[:2])
            for case in pair:
                case["turns"][field][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                list(probe.expand(pair, 10))
