"""Exercise invented stock, price and card proposals before the executor sees them."""

import unittest
from dataclasses import replace
from types import SimpleNamespace

from backend import card_scope, grounding, stock_intent
from backend.constraints import Constraints
from backend.context_policy import Context
from backend.grounding import Vote
from backend.shopping_language import filter_reply
from tests.test_grounding import best, plan, request


def inventory(action="release", margin=10, direction="to_last", bound="none"):
    return stock_intent.Instruction(*(Vote(k, margin) for k in (direction, bound, action)))


def offered(treatment="carry_budget_stock", goal="list"):
    return {"goal": {goal: 5}, "treatment": {treatment: 7}, "route": {"new": 5}}


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.context = Context(mode="list", size=3, filters=Constraints(in_stock=True, max_price=80))

    def test_price_owner_and_stock_setting_are_independent(self):
        for msg in (
            "Move the price ceiling from boots to scarves. Let me see unavailable options as well.",
            "找腰带，用上次手套的上限，库存这项别搬过来。",
        ):
            req = request(msg)
            self.assertTrue(stock_intent.supported(req), msg)
            selected = offered()
            stock_intent.apply(selected, req, self.context, inventory(), 3)
            self.assertEqual(best(selected, "treatment"), "carry_budget", msg)
            self.assertEqual(selected["availability"], "release")
            self.assertNotIn("source", selected)
            self.assertEqual(best(selected, "route"), "new")
            checked = stock_intent.bind(plan(availability="release"), req)
            self.assertIn("stock", checked.clear)
            self.assertFalse(checked.changes.in_stock)
            self.assertEqual(checked.changes.subcategories, req.changes.subcategories)

    def test_keep_a_release_local_to_a_list_and_operation(self):
        r = request("Apply the scarf limit to belts. Don't check for stock.")
        self.assertTrue(stock_intent.supported(r))
        self.assertNotIn("stock", r.clear)
        self.assertIs(stock_intent.bind(plan(), r), r)
        for bad in (
            {"route": "current", "goal": "compare", "scope": "pair"},
            {"route": "next", "goal": "more"},
        ):
            with self.assertRaises(ValueError):
                plan(availability="release", **bad)
            # Check the independent executor guard with validation bypassed.
            proposed = plan(availability="release").model_copy(update=bad)
            self.assertIs(stock_intent.bind(proposed, r), r)
        for action in ("deny", "ask", "mention", "keep"):
            result = offered()
            result["availability"] = "release"
            stock_intent.apply(result, r, self.context, inventory(action), 3)
            self.assertNotIn("availability", result)
        for context in (replace(self.context, photo=True), replace(self.context, waiting=True)):
            selected = offered()
            stock_intent.apply(selected, r, context, inventory(), 3)
            self.assertEqual(selected, offered())

    def test_high_score_cannot_clear_stock_in_an_unrelated_clause(self):
        for msg in (
            "Drop the price on in-stock products.",
            "Remove the color requirement on available coats.",
            "Keep the in-stock items without sleeves.",
            "Give me items in stock, without a price filter.",
            "Offer available rings regardless of price.",
            "I don't think we should include unavailable ones.",
            "Should we consider accepting sold-out products?",
            "Take off the price cap only. Available items are essential.",
            "I won't accept out-of-stock ones even if discounted.",
            "保留现货限制，价格都行。",
            "给有货的商品降价，暂时别改其他的。",
            "特别想看有库存的。",
            "去掉蓝色的现货。",
            "无须给有货的设预算。",
            "如果取消库存会怎样",
            "我不同意库存不限",
            "没同意，取消库存要求！",
            "我没说缺货也行。",
            "不打算考虑缺货",
            "其他条件都行只要有库存",
            "I used to include sold out items.",
            "Drop stock later, not now.",
        ):
            with self.subTest(msg=msg):
                req = request(msg)
                self.assertFalse(stock_intent.supported(req))
                result = offered()
                stock_intent.apply(result, req, self.context, inventory(margin=100), 3)
                self.assertNotEqual(result.get("availability"), "release")
                checked = stock_intent.bind(plan(availability="release"), req)
                if "stock" in checked.clear:
                    self.assertIn(filter_reply(msg, checked.clear), {"decline", "uncertain"})
                else:
                    self.assertIs(checked, req)

    def test_stock_only_signal_cannot_supply_a_price_or_make_a_search(self):
        r = request("No need to check for stock.")
        for bad in (None, inventory(margin=0), inventory("none"), inventory("mention")):
            result = offered()
            stock_intent.apply(result, r, self.context, bad, 3)
            self.assertEqual(result, offered())
        for goal in ("price", "details", "more"):
            result = offered(goal=goal)
            stock_intent.apply(result, r, self.context, inventory(), 3)
            self.assertEqual(result, offered(goal=goal))
        for bound in ("lt", "le", "ge", "gt"):
            self.assertEqual(
                stock_intent.resolve_amount(inventory(direction="new", bound=bound), r, None, 3), (r, None)
            )

    def test_a_price_operator_needs_a_model_vote_and_matching_bound(self):
        from backend.evidence import Instruction

        req = request("我说的是袜子，46美元是极限。")
        self.assertTrue(req.invalid_budget)
        vote = inventory("none", margin=5, direction="new", bound="lt")
        alternate = Instruction(
            *(Vote(k, 5) for k in ("new", "list", "other", "other", "le", "none", "none"))
        )
        self.assertEqual(stock_intent.resolve_amount(vote, req, None, 3), (req, None))
        fixed, op = stock_intent.resolve_amount(vote, req, None, 3, alternate)
        self.assertEqual((fixed.changes.max_price, fixed.changes.max_inclusive, op), (46, True, "le"))
        neither = alternate._replace(operator=Vote("lt", 10))
        self.assertEqual(stock_intent.resolve_amount(vote, req, None, 3, neither), (req, None))
        rejected = request("I have $25 per month in mind.")
        self.assertEqual(stock_intent.resolve_amount(vote, rejected, None, 3, alternate), (rejected, None))
        self.assertEqual(stock_intent.resolve_amount(vote, req, "none", 3, alternate), (req, "none"))

    def test_interrupted_search_is_not_a_released_search(self):
        pending = replace(request("Let me see sold out watches as well."), missing_topic=True)
        scores = offered()
        stock_intent.apply(scores, pending, self.context, inventory(), 3)
        self.assertEqual(scores, offered())
        r = request("Return to the jacket list that included sold-out products.")
        self.assertTrue(grounding.prior_release(r))
        self.assertFalse(stock_intent.supported(r))
        self.assertIs(stock_intent.bind(plan(availability="release"), r), r)

    def test_reports_refusals_and_questions_never_grant_permission(self):
        from itertools import product

        from backend.dialogue import Conversation
        from backend.planning import protected_action

        templates = (
            (
                (
                    "I refuse to ",
                    "I'm hesitant to ",
                    "I haven't authorized you to ",
                    "You mustn't ",
                    "I might ",
                    "Last time I said to ",
                    "No one asked you to ",
                ),
                (
                    "drop the stock filter",
                    "ignore inventory",
                    "accept sold-out products",
                    "include out-of-stock alternatives",
                    "omit the in-stock criterion",
                ),
            ),
            (
                ("不应该", "你怎么能", "假设", "没同意", "不是说", "还在考虑是否", "我没有答应"),
                ("取消库存条件", "允许缺货", "放宽库存要求", "接受暂时无货的", "不筛现货"),
            ),
        )
        for prefixes, edits in templates:
            for prefix, edit in product(prefixes, edits):
                statement = prefix + edit
                r = request(statement)
                if protected_action(r, Conversation()):
                    continue
                self.assertNotIn("stock", r.clear, statement)
                self.assertIs(stock_intent.bind(plan(availability="release"), r), r, statement)
        for statement in (
            "There's no permission to include out-of-stock items.",
            "Don't just assume unavailable options are fine.",
            "等以后我同意你才可以给我看缺货的。",
            "上周我允许缺货。",
            "没库存的款式我不会考虑。",
        ):
            r = request(statement)
            self.assertIs(stock_intent.bind(plan(availability="release"), r), r, statement)

    def test_an_old_decision_is_not_a_new_stock_requirement(self):
        r = request("Please reopen the wallet list. There was a stock filter on my other search.")
        self.assertFalse(r.changes.in_stock)
        for label in ("mention", "ask"):
            scores = offered("recall")
            scores["availability"] = "require"
            stock_intent.apply(scores, r, self.context, inventory(label), 3)
            self.assertNotIn("availability", scores)
            self.assertEqual(best(scores, "treatment"), "recall")
            req = request("Restore the in-stock wallets.")
            self.assertTrue(req.changes.in_stock)
            scores["availability"] = "require"
            stock_intent.apply(scores, req, self.context, inventory(label), 3)
            self.assertEqual(scores["availability"], "require")

    def test_independent_votes_can_confirm_a_scoped_change(self):
        r = request("Use the limit for jackets on gloves. I am open to unavailable items.")
        self.assertTrue(stock_intent.supported(r))
        agreement = (Vote("release", 8), Vote("require", 1), Vote("release", 5))
        weak = inventory("require", margin=1)
        scores = offered()
        stock_intent.apply(scores, r, self.context, weak, 3, alternatives=agreement)
        self.assertEqual(scores["availability"], "release")
        self.assertEqual(best(scores, "treatment"), "carry_budget")
        for veto in ("mention", "deny", "ask", "require"):
            guarded = offered()
            stock_intent.apply(guarded, r, self.context, inventory(veto), 3, alternatives=agreement)
            self.assertNotEqual(guarded.get("availability"), "release")
        # A purely numerical consensus still needs an authorized edit.
        for message in ("Price doesn't matter for available products.", "Why did you remove stock?"):
            guarded = offered()
            stock_intent.apply(guarded, request(message), self.context, weak, 3, alternatives=agreement)
            self.assertNotIn("availability", guarded)

    def test_a_weak_mention_and_unanimous_waivers_still_need_permission(self):
        unanimous = (Vote("release", 12),) * 4
        weak = inventory("mention", margin=4)
        for msg in (
            "I said to include out of stock items.",
            "Would you include sold out items?",
            "手套不用动，保留现货的条件。",
        ):
            scores = offered()
            stock_intent.apply(scores, request(msg), self.context, weak, 3, alternatives=unanimous)
            self.assertNotIn("availability", scores)
        r = request("Please include unavailable belts as well.")
        for action in ("ask", "deny", "mention"):
            scores = offered()
            stock_intent.apply(
                scores, r, self.context, inventory(action, margin=4), 3, alternatives=unanimous
            )
            self.assertEqual(scores.get("availability") == "release", action == "mention")
        scores = offered()
        stock_intent.apply(scores, r, self.context, weak, 3, alternatives=unanimous[:2])
        self.assertNotIn("availability", scores)

    def test_multiple_stock_clauses_must_agree(self):
        for msg in (
            "I can wait for a restock. Include sold out gloves as well.",
            "我愿意等包包补货，没货的也可以。",
        ):
            self.assertTrue(stock_intent.supported(request(msg)), msg)
        for msg in (
            "I can wait for a restock. But I still require in-stock gloves.",
            "Include sold out boots, but only in-stock gloves.",
            "I can't wait for a restock. Include sold-out items.",
            "我不能等补货，没货的也可以。",
            "让手链库存不限，手套只要有货。",
            "之前放开库存的那几双呢？",
        ):
            self.assertFalse(stock_intent.supported(request(msg)), msg)
        r = request("之前取消了库存要求的那份旧清单再发一下。")
        self.assertTrue(grounding.prior_release(r))
        self.assertIs(grounding.availability(r, "require"), r)


