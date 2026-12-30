# -*- coding: utf-8 -*-
"""CaliPert 51b_forest.py — det 轴 forest plot（51b_fig_forest_det.png, 300 dpi）。

工单 D3：y = 基线（ridge-det / kNN-vote / ours），x = det AUROC，点 + 95% CI 误差线。
CI 口径 = 5 折配对 fold bootstrap（B=2000，SEED=11）：逐折 det AUC 重算自 51b_preds/
（knn 邻居 knn_nei.npz + K562 X 闭式 ridge-det，全部 CUDA），再对 5 个 per-fold AUC
有放回重抽样 2000 次取 2.5/97.5 分位。我方 det 头 0.852 = 44b 官方锚点（无 per-fold
AUC 明细 → 只画点，图上注明锚点值）。

用法（plm_master_w1，GPU 强制令）：PY -I 51b_forest.py
产物：51b_fig_forest_det.png + 51b_forest_results.json（per-fold AUC / CI / 抽查对比留痕）
"""
import importlib.util
import json
import os
import pathlib
import time

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np
import torch

torch.set_num_threads(2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(r"C:\Users\TS\WorkBuddy\2026-11-19-calipert")
DEV = torch.device("cuda")
SEED = 11
B = 2000


def _spec(name, fn):
    s = importlib.util.spec_from_file_location(name, str(fn))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


u = _spec("u51b", HERE / "51b_unified.py")
bc = _spec("bc", HERE / "51_baseline_common.py")
bc.check_gpu_budget(4000)

lb = u.load_labels()
X, fold, det = lb["X"], lb["fold"], lb["det_label"]
v5 = u._mod("14_v5_combo")


def gpu_auc_row(scores_np, det_f):
    return float(v5.gpu_auc(
        torch.as_tensor(np.ascontiguousarray(scores_np), device=DEV, dtype=torch.float32).reshape(-1),
        torch.as_tensor(np.ascontiguousarray(det_f), device=DEV, dtype=torch.float32).reshape(-1)))


def ridge_det_auc_fold(f, alpha=1.0):
    """与 51b_bgroup._closed_form_det / detaxis 逐字同口径：cell 级闭式 det 回归 + GPU AUC."""
    x = torch.tensor(X[fold != f], device=DEV)
    y = torch.tensor(det[fold != f], device=DEV)
    w = torch.linalg.solve(x.T @ x + alpha * torch.eye(x.shape[1], device=DEV), x.T @ y)
    sc = (torch.tensor(X[fold == f], device=DEV) @ w).cpu().numpy()
    return gpu_auc_row(sc, det[fold == f])


def knn_det_vote_auc_fold(f):
    """与 51b_bgroup.detaxis knn_det_vote 逐字同口径：k=10 1/d 邻居 det 占比（cell 级）."""
    z = np.load(HERE / "51b_preds/knn_nei.npz")
    tr = np.where(fold != f)[0]
    vote = det[tr][z[f"k{f}"]].mean(1)  # (n_te,8563) 每 cell k 邻居检出占比
    return gpu_auc_row(vote, det[fold == f])


def boot_ci(aucs, B=B, seed=SEED):
    """fold bootstrap：5 个 per-fold AUC 有放回重抽样 B 次，mean 的 2.5/97.5 分位."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(aucs), size=(B, len(aucs)))
    means = np.mean(np.take(np.asarray(aucs), idx, axis=0), axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


out = {"seed": SEED, "n_boot": B, "device": str(DEV),
       "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
       "ci_note": "fold bootstrap B=2000 on 5 per-fold det AUC (2.5/97.5 percentile of resampled means)"}

ridge_aucs = [ridge_det_auc_fold(f) for f in range(5)]
knn_aucs = [knn_det_vote_auc_fold(f) for f in range(5)]

ridge_aucs_r = [round(a, 4) for a in ridge_aucs]
knn_aucs_r = [round(a, 4) for a in knn_aucs]
out["ridge_det_reg"] = {"per_fold_auc": ridge_aucs_r,
                        "mean_auc": round(float(np.mean(ridge_aucs)), 4),
                        "ci95": [round(x, 4) for x in boot_ci(ridge_aucs)]}
out["knn_det_vote"] = {"per_fold_auc": knn_aucs_r,
                       "mean_auc": round(float(np.mean(knn_aucs)), 4),
                       "ci95": [round(x, 4) for x in boot_ci(knn_aucs)]}
out["ours_det_head"] = {"auc": 0.852, "ci95": None,
                        "note": "44b 官方锚点（cell 级 det 头）；主表无 per-fold AUC 明细 → 只画点（锚点值）"}

# 抽查留痕：重算 per-fold 必须与 51b_classical_detaxis_results.json 逐位一致（黄金复算）
ref = json.loads((HERE / "51b_classical_detaxis_results.json").read_text(encoding="utf-8"))
out["spotcheck_vs_detaxis"] = {
    "ridge_match": ridge_aucs_r == ref["ridge_det_reg"]["per_fold_auc"],
    "knn_match": knn_aucs_r == ref["knn_det_vote"]["per_fold_auc"],
}
if not (out["spotcheck_vs_detaxis"]["ridge_match"] and out["spotcheck_vs_detaxis"]["knn_match"]):
    raise SystemExit("SPOTCHECK FAILED: per-fold det AUC 与 detaxis 台账不一致，禁止出图")

# Δ ours - baseline（mean 口径）
out["delta_ours_minus_ridge_det"] = round(0.852 - out["ridge_det_reg"]["mean_auc"], 4)
out["delta_ours_minus_knn_det"] = round(0.852 - out["knn_det_vote"]["mean_auc"], 4)
bc.write_json(HERE / "51b_forest_results.json", out)
print(json.dumps({k: v for k, v in out.items() if k != "generated"}, ensure_ascii=False, indent=1), flush=True)

# ---- forest plot ----
rows = [
    ("CaliPert det head (ours)", out["ours_det_head"]["auc"], None,
     "anchor 0.852 (44b; no per-fold AUC detail -> point only)", "#c0392b"),
    ("ridge-det reg (closed form)", out["ridge_det_reg"]["mean_auc"], out["ridge_det_reg"]["ci95"],
     f"95% CI {out['ridge_det_reg']['ci95'][0]:.4f}-{out['ridge_det_reg']['ci95'][1]:.4f} (fold bootstrap B=2000)", "#2c3e50"),
    ("kNN det-vote (k=10)", out["knn_det_vote"]["mean_auc"], out["knn_det_vote"]["ci95"],
     f"95% CI {out['knn_det_vote']['ci95'][0]:.4f}-{out['knn_det_vote']['ci95'][1]:.4f} (fold bootstrap B=2000)", "#2980b9"),
]
fig, ax = plt.subplots(figsize=(9, 4.2), dpi=300)
ypos = np.arange(len(rows))[::-1]
for (label, val, ci, note, color), y in zip(rows, ypos):
    if ci is not None:
        ax.errorbar([val], [y], xerr=[[val - ci[0]], [ci[1] - val]],
                    fmt="none", ecolor=color, capsize=4, lw=2)
    marker = "o" if ci is not None else "D"
    ax.scatter([val], [y], marker=marker, s=70, color=color, zorder=3,
               edgecolor="white", linewidth=0.8)
    ax.annotate(f"{val:.4f}" + (" (anchor)" if ci is None else ""),
                xy=(val + (ci[1] if ci else 0.001), y), xytext=(val + 0.004, y),
                va="center", fontsize=9, color=color)
ax.set_yticks(ypos)
ax.set_yticklabels([r[0] for r in rows], fontsize=10)
ax.axvline(0.5, color="grey", lw=0.8, ls="--")
ax.text(0.505, -0.62, "chance (0.5)", fontsize=8, color="grey")
ax.set_xlabel("Detection (det) AUROC — K562 5-fold, cell-level, 44b official yardstick")
ax.set_xlim(0.4, 0.95)
ax.grid(axis="x", alpha=0.3)
ax.set_title("CaliPert 51b — detection-axis forest plot\n"
             "per-fold det AUC recomputed on GPU from 51b_preds (CUDA); CI = fold bootstrap B=2000, SEED=11",
             fontsize=10)
fig.tight_layout()
out_path = HERE / "51b_fig_forest_det.png"
fig.savefig(out_path, dpi=300, bbox_inches="tight")
print(f"FIG saved: {out_path} ({out_path.stat().st_size} bytes)", flush=True)

bc.append_ledger("51b-forest", "done",
                 f"forest plot 出图成功：ridge-det {out['ridge_det_reg']['mean_auc']}"
                 f"(CI {out['ridge_det_reg']['ci95']}) / knn-vote {out['knn_det_vote']['mean_auc']}"
                 f"(CI {out['knn_det_vote']['ci95']}) vs ours 0.852（锚点）；per-fold 重算与 detaxis 台账逐位一致"
                 f"（spotcheck pass）；GPU=CUDA（plm_master_w1）",
                 ["51b_fig_forest_det.png", "51b_forest_results.json", "51b_forest.py"])
