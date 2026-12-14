from .models import Timetable


MIN_CONNECTION = 15
MAX_DUTY_SPAN = 90


def duty_wait(leg_ids: tuple[str, ...], timetable: Timetable) -> int | None:
    """Return total connection minutes, or None if this duty cannot operate."""
    legs = [timetable[key] for key in leg_ids]
    if legs[-1].arrive - legs[0].depart > MAX_DUTY_SPAN:
        return None

    wait = 0
    for previous, following in zip(legs, legs[1:]):
        gap = following.depart - previous.arrive
        if previous.destination != following.origin or gap < MIN_CONNECTION:
            return None
        wait += gap
    return wait
