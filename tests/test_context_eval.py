"""The grading oracle must detect invalid hand-offs even when the final choice is right."""

import json
import os
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import numpy as np

from backend.constraints import CatalogVocabulary, Constraints
from backend.context_policy import CHECKPOINT, Context
from backend.embeddings import load_catalog
from backend.qwen_policy import WEIGHTS
from eval.context_policy_report import (
    ProgramExpected,
    check_intervention,
    checkpoints,
    contrasts,
    grouped_delta,
)
from eval.context_protocol import (
    CONTINUITY,
    FOLLOWUP,
    GROUNDING,
    HANDOFF,
    INITIAL,
    PLANNING,
    RETENTION,
    STUDIES,
    TOPICS,
    normalized,
    topic_groups,
    validate,
)
from eval.context_study import context_digest, read, write
from eval.dataset import load_queries
from eval.generalization import expand, sha
from eval.generalization_report import Episode
from eval.planning_ablation import MASK, validate_mask
from eval.planning_combinations import trace
from eval.policy_ablation import digest as prompt_hash
from eval.policy_ablation import stimulus
from eval.topic_routing import RoutingExpected
from scripts import check_topic_triples as triples
from scripts.inspect_planner import (
    inspect_episode,
    stages,
    summary,
    training_pairs,
    transitions,
)
from scripts.rebuild_context import inventory


@unittest.skipUnless(os.getenv("RUN_QWEN_INTEGRATION"), "requires local model dependencies")
class ReadoutTests(unittest.TestCase):
    def test_binding_scores_follow_the_named_span_and_ignore_padding(self):
        import torch

        from backend.context_policy import span_network

        torch.manual_seed(51)
        model = span_network(8).eval()
        tokens = torch.randint(-100, 100, (1, 20, 8), dtype=torch.int8)
        lengths = torch.tensor([14])
        spans = torch.tensor([[[1, 1], [5, 6], [10, 12]]])
        with torch.inference_mode():
            scores = model(tokens, lengths, spans)
            visible, attention = model(tokens, lengths, spans, with_attention=True)
            torch.testing.assert_close(scores, visible)
            torch.testing.assert_close(attention.sum(1), torch.ones(1))
            self.assertTrue((attention[:, 14:] == 0).all())
            new_order = [2, 0, 1]
            reordered = model(tokens, lengths, spans[:, new_order])
            torch.testing.assert_close(scores[:, new_order], reordered)
            tokens[:, 14:] = -110
            torch.testing.assert_close(model(tokens, lengths, spans), scores)
            self.assertGreater(float(scores[0].std()), 0)

    def test_shared_features_are_not_scaled_in_place_between_seeds(self):
        from contextlib import redirect_stdout

        from eval.context_examples import Turn
        from eval.train_context import fit

        examples = [Turn("list", "1", "current", "details"), Turn("list", "2", "current", "compare")]
        vectors = np.arange(8, dtype=np.float32).reshape(2, 4)
        original = vectors.copy()
        facts = np.zeros((2, 3), dtype=np.float32)
        tokens = np.ones((2, 5), dtype=np.int8)
        with redirect_stdout(None):
            fit(examples, facts, vectors, tokens, np.array([0, 1]), np.array([1, 1]), epochs=1)
        np.testing.assert_array_equal(vectors, original)

    def test_members_share_labels_and_average_logits_before_decoding(self):
        from backend.context_policy import (
            INTENT_OUTPUTS,
            OUTPUTS,
            ROLE_OUTPUTS,
            VERSION,
            ContextReadout,
            network,
        )
        from eval.train_context import combine

        shape = (4, 3, 2 * len(OUTPUTS), 5)
        params = {k: np.zeros(tuple(v.shape)) for k, v in network(*shape).state_dict().items()}
        params.update(base="sample", shape=shape, scale=1, version=VERSION)
        params.update({k: ["a", "b"] for k in OUTPUTS})
        models = [
            {**params, "seed": i, "predict.1.bias": np.tile(scores, len(OUTPUTS))}
            for i, scores in enumerate(((1, 2), (9, 3), (0, 4)))
        ]
        with self.assertRaisesRegex(ValueError, "Repeated"):
            combine([models[0], models[0]])
        with self.assertRaisesRegex(ValueError, "label order"):
            combine([models[0], {**models[1], "target": ["b", "a"]}])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tiny.npz"
            checkpoint = combine(models)
            np.savez(path, **checkpoint)
            with self.assertRaisesRegex(ValueError, "category role"):
                ContextReadout("sample", path)
            for prefix, outputs in (("roles", ROLE_OUTPUTS), ("intent", INTENT_OUTPUTS)):
                aux_shape = (shape[0], 8, sum(map(len, outputs.values())), shape[-1])
                params = {k: np.zeros(tuple(v.shape)) for k, v in network(*aux_shape).state_dict().items()}
                if prefix == "intent":
                    params = {k: np.stack([v] * len(models)) for k, v in params.items()}
                    params["seeds"] = checkpoint["seeds"]
                params.update(shape=aux_shape, base="sample", scale=1, version=VERSION, **outputs)
                checkpoint.update({prefix + "." + k: v for k, v in params.items()})
                np.savez(path, **checkpoint)
                if prefix == "roles":
                    with self.assertRaisesRegex(ValueError, "category intent"):
                        ContextReadout("sample", path)
            model = ContextReadout("sample", path)
            scores = model.predict(
                np.zeros((1, 4), np.float32),
                np.zeros((1, 3), np.float32),
                np.zeros((1, 2, 5), np.int8),
                np.array([2]),
            )
            for name in OUTPUTS:
                np.testing.assert_allclose(scores[name], [[10 / 3, 3]])
            for key, value in (
                ("roles.scale", 2),
                ("roles.source", ["saved", "saved"]),
                ("roles.base", "other"),
                ("intent.action", ["redirect", "recall"]),
                ("intent.independent", ["yes", "no"]),
                ("intent.binding", ["first_recall", "last_redirect"]),
                ("intent.anchor", ["task", "other", "card"]),
                ("span.actions", ["redirect", "recall"]),
                ("owner.actions", ["current", "saved"]),
                ("intent.history", ["previous", "fourth", "page"]),
                ("intent.shape", [4, 7, 7, 5]),
                ("intent.seeds", [2, 1, 0]),
            ):
                np.savez(path, **{**checkpoint, key: value})
                with self.assertRaisesRegex(ValueError, "category"):
                    ContextReadout("sample", path)
            checkpoint["queries"] = checkpoint["queries"][:1]
            np.savez(path, **checkpoint)
            with self.assertRaisesRegex(ValueError, "Inconsistent"):
                ContextReadout("sample", path)