def reference(page="visible", goal="price", how="direct", a="second", b="third", margin=10):
    return card_scope.Reference(*(Vote(k, margin) for k in (page, goal, how, a, b)))


def page_scores(route="current", goal="price"):
    result = offered(treatment="literal", goal=goal)
    result.update(route={route: 5}, scope={"page": 4, "pair": 0}, comparison={"yes": 6, "no": 0})
    return result


class DescriptionVoting(unittest.TestCase):
    def setUp(self):
        from backend.dialogue import Conversation, Search

        self.current = Conversation(search=Search(filters=request("Gloves").changes))
        self.text = request("I need two little pieces that close a formal double cuff.")
        proposals = {"cufflinks": 0.55, "ties": 0.2}
        self.votes = {
            "purpose": proposals,
            "conditional_article": proposals,
            "described_article": proposals,
            "attribute_category": "cufflinks",
            "attribute_request": True,
            "single_list": True,
            "new_product": 0.16,
        }

    def test_weak_broad_switch_needs_independent_request_and_unanimous_category(self):
        lookup = grounding.described_product
        self.assertEqual(lookup(self.votes, self.text, self.current, "list"), "cufflinks")
        for change in (
            {"attribute_request": False},
            {"attribute_category": "ties"},
            {"single_list": False},
            {"purpose": {"ties": 0.45, "cufflinks": 0.38}},
            {"conditional_article": {"ties": 0.15, "cufflinks": 0.17}},
            {"history_ordinal": 1},
        ):
            self.assertFalse(lookup({**self.votes, **change}, self.text, self.current, "list"))
        for msg in ("Show #1 and #2.", "Change the price to $60.", "Keep the existing budget."):
            self.assertFalse(lookup(self.votes, request(msg), self.current, "list"), msg)
        self.assertFalse(lookup(self.votes, self.text, replace(self.current, pending="budget"), "list"))

    def test_apparent_comparison_needs_both_an_action_and_shape(self):
        votes = dict(self.votes, new_product=0.95, single_list=False, attribute_category="ties")
        lookup = grounding.described_product
        self.assertEqual(lookup(votes, self.text, self.current, "compare"), "cufflinks")
        self.assertFalse(lookup(votes, request("Compare the first and second."), self.current, "compare"))
        self.assertFalse(lookup(votes, self.text, self.current, "bundle"))
        self.assertFalse(lookup(dict(votes, attribute_request=False), self.text, self.current, "compare"))


