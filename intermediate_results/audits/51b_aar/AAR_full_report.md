# AAR 五轮敌对审计 · 全汇总报告（CaliPert 51b 适配版）
- Date: 2026-11-25
- Project: `C:\Users\TS\WorkBuddy\2026-11-19-calipert`
- 审计对象：51b 产物链（`51b_baseline_comparison.json`=唯一真值 / `51b_preds/*.npz` / `_exec_progress.jsonl` / `51b_section4_draft.md` / `51b_report.md` / `51b_forest*.json`）
- 执行：子代理 #4（审计层），H39 AAR；GPU 强制令=plm_master_w1（check_gpu_budget(4000)，OMP/MKL=2），重算走 `51b_unified.rescore`（CUDA）
- 锁定面板：主战场 ①det 0.852 ②frangieh 0.7342 ③rpe1 0.7536 ④k562 flat 0.3772（赢/平，tol=0.005）；披露轴=k562 sig500+topk；禁改口径/44b 锚点

## 五轮 verdict 表
| 轮次 | 报告 | Verdict | 一句话 |
|---|---|---|---|
| R1 协议泄漏 | `51b_aar/R1_leakage_audit.md` | **PASS（附 P1×2）** | 44b 官方 5 折同靶跨折 **leakage=0**（每折 leak_cross 计数 [0,0,0,0,0]，k562_splits 交叉一致）；scgen base-only/scgenept 权重零 K562 标签使用留痕 PASS；P1=norman-35c 被摸过→降级开发集、§4.5 种子不对称声明与 `19_v7 SEEDS=(11,)` 不符 |
| R2 NO-FAIL | `51b_aar/R2_no_fail_audit.md` | **PASS（附 P1×1）** | 四主战场格 14 基线全 win/tie（KRR flat Δ=−0.0045=tie-with-flag，非擦边胜；det Δ=0.0995/外部 Δ≥0.6508 非擦边）；KRR sig500 丢格三处成对披露；H32 全 14 行全指标+Holm 14 项；rescore 3 行逐位一致（GPU）；P1=xgboost det=NaN 格 verdict 记"赢"→措辞 |
| R3 数据真实性 | `51b_aar/R3_data_integrity_audit.md` | **PASS（附 P1×2）** | 38_fold_preds 黄金测试复跑 5 折全 PASS；rescore ridge/knn/scgen 逐位一致；frangieh_pseudobulk_xsec.npz/joint_tensors.npz 存在且 shape 与主表一致；台账 547 行（开工时）全 json.loads 合法（当前 555+ 全合法）；P1=51b 系列 repo_url/commit_sha 字段缺失、mlp commit_sha 疑误填 |
| R4 外部独立性/CV | `51b_aar/R4_external_cv_audit.md` | **P0 留痕（降级执行=披露措辞，数字不动）** | 样本层面 K562/frangieh/rpe1 重叠=0 ✓；官方 5 折=靶基分组 leakage=0 ✓；**P0=frangieh（台账 48 行）/rpe1（52 行）开发期反复评估并参与决策（γ=0 adopt、lr/ep/rank 选臂、xsec2 retest）→ 按工单处方 P0 降级**；norman 备用队列=R1 P1 降级 |
| R5 质量与蓝海 | `51b_aar/R5_quality_audit.md` | **PASS（附 P1×1）** | det/σ/triage=蓝海（14 基线 11 行 det=n/a，公平代理 Δ=0.0995/0.2203）；det 标签行级正类 median≈2% 如实；44b 消融 nn/crossattn≈0 verdict 与 §4.3 叙事逐字一致；KRR 差距"不修"=锁锚红线留痕 |

> 按 H39：任一轮 BLOCK→整改后重跑。本轮 R4=P0 留痕但**处方即"降级+披露"（数字/面板锁定不动）**，整改=披露措辞（见下 3 条建议），无数字层 BLOCK；按领导 2026-11-25 恢复指令"不解决问题不准停"，汇总照写，P0 事项单列待拍板。

## P0 / P1 清单
### P0（需领导拍板）
| # | 位置 | 问题 | 处方（披露措辞，不动数字） | 拍板项 |
|---|---|---|---|---|
| P0-1 | R4 | frangieh/rpe1 在开发期（11-19~11-21）被反复评估并用于决策（γ=0 adopt、36c lr/ep/rank 选臂、xsec2 retest；台账 frangieh 48 行/rpe1 52 行）→ "外部集只评一次（揭盲）"不成立；双外部队列第二备用（norman）已被摸过→当前无未接触备用集 | §4.4 删"未接触"类主张，改为"外部 z 协议揭盲复评；开发接触史如实（fr/rpe 事件清单见 51b_aar/r4_eval_events.txt）" | (a) 补一个新未接触集恢复双队列铁律，或 (b) 接受"外部=开发接触过、z 协议揭盲复评"披露口径 |

