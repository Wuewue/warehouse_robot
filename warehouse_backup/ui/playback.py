"""Pure timeline functions. All times here are simulated minutes."""
from bisect import bisect_right
from dataclasses import dataclass
from itertools import accumulate

from core.models import Position, Scenario, SimulationResult


@dataclass(frozen=True)
class Journey:
    robot: str
    task: str
    cells: tuple[Position, ...]
    arrivals: tuple[int, ...]
    pickup_time: int

    def sample(self, minute: float):
        """Return interpolated grid position and current phase for one robot."""
        index = bisect_right(self.arrivals, max(0, minute)) - 1
        if index == len(self.cells) - 1:
            return self.cells[-1], "home"
        start, end = self.arrivals[index:index + 2]
        ratio = (minute - start) / (end - start)
        a, b = self.cells[index:index + 2]
        point = tuple(x + (y - x) * ratio for x, y in zip(a, b))
        return point, "out" if minute < self.pickup_time else "back"


def timeline(scenario: Scenario, result: SimulationResult):
    """Group simultaneous departures. Leave unused minutes idle within each slot."""
    if result.schedule.status != "FEASIBLE":
        return []
    slots = {s.id: [] for s in scenario.slots}
    for key, (robot, slot_id) in sorted(result.schedule.assignments.items()):
        trip = result.trips[key]
        cells = trip.outward.path + trip.returning.path[1:]
        times = tuple(accumulate((scenario.grid.cost(p) for p in cells[1:]), initial=0))
        slots[slot_id].append(Journey(robot, key, cells, times, trip.outward.cost))
    return [(s, slots[s.id]) for s in scenario.slots if slots[s.id]]
