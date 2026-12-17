# SCS 3.4.0 benchmark campaign, December 2026

Run 2026-12-01 to 2026-12-13 (container starts in the shards' `host.txt`, cpo3's included: first
2026-12-01T10:52Z, last 2026-12-13T19:00Z) on [Modal](https://modal.com) with
[bodono/solver_benchmarks](https://github.com/bodono/solver_benchmarks) at master `daa3e999` (#156, warm-up of every
solve before its timed region), plus runner-only and fix commits listed under "Harness" below. Results feed the SCS
documentation's benchmarks page for SCS 3.4.0 (cvxgrp/scs, docs/src/benchmarks). It replaces the November 2026
campaign ([`../scs332_2026-11`](../scs332_2026-11), SCS 3.3.2) for the page: every row here was produced again,
SCS and every other solver; nothing is carried over from November.

Every count on the page is of KKT-verified statuses: each row is checked independently against the KKT conditions at
10 x the plot's target tolerance, with promotion of time- or iteration-limited points that pass, and certificates held
strictly; raw solver statuses are never used. A run time above 1.01 x the time limit is a failure (the late rule).

Paths in this file are relative to this folder, or, written `archive:<path>`, to the top directory
`scs340_campaign_2026-12/` of the release archive (see "Layout"). The build's own files (`tables/build/`), some record identifiers (the `_d60` shard suffix) and the
archive's campaign tools refer to the campaign's steps by short internal labels; every step that matters
for the data is described below in words.

## Solvers

- **SCS 3.4.0**, built from source (bodono/scs-python with the SCS core given as `scs_source`; static MKL on libgomp
  with OpenMP and the parallel PSD projection, `-Dmkl_static_threading=gnu_thread -Duse_openmp=true
  -Duse_parallel_psd=true`, MKL Pardiso on the CPU; cuDSS on the GPU, `-Dlink_cudss=true -Dint32=true
  -Duse_openmp=true -Duse_parallel_psd=true`; `SCS_BUILD_THREADS=1`). This is a threaded benchmark build; the PyPI
  wheel uses a sequential MKL and no OpenMP. Two core commits, by family:
  - cvxgrp/scs `afb60b25852c43f7e7f10dca332cd7946eaa9ff3` ("Box cone: BOX_T_RY_FACTOR 300 with the t row's own
    stopping test"; scs-python `750937a14e1acbd283f60ceb1b9e9768a9f5ac99`) on qp, lp, Mittelmann and the Netlib
    infeasible LPs (campaign `scs340g_afb60b25_v333`). It is reachable from `refs/pull/576/head` of cvxgrp/scs
    (head `65f9f876`; #576 was merged as `db80fb22`).
  - cvxgrp/scs `9e4036858105c8c92cd04c0a7db21bb76ed47d46` ("Bump version to 3.4.0"; scs-python
    `2ad0c682ac889f400103256de2d0f7e6de3a3f0c`) on sdp and the SDPLIB infeasible SDPs (campaign `scs340f_v333`). It is
    `refs/pull/567/head` of cvxgrp/scs (#567, the version bump to 3.4.0).
  - The Python package version recorded for every SCS build reads 3.3.2 (`pkg scs 3.3.2` in `host.txt`), so every
    check uses the commits that each shard's `host.txt` records (`scs-python <sha> scs_source <sha>`).
- **SCS 3.3.2**, the same threaded build: SCS core `4f97b32d3788e736e3c08e77b56d9299ae69b8d2` = tag 3.3.2 + #534 +
  #536 (`scs_update_settings`, additive only), scs-python `2b339815dca31757597d68cb8a346ea8c75e80ee` (campaign
  `scs340f_v332`; not the PyPI wheel).
- **Other solvers**, each at the version of the solver in the image that ran it (the `pkg` lines of its shards'
  `host.txt`, and `solver_package_versions` in every row that ran): Clarabel 0.11.1, PIQP 0.8.1, OSQP 1.1.3, ProxQP
  0.8.4 (proxsuite), HiGHS 1.16.1 (highspy), PDLP from OR-Tools 9.15.6755, NVIDIA cuOpt 26.10.1 (cuopt-cu12), CVXOPT
  1.3.3 and SDPA (sdpa-python 0.2.3). The images differ in the packages they carry besides: the PDLP image has highspy
  1.11.0 and the cuOpt image highspy 1.15.1, and neither ran a HiGHS row. QTQP and qpo3 are not part of this
  campaign.
  - cuOpt 26.10.1 also ran with its `method` forced: barrier on the QPs (`cuopt_barrier_1e-4`, one run at its
    default tolerances) and PDLP on the LPs and the Mittelmann set (`cuopt_pdlp_<tag>`).
  - PIQP and CVXOPT also ran at their defaults (`piqp_dflt_1e-8`, with certificate runs `piqp_dflt_inf6_1e-8`
    and `piqp_dflt_inf8_1e-8` on the Netlib infeasible LPs; `cvxopt_dflt_1e-6`), Clarabel at its 1e-8
    default, SDPA at its 1e-7 default.
- **cpo3**, cpo3-org/cpo3 main at `3d20e201e08717ef5784152f85bbc907723af59f` (version string 0.0.1), built on Modal from that commit
  (campaign `scs340_cpo3`, harness below). Its `max_iters` 200 series are `cpo3_1e-8` on QP, LP and Mittelmann
  and `cpo3_inf4_1e-8` and `cpo3_inf6_1e-8` on Netlib infeasible. In them, the rows that failed verification at
  that commit at 10 x the series tolerance, other than the four the harness killed (27 rows; a fifth problem ran
  out of memory and returned no row), are from a re-run at `2f8d9da95adfaef67989ffc11d96f3e9907f508a`, then the
  head of cpo3-org/cpo3#32, which returns the best iterate at the iteration and time limits and after a numerical
  breakdown. The re-run used the same settings and harness (campaign `scs340_cpo3_patch`, launches `c3_p_small` and
  `c3_p_mitt`). On 2026-12-14 cpo3-org/cpo3#31, which raised the default `max_iters` from 100 to 200, and #32 were
  merged, #32 as `0df5cb0b813e7ab95951f0a5396455d4eb49ce8e` after a rebase onto #31, so `2f8d9da9` is no longer on
  a cpo3 branch and is kept as the tag `scs340-benchmarks-2026-12` in cpo3-org/cpo3; `0df5cb0b`'s only code change
  from it is the default `max_iters`, the value the re-run set. Every row that
  recorded its runtime names its commit (`metadata.runtime.solver_package_vcs.cpo3.commit_id`). Every row cpo3
  returned records its `threads` setting, 1 (`info.threads`). A re-run row's `metadata.splice` names its shard
  and the row it replaced, which stays in `archive:raw_shards/scs340_cpo3/` and
  `archive:verified_shards/scs340_cpo3/`. cpo3 is in this folder's QP, LP, Mittelmann and Netlib-infeasible
  tables and in the figures `all/`, `cpu/`, `lp354/` and `readme/`, not in the SCS documentation's
  (`figures/docs/`, the build's, unchanged, and `tables/docs/`). No PSD cone: no sdp or SDPLIB-infeasible rows.
- **Libraries of the SCS images**, from `tools/bench_modal.py` of `daa3e999`. That file is unchanged at `929d312`.
  - CPU image: Intel's static MKL 2026.1.0, on its libgomp layer. It is pinned as `MKL_STATIC_VERSION = "2026.1.0"`:
    the `mkl-static` and `mkl-include` 2026.1.0 wheels, unpacked to `/opt/mkl-static` as scs-python's wheel build
    does.
  - GPU image: `nvidia/cuda:12.6.3-devel-ubuntu22.04`, with cuDSS from NVIDIA's apt repository. The image runs
    `apt-get update && apt-get install -y cudss` (`tools/bench_modal.py` line 385 at `daa3e999`). That metapackage
    installs cuDSS's CUDA 12 and CUDA 13 builds.
  - **cuDSS is not pinned to a version.** A rebuild of the image installs whatever version NVIDIA's repository then
    holds, so it can differ from the version these rows ran with. The SCS build is pointed at the CUDA 12 library:
    `cudss.pc` and `LD_LIBRARY_PATH` name `/usr/lib/x86_64-linux-gnu/libcudss/12`.
  - **The installed cuDSS is recorded per container**: each `host.txt` block lists `dpkg-query -W 'libcudss*'`.
    - Every GPU container block of the SCS shards' `host.txt` reads `libcudss1-cuda-12 1.0.0.35-1` (cuDSS 1.0.0.35),
      with NVIDIA driver 620.70.06.
    - That is 225 blocks in the host files of the SCS shards as merged for the QPLIB re-run (`archive:scs_roots/`):
      83 for SCS 3.3.2, 84 for 9e403685 and 58 for afb60b25. Each count includes the 4 blocks of the QPLIB re-run's
      host copies (`host_d60__*_d60.txt`), where the record of the re-run's 1e-6 shard appears twice, beside
      `qp_qplib_<id>_1e-6` and `qp_qplib_<id>_1e-6_rem`.
    - The same blocks list one more cuDSS, the pip package `nvidia-cudss-cu12 0.7.1.6`, in the image's Python
      environment. The SCS build is not pointed at it. It came with cuOpt (`cuopt-cu12 26.10.1` requires
      `nvidia-cudss-cu12 >=0.7,<0.8`, through `libcuopt-cu12` and `libcuopt-mathopt-cu12`), in an image layer added
      after the SCS build, and is not on the loader's search path:
      - Order of the GPU image (`tools/bench_modal.py` lines 379-427 at `daa3e999`): the apt cuDSS, the hand-written
        `cudss.pc`, `LD_LIBRARY_PATH`, the harness and solver packages (no cuDSS among them), the SCS build, and only
        then `pip install cuopt-cu12`. The image build logs of the three SCS builds (`archive:modal_logs/`) show, in
        this order: SCS's cuDSS module imports ("cuDSS build ok") with `libcudss1-cuda-12 1.0.0.35-1` installed and
        no `libcudss0-*` package; the cuOpt layer downloads `nvidia_cudss_cu12-0.7.1.6`; the module imports again
        ("cuDSS still ok").
      - The pip copy sits under the Python environment's `site-packages/nvidia/`, which no search path names. The
        first directory on `LD_LIBRARY_PATH` that holds a `libcudss.so.1` is the apt CUDA 12 one. Workers inherit
        the image's environment, and no harness module sets `LD_LIBRARY_PATH` or `LD_PRELOAD`.
      - The warm-up record of every SCS cuDSS row in those shards (5,466 rows: 1,886 for SCS 3.3.2, 1,886 for
        9e403685, 1,694 for afb60b25) lists only `scs` and `scs._scs_cudss` as imported, and one cuBLAS mapped, the
        CUDA 12.6 toolkit's (`libcublas.so.12.6.4.1`), not the copy that came with cuOpt.
      - No record names the libcudss file a process mapped. The statement rests on the image recipe, its build
        logs, the search path and the warm-up records above.
    - The counts are in `evidence/cudss_hosts/cudss_hosts.txt`, written by `evidence/cudss_hosts/cudss_hosts.py` on
      2026-12-10 (`python3 -I -B evidence/cudss_hosts/cudss_hosts.py <archive>/scs_roots` writes it again).

## Hardware

Every container checked its hardware on start and handed its job back if it was on another host type. In the shards
used, every container block of every `host.txt` reads host type 25/1 (AMD EPYC, cpu family 25 model 1, Zen 3), 4
threads; every GPU container ran on an NVIDIA A100-SXM4-80GB on a 25/1 host. Container blocks counted on 2026-12-14,
over every raw shard of each campaign in the archive (`archive:raw_shards/<campaign>/`), all on 25/1 with 4 threads:

- SCS 3.3.2: 179 (82 GPU), of which 173 (79 GPU) in its 161 shards and 6 (3 GPU) in its 6 `_d60` shards.
- SCS 9e403685: 180 (83 GPU), of which 174 (80 GPU) in its 161 shards and 6 (3 GPU) in its 6 `_d60` shards.
- SCS afb60b25: 130 (57 GPU), of which 123 (54 GPU) in its 119 shards and 7 (3 GPU) in its 6 `_d60` shards.
- Every other solver: 623 (75 GPU) over its 565 shards on the volume copy (`archive:raw_shards/scs340f_bl`: used,
  superseded and replacing alike), of which 21 (3 GPU) in its 19 `_d60` shards.
- cpo3: 105 over its 68 shards (`archive:raw_shards/scs340_cpo3`) and 30 over the re-run's 27
  (`archive:raw_shards/scs340_cpo3_patch`), none GPU; its smoke (7 shards) and thread measurement
  (4 shards) campaigns are in the archive too.

## Campaigns (Modal volume `scs-bench-results`)

| Campaign | What | Shards (raw) |
|---|---|---|
| `scs340f_v332` | SCS 3.3.2 (4f97b32d), CPU and cuDSS, every family | 161 + 6 `_d60` (167) |
| `scs340f_v333` | SCS 9e403685, CPU and cuDSS, every family; the page uses its 42 sdp and SDPLIB-infeasible shards | 161 + 6 `_d60` (167) |
| `scs340g_afb60b25_v333` | SCS afb60b25, CPU and cuDSS, qp, lp, Mittelmann and Netlib infeasible | 119 + 6 `_d60` (125) |
| `scs340_cpo3` | cpo3 (`3d20e201`), qp, lp, Mittelmann and Netlib infeasible: launches `c3_qp`, `c3_infeas`, `c3_lp`, `c3_mitt_6`, `c3_mitt_4`, and at its defaults with `max_iters` 200 `c3_d200_qp`, `c3_d200_infeas`, `c3_d200_lp`, `c3_d200_mitt` | 65 + 3 with no row (68) |
| `scs340_cpo3_patch` | cpo3 (`2f8d9da9`, then the head of cpo3-org/cpo3#32), the 27 rows of the `max_iters` 200 series re-run, one per shard: launches `c3_p_small`, `c3_p_mitt` | 27 |
| `scs340_cpo3_smoke`, `scs340_cpo3_thr` | cpo3's two smoke tests, on 2026-12-11 before the first launches (3 shards) and on 2026-12-12 before the `c3_d200_*` launches (4 shards), and its thread measurement on 2026-12-11 (archive only; no row in `merged/`) | 7, 4 |
| `scs340f_bl` | every other solver: launches `bl_mitt`, `bl_mitt_x`, `bl_lp`, `bl_sdp`, `bl_qp`, `bl_infeas`, `bl_dflt_highs`, `bl_cuopt`, the later launches `bl_def_mitt`, `bl_def_ipm`, `bl_def_qplib`, `bl_osqp_mitt`, `bl_cuopt_barrier_qp`, `bl_cuopt_pdlp_lp`, `bl_cuopt_pdlp_mitt`, and the replacing launches `bl_cert`, `bl_dflt_cvxopt`, `bl_cuopt_fr`, `bl_qplib_offdiag`, `bl_qplib_offdiag_cuopt` (below) | 483 used + 79 replacing + 3 with no row (565) |

The 6 `_d60` shards of each SCS campaign are its QPLIB re-run (below), in `archive:raw_shards/<campaign>/` beside
its other shards and merged into its qp shards in `archive:scs_roots/`. The 19 `_d60` shards of `scs340f_bl` are
among its 79 replacing shards.

The 3 `scs340f_bl` shards with no row are Clarabel's solo runs that ran out of memory in the 64 GiB `cpu_big`
container: `lpbig_mittelmann2_clarabel_1e-6_solo_L1_sixm1000obs` (`bl_mitt`),
`lpbig_mittelmann2_clarabel_1e-4_solo_L1_sixm250obs` (`bl_mitt_x`) and
`lpbig_mittelmann2_clarabel_1e-8_solo_L1_sixm1000obs` (`bl_def_mitt`). Each holds `manifest.json`, `events.jsonl` and
`host.txt` but no `results.jsonl`; the build counts each as a failure (`assembly.json` `oom_shards`).

The 3 `scs340_cpo3` shards with no row are cpo3's solo runs on L1_sixm1000obs that ran out of memory in its 64 GiB
`cpo3_cpu` container, in the order of `tables/cpo3/assembly_cpo3.json` `sources`:
`lpbig_mittelmann2_cpo3_1e-6_solo_L1_sixm1000obs` (`c3_mitt_6`),
`lpbig_mittelmann2_cpo3_1e-4_solo_L1_sixm1000obs` (`c3_mitt_4`) and
`lpbig_mittelmann2_cpo3_1e-8_solo_L1_sixm1000obs` (`c3_d200_mitt`, at its defaults). None has a `results.jsonl`; the cpo3 stage
counts each as a failure (`sources` and `added_rows`).

**Which SCS 3.4.0 rows the page uses.** `merged/` and the tables hold the afb60b25 rows on the box families (qp,
lp, Mittelmann, Netlib infeasible) and the 9e403685 rows on sdp and SDPLIB infeasible. The 119 box-family shards of
`scs340f_v333` (9e403685: qp 20, lp 54, Mittelmann 39, Netlib infeasible 6) and its 6 `_d60` shards, whose 48 QPLIB
re-run rows are merged into those qp shards, are in the release archive only (`archive:raw_shards/scs340f_v333/` and
`archive:scs_roots/suite/`).

**Replacing launches.** Some rows were re-run after the first runs; each re-run row takes the place of the row with
the same (dataset, problem, solver id) in the shard it supersedes, when the shard is verified (the runs themselves are
not changed). 647 rows in all:

| Launch | Rows | Why |
|---|---|---|
| `bl_cert` | 191 | claim rows re-run with certificate tolerances at the tighter of the tag and the solver's default (2026-12-04) |
| `bl_dflt_cvxopt` | 196 | CVXOPT's SDP and infeasible rows at its 1e-7 default feastol (2026-12-09) |
| `bl_cuopt_fr` | 138 (132 used) | cuOpt's QP rows on the 46 problems with free rows, after the adapter fix (below) |
| `bl_qplib_offdiag` | 104 | every CPU baseline row on the 8 QPLIB instances with off-diagonal objective entries, after the loader fix (below) |
| `bl_qplib_offdiag_cuopt` | 24 | cuOpt's rows on the same 8, after the same fix |

191 + 196 + 138 + 104 + 24 - 6 overridden = 647 (the build's count, `tables/build/assembly.json`).

**Where the replacing runs are described.** A verified shard that had rows replaced keeps the `manifest.json` of its
original (superseded) shard, so it describes the original run. For every replacing launch alike (`bl_cert`,
`bl_dflt_cvxopt`, `bl_cuopt_fr`, `bl_qplib_offdiag` and `bl_qplib_offdiag_cuopt`), `verify_bl.py` (`archive:campaign_tools/baseline/`) copies
only the replacing shard's `host.txt` beside the verified shard, as `host_<replacing shard>.txt`: 79 copies in 71
verified shards on 2026-12-10 (`bl_cert` 41 in 40, `bl_dflt_cvxopt` 13 in 9, `bl_cuopt_fr` 6 in 6, the two QPLIB launches 19 in 19; the
three `qp_qplib_cuopt_<tag>` shards hold both a `_fr` and a `_d60` copy). Each replacing shard's `manifest.json` stays
in its own shard directory (`archive:raw_shards/scs340f_bl/<shard>/`), and the build's `assembly.json` names it for
each of the 79 replacing shards (`bl_cert_sources`: `manifest_json`, `manifest_sha256`) and for each of the 647
replaced rows (`replaced_rows`: `cert_shard`, `cert_manifest`). In addition, as the plan of CVXOPT's default-feasibility-tolerance re-run specified, each of the 13
`bl_dflt_cvxopt` shards' `manifest.json` is copied, byte for byte, beside the verified shard it supersedes as
`manifest_<dflt shard>.json`: 13 files in the 9 verified shards that hold the 13 `host_*_dflt*.txt` copies
(`archive:verified_shards/scs340f_bl/<superseded shard>/manifest_<dflt shard>.json`). `verify_bl.py` has no code that
writes them: they were made when this folder and its archive were assembled (2026-12-14), each checked equal to the
`manifest_sha256` that `assembly.json` records for its shard, and they exist only in the archive (the verified shards
the build read are unchanged).

## The cuOpt free-row fix (2026-12-10)

- **Cause.** cuOpt 26.10.1's barrier is NaN at iteration 0 on every problem whose model keeps an identity row with
  both bounds infinite (a free row); the harness's adapter kept them. Fixed in bodono/solver_benchmarks#161, merged as
  `9b02b394ae44ea6dece33b3dee995d4d9de567d3`. The runner diff used is `847b4aa7..564249b` of the baseline harness
  (= the PR's `3724a78..45c2192`), file `diffs/sb-baseline_847b4aa7..564249b_d36b_cuopt_free_rows.diff` (sha256
  `e7c1746f89ec9d3b7bc0166a298f38e6811c1f5b99acbf41b9e072f3f86a25c9`; `solver_benchmarks/solvers/cuopt_adapter.py` and
  its test, `tests/test_cuopt_adapter.py`).
- **Re-run.** `bl_cuopt_fr`: cuOpt at 1e-4, 1e-5 and 1e-6 on the 46 problems with free rows (42 Maros-Meszaros;
  QPLIB 8515, 8616, 8790, 8938), 138 rows in 6 shards, settings as `bl_cuopt`, A100-SXM4-80GB on 25/1, adapter
  sha256 `549fe2f15ba1...`. Result: all 46 verify optimal at every tag; cuOpt QP 108 / 108 / 106 -> 154 / 154 / 152
  of 157, gained 46 at each tag, lost none.
- **The 138 replacing rows** with the sha256 of each line, and whether the build uses it: `records/d36b_rows.tsv`
  (each checked equal to the build's `assembly.json`). 132 are used; the 6 rows of QPLIB 8515 and 8790 are kept in
  their shards but replaced by the QPLIB re-run's rows (below).
- **Shards** (sha256 of `results.jsonl` / `manifest.json` / `host.txt`, in `archive:raw_shards/scs340f_bl/<shard>/`;
  the same in `records/rerun_shards.tsv`):

  | Shard | Rows | results.jsonl | manifest.json | host.txt |
  |---|---|---|---|---|
  | `qp_maros_meszaros_cuopt_1e-4_fr` | 42 | `6eb973b8d1d881e9d7e54598271b81f719a510219e659c1a3809b9794a1fc2ac` | `b656a1a4eac09793b2c840d9f8993c5d6731d424ae185c7823541ebe1bd17839` | `7220e56c1fb2ddf6c09992caf60b9f29fbd5c92096a90d1b93f4ecb777b2c303` |
  | `qp_maros_meszaros_cuopt_1e-5_fr` | 42 | `d652d710159fdf480371129624dd49618417c8f6b6205b32199ac5fda1b151cd` | `b11254d6a7e33a9d6ae9bae7ac8f6e98e4bbcdcf2346907ac6a134e35dd0f590` | `27a121df6e08ee3f5de2cec1a964a1997c7ee04b495702a5b44813bee8373a84` |
  | `qp_maros_meszaros_cuopt_1e-6_fr` | 42 | `d9a9abd21cd15a86cfcd66b5628fe0ad2e1d5bae695a15d4e9a6e8dbacb07664` | `9ebce16dda773e62c50c350ce1072eeab0cecae58c89bb9645f166a1bbc9e05a` | `5b37a970f87d8f6a862bdcb71f46d008088722242380fb7a63156ba5f1efb28e` |
  | `qp_qplib_cuopt_1e-4_fr` | 4 | `f9e15ab44923e75b5614d063e0a1e8890b0506cb266505149a28b8259871a29b` | `b8023f354535032fe1d67fbce0846791bde7119f40dd3461115643e8a0a6fed6` | `1be30c3e567f4779b5055da1853cd618b493e0396aac7d3d018c549786c52eb5` |
  | `qp_qplib_cuopt_1e-5_fr` | 4 | `b78b6c081620cff7e22346fc4a4f93b004946d5fcf9389a6a5d429fac8ab9aef` | `e3e88b0058d1a3e83dabd32dffc6376dfe506c9fcedf5383f8bde3be5eacb584` | `e44054d55a8ab7c202a3c2768805e12df2df94734bdc0e236cd2ecfa70b68151` |
  | `qp_qplib_cuopt_1e-6_fr` | 4 | `39702135e62b956a9c7c620641526f2193386d9df15cf80b683f7605ecf7ea17` | `716eea2bfb226d9265e7799ebae653aeb687ddda0ae1d600d11629681bb2d36e` | `1551ef00125b2bd083dbf2d39e3471560f57cff371c53be265c219b7fb600005` |

- **Not re-run.** The 1,556 other `bl_cuopt` rows (333 QP, 1,223 LP) had byte-identical cuOpt input under the fix (a
  container count found identical DataModel and SolverSettings calls on 531 of the 577 problems and all 6 settings
  sets). They stand as run by `847b4aa7` and carry no `free_rows_dropped` key. QPLIB 8602's 1e-6 time limit stays as
  recorded.
- **Verification changed exactly the 6 cuOpt QP verified shards** (`results.jsonl` sha256, before the free-row fix ->
  after it; the QPLIB three again after the QPLIB fix):

  | Verified shard | Before the free-row fix | After the free-row fix | After the QPLIB fix (in use) |
  |---|---|---|---|
  | `qp_maros_meszaros_cuopt_1e-4` | `11a2e56dfdf49b6de71f0268971728cb3f32ceb96a9a2778d45dd86729d73e02` | `66655e1a3f69796cb4fc56f83ffa8ffadc175cf9a3e2f5c67f6efec142147b14` | same |
  | `qp_maros_meszaros_cuopt_1e-5` | `6cd2888c4e294b8b7f83ba3f527e7d622b36849bfde33e0f18c980ac49d86bd5` | `9405eba5e8a58e2959eb4d7e8d042ac744976ae620a7903e9eb48112233405e8` | same |
  | `qp_maros_meszaros_cuopt_1e-6` | `1529ca772ef39eb32a4e8aef3b6a33345cd7d412412f583aa59cc132bbd6e900` | `faa79168d35ead84a1a54f55df75e1f2b30c2cd886abef4b0ceda331dca6bae6` | same |
  | `qp_qplib_cuopt_1e-4` | `c06a9826db3d163fc009b7644636b4526f7f38413633df028c77aeda59978405` | `2dd1175022c35df752820136d903884c4b333c14215f4f48c164e494deb15c26` | `9b3a9cbb48fd86aab315341582a8ea44c1fd25a166d51fc96baf10af28571944` |
  | `qp_qplib_cuopt_1e-5` | `bc252bdcc107459be4b03c25fa46676ee2393cfdce24579a755ba97a712af8cf` | `d422676f3d5c6f60bcd230b329e688286b5a41875b296649527d468726738120` | `40c02bde8efdfd90a480b045f64a6d9fd7a03681fcc651aa7ef4de067124d6c8` |
  | `qp_qplib_cuopt_1e-6` | `d77150ae661b0e582b494a71c0541f96f5f4198fb852a1a5be11c7de6a39848c` | `82002e4af8aa9919c771b40debb66f9267a46a244eeae2dfa388062abd0ac742` | `774396aad56883af3c621e779d7b1fe38a8c6a4dfc6369c12cb742df35ef9e93` |

  "Before" is the snapshot `archive:superseded_verified/before_d36b/` (its `SHA256SUMS` covers all 367 verified
  files; the snapshot keeps the 6 shards' `results.jsonl`); "after the free-row fix" for the QPLIB three is the copy saved before
  the QPLIB re-run's verification (`archive:superseded_verified/after_d36b_before_d60/`); the Maros-Meszaros three did not change
  after the free-row fix. "In use" is `archive:verified_shards/scs340f_bl/<shard>/results.jsonl`.

## The QPLIB off-diagonal fix (2026-12-10)

- **Cause.** `problem_classes/qplib.py` mirrored the listed lower triangle (P + triu(P,1).T), so every listed
  off-diagonal objective entry counted twice; qplib.zib.de's files count each once. Fixed in
  bodono/solver_benchmarks#162, merged as `5ce75630bbf9930ab18fc2daeeb06c977e06bbff`, which poses the problems as
  qplib.zib.de does. 8 of the 19 QPLIB instances have such entries: 8515, 8559, 8567, 8790, 8792, 8845, 8906, 8991;
  the other 11 are unaffected. Every re-run row that verifies optimal is within 10 x tag of qplib.zib.de's published
  optimum except three rows of 8567 at 1e-6 (OSQP, and SCS 9e403685 on CPU and cuDSS), whose objective error is about
  three times their residuals; they stay verified optimal.
- **No longer duplicates.** Posed the old way, QPLIB 8559 and 8567 were the Maros-Meszaros problems CVXQP1_L and
  CVXQP3_L (identical verified objectives), so the QP set counted two problems twice. Posed as on qplib.zib.de they are
  the QPLIB problems. QPLIB 8515, posed the old way, was nonconvex (CUTEst BLOWEYA); it is now convex.
- **Harness.** Two commits, each one commit on the campaign's harness, changing only `problem_classes/qplib.py`, to
  blob `c693ed1384a72d5826babdd5b725dc6226ccc85c`, the file of #162's merge (old blob `b6b9daf`):
  - SCS rows: `929d31271bb3c9ba2465420fd6a96aa98c98fb50` on `daa3e999` (the harness of the SCS campaigns);
  - baseline rows: `2813b20b92731fed4d263b4da8b89b715706da35` on `564249b` (= `847b4aa7` + the cuOpt free-row fix).
  The two diffs are byte-identical: `diffs/sb-340f-d60_daa3e999..929d312.diff` and
  `diffs/sb-baseline-d60_564249b..2813b20.diff` (sha256 `17713b880aefc1083c5ff7aac592be23d82ee963e06ae17827b5c5fad36dfb0b`).
  Neither commit is pushed; the diffs are published here with the data.
- **Baseline shards** (every baseline series on the 8, at every tag; launch `bl_qplib_offdiag`, 104 rows in 16
  shards, and launch `bl_qplib_offdiag_cuopt`, 24 rows in 3 shards; each `<superseded shard>_d60`):
  `qp_qplib_clarabel_1e-{4,6}_d60`, `qp_qplib_highs_1e-{4,6,7}_d60` (the 1e-7 shard supersedes `bl_dflt_highs`'s),
  `qp_qplib_osqp_1e-{4,5,6}_d60`, `qp_qplib_piqp_1e-{4,6}_d60`, `qp_qplib_proxqp_1e-{4,5,6}_p{0,1}_d60`,
  `qp_qplib_cuopt_1e-{4,5,6}_d60`. sha256 of each: `records/rerun_shards.tsv`. Verified with
  `verify_bl.py --d60 C1+G3` (C1 and G3 name the two launches): 128 replacements over 19 superseded shards
  (`archive:verified_shards/verify_summary.json`, key `"d60"`).
- **A setting deviation: Clarabel's `tol_infeas_rel` on 16 rows.** The rows are `clarabel_1e-4` and `clarabel_1e-6`
  on QPLIB 8515, 8559, 8567, 8790, 8792, 8845, 8906 and 8991, from `qp_qplib_clarabel_1e-4_d60` and
  `qp_qplib_clarabel_1e-6_d60`.
  - They ran with `tol_infeas_rel` 1e-8: the re-run shards' `manifest.json`, dated 2026-12-10T10:04:14Z and 10:06:16Z.
    Their other settings are those of the rows they replace: `tol_feas`, `tol_gap_abs`, `tol_gap_rel` and
    `tol_infeas_abs` at the tag, 4 threads and a 300 s limit.
  - The rows they replace, and the other 11 QPLIB rows of the same two shards, ran with `tol_infeas_rel` equal to
    the tag. Those shards ran on 2026-12-04 at 09:00:08Z and 09:19:22Z. At 10:13Z that day the config files were
    changed to `tol_infeas_rel` 1e-8 under the campaign's certificate rule (the tighter of the tag and Clarabel's
    default). The two shards were not run again then because they held no claim row, and the QPLIB re-run took the
    config files as they then were.
  - The verified shards `qp_qplib_clarabel_1e-4` and `_1e-6` keep their original `manifest.json` (see "Where the
    replacing runs are described"), which reads `tol_infeas_rel` equal to the tag. That is right for 11 of each
    shard's 19 rows and not for the 8 re-run rows.
  - The setting does not change these rows. A local A/B with Clarabel 0.11.1 and the harness's adapter at
    `2813b20` is bit-identical on all 16 with `tol_infeas_rel` at the tag and at 1e-8. Each of the 16 Modal rows has
    the local status and iteration count, and its objective agrees with the local one to 1.3e-13 relative or better.
  - The rows were accepted as run and not re-run.
  - Evidence: `evidence/clarabel_tol_infeas_2026-12-10/`. `compare.txt` holds the A/B (section A), the Modal rows
    against it (section B) and the settings of both shard pairs (section C). `run.py` ran the A/B, and `out.jsonl`
    holds its 32 results. (In this folder `run.py` has the build machine's path to the harness shortened; the
    original is in the archive.)
- **The 6 overridden keys.** QPLIB 8515 and 8790 have both free rows and off-diagonal entries. At each cuOpt tag
  (1e-4, 1e-5, 1e-6) their QPLIB re-run row is used and their `bl_cuopt_fr` row is not; the build lists the 6 with the sha256 of
  each line not used (`assembly.json` `d60_overridden`). Both versions verify optimal, so no count depends on it.
- **SCS shards.** 18 raw shards, `qp_qplib_scs33{2,3}_{cpu,cudss}_1e-{4,5,6}_d60`, 9 rows each (the 8 + the control
  8616, which reproduced its old row): 6 per campaign (`scs340f_v332`, `scs340f_v333`, `scs340g_afb60b25_v333`), in
  `archive:raw_shards/<campaign>/`. sha256 of each in `records/rerun_shards.tsv` (no `manifest.json` in these raw
  shards). Merged into the per-campaign shards by the merge script (`archive:campaign_tools/scs_merge/merge_scs.py`;
  2026-12-10 12:53Z, MERGE OK): the suite root replaced 96 rows in 16 shards, the 340g root 144 (48 of its own + 96
  inherited); every other file is byte-identical. Each replaced row and each changed shard's old and new sha256 are
  in the merge's provenance files (`archive:scs_roots/`):

  | File | sha256 |
  |---|---|
  | `suite/provenance_d60.json` | `8471f588051d48637047c7e8de946cebdb96529c3471c2516b8ab28661b156c2` |
  | `suite/provenance_d60.tsv` | `dfc1c870c5cd5a979a2714e5ab24a4b0a5af96e9af08d7386b27978537996771` |
  | `340g/provenance_d60.json` | `c392cdfdb4fc0e245472763dcd5e8f24df94f49b9ef04e351be2376b4fd070dd` |
  | `340g/provenance_d60.tsv` | `b11d858c806c9a25d280123fa11725f7f35934aa2fa3848713d6164a88785a84` |
  | `MERGE_REPORT_real_20261210_125329.txt` | `2f9d08e76e0fff448b400d127eb9d2451804b40217a1e4f5856f2a47019d1801` |

  The build uses 48 of the 96 SCS QPLIB re-run rows in the suite root (SCS 3.3.2) and the 48 of the 340g campaign; the 48
  9e403685 re-run rows are archive-only with the rest of that campaign's box-family rows (see "Which SCS 3.4.0 rows
  the page uses"). The archive keeps the
  340g root's own campaign only (`archive:scs_roots/340g/results_d60/scs340g_afb60b25_v333/`): its inherited copies of
  `scs340f_v332` and `scs340f_v333` were checked byte-identical to the suite root's when the archive was assembled.
- **Not re-run.** No row on the other 11 QPLIB instances or on any other set. The smoke rows on QPLIB 8515 (campaigns
  `scs340g_afb60b25_smoke_v333`, `scs340f_smoke_v332`, `scs340f_smoke_v333`) are on the old posing and are in no
  count.
- **Later launches.** The QPLIB rows of the later launches were run with the fixed loader: Clarabel and PIQP
  at their defaults (`qp_qplib_{clarabel_1e-8,piqp_dflt_1e-8}_offdiag`), cuOpt barrier, and cpo3 (harness
  `5ce75630` includes #162).

## Harness

- SCS campaigns: bodono/solver_benchmarks `daa3e999832e51e8e323b3bf29d00bb5e0a71de5` (master; #156), the QPLIB re-run's SCS rows
  at `929d312` (above). The SCS campaigns used no runner-only commits:
  - Every SCS launch log records `harness daa3e999…`: 22 in `archive:modal_logs/scs340f/` and 5 in
    `archive:modal_logs/scs340g/`. The exceptions are the QPLIB re-run launches, which record `929d312`: 4 and 2.
  - `launch.sh` refuses to start unless the harness worktree is at `HARNESS_REF` with no local changes
    (`launch.sh:138-140` in both campaign directories: `archive:campaign_tools/scs_suite/launch.sh` and
    `archive:campaign_tools/scs_340g/launch.sh`).
  - `bench_modal.py` is unchanged since `9cafa9b5` (`campaign.env`, beside each `launch.sh` in the archive).
- Baseline: `daa3e999` + the runner-only commit `847b4aa7e87840957e01f2746332f63b5887b46f` ("bench_modal: take the
  Modal app name from BENCH_MODAL_APP (runner only)"), diff `diffs/sb-baseline_daa3e999..847b4aa7_runner_only.diff`
  (sha256 `95cde7e440eda672cd0f9c5e18bba358f02417f2547b4c0d46216c701f6ab820`; `tools/bench_modal.py` only); the cuOpt free-row
  re-run's rows at `564249b`, the QPLIB re-run's at `2813b20` (above). The later launches (Clarabel,
  PIQP and CVXOPT at their defaults, SDPA at its default, OSQP on the Mittelmann set) ran on `847b4aa7`; the
  QPLIB one of them and the runs of cuOpt with its method forced ran on `2813b20`. Neither has #158.
- Rows are assembled and verified with the tools of the baseline harness at `847b4aa7`. Its `tools/make_figures.py`
  has sha256 `3244b2b0ad589a8777682d65ea922a21be52aef17069a5c353fac2f01f0a23b4` (`assembly.json` `harness`).
- Figures (the final build, assembled 2026-12-12T03:14:46Z):
  - They are drawn by `tools/make_figures.py` of bodono/solver_benchmarks master
    `a3343b368ffc9d13a0cedacd9fb17d0a683c877b` (#165, "make_figures: --solved-panel draws the verified solves as bars
    of their own"), sha256 `2dc95bdc5edd894cddf7d750097d37c28886b56a5694ccace9ee32dda0888f88`, kept here as
    `tools/harness_a3343b36/make_figures.py` (and beside the build as
    `archive:build_tools/harness_a3343b36/make_figures.py`).
  - They run through `mkfig.py` (`archive:build_tools/mkfig.py`), a thin wrapper that adds only labels, colours and
    styles (the four SCS ids, the default-run series, and cuOpt's forced and concurrent series) and reads only the
    build's figure inputs.
  - The inputs are the build's figure inputs, `archive:build/figin/<family>_<target>/`: exactly the series drawn at
    that family and target, plus, for each problem those series leave unsized, one verified row of a series no
    figure draws, so that the largest quartile is the full set's.
  - Every call has `--solved-panel`: each bar chart shows the verified solves beside the shifted geometric mean.
  - Run choices (`archive:build_tools/run_all.sh` lines 52-72): SCS, OSQP, ProxQP, PDLP and cuOpt with its method
    forced to PDLP from their run at the figure's target; on the QP, LP, Mittelmann and SDP figures `--use-run
    clarabel=1e-8 --use-run piqp_dflt=1e-8 --use-run highs=1e-7 --use-run sdpa=1e-7 --use-run cvxopt_dflt=1e-6
    --use-run cuopt_barrier=1e-4` (the interior-point and simplex solvers at their defaults, cuOpt barrier from its
    one run); on the Netlib-infeasible figures Clarabel from its 1e-8 run at every target, PIQP from `piqp_dflt_1e-8`,
    `piqp_dflt_inf6_1e-8` and `piqp_dflt_inf8_1e-8` at 1e-4, 1e-6 and 1e-8, and HiGHS from its 1e-7 run at 1e-4 and
    1e-6 and its 1e-8 run at 1e-8; on the SDPLIB-infeasible figure, in every figure set, Clarabel, SDPA and CVXOPT
    from `clarabel_1e-8`, `sdpa_1e-7` and `cvxopt_dflt_1e-6`.
  - The page's figure set (`figures/docs/`, `fig_docs/` in the build) is drawn with `--docs-labels --exclude-solver
    scs332_cpu --exclude-solver scs332_cudss --exclude-solver cuopt --bar-order rank --lp-all --no-run-tags`
    (`run_all.sh` lines 123-124): bars and table rows ordered by verified solves, then shifted geometric mean; all
    354 LPs; labels without run tags (`source_run` still names the run); no SCS 3.3.2; cuOpt only with its method
    forced, so neither cuOpt's default concurrent mode nor any cuOpt series is on its infeasibility figures.
  - `figures/cpu/` leaves out SCS with cuDSS and every cuOpt series (`run_all.sh` lines 116-117). `figures/all/`
    and `figures/cpu/` leave out the 5 LPs that are only on the first version of the benchmark list;
    `figures/lp354/` (lines 126-131) and `figures/docs/` count all 354.
  - The cpo3 stage (`archive:build_cpo3/`, `tables/cpo3/`) draws `figures/all/`, `figures/cpu/` and
    `figures/lp354/` with the same calls, with cpo3 no longer excluded and with SCS 3.3.2 and cuOpt's concurrent
    mode excluded (`--exclude-solver scs332_cpu --exclude-solver scs332_cudss --exclude-solver cuopt`), with
    `--neutral`, through `tools/mkfig_readme.py`, which runs the same `mkfig.py` and gives every solver one fixed
    colour. cpo3 is drawn from its `max_iters` 200 run (`--use-run <family>:cpo3=1e-8`) on the QP, LP and
    Mittelmann figures. On the Netlib-infeasible figures it is drawn from `cpo3_inf4_1e-8` at 1e-4 and
    `cpo3_inf6_1e-8` at 1e-6 (in cpo3's colour, labelled "cpo3, inf tol 1e-4" and "cpo3, inf tol 1e-6") and
    from `cpo3_1e-8` at 1e-8.
  - `figures/readme/` (`archive:build_readme/`): `tools/make_readme_figs.py` draws the page's figure set (the
    calls of `run_all.sh` lines 93-111 and 123-124: the same plots, problem sets, runs and labels) with cpo3 added
    as above, through `tools/mkfig_readme.py` with `--neutral`.

- cpo3 (`scs340_cpo3`): bodono/solver_benchmarks `68e18b535b1ccb20b3261ff6044d68fb2b438601` (#164: cpo3 built
  from a repository commit on Modal, the commit recorded in every row; on master `5ce75630` (#162), which
  includes #158, the clock from the start of the solve) + the runner-only commit
  `d8c325fbce73874411b124e2cd004f24c0977478` (the Modal app name from `BENCH_MODAL_APP`), diff
  `diffs/sb-cpo3_68e18b53..d8c325fb_runner_only.diff` (`tools/bench_modal.py` only). #164 was merged as
  `40b1dc70`, whose `solver_benchmarks/` package is the same as at `68e18b53` (the two differ in
  `tests/test_tools.py` and `tools/bench_modal.py` only). cpo3's rows are assembled, verified and drawn as the
  others are: `tools/build_cpo3.py` with the baseline harness at `847b4aa7` and `make_figures.py` of
  `a3343b36`, through the build's `mkfig.py` and `tools/mkfig_readme.py`, with the build's figure calls, SCS
  3.3.2 and cuOpt's concurrent mode excluded, `--neutral`, and cpo3 from its `max_iters` 200 run (`--use-run
  <family>:cpo3=1e-8`; on the Netlib-infeasible figures `cpo3_inf4_1e-8` at 1e-4, `cpo3_inf6_1e-8` at 1e-6,
  `cpo3_1e-8` at 1e-8). The re-run (`scs340_cpo3_patch`) used the same harness and runner diff.

## Families (`merged/`)

| Directory | Problems | Settings | Time limit |
|---|---|---|---|
| `qp` | Maros-Meszaros (138) and QPLIB continuous convex (19) | SCS, OSQP, ProxQP and cuOpt (default mode) at 1e-4, 1e-5 and 1e-6; Clarabel at 1e-4, 1e-6 and its 1e-8 default; PIQP at 1e-4 and 1e-6 and at its defaults (`piqp_dflt_1e-8`); HiGHS at 1e-4, 1e-6 and its 1e-7 default; cuOpt with its method forced to barrier, one run at its default tolerances (`cuopt_barrier_1e-4`); cpo3 at 1e-4 and 1e-6 and at its defaults with `max_iters` 200 (`cpo3_1e-8`) | 300 s |
| `lp` | Netlib feasible (93), Kennington (16), MIPLIB 2017 relaxations (245); the page counts all 354 | SCS, OSQP, PDLP, cuOpt (default mode) and cuOpt with its method forced to PDLP (`cuopt_pdlp_<tag>`) at 1e-4, 1e-5 and 1e-6; Clarabel at 1e-4, 1e-6 and its 1e-8 default; PIQP at 1e-4 and 1e-6 and at its defaults; HiGHS at 1e-4, 1e-6 and its 1e-7 default; cpo3 at 1e-4 and 1e-6 and at its defaults with `max_iters` 200 (`cpo3_1e-8`) | 300 s |
| `mittelmann` (`lpbig` in the build) | Hans Mittelmann's LP benchmark set (37) | SCS, OSQP, PDLP, cuOpt (default mode) and cuOpt with its method forced to PDLP at 1e-4 and 1e-5; Clarabel at 1e-4, 1e-6 and its 1e-8 default; PIQP at 1e-4 and 1e-6 and at its defaults; HiGHS at 1e-4, 1e-6 and 1e-7; cpo3 at 1e-4 and 1e-6 and at its defaults with `max_iters` 200 (`cpo3_1e-8`) | 1800 s |
| `sdp` | SDPLIB (88) and the Mittelmann SDP set (6) | SCS at 1e-4 and 1e-6; Clarabel at 1e-4, 1e-6 and its 1e-8 default; SDPA at 1e-4, 1e-6 and its 1e-7 default; CVXOPT at 1e-4 and 1e-6 with its 1e-7 default feasibility tolerance, and at its defaults (`cvxopt_dflt_1e-6`: abstol 1e-7, reltol 1e-6, feastol 1e-7) | 900 s |
| `infeas` | Netlib infeasible LPs (29) | SCS, Clarabel, OSQP, cuOpt (default mode) and cpo3 at 1e-4, 1e-6 and 1e-8 (its 1e-8 run at its defaults with `max_iters` 200), cpo3 also with its infeasibility tolerance at 1e-4 and 1e-6 (`cpo3_inf4_1e-8`, `cpo3_inf6_1e-8`); PIQP at 1e-4, 1e-6 and 1e-8, and at its defaults with its infeasibility tolerance at its default, at 1e-6 and at 1e-8 (`piqp_dflt_1e-8`, `piqp_dflt_inf6_1e-8`, `piqp_dflt_inf8_1e-8`); HiGHS at 1e-4, 1e-6, 1e-7 and 1e-8; PDLP at 1e-4, 1e-5, 1e-6 and 1e-8 | 300 s |
| `infsdp` | SDPLIB infeasible SDPs (4) | SCS at 1e-4; Clarabel at 1e-4 and its 1e-8 default; SDPA at 1e-4, 1e-6 and its 1e-7 default; CVXOPT at 1e-4 and 1e-6 (default feasibility tolerance) and at its defaults. Shown at 1e-4, in every figure set: SCS from its 1e-4 runs, Clarabel, SDPA and CVXOPT from their default runs (`run_all.sh` line 68). Every row is checked at 1e-3 (10 x the target) | 900 s |

The settings column was checked on 2026-12-14 against the final specs: tags per solver id, and `time_limit_secs` per
family. The specs are:
- the 20 baseline launch specs (`configs/scs340f_bl/spec_<launch>.json`) and the 9 cpo3 launch specs
  (`configs/scs340_cpo3/spec_<launch>.json`);
- the SCS wave specs (`configs/scs340f_v33{2,3}/spec_{w,r}*_33{2,3}.json`, and for afb60b25 the 340g analysis's
  specs `archive:campaign_configs/scs340g_afb60b25_v333/analysis/spec_{w,r}*_333.json`: the 119 shards of its launch
  specs `configs/scs340g_afb60b25_v333/spec_w{1,2}_333.json`, each entry identical, with
  the `scs340f_v333` shards the analysis also read, arranged by the SCS suite's waves).

Rows in the build: qp 4,867, lp 11,682, lpbig 925, sdp 1,598, infeas 1,015, infsdp 48. These are from the final
build, assembled 2026-12-12T03:14:46Z (`assembly.json` `counts.merged_rows`). With cpo3's rows (one per
problem and run): qp 5,338, lp 12,744, Mittelmann 1,036, infeas 1,160.
Each run used the same general settings on every problem, infeasibility detection on; across a solver's runs only
the tolerance varies.

## Layout

As November's, with five figure sets:

- `merged/<family>/`: `results.jsonl` and `manifest.json` for `qp`, `lp`, `mittelmann` (`lpbig` in the build),
  `sdp`, `infeas` and `infsdp`: `sdp` and `infsdp` byte for byte the build's; the other four the cpo3 stage's
  (`archive:build_cpo3/merged/`), the build's rows first, byte for byte, then cpo3's.
- `figures/all/`, `figures/cpu/`, `figures/docs/`, `figures/lp354/` and `figures/readme/`: byte for byte the cpo3
  stage's `fig/`, `fig_cpu/` and `fig_lp354/`, the build's `fig_docs/` (the page's, without cpo3) and
  `archive:build_readme/out/` (the headline's and the front page's), with each plot's `geomean_summary.csv` and
  `verification_summary.csv`.
- `tables/cpo3/`: the cpo3 stage's `assembly_cpo3.json` (sources with sha256, counts, run choices, checks) and
  `CHECKS_cpo3.txt`. `configs/scs340_cpo3/`: cpo3's 9 launch specs, the YAML of its 68 shards and
  `coverage.txt` (the shard lists of the first five launches, checked); `configs/scs340_cpo3_patch/`: the
  re-run's 2 launch specs and 27 shard YAMLs. `evidence/cpo3_threads/`: the thread measurement
  (`rows.tsv`, `thr_compare.json`); `evidence/cpo3_smoke/`: the two smoke tests' verification summaries.
  `records/cpo3_shards.tsv`: per cpo3 shard (both campaigns), its container blocks and the sha256 of its raw
  and verified files.
- `tables/docs/`: the tables of the SCS documentation's benchmarks page, one reStructuredText list-table per file, and `fill_log.json`; `tables/build/`: the build's
  `SUMMARY.md`, `summary.csv`, `CHECKS.txt` (187 passed, 0 failed) and `assembly.json`, from before cpo3's rows
  were added (its check that `merged/` holds no cpo3 id is about the build's rows, `archive:build/merged/`).
- `per_problem/`: per family and target, each solver run's time and verified status (`tools/make_per_problem.py`).
- `configs/<campaign>/`: launch specs, including the specs of the cuOpt free-row and QPLIB re-runs, `spec_bl_cuopt_fr.json`,
  `spec_bl_qplib_offdiag.json` and `spec_bl_qplib_offdiag_cuopt.json` and the SCS QPLIB re-run specs `spec_d60*_33x.json`,
  and the specs of the later launches `spec_bl_def_mitt.json`, `spec_bl_def_ipm.json`, `spec_bl_def_qplib.json`,
  `spec_bl_osqp_mitt.json`, `spec_bl_cuopt_barrier_qp.json`, `spec_bl_cuopt_pdlp_lp.json` and
  `spec_bl_cuopt_pdlp_mitt.json`, and the YAML of every shard.
- `diffs/`: the harness diffs above, as run, and cpo3's runner diff. `evidence/clarabel_tol_infeas_2026-12-10/`: the Clarabel A/B of the QPLIB
  section. `evidence/cudss_hosts/`: the cuDSS count of "Solvers". `records/`: `rerun_shards.tsv` (sha256 of the 43
  shards of the cuOpt free-row and QPLIB re-runs), `d36b_rows.tsv` (the 138 `bl_cuopt_fr` rows) and `REDACTED.tsv`.
- `tools/`: `build_folder.py` (assembles this folder and the archive's tree from the build machine's files),
  `build_cpo3.py` (the cpo3 stage: the build's rows with cpo3's, verified and drawn as the build was),
  `cpo3_records.py` (the cpo3 records), `make_readme_figs.py` (draws `figures/readme/`), `mkfig_readme.py`
  (labels, colours and no highlight for `all/`, `cpu/`, `lp354/`, `readme/`), `rst_tables.py` (the page's
  list-tables, read by `build_folder.py` and `check_folder.py`),
  `make_per_problem.py`, `make_readme_tables.py` (the tables of `README.md`), `check_folder.py` (writes
  `CHECKS.txt`) and the harness's `make_figures.py` above.
- `SHA256SUMS` (every file but itself and `CHECKS.txt`), `CHECKS.txt`.

A few text files of the folder name paths on the build machine. Here those paths are shortened, in this order: the
cpo3 stage to `build_cpo3/`, cpo3's verified and raw shards to `verified_shards/` and `raw_shards/`, the
build directory to `build/`, the merged SCS roots to `scs_roots/`, the verified baseline shards to
`verified_shards/`, the raw baseline and SCS re-run shards to `raw_shards/` (the archive's directories), and any
other path under the build machine's home directory to `<home>/`. `records/REDACTED.tsv` lists each such file with the
sha256 of its original, which is in the archive at the path given there; `tools/check_folder.py --archive` applies
the substitutions to the original and compares.

The full archive is the release asset `scs340_benchmarks_2026-12.tar.gz` of release `scs340-2026-12`
(199,223,742 bytes, sha256 `51f98dc47adc337421aeda2b8db276268606177a9b9829cfbdf6c1d9cafa6e62`). It unpacks to `scs340_campaign_2026-12/`:

- `build/`: the final build as built (`merged/`, the 14 verified copies `verified/<family>_<target>/` and
  `verify_tallies.json`, `stage/` with the baseline shards it read, `figin/` (the figure inputs), `fig*/`, `logs/`, `SUMMARY.md`, `summary.csv`,
  `CHECKS.txt`, `assembly.json`); `build_tools/`: its scripts, the harness's `make_figures.py` (`harness_a3343b36/`) and the cuOpt
  QP pin, and `build_cpo3.py`, `make_readme_figs.py` and `mkfig_readme.py`. `build_cpo3/`: the cpo3 stage as built (`merged/` and
  `verified/` of qp, lp, lpbig and infeas, `splice/` (the 27 re-run rows put in place), `fig/`, `fig_cpu/`, `fig_lp354/`,
  `logs/`, `assembly_cpo3.json`, `CHECKS_cpo3.txt`). `build_readme/`: the run that drew `figures/readme/` (`out/`,
  `CHECKS.txt`, `report.json`, `logs/`, the figure inputs' records).
- `raw_shards/<campaign>/<shard>/` and `verified_shards/scs340_cpo3*/`: cpo3's raw and per-shard verified
  shards of `scs340_cpo3`, `scs340_cpo3_patch`, `scs340_cpo3_smoke` and `scs340_cpo3_thr`, with each launch's `verify_summary_*.json`.
- `raw_shards/<campaign>/<shard>/`: every raw shard of the four campaigns with its `host.txt` (SCS shards hold
  `results.jsonl` and `host.txt`; baseline shards also `manifest.json` and `events.jsonl`), the 9e403685 box-family
  shards and the 18 SCS QPLIB re-run shards included.
- `scs_roots/`: the SCS shards as merged for the QPLIB re-run, as the build read them, with their verified copies,
  the merge report and the provenance files.
- `verified_shards/`: the per-shard verified baseline runs (with the `host_*` and the 13 `manifest_*` copies above),
  `verify_summary.json` and `verify_changes.csv`; `superseded_verified/`: the two snapshots of the cuOpt free-row section.
- `campaign_configs/`: the specs and YAMLs as run; `campaign_tools/`: the launch, verify and merge scripts as run (for the baseline: the versions in use at the end, the two driver files as they were before a driver restart on 2026-12-11 in `before_restart/`, and the versions of every launch to 2026-12-10 in `before_d77/`; for cpo3, the scripts of its `max_iters` 200 launches in `cpo3/d200/` and of the re-run in `cpo3_patch/`; `ARCHIVE_README.md` says which version drove which launch)
  (their budget figures set to `None`); `modal_logs/`: the launch logs (the Modal workspace name replaced by
  `<workspace>`, the budget and spend figures removed, other work's app names replaced by `<other app>`);
  `docs_tables/`: `fill.py`, which filled the page's tables and numbers from `build/fig_docs/` and `build/figin/`, its
  drafts, its output (`fill_out/`, with `fill.py --check-numbers` on the final pages) and the final pages (`page/`); `diffs/`, `evidence/`, `records/` as here; `evidence/baseline_checks/`: the check outputs of the later
  baseline launches; `evidence/cpo3_patch/`: the re-run's verified copies at 1e-3 and 1e-5, the replaced rows
  verified the same way, the comparison and launch checks.
- `ARCHIVE_README.md`, `SHA256SUMS` (every file of the archive) and `REDACTED.md` (the internal notes removed from
  the archive, file by file: personal attributions with message quotes and timestamps, Modal budget and spend
  records, internal workflow ids, the budget figures in the campaign tools' code, the names of other work's Modal
  apps, and internal decision labels in the cpo3 re-run's comparison script, its output and its launch script,
  replaced by descriptive names; no data, status, timing or figure changed).

The archive keeps its files as written on the build machine, so some of them name its paths; the files that
`REDACTED.md` lists differ from those only by the notes removed and the placeholders or
descriptive names put in their place.

## Checks recorded (sha256 computed 2026-12-14)

| File | sha256 |
|---|---|
| `archive:build/assembly.json` (the final build, 2026-12-12T03:14:46Z) | `e855a33bcbea5869db00815376c67fbd4487045aea05fdb20bd917ef2789b855` |
| `archive:build/CHECKS.txt` (187 passed, 0 failed) | `2d2f4e2f8c6a3f6d59b6d45be815d9b7536462cd7f5cc26e2aefed7024a9525b` |
| `archive:build/SUMMARY.md` | `fc9684d012620c799a5c21d37bcf67ec9bef4adc1a9cce74909f862faca38744` |
| `tools/harness_a3343b36/make_figures.py` (= `git show a3343b36:tools/make_figures.py`) | `2dc95bdc5edd894cddf7d750097d37c28886b56a5694ccace9ee32dda0888f88` |
| `archive:verified_shards/verify_summary.json` (written 2026-12-12T03:06Z by the verification of every baseline shard after the last launches) | `f14ad0f00a433a250f40a5d9af6f4f2c3cc96212aeec3da7d77411b6ce484eca` |
| `archive:build_tools/pins/ref_cuopt_qp_d60.json` (cuOpt QP 154 / 154 / 152) | `220a7bd1687eaba79b9041c4374d845998285d959ebc5d7ea9d278b1ee2c079f` |
| `evidence/clarabel_tol_infeas_2026-12-10/compare.txt` (Clarabel `tol_infeas_rel` A/B, sections A to C) | `95002088dc71cd13c643e81eb5e39eb84746dd9a744e423a845c499a3723f1b3` |
| `archive:evidence/clarabel_tol_infeas_2026-12-10/run.py` | `cb84d73c617963ac5385e0290c7a9d919ef41be568ad64bc818936109564892c` |
| `evidence/clarabel_tol_infeas_2026-12-10/out.jsonl` (32 local results) | `d7cc34db378ab440953ffad76b0ec884f79bf2dcd97ef06219c2d47d2769d20a` |
| `archive:build_cpo3/assembly_cpo3.json` (the cpo3 stage) | `b850aed7d4e44e4991fb3cffdf797d72f2c2199837828dcafa7e1f38212ec6d9` |
| `archive:build_cpo3/CHECKS_cpo3.txt` (the cpo3 stage's checks: 415 passed, 0 failed) | `f28943b0e2ee30cb6a27ce61162ffeb90be541a5735d7d4208be7683538b699f` |
| `archive:build_readme/CHECKS.txt` (the checks of the front-page figures: 365 passed, 0 failed) | `caabc25ae69fb35a682d19824838f9ee5eb53301410b697da7ef8247c6dfe50c` |
| `archive:evidence/cpo3_patch/compare_p_full.json` (the 27 re-run rows and the rows they replace) | `0134db6439a902d6be2acdfa8d7d2fda3d44a4302a991c820c3d5ea07c0cb6fe` |
| `archive:docs_tables/page/benchmarks_index.rst` (cvxgrp/scs `docs/src/benchmarks/index.rst` as tabled) | `b9c1ed34aef295e86bee6d78c93ce4ad3d449c53ac0aad31e9debb49c3d85991` |
| `evidence/cudss_hosts/cudss_hosts.txt` (cuDSS per GPU container block: 225) | `67649bab7ede91aa59d0cb8865bef7f4e27d8a10544f2054c523dc0bf2bf79d8` |

Every sha256 in this file, with the file it is of (`tools/check_folder.py` checks each line; `git:<commit>:<path>`
lines are checked when it is given a clone of the harness):

```sha256
e7c1746f89ec9d3b7bc0166a298f38e6811c1f5b99acbf41b9e072f3f86a25c9  diffs/sb-baseline_847b4aa7..564249b_d36b_cuopt_free_rows.diff
17713b880aefc1083c5ff7aac592be23d82ee963e06ae17827b5c5fad36dfb0b  diffs/sb-340f-d60_daa3e999..929d312.diff
17713b880aefc1083c5ff7aac592be23d82ee963e06ae17827b5c5fad36dfb0b  diffs/sb-baseline-d60_564249b..2813b20.diff
95cde7e440eda672cd0f9c5e18bba358f02417f2547b4c0d46216c701f6ab820  diffs/sb-baseline_daa3e999..847b4aa7_runner_only.diff
09d6f04239b3a4470f6db7d53690d2d1b8165051d1d22b86a27c59eda55d75fe  diffs/sb-cpo3_68e18b53..d8c325fb_runner_only.diff
9c7a95740d82c824a3918c251e6352abf2d318d981870ff332b3445f05570022  configs/scs340f_bl/spec_bl_def_mitt.json
74471856bc1f445181b1c9ec2d9bcde6956e6ed79e2231b3a6ff4d8a42509a06  configs/scs340f_bl/spec_bl_def_ipm.json
981b79be5e46d392937410b8330525d0206405ccf54f938de66c93e6a010491f  configs/scs340f_bl/spec_bl_def_qplib.json
aca727b17734e299b0bec9d29e6a25ead4db6f3cfee007b7860140ebf1d4395a  configs/scs340f_bl/spec_bl_osqp_mitt.json
4a86f2545b767e4c40d69494d946e98f6d18250a3069c23391d6c852000a3bba  configs/scs340f_bl/spec_bl_cuopt_barrier_qp.json
fb598fbf1225611568f725c6c6d16aa4ae0c6fe5a9a74e518c648c38bddf7ca8  configs/scs340f_bl/spec_bl_cuopt_pdlp_lp.json
159ed0cd938fabc604f981ae3b13d3ba1ff37bba90480a1679ca6d81ab8eeb54  configs/scs340f_bl/spec_bl_cuopt_pdlp_mitt.json
6eb973b8d1d881e9d7e54598271b81f719a510219e659c1a3809b9794a1fc2ac  archive:raw_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-4_fr/results.jsonl
b656a1a4eac09793b2c840d9f8993c5d6731d424ae185c7823541ebe1bd17839  archive:raw_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-4_fr/manifest.json
7220e56c1fb2ddf6c09992caf60b9f29fbd5c92096a90d1b93f4ecb777b2c303  archive:raw_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-4_fr/host.txt
d652d710159fdf480371129624dd49618417c8f6b6205b32199ac5fda1b151cd  archive:raw_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-5_fr/results.jsonl
b11254d6a7e33a9d6ae9bae7ac8f6e98e4bbcdcf2346907ac6a134e35dd0f590  archive:raw_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-5_fr/manifest.json
27a121df6e08ee3f5de2cec1a964a1997c7ee04b495702a5b44813bee8373a84  archive:raw_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-5_fr/host.txt
d9a9abd21cd15a86cfcd66b5628fe0ad2e1d5bae695a15d4e9a6e8dbacb07664  archive:raw_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-6_fr/results.jsonl
9ebce16dda773e62c50c350ce1072eeab0cecae58c89bb9645f166a1bbc9e05a  archive:raw_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-6_fr/manifest.json
5b37a970f87d8f6a862bdcb71f46d008088722242380fb7a63156ba5f1efb28e  archive:raw_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-6_fr/host.txt
f9e15ab44923e75b5614d063e0a1e8890b0506cb266505149a28b8259871a29b  archive:raw_shards/scs340f_bl/qp_qplib_cuopt_1e-4_fr/results.jsonl
b8023f354535032fe1d67fbce0846791bde7119f40dd3461115643e8a0a6fed6  archive:raw_shards/scs340f_bl/qp_qplib_cuopt_1e-4_fr/manifest.json
1be30c3e567f4779b5055da1853cd618b493e0396aac7d3d018c549786c52eb5  archive:raw_shards/scs340f_bl/qp_qplib_cuopt_1e-4_fr/host.txt
b78b6c081620cff7e22346fc4a4f93b004946d5fcf9389a6a5d429fac8ab9aef  archive:raw_shards/scs340f_bl/qp_qplib_cuopt_1e-5_fr/results.jsonl
e3e88b0058d1a3e83dabd32dffc6376dfe506c9fcedf5383f8bde3be5eacb584  archive:raw_shards/scs340f_bl/qp_qplib_cuopt_1e-5_fr/manifest.json
e44054d55a8ab7c202a3c2768805e12df2df94734bdc0e236cd2ecfa70b68151  archive:raw_shards/scs340f_bl/qp_qplib_cuopt_1e-5_fr/host.txt
39702135e62b956a9c7c620641526f2193386d9df15cf80b683f7605ecf7ea17  archive:raw_shards/scs340f_bl/qp_qplib_cuopt_1e-6_fr/results.jsonl
716eea2bfb226d9265e7799ebae653aeb687ddda0ae1d600d11629681bb2d36e  archive:raw_shards/scs340f_bl/qp_qplib_cuopt_1e-6_fr/manifest.json
1551ef00125b2bd083dbf2d39e3471560f57cff371c53be265c219b7fb600005  archive:raw_shards/scs340f_bl/qp_qplib_cuopt_1e-6_fr/host.txt
11a2e56dfdf49b6de71f0268971728cb3f32ceb96a9a2778d45dd86729d73e02  archive:superseded_verified/before_d36b/qp_maros_meszaros_cuopt_1e-4/results.jsonl
6cd2888c4e294b8b7f83ba3f527e7d622b36849bfde33e0f18c980ac49d86bd5  archive:superseded_verified/before_d36b/qp_maros_meszaros_cuopt_1e-5/results.jsonl
1529ca772ef39eb32a4e8aef3b6a33345cd7d412412f583aa59cc132bbd6e900  archive:superseded_verified/before_d36b/qp_maros_meszaros_cuopt_1e-6/results.jsonl
c06a9826db3d163fc009b7644636b4526f7f38413633df028c77aeda59978405  archive:superseded_verified/before_d36b/qp_qplib_cuopt_1e-4/results.jsonl
bc252bdcc107459be4b03c25fa46676ee2393cfdce24579a755ba97a712af8cf  archive:superseded_verified/before_d36b/qp_qplib_cuopt_1e-5/results.jsonl
d77150ae661b0e582b494a71c0541f96f5f4198fb852a1a5be11c7de6a39848c  archive:superseded_verified/before_d36b/qp_qplib_cuopt_1e-6/results.jsonl
66655e1a3f69796cb4fc56f83ffa8ffadc175cf9a3e2f5c67f6efec142147b14  archive:verified_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-4/results.jsonl
9405eba5e8a58e2959eb4d7e8d042ac744976ae620a7903e9eb48112233405e8  archive:verified_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-5/results.jsonl
faa79168d35ead84a1a54f55df75e1f2b30c2cd886abef4b0ceda331dca6bae6  archive:verified_shards/scs340f_bl/qp_maros_meszaros_cuopt_1e-6/results.jsonl
2dd1175022c35df752820136d903884c4b333c14215f4f48c164e494deb15c26  archive:superseded_verified/after_d36b_before_d60/qp_qplib_cuopt_1e-4/results.jsonl
d422676f3d5c6f60bcd230b329e688286b5a41875b296649527d468726738120  archive:superseded_verified/after_d36b_before_d60/qp_qplib_cuopt_1e-5/results.jsonl
82002e4af8aa9919c771b40debb66f9267a46a244eeae2dfa388062abd0ac742  archive:superseded_verified/after_d36b_before_d60/qp_qplib_cuopt_1e-6/results.jsonl
9b3a9cbb48fd86aab315341582a8ea44c1fd25a166d51fc96baf10af28571944  archive:verified_shards/scs340f_bl/qp_qplib_cuopt_1e-4/results.jsonl
40c02bde8efdfd90a480b045f64a6d9fd7a03681fcc651aa7ef4de067124d6c8  archive:verified_shards/scs340f_bl/qp_qplib_cuopt_1e-5/results.jsonl
774396aad56883af3c621e779d7b1fe38a8c6a4dfc6369c12cb742df35ef9e93  archive:verified_shards/scs340f_bl/qp_qplib_cuopt_1e-6/results.jsonl
8471f588051d48637047c7e8de946cebdb96529c3471c2516b8ab28661b156c2  archive:scs_roots/suite/provenance_d60.json
dfc1c870c5cd5a979a2714e5ab24a4b0a5af96e9af08d7386b27978537996771  archive:scs_roots/suite/provenance_d60.tsv
c392cdfdb4fc0e245472763dcd5e8f24df94f49b9ef04e351be2376b4fd070dd  archive:scs_roots/340g/provenance_d60.json
b11d858c806c9a25d280123fa11725f7f35934aa2fa3848713d6164a88785a84  archive:scs_roots/340g/provenance_d60.tsv
2f9d08e76e0fff448b400d127eb9d2451804b40217a1e4f5856f2a47019d1801  archive:scs_roots/MERGE_REPORT_real_20261210_125329.txt
3244b2b0ad589a8777682d65ea922a21be52aef17069a5c353fac2f01f0a23b4  git:847b4aa7e87840957e01f2746332f63b5887b46f:tools/make_figures.py
2dc95bdc5edd894cddf7d750097d37c28886b56a5694ccace9ee32dda0888f88  git:a3343b368ffc9d13a0cedacd9fb17d0a683c877b:tools/make_figures.py
2dc95bdc5edd894cddf7d750097d37c28886b56a5694ccace9ee32dda0888f88  tools/harness_a3343b36/make_figures.py
2dc95bdc5edd894cddf7d750097d37c28886b56a5694ccace9ee32dda0888f88  archive:build_tools/harness_a3343b36/make_figures.py
e855a33bcbea5869db00815376c67fbd4487045aea05fdb20bd917ef2789b855  archive:build/assembly.json
b850aed7d4e44e4991fb3cffdf797d72f2c2199837828dcafa7e1f38212ec6d9  archive:build_cpo3/assembly_cpo3.json
f28943b0e2ee30cb6a27ce61162ffeb90be541a5735d7d4208be7683538b699f  archive:build_cpo3/CHECKS_cpo3.txt
caabc25ae69fb35a682d19824838f9ee5eb53301410b697da7ef8247c6dfe50c  archive:build_readme/CHECKS.txt
0134db6439a902d6be2acdfa8d7d2fda3d44a4302a991c820c3d5ea07c0cb6fe  archive:evidence/cpo3_patch/compare_p_full.json
2d2f4e2f8c6a3f6d59b6d45be815d9b7536462cd7f5cc26e2aefed7024a9525b  archive:build/CHECKS.txt
fc9684d012620c799a5c21d37bcf67ec9bef4adc1a9cce74909f862faca38744  archive:build/SUMMARY.md
f14ad0f00a433a250f40a5d9af6f4f2c3cc96212aeec3da7d77411b6ce484eca  archive:verified_shards/verify_summary.json
220a7bd1687eaba79b9041c4374d845998285d959ebc5d7ea9d278b1ee2c079f  archive:build_tools/pins/ref_cuopt_qp_d60.json
95002088dc71cd13c643e81eb5e39eb84746dd9a744e423a845c499a3723f1b3  evidence/clarabel_tol_infeas_2026-12-10/compare.txt
cb84d73c617963ac5385e0290c7a9d919ef41be568ad64bc818936109564892c  archive:evidence/clarabel_tol_infeas_2026-12-10/run.py
d7cc34db378ab440953ffad76b0ec884f79bf2dcd97ef06219c2d47d2769d20a  evidence/clarabel_tol_infeas_2026-12-10/out.jsonl
67649bab7ede91aa59d0cb8865bef7f4e27d8a10544f2054c523dc0bf2bf79d8  evidence/cudss_hosts/cudss_hosts.txt
b9c1ed34aef295e86bee6d78c93ce4ad3d449c53ac0aad31e9debb49c3d85991  archive:docs_tables/page/benchmarks_index.rst
51f98dc47adc337421aeda2b8db276268606177a9b9829cfbdf6c1d9cafa6e62  release:scs340_benchmarks_2026-12.tar.gz
```
