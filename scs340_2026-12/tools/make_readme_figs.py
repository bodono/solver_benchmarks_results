#!/usr/bin/env python3
"""The results repository's front-page figure set for scs340_2026-12: the SCS documentation's figure set (the build's
fig_docs) with cpo3 added and solver-neutral styling.

    ./run.sh            (= this file under the shared heavy-work lock, niced, with the build's harness on PYTHONPATH)

Writes work/ (cpo3's staged and verified rows, the figure inputs, logs, report.json, CHECKS.txt) and out/ (the
figures and their CSVs: exactly fig_docs' file names). Reads, never changes: the final build (archive_stage
.../scs340_campaign_2026-12: build/figin, build/fig_docs, build_tools), the cpo3 tooling (<home>/scs33_tools/cpo3_340:
spec/, logs/DONE_*, driver/CHECKED_*, results/, results_verified/, vs_clarabel/d200/), the harness (<home>/git/sb-baseline).

Steps (each checked; exit 1 on anything unexpected, before out/ is touched where possible):
  A  cpo3's launches named in CPO3_SERIES are finished, checked and verified (as the cpo3 stage required); every row
     of every drawn series has its series id, solver cpo3, a dataset of its family, the commit and threads set there.
     A one-problem shard with no row (out of memory) gets an explicit failure row (worker_error), as the build and the
     cpo3 stage did. With CPO3_SPLICE set, the re-run's launches pass the same test (in its own folder, at its own
     commit), every re-run row names the series row it replaces (spec "mirrors"), and the replaced rows are exactly the
     rows of the re-run's comparison file.
  B  stage/<family>__<series>/merged: derive.merge_runs of that series' shards (and the failure row). Where re-run rows
     are spliced in: orig_merged/ is that merge of the series' own rows, and merged/ the merge of the same shards with
     the replaced rows taken out (_kept/<shard>/) plus the re-run rows under the series id (_spliced/<shard>/, each
     with metadata.splice); every other row byte for byte orig_merged's.
  C  ver/<family>_<T>: derive.kkt_verify(stage, tol=10 x T, promote=True), the build's own call (build.py line 787),
     at exactly the tolerance the build's figure input records; cross-checked against the existing verified copies
     (ver_orig/<family>_<T>, the same call on orig_merged/, where rows are spliced in; the spliced rows against the
     re-run's own verified copies at the same tolerance, or, at 1e-5, which no copy covers, against the prediction
     from its 1e-3 copy).
  D  figin/<family>_<T>: the build's figure input byte for byte, then the drawn series' verified rows; refuses unless
     the series has one row per problem and the docs set's problem sizes (so its largest quartiles) are unchanged.
     SDP and SDPLIB-infeasible figures read the build's figure inputs (cpo3 has no PSD cone).
  E  out/: run_all.sh's docs-set calls (lines 93-111 and 123-124: --docs-labels, no SCS 3.3.2, no concurrent cuOpt,
     --bar-order rank, --lp-all, --no-run-tags, --solved-panel, the run choices of lines 59-68) through
     mkfig_readme.py --neutral, with cpo3 no longer excluded and drawn from CPO3_DRAW's series.
  F  every geomean_summary.csv / verification_summary.csv row that is not cpo3's equals fig_docs'; every panel has
     fig_docs' problem count; out/ has exactly fig_docs' file names; cpo3's solved counts are cross-checked against
     vs_clarabel/d200/per_problem_d200.csv and SCORE.md (tables in work/report.json), with the spliced rows'
     verdicts taken from the re-run's comparison file (gains and losses per panel in work/report.json "crosscheck_per_problem").
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
HOME = Path.home()

# ======================================================================================================================
# cpo3's rows: THE ONE PLACE TO CHANGE. To redraw with other cpo3 rows (for example a re-run with another linear-solver
# backend), add the new series here (its launches, commit and threads), point CPO3_DRAW at it, and run ./run.sh.
# A series whose base is not "cpo3" (e.g. cpo3_qdldl_1e-8) is drawn with cpo3's label and colour (CPO3_AS); its rows
# must sit in CPO3_ROOT/results/<campaign>/<shard>/ with the launch's spec, DONE, CHECKED and verify_summary files, as
# every cpo3 launch so far.
CPO3_ROOT = HOME / "scs33_tools" / "cpo3_340"
CPO3_CAMPAIGN = "scs340_cpo3"
CPO3_SERIES = {
    # cpo3 at its defaults with max_iters 200 (Clarabel's default iteration limit), threads 1, Faer (its default
    # linear-solver backend): QP, LP, Mittelmann from the c3_d200 launches; Netlib infeasible from the 12-11 run c3_infeas
    # (identical settings).
    "cpo3_1e-8": {"launches": ["c3_d200_qp", "c3_d200_lp", "c3_d200_mitt", "c3_infeas"],
                  "ref": "3d20e201e08717ef5784152f85bbc907723af59f", "threads": 1},
    # the same with tol_infeas_abs 1e-4 / 1e-6 (certificate tolerance at the tighter of target and default)
    "cpo3_inf4_1e-8": {"launches": ["c3_d200_infeas"], "ref": "3d20e201e08717ef5784152f85bbc907723af59f", "threads": 1},
    "cpo3_inf6_1e-8": {"launches": ["c3_d200_infeas"], "ref": "3d20e201e08717ef5784152f85bbc907723af59f", "threads": 1},
}
# The series each figure shows, {(family, target): series} (as PIQP's piqp_dflt_* on Netlib infeasible).
CPO3_DRAW = {
    ("qp", "1e-4"): "cpo3_1e-8", ("qp", "1e-5"): "cpo3_1e-8", ("qp", "1e-6"): "cpo3_1e-8",
    ("lp", "1e-4"): "cpo3_1e-8", ("lp", "1e-5"): "cpo3_1e-8", ("lp", "1e-6"): "cpo3_1e-8",
    ("lpbig", "1e-4"): "cpo3_1e-8", ("lpbig", "1e-5"): "cpo3_1e-8",
    ("infeas", "1e-4"): "cpo3_inf4_1e-8", ("infeas", "1e-6"): "cpo3_inf6_1e-8", ("infeas", "1e-8"): "cpo3_1e-8",
}
CPO3_AS = "cpo3"   # the solver whose label ("cpo3") and colour every cpo3 series is drawn with
# Re-run rows spliced into the drawn series, or None to draw the series' own rows only. The 27
# rows of the c3_d200 launches that failed there (at 10 x the series tag: all 31 failures but the four the harness
# killed, which returned no point; L1_sixm1000obs has no row) re-run with identical settings on cpo3-org/cpo3#32
# (returns the best iterate at the iteration and time limits; after a numerical breakdown it stops with the best
# iterate and the status numerical_error). Each re-run row replaces the row of the same (family, dataset, problem) in
# the series `into` names and is drawn under that series id (label cpo3). It keeps its
# own commit (metadata.runtime), run_id and artifact_dir, and metadata.splice records its campaign, launch, shard and
# series id, the commit and PR, and the row it replaces (campaign, launch, shard, series, commit, status, and the
# sha256 of both raw lines). The re-run must be in the cpo3 tooling's layout under `root` (spec/, logs/DONE_*,
# driver/CHECKED_*, results/<campaign>/<shard>/, results_verified/v1e-7/<campaign>/verify_summary_<launch>.json at
# "10 x tag, promote", and its v1e-3 / v1e-5 copies), each re-run shard must name the shard and series it mirrors
# (spec "mirrors"), and the replaced rows must be exactly the rows of `compare` (`rows` of them).
CPO3_SPLICE = {
    "root": CPO3_ROOT / "patch_2026-12-13",
    "campaign": "scs340_cpo3_patch",
    "launches": ["c3_p_small", "c3_p_mitt"],
    "ref": "2f8d9da95adfaef67989ffc11d96f3e9907f508a",
    "pr": "cpo3-org/cpo3#32",
    "threads": 1,
    "into": {"cpo3bp_1e-8": "cpo3_1e-8", "cpo3bp_inf4_1e-8": "cpo3_inf4_1e-8", "cpo3bp_inf6_1e-8": "cpo3_inf6_1e-8"},
    "compare": "compare_p_full.json",
    "rows": 27,
}
# ======================================================================================================================

# The final build as staged for the release archive of 2026-12-12 (kept in place on the build machine): its build/
# and build_tools/ are byte for byte those of this archive; its build_cpo3/verified is the earlier cpo3 stage's
# (cpo3 at 1e-4 and 1e-6, and Netlib infeasible at 1e-8), read for one cross-check of statuses only.
A = HOME / "scs33_tools/release_assets/refresh_2026-12-12/archive_stage/scs340_campaign_2026-12"
BUILD_FIGIN = A / "build" / "figin"
FIG_DOCS = A / "build" / "fig_docs"
BUILD_CPO3_VER = A / "build_cpo3" / "verified"
RUN_ALL = A / "build_tools" / "run_all.sh"
RUN_ALL_SHA256 = "5bb3031a0de9b097e3a8034408489a853f87419c221490f5ec654b5f440604f5"
HARNESS = HOME / "git" / "sb-baseline"
HARNESS_HEAD = "847b4aa7e87840957e01f2746332f63b5887b46f"
WRAPPER = HERE / "mkfig_readme.py"
WORK = HERE / "work"
OUT = HERE / "out"
D200 = CPO3_ROOT / "vs_clarabel" / "d200"
PER_PROBLEM = D200 / "per_problem_d200.csv"

FAMDS = {"qp": ["maros_meszaros", "qplib"], "lp": ["netlib", "kennington", "miplib_relax"],
         "lpbig": ["mittelmann0", "mittelmann1", "mittelmann2"], "infeas": ["netlib_infeasible"]}
NPROB = {"qp": 157, "lp": 354, "lpbig": 37, "infeas": 29}
LIMIT = {"qp": 300.0, "lp": 300.0, "lpbig": 1800.0, "infeas": 300.0}
ADDED_BY = "readme_figs_2026-12-13/make_readme_figs.py"
OOM_ERROR = ("out of memory: shard {shard} has no row (cpo3's 64 GiB cpo3_cpu container ran out of memory on this "
             "problem); counted as a failure, like the build's out-of-memory rows")

# run_all.sh's run choices (lines 59-69, sha256 pinned) and the docs set's flags (lines 123-124)
OPT = ["--use-run", "clarabel=1e-8", "--use-run", "piqp_dflt=1e-8", "--use-run", "highs=1e-7", "--use-run", "sdpa=1e-7",
       "--use-run", "cvxopt_dflt=1e-6", "--use-run", "cuopt_barrier=1e-4"]
INF = {"1e-4": ["--use-run", "clarabel=1e-8", "--use-run", "piqp_dflt=1e-8", "--use-run", "highs=1e-7"],
       "1e-6": ["--use-run", "clarabel=1e-8", "--use-run", "piqp_dflt_inf6=1e-8", "--use-run", "highs=1e-7"],
       "1e-8": []}
INFSDP = ["--use-run", "clarabel=1e-8", "--use-run", "sdpa=1e-7", "--use-run", "cvxopt_dflt=1e-6"]
NOQ = ["--exclude-solver", "qtqp_mkl", "--exclude-solver", "qtqp_cudss", "--exclude-solver", "qpo3"]   # line 69, cpo3 kept
SOLVED = ["--solved-panel"]
DOCS = ["--docs-labels", "--exclude-solver", "scs332_cpu", "--exclude-solver", "scs332_cudss", "--exclude-solver", "cuopt",
        "--bar-order", "rank", "--lp-all", "--no-run-tags"]
NEUTRAL = ["--neutral"]
# Bases the docs figures leave out (DOCS and NOQ): rows of these size nothing in them.
DOCS_EXCLUDE = frozenset({"scs332_cpu", "scs332_cudss", "cuopt", "qtqp_mkl", "qtqp_cudss", "qpo3"})
# make_figures a3343b36 (lines 116-148): datasets / problems a family's figures drop
FAMILY_DROP_DATASETS = {"lp": {"mittelmann"}, "qp": {"mpc"}}
TOL_TAG = re.compile(r"_(\d(?:\.\d+)?e-\d+)$")

# Spliced rows: {(family, series): {(dataset, problem): record}} (load_splice)
SP: dict = {}
# Statuses SCORE.md counts as solved (and the passing verdicts kkt_verify gives)
PASS = ("optimal", "primal_infeasible", "dual_infeasible")

checks: list = []
report: dict = {}


def die(msg: str) -> None:
    print(f"make_readme_figs: ABORT: {msg}", file=sys.stderr, flush=True)
    raise SystemExit(1)


def ok(cond: bool, name: str, detail: str = "") -> None:
    checks.append(("PASS" if cond else "FAIL", name, detail))
    print(f"{'PASS' if cond else 'FAIL'}  {name}" + (f": {detail}" if detail else ""), flush=True)
    if not cond:
        die(f"check failed: {name}: {detail}")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def lines(p: Path) -> list:
    return [x for x in p.read_bytes().split(b"\n") if x.strip()]


def rows(p: Path) -> list:
    return [json.loads(x) for x in lines(p)] if p.is_file() else []


def base_of(sid: str) -> str:
    return TOL_TAG.sub("", sid)


def tag_of(sid: str) -> str | None:
    m = TOL_TAG.search(sid)
    return m.group(1) if m else None


def read_csv(p: Path) -> list:
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def is_cpo3(r: dict) -> bool:
    return any(base_of(str(r.get("solver_id", ""))) == base_of(s) for s in CPO3_SERIES)


# --- A: launches and rows ---------------------------------------------------------------------------------------------

def spec(launch: str, root: Path = CPO3_ROOT) -> list:
    return json.loads((root / "spec" / f"spec_{launch}.json").read_text())


def check_launch(launch: str, ref: str, root: Path = CPO3_ROOT, campaign: str = CPO3_CAMPAIGN,
                 vdir: Path | None = None) -> None:
    """The cpo3 stage's readiness test (build_cpo3.py launch_state): finished, checked, verified at 10 x tag with
    promotion, each shard's verify_summary naming exactly its raw rows; a shard with no rows only as a solo OOM shard.
    `root`, `campaign` and `vdir` (the folder of the verify summaries) default to the cpo3 tooling's; a spliced
    re-run passes its own."""
    d = root
    vdir = vdir or d / "results_verified" / campaign
    ok((d / "logs" / f"DONE_{launch}").is_file() and (d / "driver" / f"CHECKED_{launch}").is_file(),
       f"A {launch}: finished (logs/DONE) and checked (driver/CHECKED)")
    vs = json.loads((vdir / f"verify_summary_{launch}.json").read_text())
    ok(vs.get("cpo3") == ref and vs.get("rule") == "10 x tag, promote",
       f"A {launch}: verify_summary at cpo3 {ref[:8]}, rule '10 x tag, promote'", f"{vs.get('cpo3')}, {vs.get('rule')}")
    bad = []
    for s in spec(launch, root):
        if s.get("campaign") != campaign or s.get("cpo3_ref") != ref:
            bad.append(f"{s['name']}: campaign {s.get('campaign')} ref {s.get('cpo3_ref')}")
            continue
        raw = d / "results" / campaign / s["name"] / "results.jsonl"
        n = len(lines(raw)) if raw.is_file() else 0
        if n == 0:
            if not (solo_problem(s) and s["name"] in vs.get("no_rows", [])):
                bad.append(f"{s['name']}: no rows")
            continue
        if n != s["problems"]:
            bad.append(f"{s['name']}: {n} rows, spec {s['problems']}")
        got = (vs.get("shards") or {}).get(s["name"]) or {}
        if got.get("source_sha256") != sha256(raw):
            bad.append(f"{s['name']}: verify_summary does not name these raw rows")
    ok(not bad, f"A {launch}: every shard has its spec's rows, named by verify_summary (or is a solo OOM shard)",
       "; ".join(bad[:4]))


def solo_problem(s: dict) -> str | None:
    if "_solo_" in s["name"] and s["problems"] == 1 and s["runner"] == "cpo3_cpu":
        return s["name"].split("_solo_", 1)[1]
    return None


def shards_of(series: str, fam: str) -> list:
    out = []
    for launch in CPO3_SERIES[series]["launches"]:
        out += [dict(s, launch=launch) for s in spec(launch) if s["solver_id"] == series and s["family"] == fam]
    return out


def check_rows(series: str, fam: str, s: dict, rs: list, cfg: dict | None = None) -> None:
    """Every row of shard `s` has the series id, solver cpo3, a dataset of the family, the shard's time limit is the
    family's, every row that recorded its runtime names the commit cfg["ref"], and every row cpo3 returned records
    `threads` cfg["threads"] (cfg: the series' CPO3_SERIES entry, or CPO3_SPLICE for a re-run shard)."""
    cfg = cfg or CPO3_SERIES[series]
    bad = []
    if float(s["time_limit_secs"]) != LIMIT[fam]:
        bad.append(f"time limit {s['time_limit_secs']}")
    for r in rs:
        if r.get("solver_id") != series or r.get("solver") != "cpo3" or r.get("dataset") not in FAMDS[fam]:
            bad.append(f"row {r.get('dataset')}/{r.get('problem')} {r.get('solver_id')} {r.get('solver')}")
        md = r.get("metadata") or {}
        rt = md.get("runtime")
        if rt is not None:
            commit = (((rt.get("solver_package_vcs") or {}).get("cpo3")) or {}).get("commit_id")
            if commit != cfg["ref"]:
                bad.append(f"{r.get('problem')}: cpo3 commit {commit}")
        thr = (r.get("info") or {}).get("threads")
        if thr is None and r.get("status") not in ("worker_error", "time_limit"):
            bad.append(f"{r.get('problem')}: {r.get('status')} without info.threads")
        elif thr is not None and thr != cfg["threads"]:
            bad.append(f"{r.get('problem')}: threads {thr}")
    ok(not bad, f"A {s['name']}: {len(rs)} rows; series id, solver, datasets, time limit, commit, threads",
       "; ".join(bad[:3]))


# --- A (splice): the re-run rows that replace rows of a drawn series ----------------------------------------------------

def key_of(r: dict) -> tuple:
    return (r["dataset"], str(r["problem"]))


def tol_dir(tol: float) -> str:
    """The re-run's folder of its verified copies at `tol`: v1e-3, v1e-5, v1e-7."""
    return "v" + f"{tol:.0e}".replace("e-0", "e-")


def commit_of(r: dict) -> str | None:
    rt = (r.get("metadata") or {}).get("runtime") if isinstance(r.get("metadata"), dict) else None
    return ((((rt or {}).get("solver_package_vcs") or {}).get("cpo3")) or {}).get("commit_id")


def load_splice() -> None:
    """Fill SP from CPO3_SPLICE: every re-run launch ready (check_launch in the re-run's folder at its commit, plus its
    verified copies at 1e-3 and 1e-5), every re-run shard one row of the shard's problem with the re-run's series id,
    commit and threads, mirroring a shard of a launch of the series it goes into, whose own row for that problem
    failed at 10 x tag (the original per-shard verified copy and the comparison file agree); the replaced rows are
    exactly the comparison file's rows."""
    cfg = CPO3_SPLICE
    if cfg is None:
        report["splice"] = None
        return
    root, camp, ref = cfg["root"], cfg["campaign"], cfg["ref"]
    vroot = root / "results_verified"
    for launch in cfg["launches"]:
        check_launch(launch, ref, root=root, campaign=camp, vdir=vroot / tol_dir(1e-7) / camp)
        names = {s["name"] for s in spec(launch, root)}
        for tol in (1e-3, 1e-5, 1e-7):
            vs = json.loads((vroot / tol_dir(tol) / camp / f"verify_summary_{launch}.json").read_text())
            have = {n for n in names if (vroot / tol_dir(tol) / camp / n / "results.jsonl").is_file()}
            rule = "10 x tag, promote" if tol == 1e-7 else f"tol {tol}, promote"
            ok(vs.get("cpo3") == ref and vs.get("rule") == rule and set(vs.get("shards") or {}) == names == have,
               f"A {launch}: the re-run's verified copies at {tol:g} ('{rule}'), one per shard, at cpo3 {ref[:8]}",
               f"{vs.get('cpo3')}, {vs.get('rule')}, {len(have)} of {len(names)} shards")
    cmp = json.loads((root / cfg["compare"]).read_text())
    expected = {(c["family"], c["d200_sid"], c["dataset"], str(c["problem"])): c for c in cmp["rows"]}
    ok(len(expected) == len(cmp["rows"]) == cfg["rows"],
       f"A {cfg['compare']}: {cfg['rows']} rows, one per (family, series, problem)", f"{len(cmp['rows'])} rows")
    bad, found, table = [], set(), []
    for launch in cfg["launches"]:
        for s in spec(launch, root):
            sid, m, fam = s["solver_id"], s.get("mirrors") or {}, s["family"]
            target = cfg["into"].get(sid)
            if (target is None or m.get("solver_id") != target or s["problems"] != 1
                    or m.get("launch") not in CPO3_SERIES[target]["launches"]):
                bad.append(f"{s['name']}: series {sid} -> {target}, mirrors {m}")
                continue
            src = [x for x in spec(m["launch"]) if x["name"] == m.get("shard")]
            if (len(src) != 1 or src[0]["family"] != fam or src[0]["dataset"] != s["dataset"]
                    or src[0]["solver_id"] != target or src[0]["time_limit_secs"] != s["time_limit_secs"]):
                bad.append(f"{s['name']}: mirrors {m.get('launch')}/{m.get('shard')}, not a {fam} {s['dataset']} "
                           f"{target} shard with the same time limit")
                continue
            raw = root / "results" / camp / s["name"]
            raw_lines = lines(raw / "results.jsonl")
            rs = [json.loads(x) for x in raw_lines]
            if len(rs) != 1 or key_of(rs[0]) != (s["dataset"], str(s["problem"])):
                bad.append(f"{s['name']}: {len(rs)} rows, not one row of {s['dataset']}/{s['problem']}")
                continue
            check_rows(sid, fam, s, rs, cfg)
            k = key_of(rs[0])
            hits = [x for x in lines(CPO3_ROOT / "results" / CPO3_CAMPAIGN / m["shard"] / "results.jsonl")
                    if key_of(json.loads(x)) == k]
            o_ver = [r for r in rows(CPO3_ROOT / "results_verified" / CPO3_CAMPAIGN / m["shard"] / "results.jsonl")
                     if key_of(r) == k]
            c = expected.get((fam, target, *k))
            if len(hits) != 1 or len(o_ver) != 1 or c is None:
                bad.append(f"{s['name']}: {len(hits)} rows of {k} in {m['shard']}, {len(o_ver)} verified, "
                           f"comparison row {c is not None}")
                continue
            orig = json.loads(hits[0])
            if (c["shard"] != s["name"] or c["src"] != m["shard"] or c["sid"] != sid
                    or orig.get("solver_id") != target or commit_of(orig) not in (None, CPO3_SERIES[target]["ref"])
                    or c["d200_v1e-7"]["solved"] or o_ver[0]["status"] != c["d200_v1e-7"]["status"]
                    or c["d200"]["status"] != orig["status"] or c["patch"]["status"] != rs[0]["status"]):
                bad.append(f"{s['name']}: does not match the comparison row, or its replaced row ({orig.get('status')}, "
                           f"verified {o_ver[0]['status']}) solved at 10 x tag")
                continue
            replaces = {"campaign": CPO3_CAMPAIGN, "launch": m["launch"], "shard": m["shard"], "solver_id": target,
                        "cpo3_commit": CPO3_SERIES[target]["ref"], "status": orig["status"],
                        "raw_sha256": hashlib.sha256(hits[0]).hexdigest()}
            splice_md = {"by": ADDED_BY, "campaign": camp, "launch": launch, "shard": s["name"], "solver_id": sid,
                         "cpo3_commit": ref, "cpo3_pr": cfg["pr"], "raw_sha256": hashlib.sha256(raw_lines[0]).hexdigest(),
                         "replaces": replaces}
            row = json.loads(raw_lines[0])
            row["solver_id"] = target
            if not isinstance(row.get("metadata"), dict):
                row["metadata"] = {}
            row["metadata"]["splice"] = splice_md
            man = json.loads((raw / "manifest.json").read_text())
            n_ids = 0
            for e in (man.get("config") or {}).get("solvers") or []:
                if e.get("id") == sid:
                    e["id"] = target
                    n_ids += 1
            if n_ids != 1:
                bad.append(f"{s['name']}: manifest names {sid} {n_ids} times")
                continue
            man["splice"] = dict(splice_md, note=f"solver id {sid} renamed {target}: this shard's row replaces "
                                                 f"{target}'s row of {k[0]}/{k[1]} (shard {m['shard']})")
            found.add((fam, target, *k))
            SP.setdefault((fam, target), {})[k] = {"row": row, "raw_line": raw_lines[0], "manifest": man, "sid": sid,
                                                   "shard": s["name"], "launch": launch, "orig_line": hits[0],
                                                   "replaces": replaces, "compare": c}
            table.append({"family": fam, "series": target, "dataset": k[0], "problem": k[1],
                          "rerun": {"launch": launch, "shard": s["name"], "status": rs[0]["status"],
                                    "raw_status": (rs[0].get("info") or {}).get("raw_status"),
                                    "time": rs[0].get("run_time_seconds"), "error": (rs[0].get("error") or "")[:80]},
                          "original": {"launch": m["launch"], "shard": m["shard"], "status": orig["status"],
                                       "time": orig.get("run_time_seconds"), "verified_1e-7": o_ver[0]["status"]}})
    ok(not bad, f"A splice: every re-run shard mirrors a shard of the series it goes into, matches the comparison file, "
       f"and replaces a row that failed at 10 x tag", "; ".join(bad[:3]))
    ok(found == set(expected) and len(found) == cfg["rows"],
       f"A splice: the replaced rows are exactly the {cfg['rows']} rows of {cfg['compare']}",
       f"{len(found)} found; missing {sorted(set(expected) - found)[:3]}; extra {sorted(found - set(expected))[:3]}")
    report["splice"] = {"config": {k: str(v) for k, v in cfg.items() if k != "into"} | {"into": cfg["into"]},
                        "rows": sorted(table, key=lambda r: (r["family"], r["series"], r["dataset"], r["problem"]))}


# --- B, C: stage and verify ---------------------------------------------------------------------------------------------

def stage(derive, series: str, fam: str) -> Path:
    d = WORK / "stage" / f"{fam}__{series}"
    if (d / "merged").is_dir():
        return d / "merged"
    shards = shards_of(series, fam)
    ok(bool(shards), f"B {fam} {series}: has shards", f"{len(shards)}")
    dirs, added, src = [], [], []
    for s in sorted(shards, key=lambda s: s["name"]):
        raw = CPO3_ROOT / "results" / CPO3_CAMPAIGN / s["name"]
        rs = rows(raw / "results.jsonl")
        if not rs:
            prob = solo_problem(s)
            host = raw / "host.txt"
            blocks = host.read_text(errors="replace").count("=== container start ") if host.is_file() else 0
            ok(prob is not None and blocks > 0, f"A {s['name']}: no row (out of memory), one-problem shard with a "
               f"container record", f"problem {prob}, {blocks} container blocks")
            added.append({"dataset": s["dataset"], "problem": prob, "solver_id": series, "solver": "cpo3",
                          "run_id": "readme_figs_added", "status": "worker_error", "run_time_seconds": None,
                          "objective_value": None, "kkt": None, "error": OOM_ERROR.format(shard=s["name"]),
                          "metadata": {"added_by": ADDED_BY}})
            src.append({"shard": s["name"], "launch": s["launch"], "rows": 0, "out_of_memory": prob})
            continue
        check_rows(series, fam, s, rs)
        dirs.append(raw)
        src.append({"shard": s["name"], "launch": s["launch"], "rows": len(rs),
                    "results_sha256": sha256(raw / "results.jsonl")})
    if added:
        (d / "_added").mkdir(parents=True)
        (d / "_added" / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in added))
        dirs.append(d / "_added")
    d.mkdir(parents=True, exist_ok=True)
    sp = SP.get((fam, series), {})
    own = d / ("orig_merged" if sp else "merged")      # the series' own rows (merged/ itself when nothing is spliced)
    res = derive.merge_runs(dirs, own)
    ok(res["duplicate_keys"] == 0 and not res["mixed_forms"] and not res.get("skipped_lines"),
       f"B {fam} {series}: merged, no duplicate key, no problem posed two ways, no skipped line",
       f"{res['rows']} rows from {res['sources']} sources")
    probs = {(r["dataset"], str(r["problem"])) for r in rows(own / "results.jsonl")}
    ok(len(probs) == NPROB[fam] == res["rows"], f"B {fam} {series}: one row per problem of the family's {NPROB[fam]}",
       f"{res['rows']} rows, {len(probs)} problems")
    report.setdefault("stage", {})[f"{fam}__{series}"] = {"sources": src, "added": [a["problem"] for a in added],
                                                          "rows": res["rows"]}
    if sp:
        splice(derive, d, dirs, sp, series, fam)
    return d / "merged"


