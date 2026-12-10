.. list-table:: Verified solves and shifted geometric mean time (s) at the 1e-4 and 1e-5 targets; the interior-point and simplex solvers are shown from the same run at both
   :header-rows: 1
   :widths: 30 24 12 12 12 12

   * - Problem set
     - Solver
     - solved 1e-4
     - time 1e-4
     - solved 1e-5
     - time 1e-5
   * - Maros-Meszaros and QPLIB QPs, largest quartile (40)
     - cuOpt (GPU)
     - 38
     - 4
     - 38
     - 4
   * - 
     - SCS (GPU, cuDSS)
     - 39
     - 7
     - 38
     - 10
   * - 
     - SCS (CPU, MKL Pardiso)
     - 39
     - 8
     - 38
     - 12
   * - 
     - Clarabel
     - 37
     - 11
     - 37
     - 11
   * - 
     - PIQP
     - 37
     - 12
     - 37
     - 12
   * - 
     - OSQP
     - 31
     - 32
     - 31
     - 37
   * - 
     - ProxQP
     - 17
     - 185
     - 16
     - 205
   * - 
     - HiGHS
     - 12
     - 363
     - 9
     - 412
   * - Netlib, Kennington and MIPLIB-relaxation LPs, largest quartile (89)
     - SCS (GPU, cuDSS)
     - 85
     - 19
     - 82
     - 25
   * - 
     - SCS (CPU, MKL Pardiso)
     - 82
     - 26
     - 79
     - 38
   * - 
     - HiGHS
     - 76
     - 32
     - 76
     - 32
   * - 
     - Clarabel
     - 74
     - 61
     - 70
     - 72
   * - 
     - PIQP
     - 62
     - 55
     - 61
     - 57
   * - 
     - PDLP (OR-Tools)
     - 55
     - 134
     - 51
     - 162
   * - 
     - cuOpt (GPU)
     - 52
     - 64
     - 48
     - 77
   * - 
     - OSQP
     - 44
     - 223
     - 33
     - 346
   * - Mittelmann LP set (37)
     - SCS (GPU, cuDSS)
     - 27
     - 178
     - 25
     - 253
   * - 
     - SCS (CPU, MKL Pardiso)
     - 27
     - 228
     - 25
     - 336
   * - 
     - Clarabel
     - 21
     - 672
     - 21
     - 672
   * - 
     - cuOpt (GPU)
     - 25
     - 110
     - 16
     - 412
   * - 
     - HiGHS
     - 15
     - 1697
     - 15
     - 1697
   * - 
     - PDLP (OR-Tools)
     - 21
     - 676
     - 14
     - 1207
   * - 
     - PIQP
     - 11
     - 1684
     - 10
     - 1743
