#!/usr/bin/env python3
"""Write per_problem/*.csv: per problem, each solver run's wall-clock time and KKT-verified status.

Usage: python3 -I -B tools/make_per_problem.py BUILD_DIR OUT_DIR

BUILD_DIR is the build directory: `build/` in the release archive. It reads BUILD_DIR/verified/<family>_<target>/
results.jsonl, the family's rows verified by the harness at 10 x the target (status = the verified status). One
CSV per verified copy: dataset, problem, n, m, nnz_a, nnz_p, one time column per solver id (run_time_seconds,
3 decimals), then one status column per solver id (<solver id>_status). Every solver id of the family has a column,
whatever run the figures show it from. The 1.01 x time-limit rule of the figures is not applied here: a verified
`optimal` row whose time exceeds 1.01 x the limit counts as a failure in the figures and tables. Standard library only.
"""
import csv
import json
import sys
from pathlib import Path

SETS = [("qp_1e-4", "qp_1e-4"), ("qp_1e-5", "qp_1e-5"), ("qp_1e-6", "qp_1e-6"),
        ("lp_1e-4", "lp_1e-4"), ("lp_1e-5", "lp_1e-5"), ("lp_1e-6", "lp_1e-6"),
        ("mittelmann_1e-4", "lpbig_1e-4"), ("mittelmann_1e-5", "lpbig_1e-5"),
        ("sdp_1e-4", "sdp_1e-4"), ("sdp_1e-6", "sdp_1e-6"),
        ("infeasible_1e-4", "infeas_1e-4"), ("infeasible_1e-6", "infeas_1e-6"), ("infeasible_1e-8", "infeas_1e-8"),
        ("infeasible_sdp_1e-4", "infsdp_1e-4")]
SIZE = ("n", "m", "nnz_a", "nnz_p")


def table(results):
    probs, solvers = {}, set()
    with open(results, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            key = (r["dataset"], str(r["problem"]))
            p = probs.setdefault(key, {"size": {}, "t": {}, "s": {}})
            md = r.get("metadata") or {}
            for k in SIZE:
                v = md.get(k)
                if v is not None:
                    p["size"][k] = max(v, p["size"].get(k, v))
            sid = r["solver_id"]
            solvers.add(sid)
            if sid in p["s"]:
                raise SystemExit(f"duplicate row {key} {sid} in {results}")
            t = r.get("run_time_seconds")
            p["t"][sid] = "" if t is None else f"{t:.3f}"
            p["s"][sid] = r["status"]
    return probs, sorted(solvers)


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    build, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for name, vdir in SETS:
        probs, solvers = table(build / "verified" / vdir / "results.jsonl")
        with open(out / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["dataset", "problem", *SIZE, *solvers, *[s + "_status" for s in solvers]])
            for key in sorted(probs):
                p = probs[key]
                w.writerow([*key, *[p["size"].get(k, "") for k in SIZE], *[p["t"].get(s, "") for s in solvers],
                            *[p["s"].get(s, "") for s in solvers]])
        print(f"{name}.csv: {len(probs)} problems, {len(solvers)} solver ids")


if __name__ == "__main__":
    main()
