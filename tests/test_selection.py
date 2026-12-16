import unittest

from crewplanner.models import Leg
from crewplanner.selection import choose_duties


class SelectionTests(unittest.TestCase):
    def test_longest_first_loses_coverage(self):
        # The three-leg duty blocks both two-leg duties.
        legs = {
            key: Leg(key, "X", "X", start, start + 5)
            for key, start in zip("abcde", [0, 20, 40, 60, 80])
        }
        duties = {"long": ("a", "b", "c"), "left": ("a", "d"), "right": ("b", "e")}
        self.assertEqual(set(choose_duties(legs, duties)), {"left", "right"})

    def test_one_crew_wins_before_wait_is_compared(self):
        legs = {"a": Leg("a", "X", "Y", 0, 5), "b": Leg("b", "Y", "Z", 80, 85)}
        duties = {"left": ("a",), "right": ("b",), "together": ("a", "b")}
        self.assertEqual(choose_duties(legs, duties), ["together"])

    def test_lower_wait_wins_at_equal_coverage_and_crew_count(self):
        legs = {
            "a": Leg("a", "X", "Y", 0, 5),
            "b": Leg("b", "Y", "Z", 20, 30),
            "c": Leg("c", "Y", "W", 35, 40),
        }
        duties = {"first": ("a", "c"), "second": ("a", "b")}
        self.assertEqual(choose_duties(legs, duties), ["second"])

    def test_tie_breaks_by_sorted_duty_id(self):
        legs = {
            "a": Leg("a", "X", "Y", 0, 10),
            "b": Leg("b", "Y", "Z", 25, 35),
            "c": Leg("c", "Y", "W", 25, 35),
        }
        duties = {
            "z_duty": ("a", "b"),
            "a_duty": ("a", "c"),
        }
        self.assertEqual(choose_duties(legs, duties), ["a_duty"])

    def test_overlapping_duties_fall_back_to_single_crew(self):
        legs = {
            "a": Leg("a", "X", "Y", 0, 10),
            "b": Leg("b", "Y", "Z", 25, 35),
        }
        duties = {"d1": ("a",), "d2": ("a", "b")}
        self.assertEqual(choose_duties(legs, duties), ["d2"])

    def test_no_legal_duties_returns_empty(self):
        legs = {"a": Leg("a", "X", "Y", 0, 100)}
        duties = {"too_long": ("a",)}
        self.assertEqual(choose_duties(legs, duties), [])
