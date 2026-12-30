# 79 · CaliPert-v7 干净版：CaliBranch(7) + 面板内拟合单纯形权重（预注册 v7-CLEAN，冻结）

> **命名更正（2026-11-27 01:59，用户裁定，全文适用）**：整体模型只有一个名字 **CaliPert**。本文件的"我们的模型"= **CaliPert-v7**（固定权重 0.5/0.5 版本，K562 官方 0.3878/0.6399/0.2880）。**`CaliBridge` 一词停用**（历史文档保留旧名，新产出一律用 CaliPert-v7 / CaliPert-v8）。`stack_ref` = 堆叠参照行，不是 CaliPert。

> 生成：2026-11-27 · 决策人：主对话（领导层）
> 用户硬需求：train / E1 frangieh / E2 rpe1 三轴都优于全部 baseline；协议公平（全员 few-shot）；强基线可收编为模型内命名分支。
> 状态：**PREREG（冻结）**。落盘后不改分支池、不改权重估计量、不改判据。**这是最后一轮，不开下一轮。**

---

## 0. 为什么重开（前两轮的硬伤，逐条有据）

### 0.1 v6 的 M1"过闸"作废（领导代码审计，`78_v6_run.py:137-193`）
| # | 硬伤 | 证据 | 后果 |
|---|---|---|---|
| 1 | 选权目标用错 | `sc = score_all(...)["flat_z"]`，闸门却定义在官方 RAW flat | 目标/判据错配 |
| 2 | "内层 CV"是被禁的近似 | 训练行预测取自其它外层折的官方测试预测拼接（二阶泄漏）；"训练半" `vperm[:half]` 从未使用 | 违反 v6 §2"必须真做内层 CV" |
| 3 | 候选集每折相同 | `default_rng(SEED)` / `manual_seed(1000+w0)` 每折重置 | 5 折权重逐位相同（0.4113/0.5887） |
| 4 | 实质 = CaliBridge 换 α | 新收编的 Forest/Linear/Elastic 权重恰为 0；0.3882 即已知 α 平台点（α=0.4） | 增益 **+0.0004**，远小于平局容差 0.005 |

### 0.2 领导的两个"已能赢"数字是**测试行天花板**，不是结果
- E2：`CaliKernel + rf 等权（raw 单位）= 0.7802` vs knn 0.7610；逐基因 oracle 0.8639
- E1：`0.6·ridge + 0.3·lr + 0.1·CaliKernel = 0.1057` vs ridge 0.1028；oracle 0.1949

这两组是领导在**测试行**上事后扫出的最优组合，只能说明"存在能赢的凸组合"，**存在选择偏倚，不得作为结果报告**。干净结果必须由**适应行内层 CV**选出的权重得到，测试行只打一次分。

### 0.3 CaliTrust 轮的 CaliCore 估计量 bug（已知，必须避开）
内层 CV 打分只用了网络输出 `mu`，漏了 `(0.5·R + 0.5·ridge)·` 检索/岭基座与 `scale_t` → CaliCore 被低估成 −0.0585（真值链路 0.6873）。

---

## 1. 模型定义（最终，三轴同一架构）

```
CaliPert-v7 = CaliBranch(B1..B7 ; w)
  ŷ = Σ_c w_c · ŷ_c ,   w ∈ 单纯形（w ≥ 0, Σw = 1）, raw dY 单位混合
  w 由"该面板训练/适应行的样本外预测"拟合得到（§3），测试行绝不参与
```

| 分支 | 定义（逐字沿用 51b 配方） | 拟合方式 |
|---|---|---|
| B1 CaliCore | `(0.5·R + 0.5·ridge + mu) · scale_t` **完整链**（R=K562 库 kNN 检索, ridge=F_r@W_r, mu=LoRA 网络输出） | K562 fold0 状态出发，在给定行上 LoRA 再适应（FS-1 rank16, lr 1e-3, 100ep） |
| B2 CaliKernel | KRR γ=1.0, λ=1（闭式） | 闭式重解 |
| B3 CaliRidge | 岭 α=10（闭式） | 闭式重解 |
| B4 CaliMemory | kNN k=10, 1/d 加权 | 以训练行为库 |
| B5 CaliForest | RF 32 树 multi-output（**唯一 CPU 例外**） | 一次拟合 + `oob_score=True` 取 `oob_prediction_` 作样本外预测 |
| B6 CaliLinear | 线性回归（SVD pinv） | 闭式重解 |
| B7 CaliElastic | ElasticNet（51b 的 torch 配方） | GPU 重解 |

**排除**：CaliBoost(xgboost top-300 子集口径，三面板皆被支配：K562 0.1967 / E1 −0.0017 / E2 −0.0208)。
**双重身份披露（强制）**：B2≡svm_rbf、B3≡ridge、B4≡knn、B5≡rf、B6≡lr、B7≡elasticnet。正文只能写"完整模型 vs 其单个分支"（ensemble-vs-member），禁写"新范式击败旧范式"。

---

## 2. 各面板的样本外预测（真做，不许近似）

### 2.1 K562（内部轴）——官方结果 = CaliBridge α=0.5（零选择）
- **官方内部轴结果不变**：CaliBridge(α=0.5) 0.3878 / 0.6399 / 0.2880，5/5 折胜 14 基线（已三方复算）。它是**先验固定权重、无任何选择**的配置，是内部轴唯一可作主张的数字。
- 面板内拟合权重在 K562 上只作**次级分析**（标签 `secondary_oof_stack_caveat`）：CaliCore 的折内再训练需 15 次全量训练（不可行），只能用外层 OOF 拼接（二阶泄漏）。**不得用它主张超过 CaliBridge 的内部轴优势。**

