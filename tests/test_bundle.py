"""Independent optimality checks and complete shopping conversations, offline by default."""

import os
import random
import unittest
from itertools import combinations, product
from unittest.mock import patch

from backend import agent, dialogue, personalization
from backend.bundle import Offer, Plan, Slot, cents, compatibility, solve
from backend.shared_session import SessionUnavailable
from eval.eval_agent import agent_client

FIRST = "帮我找一个黑色双肩包和一个棕色钱包，两件总价不超过150美元，都要有货。"
EDIT = "背包别动，钱包换成黑色，总价降到140美元以内。"


class Optimization(unittest.TestCase):
    def test_cent_values_and_rejected_subcent_amount(self):
        self.assertEqual(cents(14.29), 1429)
        for value in (0.091, -1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                cents(value)

    def test_exact_objectives_against_cartesian_product(self):
        rng = random.Random(731)
        for run in range(110):
            n = rng.randint(2, 4)
            pools = []
            slots = []
            keep = []
            for i in range(n):
                pool = []
                for j in range(rng.randint(2, 5)):
                    amount = rng.randint(30, 140)
                    p = {
                        "id": f"{i}.{j}",
                        "price": amount / 100,
                        "subcategory": str(i),
                        "color": rng.choice(["red", "green", "blue"]),
                        "brand": str(rng.randrange(6)),
                        "inventory_status": "in_stock",
                        "style": str(rng.randint(1, 3)),
                    }
                    pool.append(Offer(p, amount, rng.randrange(100), rng.randint(-90, 50)))
                pools.append(pool)
                slots.append(Slot(str(i), locked=pool[0].pid if rng.random() < 0.2 else None))
                keep.append(rng.choice([None, pool[-1].pid]))
            cap = rng.randrange(40, 130) * n
            plan = Plan(
                tuple(slots),
                cap,
                strict=run % 2 == 0,
                same_color=run % 4 == 0,
                different_colors=run % 4 == 1,
                same_brand=run % 6 == 2,
                different_brands=run % 3 == 0,
                prefer_matching=frozenset({"brand"}) if run % 5 == 0 else frozenset(),
                prefer_distinct=frozenset({"color"}) if run % 7 == 0 else frozenset(),
            )
            allowed = []
            for row in product(*pools):
                if any(s.locked and s.locked != o.pid for s, o in zip(slots, row, strict=True)):
                    continue
                if plan.same_color and len({o.product["color"] for o in row}) > 1:
                    continue
                if plan.different_colors and len({o.product["color"] for o in row}) != n:
                    continue
                if plan.same_brand and len({o.product["brand"] for o in row}) > 1:
                    continue
                if plan.different_brands and len({o.product["brand"] for o in row}) != n:
                    continue
                allowed.append(row)

            def price(row):
                return sum(o.price for o in row)

            def key(row, keep=keep, plan=plan):
                value = sum(o.score for o in row) + sum(
                    compatibility(a.product, b.product, plan) for a, b in combinations(row, 2)
                )
                changes = sum(k is not None and k != o.pid for k, o in zip(keep, row, strict=True))
                return changes, -value, price(row), tuple(o.pid for o in row)

            feasible = [
                row for row in allowed if price(row) < cap or (not plan.strict and price(row) == cap)
            ]
            with self.subTest(run=run):
                exact = solve(plan, pools, keep=tuple(keep))
                self.assertEqual(exact, min(feasible, key=key, default=()))
                minimum = solve(plan, pools, cheapest=True)
                self.assertEqual(price(minimum), min(map(price, allowed), default=0))
                if exact:
                    self.assertTrue(plan.valid([o.product for o in exact]))


class BundleAPI(unittest.TestCase):
    def setUp(self):
        self.client = self.enterContext(agent_client("lexical"))
        self.user = "bundle"
        self.headers = {"X-Session-Id": self.user}
        self.turn = 0

    def send(self, message, *, expected=None):
        r = self.client.post(
            "/chat",
            headers=self.headers,
            json={"message": message, "expected_turn": self.turn if expected is None else expected},
        )
        r.raise_for_status()
        data = r.json()
        self.turn = data["agent"]["turn"]
        return data

    def bundle(self, message, status="ready"):
        data = self.send(message)
        info = data["agent"]["bundle"]
        self.assertEqual(status, info["status"], data["response"])
        if status == "ready":
            self.assertEqual(len(data["products"]), len(info["slots"]))
            self.assertEqual(info["total"], sum(p["price"] for p in data["products"]))
            self.assertGreaterEqual(info["remaining"], 0)
            self.assertTrue(all(p["inventory_status"] == "in_stock" for p in data["products"]))
            self.assertEqual(
                [p["subcategory"] for p in data["products"]], [s["article"] for s in info["slots"]]
            )
        else:
            self.assertFalse(data["products"])
            self.assertIsNone(info["total"])
        self.assertEqual(
            dialogue._unpack(dialogue._pack(dialogue.recall(self.user))).bundle,
            dialogue.recall(self.user).bundle,
        )
        return info, data["agent"]["visible_ids"]

    def test_price_binding_lock_edit_refusal_rollback_and_optimistic_turn(self):
        info, first = self.bundle(FIRST)
        self.assertEqual(info["total"], 149)
        self.assertIn(first[0], {"2246", "18162"})
        self.assertEqual(first[1], "48127")
        # No model call, no further retrieval when only the constraints change.
        with patch.object(agent, "retrieve_products", side_effect=AssertionError):
            info, second = self.bundle(EDIT)
            self.assertEqual(second, [first[0], "36909"])
            self.assertEqual(info["total"], 135)
            self.assertTrue(info["slots"][0]["locked"])
            self.assertEqual(info["changed"], [2])
            wrong = self.send("Unlock #1", expected=1)
            self.assertEqual(wrong["type"], "context-sync")
            self.assertEqual(wrong["agent"]["turn"], 2)
            self.assertEqual(wrong["agent"]["bundle"], info)
            short, _ = self.bundle("预算降到130美元", "over_budget")
            self.assertEqual((short["minimum"], short["shortfall"]), (135, 5))
            self.assertTrue(short["can_undo"])
            self.assertEqual(self.bundle("可以吗？", "over_budget")[0]["budget"], 130)
            self.assertEqual(self.bundle("取消修改")[1], second)
            self.assertEqual(self.bundle("Replace #1")[1], second)
            self.assertTrue(self.bundle("Don't unlock #1")[0]["slots"][0]["locked"])
        profile = personalization.load_profile(self.user)
        self.assertEqual({e["kind"] for e in profile["events"]}, {"impression"})
        self.assertFalse(dialogue.recall(self.user).history)

    def test_three_way_compound_edit_after_infeasible_plan(self):
        info, _ = self.bundle(
            "我下周去旅行，预算250美元，帮我买一个双肩包、一双运动鞋和一顶帽子，不要 Adidas，尽量选黑色。",
            "over_budget",
        )
        self.assertEqual(info["minimum"], 253)
        self.assertEqual(info["prefer_colors"], ["black"])
        self.assertEqual(info["excluded_brands"], ["adidas"])
        _, ids = self.bundle("提高到300美元")
        info, _ = self.bundle("背包保留，鞋子换成 Nike，预算降到220美元。", "over_budget")
        self.assertEqual(info["slots"][1]["brands"], ["nike"])
        self.assertTrue(info["slots"][0]["locked"])
        result = self.send("预算400美元")
        self.assertEqual(result["products"][1]["brand"].lower(), "nike")
        self.assertFalse(any(p["brand"].lower() == "adidas" for p in result["products"]))
        self.assertEqual(result["agent"]["visible_ids"][::2], ids[::2])

    def test_missing_budget_strict_bounds_and_invalid_amounts(self):
        self.bundle("A black backpack and a brown wallet", "needs_budget")
        self.assertEqual(self.bundle("149")[0]["remaining"], 0)
        self.assertEqual(self.bundle("under $149", "over_budget")[0]["shortfall"], 0.01)
        self.assertTrue(self.bundle("under $149.01")[0]["strict"])
        for text in ("budget -10", "budget 10.345", "budget $200 and budget $90", "budget €180"):
            self.assertEqual(self.send(text)["agent"]["steps"][0]["name"], "ask_clarification")
        self.assertEqual(dialogue.recall(self.user).bundle.current.plan.budget, 14901)

    def test_relative_and_item_budgets_bind_to_the_right_amount(self):
        self.bundle("a backpack and a wallet under $250")
        lower, _ = self.bundle("Lower my budget by $12.50")
        self.assertEqual(lower["budget"], 237.50)
        self.assertTrue(lower["strict"])
        self.assertAlmostEqual(lower["remaining"], 237.49 - lower["total"])
        higher, _ = self.bundle("预算增加 10.5 美元")
        self.assertEqual(higher["budget"], 248)
        for invalid in ("预算减10%", "Lower my budget by $300", "预算￥160"):
            self.assertEqual(self.bundle(invalid)[0], higher)
        second, _ = self.bundle("#2 under $70")
        self.assertEqual(second["budget"], 248)
        self.assertEqual(second["slots"][1]["max_price"], 70)
        self.assertLess(dialogue.recall(self.user).visible[1]["price"], 70)
        self.assertIsNone(self.bundle("#2 any price")[0]["slots"][1]["max_price"])
        edit = self.send("锁定背包，钱包换成棕色，总预算降到200美元")
        self.assertEqual(edit["agent"]["bundle"]["budget"], 200)
        self.assertEqual(
            [s["name"] for s in edit["agent"]["steps"]], ["lock_item", "replace_item", "optimize_bundle"]
        )

    def test_color_and_brand_relationships_vs_missing_inventory(self):
        info, _ = self.bundle("a backpack and a wallet, same color, different brands, under $250")
        self.assertTrue(info["same_color"] and info["different_brands"])
        a, b = dialogue.recall(self.user).visible
        self.assertEqual(a["color"], b["color"])
        self.assertNotEqual(a["brand"], b["brand"])
        self.bundle(
            "New bundle with a black backpack and a brown wallet, same color, budget $250", "incompatible"
        )
        self.bundle("取消同色")
        missing, _ = self.bundle("change the wallet to purple", "unavailable")
        self.assertTrue(missing["slots"][1]["missing"])
        self.assertIsNone(missing["minimum"])
        self.bundle("Undo")

    def test_soft_relationship_cannot_block_an_affordable_set(self):
        info, _ = self.bundle("黑色背包和棕色钱包，总价不能超过150美元，尽量同色")
        self.assertEqual(info["prefer_matching"], ["color"])
        self.assertFalse(info["same_color"])
        self.assertEqual(info["total"], 149)
        self.bundle("必须同色", "incompatible")
        self.bundle("Undo")
        self.assertTrue(self.bundle("Prefer different brands")[0]["prefer_distinct"])

    def test_unresolved_types_quantities_and_negations_do_not_mutate_plan(self):
        base, _ = self.bundle("a wallet, a backpack and a cap for $330")
        self.bundle("Lock everything")
        for msg in (
            "Don't increase my budget by $50",
            "不要把预算提高到400美元",
            "不要解锁第一件",
            "A backpack, a wallet and a laptop, budget $250",
            "一个双肩包、钱包、水杯，200美元以内",
            "two sneakers and a hat for $500",
            "鞋子、背包和帽子，预算300",
        ):
            with self.subTest(msg=msg):
                result = self.send(msg)
                self.assertEqual(result["agent"]["steps"][0]["name"], "ask_clarification")
                plan = result["agent"]["bundle"]
                self.assertTrue(all(s["locked"] for s in plan["slots"]))
                self.assertEqual(plan["budget"], base["budget"])
        self.assertFalse(any(s["locked"] for s in self.bundle("全部解锁")[0]["slots"]))
        info, _ = self.bundle("A backpack and a wallet each under $70, budget $150", "unavailable")
        self.assertEqual([s["max_price"] for s in info["slots"]], [70, 70])

    def test_quantity_is_not_a_price_unit_or_an_unknown_product(self):
        for msg in (
            "Plan a set of watches with earrings and belts, one from each category, $510 total",
            "手表加耳环再配条皮带，每个品类取一件，三样加一起不超过510美元",
        ):
            info, _ = self.bundle(msg)
            self.assertEqual([s["article"] for s in info["slots"]], ["watches", "earrings", "belts"])
            self.assertEqual(info["budget"], 510)
            self.assertEqual([s["max_price"] for s in info["slots"]], [None] * 3)
        info, _ = self.bundle("A wallet and a backpack, one each under $170, total $290")
        self.assertEqual(info["budget"], 290)
        self.assertEqual([s["max_price"] for s in info["slots"]], [170, 170])
        for msg in (
            "Two of each, gloves and scarves and socks under $180",
            "Gloves and scarves, two each, total $185",
            "A wallet with a laptop and a backpack, one of each, for $340",
            "手表加水杯加皮带，各一件，合计不超过311美元",
            "手表、耳环和皮带，每种两件，总共600美元",
        ):
            with self.subTest(msg=msg):
                result = self.send(msg)["agent"]
                self.assertEqual(result["steps"][0]["name"], "ask_clarification")
                self.assertEqual(result["bundle"]["budget"], 290)

    def test_joining_an_initial_list_is_distinct_from_adding_to_an_existing_one(self):
        info, first = self.bundle("要手表和耳环再加条皮带，总预算420美元")
        self.assertEqual([s["article"] for s in info["slots"]], ["watches", "earrings", "belts"])
        self.assertEqual(info["budget"], 420)
        refused = self.send("不要再加一顶帽子")
        self.assertEqual(refused["agent"]["steps"][0]["name"], "ask_clarification")
        added, ids = self.bundle("再加一顶帽子")
        self.assertEqual(ids[:3], first)
        self.assertEqual(added["slots"][-1]["article"], "caps")

    def test_changes_keep_unaffected_ids_and_retrieve_only_new_types(self):
        _, first = self.bundle("a backpack and a wallet for $500")
        added = self.send("Add a cap")
        self.assertEqual(added["agent"]["visible_ids"][:2], first)
        self.assertEqual(
            added["agent"]["steps"][1], {"name": "search_candidates", "status": "ok", "count": 1}
        )
        _, four = self.bundle("再加一双运动鞋")
        self.assertEqual(len(four), 4)
        for msg in ["add a watch", "remove #7", "replace #8"]:
            self.assertEqual(self.bundle(msg)[1], four)
        self.bundle("Lock #1")
        self.assertEqual(self.bundle("Remove #1")[1], four)
        three = self.bundle("remove #2")[1]
        self.assertEqual(three, [four[0], *four[2:]])
        self.bundle("Unlock #1")
        info, swapped = self.bundle("Replace #2")
        self.assertNotEqual(three[1], swapped[1])
        self.assertEqual(swapped[::2], three[::2])
        self.assertEqual(info["changed"], [2])
        compare = self.send("Compare bundles")
        self.assertEqual(compare["agent"]["visible_ids"], swapped)
        self.assertEqual(compare["agent"]["steps"][0]["name"], "explain_tradeoff")
        low, _ = self.bundle("Use cheapest bundle")
        self.assertEqual(low["total"], low["minimum"])
        self.assertEqual(self.send("Place an order")["agent"]["steps"][0]["name"], "read_only")
        self.assertNotIn("bundle", self.send("new search for shirts")["agent"])

    def test_position_lists_and_explicit_preservation(self):
        _, original = self.bundle("a backpack, a wallet and a hat for $350")
        info, locked = self.bundle("Lock 1 and 3")
        self.assertEqual(locked, original)
        self.assertEqual(info["budget"], 350)
        self.assertEqual([s["locked"] for s in info["slots"]], [True, False, True])
        self.assertEqual(self.bundle("I don't want a different backpack")[1], original)
        info, _ = self.bundle("解锁第一件和第三件")
        self.assertFalse(any(s["locked"] for s in info["slots"]))
        before = dialogue.recall(self.user).visible[1]["price"]
        info, result = self.bundle("换一个更便宜的钱包，其他保持不变")
        self.assertEqual([s["locked"] for s in info["slots"]], [True, False, True])
        self.assertEqual(result[::2], original[::2])
        self.assertEqual(info["changed"], [2])
        self.assertLess(dialogue.recall(self.user).visible[1]["price"], before)
        self.assertEqual(info["slots"][1]["max_price"], before)
        self.assertFalse(info["slots"][1]["max_inclusive"])
        self.bundle("Use cheapest bundle")
        info, _ = self.bundle("Make #2 cheaper", "unavailable")
        self.assertTrue(info["slots"][1]["missing"])
        self.bundle("Undo")

    def test_switch_one_type_without_losing_budget_or_locks(self):
        _, first = self.bundle("A backpack, wallet and sneakers for $550")
        self.bundle("Lock #1")
        self.assertEqual(self.bundle("replace #1 with a cap")[1], first)
        result = self.send("钱包换成手表")
        new = result["agent"]["bundle"]
        self.assertEqual(new["budget"], 550)
        self.assertEqual(new["changed"], [2])
        self.assertEqual(new["slots"][1]["article"], "watches")
        self.assertEqual(result["agent"]["visible_ids"][::2], first[::2])
        self.assertTrue(new["slots"][0]["locked"])
        self.assertEqual(result["agent"]["steps"][1]["count"], 1)
        self.assertEqual(self.bundle("swap #2 for a cap")[0]["slots"][1]["article"], "caps")

    def test_unlock_proposal_respects_consent_and_minimizes_relaxations(self):
        self.bundle("a backpack and a wallet under $199")
        self.bundle("Lock #1 and #2")
        one, _ = self.bundle("Budget $140", "over_budget")
        self.assertEqual(one["unlock_option"], {"positions": [2], "minimum": 140})
        self.assertTrue(all(s["locked"] for s in one["slots"]))
        self.assertEqual(self.bundle("Maybe", "over_budget")[0], one)
        neither, _ = self.bundle("Budget $132", "over_budget")
        self.assertIsNone(neither["unlock_option"])
        both, _ = self.bundle("预算135美元", "over_budget")
        self.assertEqual(both["unlock_option"], {"positions": [1, 2], "minimum": 135})
        self.assertTrue(all(s["locked"] for s in both["slots"]))
        result, _ = self.bundle("解锁 #1和#2")
        self.assertFalse(any(s["locked"] for s in result["slots"]))
        self.assertEqual(result["total"], 135)
        self.assertEqual(result["budget"], 135)

    def test_per_slot_ceiling_and_shared_constraints(self):
        info, _ = self.bundle(
            "a backpack under $80 each and a wallet, budget $250, exclude Adidas and Puma"
        )
        self.assertEqual(info["excluded_brands"], ["adidas", "puma"])
        self.assertEqual(info["slots"][0]["max_price"], 80)
        self.assertFalse(info["slots"][0]["max_inclusive"])
        self.assertIsNone(info["slots"][1]["max_price"])
        info, _ = self.bundle("different colors")
        self.assertTrue(info["different_colors"])
        left, right = dialogue.recall(self.user).visible
        self.assertNotEqual(left["color"], right["color"])
        # The only eligible backpack is grey. No in-stock wallet is grey.
        info, _ = self.bundle("same color", "incompatible")
        self.assertTrue(info["same_color"])
        self.assertFalse(info["different_colors"])
        info, _ = self.bundle("New bundle with a watch and a wallet under $250, same brand", "incompatible")
        self.assertTrue(info["same_brand"])
        self.assertFalse(self.bundle("取消同品牌")[0]["same_brand"])

    def test_budgeted_profile_respects_gift_mode_and_explicit_filters(self):
        self.send("Remember I prefer red backpacks")
        q = "a backpack and a wallet for $300"
        self.assertNotEqual(self.send(q)["products"][0]["color"], "Red")  # Low stock and preorder only.
        self.send("Remember I prefer blue backpacks")
        result = self.send(q)
        self.assertEqual(result["products"][0]["color"], "Blue")
        self.assertEqual(self.send(FIRST)["products"][0]["color"], "Black")
        self.send("Gift mode")
        before = personalization.load_profile(self.user)
        gift = self.send(q)
        self.assertEqual(gift["agent"]["memory"], "gift")
        self.assertEqual(before, personalization.load_profile(self.user))
        self.assertFalse(gift["products"][0].get("match_debug", {}).get("preference_reasons"))
        self.assertEqual(
            gift["agent"]["visible_ids"],
            self.client.post("/chat", json={"message": q}).json()["agent"]["visible_ids"],
        )

    def test_malformed_record_and_independent_session(self):
        self.bundle(FIRST)
        packed = dialogue._pack(dialogue.recall(self.user))
        packed["bundle"]["current"]["plan"]["slots"][0]["order"] = ["48127"]
        with self.assertRaises(SessionUnavailable):
            dialogue._unpack(packed)
        other = self.client.post("/chat", json={"message": "Lock #1"}).json()
        self.assertNotIn("bundle", other["agent"])
        self.client.post("/reset-memory", headers=self.headers).raise_for_status()
        self.assertNotIn("bundle", self.send("Replace #2")["agent"])

    def test_or_exclusions_and_context_nouns_are_not_bundles(self):
        for q in [
            "backpacks or wallets under $100",
            "black backpack, not a handbag",
            "a tie to go with my white shirt",
            "red wallets and compare the first two",
        ]:
            self.assertNotIn("bundle", self.send(q)["agent"])

    @unittest.skipUnless(os.environ.get("RUN_AGENT_INTEGRATION"), "Run make test-all")
    def test_local_clip_and_ranker(self):
        with agent_client("ltr-guarded") as self.client:
            _, ids = self.bundle(FIRST)
            self.assertEqual(self.bundle(EDIT)[1], [ids[0], "36909"])
