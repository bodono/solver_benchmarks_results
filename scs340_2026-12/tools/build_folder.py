#!/usr/bin/env python3
"""Assemble the folder scs340_2026-12 and stage the tree of its release archive.

Usage: python3 -I -B tools/build_folder.py FOLDER STAGE

FOLDER  the repository folder (scs340_2026-12). This script writes merged/, figures/, tables/, configs/, diffs/,
        evidence/ and records/ in it. README.md, MANIFEST.md, per_problem/ (tools/make_per_problem.py), SHA256SUMS
        and CHECKS.txt (tools/check_folder.py) are written by the other steps.
STAGE   an empty directory. The archive tree is written as STAGE/scs340_campaign_2026-12: APFS clones of the source
        files (byte for byte), the Modal logs with the workspace name replaced by <workspace>, and the 13 copies of
        the bl_dflt_cvxopt shard manifests beside the verified shards they supersede.

After it, the archive tree gets ARCHIVE_README.md and SHA256SUMS (sha256 of every other file, sorted by path) and is
packed with the macOS tar, file list sorted, no extended attributes, owner `user`, gzip without a name or time stamp:
  find scs340_campaign_2026-12 -type f | LC_ALL=C sort > list
  COPYFILE_DISABLE=1 tar --no-mac-metadata --no-xattrs --no-acls --no-fflags --uid 1000 --gid 1000 --uname user \
      --gname user -cf - -T list | gzip -n -9 > scs340_benchmarks_2026-12.tar.gz
(The files keep their modification times, so a tree built again packs to another sha256; MANIFEST.md records this
archive's.)

It only reads its sources (under the build machine's home directory, as laid out when the campaign ran) and
refuses to write into an existing target. Text files that name a path on the build machine are written into the
folder with the substitutions of RULES (in order); their originals are in the archive, at the path that
REDACTED.tsv names, so tools/check_folder.py can re-apply the rules and compare.
"""
import ctypes
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

HOME = Path.home()
T = HOME / "scs33_tools"
WORK = T / "profiles_340f" / "work"                      # the final build (stage (e), 2026-12-10T17:44:36Z)
PF = T / "profiles_340f"
BL = T / "baseline_340f"
SUITE = T / "refresh_333" / "suite"
G340 = T / "refresh_333" / "suite_340g"
R = T / "rerun_d60"
SM = R / "merge" / "scs_merge"
CONS = R / "merge" / "rebuild" / "consumers"
DOCS = CONS / "docs_rn"
KIT_SCS = R / "kit_scs"
KIT_BL = R / "kit_bl"
D36 = BL / "rerun_d36b"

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

FAMILIES = [("qp", "qp"), ("lp", "lp"), ("lpbig", "mittelmann"), ("sdp", "sdp"), ("infeas", "infeas"),
            ("infsdp", "infsdp")]
FIG_SETS = [("fig", "all"), ("fig_cpu", "cpu"), ("fig_docs", "docs"), ("fig_lp354", "lp354")]
DOCS_TABLES = ["qp.rst", "lp.rst", "lpbig.rst", "sdp.rst", "infeas.rst", "infsdp.rst", "sens.rst", "accuracy.rst",
               "accuracy_values.tsv"]
BL_LAUNCHES = ["bl_mitt", "bl_mitt_x", "bl_lp", "bl_sdp", "bl_qp", "bl_infeas", "bl_dflt_highs", "bl_cuopt", "bl_cert",
               "bl_dflt_cvxopt", "bl_cuopt_fr", "bl_qplib_offdiag", "bl_qplib_offdiag_cuopt"]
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


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    folder = Path(sys.argv[1]).resolve()
    stage = Path(sys.argv[2]).resolve()
    A = stage / "scs340_campaign_2026-12"
    if A.exists():
        sys.exit(f"{A} exists")
    for sub in ("merged", "figures", "tables", "configs", "diffs", "evidence", "records"):
        if (folder / sub).exists():
            sys.exit(f"{folder / sub} exists")

    # ---- archive: the build, as built
    print("build/", clone_tree(WORK, A / "build"))
    for fn in ("build.py", "mkfig.py", "run_all.sh", "check.py", "summary.py"):
        clone(PF / fn, A / "build_tools" / fn)
    clone(PF / "harness_d4d86f79" / "make_figures.py", A / "build_tools" / "harness_d4d86f79" / "make_figures.py")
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

    # ---- docs tables and their tools (archive: as written; folder: the tables the page shows)
    clone_tree(DOCS / "tables", A / "docs_tables" / "tables")
    clone_tree(DOCS / "d55_infsdp", A / "docs_tables" / "d55_infsdp")
    clone_tree(DOCS / "tools", A / "docs_tables" / "tools")
    for fn in DOCS_TABLES:
        clone(DOCS / "tables" / fn, folder / "tables" / "docs" / fn)
    redact(DOCS / "tables" / "values.tsv", folder / "tables" / "docs" / "values.tsv", "docs_tables/tables/values.tsv")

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
    for sub, files in tools.items():
        for f in files:
            clone(f, A / "campaign_tools" / sub / f.name)

    # ---- merged/ (folder): rows byte for byte, manifests with RULES
    for fam, name in FAMILIES:
        clone(WORK / "merged" / fam / "results.jsonl", folder / "merged" / name / "results.jsonl")
        redact(WORK / "merged" / fam / "manifest.json", folder / "merged" / name / "manifest.json",
               f"build/merged/{fam}/manifest.json")
    # ---- figures/ (folder): the build's four figure sets, byte for byte
    for src, dst in FIG_SETS:
        print("figures", dst, clone_tree(WORK / src, folder / "figures" / dst))
    # ---- tables/build (folder)
    clone(WORK / "summary.csv", folder / "tables" / "build" / "summary.csv")
    for fn in ("SUMMARY.md", "CHECKS.txt", "assembly.json"):
        redact(WORK / fn, folder / "tables" / "build" / fn, f"build/{fn}")
    clone(PF / "harness_d4d86f79" / "make_figures.py", folder / "tools" / "harness_d4d86f79" / "make_figures.py")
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
