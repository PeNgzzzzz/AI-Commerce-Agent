"""Small deterministic checks of planning, replay and measurement. No model or API key required."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from backend import dialogue, personalization
from backend.embeddings import load_catalog
from backend.planning import Planner, PlanRejected, ToolCall
from eval import agent_photos, planner_paraphrases, price_limits
from eval import planner_benchmark as bench
from eval import planner_report as report
from eval.decision_report import RESULTS
from eval.eval_agent import Expected, agent_client, preserves_bounds
from eval.planner_models import Meter, openai_provider, parse_qwen


def response(name, **arguments):
    return ToolCall(name, json.dumps(arguments), "call_1")


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_qwen_uses_one_function_and_native_schema_validation(self):
        text = '<tool_call>{"name":"search_products","arguments":{"query":"watches"}}</tool_call>'
        self.assertEqual(parse_qwen(text, "call_1"), response("search_products", query="watches"))
        for bad in (
            text + text,
            "answer " + text,
            text[:-1],
            "<tool_call>[]</tool_call>",
            text.replace('"search_products"', "5"),
            text.replace('{"query":"watches"}', "[]"),
        ):
            with self.subTest(bad=bad), self.assertRaises((ValueError, TypeError)):
                parse_qwen(bad, "call_2")
        unknown = text.replace('"query":', '"extra": true, "query":')
        planner = Planner("test", lambda *_: parse_qwen(unknown, "id"), fallback=False)
        with agent_client("lexical", planner=planner) as client, self.assertRaises(PlanRejected):
            client.post("/chat", json={"message": "watches"})

    def test_price_observations_replay_without_a_ranker_and_require_identical_prompts(self):
        path = self.dir / "prices.jsonl"
        rows = list(price_limits.check("lexical", path))
        self.assertEqual(price_limits.replay(path)[1], rows)
        raw = path.read_text(encoding="utf-8").splitlines()
        raw[1], raw[2] = raw[2], raw[1]
        path.write_text("\n".join(raw), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "prompt"):
            price_limits.replay(path)

    def test_category_report_needs_three_distinct_cards_for_a_relevant_page(self):
        name = "current-paraphrases.jsonl"
        raw = (RESULTS / name).read_text(encoding="utf-8").splitlines()
        row = json.loads(raw[1])
        ids = row["selective"]["ids"]
        path = self.dir / name
        for n in (1, 2):
            row["selective"]["ids"] = [ids[0]] * n
            raw[1] = json.dumps(row)
            path.write_text("\n".join(raw), encoding="utf-8")
            if n == 1:
                self.assertFalse(planner_paraphrases.replay(path)[1][0]["selective"]["three"])
            else:
                with self.assertRaisesRegex(ValueError, "ranked IDs"):
                    planner_paraphrases.replay(path)

    def test_rejected_second_step_never_commits_partial_results(self):
        for fallback in (False, True):
            provider = Mock(side_effect=[response("search_products", query="watches"), TimeoutError()])
            planner = Planner("test", provider, fallback=fallback)
            with agent_client("lexical", planner=planner) as client:

                def search():
                    return client.post(
                        "/chat",
                        headers={"X-Session-Id": "test"},
                        json={"message": "cheap watches and compare the first two"},
                    )

                if fallback:
                    r = search().json()
                    self.assertEqual(r["agent"]["fallback"], "planner")
                    self.assertEqual(r["agent"]["selected"], [1, 2])
                    self.assertEqual(dialogue.recall("test").turn, 1)
                else:
                    with self.assertRaises(PlanRejected):
                        search()
                    self.assertEqual(dialogue.recall("test").turn, 0)
                    self.assertEqual(
                        personalization.load_profile("test"), personalization.default_profile()
                    )
                self.assertEqual(provider.call_count, 2)

    def test_mandatory_consent_gate_and_chinese_search_rewrite(self):
        provider = Mock(side_effect=[response("search_products", query="蓝色背包")])
        with agent_client("lexical", planner=Planner("test", provider)) as client:

            def chat(text):
                return client.post(
                    "/chat", json={"message": text}, headers={"X-Session-Id": "session"}
                ).json()

            self.assertEqual(chat("找蓝色双肩包，预算不超过80美元")["agent"]["pending"], "relax_budget")
            self.assertEqual(chat("可以吗？")["agent"]["pending"], "relax_budget")
            self.assertEqual(chat("我不同意取消预算")["agent"]["filters"]["max_price"], 80)
            provider.assert_called_once()
        provider.side_effect = [response("search_products", query="黑色双肩包"), response("finish")]
        with agent_client("lexical", planner=Planner("test", provider)) as client:
            r = client.post("/chat", json={"message": "找黑色双肩包"}).json()
            self.assertTrue(r["products"])
            self.assertIsNone(r["agent"]["fallback"])

    def test_meter_tracks_bad_output_and_budget_even_on_errors(self):
        def malformed(messages, tools, usage):
            usage.update(input_tokens=100, output_tokens=5, cached_tokens=20)
            raise ValueError("bad format")

        meter = Meter(malformed, max_calls=1)
        with self.assertRaises(ValueError):
            meter([{"role": "user"}], [])
        with self.assertRaisesRegex(RuntimeError, "limit"):
            meter([{"role": "user"}], [])
        self.assertEqual(len(meter.calls), 1)
        self.assertEqual(meter.calls[0]["error"], "invalid_output")
        self.assertAlmostEqual(report.cost_usd(meter.calls, [1, 0.5, 4]), 0.00011)
        self.assertIsNone(report.cost_usd(meter.calls, None))
        self.assertIsNone(report.cost_usd([{"error": "provider"}], [1, 0.5, 4]))

    def test_openai_usage_and_fatal_status_do_not_expose_requests(self):
        client = Mock()
        create = client.with_options.return_value.chat.completions.create
        create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(tool_calls=[]))],
            usage=SimpleNamespace(
                prompt_tokens=11,
                completion_tokens=7,
                prompt_tokens_details=SimpleNamespace(cached_tokens=3),
            ),
        )
        meter = Meter(openai_provider(client), max_calls=2)
        with self.assertRaises(ValueError):
            meter([{"role": "user", "content": "private"}], [])
        self.assertEqual(meter.calls[0]["cached_tokens"], 3)
        self.assertEqual(meter.calls[0]["output_tokens"], 7)
        self.assertNotIn("private", json.dumps(meter.calls))
        exc = OSError("private")
        exc.status_code = 401
        create.side_effect = exc
        with self.assertRaisesRegex(RuntimeError, "401"):
            meter([{"role": "user"}], [])
        self.assertEqual(meter.calls[1]["error"], "provider")
        self.assertNotIn("private", json.dumps(meter.calls))

    def test_full_dialogue_denominator_includes_rejection_and_replay_detects_truncation(self):
        file = self.dir / "sample.jsonl"
        meta = {
            "provider": "qwen",
            "profile": "lexical",
            "limit": 1,
            "inputs": bench.fingerprint(),
            "max_calls": 10,
        }
        episodes = bench.scenarios("lexical", 1)
        meter = Meter(lambda *_: response("compare_products", positions=[1, 2]), 10)
        records = [meta]
        for policy in bench.POLICIES:
            records.extend(bench.run_arm(policy, "lexical", episodes, meter))
        file.write_text("\n".join(map(json.dumps, records)))
        _, _, _, rows = report.replay(file)
        self.assertEqual(
            [report.completed([r for r in rows if r["policy"] == policy]) for policy in bench.POLICIES],
            [1, 0, 1],
        )
        model = [r for r in rows if r["policy"] == "model"]
        self.assertEqual(len(model), 1)
        self.assertTrue(model[0]["rejected"])
        self.assertFalse(model[0]["calls"][0]["correct"])
        self.assertEqual(sum(r["fallback"] for r in rows), 1)
        file.write_text("\n".join(map(json.dumps, records[:-1])))
        with self.assertRaisesRegex(ValueError, "Missing"):
            report.replay(file)

    def test_bounds_distinguish_a_stricter_filter_from_a_relaxation(self):
        limit = {"min_price": 40, "min_inclusive": True, "max_price": 80, "max_inclusive": False}
        self.assertTrue(preserves_bounds(limit, limit))
        self.assertTrue(preserves_bounds({**limit, "min_price": 41, "max_price": 76}, limit))
        self.assertFalse(preserves_bounds({"min_price": 40}, limit))
        self.assertFalse(preserves_bounds({**limit, "max_inclusive": True}, limit))
        self.assertFalse(preserves_bounds({**limit, "max_price": 81}, limit))
        self.assertFalse(preserves_bounds({**limit, "min_price": 39}, limit))

    def test_invalid_measurements_are_not_replayable(self):
        row = {
            "after_search": False,
            "name": "finish",
            "ms": 10,
            "input_tokens": 10,
            "output_tokens": 5,
            "cached_tokens": 1,
        }
        for change in (
            {"ms": -1},
            {"ms": float("nan")},
            {"after_search": True},
            {"input_tokens": 0},
            {"cached_tokens": -1},
            {"error": "provider"},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                report.validate_calls([{**row, **change}], "model", False)
        first = {**row, "name": "search_products"}
        after = {**row, "after_search": True}
        report.validate_calls([first, after], "hybrid", False)
        with self.assertRaises(ValueError):
            report.validate_calls([first, after], "selective", False)
        with self.assertRaises(ValueError):
            report.validate_calls([], "selective", True)

    def test_new_suites_have_distinct_dialogues_and_explicit_model_arms(self):
        seen = set()
        for name in report.SUITES:
            cases = bench.scenarios("ltr-guarded", None, name)
            prompts = {tuple((t.get("say"), t.get("photo")) for t in case["turns"]) for case in cases}
            self.assertFalse(seen & prompts)
            seen.update(prompts)
        self.assertEqual(report.policies_for({"provider": "local"}), ("local",))
        self.assertEqual(report.policies_for({"provider": "qwen"}), bench.POLICIES)
        self.assertEqual(
            report.policies_for({"provider": "qwen", "selective": True}), (*bench.POLICIES, "selective")
        )

    def test_audit_does_not_reuse_complete_development_dialogues(self):
        standard = bench.scenarios("ltr-guarded", None)
        audit = bench.scenarios("ltr-guarded", None, "audit")
        self.assertNotEqual(bench.fingerprint(), bench.fingerprint("audit"))
        self.assertTrue(audit and standard)
        self.assertTrue({r["id"] for r in standard}.isdisjoint(r["id"] for r in audit))

        def prompts(rows):
            return {tuple((t.get("say"), t.get("photo")) for t in r["turns"]) for r in rows}

        self.assertTrue(prompts(standard).isdisjoint(prompts(audit)))

    def test_explicit_shopping_dialogues_offline(self):
        cases = [d for d in bench.scenarios("lexical", None) if not any("require" in c for c in d["turns"])]
        self.assertTrue(cases)
        catalog = {p["id"]: p for p in load_catalog()}
        for episode in cases:
            expected = Expected()
            for row, turn in zip(
                bench.run_arm("local", "lexical", [episode], None), episode["turns"], strict=True
            ):
                result = expected.score(turn, row["response"], catalog)
                self.assertTrue(all(result["checks"].values()), (episode["id"], row["turn"], result))

    def test_photo_replay_counts_wrong_categories_separately_and_rejects_unpaired_edits(self):
        catalog, queries = agent_photos.cases()
        key = "laptop_bag.change-color"
        queries = {key: queries[key]}
        card = {"tool": "refine_search", "ids": ["36909"], "visual": True}
        rows = [
            {"ranker": p, "id": key, **{variant: card for variant in agent_photos.prompts(queries[key])}}
            for p in agent_photos.RANKERS
        ]
        path = self.dir / "photos.jsonl"
        agent_photos.write_records(path, queries, rows)
        records = agent_photos.read_records(path, queries)
        score = agent_photos.score(records, catalog, queries)["rules", "follow"]
        self.assertEqual((score["other"], score["violations"], score["hit"]), (1, 0, 0))
        del rows[0]["follow"]
        agent_photos.write_records(path, queries, rows)
        with self.assertRaisesRegex(ValueError, "Unpaired"):
            agent_photos.read_records(path, queries)
