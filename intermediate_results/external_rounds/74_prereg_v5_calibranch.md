# 74 · CaliPert-v4 = CaliBranch 多分支组件模型 + CaliRouter 门控 + 帕累托选点
## 预注册 v5（冻结 · 落盘先于运行）

> 生成：2026-11-27 · 决策人：主对话（领导层）
> 用户授权原话："内部你也需要再重新训练了，加上这两个组件…这些组件都是我们 model 的一小部分，每个都把它作为一个 branch 塞到我们的模型里面去，用什么算法才能把它们融合起来？至于权重是多少，你自己想办法，一定要取到最优帕累托。"
> 前置：v4 预注册（`73_prereg_v4_router.md`）已冻结但**内部轴未覆盖**；本文件把内部轴纳入并升级为统一架构，v4 保留其 M1/M2/M3 对照结果。
> 状态：**PREREG v5（冻结）**。冻结后不改架构、不改帕累托选点规则、不改判据。

---

## 0. 问题定义（为什么必须是 branch，不是加权平均）

现行 CaliBridge 是 **post-hoc 凸组合**：`0.5·CaliCore + 0.5·CaliKernel`。它的致命弱点已被三轮实测（v9 CaliGate 阴性、CaliStack 0.3705、CaliTrust 判负）确认：**全局常数权重无法处理组件质量的域内/域外反转**。

用户要求"塞成 branch"在技术上的正解是：**组件输出进入模型前向图，由可学习的门控在特征/基因条件下动态组合，且门控与主干共享同一个训练目标**。这不是集成技巧，这是 Mixture-of-Experts 的架构形态。

---

## 1. 架构：CaliBranch（分支容器）+ CaliRouter（门控）

```
CaliPert-v4 = CaliBranch( B1..B4 ; g )
  ŷ = Σ_c  g_c(z_g) · ŷ_c                    ← 分支输出在模型内组合
  g(·) = CaliRouter : z_g → Δ^{C-1}          ← 门控输出单纯形权重

分支（每个都是 nn.Module 形态的分支，不是外部数组）
  B1 CaliCore   : 检索R + 岭 + 网络mu 完整链 ×scale        （可训练主干，0.3772）
  B2 CaliKernel : KRR γ=1.0 闭式（零可训练参数，随折重解） （0.3817，兼 baseline svm_rbf）
  B3 CaliRidge  : 岭 α=10 闭式（零可训练参数，随折重解）   （0.3337，兼 baseline ridge）
  B4 CaliMemory : kNN k=10, 1/d 加权（零可训练参数）        （0.3497，兼 baseline knn）
  B5 CaliForest : RF 32 树（可选，CPU 例外；仅在启用时 PREREG 追加）

门控输入 z_g（基因级条件信息，**不含标签**）
  ① 五塔基因嵌入 LUT（gene_embedding_lut_v2，缺失→零向量+mask 位）
  ② PW_512 通路特征
  ③ 基因级无监督统计：训练折 dY 方差、检出率、ctrl_std、零值占比
  （三者拼接 → 标准化 → MLP(→64, GELU, dropout 0.2) → Linear(→C) → softmax/τ）

可选的逐行调制（消融档，非主线）：w_{g,row} ∝ g_c(z_g)^{1/T_row}，T_row 由该行细胞协变量预测。
```

**为什么这算"融进模型"**：B2–B4 虽零参数，但作为分支在**每个训练折内重解**（依赖训练折数据），输出经门控混合后进入同一个损失函数；门控梯度回传到 `g(·)` 的 MLP。因此整个对象是一个单一前向可微模型（除闭式分支外），而非多个独立模型的加权。

---

## 2. 融合算法（四档递进，主臂 = M4）

| 档 | 算法 | 权重来源 | 复杂度 |
|---|---|---|---|
| **M0** | 固定等权（现行 CaliBridge 泛化到 4 分支） | 常数 1/C | 0 |
| **M1** | **全局可靠性加权（CaliTrust，修 bug 版）** | `w=softmax(τ·z(s_c))`，`s_c`=**完整链**内层 CV flat | C 个参数 |
| **M2** | **CaliRank 秩融合** | 每基因把各分支转组内秩后等权平均（抗尺度/校准） | 0 |
| **M3** | **CaliRouter 逐基因门控（主臂 A）** | MLP(z_g)→simplex，端到端训练 | ~41k 参数 |
| **M4** | **CaliRouter + 逐行温度调制（主臂 B）** | M3 之上加 row-level τ 预测 | ~43k 参数 |

### 2.1 CaliRouter 的训练目标（关键：可微代理）

真实目标 = 提高 flattened Spearman。用可微代理：

```
L = L_rank + λ_H · H(g) + λ_L2 · ‖θ‖²
L_rank = mean over rows r of  [ 1 - corr( rank(ŷ_r), rank(y_r) ) ]   （soft-rank 可微版）
       或 rank_mse: MSE( rank(ŷ_r)/N , rank(y_r)/N )                （65 号已验证稳定）
H(g)   = -mean_g Σ_c g_c log g_c                                       （熵惩罚，控有效分支数）
```

