import unittest

from core.models import Grid
from core.scenario import load_scenario
from path_planning import ALGORITHMS, find_path


class PathTests(unittest.TestCase):
    def test_weighted_map(self):
        scenario = load_scenario()
        grid = scenario.grid
        start, goal = scenario.depot, scenario.tasks[0].pickup
        for name in ALGORITHMS:
            with self.subTest(algorithm=name):
                result = find_path(grid, start, goal, name)
                self.assertTrue(result.found)
                self.assertEqual((result.path[0], result.path[-1]), (start, goal))
                for a, b in zip(result.path, result.path[1:]):
                    self.assertIn(b, grid.neighbors(a))
                self.assertEqual(result.cost, sum(grid.cost(p) for p in result.path[1:]))
                self.assertGreaterEqual(result.runtime_ms, 0)
                if name in ("astar", "ucs"):
                    self.assertEqual((result.moves, result.cost), (8, 8))
                if name == "bfs":
                    self.assertEqual((result.moves, result.cost), (4, 12))

    def test_same_cell(self):
        result = find_path(Grid((".",)), (0, 0), (0, 0))
        self.assertEqual(result.path, ((0, 0),))
        self.assertEqual((result.moves, result.cost, result.expanded), (0, 0, 0))

    def test_no_path(self):
        result = find_path(Grid((".#.",)), (0, 0), (0, 2))
        self.assertFalse(result.found)
        self.assertIsNone(result.cost)
        self.assertIsNone(result.moves)

    def test_cost_is_paid_on_entry(self):
        grid = Grid((".5",))
        self.assertEqual(find_path(grid, (0, 0), (0, 1)).cost, 5)
        self.assertEqual(find_path(grid, (0, 1), (0, 0)).cost, 1)
