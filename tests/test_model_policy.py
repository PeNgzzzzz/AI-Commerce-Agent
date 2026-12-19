"""Causal and safety checks for the model-led serving path, independent of the holdout."""

import hashlib
import json
import os
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
from pydantic import ValidationError

from backend import agent, dialogue, shopping_language
from backend.constraints import Constraints
from backend.dialogue import Conversation, Search
from backend.policy import Plan, Policy, remote_plan, scene
from backend.prices import invalid_budget, normalize_prices, price_bounds
from backend.qwen_policy import HEADS, WEIGHTS, Readout
from eval.eval_agent import agent_client
from eval.policy_examples import samples


def plan(route="new", goal="list", scope="none", **kwargs):
    return Plan.model_validate(
        {
            "route": route,
            "goal": goal,
            "scope": scope,
            "positions": [],
            "article": "",
            "bound": "none",
            "treatment": "literal",
            "ask_if_empty": ["budget", "color", "brand", "stock"],
            **kwargs,
        }
    )


def tools(reply):
    return [row["name"] for row in reply["agent"]["steps"]]


class PlanContractTests(unittest.TestCase):
    def test_inclusive_comparisons_have_an_exclusive_complement_entirely_within_the_price_clause(self):
        amounts = ("$29.75", "USD 29.75", "29.75 dollars")
        directions = (
            ("at or below {}", "min"),
            ("<= {}", "min"),
            ("≤{}", "min"),
            ("less than or equal to {}", "min"),
            ("{} or lower", "min"),
            ("at or above {}", "max"),
            (">= {}", "max"),
            ("≥{}", "max"),
            ("greater than or equal to {}", "max"),
            ("{} and up", "max"),
        )
        for fmt, side in directions:
            for money in amounts:
                phrase = fmt.format(money)
                direct = "min" if side == "max" else "max"
                self.assertEqual(
                    price_bounds(phrase), {f"{direct}_price": 29.75, f"{direct}_inclusive": True}
                )
                for verb in ("skip", "excluding", "filter out", "leaving out"):
                    for subject in ("items", "each one priced", "all those that cost"):
                        query = f"Belts in stock, {verb} {subject} {phrase}"
                        with self.subTest(query=query):
                            self.assertFalse(invalid_budget(query, normalize_prices(query)))
                            self.assertEqual(
                                price_bounds(query),
                                {f"{side}_price": 29.75, f"{side}_inclusive": False},
                            )
        self.assertEqual(
            price_bounds("shoes excluding green, at or above $44"),
            {"min_price": 44, "min_inclusive": True},
        )
        for side, clause in (("min", "及以下"), ("max", "及以上")):
            for verb in ("排除", "去掉", "剔除", "不要"):
                self.assertEqual(
                    price_bounds(f"现货，{verb}单价在38美元{clause}的"),
                    {f"{side}_price": 38, f"{side}_inclusive": False},
                )

    def test_excluding_a_whole_range_cannot_be_bound_as_a_single_budget(self):
        for text in ("Ignore these and skip $21 to $36", "Excluding anything between $23 and $62"):
            self.assertTrue(invalid_budget(text, normalize_prices(text)))
        text = "Remove green, show shoes from $31 to $52"
        self.assertFalse(invalid_budget(text, normalize_prices(text)))

    def test_negation_applies_to_both_ends_of_an_excluded_range(self):
        lows = (("under $41", True), ("below USD 41", True), ("at most $41", False), ("$41 or less", False))
        highs = (
            ("over $79", True),
            ("above 79 dollars", True),
            ("at least $79", False),
            ("$79 and higher", False),
        )
        for prefix in ("Skip", "Rule out all items", "Don't show me anything", "I would pass on"):
            for low, lo in lows:
                for high, hi in highs:
                    for left, right in ((low, high), (high, low)):
                        text = f"{prefix} {left} or anything {right}"
                        with self.subTest(text=text):
                            self.assertEqual(
                                price_bounds(text),
                                {
                                    "min_price": 41,
                                    "min_inclusive": lo,
                                    "max_price": 79,
                                    "max_inclusive": hi,
                                },
                            )
        self.assertEqual(
            price_bounds("avoid items under $39 or blue"), {"min_price": 39, "min_inclusive": True}
        )
        self.assertEqual(
            price_bounds("from 50 to 60 USD"),
            {"min_price": 50, "min_inclusive": True, "max_price": 60, "max_inclusive": True},
        )

    def test_excluding_a_price_interval_takes_the_complement_including_at_the_boundary(self):
        forms = [
            ("under ${}", "skip all items under ${}"),
            ("at most ${}", "exclude the ones priced at most ${}"),
            ("above ${}", "leave out options above ${}"),
            ("at least ${}", "filter out anything costing at least ${}"),
            ("up to ${}", "${} or less is too cheap"),
            ("minimum USD {}", "${} or higher, that's too costly"),
            ("no less than ${}", "omit prices of ${} and above"),
            ("低于{}美元", "低于{}美元的不要"),
            ("超过{}美元", "超过{}美元的略过"),
            ("{}美元以上", "{}美元及以上的都不看"),
            ("{}美元以内", "{}美元及以下的先不考虑"),
        ]
        for allow, exclude in forms:
            for limit in (1, 52.5, 173):
                with self.subTest(allow=allow, exclude=exclude, limit=limit):
                    left = Constraints(**price_bounds(allow.format(limit)))
                    right = Constraints(**price_bounds(exclude.format(limit)))
                    self.assertNotEqual(left, Constraints())
                    self.assertNotEqual(right, Constraints())
                    for price in (limit - 0.01, limit, limit + 0.01):
                        self.assertNotEqual(left.matches({"price": price}), right.matches({"price": price}))

    def test_no_product_ids_prices_or_unsupported_tools_in_plans(self):
        for patch_data in [
            {"id": "i003"},
            {"query": "hacked"},
            {"budget": 900},
            {"goal": "checkout"},
            {"positions": [1]},
            {"route": "edit", "goal": "more"},
            {"route": "current"},
            {"goal": "rating"},
            {"scope": "page"},
            {"treatment": "clear_budget"},
            {"ask_if_empty": ["budget", "budget"]},
            {"ask_if_empty": ["category"]},
            {"goal": "price", "scope": "positions", "positions": [0, 3]},
            {"goal": "price", "scope": "positions", "positions": [1, 1]},
            {"goal": "price", "scope": "positions", "positions": [1, 2, 3, 4]},
            {"goal": "price", "scope": "positions", "positions": ["1", 2]},
            {"goal": "similar", "route": "current", "article": "socks", "scope": "focus"},
        ]:
            with self.subTest(patch_data=patch_data), self.assertRaises(ValidationError):
                plan(**patch_data)

    def test_single_native_call_observes_the_actual_list_without_local_recommendations(self):
        client = Mock()
        request = client.with_options.return_value.chat.completions.create
        payload = plan("current", "price", "positions", positions=[2, 1])
        call = SimpleNamespace(
            id="call",
            type="function",
            function=SimpleNamespace(name="plan_shopping", arguments=payload.model_dump_json()),
        )
        request.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(tool_calls=[call]))]
        )
        state = Conversation(
            search=Search(),
            compared=(2, 1),
            visible=({"name": "Bag A", "price": 19}, {"name": "Bag B", "price": 16}),
        )
        self.assertEqual(remote_plan(client, state, "我就挑省钱的", {"backpacks"}), payload)
        args = request.call_args.kwargs
        self.assertEqual([t["function"]["name"] for t in args["tools"]], ["plan_shopping"])
        schema = args["tools"][0]["function"]["parameters"]
        self.assertEqual(set(schema["properties"]), set(schema["required"]))
        self.assertFalse(schema["additionalProperties"])
        self.assertTrue(args["tools"][0]["function"]["strict"])
        self.assertFalse(args["parallel_tool_calls"])
        self.assertFalse(args["store"])
        observed = json.loads(args["messages"][-1]["content"])
        self.assertEqual(observed["state"]["items"][1]["price"], 16)
        self.assertEqual(observed["state"]["compared"], [2, 1])
        self.assertEqual(set(observed), {"request", "state", "photo"})
        for name, arguments in (("search_products", "{}"), ("plan_shopping", '{"route":"current"}')):
            call.function = SimpleNamespace(name=name, arguments=arguments)
            with self.assertRaises(ValueError):
                remote_plan(client, state, "request", {"backpacks"})

    def test_backbone_readout_matches_the_training_curriculum(self):
        rows = list(samples())
        data = json.dumps([vars(row) for row in rows], sort_keys=True).encode()
        self.assertEqual(len({(row.state, row.message) for row in rows}), len(rows))
        with np.load(WEIGHTS, allow_pickle=False) as checkpoint:
            self.assertEqual(hashlib.sha256(data).hexdigest(), checkpoint["training_sha256"].item())
        readout = Readout()
        self.assertEqual(set(readout.heads), set(HEADS))
        for key, (labels, weight) in readout.heads.items():
            self.assertEqual(set(labels), {getattr(row, key) for row in rows} - {""})
            self.assertEqual(weight.shape, (readout.center.size + 1, len(labels)))
            self.assertTrue(np.isfinite(weight).all())
        self.assertTrue((readout.scale > 0).all())

    def test_config_selects_model_contract_for_both_providers(self):
        with (
            patch.object(agent.settings, "planner_routing", "model"),
            patch.object(agent.settings, "local_planner", "qwen"),
        ):
            for mock, expected in [(True, "qwen"), (False, "openai")]:
                with patch.object(agent.settings, "use_mock_openai", mock):
                    self.assertIsInstance(agent.get_planner(), Policy)
                    self.assertEqual(agent.get_planner().name, expected)
        with (
            patch.object(agent.settings, "use_mock_openai", True),
            patch.object(agent.settings, "local_planner", "rules"),
        ):
            self.assertIsNone(agent.get_planner())

    def test_identical_text_context_can_expose_different_open_questions(self):
        self.assertEqual(scene(Conversation(pending="cheaper")), "need_cheaper")
        self.assertEqual(scene(Conversation(pending="details")), "need_details")
        self.assertEqual(scene(Conversation(pending="compare")), "need_compare")
        self.assertEqual(scene(Conversation(pending="relax_budget")), "permission")


