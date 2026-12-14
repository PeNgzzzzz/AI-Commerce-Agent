"""Admission, monitoring and text-vector cache regression checks without a model download."""

from __future__ import annotations

import json
import threading
import unittest
from concurrent.futures import Future, ThreadPoolExecutor
from unittest.mock import Mock, patch

import numpy as np
from fastapi.testclient import TestClient

from backend import embeddings, main, metrics
from backend.vector_cache import TextVectorCache, request_cache
from eval.eval_agent import agent_client


class VectorCacheTests(unittest.TestCase):
    def test_lru_expiry_exact_text_and_provider_boundaries(self):
        cache = TextVectorCache(capacity=2, ttl=5)
        encode = Mock(return_value=[1.0, 0.0])

        def read(text="bag", provider="clip", model="a"):
            return cache.get(provider, model, text, encode)

        with patch("backend.vector_cache.time.monotonic", return_value=1) as clock:
            read()[0] = 42
            read("other")
            self.assertEqual(read(), [1.0, 0.0])
            self.assertEqual(encode.call_count, 2)
            read("Bag")
            read("other")  # Evicted by the differently cased query.
            self.assertEqual(encode.call_count, 4)
            read(provider="openai")
            read(model="b")
            self.assertEqual(encode.call_count, 6)
            clock.return_value = 6
            read(model="b")
            self.assertEqual(encode.call_count, 7)

    def test_waiters_share_inference_or_failure_and_subsequent_requests_can_retry(self):
        for fail in (False, True):
            with self.subTest(fail=fail):
                self._two_callers(fail)

    def _two_callers(self, fail):
        cache = TextVectorCache(2, 10)
        waiting = threading.Event()
        started = threading.Event()

        class ObservedFuture(Future):
            def result(self, timeout=None):
                waiting.set()
                return super().result(timeout=5)

        def encode():
            started.set()
            self.assertTrue(waiting.wait(5))
            if fail:
                raise RuntimeError("inference failed")
            return [1.0]

        compute = Mock(side_effect=encode)
        with patch("backend.vector_cache.Future", ObservedFuture), ThreadPoolExecutor(2) as pool:
            first = pool.submit(cache.get, "clip", "test", "bag", compute)
            self.assertTrue(started.wait(5))
            second = pool.submit(cache.get, "clip", "test", "bag", compute)
            for future in (first, second):
                if fail:
                    with self.assertRaisesRegex(RuntimeError, "inference failed"):
                        future.result(timeout=6)
                else:
                    self.assertEqual(future.result(timeout=6), [1.0])
        compute.assert_called_once()
        retried = cache.get("clip", "test", "bag", lambda: [2.0])
        self.assertEqual(retried, [2.0] if fail else [1.0])

    def test_api_vectors_are_cached_but_direct_evaluation_and_bad_vectors_are_not(self):
        vectors = np.array([[0.5, 0.25]], dtype=np.float32)
        with patch.object(embeddings, "_text_vectors", return_value=vectors) as encode:
            for _ in range(2):
                embeddings.get_text_embedding("query")
            self.assertEqual(encode.call_count, 2)
            token = request_cache.set(TextVectorCache(4, 10))
            try:
                encode.side_effect = [np.array([[np.nan]]), vectors]
                with self.assertRaises(ValueError):
                    embeddings.get_text_embedding("query")
                for _ in range(2):
                    self.assertEqual(embeddings.get_text_embedding("query"), [0.5, 0.25])
                self.assertEqual(encode.call_count, 4)
            finally:
                request_cache.reset(token)


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(main.settings, "max_inflight_requests", 1))
        self.client = self.enterContext(agent_client("lexical"))

    def test_busy_returns_immediately_health_and_metrics_stay_available(self):
        admitted = threading.Event()
        done = threading.Event()

        def blocked(*args, **kwargs):
            admitted.set()
            self.assertTrue(done.wait(5))
            return {"type": "chat", "response": "ready", "products": []}

        with patch.object(main, "get_agent_response", side_effect=blocked), ThreadPoolExecutor(1) as pool:
            first = pool.submit(self.client.post, "/chat", json={"message": "watches"})
            try:
                self.assertTrue(admitted.wait(5))
                busy = self.client.post("/chat-multimodal", data={"message": "bags"})
                self.assertEqual(busy.status_code, 429)
                self.assertEqual(busy.headers["Retry-After"], "1")
                self.assertEqual(self.client.get("/healthz").status_code, 200)
                self.assertIn("commerce_inflight 1.0", self.client.get("/metrics").text)
            finally:
                done.set()
            self.assertEqual(first.result(timeout=5).status_code, 200)
        self.assertEqual(self.client.post("/chat", json={}).status_code, 422)
        self.assertEqual(self.client.post("/chat", json={"message": "watches"}).status_code, 200)
        self.assertIn("commerce_inflight 0.0", self.client.get("/metrics").text)

    def test_metrics_and_logs_only_contain_bounded_fields(self):
        marker = "uniqueprivateinput"
        headers = {"X-Session-Id": marker, "Origin": "http://localhost:3000"}
        with (
            patch.object(main.settings, "log_requests", True),
            self.assertLogs("backend.http_service") as logs,
        ):
            response = self.client.post("/chat", headers=headers, json={"message": f"watches {marker}"})
        response.raise_for_status()
        self.assertEqual(response.headers["X-Session-Id"], marker)
        self.assertRegex(response.headers["X-Request-Id"], "^[a-f0-9]{32}$")
        self.assertIn("X-Request-Id", response.headers["Access-Control-Expose-Headers"])
        self.assertIn("app;dur=", response.headers["Server-Timing"])
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertNotIn(marker, str(logs.output))
        logged = json.loads(logs.records[0].getMessage())
        self.assertEqual(logged["request_id"], response.headers["X-Request-Id"])
        self.client.get(f"/images/{marker}.jpg")
        self.client.get(f"/{marker}")
        text = self.client.get("/metrics").text
        self.assertNotIn(marker, text)
        self.assertNotIn(logged["request_id"], text)
        self.assertIn('commerce_requests_total{route="/images"', text)
        self.assertIn('commerce_requests_total{route="other"', text)
        self.assertIn("commerce_request_seconds_bucket", text)
        self.assertIn('tool="search_products"', text)
        self.assertIn('planner="local"', text)
        self.assertNotIn('route="/metrics"', text)

    def test_rejects_oversized_or_ambiguous_session_headers(self):
        for value in ("x" * 129, "buyer one", "a,b"):
            response = self.client.post("/chat", headers={"X-Session-Id": value}, json={"message": "help"})
            self.assertEqual(response.status_code, 400)
            self.assertNotIn("X-Session-Id", response.headers)
        duplicate = [("X-Session-Id", "a"), ("X-Session-Id", "b")]
        self.assertEqual(
            self.client.post("/chat", headers=duplicate, json={"message": "help"}).status_code, 400
        )

    def test_warming_failed_and_bad_ranker_are_unready_without_disclosing_paths(self):
        for flag in ("warming", "failed"):
            with patch.object(main.app.state.runtime, flag, True):
                self.assertEqual(self.client.get("/readyz").status_code, 503)
                self.assertEqual(self.client.post("/chat", json={"message": "help"}).status_code, 503)
                self.assertEqual(self.client.get("/healthz").status_code, 200)
        with (
            patch.object(main.settings, "local_ranker", "ltr-guarded"),
            patch.object(main, "ensure_indexes_loaded") as ensure,
            patch.object(main, "get_clip_components"),
            patch.object(main, "get_ranker", side_effect=ValueError("/secret/model.txt")),
        ):
            response = self.client.get("/readyz")
            self.assertEqual(response.status_code, 503)
            self.assertNotIn("secret", response.text)
            ensure.assert_called_once_with(force_rebuild=False, allow_build=False)

    def test_uncaught_error_has_request_id_and_releases_slot(self):
        with (
            TestClient(main.app, raise_server_exceptions=False) as client,
            patch.object(main, "get_agent_response", side_effect=RuntimeError("do not expose")),
        ):
            response = client.post("/chat", json={"message": "help"})
            self.assertEqual(response.status_code, 500)
            self.assertIn("X-Request-Id", response.headers)
            self.assertNotIn("do not expose", response.text)
            self.assertEqual(metrics.registry.get_sample_value("commerce_inflight"), 0)