class StudyChecks(unittest.TestCase):
    def test_four_way_comparison_needs_identical_histories_and_distinct_labels(self):
        from eval.filter_study import TASKS, check_group
        from eval.policy_examples import catalog

        labels = {k: {"en": en, "zh": zh} for k, en, zh, *_ in catalog()}
        rows = load_queries(TASKS)
        self.assertEqual(len(rows), 96)
        for offset in range(0, len(rows), 4):
            check_group(rows[offset : offset + 4], labels)
        sample = rows[:4]
        changed = deepcopy(sample)
        changed[2]["setup"][0]["en"] = "An unrelated history"
        with self.assertRaisesRegex(ValueError, "Unmatched histories"):
            check_group(changed, labels)
        changed = deepcopy(sample)
        changed[0]["probe"]["filters"] = sample[1]["probe"]["filters"]
        with self.assertRaisesRegex(ValueError, "transfer"):
            check_group(changed, labels)
        changed = deepcopy(sample)
        changed[3]["order"] = list(reversed(changed[3]["order"]))
        with self.assertRaisesRegex(ValueError, "order"):
            check_group(changed, labels)
        changed = deepcopy(sample)
        changed[2]["probe"]["tools"] += " compare_products"
        with self.assertRaisesRegex(ValueError, "same operations"):
            check_group(changed, labels)

    def test_ending_check_requires_complete_groups_and_equal_prefix_responses(self):
        from eval.filter_study import all_endings

        example = Episode({}, [{"response": {}, "passed": True}, {"response": {}, "passed": True}])
        rows = [deepcopy(example) for _ in range(384)]
        self.assertEqual(all_endings(rows), "96/96")
        rows[4].rows[-1]["passed"] = False
        self.assertEqual(all_endings(rows), "95/96")
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            all_endings(rows[:-1])
        rows[8].rows[0]["response"] = {"different": True}
        with self.assertRaisesRegex(ValueError, "Unmatched"):
            all_endings(rows)

    def test_source_decisions_can_refine_both_full_and_partial_searches(self):
        from backend.context_policy import TRANSFER_SLOTS, resolve_source

        for primary, source, expected in (
            ("recall", "saved", "carry_budget_color"),
            ("recall", "current", "carry_stock"),
            ("carry_stock", "recall", "recall"),
            ("carry_stock", "saved", "carry_budget_color"),
            ("carry_stock", "current", "carry_stock"),
        ):
            with self.subTest(primary=primary, source=source):
                scores = {"treatment": {"literal": 1.0, "carry_stock": 2.0, "recall": 0.0, primary: 4.0}}
                roles = {
                    "source": {"current": 0, "saved": 0, "recall": 0, source: 5},
                    **{
                        "keep_" + slot: {"yes": 2 if slot in ("budget", "color") else 0, "no": 1}
                        for slot in TRANSFER_SLOTS
                    },
                }
                self.assertEqual(resolve_source(scores, primary, roles), expected)
                self.assertEqual(scores["treatment"][expected], 4.0)
                self.assertEqual(scores["treatment"]["literal"], 1.0)
                self.assertEqual(max(scores["source"], key=scores["source"].get), source)

    def test_recall_and_interruption_follow_predictions_even_with_identical_history(self):
        from backend.context_policy import resolve_named_search

        roles = {"source": {"current": -1, "recall": 4, "saved": -2}}
        for saved in (False, True):
            for yes, action in ((-1, "recall"), (1, "redirect")):
                outputs = {"treatment": {"literal": 0, "recall": 7, "redirect": 1}}
                intent = {"source": roles["source"], "independent": {"yes": yes, "no": 0}}
                self.assertEqual(
                    resolve_named_search(outputs, "recall", roles, intent, saved=saved), action
                )
                self.assertEqual(outputs["treatment"][action], 7)
                self.assertEqual("source" in outputs, action == "recall")

    def test_source_and_position_heads_are_disjoint_even_when_the_topic_is_saved(self):
        from backend.constraints import CatalogVocabulary
        from backend.context_policy import role_evidence
        from backend.shopping_language import Request

        vocabulary = CatalogVocabulary(load_catalog())
        context = Context(mode="list", size=3, topics=(("watches", "", ""),))
        for types, treatment, expected in (
            ("watches", "recall", [0, 0, 0, 1, 0, 0, 1, 1]),
            ("wallets", "carry_color", [0, 0, 0, 0, 0, 0, 1, 1]),
            ("wallets watches", "carry_color", None),
            ("wallets watches jeans", "carry_color", None),
            ("wallets watches jeans", "recall", [0, 0, 0, 0, 1, 0, 1, 0]),
            ("wallets", "redirect", None),
            ("watches", "literal", None),
        ):
            req = Request.parse(types, vocabulary, 3, interpret=False)
            evidence = role_evidence(context, req, vocabulary, treatment)
            self.assertEqual(evidence.tolist() if evidence is not None else None, expected)

    def test_lexical_audit_masks_slots_but_preserves_different_requests(self):
        from backend.constraints import CatalogVocabulary
        from backend.shopping_language import normalize
        from scripts.inspect_planner import phrase_form

        vocab = CatalogVocabulary(load_catalog())

        def form(text):
            return phrase_form(vocab, normalize(text))

        self.assertEqual(form("Blue wallets below $74"), form("Black jackets below $103"))
        self.assertEqual(form("看看黑色皮带，低于80美元"), form("看看白色手套，低于95美元"))
        self.assertNotEqual(form("Compare the black shoes"), form("Find the black shoes"))
        self.assertNotEqual(form("只保留预算"), form("只保留颜色"))

    def test_pair_overlap_separates_earlier_directions_from_training_co_mentions(self):
        from eval.policy_examples import Sample

        def category(name):
            return {"filters": {"subcategories": [name]}}

        task = {"setup": [category("belts"), {}, category("wallets")], "probe": category("belts")}
        belts, wallets = frozenset({"belts"}), frozenset({"wallets"})
        self.assertEqual(transitions(task), {(belts, wallets), (wallets, belts)})
        row = Sample("list", "不要钱包，搜皮带", "new", "list")
        ctx = Context(topics=(("watches", "", ""),))
        text, active, history = training_pairs([("group", [(row, ctx)])])
        self.assertEqual(text, {("belts", "wallets")})
        self.assertEqual(active, text)
        self.assertEqual(history - text, {("belts", "watches"), ("wallets", "watches")})

    def test_paired_transition_scores_require_both_prefixes_to_pass(self):
        categories = ["shirts", "belts", "belts", "shirts", "shirts"]

        def episode(name, valid):
            turns = [{"filters": {"subcategories": [k]}} for k in categories]
            return Episode({"id": name, "turns": turns}, [{"passed": bool(ok)} for ok in valid])

        older = [episode("a", [1, 0, 1, 1, 1]), episode("b", [1, 1, 1, 0, 1])]
        newer = [episode("a", [1, 1, 1, 1, 1]), episode("b", [1, 1, 1, 1, 1])]
        self.assertEqual(
            checkpoints(older, newer),
            [
                ["First category change", 2, 2, "1/2", "2/2"],
                ["First return", 2, 1, "0/1", "1/1"],
                ["Last turn of 5+ turns", 2, 0, "0/0", "0/0"],
            ],
        )

    def test_routing_rejects_bad_totals_order_inventory_and_mislabeled_cards(self):
        case = {
            "items": ["wallets", "belts"],
            "total_cap": 80,
            "tools": "plan_bundle search_candidates optimize_bundle",
            "filters": {},
        }
        catalog = {
            str(i): {
                "id": str(i),
                "name": article,
                "price": 30 + 20 * i,
                "rating": 4,
                "color": "brown",
                "subcategory": article,
                "inventory_status": "in_stock",
            }
            for i, article in enumerate(case["items"])
        }
        agent = {
            "visible_ids": list(catalog),
            "pending": None,
            "visual": False,
            "filters": {},
            "steps": [{"name": action, "status": "ok"} for action in case["tools"].split()],
        }
        result = {"agent": agent, "products": list(catalog.values())}

        def checks(turn=case, response=result):
            return RoutingExpected().score(turn, response, catalog)["checks"]

        self.assertTrue(all(checks().values()))
        self.assertFalse(checks({**case, "total_cap": 79})["basket"])
        self.assertFalse(checks({**case, "items": list(reversed(case["items"]))})["basket"])
        altered = deepcopy(result)
        altered["products"][0]["price"] = 9
        self.assertFalse(checks(response=altered)["cards"])
        altered = deepcopy(result)
        altered["agent"]["visible_ids"].reverse()
        self.assertFalse(checks(response=altered)["context"])
        catalog["1"]["inventory_status"] = "out_of_stock"
        self.assertFalse(checks()["basket"])

    def test_topic_groups_are_independent_of_responses_and_only_count_disjoint_types(self):
        def request(*names):
            return {"filters": {"subcategories": list(names)}}

        original = request("belts")
        setup = [original, {}, request("belts", "wallets"), {}, {}]
        self.assertEqual(set(topic_groups(setup)), {"5+ turns", "5+ turns within one category"})
        setup.extend([request("jackets"), original])
        self.assertEqual(
            set(topic_groups(setup)),
            {
                "5+ turns",
                "7+ turns",
                "Category change",
                "Return to a category",
                "5+ turns and category change",
            },
        )
        self.assertIn("12+ turns", set(topic_groups([*setup, *[{}] * 5])))

    def test_session_breakdown_counts_requested_steps_even_if_execution_stopped(self):
        episodes = []
        for history in ([], [{"tools": "search_products"}]):
            for tools in ("show_more", "compare_products choose_product"):
                turns = [*history, {"tools": tools}]
                rows = [{"passed": True} for _ in history] + [{"passed": " " not in tools}]
                episodes.append(Episode({"turns": turns}, rows))
        self.assertEqual(summary(episodes).split(), ["1/1", "0/1", "1/1", "0/1", "2/4"])

    def test_setup_errors_are_not_counted_as_new_final_step_misses(self):
        case = {"turns": [{}, {}]}
        ok = {"passed": True, "checks": {"tool_sequence": True}}
        order = {"passed": False, "checks": {"tool_sequence": False}}
        other = {"passed": False, "checks": {"tool_sequence": True, "decision": False}}
        records = [[order], [other, order], [ok, order], [ok, other], [ok, ok]]
        self.assertEqual(stages([Episode(case, rows) for rows in records]), (2, 1, 1, 1))

    def test_unseen_programs_distinguish_arguments_from_new_order_and_surface_changes(self):
        original = {
            "setup": [{"tools": "search_products", "filters": {"max_price": 75}}],
            "probe": {"tools": "choose_product", "priority": "price", "among": [1, 3]},
        }
        changed = deepcopy(original)
        changed["setup"][0].update(en="Something else.", filters={"max_price": 85})
        self.assertEqual(trace(original), trace(changed))
        changed["probe"]["among"].reverse()
        self.assertNotEqual(trace(original), trace(changed))
        self.assertEqual(trace(original, tools_only=True), trace(changed, tools_only=True))
        changed["probe"]["tools"] = "compare_products choose_product"
        self.assertNotEqual(trace(original, tools_only=True), trace(changed, tools_only=True))

    def test_bundled_context_model_uses_the_declared_curriculum(self):
        from eval.interruption_protocol import PROTOCOL

        protocol = json.loads(PROTOCOL.read_text())
        parent = PROTOCOL.parent / "versions" / CHECKPOINT.name
        self.assertEqual(sha(parent), protocol["context_sha256"])
        archived = RETENTION.archive / "versions" / CHECKPOINT.name
        self.assertEqual(sha(archived), json.loads(RETENTION.protocol.read_text())["context_sha256"])
        training = inventory()
        with np.load(CHECKPOINT, allow_pickle=False) as checkpoint:
            self.assertEqual(checkpoint["span.parent"].item(), sha(parent))
            self.assertEqual(checkpoint["span.seeds"].tolist(), protocol["readout_seeds"])
            self.assertEqual(checkpoint["span.examples"].item(), 28704)
            self.assertEqual(checkpoint["owner.examples"].item(), 34136)
            self.assertEqual(checkpoint["owner.seeds"].tolist(), protocol["readout_seeds"])
            self.assertEqual(
                checkpoint["owner.actions"].tolist(), ["current", "saved", "recall", "literal"]
            )
            with np.load(parent, allow_pickle=False) as original:
                for field in original.files:
                    np.testing.assert_array_equal(checkpoint[field], original[field])
            self.assertEqual(checkpoint["base"].item(), sha(WEIGHTS))
            self.assertEqual(checkpoint["training_sha256"].item(), training["main"]["digest"])
            self.assertEqual(checkpoint["examples"].item(), training["main"]["count"])
            self.assertTrue(
                {"reuse", "switch", "resume", "original", "bundle"} <= set(checkpoint["goal"].tolist())
            )
            self.assertEqual(set(checkpoint["target"].tolist()), {"first", "middle", "last"})
            for slot in ("budget", "color", "stock", "brand"):
                self.assertEqual(set(checkpoint["keep_" + slot].tolist()), {"yes", "no"})
            self.assertEqual(checkpoint["seeds"].tolist(), protocol["readout_seeds"])
            self.assertEqual(tuple(checkpoint["queries"].shape), (3, 77, 256))
            self.assertEqual(tuple(checkpoint["roles.queries"].shape), (8, 256))
            self.assertEqual(checkpoint["roles.training_sha256"].item(), training["roles"]["digest"])
            self.assertEqual(checkpoint["intent.training_sha256"].item(), training["intent"]["digest"])
            self.assertEqual(checkpoint["intent.examples"].item(), training["intent"]["count"])
            self.assertEqual(checkpoint["intent.seeds"].tolist(), protocol["readout_seeds"])
            self.assertEqual(tuple(checkpoint["intent.queries"].shape), (3, 8, 256))
            self.assertEqual(checkpoint["roles.examples"].item(), training["roles"]["count"])
            with np.load(archived, allow_pickle=False) as previous:
                for k in previous.files:
                    if k != "version":
                        np.testing.assert_array_equal(previous[k], checkpoint[k])
        train = set(training["messages"])
        probes = self.messages(RETENTION)
        self.assertFalse(probes & train)
        for previous in STUDIES[:-1]:
            self.assertFalse(probes & self.messages(previous))

    @staticmethod
    def messages(study):
        return {
            normalized(t["say"])
            for case in expand(load_queries(study.tasks))
            for t in case["turns"]
            if "say" in t
        }

    def test_held_out_pairs_require_two_distinct_histories_and_identical_endings(self):
        tasks = load_queries(FOLLOWUP.tasks)
        probes = [t for t in tasks if "contrast" in t]
        first = probes[0]
        second = next(t for t in probes[1:] if t["contrast"] == first["contrast"])
        second["probe"]["zh"][0] += "。"
        with self.assertRaisesRegex(ValueError, "identical wording"):
            validate(tasks, study=FOLLOWUP)
        second["probe"]["zh"][0] = first["probe"]["zh"][0]
        second["setup"] = first["setup"]
        with self.assertRaisesRegex(ValueError, "distinct histories"):
            validate(tasks, study=FOLLOWUP)

    def test_dropping_one_history_cannot_shrink_the_denominator(self):
        for study in STUDIES:
            cases = expand(load_queries(study.tasks))
            sample = [Episode(c, []) for c in cases if c["family"] == "contrast"]
            pairs = contrasts(sample, study.tasks)
            self.assertEqual(len(pairs), 48)
            with self.assertRaisesRegex(ValueError, "Unpaired histories"):
                contrasts(sample[:-1], study.tasks)

    def test_mixed_goal_sizes_preserve_the_session_denominator(self):
        tasks = load_queries(FOLLOWUP.tasks)
        ordinary = next(t for t in tasks if "contrast" not in t)
        pair = [t for t in tasks if "contrast" in t][:2]
        cases = expand([ordinary, *pair])
        baseline = [Episode(case, [{"passed": False}]) for case in cases]
        after = [Episode(case, [{"passed": case["task"] == ordinary["id"]}]) for case in cases]
        # Four gains in twelve sessions, with two clusters of unequal size.
        self.assertEqual(grouped_delta(baseline, after, FOLLOWUP.tasks)[:5], [0, 4, 0, 8, "+33.3"])
        with self.assertRaisesRegex(ValueError, "Different sessions"):
            grouped_delta(baseline, after[::-1], FOLLOWUP.tasks)

    def test_archived_replays_keep_the_two_directions_separate(self):
        for earlier, later, arm in (
            (INITIAL, FOLLOWUP, "first-context"),
            (FOLLOWUP, PLANNING, "second-context"),
            (PLANNING, HANDOFF, "third-context"),
            (HANDOFF, GROUNDING, "fourth-context"),
            (GROUNDING, CONTINUITY, "fifth-context"),
            (CONTINUITY, TOPICS, "sixth-context"),
            (TOPICS, RETENTION, "seventh-context"),
        ):
            with self.subTest(arm=arm):
                previous = json.loads(earlier.protocol.read_text())
                current = json.loads(later.protocol.read_text())
                for folder, policy, tasks in (
                    (later.archive, previous, current),
                    (later.archive / "regression", current, previous),
                ):
                    header = read(folder, arm)[0]
                    self.assertEqual(header["planner_sha256"], policy["planner_sha256"])
                    self.assertEqual(header["task_sha256"], tasks["task_sha256"])


