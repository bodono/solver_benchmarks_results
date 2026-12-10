.. list-table:: Achieved accuracy of the runs shown at the 1e-4 target: median and 90th percentile of the largest relative KKT residual over each solver's verified solves (returns that fail the check are excluded for every solver)
   :header-rows: 2
   :widths: 20 10 11 11 11 11 11 11 11 11

   * - Solver
     - run
     - QP
     -
     - LP
     -
     - Mittelmann
     -
     - SDP
     -
   * -
     -
     - median
     - 90th
     - median
     - 90th
     - median
     - 90th
     - median
     - 90th
   * - SCS (CPU)
     - 1e-4
     - 1e-5
     - 9e-5
     - 2e-5
     - 8e-5
     - 4e-5
     - 9e-5
     - 9e-5
     - 1e-4
   * - SCS (GPU, cuDSS)
     - 1e-4
     - 1e-5
     - 8e-5
     - 2e-5
     - 8e-5
     - 3e-5
     - 9e-5
     - 9e-5
     - 1e-4
   * - OSQP
     - 1e-4
     - 5e-5
     - 1e-4
     - 6e-5
     - 1e-4
     - --
     - --
     - --
     - --
   * - PDLP (OR-Tools)
     - 1e-5
     - --
     - --
     - 1e-5
     - 1e-4
     - 2e-5
     - 2e-4
     - --
     - --
   * - cuOpt (GPU)
     - 1e-4
     - 3e-8
     - 3e-7
     - 2e-13
     - 1e-4
     - 1e-4
     - 7e-4
     - --
     - --
   * - ProxQP
     - 1e-5
     - 2e-6
     - 8e-6
     - --
     - --
     - --
     - --
     - --
     - --
   * - Clarabel
     - 1e-6 (1e-8 SDP)
     - 2e-7
     - 1e-6
     - 1e-7
     - 2e-6
     - 3e-7
     - 2e-6
     - 8e-8
     - 2e-6
   * - PIQP
     - 1e-6
     - 2e-7
     - 8e-7
     - 1e-7
     - 4e-6
     - 9e-8
     - 8e-5
     - --
     - --
   * - HiGHS
     - 1e-7
     - 5e-8
     - 4e-5
     - 7e-16
     - 1e-12
     - 2e-14
     - 5e-11
     - --
     - --
   * - SDPA
     - 1e-6
     - --
     - --
     - --
     - --
     - --
     - --
     - 2e-7
     - 5e-6
   * - CVXOPT
     - 1e-6
     - --
     - --
     - --
     - --
     - --
     - --
     - 1e-8
     - 3e-7
