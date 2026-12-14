from collections.abc import Iterator
from dataclasses import replace

from .models import Scenario, Timetable


def snapshots(scenario: Scenario) -> Iterator[tuple[str, Timetable]]:
    timetable = scenario.legs.copy()
    yield "base", timetable
    for update in scenario.updates:
        leg = replace(timetable[update.leg], depart=update.depart, arrive=update.arrive)
        timetable = timetable | {leg.id: leg}
        yield update.name, timetable
