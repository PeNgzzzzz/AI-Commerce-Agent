"""Evidence boundaries for field bindings and references on a saved page."""

import os
import unittest
from dataclasses import replace

from backend import clauses, grounding
from backend.constraints import Constraints
from backend.context_policy import REFERENCE_MARGIN, Context
from backend.dialogue import Conversation, Search, Topic
from backend.grounding import Vote
from backend.plan_execution import bind_amount, bind_filters, bind_literal
from backend.planning import protected_action
from backend.prices import supports_operator
from backend.retrieval import get_lexical_index
from backend.shopping_language import filter_reply
from tests.test_grounding import best, plan, request


def proposal(binding="restore", operator="none", stock="other", confidence=12.0):
    return clauses.Reading(*(Vote(k, confidence) for k in (binding, operator, stock)))


class LiteralBoundaries(unittest.TestCase):
    def test_purchase_advice_preserves_separate_checkout_commands(self):
        for message in (
            "比较第二款和第三款，你推荐购买哪一款？",
            "我想看看第二款和第一款，建议我购买价格便宜的那件。",
            "请在这两双鞋中推荐购买评价好的那双。",
        ):
            with self.subTest(message=message):
                self.assertIsNone(protected_action(request(message), Conversation()))
        for message in (
            "帮我购买评价最高的那款。",
            "请购买评分最好的鞋。",
            "你推荐购买哪个？帮我购买第二个。",
            "建议我购买哪款，再下单。",
        ):
            with self.subTest(message=message):
                self.assertEqual(protected_action(request(message), Conversation()).name, "read_only")

    def test_plan_and_execution_agree_on_the_literal_and_strictness(self):
        for text in (
            "I need boots. My allowance is $61.",
            "Try blouses instead. I have $61 per item.",
            "Try rings now. Set aside $61.",
            "We've put aside $61 per item.",
            "I can spend $61 on jeans.",
            "I can afford $61.",
            "I have another $61 per item for gloves.",
            "We have a separate $61 per pair for socks and need stock.",
            "Looking for shirts. I have $61 left per shirt.",
            "找钱包，61美元是我能给的最高价。",
            "Lower the amount to $61.",
            "Show me polos. I have $61 left to spend.",
            "Limit the spend to $61 and keep the color.",
            "I'm looking for a laptop bag. I can spend $61.",
            "Look again for gloves. The allowance per pair went down to $61.",
            "The allowance per shirt went down to $61.",
            "看一下包，最高按61美元算。",
            "我的最高出价是61美元。",
            "帽子，每件按61美金。",
            "裤子还是原先的，预算缩到61美元。",
            "这次用别的，最高给到61美金。",
            "手表单价上限是61美元。",
            "每个就给61美元的预算，看看背包。",
        ):
            with self.subTest(text=text):
                req = request(text)
                resolved, op = clauses.resolve_amount(proposal(operator="le"), req, REFERENCE_MARGIN)
                if req.invalid_budget:
                    self.assertEqual(op, "le")
                    self.assertEqual(bind_amount(plan(bound=op), req), resolved)
                    self.assertIs(bind_literal("ge", req), req)
                    self.assertIs(bind_literal("lt", req), req)
                else:
                    self.assertIsNone(op)
                self.assertFalse(resolved.invalid_budget)
                self.assertEqual(resolved.changes.max_price, 61)
                self.assertTrue(resolved.changes.max_inclusive)
                self.assertIsNone(resolved.changes.min_price)
                self.assertEqual(resolved.refs, [])

    def test_uncommitted_money_cannot_become_a_cap(self):
        for text in (
            "Wallets, the allowance of $61 is for tax.",
            "The shipping allowance is $61.",
            "An allowance of $61 off the price.",
            "Why would I set aside $61?",
            "Perhaps set aside $61.",
            "I'm wondering whether to set aside $61.",
            "On my last order, I could spend $61.",
            "也许每件按61美元。",
            "还在考虑每件能花61美金。",
            "I could not set aside $61.",
            "I might set aside $61 for wallets.",
            "I used to set aside $61.",
            "I had set aside $61 last year.",
            "What if I set aside $61 for delivery?",
            "I'd like a price decrease. Lower the amount by $61.",
            "I can spend $61 more.",
            "I can spend $61 per month.",
            "I can spend $61 each week.",
            "$61 is the fee, not my price limit.",
            "We've set aside $61 total for two.",
            "I can spend $61 less.",
            "My friend said I can pay $61, but I'm undecided.",
            "If I can spend $61, what is the tax?",
            "I can spend $61 excluding shipping.",
            "My minimum allowance is $61.",
            "I was thinking of an allowance of $61.",
            "I'm not budgeting $61.",
            "I have $61 per item as a discount.",
            "I've got $61 available per day. I still need gloves.",
            "I have $61 left per week for belts.",
            "I have another $61 to spend on shoes.",
            "We have another $61 per pair for shipping.",
            "I have $61 left per belt on top of my old limit.",
            "I have another $61 per item for gloves in addition to the existing price.",
            "I have another $61 per item for gloves. I'm undecided.",
            "I had $61 left per shirt.",
            "我上回买衬衫时61美元是我能给的最高价。",
            "最高按61美元算吗？",
            "不是最高按61美元算。",
            "上回每件按61美金算的。",
            "上一次最高按61美元算。",
            "没说每样能花61美元。",
            "最高按61美元算，运费另外算。",
            "假设每件给61美元。",
            "单件按61美元算，不过还没有确定。",
            "最高出价是61美金左右。",
            "每件按61元人民币。",
            "把运费预算缩到61美金。",
            "库存不限是我同意的，预算不是61美元。",
            "我还没想好，最高按61美元算可能行。",
            "另外给我降低61美元。",
            "我能接受61美金吗？",
            "每件按61美元算，含税。",
            "钱包只有61美元。",
        ):
            with self.subTest(text=text):
                req = request(text)
                self.assertTrue(req.invalid_budget)
                for op in ("le", "lt", "ge", "gt", "none", "reject"):
                    self.assertIs(bind_literal(op, req), req)
                    resolved, _ = clauses.resolve_amount(proposal(operator=op), req, REFERENCE_MARGIN)
                    self.assertIs(resolved, req)

    def test_a_stated_floor_wins_over_a_conflicting_ceiling(self):
        for text in ("I can spend $61 or more.", "每件按61美元以上的查。"):
            req = request(text)
            self.assertFalse(req.invalid_budget)
            self.assertIsNone(req.changes.max_price)
            self.assertEqual((req.changes.min_price, req.changes.min_inclusive), (61, True))
            self.assertIs(bind_literal("le", req), req)
            self.assertEqual(clauses.resolve_amount(proposal(operator="le"), req, 3), (req, None))

    def test_a_weak_prediction_cannot_license_spending(self):
        req = request("帮我查棒球帽，最高按2美元算。")
        self.assertEqual(req.refs, [])
        self.assertTrue(req.invalid_budget)
        self.assertTrue(supports_operator(req.raw, "le"))
        for reading in (None, proposal(operator="le", confidence=0.1), proposal(operator="ge")):
            self.assertEqual(clauses.resolve_amount(reading, req, 3), (req, None))
        self.assertEqual(clauses.resolve_amount(proposal(operator="reject"), req, 3), (req, "none"))
        known = request("Try an amount strictly under $88.")
        self.assertEqual(clauses.resolve_amount(proposal(operator="ge"), known, 3), (known, None))
        self.assertFalse(known.changes.max_inclusive)
        # A second number is a real card. An ambiguous amount still
        # cannot borrow that reference as its value.
        compound = request("看看手套，每双按48美金，第二双的介绍呢？")
        self.assertEqual(compound.refs, [2])
        self.assertIs(bind_literal("le", compound), compound)

    def test_local_qualifiers_do_not_create_spurious_names(self):
        for text in (
            "Raise the cap on our list to below $52.",
            "Tighten the cap on these to less than $52.",
            "Back to the same page, except this time we want the price below $52.",
        ):
            req = request(text)
            self.assertFalse(req.invalid_budget, text)
            self.assertEqual((req.changes.max_price, req.changes.max_inclusive), (52, False), text)
            self.assertFalse(req.changes.subcategories, text)
        for text in (
            "Buy a baseball cap.",
            "A new cap for summer.",
            "Wallets and a cap.",
            "Find a $40 cap.",
        ):
            self.assertIn("caps", request(text).changes.subcategories, text)
        self.assertEqual(
            request("Reopen backpacks with their own lowered cap.").changes.subcategories, {"backpacks"}
        )

    def test_page_groups_are_resolved_against_the_visible_length(self):
        for text, expected in (
            ("第二、三件更推荐哪个？", [2, 3]),
            ("第三与二双放一起看。", [3, 2]),
            ("前后两件按评分选。", [1, 3]),
            ("后面这两件比较一下。", [2, 3]),
            ("前面两双有什么区别？", [1, 2]),
            ("开头那件先排除，后面两件选个便宜的。", [2, 3]),
            ("Of the last two items, start with number three.", [3, 2]),
            ("The bottom two starting from #2.", [2, 3]),
            ("Last two, beginning with #1.", [0]),
            ("Look at the new leader on this page.", [1]),
            ("The outer two options.", [1, 3]),
            ("Use my last terms for jackets.", []),
            ("Review the original price after my second reduction.", []),
            ("How I chose my first scarves, using #2 and #3.", [2, 3]),
            ("The first and last scarves I chose.", [1, 3]),
            ("The priority I first applied to shoes, choosing between the top two pairs.", [1, 2]),
            ("The approach I last used for gloves, choosing the first and third.", [1, 3]),
            ("From the last and first ones I chose.", [3, 1]),
        ):
            self.assertEqual(request(text).refs, expected, text)
        self.assertEqual(request("最后两双。", 2).refs, [1, 2])
        self.assertEqual(request("前后两件按评分选。", 2).refs, [1, 2])
        self.assertEqual(request("Last two, starting with #3.", 2).refs, [0])


