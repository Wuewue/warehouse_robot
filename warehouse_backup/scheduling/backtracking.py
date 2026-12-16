"""One search engine keeps the stopping and counting rules identical."""
from time import perf_counter

from core.models import Assignment, ScheduleResult, Task
from .constraints import Domains, compatible


def search(tasks: tuple[Task, ...], domains: Domains, deadline: float | None,
           *, use_mrv: bool, forward: bool) -> ScheduleResult:
    chosen: dict[str, Assignment] = {}
    calls = backtracks = 0
    by_id = {t.id: t for t in tasks}

    def check_time():
        if deadline is not None and perf_counter() >= deadline:
            raise TimeoutError

    def legal(task, pair):
        return all(compatible(task, pair, by_id[key], value)
                   for key, value in chosen.items())

    def select(current):
        if not use_mrv:
            return tasks[len(chosen)]
        # Forward checking already maintains each remaining legal domain.
        sizes = {}
        for task in tasks:
            if task.id in chosen:
                continue
            check_time()
            values = current[task.id]
            sizes[task] = len(values) if forward else sum(legal(task, p) for p in values)
            if sizes[task] == 0:
                return task
        return min(sizes, key=sizes.get)

    def prune(current, task, value):
        # A separate mapping per branch restores the previous domains on return.
        child = {}
        for key, pairs in current.items():
            if key in chosen:
                continue
            check_time()
            child[key] = [p for p in pairs if compatible(task, value, by_id[key], p)]
            if not child[key]:
                return None
        return child

    def visit(current):
        nonlocal calls, backtracks
        check_time()
        calls += 1
        if len(chosen) == len(tasks):
            return True
        task = select(current)
        for pair in current[task.id]:
            check_time()
            if not forward and not legal(task, pair):
                continue
            chosen[task.id] = pair
            child = prune(current, task, pair) if forward else current
            if child is not None and visit(child):
                return True
            del chosen[task.id]
            backtracks += 1
        check_time()
        return False

    try:
        check_time()
        for key, values in domains.items():
            if not values:
                return ScheduleResult("INFEASIBLE", {}, 0, 0,
                                      reason=f"{key}: no eligible robot/slot pair")
        if visit(domains):
            return ScheduleResult("FEASIBLE", chosen, calls, backtracks)
        return ScheduleResult("INFEASIBLE", {}, calls, backtracks,
                              reason="No assignment meets all constraints")
    except TimeoutError:
        return ScheduleResult("TIMEOUT", {}, calls, backtracks,
                              reason="CSP time limit reached. Feasibility unknown.")


def backtracking(tasks: tuple[Task, ...], domains: Domains,
                 deadline: float | None) -> ScheduleResult:
    return search(tasks, domains, deadline, use_mrv=False, forward=False)
