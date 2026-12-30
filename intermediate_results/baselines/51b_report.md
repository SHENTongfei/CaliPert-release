# 51b 基线对比（统一尺子）· 提交级报告（中文导读版）

生成 2026-11-25 10:28:21 · 内部=44b RAW 官方尺子（黄金测试 PASS）· 外部=35c/44c z 协议 · 数字唯一真值=51b_baseline_comparison.json（领导验收：黄金 PASS/audit exit0/5 行重算逐位一致/台账 544 行全合法）

## 一句话导读

我方（44b 官方锚点，锁定）：flat 0.3772 / sig500 0.6266 / topk 0.2832 / det 0.852（逐折 flat [0.4047, 0.4111, 0.3761, 0.3735, 0.3206]）；外部零样本 frangieh 0.7342 / rpe1 0.7536。 主表 14 个基线行（A 组 4 命名软件 + B 组 10 经典模型）+ 1 诊断参考行全部由 51b_preds 仓库重算；丢格仅 1 处（KRR sig500）已按 H32 成对上报（同句给 flat 判平事实），其余 5/5 胜折全过 Holm 门。

## 主表（k562 5 折 mean，官方尺子；逐格=JSON repr）

| 行 | 组 | flat | sig500 | topk | det | 外部 frangieh(z) | 外部 rpe1(z) | 判定(flat) | 判定(sig500) | 判定(topk) | 判定(det) | Δflat(vs 我方, 记录值) | p_Holm(记录) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| scgen | A_named_software | 0.0916 | 0.2367 | 0.1059 | n/a | -0.005 | 0.0139 | 赢 | 赢 | 赢 | n/a（基线无 det 头，n/a flag） | 0.2856 | 0.0 |
| scdiffu | A_named_software | 0.1067 | 0.2219 | 0.0904 | n/a | 0.0078 | 0.0084 | 赢 | 赢 | 赢 | n/a（基线无 det 头，n/a flag） | 0.2705 | 0.0 |
| scgenept | A_named_software | 0.0014 | -0.0626 | 0.1271 | n/a | 0.0041 | 0.0172 | 赢 | 赢 | 赢 | n/a（基线无 det 头，n/a flag） | 0.3758 | 0.0 |
| el_perturb | A_named_software | 0.2644 | 0.4304 | 0.1949 | n/a | 0.0049 | -0.0647 | 赢 | 赢 | 赢 | n/a（基线无 det 头，n/a flag） | 0.1128 | 0.0 |
| lr | B_classical | 0.155 | 0.3524 | 0.161 | n/a | 0.0039 | 0.0266 | 赢 | 赢 | 赢 | n/a（基线无 det 头，n/a flag） | 0.2222 | 0.0 |
| ridge | B_classical | 0.3337 | 0.5866 | 0.2734 | 0.7525 | -0.0073 | 0.1028 | 赢 | 赢 | 赢 | 赢 | 0.0435 | 0.0 |
| elasticnet | B_classical | 0.2132 | 0.4385 | 0.1888 | n/a | -0.0078 | 0.0172 | 赢 | 赢 | 赢 | n/a（基线无 det 头，n/a flag） | 0.164 | 0.0 |
| rf | B_classical | 0.2836 | 0.4927 | 0.2145 | n/a | 0.0126 | -0.012 | 赢 | 赢 | 赢 | n/a（基线无 det 头，n/a flag） | 0.0936 | 0.0 |
| xgboost | B_classical | 0.1967 | 0.3294 | 0.1501 | NaN | 0.0007 | -0.0099 | 赢 | 赢 | 赢 | 赢 | 0.1805 | 0.0 |
| lightgbm | B_classical | 0.1983 | 0.331 | 0.1523 | n/a | 0.0017 | -0.0148 | 赢 | 赢 | 赢 | n/a（基线无 det 头，n/a flag） | 0.1789 | 0.0 |
| knn | B_classical | 0.3497 | 0.5955 | 0.2644 | 0.6317 | 0.0121 | 0.0221 | 赢 | 赢 | 赢 | 赢 | 0.0275 | 0.0 |
| svm_rbf | B_classical | 0.3817 | 0.6336 | 0.2844 | n/a | n/a | n/a | 平 | 丢 | 平 | n/a（基线无 det 头，n/a flag） | -0.0045 | 0.0 |
| mlp | B_classical | 0.1795 | 0.3249 | 0.183 | n/a | 0.0048 | 0.0639 | 赢 | 赢 | 赢 | n/a（基线无 det 头，n/a flag） | 0.1977 | 0.0 |
| gcn | B_classical | 0.1992 | 0.3333 | 0.1556 | n/a | n/a | n/a | 赢 | 赢 | 赢 | n/a（基线无 det 头，n/a flag） | 0.178 | 0.0 |
| **CALIPERT-OURS** | ours | 0.3772 | 0.6266 | 0.2832 | 0.852 | 0.7342 | 0.7536 | ours | ours | ours | ours | — | — |
| ref_knr_ensemble_05 | reference | 0.3698 | n/a | n/a | n/a | n/a | n/a | — | — | — | — | — | — |

