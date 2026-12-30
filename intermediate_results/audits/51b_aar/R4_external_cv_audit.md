# R4 外部独立性与 CV 审计（Independence & CV Audit）— CaliPert 51b 适配版
- Date: 2026-11-25
- Project: 2026-11-19-calipert（51b 产物链）
- 数字唯一真值：`51b_baseline_comparison.json`
- Verdict: **P0 留痕（降级执行=披露措辞，数字不动）→ 按领导恢复指令写汇总；P0 事项列入汇总 P0 清单待拍板**

> 立场：假设"两个外部集独立"是假的——同源拼接、同一平台重采样、外部集反复使用/用于选模调参。

## 外部集独立性矩阵（样本层面）
| 来源对 | 细胞系/平台 | 样本重叠 | 证据 | 结论 |
|---|---|---|---|---|
| K562(train) vs frangieh(44c) | K562 essentiality（Replogle 系谱）vs Frangieh bulk RNAi（不同扰动集，242 靶 × 8331 共同基因） | 0（不同细胞系/不同扰动平台；无共享细胞） | `frangieh_pseudobulk_xsec.npz`（242,22097）+ 44c json | 样本独立 ✓ |
| K562(train) vs rpe1(36b/36c) | K562 vs RPE1（不同细胞系，36b group-split SEED=11，ft 1108 行/te 1198 行，target-gene groups 组切分） | 0（不同细胞系；RPE-1-SPLIT 台账"target-gene groups"组切分无跨组同靶） | `joint_tensors.npz`（dY_r (2306,8563)，ood_r (462,)）+ 台账 130/132 | 样本独立 ✓ |
| frangieh vs rpe1 | Frangieh bulk vs RPE1（非同一平台切片） | 0 | 同上 | 样本独立 ✓ |
| 靶符号交集（**非泄漏维度**） | k562∩frangieh=46、k562∩rpe1=1882、fr∩rpe=47（`51b_aar/r4_overlap.json`，CPU 集合计数） | — | 扰动空间天然共享基因名；独立性判据=样本/细胞层面，靶名交集不构成泄漏 | 不构成问题 |
| norman（35c 备用队列） | Norman 系 | — | **R1 判定引用：被开发流程摸过（35/35b/35c/41 OMEGA-2/49b，26 行台账，35c 锚 0.2032 进 ANCHORS）→ P1 降级为开发集，不得主张"未接触备用队列"** | 降级 P1 |

## 双外部队列铁律 + "外部集只评一次"揭盲核查
**结论：P0（反复评估）——按工单规则"反复评估=P0 降级"执行。**
- 揭盲核查证据 `51b_aar/r4_eval_events.txt`（全台账逐行扫描）：
  - **frangieh 48 行接触**（11-19~11-25），其中**开发期评估事件**（51b 之前、用于选臂/调参/验证）：W2-3（11-19 decay L3 frangieh global rho）、XSEC-1（11-19 靶修复 guide-prefix decode——**外部靶对齐在开发期被修过**）、RX-1/RX-2/RX-2b（11-20 RA/缩放网格在 frangieh 上选臂）、RX-5/RX-5b（11-20 activity/gene flat 复核+scipy 独立复验）、44c（11-21 **γ=0 入主配置的判定=按 frangieh 上 0.7249 vs 0.7046 做的**，即外部集被用于超参 γ 的 adopt 决策）、22_xsec1/25_xsec2_retest（retest=复评）
  - **rpe1 52 行接触**，开发期评估事件：RPE-2-ZEROSHOT（11-20 zero-shot 首评）、RPE-3 lr×ep 扫描 3 臂（11-20 **lr/ep 超参扫描跑在 RPE1 上**）、36b 修复版 4 次重跑（11-20 DBG 系列）、**36c 4 臂（lr1e-4/rank16、lr1e-3/rank16=锚点 0.7536、rank8、rank32）+ rank 敏感性 2 臂（11-20 21:xx，锚点选定后仍在 RPE1 上续评）**、36d 组切分复核（11-20）、40 系列（11-20 23:xx+）通路隔离臂
  - 判定：两外部集在模型定型/超参选择期被**反复评估并用于决策**（γ=0 adopt、rpe1 lr/ep/rank 选臂、xsec2 retest）→ **不符合"外部集只评估一次（揭盲）"**。
  - **P0 降级执行（工单处方）**：②③ 格数字**锁定不动**（领导 pre-registered 面板，禁改口径/碰 44b 锚点）；降级=披露层面：§4 不得再主张 frangieh/rpe1"开发过程完全未接触"；双外部队列铁律下 norman 已降级开发集（R1-P1），若 frangieh/rpe1 亦降级，则"第二备用未接触队列"当前**不存在**→ 需领导拍板补集或维持现披露口径。本审计不改数字、不碰锚点，仅留痕。
- 敌意追问："如果这是假的怎么被发现？"→ 台账时间戳全量逐行可扫（r4_eval_events.txt 已落盘）：任何"未接触"主张与 48/52 行接触记录直接矛盾，审稿人拿到台账即可复现。

## CV 正确性
| 检查项 | 结果 | 备注 |
|---|---|---|
| 官方 5 折=靶基分组，无跨折同靶 | PASS | R1 L1 leakage=0（每折 leak_cross 计数 [0,0,0,0,0]，2058 唯一靶 0 跨折）；`te_idx_f ≡ np.where(fold==f)` 黄金测试 assert 全过 |
| 外部 zero-shot 仅一次评估 | **P0（反复评估）** | 见上；51b 本链条内外部侧仅"沿用+rescore"（51b-elp-ext-fix 等），反复评估发生在 51b 之前的开发期 |
| E5.1 嵌套/调参独立性 | PASS（适配） | 官方 5 折=外层评估；基线调参在各模型自身 5 折 train 侧；我方锚点 19_v7 训练=折内 fit/cal（15% cal，patience6） |
| E5.4 重复/多种子 | 声明（非隐藏） | 我方锚点=**单种子 seed11**（19_v7 `SEEDS=(11,)`）+ 44 F1 三 seed(11/12/13) 稳健性交叉（flat 0.4045±0.0003）；基线单种子 → §4.5 已声明不对称（**声明措辞需按 R1-P1-2 更正**） |
| E5.5 分层 | N/A | 回归任务（flat/sig/topk 相关指标），无分类折层需求；rpe1 组切分=target-gene groups（RPE-1-SPLIT） |

## 发现的问题
### P0-1: frangieh/rpe1 开发期反复评估并参与决策（γ=0 adopt、lr/ep/rank 选臂、xsec2 retest）
- 位置：台账 52~258 行（11-19~11-21）；`44c_string_check.json` verdict"GAMMA0-ADOPT"；`36c_lora_rpe1_results.json` 4+2 臂
- 处置（工单处方，领导恢复指令锁定）：**数字不动、面板不动；降级=披露措辞**（§4.4 不得主张"未接触"；备用队列现状=norman 已降级，无未接触第二备用集）。P0 事项入汇总清单，**需领导拍板**：(a) 补一个未接触集恢复双队列铁律，或 (b) 接受"外部=开发接触过、仅 z 协议揭盲复评"的披露口径
### P1-1: norman(35c) 备用队列=被摸过（R1 引用）
- 处置：§4 加一句降级披露（见汇总建议 2）

## 整改后验证
- 命令：重跑 `51b_aar/r4_overlap.json` 生成脚本 + 台账时间戳扫描脚本（r4_eval_events.txt 再生）
- 预期：样本重叠=0 不变；接触事件清单与台账一致；§4 披露措辞与 P0 处置一致
