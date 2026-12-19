from __future__ import annotations

import base64
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

from backend import agent, embeddings, main, personalization, retrieval
from backend.constraints import CatalogVocabulary, is_generic_visual_query
from backend.reranking import rerank_products


def item(pid, subcategory, color, price=50, brand="A", status="in_stock"):
    return {
        "id": pid,
        "name": f"{brand} {color} {subcategory}",
        "color": color,
        "category": "apparel",
        "subcategory": subcategory,
        "brand": brand,
        "price": price,
        "inventory_status": status,
    }


SHORTS = item("1", "shorts", "Black", 80, "Adidas")
SHOES = item("2", "sports_shoes", "White")
OTHER = item("3", "shorts", "Grey", 55, "Puma", "preorder")


class RankingRegressions(unittest.TestCase):
    def test_explicit_article_wins_over_activity(self):
        candidates = [
            dict(p, match_debug={"base_hybrid_score": score}) for p, score in [(SHORTS, 0.8), (SHOES, 0.2)]
        ]
        for activity in ["running", "basketball"]:
            result = rerank_products(
                f"black shorts for {activity}", candidates, None, "multimodal", 0.2, 0.1, 3
            )
            self.assertEqual([p["id"] for p in result], ["1"])

    def test_visual_modifier_does_not_get_generic_weights(self):
        for raw in ("", "Like this", "Could you find me something like this?", "Show me something similar"):
            self.assertTrue(is_generic_visual_query(raw))
        for raw in (
            "Something like this but better for running",
            "like this, in black",
            "similar under $90",
        ):
            self.assertFalse(is_generic_visual_query(raw))

    def test_price_boundaries_negations_and_stock(self):
        vocab = CatalogVocabulary([SHORTS, SHOES, OTHER])
        for query, expected in [
            ("shorts under $80", ["3"]),
            ("shorts up to $80", ["1", "3"]),
            ("shorts above $55", ["1"]),
            ("shorts at least 55", ["1", "3"]),
            ("shorts, not black", ["3"]),
            ("shorts excluding Adidas", ["3"]),
            ("shorts in stock", ["1"]),
            ("gray shorts", ["3"]),
            ("shorts in stock below $80", []),
        ]:
            with self.subTest(query=query):
                constraints = vocab.parse(query)
                self.assertEqual(
                    [p["id"] for p in [SHORTS, SHOES, OTHER] if constraints.matches(p)], expected
                )

    def test_excludes_reference_before_ranking_and_uses_original_constraints(self):
        catalog = [SHORTS, SHOES, OTHER]
        index = retrieval.LexicalIndex(catalog)
        with (
            patch.object(retrieval, "get_lexical_index", return_value=index),
            patch.object(retrieval, "_collect_dense_text_scores", return_value=({"2": 1}, {})),
            patch.object(retrieval, "_collect_image_scores", return_value={"1": 1, "2": 0.5, "3": 0.3}),
        ):
            params = {
                "query": "sporty",
                "original_query": "shorts under $100",
                "image": object(),
                "mode": "multimodal",
                "top_k": 1,
                "exclude_id": "1",
                "strategy": "rules",
            }
            debug = retrieval.retrieve_products_debug(**params)
            self.assertEqual(retrieval.retrieve_products(**params), debug["final_results"])
            for stage in ("candidate_pool", "heuristic_reranked", "llm_reranked", "final_results"):
                self.assertEqual([p["id"] for p in debug[stage]], ["3"])

    def test_visual_consensus_and_rank_positions_ignore_self(self):
        more = dict(SHORTS, id="4")
        catalog = {p["id"]: p for p in [SHORTS, SHOES, OTHER, more]}
        scores = retrieval._rank_scores([SHOES, SHORTS, OTHER, more], "2", 3)
        self.assertEqual(scores, {"1": 1.0, "3": 0.5, "4": 1 / 3})
        self.assertEqual(retrieval._consistent_article(scores, catalog), "shorts")
        self.assertIsNone(retrieval._consistent_article({"1": 1, "2": 0.5, "3": 0.3}, catalog))
        self.assertIsNone(retrieval._consistent_article({"1": 1, "3": 0.5}, catalog))

    def test_index_build_checks_media_before_requesting_embeddings(self):
        with (
            patch.object(embeddings, "load_catalog", return_value=[SHORTS]),
            patch.object(embeddings, "_text_vectors", side_effect=AssertionError),
            self.assertRaisesRegex(FileNotFoundError, "Missing image"),
        ):
            embeddings.build_and_save_indexes(force=True)

    def test_openai_vectors_are_never_projected_onto_clip_image_index(self):
        with (
            patch.object(retrieval.settings, "use_mock_openai", False),
            patch.object(retrieval.settings, "use_local_text_embeddings", False),
            patch.object(retrieval, "find_similar_products_by_image", side_effect=AssertionError),
            patch.object(retrieval, "get_text_embedding", return_value=[1.0]),
            patch.object(retrieval, "find_similar_products_by_text", return_value=[]),
        ):
            retrieval.retrieve_products("test", strategy="hybrid")
            with self.assertRaisesRegex(ValueError, "CLIP"):
                retrieval.retrieve_products("test", strategy="cross")

    def test_lexical_only_is_deterministic_and_does_not_call_models(self):
        index = retrieval.LexicalIndex([dict(SHORTS, id="9"), SHORTS])
        with (
            patch.object(retrieval, "get_lexical_index", return_value=index),
            patch.object(retrieval, "get_text_embedding", side_effect=AssertionError),
        ):
            for strategy in ("keyword", "bm25", "bm25-rules"):
                results = retrieval.retrieve_products("shorts", strategy=strategy, top_k=2)
                self.assertEqual([p["id"] for p in results], ["1", "9"])
            self.assertEqual(retrieval.retrieve_products("show me", strategy="bm25"), [])

    def test_index_padding_is_not_treated_as_a_real_product(self):
        with patch.object(embeddings, "load_catalog", return_value=[SHORTS, SHOES]):
            vectors = np.array([[0.0, 1.0], [1.0, 0.0]], dtype="float32")
            self.assertEqual(embeddings._nearest(vectors, [1, 0], 8), [SHOES, SHORTS])

            class Padded:
                def search(self, *args):
                    return None, np.array([[1, -1]])

            self.assertEqual(embeddings._nearest(Padded(), [1, 0], 8), [SHOES])


