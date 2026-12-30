# R5 数据质量与课题质量审计（Quality & Blue-Ocean Audit）— CaliPert 51b 适配版
- Date: 2026-11-25
- Project: 2026-11-19-calipert（51b 产物链）
- 数字唯一真值：`51b_baseline_comparison.json`
- Verdict: **PASS（附 P1×1：det 不平衡与 KRR"不修"决策未入 §4 limitations；KRR 差距不修决策已留痕=锁锚红线，写进 limitations 而非升级）**

> 立场：假设数据不冷门、不平衡、课题设计不合理、还有提升空间没交代。

## det/σ/triage 定位=蓝海论证（Q5 适配）
- **证据（主表 det 列，程序化清点自 `51b_baseline_comparison.json`）**：14 基线中 **11 行 det=n/a（无 det 头）**、xgboost 行 det=NaN（行粒度代理 [0.0, nan, 0.5242, 0.5982, nan]，spec §5 不跨粒度比）、仅 ridge/knn 有 cell 级公平代理（0.7525/0.6317）。即：**经典回归 10 模型与命名生成软件 4 工具（scgen/scdiffu/scgenept/el_perturb）无一暴露 cell 级检测/置信度头**——"预测该信不信"（detection/triage）在扰动响应预测生态中=蓝海（§4.3 "no classical regression or named generative software exposes" 论断与主表 det 列 n/a 计数一致）。
- 我方差异化价值=det 头 AUROC 0.852（44b 官方锚点，cell 级）+ σ/校准分诊；flat 如实报"持平/小幅领先"（knn 0.3497/ridge 0.3337/KRR 0.3817 紧邻），与 44b 消融 verdict 叙事一致（下条）。
- 敌意追问："det 0.852 vs 0.7525 的蓝海——若审稿人自造 cell 级 det 基线呢？" 51b 已给**公平代理**（同 5 折、同尺子、全 GPU：ridge-det 闭式 0.7525、kNN-det-vote 0.6317、xgb-det 行粒度），Δ=0.0995/0.2203 在公平代理下仍成立（forest CI [0.7444,0.7586]/[0.6201,0.6455] 不含 0.852）→ 蓝海论证有可复核代理支撑。

## 不平衡检查（Q6 适配，如实留痕）
- **det 标签逐基因占比分布**（`51b-aar-R5-compute` 台账条目，CPU 计数）：det_label (2273,8563) 逐行 pos 比例 **median=0.0213**（p10=0.0009/p90=0.1612/max=0.6236）→ 正类稀（~1:45 行级）；逐基因比例范围 0.0172–0.3779（p25=0.0282/median=0.0418/p75=0.0682）
- **top-500 显著基因集=任务定义**（sig500 口径=det_label[te].mean(0) 前 500，与 44b 官方同源），未做任何重采样/再平衡（AUROC 为排序指标，不平衡下仍可比）
- 判定：**P1（留痕）**——§4.3 未披露 det 标签不平衡事实（~2% 正类）。修法=§4.3 加一句"det 标签逐行正类比例 median≈2%（高不平衡，AUROC 口径如实报告，未重采样）"
- 敌意追问："不平衡下 0.852 会不会是'全判负'基线的影子？" 全判负 AUC=0.5（标签 0/1 二值下 AUC 对称）；0.852 远高于 0.5 且 ridge/knn 公平代理同口径（0.7525/0.6317）非退化值 → 非影子效应。

## 设计合理性（Q7 适配）
- **44b 消融 verdict 与 §4.3 叙事一致性**：`44b_5fold_check.json`（2026-11-21 14:42）`verdict.nn_survives=false`（flat 增量 **−0.0008** < +0.005）+ `crossattn_survives=false`（**−0.0015**）→ 官方结论"NN 价值=det/σ/校准（医学 triage 核心）"。§4.3 原文"44b verdict recorded nn_survives=false … differentiating value lies on the detection/uncertainty/triage axis … Δ=0.0995/0.2203" → **逐字一致，无叙事漂移** ✓
- 基线充分性（Q7.3）：≥3 强基线=14 行（A 4 + B 10）+ 4 excluded_reference（geneformer/scgptzoo/scpert/gears，判定留痕）→ 超配
- 公平性（Q7.4）：同 5 折、同 44b 尺子、同 GPU 政策、公平 det 代理 → 成立（预算例外 4 条 flags 全披露，见 R2）

## 可提升空间=KRR sig500 差距的"不修"决策（Q8 适配，锁锚红线留痕）
- KRR（svm_rbf）在 k562 上 sig500=0.6336 > 我方 0.6266（丢格），且其 flat 0.3817 vs 我方 0.3772（tie，Δ=−0.0045≤tol）。**"不修"决策留痕**：44b 锚点（0.3772/0.6266/0.2832/0.852）为领导锁定，**事后改锚/为 KRR 单独升级 sig 口径=NO-FAIL 红线**→ 处置=**写进 limitations 而非升级**（§4.2 ¶ 已 FLAG 丢格+成对判平事实；§4.6 flags#5 同文）
- 敌意追问："不修=藏？" 不是——丢格在 JSON flags、§4.2 ¶、§4.6、51b_report 主表注**四处**成对可见；缺的只是一句 limitations 定性（"KRR 在 raw-internal 轴 flat/sig500 双格≥我方；锁锚红线决定不升级 sig 口径，差距如实进 limitations"）→ P1（措辞）

## 数据质量摘要
| 维度 | 判定 | 备注 |
|---|---|---|
| 冷门蓝海（det/σ/triage） | PASS | 14 基线 11 行 det=n/a，cell 级 det 头=蓝海；公平代理 Δ 0.0995/0.2203 支撑 |
| 样本平衡（det 标签） | P1 留痕 | 行级正类 median≈2%，未重采样（AUROC 排序指标如实）→ 建议 §4.3 一句披露 |
| 设计合理性 | PASS | 44b nn/crossattn 增量≈0 verdict 与 §4.3 叙事逐字一致；14 基线+4 排除留痕 |
| 提升空间（KRR 差距） | PASS（留痕） | 不修=锁锚红线，四处 FLAG 已报；limitations 定性句=P1 |

## 发现的问题
### P1-1: §4.3 缺两句 limitations 披露（det 不平衡 + KRR 不修决策定性）
- 修法（披露措辞，不改数字）：§4.3 增"det 标签逐行正类 median≈2%（未重采样）"；§4.x limitations 增"KRR raw-internal sig500/flat 双格≥我方；44b 锚点锁定，不升级口径，差距如实留痕"
- 验证：§4 与 R5 计数证据一致
### P2-1: xgboost det=NaN 格 verdict 措辞（并入 R2-P1-1，不重复计）

## 整改后验证
- 命令：主表 det 列清点脚本 + §4.3/§4 limitations 目检
- 预期：n/a=11/NaN=1/有数=2 不变；两句 limitations 落位
