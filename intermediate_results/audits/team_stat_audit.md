# 严复核 · 51b 主表与统计门 敌对审计报告

> 审计人：严复核（稳健性审计师） · 对象：`51b_baseline_comparison.json`(24,711B) / `51b_master.py` / `51b_section4_draft.md` / `51b_report.md` / `44b_5fold_check.json` / `51b_classical_detaxis_results.json` / `51b_preds/`
> 立场：假设我是 BME/ Bioinformatics 的 R2，手上有仓库和 5 分钟。
> 约束遵守：**未修改任何受保护文件**（44b/51b/51b_preds/19_v7 全未触碰）；无 GPU；所有数字见附录复现脚本。
> 新产副产物：`team_audit_calc.py` / `team_audit_calc2.py` / `team_audit_detaxis.py` / `team_audit_detaxis.json`（审计用，不进主表）。

---

## 0. 一页结论

**总评一句话**：数字本身是真的，**统计门和外部轴是假的**。主表里 42 个"赢"格有 28 格没有任何检验支撑，唯一 1 个"丢"格被一个未及物证的容差改成"平"，而唯一可能撤稿的那一行（外部"零样本"）在项目自己的文件里就能被推翻。

### 0.1 主理人 6 个疑点的判定

| # | 疑点 | 判定 | 一句话 |
|---|---|---|---|
| Q1 | "14 胜/1 平" | **不成立（口径错）** + 容差无统计依据 | "14"的分子里塞了一行被明确标注"非 baseline 计数"的参考行；真实是 13/14 胜 + 1 平。tol=0.005 **不是**为救 KRR 而事后定制（时间线证据），但它对不同指标意味着 6.3σ / 2.2σ / 5.3σ，量纲不一致 |
| Q2 | 参考行 0.3698 | **成立，且比主理人判断更严重** | ours 相对两行 numpy 只高 **+0.0074（+2.0% 相对）**；分解后全部增益来自非神经部分（检索工程 +0.0082，NN **−0.0008**）；**B3（无 NN）=0.3780 > 发布的 0.3772** |
| Q3 | Holm p 全 0.0 | **成立（且有三处更严重的问题）** | n=5 非参数 p 下限 = **0.0625**；0.0 是 `math.erf` 在 z≈5.84 饱和的浮点产物；`p_t` 实为**单侧正态** p 冒充双侧；注释写"Nadeau-Bengio 校正"但实现零校正；**`p_wilcoxon` 是 `p_t` 的副本**（伪统计量） |
| Q4 | det 比较集 3 个 | **成立，可证伪** | 我把**全部 15 个模型**的 det 打分算完了（40 秒）：`11/14 n/a` 是构造选择。零参数基因先验 = 0.6929（**超过 10/14 基线的免费读出**）；KRR 的 |ŷ| 读出 = 0.7800 vs 我方 0.7804（Δ+0.0004, p=0.73） |
| Q5 | 外部集不对称 | **成立，但定性要改：这不是"不对称"，是"声明错误"** | 三处文本写 "zero-shot"，而 ANCHORS 键名是 `rpe1_e1_fewshot_flat_te`、HANDOFF 自己写了"非零样本（P1 待修）"；同一 checkpoint 的 K562 掉到 0.2607、forgetting 0.1402（验收线 0.03，`forget_pass=false`） |
| Q6 | subset/CPU 例外 | **部分成立：削弱方向成立，但不威胁结论** | 全部削弱基线（稀释效应），树族天花板由全 panel rf 0.2836 界定；真正逼近的 ridge/kNN/KRR 全部全 panel。**但"未调参单种子基线 vs 多版本选型我方"是主理人漏掉的更深问题** |

### 0.2 三条最致命（详见 §2）

1. **外部轴的 "zero-shot" 是事实错误**，且外部 0.75 是 LoRA 的功劳（同项目内 36b_qonly = −0.0082 → 36c LoRA = 0.7536，Δ+0.76）。这是全部条目里唯一的诚信级风险。
2. **"我们的模型 = 两个基线的平均 + 一个不涨点的网络"**：参考行 0.3698 / 我方 0.3772 / B3(无 NN) 0.3780。
3. **KRR 一行三个字段互相打脸**：`verdict=平` | `ci95=[−0.0059,−0.0030]`（不含 0）| `p_t=0.0` | `0/5 折`。审稿人不需要仓库就能看出这张表自相矛盾。

---

## 1. 逐条复核（主理人 6 问）

### Q1 · "14 胜 / 1 平" 站不站得住？tol=0.005 是谁定的？

**判断：总结的"14"是错的（口径），tol 的出身比主理人猜的要干净，但用法不自洽。两件事要分开说——分开说对我们两边都更有利。**

#### (a) 算术还原：14 从哪来

```
真基线 14 行（A 组 4 + B 组 10）  →  flat 赢 13 / 平 1 / 丢 0
+ 参考行 ref_knr_ensemble_05 (flat 0.3698 < 0.3772) → 记 1 个"赢"
13 + 1 = 14 胜、1 平   ← 这是能得出"14 胜/1 平"的唯一算法
```

参考行在 JSON 里的 `meta.note` 是 **"0.5·kNN+0.5·ridge 诊断参考行（非 baseline 计数、非我方模型）"**。同一行，在"分母"里被排除（所以它不能算丢），在"分子"里被计入（所以凑出 14）。**这是自相矛盾的双重身份**，也是审稿人最容易一眼抓到的算术。

正确口径：**13/14 基线在 flat 上赢，1 个（KRR）平**。全 56 格（14×4）判定分布 = `赢 42 / n/a 11 / 平 2 / 丢 1`。

#### (b) tol=0.005 的出身（时间线证据 —— 这一条要替团队说清楚）

| 时间 | 文件 | 事实 |
|---|---|---|
| 2026-11-21 14:52 | `44b_5fold_check.py` | 判据原文"**领导预注册**：5 折下 NN flat 增量 ≥ **+0.005** → 主张存活"。0.005 的第一个身份是**消融存活线** |
| 2026-11-25 01:17:28 | `51b_exec_spec.md` | §6 写入"每行 verdict 逐格 赢/平(**tol=0.005**)/丢"。此处 0.005 被**搬运**成基线判平容差 |
| 2026-11-25 02:40:38 | `51b_classical_svm_rbf_results.json` | KRR 的 0.3817 才第一次出现 —— **比 tol 定死晚 83 分钟** |
| 2026-11-25 10:28:21 | `51b_baseline_comparison.json` | 主表生成 |

**结论：不能指控"tol 是为 KRR 量身定制的事后补丁"**（它早 83 分钟就写进锁定文档了）。但可以、也应该承认以下三点，它们才是真问题：

1. **0.005 从来不是"等价界"**：它是消融实验的"主张存活阈值"，是对"NN 有没有用"的决策线，与"两个模型是否实际等价"是两个不同的统计问题。搬用没有依据。
2. **它不是预注册意义上的 preregistration**：它写在领导自己的内部锁定文档里，而该文档成文时团队已看过 6 天数据。这不是外部预注册。
3. **同一绝对容差套在噪声不同的三个指标上，量纲不一致**（这是主理人问的"大样本下是否自洽"的真正答案）：

| 指标 | 配对 SE（KRR 行, n=5） | tol=0.005 相当于 | KRR 的 \|Δ\| | 现行判定 |
|---|---|---|---|---|
| flat | 0.00080 | **6.3 σ** | 0.0045 | 平 |
| sig500 | 0.00229 | **2.2 σ** | 0.0070 | **丢** |
| topk | 0.00094 | **5.3 σ** | 0.0012 | 平 |

→ 对 sig500 用的是 2.2σ 的严格尺度，对 flat 用的是 6.3σ 的宽松尺度。**"0.0045 被平掉、0.0070 被丢掉"不是任意，而是两把尺度不同的尺子并排摆在同一行里。** 这才是审稿人的落点。

#### (c) TOST：现行"平"在统计上过不了

KRR flat：Δ = −0.0045，SE = 0.00080。
- 90% CI (t, df=4) = **[−0.00619, −0.00281]**；95% CI = [−0.00671, −0.00229]（JSON 记 [−0.0059,−0.003]，见 Q3 的 bootstrap 问题）
- 等价检验要求 90% CI ⊂ (−0.005, +0.005)：**下界 −0.00619 < −0.005 → 等价性不成立**
- 要让 TOST 通过需 m ≥ **0.0062**；但 m ≥ 0.0070 时 sig500 的 0.0070 也变"平" → 该行 0 丢格。
- **⇒ 现行 (m=0.005 + 平/丢混用) 落在"两边都不自洽"的窗口里：要么 m≥0.0062（两格都平），要么承认 flat 是丢。**

#### (d) 容差敏感性（一格翻转只需 0.0025 的位移）

