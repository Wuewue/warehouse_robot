from heapq import heappop, heappush

from core.models import Grid, PathResult, Position
from .common import manhattan, reconstruct


def weighted_search(grid: Grid, start: Position, goal: Position, *,
                    use_heuristic: bool) -> PathResult:
    def estimate(cell):
        return manhattan(cell, goal) if use_heuristic else 0

    frontier = [(estimate(start), 0, start)]
    best = {start: 0}
    parent = {start: None}
    expanded = 0
    while frontier:
        _, cost, cell = heappop(frontier)
        if cost != best[cell]:
            continue
        if cell == goal:
            return reconstruct(grid, parent, goal, expanded)
        expanded += 1
        for neighbor in grid.neighbors(cell):
            candidate = cost + grid.cost(neighbor)
            if candidate < best.get(neighbor, float("inf")):
                best[neighbor] = candidate
                parent[neighbor] = cell
                heappush(frontier, (candidate + estimate(neighbor), candidate, neighbor))
    return PathResult((), None, expanded)


def ucs(grid: Grid, start: Position, goal: Position) -> PathResult:
    return weighted_search(grid, start, goal, use_heuristic=False)
