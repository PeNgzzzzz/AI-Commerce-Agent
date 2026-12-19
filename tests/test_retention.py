"""Literal evidence for the shopping model. Never infer an action from it."""

import unittest
from collections import OrderedDict
from dataclasses import replace
from random import Random
from types import SimpleNamespace

from backend import dialogue
from backend.constraints import TOPIC_GROUPS, Constraints
from backend.plan_execution import bind_positions
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request


def parse(text):
    return Request.parse(text, get_lexical_index().vocabulary, 3, compared=(3, 2), interpret=False)


class RetentionTests(unittest.TestCase):
    def test_available_qualifies_merchandise_but_not_options_or_delivery(self):
        for text in (
            "I'm browsing available black Adidas sneakers.",
            "What about available white scarves?",
            "A navy bag I can buy from stock.",
            "Only shoes with inventory available",
            "Hats please, hide anything sold out.",
            "不看缺货的，挑蓝色背包。",
        ):
            with self.subTest(text=text):
                self.assertTrue(parse(text).changes.in_stock)
        for text in (
            "Show available sizes for belts",
            "List available colors on this page",
            "Tell me the available shipping methods for bags",
            "Is delivery available for wallets?",
            "Wallets, sold out is okay",
            "Not available in my town",
            "Do not hide sold out items",
        ):
            with self.subTest(text=text):
                self.assertFalse(parse(text).changes.in_stock)
        self.assertEqual(parse("Two hats in black").changes.subcategories, {"caps"})

    def test_cardinals_are_not_a_currency_range_on_a_choice(self):
        chosen = parse("Choose between 3 and 2 please")
        self.assertEqual(chosen.refs, [3, 2])
        self.assertEqual(chosen.changes, Constraints())
        for msg in (
            "Choose between $1 and $3.",
            "Choose shirts priced between 1 and 3",
            "Choose between 1 and 3 dollars",
        ):
            parsed = parse(msg)
            self.assertFalse(parsed.refs)
            self.assertEqual((parsed.changes.min_price, parsed.changes.max_price), (1, 3))

    def test_exclusion_applies_to_both_endpoints_after_inclusion_is_resolved(self):
        for low in ("", "（含42.50）", "（不含42.50美元）"):
            for high in ("", "(包括104)", "(不包括104)"):
                left = "42.50美元及以下" + low
                right = "104美元以上" + high
                for msg in ("手表排除" + left + "和" + right, "避开" + right + "或" + left):
                    req = parse(msg)
                    self.assertFalse(req.invalid_budget, msg)
                    c = req.changes
                    self.assertEqual((c.min_price, c.max_price), (42.5, 104), msg)
                    self.assertEqual((c.min_inclusive, c.max_inclusive), ("不" in low, "不" in high), msg)
        self.assertTrue(parse("排除50美元以上（不含55）").invalid_budget)
        self.assertEqual(parse("排除低于30或超过$99").changes.max_price, 99)

    def test_delimited_floors_and_ceilings_keep_their_polarity(self):
        for msg in (
            "Set a lower bound on these shirts at $39.50.",
            "钱包最低39.50美元",
            "下限：39.50美金",
            "39.50美元起，含39.50",
        ):
            req = parse(msg)
            self.assertFalse(req.invalid_budget, msg)
            self.assertEqual((req.changes.min_price, req.changes.min_inclusive), (39.5, True), msg)
            self.assertIsNone(req.changes.max_price)
        for msg in ("Upper bound for my wallets is $39.50", "上限，39.50美元"):
            req = parse(msg)
            self.assertEqual((req.changes.max_price, req.changes.max_inclusive), (39.5, True))
            self.assertIsNone(req.changes.min_price)
        self.assertTrue(parse("Set the lower bound for shirts at $51.999").invalid_budget)
        self.assertEqual(parse("用上次的价位，不用再管有没有货").clear, {"stock"})

    def test_repeated_returns_and_evictions_survive_round_trips(self):
        """Check an independent LRU of search facts after every serialized transition."""
        rng = Random(4782)
        by_id = get_lexical_index().by_id
        names = ["watches", "sports_shoes", "handbags", "ties", "backpacks", "belts", *TOPIC_GROUPS]
        types = {n: TOPIC_GROUPS.get(n, frozenset({n})) for n in names}
        pages = {
            n: tuple(p for p in by_id.values() if p["subcategory"] in group)[:3]
            for n, group in types.items()
        }
        state = dialogue.Conversation()
        saved = OrderedDict()
        active = None
        for i in range(1, 1001):
            target = rng.choice([name for name in names if name != active])
            restore = target in saved and rng.choice((True, False))
            earlier = saved.pop(target, None)
            if active:
                saved[active] = (state.filters, state.first_priority, state.last_priority)
            if len(saved) > dialogue.TOPIC_LIMIT:
                saved.popitem(last=False)
            if restore:
                filters, first, latest = earlier
            else:
                filters = Constraints(
                    subcategories=types[target], max_price=300.0 + i, in_stock=bool(i % 2)
                )
                first = latest = None
            state = state.new_page(dialogue.Search(filters=filters), fresh=True, restore=restore)
            self.assertEqual((state.first_priority, state.last_priority), (first, latest))
            self.assertFalse(state.visible or state.selection or state.opening or state.compared)
            self.assertIsNone(state.winner)
            self.assertIsNone(state.focus)
            criterion = rng.choice(("price", "rating"))
            state = replace(
                state,
                turn=i,
                visible=pages[target],
                compared=(2, 3),
                selection=(1, 3),
                opening=(3, 2),
                focus=2,
                winner=1,
                first_priority=first or criterion,
                last_priority=criterion,
            )
            state = dialogue._unpack(dialogue._pack(state))
            self.assertEqual(
                [(t.article, (t.filters, t.first_priority, t.last_priority)) for t in state.topics],
                list(reversed(saved.items())),
            )
            active = target

    def test_spending_limit_and_product_can_have_the_same_name(self):
        for prompt, price, inclusive, types in (
            ("Bring our cap down to below $51", 51, False, set()),
            ("Pull the cap up to $73", 73, True, set()),
            ("I'd like a blue cap below $45", 45, False, {"caps"}),
            ("Look for a running shoe under $88", 88, False, {"sports_shoes"}),
            ("Formal shoe up to $66", 66, True, {"formal_shoes"}),
            ("Put the maximum for belts at $71", 71, True, {"belts"}),
            ("运动鞋最多能接受62.5美元，62.50也行", 62.5, True, {"sports_shoes"}),
            ("找现货皮带，预算可以到63美元，含63美元", 63, True, {"belts"}),
            ("钱包库存不限且价格低于93美元", 93, False, {"wallets"}),
        ):
            with self.subTest(prompt=prompt):
                req = parse(prompt)
                self.assertFalse(req.invalid_budget)
                self.assertEqual(req.changes.max_price, price)
                self.assertEqual(req.changes.max_inclusive, inclusive)
                self.assertEqual(req.changes.subcategories, types)
                self.assertEqual(req.refs, [])

    def test_endpoint_qualifiers_must_agree_with_amount_and_direction(self):
        for amount in ("52", "43.5", "65.25"):
            for template, side, closed in (
                ("{}美元以下的黑色帽子，不含{}美元", "max", False),
                ("{}美元以上的帽子，不包含{}", "min", False),
                ("价格不能超过{}美元的帽子，含{}", "max", True),
                ("{}美元以内不含{}", "max", False),
                ("caps at most ${}, excluding ${}", "max", False),
                ("caps at least ${}, including ${}", "min", True),
            ):
                prompt = template.format(amount, f"{float(amount):.2f}")
                with self.subTest(prompt=prompt):
                    req = parse(prompt)
                    self.assertFalse(req.invalid_budget)
                    self.assertEqual(
                        req.changes.subcategories, {"caps"} if "帽" in prompt or "caps" in prompt else set()
                    )
                    self.assertEqual(getattr(req.changes, side + "_price"), float(amount))
                    self.assertEqual(getattr(req.changes, side + "_inclusive"), closed)
                    self.assertEqual(req.refs, [])
        for prompt in (
            "55美元以下不含55.75",
            "价格最高能接受52美金，53也行",
            "55美元以上的钱包，不含57",
            "低于55美元的夹克，含55美元",
            "Caps under $53 including $53",
            "belts at most $44 excluding $44.125",
        ):
            with self.subTest(prompt=prompt):
                self.assertTrue(parse(prompt).invalid_budget)
        for unit in ("码", "号", "件", "折", "分钟"):
            req = parse("85美元以内的鞋，不含85" + unit)
            self.assertTrue(req.changes.max_inclusive)
            self.assertEqual(req.changes.max_price, 85)
        req = parse("from $35 inclusive to under $76")
        self.assertFalse(req.invalid_budget)
        self.assertTrue(req.changes.min_inclusive)
        self.assertEqual(req.changes.min_price, 35)
        self.assertFalse(req.changes.max_inclusive)
        self.assertEqual(req.changes.max_price, 76)

    def test_ordered_references_exclude_sizes_quantities_and_sequence_words(self):
        for prompt, expected in (
            ("First let's put watches three and two side by side.", [3, 2]),
            ("Compare two and one in that order", [2, 1]),
            ("Compare #2 and #3 for me first.", [2, 3]),
            ("表二和表一有什么差别", [2, 1]),
            ("比较一下中间的钱包和最后那款", [2, 3]),
            ("Show gloves in sizes one and two", []),
            ("Can I see the second and third pair of formal shoes first?", [2, 3]),
            ("Review three and two from these scarves first", [3, 2]),
            ("Pick like we first did when we first started with #2 and #3", [2, 3]),
            ("Two and three pairs of socks", []),
            ("Look for watches between $31 and $85", []),
            ("Use the very first way we chose the jacket on #2 and #3", [2, 3]),
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(parse(prompt).refs, expected)

    def test_qualified_family_preserves_an_independent_donor(self):
        vocab = get_lexical_index().vocabulary
        for msg, expected in (
            ("Bags, specifically laptop bags, same price as the belts", ("laptop_bag", "belts")),
            ("鞋子，特指跑鞋，按皮带的价格来", ("sports_shoes", "belts")),
            ("Shoes, bags and belts", ("shoes", "bags", "belts")),
            ("Bags and backpacks", ("bags", "backpacks")),
            ("Bags, specifically belts", ("bags", "belts")),
        ):
            req = parse(msg)
            self.assertEqual(vocab.topic_order(req.text, req.changes.subcategories), expected)

    def test_physical_pair_is_a_single_product(self):
        state = SimpleNamespace(
            visible=[{}, {}, {}], compared=(3, 2), selection=(), opening=(), winner=None, focus=None
        )
        text = "Show me the first pair of earrings"
        self.assertEqual(bind_positions("former", text, state, parse(text).refs, []), [])
        self.assertEqual(bind_positions("mentioned", text, state, parse(text).refs, []), [1])
        self.assertEqual(bind_positions("former", "First of that pair", state, [1], []), [3])
