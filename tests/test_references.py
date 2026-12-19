"""Contrast numbers used for products, searches and price limits on a multi-category page."""

import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from backend import review
from backend.constraints import Constraints
from backend.plan_execution import bind_positions
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request
from eval.journeys import time_away


def parse(text, count=3):
    return Request.parse(text, get_lexical_index().vocabulary, count, interpret=False)


class PageReferenceTests(unittest.TestCase):
    def test_ordered_numbers_do_not_include_a_prior_criterion_or_order_of_actions(self):
        for text, indices in (
            ("Open entry three.", [3]),
            ("Compare entries three and two by the first standard we used.", [3, 2]),
            ("Place the last scarf first in our comparison with the second scarf.", [3, 2]),
            ("Compare sets one and two before deciding.", [1, 2]),
            ("Choose between sets three and one using today's budget.", [3, 1]),
            ("Hats two versus three, how do they differ?", [2, 3]),
            ("The first and final wallets, which costs less?", [1, 3]),
            ("What is the final price for card two?", [2]),
            ("Rating first on this page. Pick from cards two and one.", [2, 1]),
            ("Choose between 3 and 1 based on the earlier criterion.", [3, 1]),
            ("Make a selection between one and two using my first criterion.", [1, 2]),
            ("Select a price between one and three.", []),
            ("Choose between two and three dollars.", []),
            ("Compare cards two and three from our first search.", [2, 3]),
            ("That sets two different price limits.", []),
            ("I need sets two dollars cheaper.", []),
            ("Find two sets of three.", []),
            ("I want entry seven.", [7]),
        ):
            with self.subTest(text=text):
                self.assertEqual(parse(text).refs, indices)

    def test_endpoint_with_neighbor_depends_on_the_actual_page_size(self):
        end = "Compare the belt at the end with the item immediately before it."
        self.assertEqual(parse(end, 3).refs, [3, 2])
        self.assertEqual(parse(end, 2).refs, [2, 1])
        single = SimpleNamespace(visible=[{}], compared=(), focus=1, winner=None, selection=(), opening=())
        self.assertEqual(bind_positions("mentioned", end, single, parse(end, 1).refs, []), [])
        self.assertEqual(parse("Compare the glove at the top and the one right below it.").refs, [1, 2])
        self.assertEqual(parse("Compare the last and first only at the end.").refs, [3, 1])

    def test_chinese_classifiers_apply_to_a_pair_or_to_a_quantity(self):
        for text, indices in (
            ("对比末尾跟打头这两套。", [3, 1]),
            ("最前与最后的两盒有何区别？", [1, 3]),
            ("最下面和中间那两副哪副贵？", [3, 2]),
            ("对比最后两套。", [2, 3]),
            ("想看两套。", []),
        ):
            with self.subTest(text=text):
                self.assertEqual(parse(text).refs, indices)

    def test_pointing_at_the_displayed_type_is_distinct_from_a_new_search(self):
        earlier = Constraints(subcategories=frozenset({"stockings"}))
        self.assertEqual(parse("想看袜子。").on_page(earlier).changes.subcategories, {"socks"})
        self.assertEqual(parse("看一下第二双袜子。").on_page(earlier).changes, earlier)
        self.assertEqual(
            parse("Show me the second pair of socks.").on_page(earlier).changes.subcategories, {"socks"}
        )
        shown = Constraints(subcategories=frozenset({"camisoles"}))
        request = parse("这几件背心有点单调，继续翻。")
        self.assertEqual(request.on_page(shown).changes, shown)
        self.assertEqual(request.changes.subcategories, {"innerwear_vests"})
        self.assertEqual(parse("这几件内衣背心").on_page(shown).changes.subcategories, {"innerwear_vests"})

    def test_declining_the_cards_preserves_the_category_but_an_exclusion_does_not(self):
        self.assertEqual(parse("这组围巾都先不考虑了，多看一页。").changes.subcategories, {"scarves"})
        self.assertEqual(parse("这几款都不是我想要的，看看新的手表。").changes.subcategories, {"watches"})
        self.assertEqual(parse("手表不考虑了，想看戒指。").changes.excluded_subcategories, {"watches"})


