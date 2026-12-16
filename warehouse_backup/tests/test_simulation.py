import unittest
from dataclasses import replace

from core.models import Grid, Robot
from core.scenario import DEMO, load_scenario
from simulation import simulate


class SimulationTests(unittest.TestCase):
    def test_demo(self):
        result = simulate(load_scenario())
        self.assertEqual(result.schedule.status, "FEASIBLE")
        self.assertEqual({k: t.duration for k, t in result.trips.items()},
                         {"A": 16, "B": 12, "C": 8, "D": 16})

    def test_slot_reduced(self):
        result = simulate(load_scenario(DEMO.with_name("infeasible.json")))
        self.assertEqual(result.schedule.status, "INFEASIBLE")
        self.assertEqual(result.schedule.assignments, {})

    def test_timeout(self):
        result = simulate(load_scenario(), timeout_s=0)
        self.assertEqual(result.schedule.status, "TIMEOUT")
        self.assertEqual(result.schedule.assignments, {})

    def test_unreachable(self):
        result = simulate(load_scenario(DEMO.with_name("unreachable.json")))
        self.assertIsNone(result.trips["X"].duration)
        self.assertEqual(result.schedule.status, "INFEASIBLE")
        self.assertEqual(result.schedule.calls, 0)

    def test_changed_map_recomputes_both_legs(self):
        s = load_scenario()
        rows = list(s.grid.rows)
        rows[2] = "..#.."
        result = simulate(replace(s, grid=Grid(tuple(rows))))
        trip = result.trips["A"]
        self.assertEqual((trip.outward.cost, trip.returning.cost), (12, 12))
        self.assertEqual(result.schedule.status, "INFEASIBLE")

    def test_robot_unavailable(self):
        s = load_scenario()
        robots = (s.robots[0], Robot("R2", (2, 3)))
        self.assertEqual(simulate(replace(s, robots=robots)).schedule.status, "INFEASIBLE")
