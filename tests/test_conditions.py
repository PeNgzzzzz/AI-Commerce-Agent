"""Independent references to money, inventory and position during a topic change."""

import os
import unittest
from dataclasses import replace
from unittest.mock import Mock, patch

from backend import agent, conditions, dialogue, grounding, temporal
from backend.constraints import Constraints
from backend.context_policy import REFERENCE_MARGIN, Context
from backend.dialogue import Conversation, Search, Topic
from backend.grounding import Vote
from backend.plan_execution import bind_filters, needs_budget
from backend.planning import Action
from backend.policy import Policy
from backend.prices import translated_bound_conflicts
from backend.qwen_policy import transfer_source
from backend.retrieval import get_lexical_index
from backend.shopping_language import filter_reply
from eval.eval_agent import agent_client
from tests.test_grounding import best, plan, request, votes


class LiteralTests(unittest.TestCase):
    def test_earlier_clause_does_not_reverse_an_independent_price(self):
        for text, amount, strict in (
            ("套头衫不需要那么贵，能不能只看小于89.55美元的？", 89.55, True),
            ("不必这么贵了，单价比115美金低的手表。", 115, True),
            ("帮我按单价比42美元低的找。", 42, True),
            ("给我看看价格在73美金以下的鞋，73.00不含。", 73, True),
            ("帽子，预算不如调整成低于89美元吧。", 89, True),
            ("再找些帽子，不过预算最高只接受60美元。", 60, False),
            ("最高开销改为86美金。", 86, False),
            ("给皮带准备103美元，看看这个价位以内的。", 103, False),
            ("这次就只看到57美元。", 57, False),
            ("这批手表，预算只留到92美金。", 92, False),
            ("Keep this list but stop at $93.", 93, False),
            ("We would prefer to stop at $91.50.", 91.5, False),
        ):
            with self.subTest(text=text):
                req = request(text)
                self.assertFalse(req.invalid_budget, text)
                self.assertIsNone(req.changes.min_price, text)
                self.assertEqual(req.changes.max_price, amount)
                self.assertEqual(req.changes.max_inclusive, not strict)
                self.assertEqual(req.refs, [])
        self.assertTrue(translated_bound_conflicts("单价低于91美元", "jackets at least 91"))
        self.assertTrue(translated_bound_conflicts("必须低于91美金", "jackets at most 91"))
        self.assertFalse(translated_bound_conflicts("单价不高于91美元", "at most 91"))
        for text in ("鞋子要比36美元高的。", "超过36美金才算。"):
            r = request(text)
            self.assertFalse(r.invalid_budget)
            self.assertIsNone(r.changes.max_price)
            self.assertEqual((r.changes.min_price, r.changes.min_inclusive), (36, False))

    def test_reject_an_unspecified_or_ambiguous_change(self):
        for text in (
            "给我看比110美元低10美元的。",
            "帽子88美元以内，89不包括。",
            "预算不许调整到42美元。",
            "价格不是比91美元低才好。",
            "运费最高开销调到116美元。",
            "比17.556美元低的。",
            "I would not stop at $30.",
            "I might spend around $50.",
            "Increase the budget by $7.",
        ):
            self.assertTrue(request(text).invalid_budget, text)
        self.assertEqual(request("不要低于85美元").changes.min_price, 85)
        self.assertEqual(request("我不想要90美元以下的手表").changes.min_price, 90)
        self.assertEqual(request("围巾85美元以内，85号不算。").changes.max_price, 85)

    def test_boundaries_are_product_coordinates_only_inside_the_selected_group(self):
        for text, expected in (
            ("第一眼相中第二件，帮忙比对它和第三件。", [2, 3]),
            ("最后两件，从下往上列。", [3, 2]),
            ("帮我比较最靠后的和最靠前的。", [3, 1]),
            ("Compare the last two, starting at the bottom.", [3, 2]),
            ("Compare the two belts just after the one in first place.", [2, 3]),
            ("Tell me about the two after the first sandal.", [2, 3]),
            ("Compare the last choice on this page with the pair leading this page.", [3, 1]),
            ("Open the second item. I want to see its details first.", [2]),
        ):
            self.assertEqual(request(text).refs, expected, text)
        self.assertEqual(request("Do you remember my last choice?").refs, [])
        self.assertEqual(request("Compare the two items after the first belt.", 2).refs, [0])
        self.assertEqual(request("Compare the last two starting at the bottom.", 2).refs, [2, 1])

    def test_vertical_card_positions_and_relative_search_ranks(self):
        for text, expected in (
            ("中间一副跟它下面的那一副，哪个更划算？", [2, 3]),
            ("最上面一顶和它上面那顶，帮我比比。", [1, 0]),
            ("第三项和第二项在印象里是不是得分不同？", [3, 2]),
            ("中间那套和它上面那一套的差别大吗？", [2, 1]),
            ("Compare the highest and lowest results on the screen, top result first.", [1, 3]),
            ("Highest and lowest cards on the page, bottom card first please.", [3, 1]),
            ("Which is the item that appears after all others?", [3]),
            ("Tell me about the card which comes before every other card.", [1]),
            ("Use my first-ever priority for the second and third here.", [2, 3]),
            ("Compare the highest and lowest prices on this page.", []),
            ("Are these the highest and lowest results on the page?", []),
            ("Compare prices before and after discounts.", []),
        ):
            self.assertEqual(request(text).refs, expected, text)

    def test_carrying_and_clearing_a_stock_filter_have_opposite_permissions(self):
        for text in (
            "Keep the price but don't transfer the availability rule.",
            "预算可以照搬，库存要求别跟着。",
            "Use this price and omit that stock filter.",
            "按这个价选另外一类，库存条件不带过去。",
        ):
            self.assertFalse(grounding.may_copy_stock(request(text)), text)
        for text in (
            "Take the price from the belt search for hats. Don't remove the stock filter.",
            "换回前面那批袜子，别取消现货要求。",
            "Retain the availability condition.",
        ):
            self.assertTrue(grounding.may_copy_stock(request(text)), text)

    def test_an_independent_veto_never_allows_a_reset_or_lifts_a_saved_filter(self):
        from backend.planning import protected_action

        for text in (
            "Go back to the scarf list. Don't remove the stock filter.",
            "换到刚才的围巾，不要取消库存要求。",
        ):
            req = request(text)
            self.assertIn("stock", req.carry)
            self.assertNotIn("stock", req.clear)
            self.assertIsNone(protected_action(req, Conversation()))
            self.assertIs(grounding.availability(req, "release"), req)
            self.assertTrue(
                bind_filters(plan(), req, Conversation(), get_lexical_index().vocabulary).missing_topic
            )
        for text in (
            "Don't remove the stock filter.",
            "请不要取消库存要求。",
            "Get gloves. Include sold out. Don't remove the stock filter.",
            "Can we see ties? Don't remove the stock filter.",
            "不要换到手套，不要取消库存要求。",
        ):
            self.assertEqual(protected_action(request(text), Conversation()).name, "decline", text)

    def test_a_shopping_question_may_include_an_unambiguous_availability_instruction(self):
        for text in (
            "能不能帮我看看上次那种手表？库存不限。",
            "请查查背包可以吗？只留预算，库存不限。",
            "Could we see belts, regardless of what's in stock?",
        ):
            req = request(text)
            self.assertIn("stock", req.clear, text)
            self.assertIsNone(filter_reply(text, req.clear), text)
        for text in (
            "请问能取消库存限制吗？库存不限。",
            "是否需要有现货才能查？库存不限。",
            "不能帮我查那些吗？库存不限。",
            "能不能搜别的，但不要改条件？库存不限。",
            "Can we see in-stock shoes, regardless of what's in stock?",
            "Are you sure we should ignore availability?",
        ):
            self.assertIn(filter_reply(text, {"stock"}), {"decline", "uncertain"}, text)

    def test_proposed_stock_release_has_local_non_conflicting_evidence(self):
        for text in (
            "Please find belts, leaving out the previous availability requirement.",
            "保留价钱，不用把之前的库存筛选也搬过来。",
            "不必沿用那条现货条件。",
        ):
            req = request(text)
            self.assertIs(grounding.availability(req, "require"), req)
            updated = grounding.availability(req, "release")
            self.assertIn("stock", updated.clear)
            self.assertFalse(updated.changes.in_stock)
        for text in (
            "Please don't leave out the stock filter.",
            "Could we omit the stock requirement?",
            "别去掉库存条件。",
            "不能不用带那条现货要求。",
            "必须有货，不用带库存要求。",
        ):
            r = request(text)
            self.assertIs(grounding.availability(r, "release"), r, text)


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.context = Context(
            mode="list",
            size=3,
            filters=Constraints(subcategories=frozenset({"belts"}), max_price=118),
            topics=(("gloves", "rating", "rating"), ("wallets", "price", "rating")),
            original="rating",
            criterion="price",
        )
        self.vocabulary = get_lexical_index().vocabulary

    def update(
        self,
        text,
        *,
        category="current",
        page="visible",
        choice="first",
        goal="unsure",
        reading=None,
        context=None,
        score=17,
        rank=None,
    ):
        scores = {
            "route": {"current": 1, "next": 1, "new": 1, category: 6},
            "treatment": {"literal": 1, "recall": 1, ("recall" if category == "new" else "literal"): 5},
            "goal": {"price": 0, "rating": 0, "unsure": 0, goal: 5},
            "target": {"first": 2, "last": 1},
        }
        if rank:
            scores["history"] = {rank: 10, "unknown": 0}
        temporal.apply(
            scores,
            (Vote(page, score), Vote(choice, score)),
            context or self.context,
            request(text),
            self.vocabulary,
            reading,
            REFERENCE_MARGIN,
        )
        return scores

    def test_current_and_saved_criteria_may_be_opposites(self):
        for first, last, route, text in (
            ("rating", "price", "current", "Pick from option 2 and option 1 on this screen."),
            ("price", "rating", "new", "Return to wallets and decide between the first and the second."),
            (
                "price",
                "rating",
                "new",
                "Let's resume wallets before gloves and select one of items one and two.",
            ),
        ):
            for key, expected in (("first", first), ("latest", last)):
                with self.subTest(choice=key, route=route):
                    scores = self.update(
                        text, category=route, page="saved" if route == "new" else "visible", choice=key
                    )
                    self.assertEqual(best(scores, "goal"), expected)
        self.assertEqual(
            best(
                self.update(
                    "Use the same test on my second saved search.",
                    category="new",
                    page="saved",
                    rank="second",
                ),
                "goal",
            ),
            "price",
        )

    def test_missing_or_incompatible_criterion_must_not_use_another_list(self):
        for s in (
            self.update("Use that to decide which of those wallets.", category="current"),
            self.update("Restore ties and choose the same way.", category="new", page="saved"),
            self.update(
                "Use the fourth earlier search and pick.", category="new", page="saved", rank="fourth"
            ),
            self.update("Which one would you buy?", score=0.1),
            self.update("Use the earliest criterion.", context=replace(self.context, waiting=True)),
            self.update(
                "Use the earliest criterion.",
                context=replace(self.context, criterion="", original=""),
                goal="rating",
                reading=votes("visible", "initial"),
            ),
        ):
            self.assertEqual(best(s, "goal"), "unsure")

    def test_clear_current_criterion_beats_a_prediction_of_a_reference(self):
        s = self.update(
            "I used to like the high ratings. For these I want a low price.",
            goal="price",
            reading=votes("visible", "price"),
        )
        self.assertEqual(best(s, "goal"), "price")
        s = self.update(
            "Price decides between the two top items.",
            goal="price",
            choice="price",
            reading=votes("visible", "price"),
        )
        self.assertEqual(s["stated_preference"], "price")

    def test_only_a_matching_page_can_advance(self):
        for text in ("Go on one page and open number 2.", "On a further page of belts, open item two."):
            self.assertEqual(best(self.update(text, page="advance", goal="details"), "route"), "next")
        for text in (
            "Try gloves instead, open the third result.",
            "Below $69, get details of entry 1.",
            "In red, show me all the details of number one.",
            "Drop the budget before showing me the second option.",
        ):
            self.assertEqual(
                best(self.update(text, page="advance", goal="details"), "route"), "current", text
            )
        s = self.update("Tell me about item 2.", page="advance", goal="details", score=1)
        self.assertEqual(best(s, "route"), "current")

    def test_page_competition_cannot_erase_a_missing_filter_or_disagree_with_two_stronger_scores(self):
        query = "More information on the second option."
        decision = self.update(
            query,
            page="advance",
            score=10,
            goal="details",
            reading=votes("visible", "details", left="second"),
        )
        self.assertEqual(best(decision, "route"), "current")
        self.assertEqual(
            best(
                self.update("Next page with the same stock filter.", page="advance", goal="list"), "route"
            ),
            "current",
        )
        no_limit = replace(self.context, filters=replace(self.context.filters, max_price=None))
        self.assertEqual(
            best(
                self.update("Next page, same budget.", page="advance", goal="list", context=no_limit),
                "route",
            ),
            "current",
        )

    def test_one_vote_cannot_count_twice_against_a_page_with_a_strong_contextual_score(self):
        scores = {
            "route": {"current": 20, "next": 1, "new": 18},
            "treatment": {"literal": 5, "recall": 0},
            "goal": {"details": 5, "list": 1},
        }
        evidence = votes("next", "details", left="third")
        temporal.apply(
            scores,
            (Vote("advance", 14), Vote("other", 12)),
            replace(self.context, paged=True),
            request("Details on the third item of the new page."),
            self.vocabulary,
            evidence,
            REFERENCE_MARGIN,
        )
        self.assertEqual(best(scores, "route"), "current")

    def test_a_search_rank_is_not_a_card_number(self):
        scores = {
            "route": {"current": 1, "next": 0, "new": 8},
            "goal": {"list": 2, "details": 3},
            "scope": {"mentioned": 1, "page": 0},
            "history_ordinal": 2,
            "treatment": {"recall": 6, "literal": 1},
        }

        def route(utterance, anchor):
            from copy import deepcopy

            s = deepcopy(scores)
            grounding.combine(
                s,
                votes("visible", "details", left=anchor),
                self.context,
                request(utterance),
                self.vocabulary,
                margin=3,
            )
            return best(s, "route")

        self.assertEqual(route("Open the second card in this group.", "second"), "current")
        self.assertEqual(route("Open the second card in this group.", "first"), "new")
        self.assertEqual(route("Open my third search, then the second card.", "second"), "new")

    def test_strong_detail_route_can_change_only_with_matching_card_evidence(self):
        def route(anchor, gap):
            s = {
                "route": {"current": 1, "next": 9},
                "goal": {"list": 2, "details": 3},
                "treatment": {"recall": 6, "literal": 1},
            }
            decision = votes("visible", "details", left=anchor)._replace(location=Vote("visible", gap))
            grounding.page_route(
                s,
                decision,
                self.context,
                request("Open the first card."),
                grounding.selectors(decision, 3),
                3,
            )
            return best(s, "route")

        self.assertEqual(route("first", 17), "current")
        self.assertEqual(route("first", 9), "next")
        self.assertEqual(route("second", 19), "next")