class InventoryPermission(unittest.TestCase):
    def test_independent_stock_change_after_a_shopping_question(self):
        for text in (
            "Are there wool socks below $84? Ignore stock for this list.",
            "With the earlier budget, what jeans would you recommend? No stock requirement for these.",
            "What watches do you suggest? Ignore stock.",
        ):
            req = request(text)
            self.assertIn("stock", req.clear, text)
            self.assertIsNone(protected_action(req, Conversation()), text)
        for text in (
            "Are there in-stock jeans? Ignore stock.",
            "Are there any filters to remove? No stock requirement for these.",
            "What gloves would you suggest if available? Ignore stock.",
            "Should we change our list? Ignore stock.",
            "Are there boots? Can I remove the stock filter?",
            "Are there boots? Do not ignore stock.",
            "别把手套改成不限制库存。",
            "不允许取消现货要求。",
        ):
            self.assertIn(filter_reply(text, {"stock"}), {"decline", "uncertain"}, text)

    def test_inventory_instruction_may_name_restriction_before_stock(self):
        for text in (
            "Switch off the stock filter on shoes.",
            "Find ties, removing the stock condition.",
            "Bring my wallets back. I no longer need them to be in stock.",
            "Could I see scarves? Take the availability restriction off.",
            "Find socks. Cancel our restriction on stock.",
            "For shirts, drop the requirement about availability.",
            "再查一次手套，库存这条筛选先关掉。",
            "我想再看靴子，撤掉只要现货的限制。",
            "查围巾，别再要求有库存。",
            "看看之前的包，有货没货的款式都展示。",
        ):
            req = request(text)
            result = grounding.availability(req, "release")
            self.assertIn("stock", result.clear, text)
            self.assertFalse(result.changes.in_stock, text)
            self.assertNotIn(filter_reply(text, result.clear), {"decline", "uncertain"}, text)
            self.assertIs(grounding.availability(req, "require"), req)
        for text in (
            "For ties do not turn the availability requirement off.",
            "Maybe switch off the in-stock filter on boots.",
            "We may turn off the stock requirement later.",
            "I haven't decided whether to remove the requirement about stock.",
            "I'm unsure whether to drop the stock filter.",
            "我还没决定是否要关掉只看现货的要求。",
            "我还在想能否撤掉只要现货的规定。",
            "I'd like to know if I can switch off the stock filter.",
            "Turn the stock notifications off.",
            "Look for shirts without dropping the stock requirement.",
            "I am thinking about removing the availability restriction.",
            "I don't need them to be available anymore, but keep the stock filter.",
            "Do I need them to be in stock?",
            "Do we still need them to be available?",
            "Can I switch off the stock filter on watches?",
            "Turn off the stock filter but show only in-stock hats.",
            "Remove the requirement on price. Stock is mandatory.",
            "I'm wondering whether to drop my restriction on availability.",
            "Do you have hats in stock? Turn the stock filter off.",
            "别给我关掉只看现货的要求。",
            "库存这项请取消吗？",
            "有货没货的选项都能列出来吗？",
            "查手套，我没让你撤掉只要现货的规定。",
            "现货这项请取消，不过只给我有货的。",
        ):
            req = request(text)
            self.assertIs(grounding.availability(req, "release"), req, text)

    def test_negative_copy_is_distinct_from_a_veto_on_removal(self):
        for text in (
            "替我查帽子，库存也不限制。",
            "查帽子，现货不必沿用。",
            "借用袜子的价位搜帽子，现货这个条件不跟过去。",
            "还原手套，库存要求这次不用管。",
            "改查帽子，别转库存条件，不要求有货。",
            "帮我找帽子，有货没货都要看。",
        ):
            req = request(text)
            released = grounding.availability(req, "release")
            self.assertIn("stock", released.clear, text)
            self.assertFalse(released.changes.in_stock, text)
            self.assertIs(grounding.availability(req, "require"), req, text)
            self.assertFalse(grounding.may_copy_stock(req), text)
        for text in (
            "查帽子，不能取消库存条件。",
            "查帽子，不允许忽略现货。",
            "手套是不是有货没货都能查？",
            "现货这项不必沿用吗？",
            "保留库存要求，其他有货没货都看。",
            "查帽子，库存别跟着，另外必须有货。",
            "查帽子，现货不必沿用，不能取消库存条件。",
        ):
            req = request(text)
            self.assertIs(grounding.availability(req, "release"), req, text)


