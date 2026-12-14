import unittest

from crewplanner.models import Leg, Scenario, Update
from crewplanner.planner import plan_day


class InputLimitTests(unittest.TestCase):
    def test_full_size_day_with_repeated_updates_to_one_leg(self):
        legs = {str(i): Leg(str(i), "X", "X", 20 * i, 20 * i + 5) for i in reversed(range(10))}
        duties = {key: (key,) for key in legs}
        duties.update({"early": ("0", "1", "2"), "late": ("7", "8", "9")})
        updates = tuple(Update(str(i), "0", 0, arrival) for i, arrival in enumerate([6, 5, 6, 5, 6]))
        plans = plan_day(Scenario(legs, duties, updates))["plans"]
        self.assertEqual([p["snapshot"] for p in plans], ["base", "0", "1", "2", "3", "4"])
        self.assertEqual([len(p["uncovered"]) for p in plans], [4, 6, 4, 6, 4, 6])
        self.assertTrue(all(p["status"] == "PARTIAL" for p in plans))
