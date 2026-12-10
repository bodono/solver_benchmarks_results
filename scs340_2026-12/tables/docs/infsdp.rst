.. list-table:: Infeasibility detection, SDPLIB infeasible SDPs (4 problems): verified certificates at a target of 1e-4 (checked at 1e-3), and shifted geometric mean time (s)
   :header-rows: 1
   :widths: 40 20 20

   * - Solver
     - certified
     - gm time
   * - SCS (CPU, MKL Pardiso)
     - 4
     - 0.01
   * - SDPA
     - 4
     - 0.02
   * - SCS (GPU, cuDSS)
     - 4
     - 0.03
   * - Clarabel
     - 4
     - 0.13
   * - CVXOPT
     - 4
     - 0.17
