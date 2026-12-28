# December 2026 campaign, corrected (SCS 3.4.0)

The results of [`../scs340_2026-12`](../scs340_2026-12/) after an audit of the harness: 8,361 of its rows run again with the fixes, and every row scored again. **Use these numbers, not the original folder's.** They are the ones on the [SCS benchmarks page](https://www.cvxgrp.org/scs/benchmarks/).

A solve is a returned solution (or, on infeasible problems, a certificate) that passes the harness's own check against the problem data at ten times the target, within 1.01 times the time limit, whatever the solver reported. Times are shifted geometric means of wall-clock time (shift 10 s, each failure charged three times the limit). Hardware, solver versions, settings and limits are the original campaign's ([MANIFEST.md](../scs340_2026-12/MANIFEST.md)), except that PDLP ran on 4 threads instead of 1.

## What changed

Verified solves at 1e-4 (infeasible LPs: at 1e-8), original → corrected. [`tables/changes.csv`](tables/changes.csv) has every target, the largest quartiles and the times.

<!-- table:changes -->
| Solver | QPs (157) | LPs (354) | Mittelmann LPs (37) | SDPs (94) | infeasible LPs, 1e-8 (29) |
|---|---|---|---|---|---|
| Clarabel | 152 | 335 → 336 | 21 → 23 | 71 → 72 | 23 |
| cpo3 | 156 | 348 → 349 | 28 | – | 27 |
| cuOpt barrier (GPU) | 154 → 157 | – | – | – | – |
| cuOpt concurrent (GPU) | 154 → 156 | 298 → 315 | 25 → 28 | – | 0 |
| cuOpt PDLP (GPU) | – | 212 → 273 | 24 → 26 | – | – |
| HiGHS | 105 → 103 | 341 | 15 | – | 24 → 28 |
| PDLP (OR-Tools) | – | 285 → 310 | 18 → 23 | – | 24 → 19 |
| PIQP | 152 → 151 | 322 → 328 | 12 → 13 | – | 18 → 21 |
| ProxQP | 116 → 122 | – | – | – | – |
| SDPA | – | – | – | 61 → 87 | – |

No count in these columns changed for CVXOPT, OSQP, SCS (CPU, MKL Pardiso) and SCS (GPU, cuDSS).
<!-- /table:changes -->