class NovelTripleChecks(unittest.TestCase):
    def test_cooccurrence_is_per_training_row_and_includes_saved_families(self):
        from eval.context_examples import Turn
        from scripts.inspect_roles import combinations_seen, training_groups

        query = Turn("list", "Show wallets", "new", "list")
        before = Context(filters=Constraints(subcategories=frozenset({"jeans"})))
        separate = Context(topics=(("bags", "", ""),))
        combined = Context(filters=before.filters, topics=separate.topics)
        vocab = CatalogVocabulary(load_catalog())

        def coverage(*states):
            groups = training_groups([("test", [(query, state) for state in states])], vocab)
            return [("backpacks", "jeans", "wallets") in combinations_seen(g, 3) for g in groups]

        self.assertEqual(coverage(before, separate), [False, False, False])
        self.assertEqual(coverage(combined), [False, False, True])

    def setUp(self):
        self.protocol = json.loads(triples.PROTOCOL.read_text())
        self.cases = load_queries(triples.TASKS)
        # Isolate the structure checks from the full curriculum audit in make verify-context.
        self.enterContext(patch.object(triples.base, "prior", return_value=(set(), set())))
        self.enterContext(
            patch.object(
                triples, "load_queries", lambda p: self.cases if p == triples.TASKS else load_queries(p)
            )
        )

    def test_long_and_short_scenarios_must_preserve_the_exact_request(self):
        self.assertEqual(triples.validate(self.protocol)["turns"], self.protocol["turns"])
        self.cases[2]["probe"]["zh"][0] += "。"
        with self.assertRaisesRegex(ValueError, "Unmatched histories"):
            triples.validate(self.protocol)

    def test_cannot_remove_budget_protection_from_a_detour(self):
        for task in self.cases[2:4]:
            task["setup"][1].pop("protect")
        with self.assertRaisesRegex(ValueError, "Price protection"):
            triples.validate(self.protocol)


