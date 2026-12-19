"""Audit budget-transfer pairs and account separately for the original regression calls."""

import json
import unittest
from collections import Counter
from itertools import combinations

from eval import policy_regression
from eval.dataset import load_queries
from eval.journeys import chat


class ReferenceSampleTests(unittest.TestCase):
    def test_transfer_pairs_are_distinct_and_absent_from_previous_detectable_mentions(self):
        from backend.constraints import CatalogVocabulary
        from backend.context_policy import named_spans
        from backend.embeddings import load_catalog
        from eval.journeys import EARLIER, REFERENCES, named_transfers

        # Historical messages lack source labels. Exclude even co-mentions
        # used for other purposes. Keep all current labels regardless of
        # whether the service can identify both product names in the text.
        vocabulary = CatalogVocabulary(load_catalog())
        earlier = set()
        for path in EARLIER:
            if path == REFERENCES:
                continue
            for case in load_queries(path):
                for turn in case["turns"]:
                    names = {key for _, _, key in named_spans(turn["say"], vocabulary)}
                    earlier.update(frozenset(pair) for pair in combinations(names, 2))
        self.assertTrue(earlier)
        pairs = set()
        for case in load_queries(REFERENCES):
            for i, _ in named_transfers(case["turns"]):
                turn = case["turns"][i]
                (target,) = turn["filters"]["subcategories"]
                pair = frozenset((turn["budget_from"], target))
                self.assertNotIn(pair, earlier)
                self.assertNotIn(pair, pairs)
                pairs.add(pair)
        self.assertEqual(len(pairs), 41)


class OriginalReplayTests(unittest.TestCase):
    def test_original_scripts_used_the_published_planner(self):
        for name in ("renewals", "references", "itineraries"):
            with self.subTest(service=name):
                self.check_replay(name)

    def check_replay(self, name):
        archive = chat.ARCHIVE.parent / name
        directory = archive / "original"
        manifest = json.loads((archive / "protocol.json").read_bytes())
        header, *observations = load_queries(directory / "qwen.jsonl")
        self.assertEqual(header["planner_sha256"], manifest["versions"][name])
        counts = Counter((r["origin"], len(r["calls"])) for r in observations)
        self.assertEqual(counts, {("qwen", 1): 219, ("direct", 0): 11, ("local", 0): 15})
        bypasses = Counter(
            step["name"]
            for row in observations
            if not row["calls"]
            for step in row["response"]["agent"]["steps"]
        )
        self.assertEqual(bypasses, {"decline": 11, "read_only": 3, "refine_search": 1, "search_image": 11})
        results = policy_regression.compare(*policy_regression.read(directory))
        self.assertEqual(results, (directory / "scores.md").read_text(encoding="utf-8"))
