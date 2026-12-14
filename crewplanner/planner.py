from .models import Plan, Scenario
from .selection import choose_duties
from .snapshots import snapshots
from .validation import validate_plan


def plan_day(scenario: Scenario) -> dict[str, list[Plan]]:
    plans = []
    for label, timetable in snapshots(scenario):
        selected = choose_duties(timetable, scenario.proposals)
        covered = {leg for duty in selected for leg in scenario.proposals[duty]}
        uncovered = sorted(timetable.keys() - covered)
        entry = Plan(
            snapshot=label,
            selected=selected,
            uncovered=uncovered,
            status="PARTIAL" if uncovered else "COMPLETE",
        )
        if not validate_plan(entry, label, timetable, scenario.proposals):
            raise RuntimeError(f"Planner produced an invalid plan for {label!r}")
        plans.append(entry)
    return {"plans": plans}
