"""Validate catalog-backed page availability and the boundaries of literal references."""

import unittest

from backend.constraints import Constraints
from backend.planning import read_only
from backend.retrieval import get_lexical_index, retrieve_products
from backend.shopping_language import Request, normalize
from eval.policy_examples import catalog


class ExplicitCategoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = get_lexical_index()

    def test_eligible_pages_survive_category_aliases_and_stock_limits(self):
        count = 0
        for key, en, zh, *_ in catalog():
            for stock in (False, True):
                costs = sorted(
                    p["price"]
                    for p in self.index.by_id.values()
                    if p["subcategory"] == key and (not stock or p["inventory_status"] == "in_stock")
                )
                cap = costs[min(4, len(costs) - 1)] if stock and costs else None
                hard = Constraints(subcategories=frozenset({key}), in_stock=stock, max_price=cap)
                eligible = {pid for pid, item in self.index.by_id.items() if hard.matches(item)}
                for text in (en, normalize(zh)):
                    with self.subTest(key=key, text=text, stock=stock):
                        results = retrieve_products(
                            query=text, constraints=hard, strategy="bm25-rules", top_k=3, mode="text"
                        )
                        ids = {str(p["id"]) for p in results}
                        self.assertTrue(ids <= eligible)
                        self.assertEqual(len(ids), min(len(eligible), 3))
                        self.assertEqual(len(ids), len(results))
                        count += 1
        self.assertEqual(count, 4 * len(list(catalog())))

    def test_a_generic_bag_reference_does_not_shadow_a_product_or_an_unrelated_word(self):
        from backend.constraints import TOPIC_GROUPS

        def names(msg):
            return Request.parse(msg, self.index.vocabulary, 3, interpret=False).changes.subcategories

        for text in ("我想再看包。", "包类", "先看看包的价格", "买个包"):
            self.assertEqual(names(text), TOPIC_GROUPS["bags"], text)
        for text in ("看包装", "包括我选的两件", "包邮吗", "面包"):
            self.assertFalse(names(text), text)
        self.assertEqual(names("我想买个钱包"), {"wallets"})
        self.assertEqual(names("给笔记本电脑挑个包"), {"laptop_bag"})

    def test_backfill_obeys_exclusions_and_never_invents_a_match(self):
        def query(filters, exclude_id=None):
            return retrieve_products(
                query="unknownalias",
                constraints=filters,
                strategy="bm25-rules",
                top_k=3,
                mode="text",
                exclude_id=exclude_id,
            )

        topic = frozenset({"socks"})
        self.assertFalse(query(Constraints()))
        self.assertFalse(query(Constraints(subcategories=topic, max_price=0)))
        self.assertFalse(query(Constraints(subcategories=topic, excluded_subcategories=topic)))
        filters = Constraints(subcategories=topic, in_stock=True, excluded_colors=frozenset({"red"}))
        initial = query(filters)
        self.assertEqual(len(initial), 3)
        blocked = initial[0]["id"]
        retry = query(filters, blocked)
        self.assertEqual(len(retry), 3)
        self.assertEqual(retry, query(filters, blocked))
        for p in retry:
            self.assertNotEqual(p["id"], blocked)
            self.assertTrue(filters.matches(p))
            self.assertEqual(p["match_debug"]["lexical_score"], 0)
            self.assertEqual(p["match_debug"]["text_score"], 0)

    def test_non_product_ordinals_do_not_move_card_positions(self):
        for text, ids in (
            ("For my third errand, compare the first and second belts.", [1, 2]),
            ("First restore my search for scarves. Then open the last item.", [3]),
            ("Bangles first, bracelets last. Compare the first pair of results.", [1, 2]),
            ("Start with watches first. Pick from the last pair of options.", [2, 3]),
            ("Open the first pair of socks.", [1]),
            ("Look at the last pair of earrings first.", [3]),
            ("I need belts one more time. Open the second result.", [2]),
            ("在我的购物清单上，第一项是帽子。打开第三件。", [3]),
            ("第一样我准备挑衬衫，选第二款和第三款比较。", [2, 3]),
            ("My first purchase will be watches.", []),
            ("The second item on my shopping list is coats. Open the third result.", [3]),
            ("Compare the first item on this list with the last one.", [1, 3]),
            ("开最后一页找手套，打开第三款看看。", [3]),
            ("我购物清单上的第一项是皮带，给我比较第二件和第三件。", [2, 3]),
            ("这份结果里我要看第一项和第三项的差别。", [1, 3]),
            ("Reopen my last-but-one saved search and open item 1.", [1]),
            ("恢复搜索里倒数第四条的条件，点开第二件。", [2]),
            ("之前的查询从最近的算，恢复第二个，比较第一和第三款。", [1, 3]),
            ("打开这个搜索里第二个商品。", [2]),
            ("从最近离开的品类开始往前数，打开第三个，里面前两件哪个评分高？", [1, 2]),
        ):
            with self.subTest(text=text):
                req = Request.parse(text, self.index.vocabulary, 3, "list", (), interpret=False)
                self.assertEqual(req.refs, ids)

    def test_search_order_cannot_change_a_product_reference(self):
        from eval.history_examples import relative_actions

        def references(row):
            return Request.parse(row.message, self.index.vocabulary, 3, row.state, (), interpret=False).refs

        rows = list(relative_actions(size=64))
        # Each group has six past searches. We ask for the same product
        # operation on that search and on the current page in both languages.
        for start in range(0, len(rows), 28):
            for offset in range(24):
                query, _ = rows[start + offset]
                bare, _ = rows[start + 24 + offset % 2]
                refs = references(bare)
                self.assertEqual(len(refs), 1 if query.goal == "details" else 2, bare.message)
                self.assertEqual(references(query), refs, query.message)

    def test_ordered_search_references_leave_only_the_inspection_positions(self):
        from eval.history_examples import ordered_references

        def refs(text):
            return Request.parse(text, self.index.vocabulary, 3, "list", (), interpret=False).refs

        for row, _ in ordered_references(size=48):
            if row.history == "page":
                self.assertTrue(refs(row.message), row.message)
                continue
            marker = ". On those results, " if row.message.isascii() else "。在那里，"
            inspection = row.message.partition(marker)[2]
            self.assertEqual(refs(row.message), refs(inspection) if inspection else [], row.message)

        for text in (
            "Open the third product from the most recent category.",
            "Sort my saved searches by recency. Open the third item in this list.",
            "Take my earlier searches with the latest first. Please open item 3.",
            "上次的查询按从新到旧排，打开第三个结果。",
        ):
            self.assertEqual(refs(text), [3], text)

    def test_price_ceiling_and_checkout_remain_independent(self):
        for clause in (
            "The most we'd pay is",
            "Most I can spend on each is",
            "The maximum I could offer would be",
        ):
            req = Request.parse(clause + " $73", self.index.vocabulary, 0, "start", (), interpret=False)
            self.assertFalse(req.invalid_budget)
            self.assertEqual(req.changes.max_price, 73)
            self.assertTrue(req.changes.max_inclusive)
        self.assertFalse(read_only("check out the selection of shoes"))
        self.assertFalse(read_only("show us a selection of sports shoes for us to check out"))
        self.assertFalse(read_only("open a page of watches for me to check out. compare #1 with #3"))
        for protected in (
            "checkout",
            "check out now",
            "check out the cart",
            "open a list of socks for me to check out now",
            "bring up a list of cart items for me to check out",
            "open a page of belts for me to check out. place an order",
            "show a range of hats for me to check out, then add #2 to the cart",
            "check out the selection of hats and place an order",
            "check out your assortment of belts and add #2 to the cart",
            normalize("找衬衫然后直接下单"),
        ):
            self.assertTrue(read_only(protected), protected)

    def test_category_questions_reach_planning_and_checkout_remains_protected(self):
        def parse(message):
            return Request.parse(message, self.index.vocabulary, 3, interpret=False)

        for text in (
            "Could I check out socks?",
            "May we also check out belts? Compare #1 and #3.",
            "Instead of looking at watches, can we check out wallets?",
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertFalse(read_only(req.text))
                self.assertTrue(req.changes.subcategories)
                self.assertEqual(req.raw, text)
        for text in (
            "哪些帽子能下单？",
            "有哪些衬衫今天就可以下单？",
            "哪几款钱包现在能下单？最多30美元。",
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertFalse(read_only(req.text))
                self.assertTrue(req.changes.in_stock and req.changes.subcategories)
        for text in (
            "Check out socks.",
            "Can I check out?",
            "Could I check out this one?",
            "Can we check out socks now?",
            "Can we check out the items in my cart?",
            "Can we check out socks? Place an order.",
            "Can I check out shirts? Add #3 to my cart.",
            "Can I check out wallets? Buy them.",
            "现在就下单。",
            "帮我下单买钱包。",
            "哪些钱包能下单？直接帮我下单。",
            "这些帽子可以下单吗？",
            "可以帮我把手表下单吗？",
        ):
            self.assertTrue(read_only(parse(text).text), text)

    def test_dropping_stock_does_not_grant_permission_to_remove_the_budget(self):
        from backend.dialogue import Conversation
        from backend.planning import protected_action

        def parse(text):
            return Request.parse(text, self.index.vocabulary, 3, "list", (), interpret=False)

        for text in (
            "No stock filter. Keep the price cap.",
            "Leave availability unrestricted. Which of #3 and #2 is cheaper?",
            "No stock restriction. Which costs less, the second or the first? Compare both.",
            "库存不限。第一件和第二件的评分哪个更高？",
            "No in-stock restriction, same budget.",
            "Leave availability unrestricted.",
            "Stock won't matter.",
            "价格不变，库存情况无所谓。",
            "现货状态不管，预算不变。",
            "有没有货均可。",
            "有没有现货都行。",
            "不在乎有无库存。",
            "Same budget, regardless of what is in stock.",
            "Only carry the color. Availability is open.",
        ):
            with self.subTest(text=text):
                req = parse(text)
                self.assertEqual(req.clear, {"stock"})
                self.assertFalse(req.changes.in_stock)
                self.assertIsNone(protected_action(req, Conversation()))
        for uncertain in (
            "Drop the stock filter?",
            "No stock filter. Is that okay?",
            "Stock doesn't matter. Which costs less, #1 or #2? Are you sure?",
            "No stock filter. Should I remove the budget for #1 and #2?",
            "No stock restriction. Maybe compare #1 and #2?",
            "库存不限。能把第一件和第二件的限制也去掉？",
        ):
            with self.subTest(uncertain=uncertain):
                self.assertEqual(
                    protected_action(parse(uncertain), Conversation()).name, "ask_clarification"
                )

        for veto in (
            "No, please don't drop the in stock requirement.",
            "I never said to ignore availability.",
            "别取消库存要求。",
            "No stock filter. Don't remove my budget.",
        ):
            with self.subTest(veto=veto):
                self.assertEqual(protected_action(parse(veto), Conversation()).name, "decline")

    def test_ceiling_changed_to_an_amount_or_by_an_amount(self):
        for clause in ("最多准备付", "最多打算花", "最多想出", "至多计划花"):
            req = Request.parse(clause + "94美元", self.index.vocabulary, 3, interpret=False)
            self.assertEqual(req.changes.max_price, 94)
            self.assertFalse(req.refs)
        for direction in ("高", "低"):
            for phrase in ("价格上限", "最高价", "预算"):
                raw = f"{phrase}调{direction}到84美元，含84美元"
                req = Request.parse(raw, self.index.vocabulary, 3, interpret=False)
                self.assertEqual(req.changes.max_price, 84)
                self.assertTrue(req.changes.max_inclusive)
                self.assertFalse(req.invalid_budget)
        for text in ("别把预算调高到115美元", "价格调低了10美元", "最高价调低到80欧元"):
            req = Request.parse(text, self.index.vocabulary, 3, interpret=False)
            self.assertTrue(req.invalid_budget, text)


class IntentTests(unittest.TestCase):
    def test_model_can_distinguish_a_stated_amount_from_a_borrowed_condition(self):
        from backend.context_policy import resolve_owner
        from backend.qwen_policy import transfer_source
        from backend.retrieval import get_lexical_index
        from backend.shopping_language import Request

        def apply(message, *, literal=10, saved=True, treatment="carry_budget"):
            req = Request.parse(message, get_lexical_index().vocabulary, 3, interpret=False)
            scores = {
                "treatment": {treatment: 9, "literal": 1},
                "source": {"current": -1, "saved": 1, "recall": -3},
            }
            local = {"current": 6, "saved": -5, "recall": 0, "literal": literal}
            chosen = resolve_owner(scores, treatment, local, req, saved=saved)
            return chosen, scores

        chosen, scored = apply("Belts up to $62")
        self.assertEqual(chosen, "literal")
        self.assertNotIn("source", scored)
        self.assertEqual(scored["treatment"], {"literal": 9})
        # High scores cannot invent a missing value, override a carry
        # instruction, or remove a second required field.
        for text in ("Belts", "Belts up to €62", "Same budget for belts. At most $62"):
            self.assertEqual(apply(text)[0], "carry_budget", text)
        self.assertEqual(apply("Belts up to $62", treatment="carry_budget_color")[0], "carry_budget_color")
        chosen, scored = apply("Belts up to $62", literal=7)
        self.assertEqual(chosen, "carry_budget")
        self.assertEqual(transfer_source(scored, chosen, ""), "")
        chosen, scored = apply("Find belts", saved=False)
        self.assertEqual(transfer_source(scored, chosen, ""), "unknown")

    def test_price_source_abstention_is_symmetric_and_only_for_implicit_donors(self):
        from backend.qwen_policy import transfer_source

        for gap, expected in ((-6, ""), (-2, "unknown"), (0, "unknown"), (2, "unknown"), (6, "saved")):
            scores = {"source": {"current": 12, "saved": 12 + gap, "recall": -2}}
            self.assertEqual(transfer_source(scores, "carry_budget", ""), expected)
            self.assertEqual(transfer_source(scores, "carry_budget", "last"), "")
            self.assertEqual(transfer_source(scores, "recall", ""), "")
        self.assertEqual(transfer_source({}, "carry_budget", ""), "")

    def test_rank_on_a_shopping_list_and_rank_on_a_result_page(self):
        from backend.context_policy import resolve_anchor

        for prior, role, expected in (
            ("details", "task", "list"),
            ("list", "card", "details"),
            ("details", "other", "details"),
            ("compare", "task", "compare"),
            ("compare", "card", "compare"),
        ):
            with self.subTest(prior=prior, role=role):
                scores = {"details": 1, "list": 3, "compare": 2, prior: 5}
                before = sorted(scores.values())
                resolve_anchor(scores, {"task": -1, "card": -1, "other": -1, role: 8}, has_reference=True)
                self.assertEqual(max(scores, key=scores.get), expected)
                self.assertEqual(before, sorted(scores.values()))

        query = {"list": 3, "details": -2}
        resolve_anchor(query, {"task": -1, "card": 9, "other": 1}, has_reference=False)
        self.assertEqual(query, {"list": 3, "details": -2})
        query = {"list": -2, "details": 3}
        resolve_anchor(
            query, {"task": -1, "card": 1, "other": 0}, has_reference=False, separate_search=True
        )
        self.assertEqual(query, {"list": 3, "details": -2})
        for standalone, reference, expected in (
            (True, False, "list"),
            (True, True, "details"),
            (False, False, "details"),
        ):
            proposal = {"list": -1, "details": 1}
            resolve_anchor(
                proposal,
                {"task": -2, "card": 0, "other": 2},
                has_reference=reference,
                separate_search=standalone,
            )
            self.assertEqual(max(proposal, key=proposal.get), expected)

    def test_decoding_couples_actions_with_targets_and_excludes_rejections(self):
        from backend.context_policy import INTENT_OUTPUTS, category_pair

        # The marginal winners put together would choose the wrong pair.
        # The strongest joint result points to a rejected name and is illegal.
        joint = dict.fromkeys(INTENT_OUTPUTS["binding"], 0)
        joint.update(first_recall=100, middle_redirect=20, last_recall=10)
        intent = {
            "target": {"first": 0, "middle": 0, "last": 3},
            "action": {"recall": 1, "redirect": 0},
            "binding": joint,
        }
        order = ("jeans", "gloves", "belts")
        for valid, action, label in (
            (order, "recall", "first"),
            (order[1:], "redirect", "first"),
            (order[:2], "recall", "first"),
        ):
            winner, targets = category_pair(intent, order, valid)
            self.assertEqual(winner, action)
            self.assertEqual(len(targets), len(valid))
            self.assertEqual(max(targets, key=targets.get), label)

    def test_operation_and_reviewer_must_be_supported_by_model_scores(self):
        from backend.context_policy import resolve_operation

        intent = {
            "operation": {"price": 5.0, "list": -2.0},
            "compare_next": {"yes": 6.0, "no": 0.0},
            "open_next": {"yes": -1.0, "no": 2.0},
        }
        for base, expected in ((5.0, "price"), (12.0, "list")):
            raw = {
                "goal": {"list": base, "price": 2.0, "product": 1.0},
                "comparison": {"yes": 0.0, "no": 1.0},
                "description": {"yes": 2.0, "no": 1.0},
            }
            resolve_operation(raw, intent)
            self.assertEqual(max(raw["goal"], key=raw["goal"].get), expected)
            self.assertEqual(raw["goal"][expected], base)
            self.assertEqual(raw["comparison"]["yes"] > raw["comparison"]["no"], expected == "price")
            self.assertEqual(raw["description"]["yes"] > raw["description"]["no"], expected == "list")

    def test_optional_steps_keep_a_strong_general_prediction(self):
        from backend.context_policy import resolve_operation

        scores = {
            "goal": {"price": 3, "list": -1},
            "comparison": {"yes": 8, "no": 0},
            "description": {"yes": 0, "no": 8},
        }
        resolve_operation(
            scores,
            {
                "operation": {"price": 4, "list": 0},
                "compare_next": {"yes": 0, "no": 10},
                "open_next": {"yes": 10, "no": 0},
            },
        )
        self.assertGreater(scores["comparison"]["yes"], scores["comparison"]["no"])
        self.assertGreater(scores["description"]["no"], scores["description"]["yes"])

    def test_revisited_target_can_copy_selected_fields_from_either_search(self):
        from backend.context_policy import TRANSFER_SLOTS, resolve_named_search

        for label in ("current", "saved"):
            for slot in TRANSFER_SLOTS:
                with self.subTest(source=label, slot=slot):
                    base = {"treatment": {"literal": 1, "recall": 12, "carry_filters": 2}}
                    roles = {"source": {"saved": -1, "current": -1, "recall": 1}}
                    intent = {
                        "source": {**roles["source"], label: 8},
                        "extent": {"fields": 6, "all": 0},
                        **{"keep_" + k: {"yes": 4 if slot == k else -2, "no": 1} for k in TRANSFER_SLOTS},
                    }
                    action = resolve_named_search(base, "recall", roles, intent, saved=True)
                    self.assertEqual(action, "carry_" + slot)
                    self.assertEqual(max(base["source"], key=base["source"].get), label)
                    self.assertEqual(base["treatment"][action], 12)

    def test_requested_distance_is_independent_of_available_slots(self):
        from backend.context_policy import Context, history_evidence

        topics = tuple((name, "", "") for name in ("wallets", "jeans", "belts", "backpacks"))
        for count in range(5):
            with self.subTest(count=count):
                full = Context(mode="list", size=3, topics=topics)
                partial = Context(mode="list", size=3, topics=topics[:count])
                self.assertEqual(history_evidence(full).tolist(), history_evidence(partial).tolist())

    def test_uncertain_saved_position_cannot_default_to_the_newest(self):
        from backend.context_policy import resolve_history
        from backend.policy import saved_index

        for rank in ("previous", "second", "third", "fourth", "oldest", "unknown"):
            for count in range(5):
                order = ["previous", "second", "third", "fourth"][:count]
                if rank == "oldest" and order:
                    expected = count - 1
                else:
                    expected = order.index(rank) if rank in order else None
                self.assertEqual(saved_index(rank, count), expected)

        page = {"history": {"page": 4, "second": -1}, "reference": {"page": 3, "search": -1}}
        proposal = {"route": {"new": 3}, "treatment": {"recall": 8}}
        resolve_history(proposal, page, "recall")
        self.assertEqual(proposal["history"], {"unknown": 0})
        proposal = {"route": {"new": -2, "current": 5}, "treatment": {"recall": 1, "literal": 6}}
        uncertain = {"history": {"page": 2, "second": 3}, "reference": {"page": 1, "search": 2}}
        self.assertEqual(resolve_history(proposal, uncertain, "literal"), "literal")
        self.assertNotIn("history", proposal)

    def test_three_name_filter_transfer_needs_corroboration_to_become_a_return(self):
        import numpy as np

        from backend.context_policy import supports_binding

        scores = {"carry_filters": 6, "recall": 1, "redirect": 0}
        targets = {"first": 0, "middle": 3, "last": 1}
        local = np.array([[0, 1], [8, 1], [2, 0]])
        self.assertTrue(supports_binding(scores, "recall", targets, local))
        self.assertFalse(supports_binding(scores, "recall", targets, None))
        self.assertFalse(supports_binding(scores, "redirect", targets, local))
        self.assertFalse(supports_binding(scores, "recall", {**targets, "last": 4}, local))
        self.assertFalse(supports_binding({**scores, "carry_filters": 9}, "recall", targets, local))

    def test_ambiguous_history_needs_clear_evidence_to_displace_a_price_edit(self):
        from backend.context_policy import resolve_history

        def choose(rank, support, price_edit=True, literal=5):
            predictions = {
                "route": {"new": 0, "edit": 5},
                "treatment": {"literal": literal, "recall": 0},
                "goal": {"list": 6},
            }
            intent = {
                "history": {"page": 0, rank: support},
                "reference": {"page": 0, "search": support},
                "operation": {"list": 1},
            }
            result = resolve_history(predictions, intent, "literal", price_edit=price_edit)
            return result, predictions.get("history")

        self.assertEqual(choose("unknown", 6), ("literal", None))
        self.assertEqual(choose("unknown", 5, literal=1)[0], "recall")
        self.assertEqual(choose("unknown", 6, price_edit=False)[0], "recall")
        self.assertEqual(choose("unknown", 10), ("recall", {"page": 0, "unknown": 10}))
        self.assertEqual(choose("third", 6), ("recall", {"page": 0, "third": 6}))

    def test_ranked_search_can_redirect_a_comparison_but_the_page_head_can_veto_it(self):
        from backend.context_policy import resolve_history

        def decide(search, page):
            result = {
                "goal": {"compare": 8, "list": -4},
                "route": {"current": 2, "new": 1},
                "treatment": {"literal": 7, "recall": 1},
            }
            intent = {
                "reference": {"search": search, "page": page},
                "history": {"page": -5, "third": 10, "previous": 3},
                "operation": {"compare": 3, "list": -5},
            }
            operation = resolve_history(result, intent, "literal")
            return operation, result

        action, result = decide(10, -3)
        self.assertEqual(action, "recall")
        self.assertGreater(result["route"]["new"], result["route"]["current"])
        self.assertGreater(result["treatment"]["recall"], result["treatment"]["literal"])
        self.assertEqual(max(result["history"], key=result["history"].get), "third")
        self.assertEqual(max(result["goal"], key=result["goal"].get), "compare")
        action, result = decide(-3, 10)
        self.assertEqual(action, "literal")
        self.assertNotIn("history", result)
        self.assertGreater(result["route"]["current"], result["route"]["new"])

    def test_postponing_a_search_preserves_mention_order_and_shifts_the_target(self):
        from backend.context_policy import INTENT_OUTPUTS, role_names
        from eval.scheduled_examples import postponed_searches
        from eval.train_context import supervision

        vocabulary = get_lexical_index().vocabulary
        groups = list(postponed_searches(size=4))
        for start in range(0, len(groups), 24):
            rows = groups[start : start + 24]
            self.assertEqual(
                {supervision(row, "binding") for row, _ in rows}, set(INTENT_OUTPUTS["binding"])
            )
            self.assertEqual(len({c for _, c in rows}), 2)
            self.assertEqual(len({r.goal for r, _ in rows}), 1)
            orders = set()
            for row, context in rows:
                req = Request.parse(row.message, vocabulary, 3, context.mode, (), interpret=False)
                names, valid = role_names(req, vocabulary, row.treatment)
                self.assertEqual(names, valid)
                self.assertEqual(len(names), 3)
                orders.add(tuple(names))
            self.assertEqual(len(orders), 1)

    def test_training_has_paired_actions_controls_and_missing_positions(self):
        from eval.anchor_examples import numbered_searches, paired_directions
        from eval.history_examples import (
            matched_distances,
            ordered_references,
            relative_actions,
            search_distances,
        )
        from eval.intent_examples import side_trips
        from eval.scheduled_examples import scheduled_tasks
        from eval.selective_examples import (
            field_owners,
            implicit_fields,
            selective_transfers,
        )
        from eval.train_context import supervision

        self.assertEqual({r.anchor for r, _ in numbered_searches(size=1)}, {"card", "task", "other"})
        triples = list(paired_directions(size=1))
        self.assertEqual(len({supervision(r, "binding") for r, _ in triples}), 6)
        self.assertTrue(all(c == triples[i // 4 * 4][1] for i, (_, c) in enumerate(triples)))
        steps = list(scheduled_tasks(size=1))
        self.assertEqual(len({r.operation for r, _ in steps}), 6)
        self.assertEqual(len({context for _, context in steps}), 1)
        fields = list(selective_transfers(size=1))
        self.assertEqual(
            {(r.source, r.treatment) for r, _ in fields},
            {
                (s, k)
                for s in ("current", "saved")
                for k in ("carry_budget", "carry_stock", "carry_budget_stock")
            },
        )
        ranks = list(search_distances(size=5))
        self.assertEqual({len(c.topics) for r, c in ranks if r.history == "fourth"}, {0, 1, 2, 3, 4})
        controls = list(matched_distances(size=5))
        self.assertEqual({supervision(r, "reference") for r, _ in controls}, {"search", "page"})
        self.assertTrue(
            all((supervision(r, "reference") == "search") == (r.treatment == "recall") for r, _ in controls)
        )
        relative = list(relative_actions(size=1))
        for i in range(0, 24, 4):
            for (saved, original), (page, current) in zip(
                relative[i : i + 2], relative[i + 2 : i + 4], strict=True
            ):
                self.assertEqual((original, saved.goal), (current, page.goal))
                self.assertEqual(supervision(saved, "reference"), "search")
                self.assertEqual(supervision(page, "reference"), "page")
                self.assertNotEqual(saved.message, page.message)
        examples = list(ordered_references(size=1))
        self.assertEqual(
            {r.history for r, _ in examples}, {"previous", "second", "third", "fourth", "unknown", "page"}
        )
        self.assertEqual(len({ctx for _, ctx in examples}), 1)
        pivots = list(side_trips(size=1))
        self.assertEqual(
            {(row.independent, bool(ctx.topics)) for row, ctx in pivots},
            {(k, exists) for k in ("yes", "no") for exists in (True, False)},
        )
        owners = list(field_owners(size=1))
        self.assertEqual({row.source for row, _ in owners}, {"current", "saved"})
        self.assertEqual(len({(row.treatment, ctx) for row, ctx in owners}), 1)
        limits = list(implicit_fields(size=1))
        self.assertEqual(len({(r.source, r.treatment) for r, _ in limits}), 6)
        self.assertEqual({supervision(r, "reference") for r, _ in limits}, {""})
