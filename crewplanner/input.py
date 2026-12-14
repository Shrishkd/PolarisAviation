import json
from pathlib import Path

from .models import Leg, Scenario, Update


def load_scenario(path: Path) -> Scenario:
    """Read the assignment's well-formed JSON input."""
    with path.open(encoding="utf-8-sig") as source:
        data = json.load(source)
    legs = [Leg(**row) for row in data["legs"]]
    return Scenario(
        legs={leg.id: leg for leg in legs},
        proposals={key: tuple(ids) for key, ids in data["proposals"].items()},
        updates=tuple(Update(**row) for row in data["updates"]),
    )
