#!/usr/bin/env python3
"""The cpo3 stage of scs340_2026-12: the final build's rows plus cpo3's, verified and drawn as the build was.

Usage (the baseline harness the build used on PYTHONPATH, under the shared heavy-work lock):
  /usr/bin/lockf -k <lock> nice -n 19 env PYTHONPATH=<home>/git/sb-baseline PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg \\
      <home>/git/solver_benchmarks/.venv-bench/bin/python -B -P tools/build_cpo3.py OUT [--partial]

OUT     a new (or empty) directory; the stage is written there and nowhere else. tools/build_folder.py --cpo3 OUT
        then takes merged/ (qp, lp, Mittelmann, Netlib infeasible), figures/all, cpu and lp354 and per_problem/ from it,
        and puts it in the release archive as build_cpo3/.
--partial  a test build: launches that are not finished, checked and verified are left out (and recorded as such in
        assembly_cpo3.json, which tools/check_folder.py then reports). Without it a launch that is not ready stops
        the build before anything is written.

The build (profiles_340f/work, assembled 2026-12-12T03:14:46Z) is read, never changed. cpo3 ran in nine launches
(campaign scs340_cpo3, 68 shards: those of 2026-12-11, qp 4, Netlib infeasible 3, lp 14, Mittelmann 12 + 12, and at
its defaults with max_iters 200 qp 2, Netlib infeasible 2, lp 7, Mittelmann 12); 27 rows of the max_iters 200 series
are from a re-run on cpo3-org/cpo3#32 (campaign scs340_cpo3_patch; step B2, the splice); a launch is ready when its log
has a DONE marker, its check passed (driver/CHECKED_<launch>), its checked shards are in results/scs340_cpo3/ and its
per-shard verification (10 x the shard's tag, promote) is in results_verified/scs340_cpo3/ with
verify_summary_<launch>.json naming the sha256 of exactly those raw rows.

Steps, each checked (exit 1 on anything unexpected):
  A  inputs: every ready launch's shards; every cpo3 row has the spec's solver id and the family's datasets, the cpo3
     commit CPO3_REF on every row that recorded its runtime, and cpo3 `threads` 1 on every row the solver returned.
     A one-problem Mittelmann shard (`_solo_`) with no row (out of memory, as some of the build's Clarabel shards
     were) must have the container record the launch check requires (host.txt with at least one container block; its
     raw files' sha256 are recorded) and gets an explicit failure row (worker_error, metadata.added_by
     tools/build_cpo3.py) in stage/<family>/_added/, as the build did for Clarabel's.
  B2 (the end of A) the splice, splice/<family>__<series>/: the 27 re-run rows replace the rows they re-ran, under the
     series id and with metadata.splice (make_readme_figs.splice); B merges the kept shards and the re-run rows.
  B  merged/<family> = derive.merge_runs([the build's merged/<family>, cpo3's shards, _added]) for qp, lp, lpbig and
     infeas. The build's rows come first and byte for byte; every cpo3 series has one row per problem of the family.
  C  verified/<family>_<target> = derive.kkt_verify(merged/<family>, tol=10 x target, promote=True), the build's 11
     copies of those families. Every row that is not cpo3's is byte for byte the build's verified row; cpo3's rows at
     their own tag's target have the status the per-shard verification gave them, except the added failure rows,
     which have no per-shard copy: those are counted apart and must still be worker_error in every verified copy.
  D0 figin/<family>_<target> for qp, lp, lpbig and infeas: the build's figure input (its bytes), then the rows of
     the one cpo3 series that figure shows (CPO3_DRAW); stops unless the build's part is byte for byte and every
     problem's size is unchanged.
  D  fig/, fig_cpu/, fig_lp354/: the build's figure calls (run_all.sh, through mkfig.py and make_figures.py of
     harness a3343b36, every call with --solved-panel), with cpo3 no longer excluded. cpo3 is shown from its run at
     its defaults with max_iters 200 on the optimality figures (`--use-run <family>:cpo3=1e-8`), and on the Netlib
     infeasible figures from cpo3_inf4_1e-8 at 1e-4, cpo3_inf6_1e-8 at 1e-6 and cpo3_1e-8 at 1e-8. SDP and
     SDPLIB-infeasible plots read the build's figure inputs (cpo3 has no PSD cone and did not run
     there). The docs set (fig_docs) is not drawn here: the SCS documentation keeps the build's figures, without
     cpo3.
  E  every row of every geomean_summary.csv and verification_summary.csv of the three sets that is not cpo3's equals
     the build's: adding cpo3 changed no other number. Every figin/ input starts with the build's bytes, and every
     cpo3 row of geomean_summary.csv names the run CPO3_DRAW gives in its source_run.
Writes assembly_cpo3.json (inputs with sha256, counts, the run choices, the checks; `cpo3_root`, the cpo3 tooling
directory it read, which tools/build_folder.py then reads cpo3's files from and tools/check_folder.py requires to be
the campaign's) and CHECKS_cpo3.txt.
"""
from __future__ import annotations

import argparse
import csv
import datetime as _dt
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_readme_figs as mrf  # noqa: E402

HOME = Path.home()
T = HOME / "scs33_tools"
WORK = T / "profiles_340f" / "work"     # the final build, read only (assembled 2026-12-12T03:14:46Z)
MKFIG = T / "profiles_340f" / "mkfig.py"                    # the build's wrapper (archive: build_tools/mkfig.py)
MKFIG_SHA256 = "f6a598f10b87a14b1ea5c311e9e103e106d23447e8333559861d64a309a87432"
# the wrapper every figure call runs (labels, colours, no highlight; it runs MKFIG, the same file): the folder's own
WRAPPER = Path(__file__).resolve().parent / "mkfig_readme.py"
RUN_ALL_SHA256 = "5bb3031a0de9b097e3a8034408489a853f87419c221490f5ec654b5f440604f5"   # the flags below are its
# make_figures.py of harness a3343b36, beside mkfig.py (mkfig.py pins it too; archive: build_tools/harness_a3343b36/)
MAKE_FIGURES = MKFIG.parent / "harness_a3343b36" / "make_figures.py"
MAKE_FIGURES_SHA256 = "2dc95bdc5edd894cddf7d750097d37c28886b56a5694ccace9ee32dda0888f88"
HARNESS = HOME / "git" / "sb-baseline"                     # the build's harness (847b4aa7)
HARNESS_HEAD = "847b4aa7e87840957e01f2746332f63b5887b46f"
C3 = T / "cpo3_340"
CAMPAIGN = "scs340_cpo3"
C3_RAW = C3 / "results" / CAMPAIGN
C3_VER = C3 / "results_verified" / CAMPAIGN
C3P = C3 / "patch_2026-12-13"            # the re-run's tooling directory (campaign scs340_cpo3_patch)
CPO3_REF = "3d20e201e08717ef5784152f85bbc907723af59f"
CPO3_THREADS = 1
LAUNCHES = ["c3_qp", "c3_infeas", "c3_lp", "c3_mitt_6", "c3_mitt_4", "c3_d200_qp", "c3_d200_infeas", "c3_d200_lp",
            "c3_d200_mitt"]

