"""Conversation-level checks for bounded planning. No downloaded models or API key required."""

import json
import unittest
from itertools import permutations
from unittest.mock import Mock, patch

from backend import agent, dialogue
from backend.constraints import Constraints
from backend.planning import Planner, ToolCall
from backend.prices import price_bounds
from backend.retrieval import get_lexical_index, retrieve_products
from backend.shopping_language import Request
from eval.eval_agent import agent_client
from eval.price_limits import check


def proposal(name, **args):
    return ToolCall(name, json.dumps(args), "test")


def actions(reply):
    return [step["name"] for step in reply["agent"]["steps"]]


class PriceTests(unittest.TestCase):
    def test_bilingual_ceiling_grid(self):
        rows = list(check("lexical"))
        self.assertEqual(len(rows), 60)
        self.assertEqual([row for row in rows if not row["pass"] or row["over_budget"]], [])

    def test_bounds_agree_for_catalog_text_and_conversation(self):
        vocabulary = get_lexical_index().vocabulary
        for phrase, low, high, lower_included, upper_included in (
            ("不能低于50美元，也别超过74美元", 50, 74, True, True),
            ("不要少于50美元，低于74.50美元", 50, 74.5, True, False),
            ("more than $50, no higher than USD 80", 50, 80, False, True),
            ("nothing below 50 and not over $74", 50, 74, True, True),
            ("$50 or more and $80 or less", 50, 80, True, True),
            ("≥50 and ≤74", 50, 74, True, True),
            ("between 74 and 74", 74, 74, True, True),
            ("under $85, at most $80, under $80", None, 80, True, False),
            ("at least $30, above $30, at least $10", 30, None, False, True),
            ("I don't want to spend more than $1,000.99", None, 1000.99, True, True),
            ("Don't show me anything above $85", None, 85, True, True),
            ("I don't want anything over 74 dollars", None, 74, True, True),
            ("不要推荐价格超过74美元的", None, 74, True, True),
            ("不能比75美元贵", None, 75, True, True),
            ("别比62.50美金高", None, 62.5, True, True),
            ("不可以比40美元低", 40, None, True, True),
            ("不要比50美元便宜，也不能比80美元贵", 50, 80, True, True),
            ("能不能比75美元低？", None, 75, True, False),
            ("可不可以比50美金高？", 50, None, False, True),
            ("最多是80美元", None, 80, True, True),
        ):
            with self.subTest(phrase=phrase):
                expected = Constraints(
                    min_price=low,
                    max_price=high,
                    min_inclusive=lower_included,
                    max_inclusive=upper_included,
                )
                request = Request.parse(phrase, vocabulary, 3)
                self.assertFalse(request.invalid_budget)
                self.assertEqual(request.refs, [])
                self.assertEqual(request.changes, expected)
                self.assertEqual(vocabulary.parse(phrase), expected)

    def test_price_prefixes_and_non_price_negations_stay_separate(self):
        vocabulary = get_lexical_index().vocabulary
        req = Request.parse("别要黑色背包，也不要阿迪达斯，价格不高于80美元。", vocabulary, 3)
        self.assertEqual(req.changes.excluded_colors, {"black"})
        self.assertEqual(req.changes.excluded_brands, {"adidas"})
        self.assertFalse(req.changes.colors)
        self.assertEqual(req.changes.max_price, 80)
        self.assertIsNone(req.changes.min_price)
        self.assertEqual(price_bounds("cover 70"), {})
        self.assertEqual(price_bounds("leftover 12"), {})
        self.assertEqual(vocabulary.parse("cap under $74").subcategories, {"caps"})

    def test_total_budget_is_still_a_total(self):
        with agent_client("lexical") as client:
            for i, phrase in enumerate(
                (
                    "黑色背包和棕色钱包，总价不能超过150美元",
                    "黑色背包和棕色钱包，总预算上限是150美元",
                    "A black backpack and a brown wallet, nothing over $150 total",
                )
            ):
                with self.subTest(phrase=phrase):
                    reply = client.post(
                        "/chat", headers={"X-Session-Id": f"total-{i}"}, json={"message": phrase}
                    ).json()
                    bundle = reply["agent"]["bundle"]
                    self.assertEqual(bundle["budget"], 150)
                    self.assertFalse(bundle["strict"])
                    self.assertLessEqual(bundle["total"], 150)


