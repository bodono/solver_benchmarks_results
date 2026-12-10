# Solver benchmark campaign, December 2026 (SCS 3.4.0)

SCS 3.4.0 and SCS 3.3.2 (each on the CPU with MKL Pardiso and on the GPU with cuDSS), Clarabel, CVXOPT, cuOpt, HiGHS, OSQP, PDLP (OR-Tools), PIQP, ProxQP and SDPA on standard QP, LP, SDP and infeasible test sets, run on Modal from 2026-12-01 to 2026-12-10. Every solver ran on the same hardware: the CPU solvers with 4 threads on AMD EPYC Zen 3 hosts (cpu family 25 model 1), the GPU solvers (SCS with cuDSS, cuOpt) on an NVIDIA A100-SXM4-80GB with a Zen 3 host; a container on other hardware handed its job back, and each container's CPU, GPU and solver versions are recorded with its rows. Every row was produced in this campaign, for every solver; nothing is carried over from November.

Every solve is re-verified from the problem data against the KKT conditions at ten times the plot's target tolerance (an infeasibility claim needs a verified certificate), so a "solve" below means a verified solution, whatever the solver reported; time- or iteration-limited points that pass the check count as solves, and raw solver statuses are never used. A solve whose run time exceeds 1.01 x the time limit counts as a failure. Times are shifted geometric means of wall-clock time (shift 10 s), with each failure charged three times the time limit. Each solver ran with the same general settings on every problem, infeasibility detection on; only the tolerance varies. Every run is held to the plot's target, but some solvers are shown from another of their runs: Clarabel, PIQP, SDPA and CVXOPT from their 1e-6 runs (Clarabel from its 1e-8 run on SDP), HiGHS from its 1e-7 run, and PDLP and ProxQP from their 1e-5 runs at 1e-4 and their 1e-6 runs at 1e-5 where they have one; on the Netlib infeasible LPs only Clarabel, PIQP and HiGHS, at 1e-4 and 1e-6. SCS, OSQP and cuOpt are always from the run at the plot's tolerance. The "runs" column of each table names the run of each column. Each SCS version ran once per problem and tolerance, so run-to-run noise is not measured: a difference of a few solves, or a few percent of time, may be noise.

See [MANIFEST.md](MANIFEST.md) for versions, commits, hardware, the re-runs and every check; [CHECKS.txt](CHECKS.txt) for the checks of this folder. The earlier campaigns have errata: [`../scs332_2026-11/ERRATA.md`](../scs332_2026-11/ERRATA.md) (November 2026, SCS 3.3.2) and [`../scs33_2026-09/ERRATA.md`](../scs33_2026-09/ERRATA.md) (September 2026, SCS 3.3.1).

Table cells read *verified solves / problems · shifted geometric mean time*. "Largest quartile" is the quarter of the family with the most nonzeros. Rows are ordered by verified solves, then time, in the first column. In the data, the solver ids `scs333_cpu_*` and `scs333_cudss_*` are SCS 3.4.0 and `scs332_*` are SCS 3.3.2.

## Two harness fixes in this campaign

