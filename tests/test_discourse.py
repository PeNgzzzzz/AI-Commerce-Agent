"""Checks for cross-category consent, corrections and time-relative product references."""

import os
import unittest
from dataclasses import replace
from unittest.mock import Mock, patch

import numpy as np

from backend import agent, dialogue, grounding
from backend.dialogue import Conversation, Search, Topic
from backend.plan_execution import (
    bind_filters,
    needs_budget,
    resolve_scope,
    search_action,
)
from backend.planning import read_only
from backend.policy import Policy
from backend.retrieval import get_lexical_index
from backend.shared_session import SessionUnavailable
from eval.eval_agent import agent_client
from tests.test_grounding import plan, request


class EvidenceTests(unittest.TestCase):
    def test_pair_page_votes_respect_order_and_an_already_loaded_page(self):
        from backend.context_policy import Context
        from tests.test_grounding import votes

        req = request("Compare the first and second cards on this page.")
        for location, paged, current, following, anchors, expected in (
            ("visible", True, 1, 30, (1, 2), "current"),
            ("visible", True, 1, 30, (2, 1), "next"),
            ("visible", False, 1, 48, (1, 2), "next"),
            ("next", False, 13, 1, (1, 2), "next"),
            ("next", True, 10, 1, (1, 2), "current"),
            ("next", True, 6, 1, (1, 2), "next"),
        ):
            ctx = Context(mode="list", size=3, paged=paged)
            scores = {
                "route": {"current": current, "next": following},
                "goal": {"compare": 6, "list": 0},
                "treatment": {"literal": 5, "recall": 0},
            }
            reading = votes(location, goal="compare", left="first", right="second")
            grounding.page_route(scores, reading, ctx, req, anchors, 3.0)
            self.assertEqual(max(scores["route"], key=scores["route"].get), expected)

    def test_single_card_location_breaks_ties_without_overriding_a_clear_page_decision(self):
        from backend.context_policy import Context
        from tests.test_grounding import votes

        ctx = Context(mode="list", size=3)
        req = request("More information on the second item please.")
        for location, current, following, expected in (
            ("next", 12, 1, "current"),
            ("visible", 2, 18, "next"),
            ("next", 2, 1, "next"),
            ("visible", 1, 2, "current"),
        ):
            scores = {
                "route": {"current": current, "next": following},
                "goal": {"details": 5, "list": 0},
                "treatment": {"literal": 5, "recall": 0},
            }
            reading = votes(location, goal="details", left="second")
            grounding.page_route(scores, reading, ctx, req, (2,), 3.0)
            self.assertEqual(max(scores["route"], key=scores["route"].get), expected)

    def test_position_of_the_criterion_is_not_a_position_on_the_page(self):
        for text, indices in (
            ("Consider my first-ever glove choice. Use its basis on positions 3 and 2.", [3, 2]),
            ("Use the rule we picked at first. Decide between the first and second.", [1, 2]),
            ("Use my very first belt decision as the criterion for options two and one.", [2, 1]),
            ("Compare the first glove with the last glove.", [1, 3]),
            ("比较开头跟结尾那两件。", [1, 3]),
            ("尾端的跟第一条，谁评价好？", [3, 1]),
            ("Have another look at first and third.", [1, 3]),
            ("Compare the first pair of shoes and the second pair.", [1, 2]),
            ("用选项链时头一个标准挑选第二条和第一条。", [2, 1]),
            ("第三批先不要，在现在这页看第二件。", [2]),
            ("看看前面那页之前，先看第一批。", []),
            ("只比较尾件跟首件。", [3, 1]),
            ("帮我比较末位与当中这款。", [3, 2]),
            ("第一批的标准不变，价格110美元以下，不算110。", []),
        ):
            with self.subTest(text=text):
                self.assertEqual(request(text).refs, indices)
        self.assertFalse(read_only(request("参考购买者之前的评价来选。").text))
        self.assertTrue(read_only(request("参考购买者评价，然后帮我下单。").text))

    def test_advice_about_two_products_does_not_authorize_a_purchase(self):
        for text in (
            "Which of #1 and #3 would you choose? I plan to buy the better rated pair.",
            "I want to buy the less expensive one between #1 and #2. Which is that?",
        ):
            self.assertFalse(read_only(request(text).text), text)
        for text in (
            "I need to buy the cheaper pair.",
            "Could you buy the cheaper of #1 and #2? Which is it?",
            "Which is cheaper, #1 or #3? Buy the cheaper one.",
            "I want to buy the cheaper of #1 and #2. Which is it? Add it to my cart.",
            "Which of #1 and #3 is cheaper? I want to buy the cheaper pair and check out.",
            "I plan to buy the cheaper of #1 and #3. Which shall I pick? Buy it for me.",
            "I want to buy the cheaper one. Which of #2 and #7 is it?",
        ):
            self.assertTrue(read_only(request(text).text), text)

    def test_order_qualifier_must_stay_within_the_requested_set(self):
        proposal = plan(route="current", goal="compare", scope="mentioned")
        for text, n, selected in (
            ("Compare the last two items in reverse order.", 3, [3, 2]),
            ("Compare the last two items in reverse order.", 2, [2, 1]),
            ("Compare the last two items in reverse order.", 1, []),
            ("Compare the first two, second one first.", 3, [2, 1]),
            ("Compare the last two, beginning with the last one.", 3, [3, 2]),
            ("See the bottom two, start at the last.", 2, [2, 1]),
            ("Compare the last two, starting with the first.", 3, []),
            ("Compare the last two, first one first.", 3, []),
            ("Compare the last two, first one first.", 2, [1, 2]),
            ("Compare the top two items, third one first.", 3, []),
            ("Compare the two after the first item.", 3, [2, 3]),
            ("Compare the two after the first item.", 2, []),
            ("Compare the two before the last item.", 3, [1, 2]),
            ("Compare the two before the last item.", 2, []),
            ("Compare the two before the third item.", 2, []),
            ("Compare the last two from bottom to top.", 3, [3, 2]),
            ("后两双按倒序比较。", 3, [3, 2]),
            ("前两款从下往上看，区别是什么？", 3, [2, 1]),
        ):
            with self.subTest(text=text, n=n):
                req = request(text, n)
                self.assertNotIn("tops", req.changes.subcategories)
                state = Conversation(visible=({},) * n)
                self.assertEqual(resolve_scope(proposal, req, state), selected)

    def test_explicit_spending_bounds_and_qualified_ends(self):
        for text, amount, inclusive in (
            ("List belts through $74.55 inclusive.", 74.55, True),
            ("Belts up through $104 exclusive.", 104, False),
            ("Find earrings. Allow as much as $95 per pair.", 95, True),
            ("New list, as much as $124 for each.", 124, True),
            ("Try trousers. $135 is as high as we'll go.", 135, True),
            ("手表价位在146美元之下。", 146, False),
            ("手表146美金以下，不算146.00。", 146, False),
            ("手表146美元以下，不算运费。", 146, True),
            ("手表146美元以下，不算146号。", 146, True),
            ("手表146美元以内，但不包括本数。", 146, False),
            ("买手表我出到135美元。", 135, True),
            ("手表卖到166美元都可以。", 166, True),
        ):
            with self.subTest(text=text):
                req = request(text)
                self.assertFalse(req.invalid_budget)
                self.assertEqual(req.changes.max_price, amount)
                self.assertEqual(req.changes.max_inclusive, inclusive)
                self.assertIsNone(req.changes.min_price)
        f = request("手表112美金以上，不算112。").changes
        self.assertEqual((f.min_price, f.min_inclusive), (112, False))

    def test_unsupported_prices_cannot_use_spending_or_inclusion_as_a_fallback(self):
        for text in (
            "I won't allow as much as $38.",
            "I saved as much as $38 on belts.",
            "As much as $38 more than that one.",
            "I can spend as much as $38 or above.",
            "Allow as much as $38 for the delivery.",
            "Shipping through $38 inclusive.",
            "$38 is as high as I'll go on shipping.",
            "The fee will be as much as $38.",
            "Check the shipping fee up through $38 inclusive.",
            "Allow as much as CA$38 per item.",
            "运费我出到38美元。",
            "这件衣服我不想卖到38美元都可以。",
            "围巾38美元以下，不算39。",
            "衣服38美元以下不包含37美元。",
        ):
            with self.subTest(text=text):
                req = request(text)
                self.assertTrue(req.invalid_budget, text)

    def test_a_condition_on_a_search_is_distinct_from_a_question_about_changing_stock(self):
        for text in (
            "Could I see the belts, even if they are sold out?",
            "Can you show me watches, without the previous in-stock filter?",
        ):
            req = request(text)
            self.assertNotIn("stock", req.clear)
            self.assertIs(grounding.availability(req, "require"), req)
            self.assertIn("stock", grounding.availability(req, "release").clear)
        for text in (
            "Could I see the belts? Even if they are sold out?",
            "Could I see the belts, even if they are sold out, or should I wait?",
            "Can we drop the stock condition on watches?",
            "Can you show watches, is that possible without the stock requirement?",
            "Can you show in-stock watches, even if they are sold out?",
            "Can you show these, without the stock requirement?",
        ):
            req = request(text)
            self.assertIs(grounding.availability(req, "release"), req, text)

    def test_stock_permission_is_local_and_requires_a_proposal(self):
        for text in (
            "颜色别改，缺货的也可以。",
            "预算先别动，没货的也能显示。",
            "找裤子，不筛库存。",
            "只拿来预算，库存要求不跟过去。",
            "找耳环，这回别再筛选现货。",
            "帽子先不要求库存，不用有货也行。",
            "只用这个限额，不带上原来的现货筛选。",
            "Try this price without its stock condition.",
            "Don't change the price cap, even if they're not in stock.",
        ):
            with self.subTest(text=text):
                req = request(text)
                self.assertFalse(req.changes.in_stock)
                self.assertNotIn("stock", req.clear)
                self.assertIs(grounding.availability(req, "require"), req)
                resolved = grounding.availability(req, "release")
                self.assertIn("stock", resolved.clear)
                self.assertEqual(resolved.changes, req.changes)
        for text in (
            "我不是不要现货条件。",
            "缺货的也可以吗？",
            "我没说不筛库存。",
            "不能不筛库存。",
            "只要现货。不要现货条件。",
            "不要现货条件吗？",
            "库存别动，没货的也可以。",
            "Don't change the stock filter. Include unavailable ones.",
            "I never agreed to allow out of stock.",
            "Don't go without its stock condition.",
            "Keep the stock requirement. Without the availability filter.",
            "保留现货限制，同时不带库存要求。",
        ):
            req = request(text)
            self.assertIs(grounding.availability(req, "release"), req, text)