FAMDS = {"qp": ["maros_meszaros", "qplib"], "lp": ["netlib", "kennington", "miplib_relax"],
         "lpbig": ["mittelmann0", "mittelmann1", "mittelmann2"], "infeas": ["netlib_infeasible"]}
TARGETS = {"qp": ["1e-4", "1e-5", "1e-6"], "lp": ["1e-4", "1e-5", "1e-6"], "lpbig": ["1e-4", "1e-5"],
           "infeas": ["1e-4", "1e-6", "1e-8"]}
NPROB = {"qp": 157, "lp": 354, "lpbig": 37, "infeas": 29}
LIMIT = {"qp": 300.0, "lp": 300.0, "lpbig": 1800.0, "infeas": 300.0}
# cpo3's series per family: at 1e-4 and 1e-6 and at its defaults with max_iters 200 (cpo3_1e-8); on Netlib infeasible
# also the defaults run with tol_infeas_abs 1e-4 and 1e-6
SERIES = {"qp": ["cpo3_1e-4", "cpo3_1e-6", "cpo3_1e-8"], "lp": ["cpo3_1e-4", "cpo3_1e-6", "cpo3_1e-8"],
          "lpbig": ["cpo3_1e-4", "cpo3_1e-6", "cpo3_1e-8"],
          "infeas": ["cpo3_1e-4", "cpo3_1e-6", "cpo3_1e-8", "cpo3_inf4_1e-8", "cpo3_inf6_1e-8"]}
ADDED_BY = "tools/build_cpo3.py"
OOM_ERROR = ("out of memory: shard {shard} has no row (cpo3's 64 GiB cpo3_cpu container ran out of memory on this "
             "problem); counted as a failure, like the build's out-of-memory rows")

# run_all.sh's run choices (lines 52-72), cpo3 no longer excluded (NOQ); CPO3_DRAW names the cpo3 run each figure shows.
# Optimality figures (QP, LP, Mittelmann, SDP at every target): run_all.sh's OPT (lines 59-60); cpo3's flags from
# make_readme_figs.cpo3_flags
OPT = ["--use-run", "clarabel=1e-8", "--use-run", "piqp_dflt=1e-8", "--use-run", "highs=1e-7", "--use-run", "sdpa=1e-7",
       "--use-run", "cvxopt_dflt=1e-6", "--use-run", "cuopt_barrier=1e-4"]
# Netlib infeasible (lines 63-65): cpo3 needs no flag, its run at each target is native there (CPO3_DRAW).
INF_1e4 = ["--use-run", "clarabel=1e-8", "--use-run", "piqp_dflt=1e-8", "--use-run", "highs=1e-7"]
INF_1e6 = ["--use-run", "clarabel=1e-8", "--use-run", "piqp_dflt_inf6=1e-8", "--use-run", "highs=1e-7"]
INF_1e8: list = []
INF = {"1e-4": INF_1e4, "1e-6": INF_1e6, "1e-8": INF_1e8}
# SDPLIB infeasible (line 68), every figure set
INFSDP = ["--use-run", "clarabel=1e-8", "--use-run", "sdpa=1e-7", "--use-run", "cvxopt_dflt=1e-6"]
# line 69 without --exclude-solver cpo3
NOQ = ["--exclude-solver", "qtqp_mkl", "--exclude-solver", "qtqp_cudss", "--exclude-solver", "qpo3"]
SOLVED = ["--solved-panel"]                                 # line 72: every call
# the results repository's figure rules: no SCS 3.3.2 and no cuOpt concurrent series (the tables keep both), neutral
# styling, the build's labels; cpo3's certificate series labelled as PIQP's are, each passed as --series-label only for
# a base that cpo3_flags gives --series-as for
TABLE_ONLY = ["--exclude-solver", "scs332_cpu", "--exclude-solver", "scs332_cudss", "--exclude-solver", "cuopt"]
TABLE_ONLY_BASES = {"scs332_cpu", "scs332_cudss", "cuopt"}
STYLE = ["--neutral", "--build-labels"]
LABELS = {"cpo3_inf4": "cpo3, inf tol 1e-4", "cpo3_inf6": "cpo3, inf tol 1e-6"}
# fig_cpu/ (lines 116-117)
CPU_ONLY = ["--exclude-solver", "scs333_cudss", "--exclude-solver", "scs332_cudss", "--exclude-solver", "cuopt",
            "--exclude-solver", "cuopt_pdlp", "--exclude-solver", "cuopt_barrier"]
# The cpo3 series each figure input holds and each figure shows, {(family, target): source series}: cpo3 at its defaults
# with max_iters 200, as Clarabel's; on Netlib infeasible its certificate variants at the tighter of target and default
CPO3_DRAW = mrf.CPO3_DRAW

# Copied from the build's build.py (sha256 e52b46b58aaa0748d278dbef4461fc5fe2df9c87401b4cf97600c6c6ebc476d5, lines
# 261-270; importing it is unsafe: it has a home/work guard and a preflight). The bases each figure set excludes (here
# every set also leaves out SCS 3.3.2 and cuOpt's concurrent mode, TABLE_ONLY), the families of the sets that draw only
# some, and when a row sizes its problem.
SET_EXCLUDE = {"fig": frozenset({"scs332_cpu", "scs332_cudss", "cuopt"}),
               "fig_cpu": frozenset({"scs332_cpu", "scs332_cudss", "cuopt", "scs333_cudss", "cuopt_pdlp",
                                     "cuopt_barrier"}),
               "fig_docs": frozenset({"scs332_cpu", "scs332_cudss", "cuopt"}),
               "fig_lp354": frozenset({"scs332_cpu", "scs332_cudss", "cuopt"})}
SET_FAMILIES = {"fig_lp354": ("lp",)}          # the other sets draw every family
FIG_SETS = ("fig", "fig_cpu", "fig_lp354")     # the sets this stage draws (fig_docs stays the build's)


def row_sized(r: dict) -> bool:
    """make_figures.problem_sizes: a row sizes its problem when it recorded a numeric metadata.nnz_a."""
    a = (r.get("metadata") or {}).get("nnz_a") if isinstance(r.get("metadata"), dict) else None
    return isinstance(a, (int, float)) and not isinstance(a, bool) and math.isfinite(a)

checks: list = []


def die(msg: str) -> None:
    print(f"build_cpo3.py: ABORT: {msg}", file=sys.stderr)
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


def tag_of(tol) -> str:
    return f"{float(tol):.0e}".replace("e-0", "e-")


# --- step A: the launches and their rows ---------------------------------------------------------------------------

