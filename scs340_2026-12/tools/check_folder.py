#!/usr/bin/env python3
"""Check this folder against itself, the release archive and (optionally) the build it came from.

Usage: python3 -I -B tools/check_folder.py [--archive DIR] [--tarball FILE] [--build DIR] [--cpo3-build DIR]
                                           [--docs DIR] [--docs-site DIR] [--harness-repo DIR] [--home PATH]
                                           [--partial] > CHECKS.txt

  --archive       the unpacked archive's top directory (scs340_campaign_2026-12); without it the checks that need
                  the archive are reported as skipped
  --tarball       the release asset, for its sha256 in MANIFEST.md
  --build         the build directory on the build machine, compared byte for byte with the archive's build/
  --cpo3-build    the cpo3 stage on the build machine (tools/build_cpo3.py), compared byte for byte with the
                  archive's build_cpo3/
  --docs          fill.py's output directory on the build machine (fill.py --work <build> --out DIR): the data
                  tables of its benchmarks_index.rst and its fill_log.json are compared with tables/docs/
  --docs-site     the SCS documentation's source directory (docs/src of an SCS checkout): every figure of its
                  files/bench/ must be a file of figures/docs/ byte for byte, every table of tables/docs/ must be
                  in its benchmarks/index.rst as is, one list-table per file (so the documentation uses nothing with
                  cpo3 in it), and the page's sha256 must be the one MANIFEST.md gives for the archive's copy
                  (archive:docs_tables/page/benchmarks_index.rst)
  --harness-repo  a clone of bodono/solver_benchmarks, for the `git:<commit>:<path>` lines of MANIFEST.md
  --home          the build machine's home directory, for the path substitutions of records/REDACTED.tsv; by
                  default it is read from the originals (the one home directory they name)
  --partial       a test folder from a partial cpo3 stage (build_cpo3.py --partial): the completeness of cpo3 is
                  reported as skipped instead of failed

cpo3 (results-only: never in figures/docs or tables/docs) is in merged/ (qp, lp, mittelmann, infeas), figures/all,
cpu and lp354, per_problem/, the README tables, tables/cpo3/, configs/scs340_cpo3/, records/cpo3_shards.tsv and
evidence/cpo3_*; those parts are checked against the archive's build_cpo3/ (the cpo3 stage), and the stage against
the archive's build/: the build's rows come first in its merged and verified copies and in its figure inputs, byte
for byte, and every number of its figure sets that is not cpo3's equals the build's. The text files of figures/docs
and tables/docs are searched for cpo3 every time; their figures (PNG) are compared byte for byte with the build's
fig_docs only with --archive or --build, and with the documentation's own only with --docs-site; tables/docs is
compared with the page (--docs-site and the archive's docs_tables/page/) and with fill.py's output (--docs and the
archive's docs_tables/fill_out/): run the final check with all of them.

Standard library only. Prints one line per check (PASS, FAIL or SKIP) and exits 1 if any check fails.
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FOLDER / "tools"))
import cpo3_records  # noqa: E402
import make_per_problem  # noqa: E402
import make_readme_tables  # noqa: E402
import rst_tables  # noqa: E402

FAMILIES = {"qp": "qp", "lp": "lp", "mittelmann": "lpbig", "sdp": "sdp", "infeas": "infeas", "infsdp": "infsdp"}
TARGETS = {"qp": ["1e-4", "1e-5", "1e-6"], "lp": ["1e-4", "1e-5", "1e-6"], "lpbig": ["1e-4", "1e-5"],
           "sdp": ["1e-4", "1e-6"], "infeas": ["1e-4", "1e-6", "1e-8"], "infsdp": ["1e-4"]}
FIG_SETS = {"all": "fig", "cpu": "fig_cpu", "docs": "fig_docs", "lp354": "fig_lp354"}
FIG_FROM_CPO3 = {"all", "cpu", "lp354"}          # from the cpo3 stage; docs (the documentation's) is the build's
C3_FAMILIES = {"qp", "lp", "lpbig", "infeas"}
C3_SERIES = {"qp": ["cpo3_1e-4", "cpo3_1e-6"], "lp": ["cpo3_1e-4", "cpo3_1e-6"], "lpbig": ["cpo3_1e-4", "cpo3_1e-6"],
             "infeas": ["cpo3_1e-4", "cpo3_1e-6", "cpo3_1e-8"]}
C3_LAUNCHES = ["c3_qp", "c3_infeas", "c3_lp", "c3_mitt_6", "c3_mitt_4"]
CPO3_REF = "3d20e201e08717ef5784152f85bbc907723af59f"
C3_ROOT = "<home>/scs33_tools/cpo3_340"          # the campaign's cpo3 tooling directory, as the folder's copy names it
C3_ADDED_BY = "tools/build_cpo3.py"              # metadata.added_by of the out-of-memory failure rows
# The error text of those rows, with the shard <family>_<dataset>_<solver id>_solo_<problem> (Mittelmann: lpbig_...):
# build_cpo3.py's OOM_ERROR (lines 96-97), the same constant.
OOM_ERROR = ("out of memory: shard {shard} has no row (cpo3's 64 GiB cpo3_cpu container ran out of memory on this "
             "problem); counted as a failure, like the build's out-of-memory rows")
# The cpo3 series each figure shows, {(family, target): series}: build_cpo3.py's CPO3_DRAW. On the QP, LP and
# Mittelmann figures cpo3's 1e-6 run at every target, on the Netlib infeasible figures its run at the target.
CPO3_DRAW = {**{(f, t): "cpo3_1e-6" for f in ("qp", "lp", "lpbig") for t in TARGETS[f]},
             **{("infeas", t): f"cpo3_{t}" for t in TARGETS["infeas"]}}
NPROB = {"qp": 157, "lp": 354, "lpbig": 37, "sdp": 94, "infeas": 29, "infsdp": 4}
BOX = {"qp", "lp", "lpbig", "infeas"}
SKIP_SUMS = {"SHA256SUMS", "CHECKS.txt"}
HEX64 = re.compile(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")
# built at run time so that this file does not match itself
HOME_MARKERS = ["/" + "Users/", "/" + "home/", "~" + "/", "/" + "private/", "/" + "var/folders/"]
WORKSPACE = re.compile(r"modal\.com/apps/([^/\s\"']+)/")
# The baseline launches of configs/scs340f_bl/ besides those of assembly.json `launches`: the launches whose shards
# replaced others (MANIFEST.md's table of replacing launches).
BL_REPLACING = ["bl_cert", "bl_dflt_cvxopt", "bl_cuopt_fr", "bl_qplib_offdiag", "bl_qplib_offdiag_cuopt"]
BL_SPECS = 20
# The older baseline launch tools of the archive, as run (tools/build_folder.py checks the same sha256 when it copies
# them): before_restart/ drove the launches of 2026-12-11 up to the driver restart, before_d77/ every launch to
# 2026-12-10.
BL_TOOL_PINS = {
    "before_restart": {"bl_common.py": "00c5dd62cfaf0b1818deaf9f05ee7940bcc95c6c021737212295408eca32c508",
                       "bl_driver.py": "bca826d24a47296a39a17a142f33273d92c887b5073caeb752aa708dddbc3ea8"},
    "before_d77": {"bl_common.py": "442695fdf4fec70c30f525bd8377d3cadeb7a8e237ceabc24bc3f2701398866c",
                   "bl_driver.py": "a659368cb5e9fb6df251fabe5e9ca4cd857fef158de43c87cc8370fa8f16c945",
                   "launch_bl.sh": "50a2ac7733b6e1ac17db60b22c408be0e625a00c2d6a848f64c4483da3edcd59",
                   "make_spec.py": "9faa5ede31f59c9e3b6c9a80ea3bed09dbd2b8429c56e11fa68f353cbeb95036"},
}
# The campaign's last container end without the archive to read it from (the latest `=== container end` of the
# archive's raw_shards/*/*/host.txt: a baseline shard's, 2026-12-12T02:57:25Z; cpo3's last is 2026-12-11).
LAST_END_DATE = "2026-12-12"
# MANIFEST.md's sha256-block line of the documentation's benchmarks page (the archive's copy of the page as tabled)
DOCS_PAGE_REF = "archive:docs_tables/page/benchmarks_index.rst"

results = []


def report(ok, name, detail=""):
    tag = {True: "PASS", False: "FAIL", None: "SKIP"}[ok]
    results.append(ok)
    print(f"{tag}  {name}" + (f": {detail}" if detail else ""), flush=True)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def files_under(d):
    return sorted(p.relative_to(d).as_posix() for p in Path(d).rglob("*") if p.is_file())


def text_of(p):
    if p.suffix.lower() in (".png", ".gz"):
        return None
    try:
        return p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


def rows(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def count_ids(path):
    return collections.Counter(r["solver_id"] for r in rows(path))


def sha256_block():
    """[(sha256, ref)] of MANIFEST.md's sha256 block, or None unless it has exactly one."""
    blocks = re.findall(r"```sha256\n(.*?)```", (FOLDER / "MANIFEST.md").read_text(encoding="utf-8"), flags=re.S)
    if len(blocks) != 1:
        return None
    return [tuple(line.split("  ", 1)) for line in blocks[0].splitlines()]


