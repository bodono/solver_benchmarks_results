.. list-table:: Solvers, the test sets each ran and their settings; "target" is the accuracy of the plot or table (1e-4, 1e-5 or 1e-6 on the optimality sets, down to 1e-8 for certificates)
   :header-rows: 1
   :widths: 30 26 44

   * - Solver
     - test sets
     - settings
   * - SCS 3.4.0, CPU (MKL Pardiso) and GPU (cuDSS 1.0.0)
     - all
     - target tolerance; iteration limit 1e6
   * - OSQP 1.1.3
     - QP, LP, Mittelmann, infeasible LP
     - target tolerance; iteration limit 1e6
   * - ProxQP 0.8.4 (proxsuite)
     - QP
     - target tolerance; iteration limit 1e6
   * - OR-Tools PDLP 9.15
     - LP, Mittelmann, infeasible LP
     - target tolerance (its default is 1e-6)
   * - cuOpt 26.10.1, PDLP (method forced to PDLP)
     - LP, Mittelmann
     - target tolerance
   * - cuOpt 26.10.1, barrier (method forced to barrier)
     - QP
     - its default tolerances; one run, scored at every QP target
   * - Clarabel 0.11.1
     - all
     - defaults (1e-8)
   * - PIQP 0.8.1
     - QP, LP, Mittelmann, infeasible LP
     - defaults (1e-8 absolute, 1e-9 relative); certificate tolerance 1e-6 and 1e-8 at those targets
   * - HiGHS 1.16.1
     - QP, LP, Mittelmann, infeasible LP
     - defaults (1e-7); 1e-8 at the 1e-8 certificate target
   * - SDPA (sdpa-python 0.2.3)
     - SDP, infeasible SDP
     - defaults (1e-7); objective bounds widened from ±1e5 to ±1e30
   * - CVXOPT 1.3.3
     - SDP, infeasible SDP
     - defaults (abstol 1e-7, reltol 1e-6, feastol 1e-7)