def solo_problem(shard: dict) -> str | None:
    """The problem of an allowed out-of-memory shard (c3_common.allowed_oom: one-problem `_solo_` cpo3_cpu shards)."""
    if "_solo_" in shard["name"] and shard["problems"] == 1 and shard["runner"] == "cpo3_cpu":
        return shard["name"].split("_solo_", 1)[1]
    return None


def launch_state(launch: str) -> tuple:
    """(shards, None) when the launch is ready, else (None, why)."""
    spec_p = C3 / "spec" / f"spec_{launch}.json"
    if not spec_p.is_file():
        return None, f"no spec/spec_{launch}.json"
    spec = json.loads(spec_p.read_text())
    if not (C3 / "logs" / f"DONE_{launch}").is_file():
        return None, f"no logs/DONE_{launch} (not finished)"
    if not (C3 / "driver" / f"CHECKED_{launch}").is_file():
        return None, f"no driver/CHECKED_{launch} (not checked)"
    vs = C3_VER / f"verify_summary_{launch}.json"
    if not vs.is_file():
        return None, f"no {vs.relative_to(C3)} (not verified)"
    summary = json.loads(vs.read_text())
    if summary.get("cpo3") != CPO3_REF or summary.get("rule") != "10 x tag, promote":
        return None, f"{vs.name}: cpo3 {summary.get('cpo3')}, rule {summary.get('rule')}"
    why = []
    for s in spec:
        if s.get("campaign") != CAMPAIGN or s.get("cpo3_ref") != CPO3_REF:
            why.append(f"{s['name']}: campaign {s.get('campaign')} cpo3_ref {s.get('cpo3_ref')}")
            continue
        raw = C3_RAW / s["name"] / "results.jsonl"
        n = len(lines(raw)) if raw.is_file() else 0
        if n == 0:
            if solo_problem(s) and s["name"] in summary.get("no_rows", []):
                continue
            why.append(f"{s['name']}: no checked rows")
            continue
        if n != s["problems"]:
            why.append(f"{s['name']}: {n} checked rows, spec {s['problems']}")
        got = (summary.get("shards") or {}).get(s["name"])
        if not got or got.get("source_sha256") != sha256(raw):
            why.append(f"{s['name']}: verify_summary does not name these raw rows")
        if not (C3_VER / s["name"] / "results.jsonl").is_file():
            why.append(f"{s['name']}: no verified shard")
    if why:
        return None, "; ".join(why[:4]) + (f" (+{len(why) - 4})" if len(why) > 4 else "")
    return spec, None


def read_launches(partial: bool, rep: dict) -> dict:
    """{family: [shard spec, ...]} of the ready launches; stops unless all nine are ready or --partial."""
    ready, missing = {}, {}
    for launch in LAUNCHES:
        spec, why = launch_state(launch)
        if spec is None:
            missing[launch] = why
        else:
            ready[launch] = spec
    rep["launches"] = {launch: ("included" if launch in ready else f"left out: {missing[launch]}")
                       for launch in LAUNCHES}
    rep["partial"] = bool(missing)
    if missing and not partial:
        die("cpo3 launches not ready (finished, checked and verified): "
            + "; ".join(f"{k}: {v}" for k, v in missing.items())
            + ". Nothing written. (--partial builds a test stage without them.)")
    if not ready:
        die("no cpo3 launch is ready: " + "; ".join(f"{k}: {v}" for k, v in missing.items()))
    if missing:
        print("PARTIAL TEST BUILD: left out " + "; ".join(f"{k} ({v})" for k, v in missing.items()), flush=True)
    by_fam: dict = {f: [] for f in FAMDS}
    for launch, spec in ready.items():
        for s in spec:
            if s["family"] not in FAMDS:
                die(f"{s['name']}: family {s['family']}")
            by_fam[s["family"]].append(dict(s, launch=launch))
    return by_fam


def check_rows(fam: str, shard: dict, rs: list) -> None:
    bad = []
    tag = tag_of(shard["tol"])
    if (shard["solver_id"] not in (f"cpo3_{tag}", f"cpo3_inf4_{tag}", f"cpo3_inf6_{tag}")
            or shard["solver_id"] not in SERIES[fam]):
        bad.append(f"solver id {shard['solver_id']} at tag {tag}")
    if float(shard["time_limit_secs"]) != LIMIT[fam]:
        bad.append(f"time limit {shard['time_limit_secs']}")
    for r in rs:
        if r.get("solver_id") != shard["solver_id"] or r.get("solver") != "cpo3" or r.get("dataset") not in FAMDS[fam]:
            bad.append(f"row {r.get('dataset')}/{r.get('problem')} {r.get('solver_id')} {r.get('solver')}")
        md = r.get("metadata") or {}
        rt = md.get("runtime")
        if rt is not None:
            commit = (((rt.get("solver_package_vcs") or {}).get("cpo3")) or {}).get("commit_id")
            if commit != CPO3_REF:
                bad.append(f"{r.get('problem')}: cpo3 commit {commit}")
        thr = (r.get("info") or {}).get("threads")      # cpo3's `threads` as the adapter passed it
        if thr is None and r.get("status") not in ("worker_error", "time_limit"):
            bad.append(f"{r.get('problem')}: {r.get('status')} without info.threads")
        elif thr is not None and thr != CPO3_THREADS:
            bad.append(f"{r.get('problem')}: threads {thr}")
    ok(not bad, f"A {shard['name']}: {len(rs)} rows, solver id, datasets, time limit, cpo3 commit, threads",
       "; ".join(bad[:3]))


def stage_cpo3(by_fam: dict, out: Path, rep: dict) -> dict:
    """{family: [run dirs of cpo3]} (shards, then _added), each checked; then the splice (splice_stage)."""
    dirs: dict = {f: [] for f in FAMDS}
    rep["sources"], rep["added_rows"] = [], []
    sid_of: dict = {}                                          # run dir -> the shard's solver id
    added_of: dict = {}                                        # family -> its added rows
    for fam, shards in by_fam.items():
        added = []
        for s in sorted(shards, key=lambda s: (LAUNCHES.index(s["launch"]), s["name"])):
            raw = C3_RAW / s["name"]
            rs = rows(raw / "results.jsonl")
            if not rs:
                prob = solo_problem(s)
                ds = s["dataset"]
                host = raw / "host.txt"
                blocks = host.read_text(errors="replace").count("=== container start ") if host.is_file() else 0
                ok(prob is not None and blocks > 0,
                   f"A {s['name']}: no row (out of memory), one-problem shard with a container record",
                   f"problem {prob}, {blocks} container blocks in host.txt")
                added.append({"dataset": ds, "problem": prob, "solver_id": s["solver_id"], "solver": "cpo3",
                              "run_id": "build_cpo3_added", "status": "worker_error", "run_time_seconds": None,
                              "objective_value": None, "kkt": None, "error": OOM_ERROR.format(shard=s["name"]),
                              "metadata": {"added_by": ADDED_BY}})
                rep["sources"].append({"campaign": CAMPAIGN, "launch": s["launch"], "shard": s["name"], "family": fam,
                                       "solver_id": s["solver_id"], "rows": 0, "out_of_memory": prob,
                                       "run_dir": str(raw),
                                       "sha256": {f: sha256(raw / f) for f in
                                                  ("results.jsonl", "manifest.json", "host.txt", "events.jsonl")
                                                  if (raw / f).is_file()}})
                continue
            check_rows(fam, s, rs)
            ver = C3_VER / s["name"]
            rep["sources"].append({
                "campaign": CAMPAIGN, "launch": s["launch"], "shard": s["name"], "family": fam,
                "solver_id": s["solver_id"],
                "rows": len(rs), "run_dir": str(raw),
                "sha256": {f: sha256(raw / f) for f in ("results.jsonl", "manifest.json", "host.txt", "events.jsonl")
                           if (raw / f).is_file()},
                "verified_dir": str(ver), "verified_results_sha256": sha256(ver / "results.jsonl")})
            dirs[fam].append(raw)
            sid_of[raw] = s["solver_id"]
        if added:
            d = out / "stage" / fam / "_added"
            d.mkdir(parents=True)
            (d / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in added))
            dirs[fam].append(d)
            rep["added_rows"] += [{"family": fam, **{k: r[k] for k in ("dataset", "problem", "solver_id", "status",
                                                                     "error")}} for r in added]
        added_of[fam] = added
    splice_stage(dirs, sid_of, added_of, out, rep)
    return dirs


