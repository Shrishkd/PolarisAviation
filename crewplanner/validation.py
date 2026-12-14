from .duties import duty_wait
from .models import Proposals, Timetable
from .selection import CREW_LIMIT


def _distinct_strings(value: object) -> bool:
    return (
        isinstance(value, list)
        and all(isinstance(item, str) for item in value)
        and len(value) == len(set(value))
    )


def validate_plan(
    plan: object, snapshot: str, timetable: Timetable, proposals: Proposals
) -> bool:
    """Check a JSON plan entry against the caller's snapshot, including reporting."""
    if not isinstance(plan, dict) or plan.get("snapshot") != snapshot:
        return False
    selected = plan.get("selected")
    if not _distinct_strings(selected) or len(selected) > CREW_LIMIT:
        return False

    covered = set()
    for duty_id in selected:
        legs = proposals.get(duty_id)
        if legs is None or duty_wait(legs, timetable) is None:
            return False
        if covered.intersection(legs):
            return False
        covered.update(legs)

    omitted = timetable.keys() - covered
    uncovered = plan.get("uncovered")
    return (
        _distinct_strings(uncovered)
        and set(uncovered) == omitted
        and plan.get("status") == ("PARTIAL" if omitted else "COMPLETE")
    )