class InferredCategoryTests(unittest.TestCase):
    def test_a_displayed_page_confirms_an_inference_without_changing_the_explicit_filters(self):
        from backend.constraints import Constraints
        from backend.context_policy import Context

        spec = Search(filters=Constraints(max_price=123), inferred_article="belts")
        belt = {"subcategory": "belts"}
        for products in ((), (belt, {}), (belt, {"subcategory": "wallets"})):
            state = Conversation().new_page(spec, fresh=True, products=products)
            self.assertIsNone(state.active_topic())
        state = Conversation().new_page(spec, fresh=True, products=(belt, belt))
        self.assertEqual(state.active_topic().article, "belts")
        self.assertFalse(state.filters.subcategories)
        self.assertNotIn("subcategories", state.public_filters())
        self.assertEqual(Context.observe(state).filters.subcategories, {"belts"})
        self.assertEqual(state.active_topic().filters.max_price, 123)
        self.assertIsNone(replace(state, search=replace(spec, rejected=frozenset({"123"}))).active_topic())

    def test_inferred_topic_survives_a_switch_and_can_own_an_earlier_bound(self):
        proposal = Mock()
        with (
            agent_client("lexical", personalize=False, planner=Policy("test", proposal)) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
        ):
            session = "unnamed-prior"

            def send(msg, **fields):
                proposal.return_value = plan(**fields)
                reply = client.post("/chat", headers={"X-Session-Id": session}, json={"message": msg})
                reply.raise_for_status()
                return reply.json()["agent"]

            initial = send("Something that tells time under $160 in stock.", article="watches")
            self.assertEqual(initial["inferred_article"], "watches")
            self.assertNotIn("subcategories", initial["filters"])
            send("Choose by price", route="current", scope="page", goal="price")
            send("Show wallets below $95.")
            state = dialogue._unpack(dialogue._pack(dialogue.recall(session)))
            self.assertEqual(state.topics[0].article, "watches")
            self.assertEqual(state.topics[0].first_priority, "price")
            moved = send("Try gloves with my watch budget.", treatment="carry_budget", target="first")
            self.assertEqual(
                moved["filters"], {"subcategories": ["gloves"], "max_price": 160, "max_inclusive": False}
            )
            chosen = send("Go back to the watches.", treatment="recall")
            self.assertEqual(chosen["filters"], {**initial["filters"], "subcategories": ["watches"]})
            self.assertEqual(chosen["last_priority"], "price")
            self.assertNotIn("watches", [t.article for t in dialogue.recall(session).topics])


