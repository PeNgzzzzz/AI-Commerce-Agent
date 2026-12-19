"""Session binding, dependent steps, interruptions and scope isolation."""

import os
import unittest
from dataclasses import replace
from unittest.mock import Mock, patch

from pydantic import ValidationError

from backend import agent, dialogue
from backend.context_policy import Context, network, resolve_criterion
from backend.dialogue import Conversation, Search
from backend.plan_execution import bind_positions, defer_inspection, resume_inspection
from backend.policy import Plan, Policy
from backend.retrieval import get_lexical_index
from backend.shared_session import SessionUnavailable
from backend.shopping_language import Request
from eval.eval_agent import agent_client


def proposed(route="new", goal="list", scope="none", review="none", positions=None):
    return Plan(
        route=route,
        goal=goal,
        scope=scope,
        review=review,
        positions=positions or [],
        article="",
        bound="none",
        treatment="literal",
        ask_if_empty=["budget", "color"],
    )


class ContextTests(unittest.TestCase):
    def test_relative_preference_is_a_pointer_into_supplied_context(self):
        for reference, original, expected in (
            ("reuse", "price", "price"),
            ("reuse", "rating", "rating"),
            ("switch", "rating", "price"),
            ("switch", "price", "rating"),
            ("switch", "", "unsure"),
            ("reuse", "", "unsure"),
        ):
            scores = {"price": 3, "rating": 4, "unsure": -2, reference: 5}
            resolve_criterion(scores, original)
            self.assertEqual(max(scores, key=scores.get), expected)
        explicit = {"price": 4, "rating": 8, "unsure": 0, "reuse": 3}
        resolve_criterion(explicit, "price")
        self.assertEqual(max(explicit, key=explicit.get), "rating")

    def test_named_ordinals_have_order_and_are_distinct_from_prices(self):
        for message, expected in (
            ("Compare jackets three and two", [3, 2]),
            ("The price of bracelet 1 and bracelet 2", [1, 2]),
            ("The two items are results 2 and 1", [2, 1]),
            ("Look first at listing number three", [3]),
            ("Please give me the details of position nine", [9]),
            ("Tell me about option 2.50", [0]),
            ("按三、一的顺序对比", [3, 1]),
            ("对比第二条和最末一条", [2, 3]),
            ("Compare tie one against tie three", [1, 3]),
            ("Tell me about the last sweater first", [3]),
            ("Between the last pair and the middle pair", [3, 2]),
            ("从一和三里选一个", [1, 3]),
            ("对照一下头一款和第二款", [1, 2]),
            ("List blue dresses under 80 dollars", []),
        ):
            with self.subTest(message=message):
                req = Request.parse(message, get_lexical_index().vocabulary, 3, interpret=False)
                self.assertEqual(req.refs, expected)

    def test_coordinated_references_keep_order_and_ignore_discourse_markers(self):
        for text, expected in (
            ("Please compare the middle with the first.", [2, 1]),
            ("Compare the bottom pair with the middle pair.", [3, 2]),
            ("Can I compare the middle and last dresses?", [2, 3]),
            ("First, could you compare choices three and one?", [3, 1]),
            ("Compare the two at the bottom", [2, 3]),
            ("Choose between results two through three.", [2, 3]),
            ("Choose from listings one through five", [0]),
            ("把最前面和中间那款对照一下", [1, 2]),
            ("并排放一下中间与最后一双", [2, 3]),
            ("比较最下边的包跟中间的包", [3, 2]),
            ("延续第一轮对话的选择，用第二条消息里的条件。", []),
        ):
            req = Request.parse(text, get_lexical_index().vocabulary, 3, interpret=False)
            self.assertEqual(req.refs, expected, text)
            self.assertNotIn("tops", req.changes.subcategories)

    def test_unavailable_money_is_not_a_supported_us_dollar_amount(self):
        vocab = get_lexical_index().vocabulary
        for amount in ("60 Canadian dollars", "CAD 60", "HK$60", "60 NZD", "80 Australian dollars"):
            self.assertTrue(
                Request.parse("Find ties under " + amount, vocab, 0, interpret=False).invalid_budget, amount
            )
        valid = Request.parse("Find ties under 80 US dollars", vocab, 0, interpret=False)
        self.assertFalse(valid.invalid_budget)
        self.assertEqual(valid.changes.max_price, 80)
        limited = Request.parse("Find a bag on short notice", vocab, 0, interpret=False)
        self.assertNotIn("shorts", limited.changes.subcategories)

    def test_named_positions_do_not_create_articles_or_change_time_into_an_ordinal(self):
        vocabulary = get_lexical_index().vocabulary
        for text, refs in [
            ("Compare pairs two and one", [2, 1]),
            ("Compare match three and match two", [3, 2]),
            ("Check the bottom and the top options", [3, 1]),
            ("Open the last result for a second", [3]),
            ("Check the first message and tell me about option 2", [2]),
            ("对照一下最后一双和首双", [3, 1]),
            ("编号二和编号三", [2, 3]),
            ("二三号给我看看", [2, 3]),
            ("I ordered three pairs", []),
            ("A pair under 80 dollars", []),
        ]:
            request = Request.parse(text, vocabulary, 3, interpret=False)
            self.assertEqual(request.refs, refs, text)
            self.assertFalse(request.changes.subcategories, text)
        for text in ("a top and bottom", "a striped top for summer"):
            request = Request.parse(text, vocabulary, 3, interpret=False)
            self.assertIn("tops", request.changes.subcategories)
            self.assertFalse(request.refs)

    def test_product_lookup_is_separate_from_order_submission(self):
        for message, checkout in (("帮我查一下单价低于88美元的腰带", False), ("我要下单买腰带", True)):
            req = Request.parse(message, get_lexical_index().vocabulary, 3, interpret=False)
            self.assertEqual("checkout" in req.text, checkout)

    def test_future_references_do_not_depend_on_the_previous_page_length(self):
        for message, scope, expected in (
            ("compare the last two", "mentioned", ("last_two", ())),
            ("compare #3 and #1", "mentioned", ("positions", (3, 1))),
            ("compare the first and last", "outer", ("outer", ())),
            ("compare the first two", "last_two", None),
            ("compare #3 and #7", "mentioned", None),
        ):
            for n in range(4):
                with self.subTest(message=message, n=n):
                    req = Request.parse(message, get_lexical_index().vocabulary, n, interpret=False)
                    job = defer_inspection(proposed("new", "compare", scope), req)
                    self.assertEqual((job.scope, job.positions) if job else None, expected)

    def test_interrupted_order_is_bound_only_after_the_page_exists(self):
        plan = proposed("new", "price", "mentioned", "both")
        for words, refs, shorter in [
            ("Compare the last against the first, then pick by price", ("last", 1), [2, 1]),
            ("比较最后一款跟第二款", ("last", 2), None),
            ("Compare the middle one with the last one", ("middle", "last"), None),
            ("Compare the third and the first", (3, 1), None),
        ]:
            req = Request.parse(words, get_lexical_index().vocabulary, 0, interpret=False)
            waiting = defer_inspection(plan, req)
            with self.subTest(message=words):
                self.assertEqual(waiting.positions, refs)
                restored = dialogue._unpack(
                    dialogue._pack(
                        Conversation(
                            turn=1,
                            pending="budget",
                            search=Search(),
                            continuation=waiting,
                        )
                    )
                )
                self.assertEqual(restored.continuation, waiting)
                self.assertIsNone(resume_inspection(waiting, 1))
                result = resume_inspection(waiting, 2)
                self.assertEqual(result.positions if result else None, shorter)
                self.assertEqual(resume_inspection(waiting, 3).review, "both")

    def test_counted_references_cannot_grow_to_a_larger_page(self):
        state = Conversation(visible=tuple({"id": str(i)} for i in range(3)))
        for phrase in ("those two", "these 2 pairs", "刚才那两件", "这两个"):
            self.assertEqual(bind_positions("previous", phrase, state, [], []), [])
            self.assertEqual(bind_positions("page", phrase, state, [], []), [])
            pair = replace(state, compared=(3, 1))
            self.assertEqual(bind_positions("previous", phrase, pair, [], []), [3, 1])
        self.assertEqual(bind_positions("page", "of these three", state, [], []), [1, 2, 3])
        self.assertEqual(
            bind_positions("first_two", "of these three use the first two", state, [1, 2], []), [1, 2]
        )
        self.assertEqual(
            bind_positions("page", "这三款", replace(state, visible=state.visible[:2]), [], []), []
        )

    def test_negated_price_does_not_turn_into_the_opposite_limit(self):
        vocabulary = get_lexical_index().vocabulary
        for message, field, n in (
            ("Skip wallets cheaper than $76", "min_price", 76),
            ("Omit all shirts costing less than $59", "min_price", 59),
            ("Filter out trousers more expensive than $68", "max_price", 68),
            ("Look for sandals cheaper than $121", "max_price", 121),
            ("Skip items priced above $105", "max_price", 105),
        ):
            with self.subTest(message=message):
                req = Request.parse(message, vocabulary, 3, interpret=False)
                self.assertFalse(req.invalid_budget)
                self.assertEqual(getattr(req.changes, field), n)
                self.assertIsNone(
                    getattr(req.changes, "min_price" if field == "max_price" else "max_price")
                )
        req = Request.parse("Cheaper than #2, please", vocabulary, 3, interpret=False)
        self.assertEqual(req.refs, [2])
        self.assertIsNone(req.changes.max_price)
        req = Request.parse("Skip green caps cheaper than $61", vocabulary, 3, interpret=False)
        self.assertTrue(req.invalid_budget)

    def test_memory_is_per_page_and_contains_no_transcript(self):
        vocabulary = get_lexical_index().vocabulary
        state = Conversation(
            search=Search(), visible=({}, {}, {}), focus=1, compared=(3, 2), winner=3, last_priority="price"
        )
        observed = Context.observe(state)
        self.assertEqual(observed.compared, (3, 2))
        self.assertEqual((observed.focus, observed.winner, observed.criterion), (1, 3, "price"))
        self.assertEqual(
            observed, Context.observe(replace(state, history=({"role": "user", "content": "private"},)))
        )
        original = observed.vector("again please", vocabulary)
        for change in (
            {"focus": 3},
            {"winner": 2},
            {"last_priority": "rating"},
            {"compared": (2, 3)},
            {"pending": "priority"},
        ):
            other = Context.observe(replace(state, **change))
            self.assertFalse((original == other.vector("again please", vocabulary)).all())

    def test_plan_rejects_cross_page_references_and_unavailable_steps(self):
        for values in [
            ("next", "price", "remaining"),
            ("new", "details", "winner"),
            ("new", "resume", "none"),
            ("next", "details", "focus"),
            ("current", "unsure", "previous", "both"),
            ("edit", "compare", "outer", "details"),
            ("next", "list", "none", "compare"),
        ]:
            with self.subTest(values=values), self.assertRaises(ValidationError):
                proposed(*values)

    def test_reference_arithmetic_never_clamps_invalid_positions(self):
        state = Conversation(search=Search(), visible=({}, {}, {}), focus=2, winner=1, compared=(3, 1))
        for scope, literal, expected in (
            ("winner", [], [1]),
            ("focus", [], [2]),
            ("other", [], [3]),
            ("remaining", [], [2, 3]),
            ("unfocused", [], [1, 3]),
            ("previous_neighbor", [], [1]),
            ("next_neighbor", [], [3]),
            ("neighbor_before", [], [1, 2]),
            ("neighbor_after", [], [2, 3]),
            ("with_focus", [3], [2, 3]),
            ("before_focus", [3], [3, 2]),
            ("except", [1], [2, 3]),
            ("except", [5], []),
            ("with_focus", [2], []),
            ("before_focus", [1, 3], []),
            ("winner", [2], []),
            ("remaining", [4], []),
            ("with_focus", [0], []),
        ):
            self.assertEqual(bind_positions(scope, "", state, literal, []), expected)
        for focus, side in ((1, "neighbor_before"), (3, "neighbor_after"), (None, "unfocused")):
            self.assertEqual(bind_positions(side, "", replace(state, focus=focus), [], []), [])

    def test_monetary_phrases_are_separate_from_positions(self):
        for message, amount, expected in (
            ("上限改到78美元，比较第3和第1件", 78, [3, 1]),
            ("Filter to $75 at most, then compare options 2 and 1", 75, [2, 1]),
            ("Jackets below $83. Compare positions 3 and 2", 83, [3, 2]),
            ("外套低于88美元，对比最后的那件和中间那件", 88, [3, 2]),
        ):
            req = Request.parse(message, get_lexical_index().vocabulary, 3, interpret=False)
            self.assertFalse(req.invalid_budget)
            self.assertEqual(req.changes.max_price, amount)
            self.assertEqual(req.refs, expected)

    def test_budget_and_ranking_idioms_do_not_change_the_product(self):
        vocabulary = get_lexical_index().vocabulary
        for text, product in (
            ("Which customer rating came out on top?", None),
            ("Compare them from top to bottom", None),
            ("I might be open to lifting that cap", None),
            ("If they tie, which one has better reviews?", None),
            ("In case of a tie, pick the cheaper one", None),
            ("I need a necktie", "ties"),
            ("Find me a casual top", "tops"),
            ("I need a blue cap", "caps"),
            ("List bags for a laptop", "laptop_bag"),
            ("正式一点的正装皮鞋", "formal_shoes"),
            ("灰色运动长裤", "track_pants"),
        ):
            req = Request.parse(text, vocabulary, 3, interpret=False)
            self.assertEqual(req.changes.subcategories, {product} if product else set(), text)

    def test_negation_applies_to_the_whole_inclusive_price_range(self):
        for text, minimum, maximum in (
            ("80美元和更便宜的先别给我了", 80, None),
            ("我想要100美元不到的外套", None, 100),
            ("90美元以内不含90，蓝色", None, 90),
            ("110美金及以上的就别推荐了", None, 110),
        ):
            req = Request.parse(text, get_lexical_index().vocabulary, 3, interpret=False)
            self.assertFalse(req.invalid_budget, text)
            self.assertEqual((req.changes.min_price, req.changes.max_price), (minimum, maximum))
            self.assertFalse(req.changes.min_inclusive if minimum else req.changes.max_inclusive)


