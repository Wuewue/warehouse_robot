import io
import unittest
from contextlib import redirect_stderr

from core.scenario import load_scenario
from experiments import benchmark_csp, benchmark_search


class BenchmarkTests(unittest.TestCase):
    def test_baselines(self):
        with redirect_stderr(io.StringIO()):
            scenario = load_scenario()
            paths = list(benchmark_search.rows(scenario, "demo"))
            schedules = list(benchmark_csp.rows(scenario, "demo"))
        self.assertEqual([row[5] for row in paths if row[2] == "astar"], [8, 6, 4, 8])
        self.assertIn(("demo", "backtracking", "FEASIBLE"), [row[:3] for row in schedules])
