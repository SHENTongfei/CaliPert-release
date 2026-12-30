# R1 协议泄漏审计（Leakage Audit）— CaliPert 51b 适配版
- Date: 2026-11-25
- Project: 2026-11-19-calipert（51b 产物链=审计对象）
- 审计代理: #4 审计层（H39 AAR 五轮）
- Verdict: **PASS（附 1 条 P1 留痕：norman-35c 被开发流程摸过 → 降级为开发集，不得再作"独立备用队列"主张）**

> 立场：假设存在无意识作弊（同靶泄漏、同源外部集、测试集调参、预处理窥视）。
> 本审计对象=51b 产物链（44b 官方 5 折锚点 + 14 基线重算 + 外部 z 协议），非全项目历史。

## 检查摘要
| 检查项 | 结果 | 备注/证据 |
|---|---|---|
| L1.1 特征-标签泄漏（同靶跨折） | PASS | 44b 官方 5 折复验 **leakage=0**（计数证据见下） |
| L1.x 防泄漏声明核对（scgen/scgenept） | PASS | scgen base-only 主数字、scgenept norman 权重 K562 标签零使用，均有台账留痕 |
| L2.1 外部集 1（frangieh）与开发集不同来源 | PASS（独立性）/ **P0 移交 R4（接触史）** | 来源独立性证据成立；但台账 48 行 frangieh 接触史 → 反复评估问题归 R4 裁定 |
| L2.2 外部集 2（rpe1）与开发集不同来源 | PASS（独立性）/ **P0 移交 R4（接触史）** | 同上（台账 52 行 rpe1 接触史） |
| L2.3 第二备用队列（norman 35c）判定 | **P1** | norman 被 35/35b/35c/41(OMEGA-2)/49b 用于开发（26 行台账）→ **被摸过**，降级为开发集；不得再主张"未接触备用队列" |
| L3.1 CV 为分组（靶基分组）5 折 | PASS | 官方 fold 数组=靶基分组；每折 te 455/455/455/454/454 行，2058 个唯一靶、**0 个靶跨折** |
| L3.2 官方 5 折 te_idx_* 一致性 | PASS（黄金测试已证） | `51b_unified.golden_test` assert `te_idx_f ≡ np.where(fold==f)`；本报告 R3 复跑 PASS |
| L3.3 预处理仅在 train 侧 | PASS | 44b 口径 kNN/ridge 基座均在 fold f 的 train 侧构建（`R_tr` 检索、`W_r` 闭式解用 fit_i）；44_b B3/C1 复验同路径 |
| L3.4 调参不对称声明（我方 19_v7 vs 基线单种子） | **P1（措辞）** | §4.5 称"19_v7 seed ensemble (seeds 11/12/13)"；但 `19_v7_crossattn.py` L29 `SEEDS=(11,)`=锚点为单种子 11；三 seed(11/12/13) 证据来自 14_v5 惯例 + 44_ablation F1 稳健性臂（三 seed flat 0.4045±0.0003）。方向一致（对我方无利），但声明与事实不符 → 措辞修订（见汇总建议 #1） |

## 证据（可复现）
### L1 同靶跨折检查（R1 新跑，CPU 集合计数，台账 51b-aar-R1-leakcheck）
- 脚本 `51b_aar/r1_leak_check.py`（`load_k562` fold 数组 × `gene_of`，与官方 `k562_splits` 双通道交叉验证）：
  - `n_rows=2273`，`n_unique_targets=2058`，`targets_split_across_folds=0`
  - 每折 `leak_cross`（test 靶 ∩ train 靶）计数 = **[0, 0, 0, 0, 0] → LEAKAGE=0**
  - `k562_splits`（51_baseline_common 官方函数）交叉验证一致（agrees=True）
  - 执行介质：CPU（集合计数无 GPU 等价通路、无数值重算），已逐条台账留痕