class JointReadings(unittest.TestCase):
    def setUp(self):
        self.active = Constraints(subcategories=frozenset({"wallets"}), max_price=72, in_stock=True)
        self.saved = Constraints(subcategories=frozenset({"gloves"}), max_price=109, max_inclusive=False)
        self.conversation = Conversation(
            search=Search(filters=self.active), topics=(Topic(self.saved, "price", "rating"),)
        )
        self.context = Context(
            mode="list", size=3, topics=(("gloves", "price", "rating"),), filters=self.active
        )
        self.scores = {
            "route": {"new": 7, "current": 4, "edit": 0, "next": 1},
            "goal": {"list": 7, "price": 0, "compare": 1},
            "treatment": {
                "literal": 0,
                "recall": 0,
                "carry_stock": 14,
                "carry_budget": 2,
                "carry_budget_stock": 1,
            },
            "source": {"current": 5, "saved": 0},
        }

    def test_refine_source_only_with_compatible_addresses(self):
        prior = (Vote("active", 5), Vote("keep", 5))
        req = request("Bring back the gloves and ignore stock.")
        reading = proposal("restore", stock="release")
        basis, stock = clauses.combine(prior, reading, req, ["gloves"], 3)
        self.assertEqual((basis.label, stock.label), ("resume", "release"))
        other = proposal("to_first", stock="release")
        self.assertEqual(clauses.combine(prior, other, req, ["gloves"], 3)[0], prior[0])
        self.assertEqual(clauses.combine(prior, other, req, ["gloves", "wallets"], 3)[0].label, "to_first")
        self.assertEqual(clauses.combine(prior, None, req, ["gloves"], 3), prior)
        for role in ("new", "revise", "other", "stock_only"):
            self.assertEqual(clauses.combine(prior, proposal(role), req, ["gloves"], 3), prior)
        priced = request("Gloves for at most $71")
        self.assertEqual(clauses.combine(prior, proposal("own"), priced, ["gloves"], 3), prior)
        self.assertEqual(clauses.combine(prior, proposal("revise"), priced, ["gloves"], 3)[0].label, "edit")

    def test_complete_return_does_not_replace_an_early_price_by_the_current_one(self):
        req = request("I want my gloves back with their earlier budget and the stock setting.")
        for reading in (None, proposal(confidence=1), proposal("stock_only"), proposal("other")):
            clauses.apply(self.scores, reading, req, self.context, ["gloves"], REFERENCE_MARGIN)
            self.assertEqual(best(self.scores, "treatment"), "carry_stock")
        clauses.apply(self.scores, proposal(stock="keep"), req, self.context, ["gloves"], REFERENCE_MARGIN)
        self.assertEqual(best(self.scores, "treatment"), "recall")
        self.assertNotIn("source", self.scores)
        actual = plan(treatment=best(self.scores, "treatment"))
        vocabulary = get_lexical_index().vocabulary
        result = bind_filters(actual, req, self.conversation, vocabulary)
        self.assertEqual(result.source_filters, self.saved)
        absent = bind_filters(actual, req, replace(self.conversation, topics=()), vocabulary)
        self.assertTrue(absent.missing_topic)
        interrupted = self.conversation.suspend_price("gloves")
        pending = bind_filters(actual, req, interrupted, vocabulary)
        self.assertTrue(pending.invalid_budget)
        self.assertEqual(interrupted.filters, self.active)
        self.assertEqual(interrupted.topics[0].first_priority, "price")

    def test_owner_vote_may_have_replaced_the_recall_score(self):
        req = request("Bring my gloves back with the same settings.")
        options = self.scores["treatment"]
        options["carry_budget"] = options.pop("recall") + 17
        for owners in ({}, {"current": 22, "saved": 5}, {"current": 22, "recall": 3}):
            self.scores["source"] = owners
            clauses.apply(self.scores, proposal(), req, self.context, ["gloves"], REFERENCE_MARGIN)
            self.assertEqual(best(self.scores, "treatment"), "carry_budget")
        self.scores["source"] = {"current": 22, "recall": 17}
        clauses.apply(self.scores, proposal(), req, self.context, ["gloves"], REFERENCE_MARGIN)
        self.assertEqual(best(self.scores, "treatment"), "recall")
        self.assertNotIn("source", self.scores)

    def test_availability_prediction_is_validated_even_on_an_explicit_price(self):
        req = request("Gloves stocked now under $92.")
        clauses.apply(self.scores, proposal("new", "lt", "require"), req, self.context, ["gloves"], 3)
        self.assertEqual(self.scores["availability"], "require")
        bound = bind_filters(
            plan(availability="require"), req, self.conversation, get_lexical_index().vocabulary
        )
        self.assertTrue(bound.changes.in_stock)
        self.assertEqual((bound.changes.max_price, bound.changes.max_inclusive), (92, False))
        for text in (
            "Get gloves and do not ignore stock.",
            "Back to gloves. Can I ignore stock?",
            "Gloves please.",
        ):
            self.scores.pop("availability", None)
            req = request(text)
            clauses.apply(self.scores, proposal(stock="release"), req, self.context, ["gloves"], 3)
            self.assertNotIn("availability", self.scores)
            self.assertIs(grounding.availability(req, "release"), req)

    def test_both_sources_and_two_independent_stock_decisions_survive_another_detour(self):
        from backend.dialogue import merge_filters

        lookup = get_lexical_index()
        catalog = list(lookup.by_id.values())

        def inventory(name):
            items = tuple(
                p
                for p in catalog
                if p["subcategory"] == name
                and p["price"] < self.active.max_price
                and p["inventory_status"] == "in_stock"
            )[:3]
            self.assertTrue(items)
            return items

        # Choose valid cards for this example so the state can be saved.
        state = replace(
            self.conversation, visible=inventory("wallets"), first_priority="rating", last_priority="price"
        )
        for saved in (False, True):
            for release in (True, False):
                donor = self.saved if saved else self.active
                req = request(
                    (
                        "Show gloves on their own earlier budget."
                        if saved
                        else "Show gloves using the budget on this page."
                    )
                    + (" Ignore stock." if release else " Only items in stock.")
                )
                strategy = plan(
                    treatment="carry_budget",
                    source="saved" if saved else "",
                    availability="release" if release else "require",
                )
                result = bind_filters(strategy, req, state, lookup.vocabulary)
                self.assertFalse(result.missing_topic)
                fields = merge_filters(result.source_filters, result.changes, result.clear)
                self.assertEqual(
                    fields, replace(donor, subcategories=self.saved.subcategories, in_stock=not release)
                )
                opened = state.new_page(
                    Search(filters=fields),
                    fresh=True,
                    restore=strategy.reopens_topic,
                    products=inventory("gloves"),
                )
                self.assertEqual(opened.topics[0].filters, self.active)
                returned = opened.new_page(
                    Search(filters=self.active), fresh=True, restore=True, products=state.visible
                )
                self.assertEqual(returned.topics[0].filters, fields)
                self.assertEqual((returned.first_priority, returned.last_priority), ("rating", "price"))
                saved_topic = returned.topics[0]
                self.assertEqual(
                    (saved_topic.first_priority, saved_topic.last_priority),
                    ("price", "rating") if saved else (None, None),
                )


