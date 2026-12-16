from core.models import Grid, PathResult, Position
from .common import reconstruct


def dfs(grid: Grid, start: Position, goal: Position) -> PathResult:
    # Stack entries record the incoming edge. Visit on pop for recursive DFS order.
    stack = [(start, None)]
    parent = {}
    expanded = 0
    while stack:
        cell, previous = stack.pop()
        if cell in parent:
            continue
        parent[cell] = previous
        if cell == goal:
            return reconstruct(grid, parent, goal, expanded)
        expanded += 1
        for neighbor in reversed(list(grid.neighbors(cell))):
            if neighbor not in parent:
                stack.append((neighbor, cell))
    return PathResult((), None, expanded)