```
TOL=0.0000  赢39 平 0 丢3
TOL=0.0025  赢39 平 1 丢2
TOL=0.0045  赢39 平 1 丢2
TOL=0.0050  赢39 平 2 丢1   ← 现行
TOL=0.0070  赢39 平 2 丢1
TOL=0.0075  赢39 平 3 丢0   ← 零丢格（可以喊"全胜"）
TOL=0.0100  赢38 平 4 丢0
```
标题句（"14 胜/1 平" vs "全胜" vs "12 胜/2 丢"）**完全由一个未及物证的常数决定**。审稿人只要问一句"0.005 从哪来"，这套判定就失去合法性 —— 哪怕结局其实对我们有利。

### Q2 · 参考行 0.3698 的含义

**判断：这是全项目杀伤力最大的一行，而它现在被当挡箭牌用反了。**

#### (a) 实测（配对检验，我算的）

| 指标 | ours | ref(0.5kNN+0.5ridge) | Δ | t(4) | p | 胜折 |
|---|---|---|---|---|---|---|
| flat | 0.3772 | 0.3698 | **+0.0074（+2.0% 相对）** | +8.37 | **0.0011** | 5/5 |
| sig500 | 0.6266 | 0.6237 | +0.0029 | +1.47 | 0.217 | 4/5 |
| topk | 0.2832 | 0.2843 | **−0.0011** | −1.69 | 0.166 | 1/5 |

→ flat 上我们**确实显著**赢了两行 numpy（p=0.0011）。这面盾是**真的，但很薄**：+2.0% 相对。
→ **sig500 打平、topk 反而输**（点估计 0.2832 < 0.2843）。**盾牌在第三格自己漏了。** 现在的表把参考行只在 flat 一列展示，恰好藏掉了后两格 —— 这是"选择性展示"，比数字本身更伤。

#### (b) 分解：0.3772 里什么是神经的，什么不是

用 44b 的 B3 定义（`44_ablation.py:553-554`：`final = (0.5*R_full + 0.5*ridge)*scale`，即**纯检索分支、无 NN 残差**）：

```
两行 numpy（0.5·kNN + 0.5·ridge）              0.3698
+ 检索工程（STRING γ=0.5 混合检索 + 通路锚定 Q）  +0.0082  →  B3 = 0.3780
+ 神经残差 μ                                  −0.0008  →  FULL = 0.3772
────────────────────────────────────────────────────────
相对两行 numpy 的总增益                          +0.0074（+2.0%）
其中神经部分贡献                                −0.0008（负）
```

#### (c) 审稿人会提的三个致命问题（按顺序）

1. *"Your model is the average of two of your own baselines plus a neural residual that subtracts. What is the scientific claim?"*
   → 挡箭牌：论文已经改叙事为 det/σ（44b `nn_survives=false`）。**挡得住一半** —— 但前提是 §4.2 里不能再有任何"predictive performance"的胜利语。
2. *"Your own ablation B3 (no neural residual, 0.3780) beats the model you publish (0.3772). Why publish the worse configuration?"*
   → **挡不住**。这条必须正面回答（B3 与 FULL 共享同一训练态、B3 没有 μ 所以无法输出 σ/det 校准量；或干脆把 B3 设为主模型）。**现在文档里一个字都没有。**
3. *"Beating ridge by 0.0435 and beating kNN by 0.0275 is the same win twice: you ensembled them. Counting it as 2 of 14 defeated baselines double-counts."*
   → **挡不住**。14 个"被击败基线"里有 2 个是模型的原料。诚实的独立模型类别计数是 12，且最强的独立对手（KRR）没被击败。

#### (d) 更深一层（主理人没提）

`flat_cens`（删失子集诊断）= **0.2797**，远低于 0.3772，且从没进主表。若审稿人问"你的 0.3772 有多少来自高方差行"，主表答不了。

### Q3 · Holm / p=0.0 / n=5 的最小 p

**判断：0.0 不可信、不可辩护 —— 但更要紧的是，这一列里还有三处比 0.0 更严重的错。**

#### (a) n=5 的最小可能 p（主理人直接要的数值）

| 方法 | n=5 双侧最小 p | 说明 |
|---|---|---|
| 符号检验（5/5 同号） | **2/2^5 = 0.0625** | 精确 |
| Wilcoxon 符号秩 | **2/32 = 0.0625** | W=0 时；n=5 时精确分布只有 32 种符号组合 |
| t(df=4) | 无硬下限；p<0.05 需 \|t\|>2.776，p<0.001 需 \|t\|>**8.610** | 参数法，可任意小 |
| 正态近似（代码所用） | 无硬下限 | — |

**⇒ 非参数法下 n=5 根本给不出 0.0625 以下的 p。任何"p 精确到 0"的说法在 n=5 的非参数框架里是不可能的。**

#### (b) 0.0 的真实成因：浮点饱和，不是"极显著"

`math.erf(z)` 在 float64 下**首次饱和为精确 1.0 的 z ≈ 5.84**。代码 `0.5*(1-erf(z))` 里 z = |t|/√2，故 **|t| ≳ 8.26（即 Cohen's d ≳ 3.69）时必然精确返回 0.0**。
→ 14 行里 **13 行**超过该阈值（ridge 的 d=34.46 是纯下溢）。规范写法：`p < 1e-4` 或 `p < 0.001`，**永远不写 0.000 / 0.0**。

#### (c) 三处比 0.0 更严重的错（主理人漏了）

1. **`p_t` 是单侧正态 p，被当双侧报。**
   `p_t = 0.5*(1-erf(|t|/√2)) = 1-Φ(|t|)` = **单侧**。双侧应为 2×。全部 p 值系统性偏小一倍。
2. **注释写"Nadeau-Bengio 近似：fold 重叠 → 有效样本折半"，实现里没有任何 NB 校正。**
   真正的 NB 要用 `Var = (1/n + n_te/n_tr)·σ²` 的 t 检验。这里就是裸正态。**名不符实的技术声明**，比数字错更难看（NB 校正会把 SE 抬高约 12%，方向上对我们不利但幅度小）。
3. **`p_wilcoxon` 是伪造的。**
   `p_w = 0.5 if d_sd == 0 else float(min(1.0, p_t))` —— 它**就是 p_t 的副本**。14 行里 p_wilcoxon 与 p_t 逐位相同。draft 的 Table 2 有一整列 **"p_Wilcoxon (recorded)"** 全部印 0.0。**这一列不是 Wilcoxon 检验的结果，是把上一列抄了一遍。** 审稿人只要看代码就是学术诚信问题。

#### (d) 用正确方法重算（t(4) 双侧 + Holm×14）

| 基线 | Δ | t | p_code | **正确 p_t(4)** | **p_Holm** | 判定 |
|---|---|---|---|---|---|---|
| ridge | +0.0435 | 77.05 | 0.0 | 1.7e-07 | <0.0001 | 显著赢 |
| el_perturb | +0.1128 | 28.03 | 0.0 | 9.6e-06 | 0.0001 | 显著赢 |
| lr | +0.2222 | 27.45 | 0.0 | 1.0e-05 | 0.0001 | 显著赢 |
| scgen | +0.2856 | 25.84 | 0.0 | 1.3e-05 | 0.0001 | 显著赢 |
| scdiffu / xgboost / lgbm / rf / gcn / scgenept / enet | +0.16~0.27 | 20.8~24.2 | 0.0 | 1.7e-05~3.2e-05 | 0.0002 | 显著赢 |
| mlp | +0.1977 | 12.84 | 0.0 | 2.1e-04 | 0.0006 | 显著赢 |
| knn | +0.0275 | 11.65 | 0.0 | 3.1e-04 | 0.0006 | 显著赢 |
| **svm_rbf (KRR)** | **−0.0045** | **−5.66** | **0.0** | **0.0048** | **0.0048** | **显著输（Holm 后仍显著）** |

> ⚠ **v2 更正（2026-11-26）**：本表首版把 KRR 的 p_Holm 写成 0.067，那是我误用 Bonferroni 界 `min(1,14p)` 的结果。**Holm 是逐步下降法**：14 个 p 升序后第 i 个乘 `(m−i+1)`；KRR 的 raw p 是本族**最大**的，乘数为 **1**，故 `p_Holm = p_raw = 0.0048`。**KRR 在 Holm 后依然显著优于我们。** 详见 §7.6。

**关键结论（v2 更正后）**：把统计改对之后，**KRR 在 flat 与 sig500 上仍显著优于我们（Holm 后 p=0.0048 / 0.0378），仅在 topk 上与我们统计等价（TOST 通过）**。按 draft 自己写的 "Holm gate is the primary decision rule"，KRR 行必须写 **"significantly better on flat and sig500; equivalent on topk; we do not claim a win over KRR"**。
→ 现在是 `p=0.0 + verdict=平` 的写法：**既把"显著输"伪装成"平"，又把 p 报成 0.0**。这一格是全表最危险的，因为它同时错了两层。**改对之后我方在 flat/sig500 上失去这一格，但换回"全部结论可复核"；而其余 13 个基线 × 3 指标 = 39 格全部 Holm 后显著劣于我方（最大 p 仅 0.0024），原稿这 28 格原本一个检验都没有。**

