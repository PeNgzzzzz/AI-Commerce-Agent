"""Regression checks at the boundary between trained proposals and actual shopping state."""

import unittest
from dataclasses import replace

from backend import grounding
from backend.constraints import Constraints
from backend.context_policy import Context
from backend.dialogue import Conversation, Search, Topic, _pack, _unpack
from backend.grounding import Reading, Vote
from backend.plan_execution import (
    bind_filters,
    defer_inspection,
    resolve_scope,
    resume_inspection,
)
from backend.policy import Plan
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request


def request(text, count=3):
    return Request.parse(text, get_lexical_index().vocabulary, count, interpret=False)


def plan(**fields):
    defaults = {
        "route": "new",
        "goal": "list",
        "scope": "none",
        "positions": [],
        "article": "",
        "bound": "none",
        "treatment": "literal",
        "ask_if_empty": [],
    }
    return Plan(**{**defaults, **fields})


def votes(location, goal="list", before="other", stock="other", left="none", right="none"):
    return Reading(*(Vote(k, 9.0) for k in (location, goal, before, stock, left, right)))


def propose(req, evidence, context=None, *, new_search=False):
    context = context or Context(mode="list", size=3)
    scores = {
        "route": {"current": 3, "new": 5 if new_search else 1, "next": 2, "edit": 0},
        "goal": {
            "list": 1,
            "compare": 4,
            "price": -1,
            "rating": 0,
            "unsure": 0,
            "details": 0,
        },
        "treatment": {"literal": 3, "recall": 1, "carry_budget": 0},
        "comparison": {"yes": 0, "no": 1},
        "target": {"first": 0, "last": 1, "middle": 2},
        "scope": {"mentioned": 0, "page": 1},
    }
    grounding.combine(scores, evidence, context, req, get_lexical_index().vocabulary, margin=3)
    return scores


def best(scores, name):
    return max(scores[name], key=scores[name].get)


