"""One set of A* durations per instance, outside all three CSP timers."""
import csv
import sys

from core.scenario import DEMO, load_scenario
from scheduling import METHODS, solve_schedule
from simulation import plan_trips

HEADER = ("case", "method", "status", "calls", "backtracks", "runtime_ms")


def rows(scenario, case_name):
    durations = {key: trip.duration for key, trip in plan_trips(scenario).items()}
    if None in durations.values():
        raise ValueError(f"{case_name}: unreachable pickup, no CSP instance")
    for method in METHODS:
        result = solve_schedule(scenario.tasks, scenario.robots, scenario.slots,
                                durations, method=method, timeout_s=5)
        yield (case_name, method, result.status, result.calls,
               result.backtracks, result.runtime_ms)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    for path in sys.argv[1:] or [DEMO, DEMO.with_name("infeasible.json")]:
        writer.writerows(rows(load_scenario(path), str(path)))
