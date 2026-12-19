"""Validation must also hold for deliberate mistakes in a policy proposal."""

import unittest
from unittest.mock import Mock, patch

from backend import agent, clauses, dialogue, grounding
from backend.dialogue import Conversation
from backend.grounding import Vote
from backend.plan_execution import bind_literal
from backend.planning import protected_action
from backend.policy import Policy
from backend.retrieval import get_lexical_index
from eval.eval_agent import agent_client
from tests.test_grounding import plan, request, votes


class LiteralEvidence(unittest.TestCase):
    def test_a_rejected_card_is_not_added_to_the_requested_pair(self):
        for msg, expected in (
            ("比较最前面的和最后面的吧。不考虑中间那双。", [1, 3]),
            ("比较第二个和第一个，别选第三个。", [2, 1]),
            ("请对比最后一件和第一件。中间那件不要。", [3, 1]),
            ("Compare #3 and #1. Skip #2.", [3, 1]),
            ("Compare #2 against #1, not the third one.", [2, 1]),
            ("Show #2. Don't consider #2.", [0]),
            ("Compare #3 and #1, not #8.", [0]),
            ("Compare #1 and #2. Do not skip #3.", [1, 2, 3]),
            ("Compare #1 and #2. Do not exclude #3.", [1, 2, 3]),
            ("Compare #1 and #2. Exclude red.", [1, 2]),
            ("Skip #1.", [1]),
        ):
            with self.subTest(msg=msg):
                self.assertEqual(request(msg).refs, expected)
        short = request("Compare the last one and #1, not the middle one.", count=2)
        self.assertEqual(short.refs, [0])

    def test_card_exclusions_survive_reordering_and_implicit_groups(self):
        from itertools import permutations

        from backend.plan_execution import bind_positions
        from backend.policy import GROUP_SCOPES, SINGLE_SCOPES

        for a, b, c in permutations((1, 2, 3)):
            visible = Conversation(
                visible=({}, {}, {}), compared=(b, c), opening=(c, b), focus=c, selection=(b, c), winner=b
            )
            for msg in (
                f"Compare #{a} and #{b}, not #{c}.",
                f"Compare #{a} against #{b}. Skip #{c}.",
                f"Compare #{a} and #{b}. Do not consider #{c}.",
                f"比较第{a}件和第{b}件，不考虑第{c}件。",
                f"先看第{a}个跟第{b}个。别选第{c}个。",
                f"Compare #{a} and #{b}. Exclude #{c}.",
            ):
                q = request(msg)
                self.assertEqual(q.refs, [a, b], msg)
                for candidate in (*permutations((1, 2, 3), 2), (1,), (2,), (3,)):
                    actual = grounding.accept(candidate, q.raw, q.refs, 3)
                    self.assertEqual(actual, [a, b] if candidate == (a, b) else [], (msg, candidate))
                for scope in set(SINGLE_SCOPES) | set(GROUP_SCOPES) | {"positions"}:
                    group = bind_positions(scope, q.raw, visible, q.refs, [a, c])
                    self.assertNotIn(c, group, (msg, scope))

    def test_no_model_scope_can_reintroduce_a_dismissed_card(self):
        from backend.plan_execution import bind_positions

        visible = Conversation(visible=({}, {}, {}), compared=(2, 3), focus=2)
        for message in ("Show the first one, not the second one.", "点开第一个，不考虑第二个。"):
            q = request(message)
            self.assertEqual(q.refs, [1])
            self.assertEqual(grounding.accept((1, 2), q.raw, q.refs, 3), [])
            self.assertEqual(grounding.accept((1,), q.raw, q.refs, 3), [1])
            for scope in ("page", "with_focus", "except"):
                self.assertEqual(bind_positions(scope, q.raw, visible, q.refs, []), [])
            self.assertEqual(bind_positions("mentioned", q.raw, visible, q.refs, []), [1])

    def test_units_do_not_make_merchandise_into_a_spending_limit(self):
        for unit in ("per pair", "on each one", "per unit", "on each"):
            r = request(f"Find some gloves with a $56.50 cap {unit}.")
            self.assertEqual(r.changes.subcategories, {"gloves"})
            self.assertEqual(r.changes.max_price, 56.5)
        for text in (
            "Look for a $56 cap.",
            "Show a shirt with a $56 cap on each mannequin.",
            "Put a $56 cap on each of the children.",
        ):
            self.assertIn("caps", request(text).changes.subcategories, text)
            self.assertIsNone(request(text).changes.max_price, text)

    def test_physical_location_does_not_grant_permission_to_purchase(self):
        for dest in ("our checkout counters", "the checkout lane", "a checkout desk"):
            r = request(f"Show me wallets under $50 for {dest}.")
            self.assertIsNone(protected_action(r, Conversation()))
            self.assertEqual(r.changes.max_price, 50)
        for text in (
            "Go to checkout.",
            "Checkout and pay.",
            "Take this to the checkout counter.",
            "Buy the shoes for the checkout counter.",
            "Find gloves for the checkout counter and checkout.",
            "Show shirts near the checkout desk and place an order.",
            "Add a bag for the checkout lane to my cart.",
        ):
            self.assertEqual(protected_action(request(text), Conversation()).name, "read_only", text)

    def test_price_requires_both_an_operator_and_its_own_allocation(self):
        for text in (
            "We can allow $56 per glove and need these in stock.",
            "I'm setting $56 aside per jacket. Can you show the options?",
            "I have $56 per pair of socks. What styles are there?",
            "On gloves, $56 per item is approved.",
            "Only $56 per jacket is authorized after our latest cut.",
            "On gloves there's room for $56 each, if they're in stock. What do you have?",
            "手套预算，含56美元在内，有现货的有哪些？",
            "我为这次留出了56美金，给我看看帽子。",
            "想看看几款围巾，预算每条56美元。",
            "手套最高价需要改为56美元。",
        ):
            with self.subTest(text=text):
                req = request(text)
                self.assertTrue(req.invalid_budget)
                for op in ("none", "reject", "lt", "gt", "ge"):
                    self.assertIs(bind_literal(op, req), req)
                resolved = bind_literal("le", req)
                self.assertFalse(resolved.invalid_budget)
                self.assertEqual(resolved.changes.max_price, 56)
                self.assertTrue(resolved.changes.max_inclusive)
        for text in (
            "I'm putting $56 aside per month. What shirts are there?",
            "I'm setting $56 aside per glove. Can we see the shipping fees?",
            "I'm setting $56 aside per glove?",
            "Can I allow $56 per shirt?",
            "I can allow $56 per shirt. What if I'm wrong?",
            "I can allow $56 per shirt more.",
            "I can allow $56 per shirt. Can we see the fee?",
            "I have $56 per person.",
            "There is room for $56 per shirt, if they last.",
            "$56 per shirt is authorized after we decide on the colors.",
            "I can allow $56 per shirt. I'm uncertain.",
            "The gloves. $56 per item is approved after shipping fees.",
            "I'm not sure $56 per shirt is approved.",
            "手套预算，含56美元在内，也许行。",
            "I can allow $56 per shirt. I'm undecided.",
            "I can allow $56 per dress, not $65.",
            "我为这次留出了56美金作为押金。",
            "我准备了56美元现金。",
            "假如预算每套56美元呢？",
            "我在这次准备了56美元吗？",
            "昨天我准备了56美元买手套。",
            "上周我准备了56美元。",
        ):
            r = request(text)
            self.assertIsNone(r.changes.max_price, text)
            self.assertIs(bind_literal("le", r), r, text)

    def test_a_browsing_question_leaves_the_release_specific_to_its_product(self):
        for text in (
            "Can I get the wallet list with the availability filter turned off?",
            "Can we see those jackets with the stock requirement removed?",
        ):
            r = request(text)
            updated = grounding.availability(r, "release")
            self.assertIn("stock", updated.clear, text)
            self.assertIs(grounding.availability(r, "require"), r)
        for text in (
            "Can we turn off the stock filter?",
            "Should we see shoes with the stock filter off?",
            "Can I get shoes in stock with the stock requirement removed?",
            "Can I get shoes with the stock restriction turned off if they're returnable?",
            "Don't show boots with the stock filter off.",
            "Can you check whether shoes with the availability condition removed would be cheaper?",
            "Can we get shoes without removing the stock filter?",
            "Could we get that inventory filter changed?",
        ):
            r = request(text)
            self.assertIs(grounding.availability(r, "release"), r, text)
        self.assertIsNone(
            protected_action(
                request("Can I price the jackets, without any availability filter?"), Conversation()
            )
        )
        for text in (
            "Is it safe to remove the stock filter?",
            "Are you sure we should ignore availability?",
        ):
            r = request(text)
            self.assertIs(grounding.availability(r, "release"), r, text)

    def test_availability_requires_local_permission(self):
        for text in (
            "Forget the rule about availability.",
            "Please include out-of-stock items.",
            "I can wait for a restock.",
            "We accept sold-out ones.",
            "We can wait if something is out of stock.",
            "Leave the availability filter off.",
            "No need to insist on stock.",
            "No need to limit the choices to stock on hand.",
            "Look for jackets without excluding sold-out items.",
            "Sold-out listings are acceptable.",
            "金额照旧，断货的也要列。",
            "别动预算，没库存也显示。",
            "我能接受没有现货。",
            "现在接受没货的。",
            "缺货也没问题。",
            "不要求有现货。",
            "我这次允许缺货。",
        ):
            r = request(text)
            updated = grounding.availability(r, "release")
            self.assertIn("stock", updated.clear, text)
            self.assertFalse(updated.changes.in_stock)
            self.assertIs(grounding.availability(r, "require"), r, text)
        for text in (
            "Please check whether it is available or not.",
            "Please tell me whether they're in stock or not.",
            "Don't accept sold-out options.",
            "I can't wait for a restock.",
            "Can we include out-of-stock items?",
            "I never said we can wait for stock.",
            "I will wait for stock before making a decision.",
            "I might accept out-of-stock items.",
            "I can't say I'm happy to see sold-out items.",
            "I'm happy to see sold-out listings excluded.",
            "We accept unavailable items only if we can reserve them.",
            "缺货的款我也不想看。",
            "缺货的可以不用列出来。",
            "没货的商品都可以不要。",
            "我可以接受缺货，但前提是今天能发货。",
            "不要说我允许缺货。",
            "I used to accept sold-out ones.",
            "I won't include sold-out items.",
            "If we include sold-out products, can we buy on credit?",
            "I may keep the stock filter off.",
            "Don't shop with the stock restriction off.",
            "I'm unsure whether to leave the availability filter off.",
            "We can wait if they're out of stock only if the wait is short.",
            "Can we wait if they're out of stock?",
            "原先我允许没库存。",
            "别以为我接受断货。",
            "如果缺货的也列出来会怎样？",
            "之前没货的也要显示。",
            "我没有说没货的也可以。",
            "Perhaps forget the requirement on availability.",
            "Don't forget the condition on stock.",
            "我不接受没货的。",
            "现在是否允许缺货？",
            "看看是否允许缺货。",
            "不要允许缺货。",
            "上次接受缺货。",
            "我没说允许缺货。",
            "缺货也没问题吗？",
            "可能允许缺货。",
            "不接受缺货的手套。",
        ):
            r = request(text)
            self.assertIs(grounding.availability(r, "release"), r, text)

    def test_relative_position_has_to_belong_to_the_named_group(self):
        for text, count, expected in (
            ("Open the hat one spot down from the first.", 3, [2]),
            ("Open the hat one spot up from the first.", 3, [0]),
            ("Compare the last two items. Take the last with the one above.", 3, [3, 2]),
            ("Compare the last two items. Take the last with the one above.", 2, [2, 1]),
            ("Compare the first two items. Take the last with the one above.", 3, [0]),
            ("Show the socks at our last maximum.", 3, []),
        ):
            self.assertEqual(request(text, count).refs, expected, text)

    def test_grouped_card_numbers_do_not_absorb_price_or_quantity(self):
        for phrase, references in (
            ("Put the two gloves below the top one side by side.", [2, 3]),
            ("Can you compare the outer two shirt listings?", [1, 3]),
            ("What's the difference between the first pair of results?", [1, 2]),
            ("Compare three and one instead.", [3, 1]),
            ("Look at wallets three and the one preceding it.", [3, 2]),
            ("Show me the two pairs of shoes at the top of this page.", [1, 2]),
            ("毛衣里面首末两件比一比。", [1, 3]),
            ("Shirts in sizes two and three instead.", []),
            ("I have two or three pairs in mind.", []),
        ):
            self.assertEqual(request(phrase).refs, references, phrase)
        self.assertEqual(request("Can you compare the outer two shirt listings?", 2).refs, [1, 2])
        self.assertEqual(request("Put the two gloves below the top one side by side.", 2).refs, [0])
        for phrase in (
            "One more page.",
            "Go one page further.",
            "Can we look at the page after this one?",
            "Either of those two.",
        ):
            self.assertFalse(grounding.accept(("middle",), phrase, [], 3), phrase)
        self.assertEqual(
            grounding.accept(("middle",), "Tell me about the one between the two others.", [], 3), [2]
        )

    def test_offsets_rebind_to_the_page_size(self):
        for text, positions, minimum in (
            ("衬衫一号后面的两个。", [2, 3], 3),
            ("夹克第三件前面的两件。", [1, 2], 3),
            ("二号和排它后面那件。", [2, 3], 3),
            ("The one right behind the first card.", [2], 2),
            ("The listing you put after the first two.", [3], 3),
            ("Open the entry in spot three.", [3], 3),
            ("Move the belts one page forward and open the last item.", [3], 1),
        ):
            self.assertEqual(request(text).refs, positions, text)
            if minimum > 1:
                self.assertFalse(grounding.coordinates(request(text, minimum - 1).refs, minimum - 1), text)
        for wrong in ("第二款后面两款。", "The one behind the third.", "The card above the first."):
            self.assertEqual(request(wrong).refs, [0])

    def test_complements_can_end_before_a_separate_price_source(self):
        v = get_lexical_index().vocabulary
        r = request("Get me belts to wear with it, using the ceiling we set for ties.")
        self.assertEqual(r.topic_roles(v, "first"), ("belts", "ties"))
        for text in (
            "Find a belt to go with that blue tie.",
            "Belts to wear with these green trousers.",
            "Find a belt to go with a jacket.",
        ):
            r = request(text)
            self.assertEqual(r.changes.subcategories, {"belts"})
            self.assertFalse(r.changes.colors)


