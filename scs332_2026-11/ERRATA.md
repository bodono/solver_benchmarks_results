# Errata: November 2026 campaign (SCS 3.3.2)

Two defects in the benchmark harness this campaign ran ([bodono/solver_benchmarks](https://github.com/bodono/solver_benchmarks) master `7330423` plus runner-only commits, see [MANIFEST.md](MANIFEST.md)) affect its quadratic programs. Both are fixed on the harness's master.

1. **QPLIB objectives.** The QPLIB loader counted every listed off-diagonal entry of the objective matrix twice. qplib.zib.de counts each once. 8 of the 19 QPLIB instances list such entries: 8515, 8559, 8567, 8790, 8792, 8845, 8906 and 8991. This campaign posed those 8 with a different objective from the one qplib.zib.de publishes. Fixed by [bodono/solver_benchmarks#162](https://github.com/bodono/solver_benchmarks/pull/162).
2. **cuOpt free rows.** The cuOpt adapter passed cuOpt constraint rows with no finite bound. cuOpt stopped with a numerical error at iteration 0 on every QP that has such a row: 46 of the 157. Fixed by [#161](https://github.com/bodono/solver_benchmarks/pull/161).

The verification here checks each solver's return against the data of the problem it was given. Every verified solve on the 8 is a correct solve of the problem as posed. The error is in the posed problem, not in the solvers. The LP, Mittelmann LP, SDP and infeasibility results are unaffected: the QPLIB loader is used only by the QP set, and no cuOpt row outside the QP set has the error.

All 8 instances are in the QP set's largest quartile. So every "largest quartile" cell and panel of the QP set changes, including the QP panel of the headline grids. Section 1 recounts this folder's QP results with the 8 removed. This folder's rows cannot be corrected without running this campaign's solver versions again, so that recount is the honest bound for this campaign. Section 2 bounds cuOpt's QP counts. Corrected rows for every series, from the solver versions of that campaign, are in [`../scs340_2026-12`](../scs340_2026-12) (section 3). Section 4 records the replacement of the release archive in December 2026. Section 5 records an effect of a harness fix made after this campaign: SCS's QP rows on the 46 problems with free rows ran with those rows in SCS's box cone.

The errata paragraph at the top of [README.md](README.md) was added to it by hand in December 2026, after publication. `tools/make_readme.py`, which writes the README, was not changed and does not write the paragraph, so a re-run of it omits the paragraph: it gives back the README as published (sha256 `7828ec352c09d9d407a3d9e1d12a9c813f8dacb0fd92978408d747ea3d9aacd1`; checked byte for byte on 2026-12-10). No other file of this folder records a sha256 of README.md or of `tools/make_readme.py`.

## 1. The 8 QPLIB instances with off-diagonal objective entries

**Cause.** `problem_classes/qplib.py` (blob `b6b9daf` at every commit this campaign ran) mirrored the listed triangle of the objective matrix (`P + triu(P, 1).T`). As a result, each listed off-diagonal entry counted twice. [#162](https://github.com/bodono/solver_benchmarks/pull/162), merged as `5ce75630bbf9930ab18fc2daeeb06c977e06bbff`, counts each once, as qplib.zib.de does. The other 11 QPLIB instances list no off-diagonal objective entry. The Maros-Meszaros problems are read by another loader. Neither is affected.

**Objectives.** The table compares three values for each instance: qplib.zib.de's published optimum, Clarabel 0.11.1's 1e-6 row in this folder (the problem as posed here), and Clarabel 0.11.1's 1e-6 row in `scs340_2026-12` (the corrected posing). The difference *d* is |objective - published| / max(1, |published|).

| Instance | qplib.zib.de | As posed here | *d* | Corrected posing | *d* |
|---|---|---|---|---|---|
| 8515 | 319.9999887 | -0.005695 (verified at 1e-3 only) | 1.0 | 319.9999887 | 2.5e-11 |
| 8559 | 74223239.83 | 108704802.4 | 0.46 | 74223242.86 | 4.1e-8 |
| 8567 | 78965987.95 | 115711135.7 | 0.47 | 78965996.63 | 1.1e-7 |
| 8790 | -0.00015624 | -0.4346688 | 0.43 | -0.0001562421 | 2.1e-9 |
| 8792 | 3593.516294 | 1.900968 | 1.0 | 3593.517087 | 2.2e-7 |
| 8845 | 10907992.49 | 13453126.27 | 0.23 | 10907995.90 | 3.1e-7 |
| 8906 | 2699111.513 | 3014986.983 | 0.12 | 2699120.083 | 3.2e-6 |
| 8991 | -0.00166787 | -1.204483 | 1.2 | -0.001667867 | 2.6e-9 |

**Two consequences of the old posing:**

- **Duplicate problems.** Posed the old way, QPLIB 8559 and 8567 were the Maros-Meszaros problems CVXQP1_L and CVXQP3_L. Some solver ids are verified optimal at 1e-5 on both problems of a pair: 13 ids for 8559 and 14 for 8567. Their two objectives agree to 3.2e-6 and 2.4e-6, and Clarabel's and PIQP's 1e-6 rows agree to 1.2e-14. So the 157 QPs were 155 distinct problems, and a series that solved CVXQP1_L or CVXQP3_L and its copy counted that one problem twice.
- **8515 was nonconvex.** Posed the old way, 8515 was CUTEst BLOWEYA, a nonconvex QP: the smallest eigenvalue of its objective matrix is -1.5625e-8. QPLIB 8515 as qplib.zib.de poses it is convex.

**Rows, tables and figures affected:**

- **Rows.** `merged/qp/results.jsonl` has 168 rows on the 8: every one of the 21 QP solver ids has a row on each instance. These ids are `clarabel_1e-4` and `_1e-6`; `cuopt`, `osqp`, `proxqp`, `scs_cpu` and `scs_cudss` at 1e-4, 1e-5 and 1e-6; and `highs` and `piqp` at 1e-4 and 1e-6. The rows come from 24 shards. Each of `per_problem/qp.csv`, `qp_1e-5.csv` and `qp_1e-6.csv` has the 8 lines.
- **Tables.**
  - The QP tables of [README.md](README.md): the family table and both by-data-set tables. Their QPLIB column changes, and their Maros-Meszaros column does not.
  - `tables/tables.rst`.
  - The QP block of `tables/table_sens.rst`, which repeats the family table's largest-quartile cells at 1e-4 and 1e-5.
  - The QP column of `tables/table_accuracy.rst`. Its medians are over verified solves that include the 8. They are not recounted here.
  - The `qp` rows of `tables/all_geomean_summary_1e-{4,5,6}.csv` and `tables/geomean_summary_1e-{4,5,6}.csv`.
- **Figures.**
  - In `figures/all/`: `grid_1e-4.png`, `grid_1e-5.png`, `qp_1e-4_pair.png`, `qp_1e-4_pair_largest.png`, `qp_1e-5_pair.png`, `qp_1e-5_pair_largest.png`, `qp_1e-6_pair.png` and `qp_1e-6_pair_largest.png`.
  - In `figures/site/`: `landing_grid.png`, `landing_grid_1e-5.png`, `qp_1e-4_pair.png` and `qp_1e-6_pair_largest.png`.
  - The repository's top-level README, which showed this folder's `grid_1e-4.png` as its headline until `scs340_2026-12` replaced it there (December 2026).

**Recount without the 8.** The recount uses the rules of the README. Each series is shown from the run that the README names for the plot's tolerance. A solve is verified at ten times that tolerance and finishes before the limit plus 60 s. The shifted geometric mean uses a shift of 10 s and charges each failure 900 s. "Largest quartile" is the README's quartile of 40 problems (nnz_a + nnz_p at least 55,480), which contains all 8. Without the 8, the quartile is its other 32 problems. Before it removes the 8, the recount reproduces all 80 QP cells of the README. Its means use the times in `per_problem/`, which are rounded to 0.01 s, and they lie within 0.012 s of the published means (`tables/all_geomean_summary_*.csv`). Each cell below reads *published → without the 8*: of 157 → of 149 for all problems, and of 40 → of 32 for the largest quartile.

| Solver | 1e-4, all | 1e-4, largest quartile | 1e-5, all | 1e-5, largest quartile | 1e-6, all | 1e-6, largest quartile |
|---|---|---|---|---|---|---|
| Clarabel | 153/157 · 2.7 s → 145/149 · 2.8 s | 38/40 · 10.2 s → 30/32 · 13.2 s | 152/157 · 2.8 s → 144/149 · 2.9 s | 37/40 · 10.7 s → 29/32 · 13.9 s | 148/157 · 4.1 s → 141/149 · 3.8 s | 34/40 · 17.2 s → 27/32 · 19.1 s |
| PIQP | 151/157 · 3.5 s → 144/149 · 3.1 s | 35/40 · 16.7 s → 28/32 · 17.5 s | 151/157 · 3.5 s → 144/149 · 3.1 s | 35/40 · 16.7 s → 28/32 · 17.5 s | 151/157 · 3.5 s → 144/149 · 3.1 s | 35/40 · 16.7 s → 28/32 · 17.5 s |
| SCS (GPU, cuDSS) | 148/157 · 6.3 s → 140/149 · 6.4 s | 40/40 · 7.8 s → 32/32 · 9.1 s | 146/157 · 7.5 s → 138/149 · 7.7 s | 38/40 · 12.1 s → 30/32 · 14.8 s | 141/157 · 10.5 s → 134/149 · 10.1 s | 34/40 · 21.2 s → 27/32 · 21.9 s |
| SCS (CPU, MKL Pardiso) | 144/157 · 7.7 s → 136/149 · 7.9 s | 37/40 · 15.9 s → 29/32 · 19.7 s | 142/157 · 8.4 s → 134/149 · 8.6 s | 34/40 · 22.5 s → 26/32 · 29.2 s | 141/157 · 9.5 s → 134/149 · 9.1 s | 33/40 · 23.5 s → 26/32 · 25.0 s |
| OSQP | 138/157 · 10.9 s → 130/149 · 11.0 s | 32/40 · 29.6 s → 24/32 · 37.7 s | 131/157 · 16.1 s → 124/149 · 16.0 s | 31/40 · 37.1 s → 24/32 · 42.8 s | 121/157 · 27.8 s → 114/149 · 28.0 s | 30/40 · 42.6 s → 23/32 · 48.3 s |
| cuOpt (GPU) | 109/157 · 32.8 s → 103/149 · 33.3 s | 32/40 · 19.9 s → 26/32 · 18.9 s | 109/157 · 32.8 s → 103/149 · 33.3 s | 32/40 · 19.8 s → 26/32 · 18.9 s | 104/157 · 38.0 s → 99/149 · 37.5 s | 28/40 · 32.2 s → 23/32 · 28.8 s |
| HiGHS | 107/157 · 47.0 s → 105/149 · 41.8 s | 17/40 · 258.9 s → 15/32 · 243.7 s | 97/157 · 57.8 s → 95/149 · 52.2 s | 13/40 · 302.0 s → 11/32 · 295.5 s | 84/157 · 81.5 s → 82/149 · 75.3 s | 10/40 · 355.9 s → 8/32 · 362.8 s |
| ProxQP | 94/157 · 73.5 s → 93/149 · 65.0 s | 12/40 · 342.2 s → 11/32 · 297.1 s | 90/157 · 73.6 s → 89/149 · 65.2 s | 12/40 · 352.9 s → 11/32 · 308.6 s | 83/157 · 92.0 s → 82/149 · 82.6 s | 12/40 · 352.9 s → 11/32 · 308.6 s |

The QPLIB column of the by-data-set tables, published → without the 8 (of 19 → of 11):

| Solver | 1e-4 | 1e-6 |
|---|---|---|
| Clarabel | 17/19 · 23.7 s → 9/11 · 62.4 s | 14/19 · 40.7 s → 7/11 · 87.3 s |
| SCS (GPU, cuDSS) | 18/19 · 21.4 s → 10/11 · 48.1 s | 13/19 · 61.3 s → 6/11 · 129.5 s |
| SCS (CPU, MKL Pardiso) | 16/19 · 39.0 s → 8/11 · 106.7 s | 12/19 · 72.0 s → 5/11 · 169.0 s |
| PIQP | 13/19 · 61.9 s → 6/11 · 149.3 s | 13/19 · 61.9 s → 6/11 · 149.3 s |
| cuOpt (GPU) | 13/19 · 45.1 s → 7/11 · 68.3 s | 10/19 · 82.3 s → 5/11 · 118.0 s |
| OSQP | 12/19 · 69.4 s → 4/11 · 215.4 s | 11/19 · 92.7 s → 4/11 · 214.8 s |
| HiGHS | 7/19 · 361.6 s → 5/11 · 386.9 s | 3/19 · 491.1 s → 1/11 · 655.0 s |
| ProxQP | 3/19 · 555.5 s → 2/11 · 525.6 s | 3/19 · 569.9 s → 2/11 · 548.8 s |

**What each series loses.** A series loses exactly the instances among the 8 that it solved. The table lists the instances it did not solve, with their status in `per_problem/`, which is the verified status at ten times the plot's tolerance.

| Solver | Run shown at 1e-4 / 1e-5 / 1e-6 | Solved of the 8 at 1e-4 | at 1e-5 | at 1e-6 | Not solved |
|---|---|---|---|---|---|
| Clarabel | 1e-6 / 1e-6 / 1e-6 | 8 of 8 | 8 of 8 | 7 of 8 | 8515 `optimal_inaccurate` (1e-6) |
| PIQP | 1e-6 / 1e-6 / 1e-6 | 7 of 8 | 7 of 8 | 7 of 8 | 8515 `time_limit` (all three) |
| SCS (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 8 of 8 | 8 of 8 | 7 of 8 | 8515 `optimal_inaccurate` (1e-6) |
| SCS (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 8 of 8 | 8 of 8 | 7 of 8 | 8515 `optimal_inaccurate` (1e-6) |
| OSQP | 1e-4 / 1e-5 / 1e-6 | 8 of 8 | 7 of 8 | 7 of 8 | 8515 `dual_infeasible` (1e-5, 1e-6) |
| cuOpt (GPU) | 1e-4 / 1e-5 / 1e-6 | 6 of 8 | 6 of 8 | 5 of 8 | 8515 and 8790 `solver_error` (all three; free rows, section 2); 8991 `optimal_inaccurate` (1e-6) |
| HiGHS | 1e-6 / 1e-6 / 1e-6 | 2 of 8 | 2 of 8 | 2 of 8 | 8515, 8792, 8845, 8991 `time_limit`; 8559, 8790 `solver_error` (all three) |
| ProxQP | 1e-5 / 1e-6 / 1e-6 | 1 of 8 | 1 of 8 | 1 of 8 | 8559, 8567, 8906 `time_limit`; 8515, 8790, 8792, 8991 `optimal_inaccurate` (all three) |

**Order.** The bar charts order the solvers by shifted geometric mean time in each panel. The family table orders them by the mean at 1e-4 on all problems, and the by-data-set tables by the sum of the Maros-Meszaros and QPLIB means. Without the 8, these orders change:

- **Bar charts.** One panel changes: the largest quartile at 1e-4, which is the QP panel of `grid_1e-4.png` and `landing_grid.png` (and, until December 2026, of the top-level README's headline). Its order goes from SCS (GPU), Clarabel, SCS (CPU), PIQP, cuOpt, OSQP, HiGHS, ProxQP to SCS (GPU), Clarabel, PIQP, cuOpt, SCS (CPU), OSQP, HiGHS, ProxQP. Every other QP panel keeps its order.
- **Family table.** It keeps its order.
- **By-data-set table at 1e-4.** The order goes from Clarabel, SCS (GPU), SCS (CPU), PIQP, cuOpt, OSQP, HiGHS, ProxQP to SCS (GPU), Clarabel, cuOpt, SCS (CPU), PIQP, OSQP, HiGHS, ProxQP.
- **By-data-set table at 1e-6.** The order goes from Clarabel, PIQP, SCS (GPU), SCS (CPU), OSQP, cuOpt, HiGHS, ProxQP to Clarabel, SCS (GPU), PIQP, cuOpt, SCS (CPU), OSQP, ProxQP, HiGHS.

## 2. cuOpt and the QPs with free rows

**Cause.** The cuOpt adapter (`solver_benchmarks/solvers/cuopt_adapter.py`, blob `8e299ec7` at every commit this campaign ran) gave cuOpt every constraint row of the QP, including rows with both bounds infinite (free rows). 46 of the 157 QPs have at least one free row. 42 of them are Maros-Meszaros problems: AUG2D, AUG2DC, AUG3D, AUG3DC, DPKLO1, DTOC3, GENHS28, HS268, HS51, HS52, KSIP, LASER, LISWET1 to LISWET12, POWELL20, PRIMAL1 to PRIMAL4, PRIMALC1, PRIMALC2, PRIMALC5, PRIMALC8, QCAPRI, QPCSTAIR, QSTAIR, S268, STADAT1 to STADAT3, UBH1 and YAO. The other 4 are QPLIB 8515, 8616, 8790 and 8938. Every cuOpt row on these 46 problems is `solver_error` (cuOpt termination `NumericalError`) at 0 iterations: 138 rows, 46 at each of 1e-4, 1e-5 and 1e-6, from cuOpt 26.8.0 as recorded in the rows. Outside the 46, only QPLIB 9002 has that error (its 3 rows), and 9002 has no free row. No cuOpt row in the LP, Mittelmann LP or Netlib infeasible sets has it. [#161](https://github.com/bodono/solver_benchmarks/pull/161), merged as `9b02b394ae44ea6dece33b3dee995d4d9de567d3`, leaves free rows out, which does not change the problem. With that fix, cuOpt 26.10.1 verifies all 46 at every tolerance (`scs340_2026-12`). cuOpt 26.8.0 has not been run with the fix.

**Effect.** Here cuOpt solved none of the 46, so each of its QP counts is a count over the problems without free rows. Its counts are short by the number of the 46 that cuOpt 26.8.0 would verify with the fix. That number lies between 0 and 46 at each tolerance. On the 149 without the 8, it lies between 0 and 44. In the largest quartile, between 0 and 7, or between 0 and 5 without the 8. The free-row problems in the largest quartile are 8515, 8616, 8790, AUG2D, AUG2DC, DTOC3 and UBH1.

| Tolerance | All (published) | Without free rows | Without the 8 | Without the 8 or free rows | Largest quartile | Its problems without free rows | Largest without the 8 | Its problems without free rows |
|---|---|---|---|---|---|---|---|---|
| 1e-4 | 109 of 157 | 109 of 111 | 103 of 149 | 103 of 105 | 32 of 40 | 32 of 33 | 26 of 32 | 26 of 27 |
| 1e-5 | 109 of 157 | 109 of 111 | 103 of 149 | 103 of 105 | 32 of 40 | 32 of 33 | 26 of 32 | 26 of 27 |
| 1e-6 | 104 of 157 | 104 of 111 | 99 of 149 | 99 of 105 | 28 of 40 | 28 of 33 | 23 of 32 | 23 of 27 |

On Maros-Meszaros, cuOpt's 96 of 138 at 1e-4 and 1e-5 is every Maros-Meszaros problem without a free row. At 1e-6 the count is 94 of 138.

## 3. Corrected data: `scs340_2026-12`

The campaign in [`../scs340_2026-12`](../scs340_2026-12) re-ran every series on the 8 at every tolerance with #162's loader, and cuOpt on the 46 with #161. In that folder's `merged/` and tables, SCS 3.4.0 (core `afb60b25`) is shown on the QP, LP, Mittelmann LP and Netlib infeasible sets, and core `9e403685` on SDP and the SDPLIB infeasible set. The `9e403685` rows on the other sets, including its rows on the 8, are in that release's archive only. The two campaigns differ in these ways:

- **Versions.** Clarabel 0.11.1 and OSQP 1.1.3 are the versions used here. PIQP 0.8.1, ProxQP 0.8.4, HiGHS 1.16.1 and cuOpt 26.10.1 replace PIQP 0.6.4, ProxQP 0.7.3, HiGHS 1.15.1 and cuOpt 26.8.0.
- **SCS 3.3.2.** The SCS 3.3.2 rows there come from a threaded benchmark build of core `4f97b32d` (tag 3.3.2 plus cvxgrp/scs#534 and #536), not from this folder's build.
- **Settings and plot rules.** The settings add infeasibility tolerances at the tag for Clarabel, OSQP, PIQP and ProxQP (Clarabel's are in the note below) and 4 threads for Clarabel, PIQP and HiGHS. HiGHS is shown from its 1e-7 run. That folder's README and MANIFEST.md give the settings and plot rules.

There, the 8 verify as follows. Each series is shown from its plot run.

| Series | 1e-4 | 1e-5 | 1e-6 | Not solved |
|---|---|---|---|---|
| Clarabel | 8 of 8 | 8 of 8 | 8 of 8 | none |
| PIQP | 8 of 8 | 8 of 8 | 8 of 8 | none |
| cuOpt (GPU) | 8 of 8 | 8 of 8 | 8 of 8 | none |
| SCS 3.3.2 (CPU, MKL Pardiso) | 8 of 8 | 8 of 8 | 7 of 8 | 8845 (1e-6) |
| SCS 3.3.2 (GPU, cuDSS) | 8 of 8 | 7 of 8 | 7 of 8 | 8845 (1e-5); 8567 (1e-6) |
| SCS 3.4.0 (CPU, MKL Pardiso) | 8 of 8 | 8 of 8 | 7 of 8 | 8567 (1e-6) |
| SCS 3.4.0 (GPU, cuDSS) | 8 of 8 | 8 of 8 | 7 of 8 | 8567 (1e-6) |
| OSQP | 7 of 8 | 7 of 8 | 7 of 8 | 8515 |
| ProxQP | 5 of 8 | 4 of 8 | 4 of 8 | 8559, 8567, 8906; also 8515 at 1e-5 and 1e-6 |
| HiGHS | 2 of 8 | 2 of 8 | 2 of 8 | all but 8792 and 8906 |

On the 8, SCS 3.4.0 against SCS 3.3.2, problem by problem, is as follows:

- **CPU.** The two versions solve the same 8 at 1e-4 and 1e-5. At 1e-6, 3.4.0 gains 8845 and loses 8567.
- **GPU.** The two versions solve the same problems at 1e-4 and 1e-6. At 1e-5, 3.4.0 gains 8845.

**Clarabel's infeasibility tolerance on the 8.** Clarabel's re-run shards `qp_qplib_clarabel_1e-4_d60` and `qp_qplib_clarabel_1e-6_d60` hold 16 rows, the 8 at 1e-4 and at 1e-6. Their shard manifests are dated 2026-12-10 10:04:14Z and 10:06:16Z, and record these settings:

- `tol_infeas_rel` 1e-8.
- `tol_feas`, `tol_gap_abs`, `tol_gap_rel` and `tol_infeas_abs` at the tag.
- 4 threads and a 300 s limit.

They replace rows whose shard manifests are dated 2026-12-04 09:00:08Z and 09:19:22Z and record `tol_infeas_rel` equal to the tag. At 10:13Z that day, after those two shards had run, the campaign's config files were changed to `tol_infeas_rel` 1e-8 under its certificate rule. The two shards were not run again then because they held no infeasibility claim. All the other settings match. The difference does not change these rows:

- A local run with Clarabel 0.11.1 and the harness's adapter gave bit-identical results on all 16 with `tol_infeas_rel` at the tag and at 1e-8.
- Each of the 16 rows has the local run's status and iteration count, and their objectives agree to 1.3e-13 or better.

The rows were accepted as run and not re-run. In this folder's Clarabel runs, neither `tol_infeas_abs` nor `tol_infeas_rel` was set, so both were at Clarabel 0.11.1's default of 1e-8.

## 4. December 2026: the release archive replaced by a copy without internal notes

With the scs340-2026-12 release (December 2026), the release asset `scs332_benchmarks_2026-11.tar.gz` of the release `scs332-2026-11` was replaced by a copy with internal notes removed. The notes removed are of three kinds: personal attributions with message quotes and timestamps, Modal budget and spend records, and internal workflow ids. This archive held two of them:

- **Budget and spend.** The budget and spend figures in 7 of the Modal launch logs in `modal_logs/`. Each of those log lines keeps its other fields.
- **An attribution.** A parenthesized attribution (a name and a date) ended the `error` string of two rows: Clarabel's out-of-memory rows on the Mittelmann LPs, `L1_sixm1000obs` at 1e-4 (`clarabel_1e-4`) and `L1_sixm250obs` at 1e-6 (`clarabel_1e-6`). It was removed from every copy of those rows in the archive: `merged/lpbig/results.jsonl`, `verified/lpbig_1e-4/results.jsonl`, `verified/lpbig_1e-5/results.jsonl`, and the two Clarabel fill shards' `results.jsonl` under `raw_shards/scs332c/`. The two strings now end "counted as a failure". Every other field of the two rows is unchanged, and each line is still valid JSON.

No other data, status, timing or figure changed. Only characters were deleted, and each changed file keeps its line count. Every other file is byte for byte as before, and every member keeps its name, order, mode, owner and modification time. The copy adds one file, `REDACTED.md`, at the end of the archive. It lists each changed file and the kind of note removed from it.

| | sha256 | bytes |
|---|---|---:|
| before | `4fa2fe3dfbdf37327a07351b8b1f1a8d1509fe881f56b74cea683331043ccd96` | 28,700,810 |
| after | `a27258395ffeca89e51252c624e0b06cec9edcfc0f319c25909d96762af5d5fc` | 28,072,939 |

In this folder, the same attribution was removed from the same two rows of `merged/mittelmann/results.jsonl`. That file equals the archive's `merged/lpbig/results.jsonl` byte for byte, before the change and after it. The attribution was also removed from the string in `tools/assemble2.py` that writes those two errors, and from comments in `tools/assemble2.py`, `tools/bench_modal.py`, `tools/figures_tables.sh`, `tools/launch_g2.sh` and `tools/make_spec_controlled.py`. Apart from that string, the scripts' code is unchanged.

## 5. SCS and the QPs with free rows

At every commit this campaign ran, the SCS adapter put every QP row that is not an equality into SCS's box cone, free rows included (`solver_benchmarks/transforms/cones.py`, blob `b9df13f`, function `qp_to_scs_box_cone`, which only the SCS adapter uses). A free row constrains nothing, so SCS was given the same problem with extra rows, which it factored, equilibrated and included in its residual norms. [#143](https://github.com/bodono/solver_benchmarks/pull/143), merged as `778a5d4` on 2026-11-17, after this campaign ran, leaves them out.

This affects SCS's rows on the 46 QPs with free rows that section 2 lists (42 Maros-Meszaros problems and QPLIB 8515, 8616, 8790 and 8938): 276 rows in `merged/qp/results.jsonl`, 92 at each of 1e-4, 1e-5 and 1e-6, of which 46 are `scs_cpu` rows and 46 are `scs_cudss` rows.

- **Not affected.** The posing and the verification. Each verified solve among these rows is a correct solve of the problem.
- **Affected.** SCS's iterations and times on these rows are those it took with the extra rows, and with the fixed harness they would differ. These rows are part of SCS's QP columns in `per_problem/` and of the QP tables and figures.

The rows were not run again with this campaign's harness and the fix. The SCS 3.3.2 and 3.4.0 rows of [`../scs340_2026-12`](../scs340_2026-12) on these 46 problems ran with the fix.
