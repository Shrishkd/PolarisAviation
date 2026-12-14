import unittest
from dataclasses import replace

from crewplanner.duties import duty_wait
from crewplanner.models import Leg


class DutyTests(unittest.TestCase):
    def setUp(self):
        self.legs = {
            "a": Leg("a", "X", "Y", 0, 30),
            "b": Leg("b", "Y", "Z", 45, 90),
        }

    def test_exact_span_and_connection_are_legal(self):
        self.assertEqual(duty_wait(("a", "b"), self.legs), 15)

    def test_fourteen_minutes_is_too_short(self):
        self.legs["b"] = replace(self.legs["b"], depart=44)
        self.assertIsNone(duty_wait(("a", "b"), self.legs))

    def test_stations_and_supplied_order_matter(self):
        self.assertIsNone(duty_wait(("b", "a"), self.legs))
        self.legs["b"] = replace(self.legs["b"], origin="X")
        self.assertIsNone(duty_wait(("a", "b"), self.legs))

    def test_single_leg_span(self):
        for arrival, expected in [(90, 0), (91, None)]:
            with self.subTest(arrival=arrival):
                self.legs["a"] = replace(self.legs["a"], arrive=arrival)
                self.assertEqual(duty_wait(("a",), self.legs), expected)