class DescriptionTests(unittest.TestCase):
    def setUp(self):
        self.vocab = get_lexical_index().vocabulary
        self.state = Conversation(
            search=Search(filters=request("Belts in stock under $90").changes), visible=({}, {}, {})
        )
        self.scores = {
            "new_product": 0.94,
            "purpose": {"gloves": 0.63, "belts": 0.18},
            "described_article": {"gloves": 0.57, "belts": 0.1},
        }
        self.utterance = request("Could you find some soft winter coverings for my fingers?")
        self.proposal = plan(treatment="switch_by_use", article="gloves")

    def test_a_first_description_can_resolve_disagreement_with_less_evidence_than_a_switch(self):
        scores = {
            "new_product": 0.84,
            "described_article": {"gloves": 0.31, "scarves": 0.26},
            "purpose": {"gloves": 0.27, "scarves": 0.51},
        }

        empty = Conversation()

        def pick(state=empty, **changed):
            return grounding.described_product({**scores, **changed}, self.utterance, state, "list")

        self.assertEqual(pick(), "gloves")
        self.assertFalse(pick(self.state))
        self.assertFalse(pick(new_product=0.56))
        self.assertFalse(pick(described_article={"gloves": 0.18, "scarves": 0.12}))
        self.assertFalse(pick(described_article={"gloves": 0.4, "scarves": 0.39}))
        self.assertEqual(pick(self.state, described_article={"gloves": 0.53, "scarves": 0.19}), "gloves")

    def test_learned_category_alone_does_not_request_a_switch(self):
        def pick(state=None, goal="list", **changes):
            return grounding.described_product(
                {**self.scores, **changes}, self.utterance, state or self.state, goal
            )

        self.assertEqual(pick(), "gloves")
        self.assertFalse(pick(new_product=0.12))
        self.assertFalse(pick(described_article={"belts": 0.70, "gloves": 0.15}))
        self.assertFalse(pick(goal="bundle"))
        self.assertFalse(pick(history_ordinal=2))
        self.assertFalse(pick(replace(self.state, pending="topic")))
        self.assertFalse(pick(replace(self.state, search=Search(filters=request("Gloves").changes))))
        self.assertFalse(
            grounding.described_product(
                {"purpose": self.scores["purpose"]}, self.utterance, self.state, "list"
            )
        )

    def test_an_implied_product_needs_independent_support_against_a_comparison_or_bundle(self):
        # A high category score does not decide if we should start
        # a search, inspect existing products, or shop for multiple goods.
        for intent in ("compare", "bundle"):
            self.assertFalse(grounding.described_product(self.scores, self.utterance, self.state, intent))
            scores = {**self.scores, "single_list": True}
            self.assertEqual(
                grounding.described_product(scores, self.utterance, self.state, intent), "gloves"
            )
            self.assertFalse(
                grounding.described_product(
                    scores, request("Gloves and socks for $125"), self.state, intent
                )
            )
            self.assertFalse(
                grounding.described_product(scores, request("Compare #3 and #1."), self.state, intent)
            )
            scores["described_article"] = {"gloves": 0.31, "belts": 0.32}
            scores["purpose"] = {"gloves": 0.42, "belts": 0.28}
            self.assertFalse(grounding.described_product(scores, self.utterance, self.state, intent))

    def test_time_order_is_only_applied_to_the_cards_or_searches_it_modifies(self):
        for text, expected in (
            (
                "In reverse order of the saved searches, reopen number 2. On that page compare the bottom two.",
                [2, 3],
            ),
            ("Compare the bottom two in reverse order.", [3, 2]),
            ("保存的品类按倒序，恢复第二个。在那里，看看后两件的对比。", [2, 3]),
            ("查看后两件，倒序比较。", [3, 2]),
        ):
            self.assertEqual(request(text).refs, expected, text)

    def test_a_description_cannot_erase_a_literal_requirement(self):
        def act(req, proposal=None, state=None):
            return search_action(proposal or self.proposal, req, state or self.state, self.vocab).name

        self.assertEqual(act(self.utterance), "search_products")
        for req in (
            request("Keep my previous budget."),
            request("Tell me about #2."),
            request("Make it cheaper than $30."),
            request("I need something to keep my hands warm. Under €95."),
            request("No more than $90, in stock."),
            request("预算先改成140美元。"),
            request("Can you show me socks?"),
            replace(self.utterance, missing_topic=True),
        ):
            self.assertEqual(act(req), "ask_clarification", req.raw)
        for name in ("", "belts", "not_a_catalog_key"):
            self.assertEqual(
                act(self.utterance, plan(treatment="switch_by_use", article=name)),
                "ask_clarification",
                name,
            )
        self.assertEqual(act(self.utterance, plan(article="gloves")), "ask_clarification")
        self.assertEqual(
            act(self.utterance, state=replace(self.state, pending="budget")), "ask_clarification"
        )
        with self.assertRaises(ValueError):
            plan(treatment="switch_by_use", route="edit")

    def test_explicit_limits_and_availability_belong_to_the_new_description(self):
        for text, amount, inclusive, stock in (
            (
                "Could you find some soft winter coverings for my fingers? In stock, below $124.",
                124,
                False,
                True,
            ),
            ("给我找天冷能给双手保暖的东西，五根指头要分开。最多126美元。", 126, True, False),
        ):
            with self.subTest(text=text):
                req = request(text)
                self.assertEqual(
                    grounding.described_product(self.scores, req, self.state, "list"), "gloves"
                )
                bound = bind_filters(self.proposal, req, self.state, self.vocab)
                action = search_action(self.proposal, bound, self.state, self.vocab)
                self.assertEqual(action.name, "search_products")
                self.assertEqual(action.args["query"], "gloves")
                self.assertEqual(bound.changes.max_price, amount)
                self.assertEqual(bound.changes.max_inclusive, inclusive)
                self.assertEqual(bound.changes.in_stock, stock)
                self.assertFalse(bound.changes.subcategories or bound.carry)
                self.assertEqual(self.state.filters.max_price, 90)
                self.assertTrue(self.state.filters.in_stock)

    def test_after_a_failed_return_no_page_positions_can_bind_to_an_unrelated_search(self):
        state = replace(self.state, pending="topic")
        for msg, proposal in (
            ("Which costs less, #2 or #3?", plan(route="current", goal="price", scope="mentioned")),
            ("Next page please.", plan(route="next")),
            ("Update the budget to $57.", plan(route="edit")),
        ):
            req = request(msg)
            self.assertTrue(bind_filters(proposal, req, state, self.vocab).missing_topic, msg)
            self.assertFalse(bind_filters(proposal, req, self.state, self.vocab).missing_topic, msg)
        result = bind_filters(
            plan(route="current", goal="details", scope="mentioned"),
            request("Show details for belt #2."),
            state,
            self.vocab,
        )
        self.assertFalse(result.missing_topic)

    def test_switch_edit_and_restore_both_topics_after_serialization(self):
        decide = Mock()
        with agent_client("lexical", personalize=False, planner=Policy("test", decide)) as client:

            def send(message, proposal):
                decide.return_value = proposal
                name = "implicit-products"
                reply = client.post("/chat", headers={"X-Session-Id": name}, json={"message": message})
                reply.raise_for_status()
                # A different worker would read its copy from the packed conversation.
                dialogue.CONVERSATION_MEMORY[name] = dialogue._unpack(dialogue._pack(dialogue.recall(name)))
                return reply.json()["agent"]

            before = send("Find belts in stock at most $90.", plan())
            first = send(self.utterance.raw, self.proposal)
            self.assertEqual(first["inferred_article"], "gloves")
            self.assertEqual(first["filters"], {})
            edited = send("Limit those to $105 at most.", plan(route="edit"))
            self.assertEqual(edited["filters"], {"max_price": 105, "max_inclusive": True})
            again = send("Go back to the belts.", plan(treatment="recall"))
            self.assertEqual(again["filters"], before["filters"])
            restored = send("Restore my previous gloves search.", plan(treatment="recall"))
            self.assertEqual(restored["filters"], {**edited["filters"], "subcategories": ["gloves"]})

    def test_implicit_switch_with_independent_cap_and_strictness_survives_return(self):
        decide = Mock()
        with agent_client("lexical", personalize=False, planner=Policy("test", decide)) as client:

            def send(message, proposal):
                decide.return_value = proposal
                reply = client.post(
                    "/chat", headers={"X-Session-Id": "priced-use"}, json={"message": message}
                )
                reply.raise_for_status()
                return reply.json()

            start = send("Belts in stock under $90.", plan())["agent"]
            reply = send(self.utterance.raw + " Below $141.", self.proposal)
            self.assertEqual(reply["agent"]["filters"], {"max_price": 141, "max_inclusive": False})
            self.assertEqual(reply["agent"]["inferred_article"], "gloves")
            self.assertTrue(reply["products"])
            self.assertTrue(all(p["price"] < 141 for p in reply["products"]))
            back = send("Let me see those belts again.", plan(treatment="recall"))
            self.assertEqual(back["agent"]["filters"], start["filters"])
            again = send("Go back to that search for gloves.", plan(treatment="recall"))
            self.assertEqual(
                again["agent"]["filters"], {**reply["agent"]["filters"], "subcategories": ["gloves"]}
            )

    def test_repeated_boundary_is_distinct_from_a_new_equality(self):
        for qualifier, inclusive in [
            ("including exactly", True),
            ("excluding precisely", False),
            ("not including exactly", False),
        ]:
            c = request(f"Find ties up to $82, {qualifier} $82.").changes
            self.assertIsNone(c.min_price)
            self.assertEqual((c.max_price, c.max_inclusive), (82, inclusive))
        self.assertEqual(request("Find ties at exactly $82.").changes.min_price, 82)
        for msg, values in [
            ("Put the closing and opening entries side by side.", [3, 1]),
            ("Compare the two at the front.", [1, 2]),
            ("看看位置二与位置三。", [2, 3]),
            ("请从最后一件往上数两件，依次介绍。", [3, 2]),
        ]:
            self.assertEqual(request(msg).refs, values)


