"""One-way measurements. Visualization and file I/O are outside the timer."""
import csv
import sys

from core.scenario import DEMO, load_scenario
from path_planning import ALGORITHMS, find_path

HEADER = ("case", "task", "algorithm", "found", "moves", "cost", "expanded", "runtime_ms")


def rows(scenario, case_name):
    for algorithm in ALGORITHMS:
        for task in scenario.tasks:
            path = find_path(scenario.grid, scenario.depot, task.pickup, algorithm)
            yield (case_name, task.id, algorithm, path.found, path.moves,
                   path.cost, path.expanded, path.runtime_ms)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    for path in sys.argv[1:] or [DEMO, DEMO.with_name("unreachable.json")]:
        writer.writerows(rows(load_scenario(path), str(path)))
