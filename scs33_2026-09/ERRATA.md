# Errata: September 2026 campaign (SCS 3.3.1)

This campaign ran the benchmark harness [bodono/solver_benchmarks](https://github.com/bodono/solver_benchmarks) at branch `scs33-campaign`, commit `24ac4ca` (see [MANIFEST.md](MANIFEST.md)). Three defects in that harness affect the campaign: two in its quadratic programs and one in its SDPLIB semidefinite programs. All three are fixed on the harness's master.

1. **QPLIB objectives.** The QPLIB loader counted every listed off-diagonal entry of the objective matrix twice. qplib.zib.de counts each once. 8 of the 19 QPLIB instances list such entries: 8515, 8559, 8567, 8790, 8792, 8845, 8906 and 8991. This campaign posed those 8 with a different objective from the one qplib.zib.de publishes. Fixed by [bodono/solver_benchmarks#162](https://github.com/bodono/solver_benchmarks/pull/162).
2. **cuOpt free rows.** The cuOpt adapter passed cuOpt constraint rows with no finite bound. cuOpt stopped with a numerical error at iteration 0 on every QP that has such a row: 46 of the 157. Fixed by [#161](https://github.com/bodono/solver_benchmarks/pull/161).
3. **SDPLIB block structure.** The SDPLIB loader posed each problem it read from the harness's converted SDPLIB files as one semidefinite cone over its whole matrix. 39 of the 92 SDPLIB problems are block diagonal as SDPLIB publishes them. This campaign posed each of the 39 as a larger problem with the same optimal value. Fixed by [#115](https://github.com/bodono/solver_benchmarks/pull/115) and [#117](https://github.com/bodono/solver_benchmarks/pull/117).

Section 5 corrects three cells of the README and notes one row of MANIFEST.md, whose SDP tolerances leave out the README's exception for SCS cuDSS (item 2). None of these is related to the defects. Section 6 records the replacement of the release archive in December 2026. Sections 7 and 8 record two effects of harness fixes made after this campaign: the objective values of the Netlib LP e226 leave out its objective constant (section 7), and SCS's QP rows on the 46 problems with free rows ran with those rows in SCS's box cone (section 8). Section 9 records that QTQP was taken out of the figures in December 2026.

The verification here checks each solver's return against the data of the problem it was given. Every verified solve on the 8 is a correct solve of the problem as posed. The error is in the posed problem, not in the solvers. The LP, Mittelmann LP and infeasibility results are affected by none of the three: the QPLIB loader is used only by the QP set, no cuOpt row outside the QP set has the error, and the four SDPLIB infeasible problems are each one block (section 4).

All 8 instances are in the QP set's largest quartile. So every "largest quartile" cell and panel of the QP set changes, including the QP panel of the headline grids. Section 1 recounts this folder's QP results with the 8 removed. This folder's rows cannot be corrected without running this campaign's solver versions again, so that recount is the honest bound for this campaign. Neither the November 2026 campaign nor `scs340_2026-12` ran SCS 3.3.1, QTQP or qpo3. Section 2 bounds cuOpt's QP counts. Corrected rows for the other series, from the solver versions of that campaign, are in [`../scs340_2026-12`](../scs340_2026-12) (section 3). Section 4 covers the SDPLIB problems.

The errata paragraph at the top of [README.md](README.md) was added to it by hand in December 2026, after publication. `tools/make_readme.py`, which writes the README, does not write the paragraph, so a re-run of it omits the paragraph. Until 2026-12-12 the script was unchanged and a re-run gave back the README as published (sha256 `0c6a381500a8a84a8ff613590a544ccfdd5d432a5acf33f9871f83e1379f372d`; checked byte for byte on 2026-12-10). On 2026-12-12, when QTQP was taken out of the figures (section 9), two sentences that describe the plots were changed in the README and in the script alike. A re-run now gives back the README without the errata paragraph (sha256 `6d3d81d4e100595eba96371295d3cd0ae22eb7ae5319efaad97097c8fd391861`; checked byte for byte on 2026-12-12). No other file of this folder records a sha256 of README.md or of `tools/make_readme.py`.

## 1. The 8 QPLIB instances with off-diagonal objective entries

**Cause.** At `24ac4ca`, `problem_classes/qplib.py` (blob `1f98824`) mirrored the listed triangle of the objective matrix (`P + triu(P, 1).T`). As a result, each listed off-diagonal entry counted twice. [#162](https://github.com/bodono/solver_benchmarks/pull/162), merged as `5ce75630bbf9930ab18fc2daeeb06c977e06bbff`, counts each once, as qplib.zib.de does. The other 11 QPLIB instances list no off-diagonal objective entry. The Maros-Meszaros problems are read by another loader. Neither is affected.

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

- **Duplicate problems.** Posed the old way, QPLIB 8559 and 8567 were the Maros-Meszaros problems CVXQP1_L and CVXQP3_L. Some solver ids are verified optimal at 1e-5 on both problems of a pair: 19 ids for 8559 and 20 for 8567. Their two objectives agree to 2.0e-6, and Clarabel's and PIQP's 1e-6 rows agree to 9.6e-14. So the 157 QPs were 155 distinct problems, and a series that solved CVXQP1_L or CVXQP3_L and its copy counted that one problem twice.
- **8515 was nonconvex.** Posed the old way, 8515 was CUTEst BLOWEYA, a nonconvex QP: the smallest eigenvalue of its objective matrix is -1.5625e-8. QPLIB 8515 as qplib.zib.de poses it is convex.

**Rows, tables and figures affected:**

- **Rows.** `merged/qp/results.jsonl` has 240 rows on the 8: every one of the 30 QP solver ids has a row on each instance. These ids are:
  - `clarabel_1e-4` and `_1e-6`;
  - `cuopt`, `osqp`, `proxqp`, `scs_cpu` and `scs_cudss` at 1e-4, 1e-5 and 1e-6;
  - `highs` and `piqp` at 1e-4 and 1e-6;
  - `qtqp_mkl`, `qtqp_cudss` and `qpo3` at 1e-4, 1e-6 and 1e-8.

  The rows come from 30 shards. Each of `per_problem/qp.csv`, `qp_1e-5.csv` and `qp_1e-6.csv` has the 8 lines.
- **Tables.**
  - The QP tables of [README.md](README.md): the family table and both by-data-set tables. Their QPLIB column changes, and their Maros-Meszaros column does not.
  - `tables/tables.rst`.
  - The QP block of `tables/table_sens.rst`.
  - The QP column of `tables/table_accuracy.rst`. Its medians are over verified solves that include the 8. They are not recounted here.
  - The `qp` rows of `tables/all_geomean_summary_1e-{4,5,6}.csv`, `tables/geomean_summary_1e-{4,5,6}.csv`, `tables/geomean_summary_lpbig.csv` and `tables/records_geomean_summary_1e-{4,6}.csv`.
- **Figures.** 24 figures:
  - In `figures/all/`: `grid_1e-4.png`, `grid_1e-5.png` and `qp_{1e-4,1e-5,1e-6}_pair{,_largest}.png`.
  - In `figures/records/`: `qp_{1e-4,1e-6}_{pair,geomean,profile}{,_largest}.png`.
  - In `figures/site/`: `landing_grid.png`, `landing_grid_1e-5.png`, `qp_1e-4_pair.png` and `qp_1e-6_pair_largest.png`.

**Recount without the 8.** The recount uses the rules of the README. Each series is shown from the run that the README names for the plot's tolerance: QTQP and qpo3 from their 1e-8 runs. A solve is verified at ten times that tolerance and finishes before the limit plus 60 s. The shifted geometric mean uses a shift of 10 s and charges each failure 900 s. "Largest quartile" is the README's quartile of 40 problems (nnz_a + nnz_p at least 55,480), which contains all 8. Without the 8, the quartile is its other 32 problems.

Before it removes the 8, the recount reproduces 109 of the README's 110 QP cells. The other one, QTQP (GPU)'s Maros-Meszaros cell at 1e-4, is a README error unrelated to the 8 (section 5).

The recount's means use the times in `per_problem/`, which are rounded to 0.01 s. They lie within 0.012 s of the published means (`tables/all_geomean_summary_*.csv`). That changes the last digit shown in five cells, which are copied below as published:

- qpo3, all problems, at each tolerance: published 2.8 s, recounted 2.9 s;
- Clarabel at 1e-6, all problems: published 4.4 s, recounted 4.5 s;
- SCS (GPU) at 1e-5, largest quartile: published 20.4 s, recounted 20.3 s.

Each cell below reads *published → without the 8*: of 157 → of 149 for all problems, and of 40 → of 32 for the largest quartile.

| Solver | 1e-4, all | 1e-4, largest quartile | 1e-5, all | 1e-5, largest quartile | 1e-6, all | 1e-6, largest quartile |
|---|---|---|---|---|---|---|
| QTQP (CPU, MKL Pardiso) | 153/157 · 2.8 s → 145/149 · 2.9 s | 36/40 · 10.5 s → 28/32 · 13.6 s | 152/157 · 3.1 s → 144/149 · 3.2 s | 36/40 · 10.5 s → 28/32 · 13.6 s | 152/157 · 3.1 s → 144/149 · 3.2 s | 36/40 · 10.5 s → 28/32 · 13.6 s |
| qpo3 | 150/157 · 2.8 s → 143/149 · 2.6 s | 34/40 · 13.6 s → 27/32 · 14.9 s | 150/157 · 2.8 s → 143/149 · 2.6 s | 34/40 · 13.6 s → 27/32 · 14.9 s | 150/157 · 2.8 s → 143/149 · 2.6 s | 34/40 · 13.6 s → 27/32 · 14.9 s |
| Clarabel | 152/157 · 3.1 s → 144/149 · 3.1 s | 37/40 · 12.6 s → 29/32 · 15.9 s | 152/157 · 3.1 s → 144/149 · 3.1 s | 37/40 · 12.6 s → 29/32 · 15.9 s | 148/157 · 4.4 s → 141/149 · 4.1 s | 34/40 · 19.5 s → 27/32 · 21.4 s |
| PIQP | 150/157 · 3.7 s → 143/149 · 3.3 s | 34/40 · 18.3 s → 27/32 · 19.4 s | 150/157 · 3.7 s → 143/149 · 3.3 s | 34/40 · 18.3 s → 27/32 · 19.4 s | 150/157 · 3.7 s → 143/149 · 3.3 s | 34/40 · 18.3 s → 27/32 · 19.4 s |
| QTQP (GPU, cuDSS) | 152/157 · 4.8 s → 144/149 · 4.9 s | 36/40 · 10.4 s → 28/32 · 13.2 s | 152/157 · 4.8 s → 144/149 · 4.9 s | 36/40 · 10.4 s → 28/32 · 13.2 s | 152/157 · 4.8 s → 144/149 · 4.9 s | 36/40 · 10.4 s → 28/32 · 13.2 s |
| SCS (GPU, cuDSS) | 146/157 · 6.3 s → 138/149 · 6.5 s | 38/40 · 9.4 s → 30/32 · 11.3 s | 141/157 · 8.8 s → 134/149 · 8.5 s | 33/40 · 20.4 s → 26/32 · 21.9 s | 140/157 · 12.2 s → 134/149 · 11.5 s | 33/40 · 26.1 s → 27/32 · 24.8 s |
| SCS (CPU, MKL Pardiso) | 144/157 · 7.5 s → 136/149 · 7.6 s | 38/40 · 12.8 s → 30/32 · 15.4 s | 142/157 · 8.6 s → 134/149 · 8.7 s | 35/40 · 20.7 s → 27/32 · 25.8 s | 138/157 · 11.4 s → 132/149 · 10.4 s | 33/40 · 28.8 s → 27/32 · 25.8 s |
| OSQP | 138/157 · 10.9 s → 130/149 · 11.0 s | 32/40 · 29.4 s → 24/32 · 37.5 s | 131/157 · 16.3 s → 124/149 · 16.1 s | 31/40 · 37.8 s → 24/32 · 43.2 s | 121/157 · 27.2 s → 114/149 · 27.4 s | 30/40 · 41.8 s → 23/32 · 47.2 s |
| cuOpt (GPU) | 109/157 · 33.8 s → 103/149 · 34.4 s | 32/40 · 22.4 s → 26/32 · 22.0 s | 108/157 · 34.4 s → 102/149 · 35.0 s | 31/40 · 23.5 s → 25/32 · 23.4 s | 103/157 · 39.6 s → 98/149 · 39.1 s | 27/40 · 37.1 s → 22/32 · 34.5 s |
| HiGHS | 100/157 · 48.0 s → 98/149 · 42.8 s | 13/40 · 268.1 s → 11/32 · 256.1 s | 94/157 · 57.3 s → 92/149 · 51.8 s | 12/40 · 289.8 s → 10/32 · 282.4 s | 84/157 · 79.1 s → 82/149 · 73.0 s | 11/40 · 323.6 s → 9/32 · 324.2 s |
| ProxQP | 98/157 · 67.9 s → 97/149 · 59.8 s | 12/40 · 346.3 s → 11/32 · 301.8 s | 91/157 · 71.1 s → 90/149 · 62.8 s | 12/40 · 348.0 s → 11/32 · 303.8 s | 84/157 · 88.9 s → 83/149 · 79.7 s | 12/40 · 348.0 s → 11/32 · 303.8 s |

The QPLIB column of the by-data-set tables, published → without the 8 (of 19 → of 11):

| Solver | 1e-4 | 1e-6 |
|---|---|---|
| QTQP (CPU, MKL Pardiso) | 16/19 · 19.7 s → 8/11 · 48.3 s | 15/19 · 26.8 s → 7/11 · 74.5 s |
| QTQP (GPU, cuDSS) | 15/19 · 23.5 s → 7/11 · 59.5 s | 15/19 · 23.5 s → 7/11 · 59.5 s |
| SCS (GPU, cuDSS) | 16/19 · 26.5 s → 8/11 · 66.6 s | 13/19 · 60.6 s → 7/11 · 92.9 s |
| Clarabel | 16/19 · 30.6 s → 8/11 · 81.8 s | 14/19 · 47.5 s → 7/11 · 101.4 s |
| SCS (CPU, MKL Pardiso) | 16/19 · 37.6 s → 8/11 · 100.6 s | 12/19 · 95.6 s → 6/11 · 162.4 s |
| qpo3 | 12/19 · 52.6 s → 5/11 · 139.3 s | 12/19 · 52.6 s → 5/11 · 139.3 s |
| PIQP | 12/19 · 66.4 s → 5/11 · 165.4 s | 12/19 · 66.4 s → 5/11 · 165.4 s |
| OSQP | 12/19 · 68.1 s → 4/11 · 211.3 s | 11/19 · 92.2 s → 4/11 · 213.9 s |
| cuOpt (GPU) | 13/19 · 54.8 s → 7/11 · 93.7 s | 9/19 · 105.4 s → 4/11 · 177.8 s |
| HiGHS | 4/19 · 419.7 s → 2/11 · 509.1 s | 3/19 · 482.5 s → 1/11 · 646.9 s |
| ProxQP | 3/19 · 561.6 s → 2/11 · 536.6 s | 3/19 · 565.3 s → 2/11 · 543.1 s |

**What each series loses.** A series loses exactly the instances among the 8 that it solved. The table lists the instances it did not solve, with their status in `per_problem/`, which is the verified status at ten times the plot's tolerance.

| Solver | Run shown at 1e-4 / 1e-5 / 1e-6 | Solved of the 8 at 1e-4 | at 1e-5 | at 1e-6 | Not solved |
|---|---|---|---|---|---|
| QTQP (CPU, MKL Pardiso) | 1e-8 / 1e-8 / 1e-8 | 8 of 8 | 8 of 8 | 8 of 8 | none |
| qpo3 | 1e-8 / 1e-8 / 1e-8 | 7 of 8 | 7 of 8 | 7 of 8 | 8515 `solver_error` (all three) |
| Clarabel | 1e-6 / 1e-6 / 1e-6 | 8 of 8 | 8 of 8 | 7 of 8 | 8515 `optimal_inaccurate` (1e-6) |
| PIQP | 1e-6 / 1e-6 / 1e-6 | 7 of 8 | 7 of 8 | 7 of 8 | 8515 `time_limit` (all three) |
| QTQP (GPU, cuDSS) | 1e-8 / 1e-8 / 1e-8 | 8 of 8 | 8 of 8 | 8 of 8 | none |
| SCS (GPU, cuDSS) | 1e-4 / 1e-5 / 1e-6 | 8 of 8 | 7 of 8 | 6 of 8 | 8845 `optimal_inaccurate` (1e-5, 1e-6); 8515 `optimal_inaccurate` (1e-6) |
| SCS (CPU, MKL Pardiso) | 1e-4 / 1e-5 / 1e-6 | 8 of 8 | 8 of 8 | 6 of 8 | 8515 and 8845 `optimal_inaccurate` (1e-6) |
| OSQP | 1e-4 / 1e-5 / 1e-6 | 8 of 8 | 7 of 8 | 7 of 8 | 8515 `dual_infeasible` (1e-5, 1e-6) |
| cuOpt (GPU) | 1e-4 / 1e-5 / 1e-6 | 6 of 8 | 6 of 8 | 5 of 8 | 8515 and 8790 `solver_error` (all three; free rows, section 2); 8991 `optimal_inaccurate` (1e-6) |
| HiGHS | 1e-6 / 1e-6 / 1e-6 | 2 of 8 | 2 of 8 | 2 of 8 | 8515, 8792, 8845, 8991 `time_limit`; 8559, 8790 `solver_error` (all three) |
| ProxQP | 1e-5 / 1e-6 / 1e-6 | 1 of 8 | 1 of 8 | 1 of 8 | 8559, 8567, 8906 `time_limit`; 8515, 8790, 8792, 8991 `optimal_inaccurate` (all three) |

**Order.** The bar charts order the solvers by shifted geometric mean time in each panel. The family table orders them by the mean at 1e-4 on all problems, and the by-data-set tables by the sum of the Maros-Meszaros and QPLIB means. The README tables show every series, and `figures/all/` every series but QTQP. `figures/site/` and `figures/records/` leave out QTQP and qpo3. Without the 8, these orders change:

- **The README tables:**
  - **Family table (1e-4, all problems).** qpo3 moves ahead of QTQP (CPU) into first place.
  - **By-data-set table at 1e-4.** cuOpt moves from ninth to sixth, ahead of qpo3, PIQP and OSQP.
  - **By-data-set table at 1e-6.** The order goes from QTQP (GPU), QTQP (CPU), Clarabel, qpo3, PIQP, SCS (GPU), SCS (CPU), OSQP, cuOpt, HiGHS, ProxQP to QTQP (GPU), QTQP (CPU), SCS (GPU), Clarabel, qpo3, PIQP, SCS (CPU), cuOpt, OSQP, ProxQP, HiGHS.
- **`figures/all/`:**
  - **1e-4, largest quartile.** The order goes from SCS (GPU), Clarabel, SCS (CPU), qpo3, PIQP, cuOpt, OSQP, HiGHS, ProxQP to SCS (GPU), qpo3, SCS (CPU), Clarabel, PIQP, cuOpt, OSQP, HiGHS, ProxQP.
  - **1e-5, all problems.** SCS (GPU) moves ahead of SCS (CPU).
  - **1e-5, largest quartile.** qpo3 moves ahead of Clarabel, and cuOpt ahead of SCS (CPU).
  - **1e-6, largest quartile.** ProxQP moves ahead of HiGHS.
  - **1e-4 and 1e-6, all problems.** Keep their order.
- **`figures/site/`:**
  - **`landing_grid.png` (QP panel, 1e-4, largest quartile).** The order goes from SCS (GPU), Clarabel, SCS (CPU), PIQP, ... to SCS (GPU), SCS (CPU), Clarabel, PIQP, ...
  - **`landing_grid_1e-5.png` (1e-5, largest quartile).** cuOpt moves ahead of SCS (CPU).
  - **`qp_1e-6_pair_largest.png`.** ProxQP moves ahead of HiGHS.
  - **`qp_1e-4_pair.png`.** Keeps its order.
- **`figures/records/`:** its 1e-4 largest-quartile QP bar charts change as the QP panel of `landing_grid.png`, and its 1e-6 ones as `qp_1e-6_pair_largest.png`. Its all-problems QP bar charts keep their order.

## 2. cuOpt and the QPs with free rows

**Cause.** The cuOpt adapter (`solver_benchmarks/solvers/cuopt_adapter.py`, blob `c99a6d2e` at `24ac4ca`) gave cuOpt every constraint row of the QP, including rows with both bounds infinite (free rows). 46 of the 157 QPs have at least one free row. 42 of them are Maros-Meszaros problems: AUG2D, AUG2DC, AUG3D, AUG3DC, DPKLO1, DTOC3, GENHS28, HS268, HS51, HS52, KSIP, LASER, LISWET1 to LISWET12, POWELL20, PRIMAL1 to PRIMAL4, PRIMALC1, PRIMALC2, PRIMALC5, PRIMALC8, QCAPRI, QPCSTAIR, QSTAIR, S268, STADAT1 to STADAT3, UBH1 and YAO. The other 4 are QPLIB 8515, 8616, 8790 and 8938. Every cuOpt row on these 46 problems is `solver_error` (cuOpt termination `NumericalError`) at 0 iterations: 138 rows, 46 at each of 1e-4, 1e-5 and 1e-6, from cuOpt 26.8.0 (MANIFEST.md; the rows record no package version).

Outside the 46, the same error appears only on QPLIB 9002 (its 3 rows), which has no free row. It also appears on the four `mpc` problems QUADCMPC1 to QUADCMPC4 (2 rows each). Those problems are in `merged/qp/` but in no table or figure, and they were not checked for free rows. No cuOpt row in the LP, Mittelmann LP or Netlib infeasible sets has the error. [#161](https://github.com/bodono/solver_benchmarks/pull/161), merged as `9b02b394ae44ea6dece33b3dee995d4d9de567d3`, leaves free rows out, which does not change the problem. With that fix, cuOpt 26.10.1 verifies all 46 at every tolerance (`scs340_2026-12`). cuOpt 26.8.0 has not been run with the fix.

**Effect.** Here cuOpt solved none of the 46, so each of its QP counts is a count over the problems without free rows. Its counts are short by the number of the 46 that cuOpt 26.8.0 would verify with the fix. That number lies between 0 and 46 at each tolerance. On the 149 without the 8, it lies between 0 and 44. In the largest quartile, between 0 and 7, or between 0 and 5 without the 8. The free-row problems in the largest quartile are 8515, 8616, 8790, AUG2D, AUG2DC, DTOC3 and UBH1.

| Tolerance | All (published) | Without free rows | Without the 8 | Without the 8 or free rows | Largest quartile | Its problems without free rows | Largest without the 8 | Its problems without free rows |
|---|---|---|---|---|---|---|---|---|
| 1e-4 | 109 of 157 | 109 of 111 | 103 of 149 | 103 of 105 | 32 of 40 | 32 of 33 | 26 of 32 | 26 of 27 |
| 1e-5 | 108 of 157 | 108 of 111 | 102 of 149 | 102 of 105 | 31 of 40 | 31 of 33 | 25 of 32 | 25 of 27 |
| 1e-6 | 103 of 157 | 103 of 111 | 98 of 149 | 98 of 105 | 27 of 40 | 27 of 33 | 22 of 32 | 22 of 27 |

On Maros-Meszaros, cuOpt's 96 of 138 at 1e-4 and 1e-5 is every Maros-Meszaros problem without a free row. At 1e-6 the count is 94 of 138.

## 3. Corrected data: `scs340_2026-12`

The campaign in [`../scs340_2026-12`](../scs340_2026-12) re-ran every one of its series on the 8 at every tolerance with #162's loader, and cuOpt on the 46 with #161. It has no SCS 3.3.1, QTQP or qpo3 rows. Its SCS rows are SCS 3.3.2 and SCS 3.4.0. In that folder's `merged/` and tables, SCS 3.4.0 (core `afb60b25`) is shown on the QP, LP, Mittelmann LP and Netlib infeasible sets, and core `9e403685` on SDP and the SDPLIB infeasible set. The `9e403685` rows on the other sets, including its rows on the 8, are in that release's archive only. The two campaigns differ in these ways:

- **Versions.** Clarabel 0.11.1 and OSQP 1.1.3 are the versions used here. PIQP 0.8.1, ProxQP 0.8.4, HiGHS 1.16.1 and cuOpt 26.10.1 replace PIQP 0.6.4, ProxQP 0.7.3, HiGHS 1.15.1 and cuOpt 26.8.0.
- **Hardware.** The hosts there are controlled and recorded per container.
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

## 4. SDPLIB: block-diagonal problems posed as one block

**Cause.** At `24ac4ca`, the SDPLIB loader read the harness's converted SDPLIB files (`problem_classes/sdplib_data/`, mostly from the archive `sdplib.tar`) with `read_sdplib_jld2` in `solver_benchmarks/transforms/sdplib.py` (blob `0939071c`). That function posed each problem it read as one semidefinite cone over its whole matrix (cone `{"s": [n]}`, n(n+1)/2 rows). The converted files also record each problem's block sizes, but the function did not read them. Three problems, thetaG51, maxG55 and maxG60, were read from SDPLIB's original files instead; each is one block. 39 of the 92 SDPLIB problems are block diagonal in SDPLIB's original files:

- arch0, arch2, arch4 and arch8;
- control1 to control11;
- hinf1 to hinf15;
- ss30;
- truss1 to truss8.

The arch problems and ss30 also have a diagonal block, which is a set of linear inequalities. Two changes fixed the loader:

- [#115](https://github.com/bodono/solver_benchmarks/pull/115), merged as `e3d75b43ed436d075dfa64b7459f5f640c52da5a` on 2026-11-13, poses each problem with the blocks its original file declares.
- [#117](https://github.com/bodono/solver_benchmarks/pull/117), merged as `f1486814be89b1cc9e1f0cdf851986cebf8c6b0d` the same day, reads those block sizes from the converted files. It poses the same problems as #115.

The other 53 SDPLIB problems are one block in SDPLIB's files. Among them are the four infeasible problems, each of order 30. They are unaffected. The Mittelmann SDPs are read from their original SDPA files, with their blocks, and are unaffected too.

**What the old posing changes.** Posed as one block, each entry outside the declared blocks is a row of the constraint matrix that is entirely zero, with a zero right-hand side (#115). Each such row fixes its entry at zero, so the posed problem has SDPLIB's optimal value. #115 checked both forms against SDPLIB's published optima on 12 problems. A verified solve here is therefore a solve of the SDPLIB problem. But the posed problem is larger:

| Problem | Constraint rows, one block | Constraint rows, declared blocks |
|---|---|---|
| truss2 | 8,911 | 331 |
| truss8 | 197,506 | 6,271 |
| ss30 | 90,951 | 43,497 |
| arch0 | 56,280 | 13,215 |
| control11 | 13,695 | 7,645 |

A solver that takes the cone as given works with one matrix of order n where SDPLIB has several smaller ones. So the times and failures on the 39 were measured on a larger problem than SDPLIB's.

**Rows, tables and figures affected:**

- **Rows.** `merged/sdp/results.jsonl` has 405 rows on the 39, from 11 shards.
  - 10 solver ids have a row on each of the 39: `clarabel_1e-4`, `_1e-6` and `_1e-8`; `cvxopt`, `scs_cpu` and `sdpa` at 1e-4 and 1e-6; and `scs_cudss_1e-4`.
  - The other 15 rows are from the incomplete `scs_cudss_1e-6` run (section 5), which is in no figure or family table.
  - Every one of the 405 records the one-block row count (metadata `m`, for example 8,911 for truss2) and no block structure.
  - Each of `per_problem/sdp.csv` and `sdp_1e-6.csv` has the 39 lines, with the one-block row count in its `m` column.
- **Tables.**
  - The SDP tables of [README.md](README.md): the family table, and the SDPLIB column of both by-data-set tables. Their Mittelmann SDP column does not change.
  - The SDP table of `tables/tables.rst`.
  - The SDP column of `tables/table_accuracy.rst`. Its medians are over verified solves that include the 39. They are not recounted here.
  - The `sdp` rows of `tables/all_geomean_summary_1e-4.csv`, `tables/all_geomean_summary_sdp_1e-6.csv`, `tables/geomean_summary_1e-4.csv` and `tables/geomean_summary_1e-6.csv`.
- **Figures.** 5 figures: `figures/all/sdp_{1e-4,1e-6}_pair{,_largest}.png` and `figures/site/sdp_1e-4_pair.png`. 9 of the 39 (control3 to control11) are in the SDP set's largest quartile of 24 problems (nnz_a at least 8,529), so the largest-quartile panels change too.

**On the 39 and on the other 49.** The table splits the SDPLIB column of the by-data-set tables, *published = on the 39 + on the other 49*. Each series is shown from the run that the README names for the plot: SCS at the plot's tolerance, Clarabel from 1e-8, and SDPA and CVXOPT from 1e-6. A solve and the shifted geometric mean follow the rules of section 1, with a 900 s limit: a solve finishes before 960 s, and a failure is charged 2,700 s. Before the split, the recount reproduces all 40 cells of the README's SDP section.

| Series | 1e-4, published | on the 39 | on the other 49 | 1e-6, published | on the 39 | on the other 49 |
|---|---|---|---|---|---|---|
| SDPA | 72/88 · 32.8 s | 29/39 · 43.3 s | 43/49 · 26.0 s | 67/88 · 48.8 s | 27/39 · 61.0 s | 40/49 · 40.6 s |
| CVXOPT | 73/88 · 43.0 s | 35/39 · 22.7 s | 38/49 · 67.8 s | 59/88 · 118.0 s | 26/39 · 109.1 s | 33/49 · 125.5 s |
| Clarabel | 66/88 · 68.1 s | 35/39 · 17.3 s | 31/49 · 170.3 s | 65/88 · 73.2 s | 34/39 · 21.5 s | 31/49 · 170.3 s |
| SCS (CPU, MKL Pardiso) | 74/88 · 97.8 s | 30/39 · 96.3 s | 44/49 · 99.0 s | 49/88 · 251.0 s | 22/39 · 206.2 s | 27/49 · 293.2 s |
| SCS (GPU, cuDSS) | 70/88 · 133.6 s | 28/39 · 121.8 s | 42/49 · 143.7 s | 0/88 · 2700.0 s, not a run (section 5) | – | – |

**The same solver versions on the declared blocks.** The November 2026 campaign, [`../scs332_2026-11`](../scs332_2026-11), ran at harness commits that contain #115 and #117 (`3bb8c9a` to `0c2165f`). Its rows on the 39 record the declared blocks and their row counts. It ran Clarabel 0.11.1, CVXOPT 1.3.3 and SDPA (sdpa-python 0.2.3), the versions used here, with the same settings, on controlled hosts (its MANIFEST.md). This folder's hosts were not controlled or recorded per container. Here are the 39 in both campaigns, problem by problem:

| Series | Plot | Here (one block) | November (declared blocks) | Gained | Lost |
|---|---|---|---|---|---|
| SDPA | 1e-4 | 29/39 · 43.3 s | 30/39 · 32.3 s | hinf9, hinf14 | control6 |
| SDPA | 1e-6 | 27/39 · 61.0 s | 27/39 · 55.0 s | hinf9 | control6 |
| CVXOPT | 1e-4 | 35/39 · 22.7 s | 35/39 · 13.6 s | control7 | hinf7 |
| CVXOPT | 1e-6 | 26/39 · 109.1 s | 26/39 · 76.0 s | control7 | hinf6 |
| Clarabel | 1e-4 | 35/39 · 17.3 s | 36/39 · 11.2 s | hinf5, hinf9 | control11 |
| Clarabel | 1e-6 | 34/39 · 21.5 s | 35/39 · 14.5 s | hinf5, hinf9, hinf15 | control11, hinf12 |

On the 39, each count changes by at most one problem net. Each shifted geometric mean is lower on the declared blocks, by 10% (SDPA at 1e-6) to 40% (CVXOPT at 1e-4). On the other 49, which both campaigns pose the same way, each of the three means is 5% to 9% higher in November:

- **SDPA.** 43/49 · 26.0 s → 42/49 · 27.5 s at 1e-4, and 40/49 · 40.6 s → 39/49 · 42.8 s at 1e-6. It lost maxG55 at both.
- **CVXOPT.** 38/49 · 67.8 s → 38/49 · 73.7 s at 1e-4, and 33/49 · 125.5 s → 33/49 · 135.2 s at 1e-6, with the same problems solved.
- **Clarabel.** 31/49 · 170.3 s → 30/49 · 179.7 s at both tolerances. It lost theta5. equalG11, equalG51 and maxG55 have no Clarabel 1e-8 row in either folder, and both count them as failures. They exceeded Clarabel's 64 GB here, and November did not run them again (November's MANIFEST.md).

**SCS.** SCS 3.3.1 has not been run on the declared blocks. November's SCS 3.3.2 rows differ from this folder's in both the SCS version and the posing, so they do not separate the two effects. On the 39:

- **SCS (CPU) at 1e-4.** 30/39 here, 36/39 in November. It gained control2 to control6, control9 and control10, and lost ss30.
- **SCS (CPU) at 1e-6.** 22/39 here, 25/39 in November. It gained control3, control4, control6 to control9 and truss8, and lost hinf5, hinf8, hinf9 and hinf10.
- **SCS (GPU) at 1e-4.** 28/39 here, 37/39 in November. It gained control1 to control4 and control7 to control11, and lost none.

The version alone also changes the other 49. For example, SCS (CPU) at 1e-4 goes from 44/49 · 99.0 s to 44/49 · 74.1 s there: it gained qpG51 and lost gpp500-1.

**Corrected data.** [`../scs332_2026-11`](../scs332_2026-11) and [`../scs340_2026-12`](../scs340_2026-12) pose the 39 with the declared blocks. Every one of their rows on the 39 records them. Neither folder has SCS 3.3.1 rows. Their versions, settings and hosts are in each folder's MANIFEST.md.

## 5. Corrections to the README, and a note on MANIFEST.md

Three cells of [README.md](README.md), in two items, do not follow the folder's own data. Item 2 also notes that the `sdp` row of [MANIFEST.md](MANIFEST.md) lists the family's tolerances without the README's exception for SCS cuDSS. None depends on the defects above.

1. **QTQP (GPU), Maros-Meszaros, 1e-4.** The by-data-set table at 1e-4 reads 138/138 · 3.1 s. It should read **137/138 · 3.2 s**.
   - On BOYD2, `qtqp_cudss_1e-8` ran for 360.0034 s (`merged/qp/results.jsonl`). The README counts a solve that finishes after the limit plus 60 s, here 360 s, as a failure.
   - The family table follows that rule: its 152/157 counts BOYD2 as a failure.
   - The by-data-set table is built by `tools/make_readme.py` from `per_problem/qp.csv`, which writes the time as 360.0, with a test of at most 360 s. So it counts BOYD2 as a solve. As published, its two QTQP (GPU) cells add up to 153 (138 + 15), one more than the family table's 152.
   - With the cell corrected, the table's row order does not change. The 1e-6 cell, 137/138 · 3.2 s, is right: there BOYD2 does not verify at 1e-5. No other verified solve in `per_problem/` is within 0.01 s of its family's limit plus 60 s.
2. **SCS (GPU), SDP by-data-set table at 1e-6.** The row reads 0/6 · 2700.0 s and 0/88 · 2700.0 s. Both cells should read "–", as in the SDP family table. The section's own text says that SCS cuDSS was run at 1e-4 only on this family.
   - `merged/sdp/` holds 28 rows of an incomplete `scs_cudss_1e-6` run: the SDPLIB problems arch0 to gpp500-2, in alphabetical order. Each was returned as `optimal_inaccurate`, and none verifies at 1e-5. The run has no row on the other 60 SDPLIB problems of the plots or on the Mittelmann SDPs.
   - The by-data-set table counted each problem without a row as a failure.
   - The same run gives the `scs_cudss_1e-6` rows of `tables/geomean_summary_1e-6.csv`: 0 of 94, and 0 of the 24 in the largest quartile. No figure shows it.
   - The folder's [MANIFEST.md](MANIFEST.md) lists the family's tolerances without this exception. Its `sdp` row (line 42) gives "1e-4 and 1e-6; Clarabel also 1e-8" for the whole family and does not except SCS cuDSS at 1e-6. The README's SDP section does (line 211; line 209 as published and as `tools/make_readme.py` writes it).

## 6. December 2026: the release archive replaced by a copy without internal notes

With the scs340-2026-12 release (December 2026), the release asset `scs33_benchmarks_2026-09.tar.gz` of the release `scs33-2026-09` was replaced by a copy with internal notes removed. The notes removed are of three kinds: personal attributions with message quotes and timestamps, Modal budget and spend records, and internal workflow ids. This archive held only the second kind: the budget and spend figures in 49 of the Modal launch logs in `modal_logs/`. Each of those log lines keeps its other fields. No data, status, timing or figure changed.

Only characters were deleted, and each changed file keeps its line count. Every other file is byte for byte as before, and every member keeps its name, order, mode, owner and modification time. The copy adds one file, `REDACTED.md`, at the end of the archive. It lists each changed file and the kind of note removed from it.

| | sha256 | bytes |
|---|---|---:|
| before | `143642d76856f4ffde81bbe737fb7663f62ae7b5a4d0ac161fd7a1d2ac5e104b` | 46,808,837 |
| after | `41d56a72e6009bf2fb9495c94296b498161cd46f58973037d5804dce728f3803` | 45,935,876 |

No other file of this folder changed with it.

## 7. Netlib e226: objective values without the objective constant

The Netlib LP e226 has an objective constant of +7.113. The harness's MPS reader at `24ac4ca` dropped it. So the `objective_value` of every e226 row in `merged/lp/results.jsonl` that has one leaves the constant out: 29 rows, 11 at 1e-4, 5 at 1e-5, 10 at 1e-6 and 3 at 1e-8. They read about -18.752 where the problem's value is about -11.639. Fixed by [#120](https://github.com/bodono/solver_benchmarks/pull/120), merged as `8d79d15` on 2026-11-13. The e226 rows of [`../scs332_2026-11`](../scs332_2026-11) and [`../scs340_2026-12`](../scs340_2026-12) read -11.639.

Only that field is affected. The constant cancels in the KKT residuals and the duality gap, so no status or verification changes. No table or figure changes either: `per_problem/` holds times and statuses only.

## 8. SCS and the QPs with free rows

At `24ac4ca`, the SCS adapter put every QP row that is not an equality into SCS's box cone, free rows included (`solver_benchmarks/transforms/cones.py`, blob `b9df13f`, function `qp_to_scs_box_cone`, which only the SCS adapter uses). A free row constrains nothing, so SCS was given the same problem with extra rows, which it factored, equilibrated and included in its residual norms. [#143](https://github.com/bodono/solver_benchmarks/pull/143), merged as `778a5d4` on 2026-11-17, leaves them out.

This affects SCS's rows on the 46 QPs with free rows that section 2 lists (42 Maros-Meszaros problems and QPLIB 8515, 8616, 8790 and 8938): 276 rows in `merged/qp/results.jsonl`, 92 at each of 1e-4, 1e-5 and 1e-6, of which 46 are `scs_cpu` rows and 46 are `scs_cudss` rows.

- **Not affected.** The posing and the verification. Each verified solve among these rows is a correct solve of the problem.
- **Affected.** SCS's iterations and times on these rows are those it took with the extra rows, and with the fixed harness they would differ. These rows are part of SCS's QP columns in `per_problem/` and of the QP tables and figures.

The rows were not run again with the fix. [`../scs340_2026-12`](../scs340_2026-12) has no SCS 3.3.1 rows (section 3); its SCS 3.3.2 and 3.4.0 rows ran with the fix. The four `mpc` problems QUADCMPC1 to QUADCMPC4, which are in `merged/qp/` but in no table or figure, were not checked for free rows (section 2).

## 9. December 2026: QTQP taken out of the figures

On 2026-12-12, QTQP's two series, QTQP (CPU, MKL Pardiso) and QTQP (GPU, cuDSS), were taken out of every figure of this folder. Nothing else changed: the rows in `merged/` and `per_problem/`, the README's tables, the RST tables and the summaries in `tables/` keep QTQP, and qpo3 stays in the figures that showed it.

- **`figures/all/`.** The 20 figures that showed QTQP were drawn again without it: `grid_1e-4.png`, `grid_1e-5.png`, `infeas_1e-8_pair{,_largest}.png`, `lp_{1e-4,1e-5,1e-6}_pair{,_largest}.png`, `lpbig_{1e-4,1e-5}_pair{,_largest}.png` and `qp_{1e-4,1e-5,1e-6}_pair{,_largest}.png`. The four SDP figures had no QTQP series and are unchanged.
- **`figures/records/`.** This set was the site's figures with QTQP added, for the QP, LP and Mittelmann LP sets at 1e-4 and the QP and LP sets at 1e-6. Its 30 profiles, bar charts and pairs were drawn again without QTQP, under the same names, and now show the site's solvers. The five that share a name with a figure in `figures/site/` are byte for byte that figure. Two figures were removed:
  - `grid_with_qtqp.png`. Without QTQP it is byte for byte `figures/site/landing_grid.png`.
  - `infeas_1e-8_pair_with_qtqp.png`. Without QTQP it is the infeasibility pair of `figures/infeasible/` with OSQP from its 1e-6 run instead of its 1e-8 run: an earlier setting of that plot, with the same solve counts. `figures/infeasible/infeas_1e-8_pair.png` is the plot in its final setting.
- **`figures/site/` and `figures/infeasible/`.** They never showed QTQP and are unchanged.

**How the figures were drawn again.** Each was drawn by the `make_figures.py` call that drew it in September, with `--exclude-solver qtqp_mkl --exclude-solver qtqp_cudss` added, from the same inputs and with `tools/make_figures.py` of the same harness commit: `b80d738` for `figures/all/` and `f8d7d86` for `figures/records/`. The removed infeasibility pair was drawn the same way with `8d19443`, whose `make_figures.py` is the one that drew it in September. The inputs are the verified runs of the release archive (`verified/`) and the infeasibility plot rows rebuilt from `merged/infeas/` with `tools/rst_infeas.py`. For the figures drawn before qpo3 was run (all of `figures/records/`, `figures/site/` and `figures/infeasible/`), the qpo3 rows are left out of those inputs. Before the change, the September calls gave back all 72 figures of this folder byte for byte from these inputs.

In the new figures, the bars and solve counts of the other series are those of the summaries in `tables/` (`all_geomean_summary_*.csv` and `records_geomean_summary_*.csv`, which still list QTQP). A performance profile measures each solver against the fastest solver on each problem, so the profiles of the other series move where QTQP had been the fastest.

**The release archive.** `scs33_benchmarks_2026-09.tar.gz` is unchanged. Its `figures_records/` still shows QTQP: the profiles, bar charts and pairs as drawn again on 2026-09-20 (with QTQP and qpo3), `grid_with_qtqp.png` and `infeas_1e-8_pair_with_qtqp.png`.