class StateIsolationTests(unittest.TestCase):
    def test_repeated_category_switches_keep_only_each_topics_filters_and_priorities(self):
        """Stress the session codec and LRU order independently of model accuracy."""
        from random import Random

        from backend.constraints import Constraints

        rng = Random(614)
        names = ("belts", "wallets", "gloves", "watches", "socks", "earrings", "shirts")
        catalog = get_lexical_index().by_id.values()
        by_type = {k: tuple(p for p in catalog if p["subcategory"] == k)[:2] for k in names}
        state = Conversation()
        # Insertion order represents the active category and its bounded
        # predecessors. The reference never reads back from Conversation.
        expected = {}
        for turn in range(1, 257):
            key = rng.choice([k for k in names if k != next(reversed(expected), None)])
            prior = expected.pop(key, None)
            if prior:
                criteria = prior[1:]
                f = prior[0]
            else:
                criteria = (None, None)
                f = Constraints(subcategories=frozenset({key}))
            if not prior or rng.randrange(3) == 0:
                f = replace(f, max_price=200 + turn, max_inclusive=bool(turn % 2))
            # On half the switches the product was identified from a
            # description. The literal request has no category in that case.
            search = (
                Search(filters=f)
                if turn % 2
                else Search(filters=replace(f, subcategories=frozenset()), inferred_article=key)
            )
            current = state.new_page(search, fresh=True, restore=bool(prior), products=by_type[key])
            self.assertEqual((current.first_priority, current.last_priority), criteria)
            self.assertFalse(current.compared or current.opening or current.selection or current.pair)
            self.assertIsNone(current.winner)
            self.assertIsNone(current.focus)
            choice = rng.choice(("price", "rating"))
            expected[key] = (f, criteria[0] or choice, choice)
            if len(expected) > dialogue.TOPIC_LIMIT + 1:
                del expected[next(iter(expected))]
            chosen = replace(
                current,
                turn=turn,
                first_priority=criteria[0] or choice,
                last_priority=choice,
                winner=2,
                compared=(2, 1),
                selection=(1, 2),
                opening=(1, 2),
                focus=1,
            )
            state = dialogue._unpack(dialogue._pack(chosen))
            topics = (state.active_topic(), *state.topics)
            self.assertEqual([t.article for t in topics], list(reversed(expected)))
            self.assertEqual(
                [(t.filters, t.first_priority, t.last_priority) for t in topics],
                list(reversed(expected.values())),
            )

    def test_legacy_inferred_page_does_not_shadow_the_active_price(self):
        from backend.constraints import Constraints

        catalog = get_lexical_index().by_id.values()
        belt = next(p for p in catalog if p["subcategory"] == "belts")
        stale = Topic(Constraints(subcategories=frozenset({"belts"}), max_price=154))
        other = Topic(Constraints(subcategories=frozenset({"wallets"}), max_price=104))
        current = Search(inferred_article="belts", filters=Constraints(max_price=118))
        state = Conversation(turn=20, search=current, topics=(stale, other), visible=(belt,))
        migrated = dialogue._unpack(dialogue._pack(state))
        self.assertEqual(migrated.topics, (other,))
        self.assertEqual(migrated.active_topic().filters.max_price, 118)
        # A prediction with no supporting page cannot invalidate a record.
        empty = dialogue._unpack(dialogue._pack(replace(state, visible=())))
        self.assertEqual(empty.topics, (stale, other))

    def test_only_bound_active_or_saved_amounts_can_end_a_budget_question(self):
        vocab = get_lexical_index().vocabulary
        active = Search(filters=request("Socks").changes, budget_pending=True)
        old = Topic(request("Belts in stock below $125").changes)
        state = Conversation(search=active, pending="budget", topics=(old,))
        for msg, choice in (
            ("Return to belts", plan(treatment="recall")),
            ("Open gloves on my belt budget", plan(treatment="carry_budget", target="first")),
            ("Open belts on their own earlier budget", plan(treatment="carry_budget", source="saved")),
        ):
            with self.subTest(msg=msg):
                r = bind_filters(choice, request(msg), state, vocab)
                self.assertFalse(r.missing_topic or r.invalid_budget)
                action = search_action(choice, r, state, vocab)
                self.assertEqual(action.name, "search_products")
                self.assertFalse(needs_budget(state, r, action))
                self.assertTrue(needs_budget(state, replace(r, source_filters=None), action))
                self.assertTrue(needs_budget(state, replace(r, source_filters=active.filters), action))
                self.assertTrue(needs_budget(state, replace(r, invalid_budget=True), action))
        req = bind_filters(plan(treatment="carry_budget"), request("Gloves on this budget"), state, vocab)
        self.assertTrue(req.invalid_budget)
        self.assertTrue(state.budget_pending)

    def test_repeated_detours_and_explicit_correction_are_independent(self):
        proposal = Mock()
        with (
            agent_client("lexical", personalize=False, planner=Policy("test", proposal)) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
        ):
            key = "separate-edits"

            def send(msg, **decision):
                proposal.return_value = plan(**decision)
                result = client.post("/chat", headers={"X-Session-Id": key}, json={"message": msg})
                result.raise_for_status()
                return result.json()["agent"]

            first = send("Show belts in stock below $132.", goal="price", scope="page")
            self.assertTrue(first["visible_ids"])
            other = send("Now shirts up to £75.")
            self.assertEqual(other["pending"], "budget")
            back = send("Take me back to belts.", treatment="recall")
            self.assertEqual(back["filters"], first["filters"])
            self.assertEqual(back["last_priority"], "price")
            self.assertIsNone(back["pending"])
            for i in range(14):
                send(f"Show #{1 + i % 2}", route="current", goal="details", scope="mentioned")
            saved = dialogue._unpack(dialogue._pack(dialogue.recall(key)))
            self.assertEqual(len(saved.history), 2)
            self.assertEqual(saved.topics[0].article, "shirts")
            self.assertTrue(saved.topics[0].budget_pending)
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("stale budget")):
                bad = send("Bring those shirts back.", treatment="recall")
                self.assertEqual(bad["pending"], "budget")
            self.assertNotIn("max_price", bad["filters"])
            direct = send("Give me gloves using the belt budget.", treatment="carry_budget", target="first")
            self.assertEqual(
                direct["filters"], {"subcategories": ["gloves"], "max_price": 132, "max_inclusive": False}
            )
            self.assertIsNone(direct["last_priority"])
            retry = send("Search shirts again under $116.", treatment="recall")
            self.assertEqual(retry["filters"]["max_price"], 116)
            self.assertFalse(dialogue.recall(key).budget_pending)
            self.assertEqual(
                send("And back to belts again.", treatment="recall")["filters"], first["filters"]
            )

    def test_unsuccessful_priced_lookup_cannot_authorize_an_unbounded_retry(self):
        proposal = Mock()
        with agent_client("lexical", personalize=False, planner=Policy("test", proposal)) as client:
            session = "pending-topic"

            def send(msg, **decision):
                proposal.return_value = plan(**decision)
                reply = client.post("/chat", headers={"X-Session-Id": session}, json={"message": msg})
                reply.raise_for_status()
                return reply.json()["agent"]

            initial = send("Gloves at most $110")
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("lost limit")):
                reply = send("Go back to scarves with a new limit of $85", treatment="recall")
                self.assertEqual(reply["pending"], "topic")
                packed = dialogue._pack(dialogue.recall(session))
                self.assertEqual(dialogue._unpack(packed).unresolved_price_for, "scarves")
                old = dict(packed)
                old.pop("unresolved_price_for")
                self.assertFalse(dialogue._unpack(old).unresolved_price_for)
                for invalid in ({"pending": None}, {"unresolved_price_for": "not_in_catalog"}):
                    with self.assertRaises(SessionUnavailable):
                        dialogue._unpack({**packed, **invalid})
                for msg in ("Other scarves please", "换一批围巾"):
                    again = send(msg)
                    self.assertEqual(again["pending"], "topic")
                    self.assertEqual(again["filters"], initial["filters"])
            corrected = send("Show scarves under $92.")
            self.assertEqual(corrected["filters"]["max_price"], 92)
            self.assertFalse(dialogue.recall(session).unresolved_price_for)
            self.assertEqual(dialogue.recall(session).topics[0].article, "gloves")

    def test_recipient_scoring_cannot_create_a_transfer(self):
        v = get_lexical_index().vocabulary
        req = request("Find belts with the spending limit from wallets.")
        scores = {
            "route": {"new": 9},
            "treatment": {"carry_budget": 10, "recall": 4},
            "target": {"first": 0, "last": 1},
        }
        self.assertEqual(list(grounding.transfer_candidates(scores, req, v)), ["belts", "wallets"])
        for text in (
            "Use my wallet spending limit.",
            "Use the belt limit for scarves and gloves.",
            "Set the limit for belts and gloves to $70.",
            "Find belts with my wallet budget in EUR 80.",
        ):
            self.assertFalse(grounding.transfer_candidates(scores, request(text), v), text)
        for edit in (
            {"route": {"current": 4}},
            {"treatment": {"recall": 5}},
            {"treatment": {"carry_color": 7}},
        ):
            self.assertFalse(grounding.transfer_candidates({**scores, **edit}, req, v))
        for vote in (None, np.array([[2.0], [2.9]])):
            grounding.rank_recipient(scores, vote, 3)
            self.assertEqual(scores["target"], {"first": 0, "last": 1})
        grounding.rank_recipient(scores, np.array([[9.0], [0.0]]), 3)
        self.assertGreater(scores["target"]["first"], scores["target"]["last"])
        self.assertEqual(scores["treatment"], {"carry_budget": 10, "recall": 4})