def redacted_members(A):
    """The files the redaction changed (the table of the archive's REDACTED.md), or None if it has no REDACTED.md
    (an unredacted tree)."""
    p = A / "REDACTED.md"
    if not p.is_file():
        return None
    return set(re.findall(r"(?m)^\| `([^`]+)` \|", p.read_text(encoding="utf-8")))


def redacted_tsv():
    """[(folder path, archive path, original sha256)] of records/REDACTED.tsv."""
    return [tuple(l.split("\t")) for l in (FOLDER / "records/REDACTED.tsv").read_text(encoding="utf-8").splitlines()
            if l and not l.startswith("#") and not l.startswith("folder_path\t")]


def check_sums():
    want = {}
    for line in (FOLDER / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        h, p = line.split("  ", 1)
        want[p] = h
    have = [p for p in files_under(FOLDER) if p not in SKIP_SUMS]
    missing = sorted(set(have) - set(want))
    extra = sorted(set(want) - set(have))
    bad = [p for p in have if p in want and sha256(FOLDER / p) != want[p]]
    report(not (missing or extra or bad), "SHA256SUMS lists every file of the folder with its sha256",
           f"{len(want)} entries, {len(missing)} unlisted, {len(extra)} listed but absent, {len(bad)} mismatched"
           + (f" (first: {(missing + extra + bad)[0]})" if missing or extra or bad else ""))


def check_manifest(args):
    text = (FOLDER / "MANIFEST.md").read_text(encoding="utf-8")
    report("[[FILL" not in text and "@@" not in text, "MANIFEST.md has no unfilled marker")
    blocks = re.findall(r"```sha256\n(.*?)```", text, flags=re.S)
    if len(blocks) != 1:
        report(False, "MANIFEST.md has one sha256 block", f"{len(blocks)} found")
        return
    listed = {}
    counts = collections.Counter()
    fails = []
    for h, ref in sha256_block():
        listed.setdefault(h, []).append(ref)
        if ref.startswith("archive:"):
            if not args.archive:
                counts["skipped (no archive)"] += 1
                continue
            p = Path(args.archive) / ref[len("archive:"):]
            got = sha256(p) if p.is_file() else None
        elif ref.startswith("git:"):
            if not args.harness_repo:
                counts["skipped (no harness clone)"] += 1
                continue
            _, commit, path = ref.split(":", 2)
            out = subprocess.run(["git", "-C", args.harness_repo, "show", f"{commit}:{path}"], capture_output=True)
            got = hashlib.sha256(out.stdout).hexdigest() if out.returncode == 0 else None
        elif ref.startswith("release:"):
            if not args.tarball:
                counts["skipped (no tarball)"] += 1
                continue
            got = sha256(args.tarball) if Path(args.tarball).name == ref[len("release:"):] else None
        else:
            p = FOLDER / ref
            got = sha256(p) if p.is_file() else None
        if got == h:
            counts["checked"] += 1
        else:
            fails.append(ref)
    report(not fails, "every line of MANIFEST.md's sha256 block matches its file",
           ", ".join(f"{v} {k}" for k, v in sorted(counts.items())) + (f"; mismatched: {fails}" if fails else ""))
    prose = set(HEX64.findall(text.replace(blocks[0], "")))
    unlisted = sorted(prose - set(listed))
    report(not unlisted, "every sha256 named in MANIFEST.md's text is in its sha256 block",
           f"{len(prose)} distinct" + (f"; not in the block: {unlisted[:3]}" if unlisted else ""))


def check_links():
    bad = []
    n = 0
    for md in ("README.md", "MANIFEST.md"):
        for target in re.findall(r"\]\(([^)]+)\)", (FOLDER / md).read_text(encoding="utf-8")):
            if re.match(r"[a-z]+://", target) or target.startswith("#"):
                continue
            n += 1
            if not (FOLDER / target.split("#")[0]).exists():
                bad.append(f"{md}: {target}")
    report(not bad, "every relative link of README.md and MANIFEST.md resolves", f"{n} links" + (f"; broken: {bad}" if bad else ""))


def check_no_home():
    hits = []
    n = 0
    for rel in files_under(FOLDER):
        t = text_of(FOLDER / rel)
        if t is None:
            continue
        n += 1
        for m in HOME_MARKERS:
            if m in t:
                hits.append(f"{rel} ({m!r})")
        for w in WORKSPACE.findall(t):
            if w != "<workspace>":
                hits.append(f"{rel} (Modal workspace)")
    report(not hits, "no text file of the folder names a path on the build machine or the Modal workspace",
           f"{n} text files" + (f"; found: {hits[:5]}" if hits else ""))


def check_readme():
    text = (FOLDER / "README.md").read_text(encoding="utf-8")
    blocks = make_readme_tables.blocks(FOLDER)
    bad = [n for n, md in blocks.items() if f"<!-- table:{n} -->\n{md}\n<!-- /table:{n} -->" not in text]
    report(not bad, "README.md's tables equal those regenerated from figures/, tables/build/SUMMARY.md and "
           "records/cpo3_shards.tsv",
           f"{len(blocks)} tables" + (f"; differ: {bad}" if bad else ""))


def check_merged(A, asm, asm3):
    for name, fam in FAMILIES.items():
        mine = FOLDER / "merged" / name / "results.jsonl"
        ids = count_ids(mine)
        n = sum(ids.values())
        c3 = fam in C3_FAMILIES
        want = asm["counts"]["merged_rows"][fam] + (asm3["merged"][fam]["cpo3_rows"] if c3 else 0)
        ok = n == want
        detail = f"{n} rows (assembly.json {asm['counts']['merged_rows'][fam]}" + (
            f" + cpo3 {asm3['merged'][fam]['cpo3_rows']}, tables/cpo3/assembly_cpo3.json)" if c3 else ")")
        src = "build_cpo3" if c3 else "build"
        if A:
            same = sha256(mine) == sha256(A / src / "merged" / fam / "results.jsonl")
            ok &= same
            detail += (f", byte-equal to the archive's {src}/merged" if same
                       else f", DIFFERS from the archive's {src}/merged")
            if c3:
                old = (A / "build" / "merged" / fam / "results.jsonl").read_bytes()
                prefix = mine.read_bytes()[:len(old)] == old
                ok &= prefix
                detail += (", the build's rows first byte for byte" if prefix
                           else ", does NOT start with the build's rows")
            vbad = []
            for T in TARGETS[fam]:
                v = A / src / "verified" / f"{fam}_{T}" / "results.jsonl"
                if count_ids(v) != ids:
                    vbad.append(T)
            ok &= not vbad
            detail += (f"; per solver id equal to each verified copy ({', '.join(TARGETS[fam])})" if not vbad
                       else f"; per-solver-id counts differ from verified {vbad}")
        report(ok, f"merged/{name}", detail)


def check_bytes(name, pairs):
    bad = [str(a) for a, b in pairs if not (Path(b).is_file() and sha256(a) == sha256(b))]
    report(not bad, name, f"{len(pairs)} files" + (f"; differ: {bad[:3]}" if bad else ""))


def same_tree(name, mine, theirs):
    fa, fb = files_under(mine), files_under(theirs)
    if fa != fb:
        report(False, name, f"file lists differ: {sorted(set(fa) ^ set(fb))[:3]}")
        return
    check_bytes(name, [(Path(mine) / r, Path(theirs) / r) for r in fa])


def check_figures_tables(A, build, c3build):
    for src, c3src, label, c3label in ((A / "build" if A else None, A / "build_cpo3" if A else None,
                                        "the archive's build/", "the archive's build_cpo3/"),
                                       (build, c3build, "the build directory's ", "the cpo3 stage's ")):
        if src is None and c3src is None:
            report(None, f"figures and tables/build against {label} and {c3label}", "not given")
            continue
        for mine, theirs in FIG_SETS.items():
            base, lab = (c3src, c3label) if mine in FIG_FROM_CPO3 else (src, label)
            if base is None:
                report(None, f"figures/{mine} against {lab}", "not given")
                continue
            same_tree(f"figures/{mine} byte-equal to {lab}{theirs}", FOLDER / "figures" / mine, base / theirs)
        if src is not None:
            check_bytes(f"tables/build/summary.csv byte-equal to {label}summary.csv",
                        [(FOLDER / "tables/build/summary.csv", src / "summary.csv")])
    if A and build:
        same_tree("the archive's build/ byte-equal to the build directory", A / "build", build)
    if A and c3build:
        same_tree("the archive's build_cpo3/ byte-equal to the cpo3 stage directory", A / "build_cpo3", c3build)


def page_tables(path):
    """({file name: list-table} of a page, None) or (None, the reason it cannot be read)."""
    try:
        return rst_tables.tables_by_name(Path(path).read_text(encoding="utf-8")), None
    except (OSError, ValueError) as e:
        return None, str(e)


def check_docs_tables(A, docs, site):
    """tables/docs: the page's list-tables, one file each, as they are on the page; the data tables as fill.py wrote
    them; fill.py's log of every number it wrote."""
    d = FOLDER / "tables" / "docs"
    names = files_under(d)
    rst = {r: (d / r).read_text(encoding="utf-8") for r in names if r.endswith(".rst")}
    report(sorted(names) == sorted(rst_tables.FILES + ["fill_log.json"]),
           "tables/docs holds one file per list-table of the documentation's benchmarks page and fill_log.json",
           f"{len(names)} files" + ("" if sorted(names) == sorted(rst_tables.FILES + ["fill_log.json"])
                                   else f"; have {names}"))
    for page, label in ((site / "benchmarks" / "index.rst" if site else None, "--docs-site's benchmarks/index.rst"),
                        (A / "docs_tables" / "page" / "benchmarks_index.rst" if A else None,
                         "the archive's docs_tables/page/benchmarks_index.rst")):
        if page is None:
            report(None, f"tables/docs against the list-tables of {label}", "not given")
            continue
        tables, err = page_tables(page)
        bad = [err] if err else [n for n in sorted(set(tables) | set(rst)) if tables.get(n) != rst.get(n)]
        report(not bad, f"tables/docs/*.rst equal the list-tables of {label}, byte for byte, one file per table",
               (f"{len(tables)} tables" if tables else "") + (f"; differ: {bad[:3]}" if bad else ""))
    for out, label in ((docs, "--docs"), (A / "docs_tables" / "fill_out" if A else None,
                                          "the archive's docs_tables/fill_out/")):
        if out is None:
            report(None, f"tables/docs against fill.py's output in {label}", "not given")
            continue
        tables, err = page_tables(out / "benchmarks_index.rst")
        bad = [err] if err else [n for n in rst_tables.DATA_FILES if tables.get(n) != rst.get(n)]
        report(not bad, f"tables/docs: the {len(rst_tables.DATA_FILES)} data tables (all but solvers.rst, edited on "
               f"the page by hand) equal those of fill.py's benchmarks_index.rst in {label}",
               f"{len(rst_tables.DATA_FILES)} tables" + (f"; differ: {bad[:3]}" if bad else ""))
        check_bytes(f"tables/docs/fill_log.json byte-equal to fill.py's in {label}",
                    [(d / "fill_log.json", out / "fill_log.json")])


def infer_home(texts):
    found = set()
    for t in texts:
        found.update(re.findall(r"(/(?:Users|home)/[^/\s\"']+/)", t))
    return found.pop() if len(found) == 1 else None


def check_redacted(A, home):
    lines = redacted_tsv()
    red = redacted_members(A)
    name = ("no archive: line of MANIFEST.md's sha256 block and no original of records/REDACTED.tsv is a file the "
            "redaction changed (REDACTED.md)")
    if red is None:
        report(True, name, "no REDACTED.md: an unredacted tree, no file was changed")
    else:
        refs = {ref[len("archive:"):] for _, ref in (sha256_block() or []) if ref.startswith("archive:")}
        tsv = {a for _, a, _ in lines}
        over = sorted((refs | tsv) & red)
        report(bool(red) and not over, name, f"{len(red)} changed files in REDACTED.md, {len(refs)} archive: lines, "
               f"{len(tsv)} originals, {len(over)} overlaps" + (f": {over[:3]}" if over else ""))
    origs = {a: (A / a).read_text(encoding="utf-8") for _, a, _ in lines}
    H = (home.rstrip("/") + "/") if home else infer_home(origs.values())
    if H is None:
        report(False, "records/REDACTED.tsv", "could not tell the build machine's home directory; pass --home")
        return
    a3 = json.loads((A / "build_cpo3/assembly_cpo3.json").read_text(encoding="utf-8"))
    stage, root = a3["out_dir"], a3["cpo3_root"]
    rules = [(stage + "/", "build_cpo3/"), (stage + '"', 'build_cpo3"'),
             (root + "/results_verified/", "verified_shards/"),
             (root + "/results/", "raw_shards/"),
             (H + "scs33_tools/profiles_340f/work/", "build/"),
             (H + "scs33_tools/rerun_d60/merge/scs_merge/roots/", "scs_roots/"),
             (H + "scs33_tools/baseline_340f/results_verified/", "verified_shards/"),
             (H + "scs33_tools/baseline_340f/results/", "raw_shards/"),
             (H + "scs33_tools/rerun_d60/kit_scs/results/", "raw_shards/"),
             (H, "<home>/"), ("~" + "/", "<home>/")]
    bad = []
    for f, a, h in lines:
        t = origs[a]
        if hashlib.sha256(t.encode("utf-8")).hexdigest() != h or sha256(A / a) != h:
            bad.append(f"{f} (original sha256)")
            continue
        for old, new in rules:
            t = t.replace(old, new)
        if t != (FOLDER / f).read_text(encoding="utf-8"):
            bad.append(f)
    report(not bad, "each file of records/REDACTED.tsv equals its archive original with the path substitutions",
           f"{len(lines)} files" + (f"; differ: {bad[:3]}" if bad else ""))


def check_sources(A, asm):
    bad, n = [], 0
    for key in ("baseline_sources", "bl_cert_sources", "scs_sources"):
        for s in asm[key]:
            n += 1
            p = A / s["results_jsonl"]
            if not p.is_file() or sha256(p) != s["sha256"]:
                bad.append(s["results_jsonl"])
            if "manifest_sha256" in s:
                m = A / (s.get("manifest_json") or str(Path(s["results_jsonl"]).parent / "manifest.json"))
                if not m.is_file() or sha256(m) != s["manifest_sha256"]:
                    bad.append(str(m))
    report(not bad, "every source of assembly.json is in the archive with its recorded sha256",
           f"{n} sources" + (f"; bad: {bad[:3]}" if bad else ""))
    runs, miss = 0, []
    for name in FAMILIES:
        man = json.loads((FOLDER / "merged" / name / "manifest.json").read_text(encoding="utf-8"))
        for s in man["derived"]["sources"]:
            runs += 1
            if not (A / s["run_dir"]).is_dir():
                miss.append(s["run_dir"])
    report(not miss, "every source run of merged/*/manifest.json is a directory of the archive",
           f"{runs} sources" + (f"; missing: {miss[:3]}" if miss else ""))
    wrong = []
    for s in asm["scs_sources"]:
        if not s["solver_id"].startswith("scs333_"):
            continue
        want = "scs340g_afb60b25_v333" if s["family"] in BOX else "scs340f_v333"
        if s["campaign"] != want or f"/{want}/" not in s["results_jsonl"]:
            wrong.append(s["shard"])
    report(not wrong, "SCS 3.4.0 rows: afb60b25 (scs340g_afb60b25_v333) on qp, lp, Mittelmann and Netlib infeasible, "
           "9e403685 (scs340f_v333) on sdp and SDPLIB infeasible", f"{len(wrong)} sources elsewhere")
    copies, cbad = 0, []
    for s in asm["bl_cert_sources"]:
        if "_dflt" not in s["shard"]:
            continue
        copies += 1
        p = A / "verified_shards" / "scs340f_bl" / s["supersedes"] / f"manifest_{s['shard']}.json"
        if not p.is_file() or sha256(p) != s["manifest_sha256"]:
            cbad.append(str(p))
    report(copies == 13 and not cbad, "the 13 manifest_<bl_dflt_cvxopt shard>.json copies equal their shards' manifests",
           f"{copies} copies" + (f"; bad: {cbad[:3]}" if cbad else ""))


def check_launch_specs(A, asm):
    """configs/scs340f_bl/ holds the spec of every baseline launch (and the archive the same specs, as run)."""
    want = sorted(f"spec_{l}.json" for l in list(asm["launches"]) + BL_REPLACING)
    have = sorted(p.name for p in (FOLDER / "configs" / "scs340f_bl").glob("spec_*.json"))
    bad = [] if have == want and len(set(want)) == BL_SPECS else [f"folder {sorted(set(have) ^ set(want))}"]
    detail = f"{len(have)} specs ({len(asm['launches'])} launches of assembly.json + {len(BL_REPLACING)} replacing)"
    if A:
        arch = sorted(p.name for p in (A / "campaign_configs" / "scs340f_bl").glob("spec_*.json"))
        if arch != want:
            bad.append(f"archive {sorted(set(arch) ^ set(want))}")
        tsv = {f: a for f, a, _ in redacted_tsv()}
        for n in want:
            f, a = FOLDER / "configs" / "scs340f_bl" / n, A / "campaign_configs" / "scs340f_bl" / n
            if not (f.is_file() and a.is_file()):
                continue
            if f.read_bytes() != a.read_bytes() and tsv.get(f"configs/scs340f_bl/{n}") != f"campaign_configs/scs340f_bl/{n}":
                bad.append(f"{n} differs from the archive's")
        detail += ", each equal to the archive's (directly or through records/REDACTED.tsv)"
    report(not bad, f"configs/scs340f_bl: the specs of the {BL_SPECS} baseline launches, exactly", detail
           + (f"; bad: {bad[:3]}" if bad else ""))


def check_baseline_tool_versions(A):
    """campaign_tools/baseline/before_restart/ and before_d77/: the older launch tools, as run."""
    red = redacted_members(A)
    bad, same, listed = [], 0, 0
    for sub, pins in BL_TOOL_PINS.items():
        d = A / "campaign_tools" / "baseline" / sub
        have = files_under(d) if d.is_dir() else []
        if have != sorted(pins):
            bad.append(f"{sub}/ holds {have}")
        for name, want in pins.items():
            rel = f"campaign_tools/baseline/{sub}/{name}"
            if not (A / rel).is_file():
                continue
            if sha256(A / rel) == want:
                same += 1
            elif red is not None and rel in red:
                listed += 1
            else:
                bad.append(rel)
    report(not bad, "campaign_tools/baseline/before_restart/ and before_d77/ hold exactly the older baseline launch "
           "tools, each with its recorded sha256 (in a redacted copy: or listed in REDACTED.md)",
           f"{same} equal to their sha256, {listed} listed in REDACTED.md" + (f"; bad: {bad[:3]}" if bad else ""))


def check_records(A):
    bad, n = [], 0
    for line in (FOLDER / "records/rerun_shards.tsv").read_text(encoding="utf-8").splitlines():
        c = line.split("\t")
        if line.startswith("#") or c[0] == "part":
            continue
        n += 1
        for fn, h in zip(("results.jsonl", "manifest.json", "host.txt"), c[5:8]):
            p = A / c[4] / fn
            if (h == "-" and p.exists()) or (h != "-" and (not p.is_file() or sha256(p) != h)):
                bad.append(f"{c[2]}/{fn}")
    report(not bad and n == 43, "records/rerun_shards.tsv: every re-run shard's files in the archive with their sha256",
           f"{n} shards" + (f"; bad: {bad[:3]}" if bad else ""))
    bad, n, lines = [], 0, {}
    for line in (FOLDER / "records/d36b_rows.tsv").read_text(encoding="utf-8").splitlines():
        c = line.split("\t")
        if line.startswith("#") or c[0] == "shard":
            continue
        n += 1
        if c[0] not in lines:
            with open(A / "raw_shards" / "scs340f_bl" / c[0] / "results.jsonl", "rb") as f:
                lines[c[0]] = {}
                for raw in f.read().splitlines():
                    r = json.loads(raw)
                    lines[c[0]][(r["dataset"], str(r["problem"]), r["solver_id"])] = hashlib.sha256(raw).hexdigest()
        if lines[c[0]].get((c[1], c[2], c[3])) != c[6]:
            bad.append(f"{c[0]} {c[2]}")
    report(not bad and n == 138, "records/d36b_rows.tsv: every line sha256 matches its row in the archive's raw shard",
           f"{n} rows" + (f"; bad: {bad[:3]}" if bad else ""))


def check_archive_sums(A):
    want = {}
    for line in (A / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        h, p = line.split("  ", 1)
        want[p] = h
    have = [p for p in files_under(A) if p != "SHA256SUMS"]
    bad = sorted(set(have) ^ set(want)) + [p for p in have if p in want and sha256(A / p) != want[p]]
    report(not bad, "the archive's SHA256SUMS lists every archive file with its sha256",
           f"{len(want)} entries" + (f"; bad: {bad[:3]}" if bad else ""))
    t = [text_of(A / "modal_logs" / r) or "" for r in files_under(A / "modal_logs")]
    ws = {w for x in t for w in WORKSPACE.findall(x)}
    report(ws <= {"<workspace>"}, "the archive's Modal logs name no Modal workspace", f"{len(t)} logs")


def check_per_problem(A):
    with tempfile.TemporaryDirectory() as tmp:
        out = subprocess.run([sys.executable, "-I", "-B", str(FOLDER / "tools/make_per_problem.py"), str(A / "build"),
                              tmp, "--cpo3", str(A / "build_cpo3")], capture_output=True, text=True)
        if out.returncode != 0:
            report(False, "per_problem/ regenerated from the archive's build/ and build_cpo3/", out.stderr.strip()[-200:])
            return
        same_tree("per_problem/ equal to make_per_problem.py run on the archive's build/ and build_cpo3/",
                  FOLDER / "per_problem", tmp)


def check_cudss(A):
    out = subprocess.run([sys.executable, "-I", "-B", str(FOLDER / "evidence/cudss_hosts/cudss_hosts.py"),
                          str(A / "scs_roots")], capture_output=True, text=True)
    same = out.returncode == 0 and out.stdout == (FOLDER / "evidence/cudss_hosts/cudss_hosts.txt").read_text(encoding="utf-8")
    report(same, "evidence/cudss_hosts/cudss_hosts.txt equals cudss_hosts.py run on the archive's scs_roots/")


def csv_rows(p):
    import csv
    with open(p, newline="", encoding="utf-8") as f:
        return [json.dumps(r, sort_keys=True) for r in csv.DictReader(f)]


def last_container_end(A):
    """(latest end time, number of end lines) over the `=== container end` lines of the archive's host.txt files."""
    last, n = None, 0
    for p in A.glob("raw_shards/*/*/host.txt"):
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("=== container end "):
                n += 1
                t = line.split()[3]
                last = t if last is None else max(last, t)
    return last, n


def check_cpo3(asm3, partial, A):
    """cpo3's parts of the folder (the campaign dates read the archive's host.txt files when it is given)."""
    report(asm3.get("cpo3_root") == C3_ROOT, "cpo3: the stage read the campaign's cpo3 tooling directory "
           "(tables/cpo3/assembly_cpo3.json cpo3_root)", f"{asm3.get('cpo3_root')}, want {C3_ROOT}")
    left = {k: v for k, v in asm3["launches"].items() if v != "included"}
    complete = not asm3["partial"] and not left and sorted(asm3["launches"]) == sorted(C3_LAUNCHES)
    if complete:
        report(True, "cpo3: all five launches in the stage (tables/cpo3/assembly_cpo3.json)", ", ".join(C3_LAUNCHES))
    else:
        report(None if partial else False, "cpo3: all five launches in the stage (tables/cpo3/assembly_cpo3.json)",
               "PARTIAL test build, left out: " + "; ".join(f"{k} ({v})" for k, v in left.items()))
    included = {s["family"] for s in asm3["sources"]}
    bad, n = [], 0
    added, want_added = [], sorted((a["family"], a["dataset"], str(a["problem"]), a["solver_id"])
                                   for a in asm3["added_rows"])
    added_bad = [f"assembly_cpo3.json added_rows {a['problem']} {a['solver_id']}: error {str(a.get('error'))[:50]!r}"
                 for a in asm3["added_rows"] if a.get("error") != OOM_ERROR.format(
                     shard=f"{a['family']}_{a['dataset']}_{a['solver_id']}_solo_{a['problem']}")]
    oom = sorted((s["family"], s["out_of_memory"], s["solver_id"]) for s in asm3["sources"] if s.get("out_of_memory"))
    for name, fam in FAMILIES.items():
        per = collections.defaultdict(set)
        for r in rows(FOLDER / "merged" / name / "results.jsonl"):
            sid = r["solver_id"]
            if not sid.startswith("cpo3_"):
                continue
            n += 1
            per[sid].add((r["dataset"], str(r["problem"])))
            if (r.get("metadata") or {}).get("added_by") == C3_ADDED_BY:
                added.append((fam, r["dataset"], str(r["problem"]), sid))
                shard = f"{fam}_{r['dataset']}_{sid}_solo_{r['problem']}"
                if r["status"] != "worker_error" or r.get("error") != OOM_ERROR.format(shard=shard):
                    added_bad.append(f"{name}/{r['problem']} {sid}: added row {r['status']}, error "
                                     f"{str(r.get('error'))[:50]!r}")
            md = r.get("metadata") or {}
            rt = md.get("runtime")
            if rt is not None and ((rt.get("solver_package_vcs") or {}).get("cpo3") or {}).get("commit_id") != CPO3_REF:
                bad.append(f"{name}/{r['problem']} {sid}: cpo3 commit")
            thr = (r.get("info") or {}).get("threads")
            if (thr is None and r["status"] not in ("worker_error", "time_limit")) or (thr is not None and thr != 1):
                bad.append(f"{name}/{r['problem']} {sid}: threads {thr}")
        if fam not in C3_FAMILIES or fam not in included:
            if per:
                bad.append(f"{name}: cpo3 rows {sorted(per)}")
            continue
        want = C3_SERIES[fam] if complete else sorted(per)
        if sorted(per) != want or any(len(v) != NPROB[fam] for v in per.values()):
            bad.append(f"{name}: cpo3 series {({k: len(v) for k, v in per.items()})}")
    report(not bad, "cpo3 rows of merged/: one row per problem in each cpo3 series (cpo3_1e-4 and cpo3_1e-6; Netlib "
           "infeasible also cpo3_1e-8), none on sdp or infsdp, cpo3 commit 3d20e201 on every row that recorded its "
           "runtime, cpo3 threads 1 on every row it returned", f"{n} rows" + (f"; bad: {bad[:3]}" if bad else ""))
    report(sorted(added) == want_added and [(f, p, s) for f, _, p, s in want_added] == oom and not added_bad,
           "cpo3's added failure rows (worker_error, with build_cpo3.py's out-of-memory text naming their shard, in "
           "merged/ and in tables/cpo3/assembly_cpo3.json) are exactly the one-problem shards with no row "
           "(assembly_cpo3.json added_rows and sources)",
           f"{len(added)} rows" + (f": {', '.join(f'{p} {s}' for _, _, p, s in sorted(added))}" if added else "")
           + ("" if sorted(added) == want_added else f"; assembly lists {want_added}")
           + ("" if [(f, p, s) for f, _, p, s in want_added] == oom else f"; out-of-memory sources {oom}")
           + (f"; bad: {added_bad[:2]}" if added_bad else ""))
    hits = []
    for sub in ("figures/docs", "tables/docs"):
        for rel in files_under(FOLDER / sub):
            t = text_of(FOLDER / sub / rel)
            if t is not None and "cpo3" in t.lower():
                hits.append(f"{sub}/{rel}")
    nfiles = sum(len(files_under(FOLDER / s)) for s in ("figures/docs", "tables/docs"))
    ntext = sum(text_of(FOLDER / s / r) is not None for s in ("figures/docs", "tables/docs")
                for r in files_under(FOLDER / s))
    report(not hits, "cpo3 is in no text file of figures/docs or tables/docs (the SCS documentation's; their PNGs: "
           "the figures/docs byte comparisons and --docs-site)", f"{ntext} text files of {nfiles}"
           + (f"; found in {hits[:3]}" if hits else ""))
    blocks = make_readme_tables.blocks(FOLDER)
    have = {k for k, v in blocks.items() if "\n| cpo3 |" in v}
    want = {"qp": "qp", "lp": "lp", "mittelmann": "lpbig", "infeas": "infeas"}
    want = {k for k, f in want.items() if f in included}
    report(have == want, "README tables: a cpo3 row in the QP, LP, Mittelmann and Netlib-infeasible tables, none in "
           "the SDP, SDPLIB-infeasible and per-tolerance tables", f"cpo3 rows in {sorted(have)}")
    if A:
        last, n_end = last_container_end(A)
        want = last[:10] if last else None
        src = f"the latest of {n_end} container ends in the archive's raw_shards/*/*/host.txt, {last}"
    else:
        want, src = LAST_END_DATE, "no --archive: the date recorded in tools/check_folder.py"
    m = re.search(r"run on Modal from 2026-12-01 to (\d{4}-\d\d-\d\d)", (FOLDER / "README.md").read_text(encoding="utf-8"))
    m2 = re.search(r"(?m)^Run 2026-12-01 to (\d{4}-\d\d-\d\d) ", (FOLDER / "MANIFEST.md").read_text(encoding="utf-8"))
    got = (m.group(1) if m else None, m2.group(1) if m2 else None)
    report(want is not None and got == (want, want), "README.md's and MANIFEST.md's campaign dates end on the last "
           "container's end date", f"README {got[0]}, MANIFEST {got[1]}, want {want} ({src})")
    bad, n, seen = [], 0, collections.defaultdict(set)
    for mine in sorted(FIG_FROM_CPO3):
        for p in sorted((FOLDER / "figures" / mine).glob("*/geomean_summary.csv")):
            with open(p, newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    if not r["solver_id"].startswith("cpo3_"):
                        continue
                    n += 1
                    key = (r["family"], r["tol"])
                    seen[mine].add(key)
                    if (key not in CPO3_DRAW or r["solver_id"] != f"cpo3_{r['tol']}"
                            or r.get("source_run") != CPO3_DRAW[key].rsplit("_", 1)[1]):
                        bad.append(f"{mine}/{p.parent.name} {r['family']} {r['subset']} {r['solver_id']}: source_run "
                                   f"{r.get('source_run')}")
    for mine in sorted(FIG_FROM_CPO3):
        want_keys = {k for k in CPO3_DRAW if k[0] in included and (mine != "lp354" or k[0] == "lp")}
        if seen[mine] != want_keys:
            bad.append(f"{mine}: cpo3 drawn on {sorted(seen[mine])}, want {sorted(want_keys)}")
    report(not bad, "figures/all, cpu and lp354: every cpo3 row of geomean_summary.csv shows the run build_cpo3.py "
           "draws (cpo3_1e-6 on qp, lp and lpbig at every target, cpo3's run at the target on infeas; source_run), on "
           "every plot of the families cpo3 ran and on no other", f"{n} cpo3 rows" + (f"; bad: {bad[:3]}" if bad else ""))
    bad = []
    for y in sorted((FOLDER / "configs" / "scs340_cpo3").glob("*.yaml")):
        txt = y.read_text(encoding="utf-8")
        tag = re.search(r"(?m)^- id: cpo3_(1e-\d)$", txt)
        if not tag:
            bad.append(y.name)
            continue
        tg = float(tag.group(1))
        got = dict(re.findall(r"(?m)^    (tol_\w+|max_iters|threads|time_limit): (\S+)$", txt))
        want = {"tol_feas": tg, "tol_gap_abs": tg, "tol_gap_rel": tg, "tol_infeas_abs": tg, "tol_infeas_rel": 1e-8,
                "max_iters": 200.0, "threads": 1.0}
        if any(float(got.get(k, "nan")) != v for k, v in want.items()) or float(got.get("time_limit", 0)) not in (300.0, 1800.0):
            bad.append(f"{y.name} {got}")
    report(not bad and len(list((FOLDER / "configs" / "scs340_cpo3").glob("*.yaml"))) == 45,
           "configs/scs340_cpo3: 45 shard configs, cpo3 at the tag (tol_feas, tol_gap_abs, tol_gap_rel, "
           "tol_infeas_abs), tol_infeas_rel 1e-8, max_iters 200, threads 1", f"bad: {bad[:2]}" if bad else "")
    mt = (FOLDER / "MANIFEST.md").read_text(encoding="utf-8")
    m = re.search(r"With cpo3's rows \(one per\s+problem and run\): qp ([\d,]+), lp ([\d,]+), Mittelmann ([\d,]+), "
                  r"infeas ([\d,]+)", mt)
    want = [asm3["counts"]["merged_rows"][f] for f in ("qp", "lp", "lpbig", "infeas")]
    got = [int(x.replace(",", "")) for x in m.groups()] if m else None
    report(got == want, "MANIFEST.md's merged row counts with cpo3 equal tables/cpo3/assembly_cpo3.json's "
           "(counts.merged_rows of qp, lp, lpbig, infeas)", f"MANIFEST {got}, assembly {want}")
    tsv = (FOLDER / "evidence/cpo3_threads/rows.tsv").read_text(encoding="utf-8")
    r_g = dict(re.findall(r"(?m)^# (cpo3_cpu\w*): \d+ decision problems .*?ratio \(1 thread / 4 threads\) ([\d.]+);",
                          tsv))
    d = re.search(r"(?m)^# weighted ratio D = ([\d.]+) ", tsv)
    want = (f"{float(r_g['cpo3_cpu_small']):.2f}", f"{float(r_g['cpo3_cpu']):.2f}", f"{float(d.group(1)):.2f}") \
        if d and len(r_g) == 2 else None
    m = re.search(r"1 thread took ([\d.]+) and ([\d.]+) of the 4-thread time on the two container sizes' problems "
                  r"\(time-weighted; ([\d.]+) combined\)", (FOLDER / "README.md").read_text(encoding="utf-8"))
    report(m is not None and m.groups() == want, "README.md's cpo3 thread figures equal evidence/cpo3_threads/rows.tsv's "
           "(small, big, combined; 2 places)", f"README {m.groups() if m else None}, rows.tsv {want}")


def check_cpo3_archive(A, asm3):
    """cpo3's parts against the archive: the stage built on this build, its sources, records and evidence."""
    bad = [f for f, m in asm3["merged"].items()
           if m["build_merged_sha256"] != sha256(A / "build" / "merged" / f / "results.jsonl")]
    for name in sorted(asm3["verified"]):
        old = (A / "build" / "verified" / name / "results.jsonl").read_bytes()
        if (A / "build_cpo3" / "verified" / name / "results.jsonl").read_bytes()[:len(old)] != old:
            bad.append(f"verified/{name}")
    report(not bad, "the archive's build_cpo3/ is built on its build/: the build's merged rows it read, and the build's "
           "verified rows first, byte for byte, in each of its verified copies",
           f"{len(asm3['merged'])} merged, {len(asm3['verified'])} verified copies" + (f"; bad: {bad}" if bad else ""))
    bad, n = [], 0
    for s in asm3["sources"]:
        if "host.txt" not in s.get("sha256", {}):
            bad.append(f"{s['shard']}: no host.txt recorded")
        for f, h in s.get("sha256", {}).items():
            n += 1
            p = A / "raw_shards" / "scs340_cpo3" / s["shard"] / f
            if not p.is_file() or sha256(p) != h:
                bad.append(f"{s['shard']}/{f}")
        if not s["rows"]:                                  # out of memory: no row, so no per-shard verified copy
            if (A / "verified_shards" / "scs340_cpo3" / s["shard"]).exists():
                bad.append(f"verified {s['shard']} (a shard with no row)")
            continue
        v = A / "verified_shards" / "scs340_cpo3" / s["shard"] / "results.jsonl"
        if not v.is_file() or sha256(v) != s["verified_results_sha256"]:
            bad.append(f"verified {s['shard']}")
    report(not bad, "every cpo3 source of assembly_cpo3.json is in the archive (raw_shards/ and verified_shards/ "
           "scs340_cpo3) with its recorded sha256", f"{len(asm3['sources'])} shards, {n} raw files"
           + (f"; bad: {bad[:3]}" if bad else ""))
    rec = (FOLDER / "records/cpo3_shards.tsv").read_text(encoding="utf-8")
    report(rec == cpo3_records.shards_tsv(A) and (A / "records/cpo3_shards.tsv").read_text(encoding="utf-8") == rec,
           "records/cpo3_shards.tsv equals cpo3_records.py run on the archive (and the archive's copy)")
    cols = [ln.split("\t") for ln in rec.splitlines() if ln and not ln.startswith("#") and not ln.startswith("launch\t")]
    head = cpo3_records.HEAD
    odd = [c[1] for c in cols if c[head.index("hosts")] != "25/1" or c[head.index("threads")] != "4"
           or int(c[head.index("containers")]) < 1]
    exits = collections.Counter(e for c in cols for e in c[head.index("exits")].split(","))
    report(not odd, "every cpo3 shard has container blocks, each on host type 25/1 with 4 threads "
           "(records/cpo3_shards.tsv; the shards with no row too)",
           f"{sum(int(c[head.index('containers')]) for c in cols)} blocks in {len(cols)} "
           f"shards; exit statuses (per shard, distinct) {dict(sorted(exits.items()))}"
           + (f"; other: {odd[:3]}" if odd else ""))
    no_exit0 = [c[1] for c in cols if c[head.index("rows")] != "0" and "0" not in c[head.index("exits")].split(",")]
    empty = sorted(c[1] for c in cols if c[head.index("rows")] == "0")
    want_empty = sorted(s["shard"] for s in asm3["sources"] if s.get("out_of_memory"))
    report(not no_exit0 and empty == want_empty, "every cpo3 shard with rows has a container that ended with exit 0; "
           "the shards with no row are the out-of-memory ones of assembly_cpo3.json",
           f"{len(cols) - len(empty)} shards with rows, {len(empty)} without" + (f" ({', '.join(empty)})" if empty else "")
           + (f"; no exit 0: {no_exit0[:3]}" if no_exit0 else "") + ("" if empty == want_empty else
                                                                     f"; assembly lists {want_empty}"))
    ev = FOLDER / "evidence"
    same = ((ev / "cpo3_threads/rows.tsv").read_text(encoding="utf-8") == cpo3_records.threads_tsv(A)
            and sha256(ev / "cpo3_threads/thr_compare.json") == sha256(A / "evidence/cpo3_threads/thr_compare.json")
            and sha256(ev / "cpo3_smoke/verify_summary_c3_smoke.json")
            == sha256(A / "verified_shards/scs340_cpo3_smoke/verify_summary_c3_smoke.json"))
    report(same, "evidence/cpo3_threads/ and evidence/cpo3_smoke/ equal to the archive's (rows.tsv written again from "
           "its verified_shards/scs340_cpo3_thr/)")
    bad, n = [], 0
    for mine in sorted(FIG_FROM_CPO3):
        for d in sorted(p for p in (A / "build" / FIG_SETS[mine]).iterdir() if p.is_dir()):
            for f in ("geomean_summary.csv", "verification_summary.csv"):
                n += 1
                a = [r for r in csv_rows(FOLDER / "figures" / mine / d.name / f) if '"solver_id": "cpo3_' not in r]
                if sorted(a) != sorted(csv_rows(d / f)):
                    bad.append(f"{mine}/{d.name}/{f}")
    report(not bad, "figures/all, cpu and lp354: every row of geomean_summary.csv and verification_summary.csv that is "
           "not cpo3's equals the archive's build/ (adding cpo3 changed no other number)",
           f"{n} files" + (f"; differ: {bad[:3]}" if bad else ""))
    included = {s["family"] for s in asm3["sources"]}
    want = sorted(f"{f}_{t}" for f, t in CPO3_DRAW if f in included)
    have = sorted(p.name for p in (A / "build_cpo3" / "figin").iterdir() if p.is_dir()) \
        if (A / "build_cpo3" / "figin").is_dir() else []
    bad = [] if have == want else [f"figin directories {have}"]
    for (fam, T), series in sorted(CPO3_DRAW.items()):
        if fam not in included:
            continue
        name = f"{fam}_{T}"
        old = (A / "build" / "figin" / name / "results.jsonl").read_bytes()
        mine = A / "build_cpo3" / "figin" / name / "results.jsonl"
        data = mine.read_bytes() if mine.is_file() else b""
        if data[:len(old)] != old:
            bad.append(f"{name}: does not start with the build's figure input")
            continue
        rest = [json.loads(line) for line in data[len(old):].splitlines() if line.strip()]
        nprob = asm3["families"][fam]["problems"]
        probs = {(r.get("dataset"), str(r.get("problem"))) for r in rest}
        if any(r.get("solver_id") != series for r in rest) or len(rest) != nprob or len(probs) != nprob:
            bad.append(f"{name}: after the build's rows {len(rest)} rows of "
                       f"{sorted({r.get('solver_id') for r in rest})} for {len(probs)} problems, want {series} x {nprob}")
    report(not bad, "the archive's build_cpo3/figin/: each figure input is the build's (build/figin/), byte for byte, "
           "followed by one row per problem of the cpo3 series the figure shows (cpo3_1e-6 on qp, lp and lpbig, "
           "cpo3_<target> on infeas)", f"{len(want)} figure inputs" + (f"; bad: {bad[:3]}" if bad else ""))


def check_docs_site(site):
    """The SCS documentation's figures and tables are this folder's figures/docs and tables/docs files, as they are."""
    if site is None:
        report(None, "the SCS documentation's figures and tables against figures/docs and tables/docs", "no --docs-site")
        return
    by_hash = collections.defaultdict(list)
    for rel in files_under(FOLDER / "figures" / "docs"):
        if rel.endswith(".png"):
            by_hash[sha256(FOLDER / "figures" / "docs" / rel)].append(rel)
    pngs = sorted((site / "files" / "bench").glob("*.png"))
    miss = [p.name for p in pngs if sha256(p) not in by_hash]
    page = (site / "benchmarks" / "index.rst").read_text(encoding="utf-8")
    rst = [r for r in files_under(FOLDER / "tables" / "docs") if r.endswith(".rst")]
    absent = [r for r in rst if (FOLDER / "tables" / "docs" / r).read_text(encoding="utf-8").strip() not in page]
    named = "cpo3" in page.lower()
    report(bool(pngs) and not miss and bool(rst) and not absent and not named,
           "the SCS documentation's figures (files/bench/*.png) are figures/docs files byte for byte, its benchmarks "
           "page holds every table of tables/docs as is, and the page does not name cpo3",
           f"{len(pngs)} figures, {len(rst)} tables" + (f"; figures not in figures/docs: {miss}" if miss else "")
           + (f"; tables not on the page: {absent}" if absent else "") + ("; cpo3 on the page" if named else ""))
    pinned = [h for h, ref in (sha256_block() or []) if ref == DOCS_PAGE_REF]
    have = sha256(site / "benchmarks" / "index.rst")
    report(pinned == [have], f"the SCS documentation's benchmarks/index.rst has the sha256 of MANIFEST.md's line "
           f"{DOCS_PAGE_REF}", f"page {have[:12]}, MANIFEST {[h[:12] for h in pinned]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive")
    ap.add_argument("--tarball")
    ap.add_argument("--build")
    ap.add_argument("--docs")
    ap.add_argument("--harness-repo")
    ap.add_argument("--home")
    ap.add_argument("--cpo3-build")
    ap.add_argument("--docs-site")
    ap.add_argument("--partial", action="store_true")
    args = ap.parse_args()
    A = Path(args.archive) if args.archive else None
    build = Path(args.build) if args.build else None
    docs = Path(args.docs) if args.docs else None
    asm = json.loads((FOLDER / "tables/build/assembly.json").read_text(encoding="utf-8"))
    print("# tools/check_folder.py on scs340_2026-12" + (" with the release archive" if A else "")
          + (" and the build directory" if build else ""))
    check_sums()
    check_manifest(args)
    check_links()
    check_no_home()
    check_readme()
    asm3 = json.loads((FOLDER / "tables/cpo3/assembly_cpo3.json").read_text(encoding="utf-8"))
    check_cpo3(asm3, args.partial, A)
    check_merged(A, asm, asm3)
    check_launch_specs(A, asm)
    check_figures_tables(A, build, Path(args.cpo3_build) if args.cpo3_build else None)
    site = Path(args.docs_site) if args.docs_site else None
    check_docs_tables(A, docs, site)
    check_docs_site(site)
    if A:
        check_redacted(A, args.home)
        check_sources(A, asm)
        check_baseline_tool_versions(A)
        check_records(A)
        check_per_problem(A)
        check_cpo3_archive(A, asm3)
        check_cudss(A)
        check_archive_sums(A)
    else:
        report(None, "checks against the release archive", "no --archive")
    nf = sum(r is False for r in results)
    print(f"# {sum(r is True for r in results)} passed, {nf} failed, {sum(r is None for r in results)} skipped")
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
