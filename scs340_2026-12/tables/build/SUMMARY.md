# Performance profiles: SCS 3.4.0 vs SCS 3.3.2 vs the baseline solvers (340g + 340f + baseline "Full")

Built 2026-12-12T03:14:46Z by `build.py` from the SCS shards of the D60 merged roots (SCS 3.4.0 on QP, LP, Mittelmann LP and Netlib infeasible from the 340g campaign, afb60b25, in `scs_roots/340g/results_d60`; SCS 3.3.2, and SCS 3.4.0 on SDP and SDPLIB infeasible, from the 340f campaigns in `scs_roots/suite/results_d60`; their 96 SCS rows of the 8 QPLIB instances with off-diagonal objective entries, 48 of scs340f_v332, 48 of scs340g_afb60b25_v333, are the D60 re-run with the loader of bodono/solver_benchmarks#162), and the CHECKED baseline launches bl_mitt, bl_mitt_x, bl_lp, bl_sdp, bl_qp, bl_infeas, bl_dflt_highs, bl_def_mitt, bl_def_ipm, bl_def_qplib, bl_osqp_mitt, bl_cuopt, bl_cuopt_barrier_qp, bl_cuopt_pdlp_lp, bl_cuopt_pdlp_mitt with the 191 bl_cert rows, the 196 bl_dflt_cvxopt rows (D44: CVXOPT's feastol at its 1e-7 default) and the 104 bl_qplib_offdiag rows (D60: the baseline CPU rows of the 8 QPLIB instances, re-run with the same loader) in place and the 138 bl_cuopt_fr rows (D36b: cuOpt QP re-run with free rows left out) and the 24 bl_qplib_offdiag_cuopt rows (D60; its 6 rows on QPLIB 8515 and 8790 are used in place of the bl_cuopt_fr rows), 128 D60 baseline rows in all; cuOpt included (INCLUDE_CUOPT=yes). Rows assembled and verified with harness 847b4aa7; figures by `tools/make_figures.py` of harness a3343b36 (bodono/solver_benchmarks#165, D76: every bar chart in layout C, `--solved-panel`; `harness_a3343b36/make_figures.py`) through `mkfig.py`, each call reading `work/figin/<family>_<target>`: the verified rows of exactly the series that figure draws (plus a few rows of other runs that only give problems their size for the largest quartile; build.py step E).

- `scs333_*` is **SCS 3.4.0**: cvxgrp/scs afb60b25 (the 340g run) on QP, LP, Mittelmann LP and Netlib infeasible, cvxgrp/scs 9e403685 (the 340f run) on SDP and SDPLIB infeasible; `scs332_*` is **SCS 3.3.2**. One run per version; no GPU or 3.4.0 repeat. Run-to-run noise was not measured, so small differences (a few solves, a few percent of SGM) may not be meaningful.
- Every row is KKT-verified by the harness at 10 x the plot's target (promote, strict certificates, missing residuals or certificates are failures); solver_error and worker_error are never promoted. Raw statuses are never used.
- 1% late rule: run time > 1.01 x the limit is a failure. Ranking: verified solves first, then the penalized shifted geometric mean of wall-clock time (shift 10 s, failures charged 3 x the limit).
- D77 (2026-12-11): first-order solvers (SCS, OSQP, ProxQP, PDLP, cuOpt PDLP) run at the plot's target; interior-point and simplex solvers are shown from their default runs (Clarabel clarabel_1e-8, PIQP piqp_dflt_1e-8, HiGHS highs_1e-7, SDPA sdpa_1e-7, CVXOPT cvxopt_dflt_1e-6, cuOpt barrier cuopt_barrier_1e-4), held to the plot's target. On Netlib infeasible the certificate tolerance is the tighter of the target and the solver's default (rule B, kept): PIQP from piqp_dflt_1e-8 at 1e-4, piqp_dflt_inf6_1e-8 at 1e-6 and piqp_dflt_inf8_1e-8 at 1e-8, HiGHS from highs_1e-8 at 1e-8. D78: OSQP on the 37 Mittelmann LPs at 1e-4 and 1e-5. A series marked with a run (e.g. "Clarabel (1e-8)") is that run held to the plot's target; the docs set's labels name no run (D31), its source_run column does. The LP plots of fig/ and fig_cpu/ use 349 problems (make_figures' default drops the 5 MIPLIB instances on the benchmark list's first version only); the docs set (D30), fig_lp354/ and the per-tolerance table below use all 354. The 354-problem LP blocks are at the end.
- The docs set's bar charts (fig_docs/, D28: `--bar-order rank`) order series by verified solves, then SGM, as the tables here rank them. The other sets keep make_figures' default, SGM alone, so a bar's position there can differ from the series' rank.
- Checks: `RESULT: 187 passed, 0 failed` (CHECKS.txt).
- **cuOpt with its method forced** (D81): cuOpt PDLP (`method` = PDLP) at the target on LP and Mittelmann, and cuOpt barrier (`method` = barrier, its default tolerances; one run, cuopt_barrier_1e-4, held to each QP target). These are the only cuOpt series on the docs set (fig_docs/); the concurrent mode ("cuOpt concurrent (GPU)") stays in fig/ and fig_lp354/ for the results repo, and fig_cpu/ has no cuOpt series. No forced run exists on the infeasible sets, so the docs set shows cuOpt on no infeasibility figure, and the docs page's Netlib infeasible table leaves cuOpt out with a sentence saying why (DEC 2026-12-11 15:50Z; addendum_d81 open point 9). Verified solves, all problems: cuOpt barrier qp 1e-4 154 of 157; cuOpt barrier qp 1e-5 154 of 157; cuOpt barrier qp 1e-6 153 of 157; cuOpt PDLP lp 1e-4 212 of 354; cuOpt PDLP lp 1e-5 224 of 354; cuOpt PDLP lp 1e-6 239 of 354; cuOpt PDLP lpbig 1e-4 24 of 37; cuOpt PDLP lpbig 1e-5 21 of 37.
- **cuOpt concurrent (GPU)** (fig/ and fig_lp354/ only) runs natively at each plot's tolerance, like SCS and OSQP. Its API exposes no infeasibility certificate, so its infeasibility claims cannot be verified and it scores 0 on the infeasibility plots by rule. It did report infeasibility on most of the 29 problems (23 at 1e-4, 23 at 1e-6, 23 at 1e-8; 0 verified). On QP, 1 / 1 / 1 of its 157 rows (1e-4 / 1e-5 / 1e-6) are cuOpt's own `NumericalError` (solver_error), failures like any other. Its 138 rows of the 46 QP problems with free rows (identity rows with no finite bound) are from the re-run with those rows left out (D36b; bodono/solver_benchmarks#161), as the other adapters already did; on QPLIB 8515 and 8790 (6 of those rows) the D60 rows replace them. Its 24 rows of the 8 QPLIB instances with off-diagonal objective entries (8 per tag) are from the D60 re-run with the loader of bodono/solver_benchmarks#162, as are the other baseline solvers' 104 rows and SCS's 96 rows there.

## Headline (all problems; solved (SGM s))

| plot | 3.4.0 CPU | 3.3.2 CPU | 3.4.0 GPU | 3.3.2 GPU | baselines |
|---|---|---|---|---|---|
| qp 1e-4 (157) | 152 (3.48) | 149 (5.64) | 152 (3.59) | 150 (5.26) | cuOpt concurrent (GPU) 154 (1.28), cuOpt barrier (GPU) 154 (1.28), PIQP default (1e-8) 152 (2.75), Clarabel (1e-8) 152 (2.95), OSQP 140 (9.70), ProxQP 116 (30.0), HiGHS (1e-7) 105 (50.6) |
| qp 1e-5 (157) | 151 (4.72) | 145 (7.47) | 151 (4.47) | 146 (6.91) | cuOpt concurrent (GPU) 154 (1.28), cuOpt barrier (GPU) (1e-4) 154 (1.28), PIQP default (1e-8) 152 (2.75), Clarabel (1e-8) 152 (2.95), OSQP 137 (12.7), ProxQP 112 (34.9), HiGHS (1e-7) 96 (60.7) |
| qp 1e-6 (157) | 148 (6.09) | 142 (9.48) | 148 (6.15) | 145 (7.73) | cuOpt barrier (GPU) (1e-4) 153 (1.61), cuOpt concurrent (GPU) 152 (1.89), PIQP default (1e-8) 152 (2.75), Clarabel (1e-8) 151 (3.29), OSQP 126 (23.8), ProxQP 113 (33.1), HiGHS (1e-7) 87 (79.0) |
| lp 1e-4 (349) | 336 (6.42) | 331 (6.94) | 339 (5.41) | 333 (5.85) | HiGHS (1e-7) 337 (5.18), Clarabel (1e-8) 330 (8.72), PIQP default (1e-8) 318 (8.47), cuOpt concurrent (GPU) 293 (11.5), PDLP (OR-Tools) 282 (25.4), OSQP 260 (41.7), cuOpt PDLP (GPU) 208 (56.0) |
| lp 1e-5 (349) | 333 (8.39) | 323 (9.23) | 337 (7.20) | 327 (8.17) | HiGHS (1e-7) 337 (5.18), Clarabel (1e-8) 329 (8.96), PIQP default (1e-8) 315 (9.05), cuOpt concurrent (GPU) 287 (13.3), PDLP (OR-Tools) 264 (36.0), cuOpt PDLP (GPU) 220 (47.7), OSQP 219 (73.4) |
| lp 1e-6 (349) | 327 (10.7) | 314 (12.8) | 329 (9.74) | 320 (10.8) | HiGHS (1e-7) 337 (5.18), Clarabel (1e-8) 324 (10.1), PIQP default (1e-8) 311 (9.86), cuOpt concurrent (GPU) 278 (16.1), PDLP (OR-Tools) 263 (38.6), cuOpt PDLP (GPU) 235 (39.1), OSQP 175 (130) |
| lpbig 1e-4 (37) | 27 (228) | 27 (238) | 27 (178) | 30 (152) | cuOpt concurrent (GPU) 25 (110), cuOpt PDLP (GPU) 24 (123), Clarabel (1e-8) 21 (743), PDLP (OR-Tools) 18 (739), OSQP 17 (1146), HiGHS (1e-7) 15 (1697), PIQP default (1e-8) 12 (1384) |
| lpbig 1e-5 (37) | 25 (336) | 24 (391) | 25 (253) | 26 (264) | cuOpt PDLP (GPU) 21 (202), Clarabel (1e-8) 21 (743), cuOpt concurrent (GPU) 16 (412), HiGHS (1e-7) 15 (1697), PDLP (OR-Tools) 14 (1207), OSQP 14 (1673), PIQP default (1e-8) 12 (1384) |
| sdp 1e-4 (94) | 87 (52.0) | 83 (62.7) | 83 (55.9) | 81 (74.3) | Clarabel (1e-8) 71 (61.9), CVXOPT default (1e-6) 67 (102), SDPA (1e-7) 61 (93.2) |
| sdp 1e-6 (94) | 62 (177) | 60 (190) | 65 (180) | 54 (282) | Clarabel (1e-8) 69 (68.3), CVXOPT default 67 (102), SDPA (1e-7) 60 (99.1) |

Infeasibility (certificates verified at 10 x the target; all problems):

| plot | 3.4.0 CPU | 3.3.2 CPU | 3.4.0 GPU | 3.3.2 GPU | baselines |
|---|---|---|---|---|---|
| infeas 1e-4 (29) | 26 (6.15) | 25 (9.18) | 27 (5.26) | 25 (9.39) | PIQP default (1e-8) 27, Clarabel (1e-8) 27, HiGHS (1e-7) 25, PDLP (OR-Tools) 24, OSQP 16, cuOpt concurrent (GPU) 0 |
| infeas 1e-6 (29) | 26 (6.14) | 26 (7.00) | 26 (6.28) | 26 (6.98) | Clarabel (1e-8) 27, HiGHS (1e-7) 25, PIQP default, inf tol 1e-6 (1e-8) 24, PDLP (OR-Tools) 24, OSQP 17, cuOpt concurrent (GPU) 0 |
| infeas 1e-8 (29) | 26 (6.13) | 26 (7.45) | 27 (5.45) | 26 (7.26) | HiGHS 24, PDLP (OR-Tools) 24, Clarabel 23, PIQP default, inf tol 1e-8 18, OSQP 15, cuOpt concurrent (GPU) 0 |
| infsdp 1e-4 (4) | 4 (0.0133) | 4 (0.0145) | 4 (0.0305) | 4 (0.0639) | SDPA (1e-7) 4, Clarabel (1e-8) 4, CVXOPT default (1e-6) 4 |

## 3.4.0 against 3.3.2 per tolerance (real problems, one run each)

Each problem ran once per version per tolerance; there are no perturbed or repeated runs in these figures. A tolerance's problems are the union of its plots, with all 354 LPs (D30; the 12 problems in both the LP and the Mittelmann sets count once in each, at their two time limits). Gained / lost: problems one version solves and the other does not.

| tolerance | problems | 3.4.0 CPU | 3.3.2 CPU | CPU gained / lost | 3.4.0 GPU | 3.3.2 GPU | GPU gained / lost |
|---|---|---|---|---|---|---|---|
| 1e-4 | 642 | 607 | 595 | +16 / -4 | 606 | 599 | +13 / -6 |
| 1e-5 | 548 | 513 | 497 | +19 / -3 | 517 | 504 | +16 / -3 |
| 1e-6 | 605 | 541 | 520 | +28 / -7 | 546 | 523 | +27 / -4 |

Infeasibility sets (separate problems; a solve is a verified certificate): Netlib infeasible, 29 problems at 1e-4, 1e-6 and 1e-8, and SDPLIB infeasible, 4 problems at 1e-4; per plot in the table above.

## 3.4.0 against 3.3.2 per plot (all problems)

| plot | CPU solves | CPU SGM ratio 3.4.0/3.3.2 | GPU solves | GPU SGM ratio | 3.4.0 CPU rank among CPU series | 3.4.0 GPU rank among all |
|---|---|---|---|---|---|---|
| qp 1e-4 | 152 vs 149 (+3) | 0.616 | 152 vs 150 (+2) | 0.683 | 3 of 7 (tied on solves with 2) | 6 of 11 (tied on solves with 3) |
| qp 1e-5 | 151 vs 145 (+6) | 0.632 | 151 vs 146 (+5) | 0.647 | 3 of 7 | 5 of 11 (tied on solves with 1) |
| qp 1e-6 | 148 vs 142 (+6) | 0.643 | 148 vs 145 (+3) | 0.795 | 3 of 7 | 6 of 11 (tied on solves with 1) |
| lp 1e-4 | 336 vs 331 (+5) | 0.925 | 339 vs 333 (+6) | 0.925 | 2 of 7 | 1 of 11 |
| lp 1e-5 | 333 vs 323 (+10) | 0.909 | 337 vs 327 (+10) | 0.881 | 2 of 7 | 2 of 11 (tied on solves with 1) |
| lp 1e-6 | 327 vs 314 (+13) | 0.834 | 329 vs 320 (+9) | 0.906 | 2 of 7 | 2 of 11 |
| lpbig 1e-4 | 27 vs 27 (+0) | 0.960 | 27 vs 30 (-3) | 1.168 | 1 of 7 (tied on solves with 1) | 2 of 11 (tied on solves with 2) |
| lpbig 1e-5 | 25 vs 24 (+1) | 0.859 | 25 vs 26 (-1) | 0.960 | 1 of 7 | 2 of 11 (tied on solves with 1) |
| sdp 1e-4 | 87 vs 83 (+4) | 0.828 | 83 vs 81 (+2) | 0.753 | 1 of 5 | 2 of 7 (tied on solves with 1) |
| sdp 1e-6 | 62 vs 60 (+2) | 0.930 | 65 vs 54 (+11) | 0.638 | 3 of 5 | 3 of 7 |
| infeas 1e-4 | 26 vs 25 (+1) | 0.670 | 27 vs 25 (+2) | 0.560 | 3 of 7 | 3 of 10 (tied on solves with 2) |
| infeas 1e-6 | 26 vs 26 (+0) | 0.877 | 26 vs 26 (+0) | 0.900 | 2 of 7 (tied on solves with 1) | 3 of 10 (tied on solves with 3) |
| infeas 1e-8 | 26 vs 26 (+0) | 0.823 | 27 vs 26 (+1) | 0.751 | 1 of 7 (tied on solves with 1) | 1 of 10 |
| infsdp 1e-4 | 4 vs 4 (+0) | 0.920 | 4 vs 4 (+0) | 0.477 | 1 of 5 (tied on solves with 4) | 4 of 7 (tied on solves with 6) |

## Every plot (fig/: all series)

#### QP (Maros-Meszaros + QPLIB), target 1e-4, all problems (157 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | cuOpt concurrent (GPU) | 1e-4 | 154/157 | 1.28 | 0.001 |
| 2 | cuOpt barrier (GPU) | 1e-4 | 154/157 | 1.28 | 0.001 |
| 3 | PIQP default (1e-8) | 1e-8 | 152/157 | 2.75 | 0.001 |
| 4 | Clarabel (1e-8) | 1e-8 | 152/157 | 2.95 | 0.001 |
| 5 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 152/157 | 3.48 | 0.001 |
| 6 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 152/157 | 3.59 | 0.001 |
| 7 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 150/157 | 5.26 | 0.001 |
| 8 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 149/157 | 5.64 | 0.001 |
| 9 | OSQP | 1e-4 | 140/157 | 9.70 | 0.001 |
| 10 | ProxQP | 1e-4 | 116/157 | 30.0 | 0.001 |
| 11 | HiGHS (1e-7) | 1e-7 | 105/157 | 50.6 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +3 solves, SGM ratio 0.616; 3.4.0 vs 3.3.2 on GPU: +2 solves, SGM ratio 0.683
- SCS 3.4.0 CPU ranks 3 of 7 CPU series (tied on solves with 2); SCS 3.4.0 GPU ranks 6 of 11 series (tied on solves with 3) (verified solves first, then SGM)

#### QP (Maros-Meszaros + QPLIB), target 1e-4, largest quartile (40 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 40/40 | 8.00 | 0.001 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 39/40 | 7.44 | 0.001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 39/40 | 8.32 | 0.001 |
| 4 | cuOpt concurrent (GPU) | 1e-4 | 38/40 | 3.64 | 0.001 |
| 5 | cuOpt barrier (GPU) | 1e-4 | 38/40 | 3.64 | 0.001 |
| 6 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 38/40 | 12.3 | 0.001 |
| 7 | Clarabel (1e-8) | 1e-8 | 37/40 | 11.5 | 0.001 |
| 8 | PIQP default (1e-8) | 1e-8 | 36/40 | 13.0 | 0.001 |
| 9 | OSQP | 1e-4 | 31/40 | 31.9 | 0.001 |
| 10 | ProxQP | 1e-4 | 17/40 | 182 | 0.001 |
| 11 | HiGHS (1e-7) | 1e-7 | 12/40 | 363 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +1 solves, SGM ratio 0.675; 3.4.0 vs 3.3.2 on GPU: -1 solves, SGM ratio 0.930
- SCS 3.4.0 CPU ranks 1 of 7 CPU series; SCS 3.4.0 GPU ranks 2 of 11 series (tied on solves with 1) (verified solves first, then SGM)

#### QP (Maros-Meszaros + QPLIB), target 1e-5, all problems (157 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | cuOpt concurrent (GPU) | 1e-5 | 154/157 | 1.28 | 0.0001 |
| 2 | cuOpt barrier (GPU) (1e-4) | 1e-4 | 154/157 | 1.28 | 0.0001 |
| 3 | PIQP default (1e-8) | 1e-8 | 152/157 | 2.75 | 0.0001 |
| 4 | Clarabel (1e-8) | 1e-8 | 152/157 | 2.95 | 0.0001 |
| 5 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-5 | 151/157 | 4.47 | 0.0001 |
| 6 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-5 | 151/157 | 4.72 | 0.0001 |
| 7 | SCS 3.3.2 (GPU, cuDSS) | 1e-5 | 146/157 | 6.91 | 0.0001 |
| 8 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-5 | 145/157 | 7.47 | 0.0001 |
| 9 | OSQP | 1e-5 | 137/157 | 12.7 | 0.0001 |
| 10 | ProxQP | 1e-5 | 112/157 | 34.9 | 0.0001 |
| 11 | HiGHS (1e-7) | 1e-7 | 96/157 | 60.7 | 0.0001 |

- 3.4.0 vs 3.3.2 on CPU: +6 solves, SGM ratio 0.632; 3.4.0 vs 3.3.2 on GPU: +5 solves, SGM ratio 0.647
- SCS 3.4.0 CPU ranks 3 of 7 CPU series; SCS 3.4.0 GPU ranks 5 of 11 series (tied on solves with 1) (verified solves first, then SGM)

#### QP (Maros-Meszaros + QPLIB), target 1e-5, largest quartile (40 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | cuOpt barrier (GPU) (1e-4) | 1e-4 | 38/40 | 3.64 | 0.0001 |
| 2 | cuOpt concurrent (GPU) | 1e-5 | 38/40 | 3.67 | 0.0001 |
| 3 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-5 | 38/40 | 9.59 | 0.0001 |
| 4 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-5 | 38/40 | 12.0 | 0.0001 |
| 5 | Clarabel (1e-8) | 1e-8 | 37/40 | 11.5 | 0.0001 |
| 6 | PIQP default (1e-8) | 1e-8 | 36/40 | 13.0 | 0.0001 |
| 7 | SCS 3.3.2 (GPU, cuDSS) | 1e-5 | 36/40 | 14.5 | 0.0001 |
| 8 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-5 | 36/40 | 16.1 | 0.0001 |
| 9 | OSQP | 1e-5 | 31/40 | 37.0 | 0.0001 |
| 10 | ProxQP | 1e-5 | 17/40 | 185 | 0.0001 |
| 11 | HiGHS (1e-7) | 1e-7 | 9/40 | 412 | 0.0001 |

- 3.4.0 vs 3.3.2 on CPU: +2 solves, SGM ratio 0.745; 3.4.0 vs 3.3.2 on GPU: +2 solves, SGM ratio 0.660
- SCS 3.4.0 CPU ranks 1 of 7 CPU series; SCS 3.4.0 GPU ranks 3 of 11 series (tied on solves with 3) (verified solves first, then SGM)

#### QP (Maros-Meszaros + QPLIB), target 1e-6, all problems (157 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | cuOpt barrier (GPU) (1e-4) | 1e-4 | 153/157 | 1.61 | 1e-05 |
| 2 | cuOpt concurrent (GPU) | 1e-6 | 152/157 | 1.89 | 1e-05 |
| 3 | PIQP default (1e-8) | 1e-8 | 152/157 | 2.75 | 1e-05 |
| 4 | Clarabel (1e-8) | 1e-8 | 151/157 | 3.29 | 1e-05 |
| 5 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-6 | 148/157 | 6.09 | 1e-05 |
| 6 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-6 | 148/157 | 6.15 | 1e-05 |
| 7 | SCS 3.3.2 (GPU, cuDSS) | 1e-6 | 145/157 | 7.73 | 1e-05 |
| 8 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-6 | 142/157 | 9.48 | 1e-05 |
| 9 | OSQP | 1e-6 | 126/157 | 23.8 | 1e-05 |
| 10 | ProxQP | 1e-6 | 113/157 | 33.1 | 1e-05 |
| 11 | HiGHS (1e-7) | 1e-7 | 87/157 | 79.0 | 1e-05 |

- 3.4.0 vs 3.3.2 on CPU: +6 solves, SGM ratio 0.643; 3.4.0 vs 3.3.2 on GPU: +3 solves, SGM ratio 0.795
- SCS 3.4.0 CPU ranks 3 of 7 CPU series; SCS 3.4.0 GPU ranks 6 of 11 series (tied on solves with 1) (verified solves first, then SGM)

#### QP (Maros-Meszaros + QPLIB), target 1e-6, largest quartile (40 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | cuOpt barrier (GPU) (1e-4) | 1e-4 | 38/40 | 3.64 | 1e-05 |
| 2 | cuOpt concurrent (GPU) | 1e-6 | 37/40 | 5.08 | 1e-05 |
| 3 | PIQP default (1e-8) | 1e-8 | 36/40 | 13.0 | 1e-05 |
| 4 | Clarabel (1e-8) | 1e-8 | 36/40 | 13.8 | 1e-05 |
| 5 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-6 | 35/40 | 14.2 | 1e-05 |
| 6 | SCS 3.3.2 (GPU, cuDSS) | 1e-6 | 35/40 | 14.5 | 1e-05 |
| 7 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-6 | 35/40 | 16.4 | 1e-05 |
| 8 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-6 | 32/40 | 26.0 | 1e-05 |
| 9 | OSQP | 1e-6 | 31/40 | 41.9 | 1e-05 |
| 10 | ProxQP | 1e-6 | 15/40 | 224 | 1e-05 |
| 11 | HiGHS (1e-7) | 1e-7 | 8/40 | 459 | 1e-05 |

- 3.4.0 vs 3.3.2 on CPU: +3 solves, SGM ratio 0.632; 3.4.0 vs 3.3.2 on GPU: +0 solves, SGM ratio 0.974
- SCS 3.4.0 CPU ranks 3 of 7 CPU series; SCS 3.4.0 GPU ranks 5 of 11 series (tied on solves with 2) (verified solves first, then SGM)

#### LP (Netlib + Kennington + MIPLIB relaxations), target 1e-4, all problems (349 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 339/349 | 5.41 | 0.001 |
| 2 | HiGHS (1e-7) | 1e-7 | 337/349 | 5.18 | 0.001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 336/349 | 6.42 | 0.001 |
| 4 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 333/349 | 5.85 | 0.001 |
| 5 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 331/349 | 6.94 | 0.001 |
| 6 | Clarabel (1e-8) | 1e-8 | 330/349 | 8.72 | 0.001 |
| 7 | PIQP default (1e-8) | 1e-8 | 318/349 | 8.47 | 0.001 |
| 8 | cuOpt concurrent (GPU) | 1e-4 | 293/349 | 11.5 | 0.001 |
| 9 | PDLP (OR-Tools) | 1e-4 | 282/349 | 25.4 | 0.001 |
| 10 | OSQP | 1e-4 | 260/349 | 41.7 | 0.001 |
| 11 | cuOpt PDLP (GPU) | 1e-4 | 208/349 | 56.0 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +5 solves, SGM ratio 0.925; 3.4.0 vs 3.3.2 on GPU: +6 solves, SGM ratio 0.925
- SCS 3.4.0 CPU ranks 2 of 7 CPU series; SCS 3.4.0 GPU ranks 1 of 11 series (verified solves first, then SGM)

#### LP (Netlib + Kennington + MIPLIB relaxations), target 1e-4, largest quartile (88 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 84/88 | 18.8 | 0.001 |
| 2 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 81/88 | 19.0 | 0.001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 81/88 | 26.8 | 0.001 |
| 4 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 79/88 | 28.3 | 0.001 |
| 5 | HiGHS (1e-7) | 1e-7 | 76/88 | 31.0 | 0.001 |
| 6 | Clarabel (1e-8) | 1e-8 | 72/88 | 61.3 | 0.001 |
| 7 | PIQP default (1e-8) | 1e-8 | 61/88 | 54.3 | 0.001 |
| 8 | cuOpt concurrent (GPU) | 1e-4 | 51/88 | 63.6 | 0.001 |
| 9 | cuOpt PDLP (GPU) | 1e-4 | 46/88 | 89.5 | 0.001 |
| 10 | PDLP (OR-Tools) | 1e-4 | 45/88 | 153 | 0.001 |
| 11 | OSQP | 1e-4 | 44/88 | 220 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +2 solves, SGM ratio 0.946; 3.4.0 vs 3.3.2 on GPU: +3 solves, SGM ratio 0.990
- SCS 3.4.0 CPU ranks 1 of 7 CPU series; SCS 3.4.0 GPU ranks 1 of 11 series (verified solves first, then SGM)

#### LP (Netlib + Kennington + MIPLIB relaxations), target 1e-5, all problems (349 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | HiGHS (1e-7) | 1e-7 | 337/349 | 5.18 | 0.0001 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-5 | 337/349 | 7.20 | 0.0001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-5 | 333/349 | 8.39 | 0.0001 |
| 4 | Clarabel (1e-8) | 1e-8 | 329/349 | 8.96 | 0.0001 |
| 5 | SCS 3.3.2 (GPU, cuDSS) | 1e-5 | 327/349 | 8.17 | 0.0001 |
| 6 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-5 | 323/349 | 9.23 | 0.0001 |
| 7 | PIQP default (1e-8) | 1e-8 | 315/349 | 9.05 | 0.0001 |
| 8 | cuOpt concurrent (GPU) | 1e-5 | 287/349 | 13.3 | 0.0001 |
| 9 | PDLP (OR-Tools) | 1e-5 | 264/349 | 36.0 | 0.0001 |
| 10 | cuOpt PDLP (GPU) | 1e-5 | 220/349 | 47.7 | 0.0001 |
| 11 | OSQP | 1e-5 | 219/349 | 73.4 | 0.0001 |

- 3.4.0 vs 3.3.2 on CPU: +10 solves, SGM ratio 0.909; 3.4.0 vs 3.3.2 on GPU: +10 solves, SGM ratio 0.881
- SCS 3.4.0 CPU ranks 2 of 7 CPU series; SCS 3.4.0 GPU ranks 2 of 11 series (tied on solves with 1) (verified solves first, then SGM)

#### LP (Netlib + Kennington + MIPLIB relaxations), target 1e-5, largest quartile (88 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-5 | 82/88 | 23.7 | 0.0001 |
| 2 | SCS 3.3.2 (GPU, cuDSS) | 1e-5 | 80/88 | 24.4 | 0.0001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-5 | 79/88 | 36.2 | 0.0001 |
| 4 | HiGHS (1e-7) | 1e-7 | 76/88 | 31.0 | 0.0001 |
| 5 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-5 | 74/88 | 39.8 | 0.0001 |
| 6 | Clarabel (1e-8) | 1e-8 | 72/88 | 61.3 | 0.0001 |
| 7 | PIQP default (1e-8) | 1e-8 | 60/88 | 56.2 | 0.0001 |
| 8 | cuOpt PDLP (GPU) | 1e-5 | 52/88 | 66.3 | 0.0001 |
| 9 | cuOpt concurrent (GPU) | 1e-5 | 48/88 | 75.0 | 0.0001 |
| 10 | PDLP (OR-Tools) | 1e-5 | 39/88 | 210 | 0.0001 |
| 11 | OSQP | 1e-5 | 33/88 | 343 | 0.0001 |

- 3.4.0 vs 3.3.2 on CPU: +5 solves, SGM ratio 0.910; 3.4.0 vs 3.3.2 on GPU: +2 solves, SGM ratio 0.973
- SCS 3.4.0 CPU ranks 1 of 7 CPU series; SCS 3.4.0 GPU ranks 1 of 11 series (verified solves first, then SGM)

#### LP (Netlib + Kennington + MIPLIB relaxations), target 1e-6, all problems (349 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | HiGHS (1e-7) | 1e-7 | 337/349 | 5.18 | 1e-05 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-6 | 329/349 | 9.74 | 1e-05 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-6 | 327/349 | 10.7 | 1e-05 |
| 4 | Clarabel (1e-8) | 1e-8 | 324/349 | 10.1 | 1e-05 |
| 5 | SCS 3.3.2 (GPU, cuDSS) | 1e-6 | 320/349 | 10.8 | 1e-05 |
| 6 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-6 | 314/349 | 12.8 | 1e-05 |
| 7 | PIQP default (1e-8) | 1e-8 | 311/349 | 9.86 | 1e-05 |
| 8 | cuOpt concurrent (GPU) | 1e-6 | 278/349 | 16.1 | 1e-05 |
| 9 | PDLP (OR-Tools) | 1e-6 | 263/349 | 38.6 | 1e-05 |
| 10 | cuOpt PDLP (GPU) | 1e-6 | 235/349 | 39.1 | 1e-05 |
| 11 | OSQP | 1e-6 | 175/349 | 130 | 1e-05 |

- 3.4.0 vs 3.3.2 on CPU: +13 solves, SGM ratio 0.834; 3.4.0 vs 3.3.2 on GPU: +9 solves, SGM ratio 0.906
- SCS 3.4.0 CPU ranks 2 of 7 CPU series; SCS 3.4.0 GPU ranks 2 of 11 series (verified solves first, then SGM)

#### LP (Netlib + Kennington + MIPLIB relaxations), target 1e-6, largest quartile (88 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-6 | 77/88 | 35.3 | 1e-05 |
| 2 | HiGHS (1e-7) | 1e-7 | 76/88 | 31.0 | 1e-05 |
| 3 | SCS 3.3.2 (GPU, cuDSS) | 1e-6 | 76/88 | 31.9 | 1e-05 |
| 4 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-6 | 75/88 | 45.1 | 1e-05 |
| 5 | Clarabel (1e-8) | 1e-8 | 71/88 | 63.4 | 1e-05 |
| 6 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-6 | 70/88 | 51.3 | 1e-05 |
| 7 | PIQP default (1e-8) | 1e-8 | 58/88 | 60.7 | 1e-05 |
| 8 | cuOpt PDLP (GPU) | 1e-6 | 51/88 | 73.1 | 1e-05 |
| 9 | cuOpt concurrent (GPU) | 1e-6 | 42/88 | 105 | 1e-05 |
| 10 | PDLP (OR-Tools) | 1e-6 | 40/88 | 221 | 1e-05 |
| 11 | OSQP | 1e-6 | 20/88 | 466 | 1e-05 |

- 3.4.0 vs 3.3.2 on CPU: +5 solves, SGM ratio 0.879; 3.4.0 vs 3.3.2 on GPU: +1 solves, SGM ratio 1.106
- SCS 3.4.0 CPU ranks 2 of 7 CPU series; SCS 3.4.0 GPU ranks 1 of 11 series (verified solves first, then SGM)

#### Mittelmann LP, target 1e-4, all problems (37 problems; failures charged 5400 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 30/37 | 152 | 0.001 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 27/37 | 178 | 0.001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 27/37 | 228 | 0.001 |
| 4 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 27/37 | 238 | 0.001 |
| 5 | cuOpt concurrent (GPU) | 1e-4 | 25/37 | 110 | 0.001 |
| 6 | cuOpt PDLP (GPU) | 1e-4 | 24/37 | 123 | 0.001 |
| 7 | Clarabel (1e-8) | 1e-8 | 21/37 | 743 | 0.001 |
| 8 | PDLP (OR-Tools) | 1e-4 | 18/37 | 739 | 0.001 |
| 9 | OSQP | 1e-4 | 17/37 | 1146 | 0.001 |
| 10 | HiGHS (1e-7) | 1e-7 | 15/37 | 1697 | 0.001 |
| 11 | PIQP default (1e-8) | 1e-8 | 12/37 | 1384 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +0 solves, SGM ratio 0.960; 3.4.0 vs 3.3.2 on GPU: -3 solves, SGM ratio 1.168
- SCS 3.4.0 CPU ranks 1 of 7 CPU series (tied on solves with 1); SCS 3.4.0 GPU ranks 2 of 11 series (tied on solves with 2) (verified solves first, then SGM)

#### Mittelmann LP, target 1e-4, largest quartile (10 problems; failures charged 5400 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | cuOpt PDLP (GPU) | 1e-4 | 6/10 | 241 | 0.001 |
| 2 | cuOpt concurrent (GPU) | 1e-4 | 5/10 | 418 | 0.001 |
| 3 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 5/10 | 1216 | 0.001 |
| 4 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 4/10 | 2014 | 0.001 |
| 5 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 3/10 | 1599 | 0.001 |
| 6 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 3/10 | 2312 | 0.001 |
| 7 | Clarabel (1e-8) | 1e-8 | 2/10 | 3454 | 0.001 |
| 8 | PDLP (OR-Tools) | 1e-4 | 2/10 | 3847 | 0.001 |
| 9 | HiGHS (1e-7) | 1e-7 | 1/10 | 3509 | 0.001 |
| 10 | PIQP default (1e-8) | 1e-8 | 1/10 | 3841 | 0.001 |
| 11 | OSQP | 1e-4 | 1/10 | 4490 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: -1 solves, SGM ratio 1.148; 3.4.0 vs 3.3.2 on GPU: -2 solves, SGM ratio 1.315
- SCS 3.4.0 CPU ranks 2 of 7 CPU series; SCS 3.4.0 GPU ranks 5 of 11 series (tied on solves with 1) (verified solves first, then SGM)

#### Mittelmann LP, target 1e-5, all problems (37 problems; failures charged 5400 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | SCS 3.3.2 (GPU, cuDSS) | 1e-5 | 26/37 | 264 | 0.0001 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-5 | 25/37 | 253 | 0.0001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-5 | 25/37 | 336 | 0.0001 |
| 4 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-5 | 24/37 | 391 | 0.0001 |
| 5 | cuOpt PDLP (GPU) | 1e-5 | 21/37 | 202 | 0.0001 |
| 6 | Clarabel (1e-8) | 1e-8 | 21/37 | 743 | 0.0001 |
| 7 | cuOpt concurrent (GPU) | 1e-5 | 16/37 | 412 | 0.0001 |
| 8 | HiGHS (1e-7) | 1e-7 | 15/37 | 1697 | 0.0001 |
| 9 | PDLP (OR-Tools) | 1e-5 | 14/37 | 1207 | 0.0001 |
| 10 | OSQP | 1e-5 | 14/37 | 1673 | 0.0001 |
| 11 | PIQP default (1e-8) | 1e-8 | 12/37 | 1384 | 0.0001 |

- 3.4.0 vs 3.3.2 on CPU: +1 solves, SGM ratio 0.859; 3.4.0 vs 3.3.2 on GPU: -1 solves, SGM ratio 0.960
- SCS 3.4.0 CPU ranks 1 of 7 CPU series; SCS 3.4.0 GPU ranks 2 of 11 series (tied on solves with 1) (verified solves first, then SGM)

#### Mittelmann LP, target 1e-5, largest quartile (10 problems; failures charged 5400 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | cuOpt PDLP (GPU) | 1e-5 | 4/10 | 701 | 0.0001 |
| 2 | cuOpt concurrent (GPU) | 1e-5 | 3/10 | 1150 | 0.0001 |
| 3 | SCS 3.3.2 (GPU, cuDSS) | 1e-5 | 3/10 | 1681 | 0.0001 |
| 4 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-5 | 3/10 | 1718 | 0.0001 |
| 5 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-5 | 3/10 | 2529 | 0.0001 |
| 6 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-5 | 3/10 | 2553 | 0.0001 |
| 7 | Clarabel (1e-8) | 1e-8 | 2/10 | 3454 | 0.0001 |
| 8 | HiGHS (1e-7) | 1e-7 | 1/10 | 3509 | 0.0001 |
| 9 | PIQP default (1e-8) | 1e-8 | 1/10 | 3841 | 0.0001 |
| 10 | PDLP (OR-Tools) | 1e-5 | 1/10 | 4686 | 0.0001 |
| 11 | OSQP | 1e-5 | 1/10 | 4839 | 0.0001 |

- 3.4.0 vs 3.3.2 on CPU: +0 solves, SGM ratio 0.991; 3.4.0 vs 3.3.2 on GPU: +0 solves, SGM ratio 1.022
- SCS 3.4.0 CPU ranks 1 of 7 CPU series (tied on solves with 1); SCS 3.4.0 GPU ranks 4 of 11 series (tied on solves with 4) (verified solves first, then SGM)

#### SDP (SDPLIB + Mittelmann), target 1e-4, all problems (94 problems; failures charged 2700 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 87/94 | 52.0 | 0.001 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 83/94 | 55.9 | 0.001 |
| 3 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 83/94 | 62.7 | 0.001 |
| 4 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 81/94 | 74.3 | 0.001 |
| 5 | Clarabel (1e-8) | 1e-8 | 71/94 | 61.9 | 0.001 |
| 6 | CVXOPT default (1e-6) | 1e-6 | 67/94 | 102 | 0.001 |
| 7 | SDPA (1e-7) | 1e-7 | 61/94 | 93.2 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +4 solves, SGM ratio 0.828; 3.4.0 vs 3.3.2 on GPU: +2 solves, SGM ratio 0.753
- SCS 3.4.0 CPU ranks 1 of 5 CPU series; SCS 3.4.0 GPU ranks 2 of 7 series (tied on solves with 1) (verified solves first, then SGM)

#### SDP (SDPLIB + Mittelmann), target 1e-4, largest quartile (24 problems; failures charged 2700 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 22/24 | 319 | 0.001 |
| 2 | CVXOPT default (1e-6) | 1e-6 | 19/24 | 117 | 0.001 |
| 3 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 19/24 | 332 | 0.001 |
| 4 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 19/24 | 409 | 0.001 |
| 5 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 19/24 | 451 | 0.001 |
| 6 | SDPA (1e-7) | 1e-7 | 15/24 | 144 | 0.001 |
| 7 | Clarabel (1e-8) | 1e-8 | 12/24 | 288 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +3 solves, SGM ratio 0.779; 3.4.0 vs 3.3.2 on GPU: +0 solves, SGM ratio 0.736
- SCS 3.4.0 CPU ranks 1 of 5 CPU series; SCS 3.4.0 GPU ranks 3 of 7 series (tied on solves with 3) (verified solves first, then SGM)

#### SDP (SDPLIB + Mittelmann), target 1e-6, all problems (94 problems; failures charged 2700 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | Clarabel (1e-8) | 1e-8 | 69/94 | 68.3 | 1e-05 |
| 2 | CVXOPT default | 1e-6 | 67/94 | 102 | 1e-05 |
| 3 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-6 | 65/94 | 180 | 1e-05 |
| 4 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-6 | 62/94 | 177 | 1e-05 |
| 5 | SDPA (1e-7) | 1e-7 | 60/94 | 99.1 | 1e-05 |
| 6 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-6 | 60/94 | 190 | 1e-05 |
| 7 | SCS 3.3.2 (GPU, cuDSS) | 1e-6 | 54/94 | 282 | 1e-05 |

- 3.4.0 vs 3.3.2 on CPU: +2 solves, SGM ratio 0.930; 3.4.0 vs 3.3.2 on GPU: +11 solves, SGM ratio 0.638
- SCS 3.4.0 CPU ranks 3 of 5 CPU series; SCS 3.4.0 GPU ranks 3 of 7 series (verified solves first, then SGM)

#### SDP (SDPLIB + Mittelmann), target 1e-6, largest quartile (24 problems; failures charged 2700 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | CVXOPT default | 1e-6 | 19/24 | 117 | 1e-05 |
| 2 | SDPA (1e-7) | 1e-7 | 15/24 | 144 | 1e-05 |
| 3 | Clarabel (1e-8) | 1e-8 | 11/24 | 319 | 1e-05 |
| 4 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-6 | 10/24 | 1350 | 1e-05 |
| 5 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-6 | 10/24 | 1455 | 1e-05 |
| 6 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-6 | 9/24 | 1425 | 1e-05 |
| 7 | SCS 3.3.2 (GPU, cuDSS) | 1e-6 | 8/24 | 1731 | 1e-05 |

- 3.4.0 vs 3.3.2 on CPU: -1 solves, SGM ratio 1.056; 3.4.0 vs 3.3.2 on GPU: +2 solves, SGM ratio 0.840
- SCS 3.4.0 CPU ranks 5 of 5 CPU series; SCS 3.4.0 GPU ranks 5 of 7 series (tied on solves with 1) (verified solves first, then SGM)

#### Netlib infeasible, target 1e-4, all problems (29 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | PIQP default (1e-8) | 1e-8 | 27/29 | 3.77 | 0.001 |
| 2 | Clarabel (1e-8) | 1e-8 | 27/29 | 3.92 | 0.001 |
| 3 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 27/29 | 5.26 | 0.001 |
| 4 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 26/29 | 6.15 | 0.001 |
| 5 | HiGHS (1e-7) | 1e-7 | 25/29 | 9.10 | 0.001 |
| 6 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 25/29 | 9.18 | 0.001 |
| 7 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 25/29 | 9.39 | 0.001 |
| 8 | PDLP (OR-Tools) | 1e-4 | 24/29 | 30.5 | 0.001 |
| 9 | OSQP | 1e-4 | 16/29 | 72.1 | 0.001 |
| 10 | cuOpt concurrent (GPU) | 1e-4 | 0/29 | 900 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +1 solves, SGM ratio 0.670; 3.4.0 vs 3.3.2 on GPU: +2 solves, SGM ratio 0.560
- SCS 3.4.0 CPU ranks 3 of 7 CPU series; SCS 3.4.0 GPU ranks 3 of 10 series (tied on solves with 2) (verified solves first, then SGM)

#### Netlib infeasible, target 1e-4, largest quartile (8 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 8/8 | 0.377 | 0.001 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 8/8 | 0.408 | 0.001 |
| 3 | Clarabel (1e-8) | 1e-8 | 8/8 | 0.71 | 0.001 |
| 4 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 8/8 | 0.991 | 0.001 |
| 5 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 8/8 | 1.37 | 0.001 |
| 6 | PIQP default (1e-8) | 1e-8 | 7/8 | 8.14 | 0.001 |
| 7 | HiGHS (1e-7) | 1e-7 | 7/8 | 9.20 | 0.001 |
| 8 | PDLP (OR-Tools) | 1e-4 | 6/8 | 93.7 | 0.001 |
| 9 | OSQP | 1e-4 | 3/8 | 207 | 0.001 |
| 10 | cuOpt concurrent (GPU) | 1e-4 | 0/8 | 900 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +0 solves, SGM ratio 0.380; 3.4.0 vs 3.3.2 on GPU: +0 solves, SGM ratio 0.299
- SCS 3.4.0 CPU ranks 1 of 7 CPU series (tied on solves with 2); SCS 3.4.0 GPU ranks 2 of 10 series (tied on solves with 4) (verified solves first, then SGM)

#### Netlib infeasible, target 1e-6, all problems (29 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | Clarabel (1e-8) | 1e-8 | 27/29 | 3.92 | 1e-05 |
| 2 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-6 | 26/29 | 6.14 | 1e-05 |
| 3 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-6 | 26/29 | 6.28 | 1e-05 |
| 4 | SCS 3.3.2 (GPU, cuDSS) | 1e-6 | 26/29 | 6.98 | 1e-05 |
| 5 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-6 | 26/29 | 7.00 | 1e-05 |
| 6 | HiGHS (1e-7) | 1e-7 | 25/29 | 9.10 | 1e-05 |
| 7 | PIQP default, inf tol 1e-6 (1e-8) | 1e-8 | 24/29 | 12.0 | 1e-05 |
| 8 | PDLP (OR-Tools) | 1e-6 | 24/29 | 30.6 | 1e-05 |
| 9 | OSQP | 1e-6 | 17/29 | 64.9 | 1e-05 |
| 10 | cuOpt concurrent (GPU) | 1e-6 | 0/29 | 900 | 1e-05 |

- 3.4.0 vs 3.3.2 on CPU: +0 solves, SGM ratio 0.877; 3.4.0 vs 3.3.2 on GPU: +0 solves, SGM ratio 0.900
- SCS 3.4.0 CPU ranks 2 of 7 CPU series (tied on solves with 1); SCS 3.4.0 GPU ranks 3 of 10 series (tied on solves with 3) (verified solves first, then SGM)

#### Netlib infeasible, target 1e-6, largest quartile (8 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-6 | 8/8 | 0.342 | 1e-05 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-6 | 8/8 | 0.465 | 1e-05 |
| 3 | Clarabel (1e-8) | 1e-8 | 8/8 | 0.71 | 1e-05 |
| 4 | SCS 3.3.2 (GPU, cuDSS) | 1e-6 | 8/8 | 1.89 | 1e-05 |
| 5 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-6 | 8/8 | 2.38 | 1e-05 |
| 6 | PIQP default, inf tol 1e-6 (1e-8) | 1e-8 | 7/8 | 8.25 | 1e-05 |
| 7 | HiGHS (1e-7) | 1e-7 | 7/8 | 9.20 | 1e-05 |
| 8 | PDLP (OR-Tools) | 1e-6 | 6/8 | 94.0 | 1e-05 |
| 9 | OSQP | 1e-6 | 2/8 | 394 | 1e-05 |
| 10 | cuOpt concurrent (GPU) | 1e-6 | 0/8 | 900 | 1e-05 |

- 3.4.0 vs 3.3.2 on CPU: +0 solves, SGM ratio 0.143; 3.4.0 vs 3.3.2 on GPU: +0 solves, SGM ratio 0.246
- SCS 3.4.0 CPU ranks 1 of 7 CPU series (tied on solves with 2); SCS 3.4.0 GPU ranks 2 of 10 series (tied on solves with 4) (verified solves first, then SGM)

#### Netlib infeasible, target 1e-8, all problems (29 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-8 | 27/29 | 5.45 | 1e-07 |
| 2 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-8 | 26/29 | 6.13 | 1e-07 |
| 3 | SCS 3.3.2 (GPU, cuDSS) | 1e-8 | 26/29 | 7.26 | 1e-07 |
| 4 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-8 | 26/29 | 7.45 | 1e-07 |
| 5 | HiGHS | 1e-8 | 24/29 | 13.0 | 1e-07 |
| 6 | PDLP (OR-Tools) | 1e-8 | 24/29 | 30.8 | 1e-07 |
| 7 | Clarabel | 1e-8 | 23/29 | 15.9 | 1e-07 |
| 8 | PIQP default, inf tol 1e-8 | 1e-8 | 18/29 | 45.7 | 1e-07 |
| 9 | OSQP | 1e-8 | 15/29 | 88.8 | 1e-07 |
| 10 | cuOpt concurrent (GPU) | 1e-8 | 0/29 | 900 | 1e-07 |

- 3.4.0 vs 3.3.2 on CPU: +0 solves, SGM ratio 0.823; 3.4.0 vs 3.3.2 on GPU: +1 solves, SGM ratio 0.751
- SCS 3.4.0 CPU ranks 1 of 7 CPU series (tied on solves with 1); SCS 3.4.0 GPU ranks 1 of 10 series (verified solves first, then SGM)

#### Netlib infeasible, target 1e-8, largest quartile (8 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-8 | 8/8 | 0.333 | 1e-07 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-8 | 8/8 | 0.465 | 1e-07 |
| 3 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-8 | 8/8 | 2.11 | 1e-07 |
| 4 | SCS 3.3.2 (GPU, cuDSS) | 1e-8 | 8/8 | 2.45 | 1e-07 |
| 5 | HiGHS | 1e-8 | 7/8 | 11.3 | 1e-07 |
| 6 | Clarabel | 1e-8 | 6/8 | 23.1 | 1e-07 |
| 7 | PDLP (OR-Tools) | 1e-8 | 6/8 | 95.1 | 1e-07 |
| 8 | PIQP default, inf tol 1e-8 | 1e-8 | 3/8 | 162 | 1e-07 |
| 9 | OSQP | 1e-8 | 2/8 | 390 | 1e-07 |
| 10 | cuOpt concurrent (GPU) | 1e-8 | 0/8 | 900 | 1e-07 |

- 3.4.0 vs 3.3.2 on CPU: +0 solves, SGM ratio 0.158; 3.4.0 vs 3.3.2 on GPU: +0 solves, SGM ratio 0.190
- SCS 3.4.0 CPU ranks 1 of 7 CPU series (tied on solves with 1); SCS 3.4.0 GPU ranks 2 of 10 series (tied on solves with 3) (verified solves first, then SGM)

#### SDPLIB infeasible, target 1e-4, all problems (4 problems; failures charged 2700 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 4/4 | 0.0133 | 0.001 |
| 2 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 4/4 | 0.0145 | 0.001 |
| 3 | SDPA (1e-7) | 1e-7 | 4/4 | 0.0186 | 0.001 |
| 4 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 4/4 | 0.0305 | 0.001 |
| 5 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 4/4 | 0.0639 | 0.001 |
| 6 | Clarabel (1e-8) | 1e-8 | 4/4 | 0.129 | 0.001 |
| 7 | CVXOPT default (1e-6) | 1e-6 | 4/4 | 0.166 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +0 solves, SGM ratio 0.920; 3.4.0 vs 3.3.2 on GPU: +0 solves, SGM ratio 0.477
- SCS 3.4.0 CPU ranks 1 of 5 CPU series (tied on solves with 4); SCS 3.4.0 GPU ranks 4 of 7 series (tied on solves with 6) (verified solves first, then SGM)

#### SDPLIB infeasible, target 1e-4, largest quartile (4 problems; failures charged 2700 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 4/4 | 0.0133 | 0.001 |
| 2 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 4/4 | 0.0145 | 0.001 |
| 3 | SDPA (1e-7) | 1e-7 | 4/4 | 0.0186 | 0.001 |
| 4 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 4/4 | 0.0305 | 0.001 |
| 5 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 4/4 | 0.0639 | 0.001 |
| 6 | Clarabel (1e-8) | 1e-8 | 4/4 | 0.129 | 0.001 |
| 7 | CVXOPT default (1e-6) | 1e-6 | 4/4 | 0.166 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +0 solves, SGM ratio 0.920; 3.4.0 vs 3.3.2 on GPU: +0 solves, SGM ratio 0.477
- SCS 3.4.0 CPU ranks 1 of 5 CPU series (tied on solves with 4); SCS 3.4.0 GPU ranks 4 of 7 series (tied on solves with 6) (verified solves first, then SGM)

## LP on all 354 problems (fig_lp354/)

#### LP (354), target 1e-4, all problems (354 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 344/354 | 5.33 | 0.001 |
| 2 | HiGHS (1e-7) | 1e-7 | 341/354 | 5.28 | 0.001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 341/354 | 6.32 | 0.001 |
| 4 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 338/354 | 5.77 | 0.001 |
| 5 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 336/354 | 6.83 | 0.001 |
| 6 | Clarabel (1e-8) | 1e-8 | 335/354 | 8.74 | 0.001 |
| 7 | PIQP default (1e-8) | 1e-8 | 322/354 | 8.55 | 0.001 |
| 8 | cuOpt concurrent (GPU) | 1e-4 | 298/354 | 11.5 | 0.001 |
| 9 | PDLP (OR-Tools) | 1e-4 | 285/354 | 25.7 | 0.001 |
| 10 | OSQP | 1e-4 | 263/354 | 41.9 | 0.001 |
| 11 | cuOpt PDLP (GPU) | 1e-4 | 212/354 | 55.5 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +5 solves, SGM ratio 0.925; 3.4.0 vs 3.3.2 on GPU: +6 solves, SGM ratio 0.925
- SCS 3.4.0 CPU ranks 2 of 7 CPU series (tied on solves with 1); SCS 3.4.0 GPU ranks 1 of 11 series (verified solves first, then SGM)

#### LP (354), target 1e-4, largest quartile (89 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-4 | 85/89 | 18.5 | 0.001 |
| 2 | SCS 3.3.2 (GPU, cuDSS) | 1e-4 | 82/89 | 18.7 | 0.001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-4 | 82/89 | 26.3 | 0.001 |
| 4 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-4 | 80/89 | 27.8 | 0.001 |
| 5 | HiGHS (1e-7) | 1e-7 | 76/89 | 32.4 | 0.001 |
| 6 | Clarabel (1e-8) | 1e-8 | 73/89 | 62.4 | 0.001 |
| 7 | PIQP default (1e-8) | 1e-8 | 61/89 | 56.2 | 0.001 |
| 8 | cuOpt concurrent (GPU) | 1e-4 | 52/89 | 63.8 | 0.001 |
| 9 | cuOpt PDLP (GPU) | 1e-4 | 47/89 | 89.4 | 0.001 |
| 10 | PDLP (OR-Tools) | 1e-4 | 45/89 | 157 | 0.001 |
| 11 | OSQP | 1e-4 | 44/89 | 223 | 0.001 |

- 3.4.0 vs 3.3.2 on CPU: +2 solves, SGM ratio 0.946; 3.4.0 vs 3.3.2 on GPU: +3 solves, SGM ratio 0.989
- SCS 3.4.0 CPU ranks 1 of 7 CPU series; SCS 3.4.0 GPU ranks 1 of 11 series (verified solves first, then SGM)

#### LP (354), target 1e-5, all problems (354 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | HiGHS (1e-7) | 1e-7 | 341/354 | 5.28 | 0.0001 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-5 | 341/354 | 7.29 | 0.0001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-5 | 337/354 | 8.47 | 0.0001 |
| 4 | Clarabel (1e-8) | 1e-8 | 334/354 | 8.98 | 0.0001 |
| 5 | SCS 3.3.2 (GPU, cuDSS) | 1e-5 | 332/354 | 8.04 | 0.0001 |
| 6 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-5 | 328/354 | 9.07 | 0.0001 |
| 7 | PIQP default (1e-8) | 1e-8 | 319/354 | 9.12 | 0.0001 |
| 8 | cuOpt concurrent (GPU) | 1e-5 | 291/354 | 13.3 | 0.0001 |
| 9 | PDLP (OR-Tools) | 1e-5 | 267/354 | 36.2 | 0.0001 |
| 10 | cuOpt PDLP (GPU) | 1e-5 | 224/354 | 47.0 | 0.0001 |
| 11 | OSQP | 1e-5 | 222/354 | 73.2 | 0.0001 |

- 3.4.0 vs 3.3.2 on CPU: +9 solves, SGM ratio 0.934; 3.4.0 vs 3.3.2 on GPU: +9 solves, SGM ratio 0.907
- SCS 3.4.0 CPU ranks 2 of 7 CPU series; SCS 3.4.0 GPU ranks 2 of 11 series (tied on solves with 1) (verified solves first, then SGM)

#### LP (354), target 1e-5, largest quartile (89 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-5 | 82/89 | 25.0 | 0.0001 |
| 2 | SCS 3.3.2 (GPU, cuDSS) | 1e-5 | 81/89 | 24.0 | 0.0001 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-5 | 79/89 | 37.8 | 0.0001 |
| 4 | HiGHS (1e-7) | 1e-7 | 76/89 | 32.4 | 0.0001 |
| 5 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-5 | 75/89 | 39.0 | 0.0001 |
| 6 | Clarabel (1e-8) | 1e-8 | 73/89 | 62.4 | 0.0001 |
| 7 | PIQP default (1e-8) | 1e-8 | 60/89 | 58.2 | 0.0001 |
| 8 | cuOpt PDLP (GPU) | 1e-5 | 52/89 | 68.5 | 0.0001 |
| 9 | cuOpt concurrent (GPU) | 1e-5 | 48/89 | 77.3 | 0.0001 |
| 10 | PDLP (OR-Tools) | 1e-5 | 39/89 | 213 | 0.0001 |
| 11 | OSQP | 1e-5 | 33/89 | 346 | 0.0001 |

- 3.4.0 vs 3.3.2 on CPU: +4 solves, SGM ratio 0.968; 3.4.0 vs 3.3.2 on GPU: +1 solves, SGM ratio 1.040
- SCS 3.4.0 CPU ranks 1 of 7 CPU series; SCS 3.4.0 GPU ranks 1 of 11 series (verified solves first, then SGM)

#### LP (354), target 1e-6, all problems (354 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | HiGHS (1e-7) | 1e-7 | 341/354 | 5.28 | 1e-05 |
| 2 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-6 | 333/354 | 9.81 | 1e-05 |
| 3 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-6 | 331/354 | 10.8 | 1e-05 |
| 4 | Clarabel (1e-8) | 1e-8 | 329/354 | 10.1 | 1e-05 |
| 5 | SCS 3.3.2 (GPU, cuDSS) | 1e-6 | 324/354 | 10.8 | 1e-05 |
| 6 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-6 | 318/354 | 12.9 | 1e-05 |
| 7 | PIQP default (1e-8) | 1e-8 | 315/354 | 9.92 | 1e-05 |
| 8 | cuOpt concurrent (GPU) | 1e-6 | 282/354 | 16.1 | 1e-05 |
| 9 | PDLP (OR-Tools) | 1e-6 | 266/354 | 38.8 | 1e-05 |
| 10 | cuOpt PDLP (GPU) | 1e-6 | 239/354 | 38.6 | 1e-05 |
| 11 | OSQP | 1e-6 | 178/354 | 129 | 1e-05 |

- 3.4.0 vs 3.3.2 on CPU: +13 solves, SGM ratio 0.837; 3.4.0 vs 3.3.2 on GPU: +9 solves, SGM ratio 0.908
- SCS 3.4.0 CPU ranks 2 of 7 CPU series; SCS 3.4.0 GPU ranks 2 of 11 series (verified solves first, then SGM)

#### LP (354), target 1e-6, largest quartile (89 problems; failures charged 900 s)

| rank | series | run | solved | SGM (s) | verified at |
|---|---|---|---|---|---|
| 1 | **SCS 3.4.0 (GPU, cuDSS)** | 1e-6 | 77/89 | 36.8 | 1e-05 |
| 2 | HiGHS (1e-7) | 1e-7 | 76/89 | 32.4 | 1e-05 |
| 3 | SCS 3.3.2 (GPU, cuDSS) | 1e-6 | 76/89 | 33.4 | 1e-05 |
| 4 | **SCS 3.4.0 (CPU, MKL Pardiso)** | 1e-6 | 75/89 | 46.8 | 1e-05 |
| 5 | Clarabel (1e-8) | 1e-8 | 72/89 | 64.6 | 1e-05 |
| 6 | SCS 3.3.2 (CPU, MKL Pardiso) | 1e-6 | 70/89 | 53.1 | 1e-05 |
| 7 | PIQP default (1e-8) | 1e-8 | 58/89 | 62.7 | 1e-05 |
| 8 | cuOpt PDLP (GPU) | 1e-6 | 51/89 | 75.3 | 1e-05 |
| 9 | cuOpt concurrent (GPU) | 1e-6 | 42/89 | 108 | 1e-05 |
| 10 | PDLP (OR-Tools) | 1e-6 | 40/89 | 225 | 1e-05 |
| 11 | OSQP | 1e-6 | 20/89 | 470 | 1e-05 |

- 3.4.0 vs 3.3.2 on CPU: +5 solves, SGM ratio 0.881; 3.4.0 vs 3.3.2 on GPU: +1 solves, SGM ratio 1.103
- SCS 3.4.0 CPU ranks 2 of 7 CPU series; SCS 3.4.0 GPU ranks 1 of 11 series (verified solves first, then SGM)

## Figure sets

- `fig/<T>/`, `fig/infeas_<T>/`, `fig/infsdp_1e-4/`: all four SCS series and every baseline (landing grids in `fig/1e-4/landing_grid.png`, `fig/1e-5/landing_grid_1e-5.png`).
- `fig_cpu/`: CPU series only (no cuDSS SCS, no cuOpt of any mode), for the CPU-first verdict.
- `fig_docs/`: SCS 3.4.0 only, labelled "SCS (CPU, MKL Pardiso)" / "SCS (GPU, cuDSS)", with both landing grids; all 354 LPs (D30; the grids' LP row is the largest quarter of the 354), bars by verified solves, then SGM (D28), labels without run tags (D31; PIQP's and CVXOPT's default runs read "PIQP" and "CVXOPT"), cuOpt only as its forced methods (D81) and on no infeasibility figure (D27, D81).
- `fig_lp354/`: the LP family on all 354 problems.
- Every bar chart of every set is in layout C (D76): verified solves in a panel of their own beside the shifted geometric mean. Every set draws each series from the same run (D77 gives Clarabel, SDPA and CVXOPT their default runs on SDPLIB infeasible everywhere, which D55 had given the docs set alone).
- Counts and SGMs of a series do not depend on the other series shown, so `fig_cpu` and `fig_docs` repeat `fig`'s numbers, the docs set's LP those of `fig_lp354` (CHECKS 4c); only the profile curves change.

