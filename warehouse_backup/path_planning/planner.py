"""TV1 owns the search registry and measurement policy."""
from dataclasses import replace
from time import perf_counter

from core.models import Grid, PathResult, Position
from .astar import astar
from .bfs import bfs
from .dfs import dfs
from .greedy import greedy
from .ucs import ucs

ALGORITHMS = {"bfs": bfs, "dfs": dfs, "ucs": ucs, "greedy": greedy, "astar": astar}


def find_path(grid: Grid, start: Position, goal: Position,
              algorithm: str = "astar") -> PathResult:
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    if not grid.walkable(start) or not grid.walkable(goal):
        raise ValueError("Endpoints must be walkable cells")
    search = ALGORITHMS[algorithm]
    begin = perf_counter()
    result = search(grid, start, goal)
    return replace(result, runtime_ms=(perf_counter() - begin) * 1000)
