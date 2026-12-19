"""Checks for source binding, session isolation and the lifetime of page references."""

import json
import os
import unittest
from copy import deepcopy
from dataclasses import replace
from itertools import combinations
from pathlib import Path
from unittest.mock import Mock, patch
from uuid import uuid4

from pydantic import SecretStr, ValidationError

from backend import agent, dialogue, qwen_policy
from backend.constraints import Constraints
from backend.context_policy import (
    TRANSFER_SLOTS,
    Context,
    resolve_criterion,
    resolve_transfer,
)
from backend.dialogue import Conversation, Search, Topic
from backend.policy import Plan, Policy
from backend.retrieval import get_lexical_index
from backend.shared_session import SessionUnavailable
from backend.shopping_language import Request
from eval.bundle_replay import replay as replay_bundles
from eval.context_study import recent_only, session_snapshot
from eval.eval_agent import agent_client
from eval.policy_examples import catalog
from eval.service import local_api


def plan(route="new", goal="list", scope="none", **fields):
    return Plan.model_validate(
        {
            "route": route,
            "goal": goal,
            "scope": scope,
            "positions": [],
            "bound": "none",
            "treatment": "literal",
            "article": "",
            "ask_if_empty": [],
            **fields,
        }
    )


class TopicTests(unittest.TestCase):
    def test_chinese_postfix_exclusions_stay_in_their_own_clause(self):
        from backend.context_policy import project_target, role_names

        vocab = get_lexical_index().vocabulary
        text = "皮带我先不要了。回头再看原来的钱包。手表暂时不需要。"
        req = Request.parse(text, vocab, 3, interpret=False)
        ordered, valid = role_names(req, vocab, "recall")
        self.assertEqual(ordered, ("belts", "wallets", "watches"))
        self.assertEqual(valid, ("wallets",))
        self.assertEqual(
            project_target({"first": 12, "middle": 1, "last": 6}, ordered, valid), {"first": 1}
        )
        self.assertEqual(req.changes.excluded_subcategories, {"belts", "watches"})
        expected = self.chat("Black wallets in stock below $133")
        self.chat("Backpacks under $77")
        found = self.chat(text, plan(treatment="recall"))
        self.assertEqual(found["filters"], expected["filters"])
        other = Request.parse("背包不要黑色", vocab, 3, interpret=False)
        self.assertEqual(other.changes.subcategories, {"backpacks"})
        self.assertEqual(other.changes.excluded_colors, {"black"})

    def test_numbered_queries_and_card_numbers_have_independent_scopes(self):
        vocab = get_lexical_index().vocabulary
        for message in (
            "Looking through my saved queries, restore the fourth one. Compare #3 and #2.",
            "Return to my second most recent prior search, then show items 3 and 2.",
            "Use the category I last set a budget for and compare #3 and #2.",
            "Searches newest first. Could you reopen number three, then compare #3 and #2?",
            "所有查询从新到旧，按原条件重开第四个。接着比较第3个和第2个。",
            "搜索记录从后往前数第二份，看看其中第3项和第2项。",
        ):
            with self.subTest(message=message):
                req = Request.parse(message, vocab, 3, interpret=False)
                self.assertEqual(req.refs, [3, 2])
        for message in (
            "Restore my saved searches, then look at the third item.",
            "显示最近的搜索，打开第三个商品。",
            "Reopen the latest query, then show item 3.",
        ):
            with self.subTest(message=message):
                self.assertEqual(Request.parse(message, vocab, 3, interpret=False).refs, [3])

    def test_mention_offsets_keep_spoken_order_and_compound_names(self):
        from backend.context_policy import named_spans, token_spans

        vocab = get_lexical_index().vocabulary
        for text, names in (
            ("T-shirts, grey running shoes, then laptop bags", ("tshirts", "sports_shoes", "laptop_bag")),
            ("运动鞋和T恤等会再看。先恢复双肩包。", ("sports_shoes", "tshirts", "backpacks")),
            ("Wallets, scarves or jeans. Compare the top two.", ("wallets", "scarves", "jeans")),
            ("A top and the top-rated belts", ("tops", "belts")),
        ):
            spans = named_spans(text, vocab)
            self.assertEqual(tuple(key for _, _, key in spans), names)
            offsets = [(i, i + 1) for i in range(len(text) + 4)]
            indices = token_spans(spans, offsets, 4)
            self.assertEqual(indices, [(a + 4, b + 3) for a, b, _ in spans])
            self.assertIsNone(token_spans(spans, offsets[:4], 4))

    def test_rejected_category_stays_in_model_order_and_is_never_executable(self):
        from backend.context_policy import project_target, role_names

        vocab = get_lexical_index().vocabulary
        logits = {"first": 1.0, "middle": 2.0, "last": 3.0}
        for words, valid, scores in (
            ("Skip jeans. Browse wallets. Belts can wait.", ("wallets", "belts"), (2.0, 3.0)),
            ("Jeans later. Skip wallets. Browse belts.", ("jeans", "belts"), (1.0, 3.0)),
            ("Jeans later. Browse wallets. Skip belts.", ("jeans", "wallets"), (1.0, 2.0)),
        ):
            req = Request.parse(words, vocab, 3, interpret=False)
            names, allowed = role_names(req, vocab, "redirect")
            self.assertEqual(names, ("jeans", "wallets", "belts"))
            self.assertEqual(allowed, valid)
            self.assertEqual(
                project_target(logits, names, allowed), dict(zip(("first", "last"), scores, strict=True))
            )
            for target, name in zip(("first", "last"), valid, strict=True):
                self.assertEqual(req.topic_roles(vocab, target, "redirect")[0], name)
            self.assertEqual(role_names(req, vocab, "carry_budget"), (valid, valid))

    def test_rejected_distractor_is_not_saved_as_a_filter_on_a_different_category(self):
        self.chat("Belts under $115 in stock")
        self.chat("Shirts")
        restored = self.chat(
            "Skip jackets, pause the shirts, reopen belts.", plan(treatment="recall", target="last")
        )
        self.assertEqual(
            restored["filters"],
            {
                "subcategories": ["belts"],
                "in_stock": True,
                "max_price": 115,
                "max_inclusive": False,
            },
        )
        self.chat("Watches")
        self.assertFalse(dialogue.recall("test").topics[0].filters.excluded_subcategories)

    def setUp(self):
        self.decide = Mock()
        self.client = self.enterContext(
            agent_client("lexical", personalize=False, planner=Policy("test", self.decide))
        )
        self.enterContext(
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rules"))
        )

    def chat(self, text, proposal=None, key="test"):
        self.decide.return_value = proposal or plan()
        reply = self.client.post("/chat", headers={"X-Session-Id": key}, json={"message": text})
        reply.raise_for_status()
        return reply.json()["agent"]

    def test_model_selects_the_target_and_exact_transfer_in_both_directions(self):
        for key, text, target in (
            ("front", "Wallets please, using the budget and color from the belts", "first"),
            ("back", "把皮带的预算和颜色用在钱包上", "last"),
        ):
            first = self.chat("Black belts under $115 in stock", key=key)
            self.assertTrue(first["visible_ids"])
            new = self.chat(text, plan(treatment="carry_budget_color", target=target), key)
            self.assertEqual(new["steps"][0]["name"], "search_products")
            self.assertNotIn("bundle", new)
            self.assertEqual(
                new["filters"],
                {
                    "subcategories": ["wallets"],
                    "colors": ["black"],
                    "max_price": 115,
                    "max_inclusive": False,
                },
            )
            self.assertNotIn("belts", dialogue.recall(key).search.query)
        self.assertEqual(self.decide.call_count, 4)

    def test_each_bilingual_catalog_name_is_one_role_even_with_nested_nouns(self):
        vocabulary = get_lexical_index().vocabulary
        for name, english, chinese, *_ in catalog():
            for phrase in (english, chinese):
                with self.subTest(phrase=phrase):
                    req = Request.parse(phrase, vocabulary, 3, interpret=False)
                    self.assertEqual(req.changes.subcategories, {name})
                    self.assertEqual(req.topic_roles(vocabulary, ""), (name, ""))

    def test_a_family_is_one_role_even_with_multiple_catalog_types(self):
        self.chat("Black wallets under $145")
        carried = self.chat(
            "For shoes use the budget from wallets", plan(treatment="carry_budget", target="first")
        )
        self.assertEqual(
            carried["filters"],
            {
                "subcategories": ["casual_shoes", "formal_shoes", "sports_shoes"],
                "max_price": 145,
                "max_inclusive": False,
            },
        )
        self.assertTrue(carried["visible_ids"])
        back = self.chat(
            "Get me wallets using the same budget as the shoes",
            plan(treatment="carry_budget", target="first"),
        )
        self.assertEqual(
            back["filters"], {"subcategories": ["wallets"], "max_price": 145, "max_inclusive": False}
        )
        self.assertEqual([t.article for t in dialogue.recall("test").topics], ["shoes"])
        self.chat("Black belts under $115 in stock")
        moved = self.chat("用皮带的颜色找包包", plan(treatment="carry_color", target="last"))
        self.assertEqual(
            moved["filters"],
            {
                "subcategories": ["backpacks", "duffel_bag", "handbags", "laptop_bag", "messenger_bag"],
                "colors": ["black"],
            },
        )
        vocab = get_lexical_index().vocabulary
        for message, expected in (
            ("Running shoes and a laptop bag", ("sports_shoes", "laptop_bag")),
            ("bags except messenger bags", ("bags",)),
            ("wallets not shoes", ("wallets",)),
        ):
            req = Request.parse(message, vocab, 3, interpret=False)
            self.assertEqual(vocab.topic_order(req.text, req.changes.subcategories), expected)

    def test_family_search_does_not_displace_a_saved_specific_search(self):
        original = self.chat("Black backpacks under $127", plan("new", "price", "first_two"))
        self.chat("Belts below $119")
        broad = self.chat("Bags in stock", plan("new", "rating", "page"))
        self.assertIn("backpacks", broad["filters"]["subcategories"])
        state = dialogue._unpack(dialogue._pack(dialogue.recall("test")))
        self.assertEqual([t.article for t in state.topics], ["belts", "backpacks"])
        self.assertEqual(state.last_priority, "rating")
        restored = self.chat("Reopen the backpacks search", plan(treatment="recall"))
        self.assertEqual(restored["filters"], original["filters"])
        self.assertEqual(restored["first_priority"], "price")
        self.assertIsNone(restored["winner"])
        state = dialogue._unpack(dialogue._pack(dialogue.recall("test")))
        self.assertEqual([t.article for t in state.topics], ["bags", "belts"])
        family = self.chat("回到包包那次的要求", plan(treatment="recall"))
        self.assertEqual(family["filters"], broad["filters"])
        self.assertEqual(family["first_priority"], "rating")
        self.assertIsNone(family["winner"])

    def test_exact_family_filters_are_distinct_from_the_active_member(self):
        self.chat("Shoes under $134", plan("new", "price", "page"))
        self.chat("White watches")
        self.chat("Sports shoes below $165", plan("new", "rating", "page"))
        answer = self.chat(
            "Look for belts with the price ceiling from shoes",
            plan(treatment="carry_budget", target="first"),
        )
        self.assertEqual(
            answer["filters"], {"subcategories": ["belts"], "max_price": 134, "max_inclusive": False}
        )
        self.assertEqual(
            self.chat("Restore the sports shoes", plan(treatment="recall"))["first_priority"], "rating"
        )
        broad = self.chat("Restore the shoes", plan(treatment="recall"))
        self.assertEqual(broad["filters"]["max_price"], 134)
        self.assertEqual(broad["first_priority"], "price")
        self.assertFalse(dialogue.recall("test").selection)

    def test_three_mentions_require_a_model_target_and_no_ambiguous_donor(self):
        vocab = get_lexical_index().vocabulary
        scores = {"first": 1.0, "last": 2.0, "middle": 3.0}
        two = Request.parse("Watches and wallets", vocab, 3, interpret=False)
        self.assertEqual(two.target_role(vocab, "recall", scores), "last")
        options = ("Watches, wallets and belts", "手表、钱包和皮带")
        for lang, text in enumerate(options):
            req = Request.parse(text, vocab, 3, interpret=False)
            self.assertEqual(req.target_role(vocab, "redirect", scores), "middle")
            self.assertEqual(req.target_role(vocab, "carry_budget", scores), "")
            for target, article in zip(
                ("first", "middle", "last"), ("watches", "wallets", "belts"), strict=True
            ):
                key = f"switch-{lang}-{target}"
                reply = self.chat(text, plan(treatment="redirect", target=target), key)
                self.assertEqual(reply["filters"]["subcategories"], [article])
        initial = self.chat("Black wallets under $120", plan("new", "price", "page"))
        self.assertEqual(initial["first_priority"], "price")
        self.chat("Belts below $100")
        self.chat("Black watches below $155")
        for proposal in (
            plan(treatment="carry_budget", target="last"),
            plan(treatment="redirect"),
            plan(treatment="recall"),
        ):
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("ambiguous request")):
                self.assertEqual(self.chat(options[1], proposal)["pending"], "topic")
        restored = self.chat(options[1], plan(treatment="recall", target="middle"))
        self.assertEqual(restored["filters"]["subcategories"], ["wallets"])
        self.assertEqual(restored["filters"]["max_price"], 120)
        self.assertEqual(restored["first_priority"], "price")
        with self.assertRaises(ValidationError):
            plan(treatment="carry_color", target="middle")

    def test_member_refinement_keeps_the_original_family_addressable(self):
        broad = self.chat("Bags under $154", plan("new", "rating", "page"))
        narrow = self.chat("Just handbags below $94", plan("edit", "list"))
        self.assertEqual(narrow["filters"]["subcategories"], ["handbags"])
        self.assertEqual(narrow["filters"]["max_price"], 94)
        self.assertEqual(narrow["first_priority"], "rating")
        self.assertEqual([t.article for t in dialogue.recall("test").topics], ["bags"])
        self.assertEqual(
            self.chat("Restore the bags", plan(treatment="recall"))["filters"], broad["filters"]
        )

    def test_slot_heads_encode_every_subset_and_preserve_the_joint_score(self):
        for count in range(1, len(TRANSFER_SLOTS) + 1):
            for keep in combinations(TRANSFER_SLOTS, count):
                scores = {"treatment": {"carry_named": 3, "carry_filters": 1, "literal": 0}}
                for slot in TRANSFER_SLOTS:
                    scores["keep_" + slot] = {"yes": 2 if slot in keep else -1, "no": 1}
                resolve_transfer(scores)
                name = "carry_" + "_".join(keep)
                self.assertEqual(scores, {"treatment": {name: 3, "carry_filters": 1, "literal": 0}})
                self.assertEqual(plan(treatment=name).treatment, name)
        scores = {"treatment": {"carry_named": -1, "literal": 6}}
        for i, slot in enumerate(TRANSFER_SLOTS):
            scores["keep_" + slot] = {"yes": i, "no": 10}
        resolve_transfer(scores)
        self.assertEqual(scores["treatment"], {"carry_brand": -1, "literal": 6})

    def test_explicit_replacements_and_releases_override_the_copied_values(self):
        self.chat("Black belts under $132 in stock")
        answer = self.chat(
            "Wallets with the same color as the belts, any price or availability is fine",
            plan(treatment="carry_filters", target="first"),
        )
        self.assertEqual(answer["filters"], {"subcategories": ["wallets"], "colors": ["black"]})
        changed = self.chat(
            "Switch to backpacks, same color and in stock under $128",
            plan(treatment="carry_budget_color_stock"),
        )
        self.assertEqual(
            changed["filters"],
            {
                "subcategories": ["backpacks"],
                "colors": ["black"],
                "in_stock": True,
                "max_price": 128,
                "max_inclusive": False,
            },
        )
        vocab = get_lexical_index().vocabulary
        self.assertEqual(Request.parse("any color and price under $70", vocab, 3).clear, {"color"})
        self.assertEqual(Request.parse("any color and in stock", vocab, 3).clear, {"color"})
        self.assertEqual(Request.parse("颜色不限，库存不限", vocab, 3).clear, {"color", "stock"})

    def test_only_the_model_selected_subset_reaches_retrieval_including_brand_and_bounds(self):
        slots = {
            "budget": {"min_price": 51, "min_inclusive": False, "max_price": 132, "max_inclusive": False},
            "color": {"colors": ["black"]},
            "stock": {"in_stock": True},
            "brand": {"brands": ["puma"]},
        }
        for size in range(1, len(slots) + 1):
            for keep in combinations(slots, size):
                label = "carry_" + "_".join(keep)
                start = self.chat("Black Puma backpacks in stock over $51 and under $132", key=label)
                self.assertTrue(start["visible_ids"])
                # Identical words, different proposed masks. A brand may legitimately
                # produce an empty search. Even then no hidden relaxation is allowed.
                result = self.chat("Apply the selected filters to wallets", plan(treatment=label), label)
                expected = {"subcategories": ["wallets"]}
                for name in keep:
                    expected.update(slots[name])
                self.assertEqual(result["filters"], expected, label)

    def test_category_correction_keeps_filters_but_separates_search_histories(self):
        first = self.chat("Black belts under $115 in stock", plan("new", "price", "outer"))
        same = self.chat("Set the new cap below $124", plan("edit"))
        self.assertEqual((same["first_priority"], same["last_priority"]), ("price", "price"))
        other = self.chat("Wallets instead", plan("edit"))
        self.assertEqual(other["steps"][0]["name"], "refine_search")
        self.assertEqual(other["filters"], {**same["filters"], "subcategories": ["wallets"]})
        self.assertTrue(other["visible_ids"])
        self.assertIsNone(other["first_priority"])
        self.assertIsNone(other["last_priority"])
        self.assertNotIn("belt", dialogue.recall("test").search.query)
        self.chat("Choose the highest rated of all three", plan("current", "rating", "page"))
        restored = self.chat("Reopen belts", plan(treatment="recall"))
        self.assertEqual(restored["filters"], same["filters"])
        self.assertEqual(restored["first_priority"], first["last_priority"])
        self.assertEqual(dialogue.recall("test").topics[0].last_priority, "rating")

    def test_negated_category_is_never_a_positive_query_after_a_correction(self):
        for route, text in (("new", "Wallets, not belts"), ("edit", "不要皮带，改成钱包")):
            self.chat("Black belts under $115 in stock", key=route)
            result = self.chat(text, plan(route), route)
            self.assertEqual(result["filters"]["subcategories"], ["wallets"])
            self.assertEqual(result["filters"]["excluded_subcategories"], ["belts"])
            state = dialogue.recall(route)
            self.assertNotIn("belt", state.search.query)
            self.assertIn("wallets", state.search.query)
            self.assertEqual(state.topics[0].article, "belts")

    def test_repeated_returns_keep_the_newest_revision_with_bounded_topic_order(self):
        self.chat("Belts under $103", plan("new", "price", "outer"))
        self.chat("Wallets under $122")
        self.chat("Watches under $186")
        self.chat("Backpacks under $140")
        self.chat("Handbags under $135")
        for i in range(8):
            previous = 103 if i == 0 else 108 + i
            state = self.chat("Reopen belts", plan(treatment="recall"))
            self.assertEqual(state["filters"]["max_price"], previous)
            self.assertEqual((state["first_priority"], state["last_priority"]), ("price", "price"))
            self.chat("Set the new cap below $" + str(109 + i), plan("edit"))
            for article in ("wallets", "watches", "backpacks", "handbags"):
                current = self.chat("Reopen " + article, plan(treatment="recall"))
                self.assertEqual(current["filters"]["subcategories"], [article])
                self.assertIsNone(current["last_priority"])
            recovered = dialogue._unpack(dialogue._pack(dialogue.recall("test")))
            self.assertEqual(
                [t.article for t in recovered.topics], ["backpacks", "watches", "wallets", "belts"]
            )
            self.assertEqual(recovered.topics[-1].filters.max_price, 109 + i)

    def test_new_bundle_delegation_requires_both_a_plan_and_validated_list(self):
        result = self.chat("backpack and wallet under $250", plan(goal="bundle"))
        self.assertEqual(result["planner"], "test")
        self.assertTrue(result["bundle"])
        self.assertIn("optimize_bundle", [a["name"] for a in result["steps"]])
        self.assertEqual(self.decide.call_count, 1)
        invalid = self.chat("Show jackets", plan(goal="bundle"), "invalid")
        self.assertNotIn("bundle", invalid)
        self.assertEqual(invalid["pending"], "bundle")
        for extra in ({"target": "first"}, {"route": "edit"}, {"article": "backpacks"}):
            with self.assertRaises(ValidationError):
                plan(goal="bundle", **extra)

    def test_older_donor_does_not_import_the_active_category_or_other_slots(self):
        self.chat("Black watches under $130 in stock")
        self.chat("Brown belts below $85")
        actual = self.chat(
            "Use the watch price limit to find wallets", plan(treatment="carry_budget", target="last")
        )
        self.assertEqual(
            actual["filters"], {"subcategories": ["wallets"], "max_price": 130, "max_inclusive": False}
        )
        self.assertNotIn("watch", dialogue.recall("test").search.query)

    def test_source_and_target_are_independent_of_word_order_and_explicit_edits_win(self):
        self.chat("Black belts under $125 in stock")
        answer = self.chat(
            "Find brown wallets under $91 using the same filters as the belts",
            plan(treatment="carry_filters", target="first"),
        )
        self.assertEqual(answer["plan"]["target"], "first")
        self.assertEqual(
            answer["filters"],
            {
                "subcategories": ["wallets"],
                "colors": ["brown"],
                "max_price": 91,
                "max_inclusive": False,
                "in_stock": True,
            },
        )
        self.assertEqual(len(dialogue.recall("test").topics), 1)
        self.chat("forget my history")
        self.assertFalse(dialogue.recall("test").topics)

    def test_currency_repair_after_a_switch_preserves_both_topics_and_the_new_inspection(self):
        old = self.chat("Black belts below $107 in stock", plan("new", "rating", "first_two"))
        with patch.object(agent, "retrieve_products", side_effect=AssertionError("invalid price")):
            pending = self.chat(
                "Find wallets in the same color as the belts below €60. Compare #3 and #1.",
                plan("new", "compare", "mentioned", treatment="carry_color", target="first"),
            )
        self.assertEqual(pending["pending"], "budget")
        self.assertEqual(pending["filters"], {"subcategories": ["wallets"], "colors": ["black"]})
        self.assertEqual(pending["waiting"], "compare")
        self.assertFalse(pending["visible_ids"])
        self.assertIsNone(pending["last_priority"])
        state = dialogue._unpack(dialogue._pack(dialogue.recall("test")))
        self.assertEqual(state.continuation.positions, (3, 1))
        self.assertEqual(state.topics[0].article, "belts")
        updated = self.chat("Correcting the amount to below $129", plan("edit", "resume"))
        self.assertEqual(
            updated["filters"], {**pending["filters"], "max_price": 129, "max_inclusive": False}
        )
        self.assertEqual(updated["selected"], [3, 1])
        self.assertIsNone(updated["waiting"])
        back = self.chat("Reopen our search for belts", plan(treatment="recall"))
        self.assertEqual(back["filters"], old["filters"])
        self.assertEqual(back["last_priority"], "rating")

    def test_literal_copy_cue_cannot_execute_an_unproposed_transfer(self):
        original = self.chat("Find belts in stock under $101")
        for treatment in ("literal", "description", "backup"):
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("no copy plan")):
                reply = self.chat("Same budget for wallets", plan(treatment=treatment))
            self.assertEqual(reply["pending"], "topic")
            self.assertEqual(reply["filters"], original["filters"])
            self.assertEqual(reply["visible_ids"], original["visible_ids"])

    def test_old_criterion_survives_many_more_turns_than_the_prompt_buffer(self):
        self.chat("Wallets under $110", plan("new", "rating", "page"))
        self.chat("Compare #1 with #3", plan("current", "compare", "mentioned"))
        self.chat("Pick by price", plan("current", "price", "pair"))
        with patch.object(agent.settings, "memory_turn_limit", 2):
            for i in range(20):
                self.chat("Show me #" + str(i % 3 + 1), plan("current", "details", "mentioned"))
            state = dialogue.recall("test")
            self.assertEqual((state.turn, len(state.history)), (23, 4))
            self.assertEqual((state.opening, state.selection), ((1, 3), (1, 3)))
            self.assertEqual((state.first_priority, state.last_priority), ("rating", "price"))
            context = Context.observe(state)
            self.assertEqual(context, Context.observe(replace(state, history=())))
            self.assertEqual((context.original, context.criterion), ("rating", "price"))

    def test_only_the_model_can_choose_the_saved_slot_source(self):
        for key, source, expected in (("active", "", 138), ("own", "saved", 107)):
            self.chat("Black belts under $107 in stock", key=key)
            self.chat("Watches under $138", key=key)
            self.chat("Show item 2", plan("current", "details", "mentioned"), key)
            result = self.chat(
                "Show belts with that price ceiling",
                plan(treatment="carry_budget", source=source),
                key,
            )
            self.assertEqual(
                result["filters"],
                {"subcategories": ["belts"], "max_price": expected, "max_inclusive": False},
            )
            self.assertEqual(result["plan"].get("source", ""), source)
            self.assertFalse(dialogue.recall(key).focus)
        with self.assertRaises(ValueError):
            plan(treatment="recall", source="saved")
        with self.assertRaises(ValueError):
            plan(treatment="carry_budget", target="first", source="saved")

    def test_unclear_source_preserves_both_prices_until_the_shopper_specifies_one(self):
        self.chat("Black belts under $107 in stock")
        active = self.chat("Watches under $138")
        saved = dialogue.recall("test").topics
        with patch.object(agent, "retrieve_products", side_effect=AssertionError("ambiguous price")):
            result = self.chat(
                "Show belts with that price ceiling", plan(treatment="carry_budget", source="unknown")
            )
        self.assertEqual(result["pending"], "topic")
        self.assertEqual(result["plan"]["source"], "unknown")
        self.assertEqual(result["visible_ids"], active["visible_ids"])
        self.assertEqual(result["filters"], active["filters"])
        self.assertEqual(dialogue.recall("test").topics, saved)
        retry = self.chat(
            "Show belts with that price ceiling", plan(treatment="carry_budget", source="saved")
        )
        self.assertIsNone(retry["pending"])
        self.assertEqual(retry["filters"]["max_price"], 107)
        with self.assertRaises(ValueError):
            plan(treatment="carry_budget", target="last", source="unknown")
        with self.assertRaises(ValueError):
            plan(treatment="literal", source="unknown")

    def test_releasing_the_only_proposed_transfer_never_authorizes_a_reset(self):
        self.chat("Wallets in stock below $110")
        active = self.chat("Watches in stock below $184")
        with patch.object(agent, "retrieve_products", side_effect=AssertionError("empty transfer")):
            rejected = self.chat(
                "Use the current maximum to find wallets, ignore stock status.",
                plan(treatment="carry_stock"),
            )
        self.assertEqual(rejected["pending"], "topic")
        self.assertEqual(rejected["visible_ids"], active["visible_ids"])
        self.assertEqual(rejected["filters"], active["filters"])

    def test_stock_release_can_coexist_with_a_saved_price_without_inferring_consent(self):
        self.chat("Black belts in stock below $101")
        self.chat("Watches in stock below $150")
        previous = self.chat("别取消库存限制")
        self.assertTrue(previous["filters"]["in_stock"])
        selected = self.chat(
            "再看先前的皮带，沿用当初的预算，不用管有没有货",
            plan(treatment="carry_budget", source="saved"),
        )
        self.assertEqual(
            selected["filters"], {"subcategories": ["belts"], "max_price": 101, "max_inclusive": False}
        )

    def test_explicit_new_category_retains_topics_but_no_page_or_filter_leakage(self):
        for key, prompt in (
            ("en", "New search for wallets"),
            ("zh", "重新搜索钱包"),
            ("polite", "麻烦帮我重新找钱包"),
            ("short", "请重新搜索钱包"),
        ):
            original = self.chat("Black backpacks under $177", plan("new", "rating", "page"), key)
            self.chat("Compare the first and last", plan("current", "compare", "outer"), key)
            second = self.chat(prompt, key=key)
            self.assertEqual(second["filters"], {"subcategories": ["wallets"]})
            state = dialogue.recall(key)
            self.assertEqual((state.compared, state.winner, state.first_priority), ((), None, None))
            self.assertEqual([t.article for t in state.topics], ["backpacks"])
            restored = self.chat("Return to backpacks", plan(treatment="recall"), key)
            self.assertEqual(restored["filters"], original["filters"])
            self.assertEqual(dialogue.recall(key).last_priority, "rating")
            self.chat("Forget that. Show me watches", key=key)
            self.assertFalse(dialogue.recall(key).topics)

    def test_new_search_forgets_a_previous_session_and_gift_mode_is_isolated(self):
        for reset in ("new search", "shopping for a gift"):
            self.chat("Belts under $115")
            self.chat("Wallets under $87")
            self.assertTrue(dialogue.recall("test").topics)
            self.chat(reset)
            self.assertFalse(dialogue.recall("test").topics)

    def test_restore_requeries_an_older_topic_and_respects_explicit_revisions(self):
        source = self.chat("Black backpacks under $145", plan("new", "price", "first_two"))
        self.chat("Choose by rating", plan("current", "rating", "page"))
        self.chat("Watches", plan("new", "rating", "outer"))
        self.chat("Wallets under $90", plan("new", "price", "page"))
        with patch.object(agent, "retrieve_products", wraps=agent.retrieve_products) as fetch:
            restored = self.chat("Return to the backpacks, this time below $112", plan(treatment="recall"))
        fetch.assert_called_once()
        self.assertEqual(restored["filters"], {**source["filters"], "max_price": 112})
        state = dialogue.recall("test")
        self.assertEqual((state.first_priority, state.last_priority), ("price", "rating"))
        self.assertEqual((state.selection, state.compared, state.winner, state.focus), ((), (), None, None))
        self.assertEqual([t.article for t in state.topics], ["wallets", "watches"])
        self.assertEqual(
            self.chat("Go back to the previous search", plan(treatment="recall"))["filters"]["max_price"],
            90,
        )

    def test_saved_rank_resolves_after_edits_and_survives_reordering(self):
        self.chat("Watches up to $188 in stock", plan("new", "rating", "first_two"))
        revised = self.chat("At most $157 now", plan("edit"))
        self.assertEqual(revised["filters"]["max_price"], 157)
        self.chat("Socks under $66", plan("new", "price", "page"))
        self.chat("Wallets below $113")
        self.chat("Belts up to $92")
        self.chat("Scarves in stock")
        for rank, expected, cap in (
            ("fourth", "watches", 157),
            ("second", "belts", 92),
            ("oldest", "socks", 66),
            ("previous", "belts", 92),
        ):
            before = dialogue.recall("test")
            with self.subTest(rank=rank):
                request = plan(treatment="recall", saved_rank=rank)
                result = self.chat("Open the saved search.", request)
                self.assertEqual(result["plan"]["saved_rank"], rank)
                self.assertEqual(result["filters"]["subcategories"], [expected])
                self.assertEqual(result["filters"]["max_price"], cap)
                self.assertEqual([step["name"] for step in result["steps"]], ["search_products"])
                after = dialogue.recall("test")
                self.assertEqual(after.topics[0].article, next(iter(before.filters.subcategories)))
                self.assertNotIn(expected, [item.article for item in after.topics])
                if expected == "watches":
                    self.assertEqual(result["filters"], revised["filters"])
                    self.assertEqual(after.first_priority, "rating")
        self.assertEqual(len(after.topics), 4)

    def test_budget_question_about_another_search_does_not_invalidate_the_source(self):
        active = self.chat("Black wallets below $113 in stock")
        for phrase in ("Switch to shirts with the price conditions we discussed", "衬衫也参考前面的价位"):
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("unclear transfer")):
                response = self.chat(phrase)
            self.assertEqual(response["pending"], "budget")
            self.assertEqual(response["filters"], active["filters"])
            state = dialogue._unpack(dialogue._pack(dialogue.recall("test")))
            self.assertFalse(state.budget_pending)
            self.assertEqual(state.active_topic().filters.max_price, 113)
        self.chat("Watches up to $190")
        self.assertEqual(dialogue.recall("test").topics[0].filters.max_price, 113)
        result = self.chat("Reopen the previous category", plan(treatment="recall", saved_rank="previous"))
        self.assertEqual(result["filters"], active["filters"])

    def test_invalid_edit_stays_with_search_after_a_product_inspection(self):
        self.chat("Black wallets below $113 in stock")
        self.chat("Change the limit to €65", plan("edit"))
        details = self.chat("Show item 2", plan("current", "details", "mentioned"))
        self.assertEqual(details["selected"], [2])
        state = dialogue._unpack(dialogue._pack(dialogue.recall("test")))
        self.assertIsNone(state.pending)
        self.assertTrue(state.budget_pending)
        self.assertIsNone(state.active_topic().filters.max_price)
        self.chat("Watches up to $190")
        with patch.object(agent, "retrieve_products", side_effect=AssertionError("stale budget")):
            result = self.chat(
                "Reopen the previous category", plan(treatment="recall", saved_rank="previous")
            )
        self.assertEqual(result["pending"], "budget")
        self.assertNotIn("max_price", result["filters"])
        self.assertTrue(result["filters"]["in_stock"])
        fixed = self.chat("Below $105 please", plan("edit"))
        self.assertEqual(fixed["filters"]["max_price"], 105)
        self.assertFalse(dialogue.recall("test").budget_pending)

    def test_a_second_interruption_during_price_repair_preserves_the_other_fields(self):
        self.chat("Black wallets below $113 in stock", plan("new", "price", "page"))
        self.chat("Change the limit to €65", plan("edit"))
        self.chat("Watches up to $190")
        for index, change in enumerate(("Belts", "Shirts", "Socks")):
            with self.subTest(index=index):
                prior = dialogue.recall("test")
                with patch.object(agent, "retrieve_products", side_effect=AssertionError("stale price")):
                    back = self.chat("Bring back my wallet search", plan(treatment="recall"))
                self.assertEqual(back["pending"], "budget")
                self.assertFalse(back["visible_ids"])
                self.assertNotIn("max_price", back["filters"])
                self.chat(change)
                state = dialogue._unpack(dialogue._pack(dialogue.recall("test")))
                self.assertTrue(state.topics[0].budget_pending)
                self.assertEqual(state.topics[0].article, "wallets")
                self.assertEqual(state.topics[1].filters, prior.filters)
                self.assertNotIn("wallets", [s.article for s in state.topics[1:]])
        revised = self.chat("Resume wallets under $103", plan(treatment="recall"))
        self.assertIsNone(revised["pending"])
        self.assertTrue(revised["filters"]["in_stock"])
        self.assertEqual(revised["filters"]["max_price"], 103)
        self.assertEqual(revised["filters"]["colors"], ["black"])
        self.assertEqual(revised["last_priority"], "price")

    def test_legacy_unresolved_budget_is_not_assumed_safe_to_copy(self):
        self.chat("Black wallets below $113 in stock")
        self.chat("Change the limit to €65", plan("edit"))
        packed = dialogue._pack(dialogue.recall("test"))
        self.assertTrue(packed["search"].pop("budget_pending"))
        self.assertTrue(dialogue._unpack(packed).budget_pending)
        packed["search"]["budget_pending"] = "false"
        with self.assertRaises(SessionUnavailable):
            dialogue._unpack(packed)

    def test_unanswered_price_edit_survives_a_detour_without_reusing_a_stale_limit(self):
        for key, text, proposed in (
            ("named", "Back to wallets as before", plan(treatment="recall")),
            ("ordered", "Reopen the previous category", plan(treatment="recall", saved_rank="previous")),
            (
                "borrowed",
                "Apply the budget from wallets to socks",
                plan(treatment="carry_budget", target="last"),
            ),
        ):
            with self.subTest(source=key):
                self.chat("Black wallets below $113 in stock", plan("new", "price", "page"), key)
                question = self.chat("Change the limit to €65", plan("edit"), key)
                self.assertEqual(question["pending"], "budget")
                self.chat("Watches up to $190", key=key)
                state = dialogue._unpack(dialogue._pack(dialogue.recall(key)))
                (previous,) = state.topics
                self.assertEqual(previous.article, "wallets")
                self.assertTrue(previous.budget_pending)
                self.assertTrue(previous.filters.in_stock)
                self.assertIsNone(previous.filters.max_price)
                with patch.object(agent, "retrieve_products", side_effect=AssertionError("stale budget")):
                    reply = self.chat(text, proposed, key)
                self.assertEqual(reply["pending"], "budget")
                target = "socks" if key == "borrowed" else "wallets"
                self.assertEqual(reply["filters"]["subcategories"], [target])
                self.assertNotIn("max_price", reply["filters"])
                self.assertFalse(reply["visible_ids"])
                revised = self.chat("Below $105 please", plan("edit"), key)
                self.assertEqual(revised["filters"]["max_price"], 105)
                self.assertEqual(revised["filters"]["subcategories"], [target])
                self.assertIsNone(revised["pending"])
                if key != "borrowed":
                    self.assertEqual(revised["last_priority"], "price")
                    self.assertEqual(revised["filters"]["colors"], ["black"])
                self.chat("Belts up to $120", key=key)
                saved = dialogue.recall(key).topics[0]
                self.assertFalse(saved.budget_pending)
                self.assertEqual(saved.filters.max_price, 105)

    def test_unanswered_price_does_not_prevent_a_color_transfer_or_new_bound(self):
        self.chat("Black wallets below $113 in stock")
        self.chat("Change the limit to €68", plan("edit"))
        self.chat("Watches up to $190")
        color = self.chat(
            "Copy the color from wallets to belts", plan(treatment="carry_color", target="last")
        )
        self.assertEqual(color["filters"], {"subcategories": ["belts"], "colors": ["black"]})
        revised = self.chat("Restore wallets but make it under $103", plan(treatment="recall"))
        self.assertIsNone(revised["pending"])
        self.assertEqual(revised["filters"]["max_price"], 103)
        self.assertTrue(revised["filters"]["in_stock"])

    def test_missing_rank_does_not_use_another_saved_search_or_hide_a_name(self):
        for text, selector in (
            ("Resume some search.", "unknown"),
            ("Restore the fourth saved category.", "fourth"),
            ("Bring back the saved lookup for belts.", "previous"),
            ("Skip belts and use an older search.", "oldest"),
        ):
            key = "rank-" + selector
            self.chat("Watches up to $183", key=key)
            active = self.chat("Shirts in stock under $125", key=key)
            before = dialogue.recall(key)
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("missing search")):
                reply = self.chat(text, plan(treatment="recall", saved_rank=selector), key)
            self.assertEqual(reply["pending"], "topic")
            self.assertEqual(reply["filters"], active["filters"])
            self.assertEqual(reply["visible_ids"], active["visible_ids"])
            self.assertEqual(dialogue.recall(key).topics, before.topics)
        for fields in (
            {"treatment": "literal"},
            {"treatment": "recall", "target": "last"},
            {"treatment": "carry_budget", "source": "saved"},
            {"treatment": "recall", "article": "socks"},
        ):
            with self.assertRaises(ValidationError):
                plan(saved_rank="second", **fields)
        with self.assertRaises(ValidationError):
            plan(saved_rank="fifth", treatment="recall")

    def test_rank_is_distinct_from_a_product_position_on_the_new_page(self):
        self.chat("Backpacks under $165")
        self.chat("Scarves in stock")
        self.chat("Belts in stock")
        result = self.chat(
            "Restore my second most recent saved search and open the third result.",
            plan("new", "details", "mentioned", treatment="recall", saved_rank="second"),
        )
        self.assertEqual(result["filters"]["subcategories"], ["backpacks"])
        self.assertEqual(result["focus"], 3)
        self.assertEqual(result["selected"], [3])
        self.assertEqual(result["steps"][-1]["name"], "get_product_details")
        result = self.chat(
            "请恢复倒数第二份保存的搜索，比较第一件和第三件。",
            plan("new", "compare", "mentioned", treatment="recall", saved_rank="second"),
        )
        self.assertEqual(result["filters"]["subcategories"], ["scarves"])
        self.assertEqual(result["compared"], [1, 3])

    def test_model_can_address_a_search_and_two_independent_product_positions(self):
        for key, text, ordinal in (
            ("en", "I want the second one back, searches in reverse date order. Compare #2 and #1.", 1),
            ("zh", "先前查询按时间往回排。调出第二份，比较第2件和第1件。", 1),
            ("post", "Compare #2 and #1, using the second one among my saved queries.", 3),
        ):
            for name in ("Watches in stock", "Socks", "Scarves"):
                self.chat(name, key=key)
            result = self.chat(
                text,
                plan(
                    "new",
                    "compare",
                    "mentioned",
                    treatment="recall",
                    saved_rank="second",
                    history_ordinal=ordinal,
                ),
                key,
            )
            self.assertEqual(result["filters"]["subcategories"], ["watches"])
            self.assertTrue(result["filters"]["in_stock"])
            self.assertEqual(result["compared"], [2, 1])

    def test_invalid_history_coordinate_cannot_remove_a_product_reference(self):
        for fields in (
            {"saved_rank": "oldest"},
            {"saved_rank": "unknown"},
            {},
            {"saved_rank": "previous", "history_ordinal": 9},
        ):
            with self.assertRaises(ValidationError):
                plan(treatment="recall", **{"history_ordinal": 1, **fields})
        for i, (request, index) in enumerate(
            (
                ("Show the previous search, then compare #1 and #2.", 1),
                ("回到上个品类，看第1件和第2件。", 1),
                ("Go back to the second one and check result #3.", 1),
                ("Reopen the last category and inspect the first item.", 1),
                ("Reopen the previous category.", 2),
            )
        ):
            key = f"bad-address-{i}"
            self.chat("Socks", key=key)
            current = self.chat("Watches", key=key)
            result = self.chat(
                request,
                plan(
                    "new",
                    "details",
                    "mentioned",
                    treatment="recall",
                    saved_rank="previous",
                    history_ordinal=index,
                ),
                key,
            )
            self.assertEqual(result["pending"], "topic")
            self.assertEqual(result["visible_ids"], current["visible_ids"])

    def test_no_guess_on_ambiguous_missing_or_evicted_source(self):
        for msg in ("Watches below $164", "Jackets", "Belts", "Wallets", "Backpacks", "Scarves"):
            self.assertTrue(self.chat(msg)["visible_ids"])
        state = dialogue.recall("test")
        self.assertEqual(len(state.topics), dialogue.TOPIC_LIMIT)
        for text, proposal in (
            ("Return to watches", plan(treatment="recall")),
            ("Restore the previous budget for watches", plan(treatment="carry_budget", source="saved")),
            ("Use the budget from watches for belts", plan(treatment="carry_budget", target="last")),
            ("The list mentioned shirts, socks and wallets.", plan(treatment="redirect")),
            ("Apply our previous budget to belts", plan(treatment="carry_budget")),
            ("Try belts using the same color as the wallets", plan(treatment="carry_color")),
        ):
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("missing donor")):
                actual = self.chat(text, proposal)
            self.assertEqual(actual["pending"], "topic")
            self.assertEqual(
                actual["suggestions"], ["Reopen the backpacks search", "Reopen the wallets search"]
            )
            self.assertEqual(dialogue.recall("test").topics, state.topics)
            self.assertEqual(dialogue.recall("test").filters, state.filters)
        another = self.chat("Return to wallets", plan(treatment="recall"), "another")
        self.assertEqual(another["pending"], "topic")
        self.assertFalse(another["suggestions"])
        missing = self.chat("回到之前的手表搜索", plan(treatment="recall"))
        self.assertEqual(missing["suggestions"], ["回到之前的双肩背包搜索", "回到之前的钱包搜索"])
        selected = self.chat(missing["suggestions"][1], plan(treatment="recall"))
        self.assertEqual(selected["filters"], {"subcategories": ["wallets"]})
        self.chat("start over")
        self.assertFalse(dialogue.recall("test").topics)
        self.assertEqual(self.chat("Return to wallets", plan(treatment="recall"))["pending"], "topic")

    def test_separate_first_comparison_last_choice_and_latest_comparison(self):
        self.chat("Handbags")
        self.chat("Compare #2 to #3", plan("current", "compare", "mentioned"))
        chosen = self.chat("Pick #3 or #1 by price", plan("current", "price", "mentioned"))
        self.chat("Compare #1 to #2", plan("current", "compare", "mentioned"))
        self.chat("Look at #2", plan("current", "details", "mentioned"))
        passed = self.chat("Show the unchosen one", plan("current", "details", "passed"))
        self.assertEqual(passed["selected"], [4 - chosen["winner"]])
        state = dialogue.recall("test")
        self.assertEqual((state.opening, state.selection, state.compared), ((2, 3), (3, 1), (1, 2)))
        recent = recent_only(state)
        self.assertEqual((recent.opening, recent.selection, recent.compared), ((), (), (1, 2)))
        self.assertEqual(
            self.chat("Their first comparison", plan("current", "compare", "opening"))["selected"], [2, 3]
        )
        self.assertEqual(
            self.chat("The candidates you chose between", plan("current", "compare", "selection"))[
                "selected"
            ],
            [3, 1],
        )
        self.chat("Show more", plan("next"))
        page = dialogue.recall("test")
        self.assertEqual((page.opening, page.selection, page.compared), ((), (), ()))
        self.assertEqual((page.first_priority, page.last_priority), ("price", "price"))
        self.assertEqual(
            self.chat("The other one", plan("current", "details", "passed"))["pending"], "details"
        )

    def test_two_thousand_page_transitions_match_a_reference_history_after_serialization(self):
        """Check the state machine independently of prompts, the ranker and the model."""
        from random import Random

        rng = Random(109)
        products = get_lexical_index().by_id.values()
        names = (
            "belts",
            "wallets",
            "watches",
            "jeans",
            "shirts",
            "backpacks",
            "jackets",
            "handbags",
            "ties",
        )
        pages = {
            name: tuple(
                p
                for p in products
                if p["subcategory"] == name and p["inventory_status"] == "in_stock" and p["price"] < 250
            )[:3]
            for name in names
        }
        self.assertTrue(all(len(page) == 3 for page in pages.values()))
        state = Conversation()
        book = {}  # Oldest to newest, including the current search.
        for turn in range(1, 2001):
            name = rng.choice(names)
            prior = book.pop(name, None)
            active = state.filters.subcategories == {name}
            edit = active and rng.random() < 0.5
            restore = prior is not None and not active and rng.random() < 0.75
            keep = prior if restore or edit else None
            filters = (
                keep.filters
                if keep
                else Constraints(subcategories=frozenset({name}), in_stock=bool(rng.randrange(2)))
            )
            if not restore or rng.random() < 0.3:
                filters = replace(filters, max_price=250 + turn % 97, max_inclusive=turn % 2 == 0)
            pending = filters.max_price is None or rng.random() < 0.1
            search = Search(filters=filters, budget_pending=pending)
            state = state.new_page(search, fresh=not edit, restore=restore)
            first, last = (keep.first_priority, keep.last_priority) if keep else (None, None)
            self.assertEqual((state.first_priority, state.last_priority), (first, last))
            self.assertEqual(state.topics, tuple(reversed(list(book.values())))[:4])
            self.assertFalse(
                any(
                    (
                        state.visible,
                        state.opening,
                        state.selection,
                        state.compared,
                        state.pair,
                        state.focus,
                        state.winner,
                        state.seen,
                        state.pending,
                        state.has_more,
                    )
                )
            )
            if pending:
                # Even a second interruption must not restore an unconfirmed limit.
                state = replace(state, turn=turn, pending="budget")
                expected = replace(filters, max_price=None, max_inclusive=True)
            else:
                expected = filters
                page = pages[name]
                state = replace(
                    state, turn=turn, visible=page, has_more=True, seen=frozenset(p["id"] for p in page)
                )
                if rng.random() < 0.75:
                    last = rng.choice(("price", "rating"))
                    first = first or last
                    state = replace(
                        state,
                        opening=(2, 1),
                        selection=(3, 1),
                        compared=(3, 1),
                        pair=(2, 1),
                        focus=3,
                        winner=3,
                        first_priority=first,
                        last_priority=last,
                    )
            book[name] = Topic(expected, first, last, budget_pending=pending)
            if len(book) > 5:
                del book[next(iter(book))]
            state = dialogue._unpack(json.loads(json.dumps(dialogue._pack(state))))
            self.assertEqual(state.visible, () if pending else pages[name])
            self.assertEqual(state.turn, turn)
            self.assertEqual(state.filters, filters)
            self.assertEqual(state.active_topic(), book[name])
            self.assertEqual(state.topics, tuple(reversed(list(book.values())))[1:])

    def test_topic_codec_is_bounded_and_contains_no_page_ids_messages_or_vectors(self):
        self.chat("Black wallets under $95", plan("new", "price", "outer"))
        self.chat("Watches", plan("new", "rating", "page"))
        state = dialogue.recall("test")
        payload = dialogue._pack(state)
        self.assertEqual(
            set(payload["topics"][0]), {"filters", "first_priority", "last_priority", "budget_pending"}
        )
        previous = deepcopy(payload)
        previous["topics"][0].pop("budget_pending")
        self.assertEqual(dialogue._unpack(previous).topics, state.topics)
        for stale in (True, "false"):
            invalid = deepcopy(payload)
            invalid["topics"][0]["budget_pending"] = stale
            with self.assertRaises(SessionUnavailable):
                dialogue._unpack(invalid)
        summary = session_snapshot(state)
        self.assertEqual(
            set(summary),
            {
                "first_priority",
                "last_priority",
                "opening",
                "selection",
                "winner",
                "topics",
                "settings_sha256",
            },
        )
        self.assertEqual(summary["topics"], ["wallets"])
        self.assertEqual(summary, session_snapshot(dialogue._unpack(payload)))
        changed = replace(state.topics[0], filters=replace(state.topics[0].filters, max_price=72))
        other = replace(state, topics=(changed,))
        self.assertEqual(Context.observe(other), Context.observe(state))
        self.assertNotEqual(summary["settings_sha256"], session_snapshot(other)["settings_sha256"])
        self.assertEqual(summary["selection"], [1, 2, 3])
        self.assertEqual(summary["first_priority"], "rating")
        self.assertEqual(session_snapshot(recent_only(state))["topics"], [])
        self.assertEqual(dialogue._unpack(payload).topics, state.topics)
        for changes in (
            {"selection": [1, 1]},
            {"selection": [7]},
            {"opening": [0]},
            {"topics": payload["topics"] * 2},
            {"topics": payload["topics"] * 5},
        ):
            with self.assertRaises(SessionUnavailable):
                dialogue._unpack({**payload, **changes})
        for articles in ([], ["backpacks", "jackets"], ["watches"], ["unknown-type"]):
            invalid = deepcopy(payload)
            invalid["topics"][0]["filters"]["subcategories"] = articles
            with self.assertRaises(SessionUnavailable):
                dialogue._unpack(invalid)
        legacy = {
            k: v
            for k, v in payload.items()
            if k not in {"topics", "first_priority", "selection", "opening"}
        }
        self.assertEqual(Context.observe(dialogue._unpack(legacy)).original, "rating")

    def test_ineligible_searches_and_visual_references_are_never_saved(self):
        topic = Topic(Constraints(subcategories=frozenset({"backpacks"})))
        state = Conversation(search=Search(filters=topic.filters), visible=({"id": "1"},))
        self.assertEqual(state.active_topic(), topic)
        self.assertIsNone(replace(state, visible=()).active_topic())
        self.assertIsNone(
            replace(state, search=replace(state.search, rejected=frozenset({"2"}))).active_topic()
        )
        image = replace(state, topics=(topic,)).new_page(Search(mode="image"), fresh=True)
        self.assertFalse(image.topics)
        self.assertIsNone(image.active_topic())

    def test_temporal_cues_cannot_override_product_indices_or_price_bounds(self):
        vocab = get_lexical_index().vocabulary
        self.assertEqual(Request.parse("A new cap under $62", vocab, 3).changes.subcategories, {"caps"})
        self.assertEqual(Request.parse("Set the new cap under $62", vocab, 3).changes.subcategories, set())
        for text, refs in (
            ("Use your first decision rule for #2 and #3", [2, 3]),
            ("按第一次的标准选第三件和第一件", [3, 1]),
            ("Repeat our last priority on the first two", [1, 2]),
            ("Second and third side by side", [2, 3]),
            ("Put #2 and the last side by side", [2, 3]),
            ("Use our first side-by-side to decide", []),
            ("Compare #3 followed by two.", [3, 2]),
            ("Number one followed by two dollars.", [1]),
            ("From our last two-way comparison, choose by price.", []),
            ("From my first list, compare #2 and #3.", [2, 3]),
            ("Go back to the first hiking boots search and compare #2 and #3", [2, 3]),
            ("Show me the first in my search", [1]),
            ("Focus first on the last and second items.", [3, 2]),
            ("Which did I last browse? Compare the first two.", [1, 2]),
            ("第三回也用最早的标准挑一个", []),
            ("On second thoughts, reopen my last settings. Show the third item.", [3]),
            ("Put belts last. Bring back the first and last items.", [1, 3]),
            ("Sort searches from the latest and reopen the fourth one. Compare #3 with #2.", [3, 2]),
            ("取回最后的条件，然后对比第二款和第一款。", [2, 1]),
            ("从上回的搜索从最近的那份算第一份，打开第三份，比较第2个和第1个。", [2, 1]),
            ("第一项先搜帽子，看看第三款。", [3]),
            ("之前二选一时没入选的那款", []),
            ("第二轮还是比较前两件", [1, 2]),
        ):
            self.assertEqual(Request.parse(text, vocab, 3, interpret=False).refs, refs, text)
        for text, field, n in (
            ("Remove pairs going for less than $58 from consideration", "min_price", 58),
            ("Eliminate all pairs at $124 and higher", "max_price", 124),
        ):
            req = Request.parse(text, vocab, 3, interpret=False)
            self.assertEqual(getattr(req.changes, field), n)
            self.assertEqual(
                getattr(req.changes, field.replace("price", "inclusive")), field == "min_price"
            )
        scores = {"original": 8, "reuse": 4, "price": 0, "rating": 1, "unsure": 2}
        resolve_criterion(scores, "price", "rating")
        self.assertEqual(max(scores, key=scores.get), "rating")


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires local Qwen weights")
class LiveTopicsTests(unittest.TestCase):
    def test_real_policy_reopens_an_unresolved_limit_after_inspection_and_switch(self):
        ranker = "ltr-guarded" if os.getenv("RUN_LTR_INTEGRATION") else "lexical"
        session = uuid4().hex
        with (
            agent_client(
                ranker, personalize=False, planner=Policy("qwen", qwen_policy.decide_local)
            ) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rule decision")),
        ):

            def chat(message):
                response = client.post(
                    "/chat", headers={"X-Session-Id": session}, json={"message": message}
                )
                response.raise_for_status()
                result = response.json()["agent"]
                self.assertEqual((result["planner"], result["fallback"]), ("qwen", None))
                return result

            initial = chat("Black wallets below $113 in stock")
            self.assertEqual(chat("Change the limit to €65")["pending"], "budget")
            self.assertEqual(chat("Show item 2")["selected"], [2])
            other = chat("Watches up to $190")
            state = dialogue.recall(session)
            self.assertEqual(len(state.history), 2)
            self.assertFalse(state.budget_pending)
            self.assertTrue(state.topics[0].budget_pending)
            self.assertIsNone(state.topics[0].filters.max_price)
            with patch.object(agent, "retrieve_products", side_effect=AssertionError("stale budget")):
                back = chat("Reopen wallets")
            self.assertEqual(back["pending"], "budget")
            self.assertNotIn("max_price", back["filters"])
            self.assertEqual(back["visible_ids"], [])
            fixed = chat("Below $105 please")
            self.assertIsNone(fixed["pending"])
            self.assertEqual(fixed["filters"], {**initial["filters"], "max_price": 105})
            state = dialogue.recall(session)
            self.assertFalse(state.budget_pending)
            self.assertEqual(state.topics[0].article, "watches")
            self.assertEqual(state.topics[0].filters.max_price, other["filters"]["max_price"])

    def test_real_policy_separates_search_recency_and_item_position(self):
        ranker = "ltr-guarded" if os.getenv("RUN_LTR_INTEGRATION") else "lexical"
        with (
            agent_client(
                ranker, personalize=False, planner=Policy("qwen", qwen_policy.decide_local)
            ) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rule decision")),
        ):
            for lang in range(2):
                session = uuid4().hex

                def chat(en, zh, *, session=session, lang=lang):
                    reply = client.post(
                        "/chat", headers={"X-Session-Id": session}, json={"message": (en, zh)[lang]}
                    )
                    reply.raise_for_status()
                    result = reply.json()["agent"]
                    self.assertEqual((result["planner"], result["fallback"]), ("qwen", None))
                    return result

                words = (
                    "Restore my second most recent saved search and open the third result.",
                    "请恢复倒数第二份保存的搜索，比较第一件和第三件。",
                )
                # The active page has cards but there is no earlier category.
                # The same request must ask, without inspecting any of them.
                fresh = uuid4().hex
                only = chat("Find wallets below $91", "想看看低于91美元的钱包", session=fresh)
                with patch.object(agent, "retrieve_products", side_effect=AssertionError("missing search")):
                    missing = chat(*words, session=fresh)
                self.assertEqual(missing["pending"], "topic")
                self.assertEqual(missing["visible_ids"], only["visible_ids"])
                self.assertEqual(missing["filters"], only["filters"])
                self.assertEqual([s["name"] for s in missing["steps"]], ["ask_clarification"])

                chat("Show belts under $128 in stock", "先看看低于128美元的现货腰带")
                edited = chat("Now make it under $104", "价格上限改成低于104美元")
                self.assertEqual(edited["filters"]["max_price"], 104)
                chat("I need jackets under $170", "找170美元以下的夹克")
                chat("Find wallets below $91", "想看看低于91美元的钱包")
                chat("Compare #2 and #3", "对比第2和第3件")
                before = dialogue.recall(session)
                self.assertEqual(len(before.history), 2)
                self.assertEqual([t.article for t in before.topics], ["jackets", "belts"])
                result = chat(*words)
                self.assertEqual(result["plan"]["saved_rank"], "second")
                self.assertIsNone(result["pending"])
                self.assertEqual(result["filters"], edited["filters"])
                self.assertTrue(result["filters"]["in_stock"])
                expected = "compare_products" if lang else "get_product_details"
                self.assertEqual([s["name"] for s in result["steps"]], ["search_products", expected])
                self.assertEqual(result["selected"], [1, 3] if lang else [3])
                self.assertEqual(result["compared"], [1, 3] if lang else [])

    def test_real_policy_does_not_renumber_an_explicit_search_when_memory_is_short(self):
        ranker = "ltr-guarded" if os.getenv("RUN_LTR_INTEGRATION") else "lexical"
        pages = (
            "Show belts under $128 in stock",
            "Look for jeans below $146",
            "I need jackets under $170",
            "Find wallets below $91",
            "Show watches under $196",
        )
        with (
            agent_client(
                ranker, personalize=False, planner=Policy("qwen", qwen_policy.decide_local)
            ) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rule decision")),
        ):
            for count in range(1, 5):
                with self.subTest(saved=count):
                    session = uuid4().hex

                    def send(message, session=session):
                        reply = client.post(
                            "/chat", headers={"X-Session-Id": session}, json={"message": message}
                        )
                        reply.raise_for_status()
                        result = reply.json()["agent"]
                        self.assertEqual((result["planner"], result["fallback"]), ("qwen", None))
                        return result

                    earlier = [send(message) for message in pages[-count - 1 :]]
                    self.assertEqual(len(dialogue.recall(session).topics), count)
                    result = send("之前存的搜索从最近的算，打开第三个。")
                    self.assertEqual(result["plan"]["saved_rank"], "third")
                    if count < 3:
                        self.assertEqual(result["pending"], "topic")
                        self.assertEqual(result["visible_ids"], earlier[-1]["visible_ids"])
                        self.assertEqual(result["filters"], earlier[-1]["filters"])
                    else:
                        self.assertIsNone(result["pending"])
                        self.assertEqual(result["filters"], earlier[-4]["filters"])
                        self.assertEqual([s["name"] for s in result["steps"]], ["search_products"])

    def test_turn_25_distinguishes_oldest_saved_search_from_eviction(self):
        searches = (
            ("Show belts under $128 in stock", "先看看低于128美元的现货腰带"),
            ("Look for jeans below $146", "想找低于146美元的牛仔裤"),
            ("I need jackets under $170", "找170美元以下的夹克"),
            ("Find wallets below $91", "想看看低于91美元的钱包"),
            ("Show watches under $196", "低于196美元的手表搜一下"),
            ("Look up backpacks below $107", "低于107美元的双肩包找一下"),
        )
        followups = (
            ("Choose the cheaper one between #1 and #2", "在第一件和第二件之间挑便宜的"),
            ("Which has higher ratings, #1 or #3?", "在第一件和第三件里挑评分高的"),
            ("Compare #2 and #3", "对比第2和第3件"),
        )
        returns = (
            "Go back to the belts with the settings I used for them.",
            "回到之前的腰带搜索，恢复当时的条件。",
        )
        ranker = "ltr-guarded" if os.getenv("RUN_LTR_INTEGRATION") else "lexical"
        with (
            agent_client(
                ranker, personalize=False, planner=Policy("qwen", qwen_policy.decide_local)
            ) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rules")),
        ):

            def chat(key, text):
                reply = client.post("/chat", headers={"X-Session-Id": key}, json={"message": text})
                reply.raise_for_status()
                result = reply.json()["agent"]
                self.assertEqual((result["planner"], result["fallback"]), ("qwen", None))
                return result

            for lang, query in enumerate(returns):
                # Swap only the first two topics. The last 16 turns and the request are identical.
                for first, second in ((1, 0), (0, 1)):
                    with self.subTest(language=lang, evicted=first == 0):
                        key = uuid4().hex
                        for i in (first, second, 2, 3, 4, 5):
                            page = chat(key, searches[i][lang])
                            self.assertEqual(len(page["visible_ids"]), 3)
                            for pair in followups:
                                answer = chat(key, pair[lang])
                                self.assertIsNone(answer["pending"])
                            self.assertEqual(
                                (answer["first_priority"], answer["last_priority"]), ("price", "rating")
                            )
                            self.assertEqual(answer["compared"], [2, 3])
                        before = dialogue.recall(key)
                        self.assertEqual(len(before.history), 2)
                        self.assertEqual(len(before.topics), 4)
                        self.assertEqual(before.topics[-1].article, "belts" if second == 0 else "jeans")
                        result = chat(key, query)
                        self.assertEqual((result["turn"], result["plan"]["treatment"]), (25, "recall"))
                        if first == 0:
                            self.assertEqual(result["pending"], "topic")
                            after = dialogue.recall(key)
                            self.assertEqual((after.topics, after.filters), (before.topics, before.filters))
                        else:
                            self.assertIsNone(result["pending"])
                            self.assertEqual(
                                result["filters"],
                                {
                                    "subcategories": ["belts"],
                                    "max_price": 128,
                                    "max_inclusive": False,
                                    "in_stock": True,
                                },
                            )
                            self.assertEqual(
                                (result["first_priority"], result["last_priority"]), ("price", "rating")
                            )
                            self.assertEqual((result["compared"], result["winner"]), ([], None))

    def test_fourteen_turn_topic_return_after_original_messages_expire(self):
        with (
            agent_client(
                "lexical", personalize=False, planner=Policy("qwen", qwen_policy.decide_local)
            ) as client,
            patch.object(agent.settings, "memory_turn_limit", 10),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rules")),
        ):
            self.check_long_conversations((client,))

    @unittest.skipUnless(
        os.getenv("RUN_LTR_INTEGRATION") and os.getenv("TEST_REDIS_URL", "").startswith("unix://"),
        "requires the private Redis server and local ranking indexes",
    )
    def test_alternating_real_qwen_workers_share_a_limited_history(self):
        with (
            patch.dict(os.environ, LOCAL_PLANNER="qwen", PLANNER_ROUTING="model", MEMORY_TURN_LIMIT="1"),
            patch.object(agent.settings, "session_backend", "redis"),
            patch.object(agent.settings, "redis_url", SecretStr(os.environ["TEST_REDIS_URL"])),
            local_api(ranker="ltr-guarded", shared=True) as first,
            local_api(ranker="ltr-guarded", shared=True) as second,
        ):
            self.check_long_conversations((first, second))

    def check_long_conversations(self, clients):
        scenarios = (
            (
                [
                    "Find black backpacks in stock below $134",
                    "Choose by price from #1 and #2",
                    "Which has higher ratings, #1 or #3?",
                    "Compare #2 and #3",
                    "Find wallets in the same color as the backpacks",
                    "Compare #2 and #1",
                    "Choose by price from #1 and #3",
                    "Show watches with a $158 limit",
                    "Compare #2 and #3",
                    "Which has higher ratings, #1 or #3?",
                    "Compare #2 and #1",
                    "Return to backpacks with the filters I had",
                    "Compare #2 and #3",
                    "Pick from that pair using the first decision criterion",
                ],
                12,
                [2, 3],
            ),
            (
                [
                    "找不超过150美元的棕色手提包",
                    "帮我在第二款和第一款中挑售价低的",
                    "第三件和第一件谁评分更高就挑谁",
                    "用手提包的预算搜双肩包",
                    "比较第2和第1款",
                    "第一和第三款里挑最便宜的",
                    "我要黑色钱包",
                    "对比第二件和第三件",
                    "看看第二个的详情",
                    "我想找手表",
                    "比较第2和第1款",
                    "第一和第三款里挑最便宜的",
                    "回去看原来那组手提包",
                    "按最早的标准帮我在这三件中挑一个",
                ],
                13,
                [1, 2, 3],
            ),
        )
        for messages, back, candidates in scenarios:
            key = uuid4().hex
            for n, text in enumerate(messages, 1):
                reply = clients[(n - 1) % len(clients)].post(
                    "/chat",
                    headers={"X-Session-Id": key},
                    json={"message": text, "expected_turn": n - 1},
                )
                reply.raise_for_status()
                meta = reply.json()["agent"]
                self.assertEqual((meta["turn"], meta["planner"], meta["fallback"]), (n, "qwen", None))
                self.assertIsNone(meta["pending"], text)
                if n == 1:
                    initial = meta["filters"]
                if n == back:
                    self.assertEqual(meta["plan"]["treatment"], "recall")
                    self.assertEqual(meta["filters"], initial)
                    self.assertEqual((meta["first_priority"], meta["last_priority"]), ("price", "rating"))
                    self.assertEqual((meta["compared"], meta["selection"], meta["winner"]), ([], [], None))
                if n == 13:
                    snapshot = dialogue.recall(key)
                    self.assertEqual(snapshot.turn, n)
                    events = [event["content"] for event in snapshot.history]
                    self.assertEqual(len(events), 20 if len(clients) == 1 else 2)
                    self.assertNotIn(messages[0], events)
                    self.assertNotIn(messages[1], events)
            self.assertEqual(meta["steps"][-1]["priority"], "price")
            self.assertEqual(meta["selection"], candidates)
            products = [get_lexical_index().by_id[str(pid)] for pid in meta["visible_ids"]]
            self.assertEqual(meta["winner"], min(candidates, key=lambda n: products[n - 1]["price"]))

    def test_real_model_chooses_bundle_for_each_recorded_shopping_list(self):
        decide = Mock(wraps=qwen_policy.decide_local)
        with patch.object(agent, "get_planner", return_value=Policy("qwen", decide)):
            replay_bundles(Path(__file__).parents[1] / "eval/results", verify=True)
        self.assertEqual(decide.call_count, 48)

    def test_identical_question_tracks_either_criterion_with_the_other_held_fixed(self):
        cards = tuple(p for p in get_lexical_index().by_id.values() if p["subcategory"] == "watches")
        state = Conversation(
            search=Search(filters=Constraints(subcategories=frozenset({"watches"}))),
            visible=cards[:3],
            opening=(3, 1),
            selection=(1, 2),
            compared=(2, 3),
            winner=1,
            focus=1,
        )
        for first in ("price", "rating"):
            for last in ("price", "rating"):
                context = replace(state, first_priority=first, last_priority=last)
                for age, expected in (("first", first), ("most recent", last)):
                    with self.subTest(first=first, last=last, age=age):
                        text = f"Pick from that pair using the {age} decision criterion"
                        actual = qwen_policy.decide_local(context, text)
                        self.assertEqual(
                            (actual.route, actual.goal, actual.review), ("current", expected, "none")
                        )
                        self.assertIn(actual.scope, {"pair", "previous"})

    def test_recover_first_criterion_after_an_intervening_choice_and_comparison(self):
        with (
            agent_client(
                "lexical", personalize=False, planner=Policy("qwen", qwen_policy.decide_local)
            ) as client,
            patch.object(agent.settings, "memory_turn_limit", 1),
            patch.object(agent, "local_action", side_effect=AssertionError("unexpected rules")),
        ):
            for text in (
                "Show me watches",
                "Choose by price from #1 and #2",
                "Which has higher ratings, #1 or #3?",
                "Compare #2 and #3",
                "Pick from that pair using the first decision criterion",
            ):
                reply = client.post("/chat", headers={"X-Session-Id": "topic"}, json={"message": text})
                reply.raise_for_status()
                meta = reply.json()["agent"]
                self.assertEqual(meta["planner"], "qwen")
                self.assertIsNone(meta["fallback"])
                if meta["turn"] == 4:
                    self.assertEqual((meta["first_priority"], meta["last_priority"]), ("price", "rating"))
                    self.assertEqual((meta["selection"], meta["compared"]), ([1, 3], [2, 3]))
            self.assertEqual(meta["steps"][-1]["priority"], "price")
            self.assertEqual(meta["selection"], [2, 3])
