"""Tk desktop app. Keep route comparisons independent from A* dispatch costs."""
import tkinter as tk
from dataclasses import replace
from pathlib import Path
from time import perf_counter
from tkinter import filedialog, messagebox, ttk

from core.scenario import DEMO, load_scenario
from path_planning import ALGORITHMS, find_path
from scheduling import METHODS
from simulation import simulate
from . import editor
from .map_view import COLORS, Floor
from .playback import timeline

NAVY = "#102f45"
TEAL = "#00786e"
MUTED = "#506a7e"
BG = "#eef3f6"
PAPER = "white"
BLUE = "#1864b8"
NAMES = {"bfs": "BFS", "dfs": "DFS", "ucs": "UCS", "greedy": "Greedy", "astar": "A*"}
SOLVERS = {"backtracking": "Backtracking", "mrv": "BT + MRV", "mrv_fc": "BT + MRV + FC"}


def bar(parent, color=PAPER, pad=0):
    frame = tk.Frame(parent, bg=color)
    frame.pack(fill="x", pady=pad)
    return frame


def label(parent, text, size=13, color=NAVY, bold=False, side="left", **kwargs):
    widget = tk.Label(parent, text=text, bg=parent["bg"], fg=color,
                      font=("Segoe UI", -size, "bold" if bold else "normal"), **kwargs)
    widget.pack(side=side, padx=3)
    return widget


def button(frame, text, action, primary=False):
    b = tk.Button(frame, text=text, command=action, cursor="hand2", relief="flat", bd=0,
                  padx=11, pady=6, bg=TEAL if primary else "#e3edf2",
                  fg=PAPER if primary else NAVY, activebackground="#c0e4de",
                  font=("Segoe UI", -13, "bold"))
    b.pack(side="left", padx=3)
    return b


def combo(frame, values, width, handler):
    widget = ttk.Combobox(frame, state="readonly", values=list(values), width=width)
    widget.pack(side="left", padx=4)
    widget.bind("<<ComboboxSelected>>", lambda _: handler())
    if values:
        widget.current(0)
    return widget


def table(parent, height, wide=False):
    frame = tk.Frame(parent, bg=PAPER)
    frame.pack(fill="both", expand=True, padx=4, pady=4)
    view = ttk.Treeview(frame, show="headings", height=height, selectmode="browse")
    for direction, side, fill, callback in [("vertical", "right", "y", view.yview),
                                            ("horizontal", "bottom", "x", view.xview)]:
        if direction == "horizontal" and not wide:
            continue
        scroll = ttk.Scrollbar(frame, orient=direction, command=callback)
        scroll.pack(side=side, fill=fill)
        view.configure(**{"yscrollcommand" if direction == "vertical" else "xscrollcommand": scroll.set})
    view.pack(fill="both", expand=True)
    view.tag_configure("alt", background="#f0f6f8")
    return view


def populate(view, headings, data):
    view.delete(*view.get_children())
    view.configure(columns=list(range(len(headings))))
    for i, (heading, size) in enumerate(headings):
        view.column(i, width=size, minwidth=size, anchor="center")
        view.heading(i, text=heading)
    for i, row in enumerate(data):
        view.insert("", "end", values=row, tags=("alt",) if i%2 else ())


def display(value):
    return "No path" if value is None else value


