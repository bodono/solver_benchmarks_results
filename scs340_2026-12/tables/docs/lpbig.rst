.. list-table:: Mittelmann LP set: verified solves out of 37 and shifted geometric mean time (s), tolerance 1e-4, 1800 s limit
   :header-rows: 1
   :widths: 40 20 20

   * - Solver
     - verified solves
     - geometric mean (s)
   * - SCS (GPU, cuDSS)
     - 27
     - 178
   * - SCS (CPU, MKL Pardiso)
     - 27
     - 228
   * - cuOpt (GPU)
     - 25
     - 110
   * - Clarabel
     - 21
     - 672
   * - PDLP (OR-Tools)
     - 21
     - 676
   * - HiGHS
     - 15
     - 1697
   * - PIQP
     - 11
     - 1684
