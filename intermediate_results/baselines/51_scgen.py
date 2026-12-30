# -*- coding: utf-8 -*-
"""CaliPert 51_scgen.py — A 组 scGen（theislab/scgen）自训 5 折 + 外部 zero-shot.

leader 名单原项：scGen（GAN 自训）→ 实名解析 theislab/scgen（364★，"Single cell
perturbation prediction"，Boomsma et al. 2022）。

协议（写死，台账留痕）：
- K562 官方 5 折（44b 口径，防同靶泄漏）：fold f 的 base 模型只允许用 fold≠f 的
  单细胞（K562_essential_normalized_singlecell_01.h5ad，310,385×8563，与 bulk 同 panel）。
  scGen 官方推理是"逐靶 fine-tune 观测细胞"，在本 yardstick 下 = 同靶泄漏 →
  主数字 k562_5fold 一律用无泄漏 base-only（prior 采样 512，逐行不同 seed）。
  official_selfft_probe 单独报 20 靶探针（fold0 base + 自靶 fine-tune，标记泄漏诊断）。
- 外部 Frangieh：fold0 base zero-shot（不用任何 Frangieh 细胞/标签），
  common 子空间 = K562 8563 universe ∩ Frangieh 基因（29/44c 同款 uni2ext 映射），
  z 对齐 flat（all152 + ho_50pct 两口径，29 的 seed-11 permutation 拆分）。
- 外部 RPE1：fold0 base zero-shot，36b 组切分（SEED 11，40% 基因 + ood 行）测试行，
  8563 panel 直接 z 对齐 flat。
- GPU 强制令：SCGEN train(accelerator='gpu', devices=1)；每 fold 前 check_gpu_budget(4000)。
"""
import importlib.util
import json
import os
import pathlib
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np
import torch

torch.set_num_threads(2)
torch.backends.cuda.matmul.allow_tf32 = False

sys.path.insert(0, r"D:/CaliPert/baselines/_libs")
sys.path.insert(0, r"D:/CaliPert/baselines/scgen")

HERE = pathlib.Path(r"C:\Users\TS\WorkBuddy\2026-11-19-calipert")
spec = importlib.util.spec_from_file_location("bc", str(HERE / "51_baseline_common.py"))
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)

import anndata as ad
from scgen import SCGEN

REPO = pathlib.Path(r"D:/CaliPert/baselines/scgen")
SCEL = "D:/CaliPert/data/replogle/K562_essential_normalized_singlecell_01.h5ad"
SEED = 11
N_CELLS, N_EPOCHS, BATCH = 12000, 20, 512
N_PRIOR, N_FINE = 512, 256
FINETUNE_PROBE = 20
FINETUNE_EPOCHS = 10


def log(msg):
    print(msg, flush=True)


def gene_folds():
    z = np.load("D:/CaliPert/embed/prepared/train_tensors.npz", allow_pickle=True)
    gene_of = [str(x) for x in z["gene_of"]]
    fold = z["fold_of_gene"].astype(int)
    g2f, bad = {}, 0
    for g, f in zip(gene_of, fold):
        if g in g2f and g2f[g] != f:
            bad += 1
        g2f[g] = f
    log(f"gene->fold map: {len(g2f)} genes, cross-fold conflict {bad} (须为 0)")
    assert bad == 0
    return g2f


def pick_cells(g2f, f, obs_gene, n_cells=N_CELLS, per_gene_cap=400):
    gf = np.array([g2f.get(g, -1) for g in obs_gene], dtype=int)
    ok = np.where(gf != f)[0]
    ok = ok[gf[ok] >= 0]
    groups = {}
    for i in ok:
        groups.setdefault(obs_gene[i], []).append(int(i))
    rng = np.random.default_rng(SEED + 1000 + f)
    sel = []
    for idxs in groups.values():
        idxs = np.array(idxs)
        sel.append(rng.choice(idxs, size=min(per_gene_cap, len(idxs)), replace=False))
    sel = np.concatenate(sel)
    if len(sel) > n_cells:
        sel = rng.choice(sel, size=n_cells, replace=False)
    return np.sort(sel.astype(int))


def make_adata(a, sel):
    X = a[sel].X
    X = np.asarray(X.toarray() if hasattr(X, "toarray") else X, dtype=np.float32)
    obs = a.obs.iloc[sel].copy()
    obs["target"] = "K562"
    obs["plate"] = obs["gem_group"].astype(str).values
    adx = ad.AnnData(X=X, obs=obs)
    return adx


