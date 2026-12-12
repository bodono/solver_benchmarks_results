# solver_benchmarks_results

Raw results of benchmark campaigns run with [bodono/solver_benchmarks](https://github.com/bodono/solver_benchmarks).
One directory per campaign. Each `merged/<family>/` is a run directory the harness reads directly
(`results.jsonl` with one row per (dataset, problem, solver) solve, and its `manifest.json`), so

```bash
bench kkt-verify scs332_2026-11/merged/qp --tol 1e-3 --promote --output-dir /tmp/qp_verified
bench report /tmp/qp_verified
```

reproduce the verified counts and tables from the raw rows. Every row carries the harness's independent
KKT residuals (or certificate residuals for infeasible / unbounded claims) computed from the problem
data, independent of what the solver reported.

| Campaign | What | Site |
|---|---|---|
| [`scs340_2026-12`](scs340_2026-12/) | Clarabel, CVXOPT, cuOpt, HiGHS, OSQP, PDLP, PIQP, ProxQP, SCS 3.4.0, SCS 3.3.2 and SDPA on QP, LP, Mittelmann LP, SDP and infeasible problems, every solver on the same hardware | run for the [SCS benchmarks page](https://www.cvxgrp.org/scs/benchmarks/) (SCS 3.4.0) |
| [`scs332_2026-11`](scs332_2026-11/) | Clarabel, CVXOPT, cuOpt, HiGHS, OSQP, PDLP, PIQP, ProxQP, SCS 3.3.2 and SDPA on QP, LP, Mittelmann LP, SDP and infeasible problems, every solver on the same hardware | run for the SCS benchmarks page (SCS 3.3.2); replaced by `scs340_2026-12`; [errata](scs332_2026-11/ERRATA.md) |
| [`scs33_2026-09`](scs33_2026-09/) | Clarabel, CVXOPT, cuOpt, HiGHS, OSQP, PDLP, PIQP, ProxQP, qpo3, QTQP, SCS 3.3.1 and SDPA on QP, LP, Mittelmann LP, SDP and infeasible problems, on Modal hosts not controlled or recorded per container | run for the SCS 3.3 benchmarks page; replaced by `scs332_2026-11`; [errata](scs33_2026-09/ERRATA.md) |

The two earlier campaigns have errata. Two defects in the harness, since fixed, affect their quadratic programs: the
QPLIB loader posed 8 of the 19 QPLIB instances with a different objective from the one qplib.zib.de publishes, and
cuOpt failed on the 46 QPs with a free constraint row; in `scs33_2026-09` a third, the SDPLIB loader's block
structure, affects 39 of its SDPs. `scs340_2026-12` ran every one of its solvers on these problems with the fixes.

The latest campaign (`scs340_2026-12`). Largest quarter of the QP and LP sets and the Mittelmann LP set, at 1e-4:

![December 2026 campaign headline](scs340_2026-12/figures/all/1e-4/landing_grid.png)

SDPLIB and the Mittelmann SDPs at 1e-4:

![SDP](scs340_2026-12/figures/all/1e-4/sdp_1e-4_pair.png)

Infeasibility detection on the Netlib infeasible LPs (a solve is a verified certificate):

![infeasibility](scs340_2026-12/figures/all/infeas_1e-8/infeas_1e-8_pair.png)

Each campaign directory has a README with the plots and headline tables for every solver and test set
(for example [`scs340_2026-12/README.md`](scs340_2026-12/README.md)) and a MANIFEST with versions, hardware and
rules (the plots of `scs33_2026-09` leave QTQP out; its tables keep it). The complete archive of each campaign (raw per-shard results, verified runs at every threshold,
Modal logs) is attached to the campaign's GitHub release.
