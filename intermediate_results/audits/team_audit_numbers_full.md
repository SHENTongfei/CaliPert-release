# 施工图 · 本轮新算数字（闸 0-3）

> 生成：严复核 · 2026-11-26 · 全部数字由 `team_audit_gate14x3.py` / `team_audit_detaxis.py` 机算写入 json 后本文直接引用，**无手抄**。
> 源文件：`team_audit_gate_full.json`（14×3 全统计门）· `team_audit_detaxis.json`（15 模型 det readout）
> 口径（team-lead 裁决②）：**Holm 为主 / 名义 p 为辅 / TOST 判等价 / TOL 只作 descriptive band 不作检验**。所有检验为配对 t(df=4) 双侧，Holm 在**每个指标族内 m=14** 做。

## 三级定义

| 级 | 含义 | 用法 |
|---|---|---|
| **A 可直接进表** | 数字已定、口径已对齐裁决②、已存在主表/正文位置 | 直接排进 Table 1 / Table 2 / Table 3 / §4.2 §4.3 正文 |
| **B 仅进 supplement** | 数字正确但颗粒度过细（逐折、逐模型 42 行） | Supplement，不进正文表 |
| **C 不得引用** | 数值错误 / 伪统计量 / 措辞与仓库矛盾 / 已被取代 | **一律删除**，按右侧「替代」改写 |

---

## 一、可直接进表（A 级）

### A1. KRR（svm_rbf）行：主表必须改成三指标口径

`verdict` 现状 `平 / 丢 / 平`（且 p 全 0.0）→ 按真 Holm 应为 **显著输 / 显著输 / 等价**。

| 指标 | ours−KRR | t(4) | p_raw | **p_Holm** | 胜折 | 95% CI (t₄) | TOST@m=0.005 | 主表该写 |
|---|---|---|---|---|---|---|---|---|
| flat | **-0.0045** | -5.66 | 0.0048 | **0.0048** | 0/5 | [-0.0068, -0.0023] | ✘ | **显著输** |
| sig500 | **-0.0070** | -3.06 | 0.0378 | **0.0378** | 1/5 | [-0.0134, -0.0006] | ✘ | **显著输** |
| topk | **-0.0012** | -1.28 | 0.2698 | **0.2698** | 1/5 | [-0.0038, +0.0014] | ✔ 等价 | 不显著 |

**定稿句（A 级，可直接贴 §4.2 ¶ 与 §4.5）**：

> *KRR-RBF is the only baseline we do not beat: it is significantly better on flat (Δ = −0.0045, t(4) = −5.66, p = 0.0048, Holm-adjusted p = 0.0048, 0/5 folds) and on sig500 (Δ = −0.0070, t(4) = −3.06, p = 0.0378, Holm-adjusted p = 0.0378, 1/5 folds), and statistically equivalent to us on topk (Δ = −0.0012, p = 0.270; TOST at a 0.005 margin passes). We therefore do not claim a win over KRR; relative to the strongest baseline our contribution is the detection/triage axis, not raw predictive accuracy.*

### A2. 参考行 `ref_knr_ensemble_05`：三格强制并列（裁决②）

| 指标 | ours−ref | t(4) | p_raw | 胜折 | 95% CI (t₄) | TOST@0.005 | 判读 |
|---|---|---|---|---|---|---|---|
| flat | **+0.0074** | +8.37 | 0.0011 | 5/5 | [+0.0049, +0.0098] | ✘ | 显著优于两行 numpy |
| sig500 | **+0.0029** | +1.47 | 0.2165 | 4/5 | [-0.0026, +0.0083] | ✘ | **inconclusive**（CI 含 0 且宽于 ±0.005） |
| topk | **-0.0011** | -1.69 | 0.1656 | 1/5 | [-0.0030, +0.0007] | ✔ 等价 | **与两行 numpy 统计等价** |

⇒ 正文必须写：**flat 显著赢、sig500 无结论、topk 与它等价（即不优于）**。任何只给 flat 一格的写法作废。

### A3. 其余 13 个基线的 Holm 门（主表 verdict 列的依据）

| 指标 | 显著劣于我方（Holm） | 显著优于我方 | 不显著 | 族内最大 p_Holm |
|---|---|---|---|---|
| flat | 13 | 1（svm_rbf） | 0（—） | 0.0006 |
| sig500 | 13 | 1（svm_rbf） | 0（—） | 0.0024 |
| topk | 13 | 0（—） | 1（svm_rbf） | 0.0017 |

