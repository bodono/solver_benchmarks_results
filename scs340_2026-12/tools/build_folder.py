#!/usr/bin/env python3
"""Assemble the folder scs340_2026-12 and stage the tree of its release archive.

Usage: python3 -I -B tools/build_folder.py FOLDER STAGE --cpo3 CPO3_STAGE [--partial]

FOLDER  the repository folder (scs340_2026-12). This script writes merged/, figures/, tables/, configs/, diffs/,
        evidence/ and records/ in it. README.md, MANIFEST.md, per_problem/ (tools/make_per_problem.py), SHA256SUMS
        and CHECKS.txt (tools/check_folder.py) are written by the other steps; the tables of README.md by
        tools/make_readme_tables.py --write.
STAGE   an empty directory. The archive tree is written as STAGE/scs340_campaign_2026-12: APFS clones of the source
        files (byte for byte), the Modal logs with the workspace name replaced by <workspace>, and the 13 copies of
        the bl_dflt_cvxopt shard manifests beside the verified shards they supersede.
--cpo3  the cpo3 stage written by tools/build_cpo3.py (the build's rows plus cpo3's, verified and drawn as the build
        was). merged/ of qp, lp, Mittelmann and Netlib infeasible and figures/all, cpu and lp354 come from it, and it
        goes into the archive as build_cpo3/, with cpo3's raw and verified shards (raw_shards/ and verified_shards/
        scs340_cpo3, plus the smoke and thread-measurement campaigns scs340_cpo3_smoke and scs340_cpo3_thr), configs,
        tools, logs, the runner diff and evidence, all read from the cpo3 tooling directory the stage names
        (assembly_cpo3.json `cpo3_root`). figures/docs is the build's, unchanged, and tables/docs holds the page's own
        tables: the SCS documentation does not show cpo3.
--partial  accept a partial (test) cpo3 stage, one built with build_cpo3.py --partial. Without it such a stage stops
        the build; tools/check_folder.py reports a partial stage as a failure unless it is given --partial too.

After it, the archive tree gets ARCHIVE_README.md and SHA256SUMS (sha256 of every other file, sorted by path) and is
packed with the macOS tar, file list sorted, no extended attributes, owner `user`, gzip without a name or time stamp:
  find scs340_campaign_2026-12 -type f | LC_ALL=C sort > list
  COPYFILE_DISABLE=1 tar --no-mac-metadata --no-xattrs --no-acls --no-fflags --uid 1000 --gid 1000 --uname user \
      --gname user -cf - -T list | gzip -n -9 > scs340_benchmarks_2026-12.tar.gz
(The files keep their modification times, so a tree built again packs to another sha256; MANIFEST.md records this
archive's.)

It only reads its sources (under the build machine's home directory, as laid out when the campaign ran) and
refuses to write into an existing target. Text files that name a path on the build machine are written into the
folder with the substitutions of RULES (in order; the cpo3 rules, C3_RULES, go first); their originals are in the
archive, at the path that REDACTED.tsv names, so tools/check_folder.py can re-apply the rules and compare.
"""
import argparse
import ctypes
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cpo3_records  # noqa: E402
import rst_tables  # noqa: E402

HOME = Path.home()
T = HOME / "scs33_tools"
WORK = T / "profiles_340f" / "work"                      # the final build (assembled 2026-12-12T03:14:46Z)
PF = T / "profiles_340f"
BL = T / "baseline_340f"
SUITE = T / "refresh_333" / "suite"
G340 = T / "refresh_333" / "suite_340g"
R = T / "rerun_d60"
SM = R / "merge" / "scs_merge"
CONS = R / "merge" / "rebuild" / "consumers"
KIT_SCS = R / "kit_scs"
KIT_BL = R / "kit_bl"
D36 = BL / "rerun_d36b"
# cpo3 (campaign scs340_cpo3; launch tooling, checked shards, per-shard verification, logs). main() takes the
# directory from the cpo3 stage's assembly_cpo3.json (`cpo3_root`, the one build_cpo3.py read); this is the campaign's.
C3_CAMPAIGN_ROOT = T / "cpo3_340"
C3 = C3_CAMPAIGN_ROOT
C3_CAMPAIGNS = ["scs340_cpo3", "scs340_cpo3_smoke", "scs340_cpo3_thr", "scs340_cpo3_patch"]
# set in main() from C3, after assembly_cpo3.json is read
C3P = None
C3_ROOTS = None
C3_FULL_SPECS = ["spec_c3_qp.json", "spec_c3_infeas.json", "spec_c3_lp.json", "spec_c3_mitt_6.json",
                 "spec_c3_mitt_4.json", "spec_c3_d200_qp.json", "spec_c3_d200_infeas.json", "spec_c3_d200_lp.json",
                 "spec_c3_d200_mitt.json"]
# scs340_cpo3_patch's specs are read from C3P/spec/, the others from C3/spec/
C3_SPECS = {"scs340_cpo3": C3_FULL_SPECS, "scs340_cpo3_smoke": ["spec_c3_smoke.json", "spec_c3_d200_smoke.json"],
            "scs340_cpo3_thr": ["spec_c3_thr.json", "thr_selection.json"],
            "scs340_cpo3_patch": ["spec_c3_p_small.json", "spec_c3_p_mitt.json"]}
# The launch tools as run. Left out: the cost-control files (caps.json, APPROVAL.json, ledger.py, gate_c3.py), the
# cost model (estimate/) and the tooling's own README.md: no row depends on them.
C3_TOOLS = ["campaign.env", "c3_common.py", "c3_driver.py", "launch_c3.sh", "preflight_c3.py", "run_full_chain.sh",
            "thr_compare.py", "thr_margin.py", "spec/make_spec.py", "spec/make_spec.diff", "pins/cpo3-pins.json"]