class InterruptionChecks(unittest.TestCase):
    def test_mask_keeps_chinese_time_and_word_order_but_ignores_product_attributes(self):
        from eval.interruption_protocol import wording_mask

        vocab = CatalogVocabulary(load_catalog())
        mask = wording_mask(vocab, {})
        self.assertEqual(mask("一会再看红色手套，先找凉鞋"), mask("一会再看蓝色手表，先找毛衣"))
        self.assertNotEqual(mask("再看手套，毛衣先放着"), mask("手套先放着，再看毛衣"))
        self.assertNotEqual(mask("只用当前页的预算找手套"), mask("只用它之前的预算找手套"))
        raw = "手套控制在40美元，凉鞋先放着"
        self.assertEqual(mask(raw), mask(normalized(raw)))
        self.assertEqual(mask(raw), mask("手表控制在128美元，皮带先放着"))

    def test_pre_audit_reservation_protects_the_draw_and_both_sets_of_inputs(self):
        from eval import interruption_protocol as protocol

        p = json.loads(protocol.INTERRUPTIONS.protocol.read_text())
        protocol.reservation_checks(p)
        for key in ("main", "prices"):
            altered = deepcopy(p)
            altered["audit_revision"][key] = "changed"
            with self.assertRaisesRegex(ValueError, "pre-audit"):
                protocol.reservation_checks(altered)
        for key in ("planner_sha256", "scorer_sha256", "triples", "price_pairs"):
            altered = deepcopy(p)
            altered[key] = "changed"
            with self.assertRaisesRegex(ValueError, "frozen"):
                protocol.reservation_checks(altered)

    def test_rebuild_check_ignores_file_order_only(self):
        from scripts.check_intent_rebuild import check_arrays

        with tempfile.TemporaryDirectory() as folder:
            ref, new = Path(folder) / "ref.npz", Path(folder) / "new.npz"
            np.savez_compressed(ref, first=[1, 2], second=[3])
            np.savez_compressed(new, second=[3], first=[1, 2])
            self.assertEqual(check_arrays(ref, new), 2)
            with self.assertRaisesRegex(ValueError, "separate"):
                check_arrays(ref, ref)
            for wrong in ([1, 3], [1.0, 2.0], [[1, 2]]):
                np.savez_compressed(new, second=[3], first=wrong)
                with self.assertRaisesRegex(ValueError, "first"):
                    check_arrays(ref, new)
            np.savez_compressed(new, first=[1, 2])
            with self.assertRaisesRegex(ValueError, "keys"):
                check_arrays(ref, new)

    def test_reserved_target_and_unchanged_ending_are_required(self):
        from eval import interruption_protocol as protocol

        sample = json.loads(protocol.PROTOCOL.read_text())
        labels = {k: (en, zh) for k, en, zh, *_ in protocol.catalog()}
        group = load_queries(protocol.TASKS)[:4]
        names = sample["triples"][0]
        protocol.check_group(group, names, 0, labels)
        bad_return = deepcopy(group)
        for item in bad_return[::2]:
            item["probe"]["filters"] = item["setup"][0]["filters"]
        with self.assertRaisesRegex(ValueError, "fourth"):
            protocol.check_group(bad_return, names, 0, labels)
        altered = deepcopy(group)
        altered[-1]["probe"]["en"][1] += " Please."
        with self.assertRaisesRegex(ValueError, "identical"):
            protocol.check_group(altered, names, 0, labels)
        for row in group[2:]:
            distraction = next(t for t in row["setup"][2:-1] if "filters" in t)
            distraction["filters"]["subcategories"] = [names[0]]
        with self.assertRaisesRegex(ValueError, "fourth"):
            protocol.check_group(group, names, 0, labels)

    def test_executor_repair_cannot_change_the_checkpoint_or_held_out_tasks(self):
        from eval.interruption_study import PROTOCOL, check_repair

        original = json.loads(PROTOCOL.read_text())
        self.assertEqual(check_repair(original), original["repair"])
        for label in ("task", "price", "rank", "distance", "scorer", "context"):
            key = label + "_sha256"
            with self.subTest(label=label), self.assertRaisesRegex(ValueError, key):
                check_repair({**original, key: "changed"})
        for key in ("code_sha256", "study_sha256"):
            changed = {**original[key], "extra.py": "unexpected"}
            with self.subTest(label=key), self.assertRaisesRegex(ValueError, key):
                check_repair({**original, key: changed})
        with self.assertRaisesRegex(ValueError, "chronology"):
            check_repair({**original, "sealed": original["frozen"]})

    def test_swapping_budgets_requires_a_new_answer_to_the_same_question(self):
        from eval import interruption_protocol as protocol
        from eval import revised_budgets as budgets

        pair = json.loads(protocol.PROTOCOL.read_text())["price_pairs"][0]
        group = load_queries(budgets.TASKS)[:4]
        budgets.check_group(group, pair)
        changed = deepcopy(group)
        changed[2]["probe"]["zh"][1] += "吧"
        with self.assertRaisesRegex(ValueError, "same request"):
            budgets.check_group(changed, pair)
        group[3]["probe"]["filters"] = group[1]["probe"]["filters"]
        with self.assertRaisesRegex(ValueError, "selected price"):
            budgets.check_group(group, pair)

    def test_rank_selection_excludes_an_earlier_superset_independent_of_order(self):
        from eval import saved_ranks

        # Earlier evaluations produce mutable sets, training rows use frozensets.
        # This fixture exercises the draw without inspecting the actual held-out catalog.
        items = [(f"synthetic_{n}",) for n in range(20)]
        with patch.object(saved_ranks, "catalog", return_value=items):
            first = saved_ranks.reserve(())[0]
            prior = set(first)
            prior.add("extra")
            draw = saved_ranks.reserve([prior, frozenset(first)])
            self.assertTrue(all(set(group) - prior for group in draw))
            self.assertEqual(len({frozenset(group) for group in draw}), saved_ranks.COUNT)
            self.assertEqual(draw, saved_ranks.reserve([frozenset(prior)]))

    def test_saved_search_rank_must_follow_the_history_not_the_final_question(self):
        from eval import interruption_protocol as sample
        from eval import saved_ranks

        protocol = json.loads(sample.PROTOCOL.read_text())
        tasks = load_queries(saved_ranks.TASKS)

        def check(group, i=0):
            saved_ranks.check_group(group, protocol["rank_groups"][i], i)

        group = tasks[:4]
        check(group)
        fixed = deepcopy(group)
        fixed[2]["probe"]["filters"] = group[0]["probe"]["filters"]
        with self.assertRaisesRegex(ValueError, "Wrong saved"):
            check(fixed)
        changed = deepcopy(group)
        changed[2]["probe"]["zh"][0] += "吧"
        with self.assertRaisesRegex(ValueError, "wording"):
            check(changed)
        other = deepcopy(tasks[8:12])
        check(other, 2)
        nested = deepcopy(tasks[12:16])
        check(nested, 3)
        nested[0]["probe"]["select"] = [1]
        with self.assertRaisesRegex(ValueError, "inspection"):
            check(nested, 3)
        other[-1]["probe"]["pending"] = "product"
        with self.assertRaisesRegex(ValueError, "fifth"):
            check(other, 2)

    def test_each_intent_can_occur_in_different_contexts(self):
        from eval.intent_examples import linked, timing

        timed = list(timing(size=1))
        self.assertEqual(len({ctx.topics for _, ctx in timed}), 3)
        for text in {row.message for row, _ in timed}:
            self.assertEqual(len({ctx.topics for row, ctx in timed if row.message == text}), 3)
        self.assertEqual(
            {(r.independent, r.treatment) for r, _ in timed}, {("yes", "redirect"), ("no", "recall")}
        )
        triples = list(linked(size=1))
        self.assertEqual(
            {(r.target, r.treatment) for r, _ in triples},
            {(pos, action) for pos in ("first", "middle", "last") for action in ("recall", "redirect")},
        )
        self.assertEqual(len({ctx for _, ctx in triples[::2]}), 1)