class ConversationTests(unittest.TestCase):
    def setUp(self):
        self.client = self.enterContext(agent_client("lexical"))

    def send(self, message, session="decision"):
        reply = self.client.post("/chat", json={"message": message}, headers={"X-Session-Id": session})
        reply.raise_for_status()
        return reply.json()

    def test_category_aliases_return_the_same_first_page_as_chat(self):
        for alias, category in (("trainers", "sports_shoes"), ("joggers", "track_pants")):
            with self.subTest(alias=alias):
                direct = retrieve_products(query=alias, strategy="bm25-rules", top_k=3)
                answer = self.send(alias, category)
                self.assertEqual(len(direct), 3)
                self.assertEqual({p["subcategory"] for p in direct}, {category})
                self.assertEqual([p["id"] for p in direct], [p["id"] for p in answer["products"]])
                self.assertFalse(retrieve_products(query=f"{alias} under $1", strategy="bm25-rules"))

    def test_shared_usage_cues_respect_filters_and_explicit_products(self):
        for message, category in (
            ("Something warm for my hands under $75", "gloves"),
            ("Something to carry my clothes for a workout", "duffel_bag"),
            ("I need fasteners for formal cuffs", "cufflinks"),
        ):
            with self.subTest(message=message):
                direct = retrieve_products(query=message, strategy="bm25-rules", top_k=3)
                answer = self.send(message, category)
                self.assertEqual(answer["agent"]["inferred_article"], category)
                self.assertNotIn("subcategories", answer["agent"]["filters"])
                self.assertEqual({p["subcategory"] for p in direct}, {category})
                self.assertEqual([p["id"] for p in direct], [p["id"] for p in answer["products"]])
                if "under" in message:
                    self.assertTrue(all(p["price"] < 75 for p in direct))
        named = self.send("Backpacks to carry clothes to the gym")
        self.assertIsNone(named["agent"]["inferred_article"])
        self.assertEqual(named["agent"]["filters"]["subcategories"], ["backpacks"])
        hints = get_lexical_index().vocabulary.suggestions("carry credit cards and cash", Constraints())
        self.assertIn("wallets", hints)
        self.assertGreater(len(hints), 1)

    def test_declining_a_criterion_does_not_select_it_or_imply_another_one(self):
        self.send("Show watches")
        self.send("Compare #3 and #1")
        for message in ("Don't pick the cheapest", "I don't care about price", "哪件更好"):
            answer = self.send(message)
            self.assertEqual(answer["agent"]["pending"], "priority")
            self.assertEqual(answer["agent"]["compared"], [3, 1])
            self.assertFalse(answer["agent"]["selected"])
        chosen = self.send("别选最便宜的，选评分最高的")
        self.assertEqual(chosen["agent"]["steps"][0]["priority"], "rating")
        self.assertEqual(chosen["agent"]["compared"], [3, 1])
        revised = self.send("选第一和第三里便宜的")
        self.assertEqual(revised["agent"]["steps"][0]["priority"], "price")
        self.assertEqual(revised["agent"]["compared"], [1, 3])

    def test_repair_is_durable_and_respects_an_explicit_task_switch(self):
        self.send("watches")
        invalid = self.send("Choose the cheaper of #2 and #7")
        self.assertEqual(invalid["agent"]["pending"], "compare")
        state = dialogue.recall("decision")
        restored = dialogue._unpack(dialogue._pack(state))
        self.assertEqual(restored.pending_choice.priority, "price")
        self.assertEqual(restored.compared, ())
        chosen = self.send("I meant #3 and #2.")
        self.assertEqual(actions(chosen), ["choose_product"])
        self.assertEqual(chosen["agent"]["compared"], [3, 2])
        self.assertIsNone(dialogue.recall("decision").pending_choice)
        self.send("Choose the cheaper of #2 and #7")
        self.send("New search for wallets")
        self.assertIsNone(dialogue.recall("decision").pending_choice)
        self.assertEqual(actions(self.send("compare #1 and #2")), ["compare_products"])

    def test_tie_uses_scope_order_and_reuses_the_winners_focus(self):
        cards = self.send("Black backpacks in stock, nothing over $74")["products"]
        self.assertEqual([p["price"] for p in cards], [74, 74])
        self.send("Compare #2 and #1")
        answer = self.send("Go with the cheaper of the pair")
        self.assertEqual(answer["agent"]["selected"], [2])
        self.assertIn("tie at $74.00", answer["response"])
        self.assertEqual(self.send("How much is it?")["products"][0]["id"], cards[1]["id"])
        self.assertEqual(actions(self.send("Find something cheaper than that one")), ["find_cheaper"])

    def test_all_pair_orders_and_priorities_use_the_displayed_rows_without_retrieval(self):
        for category in ("belts", "watches", "wallets"):
            cards = self.send(category, category)["products"]
            self.assertEqual(len(cards), 3)
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("unexpected search")):
                for pair in permutations((1, 2, 3), 2):
                    self.send(f"Compare #{pair[0]} and #{pair[1]}", category)
                    for field, message, best in (
                        ("price", "Lowest price", min),
                        ("rating", "Highest rating", max),
                    ):
                        with self.subTest(category=category, pair=pair, priority=field):
                            reply = self.send(message, category)
                            winner = best(pair, key=lambda n: cards[n - 1][field])
                            self.assertEqual(reply["agent"]["compared"], list(pair))
                            self.assertEqual(reply["agent"]["focus"], winner)
                            self.assertEqual(reply["products"][0]["id"], cards[winner - 1]["id"])

    def test_preference_order_and_unordered_preferences_are_different(self):
        self.send("Show me watches")
        self.send("Compare the last two, #2 and #3")
        for answer, objective in (
            ("I care about ratings more than price", "rating"),
            ("Price matters more than reviews", "price"),
            ("评分比价格更重要", "rating"),
            ("价格比评分更重要", "price"),
        ):
            with self.subTest(answer=answer):
                question = self.send("Help me choose")
                self.assertEqual(question["agent"]["pending"], "priority")
                chosen = self.send(answer)
                self.assertEqual(actions(chosen), ["choose_product"])
                self.assertEqual(chosen["agent"]["steps"][0]["priority"], objective)
                self.assertEqual(chosen["agent"]["compared"], [2, 3])
        self.assertEqual(self.send("Pick one by price and rating")["agent"]["pending"], "priority")
        self.assertEqual(self.send("Compare the last two, #1 and #3")["agent"]["pending"], "compare")
        self.assertEqual(self.send("比较最后两款")["agent"]["compared"], [2, 3])

    def test_clear_color_without_accepting_the_pending_budget_relaxation(self):
        for i, message in enumerate(("Any color, keep my budget", "不用限制颜色，保留原来的预算")):
            user = f"clear-{i}"
            self.send("Blue backpacks in stock under $76", user)
            result = self.send(message, user)
            self.assertEqual(actions(result), ["refine_search"])
            self.assertNotIn("colors", result["agent"]["filters"])
            self.assertEqual(result["agent"]["filters"]["max_price"], 76)
            self.assertFalse(result["agent"]["filters"]["max_inclusive"])
            self.assertTrue(result["products"])

    def test_an_implicit_product_reply_must_preserve_the_initial_budget(self):
        provider = Mock(return_value=proposal("refine_search", query="watches"))
        with patch.object(agent, "get_planner", return_value=Planner("test", provider, selective=True)):
            self.assertEqual(self.send("under $135")["agent"]["pending"], "product")
            provider.assert_not_called()
            result = self.send("Something to tell time on my wrist")
            provider.assert_called_once()
            self.assertEqual(actions(result), ["refine_search"])
            self.assertEqual(result["agent"]["inferred_article"], "watches")
            self.assertTrue(result["products"])
            self.assertTrue(
                all(p["price"] < 135 and p["subcategory"] == "watches" for p in result["products"])
            )
            names = {tool["function"]["name"] for tool in provider.call_args.args[1]}
            self.assertEqual(names, {"refine_search", "ask_clarification"})

    def test_price_overrides_generic_alternative_and_preserves_the_actual_focus(self):
        self.send("backpacks")
        self.send("details for #3")
        cheaper = self.send("I want a more affordable alternative to that one")
        self.assertEqual(actions(cheaper), ["find_cheaper"])
        self.assertEqual(cheaper["agent"]["steps"][0]["positions"], [3])

    def test_compound_scope_is_resolved_after_search_and_never_clamped(self):
        first = self.send("black backpacks in stock at most $74")
        self.assertEqual(len(first["products"]), 2)
        answer = self.send("Find watches and pick the cheapest of the first and last")
        self.assertEqual(actions(answer), ["search_products", "choose_product"])
        self.assertEqual(answer["agent"]["compared"], [1, 3])
        self.assertEqual(len(answer["products"]), 3)
        narrow = self.send("Find black backpacks in stock below $75 and compare the first three")
        self.assertEqual(actions(narrow), ["search_products", "ask_clarification"])
        self.assertEqual(narrow["agent"]["pending"], "compare")
        self.assertFalse(narrow["agent"]["selected"])

    def test_empty_only_retry_keeps_other_slots_and_commits_once(self):
        with patch.object(agent, "retrieve_products", wraps=agent.retrieve_products) as retrieve:
            answer = self.send("现货蓝色背包，别超过80美元，不要阿迪达斯，没有就试黑色")
            self.assertEqual(actions(answer), ["search_products", "try_alternative"])
            self.assertEqual(answer["agent"]["turn"], 1)
            self.assertEqual(retrieve.call_count, 2)
            for call, color in zip(retrieve.call_args_list, ("blue", "black"), strict=True):
                filters = call.kwargs["constraints"]
                self.assertEqual(filters.colors, {color})
                self.assertEqual(filters.excluded_brands, {"adidas"})
                self.assertEqual(filters.max_price, 80)
                self.assertTrue(filters.in_stock)
            self.assertIn("黑色", answer["response"])
            self.assertEqual(self.send("第一款详情")["products"][0]["id"], answer["products"][0]["id"])
            self.assertEqual(retrieve.call_count, 2)
            self.send("Black backpacks under $80, if none try blue.", "primary")
            self.assertEqual(retrieve.call_count, 3)
            denied = self.send("Blue backpacks under $80, if none don't try black", "decline")
            self.assertEqual(actions(denied), ["search_products"])
            self.assertEqual(denied["agent"]["filters"]["colors"], ["blue"])
            self.assertEqual(retrieve.call_count, 4)

    def test_invalid_prices_ask_before_search_and_keep_context(self):
        for i, amount in enumerate(
            (
                "budget -10",
                "budget €75",
                "最多80.001美元",
                "预算-10美元",
                "under £90",
                "不超过八十美元",
                "under fifty dollars",
            )
        ):
            with self.subTest(amount=amount):
                user = f"malformed-{i}"
                result = self.send(f"black backpacks {amount}", user)
                self.assertEqual(actions(result), ["ask_clarification"])
                self.assertEqual(result["agent"]["pending"], "budget")
                self.assertFalse(result["products"])
                updated = self.send("$74", user)
                self.assertEqual(updated["agent"]["filters"]["subcategories"], ["backpacks"])
                self.assertTrue(all(p["price"] <= 74 for p in updated["products"]))

    def test_serving_rechecks_rows_even_if_retrieval_ignores_the_budget(self):
        rows = [p for p in get_lexical_index().by_id.values() if p["subcategory"] == "backpacks"]
        with patch.object(agent, "retrieve_products", return_value=rows):
            answer = self.send("Black backpacks in stock not over $74")
        self.assertEqual({p["id"] for p in answer["products"]}, {"18162", "2246"})

    def test_router_skips_explicit_work_and_rejects_a_changed_category(self):
        propose = Mock(return_value=proposal("search_products", query="jeans"))
        with patch.object(agent, "get_planner", return_value=Planner("test", propose, selective=True)):
            self.send("找钱包，预算上限是90美元")
            self.send("对比第一款和第三款")
            self.send("选更便宜的")
            self.send("Something cheaper than #1")
            self.send("预算不要超过80美元", "budget-only")
            propose.assert_not_called()
            answer = self.send("想找戴在手腕上用来计时的东西", "implicit")
            propose.assert_called_once()
            self.assertEqual(answer["agent"]["fallback"], "planner")
            self.assertFalse(answer["products"])
            self.assertEqual(answer["agent"]["pending"], "product")
            schemas = {s["function"]["name"]: s["function"] for s in propose.call_args.args[1]}
            self.assertEqual(set(schemas), {"search_products", "ask_clarification"})
            self.assertNotIn(
                "jeans", schemas["search_products"]["parameters"]["properties"]["query"]["enum"]
            )

    def test_retrieval_consensus_short_circuits_inference_and_limits_follow_up(self):
        cards = [p for p in get_lexical_index().by_id.values() if p["subcategory"] == "watches"][:5]
        propose = Mock(side_effect=AssertionError("The leading cards agree"))
        with (
            patch.object(agent, "get_planner", return_value=Planner("test", propose, selective=True)),
            patch.object(agent, "retrieve_products", return_value=cards) as retrieve,
        ):
            answer = self.send("I need something for my wrist to keep track of time")
            self.assertEqual(answer["agent"]["inferred_article"], "watches")
            self.assertEqual(answer["agent"]["filters"], {})
            self.send("In stock only")
            self.assertEqual(retrieve.call_args.kwargs["constraints"].subcategories, {"watches"})
            self.assertEqual(retrieve.call_count, 2)
            propose.assert_not_called()

    def test_mixed_page_requires_agreement_before_narrowing_or_filling(self):
        items = list(get_lexical_index().by_id.values())
        wrist = [p for p in items if p["subcategory"] == "watches"][:5]
        bands = [p for p in items if p["subcategory"] == "bracelet"][:2]
        first = [wrist[0], *bands]
        request = "I'd like something to wear on my wrist"
        for suggested in ("bracelet", "watches", "jeans", None):
            provider = Mock(
                return_value=proposal("search_products", query=suggested)
                if suggested
                else proposal("ask_clarification", field="product")
            )
            with (
                self.subTest(suggested=suggested),
                patch.object(agent, "get_planner", return_value=Planner("test", provider, selective=True)),
                patch.object(agent, "retrieve_products", side_effect=[first, wrist]) as retrieve,
            ):
                answer = self.send(request, f"propose-{suggested}")
                provider.assert_called_once()
                schemas = {
                    tool["function"]["name"]: tool["function"] for tool in provider.call_args.args[1]
                }
                labels = schemas["search_products"]["parameters"]["properties"]["query"]["enum"]
                self.assertEqual(set(labels), {"bracelet", "watches"})
                meta = answer["agent"]
                self.assertEqual(meta["fallback"], "planner" if suggested == "jeans" else None)
                self.assertEqual(meta["turn"], 1)
                self.assertEqual(meta["filters"], {})
                if suggested == "watches":
                    self.assertEqual(meta["inferred_article"], suggested)
                    self.assertEqual(retrieve.call_count, 2)
                    self.assertEqual(retrieve.call_args.kwargs["constraints"].subcategories, {"watches"})
                    self.assertEqual(meta["visible_ids"], [p["id"] for p in wrist[:3]])
                else:
                    self.assertIsNone(meta["inferred_article"])
                    self.assertEqual(retrieve.call_count, 1)
                    self.assertEqual(meta["visible_ids"], [p["id"] for p in first])

    def test_inferred_goal_cannot_replace_explicit_slots_or_fill_with_unrelated_items(self):
        propose = Mock(return_value=proposal("search_products", query="watches"))
        with patch.object(agent, "get_planner", return_value=Planner("test", propose, selective=True)):
            reply = self.send("戴在手腕上看时间的东西，最多80美元。")
            self.assertEqual(reply["agent"]["inferred_article"], "watches")
            self.assertEqual(reply["agent"]["filters"], {"max_price": 80, "max_inclusive": True})
            self.assertFalse(reply["products"])
            self.assertEqual(reply["agent"]["pending"], "relax_budget")
            accepted = self.send("同意")
            self.assertTrue(accepted["products"])
            self.assertEqual({p["subcategory"] for p in accepted["products"]}, {"watches"})
            self.assertIsNone(self.send("换成背包")["agent"]["inferred_article"])
            propose.assert_called_once()

    def test_failure_before_retry_does_not_commit_the_empty_observation(self):
        self.send("Show me jeans")
        before = dialogue.recall("decision")
        with (
            patch.object(agent, "retrieve_products", side_effect=[[], OSError("failed retry")]),
            self.assertRaises(OSError),
        ):
            self.send("Blue backpacks under $80. Otherwise black.")
        self.assertEqual(dialogue.recall("decision"), before)
