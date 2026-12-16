"""Vector floor plan. Animation updates robot markers without repainting the grid."""
import tkinter as tk
from math import cos, sin, tau

COLORS = ("#00786e", "#ba4d1b", "#604eb8", "#155cab", "#8a406b")


class Floor(tk.Canvas):
    def __init__(self, parent, on_edit):
        super().__init__(parent, width=370, height=345, highlightthickness=0, bg="white")
        self.state = None
        self.on_edit = on_edit
        self.bind("<Configure>", lambda event: self.redraw())
        self.bind("<Button-1>", self.click)

    def click(self, event):
        if not self.state:
            return
        row = int((event.y - self.oy) // self.size)
        col = int((event.x - self.ox) // self.size)
        rows = self.state[0].grid.rows
        if 0 <= row < len(rows) and 0 <= col < len(rows[0]):
            self.on_edit(row, col)

    def center(self, cell):
        r, c = cell
        return self.ox + (c + .5) * self.size, self.oy + (r + .55) * self.size

    def draw(self, scenario, paths):
        self.state = scenario, paths
        self.redraw()

    def redraw(self):
        if not self.state:
            return
        self.delete("all")
        s, paths = self.state
        rows = s.grid.rows
        h, w = self.winfo_height(), self.winfo_width()
        u = self.size = max(.01, min((w-12)/len(rows[0]), (h-12)/len(rows)))
        self.ox = (w - u * len(rows[0])) / 2
        self.oy = (h - u * len(rows)) / 2
        labels = {s.depot: "S"}
        for t in s.tasks:
            pos = t.pickup
            labels[pos] = labels[pos] + "/" + t.id if pos in labels else t.id
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                x, y = self.ox + c*u, self.oy + r*u
                color = {".": "#edf2f5", "5": "#ffdda0", "#": "#354e62"}[cell]
                if (r, c) in labels:
                    color = "#bfdfff" if (r, c) == s.depot else "#b9e7dc"
                gap = min(u*.04, 1.6)
                self.create_rectangle(x+gap, y+gap, x+u-gap, y+u-gap, fill=color, outline="")
                if cell == "#" and u > 22:
                    for j in (.27, .5, .73):
                        self.create_line(x+.2*u, y+j*u, x+.8*u, y+j*u,
                                         width=max(1, u*.065), fill="#587388")
        for path, color in paths:
            if len(path) < 2:
                continue
            points = [self.center(p) for p in path]
            self.create_line(*points, fill=color, width=max(1.3, min(4, u*.075)),
                             capstyle="round", joinstyle="round", arrow="last",
                             arrowshape=(min(10,u*.3), min(11,u*.34), min(5,u*.15)))
            if u > 25:
                for x, y in points[:-1]:
                    self.create_oval(x-3, y-3, x+3, y+3, fill="white", outline=color, width=2)
        if u >= 17:
            for r, row in enumerate(rows):
                for c, cell in enumerate(row):
                    label = labels.get((r, c), "5" if cell == "5" else "")
                    if label:
                        size = min(16, int(u*.28), int(u*1.25/len(label)))
                        self.create_text(self.ox+(c+.14)*u, self.oy+(r+.21)*u, anchor="w",
                                         text=label, font=("Segoe UI", -max(8,size), "bold"),
                                         fill="#102e46")
        else:
            for cell in labels:
                x, y = self.center(cell)
                self.create_oval(x-3, y-3, x+3, y+3, fill="#092e51", outline="white")

    def markers(self, journeys, minute):
        self.delete("moving")
        for i, job in enumerate(journeys):
            point, phase = job.sample(minute)
            x, y = self.center(point)
            radius = min(16, max(6, self.size*.23))
            if len(journeys) > 1:
                angle = i * tau / len(journeys)
                x += radius * 1.05 * cos(angle)
                y += radius * 1.05 * sin(angle)
            color = COLORS[i % len(COLORS)]
            self.create_oval(x-radius, y-radius, x+radius, y+radius,
                             fill=color, outline="white", width=2, tags="moving")
            self.create_text(x, y, text=job.robot, fill="white", tags="moving",
                             font=("Segoe UI", -max(8, int(radius*.77)), "bold"))
