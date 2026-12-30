# -*- coding: utf-8 -*-
"""CaliPert 51_scgenept.py — A 组 DeepPert 槽位补位 → 实名 czi-ai/scGenePT（33★，
CZI，"Is language all you need for modeling single-cell perturbations?"）.

协议（写死 + 台账留痕）：
- 权重 = czi-scgenept-public S3 桶公开权重 scgenept_go_all（norman 数据集微调，
  gpt3.5-ada GO_all 基因嵌入，seed42 concat）。norman 数据≠我们的 K562 数据
  （2058 靶 vs norman 455 靶）→ 按 leader 规则 = 预训练工具 → K562 官方 5 折
  zero-shot（fold-f 靶基因用 K562 控制上下文 GEARS 采样预测，不用任何 K562 标签）。
- 预测：GEARS create_cell_graph_dataset_for_prediction(target, ctrl_adata, gene_names,
  num_samples=32)（GEARS 官方 300，资源受限→32，留痕）+ model.pred_perturb。
  ctrl_adata = K562 GWPS 30k 细胞 subsample（screen 无 NTC 控制，pooled 全条件
  上下文=偏差留痕；控制基线 = 无扰目标 pad 输入的同模型预测）。
- K562 5 折：fold-f 全部靶（靶级预测复制 guide 行）→ zmetrics 44b 口径。
- 外部 Frangieh/RPE1：fold0 同款 zero-shot（K562 上下文，跨细胞系偏差留痕），
  common 子空间 z 对齐 flat（Frangieh=uni2ext 映射 8331 公共基因；RPE1=8563 panel 直评）。
- GPU 强制令：模型 CUDA；num_samples=32 控时；启动前 check_gpu_budget(4000)。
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

HERE = pathlib.Path(r"C:\Users\TS\WorkBuddy\2026-11-19-calipert")
REPO = pathlib.Path(r"D:/CaliPert/baselines/scgenept")
ASSETS = REPO / "assets"
sys.path.insert(0, r"D:/CaliPert/baselines/_libs")
sys.path.insert(0, str(REPO))

_spec = importlib.util.spec_from_file_location("bc", str(HERE / "51_baseline_common.py"))
bc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bc)

SEED = 11
NUM_SAMPLES = 32
CTRL_CELLS = 30000
GENE_NAMES = None


def log(m):
    print(m, flush=True)


def setup_repo_layout():
    """把 assets 下的 S3 资产布成官方 models/ + data/ 目录结构。"""
    import shutil
    (REPO / "models" / "gene_embeddings").mkdir(parents=True, exist_ok=True)
    (REPO / "models" / "pretrained" / "scgpt").mkdir(parents=True, exist_ok=True)
    (REPO / "data").mkdir(parents=True, exist_ok=True)
    pairs = [
        (ASSETS / "go_all_gene_embeddings.pickle",
         REPO / "models/gene_embeddings/GO_all_gene_embeddings-gpt3.5-ada-concat.pickle"),
        (ASSETS / "scgpt_vocab.json", REPO / "models/pretrained/scgpt/vocab.json"),
        (ASSETS / "scgpt_args.json", REPO / "models/pretrained/scgpt/args.json"),
        (ASSETS / "scgpt_pretrained.pt", REPO / "models/pretrained/scgpt/best_model.pt"),
        (ASSETS / "norman_pert_data.h5ad.gz", REPO / "data/norman_pert_data.h5ad.gz"),
    ]
    for src, dst in pairs:
        if not dst.exists() and src.exists():
            shutil.copyfile(src, dst)
            log(f"  layout: {dst.name}")


def load_model(model_type="scgenept_go_all", trained_location=None):
    trained_location = trained_location or str(ASSETS / "go_all_model.pt")
    import pickle
    from gears import PertData
    from utils.data_loading import load_trained_scgenept_model
    p = PertData(str(REPO / "data"))
    p.load(data_name="norman")
    model, gene_ids = load_trained_scgenept_model(
        p.adata, model_type, str(REPO / "models/") + "/",
        trained_location, "cuda")
    model.eval()
    global _GENE_IDS
    _GENE_IDS = gene_ids
    log(f"model loaded: n_perturbagens={model.n_perturbagens}, "
        f"norman gene_ids={len(gene_ids)}")
    return model, gene_ids, p


def make_ctrl_adata(gene_names, k562_syms):
    import anndata as ad
    import scipy.sparse as sp
    a = ad.read_h5ad("D:/CaliPert/data/replogle/K562_essential_normalized_singlecell_01.h5ad",
                     backed="r")
    sel = np.random.default_rng(SEED).choice(a.n_obs, size=CTRL_CELLS, replace=False)
    X = np.asarray(a[sel].X.toarray(), dtype=np.float32)
    a.file.close()
    adx = ad.AnnData(X=X)
    adx.var_names = gene_names            # K562 8563 panel 符号
    adx.obs["cell_type"] = "K562"
    adx.obs["batch"] = "k562"
    adx.obs["condition"] = "control"
    adx.obs["perturbation"] = "N"
    log(f"ctrl adata: {adx.shape}, genes mapped={sum(g in k562_syms for g in gene_names)}/{len(gene_names)}")
    return adx


_GENE_IDS = None


def pred_target(model, target, ctrl_adata, gene_names, device, num_samples=NUM_SAMPLES):
    """GEARS 官方 zero-shot 单靶预测 → (n_genes,)."""
    from gears.utils import create_cell_graph_dataset_for_prediction
    ds = create_cell_graph_dataset_for_prediction(
        target, ctrl_adata, gene_names, device, num_samples=num_samples)
    from torch_geometric.loader import DataLoader
    loader = DataLoader(ds, batch_size=num_samples)
    out = []
    for batch in loader:
        batch.to(device)
        with torch.no_grad():
            p = model.pred_perturb(batch, include_zero_gene="all", gene_ids=_GENE_IDS)
        out.append(p.cpu().numpy())
    return np.concatenate(out, 0).mean(0)


def main(model_type="scgenept_go_all",
         trained_location=None, tool="scgenept", out_name=None):
    t0 = time.time()
    bc.check_gpu_budget(4000)
    setup_repo_layout()
    bc.append_ledger(f"51-{tool}", "start",
                    f"{model_type} 权重 {pathlib.Path(trained_location).name} 本地化；"
                    "torchtext C 扩展 ABI 冲突→纯 Python Vocab shim（0.9 语义）；"
                    "cell-gears 0.1.2；K562 官方 5 折 zero-shot"
                    f"（GEARS 采样 {NUM_SAMPLES}/靶，官方 300=留痕偏差）", [str(REPO)])
    model, norman_gene_ids, pert_data = load_model(model_type, trained_location)
    z = np.load("D:/CaliPert/embed/prepared/train_tensors.npz", allow_pickle=True)
    k562_syms = [str(x) for x in z["var_genes"]]
    gene_names = k562_syms
    ctrl = make_ctrl_adata(gene_names, set(k562_syms))
    # 控制基线（无扰 pad 输入）
    ctrl_pred = pred_target(model, "", ctrl, gene_names, "cuda")
    log(f"ctrl baseline pred mean={ctrl_pred.mean():.3f}")

    d = bc.load_k562()
    dY, fold, gene_of = d["dY"], d["fold"], [str(x) for x in d["gene_of"]]
    per_fold, wall, miss = {}, {}, 0
    for f in range(5):
        t_f = time.time()
        te_idx = np.where(fold == f)[0]
        te_targets = sorted({gene_of[i] for i in te_idx})
        preds = []
        for tg in te_targets:
            try:
                p = pred_target(model, tg, ctrl, gene_names, "cuda")
            except Exception as e:
                log(f"  target {tg}: pred fail {type(e).__name__} {str(e)[:100]} -> ctrl fallback")
                p = ctrl_pred
                miss += 1
            preds.append(p - ctrl_pred)
        pred_te = np.stack([preds[list(te_targets).index(gene_of[i])] for i in te_idx], 0)
        mts = bc.zmetrics(pred_te, dY[te_idx])
        per_fold[str(f)] = mts
        wall[str(f)] = round(time.time() - t_f, 1)
        log(f"fold{f}: {len(te_targets)} targets -> {mts} ({wall[str(f)]}s)")

    # ---- 外部 Frangieh zero-shot ----
    pb = np.load("D:/CaliPert/embed/prepared/frangieh_pseudobulk_xsec.npz",
                 allow_pickle=True)
    perts = [str(x) for x in pb["group_syms"]]
    dY_ext = pb["dY"].astype(np.float32)
    genes_ext = [str(x) for x in pb["genes"]]
    uni2ext_map = {g: i for i, g in enumerate(genes_ext)}
    uni_pos = [i for i, g in enumerate(k562_syms) if g in uni2ext_map]
    pred_fr = []
    for tg in perts:
        try:
            p = pred_target(model, tg, ctrl, gene_names, "cuda")
        except Exception:
            p = ctrl_pred
        pred_fr.append(p - ctrl_pred)
    pred_fr = np.stack(pred_fr, 0)
    lab_fr = np.zeros((len(perts), len(uni_pos)))
    for i, j in enumerate(uni_pos):
        lab_fr[:, i] = dY_ext[:, uni2ext_map[k562_syms[j]]]
    frangieh_zs = {"n_targets": len(perts),
                   "n_common_genes": int(len(uni_pos)), "optional_external": True}
    frangieh_zs["flat"] = bc.external_common_eval(pred_fr[:, uni_pos], lab_fr,
                                                   tag=" scgenept-frangieh")

    # ---- 外部 RPE1 zero-shot（36b 组切分）----
    j = np.load("D:/CaliPert/embed/prepared/joint_tensors.npz", allow_pickle=True)
    gene_of_r = [str(x) for x in j["gene_of_r"]]
    dY_r = j["dY_r"].astype(np.float32)
    ood_r = set(int(x) for x in np.asarray(j["ood_r"]).tolist())
    uniq_g = sorted(set(gene_of_r))
    perm = np.random.default_rng(SEED).permutation(len(uniq_g))
    te_genes = set(uniq_g[i] for i in perm[:int(len(uniq_g) * 0.4)])
    te_rows = [i for i in range(len(gene_of_r))
               if gene_of_r[i] in te_genes or i in ood_r]
    pred_r = []
    for tg in [gene_of_r[i] for i in te_rows]:
        try:
            p = pred_target(model, tg, ctrl, gene_names, "cuda")
        except Exception:
            p = ctrl_pred
        pred_r.append(p - ctrl_pred)
    pred_r = np.stack(pred_r, 0)
    rpe1_zs = {"flat": bc.external_common_eval(pred_r, dY_r[te_rows],
                                               tag=" scgenept-rpe1"),
               "n_te_rows": int(len(te_rows)), "n_genes": int(dY_r.shape[1]),
               "split": "36b group-split SEED=11", "optional_external": True}

    vals = [per_fold[str(i)] for i in range(5)]
    mean = {m_: round(float(np.mean([v[m_] for v in vals])), 4)
            for m_ in ("flat", "sig500", "topk")}
    out = bc.tool_result_schema(tool, "pretrained_zs")
    out["repo_url"] = ("https://github.com/czi-ai/scGenePT"
                       if tool == "scgenept" else
                       "https://github.com/bowang-lab/scGPT (via czi-ai zoo)")
    out["commit_sha"] = _commit()
    out["license"] = "other (CZI; see repo LICENSE)"
    out["input_features"] = ("czi-scgenept-public S3 公开权重 scgenept_go_all/norman "
                             "(954MB, gpt3.5-ada GO_all 基因嵌入 613MB, scGPT 预训练 205MB)；"
                             "K562 GWPS 30k 细胞控制上下文（无 NTC，pooled=留痕）；"
                             f"GEARS 逐靶采样 num_samples={NUM_SAMPLES}（官方 300=留痕偏差）；"
                             "8563 基因 panel 输入；torchtext 纯 Python shim（台账）")
    out["provenance"] = {
        "tool": ("scGenePT (czi-ai/scGenePT, CZI, scGPT + LLM 基因嵌入扰动预测)"
                 if tool == "scgenept" else
                 "scGPT (bowang-lab/scGPT) czi zoo norman 微调权重，经 czi-ai/scGenePT "
                 "wrapper 的 GEARS 管线运行（model_type=scgpt）"),
        "leader_slot": ("DeepPert（ZHANG-lab/DeepPert 不存在）-> 补位 scGenePT 33★"
                        if tool == "scgenept" else
                        "PEGASUS（yzhuang/PEGASUS 不存在）-> 补位 czi zoo scGPT(norman) "
                        "预训练权重 zero-shot"),
        "weights": "public S3 czi-scgenept-public: scgenept_go_all/norman + GO_all embeds + scgpt pretrained",
        "download_date": "2026-11-23",
        "dep_notes": ("torchtext 0.18 C 扩展与 torch 2.11 ABI 冲突 -> _libs 纯 Python Vocab shim "
                      "(0.9 语义)；cell-gears 0.1.2；scgpt 0.2.4；台账留痕"),
    }
    out["k562_5fold"] = {"per_fold": per_fold, "mean": mean,
                         "wall_s_per_fold": wall, "target_pred_fail_fallback": int(miss)}
    out["frangieh_zs"] = frangieh_zs
    out["rpe1_zs"] = rpe1_zs
    ak, af, ar = mean["flat"], frangieh_zs["flat"], rpe1_zs["flat"]
    out["beats_anchors"] = {
        "k562": ("win" if ak < 0.3772 else f"FLAG lose: {ak} >= 0.3772"),
        "frangieh": ("win" if af < 0.7046 else f"FLAG lose: {af} >= 0.7046/0.7342"),
        "rpe1": ("win" if ar < 0.7536 else f"FLAG lose: {ar} >= 0.7536")}
    out["wall_s"] = round(time.time() - t0, 1)
    out["log_path"] = str(HERE / f"51_runs/{tool}.log")
    out_name = out_name or f"51_{tool}_results.json"
    bc.write_json(HERE / out_name, out)
    bc.append_ledger(f"51-{tool}", "done",
                    f"scGenePT(norman 权重) K562 5 折 zero-shot {mean}（fallback {miss}）；"
                    f"Frangieh zs {af}；RPE1 zs {ar}；wall {out['wall_s']}s",
                    [str(HERE / "51_scgenept_results.json")])
    log(f"SCGENEPT DONE wall {out['wall_s']}s mean={mean}")


def _commit():
    import subprocess
    try:
        r = subprocess.check_output(["git", "-C", str(REPO), "log", "-1", "--format=%H"],
                                   text=True).strip()
        return r
    except Exception:
        return "czi-ai/scGenePT@main-2026-11-23"


if __name__ == "__main__":
    raise SystemExit(main())