def splice(derive, d: Path, dirs: list, sp: dict, series: str, fam: str) -> None:
    """merged/ = derive.merge_runs of the series' shards with the replaced rows taken out (_kept/<shard>/: the shard's
    other lines byte for byte, its manifest, run config and events) and of the re-run rows under the series id
    (_spliced/<re-run shard>/: the row with metadata.splice, the re-run shard's manifest with the series id). Checks:
    the same problems as orig_merged/, the lines of exactly the spliced problems differ, every other line is byte for
    byte orig_merged's, and each spliced row is its raw re-run row but for the series id and metadata.splice."""
    by_shard: dict = {}
    for k, rec in sp.items():
        by_shard.setdefault(rec["replaces"]["shard"], set()).add(k)
    sdirs, kept = [], []
    for src in dirs:
        keys = by_shard.pop(src.name, None) if src.name != "_added" else None
        if not keys:
            sdirs.append(src)
            continue
        kd = d / "_kept" / src.name
        kd.mkdir(parents=True)
        all_lines = lines(src / "results.jsonl")
        keep = [x for x in all_lines if key_of(json.loads(x)) not in keys]
        ok(len(all_lines) - len(keep) == len(keys), f"B {fam} {series}: {src.name} without its {len(keys)} replaced "
           f"row(s)", f"{len(all_lines)} -> {len(keep)} rows; {', '.join(sorted(p for _, p in keys))}")
        (kd / "results.jsonl").write_bytes(b"".join(x + b"\n" for x in keep))
        for name in ("manifest.json", "run_config.yaml", "run_config.json", "events.jsonl"):
            if (src / name).is_file():
                shutil.copy2(src / name, kd / name)
        sdirs.append(kd)
        kept.append({"shard": src.name, "rows": len(all_lines), "kept": len(keep),
                     "removed": sorted(p for _, p in keys)})
    ok(not by_shard, f"B {fam} {series}: every replaced row's shard is one of the series' shards", f"{sorted(by_shard)}")
    for k, rec in sorted(sp.items(), key=lambda kv: kv[1]["shard"]):
        sd = d / "_spliced" / rec["shard"]
        sd.mkdir(parents=True)
        (sd / "results.jsonl").write_text(json.dumps(rec["row"]) + "\n")
        (sd / "manifest.json").write_text(json.dumps(rec["manifest"], indent=2))
        sdirs.append(sd)
    res = derive.merge_runs(sdirs, d / "merged")
    ok(res["duplicate_keys"] == 0 and not res["mixed_forms"] and not res.get("skipped_lines"),
       f"B {fam} {series} spliced: merged, no duplicate key, no problem posed two ways, no skipped line",
       f"{res['rows']} rows from {res['sources']} sources")
    old = {key_of(json.loads(x)): x for x in lines(d / "orig_merged" / "results.jsonl")}
    new = {key_of(json.loads(x)): x for x in lines(d / "merged" / "results.jsonl")}
    changed = {k for k in new if new[k] != old.get(k)}
    ok(len(new) == res["rows"] == NPROB[fam] and set(new) == set(old) and changed == set(sp),
       f"B {fam} {series} spliced: the family's {NPROB[fam]} problems; exactly the {len(sp)} re-run rows differ from "
       f"the series' own, every other row byte for byte", f"{len(changed)} rows differ")
    bad = []
    for k, rec in sp.items():
        r = json.loads(new[k])
        md = r["metadata"].pop("splice", None)
        r["solver_id"] = rec["sid"]
        if r != json.loads(rec["raw_line"]) or md != rec["row"]["metadata"]["splice"]:
            bad.append(k)
    ok(not bad, f"B {fam} {series} spliced: each spliced row is its raw re-run row but for the series id and "
       f"metadata.splice", f"{bad[:3]}")
    report["stage"][f"{fam}__{series}"]["splice"] = {
        "kept": kept, "spliced": sorted(rec["shard"] for rec in sp.values()), "rows": res["rows"],
        "orig_merged_sha256": sha256(d / "orig_merged" / "results.jsonl"),
        "merged_sha256": sha256(d / "merged" / "results.jsonl")}