The fixes are in [bodono/solver_benchmarks#171](https://github.com/bodono/solver_benchmarks/pull/171):

- **Variable bounds.** HiGHS, PDLP, PIQP and cuOpt were given variable bounds as general constraints. They now get them as bounds, and all their rows were run again. The check reads the multiplier of a bound far from the solution either as given or as dual residual, whichever proves the point better.
- **ProxQP** was given one-sided rows in a form that led to false infeasibility claims. All its rows were run again.
- **Failed stops.** A run that ends in a numerical breakdown is now judged on the point it returned, as a run stopped by a limit already was. This is all of SDPA's change in solves, and needed no new run.
- **SDPA's time** included an error check that its Python interface makes after the solve. Its times here leave it out; `metadata.run_time_seconds_recorded` keeps the original.
- **One duality gap for every QP and LP.** Clarabel and cpo3 were judged by the gap of their conic form. Of their runs shown here, every row this could change was run again. Their runs at 1e-4 and 1e-6 on the QPs, LPs and Mittelmann LPs, which are in `merged/` but not shown, keep the conic gap.
- **Time limit.** Loading the problem counted against the limit. The rows of Clarabel, OSQP and SCS shown here that the harness had stopped on the Mittelmann set were run again with the full 1800 s, which cpo3 already had. Clarabel's run on `L1_sixm250obs` gave no result (its container was lost each time, probably out of memory), so its original row, a failure, stands.
- **`greenbea`** (infeasible LPs) was posed with more than its first set of bounds. Every solver was run on it again.

One setting changed too. **PDLP runs on 4 threads on every set**, like the other multithreaded solvers; the original campaign gave it 1, its default. The threads speed up large problems, but on these hosts (Modal containers) they cost about 0.3 ms per iteration, which slows down small ones. Verified solves with the bounds fixed:

| PDLP (OR-Tools) | LPs, 1e-4 / 1e-5 / 1e-6 | Mittelmann LPs, 1e-4 / 1e-5 | infeasible LPs, 1e-4 / 1e-6 / 1e-8 |
|---|---|---|---|
| 1 thread | 313 / 309 / 308 | 21 / 16 | 26 / 26 / 26 |
| 4 threads (used here) | 310 / 305 / 298 | 23 / 19 | 19 / 19 / 19 |

[`records/pdlp_threads.csv`](records/pdlp_threads.csv) compares the two runs problem by problem, and [`records/pdlp_1_thread_rows.jsonl`](records/pdlp_1_thread_rows.jsonl) has the 1-thread rows.

SCS 3.3.2 is left out here; its comparison with 3.4.0 is in the original folder.

## Headline

The largest quarter of the QPs (40) and of the LPs (89), and the Mittelmann LPs (37), at 1e-4. No solver is highlighted. cuOpt is plotted only with its method forced (barrier on QPs, PDLP on LPs); its default concurrent mode is in the tables.

![headline 1e-4](figures/readme/1e-4/landing_grid.png)

The same at 1e-5:

![headline 1e-5](figures/readme/1e-5/landing_grid_1e-5.png)

## Tables

Cells are *verified solves / problems · mean time*. "Largest quartile" is the quarter of the set with the most nonzeros. "Run" is the tolerance of the run shown: first-order solvers at each target, interior-point and simplex solvers at their defaults. Rows are ordered by the first column.

### Quadratic programs (Maros-Meszaros and QPLIB, 300 s limit)

<!-- table:qp -->
| Solver | run | 1e-4, all | 1e-4, largest quartile | 1e-5, all | 1e-5, largest quartile | 1e-6, all | 1e-6, largest quartile |
|---|---|---|---|---|---|---|---|
| cuOpt barrier (GPU) | 1e-4 | 157/157 · 0.54 s | 40/40 · 1.84 s | 156/157 · 0.79 s | 39/40 · 2.96 s | 156/157 · 0.79 s | 39/40 · 2.96 s |
| cuOpt concurrent (GPU) | 1e-4 / 1e-5 / 1e-6 | 156/157 · 0.78 s | 39/40 · 2.93 s | 156/157 · 0.78 s | 39/40 · 2.95 s | 156/157 · 0.79 s | 39/40 · 2.99 s |
| cpo3 | 1e-8 | 156/157 · 1.40 s | 39/40 · 6.52 s | 154/157 · 1.94 s | 38/40 · 7.78 s | 152/157 · 2.13 s | 36/40 · 8.93 s |
| Clarabel | 1e-8 | 152/157 · 2.95 s | 37/40 · 11.5 s | 152/157 · 2.95 s | 37/40 · 11.5 s | 150/157 · 3.46 s | 35/40 · 15.0 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 152/157 · 3.48 s | 39/40 · 8.32 s | 151/157 · 4.72 s | 38/40 · 12.0 s | 148/157 · 6.09 s | 35/40 · 16.4 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 152/157 · 3.59 s | 39/40 · 7.44 s | 151/157 · 4.47 s | 38/40 · 9.59 s | 148/157 · 6.15 s | 35/40 · 14.2 s |
| PIQP | 1e-8 | 151/157 · 2.85 s | 35/40 · 13.7 s | 151/157 · 2.85 s | 35/40 · 13.7 s | 151/157 · 2.85 s | 35/40 · 13.7 s |
| OSQP | 1e-4 / 1e-5 / 1e-6 | 140/157 · 9.70 s | 31/40 · 31.9 s | 137/157 · 12.7 s | 31/40 · 37.0 s | 126/157 · 23.8 s | 31/40 · 41.9 s |
| ProxQP | 1e-4 / 1e-5 / 1e-6 | 122/157 · 24.5 s | 16/40 · 202 s | 114/157 · 32.6 s | 16/40 · 202 s | 116/157 · 30.5 s | 15/40 · 231 s |
| HiGHS | 1e-7 | 103/157 · 52.0 s | 14/40 · 295 s | 94/157 · 62.4 s | 11/40 · 335 s | 85/157 · 81.1 s | 9/40 · 384 s |
<!-- /table:qp -->

![QPs at 1e-4](figures/readme/1e-4/qp_1e-4_pair.png)

### Linear programs (Netlib, Kennington and MIPLIB 2017 relaxations, 300 s limit)

<!-- table:lp -->
| Solver | run | 1e-4, all | 1e-4, largest quartile | 1e-5, all | 1e-5, largest quartile | 1e-6, all | 1e-6, largest quartile |
|---|---|---|---|---|---|---|---|
| cpo3 | 1e-8 | 349/354 · 3.15 s | 84/89 · 16.1 s | 349/354 · 3.15 s | 84/89 · 16.1 s | 348/354 · 3.28 s | 83/89 · 17.1 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 344/354 · 5.33 s | 85/89 · 18.5 s | 341/354 · 7.29 s | 82/89 · 25.0 s | 333/354 · 9.81 s | 77/89 · 36.8 s |
| HiGHS | 1e-7 | 341/354 · 5.34 s | 76/89 · 32.9 s | 341/354 · 5.34 s | 76/89 · 32.9 s | 341/354 · 5.34 s | 76/89 · 32.9 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 341/354 · 6.32 s | 82/89 · 26.3 s | 337/354 · 8.47 s | 79/89 · 37.8 s | 331/354 · 10.8 s | 75/89 · 46.8 s |
| Clarabel | 1e-8 | 336/354 · 8.54 s | 74/89 · 59.3 s | 334/354 · 8.98 s | 73/89 · 62.5 s | 330/354 · 9.86 s | 72/89 · 64.6 s |
| PIQP | 1e-8 | 328/354 · 7.64 s | 67/89 · 43.8 s | 325/354 · 8.28 s | 67/89 · 43.8 s | 321/354 · 9.15 s | 66/89 · 45.7 s |
| cuOpt concurrent (GPU) | 1e-4 / 1e-5 / 1e-6 | 315/354 · 7.39 s | 63/89 · 33.2 s | 315/354 · 7.41 s | 64/89 · 30.8 s | 317/354 · 6.96 s | 63/89 · 32.9 s |
| PDLP (OR-Tools) | 1e-4 / 1e-5 / 1e-6 | 310/354 · 19.2 s | 66/89 · 55.3 s | 305/354 · 23.4 s | 58/89 · 82.1 s | 298/354 · 27.7 s | 59/89 · 85.7 s |
| cuOpt PDLP (GPU) | 1e-4 / 1e-5 / 1e-6 | 273/354 · 20.8 s | 58/89 · 48.0 s | 276/354 · 20.3 s | 59/89 · 46.1 s | 282/354 · 18.6 s | 56/89 · 56.4 s |
| OSQP | 1e-4 / 1e-5 / 1e-6 | 263/354 · 41.9 s | 44/89 · 223 s | 222/354 · 73.2 s | 33/89 · 346 s | 178/354 · 129 s | 20/89 · 470 s |
<!-- /table:lp -->

![LPs at 1e-4](figures/readme/1e-4/lp_1e-4_pair.png)

### Mittelmann's large LPs (1800 s limit)

<!-- table:mittelmann -->
| Solver | run | 1e-4, all | 1e-4, largest quartile | 1e-5, all | 1e-5, largest quartile |
|---|---|---|---|---|---|
| cuOpt concurrent (GPU) | 1e-4 / 1e-5 | 28/37 · 61.9 s | 6/10 · 217 s | 27/37 · 80.0 s | 5/10 · 373 s |
| cpo3 | 1e-8 | 28/37 · 270 s | 4/10 · 1731 s | 27/37 · 279 s | 4/10 · 1731 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-5 | 27/37 · 178 s | 3/10 · 1599 s | 25/37 · 253 s | 3/10 · 1718 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-5 | 27/37 · 228 s | 3/10 · 2312 s | 25/37 · 336 s | 3/10 · 2529 s |
| cuOpt PDLP (GPU) | 1e-4 / 1e-5 | 26/37 · 83.0 s | 6/10 · 229 s | 25/37 · 104 s | 4/10 · 678 s |
| PDLP (OR-Tools) | 1e-4 / 1e-5 | 23/37 · 357 s | 4/10 · 1076 s | 19/37 · 546 s | 4/10 · 1734 s |
| Clarabel | 1e-8 | 23/37 · 578 s | 2/10 · 3454 s | 22/37 · 650 s | 2/10 · 3454 s |
| OSQP | 1e-4 / 1e-5 | 17/37 · 1146 s | 1/10 · 4490 s | 14/37 · 1673 s | 1/10 · 4839 s |
| HiGHS | 1e-7 | 15/37 · 1697 s | 1/10 · 3534 s | 15/37 · 1697 s | 1/10 · 3534 s |
| PIQP | 1e-8 | 13/37 · 1259 s | 1/10 · 3830 s | 13/37 · 1259 s | 1/10 · 3830 s |
<!-- /table:mittelmann -->

### Semidefinite programs (SDPLIB and Mittelmann, 900 s limit)

cpo3 has no semidefinite cone.

<!-- table:sdp -->
| Solver | run | 1e-4, all | 1e-4, largest quartile | 1e-6, all | 1e-6, largest quartile |
|---|---|---|---|---|---|
| SDPA | 1e-7 | 87/94 · 10.4 s | 23/24 · 9.51 s | 70/94 · 45.6 s | 21/24 · 21.0 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-6 | 87/94 · 52.0 s | 22/24 · 319 s | 62/94 · 177 s | 9/24 · 1425 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-6 | 83/94 · 55.9 s | 19/24 · 332 s | 65/94 · 180 s | 10/24 · 1455 s |
| Clarabel | 1e-8 | 72/94 · 57.8 s | 12/24 · 288 s | 69/94 · 68.3 s | 11/24 · 319 s |
| CVXOPT | 1e-6 | 67/94 · 102 s | 19/24 · 117 s | 67/94 · 102 s | 19/24 · 117 s |
<!-- /table:sdp -->

![SDPs at 1e-4](figures/readme/1e-4/sdp_1e-4_pair.png)

### Infeasible LPs (Netlib, 300 s limit)

A solve is a verified certificate. cuOpt returns none, so it scores 0. For HiGHS, PIQP and cpo3 the certificate tolerance is the tighter of the target and the default.

<!-- table:infeas -->
| Solver | run | 1e-4 | 1e-6 | 1e-8 |
|---|---|---|---|---|
| HiGHS | 1e-7 / 1e-8 | 28/29 · 1.73 s | 28/29 · 1.73 s | 28/29 · 1.72 s |
| cpo3 | 1e-8 | 27/29 · 3.66 s | 27/29 · 3.66 s | 27/29 · 3.66 s |
| Clarabel | 1e-8 | 27/29 · 3.91 s | 27/29 · 3.91 s | 23/29 · 15.9 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-6 / 1e-8 | 27/29 · 5.26 s | 26/29 · 6.26 s | 27/29 · 5.45 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-6 / 1e-8 | 26/29 · 6.14 s | 26/29 · 6.13 s | 26/29 · 6.16 s |
| PIQP | 1e-8 | 24/29 · 11.9 s | 23/29 · 15.6 s | 21/29 · 25.0 s |
| PDLP (OR-Tools) | 1e-4 / 1e-6 / 1e-8 | 19/29 · 62.3 s | 19/29 · 62.1 s | 19/29 · 60.1 s |
| OSQP | 1e-4 / 1e-6 / 1e-8 | 16/29 · 72.1 s | 17/29 · 64.9 s | 15/29 · 88.8 s |
| cuOpt concurrent (GPU) | 1e-4 / 1e-6 / 1e-8 | 0/29 · 900 s | 0/29 · 900 s | 0/29 · 900 s |
<!-- /table:infeas -->

![Infeasible LPs at 1e-8](figures/readme/infeas_1e-8/infeas_1e-8_pair.png)

### Infeasible SDPs (SDPLIB, 900 s limit)

<!-- table:infsdp -->
| Solver | run | 1e-4 |
|---|---|---|
| SDPA | 1e-7 | 4/4 · 0.01 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 | 4/4 · 0.01 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 | 4/4 · 0.03 s |
| Clarabel | 1e-8 | 4/4 · 0.13 s |
| CVXOPT | 1e-6 | 4/4 · 0.17 s |
<!-- /table:infsdp -->

## Which rows are used

- [`records/replaced_rows.tsv`](records/replaced_rows.tsv) lists every replaced row with its old and new status and time; [`records/shards.tsv`](records/shards.tsv) gives each re-run shard's harness commit, host, GPU and solver commit. A replaced row names its shard in `metadata.rerun`.
- Every other row is the original campaign's, unchanged but for SDPA's time. A row's own `status` is what the solver reported; `per_problem/` has the verified one.
- The re-run used the original solver versions, settings (PDLP's threads aside), host type (AMD EPYC Zen 3, 4 cores) and GPU (A100-SXM4-80GB, with driver 620.70.10; the original SCS runs had 620.70.06), and solver_benchmarks `a443c924`.
- **Threads:** SCS, Clarabel, HiGHS, PIQP, SDPA, PDLP and cuOpt had 4, and cpo3 ran on 1. All but PDLP are as in the original campaign.
- **SCS builds.** Every SCS row is from the original campaign's builds of 3.4.0 (cores `afb60b25` and, on SDPs, `9e403685`). The release (core `14a55d06`) differs from `afb60b25` only in checking the time limit at every iteration, its version string, the default iteration limit and the log's format. `9e403685` is an earlier 3.4.0 build, before cvxgrp/scs#569 to cvxgrp/scs#573 and cvxgrp/scs#576.
- **Released build.** Three SCS runs were repeated once with the release (scs-python `cc91304f`): the two that returned a good enough point just after the cutoff, and the one of those the harness had stopped that had a realistic chance. They are in [`records/released_build_rows.jsonl`](records/released_build_rows.jsonl) and not in the tables or figures. `L2CTA3D` (GPU, 1e-4) passes at 1800.7 s, which would give SCS with cuDSS 28 of the 37 Mittelmann LPs. `square47` (CPU, 1e-4) and `G40mc` (CPU, 1e-6) reach the time limit just short of the check: worst error 1.09e-3 against 1e-3, and 1.3e-5 against 1e-5.
- [`records/unused_rows.tsv`](records/unused_rows.tsv) lists the re-run rows that are not used and why.

## Rebuild

`merged/<family>/` are run directories of the harness. With solver_benchmarks at `a443c924` checked out in `$HARNESS` and on `PYTHONPATH`, and `$WORK` a scratch directory:

```bash
python tools/build.py verify            # check every row; per_problem/
python tools/build.py threads           # records/pdlp_threads.csv
python tools/build.py figures readme 1e-4   # also docs and tables; 1e-5, 1e-6, infeas_1e-4, ... (build.py list)
python tools/tables.py check            # the tables above are what the CSVs give
```

`figures/docs/` are the SCS documentation's figures. `SHA256SUMS` covers every file here but itself. The original campaign's raw archive is the release asset of [`scs340-2026-12`](https://github.com/bodono/solver_benchmarks_results/releases/tag/scs340-2026-12); it has none of the rows run again.
