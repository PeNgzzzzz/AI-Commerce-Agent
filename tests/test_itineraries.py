"""Distinguish page coordinates, available inventory and the program on a category return."""

import os
import unittest

from backend.plan_execution import bind_positions
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request, positions


def request(text, count=3):
    return Request.parse(text, get_lexical_index().vocabulary, count, interpret=False)


class CoordinateTests(unittest.TestCase):
    def test_resume_adjacent_comparison_after_budget_clarification(self):
        from backend import dialogue
        from backend.plan_execution import defer_inspection, resume_inspection
        from backend.policy import Plan

        proposal = Plan(
            route="new",
            goal="price",
            scope="mentioned",
            review="compare",
            positions=[],
            article="",
            bound="none",
            treatment="literal",
            ask_if_empty=["budget"],
        )
        for text in (
            "Compare the last pair with the one before it, then choose by price.",
            "新搜的围巾，最后一条跟前面那条比一比，接着选便宜的。",
        ):
            with self.subTest(text=text):
                task = defer_inspection(proposal, request(text, 0))
                self.assertEqual(task.positions, ("last", "penultimate"))
                state = dialogue.Conversation(
                    turn=4, pending="budget", search=dialogue.Search(), continuation=task
                )
                saved = dialogue._unpack(dialogue._pack(state)).continuation
                self.assertEqual(task, saved)
                self.assertIsNone(resume_inspection(saved, 1))
                self.assertEqual(resume_inspection(saved, 2).positions, [2, 1])
                self.assertEqual(resume_inspection(saved, 3).positions, [3, 2])
                self.assertEqual(resume_inspection(saved, 3).review, "compare")

    def test_neighbor_is_relative_to_the_new_list_and_its_length(self):
        for text in (
            "Please compare the last item with the option just before it.",
            "The last pair or the one on its left?",
            "比较最后那双跟它前面那双。",
        ):
            with self.subTest(text=text):
                order = request(text).text
                self.assertEqual(positions(order, 3), [3, 2])
                self.assertEqual(positions(order, 2), [2, 1])
                self.assertEqual(positions(order, 1), [1, 0])

    def test_relative_positions_preserve_mention_order(self):
        for text, expected in [
            ("Contrast the second result and its neighbour on the left.", [2, 1]),
            ("Between the first pair of boots and the next, which wins?", [1, 2]),
            ("Which is cheaper, the second or the one after it?", [2, 3]),
            ("Compare item three and the one that starts the page.", [3, 1]),
            ("How do the two pairs at the bottom compare?", [2, 3]),
            ("What is the rating on the wallet between the other two?", [2]),
            ("Contrast the choice in the middle with the last one.", [2, 3]),
            ("对比第二条跟后面那条。", [2, 3]),
            ("前面先不看，我想挑当中那顶。", [2]),
            ("Compare the last and first items on this page.", [3, 1]),
        ]:
            with self.subTest(text=text):
                self.assertEqual(list(request(text).refs), expected)

    def test_ordinals_attached_to_generic_card_names(self):
        for phrase, refs in (
            ("Take the two leading results and show them side by side.", [1, 2]),
            ("Please open the pouch in the middle.", [2]),
            ("第三条和首条的详细区别在哪？", [3, 1]),
            ("Show me the full details of #2 first.", [2]),
            ("Reinstate every last setting on the robe search.", []),
        ):
            self.assertEqual(request(phrase).refs, refs, phrase)
        vocab = get_lexical_index().vocabulary
        req = request("Go back to backpacks and open the last bag.")
        self.assertEqual(req.topic_roles(vocab, ""), ("backpacks", ""))
        req = request("Search backpacks using the original bag budget.")
        self.assertEqual(req.topic_roles(vocab, "first"), ("backpacks", "bags"))
        req = request("这次不再挑帽子了，先找手套。")
        self.assertEqual(req.changes.subcategories, {"gloves"})
        self.assertTrue(req.changes.excluded_subcategories)

    def test_ambiguous_or_missing_neighbor_cannot_be_bound(self):
        for raw in (
            "Compare the second one and the one beside it.",
            "Compare the last one and the next one.",
            "比较第一款和它左边那款。",
        ):
            with self.subTest(raw=raw):
                literal = list(request(raw).refs)
                self.assertEqual(len(literal), 2)
                self.assertFalse(bind_positions("mentioned", raw, None, literal, []))
        self.assertEqual(list(request("Open the first item and then go to the next page.").refs), [1])
        self.assertEqual(list(request("Before the next page, show the third one.").refs), [3])
        self.assertEqual(list(request("Show me the last item on the list.").refs), [3])
        self.assertEqual(list(request("On the next page, open the first item.").refs), [1])

    def test_budget_and_search_ordinals_do_not_supply_an_item(self):
        for raw in (
            "Get me the scarf results after the last price change.",
            "Find the first thing on our packing list, watches below $145.",
            "再搜一次上回的手镯，拿第二次改价以后的所有条件。",
        ):
            self.assertEqual(list(request(raw).refs), [], raw)


