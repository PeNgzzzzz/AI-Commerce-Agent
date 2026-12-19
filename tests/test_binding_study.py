"""Scoring and state isolation for the swapped-history study."""

import copy
import unittest

from backend.constraints import Constraints
from backend.dialogue import Conversation, Topic
from eval import binding_protocol as protocol
from eval.binding_study import (
    check_local_intervention,
    decisions,
    destination,
    settings_match,
)
from eval.branch_replay import schedule, unfold
from eval.context_study import session_snapshot
from eval.generalization_report import Episode


class SharedSetups(unittest.TestCase):
    def setUp(self):
        self.cases = [
            {"id": name, "turns": [{"say": "one"}, {"say": "two"}, {"say": name}]} for name in ("a", "b")
        ]
        self.rows = [{"episode": "a", "turn": n, "observed_turn": n} for n in range(1, 4)] + [
            {"episode": "b", "turn": 3, "observed_turn": 3, "shared_setup": "a"}
        ]

    def test_only_identical_annotated_histories_are_shared(self):
        self.assertEqual([(p, len(c["turns"])) for p, c in schedule(self.cases)], [("a", 3), ("a", 1)])
        scored = list(unfold(self.cases, self.rows))
        self.assertEqual(len(scored), 6)
        self.assertEqual(sum("reused_from" not in r for r in scored), 4)
        self.assertEqual([r["turn"] for r in scored if r["episode"] == "b"], [1, 2, 3])
        self.cases[-1]["turns"][0]["protect"] = {"max_price": 90}
        self.assertEqual([k for k, _ in schedule(self.cases)], ["a", "b"])
        with self.assertRaises(ValueError):
            list(unfold(self.cases, self.rows))

    def test_no_changing_parent_turn_number_or_call_count(self):
        for change in ({"shared_setup": "b"}, {"turn": 1}, {"observed_turn": 1}, {"reused_from": "b"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                list(unfold(self.cases, [*self.rows[:-1], {**self.rows[-1], **change}]))
        for invalid in (self.rows[:3], self.rows[::-1], self.rows * 2):
            with self.assertRaises(ValueError):
                list(unfold(self.cases, invalid))

    def test_record_intervention_only_on_actual_final_forward(self):
        case = {**self.cases[0], "family": "saved"}
        local = {"history": None, "origin": "local", "plan": None, "calls": []}
        request = {"history": {"mode": "pair"}, "origin": "qwen", "calls": [{}], "plan": "one"}
        full = Episode(case, [local, request, request])
        alternate = copy.deepcopy(full)
        alternate.rows[2] = {**request, "plan": "two", "history": {"mode": "pair", "spans_removed": True}}
        check_local_intervention([full], [alternate])
        alternate.rows[1]["history"]["spans_removed"] = True
        with self.assertRaises(ValueError):
            check_local_intervention([full], [alternate])
        with self.assertRaises(ValueError):
            check_local_intervention([full], [full])

    def test_state_audit_checks_revised_price_stock_and_criteria(self):
        # The expected state comes from the request annotations, independent
        # of the decision or success of the final action.
        a, b = "belts", "wallets"
        turns = [
            {"tools": "search_products", "filters": protocol.earlier.budgets.filters(a, 80)},
            {"tools": "refine_search", "filters": protocol.earlier.budgets.filters(a, 72)},
            {"tools": "choose_product", "priority": "price"},
            {"tools": "choose_product", "priority": "rating"},
            {"tools": "search_products", "filters": protocol.earlier.budgets.filters(b, 68)},
            {"say": "end"},
        ]

        def matches(cap=72.0, stock=True, first="price", last="rating"):
            topic = Topic(
                Constraints(subcategories=frozenset({a}), max_price=cap, in_stock=stock), first, last
            )
            session = session_snapshot(Conversation(topics=(topic,)))
            return settings_match(Episode({"turns": turns}, [{"history": {"session": session}}]))

        self.assertTrue(matches())
        self.assertFalse(matches(80.0))
        self.assertFalse(matches(stock=False))
        self.assertFalse(matches(first="rating"))
        self.assertFalse(matches(last="price"))

    def test_do_not_confuse_category_with_part_of_an_english_word(self):
        self.assertFalse(protocol.mention("Bring it back", "ring", "en"))
        self.assertTrue(protocol.mention("Ring, please", "ring", "en"))
        self.assertTrue(protocol.mention("看看戒指", "戒指", "zh"))

    def test_training_cues_exclude_shared_category_and_follow_up(self):
        from types import SimpleNamespace

        from eval.train_binding import source_cues

        rows = []
        for source, en, zh in (("current", "today", "当前"), ("saved", "yesterday", "之前")):
            for message in (
                f"Belts, use {en}'s budget. Compare #1 and #2.",
                f"皮带照搬{zh}的预算，打开第二款。",
            ):
                rows.append((SimpleNamespace(state="list", source=source, message=message), None))
        cues = source_cues([("focus", rows)])
        # The two forms also share the suffixes "day" and "前".
        self.assertEqual({q[start:end] for q, (start, end) in cues.items()}, {"to", "yester", "当", "之"})
        self.assertFalse(source_cues([("unpaired", rows)]))
        with self.assertRaises(ValueError):
            source_cues([("focus", rows[:-1])])

    def test_category_credit_requires_a_search_with_products(self):
        expected = {"subcategories": ["belts"], "max_price": 40}
        response = {
            "products": [{"id": "one"}],
            "agent": {"filters": expected.copy(), "steps": [{"name": "search_products", "status": "ok"}]},
        }
        episode = Episode({"turns": [{"filters": expected}]}, [{"response": response}])
        self.assertEqual(destination(episode), (True, True))
        response["agent"]["filters"]["max_price"] = 45
        self.assertEqual(destination(episode), (True, False))
        response["agent"]["steps"][0]["name"] = "get_product_details"
        self.assertEqual(destination(episode), (False, False))
        response["agent"]["steps"][0]["name"] = "search_products"
        response["products"] = []
        self.assertEqual(destination(episode), (False, False))

    def test_final_diagnostics_use_only_common_successful_histories(self):
        series = []
        for n in (7, 22):
            turns = [{"filters": {"subcategories": ["belts"]}}] * 6 + [{}] * (n - 7)
            case = {"id": str(n), "family": "saved", "turns": turns + [turns[0]]}
            rows = [{"passed": True} for _ in range(n)]
            rows[-1].update(
                response={"agent": {"steps": [], "filters": {}}, "products": []},
                protected=True,
                outside=False,
                passed=False,
            )
            series.append(Episode(case, rows))
        parent = copy.deepcopy(series)
        parent[1].rows[3]["passed"] = False
        arms = {"context": series, "parent": parent}
        self.assertIn("| context | Transfer saved price | 1 | 0 | 0 | 0 | 0/1 |", decisions(arms))
        parent[0].case["id"] = "another"
        with self.assertRaises(ValueError):
            decisions(arms)


class CounterfactualFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json

        from eval.dataset import load_queries
        from eval.policy_examples import catalog

        spec = json.loads(protocol.PROTOCOL.read_text())
        cls.names = spec["groups"][0]
        cls.valid = load_queries(protocol.TASKS)[: protocol.BLOCK]
        cls.labels = {key: (en, zh) for key, en, zh, *_ in catalog()}

    def test_initial_draw_and_model_preserved_after_edit_label_validation_fix(self):
        import json

        initial = json.loads((protocol.ARCHIVE / "initial.json").read_text())
        sealed = json.loads(protocol.PROTOCOL.read_text())
        self.assertNotIn("sealed", initial)
        self.assertLess(initial["frozen"], sealed["frozen"])
        self.assertLess(sealed["frozen"], sealed["sealed"])
        for name in ("binding_protocol.py", "binding_study.py"):
            self.assertNotEqual(initial["study_sha256"].pop(name), sealed["study_sha256"].pop(name))
        for key in initial.keys() - {"frozen"}:
            self.assertEqual(initial[key], sealed[key], key)

    def test_same_request_must_refer_to_the_right_saved_filters(self):
        check = protocol.check_group
        check(self.valid, self.names, 0, self.labels)
        for index, change in (
            (0, {"max_price": self.valid[0]["setup"][0]["filters"]["max_price"]}),
            (1, {"in_stock": True}),
            (2, {"max_price": 1}),
            (4, {"in_stock": True}),
            (5, {"max_price": self.valid[4]["probe"]["filters"]["max_price"]}),
        ):
            with self.subTest(index=index):
                altered = copy.deepcopy(self.valid)
                altered[index]["probe"]["filters"].update(change)
                with self.assertRaises(ValueError):
                    check(altered, self.names, 0, self.labels)

    def test_budget_transfers_change_which_products_qualify(self):
        from eval.dataset import load_queries

        rows = load_queries(protocol.TASKS)
        products = protocol.load_catalog()
        saved = [s for s in rows if s["family"] == "saved"]
        active = [s for s in rows if s["family"] == "current"]
        self.assertEqual(len(saved), 4 * protocol.COUNT)
        for a, b in zip(saved, active, strict=True):
            self.assertEqual(a["setup"], b["setup"])
            self.assertTrue(
                any(
                    protocol.eligible(p, a["probe"]["filters"])
                    != protocol.eligible(p, b["probe"]["filters"])
                    for p in products
                )
            )

    def test_swaps_and_shortening_must_preserve_the_entire_ending(self):
        from eval.binding_study import pairs

        sample = [Episode(case, []) for case in protocol.expand(self.valid)]
        self.assertEqual(len(list(pairs(sample))), len(sample) // 2)
        sample[0].case["turns"][1]["say"] += "!"
        with self.assertRaises(ValueError):
            list(pairs(sample))
        # The edited category follows the opening search. Its new price
        # and the shopper's exact wording must still agree across swaps.
        for field in ("price", "wording", "category"):
            changed = copy.deepcopy(self.valid)
            for i, row in enumerate(changed):
                if (i // len(protocol.FAMILIES)) % 2:
                    revision = row["setup"][1]
                    if field == "price":
                        revision["filters"]["max_price"] += 1
                    elif field == "wording":
                        revision["en"] += "!"
                    else:
                        revision["filters"]["subcategories"] = [self.names[0]]
            with self.subTest(field=field), self.assertRaises(ValueError):
                protocol.check_group(changed, self.names, 0, self.labels)
        changed = copy.deepcopy(self.valid)
        changed[-1]["probe"]["en"][0] += "?"
        with self.assertRaises(ValueError):
            protocol.check_group(changed, self.names, 0, self.labels)
        changed = copy.deepcopy(self.valid)
        for item in changed[-len(protocol.FAMILIES) :]:
            item["setup"][3]["zh"] += "!"
        with self.assertRaises(ValueError):
            protocol.check_group(changed, self.names, 0, self.labels)
