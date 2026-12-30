# -*- coding: utf-8 -*-
"""CaliPert release staging 装配脚本（只读源文件，仅写 staging 目录）。

- 源根: C:\\Users\\TS\\WorkBuddy\\2026-11-19-calipert\\
- 目标: ...\\github_release\\CaliPert-release\\
- 全部复制使用 shutil.copy2（保留元数据，只读源）。
- 红线: 不复制 .npz/.pt/.pkl/.dat；不复制 51b_baseline_comparison.json /
  51c_baseline_comparison.json；.pdf 仅允许 supplementary/ 下的 supplementary.pdf；
  不进入 51b_preds/、51_runs/、_v9/、figures/output/、manuscript 其他文件。
"""
import fnmatch
import json
import os
import re
import shutil
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SRC = Path(r"C:\Users\TS\WorkBuddy\2026-11-19-calipert")
STAGE = Path(r"C:\Users\TS\WorkBuddy\2026-11-19-calipert\github_release\CaliPert-release")

BANNED_EXT = {".npz", ".pt", ".pkl", ".dat"}
BANNED_BASENAMES = {"51b_baseline_comparison.json", "51c_baseline_comparison.json"}
BANNED_DIRNAMES = {"51b_preds", "51_runs", "_v9"}
PDF_ALLOWED = ("supplementary.pdf",)  # 且目标路径必须位于 supplementary/ 下

E71_EXT = [  # external_rounds/_e71 明确清单（31 个）
    "e1_scores.json", "e2_scores.json", "n_figEXT.json", "l_inner_e1.json",
    "l_inner_e2.json", "j_inner_e1.json", "l_weights.json", "j_weights.json",
    "l_eval_F_e2.json", "l_eval_T_e2.json", "l_eval_F_e1.json", "k_eval_e2.json",
    "k_eval_e1.json", "m_eval_T10_e2.json", "m_u5_sel_e2.json", "k_inner_e1.json",
    "k_inner_e2.json", "p1_e1.json", "p1_e2.json", "e1_e2_p1_context.json",
    "h_grid.json", "h_branches.json", "i_components.json", "i_m1.json",
    "g_e1_innercv.json", "calitrust_e1_cv.json", "calitrust_e2_cv.json",
    "e1_ours_cv.json", "e2_ours_cv.json", "e2_ours_chosen.json", "probe_C.json",
]

E71_GATE = [  # data_gate/_e71
    "e3_scan_state.md", "n_gate_281048.json", "n_cand_detail.json",
    "n_cand_list.txt", "n_b2_candidates.json", "n_es_sum.json", "n_ledger.md",
    "n86_final_report.md", "n_data_final_report.md",
]

PREREG_PREFIXES = ("72_", "73_", "74_", "75_", "79_", "80_", "82_", "84_",
                   "85_", "86_", "86A_")  # 86A_prereg_ruling.md 按 86 系 prereg 收入

plan = []      # (src_abs, cat, rel, note)
missing = []   # (cat, rel, reason)
rejected = []  # (cat, rel, reason)
seen = set()


def guard(cat: str, rel: str):
    """红线守卫：返回 None 表示放行，否则返回拒绝原因。"""
    ext = os.path.splitext(rel)[1].lower()
    if ext in BANNED_EXT:
        return "红线扩展名 " + ext
    if os.path.basename(rel).lower() in BANNED_BASENAMES:
        return "红线文件名（禁止进仓库）"
    parts = Path(cat + "/" + rel).parts
    if any(p in BANNED_DIRNAMES for p in parts):
        return "红线目录（51b_preds/51_runs/_v9）"
    if ext == ".pdf" and os.path.basename(rel).lower() not in PDF_ALLOWED:
        return "非 supplementary.pdf 的 pdf"
    if ext == ".pdf" and not cat.startswith("supplementary"):
        return "pdf 未位于 supplementary/ 下"
    if SRC / rel == STAGE or str((SRC / rel).resolve()).startswith(str(STAGE.resolve())):
        return "源指向 staging 内部"
    return None


def add_exact(cat: str, rel: str, note: str = ""):
    key = (cat, rel)
    if key in seen:
        return
    why = guard(cat, rel)
    if why:
        rejected.append((cat, rel, why))
        return
    src = SRC / rel
    if src.is_file():
        plan.append((src, cat, rel, note))
        seen.add(key)
    else:
        missing.append((cat, rel, "源文件不存在"))


def add_glob(cat: str, folder: str, pattern: str, note: str = "",
             ext_allow=None, ext_deny=()):
    d = SRC / folder
    if not d.is_dir():
        missing.append((cat, folder + "/" + pattern, "目录不存在"))
        return
    for name in sorted(os.listdir(d)):
        p = d / name
        if not p.is_file() or not fnmatch.fnmatch(name, pattern):
            continue
        low = name.lower()
        if ext_allow and not low.endswith(tuple(ext_allow)):
            continue
        if low.endswith(tuple(ext_deny)):
            continue
        add_exact(cat, folder + "/" + name, note)


