import unittest

from crewplanner.models import Leg, Scenario, Update
from crewplanner.snapshots import snapshots


class SnapshotTests(unittest.TestCase):
    def test_base_and_cumulative_updates_preserve_earlier_timetables(self):
        scenario = Scenario(
            legs={
                "L1": Leg("L1", "A", "B", 0, 20),
                "L2": Leg("L2", "B", "C", 40, 60),
            },
            proposals={"P1": ("L1", "L2")},
            updates=(
                Update("delay-L1", "L1", 5, 25),
                Update("delay-L2", "L2", 45, 70),
                Update("recover-L1", "L1", 0, 20),
            ),
        )

        result = list(snapshots(scenario))
        self.assertEqual(
            [label for label, _ in result],
            ["base", "delay-L1", "delay-L2", "recover-L1"],
        )

        base, delay_l1, delay_l2, recover_l1 = (tt for _, tt in result)

        # Base timetable remains unchanged
        self.assertEqual(base["L1"].depart, 0)
        self.assertEqual(base["L1"].arrive, 20)
        self.assertEqual(base["L2"].depart, 40)

        # First update changes only L1
        self.assertEqual((delay_l1["L1"].depart, delay_l1["L1"].arrive), (5, 25))
        self.assertEqual((delay_l1["L2"].depart, delay_l1["L2"].arrive), (40, 60))

        # Second update retains L1's delayed times and updates L2
        self.assertEqual((delay_l2["L1"].depart, delay_l2["L1"].arrive), (5, 25))
        self.assertEqual((delay_l2["L2"].depart, delay_l2["L2"].arrive), (45, 70))

        # Third update restores L1 while keeping L2's delayed times and route metadata
        self.assertEqual((recover_l1["L1"].depart, recover_l1["L1"].arrive), (0, 20))
        self.assertEqual((recover_l1["L2"].depart, recover_l1["L2"].arrive), (45, 70))
        self.assertEqual(recover_l1["L1"].origin, "A")
        self.assertEqual(recover_l1["L1"].destination, "B")

        # Original scenario legs are not mutated
        self.assertEqual(scenario.legs["L2"].arrive, 60)

    def test_no_updates_yields_only_base(self):
        scenario = Scenario(
            legs={"L1": Leg("L1", "A", "B", 10, 30)},
            proposals={},
            updates=(),
        )
        result = list(snapshots(scenario))
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0][0], "base")
        self.assertEqual(result[0][1]["L1"], Leg("L1", "A", "B", 10, 30))
