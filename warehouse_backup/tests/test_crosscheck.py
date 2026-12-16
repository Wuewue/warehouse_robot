"""Independent oracles for small instances and invariants for the full suite."""
import itertools
import random
import unittest
from dataclasses import replace

from core.models import Grid, Robot, Slot, Task
from core.scenario import load_scenario, parse_scenario
from experiments.generate import suite
from path_planning import ALGORITHMS, find_path
from scheduling import METHODS, solve_schedule
from simulation import simulate
from ui.playback import timeline


def valid(tasks, robots, slots, durations, answer):
    """Check the specification directly without calling the CSP constraint code."""
    free = {r.id: r.available_slots for r in robots}
    lengths = {s.id: s.duration for s in slots}
    if set(answer) != {t.id for t in tasks} or len(set(answer.values())) != len(tasks):
        return False
    for t in tasks:
        r, s = answer[t.id]
        if s not in free[r] or durations[t.id] > lengths[s]:
            return False
        if s < t.earliest_slot or (t.latest_slot is not None and s > t.latest_slot):
            return False
        if t.eligible_robots is not None and r not in t.eligible_robots:
            return False
        if any(answer[p][1] >= s for p in t.after):
            return False
    return True


class CrossChecks(unittest.TestCase):
    def test_random_exhaustive_schedules(self):
        rng = random.Random(43)
        slots = (Slot(1, 2), Slot(2, 4), Slot(3, 3))
        pairs = list(itertools.product(("A", "B"), (1, 2, 3)))
        for case in range(60):
            robots = (Robot("A", (1, 2, 3)), Robot("B", rng.choice([(1, 3), (1, 2, 3)])))
            tasks = tuple(Task(str(i), (0, 0), rng.choice([1, 1, 2]), rng.choice([2, 3]),
                               rng.choice([None, ("A",), ("B",)]),
                               (str(i-1),) if i and rng.random() < .4 else ())
                          for i in range(3))
            durations = {t.id: rng.randint(0, 4) for t in tasks}
            args = (tasks, robots, slots, durations)
            exists = any(valid(*args, dict(zip(durations, perm)))
                         for perm in itertools.permutations(pairs, 3))
            for method in METHODS:
                with self.subTest(case=case, method=method):
                    r = solve_schedule(*args, method)
                    self.assertEqual(r.status, "FEASIBLE" if exists else "INFEASIBLE")
                    if exists:
                        self.assertTrue(valid(*args, r.assignments))
                    else:
                        self.assertFalse(r.assignments)

    def test_shortest_paths_against_relaxation(self):
        rng = random.Random(77)
        for _ in range(35):
            g = Grid(tuple("".join(rng.choices("...5#", k=5)) for _ in range(4)))
            cells = [p for p in itertools.product(range(4), range(5)) if g.walkable(p)]
            start, end = cells[0], cells[-1]
            # Bellman-Ford relaxation with both unit and entry costs.
            costs, steps = {start: 0}, {start: 0}
            for _ in range(len(cells)-1):
                for a in cells:
                    for b in g.neighbors(a):
                        if a in costs:
                            costs[b] = min(costs.get(b, 999), costs[a] + g.cost(b))
                            steps[b] = min(steps.get(b, 999), steps[a] + 1)
            for name in ALGORITHMS:
                route = find_path(g, start, end, name)
                self.assertEqual(route.found, end in costs)
                if name in ("ucs", "astar"):
                    self.assertEqual(route.cost, costs.get(end))
                if name == "bfs":
                    self.assertEqual(route.moves, steps.get(end))
                if route.found:
                    self.assertEqual((route.path[0], route.path[-1]), (start, end))
                    self.assertEqual(route.cost, sum(g.cost(p) for p in route.path[1:]))
                    for a, b in zip(route.path, route.path[1:]):
                        self.assertIn(b, g.neighbors(a))

    def test_all_methods_stop_cleanly(self):
        s = load_scenario()
        for name in METHODS:
            r = simulate(s, name, 0)
            self.assertEqual(r.schedule.status, "TIMEOUT")
            self.assertEqual(timeline(s, r), [])
        for name in ALGORITHMS:
            self.assertEqual(find_path(s.grid, s.depot, s.depot, name).moves, 0)
            self.assertFalse(find_path(Grid((".#.",)), (0, 0), (0, 2), name).found)

    def test_experiment_cases(self):
        for key, data in suite():
            s = parse_scenario(data)
            if key.startswith("grid"):
                routes = {name: find_path(s.grid, s.depot, s.tasks[0].pickup, name)
                          for name in ALGORITHMS}
                self.assertEqual({p.found for p in routes.values()}, {"blocked" not in key})
                self.assertEqual(routes["astar"].cost, routes["ucs"].cost)
            else:
                for method in METHODS:
                    r = simulate(s, method)
                    self.assertEqual(r.schedule.status,
                                     "INFEASIBLE" if "conflict" in key else "FEASIBLE")
                    if r.schedule.assignments:
                        durations = {k: v.duration for k, v in r.trips.items()}
                        self.assertTrue(valid(s.tasks, s.robots, s.slots, durations,
                                              r.schedule.assignments))

    def test_animation(self):
        s = load_scenario()
        r = simulate(s)
        plan = timeline(s, r)
        self.assertEqual([len(j) for _, j in plan], [2, 2])
        for slot, journeys in plan:
            for journey in journeys:
                self.assertEqual(journey.sample(0)[0], s.depot)
                self.assertEqual(journey.sample(slot.duration), (s.depot, "home"))
                trip = r.trips[journey.task]
                self.assertEqual(journey.sample(journey.pickup_time)[0], trip.outward.path[-1])
                self.assertEqual(journey.arrivals[-1], trip.duration)
        slow = replace(s, grid=Grid((".5.",)), tasks=(Task("Z", (0, 2)),))
        journey = timeline(slow, simulate(slow))[0][1][0]
        self.assertEqual(journey.arrivals, (0, 5, 6, 11, 12))
        self.assertEqual(journey.sample(2.5)[0], (0, .5))
