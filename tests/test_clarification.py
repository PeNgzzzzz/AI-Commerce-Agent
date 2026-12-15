from __future__ import annotations

import copy
import os
import unittest
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

from backend.clarification import Evidence, observe, parameters, risk, should_ask
from backend.config import Settings
from backend.constraints import Constraints
from backend.visual_category import Prediction
from eval.clarification_metrics import (
    Result,
    Trial,
    calibration,
    outcomes,
    paired_ci,
    validate,
)
from eval.clarification_model import Example, examples, partitions, threshold, train
from eval.clarification_replay import POLICIES
from eval.clarification_report import curve
from eval.eval_agent import agent_client

EVIDENCE = Evidence(("belts", "wallets"), 0.42, 0.10, 1.9, 0.5, 0.4, 1)


class PolicyTests(unittest.TestCase):
    def test_options_ignore_category_gate_but_respect_user_constraints(self):
        catalog = {
            "1": {"subcategory": "belts", "price": 50, "color": "Blue"},
            "2": {"subcategory": "wallets", "price": 54, "color": "Blue"},
            "3": {"subcategory": "shirts", "price": 60, "color": "Blue"},
            "4": {"subcategory": "jackets", "price": 54, "color": "Grey"},
        }
        pred = Prediction({"shirts": 0.5, "belts": 0.3, "wallets": 0.15, "jackets": 0.05}, False)
        filters = Constraints(colors=frozenset({"blue"}), max_price=60, max_inclusive=False)
        value = observe(pred, filters, catalog, {"3": 1.0, "1": 0.5}, [catalog["1"]])
        self.assertEqual(value.options, ("belts", "wallets"))
        self.assertAlmostEqual(value.first_share, 2 / 3)
        self.assertAlmostEqual(value.margin, 0.2)
        self.assertAlmostEqual(value.agreement, 0.5)
        self.assertEqual(value.mixed, 0)

    def test_no_question_without_two_options_and_no_labels_needed(self):
        params = parameters()
        self.assertFalse(should_ask(EVIDENCE, "off"))
        self.assertTrue(should_ask(EVIDENCE, "always"))
        self.assertEqual(params["selected"], Settings.model_fields["clarification_policy"].default)
        for policy in POLICIES:
            for choices in ((), ("belts",)):
                self.assertFalse(should_ask(replace(EVIDENCE, options=choices), policy))
        for policy in ("confidence", "margin", "entropy", "learned", "gain"):
            value = risk(EVIDENCE, policy, params)
            self.assertEqual(should_ask(EVIDENCE, policy), value >= params["thresholds"][policy])

    def test_threshold_respects_ties_and_zero_budget(self):
        values = [1.0, 0.5, 0.5, 0.1]
        for limit, count in enumerate((0, 1, 1, 3, 4)):
            cutoff = threshold(values, limit)
            self.assertEqual(sum(v >= cutoff for v in values), count)

    def test_training_ids_and_holdout_are_never_features(self):
        with self.assertRaises(ValueError):
            list(examples([{"id": "q", "split": "test"}], [{"id": "q"}], {}))
        samples = [
            Example(
                f"t{i}",
                replace(EVIDENCE, options=(f"t{i}", "other"), confidence=0.95 if correct else 0.3),
                not correct,
            )
            for i in range(10)
            for correct in (True, False)
        ]
        for fit, val in partitions(samples):
            self.assertTrue({x.article for x in fit}.isdisjoint({x.article for x in val}))
            model = train(fit)
            for policy in ("learned", "gain"):
                self.assertGreater(
                    risk(val[1].evidence, policy, model), risk(val[0].evidence, policy, model)
                )
                self.assertEqual(set(model["models"][policy]["weights"]), set(EVIDENCE.features()))

    def test_option_not_offered_changes_target(self):
        d = Example("shoes", EVIDENCE, True)
        self.assertFalse(d.recoverable)
        self.assertTrue(replace(d, article="wallets").recoverable)
        self.assertFalse(replace(d, article="wallets", error=False).recoverable)

    def test_scores_include_calibration_boundary_and_paired_clusters(self):
        self.assertEqual(calibration([0, 1], [0, 1]), (0, 0))
        self.assertEqual(calibration([0.25, 0.75], [0, 1]), (0.0625, 0.25))
        with self.assertRaises(ValueError):
            calibration([float("nan")], [False])
        perfect = Result(True, True, True, True)
        miss = Result(False, False, False, True)
        lost = Result(True, True, True, False)
        t = Trial("wallets", EVIDENCE, miss, lost, perfect, perfect, ("always",))
        self.assertEqual(outcomes([t], [True])[0].tolist(), [1, 1, 1, 1, 0, 0.75])
        self.assertEqual(outcomes([t], [True], acceptance=0)[0].tolist(), [0, 0, 0, 1, 0, -0.25])
        self.assertEqual(outcomes([t], [True], acceptance=0.5)[0].tolist(), [0.5, 0.5, 0.5, 1, 0, 0.25])
        with self.assertRaises(ValueError):
            outcomes([t], [True], acceptance=1.1)
        self.assertEqual(outcomes([t], [False], feedback=0.5)[0].tolist(), [0.5, 0.5, 0.5, 0.5, 0, 0.375])
        self.assertEqual(
            outcomes([t], [False], feedback=1, corrected=False)[0].tolist(), [0, 0, 0, 1, 1, -1.25]
        )
        self.assertEqual(curve([t], "gain", parameters()).tolist(), [0, 1])
        np.testing.assert_allclose(paired_ci([t, t], np.array([1, 0])), [0.5, 0.5])


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {
            "1": {"subcategory": "belts", "color": "Blue"},
            "2": {"subcategory": "wallets", "color": "Blue"},
        }
        self.q = {
            "id": "a",
            "constraints": {"subcategory": "wallets", "color": "Blue"},
            "relevance": {"2": 1},
        }
        evidence = replace(EVIDENCE, entropy=0.68, mixed=0)
        self.row = {
            "id": "a",
            "evidence": asdict(evidence),
            "direct": {
                "tool": "search_multimodal",
                "filters": {"colors": ["blue"]},
                "ids": ["1"],
                "visual": True,
            },
            "asked": [p for p in POLICIES if should_ask(evidence, p)],
            "legacy": {
                "tool": "search_products",
                "filters": {"subcategories": ["wallets"], "excluded_subcategories": ["belts"]},
                "ids": ["2"],
                "visual": False,
            },
            "recovery": {
                "tool": "correct_attribute",
                "filters": {
                    "colors": ["blue"],
                    "subcategories": ["wallets"],
                    "excluded_subcategories": ["belts"],
                },
                "ids": ["2"],
                "visual": True,
            },
            "answer": {
                "tool": "confirm_category",
                "filters": {"colors": ["blue"], "subcategories": ["wallets"]},
                "ids": ["2"],
                "visual": True,
            },
        }

        self.row["negative"] = copy.deepcopy(self.row["answer"])
        self.row["skip"] = {**self.row["direct"], "tool": "skip_clarification"}

    def test_saved_decisions_and_branch_structure_are_checked(self):
        self.assertTrue(validate(self.row, self.q, self.catalog, parameters(), True).answer.first)
        for key, field, value in (
            ("evidence", "options", ["belts", "belts"]),
            ("evidence", "confidence", -0.1),
            ("recovery", "ids", ["2", "2"]),
            ("direct", "ids", ["2"]),
            ("answer", "tool", "skip_clarification"),
            ("skip", "ids", ["2"]),
        ):
            changed = copy.deepcopy(self.row)
            changed[key][field] = value
            with self.subTest(key=key, field=field), self.assertRaises(ValueError):
                validate(changed, self.q, self.catalog, parameters(), True)
        self.row["asked"] = []
        with self.assertRaisesRegex(ValueError, "decisions"):
            validate(self.row, self.q, self.catalog, parameters(), True)

    def test_skip_must_repeat_original_cards(self):
        for label in ("tops", "shoes"):
            self.catalog[label] = {"subcategory": label, "color": "Blue"}
        evidence = replace(EVIDENCE, options=("belts", "tops", "shoes"), entropy=0.9, mixed=0)
        self.row.update(evidence=asdict(evidence), asked=[p for p in POLICIES if should_ask(evidence, p)])
        self.row["answer"] = {**self.row["direct"], "tool": "skip_clarification"}
        self.row["negative"] = copy.deepcopy(self.row["answer"])
        trial = validate(self.row, self.q, self.catalog, parameters(), True)
        self.assertEqual(trial.answer, trial.direct)
        self.row["answer"]["ids"] = ["2"]
        with self.assertRaisesRegex(ValueError, "skipping"):
            validate(self.row, self.q, self.catalog, parameters(), True)


