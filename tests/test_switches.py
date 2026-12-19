"""Test the independent votes about where to search and what should transfer."""

import os
import unittest
from copy import deepcopy
from dataclasses import replace

from backend import ordinal, review
from backend.constraints import Constraints
from backend.context_policy import named_spans
from backend.dialogue import Conversation, Search, Topic, merge_filters
from backend.plan_execution import bind_filters
from backend.policy import Plan
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request


def parse(text):
    return Request.parse(text, get_lexical_index().vocabulary, 3, interpret=False)


def bind(text):
    plan = Plan(
        route="new",
        goal="list",
        scope="none",
        positions=[],
        article="",
        bound="none",
        treatment="literal",
        ask_if_empty=[],
    )
    return bind_filters(plan, parse(text), Conversation(), get_lexical_index().vocabulary)


def action(page, lead=10):
    return review.Evidence({}, {}, {p: lead if page == p else 0 for p in review.LOCATIONS}, {})


class SwitchTests(unittest.TestCase):
    def resolve(
        self,
        text,
        treatment="recall",
        role="fresh",
        lead=10,
        price="literal",
        place="redirect",
        route="new",
    ):
        scores = {"route": {route: 2}, "treatment": {"literal": 1, treatment: 12}, "source": {"saved": 1}}
        old = deepcopy(scores)
        source = {n: 12 if price == n else 0 for n in ordinal.SOURCES}
        pointer = ordinal.Evidence({}, {}, [], source)
        selected = review.switch_search(
            scores, treatment, (role, lead), pointer, action(place), parse(text), 3
        )
        if selected == treatment:
            self.assertEqual(old, scores)
        else:
            if treatment in scores["treatment"]:
                self.assertEqual(scores["treatment"][selected], 12 + lead)
                self.assertEqual(scores["treatment"][treatment], 12)
            else:
                self.assertEqual(scores["treatment"][selected], 12)
            self.assertNotIn("source", scores)
            self.assertEqual(old["route"], scores["route"])
        return selected

    def test_reset_needs_both_grounded_ceiling_and_model_agreement(self):
        for s in ("Hats. It's a separate search up to $46.", "单独看袜子，最多给到46美元。"):
            self.assertEqual(self.resolve(s), "literal")
            for veto in (
                {"role": "restore"},
                {"role": "other"},
                {"role": "current"},
                {"lead": 2.999},
                {"price": "saved"},
                {"place": "recall"},
                {"route": "edit"},
            ):
                self.assertEqual(self.resolve(s, **veto), "recall")
            for op in ("carry_budget_color", "carry_brand", "carry_color"):
                self.assertEqual(self.resolve(s, treatment=op), op)
        for s in (
            "Find hats again.",
            "Hats from €46.",
            "Hats $46 off.",
            "Set a floor of $46 for hats.",
            "Hats or belts up to $46.",
            "Hats with the same color, up to $46.",
            "Find the hats up to $46 with the same budget.",
            "Over $46.",
            "Hats below $46, excluding socks.",
        ):
            with self.subTest(s=s):
                self.assertEqual(self.resolve(s), "recall")

    def test_restoring_the_named_category_needs_agreement_on_the_entire_search(self):
        options = {"role": "restore", "place": "recall", "price": "recall", "treatment": "carry_filters"}
        for t in ("Repeat the old search for gloves in full.", "恢复围巾当时的搜索，全部条件照旧。"):
            self.assertEqual(self.resolve(t, **options), "recall")
            for change in ({"role": "other"}, {"price": "current"}, {"place": "other"}, {"lead": 1}):
                self.assertEqual(self.resolve(t, **(options | change)), "carry_filters")
            self.assertEqual(self.resolve(t, **(options | {"treatment": "carry_budget"})), "carry_budget")

    def test_revised_price_can_preserve_the_named_search(self):
        text = "Use my earlier jacket filters with the maximum changed to $91."
        for treatment in ("literal", "carry_budget", "carry_filters"):
            self.assertEqual(
                self.resolve(text, treatment=treatment, role="restore", place="other"), "recall"
            )
        for veto in (
            {"lead": 5.99},
            {"role": "other"},
            {"price": "current"},
            {"price": "saved"},
            {"place": "redirect"},
            {"route": "edit"},
        ):
            with self.subTest(veto=veto):
                options = {"role": "restore", "place": "other"} | veto
                self.assertEqual(self.resolve(text, treatment="literal", **options), "literal")
        self.assertEqual(
            self.resolve(text, treatment="literal", role="restore", lead=3.5, place="recall"), "recall"
        )
        for line in (
            "Find jackets.",
            "Earlier jackets from $91.",
            "Jackets or ties up to $91.",
            "Jackets, same brand, up to $91.",
        ):
            with self.subTest(line=line):
                self.assertEqual(
                    self.resolve(line, treatment="literal", role="restore", place="other"), "literal"
                )

    def test_revised_budget_binds_only_the_stored_filters_and_new_amount(self):
        text = "Use my earlier jacket filters with the maximum changed to $91."
        plan = Plan(
            route="new",
            goal="list",
            scope="none",
            positions=[],
            article="",
            bound="none",
            treatment="recall",
            ask_if_empty=[],
        )
        live = Search(
            filters=Constraints(
                subcategories=frozenset({"socks"}), max_price=36, colors=frozenset({"blue"})
            )
        )
        saved = Topic(
            Constraints(
                subcategories=frozenset({"jackets"}),
                max_price=129,
                in_stock=True,
                colors=frozenset({"red"}),
            )
        )
        current = Conversation(search=live, topics=(saved,))
        v = get_lexical_index().vocabulary
        for topic in (
            saved,
            replace(saved, filters=replace(saved.filters, max_price=None), budget_pending=True),
        ):
            request = bind_filters(plan, parse(text), replace(current, topics=(topic,)), v)
            self.assertFalse(request.missing_topic or request.invalid_budget)
            self.assertEqual(
                merge_filters(request.source_filters, request.changes, request.clear),
                replace(saved.filters, max_price=91),
            )
        self.assertTrue(bind_filters(plan, parse(text), replace(current, topics=()), v).missing_topic)

    def test_a_single_vote_cannot_move_card_positions_to_another_page(self):
        for evidence in (
            action("current", 1),
            action("next", 2.9),
            action("history", 1),
            action("pair", 2),
        ):
            self.assertIs(review.switch_page(evidence, ("next", 12), 3), evidence)
        for name in ("current", "next"):
            evidence = action(name, 3)
            self.assertGreater(
                review.switch_page(evidence, (name, 6), 3).location[name], evidence.location[name]
            )
            self.assertEqual(evidence.location[name], 3)
        evidence = action("next", 2)
        self.assertEqual(
            ordinal.winner(review.switch_page(evidence, ("current", 8), 3).location)[0], "current"
        )

    def test_a_page_vote_only_resolves_weak_page_location_evidence(self):
        weak = action("next", lead=1)
        updated = review.switch_page(weak, ("current", 9), 3)
        self.assertEqual(ordinal.winner(updated.location)[0], "current")
        self.assertEqual(weak, action("next", lead=1))
        self.assertEqual(weak.goals, updated.goals)
        for vote in (("fresh", 15), ("current", 5), ("other", 9), None):
            self.assertIs(review.switch_page(weak, vote, 3), weak)
        for first in (action("next"), action("history", 1), action("pair", 1)):
            self.assertIs(review.switch_page(first, ("current", 15), 3), first)


