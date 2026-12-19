"""Verify matched contrasts, frozen parent weights and replay controls."""

import unittest
from collections import defaultdict
from types import SimpleNamespace

from backend import card_scope, stock_intent
from backend.qwen_policy import prompt
from backend.review import CHECKPOINT
from eval import card_examples, inventory, inventory_examples
from eval.generalization import sha
from scripts.check_inventory_decisions import intervene


class TrainingContrasts(unittest.TestCase):
    def test_single_request_span_and_independent_heads(self):
        for module in (inventory_examples, card_examples):
            batches, labels = module.dataset()
            self.assertEqual(len(labels), sum(len(block) for _, block in batches))
            for _, block in batches:
                for row, _ in block:
                    spans, indices = labels[prompt(row.state, row.message)]
                    self.assertEqual(spans, [(0, len(row.message), 0)])
                    self.assertEqual(
                        row.labels,
                        tuple(values[i] for values, i in zip(module.FIELDS, indices, strict=True)),
                    )

    def test_changing_inventory_does_not_relabel_the_recipient(self):
        choices = defaultdict(set)
        for row in inventory_examples.matched():
            owner, op, stock = row.labels
            choices[owner].add(stock)
            if owner not in ("new", "revise"):
                self.assertEqual(op, "none")
        for role in stock_intent.FIELDS[0]:
            self.assertEqual(choices[role], set(stock_intent.DECISIONS), role)

    def test_each_side_can_use_either_limit_in_both_languages(self):
        for pair in (*inventory_examples.REFERENCES, *inventory_examples.BUDGET_PAIRS):
            left, right = pair
            for template in pair:
                self.assertTrue(all("{x}" in t and "{y}" in t for t in template))
                self.assertEqual(*(t.index("{x}") < t.index("{y}") for t in template))
            self.assertEqual(
                inventory_examples.address("own", left), inventory_examples.address("own", right)
            )
        choices = defaultdict(set)
        for row in inventory_examples.two_lists():
            role, op, stock = row.labels
            choices[role].add(stock)
            self.assertEqual(op, "none")
        for role in ("own_first", "own_last", "to_first", "to_last"):
            self.assertEqual(choices[role], set(stock_intent.DECISIONS))

    def test_repeated_mentions_vary_the_price_and_stock_independently(self):
        by_role = defaultdict(set)
        for row in inventory_examples.repeated_names():
            owner, op, stock = row.labels
            self.assertEqual(op, "none")
            by_role[owner].add(stock)
        self.assertEqual(set(by_role), {"own_first", "own_last", "to_first", "to_last"})
        for observed in by_role.values():
            self.assertEqual(observed, set(inventory_examples.INVENTORY_SCOPES))

    def test_comparison_changes_without_moving_the_pair(self):
        observed = defaultdict(set)
        for row in card_examples.page_contrasts():
            location, goal, before, left, right = row.labels
            if goal in card_examples.OPTIONS:
                observed[goal, left, right].add((location, before))
        expected = {(p, op) for p in ("visible", "advance") for op in ("compare", "direct")}
        for goal in card_examples.OPTIONS:
            for left, right, _ in card_examples.ORDERED:
                self.assertEqual(observed[goal, left, right], expected)

    def test_same_pair_can_be_on_either_page(self):
        contexts = defaultdict(set)
        for row in card_examples.examples():
            location, goal, compare, left, right = row.labels
            if location == "compared":
                self.assertEqual((left, right), ("none", "none"))
            if location in ("visible", "advance") and goal in card_examples.OPTIONS:
                contexts[(goal, compare, left, right)].add(location)
        for goal in card_examples.OPTIONS:
            for left, right, _ in card_examples.GROUPS:
                for how in ("direct", "compare"):
                    self.assertEqual(contexts[(goal, how, left, right)], set(card_examples.PAGES))
        self.assertEqual(card_scope.FIELDS[0], ("visible", "advance", "compared", "other"))