def verify(derive, merged: Path, fam: str, t: str, series: str, into: str = "ver") -> Path:
    out = WORK / into / f"{fam}_{t}"
    want = json.loads((BUILD_FIGIN / f"{fam}_{t}" / "manifest.json").read_text())["derived"]
    tol = 10 * float(t)                       # build.py line 787 and build_cpo3.py: tol=10 * float(T), promote=True
    ok(want.get("kind") == "kkt_verify" and want.get("rule") == "fixed" and want.get("tol") == tol
       and want.get("promote") is True,
       f"C {fam}_{t}: the build's figure input records kkt_verify fixed tol {tol!r}, promote (the same call here)",
       f"{want.get('rule')} {want.get('tol')!r} promote {want.get('promote')}")
    out.parent.mkdir(parents=True, exist_ok=True)
    res = derive.kkt_verify(merged, out, tol=tol, promote=True)
    what = series + (" (its own rows, before the splice)" if into == "ver_orig" else "")
    ok(not res.get("skipped_lines"), f"C {fam}_{t}: {what} verified at {tol:g}, promote, nothing skipped")
    vr = rows(out / "results.jsonl")
    bad = [r["problem"] for r in vr if (r.get("metadata") or {}).get("kkt_verify")
           and r["metadata"]["kkt_verify"].get("tol") != tol]
    added = [r for r in vr if (r.get("metadata") or {}).get("added_by") == ADDED_BY]
    ok(not bad and all(r["status"] == "worker_error" for r in added),
       f"C {fam}_{t}: every checked row records tol {tol!r}; the added out-of-memory rows stay worker_error",
       f"{len(added)} added rows")
    return out