class StockAndCategoryTests(unittest.TestCase):
    def test_stock_release_has_a_scope(self):
        from backend.dialogue import Conversation
        from backend.planning import protected_action

        for raw in (
            "我不用考虑有没有货。",
            "手表只参考之前的预算，现货这条先去掉。",
            "手机包是否有货的要求先清掉。",
            "只看价格，不用看有没有现货。",
        ):
            with self.subTest(raw=raw):
                r = request(raw)
                self.assertIn("stock", r.clear)
                self.assertFalse(r.changes.in_stock)
        for raw in ("别去掉库存限制。", "不要取消库存要求。"):
            self.assertEqual(protected_action(request(raw), Conversation()).name, "decline")
        for raw in ("手套这次还有现货吗？", "现货要求不变。"):
            self.assertNotIn("stock", request(raw).clear)
        self.assertTrue(request("Find belts available for $77 or less.").changes.in_stock)
        self.assertFalse(request("Are paid upgrades available for this one?").changes.in_stock)

    def test_price_scope_requires_an_affirmative_replacement(self):
        for text in (
            "Reopen my glove selection, except keep each pair under $72.",
            "Search again, except they must cost below $72.",
        ):
            r = request(text)
            self.assertFalse(r.invalid_budget)
            self.assertEqual(r.changes.max_price, 72)
            self.assertFalse(r.changes.max_inclusive)
        self.assertTrue(request("I never want a watch below $100.").invalid_budget)
        self.assertNotEqual(request("Watches except those under $100.").changes.max_price, 100)

    def test_a_card_request_after_a_failed_return_does_not_remove_the_stored_price(self):
        from dataclasses import replace

        from backend.dialogue import Conversation, Search, Topic
        from backend.plan_execution import bind_filters, search_action
        from backend.policy import Plan

        vocab = get_lexical_index().vocabulary
        active = Search(filters=request("Ties under $120").changes)
        old = Topic(request("Gloves under $65").changes)
        state = Conversation(search=active, topics=(old,), pending="topic")
        proposal = Plan(
            route="new",
            goal="details",
            scope="mentioned",
            positions=[],
            article="",
            bound="none",
            treatment="literal",
            ask_if_empty=[],
        )
        msg = request("Show me the second pair of gloves.")
        self.assertTrue(bind_filters(proposal, msg, state, vocab).missing_topic)
        self.assertEqual(state.topics[0].filters.max_price, 65)
        for text, context in [
            ("I want the second pair of gloves below $80.", state),
            ("Find scarves and open the second one.", state),
            (msg.raw, replace(state, pending=None)),
        ]:
            bound = bind_filters(proposal, request(text), context, vocab)
            self.assertFalse(bound.missing_topic)
            self.assertEqual(search_action(proposal, bound, context, vocab).name, "search_products", text)

    def test_context_words_are_distinct_from_catalog_names(self):
        self.assertEqual(
            request("The dress code permits jeans. Search for jeans.").changes.subcategories, {"jeans"}
        )
        self.assertEqual(
            request("Show me dresses to match the dress code.").changes.subcategories, {"dresses"}
        )
        self.assertEqual(
            request("Use the necklace budget for scarves.").changes.subcategories,
            {"necklace_and_chains", "scarves"},
        )