class ConditionTests(unittest.TestCase):
    def setUp(self):
        self.active = Constraints(subcategories=frozenset({"belts"}), max_price=130, in_stock=True)
        self.other = Constraints(subcategories=frozenset({"wallets"}), max_price=62, max_inclusive=False)
        self.state = Conversation(
            turn=3, search=Search(filters=self.active), topics=(Topic(self.other, "price", "rating"),)
        )
        self.vocabulary = get_lexical_index().vocabulary

    def scores(self, text, basis, stock, initial="carry_stock", gap=10, *, reading=None, active_lead=0):
        scores = {
            "route": {"new": 10, "edit": 2, "current": -1},
            "goal": {"list": 9, "price": 2},
            "treatment": {"literal": 2, "carry_budget": 1, "carry_budget_stock": 3, initial: 8},
            "source": {"saved": 1, "current": 1 + active_lead},
            "target": {"first": 1, "last": 1},
        }
        context = replace(Context.observe(self.state), size=3)
        req = request(text)
        names = self.vocabulary.topic_order(req.text, req.changes.subcategories)
        conditions.reconcile(
            scores, (Vote(basis, gap), Vote(stock, 10)), req, context, names, REFERENCE_MARGIN, reading
        )
        return scores

    def test_description_and_amount_need_independent_evidence_to_switch(self):
        text = "I need something warm for each finger, at most $112."
        utterance = request(text)
        self.assertEqual(utterance.changes, Constraints(max_price=112))

        def classify(basis="fresh", location="separate", rate=0.4, gap=6, *, listing=True, conflict=None):
            scores = {
                "new_product": rate,
                "purpose": {"gloves": 0.64, "belts": 0.2},
                "described_article": {"gloves": 0.61, "belts": 0.25},
                "treatment": {"literal": 4},
                "goal": {"list": 8},
                "route": {"edit": 6, "new": 2},
                "single_list": listing,
            }
            if conflict is not None:
                scores["described_article"] = {"gloves": 0.38, "belts": 0.38 - conflict}
                scores["purpose"] = {"gloves": 0.32, "belts": 0.52}
            context = replace(Context.observe(self.state), size=3)
            conditions.reconcile(
                scores,
                (Vote(basis, gap), Vote("other", 9)),
                utterance,
                context,
                (),
                REFERENCE_MARGIN,
                votes(location),
            )
            return grounding.described_product(scores, utterance, self.state, "list")

        self.assertEqual(classify(), "gloves")
        self.assertFalse(classify(basis="edit"))
        self.assertFalse(classify(location="visible"))
        self.assertFalse(classify(rate=0.08))
        self.assertFalse(classify(gap=0.1))
        self.assertFalse(classify(listing=False))
        self.assertFalse(classify(conflict=0.08))
        self.assertFalse(classify(rate=0.8, conflict=0.04))
        self.assertEqual(classify(rate=0.8, conflict=0.08), "gloves")
        self.assertFalse(classify(rate=0.8, conflict=0.08, basis="edit"))
        self.assertEqual(classify(rate=0.8, location="search"), "gloves")

    def test_owner_votes_need_the_same_address(self):
        text = "Resume wallets with their own price cap. Only show in-stock options."
        for reference, expected in (
            ("restore", "saved"),
            ("own_price", "saved"),
            ("active_price", "unknown"),
            ("search", "unknown"),
        ):
            reading = votes(reference)._replace(location=Vote(reference, 1.25))
            s = self.scores(text, "saved", "require", "carry_budget", gap=2.0, reading=reading)
            self.assertEqual(transfer_source(s, "carry_budget", ""), expected, reference)
        for lead, expected in ((9, "saved"), (22, "")):
            s = self.scores(text, "saved", "require", "carry_budget", gap=8, active_lead=lead)
            self.assertEqual(transfer_source(s, "carry_budget", ""), expected)

    def test_resume_must_overcome_both_a_transfer_and_its_destination(self):
        req = request("Resume wallets after looking at belts.")
        names = self.vocabulary.topic_order(req.text, req.changes.subcategories)
        self.assertEqual(names, ("wallets", "belts"))
        for operation, destination, expected in (
            (21, 2, ("carry_budget", "last")),
            (3, 21, ("carry_budget", "last")),
            (3, 2, ("recall", "first")),
        ):
            scores = {
                "route": {"new": 5},
                "goal": {"list": 11},
                "target": {"first": 0, "last": destination},
                "treatment": {"recall": 0, "carry_budget": operation},
            }
            conditions.reconcile(
                scores,
                (Vote("resume_first", 8), Vote("other", 9)),
                req,
                Context.observe(self.state),
                names,
                REFERENCE_MARGIN,
            )
            self.assertEqual((best(scores, "treatment"), best(scores, "target")), expected)

    def test_a_family_mention_and_a_single_stored_product(self):
        req = request("Back to my bags, the clutches.")
        names = self.vocabulary.topic_order(req.text, req.changes.subcategories)
        self.assertEqual(names, ("bags", "clutches"))
        for topics, chosen in (
            ((("clutches", "", ""),), "last"),
            ((("bags", "", ""), ("clutches", "", "")), "first"),
        ):
            scores = {
                "route": {"new": 5, "current": 2},
                "goal": {"list": 11},
                "target": {"first": 5, "last": 1},
                "treatment": {"recall": 10},
            }
            ctx = replace(Context.observe(self.state), topics=topics)
            conditions.reconcile(scores, (Vote("resume", 8), Vote("other", 9)), req, ctx, names, 3)
            self.assertEqual(best(scores, "target"), chosen)

    def test_only_legal_mention_positions_compete_for_the_price(self):
        logits = dict.fromkeys(conditions.BASIS, -8.0)
        stock = dict.fromkeys(conditions.AVAILABILITY, 0.0)
        stock["require"] = 10
        logits.update(active=2.0, saved=9.0, to_last=10.0, to_first=4.0)
        self.assertEqual(conditions.resolve((logits, stock), 1), (Vote("saved", 7), Vote("require", 10)))
        self.assertEqual(conditions.resolve((logits, stock), 2), (Vote("to_last", 6), Vote("require", 10)))
        logits.update(resume=11.0)
        self.assertEqual(conditions.resolve((logits, stock), 2)[0], Vote("resume", 1))
        # Ambiguous legal sources must stay ambiguous.
        logits.update(resume=-4, active=8.99)
        self.assertLess(conditions.resolve((logits, stock), 1)[0].margin, REFERENCE_MARGIN)

    def test_explicit_availability_can_survive_uncertain_price_ownership(self):
        text = "Restore wallets at the previous amount. Stock is required."
        votes = self.scores(text, "saved", "require", gap=0.25)
        self.assertEqual(votes["availability"], "require")
        self.assertEqual(transfer_source(votes, "carry_budget", ""), "unknown")
        # No unrelated permission exists to lift the filter.
        self.assertNotIn("availability", self.scores(text, "saved", "release", gap=0.25))
        self.assertNotIn(
            "availability", self.scores("Bring up wallets at the same price.", "saved", "require", gap=0.2)
        )

    def test_each_slot_uses_only_the_predicted_source(self):
        text = "Pull up wallets with the previous budget. Only in-stock goods now."
        for label, who, value, inclusive in (("active", "", 130, True), ("saved", "saved", 62, False)):
            s = self.scores(text, label, "require")
            action = max(s["treatment"], key=s["treatment"].get)
            self.assertEqual(action, "carry_budget")
            origin = transfer_source(s, action, "")
            self.assertEqual(origin, who)
            result = bind_filters(
                plan(treatment=action, source=origin), request(text), self.state, self.vocabulary
            )
            self.assertFalse(result.missing_topic)
            self.assertEqual(
                (result.source_filters.max_price, result.source_filters.max_inclusive), (value, inclusive)
            )
            self.assertTrue(result.changes.in_stock)
        s = self.scores(text, "saved", "require", gap=0.1)
        self.assertEqual(transfer_source(s, "carry_budget", ""), "unknown")

    def test_no_implicit_stock_transfer_from_an_unrelated_list(self):
        s = self.scores("Show shirts for the same team, under $88.", "fresh", "other")
        self.assertEqual(max(s["treatment"], key=s["treatment"].get), "literal")
        for text in ("Show shirts in the same color under $88.", "Show only in-stock shirts under $88."):
            s = self.scores(text, "fresh", "other")
            self.assertEqual(max(s["treatment"], key=s["treatment"].get), "carry_stock")

    def test_a_new_limit_can_modify_the_visible_list_without_opening_another_topic(self):
        s = self.scores("Change the limit on these to $72.", "edit", "other", "literal")
        self.assertEqual(max(s["route"], key=s["route"].get), "edit")
        s = self.scores("Change the limit for my wallets to $72.", "edit", "other", "literal")
        self.assertEqual(max(s["route"], key=s["route"].get), "new")

    def test_two_names_do_not_necessarily_mean_a_budget_transfer(self):
        s = self.scores(
            "Return to wallets with my previous budget before I browse belts.",
            "resume_first",
            "other",
            "carry_budget",
        )
        self.assertEqual(max(s["treatment"], key=s["treatment"].get), "recall")
        self.assertEqual(max(s["target"], key=s["target"].get), "first")
        new = self.scores(
            "Use the wallet budget on belts and leave out the availability filter.",
            "to_last",
            "release",
            "literal",
        )
        self.assertEqual(max(new["treatment"], key=new["treatment"].get), "literal")

    def test_suspended_price_is_scoped_to_one_revision_and_survives_serialization(self):
        other = replace(self.other, in_stock=True, min_price=25)
        state = replace(
            self.state,
            topics=(
                Topic(other, "price", "rating"),
                Topic(Constraints(subcategories=frozenset({"scarves"}), max_price=125)),
            ),
        )
        self.assertIs(state.suspend_price(""), state)
        self.assertIs(state.suspend_price("flats"), state)
        pending = state.suspend_price("wallets")
        self.assertEqual(pending.search, state.search)
        self.assertEqual(pending.topics[1], state.topics[1])
        self.assertEqual(
            (pending.topics[0].first_priority, pending.topics[0].last_priority), ("price", "rating")
        )
        self.assertTrue(pending.topics[0].filters.in_stock)
        self.assertIsNone(pending.topics[0].filters.max_price)
        self.assertIsNone(pending.topics[0].filters.min_price)
        pending = dialogue._unpack(dialogue._pack(pending))
        self.assertTrue(pending.topics[0].budget_pending)
        self.assertTrue(
            bind_filters(
                plan(treatment="carry_budget", target="first"),
                request("Get gloves on the wallet budget."),
                pending,
                self.vocabulary,
            ).invalid_budget
        )
        self.assertFalse(
            bind_filters(
                plan(treatment="recall"), request("Bring back wallets below $77."), pending, self.vocabulary
            ).invalid_budget
        )
        self.assertFalse(state.topics[0].budget_pending)
        self.assertEqual(state.topics[0].filters.max_price, 62)

    def test_waiting_for_a_new_price_keeps_cards_inspectable_but_blocks_new_results(self):
        pending = self.state.suspend_price("belts")
        for name, query in (
            ("show_more", "Three more"),
            ("refine_search", "Only red"),
            ("search_products", "See belts again"),
        ):
            with self.subTest(action=name):
                self.assertTrue(needs_budget(pending, request(query), Action(name, {})))
        for name, query in (
            ("get_product_details", "Details of the second item"),
            ("search_products", "See socks"),
            ("refine_search", "Red under $70"),
        ):
            self.assertFalse(needs_budget(pending, request(query), Action(name, {})))

    def test_an_unpriced_retry_cannot_skip_an_unresolved_edit_after_a_detour(self):
        state = self.state.suspend_price("wallets")
        retry = bind_filters(plan(), request("Can we see wallets again?"), state, self.vocabulary)
        self.assertTrue(retry.missing_topic)
        for query in ("Show wallets below $84", "Show scarves", "Show wallets with no budget limit"):
            self.assertFalse(
                bind_filters(plan(), request(query), state, self.vocabulary).missing_topic, query
            )

    def test_failed_topic_binding_never_exports_an_older_limit(self):
        decide = Mock()
        with agent_client("lexical", planner=Policy("test", decide)) as client:

            def send(text, **options):
                decide.return_value = plan(**options)
                r = client.post("/chat", headers={"X-Session-Id": "pending-fields"}, json={"message": text})
                r.raise_for_status()
                return r.json()["agent"]

            send("Belts in stock up to $148")
            send("Show wallets below $126")
            # The model did not resolve which search supplies the stock filter.
            result = send(
                "Reopen belts. Set the limit to $87, with the same stock filter.",
                treatment="carry_stock",
                source="unknown",
            )
            self.assertEqual(result["pending"], "topic")
            state = dialogue.recall("pending-fields")
            self.assertTrue(state.topics[0].budget_pending)
            self.assertFalse(state.budget_pending)
            self.assertEqual(state.filters.max_price, 126)
            send("Show gloves below $104")
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("must not use $148")):
                result = send("Apply the belt budget to hats.", treatment="carry_budget", target="last")
            self.assertEqual(result["pending"], "budget")
            chosen = send("Restore belts below $102.", treatment="recall")
            self.assertEqual(
                chosen["filters"],
                {"subcategories": ["belts"], "max_price": 102, "max_inclusive": False, "in_stock": True},
            )

    def test_mixed_named_and_inferred_topics_keep_only_confirmed_prices_after_many_edits(self):
        """Alternate named and inferred categories with a failed edit on a different topic."""
        import json
        from random import Random

        rng = Random(590)
        names = ("wallets", "watches", "shirts", "scarves", "gloves", "ties", "jackets")
        catalog = get_lexical_index().by_id.values()
        pages = {
            name: tuple(
                p
                for p in catalog
                if p["subcategory"] == name and p["inventory_status"] == "in_stock" and p["price"] < 200
            )[:3]
            for name in names
        }
        self.assertTrue(all(len(v) == 3 for v in pages.values()))
        state = Conversation()
        book = {}
        current = None
        for n in range(1, 257):
            name = rng.choice([x for x in names if x != current])
            previous = book.pop(name, None)
            price = 220 + rng.randrange(1, 60)
            stock = bool(rng.getrandbits(1))
            filters = Constraints(
                subcategories=frozenset({name}), max_price=price, max_inclusive=bool(n % 3), in_stock=stock
            )
            inferred = n % 2 == 1
            search = Search(
                filters=replace(filters, subcategories=frozenset()) if inferred else filters,
                inferred_article=name if inferred else None,
            )
            state = state.new_page(search, fresh=True, restore=bool(previous), products=pages[name])
            self.assertFalse(state.budget_pending)
            self.assertEqual(state.public_filters().get("subcategories"), None if inferred else [name])
            self.assertEqual(state.topic_filters, filters)
            self.assertEqual(
                (state.first_priority, state.last_priority),
                (previous.first_priority, previous.last_priority) if previous else (None, None),
            )
            self.assertFalse(
                state.compared or state.opening or state.selection or state.focus or state.winner
            )
            criterion = "price" if n % 3 else "rating"
            first = previous.first_priority if previous else criterion
            state = replace(
                state,
                turn=n,
                first_priority=first,
                last_priority=criterion,
                compared=(1, 3),
                selection=(1, 3),
                winner=1,
            )
            book[name] = Topic(filters, first, criterion)
            if len(book) > 5:
                del book[next(iter(book))]
            if n % 5:
                key = rng.choice(list(book))
                prior = book[key]
                state = state.suspend_price(key)
                book[key] = replace(
                    prior,
                    filters=replace(prior.filters, max_price=None, max_inclusive=True),
                    budget_pending=True,
                )
            state = dialogue._unpack(json.loads(json.dumps(dialogue._pack(state))))
            self.assertEqual(state.active_topic(), book[name])
            self.assertEqual(state.topics, tuple(reversed(list(book.values())))[1:])
            self.assertLessEqual(len(state.topics), 4)
            current = name

    def test_recalling_a_choice_is_not_a_request_to_store_a_preference(self):
        decide = Mock(return_value=plan())
        with agent_client("lexical", planner=Policy("test", decide)) as client:

            def send(text):
                r = client.post("/chat", headers={"X-Session-Id": "past-choice"}, json={"message": text})
                r.raise_for_status()
                return r.json()["agent"]

            send("Show wallets below $139")
            decide.return_value = plan(route="current", goal="rating", scope="mentioned")
            updated = send("Remember the last choice? Use its rule between item 2 and item 3.")
            self.assertEqual(updated["steps"][0]["name"], "choose_product")
            self.assertEqual(decide.call_count, 2)
            self.assertEqual(send("Remember I prefer red wallets?")["steps"][0]["name"], "memory_status")
            self.assertEqual(decide.call_count, 2)


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires local Qwen weights")
class ConditionIntegrationTests(unittest.TestCase):
    def test_unnamed_description_and_price_only_turn_propose_different_operations(self):
        from backend import qwen_policy

        products = tuple(
            p
            for p in get_lexical_index().by_id.values()
            if p["subcategory"] == "belts" and p["price"] <= 120
        )[:3]
        state = Conversation(
            turn=9,
            search=Search(filters=Constraints(subcategories=frozenset({"belts"}), max_price=120)),
            visible=products,
        )
        with patch.object(qwen_policy, "encode", wraps=qwen_policy.encode) as forward:
            revise = qwen_policy.decide_local(state, "Lower the limit on this selection to $97.")
            switch = qwen_policy.decide_local(
                state,
                "I need a warm pair with a separate pocket for each finger for winter walks, up to $97.",
            )
            self.assertEqual(forward.call_count, 2)
            self.assertEqual(revise.route, "edit")
            self.assertEqual(
                (switch.route, switch.treatment, switch.article), ("new", "switch_by_use", "gloves")
            )

    def test_state_changes_the_selected_criterion_and_bound_on_one_pass(self):
        from backend import qwen_policy

        cached = Constraints(
            subcategories=frozenset({"gloves"}), max_price=96, max_inclusive=False, in_stock=True
        )
        page = Constraints(subcategories=frozenset({"belts"}), max_price=139)
        products = tuple(
            p
            for p in get_lexical_index().by_id.values()
            if p["subcategory"] == "belts" and p["price"] < 139
        )[:3]
        self.assertEqual(len(products), 3)
        original = Conversation(
            turn=47,
            search=Search(filters=page),
            visible=products,
            first_priority="price",
            last_priority="rating",
            topics=(Topic(cached, "rating", "price"),),
        )
        other = replace(original, first_priority="rating", last_priority="price")
        first = "按头一次选皮带的标准，从第一条和第三条里推荐一条。"
        latest = "Decide between the first and third belts by the most recent criterion I used."
        transfer = "Show me scarves on the budget we set for gloves. Any availability."
        with (
            patch.object(qwen_policy, "encode", wraps=qwen_policy.encode) as forward,
            patch.object(conditions, "predict", wraps=conditions.predict) as source,
            patch.object(temporal, "predict", wraps=temporal.predict) as timing,
        ):
            for i, (state, text, goal) in enumerate(
                (
                    (original, first, "price"),
                    (other, first, "rating"),
                    (original, latest, "rating"),
                    (other, latest, "price"),
                ),
                1,
            ):
                choice = qwen_policy.decide_local(state, text)
                self.assertEqual((choice.route, choice.goal), ("current", goal))
                self.assertEqual(forward.call_count, i)
                self.assertEqual(timing.call_count, i)

            initial_calls = source.call_count
            for i, amount in enumerate((96, 106), 5):
                state = replace(
                    original, topics=(Topic(replace(cached, max_price=amount), "rating", "price"),)
                )
                proposal = qwen_policy.decide_local(state, transfer)
                self.assertEqual(forward.call_count, i)
                self.assertEqual(source.call_count - initial_calls, i - 4)
                self.assertEqual((proposal.route, proposal.goal), ("new", "list"))
                bound = bind_filters(proposal, request(transfer), state, get_lexical_index().vocabulary)
                self.assertEqual(bound.changes.subcategories, {"scarves"})
                self.assertEqual(bound.carry, {"budget"})
                self.assertIsNotNone(bound.source_filters)
                self.assertEqual(bound.source_filters.max_price, amount)
                self.assertFalse(bound.source_filters.max_inclusive)
                self.assertFalse(bound.changes.in_stock)