⇒ **39 格（13 基线 × 3 指标）Holm 后全部显著劣于我方**；族内最大调整 p 分别为 0.0006（flat, knn/mlp）、0.0024（sig500, knn）、0.0017（topk, ridge）。
⇒ 主表 verdict 列可据此外写：13 行 `win/win/win`，KRR 行 `loss/loss/equiv`。
⇒ 逐格 `Δ · t(4) · p_raw · p_Holm · 胜折` 五元组共 42 行见 `team_audit_gate_full.json`（B 级，supplement 表）。

### A4. det 轴：15 模型 free magnitude readout（建议作新 Table 3）

口径：`|ŷ|` 排序，cell 级 AUROC（flatten 全部 cell×gene），与官方 det 头**同折、同标签、同粒度**、5 折均值。

| 打分器 | det AUROC | 逐折 | 主表当前 det 格 | 备注 |
|---|---|---|---|---|
| **CaliPert 官方 det 头** | **0.8520** | 0.8747/0.8530/0.7941/0.8724/0.8658 | 0.852 | 唯一「监督头」档 |
| CaliPert `\|ŷ\|` readout | 0.7804 | 0.782/0.784/0.782/0.785/0.768 | — | 免费读出 |
| svm_rbf `\|ŷ\|` | 0.7800 | 0.780/0.783/0.780/0.787/0.770 | n/a（无 det 头） | **基线里最高（与 ours readout 打平）** |
| ref_knr_ensemble_05 `\|ŷ\|` | 0.7779 | 0.778/0.784/0.779/0.782/0.765 | n/a | 两行 numpy（挡箭牌） |
| knn `\|ŷ\|` | 0.7681 | 0.769/0.778/0.765/0.769/0.758 | 0.6317 |  |
| ridge `\|ŷ\|` | 0.7577 | 0.761/0.763/0.759/0.761/0.744 | 0.7525 |  |
| rf `\|ŷ\|` | 0.7206 | 0.723/0.724/0.715/0.721/0.721 | n/a（无 det 头） |  |
| **零参数：基因检出频率先验** | **0.6929** | 0.689/0.697/0.692/0.698/0.688 | 不存在 | train-fold 计算，无泄漏；**超过 10/14 基线的免费读出** |
| 零参数：基因平均 \|z dY\| 先验 | 0.6917 | 0.686/0.695/0.691/0.698/0.688 | 不存在 | 同上，几乎相同 |
| el_perturb `\|ŷ\|` | 0.6864 | 0.687/0.687/0.689/0.678/0.691 | n/a（无 det 头） |  |
| elasticnet `\|ŷ\|` | 0.6473 | 0.641/0.646/0.648/0.653/0.648 | n/a（无 det 头） |  |
| gcn `\|ŷ\|` | 0.6435 | 0.635/0.639/0.639/0.641/0.664 | n/a（无 det 头） |  |
| mlp `\|ŷ\|` | 0.6340 | 0.635/0.634/0.623/0.618/0.661 | n/a（无 det 头） |  |
| lightgbm `\|ŷ\|` | 0.6163 | 0.614/0.616/0.617/0.621/0.615 | n/a（无 det 头） |  |
| xgboost `\|ŷ\|` | 0.6146 | 0.612/0.614/0.615/0.619/0.613 | **NaN → 被判「赢」** |  |
| lr `\|ŷ\|` | 0.6084 | 0.612/0.610/0.600/0.607/0.614 | n/a（无 det 头） |  |
| scgen `\|ŷ\|` | 0.5493 | 0.544/0.540/0.547/0.562/0.553 | n/a（无 det 头） |  |
| scgenept `\|ŷ\|` | 0.5407 | 0.537/0.540/0.541/0.544/0.542 | n/a（无 det 头） |  |
| scdiffu `\|ŷ\|` | 0.5029 | 0.501/0.509/0.506/0.503/0.495 | n/a（无 det 头） |  |
| 零参数：基因 ctrl_std 单向量 | 0.4734 | 0.473/0.472/0.472/0.474/0.475 | 不存在 | 绝对地板 |

⇒ 表把「11/14 n/a」变成「15/15 都有 readout，只有 2 个有监督头」。**比较集从 3 变 15。**

### A5. det 主张：4 组配对检验 + 区间（正文 + Fig 1）

