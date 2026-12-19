"""The memory audit must use only the settings that existed before the return."""

import unittest
from types import SimpleNamespace

from scripts.audit_renewal_memory import audit


class StorageAuditTests(unittest.TestCase):
    def setUp(self):
        self.original = {"subcategories": ["caps"], "max_price": 121}
        self.edited = {**self.original, "max_price": 93, "in_stock": True}
        self.other = {"subcategories": ["shirts"], "max_price": 74}
        self.new = {**self.edited, "max_price": 82}
        filters = [self.original, self.edited, self.other, self.new]
        self.case = SimpleNamespace(
            case={"id": "counter", "turns": [{"filters": f} for f in filters]},
            rows=[{"passed": True, "response": {"agent": {"filters": f}}} for f in filters],
        )
        self.record = [{"episode": "counter", "turn": i + 1, "topics": []} for i in range(4)]
        self.entry = {"name": "caps", "pending": False, "filters": self.edited}
        self.record[2]["topics"] = [self.entry]

    def test_exact_before_new_price_and_error_attribution(self):
        self.assertEqual(audit([self.case], self.record)["Changed filters"]["pass"], 1)
        self.case.rows[-1]["passed"] = False
        self.assertEqual(audit([self.case], self.record)["Clean prefix"]["miss"], 1)
        self.case.rows[0]["passed"] = False
        result = audit([self.case], self.record)
        self.assertEqual(result["All"]["miss"], 1)
        self.assertFalse(result["Clean prefix"])
        for entry in (
            {**self.entry, "filters": self.original},
            {**self.entry, "filters": self.new},
            {**self.entry, "pending": True},
        ):
            self.record[2]["topics"] = [entry]
            self.assertEqual(audit([self.case], self.record)["All"]["different"], 1)

    def test_wrong_active_category_and_invalid_recordings(self):
        self.record[2]["topics"] = []
        self.assertEqual(audit([self.case], self.record)["All"]["absent"], 1)
        self.case.rows[2]["response"]["agent"]["filters"] = self.edited
        self.assertEqual(audit([self.case], self.record)["All"]["active"], 1)
        with self.assertRaisesRegex(ValueError, "Missing or reordered"):
            audit([self.case], self.record[1:])
        with self.assertRaisesRegex(ValueError, "Extra"):
            audit([self.case], self.record * 2)
        self.record[2]["topics"] = [self.entry, self.entry]
        with self.assertRaisesRegex(ValueError, "Invalid saved"):
            audit([self.case], self.record)
