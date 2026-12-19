"""Exercise the public feedback and consent boundary with a disposable profile database."""

import hashlib
import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image
from pydantic import ValidationError

from backend import (
    agent,
    dialogue,
    main,
    memory,
    personalization,
    retrieval,
    shared_session,
    taste,
)
from eval.eval_agent import agent_client

KEY = "fa" * 32
DIGEST = hashlib.sha256(KEY.encode()).hexdigest()


class MemoryTurns(unittest.TestCase):
    def setUp(self):
        self.client = self.enterContext(agent_client("lexical"))
        self.enterContext(patch.object(main.settings, "personalization_policy", "profile"))

    def chat(self, message, tab="one", key=KEY, expected=None):
        headers = {"X-Session-Id": tab}
        if key:
            headers["X-Memory-Key"] = key
        result = self.client.post(
            "/chat", json={"message": message, "expected_turn": expected}, headers=headers
        )
        result.raise_for_status()
        self.assertEqual(result.headers["x-session-id"], tab)
        self.assertNotIn(KEY, result.text)
        self.assertNotIn(DIGEST, result.text)
        return result.json()

    def profile(self):
        token = shared_session.device_profile.set("commerce:profile/" + DIGEST)
        try:
            return personalization.load_profile("one")
        finally:
            shared_session.device_profile.reset(token)

    def test_opt_in_shares_only_preferences_and_overrides_current_request(self):
        first = self.chat("记住我喜欢红色双肩包")
        self.assertEqual(first["agent"]["memory"], "device")
        self.assertEqual(first["agent"]["steps"][0]["name"], "save_preference")
        self.assertNotIn("red", self.chat("我的偏好", key=None)["response"])
        self.assertNotIn("red", self.chat("我的偏好", key="a" * 64)["response"])
        info = self.chat("show my preferences", "two")
        self.assertIn("red", info["response"])
        self.assertEqual(info["agent"]["turn"], 1)
        self.assertFalse(dialogue.recall(DIGEST + "/two").history)
        matches = self.chat("backpacks", "two")["products"]
        self.assertEqual(matches[0]["color"], "Red")
        self.assertIn("saved color Red", matches[0]["match_debug"]["preference_reasons"])
        self.assertIn("saved color", self.chat("Why #1", "two")["response"])
        direct = self.chat("New search for black backpacks under $100", "two")
        self.assertTrue(direct["products"])
        self.assertTrue(all(p["color"] == "Black" and p["price"] < 100 for p in direct["products"]))
        self.assertIn("kept your saved preference", direct["response"])
        self.assertEqual(self.profile()["saved"]["backpacks"]["color"], "red")
        self.assertNotIn("preference_policy", self.chat("watches", "three")["products"][0]["match_debug"])

    def test_ambiguous_or_negative_statements_cannot_overwrite(self):
        self.chat("Remember I prefer red backpacks")
        original = self.profile()
        for message in (
            "Remember I prefer black or blue backpacks",
            "记住我不喜欢蓝色双肩包",
            "Forget my preferences?",
            "Remember I prefer green backpacks?",
            "Remember I don't like green",
            "Remember I dislike black backpacks",
            "Remember I don’t like blue backpacks",
            "记住我讨厌蓝色双肩包",
            "Remember I prefer black backpacks as a gift",
        ):
            with self.subTest(message=message):
                self.chat(message)
                self.assertEqual(self.profile(), original)
        self.chat("Remember my budget is $80")
        self.assertEqual(self.profile()["saved"]["*"]["budget"], 80)
        self.chat("Remember I prefer blue backpacks")
        self.assertEqual(self.profile()["saved"]["backpacks"]["color"], "blue")

    def test_read_only_status_has_no_profile_details_and_honors_clear(self):
        def status():
            r = self.client.get("/memory-status", headers={"X-Session-Id": "one", "X-Memory-Key": KEY})
            self.assertEqual(r.headers["cache-control"], "no-store")
            self.assertNotIn(KEY, r.text)
            self.assertNotIn("red", r.text)
            return r.json()

        self.assertEqual(status()["turn"], 0)
        self.chat("Remember I prefer red backpacks")
        self.chat("Pause memory")
        data = status()
        self.assertEqual(data["memory"], "paused")
        self.assertEqual(data["event_limit"], 128)
        self.assertEqual(data["turn"], 2)
        self.chat("Resume memory", expected=data["turn"])
        self.assertEqual(status()["turn"], 3)
        self.chat("删除偏好", "two")
        self.assertEqual(status()["turn"], 0)

    def test_gift_detection_does_not_drop_negated_filters(self):
        self.assertTrue(memory.in_gift_request("Find backpacks as a gift, not red"))
        self.assertTrue(memory.in_gift_request("给妈妈买双肩包，不要蓝色"))
        self.assertFalse(memory.in_gift_request("not a gift for a friend"))
        self.assertFalse(memory.in_gift_request("不是送给别人的"))

    def test_clearing_also_works_when_writes_disabled(self):
        self.chat("Remember I prefer black watches")
        with patch.object(main.settings, "enable_personalization", False):
            self.chat("Forget my preferences")
        self.assertEqual(self.profile(), personalization.default_profile())

    def test_stale_file_uploads_cannot_supersede_or_log_an_existing_turn(self):
        self.chat("backpacks")
        before = self.profile()
        body = io.BytesIO()
        Image.new("RGB", (2, 2)).save(body, format="PNG")
        for endpoint in ("/search-image", "/chat-multimodal"):
            with self.subTest(endpoint=endpoint), patch.object(agent, "_visual_reference") as encoder:
                response = self.client.post(
                    endpoint,
                    headers={"X-Session-Id": "one", "X-Memory-Key": KEY},
                    data={"expected_turn": "0", "message": "shoes"},
                    files={"file": ("p.png", body.getvalue())},
                )
                self.assertEqual(response.json()["type"], "context-sync")
                encoder.assert_not_called()
                self.assertEqual(self.profile(), before)

    def test_gifts_and_pause_block_reads_and_writes_even_in_new_tab(self):
        self.chat("Remember I prefer red backpacks")
        saved = self.profile()
        gift = self.chat("Show me backpacks as a gift")
        self.assertEqual(gift["agent"]["memory"], "gift")
        self.assertNotIn("preference_policy", gift["products"][0]["match_debug"])
        self.chat("Select 1")
        self.chat("Remember I prefer blue")
        self.assertEqual(self.profile(), saved)
        self.assertEqual(self.chat("自己用")["agent"]["memory"], "device")
        self.chat("Pause memory")
        before = self.profile()
        self.assertTrue(before["paused"])
        data = self.chat("backpacks", "two")
        self.assertEqual(data["agent"]["memory"], "paused")
        self.assertFalse(data["agent"]["can_compare_styles"])
        self.chat("不喜欢第2个", "two")
        self.chat("记住我喜欢蓝色", "two")
        self.assertEqual(self.profile(), before)
        self.chat("恢复记忆", "two")
        self.assertEqual(self.chat("backpacks", "two")["products"][0]["color"], "Red")

    def test_delete_invalidates_pending_vote_elsewhere(self):
        self.chat("Remember I prefer red backpacks")
        self.chat("backpacks")
        vote = self.chat("Compare styles")
        self.chat("删除偏好", "two")
        before = self.profile()
        self.assertFalse(before["events"] or before["saved"])
        stale = self.chat("Prefer #" + str(vote["agent"]["selected"][0]), expected=vote["agent"]["turn"])
        self.assertEqual(stale["type"], "context-sync")
        self.assertFalse(stale["products"])
        self.assertEqual(self.profile(), before)
        self.assertNotIn("red", self.chat("我的偏好")["response"])

    def test_reset_forgets_device_without_leaking_header_or_raw_query(self):
        self.chat("Show me backpacks")
        with closing(sqlite3.connect(main.settings.profile_db_path)) as db:
            user, content = db.execute("SELECT user_id,profile_json FROM session_profiles").fetchone()
        self.assertEqual(user, "commerce:profile/" + DIGEST)
        self.assertNotIn(KEY, content)
        self.assertNotIn("Show me", content)
        self.assertIsNone(json.loads(content)["last_query"])
        result = self.client.post("/reset-memory", headers={"X-Session-Id": "one", "X-Memory-Key": KEY})
        result.raise_for_status()
        self.assertEqual(self.profile(), personalization.default_profile())
        self.assertFalse(dialogue.recall(DIGEST + "/one").turn)
        for keys in ([("X-Memory-Key", "weak")], [("X-Memory-Key", KEY)] * 2):
            result = self.client.post("/chat", json={"message": "watches"}, headers=keys)
            self.assertEqual(result.status_code, 400)
            self.assertNotIn(KEY, result.text)

    def test_expiry_and_disabled_mode(self):
        self.chat("Remember I prefer green")
        with closing(sqlite3.connect(main.settings.profile_db_path)) as db:
            db.execute("UPDATE session_profiles SET updated_at=datetime('now','-91 days')")
            db.commit()
        self.assertEqual(self.profile(), personalization.default_profile())
        with patch.object(main.settings, "enable_personalization", False):
            reply = self.chat("Remember I prefer red")
            self.assertEqual(reply["agent"]["memory"], "disabled")
            self.chat("watches")
        self.assertFalse(self.profile()["events"])

    def test_clicks_and_comparisons_are_observations_only(self):
        first = self.chat("backpacks")
        ids = first["agent"]["visible_ids"]
        self.chat("price of #2")
        self.chat("compare #1 and #2")
        self.chat("Hide #3")
        data = self.profile()
        self.assertFalse(data["preferred_categories"])
        self.assertEqual(
            [e["kind"] for e in data["events"]], ["impression", "click", "compare", "hide", "impression"]
        )
        self.assertTrue(all(e["slate"] == ids for e in data["events"][:4]))
        self.assertEqual(data["events"][2]["positions"], [1, 2])
        self.chat("New search for backpacks")
        self.chat("Dislike #1")
        latest = self.profile()["events"][-2]
        self.assertEqual((latest["kind"], latest["slate"][0]), ("dislike", ids[0]))
        self.chat("I meant watches")
        self.assertIn("correction", [e["kind"] for e in self.profile()["events"]])
        self.chat("Select 1")
        self.assertEqual(self.profile()["events"][-1]["kind"], "select")

    def test_same_type_votes_are_grounded_in_the_presented_pair(self):
        items = self.chat("backpacks")
        page = items["agent"]["visible_ids"]
        with (
            patch.object(memory.secrets, "choice", side_effect=lambda pairs: pairs[0]),
            patch.object(memory.secrets, "randbelow", return_value=1),
        ):
            displayed = self.chat("Compare styles")
        self.assertEqual(displayed["agent"]["selected"], [2, 1])
        self.assertEqual([str(p["id"]) for p in displayed["products"]], page[1::-1])
        self.assertEqual(displayed["agent"]["suggestions"], ["Prefer #2", "Prefer #1", "No preference"])
        before = self.profile()
        for text in (
            "Prefer #3",
            "不喜欢第1个",
            "Prefer #1?",
            "#1 and #2",
            "为什么推荐第1个",
            "No preference?",
        ):
            self.assertEqual(self.chat(text)["agent"]["pending"], "preference")
        self.assertEqual(self.profile(), before)
        result = self.chat("我喜欢第1个")
        self.assertIsNone(result["agent"]["pending"])
        event = self.profile()["events"][-1]
        self.assertEqual(event["kind"], "pair")
        self.assertEqual(event["presented"], [2, 1])
        self.assertEqual(event["positions"], [1, 2])
        self.assertEqual(event["slate"], page)
        self.assertEqual(self.chat("Prefer #2", expected=2)["type"], "context-sync")
        self.assertEqual(self.profile()["events"][-1], event)
        counts = self.profile()["preferred_categories"]
        self.chat("比较款式")
        self.chat("跳过")
        self.assertEqual(self.profile()["events"][-1]["kind"], "skip")
        self.assertEqual(self.profile()["preferred_categories"], counts)

    def test_image_action_is_atomic_and_stale_images_are_ignored(self):
        page = self.chat("backpacks")["agent"]["visible_ids"]

        def post(expected):
            return self.client.post(
                "/search-similar-product",
                json={"product_id": page[0], "expected_turn": expected},
                headers={"X-Session-Id": "one", "X-Memory-Key": KEY},
            ).json()

        self.assertEqual(post(0)["type"], "context-sync")
        before = self.profile()
        with patch.object(agent, "resolve_catalog_image_path", return_value="ref.jpg"):
            with patch.object(agent, "_visual_reference", side_effect=OSError):
                post(1)
            self.assertEqual(before, self.profile())
            with patch.object(agent, "_visual_reference", return_value=np.array([0.1, 0.2])):
                with patch.object(
                    agent, "retrieve_products", return_value=[agent.get_product_by_id(page[1])]
                ):
                    post(2)
                with patch.object(agent, "retrieve_products", return_value=[]):
                    post(3)
        events = self.profile()["events"]
        self.assertEqual(
            [e["kind"] for e in events], ["impression", "reference", "impression", "reference"]
        )
        self.assertEqual(events[1]["positions"], [1])
        self.assertEqual(events[1]["turn"], events[2]["turn"])