def add_dir_all(cat: str, folder: str, note: str = ""):
    """目录全部（仅顶层文件）。"""
    add_glob(cat, folder, "*", note)


# ---------------- 1. ablation ----------------
C = "intermediate_results/ablation"
add_exact(C, "44_ablation_results.json")
add_glob(C, "44_ablation_arms", "*.json", "44_ablation_arms 全部 arm 结果")

# ---------------- 2. external_rounds ----------------
C = "intermediate_results/external_rounds"
for rel in [
    "71_external_results.json", "71_external_verdict.md", "71_external_fairwin_prereg.md",
    "72_calitrust_results.json", "72_calitrust_verdict.md",
    "72_calitrust_diagnosis.json", "73_calitrust_diagnosis.json",
    "74_calibranch_results.json", "74_calibranch_verdict.md",
    "79_calipert_v7_results.json", "79_calipert_v7_verdict.md",  # 79 verdict 为对称补充
    "80_calipert_v8_results.json", "80_calipert_v8_verdict.md",
    "82_calipert_v9_results.json", "82_calipert_v9_verdict.md",
    "84_calipert_v10_results.json", "84_calipert_v10_verdict.md",
    "85_dataspec_hardgates.md", "86_data_gate_v1.md", "86_data_hardgate.md",
]:
    add_exact(C, rel)
for name in E71_EXT:
    add_exact(C, "_e71/" + name, "_e71 中间量")
for name in sorted(os.listdir(SRC)):  # 根目录其余 prereg
    if name.endswith(".md") and "prereg" in name and name.startswith(PREREG_PREFIXES):
        add_exact(C, name, "根目录 prereg 文件")

# ---------------- 3. interpretability ----------------
C = "intermediate_results/interpretability"
for rel in ["45_interpret_results.json", "45b_route_enrich.json",
            "45c_numeric_layer.json", "_e71/n_interpret.json"]:
    add_exact(C, rel)

# ---------------- 4. mining ----------------
C = "intermediate_results/mining"
for rel in ["49_mine2_results.json", "49a_*.json", "49b_*.json", "49c_*.json",
            "49d_*.json", "49e_*.json", "50_cfcc_verdict.json"]:
    if "*" in rel:
        add_glob(C, ".", rel)
    else:
        add_exact(C, rel)
for name in ["n_mineA.json", "n_mineA2.json", "n_mineB.json", "n_mineB2.json"]:
    add_exact(C, "_e71/" + name, "_e71 mining 中间量")

# ---------------- 5. baselines ----------------
C = "intermediate_results/baselines"
add_glob(C, ".", "51_classical_*_results.json")
add_glob(C, ".", "51_geneformer*")
add_glob(C, ".", "51_scdiffu*")
add_glob(C, ".", "51_scgen*")
add_glob(C, ".", "51b_classical_*_results.json")
add_glob(C, ".", "51b_scgen*")
add_glob(C, ".", "51b_scdiffu*")
add_exact(C, "51b_scgenept/gene_ids.json")  # 目录不存在 -> 记失败
add_glob(C, ".", "51b_el_perturb*", ext_allow=(".json", ".md"))  # pt/pkl 不要
add_glob(C, ".", "51b_forest*")
add_glob(C, ".", "51b_reference*")
for rel in ["51b_exec_spec.md", "51b_report.md", "51b_section4_draft.md"]:
    add_exact(C, rel)

# ---------------- 6. audits ----------------
C = "intermediate_results/audits"
add_dir_all(C, "51b_aar", "51b_aar 目录全部文件")
for rel in ["52_decomp_results.json", "53_null_battery.json",
            "54_trainmean_baseline.json", "55_ruler_matrix.json",
            "55b_master_patch_rows.json", "56_topk_kmulti.json",
            "58_tie_sensitivity.json", "58_metric_family.json"]:
    add_exact(C, rel)
for rel in ["team_stat_audit.md", "team_claim_audit.md", "team_fused_audit.md",
            "team_null_and_ruler_results.md"]:
    add_exact(C, rel)
add_glob(C, ".", "team_audit_*.md")

# ---------------- 7. data_gate ----------------
C = "intermediate_results/data_gate"
for name in E71_GATE:
    add_exact(C, "_e71/" + name, "_e71 data gate")

# ---------------- 8. features_meta ----------------
C = "intermediate_results/features_meta"
for rel in ["06_pathway_feats_meta.json", "05_eb_shrink_meta.json",
            "11_fdr_labels_meta.json", "preprocess_meta.json",
            "_xsec/targets_ext.txt", "_xsec/targets_ext_map.tsv",
            "_e71/sym2ensg.json"]:
    add_exact(C, rel)
add_dir_all(C, "_e71/supp_materials", "supp_materials 目录全部")

# ---------------- 9. supplementary ----------------
C = "supplementary"
for rel in ["manuscript_bioengineering/supplementary.pdf",
            "manuscript_bioengineering/supplementary.tex"]:
    add_exact(C, rel)

