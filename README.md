# Two-Crew Flight Planner

A deterministic flight duty planner that assigns up to two crews to supplied duty proposals across a base timetable and a sequence of cumulative timetable updates. Built with Python 3.10+ using only the standard library.

## Architecture & Workflow

The planner processes each scenario as a linear pipeline: parse the input JSON once, stream cumulative timetable snapshots, select the optimal crew assignment for each snapshot, validate the resulting plan entry, and emit the full JSON output.

```mermaid
flowchart LR
    A["Input JSON"] --> B["input.load_scenario()"]
    B --> C["snapshots.snapshots()"]
    C -->|"base + each update"| D["selection.choose_duties()"]
    D -->|"calls duty_wait()"| E["duties.duty_wait()"]
    D -->|"selected duty IDs"| F["planner.plan_day()"]
    F -->|"self-check"| G["validation.validate_plan()"]
    G -->|"valid Plan dict"| H["CLI stdout (JSON)"]
```

### Module Responsibilities

| Module | Responsibility |
| --- | --- |
| `crewplanner/__main__.py` | CLI entry point (`main`). Parses the input path, handles file/JSON read errors cleanly to `stderr`, and prints `plan_day()` output to `stdout`. |
| `crewplanner/models.py` | Immutable data models (`Leg`, `Update`, `Scenario`) and type definitions (`Timetable`, `Proposals`, `Plan`). |
| `crewplanner/input.py` | `load_scenario()` reads UTF-8 / UTF-8-BOM JSON files into a `Scenario` object. |
| `crewplanner/snapshots.py` | `snapshots()` yields `("base", timetable)` followed by each `Update` applied cumulatively without mutating earlier timetables. |
| `crewplanner/duties.py` | `duty_wait()` checks duty legality (`MIN_CONNECTION = 15`, `MAX_DUTY_SPAN = 90`, station continuity) and returns total connection wait minutes or `None`. |
| `crewplanner/selection.py` | `choose_duties()` evaluates all legal 1-crew and 2-crew disjoint duty combinations (`CREW_LIMIT = 2`) and returns the highest-scoring selection. |
| `crewplanner/validation.py` | `validate_plan()` verifies snapshot label, crew limit, duty legality, leg disjointness, `uncovered` accuracy, and `status` (`COMPLETE` vs `PARTIAL`). |
| `crewplanner/planner.py` | `plan_day()` orchestrates snapshot generation, duty selection, uncovered-leg calculation, and self-validation before returning `{"plans": [...]}`. |

## Rules & Scoring

- **Duty legality (`duty_wait`)**:
  - Total duty span (`last_leg.arrive - first_leg.depart`) must be at most **90 minutes**.
  - Every consecutive leg pair must match stations (`previous.destination == following.origin`) with a connection gap of at least **15 minutes** (`following.depart - previous.arrive >= 15`).
- **Plan selection (`choose_duties`)**:
  - At most **2 crews** (`CREW_LIMIT = 2`), each assigned at most one legal duty, with no overlapping legs.
  - Candidates are ranked lexicographically by:
    1. **Most covered legs** (maximize coverage)
    2. **Fewest crews** (minimize crew count)
    3. **Lowest total connection wait** (minimize idle minutes between legs)
    4. **Sorted duty IDs** (deterministic tie-break)

## Quick Start

Requires Python 3.10 or newer. Run all commands from the repository root:

```sh
# Run on the included feeder-delay example
python -m crewplanner examples/feeder-delay.json

# Run on the assignment example input
python -m crewplanner "Example input.json"

# Run the full unit test suite
python -m unittest discover -v
```

## Example Output

Running `python -m crewplanner "Example input.json"` produces:

| Snapshot | Selected | Uncovered | Status |
| --- | --- | --- | --- |
| `base` | `P1`, `P4` | none | `COMPLETE` |
| `delay-L3` | `P2`, `P4` | `L3` | `PARTIAL` |

Moving `L3`'s arrival to minute 95 pushes `P1` past the 90-minute span limit. Both `P2, P4` and `P3, P4` achieve the optimal delayed score; sorted duty ID iteration deterministically selects `P2, P4`.

## Validating a Proposed Plan

`validate_plan()` checks any plan dictionary against a snapshot's timetable and proposals. A feasible plan with accurate `uncovered` and `status` fields passes validation even if a higher-scoring selection exists.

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

## Project Structure

```text
.
├── crewplanner/
│   ├── __init__.py
│   ├── __main__.py
│   ├── duties.py
│   ├── input.py
│   ├── models.py
│   ├── planner.py
│   ├── selection.py
│   ├── snapshots.py
│   └── validation.py
├── examples/
│   └── feeder-delay.json
├── tests/
│   ├── test_cli.py
│   ├── test_duties.py
│   ├── test_feeder_delay.py
│   ├── test_input.py
│   ├── test_limits.py
│   ├── test_planner.py
│   ├── test_rankings.py
│   ├── test_selection.py
│   ├── test_snapshots.py
│   ├── test_validation.py
│   └── test_worked_example.py
├── DECISIONS.md
├── Example input.json
└── README.md
```
