"""Isolated fixtures for TV2. These durations never enter the simulator."""
import unittest

from core.models import Robot, Slot, Task
from core.scenario import load_scenario
from scheduling import METHODS, solve_schedule


class SchedulingTests(unittest.TestCase):
    def test_demo_constraints(self):
        s = load_scenario()
        durations = {"A": 16, "B": 12, "C": 8, "D": 16}
        for method in METHODS:
            with self.subTest(method=method):
                result = solve_schedule(s.tasks, s.robots, s.slots, durations, method)
                self.assertEqual(result.status, "FEASIBLE")
                pairs = result.assignments
                self.assertEqual(set(pairs), set(durations))
                self.assertEqual(len(set(pairs.values())), 4)
                self.assertEqual(pairs["A"][1], 1)
                self.assertEqual(pairs["D"][1], 1)
                self.assertGreater(pairs["B"][1], pairs["A"][1])
                self.assertEqual(pairs["C"][0], "R2")
                for key, (robot, slot) in pairs.items():
                    self.assertIn(robot, ("R1", "R2"))
                    self.assertLessEqual(durations[key], {1: 16, 2: 12, 3: 16}[slot])

    def test_predecessor_listed_last(self):
        tasks = (Task("B", (0, 0), after=("A",)), Task("A", (0, 0)))
        result = solve_schedule(tasks, (Robot("X", (1, 2)),),
                                (Slot(1, 2), Slot(2, 2)), {"A": 2, "B": 2})
        self.assertEqual(result.assignments, {"A": ("X", 1), "B": ("X", 2)})

    def test_conflict_requires_search(self):
        tasks = (Task("A", (0, 0)), Task("B", (0, 0)))
        result = solve_schedule(tasks, (Robot("X", (1,)),), (Slot(1, 2),),
                                {"A": 1, "B": 1})
        self.assertEqual(result.status, "INFEASIBLE")
        self.assertEqual(result.assignments, {})
        self.assertGreater(result.backtracks, 0)

    def test_missing_duration(self):
        s = load_scenario()
        with self.assertRaises(ValueError):
            solve_schedule(s.tasks, s.robots, s.slots, {})