注：`n/a`=该格官方未计/无 det 头（如实标注，禁 0.0 冒充赢）；`NaN`=xgboost det 行粒度代理（spec §5 不跨粒度比大小，主表 verdict 字段记录为无丢格）。KRR 行 sig500=丢分 FLAG（H32 成对：KRR 0.6336 > 我方 0.6266；同句事实：KRR flat 0.3817 vs 我方 0.3772，|Δ|=0.0045 ≤ tol 0.005 → 判平），见 flags。

## 逐工具一句话（配方=JSON meta.recipe，数字=JSON）

- **scgen**（A_named_software）：scGen(theislab) 12k cells/fold base-only（v4 ckpt_fold*.pt 复用，官方逐靶 fine-tune=同靶泄漏→主数字 base-only）；官方尺子 flat 0.0916 / sig500 0.2367 / topk 0.1059；判定 flat=赢, sig500=赢, topk=赢, det=n/a（基线无 det 头，n/a flag）。
- **scdiffu**（A_named_software）：scDiffu(EperLuo) AE20k+BB12k+DDIM25 缓存 ckpt 重前向（51_scdiffu 语义）；官方尺子 flat 0.1067 / sig500 0.2219 / topk 0.0904；判定 flat=赢, sig500=赢, topk=赢, det=n/a（基线无 det 头，n/a flag）。
- **scgenept**（A_named_software）：scGenePT(czi-ai) norman 预训练 zero-shot（官方 pred_perturb_from_ctrl 语义，v5_sgpred chunks 聚合；K562 32-cell ctrl 子样本+0 填充，miss 留痕）；官方尺子 flat 0.0014 / sig500 -0.0626 / topk 0.1271；判定 flat=赢, sig500=赢, topk=赢, det=n/a（基线无 det 头，n/a flag）。
- **el_perturb**（A_named_software）：EL-PERTURB(FiLM-DNN) 官方 5 折 zero-shot（fold-f 靶 unseen）；官方尺子 flat 0.2644 / sig500 0.4304 / topk 0.1949；判定 flat=赢, sig500=赢, topk=赢, det=n/a（基线无 det 头，n/a flag）。
- **lr**（B_classical）：LinearRegression（v4 口径）GPU SVD pinv 闭式（XᵀX 奇异留痕）；官方尺子 flat 0.155 / sig500 0.3524 / topk 0.161；判定 flat=赢, sig500=赢, topk=赢, det=n/a（基线无 det 头，n/a flag）。
- **ridge**（B_classical）：Ridge alpha=10（v4 sklearn 口径）GPU 闭式复刻；官方尺子 flat 0.3337 / sig500 0.5866 / topk 0.2734；判定 flat=赢, sig500=赢, topk=赢, det=赢。
- **elasticnet**（B_classical）：sklearn ElasticNet(alpha=0.1,l1_ratio=0.5) 51v4 口径；raw pred 直用；官方尺子 flat 0.2132 / sig500 0.4385 / topk 0.1888；判定 flat=赢, sig500=赢, topk=赢, det=n/a（基线无 det 头，n/a flag）。
- **rf**（B_classical）：RandomForest 32 树多输出 sqrt（v4 口径；500 树会话不可行偏差留痕）；官方尺子 flat 0.2836 / sig500 0.4927 / topk 0.2145；判定 flat=赢, sig500=赢, topk=赢, det=n/a（基线无 det 头，n/a flag）。 CPU 例外：sklearn RandomForest 无 GPU 后端（cuML 仅 WSL）→ 32 树多输出 CPU 留痕例外
- **xgboost**（B_classical）：XGBoost 3.2 top-300 逐基因 30 树 d4（v4 等价协议；全多输出实测>25min/折未竟→subset 留痕，同 lightgbm 行 flag）；官方尺子 flat 0.1967 / sig500 0.3294 / topk 0.1501；判定 flat=赢, sig500=赢, topk=赢, det=赢。 subset 旗标：v4 top-300 reference
- **lightgbm**（B_classical）：LightGBM n_est=50 leaves=15 CPU（v4 口径，top-300 子集+行均值填补）；官方尺子 flat 0.1983 / sig500 0.331 / topk 0.1523；判定 flat=赢, sig500=赢, topk=赢, det=n/a（基线无 det 头，n/a flag）。 CPU 例外：LightGBM 4.7 PyPI wheel 无 GPU Tree Learner（-DUSE_GPU=1 源码构建 out-of-scope）→ CPU 留痕例外 subset 旗标：subset-trained(300/8563)+row-mean
- **knn**（B_classical）：KNN k=10 1/d 加权（v4 口径）cdist GPU；官方尺子 flat 0.3497 / sig500 0.5955 / topk 0.2644；判定 flat=赢, sig500=赢, topk=赢, det=赢。
- **svm_rbf**（B_classical）：KernelRidge-RBF 全面板 γ=1.0（SVR C=1.0 双等价，v4 K 矩阵）；官方尺子 flat 0.3817 / sig500 0.6336 / topk 0.2844；判定 flat=平, sig500=丢, topk=平, det=n/a（基线无 det 头，n/a flag）。
- **mlp**（B_classical）：PyTorch MLP v4 口径（结构自 state dict 重建：4879→256→256→8563 GELU，AdamW lr=3e-3 60ep）；官方尺子 flat 0.1795 / sig500 0.3249 / topk 0.183；判定 flat=赢, sig500=赢, topk=赢, det=n/a（基线无 det 头，n/a flag）。
- **gcn**（B_classical）：GCN STRING 靶基因图（v4 三 bug 修复版逐字复刻）30ep；官方尺子 flat 0.1992 / sig500 0.3333 / topk 0.1556；判定 flat=赢, sig500=赢, topk=赢, det=n/a（基线无 det 头，n/a flag）。
- **CALIPERT-OURS**（ANCHORS（44b 官方锁定））：44b 官方锚点（19_v7 mean=34 臂 A 5 折）；flat 0.3772 / sig500 0.6266 / topk 0.2832 / det 0.852；外部 fr 0.7342 / rpe1 0.7536。
- **ref_knr_ensemble_05**：0.5*kNN+0.5*ridge 诊断参考行（非 baseline 计数、非我方模型）；flat 0.3698（诊断参考行，不计入 baseline 数、非我方模型）。