#### (e) KRR 行三指标全套重算（我算的，主表没有）

| 指标 | 逐折差（ours−KRR） | Δ | t(4) | p | 胜折 | **p_Holm** | 诚实判定 |
|---|---|---|---|---|---|---|---|
| flat | −.0038/−.0047/−.0019/−.0064/−.0059 | −0.0045 | −5.66 | 0.0048 | **0/5** | **0.0048** | **显著输**（Holm 后仍显著） |
| sig500 | −.0037/−.0098/+.0004/−.0113/−.0106 | −0.0070 | −3.06 | **0.0378** | 1/5 | **0.0378** | **显著输**（Holm 后仍显著） |
| topk | −.0027/−.0002/+.0018/−.0014/−.0035 | −0.0012 | −1.28 | 0.270 | 4/5 | 0.270 | 不显著 + **TOST@0.005 等价** |

→ 正确的一句话：*"KRR significantly outperforms CaliPert on flat (Δ=−0.0045, p=0.005, Holm=0.005, 0/5 folds) and sig500 (Δ=−0.0070, p=0.038, Holm=0.038, 1/5), and is statistically equivalent on topk (p=0.27; TOST at a 0.005 margin passes). We do not claim a win over KRR; our contribution relative to it is the detection/triage axis, not raw predictive accuracy."*
**这句话是唯一经打的三格口径**，而且它与 44b 的 `nn_survives=false` 完全自洽 —— 承认输给 KRR 不伤叙事，硬说"不显著"才破。

#### (f) bootstrap CI 在 n=5 下反保守

JSON 的 CI 用 5 折 bootstrap 2000 次。n=5 时百分位 bootstrap 的宽度由 5 个点的经验分布决定，**系统性地窄于 t 区间**：KRR flat 记 [−0.0059,−0.0030]，而 t(4) 95% 区间是 [−0.0067,−0.0023]。宽度差 44%。n=5 的 bootstrap CI 不具覆盖性，应改报 t 区间或 BCa 并注明。

### Q4 · det 轴的比较集是否被人为缩小

**判断：成立。而且比"人为缩小"更严重 —— 它把最强的对照也低估了。**

#### (a) 关键逻辑：det 标签是 GT 定义的，任何模型都能打分

`14_v5_combo.py:86`：`det_label = (|abs(dY)| / floor > 3.0)`，其中 `floor = max(ctrl_std, 1e-3)`。检出率 **5.59%**（2273×8563 里）。
→ **一个模型只要输出 ŷ，`|ŷ|` 就是一个合法的 cell 级 det 打分。** 不需要"det 头"。所以"11/14 基线无 det 头 → n/a"在方法论上是**类别错误**：它不是基线的属性，是我们评不评的选择。

#### (b) 我把全部 15 个模型算完了（40 秒，纯 CPU 算术）

`|ŷ|` 排序的 cell 级 det AUROC（5 折均值；与官方 det 头同口径、同折、同标签）：

| 模型 | det AUROC (\|ŷ\| readout) | 主表当前 det 格 |
|---|---|---|
| **CaliPert 官方 det 头** | **0.852** | 0.852 |
| CaliPert \|ŷ\| readout | **0.7804** | —（没人算过） |
| **svm_rbf (KRR) \|ŷ\|** | **0.7800** | **n/a（无 det 头）** |
| ref knr_ensemble_05 \|ŷ\| | 0.7779 | n/a |
| knn \|ŷ\| | 0.7681 | 0.6317（vote 代理） |
| ridge \|ŷ\| | 0.7577 | 0.7525（reg 代理，**低于自己的 readout**） |
| rf \|ŷ\| | 0.7206 | n/a |
| **零参数基因先验（train-fold 检出频率）** | **0.6929** | 不存在（**超过 10/14 基线的免费读出**；复现 Crow et al., PNAS 2019 "DE prior 即达 AUROC ~0.8" 的量级效应，见 §7.8(c) macro=0.500） |
| el_perturb \|ŷ\| | 0.6864 | n/a |
| elasticnet \|ŷ\| | 0.6473 | n/a |
| gcn \|ŷ\| | 0.6435 | n/a |
| mlp \|ŷ\| | 0.6340 | n/a |
| lightgbm \|ŷ\| | 0.6163 | n/a |
| xgboost \|ŷ\| | 0.6146 | **NaN → 被判"赢"** |
| lr \|ŷ\| | 0.6084 | n/a |
| scgen \|ŷ\| | 0.5493 | n/a |
| scgenept \|ŷ\| | 0.5407 | n/a |
| scdiffu \|ŷ\| | 0.5029 | n/a |
| （基因 ctrl_std 单向量） | 0.4734 | 不存在 |

#### (c) 三个杀伤结论

1. **"11/14 n/a" 是构造选择**：15/15 都能打分，我 40 秒做完。审稿人问"为什么只有 3 个对照"，没有答案。
2. **选用的最强对照被低估**：论文用 `ridge_det_reg = 0.7525`，而 ridge 自己的 `|ŷ|` readout = **0.7577**，比它**高 0.0052**。也就是说，我们手工构造的"公平代理"比免费的读出更差 —— 这会让 Δ+0.0995 看起来比真实值大。**这是唯一一处"代理选择偏向我方"的硬证据。**
3. **换成同读出比较，det 优势归零**：
   - 头 vs 头/代理（论文口径）：0.852 vs 0.7525 → **+0.0995**，t=6.39，p=0.0031，5/5 ✔（统计上成立）
   - **readout vs readout（公平口径）**：0.7804 vs 0.7800（KRR）→ **+0.0004**，t=0.365，**p=0.73**，3/5 ✘（归零）
   - 头 vs 免费读出：0.852 vs 0.7800 → **+0.0720**，t=4.72，p=0.0091，5/5 ✔
   - 头 vs 零参数基因先验：0.852 vs 0.6929 → **+0.1591**，t=10.50，p=0.0005，5/5 ✔

#### (d) 更公平的 det 对照应该包含什么（可直接执行，全部零新训练）

| 类别 | 对照 | 我方是否已有数字 | 成本 |
|---|---|---|---|
| 零参数 | 基因检出频率先验（train-fold） | ✅ 我已算 **0.6929**（代码里 `03b_train_v2.py:162 sig_rate` 早就有） | 0 |
| 零参数 | 基因 ctrl_std 单向量 | ✅ 0.4734 | 0 |
| 免费读出 | 全 15 模型 `\|ŷ\|` 排序 | ✅ 已算（上表） | 40 秒 |
| 免费读出 | `\|ŷ\|` 行内 z 标准化版本 | ✅ 已算（普遍更低，0.68 量级） | 0 |
| 监督头 | closed-form ridge det 回归 | ✅ 0.7525 | 已有 |
| 监督头 | 每个基线各配一个 closed-form det 头（同一 X、同一折） | ❌ | 每模型数秒 |
| 模型分歧 | 跨模型 bootstrap / 集成方差 | ❌ | 数分钟 |
| 邻居 | kNN-vote（k=10 邻居 det 占比） | ✅ 0.6317 | 已有 |

**建议表结构（两张，别混）**：
- 列 A「free magnitude readout（15 行全有）」：ours 0.7804 / KRR 0.7800 / knr 0.7779 / … / scdiffu 0.5029，+ gene prior 0.6929。
- 列 B「supervised detection head（仅 2 行有）」：ours 0.852 / ridge closed-form 0.7525。
- 主张句改成："一个受监督的检测头比任何模型都能免费获得的幅度读出高 **+0.072 AUROC**（p=0.009，5/5 折），比零参数基因先验高 **+0.159**。"—— **这句话我复核过，站得住，而且比现在的"11/14 无头"强。**

### Q5 · 外部集不对称

**判断：定性要往上提一级。这不是"不对称"，是"声明错误"，是全表唯一有撤稿风险的条目。**

#### (a) 三处文本写了 "zero-shot"

| 位置 | 原文 |
|---|---|
| `51b_section4_draft.md:21-23` | "Frangieh (242 targets, 8331 common genes, **zero-shot**) and RPE1 (... **zero-shot**)" |
| `51b_section4_draft.md:116` | "Our **zero-shot** scores: Frangieh 0.7342 and RPE1 0.7536." |
| `51b_report.md:7` | "外部**零样本** frangieh 0.7342 / rpe1 0.7536" |

#### (b) 项目自己的文件直接推翻它