# Out-of-training follow-ups about a use or preference. The new model
# must not interpret any of these as permission to change product type.
FOLLOW_UPS = (
    "I want cheaper options.",
    "Show me something similar.",
    "Would this keep me warm?",
    "Anything like that, for cycling?",
    "Which of them goes best with my work clothes?",
    "I only need these for winter, please narrow it down.",
    "Could you try more casual styles?",
    "Nothing formal. This would be for my commute.",
    "Is there something in the same style for running errands?",
    "More options that fit inside the limit.",
    "Which one would stand up to wind and snow?",
    "Can I see more of those on this budget?",
    "Let's compare the ends of this list.",
    "I'd like something without any long straps.",
    "How about a less expensive version suitable for everyday wear?",
    "These look fine but which would keep my fingers the warmest?",
    "Is this suitable for someone who travels with a computer?",
    "One more group to look at. I'm buying this for a friend.",
    "Keep these. Which has the best rating?",
    "Tell me about the fastening on the middle one.",
    "关键是冬天戴着够不够暖和？",
    "能找几个更实惠的吗？",
    "想要相近款式，周末逛街的时候用。",
    "预算里的再来一点。",
    "我平时骑车上班，想要更耐用的。",
    "保留刚才的价格。其他的还有吗？",
    "你觉得第一个可以通勤用吗？",
    "主要是送人，挑其中评分最高的那个。",
    "我担心最末的那个不能保暖。",
    "想找薄一点的，适合开车用。",
    "还有没有图里这种？",
    "想接着看看，找个适合带着去上学的。",
    "买给小朋友的，之前的价位不变。",
    "还想看同类型其他样式，防晒效果好点的。",
    "我不喜欢这个样子，还有别的吗？",
    "按刚才的条件，想要能保暖的，别太厚。",
    "哪一个方便在车上用？",
    "适合春季运动吗？",
    "跟前面最后那个比，哪个适合出差带在身边？",
    "还能给我一组不同选择吗？",
)


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires offline Qwen")
class DescriptionIntegrationTests(unittest.TestCase):
    def test_ambiguous_follow_up_is_not_an_independent_product(self):
        from backend.qwen_policy import QwenPolicy

        qwen = QwenPolicy()
        state = Conversation(
            search=Search(filters=request("Gloves in stock up to $140.").changes), visible=({}, {}, {})
        )
        for text in (
            *FOLLOW_UPS,
            "Make it cheaper than $30.",
            "Just lower it to $103, I need it in winter.",
            "I'd like more like these under $117.",
            "Keep this list under $109. I need these on cold days.",
            "天冷的时候能挡风就好，还是那批，改到135美元以内。",
            "要有现货的，价格上限收紧到115美元。",
        ):
            with self.subTest(text=text):
                self.assertNotEqual(qwen.decide(state, text).treatment, "switch_by_use")
