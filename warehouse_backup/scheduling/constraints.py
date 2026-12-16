"""Unary constraints build the initial domains. Binary checks work in either order."""
from core.models import Assignment, Robot, Slot, Task

Domains = dict[str, list[Assignment]]


def build_domains(tasks: tuple[Task, ...], robots: tuple[Robot, ...],
                  slots: tuple[Slot, ...], durations: dict[str, int]) -> Domains:
    return {
        task.id: [
            (robot.id, slot.id)
            for slot in slots
            if slot.duration >= durations[task.id]
            and slot.id >= task.earliest_slot
            and (task.latest_slot is None or slot.id <= task.latest_slot)
            for robot in robots
            if slot.id in robot.available_slots
            and (task.eligible_robots is None or robot.id in task.eligible_robots)
        ]
        for task in tasks
    }


def compatible(a: Task, x: Assignment, b: Task, y: Assignment) -> bool:
    return (x != y
            and (b.id not in a.after or x[1] > y[1])
            and (a.id not in b.after or y[1] > x[1]))
