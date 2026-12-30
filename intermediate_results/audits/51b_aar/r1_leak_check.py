# -*- coding: utf-8 -*-
"""CaliPert 51b_aar R1 协议泄漏审计 — L1 同靶跨折检查（计数证据）.

工单指令：用 load_k562 的 fold 数组对 gene_of 做同靶跨折检查，输出计数证据。
执行介质：CPU（集合计数，无数值重算/无 GPU 通路——numpy set 操作无 GPU 等价物），
逐条台账留痕（PUA 纪律：CPU 仅限无 GPU 通路）。
不调用任何指标函数、不写 51b_preds、不改锚点。
"""
import importlib.util
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))


def main():
    bc = importlib.util.spec_from_file_location("bc", str(HERE / "51_baseline_common.py"))
    bcmod = importlib.util.module_from_spec(bc)
    bc.loader.exec_module(bcmod)

    out = {}
    # ---- L1 官方 5 折同靶跨折泄漏复验 ----
    d = bcmod.load_k562()
    fold, gene_of = d["fold"], d["gene_of"]
    n_rows = int(len(gene_of))
    from collections import Counter
    uniq_counts = dict(Counter(gene_of))
    cross = {}
    for f in range(5):
        te = np.where(fold == f)[0]
        tr = np.where(fold != f)[0]
        te_genes = set(gene_of[i] for i in te)
        tr_genes = set(gene_of[i] for i in tr)
        cross[str(f)] = {
            "n_te_rows": int(len(te)),
            "n_tr_rows": int(len(tr)),
            "n_te_genes": int(len(te_genes)),
            "leak_cross_targets": sorted(te_genes & tr_genes),
            "leak_cross_count": int(len(te_genes & tr_genes)),
        }
    folds_of = {}
    for i, g in enumerate(gene_of):
        folds_of.setdefault(g, set()).add(int(fold[i]))
    multi_fold_targets = sorted(g for g, fs in folds_of.items() if len(fs) > 1)
    leak_total = sum(cross[str(f)]["leak_cross_count"] for f in range(5))
    out["leak_check"] = {
        "n_rows": n_rows,
        "n_unique_targets": int(len(uniq_counts)),
        "targets_split_across_folds": multi_fold_targets,
        "per_fold": cross,
        "leak_cross_total": leak_total,
        "verdict_leak": "LEAKAGE=0" if leak_total == 0 else "LEAKAGE>0",
    }
    # k562_splits 官方函数交叉验证
    sp = bcmod.k562_splits(d)
    agrees = all(len(sp[int(f)]["leak_cross"]) == cross[str(f)]["leak_cross_count"]
                 for f in range(5))
    out["leak_check"]["k562_splits_crosscheck"] = {
        "official_leak_cross": {str(k): v["leak_cross"] for k, v in sp.items()},
        "agrees": bool(agrees),
    }
    # 台账留痕（CPU 集合计数例外）
    bcmod.append_ledger("51b-aar-R1-leakcheck", "done",
        "AAR R1 L1 同靶跨折检查：n_rows=%d, n_unique_targets=%d, 每折 leak_cross 计数=%s, "
        "verdict=%s；CPU 集合计数（无 GPU 通路：numpy set 操作无 GPU 等价物，无数值重算），台账留痕"
        % (n_rows, out["leak_check"]["n_unique_targets"],
           out["leak_check"]["per_fold"] and [cross[str(f)]["leak_cross_count"] for f in range(5)],
           out["leak_check"]["verdict_leak"]),
        ["51b_aar/r1_leak_check.py", "51b_aar/r1_leak_check.json"])
    (HERE / "51b_aar" / "r1_leak_check.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("per-fold leak_cross counts:",
          [cross[str(f)]["leak_cross_count"] for f in range(5)])
    print(out["leak_check"]["verdict_leak"],
          "| targets_split_across_folds:", len(multi_fold_targets))
    print("n_rows", n_rows, "n_unique_targets", out["leak_check"]["n_unique_targets"],
          "| k562_splits agrees:", out["leak_check"]["k562_splits_crosscheck"]["agrees"])


if __name__ == "__main__":
    main()
