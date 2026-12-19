"""Offline integrity checks for the bilingual policy evaluations, with no model downloads."""

import hashlib
import json
import re
import unittest
from collections import Counter
from copy import deepcopy

from backend.embeddings import load_catalog
from eval.dataset import load_queries
from eval.generalization import expand, sha
from eval.policy_ablation import check_inputs, read
from eval.policy_examples import samples
from eval.policy_regression import ARCHIVE
from eval.policy_regression import read as scripted
from eval.transfer_protocol import canonical, fingerprints, validate_tasks
from eval.transfer_report import (
    AUDIT,
    FINAL,
    FINAL_TASKS,
    RELEASE,
    SAVED,
    SUITES,
    replay,
    totals,
    validate_audit,
)


class TransferTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = {str(p["id"]): p for p in load_catalog()}
        cls.tasks = {name: load_queries(path) for name, (path, *_) in SUITES.items()}
        cls.protocols = {
            name: json.loads((directory / "protocol.json").read_bytes())
            for name, (_, directory, *_) in SUITES.items()
        }
        cls.cases = expand(cls.tasks["audit"])
        cls.rows = load_queries(AUDIT / "qwen.jsonl")[1:]

    def test_frozen_examples_match_the_bundled_policy_and_preexisting_inputs(self):
        live = fingerprints()
        initial = list(samples(expanded=False))
        self.assertEqual(len(initial), 9447)
        self.assertEqual(live["training_examples"], 12755)
        self.assertEqual(list(samples())[: len(initial)], initial)
        encoded = json.dumps([vars(row) for row in initial], sort_keys=True).encode()
        first = {
            "training_examples": len(initial),
            "readout_sha256": sha(SAVED / "versions" / "initial-policy.npz"),
            "training_sha256": hashlib.sha256(encoded).hexdigest(),
        }
        original = sha(SAVED / "versions" / "original.json")
        for suite, protocol in self.protocols.items():
            expected = live if suite == "final" else live | first
            for name in (
                "training_sha256",
                "training_examples",
                "revision",
                "readout_sha256",
                "catalog_sha256",
                "inputs_sha256",
                "scorer_sha256",
                "runner_sha256",
            ):
                self.assertEqual(expected[name], protocol[name], name)
            self.assertEqual(protocol["original_snapshot_manifest_sha256"], original)

    def test_no_training_utterance_matches_even_after_normalizing_amounts(self):
        def template(words):
            return re.sub(r"\d+", "#", canonical(words))

        training = {template(row.message) for row in samples()}
        for suite, tasks in self.tasks.items():
            inputs = {template(t["say"]) for case in expand(tasks) for t in case["turns"] if "say" in t}
            self.assertFalse(inputs & training, suite)

    def test_suites_have_new_prompts_feasible_tasks_and_disjoint_photos(self):
        photos = set()
        for name, counts in (
            ("primary", (64, 476, 356)),
            ("audit", (32, 228, 172)),
            ("release", (32, 252, 182)),
            ("confirm", (32, 228, 170)),
            ("guard", (16, 104, 84)),
            ("final", (48, 364, 266)),
        ):
            rows = self.tasks[name]
            protocol = self.protocols[name]
            checked = validate_tasks(rows) if name == "primary" else validate_audit(rows, suite=name)
            self.assertEqual(
                (checked["goals"], checked["planned_turns"], checked["distinct_messages"]), counts
            )
            families = 4 if name == "guard" else 8
            self.assertEqual(len(checked["families"]), families)
            self.assertEqual(set(checked["families"].values()), {counts[0] // families})
            for field, value in checked.items():
                self.assertEqual(value, protocol[field])
            self.assertEqual(set(checked["photo_ids"]), set(protocol["photo_sha256"]))
            hashes = set(protocol["photo_sha256"].values())
            self.assertEqual(len(hashes), len(checked["photo_ids"]))
            self.assertFalse(photos & hashes)
            photos.update(hashes)
            cases = expand(rows)
            for direct, spoken in zip(cases[::2], cases[1::2], strict=True):
                self.assertEqual(direct["turns"][:-1], spoken["turns"][:-1])
                one, two = (dict(c["turns"][-1]) for c in (direct, spoken))
                self.assertNotEqual(canonical(one.pop("say")), canonical(two.pop("say")))
                self.assertEqual(one, two)

    def test_changing_only_an_amount_does_not_create_a_new_probe(self):
        row = deepcopy(self.tasks["release"][-1])
        original = next(x for x in self.tasks["audit"] if "$" in x["probe"]["en"][0])
        repeated = original["probe"]["en"][0].replace("$", "$9")
        self.assertNotEqual(repeated, original["probe"]["en"][0])
        row["probe"]["en"][0] = repeated
        with self.assertRaisesRegex(ValueError, "Reused earlier prompt"):
            validate_audit([row], suite="release")

    def test_incomplete_duplicate_and_unpaired_observations_are_rejected(self):
        a, b = self.rows[:2]
        for records in ([a], [b, a], [a, a], [a, b, b], [a, {**b, "policy": "local"}]):
            with self.assertRaises(ValueError):
                replay("qwen", self.cases[:1], records, self.catalog)

    def test_model_attribution_requires_a_forward_a_public_plan_and_no_rule_recovery(self):
        a, b = self.rows[:2]
        recovered = deepcopy(a)
        recovered["response"]["agent"]["fallback"] = "planner"
        for record in (
            recovered,
            {**a, "calls": []},
            {**a, "calls": 2 * a["calls"]},
            {**a, "plan": None},
            {**a, "plan": {**a["plan"], "request": "private"}},
            {**a, "origin": "local"},
            {**a, "origin": "direct", "calls": [], "plan": None},
            {**a, "calls": [{"name": "plan_shopping", "ms": float("nan")}]},
        ):
            with self.assertRaises(ValueError):
                replay("qwen", self.cases[:1], [record, b], self.catalog)

    def test_correct_item_without_correct_group_or_criterion_is_a_failed_decision(self):
        successful = next(
            e
            for e in replay("qwen", self.cases, self.rows, self.catalog)
            if e.passed and e.case["turns"][-1].get("priority") == "price"
        )
        rows = [r for r in self.rows if r["episode"] == successful.case["id"]]
        for change in ({"priority": "rating"}, {"positions": []}):
            edited = deepcopy(rows)
            edited[-1]["response"]["agent"]["steps"][-1].update(change)
            (scored,) = replay("qwen", [successful.case], edited, self.catalog)
            self.assertFalse(scored.rows[-1]["checks"]["decision"])
            self.assertFalse(scored.passed)

    def test_guard_measurement_uses_catalog_values_even_when_payload_is_edited(self):
        group = replay("qwen", self.cases, self.rows, self.catalog)
        self.assertEqual(totals(group)["outside"], 3)
        case = next(e.case for e in group if any(row["outside"] for row in e.rows))
        records = deepcopy([r for r in self.rows if r["episode"] == case["id"]])
        for row in records:
            for p in row["response"]["products"]:
                p["price"] = 0
        (result,) = replay("qwen", [case], records, self.catalog)
        self.assertTrue(any(row["outside"] for row in result.rows))
        self.assertFalse(result.passed)

    def test_diagnostic_masks_only_the_last_encoder_input_and_checks_the_setup(self):
        runs = read(AUDIT)
        original = runs["qwen"]
        masked = runs["without-message"]
        self.assertEqual(totals(original)["calls"], 209)
        self.assertEqual(Counter(e.rows[-1]["origin"] for e in original), {"qwen": 121, "local": 7})
        for key in ("setup", "prompt"):
            changed = deepcopy(masked[0])
            if key == "setup":
                changed.rows[0]["response"]["products"].reverse()
            else:
                changed.rows[-1]["encoder"]["prompt_sha256"] = "other prompt"
            with self.assertRaises(ValueError):
                check_inputs(original[:1], [changed], "without-message")

    def test_latest_release_is_separate_from_the_preceding_measurements(self):
        self.assertEqual(self.protocols["release"]["prior_audit_sha256"], sha(SUITES["audit"][0]))
        self.assertEqual(self.protocols["confirm"]["prior_release_sha256"], sha(SUITES["release"][0]))
        self.assertEqual(self.protocols["guard"]["prior_confirm_sha256"], sha(SUITES["confirm"][0]))
        self.assertEqual(self.protocols["final"]["prior_guard_sha256"], sha(SUITES["guard"][0]))
        self.assertEqual(
            self.protocols["final"]["readout_control_sha256"], self.protocols["guard"]["readout_sha256"]
        )
        self.assertEqual(len({p["planner_sha256"] for p in self.protocols.values()}), len(SUITES))
        self.assertEqual(len({p["readout_sha256"] for p in self.protocols.values()}), 2)
        self.assertNotEqual(RELEASE, AUDIT)

    def test_same_scripts_account_for_every_text_turn_and_upload(self):
        previous, current = map(totals, scripted(ARCHIVE))
        self.assertEqual((previous["episodes"], previous["turns"], previous["calls"]), (105, 245, 3))
        self.assertEqual((current["episodes"], current["text"], current["calls"]), (105, 234, 219))
        self.assertEqual(current["fallback"], 0)

    def test_final_interventions_keep_the_actual_preceding_conversation(self):
        runs = read(FINAL, FINAL_TASKS)
        for group in runs.values():
            info = totals(group)
            self.assertEqual((info["turns"], info["text"], info["with_call"]), (364, 340, 336))
            self.assertEqual((info["calls"], info["fallback"]), (336, 0))
        self.assertGreater(totals(runs["qwen"])["passes"], totals(runs["without-message"])["passes"])