class ProgramTests(unittest.TestCase):
    def setUp(self):
        from backend import review

        self.review = review
        self.scores = {
            "route": {"new": 9, "current": 1, "next": 0, "edit": 0},
            "goal": dict.fromkeys(review.GOALS, 0),
            "scope": {"mentioned": 3, "first_two": 0},
            "comparison": {"no": 2, "yes": 1},
            "treatment": {"carry_stock": 5, "recall": 0, "literal": 1, "carry_budget": 0},
        }
        self.scores["goal"]["rating"] = 3

    def program(self, where, what="list", lead=8):
        def votes(labels, choice):
            self.assertIn(choice, labels)
            return {name: lead if choice == name else 0 for name in labels}

        return self.review.Program(votes(self.review.PLACES, where), votes(self.review.OPERATIONS, what))

    def test_revision_requires_a_matching_inactive_search(self):
        req = request("Return to the hats, now priced up to $108.")

        def predict(saved, place, lead=8):
            return self.review.revisit(
                self.scores, self.program(place, lead=lead), req, "carry_stock", saved=saved, margin=2
            )

        self.assertEqual(predict(False, "revise"), "carry_stock")
        self.assertEqual(predict(True, "revise", 1), "carry_stock")
        self.assertEqual(predict(True, "restore"), "carry_stock")
        self.assertEqual(predict(True, "revise"), "recall")
        self.assertGreater(self.scores["treatment"]["recall"], self.scores["treatment"]["carry_stock"])
        self.assertEqual(req.changes.max_price, 108)

    def test_explicit_restart_with_a_new_price_preserves_the_reset(self):
        req = request("Start a clean search for gloves, just under $102.")
        self.scores["treatment"].update(redirect=8, recall=7)
        result = self.review.revisit(
            self.scores, self.program("revise"), req, "redirect", saved=True, margin=2
        )
        self.assertEqual(result, "redirect")
        self.assertEqual(self.review.winner(self.scores["treatment"])[0], "redirect")

    def test_a_transfer_vote_cannot_start_a_transfer(self):
        req = request("Check the hats again against the price limit.")
        program = self.program("saved_price")
        self.assertEqual(
            self.review.revisit(self.scores, program, req, "literal", saved=True, margin=2), "literal"
        )
        self.assertNotIn("source", self.scores)
        self.scores["source"] = {"current": 3, "saved": 1}
        self.assertEqual(
            self.review.revisit(self.scores, program, req, "carry_budget", saved=True, margin=2),
            "carry_budget",
        )
        self.assertGreater(self.scores["source"]["saved"], self.scores["source"]["current"])

    def test_page_short_name_does_not_change_a_new_search(self):
        from backend.constraints import Constraints

        page = Constraints(subcategories=frozenset({"tshirts"}))
        self.assertEqual(
            request("Show me the next three shirts and compare the last two.").on_page(page).changes, page
        )
        self.assertEqual(request("Find me some shirts.").on_page(page).changes.subcategories, {"shirts"})

    def test_per_item_budget_can_only_break_a_close_bundle_decision(self):
        from copy import deepcopy

        req = request("For my team I need hats under $90 apiece.")
        for where, what, lead, gap, expected in [
            ("fresh", "list", 12, 1, "list"),
            ("fresh", "list", 12, 8, "bundle"),
            ("fresh", "list", 1, 1, "bundle"),
            ("other", "other", 12, 1, "bundle"),
        ]:
            scores = deepcopy(self.scores)
            scores["goal"].update(bundle=10 + gap, list=10)
            self.review.opening(scores, self.program(where, what, lead), req, margin=2)
            self.assertEqual(self.review.winner(scores["goal"])[0], expected)
        self.scores["goal"].update(bundle=11, list=10)
        for raw in (
            "Hats and boots below $160 in total.",
            "I need several hats for a combined $160.",
            "Hats and belts at $90 each.",
            "每样一件，总预算160美元。",
        ):
            self.review.opening(self.scores, self.program("fresh"), request(raw), 2)
        self.assertEqual(self.review.winner(self.scores["goal"])[0], "bundle")

    def test_a_revision_keeps_stock_and_an_explicit_price_only_transfer_does_not(self):
        from copy import deepcopy

        req = request("Look at the hats again with their last spending limit.")
        self.scores["source"] = {"current": 1, "saved": 0}
        for place, expected in (
            ("restore", "recall"),
            ("saved_price", "carry_budget"),
            ("active_price", "carry_budget"),
        ):
            scores = deepcopy(self.scores)
            result = self.review.revisit(
                scores, self.program(place), req, "carry_budget", saved=True, margin=2
            )
            self.assertEqual(expected, result)
            if expected == "recall":
                self.assertNotIn("source", scores)
            else:
                self.assertEqual(
                    self.review.winner(scores["source"])[0],
                    "saved" if place == "saved_price" else "current",
                )
        req = request("Pick gloves with the hat budget.")
        self.assertEqual(
            self.review.revisit(
                self.scores, self.program("restore"), req, "carry_budget", saved=True, margin=2
            ),
            "carry_budget",
        )
        self.assertEqual(self.scores["source"], {"current": 1, "saved": 0})

    def test_compound_and_simple_choices_can_use_the_same_positions(self):
        from copy import deepcopy

        self.scores["route"]["edit"] = 10
        req = request("On the next screen, compare the second and first, then take the higher rated one.")
        self.assertEqual(req.refs, [2, 1])
        for op, step in (("rating", "no"), ("compare_rating", "yes")):
            scores = deepcopy(self.scores)
            self.review.apply_program(
                scores, self.program("advance", op, 14), req, same_page=True, margin=2
            )
            self.assertEqual(self.review.winner(scores["route"])[0], "next")
            self.assertEqual(self.review.winner(scores["comparison"])[0], step)
            self.assertEqual(self.review.winner(scores["goal"])[0], "rating")

    def test_budget_owner_is_separate_from_how_many_fields_to_restore(self):
        req = request("Reopen the gloves with the last price and stock requirements.")
        places = dict.fromkeys(self.review.PLACES, 0)
        places.update(restore=11, saved_price=10)
        program = self.program("restore")._replace(places=places)
        self.scores["source"] = {"current": 4, "saved": 1}
        result = self.review.revisit(self.scores, program, req, "carry_budget_stock", saved=True, margin=3)
        self.assertEqual(result, "carry_budget_stock")
        self.assertEqual(self.review.winner(self.scores["source"])[0], "saved")
        self.assertGreaterEqual(self.review.winner(self.scores["source"])[1], 3)

    def test_a_new_page_cannot_replace_an_explicit_history_position(self):
        import copy

        req = request("Another page from the search we just resumed, please.")
        for ordinal, route in ((0, "next"), (2, "new")):
            scores = copy.deepcopy(self.scores)
            scores["history_ordinal"] = ordinal
            scores["goal"]["list"] = 8
            self.review.apply_program(
                scores, self.program("advance"), req, same_page=False, unnamed_history=True, margin=2
            )
            self.assertEqual(self.review.winner(scores["route"])[0], route)

    def test_small_score_gap_cannot_add_an_intermediate_comparison(self):
        self.scores["route"]["current"] = 12
        req = request("Between the second and third, which rates higher?")
        score = self.program("visible", "compare_rating", lead=5)
        self.review.apply_program(self.scores, score, req, same_page=True, margin=3)
        self.assertEqual(self.review.winner(self.scores["comparison"])[0], "no")

    def test_page_confidence_does_not_cancel_an_inspection_of_a_named_product(self):
        req = request("Get the next batch and open the listing in the middle.")
        self.assertEqual(req.refs, [2])
        self.scores["goal"]["details"] = 8
        self.scores["route"]["next"] = 19
        self.scores["scope"].update(middle=16)
        votes = self.program("advance", "list", 4)
        votes.places["advance"] = 24
        self.review.apply_program(self.scores, votes, req, same_page=True, margin=3)
        self.assertEqual(self.review.winner(self.scores["goal"])[0], "details")
        self.assertEqual(self.review.winner(self.scores["route"])[0], "next")

    def test_a_page_already_loaded_can_be_called_new(self):
        self.scores["route"]["current"] = 16
        req = request("Compare the first and third cards on that new page and choose by rating.")
        self.review.apply_program(
            self.scores,
            self.program("advance", "compare_rating", 22),
            req,
            same_page=True,
            paged=True,
            margin=2,
        )
        self.assertEqual(self.review.winner(self.scores["route"])[0], "current")
        self.assertEqual(self.review.winner(self.scores["comparison"])[0], "yes")

    def test_incompatible_page_or_missing_evidence_does_not_replace_existing_plan(self):
        from copy import deepcopy

        self.scores["route"]["current"] = 12
        for place, op, lead, same_page in (
            ("visible", "price", 9, False),
            ("advance", "details", 9, True),
            ("advance", "compare_rating", 1, True),
            ("advance", "other", 9, True),
        ):
            scores = deepcopy(self.scores)
            self.review.apply_program(
                scores,
                self.program(place, op, lead),
                request("Compare numbers two and one."),
                same_page=same_page,
                margin=2,
            )
            self.assertEqual(scores, self.scores)

    def test_program_measurement_separates_paging_from_follow_on_actions(self):
        from types import SimpleNamespace

        from eval.journeys import operations

        turns = [
            "show_more",
            "show_more get_product_details",
            "compare_products choose_product",
            "show_more compare_products choose_product",
            "ask_clarification",
        ]
        episode = SimpleNamespace(
            case={"turns": [{"tools": s} for s in turns]},
            rows=[{"passed": i % 2 == 0} for i in range(len(turns))],
        )
        self.assertIn("| version | 1/1 | 0/2 | 1/2 | 1/3 | 1/1 |", operations({"version": [episode]}))