def splice_stage(dirs: dict, sid_of: dict, added_of: dict, out: Path, rep: dict) -> None:
    """The splice (make_readme_figs.splice, the approved code): for each spliced series, out/splice/<fam>__<series>/
    gets orig_merged/ (derive.merge_runs of the series' shards and its added rows, _added/), _kept/<shard>/ (a shard
    without its replaced rows), _spliced/<re-run shard>/ (the re-run row under the series id, with metadata.splice) and
    merged/. In dirs, each shard with a _kept/ copy is replaced by it and every _spliced/ shard is appended. The re-run
    shards are recorded in rep["sources"] (campaign scs340_cpo3_patch, with the shard each replaces) and the 27 rows in
    rep["splice"] (no paths)."""
    from solver_benchmarks.analysis import derive          # main() checked that it is the build's harness
    rep["splice"] = []
    for (fam, series), sp in sorted(mrf.SP.items()):
        if not dirs.get(fam):
            continue
        d = out / "splice" / f"{fam}__{series}"
        those = [x for x in dirs[fam] if sid_of.get(x) == series]
        mine = [r for r in added_of.get(fam, []) if r["solver_id"] == series]
        if mine:
            (d / "_added").mkdir(parents=True)
            (d / "_added" / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in mine))
            those.append(d / "_added")
        res = derive.merge_runs(those, d / "orig_merged")
        ok(res["duplicate_keys"] == 0 and not res["mixed_forms"] and not res.get("skipped_lines")
           and res["rows"] == NPROB[fam],
           f"B2 splice/{fam}__{series}: the series' own rows merged, one per problem of the family's {NPROB[fam]}",
           f"{res['rows']} rows from {res['sources']} sources")
        mrf.report.setdefault("stage", {})[f"{fam}__{series}"] = {}
        mrf.splice(derive, d, those, sp, series, fam)
        kept = {p.name: p for p in (d / "_kept").iterdir() if p.is_dir()} if (d / "_kept").is_dir() else {}
        dirs[fam] = [kept.get(x.name, x) if x in those else x for x in dirs[fam]]
        dirs[fam] += sorted(p for p in (d / "_spliced").iterdir() if p.is_dir())
        for k, rec in sorted(sp.items(), key=lambda kv: kv[1]["shard"]):
            raw = C3P / "results" / mrf.CPO3_SPLICE["campaign"] / rec["shard"]
            ver = C3P / "results_verified" / "v1e-7" / mrf.CPO3_SPLICE["campaign"] / rec["shard"]
            rep["sources"].append({
                "campaign": mrf.CPO3_SPLICE["campaign"], "launch": rec["launch"], "shard": rec["shard"],
                "family": fam, "solver_id": rec["sid"], "rows": 1, "run_dir": str(raw),
                "sha256": {f: sha256(raw / f) for f in ("results.jsonl", "manifest.json", "host.txt", "events.jsonl")
                           if (raw / f).is_file()},
                "verified_dir": str(ver), "verified_results_sha256": sha256(ver / "results.jsonl"),
                "replaces": rec["replaces"]["shard"]})
            rep["splice"].append({"family": fam, "dataset": k[0], "problem": k[1], "series": series,
                                  "rerun_shard": rec["shard"], "original_shard": rec["replaces"]["shard"],
                                  "rerun_status": rec["row"]["status"], "original_status": rec["replaces"]["status"],
                                  "rerun_raw_sha256": rec["row"]["metadata"]["splice"]["raw_sha256"],
                                  "original_raw_sha256": rec["replaces"]["raw_sha256"]})
        print(f"step B2: splice/{fam}__{series}: {len(sp)} re-run rows put in place", flush=True)
    ok(len(rep["splice"]) == mrf.CPO3_SPLICE["rows"],
       f"B2 splice: the {mrf.CPO3_SPLICE['rows']} re-run rows put in place", f"{len(rep['splice'])} rows")


# --- step B: merge -------------------------------------------------------------------------------------------------

def merge(derive, dirs: dict, out: Path, rep: dict, partial: bool) -> None:
    rep["merged"] = {}
    for fam in FAMDS:
        base = WORK / "merged" / fam
        res = derive.merge_runs([base] + dirs[fam], out / "merged" / fam)
        ok(res["duplicate_keys"] == 0 and not res["mixed_forms"] and not res.get("skipped_lines"),
           f"B merged/{fam}: no duplicate key, no problem posed two ways, no skipped line",
           f"{res['duplicate_keys']} duplicates, mixed forms {res['mixed_forms'][:3]}")
        new, old = lines(out / "merged" / fam / "results.jsonl"), lines(base / "results.jsonl")
        ok(new[:len(old)] == old, f"B merged/{fam}: the build's {len(old)} rows first, byte for byte")
        c3 = [json.loads(x) for x in new[len(old):]]
        per: dict = {}
        for r in c3:
            per.setdefault(r["solver_id"], set()).add((r["dataset"], str(r["problem"])))
        universe = {(json.loads(x)["dataset"], str(json.loads(x)["problem"])) for x in old}
        bad = {s: len(p) for s, p in per.items() if p - universe or (len(p) != NPROB[fam])}
        if not partial and sorted(per) != SERIES[fam]:
            bad["series"] = f"{sorted(per)}, want {SERIES[fam]}"
        ok(all(r["solver_id"].startswith("cpo3_") for r in c3) and not bad and len(c3) == sum(map(len, per.values())),
           f"B merged/{fam}: cpo3 series {sorted(per)} each one row per problem of the family's {NPROB[fam]}",
           f"series without exactly the family's problems: {bad}")
        n_spliced = 0
        for (sfam, series), sp in sorted(mrf.SP.items()):
            if sfam != fam or not dirs[fam]:
                continue
            here = {(r["dataset"], str(r["problem"])): x for x, r in zip(new[len(old):], c3) if r["solver_id"] == series}
            there = {(json.loads(x)["dataset"], str(json.loads(x)["problem"])): x
                     for x in lines(out / "splice" / f"{fam}__{series}" / "merged" / "results.jsonl")}
            ok(here == there, f"B merged/{fam}: {series}'s lines equal those of splice/{fam}__{series}/merged "
               f"({len(sp)} re-run rows in place)", f"{len(here)} lines, {len(there)} in the splice")
            n_spliced += sum(1 for r in c3 if r["solver_id"] == series and "splice" in (r.get("metadata") or {}))
        rep["merged"][fam] = {"rows": len(new), "build_rows": len(old), "cpo3_rows": len(c3), "spliced": n_spliced,
                              "cpo3_series": {s: len(p) for s, p in sorted(per.items())},
                              "build_merged_sha256": sha256(base / "results.jsonl"),
                              "sha256": sha256(out / "merged" / fam / "results.jsonl")}
        print(f"step B: merged/{fam}: {len(old)} + {len(c3)} cpo3 rows", flush=True)


