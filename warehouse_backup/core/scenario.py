"""Read one complete scenario and validate references before running searches."""
import json
from pathlib import Path

from .models import Grid, Robot, Scenario, Slot, Task

DEMO = Path(__file__).resolve().parents[1] / "data" / "demo.json"


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def _fields(obj, required, optional=()):
    _check(isinstance(obj, dict), "Expected a JSON object")
    missing = set(required) - obj.keys()
    extra = obj.keys() - set(required) - set(optional)
    _check(not missing, f"Missing fields: {sorted(missing)}")
    _check(not extra, f"Unknown fields: {sorted(extra)}")


def _ids(items, name, required, optional=()):
    _check(isinstance(items, list) and items, f"{name} must be a nonempty list")
    ids = set()
    for item in items:
        _fields(item, required, optional)
        key = item["id"]
        if name == "slots":
            _check(type(key) is int and key > 0, "Slot IDs must be positive integers")
        else:
            _check(isinstance(key, str) and key.strip(), f"Invalid ID in {name}")
        _check(key not in ids, f"Duplicate ID in {name}: {key}")
        ids.add(key)
    return ids


def _refs(values, valid, name):
    _check(isinstance(values, list), f"{name} must be a list")
    kind = type(next(iter(valid)))
    for value in values:
        _check(type(value) is kind and value in valid, f"Invalid {name}: {value}")
    _check(len(values) == len(set(values)), f"Duplicate entry in {name}")
    return tuple(values)


def parse_scenario(data: dict) -> Scenario:
    _fields(data, ("version", "grid", "depot", "tasks", "robots", "slots"))
    _check(type(data["version"]) is int and data["version"] == 1, "Expected version 1")
    rows = data["grid"]
    _check(isinstance(rows, list) and rows, "Empty or invalid grid")
    for row in rows:
        _check(isinstance(row, str) and row and len(row) == len(rows[0])
               and set(row) <= set(".5#"), "Expected rectangular grid using . 5 #")
    grid = Grid(tuple(rows))

    def position(value):
        _check(isinstance(value, list) and len(value) == 2
               and all(type(n) is int for n in value)
               and grid.walkable(value) and grid.cost(value) == 1,
               f"Depot and pickups must be on ordinary cells: {value}")
        return tuple(value)

    depot = position(data["depot"])
    slot_ids = _ids(data["slots"], "slots", ("id", "duration"))
    robot_ids = _ids(data["robots"], "robots", ("id", "available_slots"))
    task_ids = _ids(data["tasks"], "tasks", ("id", "pickup"),
                    ("earliest_slot", "latest_slot", "eligible_robots", "after"))
    slots = []
    for item in data["slots"]:
        duration = item["duration"]
        _check(type(duration) is int and duration > 0, "Invalid slot duration")
        slots.append(Slot(item["id"], duration))

    robots = tuple(Robot(r["id"], _refs(r["available_slots"], slot_ids, "available_slots"))
                   for r in data["robots"])
    tasks = []
    for t in data["tasks"]:
        first = t.get("earliest_slot", min(slot_ids))
        last = t.get("latest_slot", max(slot_ids))
        _check(type(first) is int and type(last) is int and first in slot_ids
               and last in slot_ids and first <= last, f"Invalid slot window for {t['id']}")
        eligible = (_refs(t["eligible_robots"], robot_ids, "eligible_robots")
                    if "eligible_robots" in t else None)
        after = _refs(t.get("after", []), task_ids, "after")
        _check(t["id"] not in after, "A task cannot depend on itself")
        tasks.append(Task(t["id"], position(t["pickup"]), first, last, eligible, after))
    return Scenario(grid, depot, tuple(tasks), robots, tuple(sorted(slots, key=lambda s: s.id)))


def load_scenario(path: str | Path = DEMO) -> Scenario:
    with Path(path).open(encoding="utf-8-sig") as source:
        return parse_scenario(json.load(source))
