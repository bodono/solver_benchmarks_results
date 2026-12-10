#!/usr/bin/env python3
"""Print the tables of README.md from the folder's own files (standard library only).

Usage: python3 -I -B tools/make_readme_tables.py [FOLDER]   (FOLDER defaults to the parent of tools/)

Each table is a block between `<!-- table:NAME -->` and `<!-- /table:NAME -->` in README.md;
tools/check_folder.py regenerates every block with blocks() and requires README.md to hold it verbatim.

- Family tables come from figures/<set>/<plot>/geomean_summary.csv (written by the harness's make_figures.py in the
  build): verified solves of the series and its shifted geometric mean time (shift 10 s, failures charged 3 x the
  time limit). The QP, Mittelmann, SDP and infeasibility tables use figures/all (every series), the LP table
  figures/lp354 (all 354 LPs). Rows are ordered by verified solves, then time, in the first column. A series is a
  solver; "runs" names the run each column shows it from (an interior-point solver from its 1e-6 run, for example).
- The per-tolerance table comes from tables/build/SUMMARY.md ("3.4.0 against 3.3.2 per tolerance").
"""
import csv
import re
import sys
from pathlib import Path

RUN_TAG = re.compile(r" \((1e-\d+)\)$")


def fmt_time(x):
    x = float(x)
    if x < 10:
        return f"{x:.2f}"
    if x < 100:
        return f"{x:.1f}"
    return f"{x:.0f}"


def read_plot(folder, fset, plot, family):
    rows = {}
    with open(Path(folder) / "figures" / fset / plot / "geomean_summary.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["family"] != family:
                continue
            base = re.sub(r"_1e-\d+$", "", r["solver_id"])
            rows[(base, r["subset"])] = r
    return rows


def family_table(folder, fset, family, plots, subsets=("all", "largest"), label_of=None):
    """plots: list of (plot directory, column title)."""
    data = [read_plot(folder, fset, p, family) for p, _ in plots]
    bases = sorted({b for d in data for (b, _) in d})
    first = data[0]

    def key(b):
        r = first.get((b, subsets[0]))
        return (-int(r["success_count"]), float(r["run_time_seconds"])) if r else (1, 0.0)

    bases.sort(key=key)
    head = ["Solver", "runs"]
    for _, title in plots:
        for s in subsets:
            head.append(f"{title}, {'all' if s == 'all' else 'largest quartile'}")
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for b in bases:
        label, runs, cells = None, [], []
        for d in data:
            run = None
            for s in subsets:
                r = d.get((b, s))
                if r is None:
                    cells.append("–")
                    continue
                label = label or RUN_TAG.sub("", r["label"])
                run = r.get("source_run") or r["tol"]
                n = int(r["success_count"]) + int(r["failure_count"])
                cells.append(f"{r['success_count']}/{n} · {fmt_time(r['run_time_seconds'])} s")
            runs.append(run or "–")
        runs_s = runs[0] if len(set(runs)) == 1 else " / ".join(runs)
        lines.append("| " + " | ".join([label, runs_s] + cells) + " |")
    return "\n".join(lines)


def per_tolerance(folder):
    text = (Path(folder) / "tables" / "build" / "SUMMARY.md").read_text(encoding="utf-8")
    sec = text.split("## 3.4.0 against 3.3.2 per tolerance", 1)[1].split("\n## ", 1)[0]
    rows = [ln for ln in sec.splitlines() if re.match(r"\| 1e-\d \|", ln)]
    out = ["| Tolerance | Problems | SCS 3.4.0 CPU | SCS 3.3.2 CPU | CPU gained / lost | SCS 3.4.0 GPU | SCS 3.3.2 GPU "
           "| GPU gained / lost |", "|---|---|---|---|---|---|---|---|"]
    for ln in rows:
        c = [x.strip() for x in ln.strip("|").split("|")]
        tol, n = c[0], c[1]
        out.append(f"| {tol} | {n} | {c[2]} of {n} | {c[3]} of {n} | {c[4]} | {c[5]} of {n} | {c[6]} of {n} | {c[7]} |")
    if len(rows) != 3:
        raise SystemExit("SUMMARY.md: expected 3 per-tolerance rows")
    return "\n".join(out)


def blocks(folder):
    q = [("1e-4", "1e-4"), ("1e-5", "1e-5"), ("1e-6", "1e-6")]
    return {
        "per_tolerance": per_tolerance(folder),
        "qp": family_table(folder, "all", "qp", q),
        "lp": family_table(folder, "lp354", "lp", q),
        "mittelmann": family_table(folder, "all", "lpbig", [("1e-4", "1e-4"), ("1e-5", "1e-5")]),
        "sdp": family_table(folder, "all", "sdp", [("1e-4", "1e-4"), ("1e-6", "1e-6")]),
        "infeas": family_table(folder, "all", "infeas",
                               [("infeas_1e-4", "1e-4"), ("infeas_1e-6", "1e-6"), ("infeas_1e-8", "1e-8")],
                               subsets=("all",)),
        "infsdp": family_table(folder, "all", "infsdp", [("infsdp_1e-4", "1e-4")], subsets=("all",)),
        "infsdp_docs": family_table(folder, "docs", "infsdp", [("infsdp_1e-4", "1e-4")], subsets=("all",)),
    }


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    for name, md in blocks(folder).items():
        print(f"<!-- table:{name} -->\n{md}\n<!-- /table:{name} -->\n")


if __name__ == "__main__":
    main()
