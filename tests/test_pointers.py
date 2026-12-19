"""Protocol and attribution checks for the category and card-reference evaluation."""

import os
import unittest
from types import SimpleNamespace

from eval import pointers
from eval.transfer_report import check_forward
from scripts.check_pointer_decisions import probes, stored_criteria


class EvaluationTests(unittest.TestCase):
    def test_pairing_counts_only_discordant_sessions(self):
        def run(labels):
            return [SimpleNamespace(case={"id": i}, passed=label) for i, label in enumerate(labels)]

        old = run([True, True, False, False, False, False])
        new = run([True, False, True, True, True, False])
        self.assertEqual(pointers.paired(old, new), [3, 1, 1, 1, "0.625"])
        self.assertEqual(pointers.paired(old, old), [0, 0, 2, 4, "1"])
        with self.assertRaises(ValueError):
            pointers.paired(old, new[::-1])
        with self.assertRaises(ValueError):
            pointers.paired(old, new[:-1])

    def test_intervention_counts_a_distant_return_only_once(self):
        start = {"filters": {"subcategories": ["ties"]}}
        switch = {"filters": {"subcategories": ["hats"]}}
        turns = [start, switch, *([{"tools": "get_product_details"}] * 9), {**start, "budget_from": "hats"}]
        self.assertEqual(dict(probes(turns)), {11: ["Return", "10+ turns away", "Borrow budget"]})
        self.assertEqual(probes(turns[1:]), {10: ["Borrow budget"]})

    def test_storage_precedes_the_return_and_transfers_do_not_copy_a_criterion(self):
        def fields(name, **kw):
            return {"filters": {"subcategories": [name]}, **kw}

        turns = [
            fields("belts"),
            {"priority": "price"},
            {"priority": "rating"},
            fields("hats"),
            fields("belts", budget_from="hats"),
            fields("hats"),
            fields("belts"),
        ]
        episode = SimpleNamespace(case={"id": "demo", "turns": turns})
        rows = [{"episode": "demo", "turn": i + 1, "topics": []} for i in range(len(turns))]
        rows[3]["topics"] = [{"name": "belts", "first": "price", "last": "rating"}]
        self.assertEqual(stored_criteria([episode], rows)["All with a choice"], {"exact": 1})
        rows[3]["topics"][0]["first"] = "rating"
        self.assertEqual(stored_criteria([episode], rows)["Different initial and latest"], {"different": 1})
        rows[3]["topics"].clear()
        self.assertEqual(stored_criteria([episode], rows)["All with a choice"], {"missing": 1})

    def test_paired_history_disallows_an_unrelated_edit_or_different_suffix(self):
        from copy import deepcopy

        from eval.history_pairs import intervention

        def case(amount=87, initial="price", field="budget"):
            turns = [{"say": str(i)} for i in range(64)]
            turns[1] = {"say": f"amount {amount}", "filters": {"max_price": amount}}
            turns[2] = {"say": initial, "priority": initial}
            turns[-1]["priority"] = initial
            return {"language": "en", "field": field, "turns": turns}

        first, second = case(), case(amount=98)
        untouched = deepcopy((first, second))
        self.assertEqual(intervention(first, second), 1)
        self.assertEqual((first, second), untouched)
        for index, key, val in (
            (1, "say", "alternative 98"),
            (28, "say", "other"),
            (35, "priority", "price"),
            (62, "say", "changed"),
        ):
            extra = deepcopy(second)
            extra["turns"][index][key] = val
            with self.assertRaises(ValueError):
                intervention(first, extra)
        first = case(field="priority")
        second = case(initial="rating", field="priority")
        self.assertEqual(intervention(first, second), 2)
        second["turns"][3]["priority"] = "rating"
        with self.assertRaises(ValueError):
            intervention(first, second)

    def test_public_plan_only_accepts_valid_selectors(self):
        plan = {
            "route": "next",
            "goal": "compare",
            "scope": "mentioned",
            "anchors": ["last", "penultimate"],
            "treatment": "literal",
            "ask_if_empty": [],
        }
        row = {
            "origin": "qwen",
            "response": {"agent": {"fallback": None}},
            "calls": [{"name": "plan_shopping", "ms": 1.0}],
            "plan": plan,
        }
        check_forward(row)
        for edit in (
            {"anchors": [4, 2]},
            {"anchors": [2, 2]},
            {"anchors": "21"},
            {"availability": "release"},
            {"private": "customer text"},
        ):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                check_forward({**row, "plan": {**plan, **edit}})
        with self.assertRaises(ValueError):
            check_forward({**row, "calls": []})

    def test_new_training_examples_have_no_previous_conversation_wording(self):
        from backend.constraints import CatalogVocabulary
        from backend.embeddings import load_catalog
        from eval import chat_sessions as chat
        from eval.interruption_protocol import wording_mask
        from eval.pointer_examples import examples

        labels = {k: (en, zh) for k, en, zh, *_ in chat.study.catalog()}
        mask = wording_mask(CatalogVocabulary(load_catalog()), labels)
        previous = {t["say"] for p in pointers.PRIOR for c in pointers.load_queries(p) for t in c["turns"]}
        from eval.depth_probe import CASES, expand

        seed = pointers.load_queries(CASES)
        for i in range(0, len(seed), 2):
            for case in expand(seed[i : i + 2], 64):
                previous.update(t["say"] for t in case["turns"])
        trained = {e.message for e in examples()}
        trained.update(r.message for r in pointers.purpose_examples.dataset()[0])
        self.assertFalse(set(map(chat.normalized, previous)) & set(map(chat.normalized, trained)))
        self.assertFalse(set(map(mask, previous)) & set(map(mask, trained)))

    def test_implicit_evaluation_rejects_a_named_product_or_filter(self):
        from backend.constraints import CatalogVocabulary
        from backend.embeddings import load_catalog
        from eval import purpose_probe
        from eval.policy_examples import catalog

        vocabulary = CatalogVocabulary(load_catalog())
        key, en, zh, first, *_ = catalog()[0]

        def case(words):
            return {
                "id": "sample",
                "language": "en",
                "turns": [
                    {
                        "say": words,
                        "tools": "search_products",
                        "filters": {},
                        "require": {"subcategories": [key]},
                    }
                ],
            }

        self.assertEqual(purpose_probe.check(case(first), vocabulary), key)
        for words in (en, first + " under $60"):
            with self.subTest(words=words), self.assertRaises(ValueError):
                purpose_probe.check(case(words), vocabulary)
        explicit = case(zh)
        explicit["language"] = "zh"
        with self.assertRaises(ValueError):
            purpose_probe.check(explicit, vocabulary)
        added = case(first)
        added["turns"][0]["require"]["subcategories"].append("caps")
        with self.assertRaises(ValueError):
            purpose_probe.check(added, vocabulary)

    def test_control_uses_the_previous_weights_on_current_serving_code(self):
        from backend.review import CHECKPOINT
        from eval.generalization import sha

        with pointers.service(pointers.CONTROL) as root:
            previous = pointers.chat.protocol(pointers.PREVIOUS)
            path = root / "backend/data/review_policy.npz"
            self.assertEqual(sha(path), previous["review_sha256"])
            self.assertNotEqual(sha(path), sha(CHECKPOINT))
            self.assertFalse(path.samefile(CHECKPOINT))
            for filename in pointers.CHANGES:
                self.assertEqual(sha(root / filename), sha(pointers.TASKS.parents[1] / filename))


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires offline Qwen")
class PolicyIntegrationTests(unittest.TestCase):
    def test_real_forward_pass_can_use_an_inactive_price_without_moving_its_stock_requirement(self):
        from unittest.mock import patch

        from backend import agent, dialogue
        from eval import transfer

        turns = [
            "Show blue shirts below $87 in stock.",
            "I'd like gloves up to $75.",
            "Show scarves at $115 or below.",
            "Compare the first and third ones.",
            "Which has the higher rating?",
            "Bring up belts using the budget from the shirts. Any availability.",
        ]
        session = "after-a-detour"
        profile = "ltr-guarded" if os.getenv("RUN_LTR_INTEGRATION") else "lexical"
        with (
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected local decision")),
            patch.object(transfer, "PROFILE", profile),
        ):
            tools = ["search_products"] * 3 + ["compare_products", "choose_product", "search_products"]
            episode = {
                "id": session,
                "turns": [{"say": text, "tools": tool} for text, tool in zip(turns, tools, strict=True)],
            }
            observations = transfer.forward_run([episode])
            for i, row in enumerate(observations, 1):
                state = dialogue.recall(session)
                self.assertEqual((state.turn, row["origin"], len(row["calls"])), (i, "qwen", 1))
                self.assertIsNone(row["response"]["agent"]["fallback"])
                self.assertEqual([s["name"] for s in row["response"]["agent"]["steps"]], [tools[i - 1]])
                self.assertLessEqual(len(state.history), 2)
                self.assertLessEqual(len(state.topics), dialogue.TOPIC_LIMIT)
                check_forward(row)
                if i == len(turns):
                    self.assertEqual(row["plan"]["treatment"], "carry_budget")
                    self.assertEqual(state.filters.subcategories, {"belts"})
                    self.assertFalse(state.filters.colors)
                    self.assertFalse(state.filters.in_stock)
                    self.assertEqual(state.filters.max_price, 87)
                    self.assertFalse(state.filters.max_inclusive)
            self.assertEqual(i, len(turns))
