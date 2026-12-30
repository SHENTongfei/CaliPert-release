# 80 · CaliPert-v8：真正的模型内融合（预注册 v8，冻结）

> 生成：2026-11-27 · 决策人：主对话（领导层）
> 触发：用户裁断——" CaliKernel/CaliRidge/CaliMemory/CaliForest/CaliLinear/CaliElastic 只是把 baseline 改了个名字；只做加权就是耍赖，它们根本不是我们模型的一部分。"
> 状态：**PREREG（冻结）**。落盘后不改模块定义、不改网格、不改判据。

---

## 命名规范（Addendum 2026-11-27 · 仅命名，模块/网格/判据不变）
- **整体模型只有一个名字：CaliPert。** 结果表的"模型"列只写 CaliPert，版本用后缀区分：
  - `CaliPert-v7` = 上一版（固定权重 0.5/0.5；K562 官方结果 0.3878 / 0.6399 / 0.2880，5/5 折胜 14 基线）
  - `CaliPert-v8` = 本版（CaliMemory + CaliReadout + CaliResidual [+ CaliPatch] + CaliRouter）
- **`CaliBridge` 一词停用**：它是此前审计团队给"固定权重融合层"起的名字，不得再作为模型名或结果行名出现。需要指代那层时写"v7 的固定权重融合层"。
- `stack_ref` = 堆叠参照行（冻结的经典估计量 + 常数权重），**不是 CaliPert 的任何版本**。
- 所有 verdict / results / 台账 / 补丁一律照此。

---

## 0. 设计原则（用户裁断的落地）

| 原则 | 含义 | 怎么检验 |
|---|---|---|
| **P1 模块必须"长"在我们的表示空间里** | 每个模块读的是 CaliCore 主干的隐表示 h(x)，不是裸特征；有自己的可拟合参数（度量、温度、带宽、划分） | 去掉可学习参数后模块退化为经典估计量（冻结特例） |
| **P2 融合发生在前向图内** | 由主干产生的上下文门控 CaliRouter 在网络前向中混合各模块输出，不是训练后的凸组合 | 常数权重消融必须并列报告 |
| **P3 保留各家族的归纳偏置** | 局部平均 / 核平滑 / 线性读出 / 随机局部划分，各自的"性格"保留，但实现是我们的、可微、全 GPU | 逐模块消融 |
| **P4 命名按机制，不按来源；对应关系如实写** | 论文写明"冻结特例 = 哪个经典估计量"。这是主张成立的前提，不是可选项 | 方法节强制句 |

**v7 的 7 个"分支"（冻结基线 + 凸权重）降级为"堆叠参照行"（ensemble baseline）**：必须报告（审稿人会要），**不得称为主模型**。

---

## 1. 架构

```
CaliPert-v8(x) = scale_t · Σ_m w_m(x) · z_m(x)         ← 前向图内混合
  w(x) = softmax( A·[h(x); 1] + b )  ∈ Δ^{M-1}          ← CaliRouter，由主干隐状态产生
  z_m  = 标准化后的模块输出（pred-only 标量 std，不用标签）

编码器  h(x) ∈ R^128：CaliCore 主干（K562 预训练；外部面板可 LoRA 再适应）
记忆库  M：K562 训练行 ∪（外部面板的）适应行；值 = 标签（lt 单位）
```

### 模块（全部 torch/cuda，可微或闭式可微；**零 sklearn，零 CPU 例外**）

| 模块 | 机制（保留的归纳偏置） | 自身参数（内层 CV 选） | 冻结特例 |
|---|---|---|---|
| **CaliMemory**（情景响应记忆） | 对记忆库做检索读出。两个读出核：**A1 注意力核** `softmax(top-k of τ·sim)`；**A2 核平滑核** `k(x,M)(K_MM+λI)⁻¹Y_M`（闭式） | 相似度 `sim = (1−β)·cos_raw + β·cos_lat`，`k_lat = normalize(W_k h)`；τ, k, γ, λ, β | β=0、τ/k/γ/λ 取经典值 → kNN / 核岭 |
| **CaliReadout**（潜空间线性读出） | 对 h(x) 的岭回归读出 | λ_readout | h(x)=x → 岭回归 |
| **CaliResidual**（主干残差头） | CaliCore 自身输出 mu(x) | 外部面板 LoRA（rank16, lr 1e-3, 100ep） | 即 CaliCore 头 |
| **CaliPatch**（局部片专家，**可选 v8.1**） | B 棵软斜划分树，深度 D，每叶一个线性响应；树间平均。归纳偏置同随机局部划分 | B, D, 叶秩 | sklearn 无对应（纯我们的实现） |

