"""Explicit Tk smoke test. Run python -m tests.gui_smoke on a desktop."""
import json
import tkinter as tk
from unittest.mock import patch

from core.scenario import load_scenario, parse_scenario, DEMO
from simulation import simulate
from ui.dashboard import Dashboard
from ui.editor import encode


def check():
    root = tk.Tk()
    root.attributes("-alpha", 0)
    errors = []
    root.report_callback_exception = lambda *exc: errors.append(exc)
    s = load_scenario()
    assert parse_scenario(json.loads(encode(s))) == s
    try:
        app = Dashboard(root, s, simulate(s), "backtracking", 5)
        root.update()
        print("content", root.winfo_reqwidth(), root.winfo_reqheight(), root.winfo_geometry())
        for widget in [app.floor, app.trips, app.schedule, app.compare, app.avail, app.play]:
            print(widget, widget.winfo_geometry(),widget.winfo_ismapped())
            assert widget.winfo_ismapped()
        assert len(app.compare.get_children()) == 5
        app.compare.selection_set(app.compare.get_children()[0])
        root.update()
        assert app.algo.get() == "BFS"
        app.direction.current(1)
        app.preview()
        root.update()
        assert app.routes["bfs"].cost == 12
        app.toggle()
        root.update()
        assert app.timer and app.floor.find_withtag("moving")
        app.minutes.set("15")
        app.recalculate()
        root.update()
        assert app.timer is None and not app.by_pair
        assert app.status["text"] == "INFEASIBLE"
        app.reset()
        app.robot.current(1)
        app.toggle_robot()
        assert not app.by_pair
        app.toggle_robot()
        assert len(app.by_pair) == 4
        app.change_cell(2, 2)
        assert app.result.trips["A"].duration == 24
        app.reset()
        app.solver.current(2)
        app.limit.set("0")
        app.recalculate()
        assert app.status["text"] == "TIMEOUT"
        app.limit.set("5")
        app.recalculate()
        assert app.method == "mrv_fc" and app.by_pair
        app.toggle()
        root.after_cancel(app.timer)
        app.elapsed = 16
        app.tick()
        root.after_cancel(app.timer)
        app.begin_slot(1)
        root.after_cancel(app.timer)
        app.elapsed = 12
        app.tick()
        assert app.clock["text"] == "Complete"
        with patch("ui.dashboard.filedialog.askopenfilename",
                   return_value=str(DEMO.with_name("unreachable.json"))):
            app.open()
        root.update()
        assert app.status["text"] == "INFEASIBLE"
        assert not errors, errors
        print("GUI smoke test passed")
    finally:
        root.destroy()


if __name__ == "__main__":
    check()
