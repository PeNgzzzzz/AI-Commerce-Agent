"""Price interval complements must survive slot extraction and conversational edits."""

import itertools
import unittest

from backend.dialogue import merge_filters
from backend.prices import price_bounds
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request


def parse(text):
    return Request.parse(text, get_lexical_index().vocabulary, 3, interpret=False)


class PriceExclusionTests(unittest.TestCase):
    def test_inverting_an_endpoint_changes_both_direction_and_inclusion(self):
        # A two-dollar amount can have the same literal value as a card.
        # Only the card occurrence belongs in the comparison.
        flags = (False, True)
        for upper, closed, invert, number, currency in itertools.product(
            flags, flags, flags, ("2", "38.50", "140"), ("USD {}", "${}", "{} dollars")
        ):
            direction = "up to" if upper else "down to"
            amount = currency.format(number)
            for phrase in (
                " ".join([direction, "and including" if closed else "but not including", amount]),
                " ".join([direction, amount, "inclusive" if closed else "exclusive"]),
            ):
                text = ("Exclude prices " if invert else "Price ") + phrase + ". Compare #2 with #1."
                with self.subTest(text=text):
                    req = parse(text)
                    self.assertEqual(req.refs, [2, 1])
                    self.assertFalse(req.invalid_budget)
                    key = "max" if upper != invert else "min"
                    self.assertEqual(
                        price_bounds(text),
                        {f"{key}_price": float(number), f"{key}_inclusive": closed != invert},
                    )

    def test_explicit_endpoints_apply_before_exclusion_and_keep_item_positions(self):
        for phrase, key, closed in (
            ("up to, and including, USD 38.50", "max", True),
            ("up to but not including $38.50", "max", False),
            ("down to and including $38.50", "min", True),
            ("down to $38.50 exclusive", "min", False),
            ("exclude prices up to and including $38.50", "min", False),
            ("filter out items down to but excluding 38.50 dollars", "max", True),
            ("预算现在改到38.50美元", "max", True),
            ("价格下限这回提高至38.50美元", "min", True),
            ("售价到38.50美金都能接受", "max", True),
            ("单价不能贵过38.50美元", "max", True),
            ("我至多能付到38.50美元", "max", True),
            ("别便宜过38.50美元", "min", True),
            ("单价高过38.50美元", "min", False),
            ("价格低过38.50美金", "max", False),
        ):
            with self.subTest(phrase=phrase):
                req = parse(f"Show me socks. {phrase}. Open #2.")
                self.assertFalse(req.invalid_budget)
                self.assertEqual(req.refs, [2])
                self.assertEqual(req.changes.subcategories, {"socks"})
                self.assertEqual(price_bounds(phrase), {f"{key}_price": 38.5, f"{key}_inclusive": closed})

    def test_opposite_exclusions_form_one_interval_without_claiming_the_price_as_a_card(self):
        for phrase in (
            "Exclude items up to and including $32. Skip anything over $64.50.",
            "32美元跟更便宜的都先放一边，高过64.50美金的也不要。",
            "32美元及以下的搁在一边吧，单价别贵过64.50美元。",
        ):
            with self.subTest(phrase=phrase):
                req = parse(phrase)
                self.assertFalse(req.invalid_budget or req.refs)
                self.assertEqual((req.changes.min_price, req.changes.max_price), (32, 64.50))
                self.assertFalse(req.changes.min_inclusive)
                self.assertTrue(req.changes.max_inclusive)

    def test_scoped_currency_can_precede_or_follow_the_filter_name(self):
        for prompt in (
            "Use a $46.25 spending limit for this list.",
            "Make $46.25 our new price ceiling.",
            "My cap for this search is $46.25.",
            "Put a $46.25 cap on the current page.",
            "My budget on that page is now $46.25.",
            "Set the most we can spend on this list to $46.25.",
            "The maximum we're willing to pay on these results is $46.25.",
            "The limit we want to use here now is USD 46.25.",
            "Give me the results with the cost capped at $46.25.",
            "给这页设置46.25美元的价格上限。",
            "这一项的预算给到46.25美金。",
            "我现在的预算呢，改为46.25美元。",
            "只看最高价格为46.25美元的结果。",
            "请把最高价格设置成46.25美元。",
        ):
            with self.subTest(prompt=prompt):
                req = parse(prompt)
                self.assertFalse(req.invalid_budget)
                self.assertEqual((req.changes.min_price, req.changes.max_price), (None, 46.25))
                self.assertTrue(req.changes.max_inclusive)
                self.assertFalse(req.refs or req.changes.subcategories)
        for prompt in (
            "目前设成46.25美元的价格下限。",
            "最低价格调到46.25美金。",
            "No items below $46.25.",
            "My minimum price limit for socks is $46.25.",
        ):
            with self.subTest(prompt=prompt):
                req = parse(prompt)
                self.assertFalse(req.invalid_budget)
                self.assertEqual((req.changes.min_price, req.changes.max_price), (46.25, None))
                self.assertTrue(req.changes.min_inclusive)

    def test_only_a_scoped_monetary_verb_can_hide_a_catalog_cap(self):
        from backend.context_policy import named_spans

        vocabulary = get_lexical_index().vocabulary
        for text, item in (
            ("My price cap for a t-shirt is USD 47. Open #3.", "tshirts"),
            ("Set my spending cap for a cap to USD 47. Show #3.", "caps"),
            ("The price limit for those flip-flops is set to $47. Open #3.", "flip_flops"),
            ("My price limit for patiala pants is $47. Open #3.", "patiala"),
            ("Set the budget for a baseball cap to 47 dollars. Show #3.", "caps"),
            ("Find socks and cap this list at $47. Open #3.", "socks"),
            ("I want a cap. Cap that search at USD 47. Open #3.", "caps"),
            ("My price limit for socks is $47. Open #3.", "socks"),
            ("My budget for caps is $47. Open #3.", "caps"),
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertFalse(req.invalid_budget)
                self.assertEqual(req.refs, [3])
                self.assertEqual(req.changes.max_price, 47)
                self.assertEqual(req.changes.subcategories, {item})
                self.assertEqual([row[2] for row in named_spans(text, vocabulary)], [item])

    def test_price_subject_keeps_every_catalog_alias_and_its_item_reference(self):
        vocabulary = get_lexical_index().vocabulary
        for label, item in vocabulary.articles.items():
            for noun in sorted({label, label.replace(" ", "-")}):
                with self.subTest(noun=noun):
                    req = parse(f"The price ceiling for {noun} is USD 47. Open #3.")
                    self.assertFalse(req.invalid_budget)
                    self.assertEqual(req.refs, [3])
                    self.assertEqual(req.changes.subcategories, {item})
                    self.assertEqual((req.changes.min_price, req.changes.max_price), (None, 47))

    def test_revised_limits_keep_their_operator_across_passive_voice_and_questions(self):
        for noun, phrases in (
            (
                "max",
                (
                    "Get the ceiling updated to $63.25",
                    "Nothing should be above $63.25",
                    "上限，麻烦给我换成63.25美金可不可以？",
                    "预算要改一下，改到63.25美元。",
                    "请把本次搜索的预算重新定为63.25美元。",
                    "还是这批，不过把限价重设成63.25美金。",
                ),
            ),
            (
                "min",
                (
                    "The floor has been adjusted to $63.25",
                    "Nothing costs less than $63.25",
                    "最低价，能否替我上调至63.25美元好不好？",
                ),
            ),
        ):
            for text in phrases:
                with self.subTest(text=text):
                    req = parse(text)
                    self.assertFalse(req.invalid_budget)
                    self.assertEqual(getattr(req.changes, noun + "_price"), 63.25)
                    self.assertTrue(getattr(req.changes, noun + "_inclusive"))
                    self.assertIsNone(getattr(req.changes, ("min" if noun == "max" else "max") + "_price"))
                    self.assertEqual(req.refs, [])

    def test_courtesy_questions_cannot_authorize_negated_or_relative_amounts(self):
        for prompt in (
            "The ceiling was not raised to $22",
            "My budget was adjusted by $22",
            "My floor was changed to about $22",
            "The budget for delivery is set at $22",
            "预算，别替我调至22美元好不好？",
            "上限改为22美元不行。",
            "不要把限价更新为22美元可以不可以？",
            "上限，帮我提高22美元。",
            "不过请不要把预算重新定为22美元。",
            "不过把预算重新设为22美元不行。",
            "不过把运费重设成22美元。",
            "预算重新提高22美元。",
        ):
            with self.subTest(prompt=prompt):
                self.assertTrue(parse(prompt).invalid_budget)

    def test_scoped_price_units_keep_card_positions_and_decimal_precision(self):
        for text in (
            "My spending limit for this category is $89.50. Show item 2.",
            "Set the budget on my current selection to USD 89.50, then open the second item.",
            "I have $89.50 to spend. Open result 2.",
            "Try 89.50 dollars as our new ceiling and show me #2.",
            "I am setting a $89.50 cap. Show option #2.",
            "把这批的限价设定为89.50美元，看看第2款。",
            "我给自己留了89.50美元预算，先打开第二个。",
            "价格有变，不过现在最多愿意花89.50美元。再看第2件。",
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertFalse(req.invalid_budget)
                self.assertEqual(req.changes.max_price, 89.50)
                self.assertTrue(req.changes.max_inclusive)
                self.assertFalse(req.changes.subcategories)
                self.assertEqual(req.refs, [2])
        for text in ("The lower limit for those is $44", "最低限价44美元"):
            req = parse(text)
            self.assertFalse(req.invalid_budget)
            self.assertEqual(req.changes.min_price, 44)
            self.assertTrue(req.changes.min_inclusive)
            self.assertIsNone(req.changes.max_price)

    def test_new_absolute_ceiling_preserves_the_card_reference(self):
        for phrase in (
            "Keep them within $45.25.",
            "This page should stay within USD 45.25.",
            "I can put in 45.25 dollars, tops.",
            "The highest price I would pay is $45.25.",
            "Raise my max on this list to USD 45.25.",
            "Please cap them at 45.25 dollars.",
            "Please tighten the cap for these to $45.25.",
            "The budget should go down. Set it to $45.25.",
            "Replace only the previous budget with $45.25.",
            "Would $45.25 work as our new price ceiling?",
            "Use the old settings, with the price limit down a little to $45.25.",
            "I also have $45.25 set aside.",
            "请把最高金额放宽到45.25美元。",
            "价格上限得调低一点，改到45.25美元。",
            "我不想买超过45.25美金的。",
            "这次最多给它45.25美元。",
            "之前的筛选条件全都不要了，除了上限45.25美元以外不加其他要求。",
            "查到45.25美元为止。",
            "45.25美元也可以，别再贵了。",
            "价钱到45.25美元也没问题。",
            "还是45.25美金或以下吧。",
        ):
            with self.subTest(phrase=phrase):
                req = parse(phrase + " Show #2.")
                self.assertFalse(req.invalid_budget or req.changes.subcategories)
                self.assertEqual(req.refs, [2])
                self.assertEqual((req.changes.min_price, req.changes.max_price), (None, 45.25))
                self.assertTrue(req.changes.max_inclusive)

    def test_stock_exclusions_do_not_negate_price_or_color(self):
        for phrase in (
            "Black socks within USD 45.25, excluding those that are out of stock.",
            "Black socks, skip sold-out options. Price capped at 45.25 dollars.",
            "Leave out anything sold out, then find black socks within $45.25.",
            "Check stock for black socks with prices up to $45.25.",
            "黑袜子，超过45.25美元的和缺货的都不要。",
            "黑袜子，最高价45.25美元，没库存的就别给我看。",
            "排除售罄的，黑袜子45.25美金以内。",
            "黑袜子，不看无货的，限价调到45.25美元。",
        ):
            with self.subTest(phrase=phrase):
                req = parse(phrase)
                self.assertFalse(req.invalid_budget or req.refs)
                self.assertTrue(req.changes.in_stock and req.changes.max_inclusive)
                self.assertEqual(req.changes.subcategories, {"socks"})
                self.assertEqual(req.changes.colors, {"black"})
                self.assertEqual((req.changes.min_price, req.changes.max_price), (None, 45.25))
        for phrase in (
            "Don't exclude the out of stock options.",
            "Do not skip items that are sold out.",
            "Don't check stock for socks.",
        ):
            with self.subTest(phrase=phrase):
                self.assertFalse(parse(phrase).changes.in_stock)

    def test_independent_edits_of_both_endpoints(self):
        for phrase in (
            "Raise the floor to $18 and lower the ceiling to $45.25.",
            "The minimum on this page is $18, the maximum should go down. Please set it to $45.25.",
            "最低价提到18美元，价格上限收紧到45.25美金。",
            "下限调高到18美元，最高价改成45.25美元。",
            "低于18美元的和断货的都跳过，价格也不能贵过45.25美元。",
        ):
            with self.subTest(phrase=phrase):
                req = parse(phrase)
                self.assertFalse(req.invalid_budget or req.refs)
                self.assertEqual((req.changes.min_price, req.changes.max_price), (18, 45.25))
                self.assertTrue(req.changes.min_inclusive and req.changes.max_inclusive)

    def test_price_verbs_preserve_the_single_hat_mention(self):
        from backend.context_policy import named_spans

        vocab = get_lexical_index().vocabulary
        for phrase in (
            "Show a baseball cap within $45.25. Cap that page at $45.25. Open #1.",
            "Get caps. Please cap them at 45.25 dollars. Open #1.",
            "Find a cap. Tighten the cap on this list to USD 45.25. Open #1.",
            "找帽子，限价改到45.25美元，再看第1款。",
        ):
            with self.subTest(phrase=phrase):
                req = parse(phrase)
                self.assertFalse(req.invalid_budget)
                self.assertEqual(req.changes.max_price, 45.25)
                self.assertEqual(req.refs, [1])
                self.assertEqual(req.changes.subcategories, {"caps"})
                self.assertEqual([m[2] for m in named_spans(phrase, vocab)], ["caps"])

    def test_allowance_is_tied_to_one_named_product_and_an_explicit_maximum(self):
        for text, article in (
            ("这次为围巾预留了43美元，帮我挑这个价位以内的。", "scarves"),
            ("我能给腰带留出43美元，在这个数以内选。", "belts"),
            ("给手套留了43美元，看看这笔钱以内有什么款。", "gloves"),
            ("我准备拿出43美金买夹克，只看这个金额以内的。", "jackets"),
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertFalse(req.invalid_budget or req.refs)
                self.assertEqual(req.changes.subcategories, {article})
                self.assertEqual((req.changes.min_price, req.changes.max_price), (None, 43))
                self.assertTrue(req.changes.max_inclusive)
        for text in (
            "夹克最多卖到43美元。",
            "上限暂定为43美金。",
            "预算还是改到43美元。",
            "预算给43美元，别的无所谓。",
            "I don't plan to go over $43.",
            "The absolute maximum I can afford is $43.",
            "I have $43 at my disposal for this.",
            "Nothing should exceed $43.",
            "I'm not prepared to pay more than $43.",
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertFalse(req.invalid_budget or req.refs)
                self.assertEqual((req.changes.min_price, req.changes.max_price), (None, 43))
                self.assertTrue(req.changes.max_inclusive)

    def test_unrelated_or_ambiguous_money_does_not_authorize_a_limit(self):
        from types import SimpleNamespace

        from backend.plan_execution import bind_amount

        for text in (
            "I'm looking for a $15 cap",
            "Find items within $45.25 of that one.",
            "Within 45.25 dollars from the last price.",
            "Keep those prices within $45.25 apart.",
            "A discount of up to $45.25.",
            "Find socks with delivery fees capped at $45.25.",
            "The shipping cost should be within USD 45.25.",
            "Refunds within $45.25.",
            "I wouldn't cap these at $45.25.",
            "Never move the limit down to $45.25.",
            "Lower my ceiling by 45.25 dollars.",
            "Give it a limit of $45.25 plus tax.",
            "Within $45.25 per month.",
            "Items within $45.25 or so.",
            "Find something within CAD 45.25.",
            "Find items within 45.25 Australian dollars.",
            "Find something within $45.255.",
            "Please tighten the price cap by $45.25.",
            "Not within $45.25.",
            "I want an actual cap at $45.25.",
            "这次运费上限收紧到45.25美元。",
            "别把最高金额调低到45.25美元。",
            "没让你把价格放宽到45.25美元。",
            "差价不超过45.25美元。",
            "这件优惠最多45.25美元。",
            "我愿意为运费留出45.25美元。",
            "这回预算放宽了45.25美元。",
            "价格最高能到45.25美元左右。",
            "最高价可以到45.25欧元。",
            "买东西最多付45.255美金。",
            "我不想把钱花到45.25美元。",
            "我给皮带预留43美元买两条，看看这个数以内的。",
            "我留出43美元当邮费，在这个额度以内就行。",
            "给店员留了43美元小费，在这个金额以内找皮带。",
            "没给衣服留43美元，看看这个金额以内的。",
            "我还给围巾留了43美元当运费，在这笔钱以内看。",
            "我还给围巾留了43美元，这个数以内的不要。",
            "我没预留了43美元，在这个数以内看。",
            "不要给我预留43美元，看看这个数以内的。",
            "I have $43 at my disposal for payment.",
            "Save $43 if you spend $120.",
            "整单上限43美元，够买几件？",
            "No changing my price cap to $43.",
            "A coupon for up to $43.",
            "Don't apply the price filter. I used to have a budget of $43.",
            "Save $43 at most.",
            "Discounts of $43 or less.",
            "Warranty for under $43.",
            "Shipping, up to $43.",
            "Black socks, unless they're within $43.",
            "I need a cap. I did not cap the search at $15.",
            "Cap the cost at around $15 for now.",
            "Cap the price at $15 off.",
            "The price limit on my order is updated by $15.",
            "Try roughly a $15 limit on the current list.",
            "No need to set a $15 budget.",
            "Change the price by up to and including $15.",
            "We haven't agreed to pay up to and including $15.",
            "The delivery fee is up to $15 inclusive.",
            "Up to and including $15 off.",
            "Up to but excluding two dollars.",
            "这次运费最高出到15美元。",
            "邮费价格到15美金也可以。",
            "没说最高付到15美金。",
            "最高给到15美元左右。",
            "别把最低价格现在改到15美金。",
            "Use a limit of $15 minus tax.",
            "预算设成大约15美金。",
            "最高价格是15美元左右。",
            "可以给个15美元上下的预算吗？",
            "The budget I want to use on shipping now is $15.",
            "My shipping budget is now $15.",
            "The shipping budget for t-shirts is USD 47. Open #3.",
            "The price ceiling for a cap is 47 dollars off.",
            "Don't set my price limit for a cap to $47. Open #3.",
            "The price ceiling for that shirt is nearly $47. Open #3.",
            "Set the budget for t-shirts and belts to $47. Open #3.",
            "Set the delivery price ceiling to USD 15.",
            "The maximum we're willing to pay on this page is now $15.225.",
            "不想设15美金的价格上限。",
            "这项的运费预算给到15美元。",
            "这页预算呢，别调到15美金。",
            "先把预算给到15欧元。",
            "Increase the price limit by $15",
            "The spending limit on delivery is $15",
            "My limit for this selection is $15 off",
            "My limit for these is not $15",
            "Set the budget on my list to about $15",
            "I have $15 to spend on shipping",
            "The budget on this page is $15.205",
            "The budget for this is CAD 15",
            "把这一页的限价改成15欧元。",
            "我没说预算定在15美元。",
            "这次先别把预算调成15美元。",
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertTrue(req.invalid_budget)
                for bound in ("lt", "le", "gt", "ge"):
                    self.assertTrue(bind_amount(SimpleNamespace(bound=bound), req).invalid_budget)

    def test_omitting_prices_on_either_side_of_the_boundary(self):
        for side, inclusive, forms in (
            ("min", True, ("低于{}", "小于{}", "少于{}", "不到{}", "不足{}", "比{}还便宜")),
            ("max", True, ("高于{}", "超过{}", "大于{}", "比{}更贵")),
            ("max", False, ("至少{}", "不低于{}", "不少于{}", "{}及以上")),
            ("min", False, ("最多{}", "不超过{}", "不高于{}", "{}及以下")),
        ):
            for form in forms:
                for limit in (20, 68.50, 130):
                    for suffix in (
                        "的先跳过",
                        "的我们一律不考虑",
                        "的就不用给我了",
                        "的都不看",
                        "的咱们略过去吧",
                        "的请帮我略过",
                    ):
                        prompt = "找现货黑腰带，" + form.format(f"{limit}美元") + suffix + "。"
                        with self.subTest(prompt=prompt):
                            req = parse(prompt)
                            self.assertFalse(req.invalid_budget)
                            self.assertEqual(req.changes.colors, {"black"})
                            self.assertEqual(req.changes.subcategories, {"belts"})
                            self.assertTrue(req.changes.in_stock)
                            self.assertEqual(
                                price_bounds(req.text),
                                {
                                    f"{side}_price": limit,
                                    f"{side}_inclusive": inclusive,
                                },
                            )

    def test_lower_bound_edit_preserves_the_upper_bound(self):
        original = parse("黑夹克，价格不超过95美元，要有货")
        revised = parse("比72美元还便宜的就不用给我了")
        self.assertFalse(original.invalid_budget or revised.invalid_budget)
        updated = merge_filters(original.changes, revised.changes, revised.clear)
        self.assertEqual(updated.colors, {"black"})
        self.assertEqual(updated.subcategories, {"jackets"})
        self.assertTrue(updated.in_stock)
        self.assertTrue(updated.min_inclusive and updated.max_inclusive)
        self.assertEqual((updated.min_price, updated.max_price), (72, 95))

    def test_prefix_rejections_of_inclusive_prices(self):
        for verb in ("except", "except for", "cut out", "knock out", "screen out"):
            for direction, side in (("above", "max"), ("lower", "min")):
                prompt = f"Black jeans, {verb} those at $71.50 or {direction}"
                with self.subTest(prompt=prompt):
                    req = parse(prompt)
                    self.assertFalse(req.invalid_budget)
                    self.assertEqual(
                        price_bounds(req.text), {f"{side}_price": 71.50, f"{side}_inclusive": False}
                    )

    def test_ambiguous_rejections_do_not_silently_invert_a_filter(self):
        for prompt in (
            "If a pair of boots costs $110 or above, count it out.",
            "Over $84, screen those out",
            "夹克价格少于72美元的，这些就暂时略过去吧",
            "低于75美元的不要红色",
        ):
            with self.subTest(prompt=prompt):
                self.assertTrue(parse(prompt).invalid_budget)
        self.assertFalse(parse("网红背包").changes.colors)
        self.assertEqual(parse("白手套").changes.colors, {"white"})
        self.assertEqual(parse("比第二款便宜").refs, [2])
