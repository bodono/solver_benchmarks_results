#!/usr/bin/env python3
"""Build this folder: the December 2026 campaign with the rows run again after the harness audit.

    python tools/build.py merge --rerun DIR       merged/ and records/ (once; DIR holds <campaign>/<shard>/results.jsonl)
    python tools/build.py verify [FAMILY_TOL ...]  WORK/verified/, WORK/figin/ and per_problem/
    python tools/build.py figures SET TOL          figures/SET/TOL/ (SET: readme or docs) or tables/TOL.csv (SET: tables)
    python tools/build.py list                     the FAMILY_TOL and TOL names

Run it with bodono/solver_benchmarks at a443c924 on PYTHONPATH and its checkout in $HARNESS (for tools/make_figures.py);
$WORK is a scratch directory. `merge` needs the re-run's shards, which are not in this repository: every row that is
used from them is in merged/. The other steps need only this folder.

Which rows are used:
- The published rows are ../scs340_2026-12/merged/, without SCS 3.3.2.
- A row of the campaigns bounds_2026-12, rel340_2026-12 and pdlp4t_2026-12 replaces the published row of its problem and
  solver id. pdlp4t_2026-12 is every PDLP row on 4 threads; it replaces the PDLP rows of bounds_2026-12, which ran on 1.
- Not used, and listed in records/unused_rows.tsv: cpo3 rows from another commit than the published row's (bounds_2026-12
  ran 3d20e201 on six problems whose published row is from 2f8d9da9; rel340_2026-12 ran them again with 2f8d9da9); SCS
  rows of rel340_2026-12, which ran the released SCS 3.4.0, a later commit than every other SCS row (README.md reports
  them); and rows of SCS 3.3.2.
- SDPA's run_time_seconds is sdpa-python's own `info.time.total`, without the error check it makes after the solve;
  metadata.run_time_seconds_recorded keeps the recorded time.
"""
import argparse
import collections
import csv
import importlib.util
import json
import math
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
PUBLISHED = HERE.parent / "scs340_2026-12" / "merged"
FAMILIES = {"qp": "qp", "lp": "lp", "lpbig": "mittelmann", "sdp": "sdp", "infeas": "infeas", "infsdp": "infsdp"}
TARGETS = {"qp": ("1e-4", "1e-5", "1e-6"), "lp": ("1e-4", "1e-5", "1e-6"), "lpbig": ("1e-4", "1e-5"),
           "sdp": ("1e-4", "1e-6"), "infeas": ("1e-4", "1e-6", "1e-8"), "infsdp": ("1e-4",)}
NPROB = {"qp": 157, "lp": 354, "lpbig": 37, "sdp": 94, "infeas": 29, "infsdp": 4}
IPM = {"clarabel": "1e-8", "piqp_dflt": "1e-8", "highs": "1e-7", "cpo3": "1e-8"}


def series(fam: str, tol: str) -> dict:
    """{solver base as drawn: run tag}: first-order solvers from their run at the target, the others from their default
    run; on the infeasible LPs, from the run whose certificate tolerance is the tighter of the target and the default."""
    s = {"scs333_cpu": tol, "scs333_cudss": tol}
    if fam == "qp":
        s |= {**IPM, "osqp": tol, "proxqp": tol, "cuopt": tol, "cuopt_barrier": "1e-4"}
    elif fam in ("lp", "lpbig"):
        s |= {**IPM, "osqp": tol, "pdlp": tol, "cuopt": tol, "cuopt_pdlp": tol}
    elif fam in ("sdp", "infsdp"):
        s |= {"clarabel": "1e-8", "sdpa": "1e-7", "cvxopt_dflt": "1e-6"}
    else:
        s |= {"clarabel": "1e-8", "osqp": tol, "pdlp": tol, "cuopt": tol, "highs": "1e-8" if tol == "1e-8" else "1e-7"}
        s |= {{"1e-4": "piqp_dflt", "1e-6": "piqp_dflt_inf6", "1e-8": "piqp_dflt_inf8"}[tol]: "1e-8"}
        s |= {{"1e-4": "cpo3_inf4", "1e-6": "cpo3_inf6", "1e-8": "cpo3"}[tol]: "1e-8"}
    return s


