import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CommandLineTests(unittest.TestCase):
    def run_cli(self, path):
        return subprocess.run(
            [sys.executable, "-m", "crewplanner", str(path)],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
        )

    def test_reads_json_file_with_spaces(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty day.json"
            path.write_text('{"legs":[],"proposals":{},"updates":[]}', encoding="utf-8")
            result = self.run_cli(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {"plans": [
            {"snapshot": "base", "selected": [], "uncovered": [], "status": "COMPLETE"}
        ]})

    def test_read_error_goes_to_stderr(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli(Path(directory) / "missing.json")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("missing.json", result.stderr)

    def test_malformed_json_goes_to_stderr(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("{bad json", encoding="utf-8")
            result = self.run_cli(path)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("bad.json", result.stderr)

    def test_cli_on_feeder_delay_example(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "feeder-delay.json"
        result = self.run_cli(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(len(output["plans"]), 2)
        self.assertEqual(output["plans"][0]["snapshot"], "base")
        self.assertEqual(output["plans"][0]["selected"], ["island", "west"])
        self.assertEqual(output["plans"][1]["snapshot"], "east-delayed")
        self.assertEqual(output["plans"][1]["selected"], ["east", "island"])
