"""Redis integration uses the private disposable server from make test-redis."""

from __future__ import annotations

import hashlib
import json
import os
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from uuid import uuid4

import numpy as np
from pydantic import SecretStr
from redis.exceptions import ConnectionError as RedisConnectionError

from backend import agent, dialogue, main, personalization, retrieval, shared_session
from backend.policy import Plan, Policy
from eval.eval_agent import agent_client


class SessionCodecTests(unittest.TestCase):
    def test_snapshot_preserves_constraints_and_float32_embedding_without_copying_catalog_fields(self):
        ref = next(iter(retrieval.get_lexical_index().by_id.values()))
        card = {**ref, "match_debug": {"ranker": "ltr-guarded", "rule_position": 2}}
        search = dialogue.Search(
            "cheap black bags",
            filters=dialogue.Constraints(
                colors=frozenset({"black"}),
                max_price=85,
                max_inclusive=False,
                excluded_subcategories=frozenset({"handbags"}),
            ),
            image_embedding=np.array([0.12345, 0.986], dtype=np.float32),
            mode="multimodal",
            rejected=frozenset({"123", "234"}),
            options=("backpacks", "messenger_bag"),
            asked=True,
        )
        state = dialogue.Conversation(turn=3, search=search, visible=(card,), focus=1)
        packed = dialogue._pack(state)
        self.assertEqual(set(packed["visible"][0]), {"id", "match_debug"})
        self.assertNotIn("updated", packed)
        restored = dialogue._unpack(json.loads(json.dumps(packed)))
        self.assertEqual(restored.search, search)
        self.assertEqual(restored.visible, (card,))
        self.assertEqual(restored.search.image_embedding.dtype, np.float32)
        np.testing.assert_array_equal(restored.search.image_embedding, search.image_embedding)
        del packed["search"]["filters"]["excluded_subcategories"]
        for key in ("rejected", "asked", "options"):
            del packed["search"][key]
        self.assertEqual(dialogue._unpack(packed).filters.excluded_subcategories, frozenset())
        self.assertFalse(dialogue._unpack(packed).search.asked)
        packed["search"]["image_embedding"] = [float("nan")]
        with self.assertRaises(shared_session.SessionUnavailable):
            dialogue._unpack(packed)

    def test_unavailable_store_neither_leaks_connection_details_nor_forks_local_state(self):
        with (
            agent_client("lexical") as client,
            patch.object(main.settings, "session_backend", "redis"),
            patch.object(shared_session, "client", side_effect=RedisConnectionError("private credentials")),
        ):
            self.assertEqual(client.get("/healthz").status_code, 200)
            for response in (
                client.get("/readyz"),
                client.post("/chat", json={"message": "watches"}),
                client.post("/reset-memory"),
            ):
                self.assertEqual(response.status_code, 503)
                self.assertNotIn("private", response.text)
            self.assertFalse(dialogue.CONVERSATION_MEMORY)
            self.assertFalse(main.settings.profile_db_path.exists())


