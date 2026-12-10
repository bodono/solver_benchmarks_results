#!/usr/bin/env python3
"""Check this folder against itself, the release archive and (optionally) the build it came from.

Usage: python3 -I -B tools/check_folder.py [--archive DIR] [--tarball FILE] [--build DIR] [--docs DIR]
                                           [--harness-repo DIR] [--home PATH] > CHECKS.txt

  --archive       the unpacked archive's top directory (scs340_campaign_2026-12); without it the checks that need
                  the archive are reported as skipped
  --tarball       the release asset, for its sha256 in MANIFEST.md
  --build         the build directory on the build machine, compared byte for byte with the archive's build/
  --docs          the directory of the documentation's tables on the build machine, compared with tables/docs/
  --harness-repo  a clone of bodono/solver_benchmarks, for the `git:<commit>:<path>` lines of MANIFEST.md
  --home          the build machine's home directory, for the path substitutions of records/REDACTED.tsv; by
                  default it is read from the originals (the one home directory they name)

Standard library only. Prints one line per check (PASS, FAIL or SKIP) and exits 1 if any check fails.
"""
import argparse
import collections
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
import make_per_problem  # noqa: E402
import make_readme_tables  # noqa: E402

FAMILIES = {"qp": "qp", "lp": "lp", "mittelmann": "lpbig", "sdp": "sdp", "infeas": "infeas", "infsdp": "infsdp"}
TARGETS = {"qp": ["1e-4", "1e-5", "1e-6"], "lp": ["1e-4", "1e-5", "1e-6"], "lpbig": ["1e-4", "1e-5"],
           "sdp": ["1e-4", "1e-6"], "infeas": ["1e-4", "1e-6", "1e-8"], "infsdp": ["1e-4"]}
FIG_SETS = {"all": "fig", "cpu": "fig_cpu", "docs": "fig_docs", "lp354": "fig_lp354"}
BOX = {"qp", "lp", "lpbig", "infeas"}
SKIP_SUMS = {"SHA256SUMS", "CHECKS.txt"}
HEX64 = re.compile(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")
# built at run time so that this file does not match itself
HOME_MARKERS = ["/" + "Users/", "/" + "home/", "~" + "/", "/" + "private/", "/" + "var/folders/"]
WORKSPACE = re.compile(r"modal\.com/apps/([^/\s\"']+)/")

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
    for line in blocks[0].splitlines():
        h, ref = line.split("  ", 1)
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
    report(not bad, "README.md's tables equal those regenerated from figures/ and tables/build/SUMMARY.md",
           f"{len(blocks)} tables" + (f"; differ: {bad}" if bad else ""))


def check_merged(A, asm):
    for name, fam in FAMILIES.items():
        mine = FOLDER / "merged" / name / "results.jsonl"
        ids = count_ids(mine)
        n = sum(ids.values())
        ok = n == asm["counts"]["merged_rows"][fam]
        detail = f"{n} rows (assembly.json {asm['counts']['merged_rows'][fam]})"
        if A:
            same = sha256(mine) == sha256(A / "build" / "merged" / fam / "results.jsonl")
            ok &= same
            detail += ", byte-equal to the archive's build/merged" if same else ", DIFFERS from the archive's build/merged"
            vbad = []
            for T in TARGETS[fam]:
                v = A / "build" / "verified" / f"{fam}_{T}" / "results.jsonl"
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


def check_figures_tables(A, build, docs):
    for src, label in ((A / "build" if A else None, "the archive's build/"), (build, "the build directory's ")):
        if src is None:
            report(None, f"figures and tables/build against {label}", "not given")
            continue
        for mine, theirs in FIG_SETS.items():
            same_tree(f"figures/{mine} byte-equal to {label}{theirs}", FOLDER / "figures" / mine, src / theirs)
        check_bytes(f"tables/build/summary.csv byte-equal to {label}summary.csv",
                    [(FOLDER / "tables/build/summary.csv", src / "summary.csv")])
    for src, label in ((A / "docs_tables" / "tables" if A else None, "the archive's docs_tables/tables/"),
                       (docs, "the documentation tables directory")):
        if src is None:
            report(None, f"tables/docs against {label}", "not given")
            continue
        names = [r for r in files_under(FOLDER / "tables" / "docs") if r != "values.tsv"]
        check_bytes(f"tables/docs byte-equal to {label} (values.tsv: see REDACTED.tsv)",
                    [(FOLDER / "tables/docs" / r, src / r) for r in names])
    if A and build:
        same_tree("the archive's build/ byte-equal to the build directory", A / "build", build)


def infer_home(texts):
    found = set()
    for t in texts:
        found.update(re.findall(r"(/(?:Users|home)/[^/\s\"']+/)", t))
    return found.pop() if len(found) == 1 else None


def check_redacted(A, home):
    lines = [l.split("\t") for l in (FOLDER / "records/REDACTED.tsv").read_text(encoding="utf-8").splitlines()
             if l and not l.startswith("#") and not l.startswith("folder_path\t")]
    origs = {a: (A / a).read_text(encoding="utf-8") for _, a, _ in lines}
    H = (home.rstrip("/") + "/") if home else infer_home(origs.values())
    if H is None:
        report(False, "records/REDACTED.tsv", "could not tell the build machine's home directory; pass --home")
        return
    rules = [(H + "scs33_tools/profiles_340f/work/", "build/"),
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
                              tmp], capture_output=True, text=True)
        if out.returncode != 0:
            report(False, "per_problem/ regenerated from the archive's build/", out.stderr.strip()[-200:])
            return
        same_tree("per_problem/ equal to make_per_problem.py run on the archive's build/", FOLDER / "per_problem", tmp)


def check_cudss(A):
    out = subprocess.run([sys.executable, "-I", "-B", str(FOLDER / "evidence/cudss_hosts/cudss_hosts.py"),
                          str(A / "scs_roots")], capture_output=True, text=True)
    same = out.returncode == 0 and out.stdout == (FOLDER / "evidence/cudss_hosts/cudss_hosts.txt").read_text(encoding="utf-8")
    report(same, "evidence/cudss_hosts/cudss_hosts.txt equals cudss_hosts.py run on the archive's scs_roots/")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive")
    ap.add_argument("--tarball")
    ap.add_argument("--build")
    ap.add_argument("--docs")
    ap.add_argument("--harness-repo")
    ap.add_argument("--home")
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
    check_merged(A, asm)
    check_figures_tables(A, build, docs)
    if A:
        check_redacted(A, args.home)
        check_sources(A, asm)
        check_records(A)
        check_per_problem(A)
        check_cudss(A)
        check_archive_sums(A)
    else:
        report(None, "checks against the release archive", "no --archive")
    nf = sum(r is False for r in results)
    print(f"# {sum(r is True for r in results)} passed, {nf} failed, {sum(r is None for r in results)} skipped")
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