| 对比 | Δ AUROC | 95% CI (t₄) | t(4) | p | 胜折 | 结论 |
|---|---|---|---|---|---|---|
| 头 vs ridge closed-form（论文原口径） | **+0.0995** | [+0.0563, +0.1427] | +6.39 | 0.0031 | 5/5 | ✔ 成立 |
| **头 vs 自身免费读出（建议头条）** | **+0.0716** | [+0.0279, +0.1154] | +4.72 | 0.0091 | 5/5 | ✔ 成立 |
| 头 vs 零参数基因先验 | **+0.1591** | [+0.1171, +0.2012] | +10.50 | 0.0005 | 5/5 | ✔ 成立 |
| **readout vs readout（ours vs KRR）** | **+0.0004** | — | +0.37 | 0.7336 | 3/5 | ✘ 归零 |

det 头本身：0.8520，fold SD **0.03345**，95% CI (t₄) **[0.8105, 0.8935]**（fold2 掉到 0.7941，故 fold 间方差是 readout 的 4.8 倍）。

**定稿句（A 级）**：

> *A supervised detection head adds +0.072 AUROC over the free magnitude readout available to every model (95% CI [0.028, 0.115], paired t(4) = 4.72, p = 0.009, 5/5 folds), and +0.159 over a zero-parameter gene-frequency prior ([0.117, 0.201], p = 0.0005, 5/5). Readout-versus-readout, KRR is indistinguishable from us (0.7800 vs 0.7804, p = 0.73).*

---

## 二、仅进 supplement（B 级）

| # | 内容 | 量 | 为什么只进 supplement | 文件 |
|---|---|---|---|---|
| B1 | 14 基线 × 3 指标 = 42 行五元组（Δ / t(4) / p_raw / p_Holm / 胜折 / 95%CI / TOST） | 42 行 | 正文放不下；主表只留 verdict | `team_audit_gate_full.json` |
| B2 | 逐折原始序列（15 行 × 5 折 × 3 指标 + det 逐折） | 约 150 数 | 供复核者重算 | `51b_*_results.json` / `19_v7_results.json` |
| B3 | bootstrap CI vs t₄ CI 对照（13 行，比值 1.5–1.6×） | 13 行 | 敏感性检查，正文一句带过 | `team_audit_calc2.py` stdout |
| B4 | 基因先验三个变体（freq 0.6929 / \|z\| 0.6917 / ctrl_std 0.4734）逐折 | 3×5 | A4 表只留主行 | `team_audit_detaxis.json` |
| B5 | `\|ŷ\|` 行内 z 标准化变体（ours 0.6981 vs 全局 0.7804） | 16 行 | 说明「全局幅度」是信息源之一 | `team_audit_detaxis.json` (`rowz_mean`) |
| B6 | det 头折间方差诊断（fold2=0.7941 是唯一软肋） | 1 段 | 主动披露用 | `19_v7_results.json` |
| B7 | 参考行逐折（5 折 × 3 指标） | 15 数 | A2 只留汇总 | `51b_reference_knr05_results.json` |
| B8 | `flat_cens` 删失子集诊断 0.2797 | 1 数 | 未被主张，仅备问 | `44b_5fold_check.json` |

---

## 三、不得引用（C 级 · 一律删除）