class ProgramChecks(unittest.TestCase):
    def setUp(self):
        self.cards = sorted(load_catalog(), key=lambda p: p["price"])[:2]
        self.catalog = {str(p["id"]): p for p in self.cards}
        self.case = {
            "tools": "search_products compare_products choose_product get_product_details",
            "priority": "price",
            "among": [1, 2],
        }
        self.result = {
            "products": self.cards,
            "agent": {
                "filters": {},
                "visible_ids": list(self.catalog),
                "pending": None,
                "focus": 1,
                "selected": [1],
                "compared": [1, 2],
                "visual": False,
                "steps": [
                    {"name": "search_products", "status": "ok", "count": 2},
                    {"name": "compare_products", "status": "ok", "count": 2, "positions": [1, 2]},
                    {
                        "name": "choose_product",
                        "status": "ok",
                        "count": 1,
                        "positions": [1, 2],
                        "priority": "price",
                    },
                    {"name": "get_product_details", "status": "ok", "count": 1, "positions": [1]},
                ],
            },
        }

    def passes(self, result):
        return all(ProgramExpected().score(self.case, result, self.catalog)["checks"].values())

    def test_trace_shows_a_missed_step_even_when_the_selection_was_correct(self):
        turn = {**self.case, "say": "Compare these, choose by price and describe the winner."}
        case = {"id": "demo", "task": "choice", "language": "en", "wording": "direct", "turns": [turn]}
        self.result["agent"]["steps"].pop()
        row = {
            "turn": 1,
            "origin": "qwen",
            "plan": {"goal": "price", "review": "compare"},
            "history": {
                "actual": "full",
                "used": "short",
                "session": {"first_priority": "rating", "topics": ["belts"]},
            },
            "response": self.result,
            "checks": ProgramExpected().score(turn, self.result, self.catalog)["checks"],
            "outside": False,
            "passed": False,
        }
        text = inspect_episode(Episode(case, [row]), self.catalog)
        self.assertIn("before intervention  first_priority=rating  topics=['belts']", text)
        self.assertIn("review=compare", text)
        self.assertIn("choose_product([1, 2], price, ok)", text)
        self.assertIn("FAIL  tool_sequence", text)
        self.assertIn("get_product_details", text)

    def test_wrong_intermediate_action_fails_even_with_correct_winner(self):
        self.assertTrue(self.passes(self.result))
        for index, edits in (
            (0, {"count": 1}),
            (1, {"positions": [2, 1]}),
            (2, {"priority": "rating"}),
            (3, {"positions": [2]}),
            (3, {"status": "empty"}),
        ):
            with self.subTest(step=index, edits=edits):
                changed = deepcopy(self.result)
                changed["agent"]["steps"][index].update(edits)
                self.assertFalse(self.passes(changed))
        reordered = deepcopy(self.result)
        steps = reordered["agent"]["steps"]
        steps[1], steps[2] = steps[2], steps[1]
        self.assertFalse(self.passes(reordered))

    def test_follow_up_uses_catalog_winner_independent_of_reported_selection(self):
        grader = ProgramExpected()
        self.result["agent"]["selected"] = [2]
        self.assertFalse(grader.score(self.case, self.result, self.catalog)["checks"]["decision"])
        result = deepcopy(self.result)
        meta = result["agent"]
        meta["steps"] = meta["steps"][-1:]
        for ref, index in (("other", 2), ("winner", 1)):
            result["products"] = [self.cards[index - 1]]
            meta.update(focus=index, selected=[index])
            meta["steps"][0]["positions"] = [index]
            case = {"tools": "get_product_details", "refer": ref}
            self.assertTrue(all(grader.score(case, result, self.catalog)["checks"].values()))
        meta["selected"] = [2]
        self.assertFalse(grader.score(case, result, self.catalog)["checks"]["reference"])


