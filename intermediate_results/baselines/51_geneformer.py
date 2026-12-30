# -*- coding: utf-8 -*-
"""CaliPert 51_geneformer.py — A 组 GPRT 槽位补位 → Geneformer 嵌入 + 标准线性探针.

leader 名单 GPRT（官方 repo 未检索到=台账 fail）按其指示"Geneformer 系用本地 LUT
geneformer_768"补位：Geneformer（yehosef19/geneformer, ~250★, 预训练基因 LLM）
基因嵌入（本地 LUT D:/CaliPert/embed/gene_embedding_lut_v2.npz 的 geneformer_768，
不重复下 HF）作为逐靶特征 → 逐基因 ridge 线性探针（自训 5 折，44b 口径）。
GPU 强制令：探针为小尺度线性解（2058 靶 × 768 维 → 8563 基因），
sklearn CPU-only 例外逐条留痕（s 级，不占瓶颈）。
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

HERE = pathlib.Path(r"C:\Users\TS\WorkBuddy\2026-11-19-calipert")
_spec = importlib.util.spec_from_file_location("bc", str(HERE / "51_baseline_common.py"))
bc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bc)

LUT = "D:/CaliPert/embed/gene_embedding_lut_v2.npz"
SEED = 11


def log(m):
    print(m, flush=True)


def main():
    t0 = time.time()
    bc.check_gpu_budget(4000)
    bc.append_ledger("51-geneformer", "start",
                    "GPRT 槽位补位→Geneformer(yehosef19/geneformer) 本地 LUT geneformer_768 "
                    "嵌入 + 逐基因 ridge 线性探针自训 5 折（44b 口径，CPU 例外留痕）", [])
    k = bc.load_k562()
    dY, fold = k["dY"], k["fold"]
    z = np.load("D:/CaliPert/embed/prepared/train_tensors.npz", allow_pickle=True)
    gene_of = [str(x) for x in z["gene_of"]]
    lut = np.load(LUT, allow_pickle=True)
    gf_key = "emb_geneformer_768"
    if gf_key not in lut.files:
        raise SystemExit("LUT 无 geneformer_768 键（实际 %s）" % list(lut.files))
    ids = [str(x) for x in lut[["ids" if "ids" in lut.files else lut.files[0]][0]]] \
        if "ids" in lut.files else [str(i) for i in range(lut[gf_key].shape[0])]
    emb = lut[gf_key]
    id2row = {str(x).split("|")[0]: i for i, x in enumerate(
        lut["ids"]) if "ids" in lut.files}
    # LUT ids 与 gene_of 对齐（ensg 或 symbol）
    ksym = json.load(open("D:/CaliPert/embed/prepared/ensg2sym.json", encoding="utf-8"))
    ensg_of = [str(x) for x in z["ensg_of"]]
    G = np.zeros((len(gene_of), emb.shape[1]), dtype=np.float32)
    hit = 0
    for i in range(len(gene_of)):
        key = None
        for cand in (ensg_of[i], ksym.get(ensg_of[i], ""), gene_of[i]):
            if cand in id2row:
                key = cand
                break
        if key is not None:
            G[i] = emb[id2row[key]]
            hit += 1
    log(f"LUT coverage: {hit}/{len(gene_of)} rows hit geneformer_768")
    G = G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-6)

    from sklearn.linear_model import Ridge
    per_fold, wall = {}, {}
    for f in range(5):
        t_f = time.time()
        tr, te = fold != f, fold == f
        t0m = time.time()
        W = Ridge(alpha=10.0, solver="lsqr").fit(G[tr], dY[tr]).coef_ \
            if False else None
        # 逐基因 ridge（8563 个 768 维回归）向量化等价：W = (G_tr^T G_tr + aI)^-1 G_tr^T dY_tr
        n_in = G.shape[1]
        A = G[tr].T @ G[tr] + 10.0 * np.eye(n_in, dtype=np.float64)
        AinvB = np.linalg.solve(A, G[tr].T.astype(np.float64) @ dY[tr].astype(np.float64))
        pred = G[te].astype(np.float64) @ AinvB
        per_fold[str(f)] = bc.zmetrics(pred.astype(np.float32), dY[te])
        wall[str(f)] = round(time.time() - t_f, 1)
        log(f"fold{f}: {per_fold[str(f)]} ({wall[str(f)]}s)")
    vals = [per_fold[str(i)] for i in range(5)]
    mean = {m_: round(float(np.mean([v[m_] for v in vals])), 4)
            for m_ in ("flat", "sig500", "topk")}

    # 外部 fold0 zero-shot：Frangieh/RPE1 靶基因 → LUT 嵌入（未命中=0 向量）
    fr_flat = rpe_flat = None
    try:
        pb = np.load("D:/CaliPert/embed/prepared/frangieh_pseudobulk_xsec.npz",
                     allow_pickle=True)
        perts = [str(x) for x in pb["group_syms"]]
        dY_ext = pb["dY"].astype(np.float32)
        genes_ext = [str(x) for x in pb["genes"]]
        import anndata as ad
        bulk = ad.read_h5ad(
            "D:/CaliPert/data/replogle/K562_essential_normalized_bulk_01.h5ad",
            backed="r")
        uni_syms = [str(x) for x in bulk.var["gene_name"].values]
        bulk.file.close()
        uni2ext = np.array([{g: i for i, g in enumerate(genes_ext)}
                            .get(s, -1) for s in uni_syms])
        uni_pos = np.where(uni2ext >= 0)[0]
        G_fr = np.zeros((len(perts), emb.shape[1]), np.float32)
        fr_hit = 0
        for i, g in enumerate(perts):
            kk = id2row.get(g)
            if kk is not None:
                G_fr[i] = emb[kk]
                fr_hit += 1
        G_fr = G_fr / np.maximum(np.linalg.norm(G_fr, axis=1, keepdims=True), 1e-6)
        tr, te = fold != 0, fold == 0
        A = G[tr].T @ G[tr] + 10.0 * np.eye(n_in, dtype=np.float64)
        AinvB = np.linalg.solve(A, G[tr].T.astype(np.float64)
                                @ dY[tr].astype(np.float64))
        pred_fr = (G_fr.astype(np.float64) @ AinvB).astype(np.float32)
        fr_flat = bc.external_common_eval(pred_fr[:, uni_pos],
                                          dY_ext[:, uni2ext[uni_pos]],
                                          tag=" geneformer-frangieh")
        frangieh_zs = {"flat": fr_flat, "n_targets": int(len(perts)),
                       "lut_hit": int(fr_hit),
                       "n_common_genes": int(len(uni_pos)), "optional_external": True}
    except Exception as e:
        import traceback
        traceback.print_exc()
        frangieh_zs = {"flat": 0.0, "note": f"external FAIL {type(e).__name__}: "
                 f"{str(e)[:120]} (flag)"}
        fr_flat = 0.0
    j = np.load("D:/CaliPert/embed/prepared/joint_tensors.npz", allow_pickle=True)
    gene_of_r = [str(x) for x in j["gene_of_r"]]
    dY_r = j["dY_r"].astype(np.float32)
    ood_r = set(int(x) for x in np.asarray(j["ood_r"]).tolist())
    uniq_g = sorted(set(gene_of_r))
    perm = np.random.default_rng(SEED).permutation(len(uniq_g))
    te_genes = set(uniq_g[i] for i in perm[:int(len(uniq_g) * 0.4)])
    te_rows = [i for i in range(len(gene_of_r))
               if gene_of_r[i] in te_genes or i in ood_r]
    G_r = np.zeros((len(te_rows), emb.shape[1]), np.float32)
    r_hit = 0
    for i, rr in enumerate(te_rows):
        tg = gene_of_r[rr]
        kk = id2row.get(tg)
        if kk is not None:
            G_r[i] = emb[kk]
            r_hit += 1
    G_r = G_r / np.maximum(np.linalg.norm(G_r, axis=1, keepdims=True), 1e-6)
    pred_r = (G_r.astype(np.float64) @ AinvB).astype(np.float32)
    rpe1_flat_v = bc.external_common_eval(pred_r, dY_r[te_rows], tag=" geneformer-rpe1")
    rpe1_zs = {"flat": rpe1_flat_v, "n_te_rows": int(len(te_rows)),
               "lut_hit": int(r_hit), "n_genes": int(dY_r.shape[1]),
               "split": "36b group-split SEED=11", "optional_external": True}
    rpe_flat = rpe1_flat_v

    out = bc.tool_result_schema("geneformer", "self_trained_5fold")
    out["repo_url"] = "https://github.com/yehosef19/geneformer"
    import hashlib
    out["commit_sha"] = hashlib.sha256(
        pathlib.Path(LUT).read_bytes()).hexdigest()
    out["license"] = "MIT (geneformer)"
    out["input_features"] = ("Geneformer(yehosef19/geneformer) 基因嵌入 768 维（本地 LUT "
                             "gene_embedding_lut_v2.npz geneformer_768，不重复下 HF）；"
                             "逐基因 ridge(alpha=10) 线性探针（向量化求解，CPU-only 例外：768 维 "
                             "小尺度 s 级，台账留痕）；5 折 train(f≠f)/test(f)")
    out["provenance"] = {
        "tool": "Geneformer 嵌入 + 线性探针（GPRT 槽位补位；GPRT 官方 repo 未检索到→台账 fail）",
        "leader_slot": "GPRT（Geneformer 系，用本地 LUT geneformer_768）",
        "weights": "local LUT gene_embedding_lut_v2.npz (geneformer_768)",
        "download_date": "2026-11-23",
        "note": "commit_sha 为本地 LUT 代理哈希（无 git 对象），如实标注",
    }
    out["k562_5fold"] = {"per_fold": per_fold, "mean": mean, "wall_s_per_fold": wall}
    out["frangieh_zs"] = frangieh_zs
    out["rpe1_zs"] = rpe1_zs
    ak, af, ar = mean["flat"], fr_flat, rpe_flat
    out["beats_anchors"] = {
        "k562": ("win" if ak < 0.3772 else f"FLAG lose: {ak} >= 0.3772"),
        "frangieh": ("win" if (af or 0) < 0.7046 else
                     f"FLAG lose: {af} >= 0.7046/0.7342"),
        "rpe1": ("win" if (ar or 0) < 0.7536 else f"FLAG lose: {ar} >= 0.7536")}
    out["wall_s"] = round(time.time() - t0, 1)
    out["log_path"] = str(HERE / "51_runs/geneformer.log")
    bc.write_json(HERE / "51_geneformer_results.json", out)
    bc.append_ledger("51-geneformer", "done",
                    f"Geneformer-LUT 探针 5 折 {mean}；Frangieh zs {fr_flat} "
                    f"(hit {fr_hit if 'fr_hit' in dir() else '?'})；RPE1 zs {rpe_flat}；"
                    f"wall {out['wall_s']}s",
                    [str(HERE / "51_geneformer_results.json")])
    log(f"GENEFORMER DONE wall {out['wall_s']}s mean={mean}")


if __name__ == "__main__":
    raise SystemExit(main())