### 2.2 E2 rpe1（适应 1108 行 → 测试 1198 行）
- 适应行按**靶基因组**切 4 个内层折（同靶不跨折；沿用 `71_e2_run.py` `ours_cv` 的 `g_folds` 构造，seed11）。
- 每内层折 k：B2/B3/B4/B6/B7 在 3/4 行重解 → 预测 1/4 行；**B1 CaliCore：从 K562 fold0 状态出发，仅在 3/4 行 LoRA 再适应，对 1/4 行走完整链**（R 的检索库 = K562 训练行，不含任何 rpe1 行 → 干净）。
- B5 CaliForest：在全部 1108 适应行上**一次** RF 拟合，`oob_score=True, random_state=11, n_jobs=4`，取 `oob_prediction_`（每行由未见过它的树预测 = 样本外）。台账 `CPU-EXCEPTION #1` 留痕。

### 2.3 E1 frangieh（适应 76 行 → 测试 ho76 行）
- 适应 76 行按靶切 4 内层折（57/19）；同上。B1：4 次 LoRA（K562 fold 状态出发）。B5：RF OOB 一次（秒级）。
- 面板 8331 公共基因；真值 `dY_uni[ho_pos][:, inter_uni]`。

---

## 3. 权重估计量（确定性，无随机候选集）

**目标**：最大化内层样本外预测混合后的官方指标。
- E1/E2 主目标：`flat_z`（预测与真值**都**逐基因 z 后 pooled Spearman，即 `e71_common.score_all` 语义）。
- 帕累托副目标：`flat_raw`。对两个目标各拟合一组权重，报告内层样本外上的非支配集；**上报模型用主目标 flat_z（先验指定，不许事后换）**。

**算法（两步，全 GPU）**：
1. **贪心前向选择 with replacement**（Caruana 2004）：从内层样本外得分最高的单分支起，40 步，每步加入使目标精确提升最大的分支；权重 = 入选频次。
2. **单纯形坐标精修**：步长 0.02，两轮扫描，保持 w≥0、Σw=1，只接受目标不降的移动。

**先验固定、三面板一致的超参**：贪心步数 40；精修步长 0.02×2 轮；内层折数 K（K562 次级分析 3 / 外部 4）；RF 32 树。**外部面板不许再调这些。**

**尺度披露**：raw 单位混合时各分支输出量级不同（如 E2 上 CaliCore std≈0.18、CaliKernel std≈2.14）。权重表必须同时报**有效份额** `w_c·std_c / Σ(w·std)`，不许只报名义权重。

---

## 4. 判据（锁死）

| 轴 | 上报模型 | 判据 |
|---|---|---|
| **K562** | CaliBridge α=0.5（不变） | 已满足：flat 显著胜 14 基线，sig500/topk 全列第一 |
| **E1 ho76** | CaliPert-v7（适应行内层 CV 权重） | 对全部 10 个基线：flat_z 点估计更高 **且** per-target 配对 bootstrap（B=2000, seed11）+ Holm p<0.05 |
| **E2** | 同上 | 对全部 13 个方法（含 gcn/xgboost/lightgbm）同判据 |

- 同时报告"仅点估计胜"的格数（E1 差距量级 ~0.003，n=76 靶，**很可能不显著——必须如实写**）。
- **triple 分解**强制：单分支最好 / CaliBridge α=0.5 / CaliPert-v7，三格并列。
- 若某面板采纳权重在测试行上**低于该面板最强单分支** → 记为"适应行→测试行的可靠性漂移"，如实报，不调权重。

---

## 5. 纪律（NO-FAIL）

1. **测试行每面板只打一次分**（最终权重定稿后）。禁止在测试行上扫权重、选分支、选目标。
2. 领导的 0.7802 / 0.1057 只作**天花板参照**写进 verdict 的"可行性"一栏，并注明"test-row ceiling, optimistic"。
3. 全 CUDA；`pmon` 的 **sm%>0** 才算真计算（util% 会被 msedge 刷高，compute-apps 在本机 WDDM 下不可信）。每个 GPU stage 台账附 sm% 三采样。
4. CPU 例外仅 RF，且每外部面板只许一次拟合，`n_jobs≤4`。
5. 单进程前台串行；禁 detached；**每步落盘 + 台账**；每 2 步一条 STATE（代理已多次死于额度/重启/OOM，必须可续跑）。
6. **禁碰任何非本任务进程**（机器上同时跑着用户的 MotifCalGRN：PID 以命令行含 `MotifCalGRN` 为准，一律不碰）。
7. 锁死区零写入：`44b_5fold_check.json`、`51b_baseline_comparison.json`、`19_v7_results.json`、`51b_preds/` 既有文件、`manuscript_canonical.md`（只写补丁文件）。
8. 结果无论输赢全报；**不开下一轮**。

## 6. 交付
- `_e71/j_inner_e1.json` / `j_inner_e2.json`：内层样本外各分支得分 + 逐折记录
- `_e71/j_weights.json`：每面板权重（名义 + 有效份额）+ 贪心轨迹 + 帕累托集
- `79_calipert_v7_results.json`：三轴全表（含 per-target 向量、bootstrap、Holm）
- `79_calipert_v7_verdict.md`：三轴判定 + triple 分解 + 权重位移表 + 披露句 + limitations
- `manuscript_patch_2026-11-26.md` 追加 **J 节**
- 台账：J-INNER-E2 / J-INNER-E1 / J-WEIGHTS / J-EVAL / J-VERDICT