- **QPLIB objectives** ([bodono/solver_benchmarks#162](https://github.com/bodono/solver_benchmarks/pull/162)). The harness's QPLIB loader counted every listed off-diagonal entry of the objective matrix twice; qplib.zib.de counts each once. 8 of the 19 QPLIB instances list such entries (8515, 8559, 8567, 8790, 8792, 8845, 8906 and 8991). Every solver was run again on the 8 at every tolerance with the fixed loader (shards with the suffix `_d60`), and those rows are the ones used here. Posed the old way, 8559 and 8567 were copies of the Maros-Meszaros problems CVXQP1_L and CVXQP3_L, and 8515 was nonconvex; posed as on qplib.zib.de they are the QPLIB problems.
- **cuOpt free rows** ([bodono/solver_benchmarks#161](https://github.com/bodono/solver_benchmarks/pull/161)). The cuOpt adapter passed cuOpt constraint rows with no finite bound, and cuOpt stopped with a numerical error at iteration 0 on each of the 46 QPs that have one. cuOpt was run again on those 46 at every tolerance with the fixed adapter (shards with the suffix `_fr`): it verifies all 46 at every tolerance, and its QP counts go from 108 / 108 / 106 to 154 / 154 / 152 of 157 at 1e-4 / 1e-5 / 1e-6.

Both defects also affect the September and November campaigns; their errata (linked above) bound the effect on those folders. [MANIFEST.md](MANIFEST.md) gives the re-run shards, their checksums and the one setting deviation (Clarabel's `tol_infeas_rel` on 16 QPLIB rows, shown not to change them).

## Headline

The headline figures of the SCS documentation's benchmarks page (SCS 3.4.0 and every other solver): the largest quartile of the QPs (40 problems) and of the LPs (89 of the 354), and the Mittelmann LP set (37), at 1e-4 and then at 1e-5. Each panel pairs a performance profile with the shifted geometric mean time.

![headline 1e-4](figures/docs/1e-4/landing_grid.png)

![headline 1e-5](figures/docs/1e-5/landing_grid_1e-5.png)

## SCS 3.4.0 against SCS 3.3.2

A tolerance's problems are those of its plots: the 157 QPs and all 354 LPs at every tolerance, the 37 Mittelmann LPs at 1e-4 and 1e-5 and the 94 SDPs at 1e-4 and 1e-6, so 642, 548 and 605 problems (the 12 problems in both the LP and the Mittelmann sets count once in each, at their two time limits). "Gained / lost" counts the problems one version solves and the other does not.

<!-- table:per_tolerance -->
| Tolerance | Problems | SCS 3.4.0 CPU | SCS 3.3.2 CPU | CPU gained / lost | SCS 3.4.0 GPU | SCS 3.3.2 GPU | GPU gained / lost |
|---|---|---|---|---|---|---|---|
| 1e-4 | 642 | 607 of 642 | 595 of 642 | +16 / -4 | 606 of 642 | 599 of 642 | +13 / -6 |
| 1e-5 | 548 | 513 of 548 | 497 of 548 | +19 / -3 | 517 of 548 | 504 of 548 | +16 / -3 |
| 1e-6 | 605 | 541 of 605 | 520 of 605 | +28 / -7 | 546 of 605 | 523 of 605 | +27 / -4 |
<!-- /table:per_tolerance -->

On the Netlib infeasible LPs (29) and the SDPLIB infeasible SDPs (4), a solve is a verified certificate; their counts are in the infeasibility tables below. The full comparison, plot by plot, is in [`tables/build/SUMMARY.md`](tables/build/SUMMARY.md).

## Quadratic programs

Maros-Meszaros (138) and QPLIB continuous convex (19): 157 problems, 300 s limit.

<!-- table:qp -->
| Solver | runs | 1e-4, all | 1e-4, largest quartile | 1e-5, all | 1e-5, largest quartile | 1e-6, all | 1e-6, largest quartile |
|---|---|---|---|---|---|---|---|
| cuOpt (GPU) | 1e-4 / 1e-5 / 1e-6 | 154/157 · 1.28 s | 38/40 · 3.64 s | 154/157 · 1.28 s | 38/40 · 3.67 s | 152/157 · 1.89 s | 37/40 · 5.08 s |
| PIQP | 1e-6 | 153/157 · 2.55 s | 37/40 · 11.6 s | 153/157 · 2.55 s | 37/40 · 11.6 s | 153/157 · 2.55 s | 37/40 · 11.6 s |
| Clarabel | 1e-6 | 152/157 · 2.84 s | 37/40 · 10.9 s | 152/157 · 2.84 s | 37/40 · 10.9 s | 149/157 · 3.75 s | 35/40 · 14.4 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 152/157 · 3.48 s | 39/40 · 8.32 s | 151/157 · 4.72 s | 38/40 · 12.0 s | 148/157 · 6.09 s | 35/40 · 16.4 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 152/157 · 3.59 s | 39/40 · 7.44 s | 151/157 · 4.47 s | 38/40 · 9.59 s | 148/157 · 6.15 s | 35/40 · 14.2 s |
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 150/157 · 5.26 s | 40/40 · 8.00 s | 146/157 · 6.91 s | 36/40 · 14.5 s | 145/157 · 7.73 s | 35/40 · 14.5 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 149/157 · 5.64 s | 38/40 · 12.3 s | 145/157 · 7.47 s | 36/40 · 16.1 s | 142/157 · 9.48 s | 32/40 · 26.0 s |
| OSQP | 1e-4 / 1e-5 / 1e-6 | 140/157 · 9.70 s | 31/40 · 31.9 s | 137/157 · 12.7 s | 31/40 · 37.0 s | 126/157 · 23.8 s | 31/40 · 41.9 s |
| ProxQP | 1e-5 / 1e-6 / 1e-6 | 113/157 · 33.7 s | 17/40 · 185 s | 118/157 · 28.2 s | 16/40 · 205 s | 113/157 · 33.1 s | 15/40 · 224 s |
| HiGHS | 1e-7 | 105/157 · 50.6 s | 12/40 · 363 s | 96/157 · 60.7 s | 9/40 · 412 s | 87/157 · 79.0 s | 8/40 · 459 s |
<!-- /table:qp -->

1e-4, all problems:

![qp 1e-4 all problems](figures/all/1e-4/qp_1e-4_pair.png)

1e-4, largest quartile:

![qp 1e-4 largest quartile](figures/all/1e-4/qp_1e-4_pair_largest.png)

1e-5, all problems:

![qp 1e-5 all problems](figures/all/1e-5/qp_1e-5_pair.png)

1e-6, all problems:

![qp 1e-6 all problems](figures/all/1e-6/qp_1e-6_pair.png)

1e-6, largest quartile:

![qp 1e-6 largest quartile](figures/all/1e-6/qp_1e-6_pair_largest.png)

## Linear programs

Netlib feasible (93), Kennington (16) and MIPLIB 2017 relaxations (245): 354 problems, 300 s limit. The table and figures count all 354, as the SCS documentation does; the LP plots of `figures/all/` and `figures/cpu/` show 349, because the figure script's default leaves out the 5 MIPLIB instances that are only on the first version of the benchmark list.

<!-- table:lp -->
| Solver | runs | 1e-4, all | 1e-4, largest quartile | 1e-5, all | 1e-5, largest quartile | 1e-6, all | 1e-6, largest quartile |
|---|---|---|---|---|---|---|---|
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 344/354 · 5.33 s | 85/89 · 18.5 s | 341/354 · 7.29 s | 82/89 · 25.0 s | 333/354 · 9.81 s | 77/89 · 36.8 s |
| HiGHS | 1e-7 | 341/354 · 5.28 s | 76/89 · 32.4 s | 341/354 · 5.28 s | 76/89 · 32.4 s | 341/354 · 5.28 s | 76/89 · 32.4 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 341/354 · 6.32 s | 82/89 · 26.3 s | 337/354 · 8.47 s | 79/89 · 37.8 s | 331/354 · 10.8 s | 75/89 · 46.8 s |
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 338/354 · 5.77 s | 82/89 · 18.7 s | 332/354 · 8.04 s | 81/89 · 24.0 s | 324/354 · 10.8 s | 76/89 · 33.4 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 336/354 · 6.83 s | 80/89 · 27.8 s | 328/354 · 9.07 s | 75/89 · 39.0 s | 318/354 · 12.9 s | 70/89 · 53.1 s |
| Clarabel | 1e-6 | 334/354 · 9.04 s | 74/89 · 60.6 s | 326/354 · 10.8 s | 70/89 · 71.9 s | 320/354 · 12.1 s | 68/89 · 75.7 s |
| PIQP | 1e-6 | 317/354 · 9.57 s | 62/89 · 55.0 s | 309/354 · 11.5 s | 61/89 · 57.3 s | 292/354 · 16.0 s | 53/89 · 85.1 s |
| PDLP (OR-Tools) | 1e-5 / 1e-6 / 1e-6 | 305/354 · 23.9 s | 55/89 · 134 s | 291/354 · 30.0 s | 51/89 · 162 s | 266/354 · 38.8 s | 40/89 · 225 s |
| cuOpt (GPU) | 1e-4 / 1e-5 / 1e-6 | 298/354 · 11.5 s | 52/89 · 63.8 s | 291/354 · 13.3 s | 48/89 · 77.3 s | 282/354 · 16.1 s | 42/89 · 108 s |
| OSQP | 1e-4 / 1e-5 / 1e-6 | 263/354 · 41.9 s | 44/89 · 223 s | 222/354 · 73.2 s | 33/89 · 346 s | 178/354 · 129 s | 20/89 · 470 s |
<!-- /table:lp -->

1e-4, all problems:

![lp 1e-4 all problems](figures/lp354/1e-4/lp_1e-4_pair.png)

1e-4, largest quartile:

![lp 1e-4 largest quartile](figures/lp354/1e-4/lp_1e-4_pair_largest.png)

1e-5, all problems:

![lp 1e-5 all problems](figures/lp354/1e-5/lp_1e-5_pair.png)

1e-6, all problems:

![lp 1e-6 all problems](figures/lp354/1e-6/lp_1e-6_pair.png)

1e-6, largest quartile:

![lp 1e-6 largest quartile](figures/lp354/1e-6/lp_1e-6_pair_largest.png)

## Large linear programs: the Mittelmann set

Hans Mittelmann's LP benchmark set: 37 problems, 1800 s limit. The runner's clock for a worker started before the problem was loaded, so loading counted against the limit. Loading took long enough to matter only on a few of these problems: on Dual2_5000 and dlr2 a run could be stopped before it had used its full 1800 s, and possibly on L2CTA3D and thk_48. The rows stand as recorded; the harness gives later campaigns the full limit ([bodono/solver_benchmarks#158](https://github.com/bodono/solver_benchmarks/pull/158)).

<!-- table:mittelmann -->
| Solver | runs | 1e-4, all | 1e-4, largest quartile | 1e-5, all | 1e-5, largest quartile |
|---|---|---|---|---|---|
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 / 1e-5 | 30/37 · 152 s | 5/10 · 1216 s | 26/37 · 264 s | 3/10 · 1681 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-5 | 27/37 · 178 s | 3/10 · 1599 s | 25/37 · 253 s | 3/10 · 1718 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-5 | 27/37 · 228 s | 3/10 · 2312 s | 25/37 · 336 s | 3/10 · 2529 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 / 1e-5 | 27/37 · 238 s | 4/10 · 2014 s | 24/37 · 391 s | 3/10 · 2553 s |
| cuOpt (GPU) | 1e-4 / 1e-5 | 25/37 · 110 s | 5/10 · 418 s | 16/37 · 412 s | 3/10 · 1150 s |
| Clarabel | 1e-6 | 21/37 · 672 s | 2/10 · 3355 s | 21/37 · 672 s | 2/10 · 3355 s |
| PDLP (OR-Tools) | 1e-5 | 21/37 · 676 s | 2/10 · 4200 s | 14/37 · 1207 s | 1/10 · 4686 s |
| HiGHS | 1e-7 | 15/37 · 1697 s | 1/10 · 3509 s | 15/37 · 1697 s | 1/10 · 3509 s |
| PIQP | 1e-6 | 11/37 · 1684 s | 1/10 · 3990 s | 10/37 · 1743 s | 1/10 · 3990 s |
<!-- /table:mittelmann -->

1e-4, all problems:

![lpbig 1e-4 all problems](figures/all/1e-4/lpbig_1e-4_pair.png)

1e-5, all problems:

![lpbig 1e-5 all problems](figures/all/1e-5/lpbig_1e-5_pair.png)

## Semidefinite programs

SDPLIB (88) and the Mittelmann SDPs (6): 94 problems, 900 s limit. SCS 3.4.0's rows here are from core `9e403685`, its rows on the other sets from core `afb60b25` (MANIFEST.md). CVXOPT ran at its 1e-7 default feasibility tolerance.

<!-- table:sdp -->
| Solver | runs | 1e-4, all | 1e-4, largest quartile | 1e-6, all | 1e-6, largest quartile |
|---|---|---|---|---|---|
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-6 | 87/94 · 52.0 s | 22/24 · 319 s | 62/94 · 177 s | 9/24 · 1425 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-6 | 83/94 · 55.9 s | 19/24 · 332 s | 65/94 · 180 s | 10/24 · 1455 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 / 1e-6 | 83/94 · 62.7 s | 19/24 · 409 s | 60/94 · 190 s | 10/24 · 1350 s |
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 / 1e-6 | 81/94 · 74.3 s | 19/24 · 451 s | 54/94 · 282 s | 8/24 · 1731 s |
| SDPA | 1e-6 | 75/94 · 36.7 s | 20/24 · 46.7 s | 68/94 · 60.5 s | 20/24 · 46.7 s |
| Clarabel | 1e-8 | 71/94 · 61.9 s | 12/24 · 288 s | 69/94 · 68.3 s | 11/24 · 319 s |
| CVXOPT | 1e-6 | 66/94 · 104 s | 19/24 · 118 s | 66/94 · 104 s | 19/24 · 118 s |
<!-- /table:sdp -->

1e-4, all problems:

![sdp 1e-4 all problems](figures/all/1e-4/sdp_1e-4_pair.png)

1e-6, all problems:

![sdp 1e-6 all problems](figures/all/1e-6/sdp_1e-6_pair.png)

## Infeasible problems

A solve is a verified infeasibility certificate, checked from the problem data at ten times the target. cuOpt's interface exposes no infeasibility certificate, so its infeasibility claims cannot be verified and it scores 0 by rule (it reported infeasibility on 23 of the 29 Netlib problems at each tolerance); the SCS documentation leaves it off these figures.

### Netlib infeasible LPs

29 problems, 300 s limit.

<!-- table:infeas -->
| Solver | runs | 1e-4, all | 1e-6, all | 1e-8, all |
|---|---|---|---|---|
| Clarabel | 1e-6 / 1e-6 / 1e-8 | 27/29 · 3.90 s | 27/29 · 3.90 s | 23/29 · 15.9 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-6 / 1e-8 | 27/29 · 5.26 s | 26/29 · 6.28 s | 27/29 · 5.45 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-6 / 1e-8 | 26/29 · 6.15 s | 26/29 · 6.14 s | 26/29 · 6.13 s |
| HiGHS | 1e-7 / 1e-7 / 1e-8 | 25/29 · 9.10 s | 25/29 · 9.10 s | 24/29 · 13.0 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 / 1e-6 / 1e-8 | 25/29 · 9.18 s | 26/29 · 7.00 s | 26/29 · 7.45 s |
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 / 1e-6 / 1e-8 | 25/29 · 9.39 s | 26/29 · 6.98 s | 26/29 · 7.26 s |
| PIQP | 1e-6 / 1e-6 / 1e-8 | 24/29 · 12.0 s | 23/29 · 15.7 s | 21/29 · 25.5 s |
| PDLP (OR-Tools) | 1e-4 / 1e-6 / 1e-8 | 24/29 · 30.5 s | 24/29 · 30.6 s | 24/29 · 30.8 s |
| OSQP | 1e-4 / 1e-6 / 1e-8 | 16/29 · 72.1 s | 17/29 · 64.9 s | 15/29 · 88.8 s |
| cuOpt (GPU) | 1e-4 / 1e-6 / 1e-8 | 0/29 · 900 s | 0/29 · 900 s | 0/29 · 900 s |
<!-- /table:infeas -->

![infeasibility 1e-8](figures/all/infeas_1e-8/infeas_1e-8_pair.png)

### SDPLIB infeasible SDPs

4 problems, 900 s limit, at a target of 1e-4 (checked at 1e-3). `figures/all/` shows every solver from its 1e-4 run:

<!-- table:infsdp -->
| Solver | runs | 1e-4, all |
|---|---|---|
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 | 4/4 · 0.01 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 4/4 · 0.01 s |
| SDPA | 1e-4 | 4/4 · 0.02 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 | 4/4 · 0.03 s |
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 4/4 · 0.06 s |
| Clarabel | 1e-4 | 4/4 · 0.14 s |
| CVXOPT | 1e-4 | 4/4 · 0.16 s |
<!-- /table:infsdp -->

The SCS documentation's table and `figures/docs/` show SCS 3.4.0 from its 1e-4 runs, Clarabel from its 1e-8 run and SDPA and CVXOPT from their 1e-6 runs, the runs of their SDP rows:

<!-- table:infsdp_docs -->
| Solver | runs | 1e-4, all |
|---|---|---|
| SCS (CPU, MKL Pardiso) | 1e-4 | 4/4 · 0.01 s |
| SDPA | 1e-6 | 4/4 · 0.02 s |
| SCS (GPU, cuDSS) | 1e-4 | 4/4 · 0.03 s |
| Clarabel | 1e-8 | 4/4 · 0.13 s |
| CVXOPT | 1e-6 | 4/4 · 0.17 s |
<!-- /table:infsdp_docs -->

## What is in this folder

- [`merged/<family>/`](merged/): `results.jsonl` (every solve: all solvers, all tolerances, one row per dataset, problem and solver id, with the harness's own KKT or certificate residuals) and `manifest.json`, for `qp`, `lp`, `mittelmann`, `sdp`, `infeas` (Netlib infeasible) and `infsdp` (SDPLIB infeasible). Each is a run directory of the harness; the build's verified copies (`build/verified/<family>_<target>/` in the release archive) are these rows checked by the harness's `kkt_verify` at ten times each target, with promotion.
- [`figures/`](figures/): the build's four figure sets, each with its `geomean_summary.csv` and `verification_summary.csv` per plot: `docs/` (the SCS documentation's figures: SCS 3.4.0 and every other solver, all 354 LPs, bars ordered by verified solves), `all/` (every series, SCS 3.3.2 included), `cpu/` (the CPU series only) and `lp354/` (every series on all 354 LPs).
- [`tables/docs/`](tables/docs/): the reStructuredText tables of the SCS documentation and the values behind them; [`tables/build/`](tables/build/): the build's summary (`SUMMARY.md`, `summary.csv`), its checks (`CHECKS.txt`: 159 passed, 0 failed) and its assembly record (`assembly.json`: every source shard with its sha256).
- [`per_problem/`](per_problem/): one CSV per family and target, with each solver run's time and verified status per problem (the late rule is not applied there: a verified row slower than 1.01 x the limit is a failure in the figures and tables).
- [`configs/<campaign>/`](configs/): the launch specs and the YAML of every shard; [`diffs/`](diffs/): diffs of the harness commits these runs used that are not on the harness's master; [`evidence/`](evidence/) and [`records/`](records/): the records MANIFEST.md cites; [`tools/`](tools/): the scripts that assembled and check this folder, and the harness's figure script that drew the figures.
- `SHA256SUMS` (every file of the folder but itself and `CHECKS.txt`) and [`CHECKS.txt`](CHECKS.txt) (the output of `tools/check_folder.py`). A few text files name paths on the build machine; in this folder those paths are shortened to the archive's layout (`build/`, `raw_shards/`, ...) or to `<home>/`, and [`records/REDACTED.tsv`](records/REDACTED.tsv) lists each such file with its original, byte for byte, in the archive.

The complete archive (raw per-shard results with each container's host record, the SCS shards as merged for the QPLIB re-run, the verified runs, the build, the configs and the Modal logs) is the release asset `scs340_benchmarks_2026-12.tar.gz` of the release [`scs340-2026-12`](https://github.com/bodono/solver_benchmarks_results/releases/tag/scs340-2026-12); MANIFEST.md lists its contents and checksum.