def splice_verify(fam: str, t: str, series: str, ver: Path, ver_orig: Path, sp: dict) -> dict:
    """The verified spliced series against the verified series' own rows (every row but the spliced ones byte for
    byte) and the spliced rows against the re-run's own verified copy at the same tolerance (status, and the row but
    for the series id and metadata.splice), or, where the re-run has no copy at this tolerance (1e-4, for target 1e-5),
    against the prediction from its 1e-3 copy: a passing status here iff that copy passed and its worst residual (the
    verification's metadata.kkt_verify.worst, which does not depend on the tolerance) is at most 10 x T. Returns the
    per-row verdicts for the report."""
    tol = 10 * float(t)
    new = {key_of(json.loads(x)): x for x in lines(ver / "results.jsonl")}
    old = {key_of(json.loads(x)): x for x in lines(ver_orig / "results.jsonl")}
    changed = {k for k in new if new[k] != old.get(k)}
    ok(set(new) == set(old) and changed == set(sp),
       f"C {fam}_{t}: {series} spliced: every verified row but the {len(sp)} spliced ones byte for byte the series' own "
       f"verified row", f"{len(new) - len(changed)} rows byte for byte, {len(changed)} differ")
    cfg = CPO3_SPLICE
    vroot = cfg["root"] / "results_verified"
    copy_dir = vroot / tol_dir(tol) / cfg["campaign"]
    pred_dir = vroot / tol_dir(1e-3) / cfg["campaign"]
    out, bad, same_rows = {}, [], 0
    for k, rec in sorted(sp.items()):
        r = json.loads(new[k])
        kv = (r.get("metadata") or {}).get("kkt_verify") or {}
        o = json.loads(old[k])
        e = {"status": r["status"], "worst": kv.get("worst"), "verdict": kv.get("verdict"),
             "late": (r.get("run_time_seconds") or 0) > LIMIT[fam] * 1.01, "original_status": o["status"],
             "original_late": (o.get("run_time_seconds") or 0) > LIMIT[fam] * 1.01}
        if copy_dir.is_dir():
            c = rows(copy_dir / rec["shard"] / "results.jsonl")
            if len(c) != 1 or c[0]["status"] != r["status"]:
                bad.append(f"{k}: {r['status']} here, re-run copy {[x['status'] for x in c]}")
            else:
                # equal but for the series id, metadata.splice and the float spelling of the tolerance (10 * 1e-6 is
                # 9.999999999999999e-06 here, as in the build's figure inputs; the re-run's 1e-5 copy wrote 1e-05)
                r2 = json.loads(new[k])
                r2["metadata"].pop("splice", None)
                r2["solver_id"] = rec["sid"]
                c2 = json.loads(json.dumps(c[0]))
                for x in (r2, c2):
                    kvx = (x.get("metadata") or {}).get("kkt_verify")
                    if isinstance(kvx, dict) and isinstance(kvx.get("tol"), float) and math.isclose(kvx["tol"], tol,
                                                                                                    rel_tol=1e-12):
                        kvx["tol"] = "10 x T"
                same_rows += r2 == c2
            e["check"] = f"re-run copy {tol_dir(tol)}"
        else:
            c = rows(pred_dir / rec["shard"] / "results.jsonl")
            ckv = ((c[0].get("metadata") or {}).get("kkt_verify") or {}) if len(c) == 1 else {}
            want = (len(c) == 1 and c[0]["status"] in PASS and ckv.get("worst") is not None and ckv["worst"] <= tol)
            if want != (r["status"] in PASS) or (ckv.get("worst") != kv.get("worst")):
                bad.append(f"{k}: {r['status']} (worst {kv.get('worst')}) here, predicted pass {want} from the 1e-3 "
                           f"copy (worst {ckv.get('worst')})")
            e["check"] = "predicted from re-run copy v1e-3"
        out[f"{k[0]}/{k[1]}"] = e
    if copy_dir.is_dir():
        ok(not bad, f"C {fam}_{t}: {series}: the {len(sp)} spliced rows have the status of the re-run's own verified "
           f"copy at {tol:g} ({tol_dir(tol)})", f"{len(sp) - len(bad)} of {len(sp)}; {same_rows} rows equal but for "
           f"the series id, metadata.splice and the float spelling of the tolerance"
           + ("; " + "; ".join(bad[:3]) if bad else ""))
    else:
        ok(not bad, f"C {fam}_{t}: {series}: the {len(sp)} spliced rows pass at {tol:g} exactly where the re-run's 1e-3 "
           f"copy passed with a worst residual <= {tol:g} (no re-run copy at {tol:g}); same worst residual",
           "; ".join(bad[:3]))
    return {"rows": out, "same_rows": same_rows if copy_dir.is_dir() else None}