def key(r: dict) -> tuple:
    return r["dataset"], r["problem"], r["solver_id"]


def rows_of(path: Path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def cpo3_commit(r: dict) -> str:
    vcs = ((r.get("metadata") or {}).get("runtime") or {}).get("solver_package_vcs") or {}
    return (vcs.get("cpo3") or {}).get("commit_id", "")[:8]


def merge(rerun: Path) -> None:
    published = {fam: {key(r): (cpo3_commit(r) if r["solver_id"].startswith("cpo3") else "") for r in rows_of(PUBLISHED / folder / "results.jsonl")}
                 for fam, folder in FAMILIES.items()}
    new: dict = collections.defaultdict(dict)
    unused, shards, one_thread = [], [], []
    settings: dict = collections.defaultdict(dict)
    for campaign in ("bounds_2026-12", "rel340_2026-12", "pdlp4t_2026-12"):
        for directory in sorted(d for d in (rerun / campaign).iterdir() if d.is_dir()):
            shard, fam = directory.name, directory.name.split("_")[0]
            host = (directory / "host.txt").read_text() if (directory / "host.txt").exists() else ""
            for r in rows_of(directory / "results.jsonl") if (directory / "results.jsonl").exists() else ():
                k = key(r)
                if k not in published[fam]:
                    sys.exit(f"{shard}: no published row for {k}")
                ran, was = cpo3_commit(r), published[fam][k]
                why = ("SCS 3.3.2 is not in this folder" if k[2].startswith("scs332") else
                       "ran the released SCS 3.4.0" if campaign == "rel340_2026-12" and k[2].startswith("scs") else
                       f"cpo3 {ran}; the published row is from {was}" if k[2].startswith("cpo3") and was and ran != was else "")
                if why:
                    unused.append((campaign, shard, *k, why))
                    continue
                if campaign == "pdlp4t_2026-12":
                    if (r.get("info") or {}).get("threads") != 4 and r["status"] != "skipped_unsupported":
                        sys.exit(f"{shard}: {k} did not run on 4 threads")
                    old = new[fam].pop(k)
                    ran = old["metadata"]["rerun"]
                    if ran["campaign"] != "bounds_2026-12":
                        sys.exit(f"{shard}: a second row for {k}")
                    unused.append((ran["campaign"], ran["shard"], *k, "PDLP's 1-thread run; its 4-thread run is used"))
                    one_thread.append(old)
                if k in new[fam]:
                    sys.exit(f"{shard}: a second row for {k}")
                r.setdefault("metadata", {})["rerun"] = {"campaign": campaign, "shard": shard}
                new[fam][k] = r
            if (directory / "manifest.json").exists():
                for s in json.loads((directory / "manifest.json").read_text())["config"]["solvers"]:
                    settings[campaign, shard][s["id"]] = s["settings"]

            def first(pattern, needed=False):
                found = re.findall(pattern, host, re.M)
                if needed and host and not found:
                    sys.exit(f"{shard}: host.txt has no {pattern}")
                return found[0] if found else ""
            shards.append((campaign, shard, first(r"^harness (\S+)", True), " ".join(sorted(set(re.findall(r"host=(\S+)", host)))),
                           first(r"^gpu:? ?(NVIDIA[^,\n]*)") or first(r"(NVIDIA [^,\n]*)"),
                           first(r"^scs-python \S+ scs_source (\S+)", True) if "scs3" in shard else "",
                           first(r"^cpo3_build commit ([0-9a-f]{40})", True) if "cpo3" in shard else "",
                           first(r"container start (\S+)")))
    used = collections.Counter((r["metadata"]["rerun"]["campaign"], r["metadata"]["rerun"]["shard"]) for f in new.values() for r in f.values())
    shards = [(*s[:2], used[s[:2]], *s[2:]) for s in shards]
    records = HERE / "records"
    records.mkdir(exist_ok=True)
    replaced = []
    for fam, folder in FAMILIES.items():
        out = HERE / "merged" / folder
        out.mkdir(parents=True, exist_ok=True)
        counts = collections.Counter()
        ran_with: dict = {}
        with open(out / "results.jsonl", "w", encoding="utf-8") as f:
            for r in rows_of(PUBLISHED / folder / "results.jsonl"):
                k = key(r)
                if k[2].startswith("scs332"):
                    continue
                n = new[fam].pop(k, None)
                if n is not None:
                    replaced.append((folder, *k, n["metadata"]["rerun"]["campaign"], n["metadata"]["rerun"]["shard"], r["status"],
                                     n["status"], *(f"{x.get('run_time_seconds') or 0:.3f}" for x in (r, n))))
                    r = n
                    counts[k[2]] += 1
                    s = settings[n["metadata"]["rerun"]["campaign"], n["metadata"]["rerun"]["shard"]].get(k[2])
                    if ran_with.setdefault(k[2], s) != s:
                        sys.exit(f"{folder}: {k[2]} ran with two settings: {ran_with[k[2]]} and {s}")
                total = ((r.get("info") or {}).get("time") or {}).get("total") if k[2].startswith("sdpa_") else None
                if total is not None:
                    r["metadata"]["run_time_seconds_recorded"] = r["run_time_seconds"]
                    r["run_time_seconds"] = total
                f.write(json.dumps(r) + "\n")
        if new[fam]:
            sys.exit(f"{fam}: re-run rows without a published row: {sorted(new[fam])[:5]}")
        manifest = json.loads((PUBLISHED / folder / "manifest.json").read_text())
        manifest["rerun"] = {"harness": "a443c924f9b93165eed81f6cfa07144eb4915852", "rows_replaced": dict(sorted(counts.items())),
                             "settings": dict(sorted(ran_with.items())), "note": "config and derived describe the published campaign; settings are the replaced rows'",
                             "removed": "SCS 3.3.2 (scs332_*)", "published": "../scs340_2026-12"}
        (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
        print(folder, sum(counts.values()), "rows replaced")

    def tsv(name, head, rows):
        with open(records / name, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(head)
            w.writerows(rows)
    tsv("replaced_rows.tsv", ["family", "dataset", "problem", "solver_id", "campaign", "shard", "published_status", "new_status",
                              "published_seconds", "new_seconds"], replaced)
    tsv("unused_rows.tsv", ["campaign", "shard", "dataset", "problem", "solver_id", "why"], unused)
    with open(records / "pdlp_1_thread_rows.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in one_thread)
    tsv("shards.tsv", ["campaign", "shard", "rows_used", "harness", "cpu_family/model", "gpu", "scs_core", "cpo3", "started"], shards)


def sized(r: dict) -> bool:
    a = (r.get("metadata") or {}).get("nnz_a")
    return isinstance(a, (int, float)) and math.isfinite(a)


def verify(names: list) -> None:
    from solver_benchmarks.analysis.derive import kkt_verify
    work = Path(os.environ["WORK"])
    for name in names:
        fam, tol = name.split("_")
        res = kkt_verify(HERE / "merged" / FAMILIES[fam], work / "verified" / name, tol=10 * float(tol), promote=True, overwrite=True)
        rows = list(rows_of(work / "verified" / name / "results.jsonl"))
        want = {f"{b}_{t}" for b, t in series(fam, tol).items()}
        per = collections.Counter(r["solver_id"] for r in rows)
        if bad := {s: per[s] for s in want if per[s] != NPROB[fam]}:
            sys.exit(f"{name}: series without {NPROB[fam]} rows: {bad}")
        keep = [r for r in rows if r["solver_id"] in want]
        # make_figures sizes a problem (largest quartile) from any row of its input that no option excludes: for each
        # problem that the rows drawn in every set leave unsized, add one row of a series that no figure draws.
        need = {key(r)[:2] for r in rows} - {key(r)[:2] for r in keep if sized(r) and not re.match("cuopt|cpo3", r["solver_id"])}
        carriers = []
        for r in rows:
            base, tag = r["solver_id"].rsplit("_", 1)
            if key(r)[:2] in need and sized(r) and tag != tol and base not in series(fam, tol) and not re.match("cuopt|cpo3", base):
                carriers.append(r)
                need.discard(key(r)[:2])
        for r in rows:  # then any other tag of a drawn solver whose drawn run is at the target
            base, tag = r["solver_id"].rsplit("_", 1)
            if key(r)[:2] in need and sized(r) and tag != tol and series(fam, tol).get(base) == tol and not re.match("cuopt|cpo3", base):
                carriers.append(r)
                need.discard(key(r)[:2])
        if need:
            print(f"{name}: no size for {sorted(need)}")
        d = work / "figin" / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in keep + carriers))
        (d / "manifest.json").write_bytes((work / "verified" / name / "manifest.json").read_bytes())
        per_problem(name, rows)
        print(name, len(rows), "rows verified;", len(carriers), "size carriers;", {k: sum(v.values()) for k, v in res.items()
                                                                               if k in ("demoted", "promoted", "over_time_limit")})


def threads() -> None:
    """records/pdlp_threads.csv: every PDLP problem on 1 and on 4 threads, both checked as in verify (which must have run)."""
    from solver_benchmarks.analysis.derive import kkt_verify
    work = Path(os.environ["WORK"]) / "threads"
    one = list(rows_of(HERE / "records" / "pdlp_1_thread_rows.jsonl"))
    lines = []
    for fam in ("lp", "lpbig", "infeas"):
        ran = {key(r): r for r in rows_of(HERE / "merged" / FAMILIES[fam] / "results.jsonl") if r["solver_id"].startswith("pdlp_")}
        for tol in TARGETS[fam]:
            name, sid = f"{fam}_{tol}", f"pdlp_{tol}"
            d = work / name
            d.mkdir(parents=True, exist_ok=True)
            mine = {key(r): r for r in one if r["solver_id"] == sid and r["metadata"]["rerun"]["shard"].split("_")[0] == fam}
            (d / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in mine.values()))
            (d / "manifest.json").write_bytes((HERE / "merged" / FAMILIES[fam] / "manifest.json").read_bytes())
            kkt_verify(d, work / "verified" / name, tol=10 * float(tol), promote=True, overwrite=True)
            checked = {key(r): r["status"] for r in rows_of(work / "verified" / name / "results.jsonl")}
            with open(HERE / "per_problem" / f"{name}.csv", encoding="utf-8", newline="") as f:
                now = {(r["dataset"], r["problem"], sid): r[f"{sid}_status"] for r in csv.DictReader(f)}
            for k in sorted(now):
                lines.append([fam, tol, *k[:2]])
                for r, status in ((mine[k], checked[k]), (ran[k], now[k])):
                    seconds = r.get("run_time_seconds")
                    lines[-1] += [r["status"], status, r.get("iterations"), "" if seconds is None else f"{seconds:.3f}"]
    with open(HERE / "records" / "pdlp_threads.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["set", "target", "dataset", "problem", *(f"{c}_{t}" for t in ("1_thread", "4_threads")
                                                                    for c in ("reported", "verified", "iterations", "time"))])
        w.writerows(lines)
    print(len(lines), "problems and targets")