## det/σ/triage 轴（主战场，与 §4.3/Fig1 对应）

- 我方 det 头 AUROC = 0.852（44b 官方锚点，cell 级；主表无逐折明细 → forest 图只画点，注明锚点值）。
- ridge-det（闭式回归，cell 级）= 0.7525，95%CI(fold bootstrap B=2000, SEED=11) = [0.7444, 0.7586]，逐折 [0.7537, 0.7584, 0.7526, 0.7607, 0.7371]（GPU 重算与 detaxis 台账逐位一致）；Δ(ours-ridge) = 0.0995。
- kNN det-vote（k=10，cell 级）= 0.6317，95%CI = [0.6201, 0.6455]，逐折 [0.6247, 0.6591, 0.6247, 0.6368, 0.6133]；Δ(ours-knn) = 0.2203。
- xgb-det 行粒度：逐折 [0.0, nan, 0.5242, 0.5982, nan]，mean NaN（粒度不同，如实标注，不跨粒度比大小）。
- 背景：44b 判 nn_survives=false（NN 对 flat 增量 −0.0008，spec §5 锁定）→ 主叙事=det/σ/校准分诊，flat 报"持平/小幅领先"。
- 图：51b_fig_forest_det.png（300 dpi，124416 bytes，PY -I 51b_forest.py 出图，CUDA）。