- `51_baseline_common.py:41`：`"rpe1_e1_fewshot_flat_te": 0.7536,  # 36c lr1e-3 rank16` —— 键名里写着 **fewshot**。
- `HANDOFF.md §0`：外部"（36c few-shot LoRA，**非零样本**——P1 待修措辞）"。
- `36c_lora_rpe1_results.json`：`ft_rows: 1108 / te_rows: 1198` —— **同一数据集内行切分的有监督微调**；`protocol` 明写 "Q/det_head/s_a/s_b unfrozen"。

#### (c) 更致命：那 0.75 是 LoRA 的功劳，不是 CaliPert 的

同一份 `36c_lora_rpe1_results.json` 的 `references`：
```
36b_qonly（做同样 few-shot 但不加 LoRA）  rpe1 = −0.0082
36c （加 LoRA rank16）                    rpe1 = +0.7536
                                         Δ = +0.7618
```
→ 在**同一 RPE1 切分、同一协议**下，模型本体只有 −0.0082，LoRA 一挂就是 0.7536。**外部那个数字度量的是"在目标域上做有监督适配"，与 CaliPert 的架构无关。**

#### (d) 而且那是个被自己验收判死的臂

| 项 | 值 |
|---|---|
| 内部 K562（微调前 → 微调后） | 0.4009 → **0.2607** |
| forgetting | **0.1402**（验收线 `forget_delta_max: 0.03`） |
| `forget_pass` | **false** |
| verdict 原文 | "**TRADEOFF: flat 达标但遗忘超标**" |
| 同臂 rank8 / rank32 | 0.7539 / 0.7952，forgetting 0.1354 / 0.1303，**全部 forget_pass=false** |

**⇒ 主表 `CALIPERT-OURS` 一行的内部 0.3772 与外部 0.7536 来自两个不同检查点；且产出 0.7536 的那个检查点，在自己的内部基准上只有 0.2607 —— 比 ridge(0.3337) 还差。** 一张表的同一行混了两个模型状态，这是"两模型一表"。

#### (e) §4.4 那句"任何统计校正都无法解释"被自家文件证伪

draft 原文：*"The gap ... is 0.6314 to 0.8189 ... a gap no statistical correction can plausibly explain away."*
→ 解释它的东西就在仓库里：**LoRA（+0.76，见 36b/36c 对照）**。这句话必须删。删不掉的话，它会是 R2 的第一条 major。

#### (e2) 追加机制（2026-11-26 交叉复核新增，把 K1 再升一级）：外部检索是**转导的**

我读了 `44c_string_check.py:222-240` 的 `make_ra_retriever`：

```python
valsB = lt_ext                          # ← 外部集自身真值 dY 的 latent
adjB  = adj_ext_ext_t                   # ← 外部集内部邻接
libA_n = normalize(xg[tr_t])            # ← K562 训练折
val_all = torch.cat([lt[tr_t], valsB])  # ← 检索值库 = 训练真值 ∪ 全部外部真值
self_mask[i, int(pp)] = True            # ← 只 mask 自己那一行
```

Frangieh 伪 bulk 是 **242 组 × 1 行**（`frangieh_pseudobulk_xsec.npz`: dY (242, 22097)），所以"只 mask 自己"= mask 自己的靶 —— **不是自泄漏**。但检索值库 `val_all` 里放着**其余 241 个外部靶的真值**：预测靶 i 时，模型会对"与 i 最像的几个外部靶"的**真值 dY** 做加权平均。
→ 这是**转导（transductive）**：测试集内其他样本的标签参与了对本样本的预测。不是作弊，但**绝对不是"zero-shot"、也不是 inductive**，而且**基线没有这个通道**。
→ 所以外部 0.65 的差至少由四条"许可"叠加而成（详见 §7.2），量纲只解释其中很小一部分（数据侧独立测算：1/17）。

#### (f) 挡箭牌：没有

唯一出路是三条同时做：(i) 全表删 "zero-shot" 字样，改成 "supervised few-shot (1108 in-domain rows) vs zero-shot baselines"；(ii) 给 ridge/KRR/MLP 同样 1108 行微调跑一遍（CPU 分钟级）作为"同监督"对照 —— 这才是真对照；(iii) 若 (ii) 的差距塌了，就把外部轴降级为 limitations 的一小段（"few-shot 适配的上界"），不要写"碾压"。
另外 A 组外部数字本身也是 straw man：scGenePT 3136/3441（**91%**）目标词表 miss 回退 0、el_perturb 196/242（**81%**）回退 —— 其"近零"是构造出来的，不是测出来的。

### Q6 · subset / CPU 例外清单：削弱还是加强？"全胜"是否会变成"条件全胜"？

**判断：削弱方向成立（不是加强），但不威胁结论；真正的软肋是主理人没列的第四条 —— 基线未调参。**

#### (a) 方向：全部是削弱

| 例外 | 机制 | 方向 |
|---|---|---|
| xgboost top-300 | 8563 维 flatten 相关里 8263 维被常数填充 → 分母被无信息维度稀释 | **削弱** |
| lightgbm 300/8563 + 行均值 | 同上，常数行均值对 Spearman 贡献 ≈ ties | **削弱** |
| rf 32 树 | 32 树 ≈ 500 树的 95-97%，影响小 | 轻微削弱 |
| rf/lightgbm CPU | 只影响 wall time，不影响数值 | 中性 |

#### (b) 为什么不威胁结论

- 树族天花板由**全 panel 的 rf 0.2836** 界定；即使 xgb/lgbm 修好到 rf 水平，仍比我方差 **0.0936**。
- 真正逼近我方的 ridge(0.3337)、kNN(0.3497)、**KRR(0.3817)** 全部**全 panel、无 subset、无 CPU 例外、CUDA**。
- ⇒ **"subset 例外掩盖了一个被打残的冠军"这个指控不成立**，因为冠军（KRR）没被打残，而且它赢我们。

#### (c) 但如果我是被削弱的一方，我的 rebuttal 会这么写

> ① 请把 xgb/lgbm 整 panel 重跑。你们自认 >25min/折 —— 那是你们的机器；我一夜能跑完，而你们的主结论是"打败所有 baseline"，这个举证责任在你们。
> ② 请对 scGenePT / el_perturb 用其**原生词表**评估，或明确写"A 组不可评"，不要把 91% 的词表 miss 当作"BLM 不行"。
> ③ 请给 KRR 一行加**正式等价性检验**（你们现在的"平"没有检验）。
> ④ 请说明你们给每个基线调过几个超参。

#### (d) 第 ④ 条是我加的，也是最软的一处

`51_baseline_common.py` 里 B 组的配置是 v4 默认值：ridge `alpha=10`、kNN `k=10`、KRR `γ=1.0`、xgb `30 树 d4`、lgbm `50 树`、enet `alpha=0.1,l1=0.5` —— **没有任何一个是搜出来的**；我方则是 v1→v8 多版本迭代、EXP-34 三臂选型后的最优配置。
审稿人一问"你给 KRR 调过 γ 吗"，如果答"没有"，那么"KRR 已经赢我们 0.0045"就会变成"调过之后会赢更多"。**这是唯一一处"单种子未调参对照 vs 多轮选型模型"的公平性缺陷，且方向对我们不利。**

---

## 2. 致命伤清单（按审稿人杀伤力排序）

