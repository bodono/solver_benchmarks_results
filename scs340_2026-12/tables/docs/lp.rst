.. list-table:: LP: verified solves and shifted geometric mean time (s); all 354 problems / largest quartile (89)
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
   * - SCS (GPU, cuDSS)
     - 344
     - 5.3
     - 85
     - 18.5
     - 333
     - 9.8
     - 77
     - 36.8
   * - HiGHS
     - 341
     - 5.3
     - 76
     - 32.4
     - 341
     - 5.3
     - 76
     - 32.4
   * - SCS (CPU, MKL Pardiso)
     - 341
     - 6.3
     - 82
     - 26.3
     - 331
     - 10.8
     - 75
     - 46.8
   * - Clarabel
     - 335
     - 8.7
     - 73
     - 62.4
     - 329
     - 10.1
     - 72
     - 64.6
   * - PIQP
     - 322
     - 8.5
     - 61
     - 56.2
     - 315
     - 9.9
     - 58
     - 62.7
   * - PDLP (OR-Tools)
     - 285
     - 25.7
     - 45
     - 156.6
     - 266
     - 38.8
     - 40
     - 224.5
   * - OSQP
     - 263
     - 41.9
     - 44
     - 223.5
     - 178
     - 128.8
     - 20
     - 469.9
   * - cuOpt PDLP (GPU)
     - 212
     - 55.5
     - 47
     - 89.4
     - 239
     - 38.6
     - 51
     - 75.3