class RelativeSelections(unittest.TestCase):
    def setUp(self):
        self.context = Context(mode="list", size=3, filters=Constraints(subcategories=frozenset({"belts"})))

    def test_point_to_visible_cards_without_copying_a_comparison(self):
        for msg in ("下面那两只里挑便宜的。", "Choose the lower priced of the lower pair."):
            req = request(msg)
            scores = page_scores()
            card_scope.apply(scores, req, self.context, reference(), 3)
            self.assertEqual(scores["anchors"], (2, 3))
            self.assertEqual(best(scores, "comparison"), "no")
            self.assertEqual(scores["stated_preference"], "price")
            self.assertEqual(best(scores, "route"), "current")
            scores = page_scores()
            card_scope.apply(scores, req, replace(self.context, size=2), reference(), 3)
            self.assertEqual(scores, page_scores())

    def test_focus_offsets_must_be_valid_on_the_same_page(self):
        r = request("Compare the two below that card, please.")
        refs = ("penultimate", "last")
        self.assertEqual(grounding.accept(refs, r.raw, [], 3, focus=1), [2, 3])
        self.assertFalse(grounding.accept(refs, r.raw, [], 3))
        self.assertFalse(grounding.accept(refs, r.raw, [], 3, focus=2))
        self.assertFalse(grounding.accept(refs, r.raw, [], 2, focus=1))
        self.assertFalse(grounding.accept((1, "last"), r.raw, [], 3, focus=1))
        choice = reference(goal="compare", how="other", a="penultimate", b="last")
        for active, allowed in ((1, True), (2, False), (None, False)):
            scores = page_scores(goal="compare")
            card_scope.apply(scores, r, replace(self.context, focus=active), choice, 3)
            self.assertEqual(scores.get("anchors"), refs if allowed else None)
        scores = page_scores(goal="compare")
        card_scope.apply(
            scores, r, replace(self.context, focus=1), choice._replace(page=Vote("advance", 20)), 3
        )
        self.assertNotIn("anchors", scores)

    def test_information_and_page_requests_use_separate_evidence(self):
        from backend.evidence import Instruction

        r = request("Can you tell me more about item two?")
        choice = reference("advance", "details", "other", "second", "none", margin=7)
        call = Instruction(
            *(Vote(k, 8) for k in ("advance", "details", "other", "other", "none", "second", "none"))
        )
        reading = grounding.Reading(
            *(Vote(k, 14) for k in ("visible", "details", "other", "other", "second", "none"))
        )
        # The same string can have different page predictions. Check that
        # both are executable and that neither can change item two.
        for page, expected in (("current", "current"), ("next", "next")):
            scores = page_scores(route="current", goal="details")
            card_scope.apply(
                scores,
                r,
                self.context,
                choice,
                3,
                reading=reading,
                instruction=call,
                page_vote=Vote(page, 17),
            )
            self.assertEqual(best(scores, "route"), expected)
            self.assertNotIn("anchors", scores)
        self.assertEqual(r.refs, [2])

    def test_ordinals_for_another_role_do_not_add_a_card(self):
        for msg, refs in (
            ("按第二项选择标准，从第一只和第三只里定一只。", [1, 3]),
            ("按第二项标准，从第一只和第三只里定一只。", [1, 3]),
            ("第一款和第三款一起比较，第一款排在前面。", [1, 3]),
            ("Pick from the two items you listed last.", [2, 3]),
            ("Rank the cheaper of the first and third in first place.", [1, 3]),
            ("Read the details of the glove in first place.", [1]),
            ("Compare the last two, last one first then middle.", [3, 2]),
            ("Compare the first and the first.", [1, 1]),
            ("开头先放着，对比首款之后的两款。", [2, 3]),
            ("第二件之后的两件呢？", [0]),
            ("第三款之前的两款做个比较。", [1, 2]),
        ):
            self.assertEqual(request(msg).refs, refs, msg)

    def test_new_page_coordinates_rebind_without_old_positions(self):
        context = replace(self.context, size=2, mode="pair", compared=(2, 1))
        r = request("After a page turn, select the best rated of the outer pair.", count=2)
        scores = page_scores()
        choice = reference("advance", "rating", "direct", "first", "last")
        card_scope.apply(scores, r, context, choice, 3)
        self.assertEqual(best(scores, "route"), "next")
        self.assertEqual(best(scores, "goal"), "rating")
        self.assertEqual(grounding.coordinates(scores["anchors"], 3), [1, 3])
        self.assertEqual(grounding.coordinates(scores["anchors"], 2), [1, 2])
        self.assertFalse(grounding.coordinates(scores["anchors"], 1))

    def test_no_position_on_a_new_category_or_amended_list(self):
        for msg in (
            "Can you compare two jackets on this page?",
            "翻页后从红色那两只中选便宜的。",
            "Show me wallets below $53.",
            "Only in-stock ones on this page.",
        ):
            r = request(msg)
            self.assertFalse(card_scope.eligible(self.context, r), msg)
        r = request("Please compare both ends of the next page.")
        for view in (
            replace(self.context, waiting=True),
            replace(self.context, photo=True),
            replace(self.context, size=0),
        ):
            self.assertFalse(card_scope.eligible(view, r))

    def test_two_valid_positions_do_not_supply_a_missing_criterion(self):
        for prior in ("unsure", "rating"):
            scores = page_scores(goal=prior)
            card_scope.apply(
                scores,
                request("Which is better, the second or the third?"),
                self.context,
                reference(goal="rating"),
                3,
                order=(Vote("visible", 12), Vote("unsure", 10)),
            )
            self.assertEqual(scores, page_scores(goal=prior))

    def test_referring_to_previous_comparison_does_not_cancel_a_repeat(self):
        view = replace(self.context, mode="pair", compared=(2, 1))
        pair = reference("compared", "price", "direct", "none", "none")
        for how, msg, expected in (
            ("compare", "Compare that pair again, then choose the cheaper item.", "yes"),
            ("direct", "Choose the cheaper item from that pair.", "no"),
        ):
            scores = page_scores()
            card_scope.apply(
                scores,
                request(msg),
                view,
                pair,
                3,
                reading=SimpleNamespace(before=Vote(how, 12)),
                instruction=SimpleNamespace(prelude=Vote(how, 8)),
                comparison=Vote("no", 9),
            )
            self.assertEqual(best(scores, "scope"), "pair")
            self.assertEqual(best(scores, "comparison"), expected)

    def test_missing_pair_never_reuses_two_cards_from_another_page(self):
        r = request("I'd go with the better reviewed one of that pair.")
        pair = reference("compared", "rating", "direct", "none", "none")
        scores = page_scores()
        card_scope.apply(scores, r, self.context, pair, 3)
        self.assertEqual(scores, page_scores())
        view = replace(self.context, mode="pair", compared=(2, 1))
        scores["anchors"] = (1, 3)
        card_scope.apply(scores, r, view, pair, 3)
        self.assertNotIn("anchors", scores)
        self.assertEqual(best(scores, "scope"), "pair")
        self.assertEqual(best(scores, "goal"), "rating")
        scores = page_scores(route="next")
        card_scope.apply(scores, r, view, pair, 3)
        self.assertEqual(scores, page_scores(route="next"))

    def test_an_exclusion_or_an_invalid_ordinal_cannot_be_filled_in(self):
        for msg in (
            "I want you to compare the lower pair. Leave out #2.",
            "Compare #4 and #5.",
            "Compare #2 with #2.",
        ):
            scores = page_scores()
            card_scope.apply(scores, request(msg), self.context, reference(), 3)
            self.assertNotIn("anchors", scores, msg)
        scores = page_scores()
        card_scope.apply(scores, request("Please compare #1 and #3."), self.context, reference(), 3)
        self.assertNotIn("anchors", scores)

    def test_first_and_last_preferences_remain_distinct_after_a_detour(self):
        r = request("Which of the lower pair fits my old choice?")
        view = replace(self.context, original="rating", criterion="price")
        for label, goal in (("initial", "rating"), ("prior", "price")):
            scores = page_scores()
            card_scope.apply(scores, r, view, reference(goal=label), 3)
            self.assertEqual(best(scores, "goal"), goal)
            self.assertEqual(scores["stated_preference"], goal)
            scores = page_scores()
            card_scope.apply(scores, r, self.context, reference(goal=label), 3)
            self.assertEqual(scores, page_scores())


