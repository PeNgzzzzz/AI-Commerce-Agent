"""Small counterexamples for budget search, trace validation and basket scoring."""

import unittest
from dataclasses import replace
from types import SimpleNamespace

import numpy as np

from backend.bundle import Offer, Plan, Slot
from eval import basket_completion as completion
from eval.bundle_cases import Case, check_orders
from eval.bundle_methods import enumerate_reference, ids, run
from eval.bundle_report import evaluate


def option(article, pid, amount, value, *, color="red", personal=0):
    product = {
        "id": pid,
        "subcategory": article,
        "price": amount,
        "color": color,
        "brand": "Puma",
        "inventory_status": "in_stock",
        "source": {"usage": "Casual"},
    }
    return Offer(product, 100 * amount, value, personal)


class BudgetAblations(unittest.TestCase):
    def setUp(self):
        self.plan = Plan((Slot("cap"), Slot("wallet")), 1100)
        self.pool = [
            [option("cap", str(i), 10, 100 - i) for i in range(8)]
            + [option("cap", "cheap", 5, 10, color="blue")],
            [option("wallet", "w", 6, 100, color="blue")],
        ]

    def test_beam_can_drop_the_only_affordable_prefix(self):
        self.assertEqual(run("greedy", self.plan, self.pool), ())
        self.assertEqual(run("beam", self.plan, self.pool), ())
        for policy in ("beam_floor", "reserve", "dp", "personal", "joint", "stable"):
            self.assertEqual(ids(run(policy, self.plan, self.pool)), ("cheap", "w"))
        # A budget reserve alone cannot guarantee feasibility with cross-item constraints.
        shared = replace(self.plan, budget=2000, same_color=True, same_brand=True)
        self.assertFalse(run("beam_floor", shared, self.pool))
        self.assertEqual(ids(run("joint", shared, self.pool)), ("cheap", "w"))
        self.assertEqual(enumerate_reference(shared, self.pool, ()).pairs, 1)
        distinct = replace(shared, same_color=False, different_colors=True)
        self.assertEqual(ids(run("dp", distinct, self.pool)), ("0", "w"))

    def test_preference_and_stability_change_only_the_intended_objective(self):
        self.pool[0][-1] = replace(self.pool[0][-1], personal=150)
        roomy = replace(self.plan, budget=2000)
        keep = ("0", None)
        self.assertEqual(ids(run("dp", roomy, self.pool)), ("0", "w"))
        self.assertEqual(ids(run("personal", roomy, self.pool)), ("cheap", "w"))
        self.assertEqual(ids(run("joint", roomy, self.pool, keep)), ("cheap", "w"))
        self.assertEqual(ids(run("stable", roomy, self.pool, keep)), ("0", "w"))
        self.assertEqual(ids(run("stable", self.plan, self.pool, keep)), ("cheap", "w"))

    def test_corrupted_observations_are_rejected(self):
        catalog = {o.pid: o.product for pool in self.pool for o in pool}
        with self.assertRaises(ValueError):
            check_orders({"cap": ["cheap"], "wallet": ["w", "w"]}, catalog)
        case = Case("case", 0, "initial", self.plan, self.pool, (), {"cap": {}, "wallet": {}})
        for selection, timing in [(["0", "w"], 1), (["cheap"], 1), ([], 1), (["cheap", "w"], -1)]:
            with self.assertRaises(ValueError):
                list(evaluate(case, {"predictions": {"joint": selection}, "us": {"joint": timing}}))


class Completion(unittest.TestCase):
    def test_only_one_revealed_item_and_pre_cutoff_history_are_used(self):
        # A target attribute is deliberately absent. Ranking cannot inspect hidden items.
        snap = SimpleNamespace(
            popular=np.arange(13),
            past={"returning": [(3, [1, 4]), (5, [1])]},
            similarity=np.eye(13, k=1),
        )
        results = completion.rank(snap, "returning", 6, 8)
        self.assertEqual(results[1][0], 1)
        self.assertEqual(results[2][0], 7)
        self.assertEqual(results[completion.SHUFFLED][0], 9)
        for row in results:
            self.assertNotIn(6, row)
            self.assertEqual(len(set(row)), completion.K)
        fallback = completion.rank(snap, "new", None, None)
        self.assertTrue(all(np.array_equal(row, fallback[0]) for row in fallback))

    def test_unseen_targets_stay_in_denominators_and_masks_are_bounded(self):
        ndcg, recall, hit = completion.score([0, 1, 2, 1, [1]], 0)
        self.assertEqual((recall, hit), (0.5, 1.0))
        self.assertLess(ndcg, 1)
        invalid = [0, 1, 1, 1, [1 << completion.K] * len(completion.NAMES)]
        meta = {"source": completion.SHA256, "seed": completion.SEED, "policies": list(completion.NAMES)}
        with self.assertRaisesRegex(ValueError, "hit positions"):
            completion.render(
                [meta, *({"month": m, "count": 1, "cases": [invalid]} for m in completion.MONTHS)]
            )