| # | 不得引用 | 原因（可被审稿人 30 秒复核） | 替代 |
|---|---|---|---|
| C1 | `p_Wilcoxon` 任何数值（整列 0.0） | `51b_master.py:105` 是 `min(1, p_t)`，**从未跑过 Wilcoxon**；n=5 精确下限 0.0625，0.0 数学不可能 | **整列删除**（不要改成真 Wilcoxon：真做只会得到 0.0625 的「不显著」） |
| C2 | `p = 0.0 / 0.000` 的任何写法 | `0.5*(1−erf(\|t\|/√2))` 在 \|t\|≳8.26 时浮点饱和为 0.0（13/14 行落此） | `p < 1e-4` |
| C3 | `Nadeau-Bengio corrected p` 字样 | 实现里**零校正**，且是**单侧**正态（`=1−Φ(\|t\|)`，双侧应为 2×） | `paired t-test, 5 folds (df=4)`；NB 敏感性放 supplement |
| C4 | 「14 胜 / 1 平」 | 真基线 14 行 = 13 赢 1 平；「14」的唯一算法是把标注「非 baseline 计数」的参考行算进分子 | 「13/14 beaten on all three metrics; KRR wins flat & sig500, ties topk」 |
| C5 | `TOL = 0.005` 作为「平」的判据 | 未作检验；同一常数对 flat/sig500/topk 分别是 6.3σ/2.2σ/5.3σ；TOST@0.005 在 KRR flat 上不成立 | 降级为 descriptive band（标注 not a test），或删 |
| C6 | `xgboost det = NaN` 且 verdict = 「赢」 | `NaN > 0.852` 恒 False → 落入「赢」分支；违反 exec_spec §6「禁 0.0 冒充赢」 | `n/a (degenerate proxy)`；并修 proxy（train 二值 / test 连续，口径不一致） |
| C7 | 「B3 det 0.852 = FULL det 0.852，故 det 价值不依赖 NN」 | 同一次 `dl_te` 输出的**恒等式**（B3 只去 μ，det 头输出不变），非证据 | 改引 44b 的 c1 线性头 0.833（真对照） |
| C8 | `zero-shot` 用于我方任一外部数 | `44c` protocol 原文含 `50% heldout LoRA caliber … RA transductive self-excluded`；36c 为 1108 行域内监督 | `supervised few-shot LoRA + transductive retrieval, vs zero-shot baselines` |
| C9 | 键名 `frangieh_zs` / `rpe1_zs` | 同 C8；ANCHORS 键名本身是 `rpe1_e1_fewshot_flat_te` | `frangieh_fewshot` / `rpe1_fewshot` |
| C10 | `the official anchor carries no per-fold AUROC detail`（Fig 1 caption） | `19_v7_results.json:per_fold` 有 5 个 AUC | `per-fold values: [0.8747, 0.8530, 0.7941, 0.8724, 0.8658]` |
| C11 | `ref_knr_ensemble_05` 只展示 flat | 它在 topk 上 0.2843 > 我方 0.2832（TOST 等价，即我们不优于它） | A2 三格并列 |
| C12 | det 头条用 `+0.0995 / +0.2203` | 这两个数是「头 vs 特定代理」；同读出下 ours 0.7804 vs KRR 0.7800（p=0.73）无优势 | `+0.072（head vs free readout）` 作头条，+0.0995 作次级 |
| C13 | `The gap … no statistical correction can plausibly explain away`（§4.4） | 解释它的东西在同一仓库：LoRA（36b −0.0082 → 36c 0.7536，Δ+0.76）+ 转导检索 + 152/242 子集；文献同任务上限 cosine 0.22 / RPE-1 PCC 0.564 | 改写为 adaptation-level 披露，或整段降为 limitations |
| C14 | `CaliPert's flat margin over … KRR 0.3817 is a small lead or a tie` | KRR 是**逆差**（我们 −0.0045，Holm 显著），不是 margin | 见 A1 定稿句 |
| C15 | `every cell recomputes from 51b_preds` | 仓库只有 `pred_main_*`；det 头 0.852 与外部两数**不在仓库**、rescore 不出 | 先 dump `pred_det_*` / `pred_sigma_*` 进仓库，再保留此句 |

---

## 四、建议施工顺序（闸 0-3）

| 步 | 动作 | 依赖 | 成本 | 完成标志 |
|---|---|---|---|---|
| 0 | 删 C1–C15 全部表述；键名改 `*_fewshot` | 无 | 1-2 h | 全文搜 `zero-shot`/`p_Wilcoxon`/`0.000`/`14 胜` 零命中 |
| 1 | 主表 KRR 行改 A1；参考行改 A2 | `team_audit_gate_full.json` | 1 h | Table 1/2 数字与本文件逐位一致 |
| 2 | Table 2 换 42 行五元组（装 supplement）、正文留 14 行 verdict | B1 | 2 h | 每格可被 30 秒复算 |
| 3 | det 轴换 A4（15 行 readout）+ A5（4 组配对 + CI） | `team_audit_detaxis.json` | 2 h | 「11/14 n/a」全文消失 |
| 4 | 外部轴：改 C8/C9/C13 + 补「同监督闭式对照」 | 裁决③ 实验 | 0.5 d | 外部段不再称 zero-shot；对照表出现 |
| 5 | `51b_preds` 补 `pred_det_*` / `pred_sigma_*` | data-engineer 一次前向 | 1 h | det 列可 rescore |

*本文件是施工图，不是论证；论证见 `team_stat_audit.md`。所有数字只读产出，未改动任何受保护文件。*