class TwoBudgetOwners(unittest.TestCase):
    def setUp(self):
        from backend.dialogue import Conversation, Search, Topic
        from backend.retrieval import get_lexical_index

        self.vocabulary = get_lexical_index().vocabulary
        self.active = Constraints(subcategories=frozenset({"wallets"}), max_price=88, in_stock=True)
        self.saved = Constraints(subcategories=frozenset({"gloves"}), max_price=51, max_inclusive=False)
        self.state = Conversation(
            search=Search(filters=self.active), topics=(Topic(self.saved, "rating", "price"),)
        )
        self.context = Context(
            mode="list", size=3, topics=(("gloves", "rating", "price"),), filters=self.active
        )

    def read(self, msg, binding, lead=10):
        from backend.qwen_policy import transfer_source

        req = request(msg)
        names = self.vocabulary.topic_order(req.text, req.changes.subcategories)
        scores = offered("carry_budget")
        scores.update(target={"first": 5, "last": 4}, source={"current": 7, "saved": -2})
        stock_intent.resolve_owner(
            scores, req, self.context, inventory(direction=binding, margin=lead), names, 3
        )
        role = best(scores, "target")
        how = best(scores, "treatment")
        return req, plan(target=role, treatment=how, source=transfer_source(scores, how, role))

    def test_context_can_supply_the_recipient_of_a_predicted_transfer(self):
        from backend.plan_execution import bind_topic

        r = request("Can I see gloves once more, this time matching the budget of wallets?")
        names = self.vocabulary.topic_order(r.text, r.changes.subcategories)
        scores = offered("recall")
        scores["target"] = {"first": 4, "last": 3}
        # Both heads indicate a transfer, with a weak target margin.
        # A separate strong contextual vote indicates the recipient.
        stock_intent.resolve_owner(
            scores,
            r,
            self.context,
            inventory(direction="to_last", margin=1),
            names,
            3,
            owner=Vote("to_last", 1),
            contextual={"first": 12, "last": 1},
        )
        target = best(scores, "target")
        strategy = best(scores, "treatment")
        self.assertEqual((target, strategy), ("first", "carry_budget"))
        bound = bind_topic(plan(target=target, treatment=strategy), r, self.state, self.vocabulary)
        self.assertEqual(bound.source_filters, self.active)
        self.assertEqual(bound.carry, {"budget"})

    def test_prediction_can_separate_a_date_from_a_second_product(self):
        r = request("Show gloves at the price ceiling I set before we tried wallets.")
        names = self.vocabulary.topic_order(r.text, r.changes.subcategories)
        from backend.qwen_policy import transfer_source

        for date, expected in (("saved", "target"), ("transfer", "")):
            scores = offered("carry_budget")
            scores["target"] = {"first": 6, "last": 1}
            stock_intent.resolve_owner(
                scores,
                r,
                self.context,
                inventory(direction="to_first"),
                names,
                3,
                contextual={"first": 15, "last": 2},
                order=(Vote(date, 12), Vote("other", 3)),
            )
            role = best(scores, "target")
            self.assertEqual(role, "first")
            self.assertEqual(transfer_source(scores, best(scores, "treatment"), role), expected)

    def test_each_mention_can_refer_to_its_own_price(self):
        from backend.plan_execution import bind_topic

        for msg, side in (
            ("Use the old budget for gloves. Put wallets aside.", "first"),
            ("Set wallets aside and look up gloves at their own price limit.", "last"),
        ):
            req, own = self.read(msg, "own_" + side)
            self.assertEqual((own.target, own.source, own.reopens_topic), (side, "target", True))
            choice = bind_topic(own, req, self.state, self.vocabulary)
            self.assertEqual(choice.source_filters, self.saved)
            self.assertEqual(choice.carry, {"budget"})
            self.assertEqual(choice.changes.subcategories, self.saved.subcategories)
            # Keep the recipient fixed, change only the model's selected
            # budget source and verify the executor takes the other price.
            req, other = self.read(msg, "to_" + side)
            self.assertEqual((other.target, other.source, other.reopens_topic), (side, "", False))
            loan = bind_topic(other, req, self.state, self.vocabulary)
            self.assertEqual(loan.source_filters, self.active)
            self.assertEqual(loan.changes.subcategories, choice.changes.subcategories)

    def test_named_contrast_cannot_fill_missing_or_suspended_price(self):
        from backend.plan_execution import bind_topic

        req, p = self.read("手套按自己那会的预算走，钱包之后再看。", "own_first")
        evicted = replace(self.state, topics=())
        self.assertTrue(bind_topic(p, req, evicted, self.vocabulary).missing_topic)
        pending = self.state.suspend_price("gloves")
        answer = bind_topic(p, req, pending, self.vocabulary)
        self.assertTrue(answer.invalid_budget)
        self.assertIsNone(answer.source_filters.max_price)
        self.assertEqual(pending.filters, self.active)

    def test_cannot_use_contrast_to_restore_unrequested_fields(self):
        for treatment in ("carry_filters", "carry_brand", "recall"):
            with self.assertRaises(ValueError):
                plan(treatment=treatment, target="first", source="target")
        with self.assertRaises(ValueError):
            plan(treatment="carry_budget", source="target")
        with self.assertRaises(ValueError):
            plan(treatment="carry_budget", target="middle", source="target")
        for msg in (
            "Gloves for up to $42 and wallets too.",
            "Find gloves, socks and wallets on their old price limits.",
            "Do we have wallets and gloves in the catalogue?",
        ):
            req = request(msg)
            names = self.vocabulary.topic_order(req.text, req.changes.subcategories)
            scores = offered()
            scores.update(target={"first": 0, "last": 1})
            stock_intent.resolve_owner(
                scores, req, self.context, inventory(direction="own_first"), names, 3
            )
            self.assertNotIn("named_owner", scores, msg)