| # | 审稿人原话式（一句） | 我方现成挡箭牌 | 挡不挡得住 |
|---|---|---|---|
| **K1** | "Sec 4.4 calls these results zero-shot, yet `rpe1_e1_fewshot_flat_te` is a LoRA fine-tune on 1108 in-domain rows, and the same checkpoint scores 0.2607 on K562 with forgetting 0.1402 against your own 0.03 acceptance bar. Which model is in that row?" | 无。只能改措辞 + 加同监督对照 | **挡不住**（诚信级） |
| **K2** | "Your model is the average of two of your baselines plus a neural residual that *subtracts* 0.0008 — and your own ablation B3 (no NN, 0.3780) beats the published model (0.3772). What exactly am I being asked to prefer?" | 44b 已改叙事为 det/σ；可强调 B3 无 μ 故无校准输出 | **挡不住**（需正面回应，现在是空白） |
| **K3** | "For KRR your table reports verdict='tie', CI=[−0.0059,−0.0030] (excludes 0), p_t=0.0 and 0/5 folds won. Three of those four statements cannot all be true." | 可以说"tol 是描述性容差、非检验"——但表里同时放了 CI 和 p | **挡不住**（表内自证） |
| **K4** | "Every p in Table 2 is 0.000, in a Wilcoxon column that your code computes as `min(1, p_t)`, from a 'Nadeau-Bengio' routine that contains no Nadeau-Bengio correction. With n=5 folds the smallest attainable nonparametric p is 0.0625." | 无。数字是真的大，但报法全错 | **挡不住**（一看代码即沦陷） |
| **K5** | "You report detection AUROC for only 3 of 14 baselines. I ranked all 14 by |ŷ| in one minute: your advantage over KRR is 0.0004 (p=0.73), and your chosen ridge proxy (0.7525) is worse than ridge's own |ŷ| (0.7577)." | 可改报"head vs free readout = +0.072"，站得住 | **半挡**（改结构可挡，不改就死） |
| **K6** | "A zero-parameter gene-frequency prior reaches 0.6929 — 55% of your detection head's excess over chance. Your 'blue ocean' is mostly 'which genes respond at all'." | 头 vs 先验 +0.159（p=0.0005，5/5），可正面列 | **半挡**（需补行） |
| **K7** | "13 baseline wins plus one diagnostic row you explicitly label 'not counted' equals 14. Your numerator borrows from your denominator's exclusion." | 无 | **挡不住**（算术） |
| **K8** | "Your numpy straw-man (0.5·kNN+0.5·ridge) also beats you on topk (0.2843 vs 0.2832) and ties sig500. You displayed only the one column where you win." | 可以说 topk 差异不显著(p=0.17) | **半挡**（数字可挡，选择性展示挡不住） |
| **K9** | "The xgboost detection cell reads `NaN` and your JSON records its verdict as **win**, because `NaN > 0.852` is False. Your own spec §6 says 'n/a, 禁 0.0 冒充赢'." | 无（draft 已写成 "det NaN"，但 JSON 是"赢"） | **挡不住**（spec 自我违规） |
| **K10** | "You assign 56 verdicts but run 14 tests — all on flat. sig500, topk and det cells carry no statistical support whatsoever." | 可补（我已把 KRR 三指标和 det 轴全算好） | **半挡**（补算即可） |
| **K11** | "All baselines use v4 default hyperparameters and a single seed; your model went through eight versions and a 3-arm selection. And KRR still wins. What happens if you tune KRR's γ?" | 可说 ridge/kNN 默认值已近最优 | **半挡**（要承认） |
| **K12** | "scGenePT misses 91% of targets in your vocabulary and el_perturb falls back on 81% — then you report their near-zero as a scientific finding ('what happens when a BLM is pushed outside its vocabulary')." | 已如实留痕 fallback 数 | **半挡**（留痕不等于可比） |
| **K13** | "Two of ten classical baselines are subset-trained on 300/8563 genes and one uses 32 trees. Your margin over the tree family is measured against crippled trees." | 树族天花板 = 全 panel rf 0.2836；冠军 KRR 未削弱 | **挡得住** ✔ |
| **K14** | "B3's det AUROC equals FULL's exactly (0.852 = 0.852) — because it's the same network, same `dl_te`. You cite that as evidence the detection value survives without the NN. And your Figure 1 caption claims 'no per-fold AUROC detail' when `19_v7_results.json` contains per-fold AUCs [0.8747, 0.8530, 0.7941, 0.8724, 0.8658]." | 无 | **挡不住**（恒等式当证据 + caption 与仓库矛盾） |

---

## 3. 容差 / 统计门 定量复核（汇总）

### 3.1 一句话总账

| 项 | 现值 | 正确值 | 后果 |
|---|---|---|---|
| 平局容差 | 0.005（搬自消融线） | 无（或预先注册的等价界 + TOST） | 6.3σ/2.2σ/5.3σ 三尺度混用 |
| p_t 分布 | 单侧正态 | 双侧 t(4) | 系统性偏小（KRR 行差 3×10⁵ 倍） |
| Nadeau-Bengio | 注释声称 | 未实现 | 名不符实 |
| p_Wilcoxon | `min(1,p_t)` | 真做 Wilcoxon（n=5 最小 0.0625） | **伪统计量** |
| p 显示 | 0.0 | p<1e-4 | 浮点下溢当成 0 报 |
| Holm | 全 0.0 | 13 行 ≤0.0006 / **KRR 0.0048（显著）** | 现在等于把"显著输"写成"平" |
| CI | n=5 bootstrap | t(4) 区间（或 BCa） | 反保守，宽度少 44% |
| 检验覆盖 | 14 检验 / 56 判定 | 至少 3 指标 × 14 | 28 格无支撑 |
| det 对照 | 3 个（1 个坏） | 15 个 readout + 2 个头 + 2 先验 | 比较集选择性 |

### 3.2 n=5 的 p 值下限（直接回答）

```
非参数（符号检验 / Wilcoxon）：p_min = 2/2^5 = 0.0625        ← 硬下限
参数 t(4)：无硬下限；p<0.05 ⇔ |t|>2.776；p<0.001 ⇔ |t|>8.610
正态近似 + float64：|t| ≳ 8.26 时 0.5*(1-erf(|t|/√2)) 精确返回 0.0  ← 13/14 行落此
```

### 3.3 参考行 vs 我方（挡箭牌实测）

```
flat    +0.0074 (+2.0% rel)  t=+8.37  p=0.0011  5/5  ✔ 挡得住
sig500  +0.0029              t=+1.47  p=0.217   4/5  ✘ 挡不住（平）
topk    −0.0011              t=−1.69  p=0.166   1/5  ✘ 反向（我们输）
```

### 3.4 det 轴（我实算，见 `team_audit_detaxis.json`）

```
head(0.852) vs ridge closed-form(0.7525)  +0.0995  t=6.39  p=0.0031  5/5  ✔ 论文口径成立
readout(0.7804) vs KRR readout(0.7800)    +0.0004  t=0.37  p=0.734   3/5  ✘ 同读出归零
head(0.852) vs KRR readout(0.7800)        +0.0720  t=4.72  p=0.0091  5/5  ✔ 建议改报这个
head(0.852) vs 基因先验(0.6929)           +0.1591  t=10.50 p=0.0005  5/5  ✔ 建议补这一行
超额分解：基因先验占 54.8% / 自身 |ŷ| 读出占 79.7%（相对 0.5 基线）
```

### 3.5 我新算出、主表里没有的数（建议全部进稿或进 supplement）

1. 全 15 模型 `|ŷ|` det readout 表（§Q4）
2. 零参数基因先验 det = **0.6929**（`03b_train_v2.py:162 sig_rate` 早就算过，只是没进表）
3. 基因 ctrl_std 单向量 det = 0.4734
4. KRR 三指标配对检验（flat p=0.0048 / sig500 p=0.038 / topk p=0.27；**Holm 后 flat 与 sig500 仍显著**，topk 等价）
5. 参考行三指标配对检验（+0.0074 / +0.0029 / −0.0011）
6. det 轴两两配对检验（4 组）
7. `flat_cens` = 0.2797（删失子集诊断，未进主表）
8. 我方 5 折 flat 的 fold-level SD = 0.0358（说明 fold 噪声是我方与 KRR 差距的 8 倍 —— 这是"我们的差距小于折间噪声"这一辩解的定量基础，但注意配对 SE 只有 0.0008，所以它**不能**用来支持"平"）

---

## 4. 若只能修 3 件事

### 【第 1 件】外部轴：删掉"zero-shot"，换成同监督对照；否则降级为 limitations

**动作（零新训练 → 一晚上）：**
1. 全库全文删 "zero-shot / 零样本" 用于我方外部数字（draft §4.1/§4.4、`51b_report.md:7`、JSON 里的 `frangieh_zs`/`rpe1_zs` 键名建议改为 `frangieh_fewshot`/`rpe1_fewshot`）。
2. 实测句改成："ours: supervised few-shot LoRA on 1108 in-domain rows (36c); baselines: zero-shot. This is an adaptation-level contrast, not a like-for-like model comparison."
3. **补一格决定性的对照**：给 ridge / KRR / MLP 同样的 1108 行做闭式/少量迭代微调，在同样 1198 行测。（CPU 分钟级；若 ridge 微调后也到 0.5-0.7，则"碾压 0.65"这句话自动消失——那就不要写它。）
4. 若 (3) 后差距不显著 → 直接把外部轴从"main result"降为 limitations 的一段："we report an upper bound of cross-cell-line adaptability; it does not isolate architecture."
5. 同时把 K562 遗忘数（0.4009→0.2607，forgetting 0.1402 vs 0.03 验收线）**主动写进 §4.6 flags**。主动披露 = 挡箭牌；被别人挖出来 = 撤稿风险。

**为什么排第一**：这是唯一一条"可被项目内文件直接推翻"的陈述，性质不是方法争议而是事实错误。

### 【第 2 件】统计门整列重做（用"可复核"换掉"好看"）