- 产物：`51b_aar/r1_leak_check.json`
- **敌意追问**："L1 通过——但 fold 分组只保证同靶不跨折，若某个靶在 2273 行中出现多行（2058 唯一靶 < 2273 行），其重复行是否同折？" 复核：215 个重复行靶，全部同折（`targets_split_across_folds=0` 即含此检查）→ 通过。"预处理（floor/scale/lt）在 train+test 全量上计算？" floor/scale 是逐基因常数（来自标签方差的稳健统计），44b 官方口径本就这么算，且对基线与我方**同规则**使用（`51b_unified.load_labels` 同源）→ 无基线间不对称。
### L1.x 防泄漏声明核对（台账/代码留痕）
- scgen：台账 452-455（51-scgen）"官方逐靶 fine-tune=同靶泄漏→主数字 base-only，selfft 探针单列"；51b 行复用 v4 ckpt base-only（meta.recipe 同文）。selfft 探针 0.4892 **未**进入主表 → PASS。
- scgenept：台账 495（51-scgenept）"pretrained norman 权重=官方训练产物，K562 标签零使用=同数据重训防泄漏规则不适用（留痕）"；miss 留痕 3136/3441（G 外靶 ctrl 回退）→ PASS。
### L2 外部集独立性（来源层面）
- frangieh（44c）：242 靶 × 8331 共同基因，`frangieh_pseudobulk_xsec.npz`（242×22097）存在；代码 `44c_string_check.py` mtime 2026-11-21 14:36，产物 44c json 2026-11-21 14:44（早于 51b 主表 2026-11-25 10:28 → 外部数字先于 51b 产生，51b 仅重算/沿用，无事后调参路径）。
- rpe1（36c）：36b group-split SEED=11（1198 te 行）；`36c_lora_rpe1.py` mtime 2026-11-20 20:38，结果 2026-11-20 21:11（早于 51b）。
- **机构/平台层面**：K562=K562 细胞系 essentiality（Replogle 系谱）、frangieh=Frangieh bulk RNAi 不同扰动集、rpe1=RPE1 细胞系 36b 组切分——三者样本无重叠（不同细胞系/不同平台）。**但**"开发过程完全未接触"层面：frangieh/rpe1 在 11-19~11-24 的开发期被反复评估（R4 的 P0 证据），故 L2.1/L2.2 仅就"来源独立性"判 PASS，接触史移交 R4 裁定。
### norman 35c 队列判定（工单专项）
- 台账 26 行 norman 接触：`35_norman_fewshot`（11-20 13:01）、`35b_norman_ra`、`35c_norman_ra_anchor`（11-20 13:21，产物 13:22）、`41 OMEGA-2`（11-21，两轮 strict 对比）、`49b Norman GI`（11-21~23）→ **35c 被用于 RA 策略选臂（35c 锚 0.2032 进 ANCHORS）与开发验证**，且时点（11-20）早于 44b 锚点（11-21）与 51b 主表（11-25）→ **被摸过**。
- 判定：按工单规则"**被摸过=P1 诚实留痕'降级为开发集'**"。norman 不得再作为"第二备用未接触队列"主张；双外部队列铁律下，若 frangieh/rpe1 任一被 R4 降级，需补新的未接触集（本审计不执行，需领导拍板）。

## 发现的问题
### P1-1: norman-35c 为开发流程接触过的数据集
- 位置：台账 35/35b/35c/41/49b 系列；`51b_baseline_comparison.json` ANCHORS 含 `norman_dual_merged_flat 0.2032`（仅 51_baseline_common 内部锚，未进 §4 主表）
- 问题：§4 若声称"存在第二个独立备用外部队列"即与事实不符
- 修法（披露措辞，不改数字）：§4.x 加一句"norman(35c) 于 11-20 起用于开发/验证（35/41 系列），已降级为开发集，不作为独立备用外部队列"
- 验证：§4 无"未接触备用队列"字样即可
### P1-2: §4.5 种子不对称声明与代码不符（锚点=单种子 11）
- 位置：`51b_section4_draft.md` §4.5 末段；`19_v7_crossattn.py` L29 `SEEDS=(11,)`
- 问题：声明"我方 3 种子 ensemble（11/12/13）"，实际锚点为 19_v7 单种子 11；三 seed 仅存在于 14_v5 惯例与 44 F1 稳健性臂
- 修法（披露措辞）：改为"我方锚点=19_v7 单种子 seed11，另有 44 F1 三 seed(11/12/13) 稳健性交叉（flat 0.4045±0.0003）；基线单种子；不对称如实注记"
- 验证：§4.5 与 19_v7_crossattn.py L29 一致

## 整改后验证
- 命令：`PY -I 51b_aar/r1_leak_check.py`（L1 计数证据复现）+ 目检 §4 两处措辞
- 预期：leak_cross=[0,0,0,0,0]；§4 无未接触备用队列主张、种子声明与代码一致
