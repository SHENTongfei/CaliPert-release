# 图注底稿 · train-mean 零模型在七种口径下的取值

> 严复核 · 2026-11-26 · 供给 topic-refiner（§1 / §3 图表包）
> 预测器定义：**训练折逐基因 dY 均值；对所有靶（行）给出同一响应；零训练、零参数、不含任何靶特异信息**。
> 全部数值可用 `python team_audit_trainmean_zmode.py` 与 `python team_audit_v4.py` 复现（只读，无 GPU）。

## 1. 七种口径逐折全表

| # | 口径 | pred 侧逐基因 z | lab 侧逐基因 z | fold0 | fold1 | fold2 | fold3 | fold4 | **5 折均值** |
|---|---|---|---|---|---|---|---|---|---|
| ① | RAW（44b 官方池化 Spearman） | ✘ | ✘ | 0.2058 | 0.2085 | 0.2020 | 0.2010 | 0.1591 | **0.1953** |
| ② | 对称逐基因 z（`zmetrics` 原样） | ✅ | ✅ | −0.0012 | −0.0001 | +0.0007 | +0.0003 | +0.0003 | **−0.0000** |
| ③ | 只 z 标签（不对称） | ✘ | ✅ | −0.0393 | −0.0325 | −0.0344 | −0.0356 | −0.0303 | **−0.0344** |
| ④ | 只 z 预测（不对称） | ✅ | ✘ | +0.0053 | +0.0005 | −0.0023 | +0.0014 | +0.0013 | **+0.0012** |
| ⑤ | 逐行 z（跨基因，两侧） | ✅(行) | ✅(行) | 0.1979 | 0.2021 | 0.1954 | 0.1940 | 0.1489 | **+0.1876** |
| ⑥ | 只去逐基因均值（不除 sd） | — | — | −0.0024 | −0.0006 | +0.0012 | +0.0012 | +0.0002 | **−0.0001** |
| ⑦ | 只去逐基因均值（仅标签侧） | ✘ | — | −0.0579 | −0.0495 | −0.0502 | −0.0518 | −0.0446 | **−0.0508** |

**校验**：① 的 5 折均值 0.1953 与 `54_trainmean_baseline.json` **逐位一致**（该文件只含 RAW 三口径）。

## 2. 为什么 ② 必然是 0：不是经验结果，是构造性恒等

predictor 对每一行给出同一向量 ⇒ 每个基因列的取值恒定 ⇒ 逐基因 z 后 `pz[:, g] ≡ 0`。
而 `dz[:, g]` 逐基因中心化 ⇒ `Σ_r dz[r, g] = 0` 对每个 g 成立。
⇒ 池化协方差 `Σ_g p_g · Σ_r dz[r,g] = 0`，故对称 z 下**该预测器的池化相关恒为 0**。
实测 −0.0000（±0.001）是 `zmetrics:118` 里 `+1e-6` 把 `0/0` 变成 `≈1e-11` 数值噪声的残差。

**⇒ 图注措辞（建议照抄）**：
> "For a predictor that assigns the same response to every target, per-gene centring removes its entire signal by construction; the residual is floating-point noise and the resulting score (−0.0000) should be read as **undefined rather than as a measurement**. It is neither reported as 0.000 nor as NaN: the returned value is finite but carries no information."

## 3. 判别实验：0.1953 里是否含任何靶特异信息 —— **零**

把测试折标签**在每个基因内独立打乱**（保留逐基因边际分布、彻底毁灭靶特异结构），再与同一预测器算 ①：

| fold | 真标签 | 逐基因内打乱后 |
|---|---|---|
| 0 | 0.2058 | 0.2058 |
| 1 | 0.2085 | 0.2085 |
| 2 | 0.2020 | 0.2020 |
| 3 | 0.2010 | 0.2010 |
| 4 | 0.1591 | 0.1591 |
| **均值** | **0.1953** | **0.1953** |

**四位小数完全不变。** 反向对照：把标签的**基因列**整体置换（摧毁基因对齐）⇒ **−0.0019 ≈ 0**。

