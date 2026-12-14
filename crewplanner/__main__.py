import argparse
import json
import sys
from pathlib import Path

from .input import load_scenario
from .planner import plan_day


def main() -> int:
    parser = argparse.ArgumentParser(description="Choose flight duties for two crews.")
    parser.add_argument("input", type=Path, help="path to the timetable JSON file")
    args = parser.parse_args()
    try:
        scenario = load_scenario(args.input)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        parser.exit(2, f"Cannot read {args.input}: {error}\n")
    json.dump(plan_day(scenario), sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