# --- step C: verify ------------------------------------------------------------------------------------------------

# the re-run's own per-shard verified copies at 10 x target (C3P/results_verified/<dir>/scs340_cpo3_patch/); none at
# 1e-5 (no copy at 1e-4)
RERUN_VER = {"1e-4": "v1e-3", "1e-6": "v1e-5", "1e-8": "v1e-7"}


def is_added(r: dict) -> bool:
    return (r.get("metadata") or {}).get("added_by") == ADDED_BY


def verify(derive, by_fam: dict, out: Path, rep: dict) -> None:
    rep["verified"] = {}
    own = {}                                                   # (dataset, problem, solver_id) -> per-shard status
    for shards in by_fam.values():
        for s in shards:
            for r in rows(C3_VER / s["name"] / "results.jsonl"):
                own[(r["dataset"], str(r["problem"]), r["solver_id"])] = r["status"]
    added = {}                                                 # family -> {(dataset, problem, solver_id)}
    for a in rep["added_rows"]:
        added.setdefault(a["family"], set()).add((a["dataset"], str(a["problem"]), a["solver_id"]))
    for fam in FAMDS:
        for t in TARGETS[fam]:
            name = f"{fam}_{t}"
            res = derive.kkt_verify(out / "merged" / fam, out / "verified" / name, tol=10 * float(t), promote=True)
            if res.get("skipped_lines"):
                die(f"{name}: {res['skipped_lines']} skipped lines")
            new, old = lines(out / "verified" / name / "results.jsonl"), lines(WORK / "verified" / name / "results.jsonl")
            ok(new[:len(old)] == old, f"C verified/{name}: every row that is not cpo3's byte for byte the build's",
               f"{len(old)} rows")
            c3 = [json.loads(x) for x in new[len(old):]]
            counts: dict = {}
            mismatch, compared, n_own = [], 0, 0
            got_added, bad_added = set(), []
            for r in c3:
                c = counts.setdefault(r["solver_id"], {})
                c[r["status"]] = c.get(r["status"], 0) + 1
                k = (r["dataset"], str(r["problem"]), r["solver_id"])
                if is_added(r):                                # out of memory: no per-shard copy to compare with
                    got_added.add(k)
                    if r["status"] != "worker_error":
                        bad_added.append(f"{k}: {r['status']}")
                    continue
                if r["solver_id"] == f"cpo3_{t}":
                    n_own += 1
                    if k in own:
                        compared += 1
                        if own[k] != r["status"]:
                            mismatch.append(f"{k}: {r['status']} here, {own[k]} per shard")
            if n_own:
                ok(not mismatch and compared == n_own,
                   f"C verified/{name}: every cpo3_{t} row has the status the per-shard verification gave it (same "
                   f"tolerance; of the max_iters 200 series this covers cpo3_1e-8 at infeas 1e-8 only)",
                   f"{compared} of {n_own} rows" + ("; " + "; ".join(mismatch[:3]) if mismatch else ""))
            vdir = RERUN_VER.get(t)
            sp_fam = {(series, k): rec for (sfam, series), sp in mrf.SP.items() if sfam == fam for k, rec in sp.items()}
            if vdir and sp_fam:
                got = {(r["solver_id"], (r["dataset"], str(r["problem"]))): r["status"] for r in c3
                       if "splice" in (r.get("metadata") or {})}
                bad_sp, n_sp = [], 0
                for (series, k), rec in sorted(sp_fam.items()):
                    pv = [r for r in rows(C3P / "results_verified" / vdir / mrf.CPO3_SPLICE["campaign"] / rec["shard"]
                                          / "results.jsonl") if (r["dataset"], str(r["problem"])) == k]
                    if len(pv) != 1 or got.get((series, k)) != pv[0]["status"]:
                        bad_sp.append(f"{series} {k[1]}: {got.get((series, k))} here, "
                                      f"{pv[0]['status'] if len(pv) == 1 else f'{len(pv)} rows'} in {vdir}")
                    else:
                        n_sp += 1
                ok(not bad_sp and set(got) == set(sp_fam),
                   f"C-splice {name}: the spliced rows' statuses equal the re-run's own verified copy at 10 x {t}",
                   f"{n_sp} compared" + ("; " + "; ".join(bad_sp[:3]) if bad_sp else "")
                   + (f"; spliced rows here {len(got)}, want {len(sp_fam)}" if set(got) != set(sp_fam) else ""))
            if added.get(fam) or got_added:
                ok(got_added == added.get(fam, set()) and not bad_added,
                   f"C verified/{name}: the added out-of-memory rows, and only they, are there, each still worker_error",
                   f"{len(got_added)} rows ({', '.join(sorted(f'{p} {s}' for _, p, s in got_added))})"
                   + (f"; status changed: {bad_added}" if bad_added else "")
                   + (f"; want {sorted(added.get(fam, set()))}" if got_added != added.get(fam, set()) else ""))
            rep["verified"][name] = {"tol": 10 * float(t), "rows": len(new), "cpo3": counts,
                                     "sha256": sha256(out / "verified" / name / "results.jsonl")}
            print(f"step C: verified/{name} at {10 * float(t):g}: cpo3 {json.dumps(counts, sort_keys=True)}", flush=True)


# --- step D0: figure inputs ----------------------------------------------------------------------------------------

