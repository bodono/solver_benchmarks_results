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
   * - cuOpt (GPU)
     - 154
     - 1.3
     - 38
     - 3.6
     - 152
     - 1.9
     - 37
     - 5.1
   * - PIQP
     - 153
     - 2.5
     - 37
     - 11.6
     - 153
     - 2.5
     - 37
     - 11.6
   * - Clarabel
     - 152
     - 2.8
     - 37
     - 10.9
     - 149
     - 3.8
     - 35
     - 14.4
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
     - 113
     - 33.7
     - 17
     - 185.1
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