# ---------------- 执行复制 ----------------
copied, failed = [], list(missing) + [(c, r, w) for (c, r, w) in rejected]
for src, cat, rel, note in plan:
    dst = STAGE / cat / rel
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)  # 只读源，写目标
        copied.append({"cat": cat, "rel": rel, "src": str(src),
                       "size": src.stat().st_size, "note": note})
    except Exception as e:  # noqa: BLE001
        failed.append((cat, rel, "复制失败: " + repr(e)))

# ---------------- 校验 ----------------
banned_hits, pdf_hits, dir_hits, namestring_hits, content_hits = [], [], [], [], []
per_dir = {}
total, n_files = 0, 0
for root, dirs, files in os.walk(STAGE):
    dirs[:] = [d for d in dirs if d not in BANNED_DIRNAMES]
    for f in files:
        p = Path(root) / f
        rel = p.relative_to(STAGE).as_posix()
        sz = p.stat().st_size
        total += sz
        n_files += 1
        top = rel.split("/", 1)[0]
        sub = "/".join(rel.split("/")[:2]) if "/" in rel else top
        per_dir[sub] = per_dir.get(sub, [0, 0])
        per_dir[sub][0] += 1
        per_dir[sub][1] += sz
        ext = p.suffix.lower()
        if ext in BANNED_EXT:
            banned_hits.append(rel)
        if ext == ".pdf" and not (rel.startswith("supplementary/")
                                  and f.lower() in PDF_ALLOWED):
            pdf_hits.append(rel)
        low = f.lower()
        if "51b_baseline_comparison" in low or "51c_baseline_comparison" in low:
            namestring_hits.append(rel)
        if ext in (".json", ".md", ".txt", ".tsv", ".csv", ".tex", ".py"):
            blob = p.read_bytes()
            for needle in (b"51b_baseline_comparison", b"51c_baseline_comparison"):
                if needle in blob:
                    content_hits.append((rel, needle.decode()))
                    break

# ---------------- 报告 ----------------
def mb(n):
    return round(n / (1024 * 1024), 2)


print("=" * 72)
print("CaliPert staging 装配报告")
print("=" * 72)
print("源根:   %s" % SRC)
print("目标:   %s" % STAGE)
print()
print("[复制统计] 计划 %d 项 | 成功 %d | 失败/拒绝 %d"
      % (len(plan), len(copied), len(failed)))
print()
print("--- 失败/拒绝清单 ---")
if not failed:
    print("(无)")
for cat, rel, why in failed:
    print("  [%s] %s  原因: %s" % (cat, rel, why))
print()
print("--- 按类别成功数 ---")
cat_cnt = {}
for item in copied:
    cat_cnt[item["cat"]] = cat_cnt.get(item["cat"], 0) + 1
for cat in sorted(cat_cnt):
    print("  %-42s %d" % (cat, cat_cnt[cat]))
print()
print("--- staging 统计 (os.walk) ---")
print("  文件总数: %d   总大小: %.2f MB" % (n_files, mb(total)))
for sub in sorted(per_dir):
    c, s = per_dir[sub]
    print("  %-52s %4d 个  %8.2f MB" % (sub, c, mb(s)))
print()
print("--- 红线校验 ---")
print("  .npz/.pt/.pkl/.dat 文件: %s" % (banned_hits or "无 (通过)"))
print("  越界 .pdf: %s" % (pdf_hits or "无 (通过)"))
print("  红线目录(51b_preds/51_runs/_v9): %s" % (dir_hits or "无 (通过)"))
print("  文件名含 51b/51c_baseline_comparison: %s" % (namestring_hits or "无 (通过)"))
if content_hits:
    print("  [提示] 正文引用字符串的文件（审计报告引用对比表，文件本身未复制）:")
    for rel, needle in content_hits:
        print("    - %s (引用 %s)" % (rel, needle))
else:
    print("  正文引用: 无")
print()
py_files = [x["rel"] for x in copied if x["rel"].lower().endswith(".py")]
if py_files:
    print("[清单说明] 按通配前缀一并复制的 .py 脚本（如不需要可删除）:")
    for r in py_files:
        print("    - " + r)
print("=" * 72)

manifest = {
    "source_root": str(SRC), "stage_root": str(STAGE),
    "planned": len(plan), "copied": len(copied), "failed": len(failed),
    "failed_detail": [{"cat": c, "rel": r, "reason": w} for c, r, w in failed],
    "files": copied,
    "verify": {
        "banned_ext_hits": banned_hits, "bad_pdf_hits": pdf_hits,
        "banned_dir_hits": dir_hits, "banned_namestring_hits": namestring_hits,
        "content_reference_hits": [{"file": a, "needle": b} for a, b in content_hits],
        "total_files": n_files, "total_bytes": total,
    },
}
(STAGE / "_build" / "copy_manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
print("清单已写入: %s" % (STAGE / "_build" / "copy_manifest.json"))