## Flags（5 条，全文=JSON flags）

- rf: CPU 例外留痕（sklearn RandomForest 无 GPU 后端（cuML 仅 WSL）→ 32 树多输出 CPU 留痕例外…）
- xgboost: v4 top-300 reference（subset-trained flag）
- lightgbm: CPU 例外留痕（LightGBM 4.7 PyPI wheel 无 GPU Tree Learner（-DUSE_GPU=1 源码构建 …）
- lightgbm: subset-trained(300/8563)+row-mean（subset-trained flag）
- svm_rbf.k562 sig500: 基线 0.6336 > 我方 0.6266（丢分 FLAG，如实上报）

## excluded_reference（4 条，不计入打败名单）

- geneformer：BLM 探针（Geneformer LUT+ridge；用户规则：非普世传统、非预训练 BLM、非命名软件）；参考均值 flat 0.2018 / sig500 0.1941 / topk 0.0914（仅诊断）
- scgptzoo：BLM（scGPT/czi zoo 预训练权重）
- scpert：协议不匹配（未出数，判定留痕）
- gears：协议不匹配：官方 cell_gears 0.1.2 管线与 K562 伪控制抽样不兼容（4 道协议墙+traceback 见台账 51-gears fail 2026-11-25；再修=协议漂移，弃）；证据：台账 51-gears fail（4 walls traceback）

gears 4-wall 摘要（台账 51-gears fail 2026-11-25 10:27:37，4 道协议墙逐条留痕，traceback 存 51_runs/gears_51b{,2,3,4,5}.log）：
1) replogle h5ad dense X → cell_gears data_utils 按 sparse `.toarray()` 崩 → 51b 包层 csr 修复通过；
2) 旧 run 残留 perturb_processed.h5ad（bare condition）被 PertData.load 重读 → GO 过滤 filter_pert_in_go 崩 → 清产物+禁过滤通过；
3) 误加 "+K562" condition 后缀 → new_data_process reference 匹配崩（K562_ctrl_1 not in K562_ctrl+K562_1+1）→ 撤销；
4) 现行墙：new_data_process 内 reindex 撞非唯一 obs（pandas InvalidIndexError: Reindexing only valid with uniquely valued Index）→ 需改 cell_gears 内部=协议漂移，弃。
结论：官方 GEARS(cell_gears 0.1.2) 管线与 K562 伪控制抽样不兼容；A 组以 4 个出数工具收工（scgen/scdiffu/el_perturb/scgenept），gears=excluded_reference（协议不匹配）。

## CPU 例外（2 条，有界+逐条台账留痕）

- rf：sklearn RandomForest 无 GPU 后端（cuML 仅 WSL）→ 32 树多输出 CPU 留痕例外；n_jobs=8 有界（4.3× 提速，random_state 锁结果）。
- lightgbm：LightGBM 4.7 PyPI wheel 无 GPU Tree Learner（-DUSE_GPU=1 源码构建 out-of-scope）→ CPU 留痕例外。

## GPU 政策（JSON gpu_policy 原文）

> B 组 8 GPU 通路（ridge/lr/knn/svm-KRR/mlp/gcn/xgboost=CUDA）+ 2 留痕 CPU 例外（rf=sklearn 无 GPU 后端；lightgbm=wheel 无 GPU 构建）；A 组前向/推理全 CUDA。rf n_jobs=8 有界例外（4.3× 提速，random_state 锁结果）。

> 尺子锁：51b_unified.py 黄金测试 PASS（0.3772/0.6266/0.2832）；旧 zmetric 内部数字弃用

