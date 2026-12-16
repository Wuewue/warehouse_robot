"""Generate inputs and record every run plus per-case median runtime."""
import argparse
import csv
import platform
from statistics import median

from core.scenario import DEMO, load_scenario
from . import benchmark_csp as csp, benchmark_search as search
from .generate import generate, SEED
from .viewer import build


def benchmark(module, paths, output, repeats):
    with output.open("w", newline="", encoding="utf-8") as summary, \
            output.with_suffix(".raw.csv").open("w", newline="", encoding="utf-8") as raw:
        writer, runs = csv.writer(summary), csv.writer(raw)
        writer.writerow(module.HEADER)
        runs.writerow(("repeat", *module.HEADER))
        for path in paths:
            s = load_scenario(path)
            def measure():
                return list(module.rows(s, path.stem))

            baseline = measure()  # one untimed warm-up set
            samples = [[] for _ in baseline]
            for repeat in range(1, repeats + 1):
                for k, row in enumerate(measure()):
                    if row[:-1] != baseline[k][:-1]:
                        raise RuntimeError(f"Variable outcome on {path.name}: {row}")
                    runs.writerow((repeat, *row))
                    samples[k].append(row[-1])
            for row, times in zip(baseline, samples):
                writer.writerow((*row[:-1], f"{median(times):.6f}"))


def run(repeats):
    output = DEMO.parents[1] / "results"
    output.mkdir(exist_ok=True)
    paths = list(generate())
    benchmark(search, [DEMO] + [p for p in paths if p.stem.startswith("grid_")],
              output / "search.csv", repeats)
    benchmark(csp, [DEMO, DEMO.with_name("infeasible.json")] +
              [p for p in paths if p.stem.startswith("csp_")], output / "csp.csv", repeats)
    (output / "environment.txt").write_text(
        f"Python {platform.python_version()} | {platform.system()} {platform.release()} "
        f"| {platform.machine()}\nSeed base {SEED}, 1 warm-up, {repeats} repeats, "
        "median milliseconds, 5 s per CSP solve\n", encoding="utf-8")
    build()
    print('Wrote results and comparison.html under results/')


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=7)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("repeats must be positive")
    run(args.repeats)