# c3_common.py, launch_c3.sh and spec/make_spec.py as the launches of 2026-12-11 ran them: cloned from their .bak_def
# copies to their own names ({name: sha256}; another sha256 stops the build)
C3_TOOLS_BAK_DEF = {
    "c3_common.py": "93f478a6464b1a54892ace107a3604826d70baab3688fdb276dbd8f3f6e7bf88",
    "launch_c3.sh": "36d981a6516183c30e71ff28e8e9e37a87c716bd0fd66fcad21f0634ea004e0b",
    "spec/make_spec.py": "1939238149b5bca4f75ba8f070b8e837cb366854cb029c18650431a5d50ce999",
}
# the three current files, as the c3_d200_* launches ran them -> campaign_tools/cpo3/d200/<path> ({name: sha256})
C3_TOOLS_D200 = {
    "c3_common.py": "0597ebb75aa8db406d2aeab62c3891ab225acac0b57acfd787fdd5d74831a6c9",
    "launch_c3.sh": "868ecfc37d977b6740719ad758754639b1fa8199ff5be1bbc73dcbc851d3b64b",
    "spec/make_spec.py": "153e69b3a51557264680ead8669bdfc0cabfaf5c874580f41fa4ee306a2c9075",
}
# The re-run's launch and comparison scripts as run. Left out, as for cpo3/: the cost-control files and the cost model
# (caps.json, ledger_p.py, gate_p.py, estimate_p.py and its outputs) and the planning records (PLAN.md, the
# predictions and fill_predictions.py, score_p.py, SCORE_P.md, the reviews): no row depends on them.
C3P_TOOLS = ["campaign.env", "launch_p.sh", "p_common.py", "p_driver.py", "make_p_spec.py", "preflight_p.py",
             "compare_p.py"]
# The harness cpo3 ran with: bodono/solver_benchmarks 68e18b53 (#164's change, on master 5ce75630) + the runner-only
# commit d8c325fb (the Modal app's name from BENCH_MODAL_APP). Its diff is written from the runner worktree by git.
C3_RUNNER = HOME / "git" / "solver_benchmarks-worktrees" / "cpo3-340-runner"
C3_DIFF = ("68e18b535b1ccb20b3261ff6044d68fb2b438601", "d8c325fbce73874411b124e2cd004f24c0977478",
           "sb-cpo3_68e18b53..d8c325fb_runner_only.diff",
           "09d6f04239b3a4470f6db7d53690d2d1b8165051d1d22b86a27c59eda55d75fe")
C3_FAMILIES = {"qp", "lp", "lpbig", "infeas"}             # the families cpo3 ran (no PSD cone: no sdp, infsdp)

H = str(HOME) + "/"
RULES = [
    (H + "scs33_tools/profiles_340f/work/", "build/"),
    (H + "scs33_tools/rerun_d60/merge/scs_merge/roots/", "scs_roots/"),
    (H + "scs33_tools/baseline_340f/results_verified/", "verified_shards/"),
    (H + "scs33_tools/baseline_340f/results/", "raw_shards/"),
    (H + "scs33_tools/rerun_d60/kit_scs/results/", "raw_shards/"),
    (H, "<home>/"),
    ("~" + "/", "<home>/"),
]
WORKSPACE_RE = re.compile(r"(modal\.com/apps/)([^/\s]+)(/)")


def c3_rules(stage):
    """The cpo3 substitutions, ahead of RULES: the cpo3 stage directory, the re-run's verified and raw shards, cpo3's
    verified and raw shards (check_folder.py's check_redacted uses the same list, in the same order)."""
    return [(str(stage) + "/", "build_cpo3/"), (str(stage) + '"', 'build_cpo3"'),
            (str(C3P) + "/results_verified/v1e-7/", "verified_shards/"),
            (str(C3P) + "/results/", "raw_shards/"),
            (str(C3) + "/results_verified/", "verified_shards/"),
            (str(C3) + "/results/", "raw_shards/")]

FAMILIES = [("qp", "qp"), ("lp", "lp"), ("lpbig", "mittelmann"), ("sdp", "sdp"), ("infeas", "infeas"),
            ("infsdp", "infsdp")]
FIG_SETS = [("fig", "all"), ("fig_cpu", "cpu"), ("fig_docs", "docs"), ("fig_lp354", "lp354"), ("out", "readme")]
FIG_FROM_CPO3 = {"fig", "fig_cpu", "fig_lp354"}           # fig_docs (the documentation's) stays the build's
FIG_FROM_README = {"out"}                                 # figures/readme: make_readme_figs.py's out/
README_RUN = T / "release_assets" / "rebuild_2026-12-14" / "readme_figs"
# The SCS documentation's benchmarks page (docs/src/benchmarks/index.rst of cvxgrp/scs, as the folder tables it) and
# the fill step that wrote its numbers: fill.py with its two drafts (it reads them from its own directory), and its
# output on this build (fill.py --work <build> --out FILL_OUT --set C47=false, then fill.py --check-numbers on the two
# final pages).
NOTES = HOME / "git" / "scs-worktrees" / "issue-499-notes" / "rerun_prep_2026-11-30"
DOCS_PAGE = NOTES / "archive_rebuild_2026-12-14" / "inputs" / "benchmarks_index_8752f95c.rst"
DOCS_PAGE_SHA256 = "b9c1ed34aef295e86bee6d78c93ce4ad3d449c53ac0aad31e9debb49c3d85991"
DOCS_FRONT = NOTES / "archive_rebuild_2026-12-14" / "inputs" / "index_8752f95c.rst"
DOCS_FRONT_SHA256 = "4c27cf3da2b62292b1277ec70062b78f117205233b5d446ff96f618f54755bde"
FILL_DIR = T / "release_assets" / "rebuild_2026-12-14" / "fill"
FILL_FILES = ["fill.py", "benchmarks_index.rst.draft", "index.rst.draft"]
FILL_OUT = T / "release_assets" / "rebuild_2026-12-14" / "fill_out"
FILL_OUT_FILES = ["index.rst", "benchmarks_index.rst", "fill_log.json", "claims.txt", "facts.txt",
                  "check_numbers_benchmarks.txt", "check_numbers_front.txt"]
