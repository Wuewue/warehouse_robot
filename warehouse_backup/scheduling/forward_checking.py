from core.models import ScheduleResult, Task
from .backtracking import search
from .constraints import Domains


def mrv_fc(tasks: tuple[Task, ...], domains: Domains,
           deadline: float | None) -> ScheduleResult:
    """Choose the smallest remaining domain and propagate each assignment."""
    return search(tasks, domains, deadline, use_mrv=True, forward=True)