class Dashboard:
    def __init__(self, root, scenario, result, method, timeout_s):
        self.root = root
        self.original = scenario
        self.timer = None
        self.method = method
        self.timeout = timeout_s
        root.title("Warehouse  /  Robot dispatch")
        root.configure(bg=BG)
        root.geometry("1100x720")
        root.minsize(970, 650)
        root.option_add("*TCombobox*Listbox.font", ("Segoe UI", -13))
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", -13), rowheight=24, background=PAPER,
                        fieldbackground=PAPER, foreground=NAVY, borderwidth=0)
        style.map("Treeview", background=[("selected", "#bee6dc")],
                  foreground=[("selected", NAVY)])
        style.configure("Treeview.Heading", font=("Segoe UI", -12, "bold"),
                        background="#e1edf1", foreground=NAVY, padding=5, relief="flat")
        style.configure("TCombobox", padding=4, arrowsize=12)
        root.option_add("*TCombobox.font", ("Segoe UI", -13))
        header = bar(root, NAVY)
        header.configure(padx=17, pady=13)
        label(header, "WAREHOUSE", 19, PAPER, True)
        label(header, "  /  Robot dispatch", 16, "#acccdc")
        actions = tk.Frame(header, bg=NAVY)
        actions.pack(side="right")
        button(actions, "Open JSON", self.open)
        button(actions, "Edit scenario", self.edit)
        button(actions, "Save as", self.save)
        button(actions, "Reset", self.reset)
        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=14)
        body.rowconfigure(0, weight=1)
        for i, weight in enumerate((44, 56)):
            body.columnconfigure(i, weight=weight, uniform="body")
        left = tk.Frame(body, bg=PAPER, padx=12, pady=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        right = tk.Frame(body, bg=PAPER, padx=12, pady=10)
        right.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        top = bar(left)
        label(top, "Floor plan", 20, bold=True)
        self.dim = label(top, "", 12, MUTED, side="right")
        controls = bar(left, pad=6)
        label(controls, "Task", color=MUTED)
        self.task = combo(controls, [], 8, self.preview)
        self.direction = combo(controls, ["Outbound", "Return"], 10, self.preview)
        self.algo = combo(controls, NAMES.values(), 9, self.preview)
        self.algo.set("A*")
        self.floor = Floor(left, self.change_cell)
        self.floor.pack(fill="both", expand=True)
        label(bar(left), "S  Depot      Teal  Pickup      Amber  5 min      Dark  Shelf", 12, MUTED)
        label(bar(left), "Click a free cell or shelf to cycle floor, shelf and slow aisle.", 12, MUTED)
        self.caption = label(bar(left, pad=6), "", 13, TEAL, True)
        controls = bar(left)
        self.play = button(controls, "Play schedule", self.toggle, True)
        label(controls, "Speed", 12, MUTED)
        self.speed = combo(controls, ["1x", "2x", "4x", "8x"], 4, lambda: None)
        self.speed.set("2x")
        self.clock = label(controls, "", 12, NAVY, True, "right")

        top = bar(right)
        label(top, "Schedule", 20, bold=True)
        self.status = label(top, "", 15, TEAL, True, "right")
        controls = bar(right, pad=5)
        self.solver = combo(controls, SOLVERS.values(), 16, self.recalculate)
        self.solver.set(SOLVERS[method])
        label(controls, "Limit (s)", 12, MUTED)
        self.limit = tk.StringVar(value="" if timeout_s is None else str(timeout_s))
        ttk.Entry(controls, textvariable=self.limit, width=6).pack(side="left", padx=3)
        button(controls, "Recalculate", self.recalculate, True)
        controls = bar(right, pad=3)
        self.slot = combo(controls, [], 9, self.show_slot)
        self.minutes = tk.StringVar()
        self.duration = ttk.Entry(controls, textvariable=self.minutes, width=5)
        self.duration.pack(side="left")
        self.duration.bind("<Return>", lambda _: self.recalculate())
        label(controls, "min", 12, MUTED)
        self.robot = combo(controls, [], 7, self.availability)
        self.avail = button(controls, "", self.toggle_robot)
        self.reason = label(bar(right, pad=3), "", 12, MUTED, wraplength=465, justify="left")
        self.schedule = table(right, 2, wide=True)
        self.schedule.bind("<ButtonRelease-1>", self.pick_slot)
        label(bar(right), "Round trips  /  A* costs in minutes", 14, bold=True)
        self.trips = table(right, 4)
        self.trips.bind("<<TreeviewSelect>>", self.pick_task)
        label(bar(right), "Route comparison  /  select a row to inspect", 14, bold=True)
        self.compare = table(right, 5)
        self.compare.bind("<<TreeviewSelect>>", self.pick_algorithm)
        self.commit(scenario, result)

    def commit(self, scenario, result=None):
        self.stop()
        previous = self.task.get()
        if result is None:
            result = simulate(scenario, self.method, self.timeout)
        self.s, self.result = scenario, result
        self.limit.set("" if self.timeout is None else str(self.timeout))
        self.task.configure(values=[t.id for t in scenario.tasks])
        self.task.current(next((i for i,t in enumerate(scenario.tasks) if t.id == previous), 0))
        self.slot.configure(values=[f"Slot {s.id}" for s in scenario.slots])
        self.robot.configure(values=[r.id for r in scenario.robots])
        for widget in (self.slot, self.robot):
            if widget.current() < 0:
                widget.current(0)
        self.show_slot()
        self.dim.configure(text=f"{len(scenario.grid.rows)} x {len(scenario.grid.rows[0])}   /   "
                                f"{len(scenario.robots)} robots   /   {len(scenario.tasks)} tasks")
        schedule = result.schedule
        ok = schedule.status == "FEASIBLE"
        self.status.configure(text=schedule.status, fg=TEAL if ok else "#b84a17")
        self.play.configure(state="normal" if ok else "disabled")
        self.reason.configure(text=schedule.reason or
                              f"{schedule.calls} calls     /     {schedule.backtracks} backtracks"
                              f"     /     {schedule.runtime_ms:.3f} ms     /     Click an assignment to view")
        self.by_pair = {pair: key for key, pair in schedule.assignments.items()}

        def value(r, slot):
            if slot.id not in r.available_slots:
                return "Off"
            key = self.by_pair.get((r.id, slot.id))
            if key:
                return f"{key}  /  {result.trips[key].duration}m"
            return "Idle" if ok else "-"

        populate(self.schedule, [("Robot", 66)] + [(f"S{t.id}  ({t.duration}m)", 92)
                 for t in scenario.slots], [[r.id] + [value(r, t) for t in scenario.slots]
                 for r in scenario.robots])
        populate(self.trips, [("Task", 55), ("Out", 66), ("Back", 66), ("Total", 66),
                              ("Robot", 60), ("Slot", 55)],
                 [(key, display(t.outward.cost), display(t.returning.cost), display(t.duration),
                   *schedule.assignments.get(key, ("-", "-"))) for key, t in result.trips.items()])
        self.preview()

    def preview(self):
        self.stop()
        self.clock.configure(text="")
        index = self.task.current()
        if index < 0:
            return
        task = self.s.tasks[index]
        start, goal = self.s.depot, task.pickup
        if self.direction.current():
            start, goal = goal, start
        self.routes = {k: find_path(self.s.grid, start, goal, k) for k in ALGORITHMS}
        populate(self.compare, [("Method", 82), ("Moves", 70), ("Min", 70),
                                ("Expanded", 90), ("ms", 80)],
                 [(NAMES[k], display(p.moves), display(p.cost), p.expanded,
                   f"{p.runtime_ms:.3f}") for k, p in self.routes.items()])
        self.show_route()

    def show_route(self):
        algo = list(NAMES)[self.algo.current()]
        p = self.routes[algo]
        self.floor.draw(self.s, [(p.path, BLUE)])
        details = f"{p.moves} moves    /    {p.cost} min" if p.found else "No path"
        self.caption.configure(text=f"{self.algo.get()}    /    {self.direction.get()}    /    {details}")

    def pick_slot(self, event):
        row = self.schedule.identify_row(event.y)
        i = int(self.schedule.identify_column(event.x)[1:]) - 2
        if row and 0 <= i < len(self.s.slots):
            robot = self.s.robots[self.schedule.index(row)]
            key = self.by_pair.get((robot.id, self.s.slots[i].id))
            if key:
                self.task.set(key)
                self.algo.set("A*")
                self.preview()

    def pick_task(self, event):
        if self.trips.selection():
            self.task.current(self.trips.index(self.trips.selection()[0]))
            self.preview()

    def pick_algorithm(self, event):
        if self.compare.selection():
            self.stop()
            self.algo.current(self.compare.index(self.compare.selection()[0]))
            self.show_route()

    def show_slot(self):
        self.minutes.set(str(self.s.slots[self.slot.current()].duration))
        self.availability()

    def availability(self):
        slot = self.s.slots[self.slot.current()]
        active = slot.id in self.s.robots[self.robot.current()].available_slots
        self.avail.configure(text="Set off duty" if active else "Set available")

    def recalculate(self):
        try:
            value = int(self.minutes.get())
            if value <= 0:
                raise ValueError("Slot duration must be positive")
            timeout = float(self.limit.get()) if self.limit.get().strip() else None
            method = list(METHODS)[self.solver.current()]
            slots = list(self.s.slots)
            i = self.slot.current()
            slots[i] = replace(slots[i], duration=value)
            scenario = replace(self.s, slots=tuple(slots))
            result = simulate(scenario, method, timeout)
        except ValueError as exc:
            self.solver.set(SOLVERS[self.method])
            self.limit.set("" if self.timeout is None else str(self.timeout))
            self.show_slot()
            messagebox.showerror("Check duration and time limit", str(exc), parent=self.root)
            return
        self.method, self.timeout = method, timeout
        self.commit(scenario, result)

    def toggle_robot(self):
        robots = list(self.s.robots)
        i = self.robot.current()
        active = set(robots[i].available_slots)
        active.symmetric_difference_update([self.s.slots[self.slot.current()].id])
        robots[i] = replace(robots[i], available_slots=tuple(sorted(active)))
        self.commit(replace(self.s, robots=tuple(robots)))

    def change_cell(self, r, c):
        if (r,c) in {self.s.depot, *(t.pickup for t in self.s.tasks)}:
            return
        grid = list(self.s.grid.rows)
        row = grid[r]
        cell = {".": "#", "#": "5", "5": "."}[row[c]]
        grid[r] = row[:c] + cell + row[c+1:]
        self.commit(replace(self.s, grid=replace(self.s.grid, rows=tuple(grid))))

    def edit(self):
        self.stop()
        self.show_route()
        editor.edit(self.root, self.s, self.commit)

    def open(self):
        filename = filedialog.askopenfilename(initialdir=DEMO.parent, filetypes=[("JSON","*.json")])
        if filename:
            try:
                scenario = load_scenario(filename)
            except (ValueError, OSError) as error:
                messagebox.showerror("Could not open scenario", str(error))
                return
            self.original = scenario
            self.reset()

    def save(self):
        filename = filedialog.asksaveasfilename(defaultextension=".json",
                                                filetypes=[("JSON","*.json")])
        if filename:
            try:
                Path(filename).write_text(editor.encode(self.s), encoding="utf-8")
            except OSError as error:
                messagebox.showerror("Could not save scenario", str(error))

    def reset(self):
        self.algo.set("A*")
        self.direction.current(0)
        self.commit(self.original)
        self.slot.current(0)
        self.robot.current(0)
        self.show_slot()

    def stop(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.play.configure(text="Play schedule")
        self.clock.configure(text="")

    def toggle(self):
        if self.timer is not None:
            self.stop()
            self.show_route()
            return
        self.plan = timeline(self.s, self.result)
        if self.plan:
            self.play.configure(text="Stop")
            self.algo.set("A*")
            self.begin_slot(0)

    def begin_slot(self, index):
        self.slot_index = index
        _, jobs = self.plan[index]
        self.floor.draw(self.s, [(job.cells, COLORS[i % len(COLORS)]) for i, job in enumerate(jobs)])
        self.elapsed = 0
        self.last = perf_counter()
        self.tick()

    def tick(self):
        slot, jobs = self.plan[self.slot_index]
        now = perf_counter()
        self.elapsed += (now - self.last) * int(self.speed.get()[0])
        self.last = now
        minute = min(slot.duration, self.elapsed)
        self.floor.markers(jobs, minute)
        self.clock.configure(text=f"S{slot.id}   {minute:.1f} / {slot.duration}m")
        self.caption.configure(text="     ".join(
            f"{job.robot} > {job.task}  {job.sample(minute)[1]}" for job in jobs))
        if minute < slot.duration:
            self.timer = self.root.after(35, self.tick)
        elif self.slot_index + 1 < len(self.plan):
            self.timer = self.root.after(450, self.begin_slot, self.slot_index+1)
        else:
            self.timer = None
            self.play.configure(text="Play schedule")
            self.clock.configure(text="Complete")


def launch(scenario, result, method, timeout_s):
    root = tk.Tk()
    Dashboard(root, scenario, result, method, timeout_s)
    root.mainloop()