BL_LAUNCHES = ["bl_mitt", "bl_mitt_x", "bl_lp", "bl_sdp", "bl_qp", "bl_infeas", "bl_dflt_highs", "bl_cuopt", "bl_cert",
               "bl_dflt_cvxopt", "bl_cuopt_fr", "bl_qplib_offdiag", "bl_qplib_offdiag_cuopt",
               "bl_def_mitt", "bl_def_ipm", "bl_def_qplib", "bl_osqp_mitt", "bl_cuopt_barrier_qp", "bl_cuopt_pdlp_lp",
               "bl_cuopt_pdlp_mitt"]
# The baseline launch tools as each launch ran them (ARCHIVE_README.md says which version drove which launch):
# campaign_tools/baseline/ holds the versions in use at the end; before_restart/ the bl_common.py and bl_driver.py in
# use until the driver restart of 2026-12-11 (they drove the cuOpt forced-method smoke, bl_cuopt_barrier_qp and the
# first part of bl_cuopt_pdlp_lp's driver run); before_d77/ the four tools that ran every launch to 2026-12-10.
# {archive name: (source, sha256)}; a source with another sha256 stops the build.
BL_BEFORE_RESTART = {
    "bl_common.py": (BL / "bl_common.py.bak_par", "00c5dd62cfaf0b1818deaf9f05ee7940bcc95c6c021737212295408eca32c508"),
    "bl_driver.py": (BL / "bl_driver.py.bak_par", "bca826d24a47296a39a17a142f33273d92c887b5073caeb752aa708dddbc3ea8"),
}
BL_BEFORE_D77 = {
    "bl_common.py": (BL / "bl_common.py.bak_d77", "442695fdf4fec70c30f525bd8377d3cadeb7a8e237ceabc24bc3f2701398866c"),
    "bl_driver.py": (BL / "bl_driver.py.bak_d77", "a659368cb5e9fb6df251fabe5e9ca4cd857fef158de43c87cc8370fa8f16c945"),
    "launch_bl.sh": (BL / "launch_bl.sh.bak_d77", "50a2ac7733b6e1ac17db60b22c408be0e625a00c2d6a848f64c4483da3edcd59"),
    "make_spec.py": (BL / "spec" / "make_spec.py.bak_d77",
                     "9faa5ede31f59c9e3b6c9a80ea3bed09dbd2b8429c56e11fa68f353cbeb95036"),
}
# The scripts of the later baseline launches (default runs, OSQP on the Mittelmann set, cuOpt with its method forced),
# kept below campaign_tools/baseline/ with their own directory names. Left out, as C3_TOOLS leaves out cost control:
# the plans, patches/, concurrent/, the gate, ledger and caps files, evidence with cost records, the stage/ copies of
# the specs and dry/; no row depends on them.
BL_LATER = {"addendum_d77": ["make_d77_spec.py", "defaults_d77.py", "check_qplib_d77.py", "reqtol_d77.py",
                             "compare_d77.py", "planned_d77.py", "oom_stop_d77/finish_allowed_oom.py",
                             "objcmp_triage/triage.py", "objcmp_triage/TRIAGE.md", "objcmp_triage/triage*.json",
                             "objcmp_triage/triage*.txt"],
            "addendum_d81": ["make_d81_spec.py", "check_method_d81.py", "planned_d81.py"]}
# the check outputs of the later baseline launches (archive only)
BL_CHECKS = ["verify_bl_full_d77_20261212.txt", "verify_bl_d81only_20261211.txt", "check_qplib_d77_20261212.txt",
             "objcmp_bl_d77_20261212.txt", "check_method_d81_bl_cuopt_barrier_qp.txt",
             "check_method_d81_bl_cuopt_pdlp_lp.txt", "check_method_d81_bl_cuopt_pdlp_mitt.txt",
             "check_method_d81_qpcompare.txt"]
WAVES = ["w1", "w2", "w3", "r5", "r6", "r6s"]
DIFFS = ["sb-340f-d60_daa3e999..929d312.diff", "sb-baseline-d60_564249b..2813b20.diff",
         "sb-baseline_847b4aa7..564249b_d36b_cuopt_free_rows.diff", "sb-baseline_daa3e999..847b4aa7_runner_only.diff"]
EXCLUDE_NAME = re.compile(r"(\.bak|\.orig$|^__pycache__$|^\.DS_Store$)")

