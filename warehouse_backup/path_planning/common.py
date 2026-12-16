"""Path reconstruction is identical for all frontier policies."""
from core.models import Grid, PathResult, Position


def reconstruct(grid: Grid, parent: dict[Position, Position | None],
                goal: Position, expanded: int) -> PathResult:
    cells = [goal]
    cost = 0
    while parent[cells[-1]] is not None:
        cost += grid.cost(cells[-1])
        cells.append(parent[cells[-1]])
    return PathResult(tuple(reversed(cells)), cost, expanded)


def manhattan(a: Position, b: Position) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
