from itertools import combinations

from .duties import duty_wait
from .models import Proposals, Timetable


CREW_LIMIT = 2


def choose_duties(timetable: Timetable, proposals: Proposals) -> list[str]:
    """Maximize covered legs, then minimize crews and total connection minutes."""
    legal = {}
    for duty_id in sorted(proposals):
        legs = proposals[duty_id]
        wait = duty_wait(legs, timetable)
        if wait is not None:
            legal[duty_id] = (frozenset(legs), wait)

    best = ()
    best_score = (0, 0, 0)
    for crew_count in range(1, CREW_LIMIT + 1):
        for ids in combinations(legal, crew_count):
            covered = set()
            total_wait = 0
            for duty_id in ids:
                legs, wait = legal[duty_id]
                if covered.intersection(legs):
                    break
                covered.update(legs)
                total_wait += wait
            else:
                score = (len(covered), -crew_count, -total_wait)
                if score > best_score:
                    best, best_score = ids, score
    return list(best)