def size_of(r: dict) -> float | None:
    """The size make_figures.problem_sizes gives a row (harness_a3343b36/make_figures.py:222-250): nnz_a + nnz_p, a
    missing nnz_p counted 0; None for a row without a numeric nnz_a, which sizes nothing."""
    if not row_sized(r):
        return None
    md = r["metadata"]
    p = md.get("nnz_p")
    p = p if isinstance(p, (int, float)) and not isinstance(p, bool) and not math.isnan(p) else 0
    return float(md["nnz_a"]) + float(p)


def problem_sizes(rs: list, exclude: frozenset) -> dict:
    """{(dataset, problem): size} as make_figures sizes a figure input: the largest size over the problem's rows,
    rows of the bases a figure set excludes left out, problems no row sizes absent."""
    out: dict = {}
    for r in rs:
        if r["solver_id"].rsplit("_", 1)[0] in exclude:
            continue
        v = size_of(r)
        if v is not None:
            k = (r["dataset"], r["problem"])
            out[k] = max(out.get(k, v), v)
    return out


def figure_inputs(by_fam: dict, out: Path, rep: dict) -> None:
    """out/figin/<fam>_<T>/ for the families cpo3 ran on: the bytes of the build's figin/<fam>_<T>/results.jsonl,
    then, verbatim, every line of out/verified/<fam>_<T> of the series CPO3_DRAW names (one per problem); the build's
    manifest.json; figin.json with the build's fields plus series.<base> (cpo3, cpo3_inf4 or cpo3_inf6) and built_on.
    Everything is checked before anything is written: nothing is written unless every input passes. (Only a --partial
    test build can lack a family's launches; that family's figures then read the build's figure input.)"""
    todo = []
    for (fam, t), src in sorted(CPO3_DRAW.items()):
        if not by_fam.get(fam):
            continue
        k = f"{fam}_{t}"
        wd = WORK / "figin" / k
        wrec = json.loads((wd / "figin.json").read_text())
        wbytes = (wd / "results.jsonl").read_bytes()
        ok(wrec.get("family") == fam and wrec.get("target") == t
           and wrec.get("results_sha256") == hashlib.sha256(wbytes).hexdigest() and wbytes.endswith(b"\n"),
           f"D0 figin/{k}: the build's figure input is the one its figin.json records (family, target, sha256)",
           f"family {wrec.get('family')}, target {wrec.get('target')}, {len(lines(wd / 'results.jsonl'))} rows")
        w_rows = [json.loads(x) for x in lines(wd / "results.jsonl")]
        vp = out / "verified" / k / "results.jsonl"
        vlines = lines(vp)
        v_rows = [json.loads(x) for x in vlines]
        c3 = [x for x, r in zip(vlines, v_rows) if r["solver_id"] == src]
        c3_rows = [json.loads(x) for x in c3]
        probs = {(r["dataset"], r["problem"]) for r in c3_rows}
        universe = {(r["dataset"], r["problem"]) for r in w_rows}
        ok(len(c3) == NPROB[fam] and len(probs) == NPROB[fam] and probs == universe,
           f"D0 figin/{k}: {src} has one row per problem of the family's {NPROB[fam]}",
           f"{len(c3)} rows, {len(probs)} problems, {len(universe - probs)} of the build's input's problems missing")
        new = wbytes + b"\n".join(c3) + b"\n"
        new_rows = w_rows + c3_rows
        series = sorted({r["solver_id"] for r in new_rows if re.fullmatch(r"cpo3(_inf\d)?_1e-\d+", r["solver_id"])})
        ok(series == [src], f"D0 figin/{k}: exactly one cpo3 series in the input, {src}", f"found {series}")
        for s in FIG_SETS:
            if fam not in SET_FAMILIES.get(s, FAMDS):
                continue
            exc = SET_EXCLUDE[s]
            s_new, s_ver, s_w = problem_sizes(new_rows, exc), problem_sizes(v_rows, exc), problem_sizes(w_rows, exc)
            ok(set(s_new) == set(s_ver) == set(s_w),
               f"D0 figin/{k}: for {s}/ the input sizes the same problems as the build's input and the verified copy",
               f"{len(s_new)} here, {len(s_w)} in the build's input, {len(s_ver)} in verified/{k}; differ: "
               f"{sorted(set(s_new) ^ set(s_w) | set(s_new) ^ set(s_ver), key=str)[:5]}")
            moved = sorted(((p, s_w[p], s_new[p]) for p in s_w if p in s_new and s_new[p] != s_w[p]), key=str)
            ok(not moved, f"D0 figin/{k}: for {s}/ every problem's size is the one the build's input gives it",
               "; ".join(f"{d}/{p}: {a:g} in the build's input, {b:g} here" for (d, p), a, b in moved[:5])
               + (f" (+{len(moved) - 5})" if len(moved) > 5 else "") if moved else f"{len(s_w)} problems compared")
        tag = src.rsplit("_", 1)[1]
        rec = dict(wrec)
        b = mrf.base_of(src)
        entry = {"source": src, "rows": len(c3), "run": tag, "use_run": None if tag == t else f"{b}={tag}"}
        sp = mrf.SP.get((fam, src), {})
        if sp:
            entry["spliced"] = {"rows": len(sp), "campaign": mrf.CPO3_SPLICE["campaign"],
                                "cpo3_commit": mrf.CPO3_SPLICE["ref"], "cpo3_pr": mrf.CPO3_SPLICE["pr"],
                                "problems": sorted(f"{d}/{p}" for d, p in sp),
                                "replacing": f"rows of {src} at cpo3 {mrf.CPO3_SERIES[src]['ref'][:8]}"}
        rec["series"] = dict(wrec["series"], **{b: entry})
        rec.update(rows=len(new_rows), results_sha256=hashlib.sha256(new).hexdigest(), source=str(vp),
                   source_sha256=sha256(vp),
                   built_on={"figin": str(wd), "results_sha256": wrec["results_sha256"]})
        todo.append((k, wd, new, rec, mrf.base_of(src)))
    rep["figure_inputs"] = {}
    for k, wd, new, rec, b in todo:
        d = out / "figin" / k
        d.mkdir(parents=True)
        (d / "results.jsonl").write_bytes(new)
        shutil.copy2(wd / "manifest.json", d / "manifest.json")
        (d / "figin.json").write_text(json.dumps(rec, indent=1, sort_keys=True))
        rep["figure_inputs"][k] = rec
        s = rec["series"][b]
        print(f"step D0: figin/{k}: the build's {rec['rows'] - s['rows']} rows + {s['rows']} of {s['source']}", flush=True)


# --- step D: figures -----------------------------------------------------------------------------------------------

def fig(out: Path, name: str, args: list, env: dict) -> list:
    cmd = [sys.executable, "-B", "-P", str(WRAPPER), *args]
    with open(out / "logs" / f"{name}.log", "w") as log:
        r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, env=env)
    if r.returncode:
        tail = (out / "logs" / f"{name}.log").read_text().splitlines()[-25:]
        die(f"mkfig_readme {name} failed:\n" + "\n".join(tail))
    print(f"  figures {name} -> {args[0]}", flush=True)
    return cmd[3:]