class LiteralConstraintTests(unittest.TestCase):
    def test_limit_belongs_to_the_purchase(self):
        for text in (
            "I'm setting aside $71 for these coats.",
            "We're putting aside $71 for this item.",
            "I have $71 for that purchase. Which are available?",
            "I'd like gloves with $71 as the maximum I could spend per item.",
            "I can allow as much as $71 for these.",
            "Increase the amount I can spend to $71.",
            "Please adjust what we can pay on these to $71.",
            "预算再看看，限额改为71美元。",
            "找些裤子，预算用71美元。",
            "这次的预算缩减到71美元，还是要现货。",
            "我准备拿71美元买袜子。",
            "麻烦将限价替换为71美金。",
            "这一笔预留了71美元，别超了。",
        ):
            with self.subTest(text=text):
                result = bind(text)
                self.assertFalse(result.invalid_budget)
                self.assertEqual((result.changes.max_price, result.changes.max_inclusive), (71, True))
        for text in (
            "I am setting aside $71 more.",
            "We can allow as much as $71 extra for this.",
            "我打算拿71美元买礼品卡。",
            "我原计划用71美元买了衣服。",
            "I have $71 for this order total.",
            "We have $71 for this gift card.",
            "I'm setting aside $71 for delivery.",
            "I'm not setting aside $71 for shoes.",
            "I have $71 for this month's expenses.",
            "I can allow as much as $71 for shipping, taxes excluded.",
            "Raise what I can spend here by $71.",
            "We have $71 for the deposit.",
            "我昨天拿71美元买了衣服。",
            "我打算拿71美元买单。",
            "折扣限额改成71美元。",
            "配送费的限额改为71美元。",
            "不准备拿71美元买这个。",
        ):
            with self.subTest(text=text):
                result = bind(text)
                self.assertTrue(result.invalid_budget or result.changes.max_price is None)

    def test_spending_scope_and_positions(self):
        for text in [
            "We can put $43 toward socks. Open #2.",
            "I'll allocate USD 43 for hats. Show #2.",
            "Spend wisely. I'm able to go as high as $43. Compare #2 with #1.",
            "We are prepared to pay as much as 43 dollars for this. Open #2.",
            "I can only do $43 for these. Show item #2.",
            "$43 would be as far as I could stretch. Details for #2 please.",
            "Please draw the line at $43. Open #2.",
            "Max out at 43 dollars. Show #2.",
            "Let's stop at $43. Tell me about #2.",
            "Raise what is allowed on the current page to $43. Open item #2.",
            "Try shirts without going over $43. Show option #2.",
            "Look for socks without spending more than $43. Open #2.",
            "Find a top. We could spend $43 for this. Show item #2.",
            "Give me a clean list with a $43 cap. Open #2.",
            "Make it a $43 cap for this page. Show #2.",
            "最多肯出43美元，再打开第2款。",
            "现在至少有几款？我最多只能花43美元。看第2款。",
            "这批我可以接受到43美元。看看第2款。",
            "价格最高到43美元。打开第2款。",
            "单价能一直到43美金，给我看第2款。",
            "我现在预算改成43美元，其他筛选不要动。打开第2款。",
            "上限改一下，43美元就好。看看第2款。",
            "请设限为43美元。看第2款。",
            "想挑43美元内的。看看第2款。",
            "最高价调至43美元，其余的不要改。点开第2款。",
        ]:
            with self.subTest(text=text):
                request = bind(text)
                self.assertFalse(request.invalid_budget)
                self.assertEqual(request.changes.max_price, 43)
                self.assertTrue(request.changes.max_inclusive)
                self.assertIsNone(request.changes.min_price)
                self.assertEqual(request.refs[0], 2)
        req = bind("Socks without going below $43.")
        self.assertEqual(req.changes.min_price, 43)
        self.assertTrue(req.changes.min_inclusive)
        self.assertIsNone(req.changes.max_price)

    def test_currency_and_filter_clauses_preserve_inclusive_bounds(self):
        for text in (
            "I'm willing to spend $43 now.",
            "Find socks with $43 for a budget.",
            "这次的限价现在43美元。",
            "Coats must be $43 or less. Ignore sold-out items.",
            "I'd pay as much as $43 on this page.",
            "I'd prefer my limit to be USD 43.",
            "Keep everything cleared except for the $43 maximum.",
            "去掉旧设置，价格小于等于43美元，其他不要改。",
            "请按43美元或更低的价格来。",
            "之前的筛选统统清空，价格收紧到43美元。",
            "能不能接受到43美元？",
        ):
            with self.subTest(text=text):
                r = bind(text)
                self.assertFalse(r.invalid_budget)
                self.assertEqual(r.changes.max_price, 43)
                self.assertTrue(r.changes.max_inclusive)
        for text in ("售价大于等于43美元", "价格43美元或更高", "Let the price floor be $43."):
            with self.subTest(text=text):
                r = bind(text)
                self.assertFalse(r.invalid_budget)
                self.assertEqual(r.changes.min_price, 43)
                self.assertTrue(r.changes.min_inclusive)
        for text in (
            "I'm willing to spend $43 more.",
            "We are prepared to spend $43 a month.",
            "Find things with $43 for a budget gift card.",
            "I used to have $43 to spend.",
            "预算我不想换成43美元。",
            "价格不要小于等于43美元，其他不要动。",
        ):
            with self.subTest(text=text):
                r = bind(text)
                self.assertTrue(r.invalid_budget or r.changes.max_price is None)

    def test_money_safety_after_binding(self):
        for text in [
            "I can't spend $43 on these.",
            "I can't put $43 towards them.",
            "We are not prepared to pay as much as $43.",
            "Don't draw the line at $43.",
            "I spent $43 on these before.",
            "This can go as high as $43.",
            "Should these products stop at $43?",
            "I could put $43 toward the shipping fee.",
            "We could allocate $43 for a gift card.",
            "I can put $43 towards tax.",
            "I could put $43 on a deposit.",
            "The cost of delivery will max out at $43.",
            "The discount might top out at $43.",
            "We can allocate $43 towards an installment.",
            "Make it an €43 cap on this list.",
            "Shipping only costs $43.",
            "Top out at $43 per hour.",
            "不要把预算设限到43美元。",
            "其他的筛选都保留，限价不要改到43美元。",
            "这边我不能接受到43美元。",
            "这笔运费设限43美元。",
            "要在原来基础上再加43美元。",
            "43美元的优惠券能用吗？",
            "这批的下限是43美元，我不要。",
            "上限调成43美元，超过的就好。",
        ]:
            with self.subTest(text=text):
                self.assertTrue(bind(text).invalid_budget)

    def test_caps_can_be_products_as_well_as_budgets(self):
        vocabulary = get_lexical_index().vocabulary
        for text, items in (
            ("I want a $43 cap.", ["caps"]),
            ("Show gloves. Set it a $43 cap on the current page.", ["gloves"]),
            ("Caps with only a $43 cap. Show #2.", ["caps"]),
            ("Make it a $43 cap for this page.", []),
        ):
            with self.subTest(text=text):
                self.assertEqual([k for _, _, k in named_spans(text, vocabulary)], items)
                self.assertEqual(parse(text).changes.subcategories, set(items))
        self.assertTrue(parse("I'm buying a $43 cap.").invalid_budget)

    def test_stock_must_be_requested(self):
        for text in [
            "I want current stock for the gift.",
            "Find jeans. Ignore sold-out styles.",
            "No delays, please. Show available stock.",
            "Nothing out of stock, thanks.",
            "只想看毛衣，库存必须有。",
            "库存一定要充足，款式无所谓。",
        ]:
            with self.subTest(text=text):
                self.assertTrue(parse(text).changes.in_stock)
        for text in [
            "I never require current stock.",
            "Don't ignore sold-out items.",
            "I don't need current stock.",
            "库存不要求充足。",
            "无论库存有没有都要。",
            "库存要有问题就联系客服。",
            "That shop has current stock.",
        ]:
            with self.subTest(text=text):
                self.assertFalse(parse(text).changes.in_stock)


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires local Qwen weights")
class LiveSwitchTests(unittest.TestCase):
    def test_comparison_uses_the_page_on_screen_after_a_return_and_edit(self):
        from unittest.mock import patch
        from uuid import uuid4

        from backend import agent, qwen_policy
        from backend.policy import Policy
        from eval.dataset import load_queries
        from eval.eval_agent import agent_client
        from eval.generalization import expand
        from eval.reopen_protocol import TASKS

        # Preserve the two original regressions as development checks.
        # The two histories differ in the category reopened on turn five.
        cases = [c for c in expand(load_queries(TASKS)) if c["id"] in {"g-643", "g-663"}]
        self.assertEqual(len(cases), 2)
        ranker = "ltr-guarded" if os.getenv("RUN_LTR_INTEGRATION") else "lexical"
        with (
            agent_client(
                ranker, personalize=False, planner=Policy("qwen", qwen_policy.decide_local)
            ) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rule decision")),
        ):
            for case in cases:
                session = uuid4().hex
                page = ()
                for n, step in enumerate(case["turns"][:10], 1):
                    with self.subTest(case=case["id"], turn=n):
                        reply = client.post(
                            "/chat",
                            headers={"X-Session-Id": session},
                            json={"message": step["say"], "expected_turn": n - 1},
                        )
                        reply.raise_for_status()
                        result = reply.json()["agent"]
                        self.assertEqual((result["planner"], result["fallback"]), ("qwen", None))
                        self.assertEqual([t["name"] for t in result["steps"]], step["tools"].split())
                        if n == 8:
                            page = result["visible_ids"]
                            self.assertGreaterEqual(len(page), 3)
                        if n >= 9:
                            self.assertEqual(result["visible_ids"], page)
                            self.assertEqual(result["compared"], [2, 3])
