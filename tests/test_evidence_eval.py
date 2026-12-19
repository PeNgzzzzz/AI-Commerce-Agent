"""Check the independent training fields and both model controls."""

import unittest
from collections import defaultdict
from types import SimpleNamespace

from backend.evidence import FIELDS
from backend.qwen_policy import prompt
from backend.review import CHECKPOINT
from eval import evidence, evidence_examples
from eval.generalization import sha
from scripts.check_evidence_decisions import history_report, intervene, memory_check


class Counterfactuals(unittest.TestCase):
    def test_each_field_is_addressed_by_the_same_complete_span(self):
        batches, labels = evidence_examples.dataset()
        self.assertEqual(sum(len(block) for _, block in batches), len(labels))
        for _, block in batches:
            for row, _ in block:
                spans, target = labels[prompt(row.state, row.message)]
                self.assertEqual(spans, [(0, len(row.message), 0)])
                self.assertEqual(
                    tuple(opts[i] for opts, i in zip(FIELDS.values(), target, strict=True)), row.labels
                )

    def test_budget_owner_does_not_determine_inventory_or_amount(self):
        stock = defaultdict(set)
        money = defaultdict(set)
        for row in evidence_examples.paired_terms():
            role, op, _, availability, bound, *_ = row.labels
            self.assertEqual(op, "list")
            stock[role].add(availability)
            money[role].add(bound)
        for key in ("to_first", "to_last", "active", "own", "new", "restore", "revise"):
            self.assertEqual(stock[key], set(FIELDS["stock"]))
            if key in {"new", "revise"}:
                self.assertEqual(money[key], set(FIELDS["operator"]) - {"none"})
            else:
                self.assertEqual(money[key], {"none"})

    def test_page_position_cannot_determine_time_or_comparison(self):
        meanings = defaultdict(set)
        pages = defaultdict(set)
        for row in evidence_examples.page_terms():
            page, operation, review, _, _, left, right = row.labels
            if operation in evidence_examples.CRITERIA:
                meanings[page, left, right].add((operation, review))
                pages[operation, left, right].add(page)
        expected = {(a, b) for a in evidence_examples.CRITERIA for b in evidence_examples.PICK}
        for left, right, _ in evidence_examples.TWO:
            for page in evidence_examples.PAGES:
                self.assertEqual(meanings[page, left, right], expected)
            for op in evidence_examples.CRITERIA:
                self.assertEqual(pages[op, left, right], set(evidence_examples.PAGES))

    def test_the_new_classification_is_balanced(self):
        from collections import Counter

        groups, targets = evidence_examples.named_products()
        names = Counter(targets.values())
        self.assertEqual((len(names), set(names.values())), (74, {158}))
        self.assertNotIn("", names)
        self.assertEqual(
            [prompt(row.state, row.message) for rows in groups.values() for row in rows], list(targets)
        )

    def test_instruction_only_keeps_only_the_first_added_readout(self):
        import numpy as np

        with evidence.service(evidence.INSTRUCTION) as root:
            path = root / "backend/data/review_policy.npz"
            self.assertFalse(path.samefile(CHECKPOINT))
            with (
                np.load(path, allow_pickle=False) as partial,
                np.load(CHECKPOINT, allow_pickle=False) as full,
            ):
                self.assertEqual(
                    set(full.files) - set(partial.files),
                    {"category_weight", "category_sha256", "category_examples"},
                )
                self.assertIn("instructions", partial)
                for name in partial.files:
                    self.assertTrue(np.array_equal(partial[name], full[name]), name)

    def test_previous_checkpoint_and_current_execution_are_separate(self):
        with evidence.service(evidence.CONTROL) as root:
            path = root / "backend/data/review_policy.npz"
            self.assertFalse(path.samefile(CHECKPOINT))
            self.assertEqual(sha(path), evidence.chat.protocol(evidence.PREVIOUS)["review_sha256"])
            for file in evidence.CHANGES:
                self.assertEqual(sha(root / file), sha(evidence.TASKS.parents[1] / file))

    def test_a_missing_or_stale_record_is_visible_even_if_the_last_requests_pass(self):
        filters = {"subcategories": ["gloves"], "max_price": 79, "in_stock": True}
        saved = {"name": "gloves", "pending": False, "filters": filters, "first": "price", "last": "rating"}
        turns = [{}, {"filters": filters}, {"priority": "price"}, {"priority": "rating"}] + [{}] * 60
        case = SimpleNamespace(case={"id": "tracked", "turns": turns}, rows=[{"passed": True}] * 64)
        rows = [{"episode": "tracked", "turn": i + 1, "topics": [saved], "controls": {}} for i in range(64)]
        self.assertEqual(memory_check(case, rows)[2:], ["exact", "exact", "exact", 58, 3])
        rows[4]["topics"] = []
        rows[60]["topics"] = [{**saved, "first": "rating"}]
        rows[61]["topics"] = [{**saved, "pending": True}]
        self.assertEqual(memory_check(case, rows)[2:], ["absent", "choices", "filters", 55, 3])
        self.assertIn("0/1", history_report([case], rows))
        rows[50]["turn"] = 48
        with self.assertRaises(ValueError):
            history_report([case], rows)

    def test_intervention_only_changes_the_requested_readout(self):
        weights = SimpleNamespace(
            instructions=[object()], category=object(), orders=[object()], clauses=[object()]
        )
        before = vars(weights).copy()
        with intervene(weights, evidence.CONTROL):
            self.assertFalse(weights.instructions)
            self.assertIsNone(weights.category)
            for key in ("orders", "clauses"):
                self.assertIs(getattr(weights, key), before[key])
        self.assertEqual(vars(weights), before)
        with intervene(weights, "hide-message"):
            self.assertEqual(vars(weights), before)
        with self.assertRaises(ValueError):
            intervene(SimpleNamespace(instructions=[]), evidence.CONTROL)