def per_problem(name: str, rows: list) -> None:
    """One line per problem: its size, then per solver id the wall-clock time, then the KKT-verified status."""
    ids = sorted({r["solver_id"] for r in rows})
    table: dict = collections.defaultdict(dict)
    size: dict = {}
    for r in rows:
        k = key(r)
        table[k[:2]][k[2]] = r
        m = r.get("metadata") or {}
        old = size.setdefault(k[:2], {})
        for c in ("n", "m", "nnz_a", "nnz_p"):
            if old.get(c) is None:
                old[c] = m.get(c)
    out = HERE / "per_problem"
    out.mkdir(exist_ok=True)
    with open(out / f"{name}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dataset", "problem", "n", "m", "nnz_a", "nnz_p", *ids, *(f"{s}_status" for s in ids)])
        for p in sorted(table):
            t = [table[p].get(s) for s in ids]
            w.writerow([*p, *(size[p][c] for c in ("n", "m", "nnz_a", "nnz_p")),
                        *("" if r is None or r.get("run_time_seconds") is None else f"{r['run_time_seconds']:.3f}" for r in t),
                        *("" if r is None else r["status"] for r in t)])


LABELS = {"scs333_cpu": "SCS (CPU, MKL Pardiso)", "scs333_cudss": "SCS (GPU, cuDSS)", "piqp_dflt": "PIQP", "piqp_dflt_inf6": "PIQP",
          "piqp_dflt_inf8": "PIQP", "cvxopt_dflt": "CVXOPT", "cuopt_pdlp": "cuOpt PDLP (GPU)", "cuopt_barrier": "cuOpt barrier (GPU)",
          "cuopt": "cuOpt concurrent (GPU)", "cpo3_inf4": "cpo3", "cpo3_inf6": "cpo3"}