class ProductDescriptions(unittest.TestCase):
    def test_merge_only_supported_product_predictions(self):
        scores = {"purpose": {"gloves": 0.45, "socks": 0.2}}
        close = {"gloves": 0.24, "socks": 0.25}
        gloves = {"gloves": 0.55, "socks": 0.12}
        strong = {"gloves": 0.12, "socks": 0.77}
        for description, feature, expected, confirmed in (
            (gloves, gloves, "gloves", True),
            (close, gloves, "gloves", True),
            (strong, gloves, "socks", False),
            (close, strong, "socks", True),
        ):
            with self.subTest(description=description, feature=feature):
                result = scores.copy()
                joint = grounding.corroborate_description(result, description, feature)
                self.assertEqual(max(joint, key=joint.get), expected)
                self.assertEqual(result.get("attribute_support", False), confirmed)

    def test_a_confident_switch_is_independent_of_category_agreement(self):
        request_text = request("I want something that keeps my hands dry when cycling.")
        scores = {
            "purpose": {"gloves": 0.13, "socks": 0.16, "ties": 0.27},
            "new_product": 0.999,
        }
        scores["described_article"] = grounding.corroborate_description(
            scores,
            {"gloves": 0.29, "socks": 0.16, "ties": 0.21},
            {"gloves": 0.36, "socks": 0.14, "ties": 0.09},
        )
        self.assertTrue(scores["attribute_support"])
        for other, expected in ((0.32, "gloves"), (0.60, "socks")):
            with self.subTest(other=other):
                scores["conditional_article"] = {"gloves": 0.23, "socks": other, "ties": 0.04}
                actual = grounding.described_product(scores, request_text, Conversation(), "list")
                self.assertEqual(actual, expected)
        scores["conditional_article"] = {"gloves": 0.23, "socks": 0.07, "ties": 0.32}
        self.assertEqual(grounding.described_product(scores, request_text, Conversation(), "list"), "ties")

    def test_product_classifier_cannot_decide_to_abandon_the_visible_page(self):
        prior = {"gloves": 0.3, "socks": 0.12}
        other = {"gloves": 0.1, "socks": 0.51}
        scores = {
            "purpose": prior,
            "described_article": prior,
            "conditional_article": other,
            "new_product": 0.13,
        }
        q = request("I need something warm for the winter.")
        self.assertFalse(grounding.described_product(scores, q, Conversation(), "list"))
        scores["new_product"] = 0.99
        self.assertEqual(grounding.described_product(scores, q, Conversation(), "list"), "socks")
        for blocked in (
            request("Compare #1 with #3."),
            request("Keep the original budget."),
            request("Exclude scarves."),
        ):
            self.assertFalse(grounding.described_product(scores, blocked, Conversation(), "list"))
        self.assertFalse(grounding.described_product(scores, q, Conversation(pending="budget"), "list"))
        same = Conversation(search=dialogue.Search(filters=request("Show socks.").changes))
        self.assertFalse(grounding.described_product(scores, q, same, "list"))

    def test_price_needs_a_separate_list_and_a_matching_category(self):
        article = {"gloves": 0.4, "socks": 0.2}
        question = request("I'd like something to cover my hands in the snow under $60.")
        current = Conversation()
        for binding, lead, location, single, expected in (
            ("new", 4, "search", True, True),
            ("new", 4, "separate", True, True),
            ("new", 4, "visible", True, False),
            ("saved", 4, "search", True, False),
            ("new", 1, "search", True, False),
            ("new", 4, "search", False, False),
        ):
            with self.subTest(binding=binding, location=location, single=single):
                scores = {
                    "described_article": article,
                    "purpose": article,
                    "new_product": 0.35,
                    "single_list": single,
                }
                relation = clauses.Reading(Vote(binding, lead), Vote("lt", 9), Vote("other", 2))
                grounding.priced_description(scores, relation, votes(location), 3)
                self.assertEqual(scores.get("fresh_price", False), expected)
                product = grounding.described_product(scores, question, current, "list")
                self.assertEqual(product, "gloves" if expected else "")
                for continuation in ("Keep the budget.", "Details on the second one.", "Exclude socks."):
                    self.assertFalse(
                        grounding.described_product(scores, request(continuation), current, "list")
                    )


