from core.models import ScheduleResult, Task
from .backtracking import search
from .constraints import Domains


def mrv(tasks: tuple[Task, ...], domains: Domains,
        deadline: float | None) -> ScheduleResult:
    """Count legal choices against the partial assignment at each node."""
    return search(tasks, domains, deadline, use_mrv=True, forward=False)
