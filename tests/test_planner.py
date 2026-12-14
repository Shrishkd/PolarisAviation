import unittest
from unittest.mock import patch

from crewplanner.models import Leg, Scenario, Update
from crewplanner.planner import plan_day
from crewplanner.snapshots import snapshots
from crewplanner.validation import validate_plan


class PlannerTests(unittest.TestCase):
    def test_empty_timetable_and_empty_proposals(self):
        scenario = Scenario({}, {}, ())
        self.assertEqual(plan_day(scenario)["plans"], [
            {"snapshot": "base", "selected": [], "uncovered": [], "status": "COMPLETE"}
        ])
        scenario = Scenario({"a": Leg("a", "X", "Y", 0, 5)}, {}, ())
        self.assertEqual(plan_day(scenario)["plans"][0], {
            "snapshot": "base", "selected": [], "uncovered": ["a"], "status": "PARTIAL"
        })

    def test_updates_accumulate_and_stale_duty_is_rejected(self):
        scenario = Scenario(
            {"a": Leg("a", "X", "Y", 0, 10), "b": Leg("b", "Y", "Z", 25, 40)},
            {"both": ("a", "b")},
            (Update("later-a", "a", 0, 15), Update("later-b", "b", 29, 45),
             Update("restored", "b", 30, 45)),
        )
        entries = plan_day(scenario)["plans"]
        self.assertEqual([p["snapshot"] for p in entries],
                         ["base", "later-a", "later-b", "restored"])
        self.assertEqual([p["selected"] for p in entries], [["both"], [], [], ["both"]])
        states = dict(snapshots(scenario))
        stale = entries[0] | {"snapshot": "later-a"}
        self.assertFalse(validate_plan(stale, "later-a", states["later-a"], scenario.proposals))
        self.assertEqual(states["base"]["a"].arrive, 10)
        self.assertEqual(plan_day(scenario)["plans"], entries)

    def test_validation_failure_stops_output(self):
        with patch("crewplanner.planner.validate_plan", return_value=False):
            with self.assertRaisesRegex(RuntimeError, "base"):
                plan_day(Scenario({}, {}, ()))