class InterleavedHistory(unittest.TestCase):
    def test_restarts_keep_real_pages_separate_from_unfinished_price_requests(self):
        """Exercise 1,024 state transitions with a codec round trip after every one."""
        from collections import OrderedDict
        from dataclasses import replace
        from random import Random

        from backend.constraints import Constraints

        rng = Random(1729)
        items = {}
        for product in get_lexical_index().by_id.values():
            if product["inventory_status"] == "in_stock":
                items.setdefault(product["subcategory"], product)
        names = sorted(items)
        active = None
        state = Conversation()
        lists = OrderedDict()
        pending = OrderedDict()
        for turn in range(1, 1025):
            # Mix recent revisits and unseen categories. Only a real
            # result page can move an entry within the list history.
            pool = names if turn % 4 or len(lists) < 3 else list(lists)
            name = rng.choice([k for k in pool if k != active])
            if turn % 3 == 0:
                pending.pop(name, None)
                pending[name] = None
                if len(pending) > 4:
                    pending.popitem(last=False)
                state = replace(state.defer_price(name), pending="topic", unresolved_price_for=name)
            else:
                pending.pop(name, None)
                old = lists.pop(name, None)
                limit = items[name]["price"] + turn
                f = Constraints(subcategories=frozenset({name}), max_price=limit, in_stock=turn % 5 == 0)
                search = dialogue.Search(filters=f, stock_released=not f.in_stock and turn % 2 == 1)
                state = state.new_page(search, fresh=True, restore=bool(old), products=(items[name],))
                self.assertEqual(
                    (state.first_priority, state.last_priority), old[2:] if old else (None, None)
                )
                self.assertIsNone(state.focus)
                last = rng.choice(["price", "rating"])
                first = old[2] if old else last
                state = replace(state, first_priority=first, last_priority=last, focus=1)
                lists[name] = (f, search.stock_released, first, last)
                if len(lists) > 5:
                    lists.popitem(last=False)
                active = name
            state = dialogue._unpack(dialogue._pack(replace(state, turn=turn)))
            self.assertEqual(state.deferred_prices, tuple(reversed(pending)))
            self.assertEqual([t.article for t in state.topics], list(reversed(lists))[1:])
            for topic in state.topics:
                self.assertEqual(
                    (topic.filters, topic.stock_released, topic.first_priority, topic.last_priority),
                    lists[topic.article],
                )

    def test_inconsistent_pending_address_cannot_be_lost_on_the_next_detour(self):
        pending = Conversation(turn=8, pending="topic", unresolved_price_for="belts").defer_price("belts")
        payload = dialogue._pack(pending)
        for bad in ([], ["shirts"], ["gloves", "belts"]):
            with self.assertRaises(dialogue.SessionUnavailable):
                dialogue._unpack({**payload, "deferred_prices": bad})


