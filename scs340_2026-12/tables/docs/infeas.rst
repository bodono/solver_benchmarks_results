.. list-table:: Infeasibility detection, Netlib infeasible LPs (29 problems): verified certificates of infeasibility or unboundedness at each target, checked at ten times the target, and shifted geometric mean time (s) with failures charged three times the 300 s limit
   :header-rows: 1
   :widths: 28 12 12 12 12 12 12

   * - Solver
     - certified 1e-4
     - gm 1e-4
     - certified 1e-6
     - gm 1e-6
     - certified 1e-8
     - gm 1e-8
   * - SCS (GPU, cuDSS)
     - 27
     - 5.26
     - 26
     - 6.28
     - 27
     - 5.45
   * - SCS (CPU, MKL Pardiso)
     - 26
     - 6.15
     - 26
     - 6.14
     - 26
     - 6.13
   * - HiGHS
     - 25
     - 9.10
     - 25
     - 9.10
     - 24
     - 12.96
   * - PDLP (OR-Tools)
     - 24
     - 30.51
     - 24
     - 30.57
     - 24
     - 30.83
   * - Clarabel
     - 27
     - 3.90
     - 27
     - 3.90
     - 23
     - 15.92
   * - PIQP
     - 24
     - 12.02
     - 23
     - 15.71
     - 21
     - 25.48
   * - OSQP
     - 16
     - 72.06
     - 17
     - 64.88
     - 15
     - 88.81
   * - cuOpt (GPU)
     - 0
     - 900.00
     - 0
     - 900.00
     - 0
     - 900.00
