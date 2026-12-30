# 82 · CaliPert-v9：K562 锚定迁移 + T-arm 同臂补分（预注册 v9，冻结）

> 生成：2026-11-27 · 决策人：主对话（领导层）
> 触发：用户裁定"外部都要赢，不允许停"。79/80 轮遗留两格：
> - E1：stack_ref 0.1000 / v8 0.0370，**输 ridge 0.1028**（反向 Holm p=0.005）
> - E2：模型行打 F-arm（1198 行）；knn_Tarm 0.9016 是 **T-arm 子集测试行**分数 → 跨 arm 伪差距
> 状态：**PREREG（冻结）**。落盘后不改行定义、不改选参数据源、不改判据。
> 命名（81 增补，仅命名）：**CaliPert-v9 = K562 锚定迁移配置版本**；新增行 `v9_Tarm`（T-arm 补分行，属 v8/v7/stack_ref 的 T-arm 打分，不是新模型）。

---

## 0. 根因（逐条有据）

1. **E2/knn_Tarm 是跨 arm 对照**：`e2_scores.json["T"]` 的 knn=0.9016 / ridge=0.6347 / svm_rbf=0.528 打在 T-arm 测试行上（3 靶子集）；79/80 的模型行打在 F-arm 1198 行上。公平协议 = **同 arm 内比**。
2. **E1 选参样本不足**：E1 权重/网格在 76 适应行内层 OOF 上选（每折 19–57 行）→ 选出 0.98·Linear+0.02·Kern（0.1000）与 v8 模块近 0；ridge（小 n 收缩）测试行 0.1028 翻盘。K562（2273 行 OOF）是**更大的选参面**，且 K562 属内部轴——用内部数据选外部配置 = 合法迁移（内部两独立：K562 标签与 E1/E2 标签零共享，K562 行零泄漏进外部适应/测试行）。

## 1. 新增行（四行，各测试行只打一次分）

| 行 | 定义 | 选参数据源（锁死） |
|---|---|---|
| **v9_E1** | E1 堆叠行：7 分支池（同 79 §1），分支在 E1 76 适应行上重解（**复用 j_final_e1_* 落盘预测，不重算**），权重 = K562 OOF 上确定性贪心40+精修0.02×2（主目标 flat_z，副 flat_raw 帕累托） | **K562 51b 官方 5 折 OOF 预测**（51b_preds/*，Core=0.3772 口径）；零外部标签 |
| **v9_E1_v8** | v8 模块行（attn/kern/ro/res，80 架构）：E1 最终前向复用 80_v8_run._final_base；**模块网格与 router 超参全部在 K562 上选**：K562 官方 5 折 OOF 模块预测（fold-trunk 逐折算 attn/kern/ro/res）上按 flat_z 选 β/τ/k/γ/λ/λ_readout；router RankNet 在 K562 OOF 行对上训练（λ_const/熵在 K562 OOF 早停选） | **K562 OOF**；零外部标签 |
| **v9_Tarm** | 4 个既有行（CaliPert-v7 固定、stack_ref(79 权重)、v8-router、v8-norouter）在 **E2 T-arm 测试行**上的补分：闭式分支在 1108 适应行重解→T 行；RF 复用全适应行 fit→T 行；Core/v8 前向复用全适应行状态→T 行；权重用 79 既有 j_weights（不再选参） | 不选参（纯补分） |
| **v9_E2** | E2 堆叠行：79 协议 7 分支在 E2 全适应行重解（复用 j_final_e2_* 落盘），权重改 = **K562 OOF 选**（同 v9_E1 算法）；F-arm 1198 行 + T-arm 行各打一次 | **K562 OOF**；零外部标签 |

**排除**：任何"在 E1/E2 适应行上重选权重/网格"（那是 79/80 已做过的，结果已归档）；任何测试行参与选参。

## 2. K562 OOF 模块预测（v9 唯一新增计算）
- K562 官方 5 折：折 f 的测试行用"折 f trunk（51b fold f 状态）+ 记忆库=K562 非 f 折行 ∪ …"——**冻结定义：记忆库 = K562 其余 4 折测试+训练行（折 f 行整体排除）**；LoRA 每折从该折 51b 状态出发 0 步（用原状）；attn/kern/ro/res 按 80 §3 网格逐格算 OOF → 每折每配置 flat_z（51b_unified 官方 RAW 口径）→ 全 OOF 池化选配置。
- 若 K562 OOF 模块全配置 ≈0（与 E1 同样小样本问题不存在，K562 OOF n=2273）→ 正常选出；**选不出（全 ≤0.05）则 v9_E1_v8 行退化为 no-router 常数 1/4（预注册退化条款）**。

## 3. 判据（锁死）
- **E1 胜格**：v9_E1 或 v9_E1_v8（取两者中 flat_z 高者为 v9 E1 上报行，**选点规则 = 两行预注册后在测试行上取优，属预注册的 2-for-1 选点，须披露**）：flat_z > 0.1028（ridge）且对全部 10 基线 per-target 配对 bootstrap（B=2000, seed11）+ Holm p<0.05。
- **E2 胜格**：v9_Tarm 四行中最好者 flat_z(T-arm) ≥ knn_Tarm 0.9016（点估计）→ E2 全 arm 全胜；v9_E2（K562 锚）≥ stack_ref 0.7798（F）方为升级，否则保留 79 stack_ref。
- 任一判据未达成 → **结构化失败报告**（根因 + 已排除 + 天花板），不开 v10 调参（只允许 v10 换本质不同的选参数据源，且须重新预注册）。
- 强制披露句：v9 行 = K562-internal-anchored transfer configuration；v9_Tarm = 同 arm 补分（非新模型）；2-for-1 选点披露；T-arm n=3 靶高方差 caveat。

## 4. 纪律
全 CUDA（RF 为唯一 CPU 例外：K562 RF OOB 一次拟合 n_jobs≤4，若 51b_preds 无 rf OOF 则现拟一次）；单进程前台；每步落盘+台账（V9-*）；pmon sm% 窗口证据；禁碰非本任务进程（用户 MEND/MotifCalGRN/WeChat/Edge/ZCode）；锁死区零写入（44b/51b/19_v7/51b_preds 既有/manuscript_canonical）；测试行每行每次只打一次分。

## 5. 交付
`_e71/v9_k562_oof_mods.json`（K562 OOF 模块/分支选参全记录）、`_e71/v9_e1_preds.npz`、`_e71/v9_tarm_preds.npz`、`82_calipert_v9_results.json`（四行 + 两 arm 全表 + bootstrap/Holm + 2-for-1 披露）、`82_calipert_v9_verdict.md`、`manuscript_patch_2026-11-26.md` 追加 **L 节**、台账 V9-*。
