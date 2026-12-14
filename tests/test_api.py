from __future__ import annotations

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import main


class ApiSmokeTestCase(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(main.settings, "enable_background_warmup", False))
        self.enterContext(patch.object(main.settings, "use_mock_openai", True))
        self.enterContext(patch.object(main.settings, "warmup_clip_model", False))
        self.enterContext(patch.object(main.settings, "local_ranker", "rules"))
        self.enterContext(patch.object(main.settings, "session_backend", "memory"))
        self.client = self.enterContext(TestClient(main.app))

    def test_healthz(self) -> None:
        response = self.client.get("/healthz")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_readyz(self) -> None:
        with patch("backend.main.ensure_indexes_loaded") as ensure_indexes_loaded:
            response = self.client.get("/readyz")

        self.assertEqual(response.status_code, 200)
        ensure_indexes_loaded.assert_called_once_with(force_rebuild=False, allow_build=False)

    def test_chat_returns_mocked_agent_response(self) -> None:
        fake_response = {"type": "chat", "response": "hello", "products": []}
        with patch("backend.main.get_agent_response", return_value=fake_response) as get_agent_response:
            response = self.client.post("/chat", json={"message": "hi"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), fake_response)
        get_agent_response.assert_called_once()


if __name__ == "__main__":
    unittest.main()