⇒ **结论（这是 headline 的证据基础）**：0.1953 这一分数**对毁灭靶特异信息完全不变**，因此它度量的是 **RAW 池化口径里的"逐基因边际成分"**，而不是任何预测能力。它既不是"模型做对了一半"，也不是"零模型有 52% 的本事"，而是**度量本身含有一块与靶无关的地板**。

## 4. fold4 低值是否为 fold 构成差异 —— **是**，且是全体共有

- 17 个打分器（15 模型 + ours + 参考行）中，**15 个的最低折都是 fold4**；
- 各模型逐折值减去自身均值后的折均值：fold0 **+0.0159** / fold1 **+0.0221** / fold2 +0.0002 / fold3 −0.0016 / fold4 **−0.0366**。
- trainmean 的 fold4 = 0.1591（占其均值 81%），ours 的 fold4 = 0.3206（占其均值 85%）—— **同比缩放**。

⇒ fold4 的凹陷是**折构成（更难的一折）**，不是 train-mean 特有的伪影。**不必为此单独加注**，但也不要引用单折值做论证。

## 5. `0.373` 的处理（**不得引用为本方结果**）

- 本仓库七种口径**无一给出 0.373**；最大值即 RAW 的 **0.1953**。
- 0.373 的真身最可能是 **Csendes et al., BMC Genomics 2025;26:393 的 Replogle-K562 train-mean Pearson delta = 0.373**（同表 scGPT 0.327 / scFoundation 0.269）。
- 它是 **Pearson + 绝对表达口径**，与我方 **Spearman + 池化 raw-Δ** 属**不同度量族**，两者不可相减、不可互称。
- **不得写成"我们的 z 口径下为 0.373"**；如需出现，只能写成 "reported elsewhere as Pearson 0.373 (Csendes 2025) versus our Spearman 0.1953 — a metric-family difference, not a z-convention difference"。

## 6. 一致性校验命令

```bash
# ① RAW 复现（应得 0.1953 与逐折 0.2058/0.2085/0.2020/0.2010/0.1591）
python team_audit_trainmean_zmode.py

# ② 七口径 + fold 难度一致性 + 基因级信号相关性（写入 team_audit_v4.json）
python team_audit_v4.py
```

## 7. 关于 headline 的敌对评估（对 topic-refiner ③ 的正面回答）

**原句**："零参数预测器拿到 0.1953，等于我方 0.3772 的 52% ⇒ 约一半分数可在不含靶特异信息的条件下取得。"

**判定：守住，但必须换主语。** 三点理由：
1. **"52%" 作为"分数份额"成立**（0.1953/0.3772 = 51.8%），因为它是**实际取得的分数**，不是模型分解。
2. **不能说"可加分解"**：Spearman 不可加，且 0.1953 已包含在 0.3772 内部（不是从 0.3772 里切出来的独立一半）。**禁止写 "the remaining 48% is target-specific skill"**。
3. **必须把主语从"我们的分数"换成"度量"**：真正被证明的是——**RAW 池化口径本身含一块与靶无关的基因边际地板**（§3 的无变性证明）。说"我们有一半是白送的"是自我贬损且不准确；说"该口径含 0.1953 的基因边际成分"才是可证、可复现、且**对我们有利**的（它正是我们同时报 z 口径的理由）。

**建议定稿句**：
> "A target-agnostic predictor that assigns the training-fold gene means to every target scores **0.1953** on the RAW pooled metric — **52% of our 0.3772**. This value is **exactly invariant** to destroying all target-specific structure (independent within-gene permutation leaves it unchanged to four decimals), so it measures a **gene-marginal floor of the metric**, not predictive skill. We therefore report per-gene-z scores alongside RAW throughout."

**摘要层面（回应 Q4）**：**只放这一个数**（0.1953 / 52%），det 的 0.6929 留给 §4。理由：两个地板是**同一族信号但不同量**——`corr(基因检出频率, |基因平均 dY|) = 0.646`，`corr(基因检出频率, 基因平均 dY) = −0.0009`（符号无关，因 det 用绝对值），`corr(基因检出频率, ctrl_std) = −0.097`。若两个数同时进摘要，读者会问"为什么 0.69 对 0.20"，而解释它们同源需要一整段；只放一个即可，另一个在 §4 用一句 "the same gene-marginal signal underlies the detection null" 带过。