class RevisitChecks(unittest.TestCase):
    def test_counterfactual_pair_changes_only_the_earlier_topic_request(self):
        from eval import revisits

        record = json.loads(revisits.PROTOCOL.read_text())
        labels = {k: (en, zh) for k, en, zh, *_ in revisits.catalog()}
        scripts = revisits.load_queries(revisits.TASKS)
        self.assertEqual(revisits.sha(revisits.TASKS), record["task"])
        self.assertEqual((record["episodes"], record["turns"]), (192, 4224))
        for i, group in enumerate(record["groups"]):
            revisits.check_group(scripts[4 * i : 4 * i + 4], group, i, labels)

        def reject(rows):
            with self.assertRaises(ValueError):
                revisits.check_group(rows, record["groups"][0], 0, labels)

        for pos in (2, 3, 4, 5, 20):
            with self.subTest(turn=pos + 1):
                altered = deepcopy(scripts[:4])
                for row in altered[2:]:
                    row["setup"][pos]["zh"] += "？"
                reject(altered)
        copied = deepcopy(scripts[:4])
        copied[0]["probe"]["filters"] = copied[0]["setup"][0]["filters"]
        reject(copied)
        expired = deepcopy(scripts[:4])
        expired[1]["probe"]["tools"] = "search_products"
        reject(expired)