class TasteTests(unittest.TestCase):
    def setUp(self):
        self.catalog = retrieval.get_lexical_index().by_id
        self.cards = [p for p in self.catalog.values() if p["subcategory"] == "backpacks"]
        self.state = dialogue.Conversation(visible=tuple(self.cards))
        self.profile = personalization.default_profile()

    def test_bounded_export_safe_events_and_invalid_targets(self):
        for _ in range(shared_session.MAX_EVENTS + 4):
            personalization.log_event(self.profile, self.state, "impression")
        self.assertEqual(len(self.profile["events"]), shared_session.MAX_EVENTS)
        for indices in ((), (0,), (-1,), (50,), (1, 2)):
            with self.assertRaises((ValueError, ValidationError)):
                personalization.log_event(self.profile, self.state, "select", indices)
        with self.assertRaises(ValidationError):
            personalization.log_event(self.profile, replace(self.state, pair=(1, 3)), "pair", (2, 1))

    def test_time_cutoff_last_opinion_and_decay(self):
        for at, kind in [(1, "like"), (3, "dislike"), (4, "reference"), (5, "like")]:
            personalization.log_event(self.profile, self.state, kind, [1], at=at)
        rows = list(taste.history(self.profile, self.catalog, "backpacks", 4))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1], -1)
        self.assertFalse(list(taste.history(self.profile, self.catalog, "watches", 4)))
        latest = list(taste.history(self.profile, self.catalog, "backpacks", 5))
        self.assertEqual(latest[0][1], 1)
        idx = taste.FEATURES["negative"].index("rejected_id")
        fresh = taste.feature_matrix(self.cards, rows)
        old = taste.feature_matrix(self.cards, [(rows[0][0], -1, False, 14)])
        self.assertAlmostEqual(fresh[0, idx], 1, places=5)
        self.assertEqual(old[0, idx], 0.5)

    def test_category_order_and_guarded_image_head_are_invariant(self):
        watches = [p for p in self.catalog.values() if p["subcategory"] == "watches"]
        original = [*self.cards[:2], watches[0], *self.cards[2:], *watches[1:]]
        self.profile["saved"] = {"*": {"color": "red"}}
        ranked = taste.rerank(
            original, self.profile, self.catalog, mode="image", policy="profile", guarded=True
        )
        self.assertEqual(original[0], ranked[0])
        self.assertEqual([p["subcategory"] for p in ranked], [p["subcategory"] for p in original])
        self.assertEqual({p["id"] for p in ranked[:3]}, {p["id"] for p in original[:3]})
        self.assertCountEqual([p["id"] for p in ranked], [p["id"] for p in original])

    def test_non_discriminating_signals_preserve_base_order(self):
        x = taste.feature_matrix(self.cards, [])
        x[:, 1:] = 0.7
        for name in ("off", "profile", *taste.FEATURES):
            np.testing.assert_array_equal(taste.order(x, name), np.arange(len(x)))

    def test_mismatched_models_never_reach_native_loader(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(taste, "signature", return_value={"version": 1}),
            patch("backend.ltr.lightgbm") as native,
        ):
            folder = Path(directory)
            with self.assertRaisesRegex(ValueError, "make train-personalization"):
                taste.load_model(folder, "visual")
            data = b"unexpected"
            (folder / "visual.txt").write_bytes(data)
            for v, sha in [(1, "0" * 64), (2, hashlib.sha256(data).hexdigest())]:
                meta = {"signature": {"version": v}, "models": {"visual": sha}}
                (folder / "manifest.json").write_text(json.dumps(meta))
                with self.assertRaisesRegex(ValueError, "do not match"):
                    taste.load_model(folder, "visual")
            native.assert_not_called()

    def test_exact_rejection_beats_saved_color_and_browsing_until_revoked(self):
        self.profile.update(saved={"*": {"color": self.cards[0]["color"].lower()}}, _now=10)

        def sorted_ids():
            return [
                p["id"]
                for p in taste.rerank(self.cards, self.profile, self.catalog, mode="text", policy="profile")
            ]

        personalization.log_event(self.profile, self.state, "dislike", [1], at=5)
        personalization.log_event(self.profile, self.state, "reference", [1], at=7)
        self.assertEqual(sorted_ids()[-1], self.cards[0]["id"])
        personalization.log_event(self.profile, self.state, "select", [1], at=9)
        self.assertEqual(sorted_ids()[0], self.cards[0]["id"])