class TopicGroundingTests(unittest.TestCase):
    def test_use_evidence_applies_only_to_an_implicit_search(self):
        from backend.qwen_policy import decode
        from eval.policy_examples import catalog

        description = catalog()[0][3]
        en = next(en for key, en, *_ in catalog() if key == "bracelet")
        scores = {
            "route": {"new": 5.0},
            "goal": {"list": 1.0},
            "treatment": {"literal": 3.0},
            "recovery": {"none": 1.0},
            "bound": {"none": 1.0},
            "article": {"accessory_gift_set": 0.1, "bracelet": 0.4},
            "purpose": {"accessory_gift_set": 0.8, "bracelet": 0.1},
        }
        self.assertEqual(decode(scores, Conversation(), description).article, "accessory_gift_set")
        self.assertEqual(decode(scores, Conversation(), en).article, "bracelet")
        weak = {
            **scores,
            "article": {"accessory_gift_set": 0.1, "bracelet": 0.03},
            "purpose": {"accessory_gift_set": 0.18, "bracelet": 0.05},
        }
        self.assertFalse(decode(weak, Conversation(), description).article)
        del scores["purpose"]
        self.assertEqual(decode(scores, Conversation(), description).article, "bracelet")

    def test_use_features_share_only_the_three_mean_pools(self):
        import numpy as np

        v = np.arange(24, dtype=np.float32).reshape(2, 12)
        result = grounding.mean_features(v)
        np.testing.assert_allclose(result, v[:, [2, 3, 6, 7, 10, 11]] * np.sqrt(2))
        self.assertEqual(result.dtype, np.float32)

    def test_priority_disagreement_requires_independent_support_for_a_question(self):
        uncertain = {"unsure": 0.69, "price": 0.24, "rating": 0.1}
        contextual = {"price": 8, "unsure": 6, "rating": 2}
        self.assertTrue(grounding.uncertain_priority(uncertain, contextual))
        self.assertTrue(grounding.uncertain_priority(uncertain, {"rating": 12, "unsure": 7}))
        for short, full in (
            (dict(uncertain, unsure=0.42), contextual),
            (dict(uncertain, price=0.68), contextual),
            (dict(uncertain, rating=0.85), contextual),
            (uncertain, dict(contextual, rating=7)),
            (uncertain, {"list": 1}),
            (uncertain, {"price": 50, "unsure": -3}),
            (uncertain, dict(contextual, compare=10)),
        ):
            with self.subTest(short=short, full=full):
                self.assertFalse(grounding.uncertain_priority(short, full))

    def test_model_selects_an_owner_in_either_order(self):
        req = request("Use the allowance from gloves for scarves.")
        context = Context(
            mode="list",
            size=3,
            filters=Constraints(subcategories=frozenset({"gloves"})),
        )
        first = propose(req, votes("first_price"), context)
        last = propose(req, votes("last_price"), context)
        self.assertEqual(best(first, "target"), "last")
        self.assertEqual(best(last, "target"), "first")
        self.assertEqual(best(first, "treatment"), "carry_budget")
        self.assertEqual(best(last, "treatment"), "carry_budget")
        self.assertEqual(best(first, "goal"), "list")
        self.assertNotIn("source", first)

    def test_price_roles_compete_even_when_an_unrelated_label_is_close(self):
        logits = {k: dict.fromkeys(values, 0.0) for k, values in grounding.HEADS.items()}
        logits["location"].update(first_price=15, restore=11, last_price=2)
        reading = grounding.decode_votes(logits)
        self.assertEqual(reading.location, Vote("first_price", 4))
        self.assertEqual(reading.direction, Vote("first_price", 13))
        req = request("Put my current hat budget toward belts.")
        proposal = votes("first_price")._replace(
            location=Vote("first_price", 0.2), direction=Vote("first_price", 20)
        )
        self.assertEqual(best(propose(req, proposal), "treatment"), "literal")
        # A close vote can add evidence without reversing a much
        # stronger destination prediction from the contextual head.
        scores = {
            "target": {"first": 20.0, "last": 0.0},
            "route": {"current": 1, "new": 2},
            "treatment": {"literal": 2},
        }
        near = votes("first_price")._replace(
            location=Vote("first_price", 4), direction=Vote("first_price", 5)
        )
        grounding.search_roles(scores, near, ["caps", "belts"], req, False, 3)
        self.assertGreater(scores["target"]["last"], 0)
        self.assertEqual(best(scores, "target"), "first")

    def test_references_to_the_active_and_saved_limit_compete_on_one_slot(self):
        req = request("Look for gloves with the budget on this page.")
        for current, saved, expected in (
            (12, True, "current"),
            (12, False, "current"),
            (1, True, "saved"),
            (1, False, "saved"),
        ):
            scores = {
                "route": {"new": 2},
                "source": {"current": current, "saved": 0},
                "treatment": {"recall": 0, "carry_budget": 8},
            }
            grounding.search_roles(scores, votes("own_price"), ["gloves"], req, saved, 3)
            self.assertEqual(best(scores, "source"), expected)

    def test_saved_slot_cannot_be_silently_substituted(self):
        req = request("Use the earlier price limit of the gloves, please.")
        active = Constraints(subcategories=frozenset({"scarves"}), max_price=160)
        state = Conversation(search=Search(filters=active))
        scores = propose(req, votes("own_price"), Context.observe(state))
        self.assertEqual(best(scores, "source"), "saved")
        decision = plan(treatment="carry_budget", source="saved")
        vocabulary = get_lexical_index().vocabulary
        self.assertTrue(bind_filters(decision, req, state, vocabulary).missing_topic)
        old = Constraints(subcategories=frozenset({"gloves"}), max_price=51, max_inclusive=False)
        state = replace(state, topics=(Topic(filters=old),))
        supplied = bind_filters(decision, req, state, vocabulary)
        self.assertEqual(supplied.source_filters, old)
        self.assertEqual(state.filters, active)
        self.assertFalse(supplied.source_filters.max_inclusive)

    def test_return_to_own_price_restores_criteria_but_no_unspecified_filter_or_card(self):
        from unittest.mock import Mock, patch

        from backend import agent, dialogue
        from backend.policy import Policy
        from eval.eval_agent import agent_client

        decisions = Mock()
        with (
            agent_client("lexical", personalize=False, planner=Policy("test", decisions)) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
        ):

            def send(session, text, proposal):
                decisions.return_value = proposal
                reply = client.post("/chat", headers={"X-Session-Id": session}, json={"message": text})
                reply.raise_for_status()
                return reply.json()["agent"]

            for key, source, expected in (
                ("own", "saved", ("rating", "price")),
                ("current", "", (None, None)),
            ):
                send(key, "Black belts in stock below $121", plan(goal="rating", scope="page"))
                send(key, "Choose by price", plan(route="current", goal="price", scope="page"))
                send(key, "Watches below $147", plan(goal="rating", scope="page"))
                for i in range(12):
                    send(
                        key, f"Open #{i % 3 + 1}", plan(route="current", goal="details", scope="mentioned")
                    )
                answer = send(
                    key, "Look up belts with that budget", plan(treatment="carry_budget", source=source)
                )
                self.assertEqual(
                    answer["filters"],
                    {
                        "subcategories": ["belts"],
                        "max_price": 121 if source else 147,
                        "max_inclusive": False,
                    },
                )
                state = dialogue._unpack(dialogue._pack(dialogue.recall(key)))
                self.assertEqual((state.first_priority, state.last_priority), expected)
                self.assertIsNone(state.winner)
                self.assertIsNone(state.focus)
                self.assertFalse(state.compared)
                self.assertLessEqual(len(state.history), 2)

    def test_criterion_memory_and_filters_have_different_lifetimes(self):
        old = Topic(
            filters=Constraints(subcategories=frozenset({"belts"}), in_stock=True, max_price=42),
            first_priority="price",
            last_priority="rating",
        )
        current = Constraints(subcategories=frozenset({"gloves"}))
        state = Conversation(search=Search(filters=current), topics=(old,))
        ctx = Context(mode="list", size=3, filters=current, topics=(("belts", "price", "rating"),))
        req = request("Find belts below $73 this time.")
        s = propose(req, votes("search"), ctx, new_search=True)
        self.assertEqual(best(s, "treatment"), "criteria_only")
        self.assertEqual(best(propose(req, votes("reset"), ctx, new_search=True), "treatment"), "literal")
        decision = plan(treatment="criteria_only")
        actual = bind_filters(decision, req, state, get_lexical_index().vocabulary)
        self.assertFalse(actual.missing_topic)
        self.assertFalse(actual.changes.in_stock)
        self.assertEqual(actual.changes.max_price, 73)
        updated = state.new_page(Search(filters=actual.changes), fresh=True, restore=decision.reopens_topic)
        self.assertEqual((updated.first_priority, updated.last_priority), ("price", "rating"))
        self.assertIsNone(
            state.new_page(
                Search(filters=actual.changes), fresh=True, restore=plan().reopens_topic
            ).first_priority
        )
        for message in ("Forget all of it. Belts for under $73.", "Wallets under $73", "Belts"):
            self.assertTrue(
                bind_filters(
                    decision, request(message), state, get_lexical_index().vocabulary
                ).missing_topic,
                message,
            )

    def test_numeric_or_ambiguous_owners_are_not_invented(self):
        for text in (
            "Apply the gloves budget to scarves under $120.",
            "Please find gloves and scarves.",
            "Use the watch allowance for both gloves and scarves.",
        ):
            with self.subTest(text=text):
                scores = propose(request(text), votes("first_price"))
                self.assertEqual(best(scores, "treatment"), "literal")
        evidence = votes("last_price")._replace(location=Vote("last_price", 0.1))
        scores = propose(request("Apply the new glove budget to scarves."), evidence)
        self.assertEqual(best(scores, "treatment"), "literal")

    def test_early_and_latest_preference_belong_to_the_selected_topic(self):
        context = Context(
            mode="list",
            size=3,
            criterion="price",
            original="rating",
            topics=(("gloves", "price", "rating"), ("boots", "rating", "rating")),
        )
        req = request("Bring back gloves and choose between #1 and #3.")
        for goal, expected in (("initial", "price"), ("prior", "rating")):
            scores = propose(
                req,
                votes("restore", goal, "compare", left="first", right="third"),
                context,
            )
            self.assertEqual(best(scores, "goal"), expected)
            self.assertEqual(best(scores, "treatment"), "recall")
            self.assertEqual(best(scores, "comparison"), "yes")
        missing = propose(
            req,
            votes("restore", "prior", left="first", right="third"),
            replace(context, topics=()),
        )
        self.assertEqual(best(missing, "goal"), "unsure")

    def test_active_topic_is_not_in_its_own_saved_list(self):
        context = Context(
            mode="list",
            size=3,
            filters=Constraints(subcategories=frozenset({"gloves"})),
            criterion="rating",
            original="price",
            topics=(("belts", "rating", "rating"),),
        )
        scores = propose(
            request("For gloves use my earliest priority to select #2 or #1"),
            votes("restore", "initial", "direct", left="second", right="first"),
            context,
        )
        self.assertEqual(best(scores, "goal"), "price")
        self.assertEqual(best(scores, "treatment"), "literal")

    def test_money_expressions_do_not_add_a_hat_or_a_top(self):
        self.assertEqual(
            request("Use the revised cap on gloves to shop for scarves.").changes.subcategories,
            {"scarves", "gloves"},
        )
        self.assertFalse(request("Bring the top end down to less than $61.").changes.subcategories)
        self.assertIn("caps", request("Find a new cap under $23.").changes.subcategories)
        self.assertIn("tops", request("Find a top for $25 or less.").changes.subcategories)

    def test_named_requery_is_not_an_implicit_session_reset(self):
        from backend.agent import before_planning

        earlier = Topic(
            filters=Constraints(subcategories=frozenset({"belts"}), max_price=55),
            first_priority="price",
            last_priority="rating",
        )
        state = Conversation(
            turn=46,
            search=Search(filters=Constraints(subcategories=frozenset({"socks"}))),
            topics=(earlier,),
        )
        for text in (
            "按照我上次说的要求，重新找一下腰带。",
            "我想用上次的设置重新搜索腰带。",
            "重新搜索腰带",
            "New search for belts",
        ):
            req = request(text)
            self.assertIs(before_planning(state, req, model_led=True), state, text)
            self.assertEqual(
                bind_filters(
                    plan(treatment="recall"), req, state, get_lexical_index().vocabulary
                ).source_filters,
                earlier.filters,
            )
        for text in (
            "new search",
            "重新搜索",
            "forget that, show belts",
            "忘掉之前的，再重新找腰带",
            "算了，帮我找腰带",
        ):
            after = before_planning(state, request(text), model_led=True)
            self.assertFalse(after.topics, text)
            self.assertIsNone(after.search, text)
            self.assertEqual(after.turn, 46)
        literal = Request.parse("重新搜索腰带", get_lexical_index().vocabulary, 3, interpret=True)
        self.assertIsNone(before_planning(state, literal, model_led=False).search)

    def test_normalization_cannot_turn_an_unnamed_reference_into_reset_permission(self):
        from backend.agent import before_planning
        from backend.planning import protected_action

        old = Topic(filters=Constraints(subcategories=frozenset({"belts"}), max_price=65))
        state = Conversation(
            turn=33, search=Search(filters=Constraints(subcategories=frozenset({"socks"}))), topics=(old,)
        )
        for text in (
            "重新找一下之前那个品类",
            "请按原来的要求重新搜索",
            "重新找一下倒数第三个搜索",
            "先别清空，重新找上次的腰带",
        ):
            req = request(text)
            self.assertFalse(req.text.startswith("new search"), text)
            self.assertIs(before_planning(state, req, model_led=True), state)
            self.assertIsNone(protected_action(req, state), text)
        for text in ("重新找一下", "请重新搜索。", "new search"):
            self.assertEqual(protected_action(request(text), state).name, "start_over", text)

    def test_lost_search_cannot_be_replaced_with_an_unrestricted_list(self):
        from backend.plan_execution import search_action

        vocabulary = get_lexical_index().vocabulary
        for text in ("再翻一页", "Open #2", "Show the next page", "Another three results"):
            req = request(text, 0)
            state = Conversation(turn=12, pending="topic")
            action = search_action(plan(), req, state, vocabulary)
            self.assertEqual(action.name, "ask_clarification", text)
            self.assertEqual(action.args, {"field": "topic"}, text)
        valid = search_action(plan(), request("Show hats under $76"), state, vocabulary)
        self.assertEqual(valid.name, "search_products")

    def test_non_product_use_of_cap_limited_to_price_phrases(self):
        for text in ("A new cap for $14", "Show a cap for a teenager", "A cap for under $20"):
            self.assertIn("caps", request(text).changes.subcategories, text)
        req = request("Search belts again with a cap of below $118.")
        self.assertEqual(req.changes.subcategories, {"belts"})
        self.assertEqual(req.changes.max_price, 118)
        self.assertFalse(req.changes.max_inclusive)

    def test_recognize_gift_purchase_before_collecting_any_preference(self):
        from backend.memory import in_gift_request

        for text in ("生日礼物想买枚戒指", "打算挑一个礼物", "选领带作为礼物"):
            self.assertTrue(in_gift_request(text), text)
        for text in ("不要买礼物", "我不想挑一个礼物", "我想买礼物盒", "找一张礼物卡"):
            self.assertFalse(in_gift_request(text), text)

    def test_availability_and_release_have_opposite_meanings(self):
        self.assertTrue(request("Find belts and limit the results to available stock.").changes.in_stock)
        for text in (
            "Don't restrict them to available stock.",
            "Do not limit them to available stock.",
            "Even if they're not in stock.",
        ):
            req = request(text)
            self.assertFalse(req.changes.in_stock, text)
            self.assertIn("stock", grounding.availability(req, "release").clear, text)
            self.assertIs(grounding.availability(req, "require"), req, text)

    def test_optional_stock_does_not_add_a_constraint_or_clear_one_without_a_proposal(self):
        for text in (
            "These needn’t be in stock.",
            "It does not have to be available.",
            "They do not need to be in-stock.",
            "Don't require in-stock items.",
            "Search for hats without checking availability.",
            "库存条件可以不用了。",
            "不用查现货了。",
            "不用另外加上库存要求。",
            "不需要都有现货。",
        ):
            req = request(text)
            self.assertFalse(req.changes.in_stock, text)
            self.assertNotIn("stock", req.clear, text)
            self.assertIs(grounding.availability(req, "require"), req, text)
            self.assertIn("stock", grounding.availability(req, "release").clear, text)
        for text in (
            "I never said they don't have to be in stock.",
            "I didn't mean that they needn't be available.",
            "They need not be in stock?",
            "不需要都有现货吗？",
            "没说库存条件可以不用了。",
            "Do not require a red belt, but keep it in stock.",
        ):
            req = request(text)
            self.assertIs(grounding.availability(req, "release"), req, text)

    def test_filter_scope_requires_an_explicit_product_in_the_model_selected_sentence(self):
        vocabulary = get_lexical_index().vocabulary
        for text in (
            "I'm finishing a green mural. Show belts in stock under $84.",
            "My sister collects gloves. List in-stock belts for less than $84.",
            "家里的灯都是绿色的。想看低于84美元的现货腰带。",
        ):
            with self.subTest(text=text):
                req = request(text)
                resolved = bind_filters(plan(treatment="target_clause"), req, Conversation(), vocabulary)
                self.assertFalse(resolved.missing_topic)
                self.assertEqual(
                    resolved.changes,
                    Constraints(
                        subcategories=frozenset({"belts"}), in_stock=True, max_price=84, max_inclusive=False
                    ),
                )
                self.assertEqual(resolved.raw, text)
        for text in (
            "I prefer yellow. List belts below $84.",
            "I only wear red. Which belts cost under $90?",
            "I have a $50 ceiling. List belts under $90.",
            "I'd like green belts under $84.",
            "No green, thanks. Show belts under $84.",
            "我想要蓝色的。找一下腰带，不超过80美元。",
            "I have some green yarn. List gloves with the same budget.",
        ):
            req = request(text)
            self.assertIsNone(grounding.target_clause(req, vocabulary), text)
            self.assertTrue(
                bind_filters(plan(treatment="target_clause"), req, Conversation(), vocabulary).missing_topic
            )
        with self.assertRaises(ValueError):
            plan(treatment="target_clause", route="edit")

    def test_explicit_revision_requires_a_saved_match(self):
        req = request("Bring back the earlier hats with a maximum of $86.")
        context = Context(
            mode="pair",
            size=3,
            filters=Constraints(subcategories=frozenset({"socks"})),
            topics=(("caps", "price", "rating"),),
        )
        self.assertEqual(best(propose(req, votes("restore"), context), "treatment"), "recall")
        self.assertEqual(
            best(propose(req, votes("restore"), replace(context, topics=())), "treatment"), "literal"
        )
        self.assertEqual(best(propose(req, votes("reset"), context), "treatment"), "literal")

    def test_a_stock_release_is_not_an_instruction_to_transfer_stock(self):
        task = request("Gloves on the earlier belt budget. Drop the stock filter.")
        scores = propose(task, votes("last_price", stock="keep"))
        self.assertEqual(best(scores, "treatment"), "carry_budget")
        self.assertNotIn("availability", scores)

    def test_stock_change_needs_independent_authorization(self):
        for text in (
            "Don't drop the stock condition.",
            "Can we remove the stock filter?",
            "When is it available?",
            "先别把库存要求去掉。",
            "库存不变。",
            "My limit is $50.",
            "Show options no more than $70 and in stock.",
            "No red, in stock only.",
            "I never said to ignore stock.",
            "Please do not include out of stock.",
            "I want all of these in stock.",
            "Drop stock?",
            "别把库存限制给我撤掉。",
            "不用取消现货要求。",
            "现在能取消库存吗？",
        ):
            req = request(text)
            self.assertIs(grounding.availability(req, "release"), req, text)
        for text in (
            "Do not exclude the sold out ones.",
            "Can I change the stock requirement?",
            "库存能放开吗？",
        ):
            req = request(text)
            self.assertIs(grounding.availability(req, "require"), req, text)
        req = request("只借用帽子的预算，现货限制先撤了。")
        adjusted = grounding.availability(req, "release")
        self.assertIn("stock", adjusted.clear)
        self.assertEqual(adjusted.changes, replace(req.changes, in_stock=False))
        self.assertEqual(adjusted.carry, req.carry)
        self.assertIs(grounding.availability(adjusted, "require"), adjusted)

    def test_question_cannot_authorize_stock_relaxation(self):
        from backend.planning import protected_action

        state = Conversation(search=Search())
        for text in (
            "Could we shop for hats? Ignore stock.",
            "Can I pull up gloves? Just the limit, any availability.",
            "Could we browse gloves with my usual maximum, any stock status?",
        ):
            self.assertIsNone(protected_action(request(text), state), text)
        for text in (
            "Can I remove the stock filter?",
            "Can we shop for in-stock gloves? Ignore stock.",
            "Could we browse in-stock gloves, any stock status?",
            "Could we drop my filter, any availability?",
        ):
            self.assertIsNotNone(protected_action(request(text), state), text)