def cross_verify(fam: str, t: str, series: str, ver: Path) -> dict:
    """Compare this verification with the existing copies made with the same call: ver_d200/c3_<T>/<shard>
    (vs_clarabel/d200/d200_view.py: derive.kkt_verify(raw shard, tol=10 x T, promote), harness sb-baseline), the cpo3
    stage's build_cpo3/verified/<fam>_<T> (derive.kkt_verify of the merged family at 10 x T), and, where T is the
    series' own tag, the per-shard copies in results_verified (10 x tag)."""
    mine = {(r["dataset"], str(r["problem"])): (x, r) for x, r in
            ((x, json.loads(x)) for x in lines(ver / "results.jsonl"))}
    res = {}
    vdir = D200 / "ver_d200" / f"c3_{t}"
    other = {}
    for s in shards_of(series, fam):
        p = vdir / s["name"] / "results.jsonl"
        for x in (lines(p) if p.is_file() else []):
            r = json.loads(x)
            other[(r["dataset"], str(r["problem"]))] = (x, r)
    if other:
        same_bytes = sum(other[k][0] == mine[k][0] for k in other if k in mine)
        same_status = sum(other[k][1]["status"] == mine[k][1]["status"] for k in other if k in mine)
        ok(same_status == len(other), f"C {fam}_{t}: {series} statuses equal vs_clarabel/d200 ver_d200/c3_{t} "
           f"(own kkt_verify of the raw shards at the same tol)", f"{same_status} of {len(other)} rows; "
           f"{same_bytes} byte for byte")
        res["ver_d200"] = {"rows": len(other), "same_status": same_status, "same_bytes": same_bytes}
    if (BUILD_CPO3_VER / f"{fam}_{t}" / "results.jsonl").is_file():
        st = {}
        for x in lines(BUILD_CPO3_VER / f"{fam}_{t}" / "results.jsonl"):
            if series.encode() in x:
                r = json.loads(x)
                if r["solver_id"] == series:
                    st[(r["dataset"], str(r["problem"]))] = (x, r)
        if st:
            same_bytes = sum(st[k][0] == mine[k][0] for k in st if k in mine)
            same_status = sum(st[k][1]["status"] == mine[k][1]["status"] for k in st if k in mine)
            ok(same_status == len(st), f"C {fam}_{t}: {series} statuses equal the cpo3 stage's build_cpo3/verified/"
               f"{fam}_{t}", f"{same_status} of {len(st)}; {same_bytes} byte for byte")
            res["build_cpo3"] = {"rows": len(st), "same_status": same_status, "same_bytes": same_bytes}
    if tag_of(series) == t:
        per = {}
        for s in shards_of(series, fam):
            for r in rows(CPO3_ROOT / "results_verified" / CPO3_CAMPAIGN / s["name"] / "results.jsonl"):
                per[(r["dataset"], str(r["problem"]))] = r["status"]
        same = sum(per[k] == mine[k][1]["status"] for k in per if k in mine)
        ok(same == len(per), f"C {fam}_{t}: {series} statuses equal the per-shard verified copies (results_verified, "
           f"10 x tag)", f"{same} of {len(per)}")
        res["results_verified"] = {"rows": len(per), "same_status": same}
    return res


# --- D: figure inputs -----------------------------------------------------------------------------------------------------

def row_size(r: dict) -> float | None:
    md = r.get("metadata") if isinstance(r.get("metadata"), dict) else {}
    a = md.get("nnz_a")
    if not (isinstance(a, (int, float)) and not isinstance(a, bool) and math.isfinite(a)):
        return None
    p = md.get("nnz_p")
    p = p if isinstance(p, (int, float)) and not isinstance(p, bool) and math.isfinite(p) else 0
    return float(a) + float(p)


def sizes_of(rs: list, exclude: frozenset) -> dict:
    out: dict = {}
    for r in rs:
        if base_of(r["solver_id"]) in exclude or tag_of(r["solver_id"]) is None:
            continue
        v = row_size(r)
        if v is not None:
            k = (r["dataset"], str(r["problem"]))
            out[k] = max(out.get(k, v), v)
    return out


