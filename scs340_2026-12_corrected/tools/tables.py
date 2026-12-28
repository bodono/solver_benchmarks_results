#!/usr/bin/env python3
"""Write the tables of README.md and of the SCS documentation from this folder's CSVs (standard library only).

    python tools/tables.py readme              rewrite README.md's blocks between <!-- table:NAME --> markers, and tables/changes.csv
    python tools/tables.py docs PAGE.rst       rewrite the list-tables of the SCS documentation's benchmarks page
    python tools/tables.py check [PAGE.rst]    exit 1 if they (and PAGE.rst) are not what the CSVs give

README tables: tables/<TOL>.csv (every series, cuOpt's default concurrent mode too). SCS page: figures/docs/<TOL>/
geomean_summary.csv. Rows are ordered by verified solves, then shifted geometric mean time.
"""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def read(path: Path, fam: str, subset: str = "all") -> dict:
    """{label: (solved, problems, seconds, run)} in rank order."""
    rows = [r for r in csv.DictReader(open(path, encoding="utf-8")) if r["family"] == fam and r["subset"] == subset]
    rows.sort(key=lambda r: (-int(r["success_count"]), float(r["run_time_seconds"])))
    return {r["label"]: (int(r["success_count"]), int(r["success_count"]) + int(r["failure_count"]), float(r["run_time_seconds"]),
                         r["source_run"] or r["tol"]) for r in rows}


def seconds(x: float) -> str:
    return f"{x:.2f}" if x < 10 else f"{x:.1f}" if x < 100 else f"{x:.0f}"


def readme_table(fam: str, tols: list, largest: bool = True) -> str:
    subsets = ("all", "largest") if largest else ("all",)
    data = {(t, s): read(HERE / "tables" / f"{t}.csv", fam, s) for t in tols for s in subsets}
    head = ["Solver", "run"] + [f"{t.split('_')[-1]}{', all' if largest and s == 'all' else ', largest quartile' if largest else ''}"
                                for t in tols for s in subsets]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for label in data[tols[0], "all"]:
        runs = list(dict.fromkeys(data[t, "all"][label][3] for t in tols))
        cells = [data[t, s][label] for t in tols for s in subsets]
        name = label.replace("SCS (", "SCS 3.4.0 (")
        lines.append(f"| {name} | {' / '.join(runs)} | " + " | ".join(f"{c[0]}/{c[1]} · {seconds(c[2])} s" for c in cells) + " |")
    return "\n".join(lines)


TARGETS = {"qp": ("1e-4", "1e-5", "1e-6"), "lp": ("1e-4", "1e-5", "1e-6"), "lpbig": ("1e-4", "1e-5"), "sdp": ("1e-4", "1e-6"),
           "infeas": ("infeas_1e-4", "infeas_1e-6", "infeas_1e-8"), "infsdp": ("infsdp_1e-4",)}


def original(fam: str, tol: str, subset: str) -> dict:
    """{label: (solved, seconds)} as published in ../scs340_2026-12."""
    folder = HERE.parent / "scs340_2026-12"
    old = {k: (v[0], v[2]) for k, v in read(folder / "figures" / "readme" / tol / "geomean_summary.csv", fam, subset).items()}
    for r in csv.DictReader(open(folder / "tables" / "build" / "summary.csv", encoding="utf-8")):  # not in the figures
        if (r["base"], r["family"], r["tol"], r["subset"]) == ("cuopt", fam, tol.split("_")[-1], subset) \
                and r["figset"] == ("fig_lp354" if fam == "lp" else "fig"):
            old["cuOpt concurrent (GPU)"] = int(r["solved"]), float(r["sgm"])
    return old


def write_changes() -> str:
    """tables/changes.csv: every count and mean time, published and here."""
    out = ["set,target,subset,problems,solver,published_solved,corrected_solved,published_seconds,corrected_seconds"]
    for fam, tols in TARGETS.items():
        for tol in tols:
            for subset in ("all", "largest"):
                old = original(fam, tol, subset)
                for label, (solved, n, sec, _) in read(HERE / "tables" / f"{tol}.csv", fam, subset).items():
                    name = f'"{label}"' if "," in label else label
                    out.append(f"{fam},{tol.split('_')[-1]},{subset},{n},{name},{old[label][0]},{solved},{old[label][1]:.4g},{sec:.4g}")
    return "\n".join(out) + "\n"