class ReplicaChecks(unittest.TestCase):
    def test_final_state_checked_per_session_before_later_cohorts_can_expire_it(self):
        from backend.dialogue import Conversation
        from scripts import check_topic_replicas as replicas

        agent = {"filters": {}, "visible_ids": ["7"], "pending": None, "focus": 1, "compared": []}
        records = [
            {"turn": n, "episode": key, "response": {"agent": agent}}
            for key, n in (("a", 1), ("b", 1), ("a", 2), ("c", 1))
        ]
        turns = [(r["episode"], i % 2, "request", r) for i, r in enumerate(records)]
        events = []
        states = {}

        def save(client, key, text, row):
            states[key] = Conversation(turn=row["turn"], visible=({"id": 7},), focus=1)
            events.append((client, key))

        def read(key):
            events.append(("read", key))
            return states[key]

        with (
            patch.object(replicas, "check_turn", side_effect=save),
            patch.object(replicas.dialogue, "recall", side_effect=read),
            patch("builtins.print"),
        ):
            replicas.replay((0, 1), turns)
            self.assertEqual(
                events,
                [(0, "a"), (1, "b"), ("read", "b"), (0, "a"), ("read", "a"), (1, "c"), ("read", "c")],
            )
            agent["visible_ids"] = ["8"]
            with self.assertRaisesRegex(AssertionError, "state mismatch in b"):
                replicas.replay((0, 1), turns)