- 训练行来源：**内层 CV**。对 K562 每折：训练行再切 3 折，各分支在内层训练子集重解（CaliCore 需 LoRA 微调，其余闭式），把内层留出行的分支预测拼成门控训练集。
- **测试折的行永不进入门控训练**（禁泄漏）。CaliCore 的主干权重来自该折的官方训练结果（不因门控而重训，锁锚），门控在其上单独训练。
- 优化器 AdamW lr 3e-4，epochs ≤ 200，早停 = 内层验证 rank_mse 连续 10 轮不降。

### 2.2 帕累托前沿（用户要求"最优帕累托"）

**目标向量**（4 维，全部越高越好，除末项）：
`F = [ flat, sig500, topk, −H(g) ]`（末项 = 更稀疏的门控更好解释）

**扫描网格**（预注册，全部跑完）：
- λ_H ∈ {0, 0.005, 0.02, 0.05, 0.1}
- τ ∈ {1, 2, 5}
- 行调制 ∈ {off, on}
→ 共 5×3×2 = 30 个配置（M3 15 个 + M4 15 个），加上 M0/M1/M2 三档共 33 点。

**选点规则（冻结，禁事后改）**：
1. 计算 33 点在 4 维目标上的**非支配集**（Pareto front）。
2. 在非支配集内，先筛 `flat ≥ 0.3878`（不劣于现行 CaliBridge）。
3. 通过筛选中取 `sig500` 最大者；并列取 `topk` 最大；再并列取 `−H` 最大（更稀疏）。
4. 若无点满足 `flat ≥ 0.3878` → **v4 判负**，保留 CaliBridge 为正式锚点，本架构进 SI。
5. 选中的点必须在**全部 5 折**上逐折 ≥ 该折 CaliBridge（逐折稳定性闸，防止均值掩盖单折塌陷）。

---

## 3. 内部轴（train）判据 —— 用户硬需求

对**全部 14 基线**（lr/ridge/elasticnet/rf/xgboost/lightgbm/knn/svm_rbf/mlp/gcn + scgen/scdiffu/scgenept/el_perturb），在官方 RAW 尺子三指标上：
- **flat**：点估计更高 且 双侧 t(4) Holm 校正 p<0.05
- **sig500** / **topk**：点估计不低于对方（不要求显著）
- 且 **不劣于现行 CaliBridge**（0.3878 / 0.6399 / 0.2880，逐折不劣）

即：内部轴要"三口径全列第一 + 逐折无回退"。**这比 E 轮的判据更严**（E 轮只要求主指标）。

---

## 4. 外部轴（E1/E2）—— 同架构迁移，判据沿用 v4

同一 `CaliRouter` 结构，门控在**外部适应行内层 CV** 上训练（E1: 76 行 4 折；E2: 1108 行 4 折），测试行只打一次。

主判：E1 ho76 与 E2 双格，采纳档 flat_z 对全部基线 Holm p<0.05。
失败：如实报，转 limitations，**禁开第六轮**。

---

## 5. 双重身份披露（正文必须写，不可省）

组件池包含被对比的基线：CaliKernel≡svm_rbf、CaliRidge≡ridge、CaliMemory≡knn、CaliForest≡rf。
故：
- 比较必须表述为 **"完整模型 vs 其单个分支"（ensemble-vs-member）**，不得写"新范式击败旧范式"。
- **必须同时报告 triple 分解**：单分支最好 / 等权融合 / 采纳档。
- 增益必须可归因：若 M0 已等于采纳档，则路由无贡献，必须写明。

## 6. 纪律

- 全 CUDA + NT `AdaptiveBatcher`；**pmon sm%>0 才算真计算**；CUDA stage 起 2 分钟内必须有 sm%。
- 单进程前台串行；禁 detached。
- 内层 CV 必须真做（分支在该子集重解，不许用全训练折结果冒充）。
- 预注册冻结，不改架构/不改选点规则/不改判据。
- 台账：H-ARCH / H-BRANCHES / H-GATE-TRAIN / H-PARETO / H-VERDICT。

## 7. 交付

- `74_calibranch_results.json`：33 点全网格（每点含逐折 flat/sig500/topk、H(g)、有效分支数）+ 帕累托前沿 + 选中点 + 五折稳定性
- `74_calibranch_verdict.md`：内部 14 基线三口径判定表 + 外部双格 + triple 分解 + 门控学到的基因权重画像（哪些基因选哪个分支）
- `manuscript_patch_2026-11-26.md` 追加 **H 节**（CaliBranch 架构定义 + 门控公式 + 帕累托图 + 双重身份披露句）
- 模型产物：`_v4branch/fold{0..4}_gate.pt` + 每折分支预测（可重算）
