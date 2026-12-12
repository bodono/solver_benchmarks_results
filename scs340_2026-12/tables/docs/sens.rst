.. list-table:: Verified solves and shifted geometric mean time (s) at the 1e-4 and 1e-5 targets
   :header-rows: 1
   :widths: 30 24 12 12 12 12

   * - Problem set
     - Solver
     - solved 1e-4
     - time 1e-4
     - solved 1e-5
     - time 1e-5
   * - Maros-Meszaros and QPLIB QPs, largest quartile (40)
     - cuOpt barrier (GPU)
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
     - 12
     - 37
     - 12
   * - 
     - PIQP
     - 36
     - 13
     - 36
     - 13
   * - 
     - OSQP
     - 31
     - 32
     - 31
     - 37
   * - 
     - ProxQP
     - 17
     - 182
     - 17
     - 185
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
     - 73
     - 62
     - 73
     - 62
   * - 
     - PIQP
     - 61
     - 56
     - 60
     - 58
   * - 
     - cuOpt PDLP (GPU)
     - 47
     - 89
     - 52
     - 68
   * - 
     - PDLP (OR-Tools)
     - 45
     - 157
     - 39
     - 213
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
     - cuOpt PDLP (GPU)
     - 24
     - 123
     - 21
     - 202
   * - 
     - Clarabel
     - 21
     - 743
     - 21
     - 743
   * - 
     - HiGHS
     - 15
     - 1697
     - 15
     - 1697
   * - 
     - PDLP (OR-Tools)
     - 18
     - 739
     - 14
     - 1207
   * - 
     - OSQP
     - 17
     - 1146
     - 14
     - 1673
   * - 
     - PIQP
     - 12
     - 1384
     - 12
     - 1384