class TransferAuditTests(unittest.TestCase):
    @staticmethod
    def transfer(source, target):
        budget = {"max_price": 75, "max_inclusive": False}
        return {
            "id": "transfer",
            "turns": [
                {"say": "First search", "filters": {"subcategories": [source], **budget}},
                {
                    "say": "Second search",
                    "budget_from": source,
                    "target_first": True,
                    "tools": "search_products",
                    "filters": {"subcategories": [target], **budget},
                },
            ],
        }

    def test_named_transfer_split_counts_types_outside_the_generators(self):
        from eval.journeys import check_category_split, novel_names

        known = self.transfer("gloves", "jeans")
        novel = self.transfer("bangle", "bracelet")
        mixed = self.transfer("gloves", "bracelet")
        self.assertEqual([novel_names(x["turns"][-1]) for x in (known, mixed, novel)], [0, 1, 2])
        for sample in ([known] * 8 + [novel] * 8, [mixed] * 7 + [novel] * 8, [mixed] * 8 + [novel] * 7):
            with self.assertRaisesRegex(ValueError, "eight transfers"):
                check_category_split(sample)
        result = check_category_split([mixed] * 8 + [novel] * 8)
        self.assertEqual((result["one"], result["both"]), (8, 8))

    def test_unordered_pair_is_new_even_when_an_earlier_alias_was_missed(self):
        from backend.embeddings import load_catalog
        from eval.journeys import check_pairs

        products = load_catalog()
        case = self.transfer("ties", "belts")
        reverse = self.transfer("belts", "ties")
        mentions = {"turns": [{"say": "Could you compare belts and ties?"}]}
        self.assertEqual(check_pairs([case], [], products), {"earlier": 0, "new": 1})
        for cases, prior in (([case], [reverse]), ([case], [mentions]), ([case, reverse], [])):
            with self.assertRaisesRegex(ValueError, "Repeated transfer pair"):
                check_pairs(cases, prior, products)


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires local Qwen weights")
class LiveItineraryTests(unittest.TestCase):
    def test_revision_and_page_actions_after_a_long_detour(self):
        from unittest.mock import patch

        from backend import agent, dialogue
        from backend.embeddings import load_catalog
        from eval import transfer
        from eval.context_policy_report import ProgramExpected
        from eval.dataset import load_queries
        from eval.journeys import REFERENCES
        from eval.transfer_report import replay

        # Previously published conversations. Test a stock-preserving
        # revision, a page followed by a separate inspection, and a price
        # transfer across categories after the raw history has expired.
        cases = {case["id"]: case for case in load_queries(REFERENCES)}
        scripts = [cases[name] for name in ("theatre-usher", "stationers-expo", "stage-movement")]
        ranker = "ltr-guarded" if os.getenv("RUN_LTR_INTEGRATION") else "lexical"
        products = {str(p["id"]): p for p in load_catalog()}
        records = []
        with (
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected local decision")),
            patch.object(transfer, "PROFILE", ranker),
        ):
            for row in transfer.forward_run(scripts):
                with self.subTest(session=row["episode"], turn=row["turn"]):
                    self.assertEqual((row["origin"], len(row["calls"])), ("qwen", 1))
                    self.assertIsNone(row["response"]["agent"]["fallback"])
                    state = dialogue.recall(row["episode"])
                    self.assertEqual(state.turn, row["turn"])
                    self.assertLessEqual(len(state.history), 2)
                    self.assertLessEqual(len(state.topics), dialogue.TOPIC_LIMIT)
                records.append(row)
        for case in replay("qwen", scripts, records, products, expectation=ProgramExpected):
            for row in case.rows:
                with self.subTest(session=case.case["id"], turn=row["turn"]):
                    self.assertTrue(row["passed"], row["checks"])