SAME_COLOUR = {"piqp_dflt": "piqp", "piqp_dflt_inf6": "piqp", "piqp_dflt_inf8": "piqp", "cvxopt_dflt": "cvxopt", "cuopt_pdlp": "cuopt",
               "cuopt_barrier": "cuopt", "cpo3_inf4": "cpo3", "cpo3_inf6": "cpo3"}


def figures(which: str, tol: str) -> None:
    """tol: 1e-4, 1e-5, 1e-6 (the optimality families), or infeas_1e-4, ..., infsdp_1e-4."""
    path = Path(os.environ["HARNESS"]) / "tools" / "make_figures.py"
    spec = importlib.util.spec_from_file_location("make_figures", path)
    mf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mf)
    mf.SOLVER_LABELS.update(LABELS)
    mf.SCS_STYLE.update({"scs333_cpu": ("#1f77b4", "-", 2.8), "scs333_cudss": ("#d62728", "-", 2.8)})
    mf.SOLVER_COLORS.update({b: v[0] for b, v in mf.SCS_STYLE.items()})
    mf.SOLVER_COLORS.update({b: mf.SOLVER_COLORS[c] for b, c in SAME_COLOUR.items()})
    fams = tol.split("_")[:-1] or ["qp", "lp", "lpbig", "sdp"]
    tag = tol.split("_")[-1]
    fams = [f for f in fams if tag in TARGETS[f]]
    work = Path(os.environ["WORK"])
    out = work / "tables" / tol if which == "tables" else HERE / "figures" / which / tol
    argv = [str(out), *(f"{f}={work / 'figin' / f'{f}_{tag}'}" for f in fams), "--tol-tag", tag, "--solved-panel", "--no-size-lookup",
            "--bar-order", "rank", "--lp-all", "--no-run-tags"]
    for f in fams:
        for base, run in series(f, tag).items():
            if run != tag:
                argv += ["--use-run", f"{f}:{base}={run}"]
    if which != "tables":
        argv += ["--exclude-solver", "cuopt"]          # every plotted cuOpt series runs one method
        if len(fams) > 1 and tag != "1e-6":
            argv += ["--grid", str(out / ("landing_grid.png" if tag == "1e-4" else f"landing_grid_{tag}.png"))]
    if which == "docs":
        mf.GRID_ROWS = (("lp", "largest"), ("lpbig", "all"), ("qp", "largest"))  # the order of the page's sections
        for base in ("cpo3", "cpo3_inf4", "cpo3_inf6"):
            argv += ["--exclude-solver", base]
    if which == "readme":
        argv += ["--neutral"]                          # no highlighted solver
        mf.SCS_STYLE.clear()
    sys.argv = ["make_figures.py", *argv]
    out.mkdir(parents=True, exist_ok=True)
    mf.main()
    if which == "tables":
        (HERE / "tables").mkdir(exist_ok=True)
        (HERE / "tables" / f"{tol}.csv").write_bytes((out / "geomean_summary.csv").read_bytes())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("merge", "verify", "threads", "figures", "list"))
    ap.add_argument("names", nargs="*")
    ap.add_argument("--rerun", type=Path)
    a = ap.parse_args()
    every = [f"{f}_{t}" for f, ts in TARGETS.items() for t in ts]
    if a.step == "merge":
        merge(a.rerun)
    elif a.step == "verify":
        verify(a.names or every)
    elif a.step == "threads":
        threads()
    elif a.step == "figures":
        figures(*a.names)
    else:
        print(*every)
        print("1e-4 1e-5 1e-6 infeas_1e-4 infeas_1e-6 infeas_1e-8 infsdp_1e-4")


if __name__ == "__main__":
    main()
