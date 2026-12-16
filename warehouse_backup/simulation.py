"""TV3 connects the public APIs. Recompute both legs on every input change."""
from core.models import RoundTrip, Scenario, ScheduleResult, SimulationResult
from path_planning import find_path
from scheduling import solve_schedule


def plan_trips(scenario: Scenario) -> dict[str, RoundTrip]:
    # Always use optimal costs for scheduling, even when the UI compares BFS/DFS.
    grid, depot = scenario.grid, scenario.depot
    return {
        t.id: RoundTrip(find_path(grid, depot, t.pickup, "astar"),
                        find_path(grid, t.pickup, depot, "astar"))
        for t in scenario.tasks
    }


def simulate(scenario: Scenario, method: str = "backtracking",
             timeout_s: float | None = None) -> SimulationResult:
    trips = plan_trips(scenario)
    durations = {}
    for key, trip in trips.items():
        duration = trip.duration
        if duration is None:
            return SimulationResult(trips, ScheduleResult(
                "INFEASIBLE", {}, 0, 0, reason=f"{key}: no round trip"))
        durations[key] = duration
    schedule = solve_schedule(scenario.tasks, scenario.robots, scenario.slots,
                              durations, method=method, timeout_s=timeout_s)
    return SimulationResult(trips, schedule)