class InventoryControls(unittest.TestCase):
    def test_older_weights_run_on_current_service(self):
        with inventory.service(inventory.CONTROL) as root:
            archive = root / "backend/data/review_policy.npz"
            self.assertFalse(archive.samefile(CHECKPOINT))
            self.assertEqual(sha(archive), inventory.chat.protocol(inventory.PREVIOUS)["review_sha256"])
            for name in inventory.CHANGES:
                self.assertEqual(sha(root / name), sha(inventory.TASKS.parents[1] / name))

    def test_ablation_removes_only_card_predictions(self):
        import numpy as np

        with inventory.service(inventory.TERMS) as root:
            path = root / "backend/data/review_policy.npz"
            self.assertFalse(path.samefile(CHECKPOINT))
            with (
                np.load(path, allow_pickle=False) as stock,
                np.load(CHECKPOINT, allow_pickle=False) as full,
            ):
                self.assertIn("permissions", stock)
                removed = {key for key in full.files if key.startswith("display.")}
                self.assertTrue(removed)
                self.assertEqual(
                    set(full.files) - set(stock.files), removed | {"display_sha256", "displays"}
                )
                for key in stock.files:
                    self.assertTrue(np.array_equal(stock[key], full[key]), key)

    def test_live_control_restores_originals_after_exception(self):
        context = SimpleNamespace(
            permissions=[object()], displays=[object()], instructions=[object()], clauses=[object()]
        )
        original = vars(context).copy()
        with self.assertRaises(RuntimeError), intervene(context, inventory.CONTROL):
            self.assertFalse(context.permissions)
            self.assertFalse(context.displays)
            self.assertIs(context.instructions, original["instructions"])
            self.assertIs(context.clauses, original["clauses"])
            raise RuntimeError("Interrupted decision replay")
        self.assertEqual(vars(context), original)
        for field in ("permissions", "displays"):
            with self.assertRaises(ValueError):
                intervene(SimpleNamespace(**{**original, field: []}), inventory.CONTROL)


class DisplayChecks(unittest.TestCase):
    def test_strict_and_inclusive_errors_can_leave_all_displayed_prices_allowed(self):
        required = {"max_price": 65, "max_inclusive": False}
        states = ({"max_price": 65, "max_inclusive": True}, {"max_price": 49, "max_inclusive": True})
        case = {"turns": [{"protect": required} for _ in states]}
        rows = [{"response": {"agent": {"filters": f}, "products": [{"id": 1}]}} for f in states]
        goods = {
            "1": {
                "price": 41,
                "inventory_status": "in_stock",
                "category": "shoes",
                "subcategory": "sneakers",
                "brand": "example",
                "color": "blue",
            }
        }
        counts = inventory.exposure([SimpleNamespace(case=case, rows=rows)], goods)
        self.assertEqual(counts["different"], 2)
        self.assertEqual(counts["loosened"], 1)
        self.assertEqual(counts["outside"], 0)
        self.assertEqual(counts["executor"], 0)

    def test_source_error_and_execution_error_are_distinct(self):
        budget = {"max_price": 57, "max_inclusive": False}
        goods = {
            "id": "33",
            "price": 57,
            "inventory_status": "out_of_stock",
            "category": "clothing",
            "subcategory": "belts",
            "brand": "a",
            "color": "red",
        }
        wanted = {**budget, "in_stock": True, "subcategories": ["gloves"]}
        turns = [{"filters": wanted, "protect": budget}, {"protect": budget}, {"protect": budget}]
        live = {"max_price": 57, "max_inclusive": True, "subcategories": ["belts"]}

        def serve(filters, cards):
            return {"response": {"products": cards, "agent": {"filters": filters}}}

        rows = [serve(live, [{"id": 33}]), serve(wanted, [{"id": 33}]), serve(live, [])]
        episode = SimpleNamespace(case={"turns": turns}, rows=rows)
        counts = inventory.exposure([episode], {"33": goods})
        self.assertEqual(counts["different"], 2)
        self.assertEqual(counts["loosened"], 2)
        self.assertEqual(counts["outside"], 2)
        self.assertEqual(counts["unavailable"], 2)
        self.assertEqual(counts["wrong_type"], 2)
        self.assertEqual(counts["executor"], 1)
        self.assertEqual(counts["stock"], 3)
        self.assertEqual(counts["empty"], 1)
        self.assertEqual(counts["replies"], 3)