class ConstraintScopeTests(unittest.TestCase):
    def test_keep_or_release_stock_and_preserve_a_different_constraint(self):
        self.assertTrue(parse("Look for belts. We need stock available.").changes.in_stock)
        self.assertTrue(parse("Find ties and require stock.").changes.in_stock)
        self.assertFalse(parse("Do not require stock available.").changes.in_stock)
        self.assertFalse(parse("Are other sizes available?").changes.in_stock)
        for text in (
            "我想看耳环，有无现货都可以。",
            "耳环库存是否充足都行。",
            "不用限制现货。",
            "No need to require stock.",
            "现货要求去掉，价格不变。",
            "Drop the availability requirement, keep my budget.",
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertIn("stock", req.clear)
                self.assertFalse(req.changes.in_stock)

    def test_declined_or_uncertain_availability_edits_are_never_applied(self):
        from backend.dialogue import Conversation
        from backend.planning import protected_action

        inquiry = parse("Can we reopen the wallet list? Drop the stock filter.")
        self.assertEqual(inquiry.clear, {"stock"})
        self.assertIsNone(protected_action(inquiry, Conversation()))

        for text in ("现货要求不去掉。", "不要缺货的。", "现在有现货吗？"):
            with self.subTest(text=text):
                req = parse(text)
                self.assertNotIn("stock", req.clear)
                self.assertTrue(req.changes.in_stock)
        for text, decision in (
            ("别把现货要求去掉。", "decline"),
            ("我没说不用限制现货。", "decline"),
            ("Do not remove the availability restriction.", "decline"),
            ("现货限制解除吗？", "ask_clarification"),
            ("Could we keep only in-stock items? Drop the stock filter.", "ask_clarification"),
            ("Are you sure? Drop the availability requirement.", "ask_clarification"),
        ):
            with self.subTest(text=text):
                self.assertEqual(protected_action(parse(text), Conversation()).name, decision)

    def test_a_unit_price_is_not_a_card_number_or_a_negated_edit(self):
        for text, low, high in (
            ("找一些项链，最高单价43美元。", None, 43),
            ("单独看皮带，最低售价36美金。", 36, None),
            ("围巾可不可以降到最多59美元？", None, 59),
            ("Keep all requirements untouched except for a maximum of $87.", None, 87),
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertEqual(req.refs, [])
                self.assertFalse(req.invalid_budget)
                self.assertEqual((req.changes.min_price, req.changes.max_price), (low, high))
        for text in (
            "我没说要改成最多48美元。",
            "我没说耳环能不能最高单价57美元。",
            "Do not set a maximum of $59.",
        ):
            with self.subTest(text=text):
                self.assertTrue(parse(text).invalid_budget)

    def test_current_and_already_displayed_only_agree_on_a_later_page(self):
        scores = {"displayed": 12, "current": 11, "next": 7, "fresh": 3}
        self.assertEqual(review.switch_intent(scores), ("displayed", 1))
        self.assertEqual(review.switch_intent(scores, paged=True), ("displayed", 5))
        scores["next"] = 13
        self.assertEqual(review.switch_intent(scores, paged=True), ("next", 1))

    def test_only_a_confident_displayed_prediction_can_fill_an_unknown_location(self):
        def location(page="other", score=7, paged=True):
            raw = {key: 4 if key == page else 0 for key in review.LOCATIONS}
            votes = review.Evidence({}, {}, raw, {})
            updated = review.switch_page(votes, ("displayed", score), 3, paged=paged)
            return max(updated.location, key=updated.location.get)

        self.assertEqual(location(), "current")
        self.assertEqual(location(score=5), "other")
        self.assertEqual(location(paged=False), "other")
        for page in ("recall", "redirect", "history", "pair"):
            self.assertEqual(location(page), page)

    def test_full_edit_needs_both_a_matching_saved_topic_and_model_support(self):
        def decode(text, *, saved=True, action="recall", source="literal", change="restore", strength=9):
            scores = {"route": {"new": 4}, "treatment": {"carry_budget": 5}}
            price = SimpleNamespace(sources={source: 9, "other": 0})
            page = SimpleNamespace(location={k: 7 if k == action else 0 for k in review.LOCATIONS})
            return review.switch_search(
                scores, "carry_budget", (change, strength), price, page, parse(text), 3, saved=saved
            )

        item = "Go back to the rings, same filters but with a new maximum of $75."
        self.assertTrue(parse(item).keeps_all_filters)
        self.assertEqual(decode(item), "recall")
        self.assertEqual(decode(item, action="other"), "recall")
        self.assertEqual(decode(item, action="other", strength=4), "carry_budget")
        for change in ({"saved": False}, {"change": "fresh"}, {"action": "redirect"}, {"source": "saved"}):
            with self.subTest(change=change):
                self.assertEqual(decode(item, **change), "carry_budget")
        self.assertEqual(decode(item.replace("same filters", "same brand")), "carry_budget")

    def test_reopening_and_comparing_requires_a_saved_search_and_compatible_predictions(self):
        def choose(*, label="restore", page="recall", source="recall", saved=True, refs=True):
            scores = {"route": {"new": 8}, "treatment": {"literal": 6}}
            req = parse("Recover the tie list and compare #3 and #1." if refs else "Find ties.")
            result = review.switch_search(
                scores,
                "literal",
                (label, 8),
                SimpleNamespace(sources={source: 7, "other": 0}),
                SimpleNamespace(location={page: 5, "other": 0}),
                req,
                3,
                saved=saved,
            )
            self.assertEqual(max(scores["treatment"], key=scores["treatment"].get), result)
            return result

        self.assertEqual(choose(), "recall")
        for veto in (
            {"label": "fresh"},
            {"source": "saved"},
            {"page": "redirect"},
            {"saved": False},
            {"refs": False},
        ):
            with self.subTest(veto=veto):
                self.assertEqual(choose(**veto), "literal")


class DecisionEvidenceTests(unittest.TestCase):
    def test_matching_source_votes_are_independent_of_candidate_order(self):
        strong = {"saved": 9, "current": 1, "recall": 2}
        close = {**strong, "current": 8}
        self.assertEqual(review.shared_source(strong, strong, 3), "saved")
        for alternate in (close, {**strong, "recall": 15}):
            self.assertIsNone(review.shared_source(strong, alternate, 3))
            self.assertIsNone(review.shared_source(alternate, strong, 3))

    def test_two_names_can_reverse_the_positions_without_reversing_the_command(self):
        for treatment, label in (("carry_budget", "first_budget"), ("recall", "first_recall")):
            scores = {"target": {"first": 0, "last": 4}}
            self.assertEqual(review.two_names(scores, treatment, {label: 9, "other": 1}, 3), treatment)
            self.assertGreater(scores["target"]["first"], scores["target"]["last"])
        for label in ("first_recall", "other"):
            scores = {"target": {"first": 0, "last": 4}}
            self.assertEqual(
                review.two_names(scores, "carry_budget", {label: 9, "last_budget": 1}, 3), "carry_budget"
            )
            self.assertEqual(scores["target"]["first"], 0)

    def test_score_units_only_change_for_confident_matching_operations(self):
        for initial, lead, won in ((7, 6, True), (20, 6, False), (2, 2, False)):
            for wish, alternative in (("first", "last"), ("last", "first")):
                scores = {"target": {wish: 0, alternative: initial}}
                votes = {wish + "_budget": lead, "other": 0}
                self.assertEqual(review.two_names(scores, "carry_budget", votes, 3), "carry_budget")
                self.assertEqual(scores["target"][wish] > scores["target"][alternative], won)

    def test_price_transfer_needs_a_recipient_and_a_confirmed_donor(self):
        def pick(*, target=3, change="saved_price", source="saved", donor="saved", transfer=3):
            scores = {
                "target": {"first": target, "last": 0},
                "treatment": {"recall": 7, "carry_budget": transfer},
            }
            selected = review.two_names(
                scores,
                "recall",
                {"last_budget": 10, "other": 0},
                3,
                change=(change, 7),
                donor=donor,
                prices=SimpleNamespace(sources={source: 6, "other": 0}),
            )
            if selected == "recall":
                self.assertEqual(scores["target"]["last"], 0)
                self.assertEqual(scores["treatment"]["carry_budget"], transfer)
            return selected

        self.assertEqual(pick(), "carry_budget")
        for veto in (
            {"donor": None},
            {"donor": "current"},
            {"change": "restore"},
            {"source": "current"},
            {"target": 11},
            {"transfer": 0},
        ):
            with self.subTest(change=veto):
                self.assertEqual(pick(**veto), "recall")

    def test_page_evidence_respects_compound_actions_and_prior_comparisons(self):
        for page, goal, resolved in (
            ("other", "list", True),
            ("pair", "list", False),
            ("other", "compare", False),
        ):
            evidence = review.Evidence({"list": 10, "compare": 1}, {}, {page: 8, "next": 0}, {})
            scores = {"route": {"current": 5, "next": 0}, "goal": {goal: 3, "rating": 2}}
            review.visible_action(scores, evidence, ("next", 7), [], 3)
            self.assertEqual(scores["route"]["next"] > scores["route"]["current"], resolved)


class SwitchTrainingTests(unittest.TestCase):
    def test_two_category_control_preserves_every_other_parameter(self):
        import numpy as np

        from eval.journeys import service

        with (
            service("no-direction") as path,
            np.load(review.CHECKPOINT, allow_pickle=False) as current,
            np.load(path / "backend/data/review_policy.npz", allow_pickle=False) as control,
        ):
            removed = {k for k in current.files if k.startswith("direction")}
            self.assertTrue({"directions", "direction.actions", "direction_sha256"} <= removed)
            self.assertEqual(set(control.files), set(current.files) - removed)
            for key in control.files:
                np.testing.assert_array_equal(control[key], current[key], strict=True)

    def test_new_examples_exclude_earlier_user_messages_and_masked_paraphrases(self):
        from backend.constraints import CatalogVocabulary
        from backend.embeddings import load_catalog
        from eval.context_protocol import normalized
        from eval.dataset import load_queries
        from eval.direction_examples import examples
        from eval.interruption_protocol import wording_mask
        from eval.journeys import EARLIER
        from eval.policy_examples import catalog
        from eval.reference_contrasts import contrasts

        labels = {key: (en, zh) for key, en, zh, *_ in catalog()}
        previous = {t["say"] for path in EARLIER for case in load_queries(path) for t in case["turns"]}
        rows = list(contrasts())
        self.assertEqual(rows, list(contrasts()))
        self.assertTrue({"displayed", "next", "revision", "restore", "fresh"} <= {row[2] for row in rows})
        rows.extend((row.state, row.message, row.transition) for row in examples())
        for classify in (normalized, wording_mask(CatalogVocabulary(load_catalog()), labels)):
            old = set(map(classify, previous))
            self.assertFalse({message for _, message, _ in rows if classify(message) in old})

    def test_contrasts_keep_the_same_two_mentions_and_their_order(self):
        from backend.context_policy import named_spans
        from eval.direction_examples import examples

        vocabulary = get_lexical_index().vocabulary
        rows = list(examples())
        size = len(review.DIRECTIONS) * 2
        for i in range(0, len(rows), size):
            group = rows[i : i + size]
            self.assertEqual(
                [r.transition for r in group], [t for t in review.DIRECTIONS for _ in range(2)]
            )
            self.assertEqual(len({r.state for r in group}), 1)
            orders = {tuple(k for _, _, k in named_spans(row.message, vocabulary)) for row in group}
            self.assertEqual(len(orders), 1)
            self.assertEqual(len(set(orders.pop())), 2)


class TransferLabelTests(unittest.TestCase):
    @staticmethod
    def search(name, price=70, **labels):
        fields = {"subcategories": [name], "max_price": price, "max_inclusive": False}
        return {"filters": fields, "tools": "search_products", **labels}

    def test_each_order_uses_the_last_price_and_never_copies_stock(self):
        from eval.journeys import named_transfers

        donor = self.search("belts")
        donor["filters"]["in_stock"] = True
        turns = [
            self.search("belts", 50),
            dict(donor, tools="refine_search"),
            self.search("socks", budget_from="belts", target_first=True),
            self.search("ties", budget_from="belts", target_first=False),
        ]
        self.assertEqual(list(named_transfers(turns)), [(2, "Target first"), (3, "Source first")])
        for wrong in ({"max_price": 50}, {"max_inclusive": True}, {"in_stock": True}):
            target = turns[-1]
            with self.assertRaisesRegex(ValueError, "source price"):
                list(named_transfers([*turns[:-1], dict(target, filters={**target["filters"], **wrong})]))

    def test_unavailable_sources_and_ambiguous_transfers_are_rejected(self):
        from eval.journeys import named_transfers

        source = self.search("socks")
        target = self.search("ties", budget_from="socks", target_first=False)
        detours = [self.search(name, 30) for name in ("belts", "shirts", "caps", "gloves", "jeans")]
        self.assertEqual(list(named_transfers([source, *detours[:4], target])), [(5, "Source first")])
        for turns in (
            [target],
            [source, *detours, target],
            [self.search("ties"), source, target],
            [source, dict(target, target_first=1)],
            [source, self.search("ties", target_first=True)],
            [source, dict(target, tools="refine_search")],
            [source, dict(target, filters=source["filters"])],
        ):
            with self.assertRaises(ValueError):
                list(named_transfers(turns))


class ReturnDistanceTests(unittest.TestCase):
    def test_distance_starts_at_the_last_interaction_in_each_category(self):
        turns = [
            {"filters": {"subcategories": [key]}} if key else {"tools": "choose_product"}
            for key in ("ties", None, "bags", "ties", None, "ties", "caps", None, "bags")
        ]
        self.assertEqual(list(time_away(turns)), [(3, 1), (8, 5)])

    def test_ten_turn_boundary_uses_intended_itinerary_even_after_a_miss(self):
        from eval.journeys import gaps, matched_returns
        from scripts.audit_renewal_memory import audit

        for distance in (9, 10):
            first = {"subcategories": ["ties"], "max_price": 70}
            second = {"subcategories": ["bags"], "max_price": 110}
            updated = {**first, "max_price": 60}
            turns = [
                {"filters": first},
                {"filters": second},
                *[{"tools": "compare_products"} for _ in range(distance - 1)],
                {"filters": updated},
            ]
            actual = [first, *([second] * distance), updated]
            episode = SimpleNamespace(
                case={"id": "repeat", "turns": turns},
                rows=[
                    {"passed": i != 2, "response": {"agent": {"filters": f}}} for i, f in enumerate(actual)
                ],
            )
            topic = {"name": "ties", "pending": False, "filters": first}
            records = [
                {"episode": "repeat", "turn": i + 1, "topics": [topic] if f == second else []}
                for i, f in enumerate(actual)
            ]
            self.assertEqual(list(gaps([episode])), [(distance, episode.rows[-1], False)])
            totals = audit([episode], records, distances=True)
            self.assertEqual(totals["10+ turns away"]["pass"], int(distance == 10))
            self.assertEqual(totals["Changed filters"]["pass"], 1)
            self.assertFalse(totals["Clean prefix"])
            for row in episode.rows:
                row["plan"] = {"route": "new"}
            self.assertFalse(matched_returns([episode], [episode])["10+ turns away"])
            episode.rows[2]["passed"] = True
            same = matched_returns([episode], [episode])["10+ turns away"]
            self.assertEqual(same["total"], int(distance == 10))


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires local Qwen weights")
class LiveReferenceTests(unittest.TestCase):
    def test_reopen_and_resolve_earlier_criterion_with_only_one_exchange_of_history(self):
        from backend import agent, dialogue, qwen_policy
        from backend.embeddings import load_catalog
        from eval.context_policy_report import ProgramExpected
        from eval.dataset import load_queries
        from eval.eval_agent import agent_client, send_turn
        from eval.journeys import RENEWALS

        # Previously released scripts cover a generic card name, a return
        # to the initial priority and two price donors after long detours.
        cases = {c["id"]: c["turns"] for c in load_queries(RENEWALS)}
        catalog = {str(p["id"]): p for p in load_catalog()}
        ranker = "ltr-guarded" if os.getenv("RUN_LTR_INTEGRATION") else "lexical"
        with (
            agent_client(ranker, personalize=False) as client,
            patch.object(agent.settings, "local_planner", "qwen"),
            patch.object(agent.settings, "planner_routing", "model"),
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rules decision")),
            patch.object(qwen_policy, "encode", wraps=qwen_policy.encode) as encode,
        ):
            for case in ("puppet-theatre", "trail-illustration", "coastal-survey", "station-lockers"):
                session = "reference-" + case
                expected = ProgramExpected()
                encode.reset_mock()
                for i, turn in enumerate(cases[case], start=1):
                    with self.subTest(case=case, turn=i):
                        response = send_turn(client, session, turn, expected)
                        meta = response["agent"]
                        self.assertEqual((meta["planner"], meta["fallback"]), ("qwen", None))
                        self.assertEqual(encode.call_count, i)
                        checks = expected.score(turn, response, catalog)["checks"]
                        self.assertTrue(all(checks.values()), checks)
                        if "filters" in turn:
                            self.assertEqual(meta["filters"], turn["filters"])
                        state = dialogue.recall(session)
                        self.assertEqual(state.turn, i)
                        self.assertLessEqual(len(state.history), 2)
