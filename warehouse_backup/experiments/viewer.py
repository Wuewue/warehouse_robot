"""Convert the median CSVs to a standalone offline comparison page."""
import csv
from html import escape
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
LABELS = {"astar": "A*", "bfs": "BFS", "dfs": "DFS", "greedy": "Greedy",
          "ucs": "UCS", "backtracking": "Basic BT", "mrv": "BT + MRV",
          "mrv_fc": "BT + MRV + FC"}
HEAD = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Warehouse • Experiment results</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#eff4f5;color:#102f45;
font:16px/1.5 "Segoe UI",sans-serif}main,header>div{margin:auto;max-width:1040px;padding:24px}
header{background:#102f45;color:white}h1{margin:6px 0;font-size:32px}
a{color:#bcecdf;margin-right:20px}details{margin-bottom:12px;background:white;
border:1px solid #d5e0e3;border-radius:8px;overflow:auto;padding:14px}
summary{cursor:pointer;color:#007368;font-weight:650}table{border-collapse:collapse;
margin-top:14px;width:100%;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:9px 10px;white-space:nowrap;border-top:1px solid #d5e0e3}
th{font-size:14px}td{font-size:15px}td.number{background:linear-gradient(to right,
#c8ede3 var(--p),transparent var(--p)) no-repeat 0 85%/100% 6px;text-align:right}
thead{background:#eff4f5}caption{font-size:13px;text-align:left;color:#4a6370}
</style><header><div>ROBOT DISPATCH &nbsp; / &nbsp; AI SEARCH
<h1>Measured performance</h1>
<a href="#search">Route planning</a><a href="#csp">Task scheduling</a></div></header>
<main><p>Expand a case to compare methods. Green bars scale to the maximum in each numeric
column within that case. Travel time is simulated. Computer time is the median in milliseconds.</p>
"""


def section(name, title, metrics):
    output = [f'<h2 id="{name}">{title}</h2>']
    groups = {}
    with (RESULTS / f"{name}.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = row["case"] + (" / " + row["task"] if "task" in row else "")
            groups.setdefault(key, []).append(row)
    for key, rows in groups.items():
        state = " open" if key in ("demo / A", "csp_12_conflict", "demo") else ""
        output.append(f"<details{state}><summary>{escape(key)}</summary><table>")
        output.append("<thead><tr><th>Method</th><th>Outcome</th>")
        output.extend(f"<th>{label}</th>" for label in metrics.values())
        output.append("</tr></thead><tbody>")
        peaks = {m: max(float(r[m] or 0) for r in rows) or 1 for m in metrics}
        for row in rows:
            method = LABELS[row.get("algorithm") or row["method"]]
            result = row.get("status") or ("Found" if row["found"] == "True" else "No path")
            output.append(f"<tr><th>{method}</th><td>{escape(result)}</td>")
            for m in metrics:
                value = row[m]
                percent = 100 * float(value or 0) / peaks[m]
                output.append(f'<td class="number" style="--p:{percent:.3f}%">{escape(value) or "-"}</td>')
            output.append("</tr>")
        output.append("</tbody></table></details>")
    return "\n".join(output)


def build():
    info = (RESULTS / "environment.txt").read_text(encoding="utf-8")
    text = [HEAD, "<p>" + escape(info) + "</p>",
            section("search", "01   /   One-way routes", {"moves": "Moves", "cost": "Minutes",
                    "expanded": "Expanded", "runtime_ms": "Time (ms)"}),
            section("csp", "02   /   Scheduling", {"calls": "Calls", "backtracks": "Backtracks",
                    "runtime_ms": "Time (ms)"}), "</main></html>"]
    (RESULTS / "comparison.html").write_text("\n".join(text), encoding="utf-8")


if __name__ == "__main__":
    build()
