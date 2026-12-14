import unittest
from pathlib import Path

from crewplanner.input import load_scenario
from crewplanner.planner import plan_day
from crewplanner.snapshots import snapshots
from crewplanner.validation import validate_plan


class FeederDelayTests(unittest.TestCase):
    def test_later_feeder_arrival_wins_on_wait_alone(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "feeder-delay.json"
        scenario = load_scenario(path)
        base, delayed = plan_day(scenario)["plans"]
        self.assertEqual(set(base["selected"]), {"west", "island"})
        self.assertEqual(base["uncovered"], ["E"])
        self.assertEqual(set(delayed["selected"]), {"east", "island"})
        self.assertEqual(delayed["uncovered"], ["W"])

        # The previous choice still passes feasibility after the change.
        old_choice = base | {"snapshot": "east-delayed"}
        timetable = dict(snapshots(scenario))["east-delayed"]
        self.assertTrue(validate_plan(old_choice, "east-delayed", timetable, scenario.proposals))
