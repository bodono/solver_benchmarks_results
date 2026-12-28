# Solver benchmark campaign, December 2026 (SCS 3.4.0)

**Superseded.** An audit of the harness found faults that affect several solvers' rows here. Use [`../scs340_2026-12_corrected`](../scs340_2026-12_corrected/); [ERRATA.md](ERRATA.md) says what was wrong.

SCS 3.4.0 and SCS 3.3.2 (each on the CPU with MKL Pardiso and on the GPU with cuDSS), Clarabel, cpo3, CVXOPT, cuOpt, HiGHS, OSQP, PDLP (OR-Tools), PIQP, ProxQP and SDPA on standard QP, LP, SDP and infeasible test sets, run on Modal from 2026-12-01 to 2026-12-13 (cpo3 from 2026-12-11 to 2026-12-13; see [cpo3](#cpo3)). Every solver ran on the same hardware: the CPU solvers in 4-thread containers on AMD EPYC Zen 3 hosts (cpu family 25 model 1; cpo3 with its `threads` setting at 1), the GPU solvers (SCS with cuDSS, cuOpt) on an NVIDIA A100-SXM4-80GB with a Zen 3 host; a container on other hardware handed its job back, and each container's CPU, GPU and solver versions are recorded with its rows. Every row was produced in this campaign, for every solver; nothing is carried over from November.

Every solve is re-verified from the problem data against the KKT conditions at ten times the plot's target tolerance (an infeasibility claim needs a verified certificate), so a "solve" below means a verified solution, whatever the solver reported; time- or iteration-limited points that pass the check count as solves, and raw solver statuses are never used. A solve whose run time exceeds 1.01 x the time limit counts as a failure. Times are shifted geometric means of wall-clock time (shift 10 s), with each failure charged three times the time limit. Each run used the same general settings on every problem, infeasibility detection on; across a solver's runs only the tolerance varies. Every run is held to the plot's target. First-order solvers (SCS, OSQP, ProxQP, PDLP and cuOpt with its method forced to PDLP) are shown from their run at the plot's target; SCS, OSQP and ProxQP have their iteration limits raised to 10^6. Interior-point and simplex solvers are shown from their runs at their defaults, which for Clarabel (1e-8), PIQP, HiGHS (1e-7), SDPA (1e-7) and CVXOPT are at least as tight as every optimality target; cuOpt with its method forced to barrier ran once on the QPs, at its default tolerances, and that run is shown at every QP target. cpo3 is shown from its run at its defaults with `max_iters` 200 (Clarabel's default iteration limit), with 27 rows from a re-run on cpo3-org/cpo3#32 (see [cpo3](#cpo3)). Certificate tolerances are at the tighter of the target and the solver's default. On the Netlib infeasible LPs, PIQP is shown from its default run at 1e-4 and from its runs with the infeasibility tolerance at 1e-6 and 1e-8 at those targets; cpo3 likewise from its default run with its infeasibility tolerance at 1e-4 and 1e-6 and from its default run at 1e-8; HiGHS from its 1e-7 run at 1e-4 and 1e-6 and from its 1e-8 run at 1e-8; and Clarabel from its default run throughout. The figures leave out SCS 3.3.2 and cuOpt in its default concurrent mode, which races several methods on an LP; the tables keep both (cuOpt's as "cuOpt concurrent (GPU)"). The "runs" column of each table names the run of each column. Each SCS version ran once per problem and tolerance, so run-to-run noise is not measured: a difference of a few solves, or a few percent of time, may be noise.

See [MANIFEST.md](MANIFEST.md) for versions, commits, hardware, the re-runs and every check; [CHECKS.txt](CHECKS.txt) for the checks of this folder. The earlier campaigns have errata: [`../scs332_2026-11/ERRATA.md`](../scs332_2026-11/ERRATA.md) (November 2026, SCS 3.3.2) and [`../scs33_2026-09/ERRATA.md`](../scs33_2026-09/ERRATA.md) (September 2026, SCS 3.3.1).

Table cells read *verified solves / problems · shifted geometric mean time*. "Largest quartile" is the quarter of the family with the most nonzeros. Rows are ordered by verified solves, then time, in the first column. In the data, the solver ids `scs333_cpu_*` and `scs333_cudss_*` are SCS 3.4.0 and `scs332_*` are SCS 3.3.2.

## Two harness fixes in this campaign

- **QPLIB objectives** ([bodono/solver_benchmarks#162](https://github.com/bodono/solver_benchmarks/pull/162)). The harness's QPLIB loader counted every listed off-diagonal entry of the objective matrix twice; qplib.zib.de counts each once. 8 of the 19 QPLIB instances list such entries (8515, 8559, 8567, 8790, 8792, 8845, 8906 and 8991). Every solver was run again on the 8 at every tolerance with the fixed loader (shards with the suffix `_d60`), and those rows are the ones used here. The runs added later (the interior-point solvers' default runs, cuOpt with its method forced, and cpo3) used the fixed loader from the start. Posed the old way, 8559 and 8567 were copies of the Maros-Meszaros problems CVXQP1_L and CVXQP3_L, and 8515 was nonconvex; posed as on qplib.zib.de they are the QPLIB problems.
- **cuOpt free rows** ([bodono/solver_benchmarks#161](https://github.com/bodono/solver_benchmarks/pull/161)). The cuOpt adapter passed cuOpt constraint rows with no finite bound, and cuOpt stopped with a numerical error at iteration 0 on each of the 46 QPs that have one. cuOpt was run again on those 46 at every tolerance with the fixed adapter (shards with the suffix `_fr`): it verifies all 46 at every tolerance, and its QP counts go from 108 / 108 / 106 to 154 / 154 / 152 of 157 at 1e-4 / 1e-5 / 1e-6. cuOpt's runs with its method forced (barrier on the QPs, PDLP on the LPs and the Mittelmann set) ran later with the fixed adapter.

Both defects also affect the September and November campaigns; their errata (linked above) bound the effect on those folders. [MANIFEST.md](MANIFEST.md) gives the re-run shards, their checksums and the one setting deviation (Clarabel's `tol_infeas_rel` on 16 QPLIB rows, shown not to change them).

## Headline

The headline figures: the largest quartile of the QPs (40 problems) and of the LPs (89 of the 354), and the Mittelmann LP set (37), at 1e-4 and then at 1e-5, with the solvers of the SCS documentation's headline figures and cpo3 (`figures/readme/`; the documentation's own figures, without cpo3, are in `figures/docs/`). Each row shows a performance profile, the verified solves and the shifted geometric mean time.

![headline 1e-4](figures/readme/1e-4/landing_grid.png)

![headline 1e-5](figures/readme/1e-5/landing_grid_1e-5.png)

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
| cpo3 | 1e-8 | 156/157 · 1.39 s | 39/40 · 6.47 s | 154/157 · 1.93 s | 38/40 · 7.72 s | 152/157 · 2.13 s | 36/40 · 8.93 s |
| cuOpt concurrent (GPU) | 1e-4 / 1e-5 / 1e-6 | 154/157 · 1.28 s | 38/40 · 3.64 s | 154/157 · 1.28 s | 38/40 · 3.67 s | 152/157 · 1.89 s | 37/40 · 5.08 s |
| cuOpt barrier (GPU) | 1e-4 | 154/157 · 1.28 s | 38/40 · 3.64 s | 154/157 · 1.28 s | 38/40 · 3.64 s | 153/157 · 1.61 s | 38/40 · 3.64 s |
| PIQP default | 1e-8 | 152/157 · 2.75 s | 36/40 · 13.0 s | 152/157 · 2.75 s | 36/40 · 13.0 s | 152/157 · 2.75 s | 36/40 · 13.0 s |
| Clarabel | 1e-8 | 152/157 · 2.95 s | 37/40 · 11.5 s | 152/157 · 2.95 s | 37/40 · 11.5 s | 151/157 · 3.29 s | 36/40 · 13.8 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 152/157 · 3.48 s | 39/40 · 8.32 s | 151/157 · 4.72 s | 38/40 · 12.0 s | 148/157 · 6.09 s | 35/40 · 16.4 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 152/157 · 3.59 s | 39/40 · 7.44 s | 151/157 · 4.47 s | 38/40 · 9.59 s | 148/157 · 6.15 s | 35/40 · 14.2 s |
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 150/157 · 5.26 s | 40/40 · 8.00 s | 146/157 · 6.91 s | 36/40 · 14.5 s | 145/157 · 7.73 s | 35/40 · 14.5 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 149/157 · 5.64 s | 38/40 · 12.3 s | 145/157 · 7.47 s | 36/40 · 16.1 s | 142/157 · 9.48 s | 32/40 · 26.0 s |
| OSQP | 1e-4 / 1e-5 / 1e-6 | 140/157 · 9.70 s | 31/40 · 31.9 s | 137/157 · 12.7 s | 31/40 · 37.0 s | 126/157 · 23.8 s | 31/40 · 41.9 s |
| ProxQP | 1e-4 / 1e-5 / 1e-6 | 116/157 · 30.0 s | 17/40 · 182 s | 112/157 · 34.9 s | 17/40 · 185 s | 113/157 · 33.1 s | 15/40 · 224 s |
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
| cpo3 | 1e-8 | 348/354 · 3.31 s | 84/89 · 16.0 s | 348/354 · 3.31 s | 84/89 · 16.0 s | 347/354 · 3.44 s | 83/89 · 17.1 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 344/354 · 5.33 s | 85/89 · 18.5 s | 341/354 · 7.29 s | 82/89 · 25.0 s | 333/354 · 9.81 s | 77/89 · 36.8 s |
| HiGHS | 1e-7 | 341/354 · 5.28 s | 76/89 · 32.4 s | 341/354 · 5.28 s | 76/89 · 32.4 s | 341/354 · 5.28 s | 76/89 · 32.4 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 341/354 · 6.32 s | 82/89 · 26.3 s | 337/354 · 8.47 s | 79/89 · 37.8 s | 331/354 · 10.8 s | 75/89 · 46.8 s |
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 338/354 · 5.77 s | 82/89 · 18.7 s | 332/354 · 8.04 s | 81/89 · 24.0 s | 324/354 · 10.8 s | 76/89 · 33.4 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 336/354 · 6.83 s | 80/89 · 27.8 s | 328/354 · 9.07 s | 75/89 · 39.0 s | 318/354 · 12.9 s | 70/89 · 53.1 s |
| Clarabel | 1e-8 | 335/354 · 8.74 s | 73/89 · 62.4 s | 334/354 · 8.98 s | 73/89 · 62.4 s | 329/354 · 10.1 s | 72/89 · 64.6 s |
| PIQP default | 1e-8 | 322/354 · 8.55 s | 61/89 · 56.2 s | 319/354 · 9.12 s | 60/89 · 58.2 s | 315/354 · 9.92 s | 58/89 · 62.7 s |
| cuOpt concurrent (GPU) | 1e-4 / 1e-5 / 1e-6 | 298/354 · 11.5 s | 52/89 · 63.8 s | 291/354 · 13.3 s | 48/89 · 77.3 s | 282/354 · 16.1 s | 42/89 · 108 s |
| PDLP (OR-Tools) | 1e-4 / 1e-5 / 1e-6 | 285/354 · 25.7 s | 45/89 · 157 s | 267/354 · 36.2 s | 39/89 · 213 s | 266/354 · 38.8 s | 40/89 · 225 s |
| OSQP | 1e-4 / 1e-5 / 1e-6 | 263/354 · 41.9 s | 44/89 · 223 s | 222/354 · 73.2 s | 33/89 · 346 s | 178/354 · 129 s | 20/89 · 470 s |
| cuOpt PDLP (GPU) | 1e-4 / 1e-5 / 1e-6 | 212/354 · 55.5 s | 47/89 · 89.4 s | 224/354 · 47.0 s | 52/89 · 68.5 s | 239/354 · 38.6 s | 51/89 · 75.3 s |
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

Hans Mittelmann's LP benchmark set: 37 problems, 1800 s limit. The runner's clock for a worker started before the problem was loaded, so loading counted against the limit. Loading took long enough to matter only on a few of these problems: on Dual2_5000 and dlr2 a run could be stopped before it had used its full 1800 s, and possibly on L2CTA3D and thk_48. The rows stand as recorded; the harness gives later campaigns the full limit ([bodono/solver_benchmarks#158](https://github.com/bodono/solver_benchmarks/pull/158)). The runs added later on this set (Clarabel and PIQP at their defaults, OSQP, and cuOpt with its method forced to PDLP) ran on the same runner as the earlier rows, so loading counted against their limit too; cpo3's rows, run on a later harness, had the full limit ([cpo3](#cpo3)). OSQP ran on this set at 1e-4 and 1e-5. Six one-problem runs have no row because their container ran out of its 64 GiB of memory; each counts as a failure, through a row added in `merged/mittelmann/` that says so: Clarabel on L1_sixm250obs at 1e-4 and on L1_sixm1000obs at 1e-6 and at its 1e-8 default, and cpo3 on L1_sixm1000obs at 1e-4, at 1e-6 and at its defaults.

<!-- table:mittelmann -->
| Solver | runs | 1e-4, all | 1e-4, largest quartile | 1e-5, all | 1e-5, largest quartile |
|---|---|---|---|---|---|
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 / 1e-5 | 30/37 · 152 s | 5/10 · 1216 s | 26/37 · 264 s | 3/10 · 1681 s |
| cpo3 | 1e-8 | 28/37 · 270 s | 4/10 · 1731 s | 28/37 · 270 s | 4/10 · 1731 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-5 | 27/37 · 178 s | 3/10 · 1599 s | 25/37 · 253 s | 3/10 · 1718 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-5 | 27/37 · 228 s | 3/10 · 2312 s | 25/37 · 336 s | 3/10 · 2529 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 / 1e-5 | 27/37 · 238 s | 4/10 · 2014 s | 24/37 · 391 s | 3/10 · 2553 s |
| cuOpt concurrent (GPU) | 1e-4 / 1e-5 | 25/37 · 110 s | 5/10 · 418 s | 16/37 · 412 s | 3/10 · 1150 s |
| cuOpt PDLP (GPU) | 1e-4 / 1e-5 | 24/37 · 123 s | 6/10 · 241 s | 21/37 · 202 s | 4/10 · 701 s |
| Clarabel | 1e-8 | 21/37 · 743 s | 2/10 · 3454 s | 21/37 · 743 s | 2/10 · 3454 s |
| PDLP (OR-Tools) | 1e-4 / 1e-5 | 18/37 · 739 s | 2/10 · 3847 s | 14/37 · 1207 s | 1/10 · 4686 s |
| OSQP | 1e-4 / 1e-5 | 17/37 · 1146 s | 1/10 · 4490 s | 14/37 · 1673 s | 1/10 · 4839 s |
| HiGHS | 1e-7 | 15/37 · 1697 s | 1/10 · 3509 s | 15/37 · 1697 s | 1/10 · 3509 s |
| PIQP default | 1e-8 | 12/37 · 1384 s | 1/10 · 3841 s | 12/37 · 1384 s | 1/10 · 3841 s |
<!-- /table:mittelmann -->

1e-4, all problems:

![lpbig 1e-4 all problems](figures/all/1e-4/lpbig_1e-4_pair.png)

1e-5, all problems:

![lpbig 1e-5 all problems](figures/all/1e-5/lpbig_1e-5_pair.png)

## Semidefinite programs

SDPLIB (88) and the Mittelmann SDPs (6): 94 problems, 900 s limit. SCS 3.4.0's rows here are from core `9e403685`, its rows on the other sets from core `afb60b25` (MANIFEST.md). Clarabel, SDPA and CVXOPT are shown from their runs at their defaults (Clarabel 1e-8; SDPA 1e-7; CVXOPT abstol 1e-7, reltol 1e-6, feastol 1e-7); their runs at 1e-4 and 1e-6 (CVXOPT's with its default 1e-7 feasibility tolerance) are in `merged/`.

<!-- table:sdp -->
| Solver | runs | 1e-4, all | 1e-4, largest quartile | 1e-6, all | 1e-6, largest quartile |
|---|---|---|---|---|---|
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-6 | 87/94 · 52.0 s | 22/24 · 319 s | 62/94 · 177 s | 9/24 · 1425 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-6 | 83/94 · 55.9 s | 19/24 · 332 s | 65/94 · 180 s | 10/24 · 1455 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 / 1e-6 | 83/94 · 62.7 s | 19/24 · 409 s | 60/94 · 190 s | 10/24 · 1350 s |
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 / 1e-6 | 81/94 · 74.3 s | 19/24 · 451 s | 54/94 · 282 s | 8/24 · 1731 s |
| Clarabel | 1e-8 | 71/94 · 61.9 s | 12/24 · 288 s | 69/94 · 68.3 s | 11/24 · 319 s |
| CVXOPT default | 1e-6 | 67/94 · 102 s | 19/24 · 117 s | 67/94 · 102 s | 19/24 · 117 s |
| SDPA | 1e-7 | 61/94 · 93.2 s | 15/24 · 144 s | 60/94 · 99.1 s | 15/24 · 144 s |
<!-- /table:sdp -->

1e-4, all problems:

![sdp 1e-4 all problems](figures/all/1e-4/sdp_1e-4_pair.png)

1e-6, all problems:

![sdp 1e-6 all problems](figures/all/1e-6/sdp_1e-6_pair.png)

## Infeasible problems

A solve is a verified infeasibility certificate, checked from the problem data at ten times the target. cuOpt's interface exposes no infeasibility certificate, so its infeasibility claims cannot be verified and it scores 0 by rule (it reported infeasibility on 23 of the 29 Netlib problems at each tolerance); only its concurrent mode ran on these problems, so it is in the table below and in no figure here, and the SCS documentation, which shows cuOpt only with its method forced, leaves it off its infeasibility figures and table.

### Netlib infeasible LPs

29 problems, 300 s limit.

<!-- table:infeas -->
| Solver | runs | 1e-4, all | 1e-6, all | 1e-8, all |
|---|---|---|---|---|
| cpo3 | 1e-8, inf tol 1e-4 / 1e-8, inf tol 1e-6 / 1e-8 | 27/29 · 3.66 s | 27/29 · 3.66 s | 27/29 · 3.66 s |
| PIQP default | 1e-8 / 1e-8, inf tol 1e-6 / 1e-8, inf tol 1e-8 | 27/29 · 3.77 s | 24/29 · 12.0 s | 18/29 · 45.7 s |
| Clarabel | 1e-8 | 27/29 · 3.92 s | 27/29 · 3.92 s | 23/29 · 15.9 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 / 1e-6 / 1e-8 | 27/29 · 5.26 s | 26/29 · 6.28 s | 27/29 · 5.45 s |
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 / 1e-6 / 1e-8 | 26/29 · 6.15 s | 26/29 · 6.14 s | 26/29 · 6.13 s |
| HiGHS | 1e-7 / 1e-7 / 1e-8 | 25/29 · 9.10 s | 25/29 · 9.10 s | 24/29 · 13.0 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 / 1e-6 / 1e-8 | 25/29 · 9.18 s | 26/29 · 7.00 s | 26/29 · 7.45 s |
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 / 1e-6 / 1e-8 | 25/29 · 9.39 s | 26/29 · 6.98 s | 26/29 · 7.26 s |
| PDLP (OR-Tools) | 1e-4 / 1e-6 / 1e-8 | 24/29 · 30.5 s | 24/29 · 30.6 s | 24/29 · 30.8 s |
| OSQP | 1e-4 / 1e-6 / 1e-8 | 16/29 · 72.1 s | 17/29 · 64.9 s | 15/29 · 88.8 s |
| cuOpt concurrent (GPU) | 1e-4 / 1e-6 / 1e-8 | 0/29 · 900 s | 0/29 · 900 s | 0/29 · 900 s |
<!-- /table:infeas -->

![infeasibility 1e-8](figures/all/infeas_1e-8/infeas_1e-8_pair.png)

### SDPLIB infeasible SDPs

4 problems, 900 s limit, at a target of 1e-4 (checked at 1e-3). Every figure set shows SCS from its 1e-4 runs and Clarabel, SDPA and CVXOPT from their default runs, the runs of their SDP rows:

<!-- table:infsdp -->
| Solver | runs | 1e-4, all |
|---|---|---|
| SCS 3.4.0 (CPU, MKL Pardiso) | 1e-4 | 4/4 · 0.01 s |
| SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 4/4 · 0.01 s |
| SDPA | 1e-7 | 4/4 · 0.02 s |
| SCS 3.4.0 (GPU, cuDSS) | 1e-4 | 4/4 · 0.03 s |
| SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 4/4 · 0.06 s |
| Clarabel | 1e-8 | 4/4 · 0.13 s |
| CVXOPT default | 1e-6 | 4/4 · 0.17 s |
<!-- /table:infsdp -->

## cpo3

cpo3 (`cpo3-org/cpo3`, main at commit `3d20e201`, version string 0.0.1, built on Modal from that commit; each row records its commit, and 27 rows are at `2f8d9da9`, see Re-run below) ran on the QP, LP, Mittelmann and Netlib infeasible sets, in its own containers with the same 4-thread cap on the same host type. It has no positive semidefinite cone, so it did not run on the SDPs or the SDPLIB infeasible SDPs.

- **Settings**: cpo3's defaults (all five tolerances 1e-8) with `max_iters` 200, Clarabel's default iteration limit (cpo3's was 100 at `3d20e201` and is 200 since [cpo3-org/cpo3#31](https://github.com/cpo3-org/cpo3/pull/31)), `threads` 1 and the family's time limit; on the Netlib infeasible LPs also with `tol_infeas_abs` 1e-4 and 1e-6 (`cpo3_inf4_1e-8`, `cpo3_inf6_1e-8`), the tighter of target and default. Its runs at 1e-4 and 1e-6 set `tol_feas`, `tol_gap_abs`, `tol_gap_rel` and `tol_infeas_abs` to the run's tolerance (as the harness sets Clarabel's), with `max_iters` 200 and `tol_infeas_rel` 1e-8. The same settings on every problem.
- **Runs**: at its defaults (`cpo3_1e-8`) and at 1e-4 and 1e-6 on the QPs, the LPs and the Mittelmann set; on the Netlib infeasible LPs at 1e-4, 1e-6 and 1e-8 (the 1e-8 run is the defaults run) and the two certificate variants. The tables and figures show the defaults run, held to each plot's target; on the Netlib infeasible LPs `cpo3_inf4_1e-8` at 1e-4, `cpo3_inf6_1e-8` at 1e-6 and `cpo3_1e-8` at 1e-8. The other runs are in `merged/` and `per_problem/`.
- **Re-run**: In `cpo3_1e-8` on the QPs, the LPs and the Mittelmann set and in the two certificate variants on the Netlib infeasible LPs, 27 rows are from a re-run at `2f8d9da9`, then the head of [cpo3-org/cpo3#32](https://github.com/cpo3-org/cpo3/pull/32), which returns the best iterate at the iteration and time limits and after a numerical breakdown. They are the rows of those series that failed verification at ten times the series tolerance at `3d20e201`, other than the four the harness killed. (L1_sixm1000obs ran out of memory and has no row.) The re-run used the same settings, harness and host type (campaign `scs340_cpo3_patch`). Each such row names its commit and, in `metadata.splice`, the row it replaced, which stays in the release archive. cpo3-org/cpo3#31 and #32 were merged on 2026-12-14, #32 as `0df5cb0b` after a rebase onto #31, so `2f8d9da9` is no longer on a cpo3 branch and is kept as the tag [`scs340-benchmarks-2026-12`](https://github.com/cpo3-org/cpo3/tree/scs340-benchmarks-2026-12) in cpo3-org/cpo3; `0df5cb0b`'s only code change from it is #31's default `max_iters`, the value the re-run set.
- **Threads**: cpo3's `threads` setting was 1 in every run, inside the containers' 4-thread cap. Before the runs, cpo3 solved 10 problems at 1 and at 4 threads (at 1e-6, in the same container kinds as its runs); on the 8 chosen in advance to decide, both settings gave the same verified solves, and 1 thread took 0.36 and 0.38 of the 4-thread time on the two container sizes' problems (time-weighted; 0.37 combined). The rows are in [`evidence/cpo3_threads/rows.tsv`](evidence/cpo3_threads/rows.tsv).
- **Clock**: cpo3 ran on a later harness ([bodono/solver_benchmarks#164](https://github.com/bodono/solver_benchmarks/pull/164), cpo3's build from a commit), which includes [#158](https://github.com/bodono/solver_benchmarks/pull/158): its clock starts when the solve starts. The other solvers' rows ran on the harness whose clock included loading the problem (see the Mittelmann set above). With a 300 s limit loading matters little; on the Mittelmann set cpo3 had its full 1800 s on the few problems where loading took long (Dual2_5000 and dlr2, possibly L2CTA3D and thk_48), and the other solvers did not.

<!-- table:cpo3_run -->
cpo3: 1,786 rows in 68 shards (9 launches), 105 containers, first started 2026-12-11T10:43:23Z, last ended 2026-12-12T23:24:25Z; host types 25/1, container threads 4, exit statuses 0, none (none: a container with no end line, stopped from outside, by preemption or by running out of memory); 3 one-problem shards have no row, out of memory (L1_sixm1000obs at 1e-6, L1_sixm1000obs at 1e-4, L1_sixm1000obs at its defaults), each counted as a failure. Re-run on cpo3-org/cpo3#32 at `2f8d9da9`: 27 rows in 27 shards (2 launches), 30 containers, first started 2026-12-13T18:23:22Z, last ended 2026-12-13T19:31:28Z; host types 25/1, container threads 4, exit statuses 0, none (`records/cpo3_shards.tsv`).
<!-- /table:cpo3_run -->

## What is in this folder

- [`merged/<family>/`](merged/): `results.jsonl` (every solve: all solvers, all tolerances, one row per dataset, problem and solver id, with the harness's own KKT or certificate residuals) and `manifest.json`, for `qp`, `lp`, `mittelmann`, `sdp`, `infeas` (Netlib infeasible) and `infsdp` (SDPLIB infeasible). Each is a run directory of the harness; the verified copies in the release archive are these rows checked by the harness's `kkt_verify` at ten times each target, with promotion: `build/verified/<family>_<target>/` holds the build's, and for `qp`, `lp`, `mittelmann` and `infeas`, whose rows here include cpo3's, `build_cpo3/verified/<family>_<target>/` holds the build's verified rows byte for byte followed by cpo3's (`mittelmann` is `lpbig` in both).
- [`figures/`](figures/): five figure sets, each with its `geomean_summary.csv` and `verification_summary.csv` per plot. Every figure pairs a performance profile with two bar charts, the verified solves and the shifted geometric mean time.
  - `docs/`: the SCS documentation's figures, the build's as built (SCS 3.4.0 and every other solver but cpo3, cuOpt only with its method forced, all 354 LPs, bars ordered by verified solves).
  - `readme/`: the headline figures above and those of the repository's front page; the `docs/` figures (the same plots, problem sets and runs) with cpo3 added.
  - `all/`: every series but SCS 3.3.2 and cuOpt's default concurrent mode, cpo3 included.
  - `cpu/`: the CPU series of `all/` (no SCS with cuDSS and no cuOpt).
  - `lp354/`: the series of `all/` on all 354 LPs.

  `all/`, `cpu/`, `lp354/` and `readme/` highlight no solver (each solver has one colour, the same in every plot), and every number in them that is not cpo3's is the build's ([`tables/cpo3/`](tables/cpo3/): the cpo3 stage's record and checks). The scripts are in the release archive. `build_tools/build.py` wrote the figure inputs (`build/figin/`). `build_tools/run_all.sh` drew `docs/` through `build_tools/mkfig.py` and the harness's `make_figures.py` (also here, `tools/harness_a3343b36/make_figures.py`). `tools/build_cpo3.py` drew `all/`, `cpu/` and `lp354/` from `build_cpo3/figin/`, and `tools/make_readme_figs.py` drew `readme/`; both drew through `tools/mkfig_readme.py` (labels, colours, no highlight) and the same `mkfig.py`.
- [`tables/docs/`](tables/docs/): the tables of the SCS documentation's benchmarks page as they are on the page, one reStructuredText list-table per file, and `fill_log.json`, every number fill.py wrote and the build file it read it from (`docs_tables/fill.py` in the release archive writes it again from `build/fig_docs/` and `build/figin/`). The page's text, captions and some labels were edited by hand after the fill; its numbers were not; [`tables/build/`](tables/build/): the build's summary (`SUMMARY.md`, `summary.csv`), its checks (`CHECKS.txt`: 187 passed, 0 failed) and its assembly record (`assembly.json`: every source shard with its sha256). They are the build's, from before cpo3's rows were added: its check that `merged/` holds no cpo3 id is about the build's rows.
- [`per_problem/`](per_problem/): one CSV per family and target, with each solver run's time and verified status per problem (the late rule is not applied there: a verified row slower than 1.01 x the limit is a failure in the figures and tables).
- [`configs/<campaign>/`](configs/): the launch specs and the YAML of every shard; [`diffs/`](diffs/): diffs of the harness commits these runs used that are not on the harness's master; [`evidence/`](evidence/) and [`records/`](records/): the records MANIFEST.md cites; [`tools/`](tools/): the scripts that assembled and check this folder, and the harness's figure script that drew the figures (`tools/harness_a3343b36/make_figures.py`).
- `SHA256SUMS` (every file of the folder but itself and `CHECKS.txt`) and [`CHECKS.txt`](CHECKS.txt) (the output of `tools/check_folder.py`). A few text files name paths on the build machine; in this folder those paths are shortened to the archive's layout (`build/`, `raw_shards/`, ...) or to `<home>/`, and [`records/REDACTED.tsv`](records/REDACTED.tsv) lists each such file with its original, byte for byte, in the archive.

The complete archive (raw per-shard results with each container's host record, the SCS shards as merged for the QPLIB re-run, the verified runs, the build and the cpo3 stage built on it, the configs, the scripts that wrote the documentation's tables, and the Modal logs) is the release asset `scs340_benchmarks_2026-12.tar.gz` of the release [`scs340-2026-12`](https://github.com/bodono/solver_benchmarks_results/releases/tag/scs340-2026-12); MANIFEST.md lists its contents and checksum.
