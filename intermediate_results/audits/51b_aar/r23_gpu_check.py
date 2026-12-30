# -*- coding: utf-8 -*-
"""CaliPert 51b_aar R2/R3 GPU 复核 — 黄金测试复跑 + 51b_preds 3 行 rescore 抽查.

GPU 强制令：check_gpu_budget(4000)；OMP/MKL=2。唯一重算通路=51b_unified（CUDA）。
不改任何锚点/产物；仅读 + 输出证据 json。
"""
import importlib.util
import json
import os
import pathlib

os.environ["OMP_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"

import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent

# ---- GPU 预算 ----
out = subprocess.check_output(
    ["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
    text=True).strip().splitlines()
free = int(out[0])
assert free >= 4000, f"GPU free {free}MB < 4000MB 预算，停止"

import torch
torch.set_num_threads(2)

u = importlib.util.spec_from_file_location("u", str(HERE / "51b_unified.py"))
unified = importlib.util.module_from_spec(u)
u.loader.exec_module(unified)

bc = importlib.util.spec_from_file_location("bc", str(HERE / "51_baseline_common.py"))
bcmod = importlib.util.module_from_spec(bc)
bc.loader.exec_module(bcmod)

ev = {"gpu_free_mb": free, "torch_cuda": torch.cuda.is_available(),
      "device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None}

# ---- 黄金测试复跑（R3 上游 38_fold_preds 链路）----
print("=== golden test rerun ===", flush=True)
ok = unified.golden_test()
ev["golden_test_pass"] = bool(ok)

# ---- 3 行 rescore 抽查（R2 数字一致性 / R3 可复现）----
master = json.loads((HERE / "51b_baseline_comparison.json").read_text(encoding="utf-8"))
rows = {r["name"]: r for r in master["rows"]}
spot = []
for m in ("ridge", "knn", "scgen"):
    r = unified.rescore(m)
    mean = r["mean"]
    mr = rows[m]["k562_official"]
    match = all(abs(mean[k] - mr[k]) < 1e-9 for k in ("flat", "sig500", "topk"))
    spot.append({"model": m, "rescore_mean": mean,
                 "master_table": {k: mr[k] for k in ("flat", "sig500", "topk")},
                 "digit_exact": bool(match),
                 "per_fold_flat": [r["per_fold"][f]["flat"] for f in range(5)]})
ev["rescore_spotcheck"] = spot

# ---- 台账 ----
bcmod.append_ledger("51b-aar-R2R3-gpu-rescore", "done",
    f"AAR R2/R3 GPU 复核：check_gpu_budget(4000) PASS（free={free}MB）；"
    f"黄金测试复跑={ok}；rescore 3 行（ridge/knn/scgen）digit_exact="
    f"{[s['digit_exact'] for s in spot]}；CUDA 通路（51b_unified DEV=cuda，OMP/MKL=2）",
    ["51b_aar/r23_gpu_check.json"])
(HERE / "51b_aar" / "r23_gpu_check.json").write_text(
    json.dumps(ev, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
print("EVIDENCE:", json.dumps(ev, ensure_ascii=False, default=str)[:1200])