class ExecutionTests(unittest.TestCase):
    def setUp(self):
        self.decide = Mock(return_value=plan())
        self.client = self.enterContext(
            agent_client("lexical", personalize=False, planner=Policy("test", self.decide))
        )
        for name in (
            "local_action",
            "available_tools",
            "validate_plan",
            "needs_interpretation",
            "ground_search",
        ):
            self.enterContext(patch.object(agent, name, side_effect=AssertionError(name)))
        self.enterContext(
            patch.object(shopping_language, "parse_choice", side_effect=AssertionError("rule choice"))
        )

    def chat(self, text, user="model"):
        res = self.client.post("/chat", headers={"X-Session-Id": user}, json={"message": text})
        res.raise_for_status()
        return res.json()

    def test_intervening_only_on_plan_changes_winner_and_scope(self):
        selected = []
        for criterion in ("price", "rating"):
            self.decide.return_value = plan()
            cards = self.chat("wallets", criterion)["products"]
            self.decide.return_value = plan("current", criterion, "page")
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("second search")):
                response = self.chat("Make a recommendation", criterion)
            self.assertEqual(tools(response), ["choose_product"])
            positions = response["agent"]["compared"]
            self.assertEqual(positions, [1, 2, 3])
            self.assertEqual(response["agent"]["plan"]["goal"], criterion)
            self.assertEqual(response["agent"]["planner"], "test")
            best = min if criterion == "price" else max
            self.assertEqual(
                response["agent"]["focus"], best(positions, key=lambda n: cards[n - 1][criterion])
            )
            selected.append(response["agent"]["focus"])
        self.assertNotEqual(*selected)
        self.decide.return_value = plan("current", "rating", "outer")
        self.assertEqual(self.chat("Make a recommendation", "rating")["agent"]["compared"], [1, 3])
        self.decide.return_value = plan("current", "unsure", "previous")
        answer = self.chat("Make a recommendation", "rating")
        self.assertEqual(answer["agent"]["pending"], "priority")
        self.assertEqual(answer["agent"]["compared"], [1, 3])

    def test_compound_search_uses_one_plan_and_live_card_order(self):
        self.decide.return_value = plan("new", "rating", "last_two")
        response = self.chat("Show belts. Compare the last two by reviews")
        self.assertEqual(tools(response), ["search_products", "choose_product"])
        self.decide.assert_called_once()
        self.assertEqual(response["agent"]["compared"], [2, 3])
        self.assertEqual(len(response["products"]), 3)
        self.decide.return_value = plan("current", "more")
        self.assertEqual(tools(self.chat("continue")), ["show_more"])
        self.assertEqual(self.decide.call_count, 2)
        self.decide.return_value = plan("current", "cheaper", "first")
        self.assertEqual(tools(self.chat("Try a less costly one than the first")), ["find_cheaper"])
        self.assertEqual(self.decide.call_count, 3)

    def test_review_controls_whether_the_same_pair_is_compared_again(self):
        from backend.embeddings import load_catalog
        from eval.context_policy_report import ProgramExpected

        catalog = {str(p["id"]): p for p in load_catalog()}
        results = []
        for review in ("none", "compare"):
            self.decide.return_value = plan()
            initial = self.chat("wallets", review)
            self.decide.return_value = plan("current", "compare", "mentioned")
            pair = self.chat("Compare #3 to #1.", review)
            self.decide.return_value = plan("current", "price", "pair", review=review)
            result = self.chat("Pick the cheaper of that pair.", review)
            results.append(result)
            self.assertEqual(result["agent"]["compared"], [3, 1])
            oracle = ProgramExpected()
            oracle.score(
                {"tools": "search_products", "filters": {"subcategories": ["wallets"]}}, initial, catalog
            )
            oracle.score({"tools": "compare_products", "select": [3, 1]}, pair, catalog)
            for repeat in (False, True):
                expected = {
                    "tools": ("compare_products " if repeat else "") + "choose_product",
                    "priority": "price",
                    "among": [3, 1],
                }
                checks = oracle.score(expected, result, catalog)["checks"]
                self.assertEqual(all(checks.values()), repeat == (review == "compare"), checks)
        self.assertEqual(results[0]["agent"]["focus"], results[1]["agent"]["focus"])
        self.assertEqual(self.decide.call_count, 6)

    def test_invalid_indices_ask_and_repair_without_picking_a_different_card(self):
        initial = self.chat("belts")["agent"]["visible_ids"]
        for proposal, text in [
            (plan("current", "rating", "positions", positions=[1, 9]), "choose among those"),
            (plan("current", "rating", "page"), "choose from #2 and #3"),
            (plan("current", "rating", "positions", positions=[2, 1]), "compare #1 and #2"),
            (plan("current", "rating", "page"), "include #19"),
            (plan("current", "rating", "page"), "choose from the first two"),
        ]:
            self.decide.return_value = proposal
            answer = self.chat(text)
            self.assertEqual(answer["agent"]["pending"], "compare")
            self.assertEqual(answer["agent"]["visible_ids"], initial)
            self.assertEqual(answer["products"], [])
        self.decide.return_value = plan("current", "repeat", "mentioned")
        repaired = self.chat("Sorry, #3 and #2")
        self.assertEqual(repaired["agent"]["steps"][0]["priority"], "rating")
        self.assertEqual(repaired["agent"]["compared"], [3, 2])

    def test_invalid_proposals_or_unavailable_model_never_trigger_local_decisions(self):
        self.chat("wallets under $90")
        before = dialogue.recall("model")
        for error in (TimeoutError(), RuntimeError("model unavailable"), ValueError("invalid JSON"), None):
            self.decide.side_effect = error
            self.decide.return_value = {"route": "new", "goal": "list", "budget": 1000}
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("unexpected search")):
                response = self.chat("New search for red bags")
            self.assertEqual(response["agent"]["fallback"], "policy")
            self.assertEqual(response["agent"]["visible_ids"], [str(p["id"]) for p in before.visible])
            self.assertEqual(tools(response), ["ask_clarification"])
            self.assertEqual(response["agent"]["turn"], before.turn)
            self.assertEqual(dialogue.recall("model"), before)

    def test_price_checks_precede_service_and_survive_wrong_comparator(self):
        self.decide.return_value = plan(bound="ge")
        for i, words in enumerate(("€90", "$32.555", "under $90 and $110", "over -60", "-$70", "£100")):
            with (
                self.subTest(words=words),
                patch.object(agent, "retrieve_products", side_effect=AssertionError("search")),
            ):
                result = self.chat(f"Show belts {words}", f"malformed-{i}")
                self.assertEqual(result["agent"]["pending"], "budget")
                self.assertNotIn("max_price", result["agent"]["filters"])
                self.assertNotIn("min_price", result["agent"]["filters"])
        for i, words in enumerate(("$90 max", "90美元封顶", "at most $90, $90 is fine")):
            result = self.chat(f"belts {words}", f"limit-{i}")
            self.assertEqual(result["agent"]["filters"]["max_price"], 90)
            self.assertTrue(result["products"])
            self.assertTrue(all(p["price"] <= 90 for p in result["products"]))

    def test_unresolved_price_polarity_cannot_be_rescued_by_a_predicted_operator(self):
        for i, query in enumerate(
            (
                "The total price of the boots shouldn't ever creep above $87",
                "Skip any batch of socks priced at most $17",
                "只要衬衫，69美元及以上的麻烦排除",
                "手表，90美元以下的我自己不想考虑",
            )
        ):
            with (
                self.subTest(query=query),
                patch.object(agent, "retrieve_products", side_effect=AssertionError("search")),
            ):
                self.decide.return_value = plan(bound="ge")
                response = self.chat(query, f"unclear-{i}")
                self.assertEqual(response["agent"]["pending"], "budget")
                self.assertFalse(response["products"])

    def test_new_topic_with_unresolved_price_reference_cannot_silently_drop_a_limit(self):
        self.decide.return_value = plan()
        original = self.chat("Find dark shoes under $102")["agent"]
        self.assertEqual(original["filters"]["max_price"], 102)
        for query in ("Switch to shirts with the price conditions we discussed", "衬衫也参考前面的价位"):
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("search")):
                response = self.chat(query)
            self.assertEqual(response["agent"]["pending"], "budget")
            self.assertEqual(response["agent"]["filters"], original["filters"])
            self.assertFalse(response["products"])
        self.decide.return_value = plan(treatment="carry_budget")
        carried = self.chat("For shirts use the price conditions we discussed")
        self.assertEqual(carried["agent"]["filters"]["max_price"], 102)
        self.assertTrue(carried["products"])

    def test_ranked_prices_and_an_unresolved_budget_reference_are_distinct(self):
        for i, message in enumerate(
            (
                "Switch to jeans. Which of the first two would cost us least?",
                "改看牛仔裤，前两件里挑价格更低的。",
            )
        ):
            user = f"ranking-{i}"
            self.decide.return_value = plan()
            self.chat("Wallets under $80", user)
            self.decide.return_value = plan(goal="price", scope="first_two", treatment="redirect")
            response = self.chat(message, user)["agent"]
            self.assertEqual(
                [step["name"] for step in response["steps"]], ["search_products", "choose_product"]
            )
            self.assertEqual(response["filters"], {"subcategories": ["jeans"]})

        self.decide.return_value = plan()
        original = self.chat("Wallets under $80")["agent"]["filters"]
        self.decide.return_value = plan(goal="price", scope="first_two", treatment="redirect")
        for message in (
            "Search for jeans with the old spending limit. Which of the first two would cost less?",
            "Find jeans. Do the first two cost less than I said earlier?",
            "See jeans. Which would cost me less?",
            "改搜牛仔裤，参考之前的预算，前两件里挑价格更低的。",
        ):
            with (
                self.subTest(message=message),
                patch.object(agent, "retrieve_products", side_effect=AssertionError("unbounded")),
            ):
                response = self.chat(message)["agent"]
                self.assertEqual(response["pending"], "budget")
                self.assertEqual(response["filters"], original)

    def test_an_unverified_operator_can_never_create_a_bound(self):
        for op in ("le", "lt", "ge", "gt", "none"):
            self.decide.return_value = plan(bound=op)
            for i, amount in enumerate(
                ("at roughly $60", "$60, still thinking", "60 pounds", "约60美元", "预算-5.50美元")
            ):
                with self.subTest(amount=amount, op=op):
                    result = self.chat(f"wallets {amount}", f"ambiguous-{op}-{i}")
                    self.assertEqual(result["agent"]["pending"], "budget")
                    self.assertFalse(result["products"])
        self.decide.return_value = plan(bound="ge")
        inconsistent = self.chat("wallets, $95 is my absolute maximum", "direction")
        self.assertEqual(inconsistent["agent"]["pending"], "budget")
        self.decide.return_value = plan(bound="le")
        consistent = self.chat("wallets, $95 is my absolute maximum", "matching")
        self.assertEqual(consistent["agent"]["filters"]["max_price"], 95)
        self.assertTrue(consistent["products"])

    def test_cannot_reset_or_bypass_price_via_page_or_inspection(self):
        self.chat("wallets under $99")
        for proposal, text in [
            (plan(), "wallets"),
            (plan(), "more please"),
            (plan("current", "more"), "under $2 please"),
            (plan("current", "price", "page"), "cheapest one under $2"),
        ]:
            self.decide.return_value = proposal
            result = self.chat(text)
            self.assertEqual(tools(result), ["ask_clarification"])
            self.assertFalse(result["products"])
            self.assertEqual(result["agent"]["filters"]["max_price"], 99)

    def test_model_can_request_a_backup_but_cannot_invent_one_or_override_an_exclusion(self):
        self.decide.return_value = plan(treatment="backup")
        result = self.chat("Blue backpacks in stock under $80, failing that black")
        self.assertEqual(tools(result), ["search_products", "try_alternative"])
        self.assertEqual([s["status"] for s in result["agent"]["steps"]], ["empty", "ok"])
        self.assertTrue(all(p["price"] < 80 and p["color"].lower() == "black" for p in result["products"]))
        denied = self.chat("Blue backpacks under $80, not black", "exclude")
        self.assertEqual(tools(denied), ["search_products"])
        self.assertFalse(denied["products"])
        direct = self.chat("Black backpacks under $80. Blue if necessary", "primary")
        self.assertEqual(tools(direct), ["search_products"])

    def test_a_rejection_cannot_be_reused_on_an_unrelated_slot(self):
        self.decide.return_value = plan(treatment="exclude_color")
        for i, phrase in enumerate(
            (
                "Blue jeans in stock below $95 excluding Nike",
                "Blue jeans up to $95, not a jacket",
                "Blue jeans excluding Adidas, under $95, not shorts",
            )
        ):
            reply = self.chat(phrase, f"bound-slot-{i}")
            self.assertEqual(reply["agent"]["filters"]["colors"], ["blue"])
            self.assertTrue(reply["products"])
            self.assertTrue(all(p["color"] == "Blue" for p in reply["products"]))

    def test_unresolved_exclusion_across_a_comma_requests_clarification(self):
        for i, phrase in enumerate(
            (
                "Gloves, skip the low price tier, meaning pairs below $52",
                "蓝色衬衫，30到69美元，排除其中一部分",
            )
        ):
            reply = self.chat(phrase, f"budget-scope-{i}")
            self.assertEqual(reply["agent"]["pending"], "budget")
            self.assertFalse(reply["products"])

    def test_trailing_rejection_does_not_bind_the_opposite_price_limit(self):
        for i, suffix in enumerate(("leave them out", "filter those products out", "rule these out")):
            self.decide.return_value = plan(bound="ge")
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("unexpected search")):
                response = self.chat(f"Find ties. If they cost more than $53, {suffix}.", f"tail-{i}")
            self.assertEqual(response["agent"]["pending"], "budget")
            self.assertFalse(response["products"])

    def test_unanswered_price_question_cannot_be_treated_as_no_limit(self):
        asked = self.chat("Find white shirts below €85")
        self.assertEqual(asked["agent"]["pending"], "budget")
        for route, words in (
            ("edit", "我不愿意多掏钱"),
            ("new", "Find white shirts"),
            ("edit", "Should I remove the budget?"),
            ("edit", "Do not drop the price cap"),
            ("edit", "only in stock"),
        ):
            self.decide.return_value = plan(route)
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("unpriced search")):
                question = self.chat(words)
            self.assertEqual(question["agent"]["pending"], "budget")
            self.assertEqual(question["agent"]["filters"], asked["agent"]["filters"])
            self.assertFalse(question["products"])
        result = self.chat("under $90")
        self.assertTrue(result["products"])
        self.assertTrue(all(p["price"] < 90 and p["color"] == "White" for p in result["products"]))

    def test_unresolved_price_allows_explicit_removal_or_an_unrelated_search(self):
        for session, words, route in (
            ("new-topic", "Look up sandals", "new"),
            ("release", "Remove the budget", "edit"),
        ):
            self.decide.return_value = plan()
            self.assertEqual(self.chat("Wallets below €70", session)["agent"]["pending"], "budget")
            self.decide.return_value = plan(route)
            reply = self.chat(words, session)
            self.assertTrue(reply["products"])
            self.assertEqual(
                reply["agent"]["filters"]["subcategories"], ["sandals" if route == "new" else "wallets"]
            )

    def test_model_orders_feasible_questions_without_changing_any_filters(self):
        for first in ("color", "budget"):
            self.decide.return_value = plan(ask_if_empty=[first])
            result = self.chat("Blue backpacks in stock under $80", first)
            self.assertEqual(result["agent"]["pending"], "relax_" + first)
            self.assertFalse(result["products"])
            self.assertEqual(result["agent"]["filters"]["max_price"], 80)
        self.decide.return_value = plan(ask_if_empty=["stock"])
        result = self.chat("Wallets below $2", "invalid")
        self.assertIsNone(result["agent"]["pending"])
        self.assertEqual(result["agent"]["filters"]["max_price"], 2)

    def test_unclear_permission_does_not_remove_filter(self):
        result = self.chat("wallets under $5")
        self.assertEqual(result["agent"]["pending"], "relax_budget")
        for text in ("Maybe?", "Would that remove my budget?", "我说可以就不限制价格了吗？"):
            result = self.chat(text)
            self.assertFalse(result["products"])
            self.assertEqual(result["agent"]["pending"], "relax_budget")
            self.assertEqual(result["agent"]["filters"]["max_price"], 5)
        self.decide.reset_mock()
        self.assertTrue(self.chat("Yes")["products"])
        self.decide.assert_not_called()

    def test_catalog_type_and_permissions_are_validated(self):
        self.decide.return_value = plan(article="not_in_catalog")
        self.assertEqual(self.chat("Find an accessory for the trip")["agent"]["pending"], "product")
        self.decide.return_value = plan(article="watches")
        result = self.chat("I need a device for checking the hour", "indirect")
        self.assertEqual(result["agent"]["inferred_article"], "watches")
        self.assertEqual({p["subcategory"] for p in result["products"]}, {"watches"})
        self.assertNotIn("article", result["agent"]["plan"])
        self.decide.reset_mock()
        self.assertEqual(tools(self.chat("Add the first one to my cart")), ["read_only"])
        self.assertEqual(tools(self.chat("start over")), ["start_over"])
        self.decide.assert_not_called()