### P1（披露措辞/留痕，不改数字）
| # | 来源 | 位置 | 内容 |
|---|---|---|---|
| P1-1 | R1 | 台账 35/35b/35c/41/49b；`51_baseline_common.ANCHORS` | norman(35c) 被开发流程摸过→**降级为开发集**，不得作"独立备用外部队列"主张 |
| P1-2 | R1 | `51b_section4_draft.md` §4.5 vs `19_v7_crossattn.py` L29 | 种子不对称声明与代码不符：锚点=单种子 11（19_v7 `SEEDS=(11,)`），三 seed(11/12/13) 仅 44 F1 稳健性臂（flat 0.4045±0.0003）→ 措辞更正 |
| P1-3 | R2 | JSON rows[xgboost].verdict.det | det=NaN（行粒度代理）格 verdict 记"赢"→改 "n/a（row 粒度，不跨粒度比）" |
| P1-4 | R3 | 18 份 `51b_*results.json` + `51_classical_mlp_results.json` | repo_url/commit_sha 字段缺失（一代 12 份齐全可继承；scgenept/el_perturb 无任何 repo provenance）；mlp commit_sha 与 PyG 行相同=疑误填 |
| P1-5 | R4 | `36c_lora_rpe1_results.json` | rpe1 锚点 0.7536 来自 lr1e-3/rank16 臂，该臂 forgetting=0.1402（forget_pass=false，TRADEOFF verdict 已记录）；§4 称 rpe1 为 "zero-shot" 与 36c few-shot LoRA 口径不符 → 术语更正 |
| P1-6 | R5 | `51b_section4_draft.md` §4.3/limitations | 缺两句：det 标签行级正类 median≈2%（未重采样，AUROC 口径如实）；KRR sig500/flat 双格≥我方+"不修"决策=锁锚红线，进 limitations 而非升级 |

## 对 §4 章节的 ≤3 处最小修订建议（**仅披露措辞，不改数字；单列，待领导批准后另派执行**）
1. **§4.1/§4.4 术语与披露（覆盖 P0-1/P1-1/P1-5）**：
   - "RPE1 … zero-shot" 更正为 "RPE1 few-shot LoRA（36c，ft 1108 行 + te 1198 行，lr1e-3 rank16；forgetting=0.1402 TRADEOFF 已记录）"；
   - §4.4 增一句："frangieh/rpe1 在 11-19~11-21 开发期有评估接触史（台账 48/52 行，事件清单 `51b_aar/r4_eval_events.txt`）；norman(35c) 同被开发流程使用→三队列均降级为开发接触过；外部 z 协议数字=揭盲复评"。
2. **§4.5 种子不对称声明更正（P1-2）**：改为"我方锚点=19_v7 单种子 seed11（44b 复验逐位一致），另 44 F1 三 seed(11/12/13) 稳健性交叉 flat 0.4045±0.0003；基线单种子；不对称如实注记"。
3. **§4.3/§4 limitations 两句（P1-3/P1-6）**：
   - det 列加注"det 标签逐行正类 median≈2%（高不平衡，未重采样；AUROC 排序口径）；xgboost det 行=行粒度代理（mean=NaN），不跨粒度比大小（verdict 记 n/a）"；
   - limitations 增"KRR(svm_rbf) 在 k562 raw-internal 轴 flat(0.3817,tie)/sig500(0.6336,丢格) 双格≥我方；44b 锚点锁定，不升级 sig 口径，差距如实留痕（flags#5）"。

## 遗留与后续
| 项 | 风险 | 后续 |
|---|---|---|
| P0-1 拍板（补集 or 披露口径） | 中（审稿人查台账可见接触史；数字本身不受影响——外部基线全在噪声带，我方 0.7342/0.7536 与基线带差 ≥0.65） | 领导拍板后另派执行建议 1 |
| P1-1~P1-6 披露措辞 | 低（全部=措辞/留痕，零数字改动） | 建议 2/3 批准后一次性执行 |
| repo provenance 补记（P1-4） | 低 | 补记 scgenept/el_perturb repo+commit |

## 交卷清单
- 五份轮报告：`51b_aar/R1_leakage_audit.md` / `R2_no_fail_audit.md` / `R3_data_integrity_audit.md` / `R4_external_cv_audit.md` / `R5_quality_audit.md`
- 证据件：`51b_aar/r1_leak_check.json`（leakage=0 计数）/ `r23_gpu_check.json`（黄金 PASS+rescore 逐位）/ `r3_static.json`（数据存在性+provenance 清点）/ `r4_eval_events.txt`（接触事件全清单）/ `r4_overlap.json`（三源靶名交集）
- 台账：`51b-aar-R1-leakcheck` / `R2R3-gpu-rescore` / `R1` / `R2` / `R3-ledger` / `R4-overlap` / `R4` / `R5-compute`（开工 547 行→交卷 555 行+，全 json.loads 合法）
- **PUA 纪律交代**：本轮数值重算 2 处（黄金测试、rescore 3 行）全走 CUDA（`51b_unified`，check_gpu_budget(4000) PASS，free=13600MB，RTX 5080，OMP/MKL=2）；CPU 仅 3 处且逐条台账留痕（R1 同靶集合计数、R3 json.loads 逐行、R4 靶名交集/R5 det 标签比例——均无 GPU 通路的非数值操作）。每条 PASS 后已按工单追问"如果这是假的怎么被发现"（各轮报告末"敌意追问"节）。
