# 82 · CaliPert-v9 双臂完赛轮（对症预注册，冻结）

> 生成：2026-11-27 08:0x · 决策人：主对话（领导层）；用户裁定：不许停、必须想办法赢、协议公平（全员 few-shot）、外部都要赢。
> 状态：**PREREG（冻结）**。落盘后不改诊断、不改修复项、不改判据。本轮 = 79/80 轮剩余两格的对症修复，**不是**被叫停的"K562 迁移轮"。

---

## 0. 对症诊断（三格未胜的根因，逐条有据）

| 格 | 现状 | 根因（证据） | 对症修复 |
|---|---|---|---|
| E1 vs ridge | 0.1000 vs 0.1028（反向 Holm p=0.005） | **选权噪声**：内层 CV 仅 4 折（每折验证 19 行）；OOF 上 Linear 0.0572 > Ridge 0.0321，测试行反向（Ridge 0.1028 > Linear 0.0999）。`j_inner_e1.json` | U1 重复内层 CV；U2 分支池加 ridge α 家族 |
| E2 vs knn_Tarm | 0.8595（F 臂）vs 0.9016（T 臂） | **跨臂比较违规**：71 预注册明文"跨臂不得比较"。knn_Tarm 用了转导库（检索库=F 行∪库，self-mask），我方从未在 T 臂协议下打分 | U4 我方模型在 T 臂正式上场（冻结超参，同库同协议） |
| （口径） | raw 混合对分支量级敏感（E2 分支 std 相差 ~17 倍） | `j_weights.json` branch_std_raw | U3 全部混合用 pred-only 标准化（v8 已用；v9 对 stack_ref 同用） |

## 1. 模型：CaliPert-v9（整体模型仍只有 CaliPert 一个名字）

v8 架构（CaliMemory + CaliReadout + CaliResidual + CaliRouter，隐空间/前向图内融合）+ 三个对症升级：

- **U1 重复内层 CV**：R=5 个独立靶分组 4 折划分（rng seeds 11..15）。每适应行获 5 个 out-of-fold 预测；模块超参、v9 分支权重、stack_ref 权重全部在**合并 R×OOF 全表**上选（不逐 repeat 平均）。选择目标仍 = 合并 OOF 的 flat_z（score_all 语义），flat_raw 为帕累托副目标。
- **U2 分支池扩展**（stack_ref 参照行 + v9 的经典家族对照）：ridge α∈{1,3,10,30} 四成员入池（双重身份披露：α 敏感性分析，主 ridge≡基线 α=10）。其余 7 分支同 79。
- **U3 标准化混合**：所有混合（v9 与 stack_ref）在 pred-only std 标准化空间进行；名义权重 + 有效份额同报。
- **v9 模块池新增 CaliReadout-X**：岭读出于 [h(x); x_raw] 拼接特征（我方表示⊕输入；冻结特例 = 去 h 项 → 岭回归）。λ_readout∈{1,10,100} 照 80 网格。

## 2. 协议（铁律，与 71 v2 逐字对齐）

- **F 臂**（主臂）：同 79/80。E2=1108 适应/1198 测试；E1=76 适应/ho76 测试。全员 few-shot，无转导库。
- **T 臂**（次臂，**人人有同一转导库**）：71 §1 v2 定义逐字：库=除本行外全部外部靶行（44c self-mask）；行法检索库=F 行∪库并 self-mask 本行。**我方 T 臂**：超参全部冻结（F 臂内层 OOF 定，T 臂上禁止调）；LoRA 与 F 臂同一状态（T 臂无新适应行）；唯一变化=记忆模块检索库∪转导库；T 臂测试行**打分一次**。对照=ridge_Tarm / svm_rbf_Tarm / knn_Tarm（E1 同理对照 e1_baseT_preds 的 T 臂基线）。
- **打分次数**：E2-F、E2-T、E1-F、E1-T 各一次。禁止事后换主口径；标题句必带臂标签（71 规则）。
- **跨臂禁止比较**：F 臂对 F 基线判，T 臂对 T 基线判，两臂分表分报。
- K562 内部：官方 0.3878/0.6399/0.2880 原样引用，不再打分。

## 3. 判据（锁死）

1. **E2 赢** = F 臂对 10 个 F 基线全胜 **且** T 臂对 3 个 T 基线全胜（每格：点估计更高 且 配对 bootstrap B=2000 seed11 + Holm p<0.05）。
2. **E1 赢** = 对 10 基线全胜（同判据）。
3. 相对参照：v9 ≥ stack_ref-v9 且 ≥ 该面板最强冻结特例。
4. 强制消融（沿用 80 §4）：冻结特例复现基线（labels-free）、常数权重、β=0、去 router；新增 (v) stack_ref-v9 无 U1（单划分 4 折）对比，量化 U1 增益。
5. 输了如实报。**若 E1 仍输 → 结论"n=76 面板合法赢面已穷尽"**，按 PUA 7 项清单交接证据，不再自动开轮（要开由用户裁定）。
6. 诊断先行步骤：跑 U1 稳定化 OOF 后，先报"稳定 OOF 下权重是否翻转向 ridge-核心组合"；若翻转但测试行仍输 → 记可靠性漂移，如实报，不调权重。

## 4. 纪律

全 CUDA（RF 例外每面板一次、n_jobs≤4、留痕 CPU-EXCEPTION）；pmon 自身 PID sm% 时间窗监督（60–120s 窗，<50% 出原因码，台账 GPU-WATCH-W*）；单进程前台、禁 detached；每步落盘+台账 L-*；每 2 步 STATE；禁碰用户进程（MotifCalGRN geo_dl/采样器正在跑）；锁死区零写入（44b/51b/19_v7/51b_preds/manuscript_canonical）；命名合规（CaliPert-v9 / stack_ref-v9；CaliBridge 禁用）；结果无论输赢全报。开工前加载 pua 技能三铁律 + 五步方法论 + 7 项清单；L2+ 失败按 [PUA-REPORT] 格式记台账。

## 5. 交付

`82_prereg_v9_winctl.md`（本文件）→ `82_v9_run.py`（stages: u1_oof / modules / router / stackref / evalF / evalT / verdict）
`_e71/l_oof_{e2,e1}_r{0..4}.npz`、`l_inner_{e2,e1}.json`、`l_weights.json`、`l_eval_F_{e2,e1}.json`、`l_eval_T_{e2,e1}.json`
`82_calipert_v9_results.json`（双臂三轴全表 + 消融 + bootstrap/Holm）、`82_calipert_v9_verdict.md`
`manuscript_patch_2026-11-26.md` 追加 **L 节**；台账 L-*。