def train_base(a_f, fold):
    SCGEN.setup_anndata(a_f, labels_key="target", batch_key="plate")
    m = SCGEN(a_f, n_hidden=800, n_latent=100, n_layers=2, dropout_rate=0.2)
    ck = REPO / f"ckpt_fold{fold}.pt"
    if ck.exists():
        m.module.load_state_dict(torch.load(ck, map_location="cuda"))
        m.to_device("cuda")
        log(f"fold{fold}: reuse cached ckpt {ck.name}")
        return m, ck
    m.train(max_epochs=N_EPOCHS, batch_size=BATCH, accelerator="gpu", devices=1,
            check_val_every_n_epoch=5)
    m.to_device("cuda")
    torch.save(m.module.state_dict(), ck)
    return m, ck


def safe_finetune(mF, ckpt, adata, max_epochs=FINETUNE_EPOCHS):
    """自靶 fine-tune（官方 selfft 探针）+ NaN 早停（恢复 ckpt，留痕）。
    逐 epoch 单步 Lightning train（保持 scvi 1.4 官方数据/损失管线）。"""
    SCGEN.setup_anndata(adata, labels_key="target", batch_key="plate")
    for ep in range(max_epochs):
        mF.train(max_epochs=1, batch_size=64, accelerator="gpu", devices=1,
                 check_val_every_n_epoch=1)
        mF.to_device("cuda")
        with torch.no_grad():
            xt = torch.tensor(np.asarray(adata.X, dtype=np.float32), device="cuda")
            qm, qv, _ = mF.module.z_encoder(xt[:32])
            if not (torch.isfinite(qm).all() and torch.isfinite(qv).all()):
                log(f"  selfft ep{ep+1} NaN posterior -> restore ckpt + stop (留痕)")
                mF.module.load_state_dict(torch.load(ckpt, map_location="cuda"))
                mF.to_device("cuda")
                return
    mF.to_device("cuda")


def prior_pred(m, n_samples, seed):
    g = torch.Generator(device="cuda").manual_seed(seed)
    z = torch.randn(n_samples, 100, generator=g, device="cuda", dtype=torch.float32)
    with torch.no_grad():
        px = m.module.decoder(z)
    if not torch.isfinite(px).all():
        log(f"  prior_pred seed{seed}: NaN -> nan_to_num (留痕)")
        px = torch.nan_to_num(px, nan=0.0, posinf=0.0, neginf=0.0)
    return px.cpu().numpy().mean(0)


