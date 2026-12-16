"""Deterministic scenario suite for the course comparisons."""
import json
from pathlib import Path
from random import Random

from core.scenario import DEMO, parse_scenario
from path_planning import find_path

CASES = DEMO.parent / "cases"
SEED = 317


def search_case(size, density, weighted, blocked):
    # Choose obstacles first. The two cost variants share the exact same shelves.
    rng = Random(SEED + 100 * size + density)
    start, goal = [0, 0], [size - 1, size - 1]
    case = dict(version=1, depot=start, tasks=[dict(id="P", pickup=goal)],
                robots=[dict(id="R1", available_slots=[1])],
                slots=[dict(id=1, duration=10 * size * size)])
    while True:
        cells = [["#" if rng.randrange(100) < density else "." for _ in range(size)]
                 for _ in range(size)]
        cells[0][0] = cells[-1][-1] = "."
        case["grid"] = ["".join(row) for row in cells]
        s = parse_scenario(case)
        if find_path(s.grid, s.depot, s.tasks[0].pickup, "bfs").found:
            break
    if weighted:
        for row in cells:
            for i, cell in enumerate(row):
                if cell == "." and rng.random() < .25:
                    row[i] = "5"
        cells[0][0] = cells[-1][-1] = "."
    if blocked:
        cells[-1][-2] = cells[-2][-1] = "#"
    case["grid"] = ["".join(row) for row in cells]
    return case


def csp_case(count, conflict):
    # Consecutive waves have increasing slot IDs. Each robot has its own chain.
    nr = count // 4 + 1
    ns = nr + 1
    ids = list(range(1, ns + 1))
    robots = [dict(id=f"R{i+1}", available_slots=ids) for i in range(nr)]
    slots = [dict(id=i, duration=24) for i in ids]
    tasks = []
    for i in range(count):
        wave, robot = divmod(i, nr)
        task = dict(id=f"T{i+1}", pickup=[1 + i // 4, 1 + i % 4],
                    earliest_slot=wave+1, latest_slot=min(wave+2, ns))
        if wave:
            task["after"] = [f"T{i+1-nr}"]
        if i % 3 != 0:
            task["eligible_robots"] = [robots[robot]["id"]]
        tasks.append(task)
    if conflict:
        # Force the last two tasks onto a single pair. Every unary domain is nonempty.
        for t in tasks[-2:]:
            t.update(eligible_robots=["R1"], earliest_slot=ns, latest_slot=ns)
    return dict(version=1, grid=["....."] * 5, depot=[0, 0],
                robots=robots, slots=slots, tasks=tasks)


def suite():
    for n in (10, 20, 50):
        for density in (10, 30):
            for weighted in (False, True):
                label = "weighted" if weighted else "uniform"
                yield f"grid_{n}_{density}_{label}", search_case(n, density, weighted, False)
        yield f"grid_{n}_30_blocked", search_case(n, 30, True, True)
    for count in (4, 8, 12):
        for conflict in (False, True):
            label = "conflict" if conflict else "feasible"
            yield f"csp_{count}_{label}", csp_case(count, conflict)


def generate():
    CASES.mkdir(exist_ok=True)
    for key, data in suite():
        parse_scenario(data)
        path = CASES / (key + ".json")
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        yield path


if __name__ == "__main__":
    for output in generate():
        print(output.name)
