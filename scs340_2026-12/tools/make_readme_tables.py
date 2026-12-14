#!/usr/bin/env python3
"""Print the tables of README.md from the folder's own files (standard library only).

Usage: python3 -I -B tools/make_readme_tables.py [FOLDER] [--write]   (FOLDER defaults to the parent of tools/)

Each table is a block between `<!-- table:NAME -->` and `<!-- /table:NAME -->` in README.md;
tools/check_folder.py regenerates every block with blocks() and requires README.md to hold it verbatim. Without
--write the blocks are printed; with it, README.md's blocks are replaced in place (every block must already be there,
between its two markers; nothing outside them changes).

- Family tables come from figures/<set>/<plot>/geomean_summary.csv (written by the harness's make_figures.py in the
  build): verified solves of the series and its shifted geometric mean time (shift 10 s, failures charged 3 x the
  time limit). The QP, Mittelmann, SDP and infeasibility tables use figures/all (every series), the LP table
  figures/lp354 (all 354 LPs). Rows are ordered by verified solves, then time, in the first column. A series is a
  solver; "runs" names the run each column shows it from (an interior-point solver from its default run, for example).
  In the infeasibility table PIQP's three default-run series (its default run, and its runs with the infeasibility
  tolerance at 1e-6 and at 1e-8, each drawn at one target) are one row (BASE_ALIAS); its runs cell names them.
  figures/all and figures/lp354 are the cpo3 stage's (tools/build_cpo3.py): the build's figure calls with cpo3
  added, so the QP, LP, Mittelmann and infeasibility tables have a cpo3 row; figures/docs, the SCS documentation's
  set, has none. Those figures leave out SCS 3.3.2 and cuOpt's default concurrent mode (TABLE_ONLY); their rows come
  from the build's own tables/build/summary.csv (same set, family, target, subset and series id), and nothing else
  does: a series' verified solves and mean time do not depend on the other series of a plot, and the cpo3 stage
  checks that every other row of these figures equals the build's. cpo3's certificate series cpo3_inf4 and cpo3_inf6
  are shown in cpo3's row of the infeasibility table, as PIQP's are in PIQP's (BASE_ALIAS).
- The per-tolerance table comes from tables/build/SUMMARY.md ("3.4.0 against 3.3.2 per tolerance").
- The block cpo3_run comes from records/cpo3_shards.tsv (tools/cpo3_records.py run_block).
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cpo3_records  # noqa: E402

RUN_TAG = re.compile(r" \((1e-\d+)\)$")
# series shown as another's row (infeasibility table): PIQP's default runs with a set infeasibility tolerance
BASE_ALIAS = {"piqp_dflt_inf6": "piqp_dflt", "piqp_dflt_inf8": "piqp_dflt", "cpo3_inf4": "cpo3", "cpo3_inf6": "cpo3"}
# series in the tables but not in the figures (results-repository figure rules): read from tables/build/summary.csv
TABLE_ONLY = ("scs332_cpu", "scs332_cudss", "cuopt")
FIGSET = {"all": "fig", "cpu": "fig_cpu", "lp354": "fig_lp354"}


def fmt_time(x):
    x = float(x)
    if x < 10:
        return f"{x:.2f}"
    if x < 100:
        return f"{x:.1f}"
    return f"{x:.0f}"


def read_plot(folder, fset, plot, family, alias=None):
    """{(base, subset): row} of a plot's geomean_summary.csv; with alias, an aliased series is filed under the base
    it names (and keeps its own solver_id)."""
    rows = {}
    with open(Path(folder) / "figures" / fset / plot / "geomean_summary.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["family"] != family:
                continue
            base = re.sub(r"_1e-\d+$", "", r["solver_id"])
            base = (alias or {}).get(base, base)
            if (base, r["subset"]) in rows:
                raise SystemExit(f"{fset}/{plot}: two {family} series for {base} ({r['subset']})")
            rows[(base, r["subset"])] = r
    tol = plot.rsplit("_", 1)[-1]
    with open(Path(folder) / "tables" / "build" / "summary.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if (r["figset"] != FIGSET.get(fset) or r["family"] != family or r["tol"] != tol
                    or r["base"] not in TABLE_ONLY):
                continue
            if (r["base"], r["subset"]) in rows:
                raise SystemExit(f"{fset}/{plot}: {r['solver_id']} is in the figure and in TABLE_ONLY")
            rows[(r["base"], r["subset"])] = {"solver_id": r["solver_id"], "label": r["label"],
                                              "source_run": r["source_run"], "tol": r["tol"], "subset": r["subset"],
                                              "success_count": r["solved"],
                                              "failure_count": str(int(r["n"]) - int(r["solved"])),
                                              "run_time_seconds": r["sgm"]}
    return rows


def family_table(folder, fset, family, plots, subsets=("all", "largest"), label_of=None, alias=None):
    """plots: list of (plot directory, column title). alias: {series base: base of the row it is shown in}; the
    row's label is the base's, and each aliased column's runs cell adds what the series' label adds to it (PIQP
    default, inf tol 1e-6 -> "1e-8, inf tol 1e-6")."""
    data = [read_plot(folder, fset, p, family, alias) for p, _ in plots]
    own = {}                       # base -> the label of its own (not aliased) series
    for d in data:
        for (b, _), r in d.items():
            if re.sub(r"_1e-\d+$", "", r["solver_id"]) == b:
                own.setdefault(b, RUN_TAG.sub("", r["label"]))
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
                lab = RUN_TAG.sub("", r["label"])
                run = r.get("source_run") or r["tol"]
                if re.sub(r"_1e-\d+$", "", r["solver_id"]) != b:          # an aliased series (BASE_ALIAS)
                    if b not in own or not lab.startswith(own[b] + ", "):
                        raise SystemExit(f"{fset}: {r['solver_id']}'s label {r['label']!r} does not extend {b}'s")
                    run, lab = f"{run}, {lab[len(own[b]) + 2:]}", own[b]
                label = label or lab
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
                               subsets=("all",), alias=BASE_ALIAS),
        "infsdp": family_table(folder, "all", "infsdp", [("infsdp_1e-4", "1e-4")], subsets=("all",)),
        "cpo3_run": cpo3_records.run_block(folder),
    }


def write(folder, made):
    path = Path(folder) / "README.md"
    text = path.read_text(encoding="utf-8")
    changed = []
    for name, md in made.items():
        pat = re.compile(rf"<!-- table:{re.escape(name)} -->\n(?:.*?\n)?<!-- /table:{re.escape(name)} -->", re.S)
        found = pat.findall(text)
        if len(found) != 1:
            raise SystemExit(f"README.md: {len(found)} blocks table:{name} (want exactly 1)")
        new = f"<!-- table:{name} -->\n{md}\n<!-- /table:{name} -->"
        if found[0] != new:
            changed.append(name)
            text = pat.sub(lambda _: new, text)
    path.write_text(text, encoding="utf-8")
    print(f"README.md: {len(made)} blocks, changed: {', '.join(changed) or 'none'}")


def main():
    args = [a for a in sys.argv[1:] if a != "--write"]
    folder = Path(args[0]) if args else Path(__file__).resolve().parent.parent
    made = blocks(folder)
    if "--write" in sys.argv[1:]:
        write(folder, made)
        return
    for name, md in made.items():
        print(f"<!-- table:{name} -->\n{md}\n<!-- /table:{name} -->\n")


if __name__ == "__main__":
    main()