class CorroborationTests(unittest.TestCase):
    def test_two_page_predictions_survive_a_contrary_grounding_update(self):
        from backend import temporal
        from tests.test_grounding import votes

        ctx = Context(mode="list", size=3, filters=Constraints(subcategories=frozenset({"gloves"})))

        def browse(original, page, rival, weight, text="Compare entry one and entry three."):
            # The route at this point already includes the grounding vote.
            after = "current" if rival == "visible" else "next"
            scores = {
                "route": {"current": 1, "next": 1, after: weight + 1, "new": 0},
                "anchors": (1, 3),
                "treatment": {"literal": 10, "recall": 1},
                "goal": {"compare": 10, "list": 1},
            }
            reading = votes(rival, "compare", left="first", right="third")._replace(
                location=Vote(rival, weight)
            )
            temporal.apply(
                scores,
                (page, Vote("other", 8)),
                ctx,
                request(text),
                get_lexical_index().vocabulary,
                reading,
                REFERENCE_MARGIN,
                original,
            )
            return best(scores, "route")

        for current, target, start, vote in (
            ("visible", "next", "current", "advance"),
            ("next", "current", "next", "visible"),
        ):
            self.assertEqual(browse((target, 17), Vote(vote, 8), current, 20), target)
            self.assertEqual(browse((target, 17), Vote(vote, 1), current, 20), start)
            self.assertEqual(browse((start, 17), Vote(vote, 8), current, 20), start)
            self.assertEqual(
                browse(
                    (target, 24),
                    Vote(vote, 11),
                    current,
                    15,
                    "Get shirts under $81 and compare the first and last.",
                ),
                start,
            )
        self.assertEqual(browse(("current", 18), Vote("advance", 12), "visible", 6), "next")
        self.assertEqual(browse(("current", 46), Vote("advance", 12), "visible", 6), "current")

    def test_strong_attributes_can_resolve_a_close_call_without_amplifying_a_split_vote(self):
        description = {"shirts": 0.301, "tops": 0.295, "jackets": 0.25}
        attributes = {"shirts": 0.12, "tops": 0.13, "jackets": 0.31}
        scores = {"purpose": {"shirts": 0.44, "tops": 0.15, "jackets": 0.20}}
        choose = grounding.corroborate_description
        self.assertEqual(choose(scores, description, attributes), description)
        scores["purpose"]["tops"] = 0.55
        self.assertEqual(choose(scores, description, attributes), attributes)
        self.assertNotIn("attribute_support", scores)
        values = choose(scores, description, {**attributes, "shirts": 0.42})
        self.assertTrue(scores["attribute_support"])
        self.assertAlmostEqual(values["shirts"], (0.301 * 2 + 0.42) / 3)
        self.assertAlmostEqual(values["tops"], (0.295 * 2 + 0.13) / 3)

    def test_sequence_votes_cannot_supply_a_missing_address_or_implicit_price(self):
        from backend import temporal

        vocabulary = get_lexical_index().vocabulary
        context = Context(
            mode="list",
            size=3,
            filters=Constraints(subcategories=frozenset({"wallets"}), max_price=84),
            topics=(("gloves", "price", "rating"), ("belts", "", "")),
        )

        def update(text, label="resume", strength=12.0, **changes):
            scores = {
                "route": {"new": 7, "edit": 0, "current": 0, "next": 0},
                "goal": {"list": 9, "price": 0},
                "treatment": {"carry_stock": 10, "literal": 3, "recall": 1},
                "source": {"current": 5, "saved": 1},
            }
            temporal.apply(
                scores,
                (Vote("saved", 12), Vote("other", 10)),
                replace(context, **changes),
                request(text),
                vocabulary,
                None,
                REFERENCE_MARGIN,
                None,
                (Vote(label, strength), Vote("other", 12)),
            )
            return scores

        for text in (
            "Show wallets again.",
            "Show scarves once more.",
            "Borrow the belt budget for gloves.",
            "Compare the first and the second gloves.",
            "Start over, gloves under $60.",
        ):
            self.assertEqual(best(update(text), "treatment"), "carry_stock", text)
        message = "Reopen my latest search for gloves."
        for changes in ({"waiting": True}, {"topics": ()}):
            self.assertEqual(best(update(message, **changes), "treatment"), "carry_stock")
        for op in ("active", "saved", "fresh", "transfer", "other", "revise"):
            self.assertEqual(best(update(message, op), "treatment"), "carry_stock")
        self.assertEqual(best(update(message, strength=1), "treatment"), "carry_stock")
        for text, label in (
            (message, "resume"),
            ("Edit my last search for gloves. Lower the maximum to $78.", "revise"),
        ):
            scores = update(text, label)
            self.assertEqual(best(scores, "treatment"), "recall")
            self.assertNotIn("source", scores)
            self.assertNotIn("bound", scores)

    def test_revision_can_retain_a_priority_without_borrowing_the_prior_filters(self):
        from backend import temporal

        lookup = get_lexical_index()
        wallets = Constraints(subcategories=frozenset({"wallets"}), max_price=95)
        gloves = Constraints(subcategories=frozenset({"gloves"}), max_price=78, in_stock=True)
        context = Context(mode="list", size=3, filters=wallets, topics=(("gloves", "rating", "price"),))

        def decide(req, ctx=context, role="revise", strength=2.4, primary="literal"):
            scores = {
                "route": {"new": 10, "edit": 0, "current": 0, "next": 0},
                "goal": {"list": 10, "rating": 1},
                "treatment": {primary: 12, "recall": 0},
                "source": {"current": 7, "saved": 0},
            }
            temporal.apply(
                scores,
                (Vote("other", 15), Vote("other", 13)),
                ctx,
                req,
                lookup.vocabulary,
                None,
                3,
                ("new", 12),
                (Vote(role, strength), Vote("other", 9)),
                ("recall", 11) if primary != "literal" else ("literal", 6),
            )
            return best(scores, "treatment")

        edit = request("Change my earlier glove list to at most $62.")
        self.assertEqual(decide(edit), "criteria_only")
        self.assertEqual(decide(edit, strength=0.5), "literal")
        self.assertEqual(decide(edit, role="fresh"), "literal")
        self.assertEqual(decide(edit, replace(context, topics=())), "literal")
        self.assertEqual(decide(edit, replace(context, topics=(("gloves", "", ""),))), "literal")
        self.assertEqual(decide(request("Forget it, gloves below $62.")), "literal")
        self.assertEqual(
            decide(
                request("Resume gloves with all their final settings."),
                role="resume",
                primary="carry_budget_stock",
            ),
            "recall",
        )
        state = Conversation(
            search=Search(filters=wallets),
            visible=({"id": "w", "subcategory": "wallets"},),
            topics=(Topic(gloves, "rating", "price"),),
        )
        decision = plan(treatment=decide(edit))
        bound = bind_filters(decision, edit, state, lookup.vocabulary)
        self.assertFalse(bound.missing_topic)
        self.assertIsNone(bound.source_filters)
        self.assertEqual(bound.changes, Constraints(subcategories=gloves.subcategories, max_price=62))
        changed = state.new_page(Search(filters=bound.changes), fresh=True, restore=decision.reopens_topic)
        self.assertEqual((changed.first_priority, changed.last_priority), ("rating", "price"))
        self.assertEqual(changed.topics[0].filters, wallets)

    def test_reference_to_a_change_of_criterion_depends_on_the_two_recorded_values(self):
        from backend import temporal
        from tests.test_grounding import votes

        ctx = Context(mode="list", size=3, filters=Constraints(subcategories=frozenset({"wallets"})))
        vocabulary = get_lexical_index().vocabulary
        req = request("Pick between the first and third by my priority before the change to price.")

        def choose(first, last, order, lead):
            scores = {
                "route": {"current": 6, "new": 0, "next": 0},
                "treatment": {"literal": 5, "recall": 1},
                "goal": {"price": 8, "rating": 4, "unsure": 0},
            }
            temporal.apply(
                scores,
                (Vote("visible", 8), Vote("price", 8)),
                replace(ctx, original=first, criterion=last),
                req,
                vocabulary,
                votes("visible", "price", left="first", right="third"),
                REFERENCE_MARGIN,
                ("current", 9),
                (Vote("visible", 9), Vote(order, lead)),
            )
            return best(scores, "goal")

        self.assertEqual(choose("rating", "price", "first", 17), "rating")
        self.assertEqual(choose("price", "rating", "first", 17), "price")
        self.assertEqual(choose("price", "rating", "latest", 17), "rating")
        self.assertEqual(choose("rating", "price", "first", 4), "price")
        self.assertEqual(choose("", "", "first", 17), "price")

    def test_single_middle_card_requires_a_three_item_page(self):
        raw = "Open the listing between the other two."
        for size in (1, 2, 3, 4, 5):
            self.assertEqual(grounding.accept(("middle",), raw, [], size), [2] if size == 3 else [])
        self.assertEqual(grounding.accept(("middle",), raw, [3], 3), [])
        self.assertEqual(grounding.accept((1, "last"), raw, [], 3), [])