_libc = ctypes.CDLL("libc.dylib", use_errno=True)
redacted = []          # (folder path, archive path of the original, original sha256)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def clone(src, dst):
    src, dst = Path(src), Path(dst)
    if not src.is_file():
        sys.exit(f"missing source file {src}")
    if dst.exists():
        sys.exit(f"refusing to overwrite {dst}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if _libc.clonefile(str(src).encode(), str(dst).encode(), 0) != 0:
        shutil.copyfile(src, dst)


def clone_tree(src, dst):
    src = Path(src)
    if not src.is_dir():
        sys.exit(f"missing source directory {src}")
    n = 0
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames[:] = sorted(d for d in dirnames if not EXCLUDE_NAME.search(d))
        for fn in sorted(filenames):
            if EXCLUDE_NAME.search(fn):
                continue
            s = Path(dirpath) / fn
            clone(s, Path(dst) / s.relative_to(src))
            n += 1
    return n


def apply_rules(text):
    for old, new in RULES:
        text = text.replace(old, new)
    return text


def redact(src, dst, archive_rel):
    """Write src into the folder with RULES applied; the byte original is at archive_rel in the archive."""
    src, dst = Path(src), Path(dst)
    if dst.exists():
        sys.exit(f"refusing to overwrite {dst}")
    raw = src.read_bytes()
    out = apply_rules(raw.decode("utf-8"))
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(out, encoding="utf-8")
    redacted.append((dst, archive_rel, hashlib.sha256(raw).hexdigest()))


def redact_workspace(src, dst):
    text = Path(src).read_text(encoding="utf-8", errors="strict")
    out = WORKSPACE_RE.sub(r"\1<workspace>\3", text)
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    if Path(dst).exists():
        sys.exit(f"refusing to overwrite {dst}")
    Path(dst).write_text(out, encoding="utf-8")


def same_tree(a, b):
    fa = sorted(p.relative_to(a) for p in Path(a).rglob("*") if p.is_file())
    fb = sorted(p.relative_to(b) for p in Path(b).rglob("*") if p.is_file())
    return fa == fb and all(sha256(Path(a) / r) == sha256(Path(b) / r) for r in fa)


def runner_diff():
    """The cpo3 runner's diff from #164's change, as `git diff` prints it, checked against its recorded sha256."""
    a, b, name, want = C3_DIFF
    out = subprocess.run(["git", "-C", str(C3_RUNNER), "-c", "core.quotepath=false", "diff", "--no-color",
                          "--no-ext-diff", a, b], capture_output=True)
    if out.returncode != 0 or hashlib.sha256(out.stdout).hexdigest() != want:
        sys.exit(f"git diff {a[:8]}..{b[:8]} in {C3_RUNNER} is not the recorded diff (sha256 {want})")
    return name, out.stdout


def write_new(dst, data):
    dst = Path(dst)
    if dst.exists():
        sys.exit(f"refusing to overwrite {dst}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)


def clone_sha(src, dst, want):
    """clone src to dst; stop unless src has sha256 want (a tool version that ran)"""
    if sha256(src) != want:
        sys.exit(f"{src} is not the version that ran (sha256 {want})")
    clone(src, dst)


def cpo3_archive(A, C3S, asm3):
    """cpo3's part of the archive: the stage, the raw and verified shards of its four campaigns, configs, tools,
    logs, the runner diff and the evidence of the smoke, the thread measurement and the re-run. Every directory and
    file whose name contains `dflt` (the c3_dflt_* launches, which no row comes from) stays out."""
    print("build_cpo3/", clone_tree(C3S, A / "build_cpo3"))
    clone(Path(__file__).resolve().parent / "build_cpo3.py", A / "build_tools" / "build_cpo3.py")
    included = {s["shard"] for s in asm3["sources"] if s.get("campaign", "scs340_cpo3") == "scs340_cpo3"}
    patch = [s["shard"] for s in asm3["sources"] if s.get("campaign") == "scs340_cpo3_patch"]
    if len(patch) != 27 or len(set(patch)) != 27:
        sys.exit(f"expected the 27 re-run shards in assembly_cpo3.json sources, found {len(patch)}")
    for camp in C3_CAMPAIGNS:
        raw, ver = C3_ROOTS[camp]
        spec_dir = C3P / "spec" if camp == "scs340_cpo3_patch" else C3 / "spec"
        conf_dir = (C3P / "configs" / camp) if camp == "scs340_cpo3_patch" else (C3 / "spec" / "configs" / camp)
        if camp == "scs340_cpo3_patch":
            for name in sorted(patch):
                clone_tree(raw / name, A / "raw_shards" / camp / name)
                clone_tree(ver / name, A / "verified_shards" / camp / name)
            for launch in ("c3_p_small", "c3_p_mitt"):
                f = ver / f"verify_summary_{launch}.json"
                clone(f, A / "verified_shards" / camp / f.name)
        else:
            for d in sorted(p for p in raw.iterdir() if p.is_dir() and "dflt" not in p.name):
                if camp == "scs340_cpo3" and d.name not in included:
                    continue                       # a partial stage: shards of launches it left out stay out
                clone_tree(d, A / "raw_shards" / camp / d.name)
            for d in sorted(p for p in ver.iterdir() if p.is_dir() and "dflt" not in p.name):
                if camp == "scs340_cpo3" and d.name not in included:
                    continue
                clone_tree(d, A / "verified_shards" / camp / d.name)
            for f in sorted(ver.glob("verify_summary_*.json")):
                if "dflt" in f.name:
                    continue
                launch = f.stem[len("verify_summary_"):]
                if camp != "scs340_cpo3" or asm3["launches"].get(launch) == "included":
                    clone(f, A / "verified_shards" / camp / f.name)
        print("raw_shards, verified_shards", camp, sum(1 for _ in (A / "raw_shards" / camp).iterdir()))
        for s in C3_SPECS[camp]:
            clone(spec_dir / s, A / "campaign_configs" / camp / s)
        n = 0
        for y in sorted(p for p in conf_dir.iterdir() if p.is_file() and "dflt" not in p.name
                        and not EXCLUDE_NAME.search(p.name)):
            clone(y, A / "campaign_configs" / camp / "configs" / y.name)
            n += 1
        print("campaign_configs", camp, len(C3_SPECS[camp]), "+", n)
    clone(C3 / "spec" / "coverage.txt", A / "campaign_configs" / "scs340_cpo3" / "coverage.txt")
    for f in C3_TOOLS:
        if f in C3_TOOLS_BAK_DEF:
            clone_sha(C3 / (f + ".bak_def"), A / "campaign_tools" / "cpo3" / f, C3_TOOLS_BAK_DEF[f])
        else:
            clone(C3 / f, A / "campaign_tools" / "cpo3" / f)
    for f, want in C3_TOOLS_D200.items():
        clone_sha(C3 / f, A / "campaign_tools" / "cpo3" / "d200" / f, want)
    for f in C3P_TOOLS:
        clone(C3P / f, A / "campaign_tools" / "cpo3_patch" / f)
    logs = [f for f in sorted(C3.joinpath("logs").glob("c3_*.log")) + sorted(C3.joinpath("logs").glob("chain_*.out"))
            if "dflt" not in f.name]
    logs += [C3P / "logs" / "c3_p_small_20261213_1823.log", C3P / "logs" / "c3_p_mitt_20261213_1835.log"]
    for f in logs:
        redact_workspace(f, A / "modal_logs" / "cpo3" / f.name)
    print("modal_logs cpo3", len(logs))
    for f in ("thr_DECISION_RULE.md", "driver/thr_compare.txt", "driver/thr_compare.json", "driver/c3_thr_check.txt"):
        clone(C3 / f, A / "evidence" / "cpo3_threads" / Path(f).name)
    clone(C3 / "driver" / "c3_smoke_check.txt", A / "evidence" / "cpo3_smoke" / "c3_smoke_check.txt")
    clone(C3 / "driver" / "c3_d200_smoke_check.txt", A / "evidence" / "cpo3_smoke" / "c3_d200_smoke_check.txt")
    ev = A / "evidence" / "cpo3_patch"
    print("evidence/cpo3_patch", clone_tree(C3P / "results_verified" / "v1e-3" / "scs340_cpo3_patch", ev / "verified_1e-3"),
          clone_tree(C3P / "results_verified" / "v1e-5" / "scs340_cpo3_patch", ev / "verified_1e-5"),
          clone_tree(C3P / "results_verified" / "ref_d200", ev / "ref_d200"))
    for f in ("compare_p_full.json", "compare_p_full.txt", "driver/c3_p_small_check.txt", "driver/c3_p_mitt_check.txt"):
        clone(C3P / f, ev / Path(f).name)


def readme_run_check():
    """Stop unless README_RUN is the finished run of make_readme_figs.py: its checks all passed, 100 files in out/."""
    checks = README_RUN / "work" / "CHECKS.txt"
    last = checks.read_text(encoding="utf-8").rstrip("\n").split("\n")[-1] if checks.is_file() else None
    nout = sum(1 for p in (README_RUN / "out").rglob("*") if p.is_file()) if (README_RUN / "out").is_dir() else 0
    if last != "# 365 passed, 0 failed" or nout != 100:
        sys.exit(f"{README_RUN}: work/CHECKS.txt ends {last!r} and out/ holds {nout} files (want '# 365 passed, "
                 "0 failed' and 100)")


def readme_archive(A):
    """The run that drew figures/readme: make_readme_figs.py and mkfig_readme.py (the folder's own, byte-equal to the
    copies that drew out/), out/, and the run's records (not its staged rows)."""
    here = Path(__file__).resolve().parent
    for fn in ("make_readme_figs.py", "mkfig_readme.py"):
        if sha256(here / fn) != sha256(README_RUN / fn):
            sys.exit(f"{here / fn} differs from {README_RUN / fn}, the script that drew out/")
        clone(here / fn, A / "build_tools" / fn)
    B = A / "build_readme"
    n = clone_tree(README_RUN / "out", B / "out")
    for fn in ("CHECKS.txt", "report.json", "run.log"):
        clone(README_RUN / "work" / fn, B / fn)
    logs = sorted(p for p in (README_RUN / "work" / "logs").iterdir() if p.is_file())
    for f in logs:
        clone(f, B / "logs" / f.name)
    figin = sorted((README_RUN / "work" / "figin").glob("*/figin.json"))
    for f in figin:
        clone(f, B / "figin" / f.parent.name / f.name)
    print("build_readme/", n, "figures +", 3 + len(logs) + len(figin), "records")


def cpo3_folder(folder, A, C3S):
    """cpo3's files of the folder besides merged/ and figures/."""
    clone(C3S / "CHECKS_cpo3.txt", folder / "tables" / "cpo3" / "CHECKS_cpo3.txt")
    redact(C3S / "assembly_cpo3.json", folder / "tables" / "cpo3" / "assembly_cpo3.json", "build_cpo3/assembly_cpo3.json")
    for s in C3_FULL_SPECS:
        redact(C3 / "spec" / s, folder / "configs" / "scs340_cpo3" / s, f"campaign_configs/scs340_cpo3/{s}")
    for y in sorted((C3 / "spec" / "configs" / "scs340_cpo3").glob("*.yaml")):
        if "_cpo3_dflt_" in y.name:
            continue                           # the c3_dflt_* launches: no row comes from them
        clone(y, folder / "configs" / "scs340_cpo3" / y.name)
    clone(C3 / "spec" / "coverage.txt", folder / "configs" / "scs340_cpo3" / "coverage.txt")
    for s in C3_SPECS["scs340_cpo3_patch"]:
        redact(C3P / "spec" / s, folder / "configs" / "scs340_cpo3_patch" / s, f"campaign_configs/scs340_cpo3_patch/{s}")
    for y in sorted((C3P / "configs" / "scs340_cpo3_patch").glob("*.yaml")):
        clone(y, folder / "configs" / "scs340_cpo3_patch" / y.name)
    name, data = runner_diff()
    write_new(folder / "diffs" / name, data)
    write_new(A / "diffs" / name, data)
    clone(C3 / "driver" / "thr_compare.json", folder / "evidence" / "cpo3_threads" / "thr_compare.json")
    for launch in ("c3_smoke", "c3_d200_smoke"):
        clone(C3 / "results_verified" / "scs340_cpo3_smoke" / f"verify_summary_{launch}.json",
              folder / "evidence" / "cpo3_smoke" / f"verify_summary_{launch}.json")
    rec = cpo3_records.shards_tsv(A).encode("utf-8")
    write_new(folder / "records" / "cpo3_shards.tsv", rec)
    write_new(A / "records" / "cpo3_shards.tsv", rec)
    write_new(folder / "evidence" / "cpo3_threads" / "rows.tsv", cpo3_records.threads_tsv(A).encode("utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("stage")
    ap.add_argument("--cpo3", required=True)
    ap.add_argument("--partial", action="store_true")
    args = ap.parse_args()
    folder = Path(args.folder).resolve()
    stage = Path(args.stage).resolve()
    C3S = Path(args.cpo3).resolve()
    A = stage / "scs340_campaign_2026-12"
    if A.exists():
        sys.exit(f"{A} exists")
    for sub in ("merged", "figures", "tables", "configs", "diffs", "evidence", "records"):
        if (folder / sub).exists():
            sys.exit(f"{folder / sub} exists")
    asm3 = json.loads((C3S / "assembly_cpo3.json").read_text())
    if asm3.get("out_dir") != str(C3S):
        sys.exit(f"{C3S}/assembly_cpo3.json was written for {asm3.get('out_dir')}")
    if asm3["partial"] and not args.partial:
        sys.exit("the cpo3 stage is a partial test build (" + "; ".join(
            f"{k}: {v}" for k, v in asm3["launches"].items() if v != "included") + "); build it again when every "
            "launch is verified, or pass --partial for a test folder")
    if asm3["partial"]:
        print("PARTIAL TEST FOLDER: cpo3 launches left out: " + ", ".join(
            k for k, v in asm3["launches"].items() if v != "included"), flush=True)
    global C3, C3P, C3_ROOTS
    C3 = Path(asm3["cpo3_root"])
    C3P = C3 / "patch_2026-12-13"
    if asm3.get("cpo3_splice", {}).get("root") != str(C3P):
        sys.exit(f"assembly_cpo3.json cpo3_splice.root is {asm3.get('cpo3_splice', {}).get('root')}, not {C3P}")
    C3_ROOTS = {c: (C3 / "results" / c, C3 / "results_verified" / c) for c in C3_CAMPAIGNS if c != "scs340_cpo3_patch"}
    C3_ROOTS["scs340_cpo3_patch"] = (C3P / "results" / "scs340_cpo3_patch",
                                     C3P / "results_verified" / "v1e-7" / "scs340_cpo3_patch")
    readme_run_check()
    if C3 != C3_CAMPAIGN_ROOT:
        print(f"TEST FOLDER: cpo3's files from {C3}, not the campaign's {C3_CAMPAIGN_ROOT} (tools/check_folder.py "
              "reports this as a failure)", flush=True)
    RULES[:0] = c3_rules(C3S)

    # ---- archive: the build, as built
    print("build/", clone_tree(WORK, A / "build"))
    for fn in ("build.py", "mkfig.py", "run_all.sh", "check.py", "summary.py"):
        clone(PF / fn, A / "build_tools" / fn)
    clone(PF / "harness_a3343b36" / "make_figures.py", A / "build_tools" / "harness_a3343b36" / "make_figures.py")
    clone(R / "merge" / "rebuild" / "pins" / "ref_cuopt_qp_d60.json", A / "build_tools" / "pins" / "ref_cuopt_qp_d60.json")

    # ---- archive: raw shards as written on the Modal volume
    raw = {"scs340f_v332": [SUITE / "results" / "scs340f_v332"],
           "scs340f_v333": [SUITE / "results" / "scs340f_v333"],
           "scs340g_afb60b25_v333": [G340 / "analysis" / "results" / "scs340g_afb60b25_v333"],
           "scs340f_bl": [BL / "results" / "scs340f_bl"]}
    for camp, srcs in raw.items():
        for s in srcs:
            print("raw_shards", camp, clone_tree(s, A / "raw_shards" / camp))
        kit = KIT_SCS / "results" / camp
        if kit.is_dir():
            for d in sorted(kit.iterdir()):
                if d.is_dir() and d.name.endswith("_d60"):
                    if (A / "raw_shards" / camp / d.name).exists():
                        sys.exit(f"collision {camp}/{d.name}")
                    clone_tree(d, A / "raw_shards" / camp / d.name)
    # ---- archive: the SCS shards after the D60 merge (what the build read), with the merge's records
    clone(SM / "roots" / "MERGE_REPORT_real_20261210_125329.txt", A / "scs_roots" / "MERGE_REPORT_real_20261210_125329.txt")
    for fn in ("provenance_d60.json", "provenance_d60.tsv", "report_mainrun_d60.txt"):
        clone(SM / "roots" / "suite" / fn, A / "scs_roots" / "suite" / fn)
    for fn in ("provenance_d60.json", "provenance_d60.tsv", "report_all_d60.txt"):
        clone(SM / "roots" / "340g" / fn, A / "scs_roots" / "340g" / fn)
    print("scs_roots suite results_d60", clone_tree(SM / "roots" / "suite" / "results_d60",
                                                    A / "scs_roots" / "suite" / "results_d60"))
    print("scs_roots suite verified", clone_tree(SM / "roots" / "suite" / "results_verified_340f_d60",
                                                 A / "scs_roots" / "suite" / "results_verified_340f_d60"))
    g = SM / "roots" / "340g" / "results_d60"
    for camp in ("scs340f_v332", "scs340f_v333"):
        if not same_tree(g / camp, SM / "roots" / "suite" / "results_d60" / camp):
            sys.exit(f"340g root's copy of {camp} differs from the suite root's")
    print("scs_roots 340g results_d60", clone_tree(g / "scs340g_afb60b25_v333",
                                                   A / "scs_roots" / "340g" / "results_d60" / "scs340g_afb60b25_v333"))
    print("scs_roots 340g verified", clone_tree(SM / "roots" / "340g" / "results_verified_d60",
                                                A / "scs_roots" / "340g" / "results_verified_d60"))
    # ---- archive: per-shard verified baseline runs, with the 13 bl_dflt_cvxopt manifest copies
    print("verified_shards", clone_tree(BL / "results_verified", A / "verified_shards"))
    asm = json.loads((WORK / "assembly.json").read_text())
    dflt = [s for s in asm["bl_cert_sources"] if "_dflt" in s["shard"]]
    if len(dflt) != 13 or len({s["supersedes"] for s in dflt}) != 9:
        sys.exit("expected 13 bl_dflt_cvxopt shards superseding 9")
    for s in dflt:
        vdir = A / "verified_shards" / "scs340f_bl" / s["supersedes"]
        if not (vdir / f"host_{s['shard']}.txt").is_file():
            sys.exit(f"no host copy for {s['shard']} in {vdir}")
        src = BL / "results" / "scs340f_bl" / s["shard"] / "manifest.json"
        if sha256(src) != s["manifest_sha256"]:
            sys.exit(f"manifest sha256 of {s['shard']} differs from assembly.json")
        clone(src, vdir / f"manifest_{s['shard']}.json")
    # ---- archive: superseded verified snapshots named by MANIFEST.md
    clone_tree(D36 / "out" / "20261210_0104" / "verified_before", A / "superseded_verified" / "before_d36b")
    clone_tree(KIT_BL / "out" / "old_verified", A / "superseded_verified" / "after_d36b_before_d60")

    # ---- configs (folder: specs with RULES; archive: as run)
    cfg = {
        "scs340f_v332": ([SUITE / f"spec_{w}_332.json" for w in WAVES]
                         + [KIT_SCS / "stage" / "suite" / f"spec_d60_{b}_332.json" for b in ("cpu", "gpu")],
                         [SUITE / "configs" / "scs340f_v332", KIT_SCS / "stage" / "suite" / "configs" / "scs340f_v332"]),
        "scs340f_v333": ([SUITE / f"spec_{w}_333.json" for w in WAVES]
                         + [KIT_SCS / "stage" / "suite" / f"spec_d60_{b}_333.json" for b in ("cpu", "gpu")],
                         [SUITE / "configs" / "scs340f_v333", KIT_SCS / "stage" / "suite" / "configs" / "scs340f_v333"]),
        "scs340g_afb60b25_v333": ([G340 / f"spec_{w}_333.json" for w in ("w1", "w2")]
                                  + [KIT_SCS / "stage" / "340g" / f"spec_d60g_{b}_333.json" for b in ("cpu", "gpu")],
                                  [G340 / "configs" / "scs340g_afb60b25_v333",
                                   KIT_SCS / "stage" / "340g" / "configs" / "scs340g_afb60b25_v333"]),
        "scs340f_bl": ([BL / "spec" / f"spec_{l}.json" for l in BL_LAUNCHES], [BL / "spec" / "configs" / "scs340f_bl"]),
    }
    for camp, (specs, ydirs) in cfg.items():
        for s in specs:
            clone(s, A / "campaign_configs" / camp / s.name)
            redact(s, folder / "configs" / camp / s.name, f"campaign_configs/{camp}/{s.name}")
        for yd in ydirs:
            for y in sorted(yd.glob("*.yaml")):
                clone(y, A / "campaign_configs" / camp / y.name)
                clone(y, folder / "configs" / camp / y.name)

    # the 340g analysis's specs (its launch specs re-keyed by wave; the settings check of MANIFEST.md read them)
    for s in sorted((G340 / "analysis").glob("spec_*_333.json")):
        clone(s, A / "campaign_configs" / "scs340g_afb60b25_v333" / "analysis" / s.name)

    # ---- logs (workspace name replaced)
    logs = [("scs340f", sorted(SUITE.joinpath("logs").glob("*.log"))),
            ("scs340g", sorted(G340.joinpath("logs").glob("*.log"))),
            ("baseline", sorted(BL.joinpath("logs").glob("*.log"))),
            ("d36b", sorted(D36.glob("run_rerun_d36b_*.out")) + sorted(D36.glob("run_retry_d36b_*.log"))),
            ("d60_parts", sorted(p for p in (R / "runlogs").iterdir() if p.is_file()))]
    for sub, files in logs:
        for f in files:
            redact_workspace(f, A / "modal_logs" / sub / f.name)
        print("modal_logs", sub, len(files))

    # ---- docs tables (folder: the page's list-tables as they are on the page, and fill.py's log of every number it
    # wrote; archive: fill.py with its drafts, so that `fill.py --work <archive>/build` writes the numbers again, its
    # output on this build, and the page as tabled)
    if sha256(DOCS_PAGE) != DOCS_PAGE_SHA256:
        sys.exit(f"{DOCS_PAGE} is not the page this folder tables (sha256 {DOCS_PAGE_SHA256})")
    try:
        tables = rst_tables.tables_by_name(DOCS_PAGE.read_text(encoding="utf-8"))
    except ValueError as e:
        sys.exit(f"{DOCS_PAGE}: {e}")
    for name in rst_tables.FILES:
        write_new(folder / "tables" / "docs" / name, tables[name].encode("utf-8"))
    clone(FILL_OUT / "fill_log.json", folder / "tables" / "docs" / "fill_log.json")
    for fn in FILL_FILES:
        clone(FILL_DIR / fn, A / "docs_tables" / fn)
    for fn in FILL_OUT_FILES:
        clone(FILL_OUT / fn, A / "docs_tables" / "fill_out" / fn)
    clone(DOCS_PAGE, A / "docs_tables" / "page" / "benchmarks_index.rst")
    if sha256(DOCS_FRONT) != DOCS_FRONT_SHA256:
        sys.exit(f"{DOCS_FRONT} is not the final front page (sha256 {DOCS_FRONT_SHA256})")
    clone(DOCS_FRONT, A / "docs_tables" / "page" / "index.rst")
    print("tables/docs", len(tables) + 1, "docs_tables", len(FILL_FILES), "+", len(FILL_OUT_FILES), "+ 2")

    # ---- campaign tools (archive only, as run)
    tools = {
        "baseline": [BL / n for n in ("bl_common.py", "bl_driver.py", "verify_bl.py", "launch_bl.sh", "fetch_bl.py")]
                    + [BL / "spec" / "make_spec.py", BL / "spec" / "make_cert_spec.py"],
        "scs_suite": [SUITE / n for n in ("campaign.env", "launch.sh", "make_configs.py", "verify.py", "analyse.py")],
        "scs_340g": [G340 / n for n in ("campaign.env", "launch.sh", "verify.py", "build_340g.py")],
        "scs_merge": [SM / n for n in ("merge_scs.py", "run_merge.sh", "verify_wrap.py", "provenance_check.py")],
        "d36b": [D36 / n for n in ("rerun_modal.py", "run_rerun_d36b.sh", "run_retry_d36b.sh")],
        "d60": [KIT_BL / n for n in ("rerun_modal_d60.py", "make_spec_d60.py", "run_rerun_d60.sh")]
               + [KIT_SCS / n for n in ("make_configs_d60.py", "launch_d60_suite.sh", "launch_d60_340g.sh")],
    }
    tools["baseline"] += [BL / "launch_bl_d77.sh", BL / "objcmp_bl.py"]
    for sub, files in tools.items():
        for f in files:
            clone(f, A / "campaign_tools" / sub / f.name)
    for sub, versions in (("before_restart", BL_BEFORE_RESTART), ("before_d77", BL_BEFORE_D77)):
        for name, (src, want) in versions.items():
            if sha256(src) != want:
                sys.exit(f"{src} is not the version that ran (sha256 {want})")
            clone(src, A / "campaign_tools" / "baseline" / sub / name)
    for sub, pats in BL_LATER.items():
        for pat in pats:
            found = sorted(p for p in (BL / sub).glob(pat) if p.is_file())
            if not found:
                sys.exit(f"no file {BL / sub / pat}")
            for f in found:
                clone(f, A / "campaign_tools" / "baseline" / sub / f.relative_to(BL / sub))
    for fn in BL_CHECKS:
        clone(BL / "logs" / fn, A / "evidence" / "baseline_checks" / fn)

    # ---- cpo3 (archive): the stage, shards, configs, tools, logs, evidence
    cpo3_archive(A, C3S, asm3)
    readme_archive(A)

    # ---- merged/ (folder): rows byte for byte, manifests with RULES; the cpo3 families from the cpo3 stage (the
    # build's rows first, byte for byte, then cpo3's)
    for fam, name in FAMILIES:
        src, arel = (C3S, "build_cpo3") if fam in C3_FAMILIES else (WORK, "build")
        clone(src / "merged" / fam / "results.jsonl", folder / "merged" / name / "results.jsonl")
        redact(src / "merged" / fam / "manifest.json", folder / "merged" / name / "manifest.json",
               f"{arel}/merged/{fam}/manifest.json")
    # ---- figures/ (folder): byte for byte; all, cpu and lp354 from the cpo3 stage (the build's figure calls with cpo3
    # added), docs (the SCS documentation's) the build's own, readme make_readme_figs.py's out/
    for src, dst in FIG_SETS:
        base = README_RUN if src in FIG_FROM_README else (C3S if src in FIG_FROM_CPO3 else WORK)
        print("figures", dst, clone_tree(base / src, folder / "figures" / dst))
    # ---- tables/build (folder)
    clone(WORK / "summary.csv", folder / "tables" / "build" / "summary.csv")
    for fn in ("SUMMARY.md", "CHECKS.txt", "assembly.json"):
        redact(WORK / fn, folder / "tables" / "build" / fn, f"build/{fn}")
    clone(PF / "harness_a3343b36" / "make_figures.py", folder / "tools" / "harness_a3343b36" / "make_figures.py")
    # ---- diffs, evidence, records
    for fn in DIFFS:
        clone(CONS / "manifest_scs340_diffs" / fn, folder / "diffs" / fn)
        clone(CONS / "manifest_scs340_diffs" / fn, A / "diffs" / fn)
    ev = R / "evidence" / "clarabel_tol_infeas_2026-12-10"
    for fn in ("compare.txt", "out.jsonl", "run.py"):
        clone(ev / fn, A / "evidence" / "clarabel_tol_infeas_2026-12-10" / fn)
    for fn in ("compare.txt", "out.jsonl"):
        clone(ev / fn, folder / "evidence" / "clarabel_tol_infeas_2026-12-10" / fn)
    redact(ev / "run.py", folder / "evidence" / "clarabel_tol_infeas_2026-12-10" / "run.py",
           "evidence/clarabel_tol_infeas_2026-12-10/run.py")
    for fn in ("cudss_hosts.py", "cudss_hosts.txt"):
        clone(CONS / "manifest_d60c_checks" / fn, folder / "evidence" / "cudss_hosts" / fn)
        clone(CONS / "manifest_d60c_checks" / fn, A / "evidence" / "cudss_hosts" / fn)
    clone(CONS / "MANIFEST_DRAFT_scs340_2026-12_shards.tsv", A / "records" / "rerun_shards.tsv")
    redact(CONS / "MANIFEST_DRAFT_scs340_2026-12_shards.tsv", folder / "records" / "rerun_shards.tsv",
           "records/rerun_shards.tsv")
    clone(CONS / "MANIFEST_DRAFT_scs340_2026-12_d36b_rows.tsv", folder / "records" / "d36b_rows.tsv")
    clone(CONS / "MANIFEST_DRAFT_scs340_2026-12_d36b_rows.tsv", A / "records" / "d36b_rows.tsv")

    cpo3_folder(folder, A, C3S)

    # ---- REDACTED.tsv (folder): which files carry RULES, and their originals in the archive
    lines = ["# Files of this folder written with the path substitutions of tools/build_folder.py (RULES, in order).",
             "# Each original is byte for byte in the release archive (scs340_campaign_2026-12/<archive_path>);",
             "# tools/check_folder.py --archive re-applies the rules to it and compares.",
             "folder_path\tarchive_path\toriginal_sha256"]
    for dst, arel, h in sorted(redacted, key=lambda t: str(t[0])):
        lines.append(f"{dst.relative_to(folder)}\t{arel}\t{h}")
    (folder / "records" / "REDACTED.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("redacted", len(redacted))
    print("archive files", sum(1 for p in A.rglob("*") if p.is_file()))
    print("folder files", sum(1 for p in folder.rglob("*") if p.is_file()))


if __name__ == "__main__":
    main()
