from core.models import Grid, PathResult, Position
from .ucs import weighted_search


def astar(grid: Grid, start: Position, goal: Position) -> PathResult:
    """Manhattan is consistent because every edge costs at least one minute."""
    return weighted_search(grid, start, goal, use_heuristic=True)