class ExecutionTests(unittest.TestCase):
    def setUp(self):
        self.decide = Mock()
        self.client = self.enterContext(
            agent_client("lexical", personalize=False, planner=Policy("fake", self.decide))
        )
        self.enterContext(patch.object(agent, "local_action", side_effect=AssertionError("no rules")))

    def chat(self, text, plan=None, user="conditional"):
        self.decide.return_value = plan or proposed()
        answer = self.client.post("/chat", headers={"X-Session-Id": user}, json={"message": text})
        answer.raise_for_status()
        return answer.json()

    def test_comparison_decision_and_details_share_one_ordered_subset(self):
        result = self.chat(
            "wallets under $120; compare #3 and #1", proposed("new", "rating", "mentioned", "both")
        )
        self.decide.assert_called_once()
        meta = result["agent"]
        self.assertEqual(
            [t["name"] for t in meta["steps"]],
            ["search_products", "compare_products", "choose_product", "get_product_details"],
        )
        self.assertEqual(meta["compared"], [3, 1])
        best = max((3, 1), key=lambda i: result["products"][i - 1]["rating"])
        self.assertEqual([step["positions"] for step in meta["steps"][1:]], [[3, 1], [3, 1], [best]])
        self.assertEqual(meta["winner"], best)
        selected = result["products"][best - 1]
        self.assertEqual(result["response"].count(selected["name"]), 1)
        self.assertEqual(result["response"].count(f"${selected['price']:.2f}"), 1)
        self.assertIn(selected["material"], result["response"])
        self.assertEqual(meta["turn"], 1)
        self.assertEqual(len(dialogue.recall("conditional").history), 2)

    def test_winner_survives_details_while_focus_changes(self):
        result = self.chat("wallets", proposed("new", "price", "outer"))
        first = result["agent"]["winner"]
        self.assertIn(first, (1, 3))
        opened = self.chat("open #2", proposed("current", "details", "mentioned"))
        self.assertEqual(opened["agent"]["focus"], 2)
        self.assertEqual(opened["agent"]["winner"], first)
        again = self.chat("your pick", proposed("current", "details", "winner"))
        self.assertEqual(again["agent"]["focus"], first)
        self.assertEqual(again["agent"]["last_priority"], "price")
        other = self.chat("belts")
        self.assertIsNone(other["agent"]["winner"])
        self.assertIsNone(other["agent"]["last_priority"])
        absent = self.chat("your pick", proposed("current", "details", "winner"))
        self.assertEqual(absent["agent"]["pending"], "details")

    def test_next_page_rebinds_ordinals_and_limits(self):
        page = self.chat("wallets under $140", proposed("new", "price", "page"))
        changed = self.chat("next under $90", proposed("next", "price", "page"))
        self.assertEqual(changed["agent"]["pending"], "product")
        self.assertEqual(changed["agent"]["visible_ids"], page["agent"]["visible_ids"])
        answer = self.chat(
            "next page of wallets, compare #2 and #1", proposed("next", "compare", "mentioned")
        )
        meta = answer["agent"]
        self.assertTrue(set(page["agent"]["visible_ids"]).isdisjoint(meta["visible_ids"]))
        self.assertEqual(meta["selected"], [2, 1])
        self.assertEqual(meta["filters"], page["agent"]["filters"])
        self.assertIsNone(meta["winner"])
        self.assertEqual(meta["last_priority"], "price")

    def test_short_page_cannot_execute_a_partial_comparison_or_decision(self):
        answer = self.chat(
            "black backpacks in stock under $80 excluding Adidas. Compare #1 and #3",
            proposed("new", "price", "mentioned", "both"),
        )
        self.assertEqual(len(answer["products"]), 2)
        self.assertEqual(
            [x["name"] for x in answer["agent"]["steps"]], ["search_products", "ask_clarification"]
        )
        self.assertFalse(answer["agent"]["selected"])

    def test_pause_and_resume_after_unusable_price(self):
        original = self.chat(
            "Find watches under €88, compare #3 and #1", proposed("new", "compare", "mentioned")
        )
        self.assertEqual(original["agent"]["pending"], "budget")
        restored = dialogue._unpack(dialogue._pack(dialogue.recall("conditional")))
        self.assertEqual(restored.continuation.positions, (3, 1))
        self.assertEqual(restored.continuation.goal, "compare")
        revised = self.chat("Less than $200", proposed("edit", "resume"))
        self.assertEqual(revised["agent"]["selected"], [3, 1])
        self.assertIsNone(revised["agent"]["waiting"])
        self.assertEqual(revised["agent"]["filters"]["subcategories"], ["watches"])

    def test_authorization_restores_an_unfinished_choice_once(self):
        reply = self.chat("Wallets under $1", proposed("new", "price", "first_two", "details"))
        self.assertEqual(reply["agent"]["pending"], "relax_budget")
        self.assertEqual(reply["agent"]["waiting"], "price")
        self.assertFalse(reply["products"])
        accepted = self.chat("yes")
        self.assertEqual(self.decide.call_count, 1)
        self.assertEqual(
            [x["name"] for x in accepted["agent"]["steps"]],
            ["refine_search", "choose_product", "get_product_details"],
        )
        self.assertEqual(accepted["agent"]["compared"], [1, 2])
        self.assertIsNone(accepted["agent"]["waiting"])
        another = self.chat("show another page", proposed("next"))
        self.assertEqual([x["name"] for x in another["agent"]["steps"]], ["show_more"])

    def test_two_corrections_preserve_a_suspended_program_and_order(self):
        start = self.chat(
            "Find jeans under £45. Compare the last with the first, select the cheapest and show its details.",
            proposed("new", "price", "mentioned", "both"),
        )["agent"]
        self.assertEqual((start["pending"], start["waiting"]), ("budget", "price"))
        empty = self.chat("Actually under $8", proposed("edit", "resume"))["agent"]
        self.assertEqual((empty["pending"], empty["waiting"]), ("relax_budget", "price"))
        result = self.chat("Let’s correct that to under $87", proposed("edit", "resume"))
        meta = result["agent"]
        self.assertEqual(
            [s["name"] for s in meta["steps"]],
            ["refine_search", "compare_products", "choose_product", "get_product_details"],
        )
        self.assertEqual(meta["steps"][1]["positions"], [3, 1])
        self.assertEqual(meta["steps"][2]["positions"], [3, 1])
        self.assertEqual(meta["steps"][3]["positions"], meta["selected"])
        self.assertIsNone(meta["waiting"])
        self.assertEqual(self.decide.call_count, 3)

    def test_same_price_reply_can_replace_or_keep_the_previous_plan(self):
        for goal, wanted in (
            ("resume", ["refine_search", "compare_products"]),
            ("list", ["refine_search"]),
        ):
            self.chat("Ties under €47. Compare #2 and #1", proposed("new", "compare", "mentioned"), goal)
            result = self.chat("Revised price below $108", proposed("edit", goal), goal)["agent"]
            self.assertEqual([s["name"] for s in result["steps"]], wanted)
            self.assertIsNone(result["waiting"])

    def test_do_not_reverse_an_explicit_color_without_negative_evidence(self):
        plan = proposed().model_copy(update={"treatment": "exclude_color"})
        result = self.chat("I need black bags for my laptop under $104", plan)["agent"]
        self.assertEqual(result["filters"]["colors"], ["black"])
        self.assertNotIn("excluded_colors", result["filters"])

    def test_ordinal_refs_to_the_same_article_do_not_begin_a_bundle(self):
        self.chat("Show me scarves", proposed())
        result = self.chat("比较一下二号围巾和一号围巾", proposed("current", "compare", "mentioned"))[
            "agent"
        ]
        self.assertEqual(result["selected"], [2, 1])
        self.assertNotIn("bundle", result)

    def test_refusal_cancels_dependent_actions(self):
        self.chat("Belts under $1", proposed("new", "rating", "first_two"))
        denied = self.chat("no")
        self.assertIsNone(denied["agent"]["waiting"])
        self.assertEqual(denied["agent"]["filters"]["max_price"], 1)
        reply = self.chat("under $100", proposed("edit"))
        self.assertFalse(reply["agent"]["selected"])

    def test_explicit_refusals_do_not_resume_a_pending_selection(self):
        for index, reply in enumerate(
            (
                "I didn't ask you to remove the budget",
                "我没说取消预算",
                "我还在犹豫要不要取消预算",
                "I'm still thinking about lifting my cap",
                "I might want to drop that cap",
            )
        ):
            user = "pending-" + str(index)
            start = self.chat("Belts below $2", proposed("new", "price", "page"), user)
            self.assertEqual(start["agent"]["pending"], "relax_budget")
            result = self.chat(reply, proposed("new"), user)
            self.assertEqual(result["agent"]["filters"], start["agent"]["filters"], reply)
            self.assertFalse(result["products"])
            self.assertFalse(result["agent"]["selected"])

    def test_a_family_reference_preserves_the_more_specific_page(self):
        initial = self.chat("Black backpacks below $150", proposed())
        page = self.chat("The next page, please. Open bag three.", proposed("next", "details", "mentioned"))
        self.assertEqual(page["agent"]["selected"], [3])
        self.assertEqual(page["agent"]["filters"], initial["agent"]["filters"])
        self.assertFalse(set(initial["agent"]["visible_ids"]) & set(page["agent"]["visible_ids"]))

    def test_a_generic_product_name_cannot_reset_a_narrower_search_and_drop_its_budget(self):
        for key, original, follow in (
            ("heels", "Black heels below $115", "这几双鞋谁最便宜？"),
            ("clutches", "Clutches below $84", "Recommend the cheapest of these bags"),
            ("sandals", "Sandals below $116", "Which of these shoes cost least?"),
        ):
            with self.subTest(key=key):
                initial = self.chat(original, proposed(), key)["agent"]
                self.assertTrue(initial["visible_ids"])
                self.assertEqual(initial["filters"]["subcategories"], [key])
                # Force a bad model reset. The validator cannot silently choose
                # an alternative plan, or discard the active limits.
                rejected = self.chat(follow, proposed("new", "price", "page"), key)
                self.assertEqual(rejected["agent"]["steps"][0]["name"], "ask_clarification")
                self.assertEqual(rejected["agent"]["filters"], initial["filters"])
                self.assertFalse(rejected["products"])
                result = self.chat(follow, proposed("current", "price", "page"), key)["agent"]
                self.assertEqual(result["filters"], initial["filters"])
                self.assertEqual(result["compared"], [1, 2, 3])
                self.assertEqual(result["steps"][0]["name"], "choose_product")

    def test_partial_transfer_cannot_drop_the_bound_on_the_same_product(self):
        initial = self.chat("Black flats below $117", proposed())["agent"]
        reset = proposed().model_copy(update={"treatment": "carry_color"})
        unexpected = self.chat("These shoes in the same color", reset)["agent"]
        self.assertEqual(unexpected["steps"][0]["name"], "ask_clarification")
        self.assertEqual(unexpected["filters"], initial["filters"])

    def test_anchor_family_is_resolved_before_validating_a_visual_reference(self):
        vocab = get_lexical_index().vocabulary
        for noun, subtype in (
            ("shoes", "formal_shoes"),
            ("shoes", "flats"),
            ("鞋子", "flip_flops"),
            ("shoes", "sports_sandals"),
            ("bags", "clutches"),
            ("bags", "backpacks"),
        ):
            req = Request.parse(noun, vocab, 3, interpret=False)
            anchor = frozenset({subtype})
            self.assertEqual(req.compatible_types(anchor), anchor)
        explicit = Request.parse("brown sandals", vocab, 3, interpret=False)
        self.assertEqual(explicit.compatible_types(frozenset({"heels"})), {"sandals"})

    def test_new_category_can_reset_but_a_generic_reference_cannot_bypass_missing_currency(self):
        for index, phrase in enumerate(("低于650元人民币", "不到90加元", "低于880港币")):
            user = f"currency-{index}"
            first = self.chat("高跟鞋" + phrase, proposed(), user)["agent"]
            self.assertEqual(first["pending"], "budget")
            again = self.chat("再查一下这些鞋子", proposed(), user)["agent"]
            self.assertEqual(again["pending"], "budget")
            switched = self.chat("Show me some belts instead", proposed(), user)["agent"]
            self.assertEqual(switched["filters"], {"subcategories": ["belts"]})
            self.assertIsNone(switched["pending"])

    def test_model_decides_if_a_second_color_replaces_or_extends_the_filter(self):
        for method, expected in (("literal", ["brown"]), ("add_color", ["black", "brown"])):
            self.chat("Black belts under $95", proposed(), method)
            plan = proposed("edit").model_copy(update={"treatment": method})
            result = self.chat("What about brown?", plan, method)
            self.assertEqual(result["agent"]["filters"]["colors"], expected)
            self.assertEqual(result["agent"]["filters"]["max_price"], 95)

    def test_a_bad_proposal_cannot_broaden_an_exclusive_color_instruction(self):
        self.chat("Please show me black belts", proposed())
        plan = proposed("edit").model_copy(update={"treatment": "add_color"})
        result = self.chat("Only brown instead", plan)
        self.assertEqual(result["agent"]["filters"]["colors"], ["brown"])
        with self.assertRaises(ValidationError):
            Plan.model_validate({**plan.model_dump(), "route": "new"})

    def test_carrying_a_color_does_not_also_copy_a_budget(self):
        self.chat("Find silver earrings below $71", proposed())
        transfer = proposed().model_copy(update={"treatment": "carry_color"})
        result = self.chat("Rings please, still that shade", transfer)
        self.assertEqual(result["agent"]["filters"], {"subcategories": ["ring"], "colors": ["silver"]})

    def test_disjunction_alone_does_not_authorize_ordering(self):
        self.chat("sunglasses", proposed())
        proposal = proposed("edit").model_copy(update={"treatment": "backup"})
        answer = self.chat("black or brown", proposal)
        self.assertEqual(answer["agent"]["filters"]["colors"], ["black", "brown"])

    def test_corrupt_serialized_context_is_rejected(self):
        self.chat("wallets", proposed("new", "price", "page"))
        payload = dialogue._pack(dialogue.recall("conditional"))
        self.assertEqual(dialogue._unpack(payload).winner, payload["winner"])
        for updates in (
            {"winner": 12},
            {"last_priority": None},
            {"winner": 0},
            {
                "continuation": {"goal": "compare", "scope": "positions", "positions": [1, 8]},
                "pending": "budget",
            },
        ):
            with self.assertRaises(SessionUnavailable):
                dialogue._unpack({**payload, **updates})


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires local Qwen weights")
class LiveContextTests(unittest.TestCase):
    def setUp(self):
        self.client = self.enterContext(agent_client("lexical", personalize=False))
        self.enterContext(patch.object(agent.settings, "planner_routing", "model"))
        self.enterContext(patch.object(agent.settings, "local_planner", "qwen"))
        self.enterContext(patch.object(agent, "local_action", side_effect=AssertionError("no rules")))

    def chat(self, user, message):
        response = self.client.post("/chat", headers={"X-Session-Id": user}, json={"message": message})
        response.raise_for_status()
        result = response.json()
        self.assertEqual(result["agent"]["planner"], "qwen")
        self.assertIsNone(result["agent"]["fallback"])
        return result

    def test_brief_request_for_a_recommendation_preserves_the_comparison(self):
        self.chat("assistance", "Find watches and compare the first two")
        agent = self.chat("assistance", "Help me choose")["agent"]
        self.assertEqual(agent["pending"], "priority")
        self.assertEqual(agent["compared"], [1, 2])
        final = self.chat("assistance", "rating first")["agent"]
        self.assertEqual(final["steps"][-1]["priority"], "rating")
        self.assertEqual(final["steps"][-1]["positions"], [1, 2])

    def test_unspecified_pair_on_a_full_page_must_be_identified(self):
        self.chat("missing", "Show me caps.")
        result = self.chat("missing", "Pick the cheaper of these two.")["agent"]
        self.assertEqual(result["pending"], "compare")
        self.assertFalse(result["selected"])
        repaired = self.chat("missing", "The first and the last.")["agent"]
        self.assertEqual(repaired["steps"][-1]["priority"], "price")
        self.assertEqual(repaired["steps"][-1]["positions"], [1, 3])

    def test_same_words_change_with_criterion_after_an_interruption(self):
        for key, start in (
            ("price", "Which of these three costs the least?"),
            ("rating", "Choose the highest rated of all three"),
        ):
            cards = self.chat(key, "Show me wallets")["products"]
            first = self.chat(key, start)["agent"]["selected"]
            self.chat(key, "Open number 2")
            pick = self.chat(key, "What was the material of the one you picked for me?")
            self.assertEqual(pick["agent"]["selected"], first)
            result = self.chat(key, "Reuse that same criterion for the first and third.")["agent"]
            self.assertEqual(result["steps"][0]["priority"], key)
            self.assertEqual(result["compared"], [1, 3])
            best = min if key == "price" else max
            self.assertEqual(result["selected"], [best((1, 3), key=lambda i: cards[i - 1][key])])

    def test_local_attention_cannot_attend_to_padding(self):
        import torch

        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(8)
            model = network(4, 3, 2, 5).eval()
            pooled, facts = torch.randn(1, 4), torch.randn(1, 3)
            tokens = torch.randint(-120, 120, (1, 7, 5), dtype=torch.int8)
            size = torch.tensor([3])
            with torch.inference_mode():
                expected = model(pooled, facts, tokens[:, :3], size)
                torch.testing.assert_close(model(pooled, facts, tokens, size), expected)
                self.assertFalse(torch.allclose(model(pooled, facts, tokens, size + 4), expected))

    def test_same_ordinal_repairs_different_pending_actions(self):
        for operation, query in (
            ("get_product_details", "Tell me about #9"),
            ("find_cheaper", "Find something cheaper than #9"),
        ):
            self.chat(operation, "Show me watches")
            self.assertFalse(self.chat(operation, query)["products"])
            step = self.chat(operation, "Sorry, #2")["agent"]["steps"][0]
            self.assertEqual((step["name"], step["positions"]), (operation, [2]))

    def test_continue_with_corrected_budget_and_binding(self):
        initial = self.chat(
            "repair", "Show me wallets under €60 and choose the lowest price among the first two"
        )
        self.assertEqual(initial["agent"]["pending"], "budget")
        result = self.chat("repair", "Below $90")["agent"]
        self.assertEqual(result["plan"]["goal"], "resume")
        self.assertEqual(result["compared"], [1, 2])
        self.assertEqual(result["filters"]["max_price"], 90)
        self.assertEqual(result["last_priority"], "price")

    def test_chinese_search_compare_choose_and_inspect(self):
        reply = self.chat(
            "chain", "找几款低于150美元的手表，先比较第二款和第三款，再挑评分高的，顺便告诉我它的材质。"
        )
        steps = reply["agent"]["steps"]
        self.assertEqual(
            [s["name"] for s in steps],
            ["search_products", "compare_products", "choose_product", "get_product_details"],
        )
        picked = max((2, 3), key=lambda i: reply["products"][i - 1]["rating"])
        self.assertEqual([s["positions"] for s in steps[1:]], [[2, 3], [2, 3], [picked]])