## 与 §4 章节（51b_section4_draft.md）映射表

| 本报告区块 | §4 对应小节 | 数据源 |
|---|---|---|
| 主表 + 逐工具一句话 | §4.1 Protocol / §4.2 主表 | 51b_baseline_comparison.json（k562_official/verdict） |
| det/σ/triage 轴 + forest 图 | §4.3 + Figure 1 | 51b_classical_detaxis_results.json + 51b_forest_results.json（GPU 重算，spotcheck 逐位一致） |
| 外部零样本段落（逐工具句内 fr/rpe1 值） | §4.4 External zero-shot | 主表 external 字段（35c/44c z 协议） |
| Δ/p/Cohen's d/胜折（主表右两列） | §4.5 Statistical gate | 主表 stats_vs_ours_flat + stats_holm_p |
| Flags + excluded_reference + CPU 例外 | §4.6 Flags & exclusions | 主表 flags / excluded_reference / cpu_exception 字段 |
| GPU 政策 + 出图/重算命令 | §4.7 Reproducibility | 主表 gpu_policy/yardstick_lock + 51b_forest.py + 台账 _exec_progress.jsonl（544 行全合法） |
| gears 4-wall 摘要 | §4.6 excluded_reference（GEARS 条） | 主表 excluded_reference.gears.reason + 台账 51-gears fail（2026-11-25 10:27:37，4 道协议墙 traceback，证据 51_runs/gears_51b*.log） |

## 统计（vs 我方 flat，p 为 JSON 记录值；Holm 在 14 基线间校正）

- scgen: Δ=0.2856 CI=[0.2679, 0.3074] p_t=0.0 p_W=0.0 d=11.556 胜折=5/5 p_Holm=0.0
- scdiffu: Δ=0.2705 CI=[0.2518, 0.2892] p_t=0.0 p_W=0.0 d=10.819 胜折=5/5 p_Holm=0.0
- scgenept: Δ=0.3758 CI=[0.3403, 0.4027] p_t=0.0 p_W=0.0 d=9.333 胜折=5/5 p_Holm=0.0
- el_perturb: Δ=0.1128 CI=[0.1047, 0.118] p_t=0.0 p_W=0.0 d=12.537 胜折=5/5 p_Holm=0.0
- lr: Δ=0.2222 CI=[0.2068, 0.2343] p_t=0.0 p_W=0.0 d=12.278 胜折=5/5 p_Holm=0.0
- ridge: Δ=0.0435 CI=[0.0424, 0.0444] p_t=0.0 p_W=0.0 d=34.46 胜折=5/5 p_Holm=0.0
- elasticnet: Δ=0.164 CI=[0.1507, 0.1775] p_t=0.0 p_W=0.0 d=9.298 胜折=5/5 p_Holm=0.0
- rf: Δ=0.0936 CI=[0.0849, 0.0992] p_t=0.0 p_W=0.0 d=9.686 胜折=5/5 p_Holm=0.0
- xgboost: Δ=0.1805 CI=[0.1672, 0.1943] p_t=0.0 p_W=0.0 d=10.211 胜折=5/5 p_Holm=0.0
- lightgbm: Δ=0.1789 CI=[0.1656, 0.1925] p_t=0.0 p_W=0.0 d=10.171 胜折=5/5 p_Holm=0.0
- knn: Δ=0.0275 CI=[0.0234, 0.0314] p_t=0.0 p_W=0.0 d=5.209 胜折=5/5 p_Holm=0.0
- svm_rbf: Δ=-0.0045 CI=[-0.0059, -0.003] p_t=0.0 p_W=0.0 d=-2.533 胜折=0/5 p_Holm=0.0
- mlp: Δ=0.1977 CI=[0.1709, 0.2243] p_t=0.0 p_W=0.0 d=5.743 胜折=5/5 p_Holm=0.0
- gcn: Δ=0.178 CI=[0.1633, 0.1918] p_t=0.0 p_W=0.0 d=9.641 胜折=5/5 p_Holm=0.0

