"""Scenario editing and JSON round-trip support."""
import json
import tkinter as tk
from dataclasses import asdict
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText

from core.scenario import parse_scenario


def encode(s):
    data = asdict(s)
    data["version"] = 1
    data["grid"] = s.grid.rows
    for task in data["tasks"]:
        for field in ("eligible_robots", "latest_slot"):
            if task[field] is None:
                del task[field]
    return json.dumps(data, ensure_ascii=False, indent=2)


def edit(root, scenario, apply):
    view = tk.Toplevel(root)
    view.title("Scenario editor")
    view.transient(root)
    view.grab_set()
    tk.Label(view, text="Edit tasks, robot availability, slots and grid. Coordinates use [row, column].",
             padx=14, pady=10).pack()
    source = ScrolledText(view, font=("Consolas", -14), width=72, height=28, undo=True)
    source.insert("1.0", encode(scenario))
    source.pack(fill="both", expand=True, padx=12)
    source.focus_set()

    def submit():
        try:
            new = parse_scenario(json.loads(source.get("1.0", "end")))
        except ValueError as error:
            messagebox.showerror("Invalid scenario", str(error), parent=view)
            return
        view.destroy()
        apply(new)

    tk.Button(view, text="Apply and recalculate", command=submit, padx=10, pady=4,
              bg="#00786e", fg="white", relief="flat").pack(pady=10)
