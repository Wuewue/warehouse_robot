# Intelligent Warehouse Robot Management System

Independent backup for the Chapter 3 project. The Python program runs offline.
Use Python 3.11+ with Tkinter on a desktop. The CLI and experiments do not require Tk.
No pip installation is needed.

## Start here

Extract the entire ZIP first. On Windows, double-click **Run Demo.cmd** or run these commands
from the folder containing main.py.

```console
python main.py --gui
python main.py --method mrv_fc
python main.py --routes bfs
python main.py --json
python main.py data/infeasible.json
python main.py data/unreachable.json
python main.py --timeout 0
```

The GUI and CLI use a five-second CSP limit by default. A zero limit on the reachable demo
returns TIMEOUT. The GUI accepts a blank limit to disable the deadline.
Only use that option on small instances. Solving happens synchronously.

- [Vietnamese demo script](docs/DEMO_VI.md) includes the required live sequence.
- [English project report](docs/Project_Report.pdf) covers formulation, pseudocode, experiments and limits.
- [Offline comparison tables and charts](results/comparison.html) open locally in a browser.
- [Python API and JSON input conventions](docs/API.md) document the shared interfaces.
- [Example](data/demo.json) and [schema](data/scenario.schema.json) define scenario version 1.

## Desktop controls

Select a task and an outbound or return leg. Pick a search method or click its comparison row.
The schedule always uses separately computed A* legs. The preview can show a slower route
without invalidating a correct feasibility decision. Click an assigned timetable cell for its A* path.
Use **Play schedule** to animate all robots in each occupied slot. One simulated minute
takes one second at 1x. During playback a slow cell takes five times as long to enter.
Playback omits wholly idle slots. **Stop** returns to the route preview.

Select a slot, edit minutes and press Enter or **Recalculate**. The availability button
toggles the selected robot in that slot. Clicking an ordinary cell cycles through shelf,
slow and ordinary. Depot and pickup cells are protected. Use **Edit scenario** for full JSON
editing, including task locations, eligibility, slot windows and precedence.
**Save as** exports the applied inputs. **Reset** restores the last opened scenario.
Open another JSON file to switch scenarios. The schema file describes inputs and is not a scenario.

## Verify and reproduce

```console
python -m unittest discover -v
python -m tests.gui_smoke
python -m experiments.run --repeats 7
python -m experiments.benchmark_search data/demo.json
python -m experiments.benchmark_csp data/cases/csp_8_conflict.json
```

The second command requires a working desktop. It exercises the Tk controls in an invisible window.
The third command regenerates 21 files under data/cases/ and overwrites measured CSVs, the environment
note and comparison.html in results/. The PDF describes the original run and remains unchanged.
Times depend on the machine. The raw CSVs record every measured repetition, and the short CSVs
contain medians. Do not change supplied inputs in place when reproducing the report.

## Scope

This is an educational simulator for a finite grid and small to medium CSPs. Pickup and unloading
take zero minutes. Robots can share a cell. A feasible schedule is sufficient. There is no physical
control, collision avoidance or global timetable optimization. Recursive scheduling is intended
for coursework sizes. Very large instances may hit Python's recursion limit.

The implementation and report were prepared with AI assistance. Review the algorithms, update the
report with your team's own analysis and follow your course's disclosure rules before submission.