class HistoryInterventions(unittest.TestCase):
    def test_destination_counts_require_a_search_after_a_correct_setup(self):
        from eval.return_decisions import destinations

        goal = {"subcategories": ["belts"], "max_price": 91}

        def episode(filters, *, setup=True, search=True, available=True):
            action = "search_products" if search else "ask_clarification"
            target = {"filters": goal} if available else {"pending": "topic"}
            result = {"agent": {"steps": [{"name": action}], "filters": filters}}
            return Episode({"turns": [{}, target]}, [{"passed": setup}, {"response": result}])

        rows = [
            episode(goal),
            episode({**goal, "in_stock": True}),
            episode({"subcategories": ["shoes"]}),
            episode(goal, search=False),
            episode(goal, setup=False),
            episode(goal, search=False, available=False),
        ]
        self.assertEqual(destinations(rows), ["2/4", "1/4"])

    def test_final_layer_swap_requires_identical_history_and_routing(self):
        from eval.return_decisions import check_swap

        case = {"turns": [{"say": "earlier"}, {"say": "restore"}]}
        rows = [
            {
                "history": {"actual": "state", "used": "state", "final": final, "session": {}},
                "plan": {"goal": "list"},
                "response": {"agent": {"visible_ids": ["14"]}},
                "origin": "qwen",
                "calls": [{}],
            }
            for final in (False, True)
        ]
        current = [Episode(case, rows)]
        prior = deepcopy(current)
        first, last = prior[0].rows
        first["swapped"] = False
        last.update(swapped=True, plan={"goal": "clarify"}, response={"agent": {"pending": "topic"}})
        check_swap(current, prior)
        for index, key, value in (
            (0, "plan", {}),
            (0, "response", {}),
            (0, "swapped", True),
            (1, "calls", []),
            (1, "swapped", False),
            (1, "history", {**last["history"], "session": {"topics": ["belts"]}}),
        ):
            with self.subTest(index=index, key=key):
                changed = deepcopy(prior)
                changed[0].rows[index][key] = value
                with self.assertRaises(ValueError):
                    check_swap(current, changed)

    def test_text_mask_retains_the_history_and_only_hides_the_final_message(self):
        state = context_digest(Context(mode="pair", size=3, compared=(3, 1)))
        case = {"turns": [{"say": "compare"}, {"say": "choose"}]}
        rows = [
            {
                "history": {"actual": state, "used": state, "mode": "pair", "final": final},
                "plan": {},
                "response": {},
                "origin": "qwen",
                "calls": [{}],
            }
            for final in (False, True)
        ]
        original = [Episode(case, rows)]
        masked = deepcopy(original)
        for turn, row in zip(case["turns"], masked[0].rows, strict=True):
            mask = MASK if row["history"]["final"] else None
            row["encoder"] = {
                "mask": mask,
                "state": "pair",
                "prompt_sha256": prompt_hash(stimulus("pair", turn["say"], mask)),
            }
        validate_mask(original, masked)
        for field, key, value in (
            ("history", "used", context_digest(Context())),
            ("encoder", "mask", None),
            ("encoder", "prompt_sha256", prompt_hash(stimulus("pair", "choose", None))),
        ):
            with self.subTest(key=key):
                changed = deepcopy(masked)
                changed[0].rows[-1][field][key] = value
                with self.assertRaises(ValueError):
                    validate_mask(original, changed)

    def test_only_final_learned_input_can_change(self):
        context = Context(mode="list", size=3)
        digest = context_digest(context)
        turns = [
            {
                "history": {"mode": "list", "actual": digest, "used": digest, "final": final},
                "plan": {"route": "current"},
                "response": {"agent": {"selected": [2]}},
                "origin": "qwen",
                "calls": [{}],
            }
            for final in (False, True)
        ]
        original = [Episode({}, turns)]
        modified = deepcopy(original)
        with self.assertRaises(ValueError):
            check_intervention(original, modified, "without-history")
        modified[0].rows[-1]["history"]["used"] = context_digest(Context())
        check_intervention(original, modified, "without-history")
        with self.assertRaises(ValueError):
            check_intervention(original, modified, "scene-only")
        modified[0].rows[0]["response"]["agent"]["selected"] = [1]
        with self.assertRaises(ValueError):
            check_intervention(original, modified, "without-history")

    def test_recent_state_intervention_must_drop_exactly_the_new_history(self):
        current = Context(
            mode="pair",
            size=3,
            criterion="price",
            original="rating",
            topics=(("wallets", "rating", "price"),),
            opening=True,
            selection=True,
        )
        recent = Context(mode="pair", size=3, criterion="price", original="price")
        actual = context_digest(current)
        request = {
            "history": {
                "mode": "pair",
                "final": True,
                "actual": actual,
                "used": actual,
                "recent": context_digest(recent),
            },
            "origin": "qwen",
            "calls": [{}],
        }
        full = [Episode({}, [request])]
        control = deepcopy(full)
        for value in (actual, context_digest(Context()), context_digest(Context(mode="pair"))):
            control[0].rows[0]["history"]["used"] = value
            with self.assertRaises(ValueError):
                check_intervention(full, control, "recent-only")
        control[0].rows[0]["history"]["used"] = context_digest(recent)
        check_intervention(full, control, "recent-only")

    def test_replay_archive_is_deterministic_and_has_no_source_filename(self):
        rows = [{"test": "对照"}, {"cases": [1, 2, 3]}]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for key in ("a", "b"):
                write(folder, key, rows)
            self.assertEqual((folder / "a.jsonl.gz").read_bytes(), (folder / "b.jsonl.gz").read_bytes())
            self.assertEqual(read(folder, "a"), json.loads(json.dumps(rows)))
