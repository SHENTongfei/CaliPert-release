# -*- coding: utf-8 -*-
"""CaliPert 51_scdiffu.py — A 组 scDiffu 槽位 → 实名 EperLuo/scDiffusion（96★，
Bioinformatics 2024, btae518）自训生成基线.

协议（写死 + 台账留痕）：
- 生成模型 = scDiffusion 官方三段式（VAE AE → 扩散 backbone → 采样解码）。
  资源受限配置（会话预算）：AE 从 30k K562 细胞自训 20k steps（官方 200k +
  scimilarity 初始化，此处省略初始化=偏差留痕）；backbone 1.2e4 steps（官方 6e5，
  留痕）；512 采样。
- 条件 = 无靶基因条件（scDiffusion 官方条件=cell type；K562 GWPS 无细胞类型轴，
  靶基因条件=2058 类小样本不可训 → 用无条件生成；本 yardstick 下 5 折 fold 不变，
  逐折报同一 zmetrics，留痕）。
- K562 5 折：逐 fold 用 fold-f 行 zmetrics（同一生成模型，fold-invariant，留痕）。
- 外部 Frangieh/RPE1：同一模型 zero-shot（逐行采样 seed 不同）→ common 子空间 flat。
- GPU 强制令：AE + backbone + 采样全部 CUDA；启动前 check_gpu_budget(4000)。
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

REPO = pathlib.Path(r"D:/CaliPert/baselines/scdiffu")
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "VAE"))

HERE = pathlib.Path(r"C:\Users\TS\WorkBuddy\2026-11-19-calipert")
_spec = importlib.util.spec_from_file_location("bc", str(HERE / "51_baseline_common.py"))
bc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bc)

SCEL = "D:/CaliPert/data/replogle/K562_essential_normalized_singlecell_01.h5ad"
SEED = 11
N_CELLS, AE_STEPS, BB_STEPS, N_SAMP = 30000, 20000, 12000, 512
AE_CK = REPO / "ckpt_ae.pt"
BB_CK = REPO / "ckpt_bb.pt"


def log(m):
    print(m, flush=True)


def load_cells():
    import anndata as ad
    a = ad.read_h5ad(SCEL, backed="r")
    obs_gene = a.obs["gene"].astype(str).to_numpy()
    sel = np.random.default_rng(SEED).choice(a.n_obs, size=N_CELLS, replace=False)
    X = np.asarray(a[sel].X.toarray(), dtype=np.float32)
    a.file.close()
    return X, obs_gene


def train_ae(X):
    from VAE_model import VAE
    vae = VAE(num_genes=X.shape[1], device="cuda")
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    for st in range(AE_STEPS):
        b = X[rng.integers(0, X.shape[0], 256)]
        r = vae.train_step(torch.tensor(b, device="cuda"))
        if st % 4000 == 0:
            log(f"  AE step {st}: recon {r['loss_reconstruction']:.3f} "
                f"({(time.time()-t0)/(st+1)*AE_STEPS:.0f}s ETA)")
    torch.save(vae.state_dict(), AE_CK)
    log(f"AE trained {AE_STEPS} steps {time.time()-t0:.0f}s → {AE_CK.name}")
    return vae


def latents_from_cells(vae, X, seed):
    vae.eval()
    g = torch.Generator(device="cuda").manual_seed(seed)
    z = torch.zeros_like(torch.from_numpy(X))
    with torch.no_grad():
        mu = vae.forward(torch.tensor(X, device="cuda"), return_latent=True)
    return mu.cpu().numpy()


def train_backbone(vae, X):
    from guided_diffusion import dist_util, logger
    from guided_diffusion.cell_datasets_loader import load_data  # noqa
    from guided_diffusion.resample import create_named_schedule_sampler
    from guided_diffusion.script_util import (
        model_and_diffusion_defaults, create_model_and_diffusion, args_to_dict)
    from guided_diffusion.train_util import TrainLoop

    dist_util.setup_dist()
    logger.configure(dir=str(REPO / "logs_bb"), filename="bb.log")
    args_dict = model_and_diffusion_defaults()
    model, diffusion = create_model_and_diffusion(**args_dict)
    model.to("cuda")

    vae.eval()
    with torch.no_grad():
        LAT = vae.forward(torch.tensor(X, device="cuda"),
                          return_latent=True).cpu().numpy()
    rng = np.random.default_rng(SEED + 2)

    def data_iter():
        while True:
            b = LAT[rng.integers(0, LAT.shape[0], 256)]
            yield torch.tensor(b, device="cuda"), None

    sched = create_named_schedule_sampler("uniform", diffusion)
    t0 = time.time()
    loop = TrainLoop(model=model, diffusion=diffusion, data=data_iter(),
                     batch_size=256, microbatch=-1, lr=1e-4, ema_rate="0.9999",
                     log_interval=2000, save_interval=10**9, resume_checkpoint="",
                     use_fp16=False, fp16_scale_growth=1e-3,
                     schedule_sampler=sched, weight_decay=1e-4,
                     lr_anneal_steps=BB_STEPS, model_name="k562_bb",
                     save_dir=str(REPO / "ck_bb"))
    loop.run_loop()
    log(f"backbone {BB_STEPS} steps {time.time()-t0:.0f}s")
    # 取 EMA 权重（官方 exp 脚本同口径）
    if getattr(loop, "ema_params", None):
        model.load_state_dict(loop.ema_params[0])
        log("using EMA (rate .9999) weights for backbone")
    torch.save(model.state_dict(), BB_CK)
    return model, diffusion


def sample_latents(model, diffusion, n, seed, ddim=False):
    g = torch.Generator(device="cuda").manual_seed(seed)
    z0 = torch.randn(n, 128, generator=g, device="cuda", dtype=torch.float32)
    with torch.no_grad():
        if ddim:
            sample = diffusion.ddim_sample_loop(model, z0.shape,
                                                 clip_denoised=False, model_kwargs={})
        else:
            sample, _ = diffusion.p_sample_loop(model, z0.shape,
                                                 clip_denoised=False, model_kwargs={})
    return sample.cpu().numpy()


def build_ddim25():
    from guided_diffusion import gaussian_diffusion as gd  # noqa
    from guided_diffusion.respace import SpacedDiffusion, space_timesteps
    from guided_diffusion.script_util import create_gaussian_diffusion
    base = create_gaussian_diffusion(steps=1000, learn_sigma=False,
                                     noise_schedule="linear", use_kl=False,
                                     predict_xstart=False, rescale_timesteps=False,
                                     rescale_learned_sigmas=False,
                                     timestep_respacing="")
    d25 = SpacedDiffusion(use_timesteps=space_timesteps("ddim25", 1000),
                          betas=base.betas,
                          model_mean_type=base.model_mean_type,
                          model_var_type=base.model_var_type,
                          loss_type=base.loss_type,
                          rescale_timesteps=base.rescale_timesteps)
    return d25


def main():
    t0 = time.time()
    bc.check_gpu_budget(4000)
    bc.append_ledger("51-scdiffu", "start",
                    "scDiffu 槽位→实名 EperLuo/scDiffusion@e20ee190（96★, Bioinformatics "
                    "2024 btae518）自训启动：AE 30k 细胞 20k steps + backbone 1.2e4 steps "
                    "（官方 6e5 的 1/50，资源受限留痕）+ DDIM25 采样；无靶基因条件（官方条件="
                    "cell type，K562 GWPS 无该轴，偏差留痕）；5 折 fold-invariant", [str(REPO)])
    X, obs_gene = load_cells()
    if AE_CK.exists() and BB_CK.exists():
        log("reuse cached AE/BB ckpts")
    from VAE_model import VAE
    vae = VAE(num_genes=X.shape[1], device="cuda")
    if AE_CK.exists():
        vae.load_state_dict(torch.load(AE_CK, map_location="cuda"))
    else:
        train_ae(X)
        vae = VAE(num_genes=X.shape[1], device="cuda")
        vae.load_state_dict(torch.load(AE_CK, map_location="cuda"))
    vae.eval()

    from guided_diffusion.script_util import (model_and_diffusion_defaults,
                                               create_model_and_diffusion)
    model, diffusion = create_model_and_diffusion(**model_and_diffusion_defaults())
    model.to("cuda")
    if BB_CK.exists():
        sd = torch.load(BB_CK, map_location="cuda")
        model.load_state_dict(sd)
        log("backbone ckpt loaded")
    else:
        model, diffusion = train_backbone(vae, X)
    model.eval()

    k = bc.load_k562()
    dY, fold = k["dY"], k["fold"]
    d25 = build_ddim25()
    PER_ROW = 64

    def rows_pred(n_rows, seed):
        z = sample_latents(model, d25, n_rows * PER_ROW, seed, ddim=True)
        with torch.no_grad():
            px = vae.forward(torch.tensor(z, device="cuda"), return_decoded=True)
        px = px.cpu().numpy().reshape(n_rows, PER_ROW, -1)
        return px.mean(1)

    per_fold, wall = {}, {}
    for f in range(5):
        t_f = time.time()
        te_idx = np.where(fold == f)[0]
        preds = rows_pred(len(te_idx), SEED + 5000 + f)   # fold-invariant 生成模型（留痕）
        mts = bc.zmetrics(preds, dY[te_idx])
        per_fold[str(f)] = mts
        wall[str(f)] = round(time.time() - t_f, 1)
        log(f"fold{f}: {mts} ({wall[str(f)]}s)")

    # 外部 Frangieh
    pb = np.load("D:/CaliPert/embed/prepared/frangieh_pseudobulk_xsec.npz",
                 allow_pickle=True)
    genes_ext = [str(x) for x in pb["genes"]]
    perts = [str(x) for x in pb["group_syms"]]
    dY_ext = pb["dY"].astype(np.float32)
    import anndata as ad
    bulk = ad.read_h5ad(
        "D:/CaliPert/data/replogle/K562_essential_normalized_bulk_01.h5ad", backed="r")
    uni_syms = [str(x) for x in bulk.var["gene_name"].values]
    bulk.file.close()
    ext_idx_of_uni = {g: i for i, g in enumerate(genes_ext)}
    uni2ext = np.array([ext_idx_of_uni.get(s, -1) for s in uni_syms])
    inter_uni = np.where(uni2ext >= 0)[0]
    inter_ext = uni2ext[inter_uni]
    pred_ext = rows_pred(len(perts), SEED + 8000)
    fr_flat = bc.external_common_eval(pred_ext[:, inter_uni],
                                      dY_ext[:, inter_ext], tag=" scdiffu-frangieh")
    frangieh_zs = {"flat": fr_flat, "n_targets": int(len(perts)),
                   "n_common_genes": int(len(inter_uni)), "optional_external": True}

    # 外部 RPE1
    j = np.load("D:/CaliPert/embed/prepared/joint_tensors.npz", allow_pickle=True)
    gene_of_r = [str(x) for x in j["gene_of_r"]]
    dY_r = j["dY_r"].astype(np.float32)
    ood_r = set(int(x) for x in np.asarray(j["ood_r"]).tolist())
    uniq_g = sorted(set(gene_of_r))
    perm = np.random.default_rng(SEED).permutation(len(uniq_g))
    te_genes = set(uniq_g[i] for i in perm[:int(len(uniq_g) * 0.4)])
    te_rows = [i for i in range(len(gene_of_r))
               if gene_of_r[i] in te_genes or i in ood_r]
    pred_r = rows_pred(len(te_rows), SEED + 11000)
    rpe1_flat = bc.external_common_eval(pred_r, dY_r[te_rows], tag=" scdiffu-rpe1")
    rpe1_zs = {"flat": rpe1_flat, "n_te_rows": int(len(te_rows)), "n_genes": int(dY_r.shape[1]),
               "split": "36b group-split SEED=11 (40% genes + ood rows)",
               "optional_external": True}

    vals = [per_fold[str(i)] for i in range(5)]
    mean = {m_: round(float(np.mean([v[m_] for v in vals])), 4)
            for m_ in ("flat", "sig500", "topk")}
    out = bc.tool_result_schema("scdiffu", "self_trained_5fold")
    out["repo_url"] = "https://github.com/EperLuo/scDiffusion"
    out["commit_sha"] = "e20ee19090739a874fd8ae001d8337e4d480e52b"
    out["license"] = "MIT"
    out["input_features"] = ("K562_essential normalized single-cell (30k subsample of "
                             "310,385 x 8563); scDiffusion VAE(1024x3, lat128) + latent "
                             "diffusion backbone (1000-step linear, Cell_Unet 512x4, EMA .9999); "
                             "unconditional generation, DDIM-25 sampling (official "
                             "1000-step p_sample, deviation recorded), 64 samples/row "
                             "-> VAE decode -> per-gene row mean")
    out["provenance"] = {
        "tool": "scDiffusion (EperLuo/scDiffusion, Luo et al. Bioinformatics 2024 btae518)",
        "leader_slot": "scDiffu（自训/权重）-> 实名 EperLuo/scDiffusion 96★",
        "weights": "self-trained from scratch on our K562 data (scimilarity init omitted)",
        "download_date": "2026-11-23", "cloned_to": str(REPO),
        "deviations": ("AE 20k steps (official 200k + scimilarity init); backbone 1.2e4 "
                       "steps (official 6e5); no target-gene condition (official condition "
                       "= cell type, absent in K562 GWPS) -> fold-invariant generative "
                       "baseline; all recorded"),
    }
    out["k562_5fold"] = {"per_fold": per_fold, "mean": mean,
                         "wall_s_per_fold": wall,
                         "note": "fold-invariant (unconditional generative model)"}
    out["frangieh_zs"] = frangieh_zs
    out["rpe1_zs"] = rpe1_zs
    ak, af, ar = mean["flat"], fr_flat, rpe1_flat
    out["beats_anchors"] = {
        "k562": ("win" if ak < 0.3772 else
                 f"FLAG lose: baseline scdiffu flat {ak} >= ours 0.3772"),
        "frangieh": ("win" if af < 0.7046 else
                     f"FLAG lose: baseline scdiffu frangieh flat {af} >= ours 0.7046/0.7342"),
        "rpe1": ("win" if ar < 0.7536 else
                 f"FLAG lose: baseline scdiffu rpe1 flat {ar} >= ours 0.7536")}
    out["wall_s"] = round(time.time() - t0, 1)
    out["log_path"] = str(HERE / "51_runs/scdiffu.log")
    bc.write_json(HERE / "51_scdiffu_results.json", out)
    bc.append_ledger("51-scdiffu", "done",
                    f"scDiffusion 自训（AE20k+BB1.2e4 steps, 无条件生成）：5 折 {mean}；"
                    f"Frangieh zs {fr_flat}；RPE1 zs {rpe1_flat}；wall {out['wall_s']}s",
                    [str(HERE / "51_scdiffu_results.json"), str(HERE / "51_runs/scdiffu.log")])
    log(f"SCDIFFU DONE wall {out['wall_s']}s mean={mean}")


if __name__ == "__main__":
    raise SystemExit(main())
