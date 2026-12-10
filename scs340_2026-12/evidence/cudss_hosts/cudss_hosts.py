"""cuDSS recorded per container in the SCS shards' host records (read only).

Usage: python3 -I -B cudss_hosts.py <scs_merge roots dir> > cudss_hosts.txt

Reads every host.txt and host_*.txt of every shard directory of the three SCS campaigns in the D60 raw roots
(suite/results_d60/scs340f_v332, suite/results_d60/scs340f_v333, 340g/results_d60/scs340g_afb60b25_v333; the
inherited scs340f_* copies under 340g/ are skipped). Each "=== container start" line opens a block. A block is a GPU
block when it has a line naming an NVIDIA GPU. Per campaign it prints the number of GPU and CPU blocks, and for the GPU
blocks the values of the libcudss1-cuda-12 dpkg line, the pip nvidia-cudss-cu12 line, the GPU/driver line and the
scs_source line, with their counts.
"""
import collections
import os
import sys

roots = sys.argv[1]
CAMPAIGNS = (("SCS 3.3.2 (scs340f_v332)", "suite/results_d60/scs340f_v332"),
             ("SCS 9e403685 (scs340f_v333)", "suite/results_d60/scs340f_v333"),
             ("SCS afb60b25 (scs340g_afb60b25_v333)", "340g/results_d60/scs340g_afb60b25_v333"))
total_gpu = 0
for label, rel in CAMPAIGNS:
    base = os.path.join(roots, rel)
    files = []
    for shard in sorted(os.listdir(base)):
        d = os.path.join(base, shard)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if fn == "host.txt" or (fn.startswith("host_") and fn.endswith(".txt")):
                files.append((shard, fn, os.path.join(d, fn)))
    gpu = cpu = 0
    vals = {k: collections.Counter() for k in ("libcudss1-cuda-12", "nvidia-cudss-cu12", "gpu", "scs_source",
                                                 "cpu_blocks_with_libcudss")}
    gpu_shards, d60_gpu = set(), 0
    for shard, fn, path in files:
        blocks, cur = [], None
        for ln in open(path, errors="replace"):
            if ln.startswith("=== container start"):
                cur = []
                blocks.append(cur)
            elif cur is not None:
                cur.append(ln.rstrip("\n"))
        for blk in blocks:
            g = [ln for ln in blk if "NVIDIA" in ln and "MiB" in ln]
            lib = [ln.split("\t", 1)[1] if "\t" in ln else "" for ln in blk if ln.startswith("libcudss1-cuda-12\t")]
            pip = [ln.split()[2] for ln in blk if ln.startswith("pkg nvidia-cudss-cu12 ")]
            src = [ln.split()[3][:8] for ln in blk if ln.startswith("scs-python ") and " scs_source " in ln]
            if g:
                gpu += 1
                gpu_shards.add(shard)
                d60_gpu += int(shard.endswith("_d60") or fn.endswith("_d60.txt"))
                vals["libcudss1-cuda-12"][lib[0] if lib else "(no line)"] += 1
                vals["nvidia-cudss-cu12"][pip[0] if pip else "(no line)"] += 1
                vals["gpu"][g[0]] += 1
                vals["scs_source"][src[0] if src else "(no line)"] += 1
            else:
                cpu += 1
                if lib:
                    vals["cpu_blocks_with_libcudss"][lib[0]] += 1
    total_gpu += gpu
    print(f"{label}: {len(files)} host files; container blocks {gpu + cpu}: GPU {gpu} (in {len(gpu_shards)} shard "
          f"directories; {d60_gpu} of them in D60 shards or D60 host copies), CPU {cpu}")
    for k, c in vals.items():
        print(f"  {k}: {dict(c)}")
print(f"GPU blocks in all three: {total_gpu}")
