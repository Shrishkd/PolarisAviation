from itertools import combinations, product
import unittest

from crewplanner.models import Leg
from crewplanner.selection import choose_duties


class RankingCrossCheck(unittest.TestCase):
    def test_every_subset_of_a_hand_scored_duty_catalog(self):
        timetable = {
            key: Leg(key, "X", "X", start, start + 5)
            for key, start in zip("abcde", range(0, 100, 20))
        }
        # Connection waits calculated from the fixture independently of the planner.
        catalog = {
            "A": (("a",), 0), "D": (("d",), 0), "BC": (("b", "c"), 15),
            "AE": (("a", "e"), 75), "AD": (("a", "d"), 55),
            "ABC": (("a", "b", "c"), 30), "CDE": (("c", "d", "e"), 30),
        }

        def rank(ids):
            flown = [leg for duty in ids for leg in catalog[duty][0]]
            if len(set(flown)) != len(flown):
                return (-1, 0, 0)
            return (len(flown), -len(ids), -sum(catalog[duty][1] for duty in ids))

        for size in range(len(catalog) + 1):
            for available in combinations(catalog, size):
                proposals = {key: catalog[key][0] for key in available}
                # Each crew independently chooses a duty or stays idle.
                assignments = product((None, *available), repeat=2)
                best = max(rank([duty for duty in pair if duty is not None]) for pair in assignments)
                with self.subTest(available=available):
                    self.assertEqual(rank(choose_duties(timetable, proposals)), best)