### CaliRouter 训练
- 输入 `[h(x); 1]`，输出 M 维 softmax；参数量 ~129×M。
- 损失：inner-OOF 上的 **pairwise ranking（RankNet）** + `λ_const·‖A‖²`（拉向常数权重）+ 可选小熵奖励。
- 早停：inner 验证 flat_z 连续 10 轮不降。AdamW lr 1e-3，≤200 轮。
- **常数权重消融**：w ≡ 内层贪心求得的常数（即堆叠参照）。

---

## 2. 协议（与 v7 同折，测试行只打一次分）

- **E2**：1108 适应行按靶基因组 4 内层折（seed11）。内层每折：记忆库 = K562 库 ∪ inner-train 适应行（inner-val 行标签不入库）；CaliResidual 仅在 inner-train 行 LoRA 再适应；CaliReadout 在 inner-train 行拟合；各模块对 inner-val 行输出 → inner-OOF 矩阵。超参网格、路由器都在 inner-OOF 上定。最终：记忆库 = K562 库 ∪ 全部适应行，LoRA 用全部适应行（一次），路由器用全部 inner-OOF 训练 → **测试 1198 行打分一次**。
- **E1**：76 适应行按靶 4 折（57/19），同上；面板 8331 公共基因。
- **K562**：官方结果仍是 CaliBridge α=0.5（零选择）。v8 在 K562 只作次级分析并注记残留泄漏（主干见过 inner-val 行），不得据此主张超过 CaliBridge。

## 3. 超参网格（预注册；先各模块单独按 inner-OOF flat_z 选，再训路由器）
- CaliMemory：β∈{0,.25,.5,.75,1}；τ∈{2,4,8,16}；k∈{5,10,20}；γ∈{0.5,1,2,4}；λ∈{0.1,1,10}
- CaliReadout：λ∈{1,10,100}
- CaliRouter：λ_const∈{0.01,0.1}；熵奖励∈{0,0.01}
- 外部面板**不许**再调网格。

## 4. 判据（锁死）
- **主判**：E2 flat_z 对全部 13 方法、E1 flat_z 对全部 10 基线——点估计更高 且 per-target 配对 bootstrap（B=2000, seed11）+ Holm p<0.05。另报"仅点估计胜"格数（E1 很可能不显著，如实写）。
- **相对参照**：v8 必须 ≥ 堆叠参照（v7）且 ≥ 该面板最强冻结特例。
- **强制消融**：(i) 冻结特例配置须复现基线数字（实现正确性）；(ii) 常数权重；(iii) β=0（去潜空间键）；(iv) 去路由器。
- 若 v8 ≤ 堆叠参照 → 如实写"可学习模块未超过堆叠参照"，**不得宣称路由贡献**。

## 5. 纪律
全 CUDA（零 sklearn、零 CPU 例外）；pmon 自身 PID sm%>0 为证；单进程前台；每步落盘+台账；禁碰任何非本任务进程（含用户的 MotifCalGRN）；锁死区零写入；结果无论输赢全报。

## 6. 交付
`_e71/k_inner_e2.json` / `k_inner_e1.json`（各模块 inner-OOF 得分与选中超参）、`_e71/k_router_*.pt`、`80_calipert_v8_results.json`（主表+消融+bootstrap/Holm）、`80_calipert_v8_verdict.md`（三轴判定、消融表、命名—冻结特例对应表、披露句）、`manuscript_patch_2026-11-26.md` 追加 **K 节**、台账 K-*。
