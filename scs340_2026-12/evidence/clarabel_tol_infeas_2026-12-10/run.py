import sys, json, time
sys.path.insert(0, "<home>/git/sb-baseline-d60")
from pathlib import Path
from solver_benchmarks.datasets.registry import get_dataset
from solver_benchmarks.solvers.clarabel_adapter import ClarabelSolverAdapter
R = Path(sys.argv[1]); out = open(R / "out.jsonl", "a")
ds = get_dataset("qplib")(repo_root=R, data_root=R / "problem_classes")
for tag in (1e-4, 1e-6):
    for inst in ("8515", "8559", "8567", "8790", "8792", "8845", "8906", "8991"):
        prob = ds.load_problem(inst)
        for name, rel in (("old", tag), ("new", 1e-8)):
            st = {"threads": 4, "time_limit": 300.0, "tol_feas": tag, "tol_gap_abs": tag, "tol_gap_rel": tag,
                  "tol_infeas_abs": tag, "tol_infeas_rel": rel}
            a = R / "art" / f"{inst}_{tag:g}_{name}"; a.mkdir(parents=True, exist_ok=True)
            res = ClarabelSolverAdapter(st).solve(prob, a)
            d = res.__dict__ if hasattr(res, "__dict__") else dict(res)
            rec = {"inst": inst, "tag": tag, "set": name, "status": d.get("status"), "iters": d.get("iterations"),
                   "obj": d.get("objective_value"), "t": d.get("solve_time_seconds")}
            out.write(json.dumps(rec) + "\n"); out.flush(); print(rec, flush=True)
