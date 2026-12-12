.. list-table:: QP: verified solves and shifted geometric mean time (s); all 157 problems / largest quartile (40)
   :header-rows: 1
   :widths: 26 12 12 12 12 12 12 12 12

   * - Solver
     - solved 1e-4
     - gm 1e-4
     - solved 1e-4 (largest)
     - gm 1e-4 (largest)
     - solved 1e-6
     - gm 1e-6
     - solved 1e-6 (largest)
     - gm 1e-6 (largest)
   * - cuOpt barrier (GPU)
     - 154
     - 1.3
     - 38
     - 3.6
     - 153
     - 1.6
     - 38
     - 3.6
   * - PIQP
     - 152
     - 2.8
     - 36
     - 13.0
     - 152
     - 2.8
     - 36
     - 13.0
   * - Clarabel
     - 152
     - 3.0
     - 37
     - 11.5
     - 151
     - 3.3
     - 36
     - 13.8
   * - SCS (CPU, MKL Pardiso)
     - 152
     - 3.5
     - 39
     - 8.3
     - 148
     - 6.1
     - 35
     - 16.4
   * - SCS (GPU, cuDSS)
     - 152
     - 3.6
     - 39
     - 7.4
     - 148
     - 6.1
     - 35
     - 14.2
   * - OSQP
     - 140
     - 9.7
     - 31
     - 31.9
     - 126
     - 23.8
     - 31
     - 41.9
   * - ProxQP
     - 116
     - 30.0
     - 17
     - 181.8
     - 113
     - 33.1
     - 15
     - 224.1
   * - HiGHS
     - 105
     - 50.6
     - 12
     - 363.4
     - 87
     - 79.0
     - 8
     - 459.3
