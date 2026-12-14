#!/usr/bin/env python3
"""The cpo3 records of this folder, written from the release archive's files (standard library only).

Usage: python3 -I -B tools/cpo3_records.py ARCHIVE_DIR   (prints both records)

tools/build_folder.py writes them into the folder; tools/check_folder.py --archive writes them again and compares.

- shards_tsv(A) -> records/cpo3_shards.tsv: one line per cpo3 shard of the stage (A/build_cpo3/assembly_cpo3.json
  `sources`, in its order): campaign, launch, shard, family, solver id, rows, the container blocks of its host.txt
  (count, host types, `threads` lines, first start, last end, exit statuses), and the sha256 of its raw files
  (A/raw_shards/<campaign>/<shard>/) and of its per-shard verified results (A/verified_shards/<campaign>/<shard>/).
- threads_tsv(A) -> evidence/cpo3_threads/rows.tsv: the thread measurement made before the cpo3 launches (campaign
  scs340_cpo3_thr): per problem, cpo3 at 4 and at 1 thread, each row's verified status (10 x the 1e-6 tag, promote),
  iterations and run time, from A/verified_shards/scs340_cpo3_thr/; the problem's role and the groups' weights from
  A/evidence/cpo3_threads/thr_compare.json (its role `named` is written `repeat`: see ROLE); then per runner kind
  the time-weighted ratio (sum of 1-thread times / sum of 4-thread times over the decision problems both settings
  verified) and their weighted mean D.
- run_block(folder) -> the README block `cpo3_run`, from the folder's records/cpo3_shards.tsv.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

CAMPAIGN = "scs340_cpo3"
THR = "scs340_cpo3_thr"
# the re-run of 27 rows on cpo3-org/cpo3#32 (a source's campaign; its sentence of run_block)
PATCH = {"campaign": "scs340_cpo3_patch", "pr": "cpo3-org/cpo3#32", "ref": "2f8d9da9"}
FILES = ("results.jsonl", "manifest.json", "host.txt", "events.jsonl")
BLOCK = re.compile(r"(?m)^=== container start (\S+) task=\S* rows_before=\d+ host=(\S+)$")
END = re.compile(r"(?m)^=== container end (\S+) exit=(\S+) rows_after=\d+$")
HEAD = ["campaign", "launch", "shard", "family", "solver_id", "rows", "containers", "hosts", "threads", "first_start", "last_end",
        "exits", *[f"{f}_sha256" for f in FILES], "verified_results_sha256"]
# thr_compare.json's roles, as rows.tsv writes them
ROLE = {"decision": "decision", "named": "repeat"}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def containers(text):
    """(starts, ends, hosts, threads lines, exits) of a host.txt."""
    blocks = re.split(r"(?m)^(?==== container start )", text)
    starts, ends, hosts, threads, exits = [], [], [], [], []
    for b in blocks:
        m = BLOCK.search(b)
        if not m:
            continue
        starts.append(m.group(1))
        hosts.append(m.group(2))
        t = re.search(r"(?m)^threads (\S+)$", b)
        threads.append(t.group(1) if t else "?")
        e = END.search(b)
        ends.append(e.group(1) if e else "")
        exits.append(e.group(2) if e else "none")
    return starts, ends, hosts, threads, exits


def joined(values):
    return ",".join(sorted(set(values))) or "-"


def shards_tsv(A):
    A = Path(A)
    asm = json.loads((A / "build_cpo3" / "assembly_cpo3.json").read_text(encoding="utf-8"))
    out = ["# cpo3's shards (campaigns scs340_cpo3 and scs340_cpo3_patch), from the release archive: "
           "raw_shards/<campaign>/<shard>/ and verified_shards/<campaign>/<shard>/ (tools/cpo3_records.py).",
           "# containers, hosts, threads, first_start, last_end, exits: the container blocks of the shard's host.txt "
           "(host type = cpu family/model; threads = the container's thread count).",
           "\t".join(HEAD)]
    for s in asm["sources"]:
        camp = s.get("campaign", CAMPAIGN)
        raw = A / "raw_shards" / camp / s["shard"]
        ver = A / "verified_shards" / camp / s["shard"] / "results.jsonl"
        text = (raw / "host.txt").read_text(encoding="utf-8") if (raw / "host.txt").is_file() else ""
        st, en, ho, th, ex = containers(text)
        nrows = sum(1 for x in (raw / "results.jsonl").read_bytes().split(b"\n") if x.strip()) \
            if (raw / "results.jsonl").is_file() else 0
        out.append("\t".join([camp, s["launch"], s["shard"], s["family"], s["solver_id"], str(nrows), str(len(st)),
                              joined(ho), joined(th), min(st) if st else "-", max(e for e in en if e) if any(en) else "-",
                              joined(ex), *[sha256(raw / f) if (raw / f).is_file() else "-" for f in FILES],
                              sha256(ver) if ver.is_file() else "-"]))
    return "\n".join(out) + "\n"


def threads_tsv(A):
    A = Path(A)
    cmp_ = json.loads((A / "evidence" / "cpo3_threads" / "thr_compare.json").read_text(encoding="utf-8"))
    role = {(p["dataset"], p["problem"]): (p["runner"], p["role"]) for p in cmp_["per_problem"]}
    spec = json.loads((A / "campaign_configs" / THR / "spec_c3_thr.json").read_text(encoding="utf-8"))
    got = {}
    for s in spec:
        thr = 1 if s["name"].endswith("_t1") else 4
        for line in (A / "verified_shards" / THR / s["name"] / "results.jsonl").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            info = r.get("info") or {}
            if info.get("threads") != thr:
                raise SystemExit(f"{s['name']}/{r['problem']}: info.threads {info.get('threads')}, shard {thr}")
            got[(r["dataset"], str(r["problem"]), thr)] = (s["runner"], r["status"], r.get("iterations"),
                                                          r.get("run_time_seconds"), s["time_limit_secs"])
    out = ["# cpo3 at 4 and at 1 thread on the same problems, tag 1e-6, 300 s per row (campaign scs340_cpo3_thr), "
           "from the release archive (tools/cpo3_records.py).",
           "# status: verified at 10 x the tag, promote; a solve is a verified optimum within 1.01 x the limit.",
           "# role: decision = one of the 8 problems picked before the run by a fixed rule (spread over Clarabel's "
           "times), whose times decide the setting; repeat = irp or glass-sc, the two problems with the largest "
           "4-thread slowdowns in an earlier test on a Mac, run again to see whether that holds on these hosts, and "
           "not used in the decision.",
           "runner\trole\tdataset\tproblem\tstatus_t4\titerations_t4\tseconds_t4\tstatus_t1\titerations_t1\tseconds_t1"]
    sums = {}
    for (ds, pb) in sorted(role, key=lambda k: (role[k][0] != "cpo3_cpu_small", role[k][1], k)):
        runner, rl = role[(ds, pb)]
        a, b = got[(ds, pb, 4)], got[(ds, pb, 1)]
        if a[0] != runner or b[0] != runner:
            raise SystemExit(f"{ds}/{pb}: runner {a[0]}/{b[0]}, thr_compare.json {runner}")
        out.append("\t".join([runner, ROLE[rl], ds, pb, a[1], str(a[2]), f"{a[3]:.3f}", b[1], str(b[2]),
                              f"{b[3]:.3f}"]))
        solved = all(x[1] == "optimal" and x[3] <= 1.01 * x[4] for x in (a, b))
        if rl == "decision" and solved:
            s = sums.setdefault(runner, [0.0, 0.0, 0])
            s[0] += b[3]
            s[1] += a[3]
            s[2] += 1
    weights = cmp_["S_g"]
    r = {k: v[0] / v[1] for k, v in sums.items()}
    d = sum(weights[k] * r[k] for k in r) / sum(weights[k] for k in r)
    for k in sorted(r):
        out.append(f"# {k}: {sums[k][2]} decision problems verified at both settings; time-weighted ratio "
                   f"(1 thread / 4 threads) {r[k]:.3f}; weight {weights[k]:.2f} (thr_compare.json S_g: the hours of "
                   f"cpo3 solving on this container kind in the main runs that the thread count could change, as "
                   f"estimated before they ran; rows expected to reach the time limit left out)")
    out.append(f"# weighted ratio D = {d:.3f} (thr_compare.json: {cmp_['D']:.3f}); cpo3 threads in every cpo3 run: "
               f"{cmp_['decision_threads']}")
    if abs(d - cmp_["D"]) > 5e-4:
        raise SystemExit(f"D {d} differs from thr_compare.json's {cmp_['D']}")
    return "\n".join(out) + "\n"


def run_block(folder):
    """One sentence per campaign (scs340_cpo3, then the re-run), from records/cpo3_shards.tsv."""
    p = Path(folder) / "records" / "cpo3_shards.tsv"
    allrows = [ln.split("\t") for ln in p.read_text(encoding="utf-8").splitlines()
               if ln and not ln.startswith("#") and not ln.startswith("campaign\t")]
    col = {h: i for i, h in enumerate(HEAD)}
    out, explained = [], False
    for camp in (CAMPAIGN, PATCH["campaign"]):
        rows = [r for r in allrows if r[col["campaign"]] == camp]
        if not rows:
            continue
        n_rows = sum(int(r[col["rows"]]) for r in rows)
        n_cont = sum(int(r[col["containers"]]) for r in rows)
        hosts = sorted({h for r in rows for h in r[col["hosts"]].split(",")})
        threads = sorted({h for r in rows for h in r[col["threads"]].split(",")})
        exits = sorted({h for r in rows for h in r[col["exits"]].split(",")})
        first = min([r[col["first_start"]] for r in rows if r[col["first_start"]] != "-"] or ["-"])
        last = max([r[col["last_end"]] for r in rows if r[col["last_end"]] != "-"] or ["-"])
        launches = []
        for r in rows:
            if r[col["launch"]] not in launches:
                launches.append(r[col["launch"]])
        oom = [r[col["shard"]].split("_solo_", 1)[1] + " at "
               + ("its defaults" if r[col["solver_id"]] == "cpo3_1e-8" else r[col["solver_id"]].split("_", 1)[1])
               for r in rows if r[col["rows"]] == "0" and "_solo_" in r[col["shard"]]]
        who = "cpo3" if camp == CAMPAIGN else f"Re-run on {PATCH['pr']} at `{PATCH['ref']}`"
        text = (f"{who}: {n_rows:,} rows in {len(rows)} shards ({len(launches)} launches), {n_cont} containers, first "
                f"started {first}, last ended {last}; host types {', '.join(hosts)}, container threads "
                f"{', '.join(threads)}, exit statuses {', '.join(exits)}")
        if "none" in exits and not explained:
            text += (" (none: a container with no end line, stopped from outside, by preemption or by running out of "
                     "memory)")
            explained = True
        if oom:
            text += (f"; {len(oom)} one-problem shards have no row, out of memory ({', '.join(oom)}), each counted as "
                     "a failure")
        out.append(text + ".")
    return " ".join(out)[:-1] + " (`records/cpo3_shards.tsv`)."


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(shards_tsv(sys.argv[1]))
    print(threads_tsv(sys.argv[1]))