class SessionRegressions(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        for key, value in {
            "profile_db_path": Path(folder) / "test.db",
            "session_backend": "memory",
            "enable_personalization": True,
            "enable_background_warmup": False,
            "use_mock_openai": True,
        }.items():
            self.enterContext(patch.object(main.settings, key, value))
        self.enterContext(patch.dict(agent.CONVERSATION_MEMORY, clear=True))
        self.client = self.enterContext(TestClient(main.app))

    def test_no_ip_sharing_and_reset_both_stores(self):
        with patch("backend.agent.retrieve_products", return_value=[SHORTS]):
            response = self.client.post("/chat", json={"message": "cheap shorts"})
            second = self.client.post("/chat", json={"message": "premium shorts"})
        user = response.headers["x-session-id"]
        other = second.headers["x-session-id"]
        self.assertNotEqual(user, other)
        self.assertTrue(agent.CONVERSATION_MEMORY[user])
        profile = personalization.load_profile(user)
        self.assertEqual(profile["price_band"], "low")
        self.assertFalse(profile["preferred_categories"])  # No positive signal from impressions.
        self.client.post("/reset-memory", headers={"X-Session-Id": user}).raise_for_status()
        self.assertNotIn(user, agent.CONVERSATION_MEMORY)
        self.assertEqual(personalization.load_profile(user), personalization.default_profile())
        self.assertEqual(personalization.load_profile(other)["price_band"], "high")
        self.assertTrue(agent.CONVERSATION_MEMORY[other])

    def test_similar_click_updates_only_the_selected_product(self):
        ref = dict(SHORTS, image_path="images/1.jpg")
        with (
            patch("backend.agent.get_product_by_id", return_value=ref),
            patch("backend.agent.process_image_query", return_value={}) as search,
        ):
            self.client.post(
                "/search-similar-product", json={"product_id": "1"}, headers={"X-Session-Id": "buyer"}
            ).raise_for_status()
        self.assertEqual(search.call_args.kwargs["exclude_id"], "1")
        self.assertEqual(personalization.load_profile("buyer")["preferred_categories"], {"apparel": 1})

    def test_vision_filter_uses_inline_previews_and_keeps_results_on_timeout(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        path = Path(folder) / "input.png"
        exif = Image.Exif()
        exif[270] = "private test metadata"
        Image.new("RGB", (2048, 512)).save(path, exif=exif)
        product = dict(SHORTS, image_path=str(path), description="Shorts")
        missing = dict(SHOES, image_path=str(path.with_suffix(".absent")))
        with (
            patch.object(agent.settings, "use_mock_openai", False),
            patch.object(agent, "get_openai_client") as client,
            patch.object(agent, "get_image_embedding", return_value=np.ones(4)),
            patch.object(agent, "retrieve_products", return_value=[product]),
            self.assertLogs(agent.logger, "WARNING"),
        ):
            create = client.return_value.responses.create
            create.return_value.output_text = '[1, "1", "2", "unknown"]'
            self.assertEqual(agent.refine_image_matches(str(path), [product, missing]), [product])
            self.assertFalse(create.call_args.kwargs["store"])
            content = create.call_args.kwargs["input"][0]["content"]
            images = [part for part in content if part["type"] == "input_image"]
            self.assertEqual(len(images), 2)
            for image in images:
                prefix, data = image["image_url"].split(",", 1)
                self.assertEqual(prefix, "data:image/jpeg;base64")
                with Image.open(io.BytesIO(base64.b64decode(data))) as preview:
                    self.assertEqual(preview.size, (1024, 256))
                    self.assertFalse(preview.getexif())
            create.side_effect = TimeoutError
            self.assertEqual(agent.process_image_query(str(path))["products"], [product])
            client.return_value.files.create.assert_not_called()

    def test_tool_planner_timeout_preserves_original_query_and_retrieved_products(self):
        product = dict(SHORTS, description="Shorts", features=[])
        with (
            patch.object(agent.settings, "use_mock_openai", False),
            patch.object(agent.settings, "planner_routing", "always"),
            patch.object(agent, "get_openai_client") as client,
            patch.object(agent, "retrieve_products", return_value=[product]) as retrieve,
            self.assertLogs(agent.logger, "WARNING"),
        ):
            client.return_value.with_options.return_value.chat.completions.create.side_effect = TimeoutError
            output = agent.get_agent_response("black shorts", "visitor")
            self.assertEqual(output["agent"]["planner"], "fallback")
            self.assertEqual(retrieve.call_args.kwargs["query"], "black shorts")
            self.assertEqual(output["products"], [product])
            self.assertIn(product["name"], output["response"])

    def test_upload_size_format_and_cleanup_on_exception(self):
        self.assertEqual(
            self.client.post("/search-image", files={"file": ("x.png", b"bad")}).status_code, 422
        )
        with patch.object(main.settings, "max_upload_bytes", 1):
            self.assertEqual(
                self.client.post("/chat-multimodal", files={"file": ("x", b"big")}).status_code, 413
            )
        raw = io.BytesIO()
        Image.new("RGB", (4, 4)).save(raw, format="PNG")
        for route, handler in [
            ("/search-image", "process_image_query"),
            ("/chat-multimodal", "process_multimodal_query"),
        ]:
            with patch.object(main, handler, side_effect=RuntimeError("unavailable")) as process:
                with self.assertRaisesRegex(RuntimeError, "unavailable"):
                    self.client.post(route, files={"file": ("photo.png", raw.getvalue())})
                path = Path(process.call_args.args[-2])
                self.assertEqual(path.name, "image.png")
                self.assertFalse(path.parent.exists())
