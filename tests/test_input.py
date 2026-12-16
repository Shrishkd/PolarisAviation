import json
import tempfile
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

    def test_reads_utf8_with_bom(self):
        payload = '{"legs":[{"id":"a","origin":"X","destination":"Y","depart":0,"arrive":10}],"proposals":{"p":["a"]},"updates":[]}'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bom.json"
            path.write_bytes(b"\xef\xbb\xbf" + payload.encode("utf-8"))
            scenario = load_scenario(path)
        self.assertEqual(scenario.legs["a"].origin, "X")
        self.assertEqual(scenario.proposals["p"], ("a",))

    def test_invalid_json_raises_decode_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(json.JSONDecodeError):
                load_scenario(path)
