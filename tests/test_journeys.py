"""Check the scope of a price amendment and the lifetime of a displayed page."""

import os
import unittest
from dataclasses import replace
from unittest.mock import patch
from uuid import uuid4

from backend import ordinal, review
from backend.constraints import Constraints
from backend.context_policy import Context
from backend.dialogue import Conversation, Search, _pack, _unpack
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request
from eval import chat_sessions as chat


class RevisitingTests(unittest.TestCase):
    def test_page_is_local_to_one_list_and_survives_serialization(self):
        products = tuple(p for p in get_lexical_index().by_id.values() if p["subcategory"] == "wallets")
        self.assertGreaterEqual(len(products), 6)
        search = Search(filters=Constraints(subcategories=frozenset({"wallets"})))
        first = Conversation(
            turn=1, search=search, visible=products[:3], seen=frozenset(str(p["id"]) for p in products[:3])
        )
        self.assertFalse(Context.observe(first).paged)
        later = replace(
            first.new_page(search, fresh=False),
            visible=products[3:6],
            seen=frozenset(str(p["id"]) for p in products[:6]),
        )
        inspected = _unpack(_pack(replace(later, turn=3, focus=3, compared=(3, 1))))
        self.assertTrue(Context.observe(inspected).paged)
        self.assertFalse(Context.observe(replace(later, visible=())).paged)
        self.assertFalse(Context.observe(inspected.new_page(search, fresh=False)).paged)
        other = Search(filters=Constraints(subcategories=frozenset({"belts"})))
        moved = inspected.new_page(other, fresh=True)
        self.assertEqual(moved.topics[0].article, "wallets")
        self.assertFalse(Context.observe(moved).paged)
        restored = moved.new_page(search, fresh=True, restore=True)
        self.assertFalse(Context.observe(replace(restored, visible=first.visible, seen=first.seen)).paged)

    def test_a_displayed_page_prediction_needs_a_continuation(self):
        scores = {k: float(k == "next") * 5 for k in review.LOCATIONS}
        evidence = review.Evidence({}, {}, scores, {})
        self.assertIs(review.switch_page(evidence, ("displayed", 15), 3), evidence)
        self.assertIs(review.switch_page(evidence, ("displayed", 2.9), 3, paged=True), evidence)
        fixed = review.switch_page(evidence, ("displayed", 7), 3, paged=True)
        self.assertEqual(ordinal.winner(fixed.location)[0], "current")
        self.assertEqual(ordinal.winner(evidence.location)[0], "next")
        for where in ("pair", "history", "recall", "redirect"):
            other = evidence._replace(location={**scores, where: 10})
            self.assertIs(review.switch_page(other, ("displayed", 30), 3, paged=True), other)

    def resolve(
        self, *, lead=8, saved=8, source="saved", place="recall", prediction="restore", owner=None, **fields
    ):
        req = Request.parse(
            "Return to the previous gloves search as it stood after the price revision.",
            get_lexical_index().vocabulary,
            3,
            interpret=False,
        )
        self.assertEqual(req.changes.subcategories, {"gloves"})
        scores = {
            "route": {"new": 1},
            "source": {"current": 0, "saved": saved},
            "treatment": {"carry_budget": 4, "literal": 1},
        }
        prices = ordinal.Evidence({}, {}, [], {k: 10 if k == source else 0 for k in ordinal.SOURCES})
        evidence = review.Evidence({}, {}, {k: 9 if k == place else 0 for k in review.LOCATIONS}, {})
        choice = review.switch_search(
            scores,
            "carry_budget",
            (prediction, lead),
            prices,
            evidence,
            replace(req, **fields),
            3,
            owner=owner,
        )
        self.assertEqual("source" in scores, choice == "carry_budget")
        return choice

    def test_a_revised_limit_can_identify_the_whole_search(self):
        self.assertEqual(self.resolve(), "recall")
        self.assertEqual(self.resolve(source="recall", lead=6, saved=3), "recall")
        self.assertEqual(self.resolve(owner="saved"), "recall")
        self.assertEqual(self.resolve(owner="current"), "carry_budget")
        self.assertEqual(self.resolve(owner="saved", place="other"), "carry_budget")
        for override in (
            {"lead": 5.99},
            {"saved": 2.99},
            {"saved": -5},
            {"place": "redirect"},
            {"source": "current"},
            {"prediction": "other"},
            {"invalid_budget": True},
            {"carry": {"budget"}},
            {"clear": {"stock"}},
            {"changes": Constraints(subcategories=frozenset({"gloves", "hats"}))},
        ):
            with self.subTest(override=override):
                self.assertEqual(self.resolve(**override), "carry_budget")

    def test_ambiguous_comparison_labels_and_invalid_headers_fail_before_inference(self):
        turn = {"tools": "compare_products choose_product", "among": [3, 1], "select": [3, 1]}
        cases = [{"id": f"case-{i}", "turns": [turn]} for i in range(48)]
        with self.assertRaisesRegex(ValueError, "among"):
            chat.validate(cases, [])
        cases[0]["id"] = "顾客"
        with self.assertRaisesRegex(ValueError, "HTTP session ID"):
            chat.validate(cases, [])


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires local Qwen weights")
class LiveRevisitTests(unittest.TestCase):
    def test_revised_filters_and_recently_loaded_page_with_one_turn_of_transcript(self):
        from backend import agent, qwen_policy
        from backend.policy import Policy
        from eval.dataset import load_queries
        from eval.eval_agent import agent_client

        # These are development cases from the preceding study. The final
        # evaluation has separate conversations and starts with empty sessions.
        cutoffs = {"day-trip": 6, "train-station": 5, "work-from-home": 15, "market-day": 8}
        cases = {c["id"]: c for c in load_queries(chat.TASKS)}
        ranker = "ltr-guarded" if os.getenv("RUN_LTR_INTEGRATION") else "lexical"
        with (
            agent_client(
                ranker, personalize=False, planner=Policy("qwen", qwen_policy.decide_local)
            ) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rules decision")),
        ):
            for key, last in cutoffs.items():
                session = uuid4().hex
                page = []
                filters = {}
                for i, turn in enumerate(cases[key]["turns"][:last], 1):
                    with self.subTest(case=key, turn=i):
                        response = client.post(
                            "/chat",
                            headers={"X-Session-Id": session},
                            json={"message": turn["say"], "expected_turn": i - 1},
                        )
                        response.raise_for_status()
                        state = response.json()["agent"]
                        self.assertEqual((state["planner"], state["fallback"]), ("qwen", None))
                        self.assertEqual([s["name"] for s in state["steps"]], turn["tools"].split())
                        filters = turn.get("filters", filters)
                        self.assertEqual(state["filters"], filters)
                        if "select" in turn:
                            self.assertEqual(state["selected"], turn["select"])
                            self.assertEqual(state["visible_ids"], page)
                        page = state["visible_ids"]
