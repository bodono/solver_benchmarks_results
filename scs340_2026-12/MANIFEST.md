# SCS 3.4.0 benchmark campaign, December 2026

Run 2026-12-01 to 2026-12-10 (container starts in the shards' `host.txt`: first 2026-12-01T10:52Z, last
2026-12-10T12:48Z) on [Modal](https://modal.com) with
[bodono/solver_benchmarks](https://github.com/bodono/solver_benchmarks) at master `daa3e999` (#156, warm-up of every
solve before its timed region), plus runner-only and fix commits listed under "Harness" below. Results feed the SCS
documentation's benchmarks page for SCS 3.4.0 (cvxgrp/scs, docs/src/benchmarks). It replaces the November 2026
campaign ([`../scs332_2026-11`](../scs332_2026-11), SCS 3.3.2) for the page: every row here was produced again,
SCS and every other solver; nothing is carried over from November.

Every count on the page is of KKT-verified statuses: each row is checked independently against the KKT conditions at
10 x the plot's target tolerance, with promotion of time- or iteration-limited points that pass, and certificates held
strictly; raw solver statuses are never used. A run time above 1.01 x the time limit is a failure (the late rule).

Paths in this file are relative to this folder, or, written `archive:<path>`, to the top directory
`scs340_campaign_2026-12/` of the release archive (see "Layout"). The build's own files (`tables/build/`) and the
archive's campaign tools refer to the campaign's decisions by internal labels of the form `Dnn`; the ones that matter
for the data are D36b (the cuOpt free-row fix), D44 (CVXOPT at its default feasibility tolerance), D60 (the QPLIB
objective fix; the `_d60` shards), D67 (which SCS 3.4.0 rows the page uses) and D27, D28, D30, D31 and D55 (options of
the documentation's figure set). Each is described below.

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
  1.11.0 and the cuOpt image highspy 1.15.1, and neither ran a HiGHS row. QTQP, qpo3 and cpo3 are not part of this
  campaign.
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
threads; every GPU container ran on an NVIDIA A100-SXM4-80GB on a 25/1 host. Container blocks counted on 2026-12-10,
over every raw shard of each campaign in the archive (`archive:raw_shards/<campaign>/`), all on 25/1 with 4 threads:

- SCS 3.3.2: 179 (82 GPU), of which 173 (79 GPU) in its 161 shards and 6 (3 GPU) in its 6 `_d60` shards.
- SCS 9e403685: 180 (83 GPU), of which 174 (80 GPU) in its 161 shards and 6 (3 GPU) in its 6 `_d60` shards.
- SCS afb60b25: 130 (57 GPU), of which 123 (54 GPU) in its 119 shards and 7 (3 GPU) in its 6 `_d60` shards.
- Every other solver: 496 (39 GPU) over its 448 shards on the volume copy (`archive:raw_shards/scs340f_bl`: used,
  superseded and replacing alike), of which 21 (3 GPU) in its 19 `_d60` shards.

## Campaigns (Modal volume `scs-bench-results`)

| Campaign | What | Shards (raw) |
|---|---|---|
| `scs340f_v332` | SCS 3.3.2 (4f97b32d), CPU and cuDSS, every family | 161 + 6 `_d60` (167) |
| `scs340f_v333` | SCS 9e403685, CPU and cuDSS, every family; the page uses its 42 sdp and SDPLIB-infeasible shards | 161 + 6 `_d60` (167) |
| `scs340g_afb60b25_v333` | SCS afb60b25, CPU and cuDSS, qp, lp, Mittelmann and Netlib infeasible | 119 + 6 `_d60` (125) |
| `scs340f_bl` | every other solver: launches `bl_mitt`, `bl_mitt_x`, `bl_lp`, `bl_sdp`, `bl_qp`, `bl_infeas`, `bl_dflt_highs`, `bl_cuopt`, and the replacing launches `bl_cert`, `bl_dflt_cvxopt`, `bl_cuopt_fr`, `bl_qplib_offdiag`, `bl_qplib_offdiag_cuopt` (below) | 367 used + 79 replacing + 2 with no row (448) |

The 6 `_d60` shards of each SCS campaign are its QPLIB re-run (D60, below), in `archive:raw_shards/<campaign>/` beside
its other shards and merged into its qp shards in `archive:scs_roots/`. The 19 `_d60` shards of `scs340f_bl` are
among its 79 replacing shards.

The 2 `scs340f_bl` shards with no row are Clarabel's solo runs that ran out of memory in the 64 GiB `cpu_big`
container: `lpbig_mittelmann2_clarabel_1e-6_solo_L1_sixm1000obs` (`bl_mitt`) and
`lpbig_mittelmann2_clarabel_1e-4_solo_L1_sixm250obs` (`bl_mitt_x`). Each holds `manifest.json`, `events.jsonl` and
`host.txt` but no `results.jsonl`; the build counts each as a failure (`assembly.json` `oom_shards`).

**Which SCS 3.4.0 rows the page uses (D67).** `merged/` and the tables hold the afb60b25 rows on the box families (qp,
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
| `bl_dflt_cvxopt` | 196 | CVXOPT's SDP and infeasible rows at its 1e-7 default feastol (D44, 2026-12-09) |
| `bl_cuopt_fr` | 138 (132 used) | cuOpt's QP rows on the 46 problems with free rows, after the adapter fix (D36b, below) |
| `bl_qplib_offdiag` | 104 | every CPU baseline row on the 8 QPLIB instances with off-diagonal objective entries, after the loader fix (D60, below) |
| `bl_qplib_offdiag_cuopt` | 24 | cuOpt's rows on the same 8 (D60) |

191 + 196 + 138 + 104 + 24 - 6 overridden = 647 (the build's count, `tables/build/assembly.json`).

**Where the replacing runs are described.** A verified shard that had rows replaced keeps the `manifest.json` of its
original (superseded) shard, so it describes the original run. For every replacing launch alike (`bl_cert`,
`bl_dflt_cvxopt`, `bl_cuopt_fr` and the two D60 launches), `verify_bl.py` (`archive:campaign_tools/baseline/`) copies
only the replacing shard's `host.txt` beside the verified shard, as `host_<replacing shard>.txt`: 79 copies in 71
verified shards on 2026-12-10 (`bl_cert` 41 in 40, `bl_dflt_cvxopt` 13 in 9, `bl_cuopt_fr` 6 in 6, D60 19 in 19; the
three `qp_qplib_cuopt_<tag>` shards hold both a `_fr` and a `_d60` copy). Each replacing shard's `manifest.json` stays
in its own shard directory (`archive:raw_shards/scs340f_bl/<shard>/`), and the build's `assembly.json` names it for
each of the 79 replacing shards (`bl_cert_sources`: `manifest_json`, `manifest_sha256`) and for each of the 647
replaced rows (`replaced_rows`: `cert_shard`, `cert_manifest`). In addition, as the D44 plan specified, each of the 13
`bl_dflt_cvxopt` shards' `manifest.json` is copied, byte for byte, beside the verified shard it supersedes as
`manifest_<dflt shard>.json`: 13 files in the 9 verified shards that hold the 13 `host_*_dflt*.txt` copies
(`archive:verified_shards/scs340f_bl/<superseded shard>/manifest_<dflt shard>.json`). `verify_bl.py` has no code that
writes them: they were made when this folder and its archive were assembled (2026-12-10), each checked equal to the
`manifest_sha256` that `assembly.json` records for its shard, and they exist only in the archive (the verified shards
the build read are unchanged).

## The cuOpt free-row fix (D36b, 2026-12-10)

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
  their shards but replaced by the D60 rows (below).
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
- **Verification changed exactly the 6 cuOpt QP verified shards** (`results.jsonl` sha256, before D36b ->
  after D36b; the QPLIB three again after D60):

  | Verified shard | Before D36b | After D36b | After D60 (in use) |
  |---|---|---|---|
  | `qp_maros_meszaros_cuopt_1e-4` | `11a2e56dfdf49b6de71f0268971728cb3f32ceb96a9a2778d45dd86729d73e02` | `66655e1a3f69796cb4fc56f83ffa8ffadc175cf9a3e2f5c67f6efec142147b14` | same |
  | `qp_maros_meszaros_cuopt_1e-5` | `6cd2888c4e294b8b7f83ba3f527e7d622b36849bfde33e0f18c980ac49d86bd5` | `9405eba5e8a58e2959eb4d7e8d042ac744976ae620a7903e9eb48112233405e8` | same |
  | `qp_maros_meszaros_cuopt_1e-6` | `1529ca772ef39eb32a4e8aef3b6a33345cd7d412412f583aa59cc132bbd6e900` | `faa79168d35ead84a1a54f55df75e1f2b30c2cd886abef4b0ceda331dca6bae6` | same |
  | `qp_qplib_cuopt_1e-4` | `c06a9826db3d163fc009b7644636b4526f7f38413633df028c77aeda59978405` | `2dd1175022c35df752820136d903884c4b333c14215f4f48c164e494deb15c26` | `9b3a9cbb48fd86aab315341582a8ea44c1fd25a166d51fc96baf10af28571944` |
  | `qp_qplib_cuopt_1e-5` | `bc252bdcc107459be4b03c25fa46676ee2393cfdce24579a755ba97a712af8cf` | `d422676f3d5c6f60bcd230b329e688286b5a41875b296649527d468726738120` | `40c02bde8efdfd90a480b045f64a6d9fd7a03681fcc651aa7ef4de067124d6c8` |
  | `qp_qplib_cuopt_1e-6` | `d77150ae661b0e582b494a71c0541f96f5f4198fb852a1a5be11c7de6a39848c` | `82002e4af8aa9919c771b40debb66f9267a46a244eeae2dfa388062abd0ac742` | `774396aad56883af3c621e779d7b1fe38a8c6a4dfc6369c12cb742df35ef9e93` |

  "Before" is the snapshot `archive:superseded_verified/before_d36b/` (its `SHA256SUMS` covers all 367 verified
  files; the snapshot keeps the 6 shards' `results.jsonl`); "after D36b" for the QPLIB three is the copy saved before
  D60's verification (`archive:superseded_verified/after_d36b_before_d60/`); the Maros-Meszaros three did not change
  after D36b. "In use" is `archive:verified_shards/scs340f_bl/<shard>/results.jsonl`.

## The QPLIB off-diagonal fix (D60, 2026-12-10)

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
  - baseline rows: `2813b20b92731fed4d263b4da8b89b715706da35` on `564249b` (= `847b4aa7` + the D36b free-row fix).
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
  - They ran with `tol_infeas_rel` 1e-8: the D60 shards' `manifest.json`, dated 2026-12-10T10:04:14Z and 10:06:16Z.
    Their other settings are those of the rows they replace: `tol_feas`, `tol_gap_abs`, `tol_gap_rel` and
    `tol_infeas_abs` at the tag, 4 threads and a 300 s limit.
  - The rows they replace, and the other 11 QPLIB rows of the same two shards, ran with `tol_infeas_rel` equal to
    the tag. Those shards ran on 2026-12-04 at 09:00:08Z and 09:19:22Z. At 10:13Z that day the config files were
    changed to `tol_infeas_rel` 1e-8 under the campaign's certificate rule (the tighter of the tag and Clarabel's
    default). The two shards were not run again then because they held no claim row, and the QPLIB re-run took the
    config files as they then were.
  - The verified shards `qp_qplib_clarabel_1e-4` and `_1e-6` keep their original `manifest.json` (see "Where the
    replacing runs are described"), which reads `tol_infeas_rel` equal to the tag. That is right for 11 of each
    shard's 19 rows and not for the 8 D60 rows.
  - The setting does not change these rows. A local A/B with Clarabel 0.11.1 and the harness's adapter at
    `2813b20` is bit-identical on all 16 with `tol_infeas_rel` at the tag and at 1e-8. Each of the 16 Modal rows has
    the local status and iteration count, and its objective agrees with the local one to 1.3e-13 relative or better.
  - The rows were accepted as run and not re-run.
  - Evidence: `evidence/clarabel_tol_infeas_2026-12-10/`. `compare.txt` holds the A/B (section A), the Modal rows
    against it (section B) and the settings of both shard pairs (section C). `run.py` ran the A/B, and `out.jsonl`
    holds its 32 results. (In this folder `run.py` has the build machine's path to the harness shortened; the
    original is in the archive.)
- **The 6 overridden keys.** QPLIB 8515 and 8790 have both free rows and off-diagonal entries. At each cuOpt tag
  (1e-4, 1e-5, 1e-6) their D60 row is used and their `bl_cuopt_fr` row is not; the build lists the 6 with the sha256 of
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

  The page uses 48 of the 96 SCS D60 rows in the suite root (SCS 3.3.2) and the 48 of the 340g campaign; the 48
  9e403685 D60 rows are archive-only with the rest of that campaign's box-family rows (D67). The archive keeps the
  340g root's own campaign only (`archive:scs_roots/340g/results_d60/scs340g_afb60b25_v333/`): its inherited copies of
  `scs340f_v332` and `scs340f_v333` were checked byte-identical to the suite root's when the archive was assembled.
- **Not re-run.** No row on the other 11 QPLIB instances or on any other set. The smoke rows on QPLIB 8515 (campaigns
  `scs340g_afb60b25_smoke_v333`, `scs340f_smoke_v332`, `scs340f_smoke_v333`) are on the old posing and are in no
  count.

## Harness

- SCS campaigns: bodono/solver_benchmarks `daa3e999832e51e8e323b3bf29d00bb5e0a71de5` (master; #156), D60's SCS rows
  at `929d312` (above). The SCS campaigns used no runner-only commits:
  - Every SCS launch log records `harness daa3e999…`: 22 in `archive:modal_logs/scs340f/` and 5 in
    `archive:modal_logs/scs340g/`. The exceptions are the D60 launches, which record `929d312`: 4 and 2.
  - `launch.sh` refuses to start unless the harness worktree is at `HARNESS_REF` with no local changes
    (`launch.sh:138-140` in both campaign directories: `archive:campaign_tools/scs_suite/launch.sh` and
    `archive:campaign_tools/scs_340g/launch.sh`).
  - `bench_modal.py` is unchanged since `9cafa9b5` (`campaign.env`, beside each `launch.sh` in the archive).
- Baseline: `daa3e999` + the runner-only commit `847b4aa7e87840957e01f2746332f63b5887b46f` ("bench_modal: take the
  Modal app name from BENCH_MODAL_APP (runner only)"), diff `diffs/sb-baseline_daa3e999..847b4aa7_runner_only.diff`
  (sha256 `95cde7e440eda672cd0f9c5e18bba358f02417f2547b4c0d46216c701f6ab820`; `tools/bench_modal.py` only); D36b's
  rows at `564249b`, D60's at `2813b20` (above).
- Rows are assembled and verified with the tools of the baseline harness at `847b4aa7`. Its `tools/make_figures.py`
  has sha256 `3244b2b0ad589a8777682d65ea922a21be52aef17069a5c353fac2f01f0a23b4` (`assembly.json` `harness`).
- Figures (the final build, 2026-12-10T17:44:36Z):
  - They are drawn by `tools/make_figures.py` of bodono/solver_benchmarks master `d4d86f7968ad5a59270481c705418858a0c9bec0`
    (#160, "make_figures: bar order, run-tag and LP-set options, infsdp family"), sha256
    `ef6ff8fa9e45c6c78d925fa48490c4e06da352b7d25bcf1c2bc44ec265090f93`, kept here as
    `tools/harness_d4d86f79/make_figures.py` (and beside the build as
    `archive:build_tools/harness_d4d86f79/make_figures.py`).
  - They run through `mkfig.py` (`archive:build_tools/mkfig.py`), a thin wrapper that adds only the labels, colours
    and styles of the four SCS ids. #160 draws the SDPLIB infeasible family itself.
  - The page's figure set (`figures/docs/`, `fig_docs/` in the build) is drawn with `--docs-labels --exclude-solver
    scs332_cpu --exclude-solver scs332_cudss --bar-order rank --lp-all --no-run-tags`:
    - D28: bars and table rows ordered by verified solves, then SGM.
    - D30: all 354 LPs.
    - D31: labels without run tags; `source_run` still names the run.
  - The Netlib-infeasible figures also get `--exclude-solver cuopt` (D27).
  - The SDPLIB-infeasible figure also gets `--use-run infsdp:clarabel=1e-8 --use-run infsdp:sdpa=1e-6 --use-run
    infsdp:cvxopt=1e-6` (D55, `archive:build_tools/run_all.sh` line 91): the runs of those solvers' SDP rows, as the
    page's table.
  - Every figure set uses `--use-run` for the IPMs and first-order baselines, as `run_all.sh` lines 26-33 list:
    - Clarabel 1e-6, and 1e-8 on SDP; PIQP 1e-6; HiGHS 1e-7; SDPA 1e-6; CVXOPT 1e-6.
    - PDLP and ProxQP 1e-5 at 1e-4, and 1e-6 at 1e-5.
    - Clarabel, PIQP and HiGHS as above on the Netlib-infeasible figures at 1e-4 and 1e-6.

## Families (`merged/`)

| Directory | Problems | Settings | Time limit |
|---|---|---|---|
| `qp` | Maros-Meszaros (138) and QPLIB continuous convex (19) | SCS, OSQP, ProxQP and cuOpt at 1e-4, 1e-5 and 1e-6; Clarabel and PIQP at 1e-4 and 1e-6; HiGHS at 1e-4, 1e-6 and its 1e-7 default | 300 s |
| `lp` | Netlib feasible (93), Kennington (16), MIPLIB 2017 relaxations (245); the page counts all 354 (D30) | SCS, OSQP, PDLP and cuOpt at 1e-4, 1e-5 and 1e-6; Clarabel and PIQP at 1e-4 and 1e-6; HiGHS at 1e-4, 1e-6 and 1e-7 | 300 s |
| `mittelmann` (`lpbig` in the build) | Hans Mittelmann's LP benchmark set (37) | SCS, PDLP and cuOpt at 1e-4 and 1e-5; Clarabel and PIQP at 1e-4 and 1e-6; HiGHS at 1e-4, 1e-6 and 1e-7 | 1800 s |
| `sdp` | SDPLIB (88) and the Mittelmann SDP set (6) | SCS, SDPA and CVXOPT at 1e-4 and 1e-6 (CVXOPT at its 1e-7 default feastol, D44); Clarabel at 1e-4, 1e-6 and 1e-8 | 900 s |
| `infeas` | Netlib infeasible LPs (29) | SCS, Clarabel, OSQP, PIQP and cuOpt at 1e-4, 1e-6 and 1e-8; HiGHS also 1e-7; PDLP also 1e-5 | 300 s |
| `infsdp` | SDPLIB infeasible SDPs (4) | SCS at 1e-4; Clarabel at 1e-4 and 1e-8; CVXOPT (default feastol, D44) and SDPA at 1e-4 and 1e-6. Shown at 1e-4. In the page's figure set (`figures/docs/`) and table, SCS is from its 1e-4 run, Clarabel from its 1e-8 run and SDPA and CVXOPT from their 1e-6 runs, the runs of their SDP rows (D55; `--use-run infsdp:...`, `run_all.sh` line 91). `figures/all/` and `figures/cpu/` show each series from its own 1e-4 run (no `--use-run` there, `run_all.sh` lines 76-77). Every row is checked at 1e-3 (10 x the target) | 900 s |

The settings column was checked on 2026-12-10 against the final specs: tags per solver id, and `time_limit_secs` per
family. The specs are:
- the 13 baseline launch specs (`configs/scs340f_bl/spec_<launch>.json`);
- the SCS wave specs (`configs/scs340f_v33{2,3}/spec_{w,r}*_33{2,3}.json`, and for afb60b25 the 340g analysis's
  specs `archive:campaign_configs/scs340g_afb60b25_v333/analysis/spec_{w,r}*_333.json`: the 119 shards of its launch
  specs `configs/scs340g_afb60b25_v333/spec_w{1,2}_333.json`, each entry identical, with
  the `scs340f_v333` shards the analysis also read, arranged by the SCS suite's waves).

Rows in the build: qp 4,396, lp 9,912, lpbig 703, sdp 1,410, infeas 928, infsdp 40. These are from the final build,
assembled 2026-12-10T17:44:36Z (`assembly.json` `counts.merged_rows`); the two builds before it on the same day had
the same rows and changed only the figure options, the checks and the summary.
Every solver runs the same general settings on every problem, with infeasibility detection on; only the tolerance
tag varies.

## Layout

As November's, with the build's four figure sets:

- `merged/<family>/`: `results.jsonl` (byte for byte the build's `merged/<family>/results.jsonl`) and `manifest.json`
  for `qp`, `lp`, `mittelmann` (`lpbig` in the build), `sdp`, `infeas` and `infsdp`.
- `figures/all/`, `figures/cpu/`, `figures/docs/` and `figures/lp354/`: the build's `fig/`, `fig_cpu/`, `fig_docs/`
  (the page's) and `fig_lp354/`, byte for byte, with each plot's `geomean_summary.csv` and `verification_summary.csv`.
- `tables/docs/`: the reStructuredText tables of the page and the values behind them; `tables/build/`: the build's
  `SUMMARY.md`, `summary.csv`, `CHECKS.txt` (159 passed, 0 failed) and `assembly.json`.
- `per_problem/`: per family and target, each solver run's time and verified status (`tools/make_per_problem.py`).
- `configs/<campaign>/`: launch specs, including the D36b and D60 specs `spec_bl_cuopt_fr.json`,
  `spec_bl_qplib_offdiag.json` and `spec_bl_qplib_offdiag_cuopt.json` and the SCS D60 specs `spec_d60*_33x.json`,
  and the YAML of every shard.
- `diffs/`: the harness diffs above, as run. `evidence/clarabel_tol_infeas_2026-12-10/`: the Clarabel A/B of the D60
  section. `evidence/cudss_hosts/`: the cuDSS count of "Solvers". `records/`: `rerun_shards.tsv` (sha256 of the 43
  D36b and D60 re-run shards), `d36b_rows.tsv` (the 138 `bl_cuopt_fr` rows) and `REDACTED.tsv`.
- `tools/`: `build_folder.py` (assembles this folder and the archive's tree from the build machine's files),
  `make_per_problem.py`, `make_readme_tables.py` (the tables of `README.md`), `check_folder.py` (writes
  `CHECKS.txt`) and the harness's `make_figures.py` above.
- `SHA256SUMS` (every file but itself and `CHECKS.txt`), `CHECKS.txt`.

A few text files of the folder name paths on the build machine. Here those paths are shortened, in this order: the
build directory to `build/`, the merged SCS roots to `scs_roots/`, the verified baseline shards to
`verified_shards/`, the raw baseline and SCS re-run shards to `raw_shards/` (the archive's directories), and any
other path under the build machine's home directory to `<home>/`. `records/REDACTED.tsv` lists each such file with the
sha256 of its original, which is in the archive at the path given there; `tools/check_folder.py --archive` applies
the substitutions to the original and compares.

The full archive is the release asset `scs340_benchmarks_2026-12.tar.gz` of release `scs340-2026-12`
(101,067,398 bytes, sha256 `1233d9285424cd6e728aee7042790c47959b1b621684a7e42d1df646ce9dfcbd`). It unpacks to `scs340_campaign_2026-12/`:

- `build/`: the final build as built (`merged/`, the 14 verified copies `verified/<family>_<target>/` and
  `verify_tallies.json`, `stage/` with the baseline shards it read, `fig*/`, `logs/`, `SUMMARY.md`, `summary.csv`,
  `CHECKS.txt`, `assembly.json`); `build_tools/`: its scripts, the harness's `make_figures.py` and the cuOpt QP pin.
- `raw_shards/<campaign>/<shard>/`: every raw shard of the four campaigns with its `host.txt` (SCS shards hold
  `results.jsonl` and `host.txt`; baseline shards also `manifest.json` and `events.jsonl`), the 9e403685 box-family
  shards and the 18 SCS D60 shards included.
- `scs_roots/`: the SCS shards as merged for the QPLIB re-run, as the build read them, with their verified copies,
  the merge report and the provenance files.
- `verified_shards/`: the per-shard verified baseline runs (with the `host_*` and the 13 `manifest_*` copies above),
  `verify_summary.json` and `verify_changes.csv`; `superseded_verified/`: the two snapshots of the D36b section.
- `campaign_configs/`: the specs and YAMLs as run; `campaign_tools/`: the launch, verify and merge scripts as run;
  `modal_logs/`: the launch logs (the Modal workspace name replaced by `<workspace>`); `docs_tables/`: the page's
  tables with the scripts that wrote them; `diffs/`, `evidence/`, `records/` as here.
- `ARCHIVE_README.md` and `SHA256SUMS` (every file of the archive).

The archive keeps its files as written on the build machine, so some of them name its paths.

## Checks recorded (sha256 computed 2026-12-10)

| File | sha256 |
|---|---|
| `archive:build/assembly.json` (the final build, 17:44:36Z) | `a2f2afb20e48f9decb1ab978de312ee275e7fa3e1140b5a668e6f86c0feed50f` |
| `archive:build/CHECKS.txt` (159 passed, 0 failed) | `ae6c51a932e214e69201591b58bc58764986f4ec5667bb226c400fa9874b54d6` |
| `archive:build/SUMMARY.md` | `86637b44994c8e86c906b062e7d1b1a892b4169e29acd373dfd5ed10d37c15a6` |
| `tools/harness_d4d86f79/make_figures.py` (= `git show d4d86f79:tools/make_figures.py`) | `ef6ff8fa9e45c6c78d925fa48490c4e06da352b7d25bcf1c2bc44ec265090f93` |
| `archive:verified_shards/verify_summary.json` (`--d60 C1+G3`, 12:13:29Z) | `9bf8ae63033a731e243cf31d4a7ecf95feec858960361883f63682923457550c` |
| `archive:build_tools/pins/ref_cuopt_qp_d60.json` (cuOpt QP 154 / 154 / 152) | `220a7bd1687eaba79b9041c4374d845998285d959ebc5d7ea9d278b1ee2c079f` |
| `evidence/clarabel_tol_infeas_2026-12-10/compare.txt` (Clarabel `tol_infeas_rel` A/B, sections A to C) | `95002088dc71cd13c643e81eb5e39eb84746dd9a744e423a845c499a3723f1b3` |
| `archive:evidence/clarabel_tol_infeas_2026-12-10/run.py` | `cb84d73c617963ac5385e0290c7a9d919ef41be568ad64bc818936109564892c` |
| `evidence/clarabel_tol_infeas_2026-12-10/out.jsonl` (32 local results) | `d7cc34db378ab440953ffad76b0ec884f79bf2dcd97ef06219c2d47d2769d20a` |
| `evidence/cudss_hosts/cudss_hosts.txt` (cuDSS per GPU container block: 225) | `67649bab7ede91aa59d0cb8865bef7f4e27d8a10544f2054c523dc0bf2bf79d8` |

Every sha256 in this file, with the file it is of (`tools/check_folder.py` checks each line; `git:<commit>:<path>`
lines are checked when it is given a clone of the harness):

```sha256
e7c1746f89ec9d3b7bc0166a298f38e6811c1f5b99acbf41b9e072f3f86a25c9  diffs/sb-baseline_847b4aa7..564249b_d36b_cuopt_free_rows.diff
17713b880aefc1083c5ff7aac592be23d82ee963e06ae17827b5c5fad36dfb0b  diffs/sb-340f-d60_daa3e999..929d312.diff
17713b880aefc1083c5ff7aac592be23d82ee963e06ae17827b5c5fad36dfb0b  diffs/sb-baseline-d60_564249b..2813b20.diff
95cde7e440eda672cd0f9c5e18bba358f02417f2547b4c0d46216c701f6ab820  diffs/sb-baseline_daa3e999..847b4aa7_runner_only.diff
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
ef6ff8fa9e45c6c78d925fa48490c4e06da352b7d25bcf1c2bc44ec265090f93  git:d4d86f7968ad5a59270481c705418858a0c9bec0:tools/make_figures.py
ef6ff8fa9e45c6c78d925fa48490c4e06da352b7d25bcf1c2bc44ec265090f93  tools/harness_d4d86f79/make_figures.py
ef6ff8fa9e45c6c78d925fa48490c4e06da352b7d25bcf1c2bc44ec265090f93  archive:build_tools/harness_d4d86f79/make_figures.py
a2f2afb20e48f9decb1ab978de312ee275e7fa3e1140b5a668e6f86c0feed50f  archive:build/assembly.json
ae6c51a932e214e69201591b58bc58764986f4ec5667bb226c400fa9874b54d6  archive:build/CHECKS.txt
86637b44994c8e86c906b062e7d1b1a892b4169e29acd373dfd5ed10d37c15a6  archive:build/SUMMARY.md
9bf8ae63033a731e243cf31d4a7ecf95feec858960361883f63682923457550c  archive:verified_shards/verify_summary.json
220a7bd1687eaba79b9041c4374d845998285d959ebc5d7ea9d278b1ee2c079f  archive:build_tools/pins/ref_cuopt_qp_d60.json
95002088dc71cd13c643e81eb5e39eb84746dd9a744e423a845c499a3723f1b3  evidence/clarabel_tol_infeas_2026-12-10/compare.txt
cb84d73c617963ac5385e0290c7a9d919ef41be568ad64bc818936109564892c  archive:evidence/clarabel_tol_infeas_2026-12-10/run.py
d7cc34db378ab440953ffad76b0ec884f79bf2dcd97ef06219c2d47d2769d20a  evidence/clarabel_tol_infeas_2026-12-10/out.jsonl
67649bab7ede91aa59d0cb8865bef7f4e27d8a10544f2054c523dc0bf2bf79d8  evidence/cudss_hosts/cudss_hosts.txt
1233d9285424cd6e728aee7042790c47959b1b621684a7e42d1df646ce9dfcbd  release:scs340_benchmarks_2026-12.tar.gz
```
