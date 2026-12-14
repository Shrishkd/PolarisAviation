import unittest

from crewplanner.models import Leg
from crewplanner.validation import validate_plan


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.legs = {
            "a": Leg("a", "X", "Y", 0, 10),
            "b": Leg("b", "Y", "Z", 25, 40),
            "c": Leg("c", "X", "Z", 25, 35),
        }
        self.duties = {"A": ("a",), "B": ("b",), "C": ("c",),
                       "AB": ("a", "b"), "AC": ("a", "c")}
        self.entry = {"snapshot": "base", "selected": ["A"], "uncovered": ["c", "b"],
                      "status": "PARTIAL"}

    def accepts(self, entry):
        return validate_plan(entry, "base", self.legs, self.duties)

    def test_accepts_feasible_suboptimal_plan(self):
        self.assertTrue(self.accepts(self.entry))

    def test_rejects_bad_label_ids_crew_count_overlap_and_legality(self):
        for change in [
            {"snapshot": "old"}, {"selected": ["missing"]}, {"selected": ["A", "A"]},
            {"selected": ["A", "B", "C"], "uncovered": [], "status": "COMPLETE"},
            {"selected": ["A", "AB"], "uncovered": ["c"]},
            {"selected": ["AC"], "uncovered": ["b"]},
        ]:
            with self.subTest(change=change):
                self.assertFalse(self.accepts(self.entry | change))

    def test_checks_every_reported_omission_and_status(self):
        for change in [
            {"uncovered": ["b"]}, {"uncovered": ["a", "b", "c"]},
            {"uncovered": ["b", "c", "b"]}, {"uncovered": ["c", "unknown"]},
            {"status": "COMPLETE"}, {"status": "partial"},
        ]:
            with self.subTest(change=change):
                self.assertFalse(self.accepts(self.entry | change))

    def test_rejects_malformed_json_entries(self):
        for entry in [None, {}, [], self.entry | {"selected": "A"},
                      self.entry | {"uncovered": [[]]}, self.entry | {"selected": [{}]}]:
            with self.subTest(entry=entry):
                self.assertFalse(self.accepts(entry))
