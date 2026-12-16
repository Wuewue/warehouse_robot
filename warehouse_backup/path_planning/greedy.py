from heapq import heappop, heappush

from core.models import Grid, PathResult, Position
from .common import manhattan, reconstruct


def greedy(grid: Grid, start: Position, goal: Position) -> PathResult:
    queue = [(manhattan(start, goal), start)]
    parent = {start: None}
    expanded = 0
    while queue:
        _, cell = heappop(queue)
        if cell == goal:
            return reconstruct(grid, parent, goal, expanded)
        expanded += 1
        for neighbor in grid.neighbors(cell):
            if neighbor not in parent:
                parent[neighbor] = cell
                heappush(queue, (manhattan(neighbor, goal), neighbor))
    return PathResult((), None, expanded)