@unittest.skipUnless(os.environ.get("TEST_REDIS_URL", "").startswith("unix://"), "Run make test-redis")
class RedisTurnTests(unittest.TestCase):
    def setUp(self):
        self.client = self.enterContext(agent_client("lexical"))
        self.enterContext(patch.object(main.settings, "session_backend", "redis"))
        self.enterContext(patch.object(main.settings, "redis_url", SecretStr(os.environ["TEST_REDIS_URL"])))
        self.user = uuid4().hex
        self.headers = {"X-Session-Id": self.user}
        self.key = shared_session.session_key(self.user)
        self.redis = shared_session.client()

    def chat(self, message, **values):
        return self.client.post("/chat", json={"message": message, **values}, headers=self.headers)

    def reset(self):
        self.client.post("/reset-memory", headers=self.headers).raise_for_status()

    def test_old_search_survives_history_truncation_but_not_stale_updates_or_reset(self):
        def decide(state, message):
            return Plan(
                route="new",
                goal="rating" if not state.turn else "list",
                scope="outer" if not state.turn else "none",
                positions=[],
                article="",
                bound="none",
                ask_if_empty=[],
                treatment="recall" if message.startswith("Reopen") else "literal",
            )

        self.enterContext(patch.object(agent, "get_planner", return_value=Policy("fixture", decide)))
        self.enterContext(patch.object(main.settings, "memory_turn_limit", 1))
        start = self.chat("Black wallets under $101").json()["agent"]
        self.chat("Brown belts")
        self.chat("Jackets in stock")
        blob = self.redis.get(self.key)
        state = dialogue.recall(self.user)
        self.assertEqual([t.article for t in state.topics], ["belts", "wallets"])
        self.assertEqual(len(state.history), 2)
        self.assertNotIn("Black wallets", str(state.history))
        self.assertEqual(self.chat("Reopen wallets", expected_turn=1).json()["type"], "context-sync")
        self.assertEqual(self.redis.get(self.key), blob)
        restored = self.chat("Reopen wallets", expected_turn=3).json()["agent"]
        self.assertEqual(restored["filters"], start["filters"])
        self.assertEqual((restored["first_priority"], restored["last_priority"]), ("rating", "rating"))
        self.assertEqual((restored["selection"], restored["winner"]), ([], None))
        self.assertFalse(dialogue.CONVERSATION_MEMORY)
        self.reset()
        self.assertFalse(dialogue.recall(self.user).topics)

    def test_late_budget_answer_cannot_update_another_search(self):
        def decide(state, message):
            return Plan(
                route="edit" if state.turn in (1, 4) else "new",
                goal="list",
                scope="none",
                positions=[],
                article="",
                bound="none",
                ask_if_empty=[],
                treatment="recall" if state.turn == 3 else "literal",
                saved_rank="previous" if state.turn == 3 else "",
            )

        self.enterContext(patch.object(agent, "get_planner", return_value=Policy("fixture", decide)))
        self.enterContext(patch.object(main.settings, "memory_turn_limit", 1))
        initial = self.chat("Black wallets below $113 in stock", expected_turn=0).json()["agent"]
        price = self.chat("Update the limit to €65", expected_turn=1).json()["agent"]
        self.assertEqual(price["pending"], "budget")
        other = self.chat("Watches up to $190", expected_turn=2).json()["agent"]
        saved = dialogue.recall(self.user)
        self.assertEqual(len(saved.history), 2)
        self.assertFalse(saved.budget_pending)
        self.assertTrue(saved.topics[0].budget_pending)
        self.assertIsNone(saved.topics[0].filters.max_price)
        before = self.redis.get(self.key)
        stale = self.chat("Below $105 please", expected_turn=2).json()
        self.assertEqual(stale["type"], "context-sync")
        self.assertEqual(self.redis.get(self.key), before)

        back = self.chat("Reopen the previous category", expected_turn=3).json()["agent"]
        self.assertEqual((back["pending"], back["visible_ids"]), ("budget", []))
        self.assertNotIn("max_price", back["filters"])
        self.assertTrue(dialogue.recall(self.user).budget_pending)
        repaired = self.chat("Below $105 please", expected_turn=4).json()["agent"]
        self.assertEqual(repaired["filters"], {**initial["filters"], "max_price": 105})
        final = dialogue.recall(self.user)
        self.assertFalse(final.budget_pending)
        self.assertEqual(final.topics[0].article, "watches")
        self.assertEqual(final.topics[0].filters.max_price, other["filters"]["max_price"])
        self.assertFalse(dialogue.CONVERSATION_MEMORY)

    def test_stale_requests_cannot_consume_or_repeat_a_suspended_selection(self):
        def decide(state, message):
            first = state.turn == 0
            return Plan(
                route="new" if first else "edit",
                goal="price" if first else "resume",
                review="both" if first else "none",
                scope="mentioned" if first else "none",
                positions=[],
                article="",
                treatment="literal",
                bound="none",
                ask_if_empty=["budget"],
            )

        self.enterContext(patch.object(agent, "get_planner", return_value=Policy("fixture", decide)))
        start = self.chat(
            "Find jeans under £35, compare the last with the first, pick the cheapest and show its details.",
            expected_turn=0,
        ).json()["agent"]
        self.assertEqual((start["pending"], start["waiting"]), ("budget", "price"))
        pending = self.chat("Actually under $9", expected_turn=1).json()["agent"]
        self.assertEqual((pending["pending"], pending["waiting"]), ("relax_budget", "price"))
        before = self.redis.get(self.key)
        self.assertEqual(self.chat("yes", expected_turn=1).json()["type"], "context-sync")
        self.assertEqual(self.redis.get(self.key), before)

        result = self.chat("Under $96", expected_turn=2).json()
        meta = result["agent"]
        self.assertEqual(
            [step["name"] for step in meta["steps"]],
            ["refine_search", "compare_products", "choose_product", "get_product_details"],
        )
        best = min((3, 1), key=lambda i: result["products"][i - 1]["price"])
        self.assertEqual([s["positions"] for s in meta["steps"][1:]], [[3, 1], [3, 1], [best]])
        self.assertEqual((meta["turn"], meta["waiting"], meta["winner"]), (3, None, best))
        done = self.redis.get(self.key)
        self.assertEqual(self.chat("Under $96", expected_turn=2).json()["type"], "context-sync")
        self.assertEqual(self.redis.get(self.key), done)
        self.assertFalse(dialogue.CONVERSATION_MEMORY)

    def test_bundle_locks_and_pending_edit_survive_redis_round_trip(self):
        result = self.chat("Black backpack and brown wallet, total budget $150").json()
        ids = result["agent"]["visible_ids"]
        self.assertEqual(result["agent"]["bundle"]["total"], 149)
        self.chat("Lock #1", expected_turn=1).raise_for_status()
        conflict = self.chat("Budget $135", expected_turn=2).json()
        self.assertEqual(conflict["agent"]["bundle"]["shortfall"], 14)
        original = self.redis.get(self.key)
        stale = self.chat("Unlock #1", expected_turn=2).json()
        self.assertEqual(stale["type"], "context-sync")
        self.assertEqual(self.redis.get(self.key), original)
        self.assertNotIn(b"Fossil Women", original)
        restored = self.chat("Undo", expected_turn=3).json()["agent"]
        self.assertTrue(restored["bundle"]["slots"][0]["locked"])
        self.assertEqual(restored["visible_ids"], ids)
        self.assertFalse(dialogue.CONVERSATION_MEMORY)
        self.reset()
        self.assertNotIn("bundle", self.chat("Replace #2").json()["agent"])

    def test_profile_is_shared_across_tabs_with_independent_ttl_and_atomic_rollback(self):
        key = uuid4().hex + uuid4().hex
        self.headers["X-Memory-Key"] = key
        digest = hashlib.sha256(key.encode()).hexdigest()
        profile_key = "commerce:profile/" + digest
        tab_key = shared_session.session_key(digest + "/" + self.user)
        self.chat("Remember I prefer red backpacks").raise_for_status()
        original = self.redis.get(profile_key)
        self.assertNotIn(key.encode(), original)
        self.assertNotIn("profile", json.loads(self.redis.get(tab_key)))
        self.assertGreater(self.redis.ttl(profile_key), self.redis.ttl(tab_key))
        self.headers["X-Session-Id"] = uuid4().hex
        other = self.chat("backpacks").json()
        self.assertEqual(other["agent"]["turn"], 1)
        self.assertEqual(other["products"][0]["color"], "Red")
        pair = self.chat("Compare styles").json()["agent"]["selected"]
        self.chat("Prefer #" + str(pair[0])).raise_for_status()
        raw = self.redis.get(profile_key)
        self.assertEqual(json.loads(raw)["events"][-1]["presented"], pair)
        with (
            patch.object(agent, "remember", side_effect=RuntimeError("late")),
            self.assertRaisesRegex(RuntimeError, "late"),
        ):
            self.chat("Forget my preferences")
        self.assertEqual(self.redis.get(profile_key), raw)
        self.reset()
        self.assertEqual(self.redis.get(profile_key), b"{}")
        self.headers["X-Session-Id"] = self.user
        self.assertEqual(self.chat("Show my preferences", expected_turn=1).json()["type"], "context-sync")

    def test_other_tab_clear_conflicts_with_in_flight_device_profile_update(self):
        self.headers["X-Memory-Key"] = uuid4().hex + uuid4().hex
        self.chat("Remember I prefer black watches").raise_for_status()
        started, resume = threading.Event(), threading.Event()

        def delayed(**kwargs):
            started.set()
            if not resume.wait(5):
                raise AssertionError("Timed out awaiting clear")
            return retrieval.retrieve_products(**kwargs, strategy="bm25-rules")

        with (
            ThreadPoolExecutor(max_workers=1) as pool,
            patch.object(agent, "retrieve_products", side_effect=delayed),
        ):
            slow = pool.submit(self.chat, "backpacks")
            try:
                self.assertTrue(started.wait(5))
                other = {**self.headers, "X-Session-Id": uuid4().hex}
                self.client.post("/reset-memory", headers=other).raise_for_status()
            finally:
                resume.set()
            self.assertEqual(slow.result(timeout=5).status_code, 409)
        self.assertNotIn("black", self.chat("Show my preferences").json()["response"])

    def test_all_text_dialogues_and_explicit_redis_readiness(self):
        from eval.check_replicas import replay

        with patch.object(main, "_load_resources"):
            self.assertEqual(self.client.get("/readyz").json()["sessions"], "redis")
        rows = replay((self.client, self.client), include_visual=False)
        self.assertTrue(rows)
        self.assertTrue(all(all(r["checks"].values()) for r in rows))
        self.assertFalse(dialogue.CONVERSATION_MEMORY)
        self.assertFalse(main.settings.profile_db_path.exists())

    def test_category_question_and_rejections_survive_shared_turns(self):
        search = dialogue.Search(
            query="blue",
            filters=dialogue.Constraints(colors=frozenset({"blue"})),
            mode="multimodal",
            image_embedding=np.array([0.1, 0.2], dtype=np.float32),
            options=("backpacks", "messenger_bag"),
            asked=True,
        )
        with dialogue.session_lock(self.user):
            state = dialogue.Conversation(search=search, pending="category")
            dialogue.remember(self.user, state, "blue", "Which type?")
        stale = self.chat("#1", expected_turn=0).json()
        self.assertEqual(stale["agent"]["category_options"], list(search.options))
        confirmed = self.chat("#2", expected_turn=1).json()
        self.assertEqual(
            confirmed["agent"]["filters"], {"colors": ["blue"], "subcategories": ["messenger_bag"]}
        )
        rejected = confirmed["agent"]["visible_ids"][0]
        hidden = self.chat("Hide #1", expected_turn=2).json()
        self.assertNotIn(rejected, hidden["agent"]["visible_ids"])
        restored = dialogue.recall(self.user).search
        self.assertEqual(restored.rejected, {rejected})
        np.testing.assert_array_equal(restored.image_embedding, search.image_embedding)
        self.reset()
        self.assertIsNone(dialogue.recall(self.user).search)

    def test_stale_turn_cannot_renew_or_change_state_and_expiry_also_clears_profile(self):
        self.chat("cheap watches").raise_for_status()
        self.assertNotIn(self.user, self.key)
        self.assertEqual(personalization.load_profile(self.user)["price_band"], "low")
        self.assertGreater(self.redis.ttl(self.key), 0)
        original = self.redis.get(self.key)
        self.redis.expire(self.key, 3)
        stale = self.chat("premium backpacks", expected_turn=0).json()
        self.assertEqual(stale["type"], "context-sync")
        self.assertLessEqual(self.redis.ttl(self.key), 3)
        self.assertEqual(self.redis.get(self.key), original)
        self.redis.pexpire(self.key, 10)
        deadline = time.monotonic() + 1
        while self.redis.exists(self.key) and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(dialogue.recall(self.user).turn, 0)
        self.assertEqual(personalization.load_profile(self.user), personalization.default_profile())

    def test_malformed_or_mismatched_state_needs_explicit_reset(self):
        for raw in (b"bad json", b'{"version":2}', b'{"version":1,"catalog":"old","clip":"other"}'):
            self.redis.set(self.key, raw, ex=60)
            self.assertEqual(self.chat("backpacks").status_code, 503)
            self.assertEqual(self.redis.get(self.key), raw)
            self.reset()
            self.assertEqual(self.chat("watches").json()["agent"]["turn"], 1)

    def test_late_failure_after_profile_update_rolls_back_entire_record(self):
        self.chat("cheap watches").raise_for_status()
        original = self.redis.get(self.key)
        with (
            patch.object(agent, "remember", side_effect=RuntimeError("late failure")),
            self.assertRaisesRegex(RuntimeError, "late failure"),
        ):
            self.chat("premium backpacks")
        self.assertEqual(self.redis.get(self.key), original)

    def test_concurrent_writes_and_reset_including_an_inflight_first_turn(self):
        for operation in ("clear_missing", "clear_existing", "overwrite"):
            with self.subTest(operation=operation):
                self.user = uuid4().hex
                self.headers["X-Session-Id"] = self.user
                if operation != "clear_missing":
                    self.chat("watches").raise_for_status()
                started, resume = threading.Event(), threading.Event()

                def delayed(started=started, resume=resume, **kwargs):
                    if kwargs["user_profile"]["price_band"] == "low":
                        started.set()
                        if not resume.wait(5):
                            raise AssertionError("Timed out awaiting competing request")
                    return retrieval.retrieve_products(**kwargs, strategy="bm25-rules")

                with (
                    ThreadPoolExecutor(max_workers=1) as pool,
                    patch.object(agent, "retrieve_products", side_effect=delayed),
                ):
                    stale = pool.submit(self.chat, "cheap backpacks")
                    try:
                        self.assertTrue(started.wait(5))
                        if operation == "overwrite":
                            self.chat("premium watches").raise_for_status()
                        else:
                            self.reset()
                    finally:
                        resume.set()
                    self.assertEqual(stale.result(timeout=5).status_code, 409)
                state = dialogue.recall(self.user)
                profile = personalization.load_profile(self.user)
                if operation == "overwrite":
                    self.assertEqual(state.turn, 2)
                    self.assertEqual(profile["price_band"], "high")
                else:
                    self.assertEqual(state.turn, 0)
                    self.assertEqual(profile, personalization.default_profile())