**动作（零新实验，纯重算，1 小时）：**
1. `p_t` → 双侧 t(df=4)；`p_wilcoxon` → 真做（或整列删除，别留伪列）；删掉 "Nadeau-Bengio" 字样（或真实现）。
2. `p` 一律报 `p<1e-4`，禁止 0.0。
3. **Holm 要用逐步下降法，不是乘 14**：13 个基线在**三个指标上全部** Holm 后显著劣于我方（39 格，最大 p 仅 0.0024）；**KRR flat p_Holm = 0.0048（显著）、sig500 = 0.0378（显著）、topk = 0.270（不显著）**。
4. **KRR 行改成三指标口径**：flat −0.0045（t=−5.66, Holm 0.0048, 0/5 折）/ sig500 −0.0070（t=−3.06, Holm 0.0378, 1/5）/ topk −0.0012（t=−1.28, Holm 0.270, TOST@0.005 通过）。结论句：*"KRR significantly outperforms CaliPert on flat and sig500; the two are statistically equivalent on topk. We do not claim a win over KRR."*
5. **删掉 `TOL` 判平**，或者：把它降级为"descriptive band"、明确写"not a test"，并且**同时**报告 TOST（m=0.005 下不成立）。
6. **"14 胜/1 平" → "13/14 baselines beaten on flat; KRR not beaten on flat or sig500"**，把参考行从分子里清出去（它只在 flat 一列、且要同时给出 sig500/topk 两格）。
7. **xgboost det：NaN → `n/a (degenerate proxy)`**，verdict 必须不是"赢"。顺手修那个 proxy（train 用二值 `mean(1)>0.5`、test 用连续 `mean(1)` —— 训练/测试标签口径不一致，是 fold0 AUC=0.0 与 2 折 NaN 的根因）。

**为什么排第二**：现在是"`p=0.0` + `verdict=平`"——**同一格错了两次**（把显著输伪装成平，又把 p 报成 0.0）。改对之后我方失去 KRR 的 flat/sig500 两格，但换到的是：**39 格（13 基线 × 3 指标）有真检验支撑**（原稿 28 格零检验）、**全部数字任何审稿人 30 秒可复核**、以及**口径与 44b 的 `nn_survives=false` 自洽**。这是拿"好看"换"经打"，不是拿"经打"换"好看"。

### 【第 3 件】det 轴补全 readout 列，把主张从"11/14 无头"换成"头 vs 免费读出 = +0.072"

**动作（数字我已经算好，直接用；零新训练）：**
1. 表加**列 A：free magnitude readout（15 行全有）**（我 §Q4 的表，含 KRR 0.7800 / knr 0.7779 / rf 0.7206 …）。
2. 表加**两个零参数行**：基因检出频率先验 0.6929、ctrl_std 0.4734（直接写在正文，说明 det 的绝对地板）。
3. 表保留**列 B：supervised head（2 行）**：ours 0.852 / ridge closed-form 0.7525。
4. 主张句改成："A supervised detection head adds **+0.072 AUROC** over the free magnitude readout that every model gets (p=0.009, 5/5 folds) and **+0.159** over a zero-parameter gene-frequency prior (p=0.0005, 5/5)."
5. 顺手修两处：`ridge_det_reg`(0.7525) 应同时给 ridge 的 `|ŷ|`(0.7577)，否则"最强代理"是低估的；Figure 1 caption 里"no per-fold AUROC detail"是错的（`19_v7` 有逐折），改成"per-fold values in Supplement"。
6. 删掉 "det 0.852 = B3 det 0.852 故 NN 的价值在 det" 这类表述 —— 那是同一次 `dl_te` 输出的恒等式。

**为什么排第三**：det 是论文唯一真正的差异化，它**确实成立**（+0.072 / +0.159 都过 5/5 折与 p<0.01），但现在用了最容易被攻破的呈现方式（3 个对照 + 1 个坏 + 1 个被低估）。改成 readout 全表后，攻击面消失、结论不变。

### 附加：第 4 件（不改就是自杀，但不占 3 件名额，因为它是叙事而不是数字）

在 §4.2 正文里**主动写**："our model exceeds a 0.5·kNN+0.5·ridge linear ensemble by +0.0074 (+2.0% relative, p=0.001) on flat, ties on sig500, and is 0.0011 lower on topk; the neural residual contributes −0.0008. Our contribution is therefore (i) retrieval engineering (+0.0082) and (ii) a supervised detection head (+0.072 over free readout), not raw predictive superiority."
**先说 = 免疫；等人问 = 致命。** 而且这句话现在就可以写，因为 44b 已经判了 `nn_survives=false`。

---

## 5. 可直接用的 rebuttal 三句（复核过的真话）

1. **关于"两行 numpy"**："Our flat gain over the 0.5·kNN+0.5·ridge ensemble is +0.0074 (+2.0% relative), and it is statistically real (paired t(4)=8.37, p=0.0011, 5/5 folds), though small; on sig500 and topk we are statistically indistinguishable from it. We state this in §4.2 rather than hiding it — and we note the neural residual contributes −0.0008, which is precisely why we relocated the contribution claim to the detection axis."
2. **关于 det 比较集**："We now report a detection score for all 15 models using the free magnitude readout (|ŷ| ranking), plus a zero-parameter gene-frequency prior (AUROC 0.693). Against the free readout our supervised head gains +0.072 (p=0.009, 5/5), and against the gene prior +0.159 (p=0.0005, 5/5). Readout-versus-readout, KRR is indistinguishable from us (0.7800 vs 0.7804, p=0.73) — we say so explicitly."
3. **关于 KRR**："KRR-RBF is the one baseline not beaten: flat −0.0045 (t(4)=−5.66, p=0.0048, Holm p=0.0048, 0/5 folds), sig500 −0.0070 (t(4)=−3.06, p=0.0378, Holm p=0.0378, 1/5), topk −0.0012 (p=0.270, Holm p=0.270; TOST at a 0.005 margin passes). KRR is significantly better on flat and sig500 and statistically equivalent on topk. We do not claim a win over KRR; against the strongest baseline our contribution is the detection/triage axis, not raw predictive accuracy."

---

## 6. 复现与产物

| 脚本 | 做了什么 | 输出 |
|---|---|---|
| `team_audit_calc.py` | TOL 敏感性、判定计数、参考行、NaN 陷阱、det 覆盖 | stdout |
| `team_audit_calc2.py` | p 值重算（t(4)/Holm）、erf 饱和阈值、TOST、n=5 下限、参考行三指标 | stdout |
| `team_audit_detaxis.py` | 15 模型 `\|ŷ\|` det readout + 3 个零参数先验 | `team_audit_detaxis.json` |

全部只读 `51b_baseline_comparison.json` / `51b_classical_*_results.json` / `51b_preds/*.npz` / `D:\CaliPert\embed\prepared\train_tensors.npz`；**未写任何受保护文件**。

### 未覆盖 / 需要主理人裁决的三点

1. **我无法判断 `frangieh_gamma0_sota_all152`(0.7342) 的适配级别**（是否也是 LoRA）。HANDOFF §0 把它和 rpe1 一起归为"36c few-shot LoRA"，但 44c 的产出链我没追。若它其实是零样本，则 frangieh 那一格可保留、rpe1 那一格必须改。**请数据工程师确认。**
2. **【已裁决】** "声称赢"的门槛：team-lead 裁决②定为 **Holm 为主、名义 p 为辅、TOST 判等价、TOL 只作 descriptive band**。按此口径的 14×3 全门结果见 §7.6 —— **KRR 在 flat 与 sig500 上 Holm 后仍显著优于我方（0.0048 / 0.0378），topk 与统计等价**；其余 13 基线 × 3 指标 39 格全部显著劣于我方。
3. 我**没有**跑任何新模型（含"给基线补 det 头""给基线做同监督微调"），这些是修复动作，需要主理人下令。所有推荐动作的成本我已在 §4 标注（全部 CPU 分钟级、无 GPU）。

---

## 7. 交叉复核：三份独立审计的收敛与分歧（2026-11-26 追加）

team-lead 同期派了 `academic-writer`（主张—数字）、`data-engineer`（数据契约）、`lit-reviewer`（文献对标）。四份报告在 det 与外部两块**独立复算到逐位相同**，说明数字本身硬；分歧只在"怎么解释"，其中 **1 处我要纠正 academic-writer 的诊断，否则会被 R1 反打**。

### 7.1 收敛：四个数字被两套独立脚本算成一样

| 数字 | 我的算法 | data-engineer 的算法 | 一致 |
|---|---|---|---|
| ours `\|ŷ\|` det readout | 0.7804 | 0.7804（逐折 0.7825/0.7840/0.7825/0.7847/0.7681 逐位同） | ✅ |
| knn `\|ŷ\|` det readout | 0.7681 | 0.7681 | ✅ |
| ridge `\|ŷ\|` det readout | 0.7577 | 0.7577 | ✅ |
| 基因身份零模型 det | 0.6929 | 0.6929（逐折 0.6887–0.6983） | ✅ |

⇒ **"det 对照选弱"这件事已经不是我的意见，是可复现的事实**，两套脚本 1 分钟内各自独立得出。