class LocalPermissions(unittest.TestCase):
    def test_allow_browsing_with_a_separate_inventory_instruction(self):
        from backend.dialogue import Conversation
        from backend.planning import protected_action

        for msg in (
            "Can we revisit jackets? Just the price limit, no stock filter.",
            "靴子能按袜子的预算找吗？库存限制不用管。",
        ):
            req = request(msg)
            self.assertIn("stock", req.clear)
            self.assertIsNone(protected_action(req, Conversation()), msg)
        for msg in (
            "Can we drop the stock filter?",
            "你能去掉库存要求吗？",
            "Can we revisit the gloves? I might drop the stock filter.",
        ):
            self.assertEqual(protected_action(request(msg), Conversation()).name, "ask_clarification")

    def test_a_choice_does_not_authorize_a_purchase(self):
        from backend.dialogue import Conversation
        from backend.planning import protected_action

        state = Conversation(visible=("1", "2", "3"))
        for msg in (
            "I would buy the cheaper pair. Make a recommendation and pick one.",
            "Between them I'd buy the better rated item. What do you recommend?",
        ):
            self.assertIsNone(protected_action(request(msg), state), msg)
        for msg in (
            "Pick one and buy it.",
            "I'd buy the cheaper one. Please pick one and add it to my cart.",
            "Choose for me. Then buy the higher rated one.",
            "I would buy the cheaper pair. Pick it and place the order.",
        ):
            self.assertEqual(protected_action(request(msg), state).name, "read_only")

    def test_a_question_about_an_earlier_list_cannot_store_a_preference(self):
        from backend import memory, personalization
        from backend.dialogue import Conversation

        state = Conversation(visible=("1", "2", "3"))
        profile = personalization.default_profile()
        for msg in (
            "Remember the wallets? Reopen that list.",
            "Remember those gloves? Could we see them again?",
            "记住手套吗？能否恢复那页？",
        ):
            self.assertIsNone(memory.handle(request(msg), state, profile, {}), msg)
        for msg in (
            "Remember my preference for gloves? Reopen that list.",
            "Remember that I prefer red wallets?",
            "记住我的偏好了吗？再看看手套。",
        ):
            reply = memory.handle(request(msg), state, profile, {})
            self.assertEqual(reply.tool, "memory_status", msg)
            self.assertFalse(reply.write)
        self.assertEqual(profile, personalization.default_profile())


