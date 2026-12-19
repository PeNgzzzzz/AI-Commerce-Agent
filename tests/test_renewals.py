"""Cover revised search criteria, price donors and literal entity boundaries."""

import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from backend import ordinal, review
from backend.constraints import Constraints
from backend.context_policy import named_spans
from backend.dialogue import Conversation, Search
from backend.plan_execution import bind_filters, inspect_action
from backend.policy import Plan
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request
from eval.chat_sessions import inventory_step
from eval.journeys import category_path, check_paths, matched_returns


def parse(text):
    return Request.parse(text, get_lexical_index().vocabulary, 3, interpret=False)


class LiteralTests(unittest.TestCase):
    def test_short_names_bind_to_specific_cards_but_cannot_authorize_an_unrelated_page(self):
        vocab = get_lexical_index().vocabulary
        plan = Plan(
            route="current",
            goal="compare",
            scope="mentioned",
            article="",
            positions=[],
            bound="none",
            treatment="literal",
            ask_if_empty=["budget", "color", "brand", "stock"],
        )
        for category, text, admissible in (
            ("lounge_shorts", "Compare shorts #1 with #2.", True),
            ("sports_sandals", "Compare sandals #2 and #1.", True),
            ("camisoles", "第1件背心和第2件比一比。", True),
            ("camisoles", "第1件内衣背心和第2件比一比。", False),
            ("innerwear_vests", "把第一件吊带背心和第二件比一比。", False),
            ("lounge_shorts", "第一件和第二件背心有何区别？", False),
            ("gloves", "比较第二条和第一条围脖。", False),
            ("mufflers", "比较第二条和第一条围脖。", True),
        ):
            with self.subTest(category=category, text=text):
                filters = Constraints(subcategories=frozenset({category}))
                state = Conversation(
                    search=Search(filters=filters),
                    visible=tuple({"id": str(i), "subcategory": category} for i in range(3)),
                )
                req = parse(text)
                self.assertEqual(len(req.refs), 2)
                bound = bind_filters(plan, req, state, vocab)
                action, _ = inspect_action(plan, bound, state)
                self.assertEqual(action.name, "compare_products" if admissible else "ask_clarification")
                if not admissible:
                    self.assertEqual(action.args["field"], "product")
        shorts = parse("Look for shorts under $80.")
        previous = Constraints(subcategories=frozenset({"lounge_shorts"}))
        self.assertEqual(shorts.on_page(previous).changes.subcategories, {"shorts"})

    def test_singular_forms_contribute_the_same_catalog_key_to_slots_and_spans(self):
        vocab = get_lexical_index().vocabulary
        for noun, key in (
            ("a glove", "gloves"),
            ("that camisole", "camisoles"),
            ("a saree", "sarees"),
            ("the sari", "sarees"),
            ("this kurta", "kurtas"),
            ("a shoe accessory", "shoe_accessories"),
            ("a stole", "stoles"),
            ("a gift set", "accessory_gift_set"),
        ):
            with self.subTest(noun=noun):
                self.assertEqual(parse(noun).changes.subcategories, {key})
                self.assertEqual([span[2] for span in named_spans(noun, vocab)], [key])

    def test_rejecting_individual_cards_is_not_a_category_exclusion(self):
        req = parse("这几双凉鞋暂时不选，看看还有没有别的。")
        self.assertEqual(req.changes.subcategories, {"sandals"})
        self.assertFalse(req.changes.excluded_subcategories)
        category = parse("凉鞋暂时不选，查一下运动鞋。")
        self.assertEqual(category.changes.excluded_subcategories, {"sandals"})
        self.assertEqual(category.changes.subcategories, {"sports_shoes"})

    def test_amounts_and_articles_have_disjoint_spans(self):
        vocab = get_lexical_index().vocabulary
        for text, names, maximum in (
            ("Find a cap. Please cap our spending here at $70.", ["caps"], 70),
            ("My revised cap on those is USD 61.", [], 61),
            ("I'm stocking a rack with stockings, under $63.", ["stockings"], 63),
            ("Someone stole my watch. I can spend up to $96.", ["watches"], 96),
            ("Gloves with a maximum per pair of $42.50", ["gloves"], 42.50),
            ("Watches priced $130 each or less", ["watches"], 130),
            ("Keep the same requirements except for a new ceiling of $56.", [], 56),
            ("其他不变。除了价格改成最高55美元之外其他都别改。", [], 55),
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertFalse(req.invalid_budget)
                self.assertEqual(req.changes.max_price, maximum)
                self.assertEqual(req.changes.subcategories, set(names))
                self.assertEqual([s[2] for s in named_spans(text, vocab)], names)

    def test_negated_or_inexact_amounts_are_not_positive_limits(self):
        for text in (
            "No change to a maximum of $46.",
            "Do not cap my spending here at $50.",
            "Give me an estimate of $91 each or less.",
            "Just a cap for $65.",
        ):
            with self.subTest(text=text):
                self.assertTrue(parse(text).invalid_budget)
        self.assertEqual(parse("Just a cap for $65.").changes.subcategories, {"caps"})
        req = parse("Gloves except for those under $68.")
        self.assertFalse(req.invalid_budget)
        self.assertEqual(req.changes.min_price, 68)
        self.assertIsNone(req.changes.max_price)

    def test_sets_as_catalog_items_or_page_labels_and_set_as_a_verb(self):
        for text, references in (
            ("Compare the last set with the second set.", [3, 2]),
            ("Open the third item from the first set of results", [3]),
            ("I need the second set of earrings.", [2]),
            ("Which item did I first set aside?", []),
        ):
            with self.subTest(text=text):
                self.assertEqual(parse(text).refs, references)


def evidence(source, gap=8):
    return ordinal.Evidence({}, {}, [], {k: gap if k == source else 0 for k in ordinal.SOURCES})


class RevisionTests(unittest.TestCase):
    def test_two_descriptions_of_the_same_action_do_not_cancel_each_other(self):
        scores = {"revision": 11, "restore": 10, "saved_price": 2, "fresh": 0}
        self.assertEqual(review.switch_intent(scores), ("revision", 9))
        self.assertEqual(review.switch_intent({**scores, "restore": 12}), ("restore", 10))
        self.assertEqual(review.switch_intent({**scores, "saved_price": 10}), ("revision", 1))
        self.assertEqual(review.switch_intent({**scores, "saved_price": 12}), ("saved_price", 1))

    def route(
        self, *, saved=True, source="saved", move="revision", lead=8, owner=None, page="other", amount=False
    ):
        text = "Restore my saved search for gloves as amended" + (
            ", with a maximum of $81." if amount else "."
        )
        scores = {
            "route": {"new": 1},
            "source": {"current": 0, "saved": 9},
            "treatment": {"carry_budget": 4, "literal": 1},
        }
        action = review.Evidence({}, {}, {k: 7 if k == page else 0 for k in review.LOCATIONS}, {})
        choice = review.switch_search(
            scores,
            "carry_budget",
            (move, lead),
            evidence(source),
            action,
            parse(text),
            3,
            owner=owner,
            saved=saved,
        )
        self.assertEqual("source" in scores, choice == "carry_budget")
        self.assertEqual("recall" in scores["treatment"], choice == "recall")
        return choice

    def test_matching_revision_requires_the_named_search_and_consistent_evidence(self):
        self.assertEqual(self.route(), "recall")
        self.assertEqual(self.route(source="recall", lead=6, owner="saved"), "recall")
        for edit in (
            {"saved": False},
            {"lead": 5.99},
            {"owner": "current"},
            {"source": "current"},
            {"move": "saved_price"},
            {"page": "redirect"},
            {"amount": True},
        ):
            with self.subTest(edit=edit):
                self.assertEqual(self.route(**edit), "carry_budget")

    def test_literal_edit_uses_topic_membership_only_as_support(self):
        args = {"move": "restore", "lead": 4, "source": "literal", "amount": True}
        self.assertEqual(self.route(**args), "recall")
        self.assertEqual(self.route(**args, saved=False), "carry_budget")
        self.assertEqual(self.route(**args, page="redirect"), "carry_budget")

    def test_two_votes_can_keep_restrictions_but_cannot_reset_or_borrow_a_price(self):
        edit = {"move": "restore", "lead": 1, "source": "literal", "page": "recall", "amount": True}
        self.assertEqual(self.route(**edit), "recall")
        for change in (
            {"saved": False},
            {"page": "other"},
            {"lead": 0},
            {"amount": False},
            {"source": "saved"},
            {"move": "fresh"},
        ):
            with self.subTest(change=change):
                self.assertEqual(self.route(**(edit | change)), "carry_budget")

    def test_price_transfer_requires_a_plan_and_two_agreeing_votes(self):
        for donor, other in (("current", "saved"), ("saved", "current")):
            change = (donor + "_price", 7)
            absent = {}
            review.refine_origin(absent, None, 3, change=change, prices=evidence(donor))
            self.assertEqual(absent, {})
            for vote, source in (
                (change, evidence(other)),
                (change, None),
                (change, evidence(donor, gap=2.99)),
                ((change[0], 5.99), evidence(donor)),
            ):
                scores = {"source": {donor: 0, other: 1}}
                review.refine_origin(scores, None, 3, change=vote, prices=source)
                self.assertEqual(scores["source"], {donor: 0, other: 1})
            scores = {"source": {donor: 0, other: 1}}
            review.refine_origin(scores, None, 3, change=change, prices=evidence(donor))
            self.assertEqual(scores["source"], {donor: 7, other: 1})


class PairedScoringTests(unittest.TestCase):
    def test_intervention_archive_checks_identity_provider_and_repeat_results(self):
        from scripts import check_journey_decisions as probe

        case = {
            "id": "test",
            "turns": [{"filters": {"subcategories": [key]}} for key in ("shirts", "socks", "shirts")],
        }
        output = {"agent": {"steps": [{"name": "search_products"}], "fallback": None}}
        base = {"origin": "qwen", "plan": {"route": "new"}, "response": output, "passed": True}
        episodes = [SimpleNamespace(case=case, rows=[{}, {}, base])]
        rows = [
            {
                "episode": "test",
                "turn": 3,
                "arm": arm,
                "response": output,
                "planner": "local" if arm == "rules" else "qwen",
                "calls": int(arm != "rules"),
                "plan": base["plan"] if arm == "repeat" else None,
            }
            for arm in probe.CONTROLS
        ]
        with patch.object(probe, "score", return_value=True):
            counts = probe.regrade(episodes, rows, {})
            self.assertEqual(counts["repeat"]["correct"], 1)
            self.assertEqual(counts["rules"]["model"], 0)
            self.assertEqual(counts["hide-topics"]["plan_changed"], 1)
            for change in ({"episode": "other"}, {"calls": 2}, {"planner": "local"}, {"plan": None}):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    probe.regrade(episodes, [{**rows[0], **change}, *rows[1:]], {})
            with self.assertRaises(ValueError):
                probe.regrade(episodes, rows[:-1], {})

    def test_comparison_positions_do_not_fix_the_winner_after_reopening_a_search(self):
        turn = {
            "tools": "search_products compare_products choose_product",
            "priority": "rating",
            "among": [2, 1],
        }
        self.assertEqual(inventory_step(turn)["select"], [2, 1])
        self.assertNotIn("select", turn)
        with self.assertRaisesRegex(ValueError, "among"):
            inventory_step({**turn, "select": [1]})
        with self.assertRaisesRegex(ValueError, "precede"):
            inventory_step({**turn, "tools": "show_more choose_product compare_products"})

    def test_extra_edits_and_paging_cannot_disguise_a_reused_category_sequence(self):
        first = {"filters": {"subcategories": ["gloves"], "max_price": 77}}
        second = {"filters": {"subcategories": ["belts"]}}
        old = {"id": "old", "turns": [first, second, first]}
        revised = {"filters": {"subcategories": ["gloves"], "max_price": 55}}
        new = {"id": "new", "turns": [first, revised, {"tools": "show_more"}, second, revised]}
        self.assertEqual(category_path(new["turns"]), category_path(old["turns"]))
        with self.assertRaisesRegex(ValueError, "Repeated category sequence in new"):
            check_paths([new], [old])
        with self.assertRaisesRegex(ValueError, "Repeated category sequence in new"):
            check_paths([old, new], [])
        check_paths([{"id": "different", "turns": [second, first, second]}], [old])

    def test_count_the_first_difference_and_exclude_every_later_return(self):
        case = {
            "turns": [
                {"filters": {"subcategories": [name], "max_price": price}}
                for name, price in (("wallets", 42), ("gloves", 55), ("wallets", 54), ("gloves", 55))
            ]
        }
        row = {"plan": {"route": "new"}, "response": {"products": [11]}, "passed": True}
        baseline = SimpleNamespace(case=case, rows=[row, row, {**row, "passed": False}, row])
        updated = SimpleNamespace(case=case, rows=[row] * 4)
        result = matched_returns([baseline], [updated])
        self.assertEqual(result["Return"], result["Changed filters"])
        self.assertEqual(result["Return"]["gained"], 1)
        self.assertEqual(result["Return"]["total"], 1)
        for diff in ({"response": {"products": [12]}}, {"plan": {"route": "refine"}}, {"passed": False}):
            updated.rows[1] = {**row, **diff}
            self.assertFalse(matched_returns([baseline], [updated])["Return"])


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires local Qwen weights")
class LiveRevisionTests(unittest.TestCase):
    def test_editing_a_dormant_search_and_reopening_an_amended_search(self):
        from backend import agent, qwen_policy
        from backend.embeddings import load_catalog
        from backend.policy import Policy
        from eval.context_policy_report import ProgramExpected
        from eval.dataset import load_queries
        from eval.eval_agent import agent_client, send_turn
        from eval.journeys import PREVIOUS

        # Prefixes of earlier conversations only. The new study must remain unseen.
        prefixes = {"tea-party": 6, "film-club": 21}
        cases = {c["id"]: c["turns"] for c in load_queries(PREVIOUS)}
        catalog = {str(p["id"]): p for p in load_catalog()}
        ranker = "ltr-guarded" if os.getenv("RUN_LTR_INTEGRATION") else "lexical"
        with (
            agent_client(
                ranker, personalize=False, planner=Policy("qwen", qwen_policy.decide_local)
            ) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rules decision")),
        ):
            for name, cutoff in prefixes.items():
                expected = ProgramExpected()
                transcript = cases[name][:cutoff]
                self.assertEqual(len(transcript), cutoff)
                self.assertTrue(transcript[-1]["tools"].startswith("search_products"))
                self.assertTrue(transcript[-1]["filters"]["in_stock"])
                for i, turn in enumerate(transcript, start=1):
                    with self.subTest(name=name, turn=i):
                        result = send_turn(client, "revision-" + name, turn, expected)
                        meta = result["agent"]
                        self.assertEqual((meta["planner"], meta["fallback"]), ("qwen", None))
                        checks = expected.score(turn, result, catalog)["checks"]
                        self.assertTrue(all(checks.values()), checks)
                        if "filters" in turn:
                            self.assertEqual(meta["filters"], turn["filters"])
