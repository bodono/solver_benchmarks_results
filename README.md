# solver_benchmarks_results

Raw results of benchmark campaigns run with [bodono/solver_benchmarks](https://github.com/bodono/solver_benchmarks).
One directory per campaign. Each `merged/<family>/` is a run directory the harness reads directly
(`results.jsonl` with one row per (dataset, problem, solver) solve, and its `manifest.json`), so

```bash
bench kkt-verify scs340_2026-12_corrected/merged/qp --tol 1e-3 --promote --output-dir /tmp/qp_verified
bench report /tmp/qp_verified
```

reproduce the verified counts and tables from the raw rows. Every row carries the harness's independent
KKT residuals (or certificate residuals for infeasible / unbounded claims) computed from the problem
data, independent of what the solver reported.

| Campaign | What | Site |
|---|---|---|
| [`scs340_2026-12_corrected`](scs340_2026-12_corrected/) | the December campaign with the rows an audit of the harness affected run again, and every row scored again: Clarabel, cpo3, CVXOPT, cuOpt, HiGHS, OSQP, PDLP, PIQP, ProxQP, SCS 3.4.0 and SDPA | the [SCS benchmarks page](https://www.cvxgrp.org/scs/benchmarks/) (SCS 3.4.0) |
| [`scs340_2026-12`](scs340_2026-12/) | Clarabel, cpo3, CVXOPT, cuOpt, HiGHS, OSQP, PDLP, PIQP, ProxQP, SCS 3.4.0, SCS 3.3.2 and SDPA on QP, LP, Mittelmann LP, SDP and infeasible problems (cpo3 on all but the SDPs), every solver on the same hardware | run for the SCS benchmarks page (SCS 3.4.0); replaced by `scs340_2026-12_corrected`; [errata](scs340_2026-12/ERRATA.md) |
| [`scs332_2026-11`](scs332_2026-11/) | Clarabel, CVXOPT, cuOpt, HiGHS, OSQP, PDLP, PIQP, ProxQP, SCS 3.3.2 and SDPA on QP, LP, Mittelmann LP, SDP and infeasible problems, every solver on the same hardware | run for the SCS benchmarks page (SCS 3.3.2); replaced by `scs340_2026-12`; [errata](scs332_2026-11/ERRATA.md) |
| [`scs33_2026-09`](scs33_2026-09/) | Clarabel, CVXOPT, cuOpt, HiGHS, OSQP, PDLP, PIQP, ProxQP, qpo3, QTQP, SCS 3.3.1 and SDPA on QP, LP, Mittelmann LP, SDP and infeasible problems, on Modal hosts not controlled or recorded per container | run for the SCS 3.3 benchmarks page; replaced by `scs332_2026-11`; [errata](scs33_2026-09/ERRATA.md) |

The three replaced campaigns have errata. In all of them, HiGHS, PDLP, PIQP and cuOpt got variable bounds as general
constraints, and a run that ended in a numerical breakdown was not judged on its point ([what that
changed](scs340_2026-12_corrected/README.md#what-changed)). In the two earlier ones, two further defects in the
harness, since fixed, affect their quadratic programs: the QPLIB loader posed 8 of the 19 QPLIB instances with a
different objective from the one qplib.zib.de publishes, and cuOpt failed on the 46 QPs with a free constraint row; in
`scs33_2026-09` a third, the SDPLIB loader's block structure, affects 39 of its SDPs. The December campaign ran every
one of its solvers on these problems with the fixes.

## The latest results (`scs340_2026-12_corrected`)

Every solver in these plots runs a single method: cuOpt with its method forced (barrier on the QPs, PDLP on the LPs).
The interior-point and simplex solvers are shown from their runs at their default tolerances. cpo3 is shown from its
main branch at `3d20e201` at its defaults with `max_iters` 200 (Clarabel's default iteration limit, and cpo3's since
[cpo3-org/cpo3#31](https://github.com/cpo3-org/cpo3/pull/31)) and `threads` 1, with 27 of the runs that stopped
there at the iteration or time limit or with an error replaced by their re-run at `2f8d9da9`, then the head of
[cpo3-org/cpo3#32](https://github.com/cpo3-org/cpo3/pull/32), which returns the best iterate at the iteration and
time limits and after a numerical breakdown. #32 was merged as `0df5cb0b` after a rebase onto #31; its only code
change from `2f8d9da9` is the default `max_iters`, so with the re-run's settings both run the same code. `2f8d9da9`
is kept as the tag [`scs340-benchmarks-2026-12`](https://github.com/cpo3-org/cpo3/tree/scs340-benchmarks-2026-12)
in cpo3-org/cpo3.
The LP plots count all 354 LPs. No solver is
highlighted: each solver has one colour, the same in every plot. A solve is a solution (or, on the infeasible
problems, a certificate) verified against the problem data at ten times the plot's tolerance, within 1.01 times the
time limit; each row of a plot shows a performance profile, the verified solves and the shifted geometric mean time,
with the bars ordered by verified solves and then time. The profiles count a time under 10 ms as 10 ms, so solvers
that all finish a problem within 10 ms tie as the fastest on it. cuOpt's default concurrent mode is in the campaign's
tables and raw rows, not in these plots. SCS 3.3.2 is only in `scs340_2026-12`.

The largest quarter of the 157 QPs (40 problems) and of the 354 LPs (89), and the 37 problems of the Mittelmann LP
set, at tolerance 1e-4:

![December 2026 campaign headline](scs340_2026-12_corrected/figures/readme/1e-4/landing_grid.png)

SDPLIB and the Mittelmann SDPs (94 problems) at 1e-4; cpo3 has no semidefinite cone and did not run on them:

![SDP](scs340_2026-12_corrected/figures/readme/1e-4/sdp_1e-4_pair.png)

Infeasibility detection on the 29 Netlib infeasible LPs at 1e-8, where a solve is a verified certificate of
infeasibility. Certificate tolerances are at the tighter of the plot's tolerance and the solver's default, so here
PIQP is shown from its default run with its infeasibility tolerance at 1e-8 and HiGHS from its 1e-8 run. cuOpt has no
run with its method forced on these problems and is not shown. Most of these problems are small: on 21 of the 29
the fastest verified certificate took 10 ms or less, and on 15 of them two or more solvers did, so at a time ratio of
1 several solvers tie as the fastest and the profile's values there add up to more than 1:

![infeasibility](scs340_2026-12_corrected/figures/readme/infeas_1e-8/infeas_1e-8_pair.png)

The same plots at the other tolerances, and for every problem rather than the largest quarter, are in
[`scs340_2026-12_corrected/figures/readme/`](scs340_2026-12_corrected/figures/readme/).

Each campaign directory has a README with the plots and headline tables for every solver and test set
(for example [`scs340_2026-12/README.md`](scs340_2026-12/README.md)) and a MANIFEST with versions, hardware and
rules (the plots of `scs33_2026-09` leave QTQP out; its tables keep it). The complete archive of each campaign (raw
per-shard results, verified runs at every threshold, Modal logs) is attached to the campaign's GitHub release.
`scs340_2026-12_corrected` uses the MANIFEST of `scs340_2026-12`; the rows it adds are in its `merged/` and `records/`,
with no separate archive.
