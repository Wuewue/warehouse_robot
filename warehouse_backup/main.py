"""Warehouse dispatch CLI and desktop entry point."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from core.scenario import DEMO, load_scenario
from path_planning import ALGORITHMS, find_path
from scheduling import METHODS
from simulation import simulate


def main():
    parser = argparse.ArgumentParser(description="Warehouse robot simulator")
    parser.add_argument("scenario", nargs="?", type=Path, default=DEMO)
    parser.add_argument("--method", choices=METHODS, default="backtracking")
    parser.add_argument("--timeout", type=float, default=5, help="CSP time limit in seconds")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gui", action="store_true", help="Open the desktop simulator")
    mode.add_argument("--json", action="store_true", help="Print detailed machine-readable results")
    mode.add_argument("--routes", choices=ALGORITHMS, help="Inspect one-way paths without scheduling")
    args = parser.parse_args()
    try:
        scenario = load_scenario(args.scenario)
        if args.routes:
            for task in scenario.tasks:
                route = find_path(scenario.grid, scenario.depot, task.pickup, args.routes)
                print(f"{task.id}  {args.routes}  {route.moves} moves  {route.cost} min  "
                      f"{route.expanded} expanded  {route.runtime_ms:.4f} ms")
                print(route.path if route.found else "No path")
            return
        result = simulate(scenario, args.method, args.timeout)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.gui:
        from ui.dashboard import launch
        launch(scenario, result, args.method, args.timeout)
        return
    schedule = result.schedule
    if args.json:
        payload = asdict(result)
        for key, trip in result.trips.items():
            payload["trips"][key]["duration"] = trip.duration
            for name in ("outward", "returning"):
                leg = getattr(trip, name)
                payload["trips"][key][name].update(found=leg.found, moves=leg.moves)
        print(json.dumps(payload, indent=2))
        return
    print(f"{schedule.status}  {schedule.reason}".rstrip())
    print("Task     Out    Back   Total   Robot / Slot")
    for key, trip in result.trips.items():
        pair = schedule.assignments.get(key)
        label = f"{pair[0]} / {pair[1]}" if pair else "-"
        print(f"{key:<7} {str(trip.outward.cost):>4} {str(trip.returning.cost):>7} "
              f"{str(trip.duration):>7}   {label}")
    print(f"CSP: {schedule.calls} calls, {schedule.backtracks} backtracks, "
          f"{schedule.runtime_ms:.3f} ms")


if __name__ == "__main__":
    main()