def c3_args(fams: list, t: str) -> list:
    """The style flags, cpo3's flags (make_readme_figs.cpo3_flags) and a --series-label for each base it maps with
    --series-as that LABELS names."""
    flags = mrf.cpo3_flags(fams, t)
    bases = [flags[i + 1].split("=", 1)[0] for i, a in enumerate(flags) if a == "--series-as"]
    labels = [x for b in bases if b in LABELS for x in ("--series-label", f"{b}={LABELS[b]}")]
    return [*STYLE, *flags, *labels]


def figures(out: Path, rep: dict) -> None:
    if sha256(MKFIG) != MKFIG_SHA256:
        die(f"{MKFIG} is not the build's mkfig.py (sha256 {MKFIG_SHA256})")
    if sha256(MKFIG.parent / "run_all.sh") != RUN_ALL_SHA256:
        die("run_all.sh changed since this stage copied its run choices")
    if sha256(MAKE_FIGURES) != MAKE_FIGURES_SHA256:
        die(f"{MAKE_FIGURES} is not make_figures.py of harness a3343b36 (sha256 {MAKE_FIGURES_SHA256})")
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
    # run_all.sh's figset (lines 93-111) and fig_lp354 calls (lines 126-131): the cpo3 families read this stage's
    # figure inputs (step D0), sdp and SDPLIB infeasible the build's
    WF = WORK / "figin"
    V = {k: (out / "figin" if k in rep["figure_inputs"] else WF) for k in (f"{f}_{t}" for f, t in CPO3_DRAW)}
    calls = []

    def figset(fset: str, extra: list) -> None:
        d = out / fset
        calls.append(fig(out, f"{fset}_1e-4", [str(d / "1e-4"), f"qp={V['qp_1e-4']}/qp_1e-4",
                                                f"lp={V['lp_1e-4']}/lp_1e-4", f"lpbig={V['lpbig_1e-4']}/lpbig_1e-4",
                                                f"sdp={WF}/sdp_1e-4", "--tol-tag", "1e-4",
                                                *OPT, *NOQ, *TABLE_ONLY, *SOLVED, "--no-size-lookup", "--grid",
                                                str(d / "1e-4" / "landing_grid.png"), *extra,
                                                *c3_args(["qp", "lp", "lpbig", "sdp"], "1e-4")], env))
        calls.append(fig(out, f"{fset}_1e-5", [str(d / "1e-5"), f"qp={V['qp_1e-5']}/qp_1e-5",
                                                f"lp={V['lp_1e-5']}/lp_1e-5", f"lpbig={V['lpbig_1e-5']}/lpbig_1e-5",
                                                "--tol-tag", "1e-5", *OPT, *NOQ, *TABLE_ONLY, *SOLVED,
                                                "--no-size-lookup", "--grid", str(d / "1e-5" / "landing_grid_1e-5.png"),
                                                *extra, *c3_args(["qp", "lp", "lpbig"], "1e-5")], env))
        calls.append(fig(out, f"{fset}_1e-6", [str(d / "1e-6"), f"qp={V['qp_1e-6']}/qp_1e-6",
                                                f"lp={V['lp_1e-6']}/lp_1e-6", f"sdp={WF}/sdp_1e-6", "--tol-tag", "1e-6",
                                                *OPT, *NOQ, *TABLE_ONLY, *SOLVED, "--no-size-lookup", *extra,
                                                *c3_args(["qp", "lp", "sdp"], "1e-6")], env))
        for t in ("1e-4", "1e-6", "1e-8"):
            calls.append(fig(out, f"{fset}_infeas_{t}", [str(d / f"infeas_{t}"),
                                                          f"infeas={V[f'infeas_{t}']}/infeas_{t}", "--tol-tag", t,
                                                          *INF[t], *NOQ, *TABLE_ONLY, *SOLVED, "--no-size-lookup",
                                                          *extra, *c3_args(["infeas"], t)], env))
        calls.append(fig(out, f"{fset}_infsdp_1e-4", [str(d / "infsdp_1e-4"), f"infsdp={WF}/infsdp_1e-4", "--tol-tag",
                                                       "1e-4", *INFSDP, *NOQ, *TABLE_ONLY, *SOLVED, "--no-size-lookup",
                                                       *extra, *c3_args(["infsdp"], "1e-4")], env))

    (out / "logs").mkdir(exist_ok=True)
    figset("fig", [])
    figset("fig_cpu", CPU_ONLY)
    for t in ("1e-4", "1e-5", "1e-6"):
        calls.append(fig(out, f"fig_lp354_{t}", [str(out / "fig_lp354" / t), f"lp={V[f'lp_{t}']}/lp_{t}", "--lp-all",
                                                  "--tol-tag", t, *OPT, *NOQ, *TABLE_ONLY, *SOLVED, "--no-size-lookup",
                                                  *c3_args(["lp"], t)], env))
    rep["figure_calls"] = [["tools/mkfig_readme.py" if a == str(WRAPPER) else
                            a.replace(str(out) + "/", "<stage>/").replace(str(WORK) + "/", "<build>/") for a in c]
                           for c in calls]


def read_csv(p: Path) -> list:
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def is_cpo3(r: dict) -> bool:
    return str(r.get("solver_id", "")).startswith("cpo3_")


def compare_figin(out: Path, rep: dict) -> None:
    """Every out/figin input starts with the build's figure input, byte for byte, and holds after it only the rows of
    the cpo3 series CPO3_DRAW names, one per problem; its manifest.json is the build's. Records the sha256s."""
    rep["figin_sha256"] = {}
    for (fam, t), src in sorted(CPO3_DRAW.items()):
        k = f"{fam}_{t}"
        if k not in rep["figure_inputs"]:
            continue                                           # --partial: no launch of this family
        mine, theirs = out / "figin" / k, WORK / "figin" / k
        new, old = (mine / "results.jsonl").read_bytes(), (theirs / "results.jsonl").read_bytes()
        ok(new.startswith(old), f"E figin/{k}/results.jsonl: starts with the build's figure input, byte for byte",
           f"{len(old)} bytes")
        rest = [json.loads(x) for x in new[len(old):].split(b"\n") if x.strip()]
        ok(len(rest) == NPROB[fam] and all(r.get("solver_id") == src for r in rest)
           and len({(r["dataset"], r["problem"]) for r in rest}) == NPROB[fam],
           f"E figin/{k}/results.jsonl: after it, only {src}, one row per problem",
           f"{len(rest)} rows of {sorted({str(r.get('solver_id')) for r in rest})}")
        ok((mine / "manifest.json").read_bytes() == (theirs / "manifest.json").read_bytes(),
           f"E figin/{k}/manifest.json: the build's")
        rep["figin_sha256"][k] = {"results": hashlib.sha256(new).hexdigest(),
                                  "manifest": sha256(mine / "manifest.json"),
                                  "figin_json": sha256(mine / "figin.json"),
                                  "build_results": hashlib.sha256(old).hexdigest()}


