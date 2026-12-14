import unittest
from unittest.mock import patch

from crewplanner.models import Leg, Scenario, Update
from crewplanner.planner import plan_day
from crewplanner.validation import validate_plan


class WorkedExampleTests(unittest.TestCase):
    def test_example_results_and_validation_on_each_timetable(self):
        # Reproduce the published example without depending on the local attachment.
        legs = [
            Leg("L1", "A", "B", 0, 20), Leg("L2", "B", "C", 35, 55),
            Leg("L3", "C", "D", 70, 90), Leg("L4", "X", "Y", 8, 30),
            Leg("L5", "Y", "Z", 45, 65),
        ]
        scenario = Scenario(
            {leg.id: leg for leg in legs},
            {"P1": ("L1", "L2", "L3"), "P2": ("L1", "L2"),
             "P3": ("L2", "L3"), "P4": ("L4", "L5")},
            (Update("delay-L3", "L3", 70, 95),),
        )
        with patch("crewplanner.planner.validate_plan", wraps=validate_plan) as validator:
            base, delayed = plan_day(scenario)["plans"]
        self.assertEqual(base, {
            "snapshot": "base", "selected": ["P1", "P4"], "uncovered": [], "status": "COMPLETE"
        })
        self.assertEqual(delayed, {
            "snapshot": "delay-L3", "selected": ["P2", "P4"],
            "uncovered": ["L3"], "status": "PARTIAL"
        })
        self.assertEqual(
            [(call.args[1], call.args[2]["L3"].arrive) for call in validator.call_args_list],
            [("base", 90), ("delay-L3", 95)],
        )