def figure_input(fam: str, t: str, series: str, ver: Path) -> Path:
    k = f"{fam}_{t}"
    wd = BUILD_FIGIN / k
    wrec = json.loads((wd / "figin.json").read_text())
    wbytes = (wd / "results.jsonl").read_bytes()
    ok(wrec.get("family") == fam and wrec.get("target") == t and wbytes.endswith(b"\n")
       and wrec.get("results_sha256") == hashlib.sha256(wbytes).hexdigest(),
       f"D figin/{k}: the build's figure input is the one its figin.json records")
    w_rows = [json.loads(x) for x in wbytes.split(b"\n") if x.strip()]
    ok(not any(is_cpo3(r) for r in w_rows), f"D figin/{k}: the build's input holds no cpo3 row")
    c3 = lines(ver / "results.jsonl")
    c3_rows = [json.loads(x) for x in c3]
    probs = {(r["dataset"], str(r["problem"])) for r in c3_rows}
    universe = {(r["dataset"], str(r["problem"])) for r in w_rows}
    ok(len(c3) == NPROB[fam] and probs == universe and {r["solver_id"] for r in c3_rows} == {series},
       f"D figin/{k}: {series} has one row per problem of the build input's {len(universe)}",
       f"{len(c3)} rows, {len(probs)} problems")
    new = wbytes + b"\n".join(c3) + b"\n"
    new_rows = w_rows + c3_rows
    s_old, s_new = sizes_of(w_rows, DOCS_EXCLUDE), sizes_of(new_rows, DOCS_EXCLUDE)
    moved = sorted(p for p in set(s_old) | set(s_new) if s_old.get(p) != s_new.get(p))
    ok(not moved, f"D figin/{k}: for the docs set, cpo3's rows size no new problem and change no problem's size "
       f"(largest quartile unchanged)", f"{len(s_old)} problems sized" + (f"; moved {moved[:5]}" if moved else ""))
    d = WORK / "figin" / k
    d.mkdir(parents=True)
    (d / "results.jsonl").write_bytes(new)
    os.symlink(wd / "manifest.json", d / "manifest.json")
    tag = tag_of(series)
    rec = dict(wrec)
    entry = {"source": series, "rows": len(c3), "run": tag, "use_run": None if tag == t else f"{base_of(series)}={tag}"}
    sp = SP.get((fam, series), {})
    if sp:
        entry["spliced"] = {"rows": len(sp), "campaign": CPO3_SPLICE["campaign"], "cpo3_commit": CPO3_SPLICE["ref"],
                            "cpo3_pr": CPO3_SPLICE["pr"], "problems": sorted(f"{d}/{p}" for d, p in sp),
                            "replacing": f"rows of {series} at cpo3 {CPO3_SERIES[series]['ref'][:8]}"}
    rec["series"] = dict(wrec["series"], **{base_of(series): entry})
    rec.update(rows=len(new_rows), results_sha256=hashlib.sha256(new).hexdigest(), source=str(ver / "results.jsonl"),
               source_sha256=sha256(ver / "results.jsonl"),
               built_on={"figin": str(wd), "results_sha256": wrec["results_sha256"],
                         "manifest_sha256": sha256(wd / "manifest.json")})
    (d / "figin.json").write_text(json.dumps(rec, indent=1, sort_keys=True))
    report.setdefault("figure_inputs", {})[k] = {"build_rows": len(w_rows), "cpo3_rows": len(c3), "series": series,
                                                  "results_sha256": rec["results_sha256"]}
    return d


# --- E: figures -------------------------------------------------------------------------------------------------------------

def cpo3_flags(fams: list, t: str) -> list:
    """--use-run for every cpo3 series a call shows from another run (family-qualified, so families may differ) and
    --series-as for every cpo3 base that is not cpo3 itself."""
    out, seen = [], set()
    for fam in fams:
        series = CPO3_DRAW.get((fam, t))
        if series is None:
            continue
        b, tag = base_of(series), tag_of(series)
        if tag != t:
            out += ["--use-run", f"{fam}:{b}={tag}"]
        if b != CPO3_AS and b not in seen:
            out += ["--series-as", f"{b}={CPO3_AS}"]
            seen.add(b)
    return out


def figures(V: dict) -> list:
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(HARNESS))
    calls = []

    def fig(name: str, out_dir: Path, fams: dict, t: str, choice: list, extra: list = ()) -> None:
        args = [str(out_dir), *[f"{f}={V[f'{f}_{t}']}" for f in fams], "--tol-tag", t, *choice, *NOQ, *SOLVED,
                "--no-size-lookup", *extra, *DOCS, *NEUTRAL, *cpo3_flags(list(fams), t)]
        cmd = [sys.executable, "-B", "-P", str(WRAPPER), *args]
        with open(WORK / "logs" / f"{name}.log", "w") as log:
            r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, env=env)
        if r.returncode:
            tail = (WORK / "logs" / f"{name}.log").read_text().splitlines()[-25:]
            die(f"figures {name} failed:\n" + "\n".join(tail))
        print(f"  figures {name} -> {out_dir}", flush=True)
        calls.append(["mkfig_readme.py", *[a.replace(str(HERE) + "/", "").replace(str(A) + "/", "<archive>/")
                                           for a in args]])

    fig("1e-4", OUT / "1e-4", ["qp", "lp", "lpbig", "sdp"], "1e-4", OPT,
        ["--grid", str(OUT / "1e-4" / "landing_grid.png")])
    fig("1e-5", OUT / "1e-5", ["qp", "lp", "lpbig"], "1e-5", OPT, ["--grid", str(OUT / "1e-5" / "landing_grid_1e-5.png")])
    fig("1e-6", OUT / "1e-6", ["qp", "lp", "sdp"], "1e-6", OPT)
    for t in ("1e-4", "1e-6", "1e-8"):
        fig(f"infeas_{t}", OUT / f"infeas_{t}", ["infeas"], t, INF[t])
    fig("infsdp_1e-4", OUT / "infsdp_1e-4", ["infsdp"], "1e-4", INFSDP)
    return calls


# --- F: comparison with fig_docs and cross-checks -----------------------------------------------------------------------

def compare() -> None:
    ok(sorted(p.name for p in OUT.iterdir()) == sorted(p.name for p in FIG_DOCS.iterdir()),
       "F out/: fig_docs' directories")
    rep = {}
    for d in sorted(p for p in FIG_DOCS.iterdir() if p.is_dir()):
        mine = OUT / d.name
        ok(sorted(p.name for p in mine.iterdir()) == sorted(p.name for p in d.iterdir()),
           f"F out/{d.name}: exactly fig_docs' file names", f"{len(list(d.iterdir()))} files")
        for name in ("geomean_summary.csv", "verification_summary.csv"):
            a, b = read_csv(mine / name), read_csv(d / name)
            rest = [r for r in a if not is_cpo3(r)]
            key = lambda r: json.dumps(r, sort_keys=True)  # noqa: E731
            ok(sorted(map(key, rest)) == sorted(map(key, b)),
               f"F out/{d.name}/{name}: every row that is not cpo3's equals fig_docs'",
               f"{len(b)} rows; same order: {rest == b}")
            fams = {r["family"] for r in a if is_cpo3(r)}
            want = {r["family"] for r in b} & {f for f, _ in CPO3_DRAW}
            ok(fams == want, f"F out/{d.name}/{name}: cpo3 rows on exactly {sorted(want) or 'no family'}",
               f"found {sorted(fams)}")
        g, gd = read_csv(mine / "geomean_summary.csv"), read_csv(d / "geomean_summary.csv")
        n_mine, n_docs = {}, {}
        for rs, n in ((g, n_mine), (gd, n_docs)):
            for r in rs:
                n.setdefault((r["family"], r["tol"], r["subset"]), set()).add(
                    int(r["success_count"]) + int(r["failure_count"]))
        ok(n_mine == n_docs and all(len(v) == 1 for v in n_mine.values()),
           f"F out/{d.name}: every panel has fig_docs' problem count",
           "; ".join(f"{f} {t} {s}: {sorted(v)[0]}" for (f, t, s), v in sorted(n_mine.items())))
        vtol = {}
        for r in g:
            if not is_cpo3(r):
                vtol.setdefault((r["family"], r["tol"], r["subset"]), set()).add((r["verify_rule"], r["verify_tol"]))
        bad = []
        for r in g:
            if not is_cpo3(r):
                continue
            series = CPO3_DRAW.get((r["family"], r["tol"]))
            want_id = f"{base_of(series)}_{r['tol']}" if series else None
            if (r["solver_id"] != want_id or r["source_run"] != tag_of(series) or r["label"] != "cpo3"
                    or vtol.get((r["family"], r["tol"], r["subset"])) != {(r["verify_rule"], r["verify_tol"])}):
                bad.append(f"{r['family']} {r['tol']} {r['subset']}: {r['solver_id']} {r['source_run']} {r['label']}")
            rep[(r["family"], r["tol"], r["subset"])] = {"solved": int(r["success_count"]),
                                                         "n": int(r["success_count"]) + int(r["failure_count"]),
                                                         "sgm": float(r["run_time_seconds"]),
                                                         "verify_tol": r["verify_tol"], "series": series}
        ok(not bad, f"F out/{d.name}/geomean_summary.csv: each cpo3 row is CPO3_DRAW's series, labelled cpo3, verified "
           f"as the panel's other rows (verify_rule, verify_tol)",
           "; ".join(bad[:3]))
        # one series per solver in every panel (cuOpt's two forced methods never share one)
        per = Counter()
        for r in g:
            b = base_of(r["solver_id"])
            solver = {"piqp_dflt_inf6": "piqp_dflt", "piqp_dflt_inf8": "piqp_dflt", "cuopt_pdlp": "cuopt",
                      "cuopt_barrier": "cuopt"}.get(b, CPO3_AS if is_cpo3(r) else b)
            per[(r["family"], r["tol"], r["subset"], solver)] += 1
        dup = [k for k, v in per.items() if v > 1]
        ok(not dup, f"F out/{d.name}: one series per solver in every panel (so one colour per bar and line)",
           f"{dup[:3]}")
    report["cpo3_panels"] = {" ".join(k): v for k, v in sorted(rep.items())}


