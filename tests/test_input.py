import unittest
from pathlib import Path

from crewplanner.input import load_scenario


class InputTests(unittest.TestCase):
    def test_reads_json_and_preserves_duty_order(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "feeder-delay.json"
        scenario = load_scenario(path)
        self.assertEqual(scenario.proposals["west"], ("W", "O"))
        self.assertEqual(scenario.legs["E"].arrive, 18)
        self.assertEqual(scenario.updates[0].arrive, 30)
