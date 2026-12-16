"""Stable Python API. All times are minutes except runtime_ms and timeout_s."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Position = tuple[int, int]  # (row, column), zero-based
Assignment = tuple[str, int]  # (robot_id, slot_id)
Status = Literal["FEASIBLE", "INFEASIBLE", "TIMEOUT"]


@dataclass(frozen=True)
class Grid:
    rows: tuple[str, ...]

    def walkable(self, pos: Position) -> bool:
        r, c = pos
        return (0 <= r < len(self.rows) and 0 <= c < len(self.rows[r])
                and self.rows[r][c] != "#")

    def cost(self, pos: Position) -> int:
        """Cost to enter a walkable cell."""
        r, c = pos
        return 5 if self.rows[r][c] == "5" else 1

    def neighbors(self, pos: Position):
        r, c = pos
        for other in ((r - 1, c), (r, c + 1), (r + 1, c), (r, c - 1)):
            if self.walkable(other):
                yield other


@dataclass(frozen=True)
class Task:
    id: str
    pickup: Position
    earliest_slot: int = 1
    latest_slot: int | None = None
    eligible_robots: tuple[str, ...] | None = None
    after: tuple[str, ...] = ()


@dataclass(frozen=True)
class Robot:
    id: str
    available_slots: tuple[int, ...]


@dataclass(frozen=True)
class Slot:
    id: int
    duration: int


@dataclass(frozen=True)
class Scenario:
    grid: Grid
    depot: Position
    tasks: tuple[Task, ...]
    robots: tuple[Robot, ...]
    slots: tuple[Slot, ...]


@dataclass(frozen=True)
class PathResult:
    path: tuple[Position, ...]  # includes both endpoints, empty if unreachable
    cost: int | None
    expanded: int
    runtime_ms: float = 0.0

    @property
    def found(self) -> bool:
        return bool(self.path)

    @property
    def moves(self) -> int | None:
        return len(self.path) - 1 if self.found else None


@dataclass(frozen=True)
class RoundTrip:
    outward: PathResult
    returning: PathResult

    @property
    def duration(self) -> int | None:
        a, b = self.outward.cost, self.returning.cost
        return None if a is None or b is None else a + b


@dataclass(frozen=True)
class ScheduleResult:
    status: Status
    assignments: dict[str, Assignment]
    calls: int
    backtracks: int
    runtime_ms: float = 0.0
    reason: str = ""


@dataclass(frozen=True)
class SimulationResult:
    trips: dict[str, RoundTrip]
    schedule: ScheduleResult
