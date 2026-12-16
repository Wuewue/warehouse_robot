from collections import deque

from core.models import Grid, PathResult, Position
from .common import reconstruct


def bfs(grid: Grid, start: Position, goal: Position) -> PathResult:
    queue = deque([start])
    parent = {start: None}
    expanded = 0
    while queue:
        cell = queue.popleft()
        if cell == goal:
            return reconstruct(grid, parent, goal, expanded)
        expanded += 1
        for neighbor in grid.neighbors(cell):
            if neighbor not in parent:
                parent[neighbor] = cell
                queue.append(neighbor)
    return PathResult((), None, expanded)