@unittest.skipUnless(
    os.getenv("RUN_QWEN_INTEGRATION"), "make test-policy requires the pinned Qwen checkpoint"
)
class OfflineModelTests(unittest.TestCase):
    def test_only_the_origin_of_the_budget_changes(self):
        examples = Path(__file__).parents[1] / "eval/boundary_development.json"
        with (
            agent_client("lexical", personalize=False) as client,
            patch.object(agent.settings, "planner_routing", "model"),
            patch.object(agent.settings, "local_planner", "qwen"),
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("legacy policy")),
        ):
            for language, (first, second, active, saved) in enumerate(
                json.loads(examples.read_bytes())[-2:]
            ):
                for text, limit, source in ((active, 75, ""), (saved, 88, "saved")):
                    with self.subTest(text=text):
                        header = {"X-Session-Id": f"price-source-{language}-{limit}"}
                        for message in (first, second, text):
                            response = client.post("/chat", headers=header, json={"message": message})
                            response.raise_for_status()
                            reply = response.json()
                            data = reply["agent"]
                            self.assertEqual((data["planner"], data["fallback"]), ("qwen", None))
                        self.assertEqual(tools(reply), ["search_products"])
                        self.assertEqual(data["plan"]["treatment"], "carry_budget")
                        self.assertEqual(data["plan"].get("source", ""), source)
                        self.assertEqual(
                            data["filters"],
                            {"subcategories": ["ring"], "max_price": limit, "max_inclusive": True},
                        )
                        self.assertTrue(reply["products"])
                        self.assertTrue(all(p["price"] <= limit for p in reply["products"]))

    @staticmethod
    def examples():
        return json.loads((Path(__file__).parents[1] / "eval/transition_development.json").read_bytes())

    def test_requested_card_order_on_this_or_the_next_page(self):
        cases = self.examples()
        with (
            agent_client("lexical", personalize=False) as client,
            patch.object(agent.settings, "planner_routing", "model"),
            patch.object(agent.settings, "local_planner", "qwen"),
            patch.object(agent, "local_action", side_effect=AssertionError("legacy policy")),
        ):
            for language, (start, here, advance) in enumerate(cases[:2]):
                for paged, text in enumerate((here, advance)):
                    with self.subTest(text=text):
                        header = {"X-Session-Id": f"location-{language}-{paged}"}
                        responses = []
                        for message in (start, text):
                            reply = client.post("/chat", headers=header, json={"message": message})
                            reply.raise_for_status()
                            data = reply.json()
                            self.assertEqual(data["agent"]["planner"], "qwen")
                            self.assertIsNone(data["agent"]["fallback"])
                            responses.append(data)
                        initial, outcome = responses
                        self.assertEqual(tools(outcome), ["show_more"] * paged + ["compare_products"])
                        self.assertEqual(outcome["agent"]["compared"], [3, 1])
                        pages = [{product["id"] for product in r["products"]} for r in (initial, outcome)]
                        self.assertEqual(pages[0].isdisjoint(pages[1]), bool(paged))

    def test_changing_one_of_three_categories_and_restoring_or_resetting_it(self):
        # Same name order for every probe. Each target has one return and one fresh search.
        setups, endings = self.examples()[-4:-2], self.examples()[-2:]
        expected = (("belts", 112), ("watches", 170), ("wallets", 105))
        with (
            agent_client("lexical", personalize=False) as client,
            patch.object(agent.settings, "planner_routing", "model"),
            patch.object(agent.settings, "local_planner", "qwen"),
            patch.object(agent, "local_action", side_effect=AssertionError("legacy policy")),
        ):
            for lang in (0, 1):
                for i, (category, budget) in enumerate(expected):
                    for reset in (0, 1):
                        text = endings[lang][2 * i + reset]
                        with self.subTest(text=text):
                            header = {"X-Session-Id": f"category-{lang}-{i}-{reset}"}
                            for message in [*setups[lang], text]:
                                reply = client.post("/chat", headers=header, json={"message": message})
                                reply.raise_for_status()
                                data = reply.json()
                                self.assertEqual(data["agent"]["planner"], "qwen")
                                self.assertIsNone(data["agent"]["fallback"])
                                self.assertEqual(tools(data), ["search_products"])
                            self.assertEqual(
                                data["agent"]["filters"],
                                {
                                    "subcategories": [category],
                                    "max_price": 190 if reset else budget,
                                    "max_inclusive": bool(reset),
                                    **({} if reset else {"in_stock": True}),
                                },
                            )

    def test_reference_to_a_comparison_and_a_request_to_repeat_it(self):
        with (
            agent_client("lexical", personalize=False) as client,
            patch.object(agent.settings, "planner_routing", "model"),
            patch.object(agent.settings, "local_planner", "qwen"),
            patch.object(agent, "local_action", side_effect=AssertionError("legacy policy")),
        ):
            for message, repeat in (
                ("对比表里那两个，哪个比较省钱？给我选那个。", False),
                ("上次做过对比的两件再做一次对比，你推荐便宜的吧。", True),
                ("Of those compared, choose the cheaper one.", False),
                ("Compare those again and choose the cheaper one.", True),
            ):
                with self.subTest(message=message):
                    header = {"X-Session-Id": f"prior-comparison-{int(repeat)}-{int(message.isascii())}"}
                    replies = []
                    for text in ("Show me wallets", "Compare #2 and #3.", message):
                        response = client.post("/chat", headers=header, json={"message": text})
                        response.raise_for_status()
                        result = response.json()
                        self.assertEqual(result["agent"]["planner"], "qwen")
                        self.assertIsNone(result["agent"]["fallback"])
                        replies.append(result)
                    search, pair, decision = replies
                    self.assertEqual(tools(pair), ["compare_products"])
                    self.assertEqual(pair["agent"]["compared"], [2, 3])
                    self.assertEqual(
                        tools(decision), ["compare_products"] * int(repeat) + ["choose_product"]
                    )
                    self.assertEqual(decision["agent"]["compared"], [2, 3])
                    expected = min((2, 3), key=lambda i: search["products"][i - 1]["price"])
                    self.assertEqual(decision["agent"]["selected"], [expected])

    def test_deployed_backend_uses_local_forward_including_followups(self):
        with (
            agent_client("lexical") as client,
            patch.object(agent.settings, "planner_routing", "model"),
            patch.object(agent.settings, "local_planner", "qwen"),
            patch.object(agent, "local_action", side_effect=AssertionError("legacy policy")),
        ):
            for message, action in [
                ("Show me wallets", "search_products"),
                ("Which of these three costs the least?", "choose_product"),
            ]:
                reply = client.post("/chat", headers={"X-Session-Id": "real"}, json={"message": message})
                reply.raise_for_status()
                observed = reply.json()
                self.assertEqual(observed["agent"]["planner"], "qwen")
                self.assertIsNone(observed["agent"]["fallback"])
                self.assertEqual(tools(observed), [action])
            self.assertEqual(observed["agent"]["plan"]["goal"], "price")
            self.assertEqual(observed["agent"]["selected"], [3])
            page = observed["agent"]["visible_ids"]
            reply = client.post(
                "/chat", headers={"X-Session-Id": "real"}, json={"message": "Which has the highest rating?"}
            )
            reply.raise_for_status()
            reranked = reply.json()
            self.assertEqual(tools(reranked), ["choose_product"])
            self.assertEqual(reranked["agent"]["visible_ids"], page)
            self.assertEqual(reranked["agent"]["plan"]["goal"], "rating")
            self.assertEqual(reranked["agent"]["compared"], [1, 2, 3])
            self.assertIsNone(reranked["agent"]["fallback"])