def quartile(fig_rows: list, fam: str, t: str) -> set:
    """make_figures a3343b36's largest_quartile of a figure: the problems of the family's rows at tag t (after the
    family's drops and the docs set's exclusions), sized by every tagged row of the input, top quarter by size
    (pandas quantile 0.75, >=)."""
    import pandas as pd
    drop = FAMILY_DROP_DATASETS.get(fam, set())
    keep = [r for r in fig_rows if r["dataset"] not in drop and base_of(r["solver_id"]) not in DOCS_EXCLUDE
            and tag_of(r["solver_id"]) is not None]
    sizes = sizes_of(keep, frozenset())
    present = {(r["dataset"], str(r["problem"])) for r in keep}
    known = pd.Series({p: sizes[p] for p in present if p in sizes})
    cut = known.quantile(0.75)
    return {p for p, v in known.items() if v >= cut}


def rerun_worst(rec: dict) -> float | None:
    """The spliced row's worst residual in the re-run's own 1e-3 copy (metadata.kkt_verify.worst)."""
    c = rows(CPO3_SPLICE["root"] / "results_verified" / tol_dir(1e-3) / CPO3_SPLICE["campaign"] / rec["shard"]
             / "results.jsonl")
    return ((c[0].get("metadata") or {}).get("kkt_verify") or {}).get("worst") if len(c) == 1 else None


def crosscheck(V: dict) -> None:
    """cpo3's solved count in every panel (whole set and largest quartile) against per_problem_d200.csv (the series'
    own rows: verified at 10 x the target, late rule applied), with the spliced rows' verdicts taken from the re-run's
    comparison file (patch_v<10 x T>: verified at 10 x T, late rule applied): panel = per_problem_d200 + gains -
    losses, on the same problems. At 1e-5 neither file has a column: both sides are predicted from their 1e-4 verdicts
    (solved at 1e-4 and worst residual <= 1e-4), a rule checked to reproduce each file's 1e-6 column."""
    pp = read_csv(PER_PROBLEM)
    by = {}
    for r in pp:
        by.setdefault((r["family"], r["tag"]), {})[(r["dataset"], r["problem"])] = r
    table = []
    for (fam, t), series in sorted(CPO3_DRAW.items()):
        fr = rows(Path(V[f"{fam}_{t}"]) / "results.jsonl")
        big = quartile(fr, fam, t)
        mine_all = report["cpo3_panels"].get(f"{fam} {t} all")
        mine_big = report["cpo3_panels"].get(f"{fam} {t} largest")
        ok(mine_big is not None and len(big) == mine_big["n"],
           f"F {fam} {t}: the largest quartile recomputed here has the panel's problem count", f"{len(big)}")
        row = {"family": fam, "target": t, "series": series, "N": mine_all["n"], "fig_all": mine_all["solved"],
               "n_big": mine_big["n"], "fig_big": mine_big["solved"]}
        src = by.get((fam, t))
        if src is not None:
            ok(src and all(r["cpo3_series"] == series for r in src.values()) and len(src) == mine_all["n"],
               f"F {fam} {t}: per_problem_d200.csv has {series} on the panel's {mine_all['n']} problems")
            orig = {p: r["cpo3_solved"] == "True" for p, r in src.items()}
            row["how"] = "per_problem_d200.csv at this target"
        else:
            # no row file at this target (1e-5): predict from the 1e-4 rows, which record each row's worst KKT
            # residual (tolerance-free): solved at 1e-5 iff solved at 1e-4 (claim or promotable stop, not late) and
            # worst <= 10 x 1e-5. The same rule must reproduce the 1e-6 column from the 1e-4 rows.
            lo = by[(fam, "1e-4")]
            def pred(p, tol, lo=lo):
                if lo[p]["cpo3_solved"] != "True":
                    return False
                if lo[p]["cpo3_verify_worst"] in ("", None):
                    die(f"{fam} {p}: solved at 1e-4 with no worst residual recorded; cannot predict 1e-5")
                return float(lo[p]["cpo3_verify_worst"]) <= tol
            if (fam, "1e-6") in by:
                hi = by[(fam, "1e-6")]
                agree = sum(pred(p, 1e-5) == (hi[p]["cpo3_solved"] == "True") for p in hi)
                ok(agree == len(hi), f"F {fam}: the 1e-5 prediction rule reproduces per_problem_d200.csv's 1e-6 "
                   f"column from its 1e-4 rows", f"{agree} of {len(hi)}")
            orig = {p: pred(p, 10 * float(t)) for p in lo}
            row["how"] = "predicted from per_problem_d200.csv's 1e-4 rows (worst residual <= 10 x target)"
        row["pp_all"] = sum(orig.values())
        row["pp_big"] = sum(orig[p] for p in big)
        sp = SP.get((fam, series), {})
        col = tol_dir(10 * float(t))
        patched, bad = {}, []
        for k, rec in sp.items():
            c = rec["compare"]
            if f"patch_{col}" in c:
                if c[f"d200_{col}"]["solved"] != orig[k]:      # the comparison file's verdict on the replaced row
                    bad.append(f"{k}: replaced row {c[f'd200_{col}']['solved']} there, {orig[k]} in per_problem_d200")
                patched[k] = bool(c[f"patch_{col}"]["solved"])
            else:
                w = rerun_worst(rec)
                p3 = bool(c["patch_v1e-3"]["solved"])
                if p3 and w is None:
                    bad.append(f"{k}: solved at 1e-3 with no worst residual")
                patched[k] = p3 and w is not None and w <= 10 * float(t)
                if (p3 and w is not None and w <= 1e-5) != bool(c["patch_v1e-5"]["solved"]):
                    bad.append(f"{k}: the rule does not reproduce the comparison file's 1e-5 verdict (worst {w})")
        if sp:
            ok(not bad, f"F {fam} {t}: the spliced rows' verdicts: " + (
               f"the comparison file's {col} column, whose verdicts on the replaced rows equal per_problem_d200.csv's"
               if all(f"patch_{col}" in rec["compare"] for rec in sp.values()) else
               "predicted from the comparison file's 1e-3 verdict and the re-run's 1e-3 worst residual, a rule that "
               "reproduces its 1e-5 column on these rows"), f"{len(sp)} rows" + ("; " + "; ".join(bad[:3]) if bad else ""))
        gains = sorted(k for k in sp if patched[k] and not orig[k])
        losses = sorted(k for k in sp if orig[k] and not patched[k])
        name = lambda ks: [f"{d}/{p}" for d, p in ks]  # noqa: E731
        row.update(spliced=len(sp), gains=name(gains), losses=name(losses),
                   gains_big=name(k for k in gains if k in big), losses_big=name(k for k in losses if k in big),
                   spliced_big=name(sorted(k for k in sp if k in big)),
                   exp_all=row["pp_all"] + len(gains) - len(losses),
                   exp_big=row["pp_big"] + sum(k in big for k in gains) - sum(k in big for k in losses),
                   how_spliced=(f"comparison file, {col}" if all(f"patch_{col}" in rec["compare"] for rec in sp.values())
                                else "predicted from the comparison file's 1e-3 verdict and the re-run's 1e-3 worst "
                                     "residual") if sp else None)
        row["match"] = row["exp_all"] == row["fig_all"] and row["exp_big"] == row["fig_big"]
        table.append(row)
    report["crosscheck_per_problem"] = table
    ok(all(r["match"] for r in table), "F cpo3's solved counts in every panel equal per_problem_d200.csv's plus the "
       "spliced rows' gains minus their losses, on the same problems",
       "; ".join(f"{r['family']} {r['target']}: {r['fig_all']}/{r['N']} (= {r['pp_all']} +{len(r['gains'])} "
                 f"-{len(r['losses'])}), {r['fig_big']}/{r['n_big']} (= {r['pp_big']} +{len(r['gains_big'])} "
                 f"-{len(r['losses_big'])})" for r in table))