def compare_draw(out: Path) -> None:
    """Every cpo3 row of every geomean_summary.csv of the three sets has the id `<base>_<target>` of the series
    CPO3_DRAW names (base = its id without the tag) and that series' tag as source_run; none on a family cpo3 did not
    run on."""
    for fset in FIG_SETS:
        for p in sorted((out / fset).glob("*/geomean_summary.csv")):
            got = [r for r in read_csv(p) if is_cpo3(r)]
            bad = [f"{r.get('family')} {r.get('tol')} {r.get('subset')} {r.get('solver_id')}: source_run "
                   f"{r.get('source_run')}" for r in got
                   if (r.get("family"), r.get("tol")) not in CPO3_DRAW
                   or r["solver_id"] != f"{mrf.base_of(CPO3_DRAW[(r['family'], r['tol'])])}_{r['tol']}"
                   or r["source_run"] != mrf.tag_of(CPO3_DRAW[(r["family"], r["tol"])])]
            ok(not bad, f"E {fset}/{p.parent.name}/geomean_summary.csv: every cpo3 row shows the run CPO3_DRAW names",
               f"{len(got)} cpo3 rows" + ("; " + "; ".join(bad[:3]) if bad else ""))


def compare_figures(by_fam: dict, out: Path, rep: dict) -> None:
    compare_figin(out, rep)
    compare_draw(out)
    rep["figures"] = {}
    have = {f for f, s in by_fam.items() if s}
    for fset in ("fig", "fig_cpu", "fig_lp354"):
        for d in sorted(p for p in (WORK / fset).iterdir() if p.is_dir()):
            mine = out / fset / d.name
            names = sorted(p.name for p in d.iterdir())
            ok(sorted(p.name for p in mine.iterdir()) == names, f"E {fset}/{d.name}: the build's file names")
            for csvname in ("geomean_summary.csv", "verification_summary.csv"):
                a = read_csv(mine / csvname)
                # the build's rows but those of the series these figures leave out (SCS 3.3.2, cuOpt concurrent)
                b = [r for r in read_csv(d / csvname) if mrf.base_of(r["solver_id"]) not in TABLE_ONLY_BASES]
                rest = [r for r in a if not is_cpo3(r)]
                key = lambda r: json.dumps(r, sort_keys=True)  # noqa: E731
                ok(sorted(map(key, rest)) == sorted(map(key, b)),
                   f"E {fset}/{d.name}/{csvname}: every row that is not cpo3's equals the build's (without SCS 3.3.2 "
                   f"and cuOpt's concurrent mode)",
                   f"{len(b)} rows; in the same order: {rest == b}")
                fams = {r["family"] for r in a if is_cpo3(r)}
                want = {r["family"] for r in b} & have
                ok(fams == want, f"E {fset}/{d.name}/{csvname}: cpo3 rows on exactly {sorted(want) or 'no family'}",
                   f"found {sorted(fams)}")
            pngs = [n for n in names if n.endswith(".png")]
            same = sum(sha256(mine / n) == sha256(d / n) for n in pngs)
            rep["figures"][f"{fset}/{d.name}"] = {"png": len(pngs), "png_byte_equal_to_build": same}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--partial", action="store_true")
    a = ap.parse_args()
    out = a.out.resolve()
    if out.exists() and any(out.iterdir()):
        die(f"{out} exists and is not empty")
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
        die(f"{HARNESS} is at {head} (dirty: {bool(dirty)}), the build's harness is {HARNESS_HEAD}")
    rep = {"created_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "out_dir": str(out),
           "build": str(WORK) + "/", "cpo3_ref": CPO3_REF, "campaign": CAMPAIGN, "cpo3_root": str(C3),
           "harness": {"path": str(HARNESS), "head": head, "mkfig_sha256": MKFIG_SHA256,
                       "run_all_sha256": RUN_ALL_SHA256, "make_figures_sha256": MAKE_FIGURES_SHA256,
                       "python": sys.version.split()[0]},
           "run_choices": "run_all.sh's (lines 52-72), cpo3 from its max_iters 200 run, SCS 3.3.2 and cuOpt's "
                          "concurrent mode excluded, --neutral",
           "families": {f: {"datasets": FAMDS[f], "targets": TARGETS[f], "problems": NPROB[f], "limit": LIMIT[f],
                            "cpo3_series": SERIES[f]} for f in FAMDS}}
    by_fam = read_launches(a.partial, rep)
    if mrf.CPO3_ROOT != C3 or mrf.CPO3_SPLICE["root"] != C3P:
        die(f"make_readme_figs reads cpo3 from {mrf.CPO3_ROOT} and the re-run from {mrf.CPO3_SPLICE['root']}, "
            f"not {C3} and {C3P}")
    mrf.ADDED_BY = ADDED_BY                     # the spliced rows' metadata.splice.by
    mrf.load_splice()
    rep["cpo3_splice"] = {"root": str(C3P), "campaign": "scs340_cpo3_patch", "launches": ["c3_p_small", "c3_p_mitt"],
                          "ref": mrf.CPO3_SPLICE["ref"], "pr": "cpo3-org/cpo3#32",
                          "compare": str(C3P / "compare_p_full.json"), "rows": 27}
    out.mkdir(parents=True, exist_ok=True)
    dirs = stage_cpo3(by_fam, out, rep)
    merge(derive, dirs, out, rep, rep["partial"])
    verify(derive, by_fam, out, rep)
    figure_inputs(by_fam, out, rep)
    figures(out, rep)
    compare_figures(by_fam, out, rep)
    rep["counts"] = {"cpo3_shards": len(rep["sources"]), "cpo3_rows": {f: v["cpo3_rows"] for f, v in rep["merged"].items()},
                     "merged_rows": {f: v["rows"] for f, v in rep["merged"].items()},
                     "added_rows": len(rep["added_rows"]),
                     "figure_input_rows": {k: v["rows"] for k, v in rep["figure_inputs"].items()}}
    checks.extend((s, "splice: " + n, d) for s, n, d in mrf.checks)
    rep["checks"] = [f"{s}  {n}" + (f": {d}" if d else "") for s, n, d in checks]
    (out / "assembly_cpo3.json").write_text(json.dumps(rep, indent=1) + "\n")
    n_fail = sum(s == "FAIL" for s, _, _ in checks)
    (out / "CHECKS_cpo3.txt").write_text(
        "# tools/build_cpo3.py" + (" (PARTIAL TEST BUILD: " + "; ".join(
            f"{k} {v}" for k, v in rep["launches"].items() if v != "included") + ")" if rep["partial"] else "")
        + "\n" + "\n".join(rep["checks"]) + f"\n# {len(checks) - n_fail} passed, {n_fail} failed\n")
    print(f"wrote {out / 'assembly_cpo3.json'}: {json.dumps(rep['counts'])}" + (" PARTIAL" if rep["partial"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