class PriceLanguage(unittest.TestCase):
    def test_product_and_limit_are_different_spans(self):
        from backend.context_policy import named_spans
        from backend.retrieval import get_lexical_index

        vocabulary = get_lexical_index().vocabulary
        for msg, article, inclusive in (
            ("Cap the price for watches at $49 inclusive.", "watches", True),
            ("Please cap our spending on scarves at $49 exclusive.", "scarves", False),
            ("Cap the price for caps at $49.", "caps", True),
            ("I would like a cap for under $49.", "caps", False),
            ("Find me a cap priced at most $49.", "caps", True),
        ):
            req = request(msg)
            self.assertFalse(req.invalid_budget, msg)
            self.assertEqual(req.changes.subcategories, {article}, msg)
            self.assertEqual([key for _, _, key in named_spans(msg, vocabulary)], [article], msg)
            self.assertEqual((req.changes.max_price, req.changes.max_inclusive), (49, inclusive))

    def test_demonstrative_must_refer_to_the_same_endpoint(self):
        for msg, side in (
            ("手套的上限改为72美元，不包括这个数。", "max"),
            ("夹克上限降低到72美元，但不含这个价格。", "max"),
            ("换个条件，最高价是72美元，但不算这个数。", "max"),
            ("手套最低价为72美元，不包括这个数。", "min"),
        ):
            r = request(msg)
            self.assertFalse(r.invalid_budget, msg)
            self.assertEqual(getattr(r.changes, side + "_price"), 72, msg)
            self.assertFalse(getattr(r.changes, side + "_inclusive"), msg)

    def test_price_guard_survives_attempted_rebinding(self):
        from backend.plan_execution import bind_literal

        for msg in (
            "Find a scarf. Cap the price of shipping at $49.",
            "Cap the cost of delivery at $49.",
            "Yesterday I tried to cap my spending at $49.",
            "Do not cap the price for watches at $49.",
            "我不要上限改为49美元，不包括这个数。",
            "上限改为49美元，不包括45美元。",
            "上次上限是49美元，不含本数。",
        ):
            r = request(msg)
            self.assertTrue(r.invalid_budget, msg)
            for op in ("gt", "lt", "ge", "le"):
                self.assertIs(bind_literal(op, r), r, msg)