### 7.2 K1 升级：外部 0.73 至少由四条"许可"叠加（不是性能）

| # | 许可 | 证据 | 基线有没有 |
|---|---|---|---|
| 1 | **转导检索**（测试集真值进检索库，只 mask 自己） | `44c_string_check.py:222-240` `val_all = cat([lt[tr_t], valsB])`，`valsB = lt_ext` | ❌ 没有 |
| 2 | **LoRA 域内有监督微调**（1108 行） | 36c：`36b_qonly` −0.0082 → LoRA **0.7536**（Δ+0.76） | ❌ 没有（zero-shot） |
| 3 | 逐基因 z 对齐 | 键名即 `frangieh_zs`/`rpe1_zs` | ✅ 同协议 |
| 4 | 靶子集选择 | 0.7342 是 **all152**（从 242 里选 152） | ❌ 基线评 242 |

文献侧独立佐证（`lit-reviewer`）：Frangieh21 迁移任务上 PerturBench v4 报"全模型 cosine logFC **0.01–0.22**、DEG recall **0.000**"；Replogle RPE-1 上最好的 scLAMBDA 全局 PCC **0.564**。
⇒ **同任务文献上限 0.22–0.56，我方 0.73/0.75 —— 这不可能是性能，只能解释为口径。** 这句话**不依赖任何内部记录**，是外部可验的；比"开发接触过 48/52 行"杀伤力大一个量级。

**处置建议（我同意 lit-reviewer 的排序）：(b) 披露口径 > (a) 补第三队列。** 因为补了新队列、只要还挂着 z 尺子 + few-shot + 转导检索，R2 会问同一句"为什么比文献高 3 倍"。

### 7.3 纠正：academic-writer 的第 2 条诊断会被 R1 反打

他的诊断是"**CI 与 Cohen's d 不同源，用了两套 SD 口径**"。**这个说法不对。** 读 `51b_master.py:88-107`：SD 只算一次（`diff.std(ddof=1)`），`cohens_d = d_mean/d_sd` 和 bootstrap 用的是**同一个** SD；CI 来自 `rng.integers` 重采样 5 个折差再取百分位。

真实原因是我 §3.1 那条：**n=5 的百分位 bootstrap 反保守** —— 它把 CI 压窄了，而 d 用的 SD 是正常的。证据（同一批数）：

| 行 | fold SD(ddof=1) | 由 SD 推的 t₄ 95% 半宽 | JSON bootstrap 半宽 | 比值 |
|---|---|---|---|---|
| scgen | 0.02471 | 0.0307 | 0.0198 | 1.55 |
| ridge | 0.001259 | 0.00156 | 0.0010 | 1.56 |
| svm_rbf | 0.001785 | 0.00222 | 0.00145 | 1.53 |

**建议措辞**（照抄可过审）：*"Confidence intervals are fold-level percentile bootstrap over 5 folds; because the percentile bootstrap is anti-conservative at n=5 (its width is 1.5× narrower than the t₄ interval implied by the same fold-level SD), we report the t₄ interval [x, y] throughout and give the bootstrap only as a sensitivity check."*
**千万别写"两套 SD 口径"**——那等于承认表内自相矛盾，而且一看代码就穿帮。

### 7.4 纠正：academic-writer 说"0.852 无逐折明细 → 给不出 CI" —— 前提是错的，CI 我算好了

`19_v7_results.json:per_fold` 与 `44b_5fold_check.json:full_5fold.per_fold` **都有逐折 det AUC**：`[0.8747, 0.8530, 0.7941, 0.8724, 0.8658]`。可直接用：

| 量 | 点估计 | fold SD | 95% CI (t₄) | 配对检验 |
|---|---|---|---|---|
| ours det head | 0.8520 | 0.03345 | **[0.8105, 0.8935]** | — |
| ridge_det_reg | 0.7525 | 0.00923 | [0.7410, 0.7640] | — |
| ours `\|ŷ\|` readout | 0.7804 | 0.00692 | [0.7718, 0.7890] | — |
| **Δ vs ridge_det_reg** | **+0.0995** | — | **[+0.0563, +0.1427]** | t(4)=6.39, p=0.0031, 5/5 ✔ |
| **Δ vs 自身 \|ŷ\| 读出** | **+0.0716** | — | **[+0.0279, +0.1154]** | t(4)=4.72, p=0.0091, 5/5 ✔ |
| **Δ vs 基因零模型** | **+0.1591** | — | **[+0.1171, +0.2012]** | t(4)=10.50, p=0.0005, 5/5 ✔ |
| Δ vs KRR `\|ŷ\|`（同读出） | +0.0004 | — | — | t=0.37, **p=0.73**, 3/5 ✘ |

**三句话结论**：
1. **Fig 1 caption "the official anchor carries no per-fold AUROC detail" 是错的**，必须删（`19_v7` 里有）。
2. det 主张**有区间、且区间不含 0**：头 vs 训练代理 +0.0995 [0.056, 0.143]；头 vs 免费读出 +0.0716 [0.028, 0.115]。
3. 但 det 头的 fold SD（0.0334）是 readout 的 4.8 倍 —— 因为 fold2 掉到 0.7941。**这一折是 det 主张的唯一软肋**，正文应主动报（"one fold dips to 0.794; the lower bound of the head's advantage is therefore 0.028 over the free readout"）。

### 7.5 与 data-engineer 复现缺口的接口

他说"0.852 与外部两个数不在 `51b_preds/` 里，rescore 出不来"。**我确认并补充一个不对称**：

| 数 | 能否从 `51b_preds/` 重算 | 影响 |
|---|---|---|
| flat/sig500/topk（15 行） | ✅ 能（黄金测试 PASS） | 主表主体可信 |
| **所有 15 行的 det `\|ŷ\|` 读出** | ✅ 能（我就是这么算的，1 分钟） | **det 对照补全零成本** |
| **ours det 头 0.852** | ❌ 不能（`51b_preds` 只有 `pred_main_*`，无 det 层、无 σ） | **全文最重的主张是唯一不可 rescore 的数字** |
| 外部 0.7342 / 0.7536 | ❌ 不能（不在仓库；且需 LoRA/转导重建） | 与 K1 重叠 |

⇒ 建议：从 `_xsec/v7_fold_states_seed11.pt` 前向 dump 出 `pred_det_{0..4}.npz` 与 `pred_sigma_{0..4}.npz` 存进 `51b_preds/`，并在 §4.7 补一句"det/σ 列可由此重算"。**否则"每格可重算"这句话本身就是 R2 的一枪。**

### 7.6 我自己的一处方法错误（v2 更正）与 14×3 全门结果

**错误**：首版 §Q3(d)(e) 与发给 team-lead / academic-writer 的消息里，我报 **KRR `p_Holm = 0.067（不显著）`**。那是 **Bonferroni 界** `min(1, 14×p)`，**不是 Holm**。
**正确做法**：Holm 是**逐步下降**法。把 14 个 p 升序排，第 i 个（1-based）乘 `(m−i+1)`，再取累积最大。**KRR 的 raw p 是这一族里最大的**（其余 13 个都在 3e-4 以下），`i=14` ⇒ 乘数 `14−14+1 = 1` ⇒ **`p_Holm = p_raw = 0.0048`**。
**后果**：KRR **在 Holm 后依然显著优于我们**。我先前给 team-lead 的"改对了反而对我们有利"这句判断**作废**——它在 fairness 上是净亏一格，只是换来"可复核"。团队若已按 0.067 起草，必须回滚。

**14×3 全门（`team_audit_gate14x3.py` → `team_audit_gate_full.json`；配对 t(df=4) 双侧，每个指标族内 m=14 做 Holm）**

KRR（唯一未被击败的基线）：

| 指标 | ours−KRR | t(4) | p_raw | p_Holm | 胜折 | 95% CI(t₄) | TOST@m=0.005 |
|---|---|---|---|---|---|---|---|
| flat | −0.0045 | −5.66 | 0.0048 | **0.0048 显著** | 0/5 | [−0.0068,−0.0023] | ✘ 不等价 |
| sig500 | −0.0070 | −3.06 | 0.0378 | **0.0378 显著** | 1/5 | [−0.0134,−0.0006] | ✘ 不等价 |
| topk | −0.0012 | −1.28 | 0.2700 | 0.2700 不显著 | 4/5 | [−0.0038,+0.0014] | **✔ 等价** |

其余 13 个基线：**flat / sig500 / topk 三指标共 39 格，Holm 后全部显著劣于我方**，调整后最大 p 分别为 **0.0006（flat）/ 0.0024（sig500）/ 0.0017（topk）**；逐格五元组在 `team_audit_gate_full.json`，可直接铺成 Table 2 的 42 行。

参考行 `ref_knr_ensemble_05`（三格必须并列展示）：