@unittest.skipUnless(
    os.environ.get("RUN_AGENT_INTEGRATION") == "1", "Requires local CLIP and photo dataset"
)
class LivePhotoTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("RUN_LTR_INTEGRATION") == "1", "Requires guarded LambdaMART")
    def test_gain_can_recover_a_miss_that_the_entropy_policy_would_display(self):
        photo = Path("dataset/images/17737.jpg").read_bytes()
        for policy in ("entropy", "gain"):
            with agent_client("ltr-guarded", clarification_policy=policy) as client:
                headers = {"X-Session-Id": f"flats-{policy}"}
                first = client.post(
                    "/chat-multimodal",
                    headers=headers,
                    files={"file": ("a.jpg", photo, "image/jpeg")},
                    data={"message": "This look in Brown, please."},
                ).json()
                if policy == "entropy":
                    self.assertEqual(len(first["products"]), 3)
                    self.assertNotIn("flats", [p["subcategory"] for p in first["products"]])
                    continue
                self.assertEqual(first["agent"]["category_options"][2], "flats")
                self.assertEqual(first["products"], [])
                answer = client.post(
                    "/chat", headers=headers, json={"message": "#3 Flats", "expected_turn": 1}
                ).json()
                self.assertTrue(answer["agent"]["visual"])
                self.assertEqual(len(answer["products"]), 3)
                self.assertTrue(
                    all(p["subcategory"] == "flats" and p["color"] == "Brown" for p in answer["products"])
                )

    def test_high_support_correction_and_bilingual_category_confirmation(self):
        with agent_client("rules", clarification_policy="entropy") as client:
            for i, (image, query, answer, target, color, step) in enumerate(
                (
                    (
                        "22679",
                        "Can you find this style in blue?",
                        "不是双肩包，我要的是斜挎包",
                        "messenger_bag",
                        "Blue",
                        "correct_attribute",
                    ),
                    ("48566", "Try Cream instead.", "第二个", "bracelet", "Cream", "confirm_category"),
                )
            ):
                headers = {"X-Session-Id": f"active-{i}"}
                response = client.post(
                    "/chat-multimodal",
                    headers=headers,
                    files={"file": ("a.jpg", Path(f"dataset/images/{image}.jpg").read_bytes())},
                    data={"message": query},
                )
                response.raise_for_status()
                result = client.post(
                    "/chat", headers=headers, json={"message": answer, "expected_turn": 1}
                ).json()
                self.assertTrue(result["agent"]["visual"])
                self.assertEqual(result["agent"]["steps"][0]["name"], step)
                self.assertTrue(result["products"])
                self.assertTrue(
                    all(p["subcategory"] == target and p["color"] == color for p in result["products"])
                )