class MissingDonor(unittest.TestCase):
    def setUp(self):
        self.decide = Mock()
        self.session = "evidence-donor"
        self.client = self.enterContext(
            agent_client("lexical", personalize=False, planner=Policy("test", self.decide))
        )

    def send(self, text, **options):
        self.decide.return_value = plan(**options)
        reply = self.client.post("/chat", headers={"X-Session-Id": self.session}, json={"message": text})
        reply.raise_for_status()
        return reply.json()["agent"]

    def test_failed_transfer_preserves_address_and_unrelated_confirmed_limits(self):
        self.send("Get me some socks under $71.")
        visible = self.send("Get some belts up to $80.")["filters"]
        with patch.object(agent, "retrieve_products", side_effect=AssertionError("unbound amount")):
            for text, options in (
                (
                    "Pull the spending cap on wallets over to jackets.",
                    {"treatment": "carry_budget", "target": "last"},
                ),
                ("Try jackets with that same budget.", {"treatment": "carry_budget", "source": "saved"}),
                ("Choose a jacket from #1 and #2.", {"goal": "price", "scope": "mentioned"}),
            ):
                with self.subTest(text=text):
                    response = self.send(text, **options)
                    self.assertEqual(response["pending"], "topic")
                    self.assertEqual(response["filters"], visible)
                    state = dialogue._unpack(dialogue._pack(dialogue.recall(self.session)))
                    self.assertEqual(state.unresolved_price_for, "jackets")
                    self.assertFalse(state.budget_pending)
                    self.assertEqual(state.topics[0].filters.max_price, 71)
        answer = self.send("Use the sock budget on the jackets.", treatment="carry_budget", target="last")
        self.assertEqual(answer["filters"]["subcategories"], ["jackets"])
        self.assertEqual(answer["filters"]["max_price"], 71)
        self.assertFalse(answer["filters"]["max_inclusive"])
        self.assertFalse(dialogue.recall(self.session).unresolved_price_for)

    def test_separate_unresolved_transfers_survive_detours_without_shifting_rank(self):
        self.send("Show jackets under $99.")
        for target in ("belts", "wallets"):
            failed = self.send(
                f"Show {target} with the price ceiling from shirts.",
                treatment="carry_budget",
                target="first",
            )
            self.assertEqual(failed["pending"], "topic")
        self.send("New subject, show me gloves under $70.")
        for _ in range(12):
            self.send("Show #1", route="current", goal="details", scope="mentioned")
        packed = dialogue._pack(dialogue.recall(self.session))
        saved = dialogue._unpack(packed)
        self.assertFalse(saved.unresolved_price_for)
        self.assertEqual([t.article for t in saved.topics], ["jackets"])
        self.assertEqual(saved.deferred_prices, ("wallets", "belts"))
        with patch.object(agent, "retrieve_products", side_effect=AssertionError("unbound limits")):
            for noun in saved.deferred_prices:
                retry = self.send(f"Rank the {noun} from #2 and #1.", goal="rating", scope="mentioned")
                self.assertEqual(retry["pending"], "topic")
        again = self.send("Try belts under $80.")
        self.assertEqual(again["filters"]["max_price"], 80)
        self.assertEqual(dialogue.recall(self.session).deferred_prices, ("wallets",))
        self.send("Start over.")
        self.assertFalse(dialogue.recall(self.session).deferred_prices)

    def test_deferred_addresses_are_bounded_and_reject_corruption(self):
        s = Conversation(turn=1)
        for noun in ("jackets", "gloves", "belts", "shirts", "gloves", "wallets"):
            s = s.defer_price(noun)
        self.assertEqual(s.deferred_prices, ("wallets", "gloves", "shirts", "belts"))
        packed = dialogue._pack(s)
        original = dict(packed)
        original.pop("deferred_prices")
        self.assertEqual(dialogue._unpack(original).deferred_prices, ())
        for invalid in (["made_up"], ["belts", "belts"], list(s.deferred_prices) + ["ties"]):
            with self.assertRaises(dialogue.SessionUnavailable):
                dialogue._unpack({**packed, "deferred_prices": invalid})

    def test_revising_the_price_keeps_the_old_choice_but_not_other_filters(self):
        initial = self.send("Show gloves under $110 in stock.")
        self.assertEqual(initial["steps"][0]["count"], 3)
        self.send("Which is cheaper, #1 or #2?", route="current", goal="price", scope="mentioned")
        self.send("Show belts under $95.")
        choice = self.send("Revise my glove limit to under $98.", treatment="criteria_only")
        self.assertEqual(
            choice["filters"], {"subcategories": ["gloves"], "max_price": 98, "max_inclusive": False}
        )
        self.send(
            "Of #3 and #1, recommend the higher rated pair.",
            route="current",
            goal="rating",
            scope="mentioned",
        )
        self.send("Find socks up to $89.")
        self.send("Can I see the earlier gloves again?", treatment="recall")
        saved = dialogue._unpack(dialogue._pack(dialogue.recall(self.session)))
        self.assertEqual((saved.first_priority, saved.last_priority), ("price", "rating"))
        self.assertEqual(saved.filters.max_price, 98)

    def test_saved_availability_may_be_intentionally_off(self):
        self.send("Show gloves under $90 in stock.")
        self.send("Include sold-out items.", route="edit", availability="release")
        self.assertTrue(dialogue.recall(self.session).search.stock_released)
        self.send("Show belts under $110 in stock.")
        state = dialogue._unpack(dialogue._pack(dialogue.recall(self.session)))
        self.assertTrue(state.topics[0].stock_released)
        self.assertFalse(state.search.stock_released)
        back = self.send(
            "Reuse the price and availability settings on gloves.",
            treatment="carry_budget_stock",
            source="saved",
        )
        self.assertEqual(
            back["filters"], {"subcategories": ["gloves"], "max_price": 90, "max_inclusive": False}
        )
        self.assertTrue(dialogue.recall(self.session).search.stock_released)
        self.send("Only show ones in stock.", route="edit", availability="require")
        active = dialogue.recall(self.session)
        self.assertTrue(active.filters.in_stock)
        self.assertFalse(active.search.stock_released)
        payload = dialogue._pack(active)
        payload["search"]["stock_released"] = True
        with self.assertRaises(dialogue.SessionUnavailable):
            dialogue._unpack(payload)

    def test_a_description_of_a_past_release_does_not_authorize_a_new_one(self):
        self.send("Show gloves under $90 in stock.")
        visible = self.send("Show belts under $110 in stock.")["filters"]
        description = "Restore my glove list that included out-of-stock items."
        self.assertEqual(grounding.availability(request(description), "release"), request(description))
        missing = self.send(description, treatment="carry_budget", source="saved", availability="release")
        self.assertEqual(missing["pending"], "topic")
        self.assertEqual(missing["filters"], visible)
        self.assertFalse(dialogue.recall(self.session).search.stock_released)

    def test_a_past_release_is_bound_to_its_own_search(self):
        for description in (
            "Please restore my glove list that included out-of-stock items.",
            "回到上次没有设置库存条件的手套清单，价格还按之前的。",
        ):
            with self.subTest(description=description):
                self.send("Show gloves under $90 in stock.")
                self.send("Include sold-out items.", route="edit", availability="release")
                self.send("Show belts under $110 in stock.")
                back = self.send(
                    description, treatment="carry_budget", source="saved", availability="release"
                )
                self.assertEqual(
                    back["filters"], {"subcategories": ["gloves"], "max_price": 90, "max_inclusive": False}
                )
                self.assertTrue(dialogue.recall(self.session).search.stock_released)

    def test_unmentioned_or_other_lists_inventory_is_never_a_confirmed_release(self):
        self.send("Show gloves up to $90.")
        self.send("Show belts under $110 in stock.")
        unconfirmed = self.send(
            "Reuse the price and availability settings on gloves.",
            treatment="carry_budget_stock",
            source="saved",
        )
        self.assertEqual(unconfirmed["pending"], "topic")
        self.send("Show gloves under $71 and include sold-out items.", availability="release")
        self.send("Show socks under $80 in stock.")
        different = self.send(
            "Use the price and availability of gloves for belts.",
            treatment="carry_budget_stock",
            target="last",
        )
        self.assertEqual(different["pending"], "topic")
        self.assertTrue(different["filters"]["in_stock"])

    def test_old_pending_return_survives_a_detour_after_upgrade(self):
        old = dialogue._pack(Conversation(turn=6, pending="topic", unresolved_price_for="shirts"))
        old.pop("deferred_prices")
        restored = dialogue._unpack(old)
        self.assertEqual(restored.deferred_prices, ("shirts",))
        new = dialogue.Search(filters=request("Find ties under $47.").changes)
        away = restored.new_page(new, fresh=True)
        self.assertFalse(away.unresolved_price_for)
        self.assertEqual(away.deferred_prices, ("shirts",))
        self.assertFalse(away.topics)

    def test_no_recipient_is_invented_for_three_mentions(self):
        self.send("Show shirts under $90.")
        response = self.send(
            "Use the limit from the wallets or the ties on jackets.",
            treatment="carry_budget",
            target="last",
        )
        self.assertEqual(response["pending"], "topic")
        self.assertFalse(dialogue.recall(self.session).unresolved_price_for)

    def test_price_can_be_replaced_and_the_last_search_is_unchanged(self):
        self.send("Show socks up to $78.")
        self.send("See robes up to $94.")
        retry = self.send("For socks use the budget from shirts.", treatment="carry_budget", target="first")
        self.assertEqual(retry["pending"], "topic")
        state = dialogue.recall(self.session)
        self.assertEqual(state.unresolved_price_for, "socks")
        self.assertEqual(state.topics[0].filters.max_price, 78)
        self.assertFalse(state.topics[0].budget_pending)
        result = self.send("Show socks under $54.")
        self.assertEqual(result["filters"]["max_price"], 54)
        self.assertFalse(dialogue.recall(self.session).unresolved_price_for)


