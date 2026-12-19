"""Shopping decisions exercised through the same HTTP endpoints as the UI."""

from __future__ import annotations

import io
import json
import os
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

from backend import agent, dialogue, embeddings, main, personalization, retrieval
from backend.clarification import Evidence
from backend.dialogue import recall


def tool(name, arguments, call_id="call_1"):
    if isinstance(arguments, dict):
        arguments = json.dumps(arguments)
    return SimpleNamespace(
        id=call_id, type="function", function=SimpleNamespace(name=name, arguments=arguments)
    )


def completion(*calls):
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(tool_calls=list(calls)))])


def lexical(**kwargs):
    return retrieval.retrieve_products(**{**kwargs, "strategy": "bm25-rules"})


def names(response):
    return [step["name"] for step in response["agent"]["steps"]]


def ids(response):
    return [str(p["id"]) for p in response["products"]]


class AgentCase(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for key, value in {
            "profile_db_path": self.folder / "profiles.db",
            "session_backend": "memory",
            "enable_personalization": True,
            "enable_background_warmup": False,
            "use_mock_openai": True,
            "use_local_text_embeddings": False,
            "text_top_k": 3,
            "image_top_k": 3,
        }.items():
            self.enterContext(patch.object(main.settings, key, value))
        self.enterContext(patch.dict(dialogue.CONVERSATION_MEMORY, clear=True))
        self.retrieve = self.enterContext(patch.object(agent, "retrieve_products", side_effect=lexical))
        self.client = self.enterContext(TestClient(main.app))

    def chat(self, message, user="buyer"):
        response = self.client.post("/chat", headers={"X-Session-Id": user}, json={"message": message})
        response.raise_for_status()
        data = response.json()
        self.assertLessEqual(len(data["agent"]["steps"]), 2)
        return data

    def reset(self, user="buyer"):
        self.client.post("/reset-memory", headers={"X-Session-Id": user}).raise_for_status()


class DialogueTests(AgentCase):
    def test_relaxation_requires_an_unambiguous_answer_in_the_original_language(self):
        prompt = "找蓝色双肩包，预算不超过80美元，只看有货的，不要阿迪达斯"
        for answer in (
            "不同意",
            "不可以",
            "我不同意取消预算",
            "请不要取消预算",
            "no, keep my budget",
            "yes, but keep the price cap",
            "don't remove the budget",
            "No thanks",
        ):
            with self.subTest(answer=answer):
                initial = self.chat(prompt, answer.encode().hex())
                self.assertEqual(initial["agent"]["pending"], "relax_budget")
                response = self.chat(answer, answer.encode().hex())
                self.assertEqual(names(response), ["decline"])
                self.assertEqual(response["agent"]["filters"], initial["agent"]["filters"])
                self.assertIsNone(response["agent"]["pending"])
                self.assertFalse(ids(response))
        for answer in (
            "可以吗？",
            "不确定",
            "maybe",
            "yes?",
            "could we remove the budget?",
            "I'll think it over",
            "I haven't decided",
        ):
            with self.subTest(answer=answer):
                initial = self.chat(prompt, answer.encode().hex())
                question = self.chat(answer, answer.encode().hex())
                self.assertEqual(names(question), ["ask_clarification"])
                self.assertEqual(question["agent"]["pending"], "relax_budget")
                self.assertEqual(question["agent"]["filters"], initial["agent"]["filters"])
                self.assertEqual(ids(self.chat("同意", answer.encode().hex())), ["7092"])

    def test_pending_price_limit_can_be_revised_or_replaced_by_a_new_topic(self):
        self.chat("blue backpacks under $60")
        changed = self.chat("No, make it $80")
        self.assertEqual(changed["agent"]["filters"]["max_price"], 80)
        self.assertEqual(changed["agent"]["pending"], "relax_budget")
        new = self.chat("Find sunglasses instead")
        self.assertEqual(new["agent"]["filters"], {"subcategories": ["sunglasses"]})
        self.assertTrue(ids(new))
        declined = self.chat("do not remove the budget")
        self.assertEqual(names(declined), ["decline"])

    def test_numbered_comparison_is_not_a_price_range(self):
        cards = self.chat("show me jeans")["products"]
        for question in ("compare 1 to 3", "Compare item 1 to 3", "对比1和3"):
            with self.subTest(question=question):
                result = self.chat(question)
                self.assertEqual(names(result), ["compare_products"])
                self.assertEqual(ids(result), [cards[0]["id"], cards[2]["id"]])
                self.assertNotIn("max_price", result["agent"]["filters"])

    def test_relative_positions_respect_the_current_page_and_comparison(self):
        cards = self.chat("jeans")["products"]
        for text in ("compare the top two", "compare the top 2"):
            self.assertEqual(ids(self.chat(text)), [p["id"] for p in cards[:2]])
        chosen = self.chat("选最便宜的")
        self.assertEqual(names(chosen), ["choose_product"])
        self.assertEqual(ids(chosen), [min(cards[:2], key=lambda p: p["price"])["id"]])
        self.assertEqual(ids(self.chat("比较第一件跟最后一件")), [cards[0]["id"], cards[2]["id"]])
        self.assertEqual(ids(self.chat("details for #2 first")), [cards[1]["id"]])
        self.assertEqual(ids(self.chat("How much is the middle one?")), [cards[1]["id"]])
        page = self.chat("Next page, please")
        self.assertEqual(names(page), ["show_more"])
        self.assertTrue(set(ids(page)).isdisjoint(p["id"] for p in cards))
        self.assertEqual(ids(self.chat("中间那件多少钱？")), ids(page)[1:2])
        self.assertEqual(self.chat("compare #1 and #1")["agent"]["pending"], "compare")
        self.assertEqual(self.chat("Black backpacks at most $74")["agent"]["steps"][0]["count"], 2)
        self.assertEqual(self.chat("details for the middle one")["agent"]["pending"], "details")

    def test_budget_ceiling_is_inclusive_across_article_types(self):
        for article in ("belts", "jeans", "caps"):
            for limit in (70, 75, 80):
                with self.subTest(article=article, limit=limit):
                    self.reset()
                    self.chat(f"Find {article} in stock under $90")
                    result = self.chat(f"Set a ceiling of ${limit}, please")
                    self.assertEqual(
                        result["agent"]["filters"],
                        {
                            "subcategories": [article],
                            "in_stock": True,
                            "max_price": limit,
                            "max_inclusive": True,
                        },
                    )
                    self.assertTrue(ids(result))
                    self.assertTrue(all(p["price"] <= limit for p in result["products"]))

    def test_decline_can_replace_one_attribute_without_lifting_the_rest(self):
        self.chat("blue backpacks under $80 in stock excluding Adidas")
        result = self.chat("No, try black instead")
        self.assertEqual(names(result), ["refine_search"])
        self.assertEqual(set(ids(result)), {"18162", "9490"})
        self.assertEqual(result["agent"]["filters"]["max_price"], 80)
        self.assertEqual(result["agent"]["filters"]["excluded_brands"], ["adidas"])

    def test_article_negation_and_range_edits(self):
        for request in (
            "I need a backpack for my laptop. Not a handbag.",
            "backpacks, excluding a handbag or a wallet",
            "双肩包，不要手提包",
        ):
            with self.subTest(request=request):
                self.reset()
                result = self.chat(request)
                self.assertTrue(ids(result))
                self.assertTrue(all(p["subcategory"] == "backpacks" for p in result["products"]))
                self.assertIn("handbags", result["agent"]["filters"]["excluded_subcategories"])
        result = self.chat("black")
        self.assertIn("handbags", result["agent"]["filters"]["excluded_subcategories"])
        self.assertEqual(self.chat("now handbags")["agent"]["filters"], {"subcategories": ["handbags"]})
        for request in (
            "make it $50 to $80",
            "from $50 to $80",
            "$50–80",
            "预算50到80美元",
            "between $50 and $80",
        ):
            with self.subTest(request=request):
                self.reset()
                self.chat("black backpacks under $100")
                result = self.chat(request)
                self.assertEqual(names(result), ["refine_search"])
                self.assertEqual(result["agent"]["filters"]["min_price"], 50)
                self.assertEqual(result["agent"]["filters"]["max_price"], 80)
                self.assertTrue(ids(result))
                self.assertTrue(all(50 <= p["price"] <= 80 for p in result["products"]))

    def test_attributes_of_a_rejected_article_do_not_filter_the_target(self):
        for request in (
            "A black backpack, not a black Nike handbag",
            "不要黑色手提包，我要黑色双肩包",
        ):
            self.reset()
            result = self.chat(request)
            self.assertEqual(
                result["agent"]["filters"],
                {
                    "subcategories": ["backpacks"],
                    "excluded_subcategories": ["handbags"],
                    "colors": ["black"],
                },
            )
            self.assertTrue(ids(result))
        self.reset()
        bags = self.chat("bags, not a handbag")["agent"]["filters"]
        self.assertNotIn("handbags", bags["subcategories"])
        self.assertEqual(bags["excluded_subcategories"], ["handbags"])
        self.reset()
        result = self.chat("top rated watches")
        self.assertEqual(result["agent"]["filters"]["subcategories"], ["watches"])
        self.reset()
        self.assertEqual(self.chat("jeans with a $75 price ceiling")["agent"]["filters"]["max_price"], 75)

    def test_priority_first_is_not_a_product_reference(self):
        items = self.chat("watches")["products"]
        self.chat("compare #3 and #2")
        for request, key, best in (("Price first", "price", min), ("Rating first", "rating", max)):
            self.chat("Help me choose")
            chosen = self.chat(request)
            self.assertEqual(names(chosen), ["choose_product"])
            self.assertEqual(chosen["agent"]["compared"], [3, 2])
            self.assertEqual(ids(chosen), [best([items[2], items[1]], key=lambda p: p[key])["id"]])
        self.assertEqual(ids(self.chat("price of the first one")), [items[0]["id"]])

    def test_photo_edits_and_product_references_have_different_sources(self):
        photo = io.BytesIO()
        Image.new("RGB", (9, 9)).save(photo, format="JPEG")
        vector = np.array([0.2, 0.4], dtype=np.float32)
        sample = [
            p
            for p in retrieval.get_lexical_index().by_id.values()
            if p["price"] <= 80 and p["color"] == "Blue"
        ][:3]
        self.retrieve.side_effect = lambda **params: sample
        with patch.object(agent, "get_image_embedding", return_value=vector) as encode:
            self.client.post(
                "/chat-multimodal",
                headers={"X-Session-Id": "buyer"},
                files={"file": ("photo.jpg", photo.getvalue())},
            ).raise_for_status()
            for text in (
                "Find a similar alternative for at most $80.",
                "Find something similar to the photo I just uploaded for at most $80.",
                "按刚才上传的原图找类似的，预算不超过80美元",
            ):
                result = self.chat(text)
                self.assertEqual(names(result), ["refine_search"])
                self.assertEqual(result["agent"]["filters"]["max_price"], 80)
                self.assertIs(self.retrieve.call_args.kwargs["image_embedding"], vector)
                self.assertIsNone(self.retrieve.call_args.kwargs["exclude_id"])
            self.assertEqual(self.chat("find something like it")["agent"]["pending"], "similar")
            self.assertEqual(names(self.chat("details for #2")), ["get_product_details"])
            self.assertEqual(names(self.chat("similar to my uploaded photo in blue")), ["refine_search"])
            encode.assert_called_once()
            with patch.object(agent, "_visual_reference", return_value=vector):
                result = self.chat("find something similar to #2")
            self.assertEqual(names(result), ["find_similar"])
            self.assertEqual(self.retrieve.call_args.kwargs["exclude_id"], sample[1]["id"])

    def test_stale_browser_turn_restores_the_list_without_reinterpreting_a_reference(self):
        first = self.chat("backpacks")
        completed_after_cancel = self.chat("watches")
        before = recall("buyer")
        payload = {"message": "second one", "expected_turn": first["agent"]["turn"]}
        stale = self.client.post("/chat", headers={"X-Session-Id": "buyer"}, json=payload).json()
        self.assertEqual(stale["type"], "context-sync")
        self.assertEqual(ids(stale), ids(completed_after_cancel))
        self.assertIs(recall("buyer"), before)
        payload["expected_turn"] = stale["agent"]["turn"]
        resolved = self.client.post("/chat", headers={"X-Session-Id": "buyer"}, json=payload).json()
        self.assertEqual(ids(resolved), ids(completed_after_cancel)[1:2])
        self.reset()
        expired = self.client.post("/chat", headers={"X-Session-Id": "buyer"}, json=payload).json()
        self.assertEqual(expired["agent"]["turn"], 0)
        self.assertFalse(expired["products"])
        self.assertNotIn("buyer", dialogue.CONVERSATION_MEMORY)

    def test_reset_waits_for_inflight_search_and_clears_both_stores(self):
        in_retrieval, release, reset_started = threading.Event(), threading.Event(), threading.Event()

        def blocking_search(**params):
            in_retrieval.set()
            self.assertTrue(release.wait(5))
            return lexical(**params)

        def reset():
            reset_started.set()
            dialogue.reset_memory("buyer")

        self.retrieve.side_effect = blocking_search
        with ThreadPoolExecutor(max_workers=2) as pool:
            search = pool.submit(agent.get_agent_response, "premium watches", "buyer")
            self.assertTrue(in_retrieval.wait(5))
            clear = pool.submit(reset)
            self.assertTrue(reset_started.wait(5))
            release.set()
            self.assertTrue(search.result(timeout=5)["products"])
            clear.result(timeout=5)
        self.assertNotIn("buyer", dialogue.CONVERSATION_MEMORY)
        self.assertEqual(personalization.load_profile("buyer"), personalization.default_profile())

    def test_cross_category_carry_exclusions_and_budget_repair(self):
        self.chat("black backpacks under $100 in stock")
        result = self.chat("换成夹克，预算不变")
        self.assertEqual(
            result["agent"]["filters"],
            {
                "subcategories": ["jackets"],
                "max_price": 100,
                "max_inclusive": False,
            },
        )
        result = self.chat("exclude Adidas or Nike")
        self.assertEqual(result["agent"]["filters"]["excluded_brands"], ["adidas", "nike"])
        result = self.chat("不要黑色和蓝色")
        self.assertEqual(result["agent"]["filters"]["excluded_colors"], ["black", "blue"])
        result = self.chat("cheaper than $80")
        self.assertEqual(result["agent"]["filters"]["max_price"], 80)
        self.assertEqual(self.chat("over $90")["agent"]["pending"], "budget")
        result = self.chat("$95")
        self.assertEqual(result["agent"]["filters"]["max_price"], 95)
        self.assertNotIn("min_price", result["agent"]["filters"])

    def test_choose_only_within_compared_subset_then_reuse_focus(self):
        items = self.chat("watches")["products"]
        self.chat("compare #3 and #2")
        question = self.chat("Which one should I buy?")
        self.assertEqual(question["agent"]["pending"], "priority")
        self.assertEqual(question["agent"]["compared"], [3, 2])
        for message, key, best in (("Lowest price", "price", min), ("Highest rating", "rating", max)):
            chosen = self.chat(message)
            self.assertEqual(names(chosen), ["choose_product"])
            winner = best([items[2], items[1]], key=lambda item: item[key])
            self.assertEqual(ids(chosen), [winner["id"]])
            self.assertEqual(ids(self.chat("how much is it?")), [winner["id"]])
        self.retrieve.assert_called_once()
        self.assertEqual(self.chat("backpacks")["agent"]["compared"], [])

    def test_revision_replaces_one_slot_and_clears_it_without_stale_terms(self):
        self.chat("black backpacks under $100")
        self.chat("in stock")
        black = self.chat("exclude Adidas")
        self.assertEqual(set(ids(black)), {"18162", "9490", "15274"})
        blue = self.chat("actually blue")
        self.assertEqual(ids(blue), ["7092"])
        self.assertNotIn("black", self.retrieve.call_args.kwargs["query"])
        self.assertEqual(
            blue["agent"]["filters"],
            {
                "colors": ["blue"],
                "subcategories": ["backpacks"],
                "in_stock": True,
                "excluded_brands": ["adidas"],
                "max_price": 100,
                "max_inclusive": False,
            },
        )
        self.chat("any color")
        self.chat("any brand")
        result = self.chat("remove budget")
        self.assertEqual(result["agent"]["filters"], {"subcategories": ["backpacks"], "in_stock": True})
        self.assertEqual(self.retrieve.call_args.kwargs["query"], "backpacks")
        other = self.chat("now watches")
        self.assertEqual(other["agent"]["filters"], {"subcategories": ["watches"]})
        self.assertTrue(all(p["subcategory"] == "watches" for p in other["products"]))

    def test_budget_before_target_conflict_and_unambiguous_reset(self):
        prompt = self.chat("under $80")
        self.assertEqual(prompt["agent"]["pending"], "product")
        self.retrieve.assert_not_called()
        matches = self.chat("backpacks")
        self.assertTrue(matches["products"])
        self.assertTrue(all(p["price"] < 80 for p in matches["products"]))
        before = recall("buyer")
        conflict = self.chat("at least $80")
        self.assertEqual(conflict["agent"]["pending"], "budget")
        self.assertEqual(recall("buyer").visible, before.visible)
        self.assertEqual(recall("buyer").filters, before.filters)
        self.assertEqual(self.retrieve.call_count, 1)
        equal = self.chat("between $74 and $74")
        self.assertEqual(set(ids(equal)), {"18162", "2246"})
        self.assertEqual(names(self.chat("start over")), ["start_over"])
        self.assertFalse(recall("buyer").visible)
        self.assertIsNone(recall("buyer").search)
        self.assertEqual(len(recall("buyer").history), 2)
        self.assertEqual(self.chat("backpacks over $90 under $50")["agent"]["pending"], "budget")
        self.assertEqual(self.chat("at most $74")["agent"]["filters"]["subcategories"], ["backpacks"])

    def test_empty_search_requires_explicit_permission_for_one_change(self):
        self.chat("backpacks")
        result = self.chat("black in stock under $1")
        self.assertFalse(ids(result))
        self.assertEqual(result["agent"]["pending"], "relax_budget")
        self.assertEqual(result["agent"]["visible_ids"], [])
        self.assertEqual(self.retrieve.call_count, 2)
        self.assertEqual(names(self.chat("no")), ["decline"])
        self.assertEqual(names(self.chat("yes")), ["help"])
        self.assertEqual(self.retrieve.call_count, 2)
        self.assertEqual(recall("buyer").filters.max_price, 1)
        self.chat("under $2")
        accepted = self.chat("yes")
        self.assertTrue(ids(accepted))
        self.assertEqual(
            accepted["agent"]["filters"],
            {
                "subcategories": ["backpacks"],
                "colors": ["black"],
                "in_stock": True,
            },
        )
        self.assertEqual(self.retrieve.call_count, 4)

    def test_compound_turn_and_product_focus_use_the_original_order(self):
        result = self.chat("find backpacks and compare the first two")
        self.assertEqual(names(result), ["search_products", "compare_products"])
        self.assertEqual(result["agent"]["selected"], [1, 2])
        first_list = ids(result)
        self.assertEqual(len(first_list), 3)
        self.assertEqual(ids(self.chat("compare #3 and #1")), [first_list[2], first_list[0]])
        second = self.chat("tell me about the second one")
        self.assertEqual(ids(second), [first_list[1]])
        self.assertIn(second["products"][0]["name"], second["response"])
        self.assertEqual(ids(self.chat("is it in stock?")), [first_list[1]])
        self.assertEqual(self.retrieve.call_count, 1)
        cheaper = self.chat("something cheaper")
        self.assertEqual(names(cheaper), ["find_cheaper"])
        price = second["products"][0]["price"]
        self.assertEqual(cheaper["agent"]["filters"]["max_price"], price)
        self.assertFalse(cheaper["agent"]["filters"]["max_inclusive"])
        self.assertTrue(all(product["price"] < price for product in cheaper["products"]))
        self.assertNotIn(first_list[1], ids(cheaper))

    def test_invalid_and_ambiguous_positions_need_a_repair(self):
        self.assertEqual(names(self.chat("the second one")), ["ask_clarification"])
        products = ids(self.chat("watches"))
        for invalid in ("compare #1 and #1", "compare #0 and #1", "compare #2 and #55"):
            result = self.chat(invalid)
            self.assertEqual(result["agent"]["pending"], "compare")
            self.assertFalse(ids(result))
        self.assertEqual(ids(self.chat("#2 and #1")), products[1::-1])
        self.assertEqual(self.chat("find one like it")["agent"]["pending"], "similar")
        self.assertEqual(ids(self.chat("details for #3")), products[2:])
        self.assertEqual(names(self.chat("buy it")), ["read_only"])
        self.assertEqual(self.retrieve.call_count, 1)
        only = self.chat("find blue backpacks and compare the first two")
        self.assertEqual(names(only), ["search_products", "ask_clarification"])
        self.assertEqual(ids(only), ["7092"])

    def test_pagination_and_interleaved_sessions(self):
        first = self.chat("backpacks")
        other = self.chat("watches", "visitor")
        page = self.chat("show me more")
        self.assertTrue(ids(page))
        self.assertFalse(set(ids(page)) & set(ids(first)))
        self.assertEqual(ids(self.chat("the second one")), ids(page)[1:2])
        self.assertEqual(ids(self.chat("the first one", "visitor")), ids(other)[:1])
        self.reset()
        self.assertEqual(self.chat("the second one")["agent"]["turn"], 1)
        self.assertFalse(recall("buyer").visible)
        self.assertTrue(recall("visitor").visible)

    def test_bounded_history_expiry_and_capacity(self):
        with (
            patch.object(main.settings, "memory_turn_limit", 2),
            patch.object(main.settings, "agent_max_sessions", 2),
        ):
            for _ in range(4):
                self.chat("hello", "a")
            self.assertEqual(len(recall("a").history), 4)
            self.chat("help", "b")
            self.chat("help", "c")
            self.assertNotIn("a", dialogue.CONVERSATION_MEMORY)
            dialogue.CONVERSATION_MEMORY["b"] = replace(recall("b"), updated=-3600)
            self.assertEqual(recall("b").turn, 0)
            self.assertIn("c", dialogue.CONVERSATION_MEMORY)

    def test_failed_retrieval_commits_neither_state_nor_preferences(self):
        self.chat("cheap backpacks")
        state = recall("buyer")
        profile = personalization.load_profile("buyer")
        self.retrieve.side_effect = RuntimeError("index unavailable")
        with self.assertRaisesRegex(RuntimeError, "index unavailable"):
            self.chat("premium watches")
        self.assertIs(recall("buyer"), state)
        self.assertEqual(personalization.load_profile("buyer"), profile)

    def test_response_assembly_failure_cannot_update_local_profile_or_visible_results(self):
        self.chat("cheap backpacks")
        state = recall("buyer")
        profile = personalization.load_profile("buyer")
        with (
            patch.object(agent.replies, "suggestions", side_effect=RuntimeError("late failure")),
            self.assertRaisesRegex(RuntimeError, "late failure"),
        ):
            self.chat("premium watches")
        self.assertIs(recall("buyer"), state)
        self.assertEqual(personalization.load_profile("buyer"), profile)

    def test_chinese_shopping_edits_and_negation(self):
        self.chat("我想要黑色双肩包，预算不超过 80 美元")
        self.chat("只看有货的")
        first = self.chat("不要阿迪达斯")
        self.assertEqual(set(ids(first)), {"18162", "9490"})
        self.assertEqual(names(self.chat("比较前两款")), ["compare_products"])
        self.assertEqual(ids(self.chat("第二个多少钱")), ids(first)[1:])
        self.assertEqual(names(self.chat("比第二个便宜")), ["find_cheaper"])
        self.assertFalse(ids(self.chat("换成蓝色")))
        self.assertEqual(ids(self.chat("取消预算")), ["7092"])
        self.assertFalse(ids(self.chat("鞋子低于80美元")))

    def test_original_photo_vector_is_reused_then_cleared(self):
        photo = io.BytesIO()
        Image.new("RGB", (12, 12)).save(photo, format="JPEG")
        vector = np.array([1.0, 2.0], dtype=np.float32)
        with patch.object(agent, "get_image_embedding", return_value=vector) as encode:
            result = self.client.post(
                "/chat-multimodal",
                headers={"X-Session-Id": "buyer"},
                files={"file": ("upload.jpg", photo.getvalue())},
                data={"message": "black shorts"},
            ).json()
            self.assertTrue(result["agent"]["visual"])
            self.assertTrue(ids(result))
            self.assertIn("shorts", self.chat("under $80")["agent"]["filters"]["subcategories"])
            self.assertIs(self.retrieve.call_args.kwargs["image_embedding"], vector)
            self.assertEqual(self.retrieve.call_args.kwargs["mode"], "multimodal")
            self.assertFalse(self.chat("watches")["agent"]["visual"])
            self.assertIsNone(self.retrieve.call_args.kwargs["image_embedding"])
            encode.assert_called_once()
        self.reset()
        self.assertIsNone(recall("buyer").search)


class FeedbackTests(AgentCase):
    def uncertain(self):
        self.enterContext(patch.object(main.settings, "clarification_policy", "always"))
        observation = Evidence(("backpacks", "messenger_bag", "jeans"), 0.4, 0.15, 2.2, 0.42, 0.4, 1)

        def search(**params):
            if hook := params.get("on_category"):
                hook(observation)
            return lexical(**params)

        self.retrieve.side_effect = search

    def upload(self, text="Can you find this style in blue?"):
        buf = io.BytesIO()
        Image.new("RGB", (9, 9)).save(buf, format="JPEG")
        vector = np.array([0.2, 0.4], dtype=np.float32)
        with patch.object(agent, "get_image_embedding", return_value=vector):
            response = self.client.post(
                "/chat-multimodal",
                headers={"X-Session-Id": "buyer"},
                files={"file": ("photo.jpg", buf.getvalue())},
                data={"message": text},
            )
        response.raise_for_status()
        return response.json()

    def test_correction_keeps_reference_and_independent_slots(self):
        for message in (
            "I meant a messenger bag, not a backpack.",
            "Not backpacks, messenger bag instead.",
            "品类不对，是斜挎包，不是双肩包。",
            "不是双肩包，是斜挎包",
        ):
            with self.subTest(message=message):
                self.upload("Can you find this style in blue under $200?")
                vector = recall("buyer").search.image_embedding
                result = self.chat(message)
                self.assertEqual(names(result), ["correct_attribute"])
                self.assertIs(self.retrieve.call_args.kwargs["image_embedding"], vector)
                self.assertEqual(
                    result["agent"]["filters"],
                    {
                        "colors": ["blue"],
                        "max_price": 200,
                        "max_inclusive": False,
                        "subcategories": ["messenger_bag"],
                        "excluded_subcategories": ["backpacks"],
                    },
                )
                self.assertTrue(ids(result))
                self.assertTrue(all(p["color"] == "Blue" for p in result["products"]))
                switch = self.chat("New search for watches.")
                self.assertFalse(switch["agent"]["visual"])
                self.assertEqual(switch["agent"]["filters"], {"subcategories": ["watches"]})

    def test_reject_category_waits_for_user_and_never_reuses_stale_ordinals(self):
        self.upload()
        for message in ("That's the wrong category.", "maybe", "#49"):
            clarification = self.chat(message)
            self.assertEqual(clarification["agent"]["pending"], "category")
            self.assertEqual(clarification["agent"]["visible_ids"], [])
            self.assertEqual(clarification["agent"]["filters"], {"colors": ["blue"]})
        self.retrieve.assert_called_once()
        corrected = self.chat("斜挎包")
        self.assertEqual(names(corrected), ["confirm_category"])
        self.assertTrue(corrected["agent"]["visual"])
        self.assertEqual(corrected["agent"]["filters"]["colors"], ["blue"])
        self.assertEqual(corrected["agent"]["filters"]["subcategories"], ["messenger_bag"])
        self.assertIsNone(corrected["agent"]["pending"])

    def test_rejected_cards_are_scoped_to_one_search(self):
        original = ids(self.chat("backpacks"))
        after = self.chat("Hide #2")
        self.assertEqual(names(after), ["reject_results"])
        self.assertNotIn(original[1], ids(after))
        self.assertIn(original[0], ids(after))
        next_list = self.chat("这些都不喜欢")
        self.assertFalse(set(ids(next_list)) & set(ids(after) + [original[1]]))
        self.assertFalse(personalization.load_profile("buyer")["preferred_categories"])
        self.assertEqual(ids(self.chat("New search for backpacks")), original)

    def test_positive_feedback_changes_reference_only_for_valid_card(self):
        first = self.chat("backpacks under $100")
        self.assertEqual(self.chat("I like #9")["agent"]["pending"], "similar")
        with (
            patch.object(agent, "resolve_catalog_image_path", return_value="selected.jpg"),
            patch.object(agent, "_visual_reference", return_value=np.array([0.1, 0.3])),
        ):
            next_list = self.chat("第二个比较接近")
        self.assertEqual(names(next_list), ["refine_visual_reference"])
        self.assertEqual(recall("buyer").search.exclude_id, ids(first)[1])
        self.assertEqual(next_list["agent"]["filters"]["max_price"], 100)
        self.assertTrue(personalization.load_profile("buyer")["preferred_categories"])

    def test_pending_ordinal_is_a_category_not_an_old_card(self):
        self.uncertain()
        self.chat("watches")
        prompt = self.upload()
        self.assertEqual(names(prompt), ["search_multimodal", "ask_clarification"])
        self.assertFalse(prompt["products"])
        self.assertEqual(prompt["agent"]["category_options"][1], "messenger_bag")
        self.assertNotIn("subcategories", prompt["agent"]["filters"])
        stale = self.client.post(
            "/chat", headers={"X-Session-Id": "buyer"}, json={"expected_turn": 1, "message": "#1"}
        ).json()
        self.assertEqual(stale["type"], "context-sync")
        self.assertEqual(stale["agent"]["category_options"], prompt["agent"]["category_options"])
        for message in (
            "not #1",
            "不要第二个",
            "#2 backpacks",
            "compare #1 and #2",
            "#10",
            "不是斜挎包",
            "not a messenger bag",
            "第二个多少钱",
            "price of #1",
        ):
            self.assertEqual(self.chat(message)["agent"]["pending"], "category", message)
        self.assertEqual(self.retrieve.call_count, 2)
        second = self.chat("第二个")
        self.assertEqual(names(second), ["confirm_category"])
        self.assertEqual(
            second["agent"]["filters"], {"colors": ["blue"], "subcategories": ["messenger_bag"]}
        )
        self.assertTrue(second["agent"]["visual"])
        self.assertTrue(ids(second))

    def test_relative_category_positions_and_clear_filter(self):
        self.uncertain()
        for reply, label in (("最后一个", "jeans"), ("middle one", "messenger_bag")):
            self.upload()
            selected = self.chat(reply)
            self.assertEqual(names(selected), ["confirm_category"])
            self.assertEqual(selected["agent"]["filters"]["subcategories"], [label])
        self.upload()
        result = self.chat("颜色不限")
        self.assertEqual(names(result), ["correct_attribute"])
        self.assertEqual(result["agent"]["filters"], {})
        self.assertTrue(result["agent"]["visual"])

    def test_inspection_cannot_confirm_an_invalid_rejection(self):
        first = ids(self.chat("backpacks"))
        self.assertEqual(self.chat("Hide #9")["agent"]["pending"], "reject")
        inspected = self.chat("price of #2")
        self.assertEqual(names(inspected), ["get_product_details"])
        self.assertEqual(ids(inspected), first[1:2])
        self.assertFalse(recall("buyer").search.rejected)

    def test_hiding_then_liking_retains_rejections_within_the_search(self):
        first = ids(self.chat("backpacks"))
        self.chat("Hide #1")
        with (
            patch.object(agent, "resolve_catalog_image_path", return_value="selected.jpg"),
            patch.object(agent, "_visual_reference", return_value=np.array([0.1, 0.3])),
        ):
            updated = self.chat("I like #1")
        self.assertEqual(names(updated), ["refine_visual_reference"])
        self.assertEqual(recall("buyer").search.rejected, {first[0]})
        self.assertNotIn(first[0], ids(updated))
        self.assertEqual(ids(self.chat("New search for backpacks")), first)

    def test_skip_keeps_query_and_cannot_loop_or_leak_choices(self):
        self.uncertain()
        self.upload()
        previous = self.retrieve.call_args.kwargs
        skipped = self.chat("Show results anyway")
        self.assertEqual(names(skipped), ["skip_clarification"])
        self.assertEqual(skipped["agent"]["category_options"], [])
        current = self.retrieve.call_args.kwargs
        self.assertIs(current["image_embedding"], previous["image_embedding"])
        self.assertEqual(current["query"], previous["query"])
        self.assertEqual(current["constraints"], previous["constraints"])
        self.assertNotIn("on_category", current)
        self.assertTrue(ids(skipped))
        self.assertFalse(self.chat("watches")["agent"]["visual"])
        self.upload()
        self.chat("跳过")
        self.assertIsNone(self.chat("Try black instead")["agent"]["pending"])
        self.upload()
        independent = self.chat("New search for jeans")
        self.assertFalse(independent["agent"]["visual"])
        self.assertEqual(independent["agent"]["filters"], {"subcategories": ["jeans"]})

    def test_correction_is_authoritative_for_model_planner_and_preserves_refusals(self):
        self.uncertain()
        self.upload()
        model = agent.Planner("remote", lambda *_: self.fail("Unexpected remote correction"))
        with patch.object(agent, "get_planner", return_value=model):
            selected = self.chat("#2 Messenger bag")
            self.assertEqual(names(selected), ["confirm_category"])
            self.assertEqual(selected["agent"]["planner"], "local")
            hidden = self.chat("Hide #1")
            self.assertNotIn(ids(selected)[0], ids(hidden))
        self.assertNotIn(ids(selected)[0], ids(self.chat("Try blue instead")))

    def test_color_edits_and_task_switches_while_a_question_is_open(self):
        self.uncertain()
        self.upload()
        self.assertEqual(self.chat("Maybe jeans?")["agent"]["pending"], "category")
        edited = self.chat("改成黑色，预算不超过80美元")
        self.assertTrue(edited["agent"]["visual"])
        self.assertEqual(
            edited["agent"]["filters"], {"colors": ["black"], "max_price": 80, "max_inclusive": True}
        )
        self.assertIsNone(edited["agent"]["pending"])
        self.upload()
        task = self.chat("算了，帮我找一双跑鞋")
        self.assertFalse(task["agent"]["visual"])
        self.assertEqual(task["agent"]["filters"], {"subcategories": ["sports_shoes"]})

    def test_hiding_from_a_later_page_never_shows_already_paged_cards(self):
        first = ids(self.chat("backpacks"))
        second = ids(self.chat("show more"))
        hidden = self.chat("Hide 1")
        self.assertEqual(hidden["agent"]["steps"][0]["positions"], [1])
        self.assertTrue(set(first + second[:1]).isdisjoint(ids(hidden)))
        self.assertIn(second[1], ids(hidden))


class PlannerTests(AgentCase):
    def test_conversation_reply_cannot_replace_an_explicit_catalog_request(self):
        self.remote(
            completion(tool("general_chat", {"text": "Good evening."})),
            completion(tool("general_chat", {"text": "invented answer"})),
        )
        self.assertEqual(self.chat("hello")["response"], "Good evening.")
        self.retrieve.assert_not_called()
        with self.assertLogs(agent.logger, "WARNING"):
            result = self.chat("black backpacks")
        self.assertEqual(names(result), ["search_products"])
        self.assertNotIn("invented answer", result["response"])
        self.assertEqual(result["agent"]["planner"], "fallback")

    @unittest.skipUnless(os.getenv("RUN_AGENT_INTEGRATION") == "1", "Requires CLIP and trained LambdaMART")
    def test_tool_calling_with_real_local_clip_and_ltr(self):
        self.retrieve.side_effect = retrieval.retrieve_products
        self.remote(
            completion(tool("search_products", {"query": "watches"})),
            completion(tool("compare_products", {"positions": [1, 2]})),
            completion(tool("ask_clarification", {"field": "priority"})),
            completion(tool("choose_product", {"priority": "rating"})),
            completion(tool("find_cheaper", {"position": 2})),
            completion(tool("finish", {})),
        )
        with (
            patch.object(main.settings, "use_local_text_embeddings", True),
            patch.object(main.settings, "local_ranker", "ltr-guarded"),
            patch.object(main.settings, "auto_build_indexes", False),
            patch.object(embeddings, "get_openai_client", side_effect=AssertionError("remote embeddings")),
        ):
            result = self.chat("Find watches and compare the first two")
            self.assertEqual(result["agent"]["planner"], "openai")
            self.assertEqual(names(result), ["search_products", "compare_products"])
            products = result["products"]
            self.assertEqual(len(products), 3)
            self.assertTrue(all(p["match_debug"]["ranker"] == "ltr-guarded" for p in products))
            self.assertEqual(self.chat("help me choose")["agent"]["pending"], "priority")
            chosen = self.chat("highest rating")
            self.assertEqual(chosen["agent"]["planner"], "openai")
            self.assertEqual(ids(chosen), [max(products[:2], key=lambda p: p["rating"])["id"]])
            cheaper = self.chat("cheaper than the second one")
            self.assertEqual(cheaper["agent"]["planner"], "openai")
            self.assertEqual(cheaper["agent"]["filters"]["max_price"], products[1]["price"])
            self.assertTrue(all(p["price"] < products[1]["price"] for p in cheaper["products"]))

    def remote(self, *responses):
        self.enterContext(patch.object(main.settings, "use_mock_openai", False))
        self.enterContext(patch.object(main.settings, "planner_routing", "always"))
        client = self.enterContext(patch.object(agent, "get_openai_client")).return_value
        create = client.with_options.return_value.chat.completions.create
        create.side_effect = responses
        return create

    def test_native_tool_observation_then_comparison(self):
        create = self.remote(
            completion(tool("search_products", {"query": "sporty backpacks"}, "lookup")),
            completion(tool("compare_products", {"positions": [1, 2]}, "comparison")),
        )
        data = self.chat("black backpacks under $80 and compare the first two")
        self.assertEqual(names(data), ["search_products", "compare_products"])
        self.assertEqual(data["agent"]["planner"], "openai")
        self.assertTrue(all(p["color"] == "Black" and p["price"] < 80 for p in data["products"]))
        self.assertEqual(self.retrieve.call_args.kwargs["query"], "sporty backpacks")
        self.retrieve.assert_called_once()
        first, last = create.call_args_list
        self.assertEqual(first.kwargs["tool_choice"], "required")
        self.assertFalse(first.kwargs["parallel_tool_calls"])
        self.assertFalse(first.kwargs["store"])
        self.assertGreater(first.kwargs["timeout"], 0)
        for entry in first.kwargs["tools"]:
            parameters = entry["function"]["parameters"]
            self.assertFalse(parameters["additionalProperties"])
            self.assertEqual(set(parameters["properties"]), set(parameters["required"]))
            self.assertNotIn("user_id", parameters["properties"])
        messages = last.kwargs["messages"]
        self.assertEqual(messages[-2]["tool_calls"][0]["id"], "lookup")
        self.assertEqual(messages[-1]["role"], "tool")
        self.assertEqual(messages[-1]["tool_call_id"], "lookup")
        seen = json.loads(messages[-1]["content"])
        self.assertEqual([row["name"] for row in seen["items"]], [p["name"] for p in data["products"]])
        self.assertNotIn("match_debug", messages[-1]["content"])
        self.assertNotIn("image_path", messages[-1]["content"])
        self.assertNotIn("search_products", [v["function"]["name"] for v in last.kwargs["tools"]])
        self.assertNotIn("tool_call_id", json.dumps(data))

    def test_invalid_or_parallel_calls_never_execute_untrusted_arguments(self):
        bad = [
            completion(),
            completion(tool("checkout", {"product_id": "123"})),
            completion(tool("search_products", '{"query":')),
            completion(tool("search_products", {"query": "watches", "user_id": "someone_else"})),
            completion(tool("search_products", {"query": " "})),
            completion(tool("get_product_details", {"position": -1})),
            completion(tool("find_similar", {"position": True})),
            completion(tool("get_product_details", {"position": 1})),
            completion(tool("search_products", {"query": "x"}), tool("help", {})),
        ]
        create = self.remote(*bad)
        with self.assertLogs(agent.logger, "WARNING"):
            for index, msg in enumerate(bad):
                with self.subTest(response=msg):
                    result = self.chat("black backpacks", f"new-{index}")
                    self.assertEqual(result["agent"]["planner"], "fallback")
                    self.assertTrue(ids(result))
                    self.assertEqual(names(result), ["search_products"])
                    self.assertEqual(self.retrieve.call_args.kwargs["query"], "black backpacks")
        self.assertEqual(create.call_count, len(bad))
        self.assertEqual(self.retrieve.call_count, len(bad))
        self.assertNotIn("someone_else", dialogue.CONVERSATION_MEMORY)

    def test_second_call_timeout_or_repeated_search_preserves_first_observation(self):
        for failure in (TimeoutError(), completion(tool("search_products", {"query": "shoes"}))):
            with self.subTest(failure=failure), self.assertLogs(agent.logger, "WARNING"):
                self.reset()
                self.retrieve.reset_mock()
                create = self.remote(completion(tool("search_products", {"query": "watches"})), failure)
                result = self.chat("find watches and compare the first two")
                self.assertEqual(names(result), ["search_products", "compare_products"])
                self.assertEqual(result["agent"]["planner"], "fallback")
                self.assertTrue(ids(result))
                self.assertEqual(create.call_count, 2)
                self.retrieve.assert_called_once()
                self.assertEqual(recall("buyer").turn, 1)

    def test_model_cannot_add_a_comparison_or_focus_to_a_plain_search(self):
        for follow_up in (
            tool("compare_products", {"positions": [2, 3]}),
            tool("get_product_details", {"position": 1}),
        ):
            with self.subTest(action=follow_up.function.name):
                self.reset()
                self.retrieve.reset_mock()
                self.remote(
                    completion(tool("search_products", {"query": "black backpacks"})),
                    completion(follow_up),
                )
                with self.assertLogs(agent.logger, "WARNING"):
                    result = self.chat("Show black backpacks under $100")
                self.assertEqual(names(result), ["search_products"])
                self.assertEqual(result["agent"]["fallback"], "planner")
                self.assertEqual(result["agent"]["compared"], [])
                self.assertIsNone(result["agent"]["focus"])
                self.assertEqual(len(ids(result)), 3)
                self.retrieve.assert_called_once()

    def test_model_cannot_replace_an_explicit_position_or_start_over_on_a_filter(self):
        first = self.chat("backpacks under $90")
        self.remote(
            completion(tool("get_product_details", {"position": 1})),
            completion(tool("search_products", {"query": "watches"})),
        )
        with self.assertLogs(agent.logger, "WARNING"):
            detail = self.chat("tell me about #2")
            self.assertEqual(ids(detail), ids(first)[1:2])
            result = self.chat("only black")
        self.assertEqual(names(result), ["refine_search"])
        self.assertEqual(result["agent"]["filters"]["max_price"], 90)
        self.assertEqual(result["agent"]["filters"]["subcategories"], ["backpacks"])

    def test_embedding_outage_uses_lexical_filters(self):
        self.remote(
            completion(tool("search_products", {"query": "backpacks"})), completion(tool("finish", {}))
        )
        self.retrieve.side_effect = [
            TimeoutError(),
            lexical(
                query="black backpacks",
                constraints=retrieval.get_lexical_index().vocabulary.parse("black backpacks"),
            ),
        ]
        with self.assertLogs(agent.logger, "WARNING"):
            data = self.chat("black backpacks")
        self.assertEqual(data["agent"]["fallback"], "retrieval")
        self.assertEqual(self.retrieve.call_args.kwargs["strategy"], "bm25-rules")
        self.assertEqual(self.retrieve.call_args.kwargs["constraints"].colors, {"black"})

    def test_multimodal_embedding_outage_keeps_photo_and_filters(self):
        path = self.folder / "attachment.png"
        Image.new("RGB", (12, 12)).save(path)
        vector = np.array([0.3, 0.6], dtype=np.float32)
        index = retrieval.get_lexical_index()
        choices = [index.by_id["51380"], index.by_id["6536"]]
        self.retrieve.side_effect = retrieval.retrieve_products
        with (
            patch.object(main.settings, "use_mock_openai", False),
            patch.object(agent, "get_image_embedding", return_value=vector) as encode,
            patch.object(embeddings, "get_openai_client") as remote,
            patch.object(retrieval, "find_similar_products_by_image", return_value=choices) as neighbors,
            self.assertLogs(agent.logger, "WARNING"),
        ):
            text = remote.return_value.with_options.return_value.embeddings.create
            text.side_effect = TimeoutError
            data = agent.process_multimodal_query("black shorts under $80", str(path), "buyer")
        self.assertEqual(data["agent"]["fallback"], "visual")
        self.assertEqual(ids(data), ["6536"])
        self.assertIs(neighbors.call_args.args[0], vector)
        self.assertIs(recall("buyer").search.image_embedding, vector)
        encode.assert_called_once()
        text.assert_called_once()

    def test_openai_sdk_round_trip_with_in_memory_http(self):
        try:
            import httpx
            from openai import OpenAI
        except ImportError:
            self.skipTest("Optional OpenAI SDK is not installed")
        requests = []

        def handle(request):
            payload = json.loads(request.content)
            requests.append(payload)
            name, args = [("search_products", {"query": "watches"}), ("finish", {})][len(requests) - 1]
            call = {
                "id": f"call_{len(requests)}",
                "type": "function",
                "function": {"name": name, "arguments": json.dumps(args)},
            }
            return httpx.Response(
                200,
                json={
                    "id": "demo",
                    "object": "chat.completion",
                    "created": 0,
                    "model": payload["model"],
                    "choices": [
                        {
                            "index": 0,
                            "finish_reason": "tool_calls",
                            "message": {"role": "assistant", "content": None, "tool_calls": [call]},
                        }
                    ],
                },
            )

        http_client = self.enterContext(httpx.Client(transport=httpx.MockTransport(handle)))
        sdk = self.enterContext(
            OpenAI(api_key="mock", base_url="https://testing.invalid/v1", http_client=http_client)
        )
        with (
            patch.object(agent, "get_openai_client", return_value=sdk),
            patch.object(main.settings, "use_mock_openai", False),
            patch.object(main.settings, "planner_routing", "always"),
        ):
            data = self.chat("something that tells time on my wrist")
        self.assertEqual(len(requests), 2)
        self.assertEqual(requests[1]["messages"][-1]["tool_call_id"], "call_1")
        self.assertEqual(data["agent"]["planner"], "openai")
        self.assertEqual(names(data), ["search_products"])
        self.assertEqual(self.retrieve.call_args.kwargs["query"], "watches")
        self.assertTrue(ids(data))