| 指标 | ours−ref | t(4) | p_raw | 胜折 | 95% CI(t₄) | 判读 |
|---|---|---|---|---|---|---|
| flat | **+0.0074** | +8.37 | 0.0011 | 5/5 | [+0.0049,+0.0098] | 显著优于两行 numpy |
| sig500 | +0.0029 | +1.47 | 0.2165 | 4/5 | [−0.0026,+0.0083] | **inconclusive**（含 0 且宽于 ±0.005） |
| topk | **−0.0011** | −1.69 | 0.1656 | 1/5 | [−0.0030,+0.0007] | 不显著 + **TOST 等价 ⇒ 我们在 topk 上不优于两行 numpy** |

**一句话总结这张表**：*"我们在 flat 上显著优于两行 numpy 与 13/14 基线，但在 sig500/topk 上不优于两行 numpy，且 KRR 在 flat/sig500 上显著优于我们。"* —— 这是全项目唯一一份**每一格都可被审稿人 30 秒复算**的表述。

---

### 7.7 v3 追加：三条新事实（其中两条是别人要写进稿、我必须拦下的）

#### (a) "train-mean 在 z 口径下 = 0.373" 复现不出来，且方向相反（影响图 1 第一根柱）

先把管线校验住：我用 `team_audit_trainmean_zmode.py` 复算 RAW flat = **0.1953**，逐折 `.2058/.2085/.2020/.2010/.1591`，与 `54_trainmean_baseline.json` **逐位相同**。然后六种口径：

| 口径 | pred z? | lab z? | 5 折均值 |
|---|---|---|---|
| RAW（44b 官方） | ✘ | ✘ | **0.1953** |
| **对称逐基因 z**（`51_baseline_common.zmetrics:118-119` 原样） | ✅ | ✅ | **−0.0000** |
| 只 z 标签（不对称） | ✘ | ✅ | −0.0344 |
| 只 z 预测（不对称） | ✅ | ✘ | +0.0012 |
| 逐行 z（跨基因，两侧） | ✅ | ✅ | +0.1876 |
| 只去基因均值 | — | — | −0.0001（只 z 标签时 −0.0508） |

**没有任何一种给出 0.373；最大值就是 RAW 的 0.1953。** 机制上也如此：train-mean 的预测**逐列是常数**，任何逐基因标准化都会把它唯一的信号（基因均值结构）抹掉。
补充一个技术细节：对称 z 不是 NaN 而是 ≈0 —— `+1e-6` 把 `0/0` 变成了 `~1e-11` 的数值噪声。
**0.373 的真身**：与 lit-reviewer 报的 **Csendes et al., BMC Genomics 2025;26:393 的 train-mean Pearson = 0.373** 完全吻合，极可能是文献 Pearson 数被当成"我们的 z 口径"。
⇒ **若要把图 1 第一根柱立成"约定能让零模型看起来 0.37"，必须停**：我方数据显示逐基因 z 是把零模型从 0.1953 **压到 0**。安全替代：`train-mean RAW 0.1953 vs ours 0.3772`（零训练拿到 52%，全程可复现），或明写"Pearson 0.373（文献）vs Spearman 0.1953（我方）的度量族差异"。

#### (b) "×2 vs ×191" 不是我算的；且"外部驱动力不是 LoRA"与唯一可引实验相反

我未计算过任何 ×2 / ×191 比值（`team_audit_*` 可 grep）。而**唯一能做分解的实验**是：`36b_qonly`（不加 LoRA）−0.0082 → `36c`（加 LoRA）0.7536，**同数据、同切分（ft 1108 / te 1198）、同协议，唯一变化是 LoRA** ⇒ **Δ +0.76，LoRA 在该格是决定性驱动**。Frangieh 那格没有 no-LoRA 臂，**不可分解**。
⇒ 可支持的表述只有："On RPE-1, LoRA alone moves −0.0082 → 0.7536 under an identical split; the external prediction additionally draws on a transductive retrieval library containing the remaining 241 perturbations' ground-truth dY; on Frangieh the two mechanisms are **not separately identified**."
⇒ **不从 K1 定性里删"LoRA"**，除非裁决③的 (ii) 格（有转导无 LoRA）给出可复核的数。另：×2 / ×191 若为"我方/某基线"的跨模型比值，**作为机制证据无效**（混了协议、靶集、适配级别）。

#### (c) AAR G 条目已落盘（追加式）

`51b_aar/AAR_module_review.md` 新增 **§5「G 条目 v2（5 字段生产格式）」**，7 条，字段 = `G# | 触发条件 | 检测方法 | 本项目实例 | 回填 skill 的原文 diff`，实例对应 K1（外部许可分解）/K2（模型 vs 自身原料 + 参考行单指标）/K3（头号数字不在仓库，**G6 重点条**）。§1–§4 未改动一个字节；编号与 §2 旧 G1–G7 的取舍留给 team-lead。


---

### 7.8 v4 追加：度量族、融合核验、以及一个 det 主主张的 hold point

**(a) Pearson 对拍（`58_metric_family.py` → `58_metric_family.json`）**
`0.373` 不是同一预测器的 Pearson 值：train-mean Spearman **0.1953** / Pearson **0.2256**（逐折 .2381/.2378/.2333/.2318/.1872），ours Pearson 0.5604、KRR Pearson 0.5745。度量族只解释 +0.0303（1.16×），不足解释 0.1953→0.373（需 1.91×）。**分支 B**：如实报 0.2256，把 0.373（疑为 Csendes 2025 的 Pearson）写成 unreconciled cross-protocol difference，不换实现、不凑数。

**(b) CaliPert-Fused 独立核验（`team_fused_verify.py/.json` → `team_fused_audit.md`）**
- ours 0.3772 / KRR 仓库重算 0.3818 / 融合 0.3878；**5/5 折胜 KRR，配对 t(4)=13.267**（与主理人 13.27 精确吻合）；α=0.3/0.4/0.5 = .3879/.3882/.3878，平台极差 0.0004 且三档逐折最大都在 fold1 ⇒ **平坦、非尖峰**。
- 自身陷阱：把逐折值先取 4 位小数再算 t 会得 13.471（SD 仅 0.001），必须用未取整值。
- ⚠ **"加第三模型全部降分"不成立**：w=0.1 时 knn 0.3894 / lightgbm 0.3885 / rf·xgb 0.3884 / elasticnet 0.3883 / gcn 0.3880 全部**涨分**；只有 w≥1/3 才普遍降。⇒ "两模型已最优"不能写。
- KRR 组件合法性（`51b_bgroup.py:209-222`）：闭式 `Kte @ solve(Ktr+I, dY[fold!=f])`，**零可训练参数、只用训练折标签** ⇒ 数学上成立；但必须保留 baseline 双重身份、写成 ensemble，且核矩阵 `K_tr/K_te` 不在 `51b_preds`（G6 第二例）。
- 可学习 gate（`65_calipert_learned_gate.py:142-155`）：行级分离成立，但 gate 训练特征由"含待评估折标签"的基础模型生成 ⇒ **二阶信息泄漏**；F2 只能作 sensitivity 且正文披露，F3 oracle 只能进 supplement，禁止写 leakage-free。

**(c) ⚠ det 主主张的 hold point（`team_audit_macro_gene.json`）**
ours `|ŷ|` 读出的 **gene-stratified AUROC = 0.5006**（逐折 .5142/.4977/.4874/.4887/.5148；中位口径），而其 **flattened pooled AUROC = 0.7804**（`team_audit_detaxis.json :: ours.abs_per_fold`）。另算 **逐基因 AUC 的均值 = 0.5000**（.5112/.4986/.4891/.4889/.5123）。⚠ 列名更正：`team_audit_macro_gene.json` 初版把这一列误命名为 `pooled`，实为 `mean_per_gene_auc`；已改名并加 `field_fix` / `flattened_pooled_reference` 字段，0.7804 **不出自该文件**。`53_null_battery.json` 的四个零参数 null 也全部 `macro_gene = 0.500`。
⇒ **pooled 的 0.69–0.78 完全是基因层面的检出率边际；固定基因内，幅度读出对该细胞是否检出没有任何排序能力。** 这与 CORE 的 gene-prior macro=0.500、PerturbQA 以 gene-stratified AUROC 为主指标完全同向。
⇒ +0.0716（head vs readout）在 pooled 上的优势有两种互斥解释：头真的学到基因内信息（macro>0.5），或头只是把基因检出率学得更准（macro≈0.5）。**N2 logits 落盘前不可定稿 det 主张**。已向 team-lead 建议写死判据：macro≥0.60 升格 cell-level；0.52–0.60 进 supplement；**<0.52 则主主张必须降级为 gene-priority triage**。


---

*严复核 · 2026-11-26（v3，含交叉复核、Holm 方法更正、图 1 零模型溯源）· 立场：宁可现在被自己人骂，不要让 R2 先骂。*