class ModelAddresses(unittest.TestCase):
    def setUp(self):
        from backend.constraints import Constraints
        from backend.context_policy import Context

        self.view = Context(
            mode="pair",
            size=3,
            filters=Constraints(subcategories=frozenset({"jeans"}), max_price=75),
            criterion="rating",
            original="price",
            topics=(("wallets", "rating", "price"), ("belts", "", "")),
        )
        self.vocabulary = get_lexical_index().vocabulary

    def classify(self, message, instruction, *, view=None, goal="list", treatment="literal"):
        from backend import evidence
        from backend.context_policy import REFERENCE_MARGIN

        result = {
            "goal": {goal: 10.0, "more": 0.0},
            "route": {"new": 5.0, "edit": 0.0, "current": 0.0, "next": 0.0},
            "treatment": {treatment: 5.0},
            "target": {"first": 0.0, "last": 0.0},
            "source": {"current": 0.0, "saved": 0.0},
            "comparison": {"yes": 1.0, "no": 0.0},
        }
        evidence.apply(
            result, instruction, request(message), view or self.view, self.vocabulary, REFERENCE_MARGIN
        )
        return result

    @staticmethod
    def proposal(
        address, op="list", prelude="other", stock="other", bound="none", a="none", b="none", margin=14
    ):
        from backend.evidence import Instruction

        return Instruction(
            *(grounding.Vote(label, margin) for label in (address, op, prelude, stock, bound, a, b))
        )

    def test_same_positions_different_message_readings(self):
        from backend.evidence import top

        for where, name, first, last, route in (
            ("visible", "jeans", "price", "rating", "current"),
            ("advance", "jeans", "price", "rating", "next"),
            ("restore", "wallets", "rating", "price", "new"),
        ):
            for goal, expected in (("initial", first), ("prior", last)):
                for review, indicator in (("direct", "no"), ("compare", "yes")):
                    result = self.classify(
                        f"Choose from {name} #2 and #1.",
                        self.proposal(where, goal, review, a="second", b="first"),
                        goal="unsure",
                    )
                    self.assertEqual(top(result, "route"), route)
                    self.assertEqual(top(result, "goal"), expected)
                    self.assertEqual(top(result, "comparison"), indicator)
                    self.assertEqual(result["anchors"], (2, 1))

    def test_cannot_steal_the_visible_choice_for_a_missing_or_unchosen_list(self):
        from backend.evidence import top

        for noun in ("earrings", "belts"):
            scores = self.classify(
                f"Choose from {noun} #1 and #2.",
                self.proposal("restore", "initial", a="first", b="second"),
                goal="unsure",
            )
            self.assertEqual(top(scores, "goal"), "unsure")
            self.assertNotIn("stated_preference", scores)

    def test_explicit_positions_and_edits_cannot_be_overwritten(self):
        from backend.evidence import top

        for message in (
            "Pick from jeans #1 and #2.",
            "Choose between #2 and #3, this time under $40.",
            "Choose between jackets #2 and #3.",
            "Choose between jeans #2 and #4.",
        ):
            result = self.classify(
                message, self.proposal("advance", "prior", a="second", b="third"), goal="unsure"
            )
            self.assertEqual(top(result, "goal"), "unsure")
            self.assertNotIn("anchors", result)

    def test_only_two_mentions_can_propose_transfer_direction(self):
        from backend import evidence

        raw = [{key: 0.0 for key in options} for options in evidence.FIELDS.values()]
        raw[0].update(to_first=12.0, to_last=9.0, own=7.0)
        with patch.object(grounding, "field_scores", return_value=raw):
            for count, winner in ((0, "own"), (1, "own"), (2, "to_first"), (3, "own")):
                predicted = evidence.predict([], "", None, 0, None, None, count)
                self.assertEqual(predicted.address.label, winner)
        self.assertEqual(raw[0]["to_first"], 12.0)

    def test_only_agreement_on_the_page_can_overrule_a_stronger_location(self):
        from backend import evidence

        q = request("For the next page, compare #3 and #2.")
        proposal = self.proposal("advance", "compare", a="first", b="third", margin=7)
        for direction, expected in (("advance", "next"), ("visible", "current"), ("other", "current")):
            result = self.classify(q.raw, None, goal="compare")
            result["route"]["current"] = 12
            evidence.apply(
                result,
                proposal,
                q,
                self.view,
                self.vocabulary,
                3,
                order=(Vote(direction, 8), Vote("other", 8)),
                reading=votes("visible", "compare"),
            )
            self.assertEqual(evidence.top(result, "route"), expected)
            self.assertFalse(result.get("anchors"))
            self.assertEqual(list(q.refs), [3, 2])

    def test_referencing_a_recently_loaded_page_does_not_advance_twice(self):
        from dataclasses import replace

        from backend import evidence

        q = request("What's the description for #1 on the new page?")
        proposal = self.proposal("advance", "details", a="first", margin=7)
        for paged, expected in ((False, "next"), (True, "current")):
            view = replace(self.view, paged=paged)
            result = self.classify(q.raw, None, goal="details")
            result["route"]["current"] = 12
            evidence.apply(
                result,
                proposal,
                q,
                view,
                self.vocabulary,
                3,
                order=(Vote("advance", 15), Vote("other", 8)),
                reading=votes("visible", "details"),
            )
            self.assertEqual(evidence.top(result, "route"), expected)

    def test_an_inventory_edit_cannot_pick_a_missing_or_unrelated_list(self):
        from backend import evidence

        proposal = self.proposal("restore", stock="release")._replace(address=Vote("restore", 0.7))
        for name, location, wording, expected in (
            ("wallets", "restore", "Include sold-out items.", "recall"),
            ("wallets", "search", "Include sold-out items.", "literal"),
            ("wallets", "restore", "Don't include sold-out items.", "literal"),
            ("shirts", "restore", "Include sold-out items.", "literal"),
        ):
            q = request(f"Pull up {name} again. {wording}")
            result = self.classify(q.raw, None)
            reading = votes(location, stock="release")._replace(location=Vote(location, 1.1))
            evidence.apply(result, proposal, q, self.view, self.vocabulary, 3, reading=reading)
            self.assertEqual(evidence.top(result, "treatment"), expected)

    def test_recovering_two_fields_requires_the_same_owner_and_permission(self):
        from backend import evidence

        proposal = self.proposal("restore", stock="keep")._replace(address=Vote("restore", 1))
        relation = clauses.Reading(Vote("restore", 10), Vote("none", 9), Vote("require", 8))
        for owner, name, edit, expected in (
            ("saved", "wallets", "", "carry_budget_stock"),
            ("current", "wallets", "", "carry_budget"),
            ("saved", "shirts", "", "carry_budget"),
            ("saved", "wallets", " Include sold-out items.", "carry_budget"),
        ):
            q = request(f"Bring back {name} with the same price cap and availability.{edit}")
            result = self.classify(q.raw, None, treatment="carry_budget")
            evidence.apply(
                result, proposal, q, self.view, self.vocabulary, 3, relation=relation, owner=Vote(owner, 9)
            )
            self.assertEqual(evidence.top(result, "treatment"), expected)

    def test_both_reference_models_can_resolve_disagreement_about_time(self):
        from backend import evidence

        q = request("Pick one from #2 and #1.")
        for proposed, actual, term, expected in (
            ("prior", "initial", "first", "price"),
            ("initial", "prior", "latest", "rating"),
        ):
            result = self.classify(q.raw, None, goal="unsure")
            instruction = self.proposal("visible", proposed, "direct", a="second", b="first", margin=7)
            evidence.apply(
                result,
                instruction,
                q,
                self.view,
                self.vocabulary,
                3,
                order=(Vote("visible", 10), Vote(term, 10)),
                reading=votes("visible", actual),
            )
            self.assertEqual(evidence.top(result, "goal"), expected)

    def test_two_named_lists_can_address_the_price_on_the_visible_page(self):
        from backend import evidence

        for message, recipient in (
            ("Use the allowance for jeans on wallets.", "last"),
            ("Open wallets at the allowance for these jeans.", "first"),
        ):
            proposal = self.proposal("restore")
            relation = clauses.Reading(Vote("active", 22), Vote("none", 8), Vote("keep", 10))
            result = self.classify(message, None, treatment="recall")
            evidence.apply(
                result, proposal, request(message), self.view, self.vocabulary, 3, relation=relation
            )
            self.assertEqual(evidence.top(result, "target"), recipient)
            self.assertEqual(evidence.top(result, "treatment"), "carry_budget")
        # A presentation of two saved categories needn't mention the page.
        no_owner = "Show the belts and wallets at the same allowance."
        result = self.classify(no_owner, None, treatment="recall")
        evidence.apply(
            result, proposal, request(no_owner), self.view, self.vocabulary, 3, relation=relation
        )
        self.assertEqual(evidence.top(result, "treatment"), "recall")

    def test_inventory_edit_is_independent_of_who_owns_the_limit(self):
        from backend.evidence import top

        for name in ("to_first", "to_last"):
            for stock, clause in (
                ("require", "I need these in stock."),
                ("release", "Accept sold-out items."),
            ):
                s = self.classify(
                    "Apply the spending limit for wallets to belts. " + clause,
                    self.proposal(name, stock=stock),
                    treatment="carry_stock",
                )
                self.assertEqual(top(s, "target"), name.removeprefix("to_"))
                self.assertEqual(top(s, "treatment"), "carry_budget")
                if stock == "release":
                    self.assertEqual(s["availability"], stock)
            s = self.classify(
                "Apply the spending limit for wallets to belts. Don't allow sold-out items.",
                self.proposal(name, stock="release"),
            )
            self.assertNotEqual(s.get("availability"), "release")

    def test_price_proposal_cannot_become_a_value_or_revoke_a_refusal(self):
        from backend.evidence import price

        weak = self.proposal("new", bound="le", margin=0.1)
        strong = self.proposal("new", bound="le")
        req = request("Show me wallets. I can allocate $48 per unit.")
        self.assertEqual(price(req, None, weak, 3), (req, None))
        resolved, op = price(req, None, strong, 3)
        self.assertEqual((op, resolved.changes.max_price), ("le", 48))
        no = request("I never agreed to budget $48 per unit.")
        self.assertEqual(price(no, None, strong, 3), (no, None))

    def test_incomplete_or_ambiguous_plans_retain_their_original_scores(self):
        from dataclasses import replace

        for view, p in (
            (self.view, None),
            (self.view, self.proposal("other", "other")),
            (self.view, self.proposal("to_first", margin=0.1)),
            (replace(self.view, waiting=True), self.proposal("to_first")),
            (replace(self.view, photo=True), self.proposal("to_first")),
        ):
            result = self.classify("Bring the spending limit from belts to wallets.", p, view=view)
            self.assertEqual(result["treatment"], {"literal": 5.0})
            self.assertEqual(result["target"], {"first": 0.0, "last": 0.0})