def score_check(derive) -> None:
    """SCORE.md's 'verified solved per series' (score_d200.out): KKT at 10 x tag (1e-7), promote, counted as
    optimal / primal_infeasible / dual_infeasible, late rule not applied, Netlib-infeasible cpo3_1e-8 (the reused 12-11
    run) not scored. Recomputed here from this script's staged rows verified at 1e-7."""
    score = {("cpo3_1e-8", "kennington"): (16, 16), ("cpo3_1e-8", "maros_meszaros"): (138, 138),
             ("cpo3_1e-8", "miplib_relax"): (238, 245), ("cpo3_1e-8", "mittelmann0"): (9, 13),
             ("cpo3_1e-8", "mittelmann1"): (8, 12), ("cpo3_1e-8", "mittelmann2"): (7, 11),
             ("cpo3_1e-8", "netlib"): (90, 93), ("cpo3_1e-8", "qplib"): (14, 19),
             ("cpo3_inf4_1e-8", "netlib_infeasible"): (27, 29), ("cpo3_inf6_1e-8", "netlib_infeasible"): (27, 29)}
    # With rows spliced in: SCORE.md describes the series' own rows (orig_merged/); the spliced series must score
    # SCORE.md plus, per spliced row, its re-run status at 1e-7 minus the replaced row's (the comparison file's
    # d200_v1e-7 / patch_v1e-7 statuses, counted the same way), and the spliced rows' statuses at 1e-7 here must be the
    # re-run's own 1e-7 copy's.
    def tally(merged: Path, out: Path, series: str) -> tuple:
        """({(dataset, problem): status}, {(series, dataset): (solved, rows)}) of `merged` verified at 1e-7."""
        out.parent.mkdir(parents=True, exist_ok=True)
        derive.kkt_verify(merged, out, tol=1e-7, promote=True)
        st, cnt = {}, {}
        for r in rows(out / "results.jsonl"):
            st[key_of(r)] = r["status"]
            if (r.get("metadata") or {}).get("added_by") == ADDED_BY:
                continue                                          # score_d200 counts rows present
            k = (series, r["dataset"])
            s, n = cnt.get(k, (0, 0))
            cnt[k] = (s + (r["status"] in PASS), n + 1)
        return st, cnt

    got, got_sp, want_sp, bad = {}, {}, dict(score), []
    for fam_series in sorted(report["stage"]):
        fam, series = fam_series.split("__")
        if series == "cpo3_1e-8" and fam == "infeas":
            continue
        d = WORK / "stage" / fam_series
        sp = SP.get((fam, series), {})
        if not sp:
            _, cnt = tally(d / "merged", WORK / "ver_score" / fam_series, series)
            got.update(cnt)
            got_sp.update(cnt)                                    # nothing spliced: the same rows
            continue
        _, cnt = tally(d / "orig_merged", WORK / "ver_score" / f"{fam_series}__orig", series)
        got.update(cnt)
        st, cnt = tally(d / "merged", WORK / "ver_score" / fam_series, series)
        got_sp.update(cnt)
        for k, rec in sp.items():
            c = rec["compare"]
            s, n = want_sp[(series, k[0])]
            want_sp[(series, k[0])] = (s + (c["patch_v1e-7"]["status"] in PASS) - (c["d200_v1e-7"]["status"] in PASS), n)
            copy = rows(CPO3_SPLICE["root"] / "results_verified" / tol_dir(1e-7) / CPO3_SPLICE["campaign"]
                        / rec["shard"] / "results.jsonl")
            if st[k] != c["patch_v1e-7"]["status"] or len(copy) != 1 or copy[0]["status"] != st[k]:
                bad.append(f"{k}: {st[k]} here, comparison {c['patch_v1e-7']['status']}, "
                           f"re-run copy {[x['status'] for x in copy]}")
    report["score_check"] = {f"{s} {d}": {"here": got.get((s, d)), "SCORE.md": v} for (s, d), v in score.items()}
    ok(got == score, "F SCORE.md's verified solves per series and dataset (1e-7, rows present) recomputed from the "
       "staged rows" + (" (the series' own rows, before the splice)" if SP else ""),
       "; ".join(f"{d} {got.get((s, d))}" for (s, d) in score))
    if SP:
        n_sp = sum(map(len, SP.values()))
        ok(not bad, f"F the {n_sp} spliced rows' statuses at 1e-7 equal the re-run's own 1e-7 copy and the "
           f"comparison file", "; ".join(bad[:3]))
        report["score_check_spliced"] = {f"{s} {d}": {"here": got_sp.get((s, d)), "SCORE.md + re-run": v,
                                                      "SCORE.md": score[(s, d)]} for (s, d), v in want_sp.items()}
        ok(got_sp == want_sp, "F the spliced series' verified solves per series and dataset (1e-7, rows present) = "
           "SCORE.md's plus the re-run's gains minus its losses (comparison file, 1e-7 statuses)",
           "; ".join(f"{d} {got_sp.get((s, d))}" for (s, d) in want_sp))


def main() -> int:
    if OUT.exists() and any(OUT.iterdir()):
        die(f"{OUT} is not empty (remove its contents to redraw)")
    if WORK.exists():
        die(f"{WORK} exists (remove it to redraw)")
    try:
        from solver_benchmarks.analysis import derive
    except ImportError as exc:
        die(f"cannot import the harness ({exc}); PYTHONPATH must hold {HARNESS}")
    if Path(derive.__file__).resolve().parents[2] != HARNESS:
        die(f"harness imported from {derive.__file__}, not {HARNESS}")
    head = subprocess.run(["git", "-C", str(HARNESS), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(HARNESS), "status", "--porcelain", "--", "solver_benchmarks"],
                           capture_output=True, text=True).stdout.strip()
    if head != HARNESS_HEAD or dirty:
        die(f"{HARNESS} is at {head} (dirty: {bool(dirty)}); the build's harness is {HARNESS_HEAD}")
    if sha256(RUN_ALL) != RUN_ALL_SHA256:
        die("run_all.sh changed since this script copied its run choices")
    for (fam, t), series in CPO3_DRAW.items():
        if series not in CPO3_SERIES or fam not in FAMDS or not (BUILD_FIGIN / f"{fam}_{t}").is_dir():
            die(f"CPO3_DRAW {(fam, t)}: {series} (series known: {series in CPO3_SERIES}; figure input exists: "
                f"{(BUILD_FIGIN / f'{fam}_{t}').is_dir()})")
    WORK.mkdir()
    (WORK / "logs").mkdir()
    OUT.mkdir(exist_ok=True)
    report.update(cpo3_series=CPO3_SERIES, cpo3_draw={f"{f} {t}": s for (f, t), s in sorted(CPO3_DRAW.items())},
                  build=str(A), harness=HARNESS_HEAD, wrapper_sha256=sha256(WRAPPER))
    launches = sorted({(l, c["ref"]) for c in CPO3_SERIES.values() for l in c["launches"]})
    for launch, ref in launches:
        check_launch(launch, ref)
    load_splice()
    drawn = set(CPO3_DRAW.items())
    unused = sorted(f"{f} {s}" for f, s in SP if not any(df == f and ds == s for (df, _), ds in drawn))
    ok(not unused, "A splice: every spliced series is drawn", f"{unused}")
    V = {k.name: str(k) for k in BUILD_FIGIN.iterdir() if k.is_dir()}
    report["verify_cross"], report["verify_splice"] = {}, {}
    for (fam, t), series in sorted(CPO3_DRAW.items()):
        merged = stage(derive, series, fam)
        ver = verify(derive, merged, fam, t, series)
        sp = SP.get((fam, series), {})
        own = ver
        if sp:      # the series' own rows verified the same way: checked against the existing copies as before
            own = verify(derive, merged.parent / "orig_merged", fam, t, series, into="ver_orig")
            report["verify_splice"][f"{fam}_{t}"] = splice_verify(fam, t, series, ver, own, sp)
        report["verify_cross"][f"{fam}_{t}"] = cross_verify(fam, t, series, own)
        V[f"{fam}_{t}"] = str(figure_input(fam, t, series, ver))
    report["figure_calls"] = figures(V)
    compare()
    crosscheck(V)
    score_check(derive)
    report["checks"] = [f"{s}  {n}" + (f": {d}" if d else "") for s, n, d in checks]
    (WORK / "report.json").write_text(json.dumps(report, indent=1, default=str) + "\n")
    n_fail = sum(s == "FAIL" for s, _, _ in checks)
    (WORK / "CHECKS.txt").write_text("# make_readme_figs.py\n" + "\n".join(report["checks"])
                                     + f"\n# {len(checks) - n_fail} passed, {n_fail} failed\n")
    print(f"make_readme_figs: {len(checks)} checks passed; out/ has {sum(1 for _ in OUT.rglob('*') if _.is_file())} "
          f"files", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
