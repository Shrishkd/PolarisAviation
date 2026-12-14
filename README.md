# Two-crew flight planner

Choose up to two supplied duties for each version of a day's timetable. The CLI
prints one JSON object containing the base plan followed by a plan for each
update in input order.

## Run

Use Python 3.10 or newer. The planner and tests use the standard library.
Run these commands from the repository root.

```sh
python -m crewplanner examples/feeder-delay.json
python -m unittest discover -v
```

To run the assignment attachment locally, use
`python -m crewplanner "Example input.json"`. Each input
contains a `legs` array, a `proposals` object mapping duty IDs to ordered leg
IDs, and an `updates` array. Times are integer minutes from midnight.
The reader assumes the assignment's well-formed input.

## Read the result

| Snapshot in the supplied file | Selected | Uncovered | Status |
| --- | --- | --- | --- |
| `base` | P1, P4 | none | COMPLETE |
| `delay-L3` | P2, P4 | L3 | PARTIAL |

Moving L3's arrival to minute 95 pushes P1 past the 90-minute span limit.
P3 and P4 also achieve the best delayed score. The planner iterates duty IDs
in sorted order to make the result repeatable when all scoring criteria tie.

## Validate a proposed plan

`validate_plan` accepts a single JSON entry as a Python dictionary, the
expected snapshot name, that snapshot's timetable, and the supplied proposals.
It returns a boolean. Feasible plans with accurate reporting pass even if
another selection could cover more flights.

```python
from pathlib import Path
from crewplanner.input import load_scenario
from crewplanner.snapshots import snapshots
from crewplanner.validation import validate_plan

scenario = load_scenario(Path("examples/feeder-delay.json"))
timetables = dict(snapshots(scenario))
entry = {
    "snapshot": "east-delayed",
    "selected": ["east", "island"],
    "uncovered": ["W"],
    "status": "PARTIAL",
}
assert validate_plan(entry, "east-delayed", timetables["east-delayed"], scenario.proposals)
```