class AuditTests(unittest.TestCase):
    def test_failed_plan_must_preserve_the_entire_session(self):
        from scripts.record_itinerary_memory import committed

        previous = Conversation(turn=7)
        failed = {"response": {"agent": {"fallback": "policy"}}}
        ok = {"response": {"agent": {"fallback": None}}}
        committed(previous, previous, failed)
        committed(previous, replace(previous, turn=8), ok)
        for altered in (replace(previous, turn=8), replace(previous, pending="budget")):
            with self.assertRaises(ValueError):
                committed(previous, altered, failed)
        with self.assertRaises(ValueError):
            committed(previous, previous, ok)

    def test_clarification_alone_needs_no_runner_up(self):
        from backend.review import apply_program

        scores = {"goal": {"list": 1}}
        apply_program(scores, object(), request("Reopen my third search."), same_page=False, margin=3)
        self.assertEqual(scores, {"goal": {"list": 1}})


class CardGroundingTests(unittest.TestCase):
    def test_coordinate_validation(self):
        accept = grounding.accept
        self.assertEqual(
            accept(("last", "penultimate"), "Last bag with the bag before it", [3], 3),
            [3, 2],
        )
        self.assertEqual(
            accept(("last", "penultimate"), "Last bag with the bag before it", [2], 2),
            [2, 1],
        )
        self.assertFalse(accept(("last", "penultimate"), "Last bag with the bag before it", [1], 1))
        self.assertFalse(accept((2, 3), "Compare #1 and #3", [1, 3], 3))
        self.assertFalse(accept((2, 3), "Compare #3 and #2", [3, 2], 3))
        self.assertFalse(accept((1, 2), "Compare the third and the previous entry", [3], 3))
        self.assertFalse(accept((1, 2), "Compare the cards", [], 3))
        self.assertFalse(accept((1, 2), "Use that pair we put side by side.", [], 3))
        self.assertFalse(accept((3, 1), "Give me a head-to-head comparison.", [], 3))
        self.assertEqual(accept((3, 1), "The third and top one side by side.", [3], 3), [3, 1])
        self.assertFalse(accept((1, 2), "Compare the first", [1], 3))
        self.assertFalse(accept((2, 1), "Compare the second one", [2], 3))
        self.assertFalse(accept((1, 3), "First one on the next page", [1], 3))
        self.assertFalse(accept(("middle",), "The center", [], 2))
        self.assertFalse(accept(("last", 2), "Last and second", [], 2))
        self.assertEqual(request("Compare set three with set one.").refs, [3, 1])

    def test_card_and_session_coordinates_do_not_alias(self):
        from backend.shopping_language import positions

        self.assertEqual(request("Open the item that's between the other two.").refs, [2])
        self.assertEqual(request("Compare the last and penultimate items.").refs, [3, 2])
        self.assertEqual(positions("open the penultimate result", 2), [1])
        self.assertEqual(positions("open the penultimate result", 1), [0])
        self.assertFalse(positions("restore my penultimate search", 3))
        for n in (1, 2, 3):
            self.assertEqual(request("恢复倒数第二个关掉的查询，看看第一款商品", n).refs, [1])
            self.assertEqual(request("倒数第一份之前关闭的搜索里，选择第1件", n).refs, [1])
        self.assertEqual(request("倒数第一款和倒数第二款哪个更便宜？").refs, [3, 2])
        self.assertEqual(request("请看倒数第二件", 2).refs, [1])
        self.assertFalse(grounding.accept((2,), "往后看第二页", [], 3))
        self.assertFalse(grounding.accept((2,), "Please move to the second page", [], 3))
        self.assertFalse(grounding.accept((1, 2), "Between those two", [], 3))
        self.assertEqual(positions("the former is nice. open #1.", 3, (1, 3)), [1])
        self.assertEqual(positions("the latter. compare #3.", 3, (1, 3)), [3, 3])
        self.assertEqual(positions("compare #2 and #2", 3), [2, 2])
        self.assertFalse(grounding.accept((1, 2), "What about those two?", [], 3))

    def test_late_binding_survives_round_trip(self):
        choice = plan(
            goal="price",
            scope="mentioned",
            anchors=("last", "penultimate"),
            review="compare",
        )
        req = request(
            "Take the last briefcase and the briefcase before it. Compare and pick the cheaper.",
            0,
        )
        task = defer_inspection(choice, req)
        self.assertIsNotNone(task)
        state = Conversation(turn=44, pending="budget", search=Search(), continuation=task)
        saved = _unpack(_pack(state)).continuation
        self.assertEqual(saved, task)
        self.assertEqual(resume_inspection(saved, 3).positions, [3, 2])
        self.assertEqual(resume_inspection(saved, 2).positions, [2, 1])
        self.assertIsNone(resume_inspection(saved, 1))

    def test_short_page_cannot_turn_a_third_product_into_the_last(self):
        choice = plan(goal="details", scope="mentioned", anchors=("last",))
        self.assertIsNone(defer_inspection(choice, request("See item #3", 0)))
        pair = plan(goal="compare", scope="mentioned", anchors=("last", "penultimate"))
        self.assertIsNone(defer_inspection(pair, request("Compare #3 with #2.", 0)))
        self.assertEqual(
            defer_inspection(pair, request("Compare the last and the penultimate.", 0)).positions,
            ("last", "penultimate"),
        )

    def test_invalid_plan_cannot_bypass_scope_or_execute_an_unrelated_edit(self):
        for fields in (
            {"anchors": (1,)},
            {"goal": "compare", "scope": "mentioned", "anchors": (True, 2)},
            {"goal": "compare", "scope": "mentioned", "anchors": (1.0, 2)},
            {"goal": "details", "scope": "page", "anchors": (3,)},
            {"goal": "compare", "scope": "mentioned", "anchors": (3, 3)},
            {"goal": "price", "scope": "mentioned", "anchors": (1,)},
            {"goal": "bundle", "availability": "release"},
            {"route": "next", "availability": "require"},
        ):
            with self.assertRaises(ValueError):
                plan(**fields)
        proposal = plan(goal="compare", scope="mentioned", anchors=(1, 2))
        state = Conversation(visible=tuple({"id": str(i)} for i in range(3)))
        self.assertFalse(resolve_scope(proposal, request("Compare #3 with #1"), state))

    def test_an_explicit_filter_edit_cannot_become_a_page_turn(self):
        scores = propose(
            request("More gloves below $87."),
            votes("next"),
            Context(
                mode="list",
                size=3,
                filters=Constraints(subcategories=frozenset({"gloves"})),
            ),
        )
        self.assertNotEqual(best(scores, "route"), "next")

    def test_rejecting_an_item_is_separate_from_a_third_party_opinion(self):
        from backend.feedback import protected_feedback

        state = Conversation(search=Search(), visible=tuple({"id": str(i)} for i in range(3)))
        self.assertIsNone(protected_feedback(request("同事们都不喜欢，再翻一页看第一件的说明。"), state))
        self.assertEqual(
            protected_feedback(request("这些我都不喜欢。"), state).name,
            "reject_results",
        )