def changes_table() -> str:
    """Verified solves, published -> here: every solver, at 1e-4 and (infeasible LPs) 1e-8."""
    cols = [("qp", "1e-4", "QPs"), ("lp", "1e-4", "LPs"), ("lpbig", "1e-4", "Mittelmann LPs"), ("sdp", "1e-4", "SDPs"),
            ("infeas", "infeas_1e-8", "infeasible LPs, 1e-8")]
    data = []
    for fam, tol, _ in cols:
        old = original(fam, tol, "all")
        data.append({k: (old[k][0], v[0]) for k, v in read(HERE / "tables" / f"{tol}.csv", fam).items()})
    head = ["Solver"] + [f"{title} ({read(HERE / 'tables' / f'{tol}.csv', fam)['Clarabel'][1]})" for fam, tol, title in cols]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for label in sorted({k for d in data for k in d}, key=str.lower):
        cells = [d.get(label) for d in data]
        if any(c and c[0] != c[1] for c in cells):
            lines.append(f"| {label} | " + " | ".join("–" if c is None else str(c[1]) if c[0] == c[1] else f"{c[0]} → {c[1]}" for c in cells) + " |")
    same = sorted({k for d in data for k in d} - {ln.split(" | ")[0][2:] for ln in lines}, key=str.lower)
    return "\n".join(lines) + "\n\nNo count in these columns changed for " + ", ".join(same[:-1]) + " and " + same[-1] + "."


def readme_blocks() -> dict:
    three = ["1e-4", "1e-5", "1e-6"]
    return {"changes": changes_table(), "qp": readme_table("qp", three), "lp": readme_table("lp", three), "mittelmann": readme_table("lpbig", three[:2]),
            "sdp": readme_table("sdp", ["1e-4", "1e-6"]),
            "infeas": readme_table("infeas", ["infeas_1e-4", "infeas_1e-6", "infeas_1e-8"], largest=False),
            "infsdp": readme_table("infsdp", ["infsdp_1e-4"], largest=False)}


def readme(text: str) -> str:
    for name, table in readme_blocks().items():
        text, n = re.subn(rf"(<!-- table:{name} -->\n).*?(<!-- /table:{name} -->)", lambda m: m[1] + table + "\n" + m[2], text, flags=re.S)
        assert n == 1, name
    return text


def rst(rows: list) -> str:
    return "".join("   * - " + "\n     - ".join(row) + "\n" for row in rows)


def docs_tables() -> dict:
    """{start of the list-table's caption: its data rows}."""
    f = lambda t, fam, s="all": read(HERE / "figures" / "docs" / t / "geomean_summary.csv", fam, s)
    out = {}
    for caption, fam, tols in (("QP:", "qp", ("1e-4", "1e-6")), ("LP:", "lp", ("1e-4", "1e-6")), ("SDP:", "sdp", ("1e-4",))):
        cols = [f(t, fam, s) for t in tols for s in ("all", "largest")]
        out[caption] = rst([[label, *(x for c in cols for x in (str(c[label][0]), f"{c[label][2]:.1f}"))] for label in cols[0]])
    m = f("1e-4", "lpbig")
    out["Mittelmann LP set"] = rst([[k, str(v[0]), f"{v[2]:.0f}"] for k, v in m.items()])
    cols = [f(f"infeas_{t}", "infeas") for t in ("1e-4", "1e-6", "1e-8")]
    out["Netlib infeasible LPs"] = rst([[k, *(x for c in cols for x in (str(c[k][0]), f"{c[k][2]:.2f}"))] for k in cols[2]])
    out["SDPLIB infeasible SDPs"] = rst([[k, str(v[0]), f"{v[2]:.2f}"] for k, v in f("infsdp_1e-4", "infsdp").items()])
    rows = []
    for title, fam, s in (("Maros-Meszaros and QPLIB QPs, largest quartile (40)", "qp", "largest"),
                          ("Kennington and MIPLIB-relaxation LPs, largest quartile (89)", "lp", "largest"), ("Mittelmann LP set (37)", "lpbig", "all")):
        a, b = f("1e-4", fam, s), f("1e-5", fam, s)
        rows += [[title if i == 0 else "", k, str(a[k][0]), f"{a[k][2]:.0f}", str(b[k][0]), f"{b[k][2]:.0f}"] for i, k in enumerate(b)]
    out["Verified solves and shifted"] = rst(rows)
    return out


def docs(text: str) -> str:
    for caption, rows in docs_tables().items():
        # the directive, its options, the header row (first "* -" item) and then the data rows up to the first unindented line
        pat = re.compile(rf"(\.\. list-table:: {re.escape(caption)}[^\n]*\n(?:   :[^\n]*\n)+\n   \* - [^\n]*\n(?:     - [^\n]*\n)+)((?:   \* - ?[^\n]*\n(?:     - [^\n]*\n)+)+)")
        text, n = pat.subn(lambda m: m[1] + rows, text)
        assert n == 1, (caption, n)
    return text


def main() -> None:
    what, page = sys.argv[1], Path(sys.argv[2]) if len(sys.argv) > 2 else None
    ours = [(HERE / "README.md", readme), (HERE / "tables" / "changes.csv", lambda _: write_changes())]
    todo = {"readme": ours, "docs": [(page, docs)], "check": ours + ([(page, docs)] if page else [])}[what]
    for path, fill in todo:
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        new = fill(old)
        if what == "check":
            print(path.name, "matches the CSVs" if new == old else "DIFFERS from the CSVs")
            if new != old:
                sys.exit(1)
        else:
            path.write_text(new, encoding="utf-8")
            print(path.name, "changed" if new != old else "unchanged")


if __name__ == "__main__":
    main()