def main():
    t0 = time.time()
    bc.check_gpu_budget(4000)
    bc.append_ledger("51-scgen", "start",
                     "scGen(theislab/scgen@d79e1f04) 自训 5 折启动（12k cells/fold, 20ep, "
                     "n_hidden=800 n_latent=100, GPU lightning accelerator=gpu, seed11）；"
                     "官方逐靶 fine-tune=同靶泄漏→主数字 base-only，selfft 探针单列",
                     [str(REPO)])

    g2f = gene_folds()
    a = ad.read_h5ad(SCEL, backed="r")
    obs_gene = a.obs["gene"].astype(str).to_numpy()
    log(f"singlecell obs loaded: {a.shape}, uniq target genes {len(set(obs_gene.tolist()))}")

    k = bc.load_k562()
    dY, fold = k["dY"], k["fold"]
    per_fold, wall = {}, {}
    for f in range(5):
        t_f = time.time()
        bc.check_gpu_budget(4000)
        sel = pick_cells(g2f, f, obs_gene)
        a_f = make_adata(a, sel)
        m, ck = train_base(a_f, f)
        te_idx = np.where(fold == f)[0]
        pred = np.stack([prior_pred(m, N_PRIOR, SEED + 700 + int(i)) for i in te_idx], 0)
        mts = bc.zmetrics(pred, dY[te_idx])
        per_fold[str(f)] = mts
        wall[str(f)] = round(time.time() - t_f, 1)
        log(f"fold{f}: base {a_f.shape[0]} cells {ck.name}; zmetrics={mts} ({wall[str(f)]}s)")
    a.file.close()

    # fold0 base 重建（外部 + selfft 探针共用）
    sel0 = pick_cells(g2f, 0, obs_gene)
    a0 = ad.read_h5ad(SCEL, backed="r")
    ad0 = make_adata(a0, sel0)
    a0.file.close()
    SCGEN.setup_anndata(ad0, labels_key="target", batch_key="plate")
    mF = SCGEN(ad0, n_hidden=800, n_latent=100, n_layers=2, dropout_rate=0.2)
    mF.module.load_state_dict(torch.load(REPO / "ckpt_fold0.pt", map_location="cuda"))
    mF.to_device("cuda")

    # ---- official selfft 探针（fold0 base + 自靶 fine-tune，泄漏诊断）----
    te0 = np.where(fold == 0)[0]
    top_rows = np.argsort(-np.abs(dY[te0]).mean(1))[:FINETUNE_PROBE]
    probe_rows, probe_pred = te0[top_rows].tolist(), []
    base_sd = torch.load(REPO / "ckpt_fold0.pt", map_location="cuda")
    n_nan_fallback = 0
    for r in probe_rows:
        mF.module.load_state_dict(base_sd)
        tg = str(k["gene_of"][r])
        asel = ad.read_h5ad(SCEL, backed="r")
        idx_t = np.where(obs_gene == tg)[0]
        idx_t = np.random.default_rng(SEED).choice(idx_t, size=min(400, len(idx_t)),
                                                   replace=False)
        at = make_adata(asel, idx_t)
        asel.file.close()
        try:
            safe_finetune(mF, REPO / "ckpt_fold0.pt", at)
        except Exception as e:
            log(f"  selfft target {tg}: finetune error {type(e).__name__} -> "
                f"base fallback (留痕)")
            mF.module.load_state_dict(base_sd)
            mF.to_device("cuda")
            n_nan_fallback += 1
        x_t = torch.tensor(np.asarray(at.X, dtype=np.float32), device="cuda")
        ok = True
        with torch.no_grad():
            qm, qv, _ = mF.module.z_encoder(x_t)
            if not (torch.isfinite(qm).all() and torch.isfinite(qv).all()
                    and (qv > 0).all()):
                ok = False
        if ok:
            zs = qm + torch.randn_like(qm) * torch.sqrt(qv)
            with torch.no_grad():
                px = mF.module.decoder(zs)
            if torch.isfinite(px).all():
                probe_pred.append(px.cpu().numpy().mean(0))
            else:
                probe_pred.append(prior_pred(mF, N_FINE, SEED + 12000 + r))
                n_nan_fallback += 1
        else:
            probe_pred.append(prior_pred(mF, N_FINE, SEED + 12000 + r))
            n_nan_fallback += 1
        mF.module.load_state_dict(base_sd)
        mF.to_device("cuda")
    probe = bc.zmetrics(np.stack(probe_pred, 0), dY[probe_rows])
    log(f"official_selfft_probe({FINETUNE_PROBE} fold0 targets, "
        f"{n_nan_fallback} base-fallback): {probe}")

    # ---- 外部 Frangieh zero-shot（fold0 base）----
    pb = np.load("D:/CaliPert/embed/prepared/frangieh_pseudobulk_xsec.npz",
                 allow_pickle=True)
    genes_ext = [str(x) for x in pb["genes"]]
    perts = [str(x) for x in pb["group_syms"]]
    dY_ext = pb["dY"].astype(np.float32)
    bulk = ad.read_h5ad(
        "D:/CaliPert/data/replogle/K562_essential_normalized_bulk_01.h5ad", backed="r")
    uni_syms = [str(x) for x in bulk.var["gene_name"].values]
    bulk.file.close()
    ext_idx_of_uni = {g: i for i, g in enumerate(genes_ext)}
    uni2ext = np.array([ext_idx_of_uni.get(s, -1) for s in uni_syms])
    inter_uni = np.where(uni2ext >= 0)[0]
    inter_ext = uni2ext[inter_uni]
    log(f"frangieh common subspace: {len(inter_uni)} genes, targets {len(perts)}")

    pred_ext = np.stack([prior_pred(mF, N_FINE, SEED + 3000 + i) for i in range(len(perts))], 0)
    pred_common, lab_common = pred_ext[:, inter_uni], dY_ext[:, inter_ext]
    fr_flat_all = bc.external_common_eval(pred_common, lab_common, tag=" frangieh-all")
    rng4 = np.random.default_rng(SEED)
    perm4 = rng4.permutation(len(perts))
    ho = np.sort(perm4[int(len(perts) * 0.5):])
    fr_flat_ho = bc.external_common_eval(pred_common[ho], lab_common[ho],
                                         tag=" frangieh-ho50")
    frangieh_zs = {"flat": fr_flat_all, "all152_flat": fr_flat_all,
                   "heldout50pct_flat": fr_flat_ho, "n_targets": int(len(perts)),
                   "n_common_genes": int(len(inter_uni)), "optional_external": True}

    # ---- 外部 RPE1 zero-shot（fold0 base；36b 组切分 SEED 11）----
    j = np.load("D:/CaliPert/embed/prepared/joint_tensors.npz", allow_pickle=True)
    gene_of_r = [str(x) for x in j["gene_of_r"]]
    dY_r = j["dY_r"].astype(np.float32)
    ood_r = set(int(x) for x in np.asarray(j["ood_r"]).tolist())
    uniq_g = sorted(set(gene_of_r))
    perm = np.random.default_rng(SEED).permutation(len(uniq_g))
    te_genes = set(uniq_g[i] for i in perm[:int(len(uniq_g) * 0.4)])
    te_rows = [i for i in range(len(gene_of_r))
               if gene_of_r[i] in te_genes or i in ood_r]
    pred_r = np.stack([prior_pred(mF, N_FINE, SEED + 9000 + i) for i in te_rows], 0)
    rpe1_flat = bc.external_common_eval(pred_r, dY_r[te_rows], tag=" rpe1-te")
    rpe1_zs = {"flat": rpe1_flat, "n_te_rows": int(len(te_rows)),
               "n_te_genes": int(len(te_genes)), "n_genes": int(dY_r.shape[1]),
               "split": "36b group-split SEED=11 (40% genes + ood rows)",
               "optional_external": True}

    # ---- 汇总 json ----
    vals = [per_fold[str(i)] for i in range(5)]
    mean = {m_: round(float(np.mean([v[m_] for v in vals])), 4)
            for m_ in ("flat", "sig500", "topk")}
    out = bc.tool_result_schema("scgen", "self_trained_5fold")
    out["repo_url"] = "https://github.com/theislab/scgen"
    out["commit_sha"] = "d79e1f04233c30f9a4eb5b8d57718127909807d7"
    lp = REPO / "LICENSE"
    out["license"] = lp.read_text(encoding="utf-8", errors="ignore").splitlines()[0] \
        if lp.exists() else "unknown"
    out["input_features"] = ("K562_essential normalized single-cell (310,385 x 8563, "
                             "Replogle GWPS, per-condition cells, plate batch key); "
                             "scGen VAE n_hidden=800 n_latent=100 n_layers=2 dropout=0.2, "
                             "leak-free base trained on fold!=f cells (12k stratified "
                             "subsample, 20 epochs, GPU lightning accelerator=gpu); "
                             "zero-shot prediction = 512 prior samples (z~N(0,100)) -> "
                             "Poisson-mean per-gene expression, row-specific seeds")
    out["provenance"] = {
        "tool": "scGen (theislab/scgen, Boomsma et al. PLOS Comp Biol 2022)",
        "leader_slot": "scGen（GAN 自训）-> 实名 theislab/scgen 364★",
        "weights": "none public; self-trained on our K562 single-cell data",
        "download_date": "2026-11-23", "cloned_to": str(REPO),
        "scvi_tools": "1.4.2 (pip --target D:/CaliPert/baselines/_libs, no-deps)",
        "note": ("scGen official inference = per-target fine-tuning on observed cells of that "
                 "target; under 44b yardstick that is same-target leakage, so k562_5fold main "
                 "number is the leak-free base-only protocol; official selfft probe reported "
                 "separately (leak-flagged, diagnostic only)"),
    }
    out["official_selfft_probe"] = {**probe, "n_targets": FINETUNE_PROBE,
                                    "n_base_fallback": n_nan_fallback,
                                    "leak_flag": ("same-target fine-tune (scGen official), "
                                                  "diagnostic only, not in k562_5fold")}
    out["k562_5fold"] = {"per_fold": per_fold, "mean": mean,
                         "wall_s_per_fold": wall}
    out["frangieh_zs"] = frangieh_zs
    out["rpe1_zs"] = rpe1_zs
    ak, af, ar = mean["flat"], fr_flat_all, rpe1_flat
    out["beats_anchors"] = {
        "k562": ("win" if ak < 0.3772 else
                 f"FLAG lose: baseline scGen flat {ak} >= ours 0.3772"),
        "frangieh": ("win" if af < 0.7046 else
                     f"FLAG lose: baseline scGen flat {af} >= ours 0.7046/0.7342"),
        "rpe1": ("win" if ar < 0.7536 else
                 f"FLAG lose: baseline scGen flat {ar} >= ours 0.7536"),
    }
    out["wall_s"] = round(time.time() - t0, 1)
    out["log_path"] = str(HERE / "51_runs/scgen.log")
    bc.write_json(HERE / "51_scgen_results.json", out)
    bc.append_ledger("51-scgen", "done",
                    f"scGen 5 折 base-only {mean} + selfft_probe {probe}；Frangieh zs flat "
                    f"{fr_flat_all} (all) / {fr_flat_ho} (ho50)；RPE1 zs flat {rpe1_flat}；"
                    f"wall {out['wall_s']}s；json 51_scgen_results.json",
                    [str(HERE / "51_scgen_results.json"), str(HERE / "51_runs/scgen.log")])
    log(f"SCGEN DONE wall {out['wall_s']}s mean={mean}")


if __name__ == "__main__":
    raise SystemExit(main())
