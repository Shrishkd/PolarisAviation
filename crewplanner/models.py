from dataclasses import dataclass
from typing import TypedDict


@dataclass(frozen=True)
class Leg:
    id: str
    origin: str
    destination: str
    depart: int
    arrive: int


@dataclass(frozen=True)
class Update:
    name: str
    leg: str
    depart: int
    arrive: int


Timetable = dict[str, Leg]
Proposals = dict[str, tuple[str, ...]]


@dataclass(frozen=True)
class Scenario:
    legs: Timetable
    proposals: Proposals
    updates: tuple[Update, ...]


class Plan(TypedDict):
    snapshot: str
    selected: list[str]
    uncovered: list[str]
    status: str
