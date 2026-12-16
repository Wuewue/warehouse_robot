"""TV2 owns the scheduling registry. Durations come from the path planner."""
from dataclasses import replace
from math import isfinite
from time import perf_counter

from core.models import Robot, ScheduleResult, Slot, Task
from .backtracking import backtracking
from .constraints import build_domains
from .forward_checking import mrv_fc
from .mrv import mrv

METHODS = {"backtracking": backtracking, "mrv": mrv, "mrv_fc": mrv_fc}


def solve_schedule(tasks: tuple[Task, ...], robots: tuple[Robot, ...],
                   slots: tuple[Slot, ...], durations: dict[str, int],
                   method: str = "backtracking",
                   timeout_s: float | None = None) -> ScheduleResult:
    if method not in METHODS:
        raise ValueError(f"Unknown scheduling method: {method}")
    if timeout_s is not None and (not isfinite(timeout_s) or timeout_s < 0):
        raise ValueError("timeout_s must be finite and nonnegative")
    if (set(durations) != {t.id for t in tasks}
            or any(type(n) is not int or n < 0 for n in durations.values())):
        raise ValueError("Expected one nonnegative integer duration per task")

    begin = perf_counter()
    deadline = None if timeout_s is None else begin + timeout_s
    domains = build_domains(tasks, robots, slots, durations)
    result = METHODS[method](tasks, domains, deadline)
    return replace(result, runtime_ms=(perf_counter() - begin) * 1000)