class ChangingSavedBounds(unittest.TestCase):
    def test_two_comparisons_and_a_postfix_are_distinct(self):
        for text in (
            "Above $30 and below $88.",
            "Below $88 and above $30.",
            "More than $30 and less than $88.",
            "Less than $88 and more than $30.",
        ):
            req = request(text)
            self.assertFalse(req.invalid_budget, text)
            fields = req.changes
            self.assertEqual(
                (fields.min_price, fields.min_inclusive, fields.max_price, fields.max_inclusive),
                (30, False, 88, False),
            )
        for text in ("$88 and below.", "$88 or cheaper."):
            self.assertEqual(request(text).changes, Constraints(max_price=88))
        for text in ("$30 and above.", "$30 or more."):
            self.assertEqual(request(text).changes, Constraints(min_price=30))

    def sender(self):
        from unittest.mock import Mock

        from backend.policy import Policy
        from eval.eval_agent import agent_client

        decide = Mock()
        client = self.enterContext(
            agent_client("lexical", personalize=False, planner=Policy("test", decide))
        )
        self.session = "saved-bound-check"

        def send(text, **options):
            decide.return_value = plan(**options)
            response = client.post("/chat", headers={"X-Session-Id": self.session}, json={"message": text})
            response.raise_for_status()
            return response.json()["agent"]

        return send

    def test_old_cards_can_be_inspected_but_not_recommended_at_a_superseded_price(self):
        from backend import dialogue

        send = self.sender()
        send("Show belts above $24 and below $119, in stock.")
        send("Pick the cheaper of the first two.", route="current", goal="price", scope="first_two")
        pending = send("Change the limit to €52.", route="edit")
        self.assertEqual(pending["pending"], "budget")
        info = send("Show the second belt.", route="current", goal="details", scope="mentioned")
        self.assertEqual(info["selected"], [2])

        recommendation = "Choose the highest rated from this page."
        blocked = send(recommendation, route="current", goal="rating", scope="page")
        self.assertEqual(blocked["pending"], "budget")
        self.assertEqual([s["name"] for s in blocked["steps"]], ["ask_clarification"])
        state = dialogue._unpack(dialogue._pack(dialogue.recall(self.session)))
        self.assertEqual((state.first_priority, state.last_priority), ("price", "price"))
        self.assertTrue(state.budget_pending)

        send("Use a maximum of $88.", route="edit")
        choice = send(recommendation, route="current", goal="rating", scope="page")
        self.assertEqual(choice["steps"][0]["name"], "choose_product")
        self.assertEqual(choice["filters"]["max_price"], 88)
        state = dialogue.recall(self.session)
        self.assertEqual((state.first_priority, state.last_priority), ("price", "rating"))
        self.assertFalse(state.budget_pending)

    def test_wrong_route_and_bare_corrections_cannot_reassign_a_saved_price(self):
        from unittest.mock import patch

        from backend import agent, dialogue

        send = self.sender()
        send("Show belts above $24 and below $119, in stock.")
        wallets = send("Show wallets under $116.")["filters"]
        with patch.object(agent, "retrieve_products", side_effect=AssertionError("unbound price")):
            for text, route in (
                ("I might change the budget for belts to about $42.", "edit"),
                ("Make it under $65.", "edit"),
                ("I meant $67.", "new"),
                ("At most $67.", "current"),
            ):
                options = {"goal": "price", "scope": "page"} if route == "current" else {}
                reply = send(text, route=route, **options)
                self.assertEqual(reply["pending"], "topic", text)
                self.assertEqual(reply["filters"], wallets)
                state = dialogue._unpack(dialogue._pack(dialogue.recall(self.session)))
                self.assertFalse(state.budget_pending)
                self.assertEqual(state.unresolved_price_for, "belts")
                self.assertTrue(state.topics[0].budget_pending)
                self.assertIsNone(state.topics[0].filters.max_price)
                self.assertIsNone(state.topics[0].filters.min_price)
                self.assertTrue(state.topics[0].filters.in_stock)

        send("See scarves under $98.")
        with patch.object(agent, "retrieve_products", side_effect=AssertionError("superseded price")):
            reply = send("Use the belt budget on gloves.", treatment="carry_budget", target="last")
            self.assertEqual(reply["pending"], "budget")
        other = send("Use the wallet budget on caps.", treatment="carry_budget", target="last")
        self.assertEqual(other["filters"], {**wallets, "subcategories": ["caps"]})
        fixed = send("Restore the belts under $66.", treatment="recall")
        self.assertEqual(
            fixed["filters"],
            {"subcategories": ["belts"], "max_price": 66, "max_inclusive": False, "in_stock": True},
        )
        borrowed = send("Use the belt budget on socks.", treatment="carry_budget", target="last")
        self.assertEqual(
            borrowed["filters"], {"subcategories": ["socks"], "max_price": 66, "max_inclusive": False}
        )

    def test_pending_correction_on_one_topic_preserves_opposite_bound_on_another(self):
        from backend import dialogue

        send = self.sender()
        for i, (new_bound, low, high, low_closed, high_closed) in enumerate(
            (
                ("lower the maximum to $87", 24, 87, False, True),
                ("set the minimum to $35", 35, 119, True, False),
            )
        ):
            self.session = f"bound-transfer-{i}"
            first = send("Show belts above $24 and below $119, in stock.")
            self.assertIsNone(first["pending"])
            send("Show wallets under $116.")
            result = send("I might change the budget to about $42.", route="edit")
            self.assertEqual(result["pending"], "budget")
            self.assertTrue(dialogue.recall(self.session).budget_pending)
            back = send(f"Restore the belts, but {new_bound}.", treatment="recall")
            self.assertEqual(
                back["filters"],
                {
                    "subcategories": ["belts"],
                    "min_price": low,
                    "max_price": high,
                    "min_inclusive": low_closed,
                    "max_inclusive": high_closed,
                    "in_stock": True,
                },
            )
            state = dialogue.recall(self.session)
            self.assertFalse(state.budget_pending)
            self.assertTrue(state.topics[0].budget_pending)
            self.assertIsNone(state.topics[0].filters.max_price)
            invalid = send("Apply the wallet budget to gloves.", treatment="carry_budget", target="last")
            self.assertEqual(invalid["pending"], "budget")
            restored = send("Restore my belts.", treatment="recall")
            self.assertEqual(restored["filters"], back["filters"])


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires local Qwen weights")
class SharedForwardTests(unittest.TestCase):
    def test_money_owner_with_two_different_prior_histories(self):
        from unittest.mock import patch

        from backend import qwen_policy

        lookup = get_lexical_index()
        current = Constraints(subcategories=frozenset({"wallets"}), max_price=96, in_stock=True)
        page = tuple(
            p
            for p in lookup.by_id.values()
            if p["subcategory"] == "wallets" and p["price"] < 96 and p["inventory_status"] == "in_stock"
        )[:3]
        self.assertEqual(len(page), 3)
        with patch.object(qwen_policy, "encode", wraps=qwen_policy.encode) as forward:
            for cap in (64, 117):
                saved = Constraints(
                    subcategories=frozenset({"gloves"}), max_price=cap, max_inclusive=False, in_stock=True
                )
                state = Conversation(
                    search=Search(filters=current),
                    turn=63,
                    visible=page,
                    topics=(Topic(saved, "price", "rating"),),
                )
                for text, wanted in (
                    ("Go back to the gloves at their own saved budget. Ignore stock.", cap),
                    ("Search for gloves using the budget on the current page. Ignore stock.", 96),
                ):
                    proposed = qwen_policy.decide_local(state, text)
                    self.assertEqual(proposed.route, "new")
                    updated = bind_filters(proposed, request(text), state, lookup.vocabulary)
                    self.assertFalse(updated.missing_topic, text)
                    self.assertIsNotNone(updated.source_filters, text)
                    self.assertEqual(updated.source_filters.max_price, wanted, text)
                    self.assertIn("stock", updated.clear)
            self.assertEqual(forward.call_count, 4)

    def test_one_forward_reads_the_page_and_the_criterion_on_each_history(self):
        from unittest.mock import patch

        from backend import qwen_policy, temporal

        lookup = get_lexical_index()
        wallets = tuple(p for p in lookup.by_id.values() if p["subcategory"] == "wallets")[:3]
        state = Conversation(
            turn=63,
            search=Search(filters=Constraints(subcategories=frozenset({"wallets"}))),
            visible=wallets,
            has_more=True,
        )
        with (
            patch.object(qwen_policy, "encode", wraps=qwen_policy.encode) as forward,
            patch.object(temporal, "read_order", wraps=temporal.read_order) as sequential,
            patch.object(
                grounding, "corroborate_description", wraps=grounding.corroborate_description
            ) as attributes,
        ):
            for first, last in (("price", "rating"), ("rating", "price")):
                ctx = replace(state, first_priority=first, last_priority=last)
                for text, expected in (
                    ("Use my earliest decision rule on this page to pick between #1 and #3.", first),
                    ("就在这页，第一个和第三个按我最近一次的挑选标准选一个。", last),
                ):
                    result = qwen_policy.decide_local(ctx, text)
                    self.assertEqual((result.route, result.goal), ("current", expected), text)
            item = qwen_policy.decide_local(
                state,
                "Could I see something worn on my wrist that tells me the time, with an hour hand and a minute hand?",
            )
            self.assertEqual((item.treatment, item.article), ("switch_by_use", "watches"))
            self.assertEqual(forward.call_count, 5)
            self.assertEqual(sequential.call_count, 5)
            self.assertGreaterEqual(attributes.call_count, 1)

    def test_a_model_operator_and_the_literal_are_both_required(self):
        from unittest.mock import patch

        from backend import qwen_policy

        with patch.object(qwen_policy, "encode", wraps=qwen_policy.encode) as forward:
            for text in ("查一下袜子，最高按55美金算。", "Find wallets. My allowance is $55."):
                query = request(text)
                self.assertTrue(query.invalid_budget)
                proposed = qwen_policy.decide_local(Conversation(), text)
                self.assertEqual(proposed.bound, "le", text)
                self.assertEqual(bind_amount(proposed, query).changes.max_price, 55)
            self.assertEqual(forward.call_count, 2)
