# Errata: December 2026 campaign (SCS 3.4.0)

Use [`../scs340_2026-12_corrected`](../scs340_2026-12_corrected/) for this campaign's results. An audit of the harness in December 2026 found faults that affect this folder's rows, tables and figures; [bodono/solver_benchmarks#171](https://github.com/bodono/solver_benchmarks/pull/171) fixes them. The corrected folder has the affected solvers' rows run again, with every row scored again, describes each fix, and gives [every count before and after](../scs340_2026-12_corrected/tables/changes.csv).

- HiGHS, PDLP, PIQP and cuOpt were given variable bounds as general constraints. This cost PDLP and cuOpt's PDLP the most: with native bounds, and PDLP still on one thread, they verify 313 and 273 of the 354 LPs at 1e-4, against 285 and 212 here.
- ProxQP was given one-sided rows in a form that led to false infeasibility claims (122 of 157 QPs at 1e-4, against 116 here).
- A run that ended in a numerical breakdown counted as a failure even when the point it returned passes the check. This affects SDPA most: 87 of the 94 SDPs at 1e-4, against 61 here. SDPA's times here also include an error check made after the solve.
- Clarabel's and cpo3's solutions of QPs and LPs were judged by the duality gap of their conic form, not the problem's own.
- Loading a problem counted against the time limit, which mattered on the Mittelmann set.
- The infeasible LP `greenbea` was posed with more than its first set of bounds.

PDLP ran on one thread here, its default, which this folder's README does not say. In the corrected folder it runs on 4, like the other multithreaded solvers, and verifies 310 of the 354 LPs.

SCS's counts are the same in both folders. The rows, tables and figures here are left as published, and so is the release archive. The comparison of SCS 3.4.0 with 3.3.2 is only in this folder; it does not depend on the other solvers' rows.
