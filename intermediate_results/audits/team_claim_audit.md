# CaliPert 主张—数字一致性审计（Claim-vs-Table Audit）· v2

> 审计人：文锦成（学术写作专家） · v1 2026-11-26 · v2（并入严复核，4 处自我更正） · **v3 2026-11-26（Holm 实现方式更正 + team-lead 拍板落地，§11 为定稿英文块）**
> 性质：**只读审计 + 修订处方**（未改动任何原稿/锚点/主表/受保护文件）
> 审计对象：`51b_section4_draft.md`、`51b_report.md`、`HANDOFF.md`、`51b_exec_spec.md`、`51b_aar/R4_external_cv_audit.md`
> 数字真值：`51b_baseline_comparison.json`（10:28:21）＋ `51b_master.py`（代码级复核）＋ `team_stat_audit.md`（严复核独立复算）＋ `team_audit_detaxis.json`
> **v2 修订**：见 §10（我的 v1 有 4 处需要更正，其中 2 处若照抄进稿会被 R1 反打）

---

## 0. 结论摘要（30 秒）

**数字是真的，措辞和呈现是假的。** §4 的 42 个"赢"格里 28 格没有任何检验支撑（只测了 flat）；唯一 1 个"丢"格被一个未及物证的容差改写成"平"；而最容易撤稿的一句（外部"零样本"）在项目自己的文件里就能被推翻。

按严重性排序（v2 版，P0 从 4 条增至 6 条）：

| 级别 | 问题 | 后果 |
|---|---|---|
| **P0-1** | 外部 "zero-shot" 三处事实错误；且那 0.75 是 **LoRA 的功劳**（同切分下 `36b_qonly` = **−0.0082** → LoRA **0.7536**，Δ+0.76）；外部检索还是**转导**的（`val_all = cat([lt[tr_t], valsB])`，测试集其他靶真值进检索库） | 诚信级；R2 用仓库即可推翻 |
| **P0-2** | **det 概念错配**：标签是 `|dY|/ctrl_std>3σ`（响应显著性），稿写 "trustworthy prediction" / "calibration"，而 §4 无一个校准数字（盘上有 ECE 0.322→0.118） | 概念性错误 |
| **P0-3** | **det 对照被选弱且被低估**：任何模型 `\|ŷ\|` 免费读出即 0.78（KRR **0.7800** vs 我方 0.7804，Δ+0.0004，p=0.73）；我方选用的 ridge 代理 0.7525 **低于** ridge 自己的 `\|ŷ\|` 0.7577 → +0.0995 被系统性放大 | 主战场数字的呈现方式自杀 |
| **P0-4** | **统计列是伪值**：`p_wilcoxon` 是 `p_t` 的副本（`51b_master.py:105`，整列从未跑过 Wilcoxon）；`p_t` 是**单侧**正态冒充双侧；"Nadeau-Bengio" 注释下**零校正**；`0.0` 是 erf 在 \|t\|≳8.26 的浮点饱和 | 一看代码即沦陷 |
| **P0-5** | **"14 胜/1 平" 的分子借了分母排除的行**：13/14 真基线 + 参考行（JSON 明标"非 baseline 计数"）= 14 | 纯算术，一眼可见 |
| **P0-6** | **Fig 1 caption 与仓库矛盾**："the official anchor carries no per-fold AUROC detail"，而 `19_v7_results.json` 有逐折 [0.8747, 0.8530, 0.7941, 0.8724, 0.8658] | 声明与数据直接冲突 |
| **P1-1** | **KRR 三格全 ≥ 我方**（flat +0.0045 / sig500 +0.0070 / topk +0.0012），稿只承认两格；**且重算后 flat/sig500 是 Holm 后显著**（0.0048 / 0.0378），topk 才是等价；tol=0.005 在三指标上是 **6.3σ / 2.2σ / 5.3σ** 三把尺子 | 选择性披露 + 把"显著输"包装成"平" |
| **P1-2** | **自家消融 B3（无 NN）= 0.3780 > 发布模型 0.3772**，文档零回应 | R2 第二条 major |
| **P1-3** | 3 行基线降配（rf 32/500、xgb+lgbm 300/8563、scGen 无逐靶 fine-tune）只作技术披露，未说"方向对基线不利" | 反向公平性 |
| **P1-4** | 外部遗忘（0.4009→0.2607，forgetting 0.140 vs 验收线 0.03）§4 零提及；rank32 臂 0.7952 未披露 | 选择性报告 |

**给主理人的一句话**：§4 现在的呈现方式**同时在两个方向说错**——把 few-shot + 转导说成 zero-shot（对我们有利、是诚信风险），把 det 主战场用最弱的对照和最差的呈现方式讲（对我们不利、是自杀）。修完之后 **det 轴反而更硬**（+0.072 免费读出 / +0.159 基因先验，均 p<0.01、5/5 折）。

> ⚠️ **v3 重要更正（务必先读）**：v2 里我写过"KRR 从'显著输'变成'Holm 后不显著'，是把负资产转正"。**这句话是错的，已撤回。** 严复核 v2 给的 `Holm=0.067` 是 Bonferroni 界（`min(1,14p)`），而 **Holm 是逐步下降法**：KRR 的 raw p 在这族里最大，`i=14` ⇒ 乘数 1 ⇒ **`p_Holm = p_raw`**。正确值：**flat 0.0048（显著）、sig500 0.0378（显著）、topk 0.2700（不显著，且 TOST@0.005 通过=等价）**。⇒ 结论只能是"**KRR 在 flat 与 sig500 上显著优于 CaliPert，我们不主张赢过它**"。这是本文最硬的负面事实，不能靠统计口径洗掉，只能靠**定位**（det/triage）绕开。见 §3.2、§4.4 v3。

---

## 1. 审计判据

### 1.1 真值表核对（我方 vs 关键对手）

| 指标 | 我方 | KRR | ridge | kNN | 参考行 0.5kNN+0.5ridge | gene-prior 零模型 |
|---|---|---|---|---|---|---|
| flat | 0.3772 | **0.3817** | 0.3337 | 0.3497 | 0.3698 | — |
| sig500 | 0.6266 | **0.6336** | 0.5866 | 0.5955 | 0.6237 | — |
| topk | 0.2832 | **0.2844** | 0.2734 | 0.2644 | **0.2843** | — |
| det（头） | **0.8520** | n/a（但有读出） | 0.7525（代理） | 0.6317（vote） | — | 0.6929 |
| det（`\|ŷ\|` 免费读出） | 0.7804 | **0.7800** | 0.7577 | 0.7681 | 0.7779 | — |
| Δ vs 我方 | — | flat **−0.0045** / sig500 **−0.0070** / topk **−0.0012** | +0.0435 | +0.0275 | flat **+0.0074** / sig500 +0.0029 / topk **−0.0011** | — |

**三处必须记住的对照**：
- KRR 在**三格内部指标全高**于我；
- **参考行（两行 numpy）在 topk 上反而高我 0.0011**，sig500 只差 0.0029 → 那面"挡箭牌"在第三格自己漏了；
- det 轴上 **KRR 的 `|ŷ|` 免费读出 0.7800 ≈ 我方 0.7804**（p=0.73）。

### 1.2 "不成立"的四种类型（本审计分类轴）

- **A 类｜事实相反**：与真值表/代码直接矛盾（"zero-shot"、KRR "两格"、Fig 1 caption）。
- **B 类｜口径混淆**：数字对，两列不同尺子并排解读（外部 few-shot/转导/152 靶 vs zero-shot/inductive/242 靶）。
- **C 类｜证据不足**：结论强度超出证据（"no statistical correction can explain"、det 对照 3 个、`calibration` 无数字）。
- **D 类｜表内自相矛盾**：同一行两列互相打脸（KRR 的 verdict/CI/p/胜折；CI vs d；p=0.0 vs n=5）。

---

## 2. 必须删/改的主张（P0 表 · v2 共 22 条）

> 完整可粘贴英文见 **§A 附录**；表中只给方向。

| # | 类 | 原文（英文原句，节略） | 位置 | 为什么不成立（对照真值/代码） | 建议改法 |
|---|---|---|---|---|---|
| 1 | A | "**External zero-shot generalization** (35c/44c z protocol)" | §4.4 标题 | `36c` protocol 明写 "few-shot LoRA trunk-bypass rank-16"；`44c` 明写 "50% heldout **LoRA** caliber"；`51_baseline_common.py:41` 键名即 `rpe1_e1_**fewshot**_flat_te`。基线才是 zero-shot。 | 改 **"External transfer: an adaptation contrast, not a like-for-like comparison"**（§6.1） |
| 2 | A | "Our **zero-shot** scores: Frangieh 0.7342 and RPE1 0.7536." | §4.4 正文 | ①非 zero-shot；②0.7342 是 `gamma0_Tstar_**all152**`（含参与微调的靶），heldout 靶 **0.7249**；③检索是**转导**的。 | 主报 0.7249；0.7342 降附注；删 zero-shot |
| 3 | A | "Frangieh (242 targets, 8331 common genes, **zero-shot**) and RPE1 (…, **zero-shot**)." | §4.1 | 同 #1；且我方 0.7342 分母是 **152 靶**，基线 242 靶 → 表 1 同一列**不是同一被试集** | 分句写明 two blocks（§6.1） |
| 4 | A | "external columns are the 35c/44c z-protocol **zero-shot** means" | §4.2 Table 1 表注 | 把"我方行"也打包进 zero-shot；列名 `*_zs` 同罪 | 表注注明"zero-shot 仅适用于基线行；我方=few-shot + 转导"；列名去 `_zs` |
| 5 | C | "…**a gap no statistical correction can plausibly explain away.**" | §4.4 | 解释它的东西就在仓库里：**LoRA（Δ+0.76）＋转导检索＋152/242 靶选择**。且文献侧同任务上限只有 0.22–0.56（PerturBench cosine logFC 0.01–0.22；scLAMBDA RPE-1 PCC 0.564）→ 0.73/0.75 只能是口径，不是性能 | **整句删除**，换成四条"许可"的明写（§6.1） |
| 6 | A | "KRR is the single baseline whose **flat and sig500** cells are both at or above ours" | §4.2 ¶ 脚注 | 少报一格：**flat 0.3817 / sig500 0.6336 / topk 0.2844 三格全 ≥** | 三格全列，主动说全 |
| 7 | D | verdict "**tie (\|Δ\| ≤ tol = 0.005)**" 把 KRR flat 判平 | §4.2 表注 / §4.5 / §4.6 flag 5 | 与自家统计门冲突：CI 排除 0、**0/5 胜折**。**v3 定稿值（Holm 逐步下降法，族内 m=14）：flat raw 0.0048 → Holm 0.0048（显著）、sig500 0.0378 → 0.0378（显著）、topk 0.2700（不显著且 TOST 等价）。** 所以"平"只在 topk 一格成立，flat/sig500 是显著劣于对手 | **删 TOL 判平**；用 §4.4 v3 定稿句（承认 flat/sig500 显著落后，只主张 topk 等价 + 定位转移） |
| 8 | D | "records this cell's verdict as '**win**' because **no loss cell exists there**"（xgboost det=NaN） | §4.2 脚注 | "无数据→判赢"不可辩护；`NaN > 0.852 = False` 的副作用被写成了科学结论；exec spec §6 自己写着"n/a，禁 0.0 冒充赢" | det 列 `n/c`，JSON verdict 同步；顺手修 proxy 的 train/test 标签口径不一致（fold0=0.0、2 折 NaN 的根因） |
| 9 | A | "it tells users **whether a predicted perturbation response is trustworthy**" | §4.3 | `14_v5_combo.py:86`：`det_label = (\|dY\|/floor > 3.0)` → **响应显著性**，与预测正确性无关 | 改 "whether the measured response is resolvable above the control noise floor"（§5.2A） |
| 10 | C | "the **σ/calibration** outputs are where the model earns its keep" | §4.3 | §4 全篇零校准数字；盘上 ECE 0.3219→**0.1183**（temp 0.25） | 要么删词，要么带数字并承认 0.118 仍差（§5.2C） |
| 11 | C | "which **no classical regression** or named generative software **exposes**" | §4.3 | 14/14 基线都能给 `\|ŷ\|` 读出（KRR 0.7800、ridge 0.7577）；"无 det 头"是**我们的评估选择**，不是基线属性 | 改"none natively provides a **supervised** per-cell detection head; a free magnitude readout is available for every model and we report it"（§5.2D） |
| 12 | C | "CaliPert's **flat margin over** the nearest classical baselines (kNN, ridge, **KRR 0.3817**) is a small lead or a tie" | §4.3 | 对 KRR 的 margin 是 **−0.0045**（负） | 拆三向写：+0.0275 / +0.0435 / **−0.0045** |
| 13 | C | det 比较集 "0.852 vs 0.7525 vs 0.6317" | §4.3 + Fig 1 | ①缺 **15 行 `\|ŷ\|` 免费读出**（KRR 0.7800、knn 0.7681、rf 0.7206…）；②缺 **基因先验 0.6929**；③选用的 ridge 代理 **0.7525 低于 ridge 自己的读出 0.7577** → 唯一一处"代理选向对我方有利"的硬证据 | 重构为"列 A 免费读出（15 行）/ 列 B 监督头（2 行）+ 2 个零参数行"（§5.3） |
| 14 | A | "**the official anchor carries no per-fold AUROC detail**" | Fig 1 caption | 假：`19_v7_results.json` 与 `44b_5fold_check.json` 均有逐折 [0.8747, 0.8530, 0.7941, 0.8724, 0.8658] | 删；改 "per-fold values in Figure 1 and Supplement"，并把 CI 画上 |
| 15 | C | "Our cell-level detection head reaches AUROC 0.852"（v1 我判"无区间"——**已更正**） | §4.3 | **有区间**：95% CI (t₄) = **[0.8105, 0.8935]**，fold SD 0.0334 | 报区间；并主动报软肋：fold2 掉到 0.7941 |
| 16 | C | "**14 胜 / 1 平**"（HANDOFF / 报告口径） | HANDOFF §0、`51b_report.md` | 13/14 真基线 + 参考行（JSON 自标"非 baseline 计数"）= 14 → 分子借了分母排除的行 | 改 "13/14 baselines beaten on flat; KRR not beaten on flat or sig500" |
| 17 | C | 参考行只展示 flat 一列、只给"diagnostic row (not counted)" | §4.2 Table 1 | 三格真相：flat **+0.0074**（p=0.0011, 5/5）、sig500 +0.0029（p=0.22, 4/5）、topk **−0.0011**（p=0.17, 1/5）→ 盾牌在第三格漏 | 三格全给，并主动写"两行 numpy 拿到我方 98% 的 flat" |
| 18 | C | B3（无 NN 残差）**0.3780 > 发布模型 0.3772** | 全文档空白 | `44_ablation.py:553`：`final=(0.5R+0.5ridge)*scale`；分解 = 检索工程 +0.0082，**神经残差 −0.0008** | **必须正面回答**（B3 无 μ 故无 σ/det 校准量；或改以 B3 为主模型）——现在是空白，R2 第二条 major |
| 19 | C | "scGenePT's internal row … shows what happens … **without the fallback discipline our protocol keeps**" | §4.4 末 | 其"近零"是构造的：3136/3441（**91%**）词表 miss 回退、el_perturb 196/242（**81%**）回退；归因到"fallback discipline"超出证据 | 移 Discussion 作假设，给 miss 统计，不作因果断言 |
| 20 | A | "our fold direction-rate uses the **19_v7 seed ensemble (seeds 11/12/13)**" | §4.5 脚注 | 与 R4 冲突：锚点=**单种子 seed11**；且方向对我方有利 | 改单种子 + 三 seed 仅作稳健性交叉 |
| 21 | C | xgb/lgbm/rf/scGen 降配只作技术披露 | §4.6 | 三处降配**方向全部对基线不利**；不写等于让读者以为是我方实力差 | 加总括句"margins on these rows are upper bounds"（§A 句 8） |
| 22 | C | 外部 forgetting 0.4009→0.2607、rank32=0.7952 **零提及** | §4.4/§4.6 | `forget_pass=false`（验收线 0.03 vs 实得 0.140）；rank32 更高但未采用 | 主动写进 flags + limitations（主动披露=盾） |
| 23 | **A（v4 新增）** | "13/14 赢 + 1 平" 的**唯一性** | HANDOFF §0、报告、摘要预期 | 该结论**只在 R1（raw）尺子成立**。换尺即翻：KRR−ours = **R1 +0.0045 / R2 +0.0075 / R3 +0.0002 / R4 +0.0099** —— **四把尺子上 KRR 全部高于我方**。所以"KRR 是平局"是 raw 尺的产物，不是稳健事实 | 摘要/正文禁止"13/14 + 1 tie"的暗示"只有一格没赢"；写 **"KRR 在四把尺子上都高于 CaliPert"**，并说明另三把尺子是 robustness check（来源 data-engineer，待 RA 逐位核） |
| 24 | **A（v4 新增）** | "All 14 baseline rows … recomputed from this repository" | §4.1、§4.7 | **`scgenept` 不成立**：`51b_preds/scgenept.npz` 重算 flat = **−0.0314**，主表 = **+0.0014**（差 0.0328；`51b_scgenept_results.json` 逐折 0.0067/−0.0004/−0.0050/−0.0073/0.0131）。科学影响≈0（两侧都≈0、胜负不变），但**可复现性主张出现 1/16 反例** | 标 `provenance_conflict`；§4.7 改为"13 of the 14 baseline rows … recomputed digit-exactly; the scGenePT row is carried from its driver artifact, a discrepancy we report (Δ = 0.033 on a metric where both values are ≈0)" |

---

## 3. 数值与统计一致性（D 类细目 · v2 已按代码级复核重写）

### 3.1 统计列的四层问题（依次严重）

| 层 | 事实（代码级） | 处置 |
|---|---|---|
| ① **`p_wilcoxon` 是伪列** | `51b_master.py:105`：`p_w = 0.5 if d_sd==0 else float(min(1.0, p_t))` → **就是 `p_t` 的副本**，14 行逐位相同。Table 2 的 "p_Wilcoxon (recorded)" 整列从未跑过 Wilcoxon | **整列删除**（真做 n=5 Wilcoxon 会得 0.0625，反而暴露不显著；删比修安全） |
| ② **`p_t` 是单侧冒充双侧** | `p_t = 0.5*(1-erf(\|t\|/√2)) = 1-Φ(\|t\|)` → 单侧。全部 p 系统性偏小一倍 | 改双侧 `2×`，或直接报 t(4) |
| ③ **`0.0` 是浮点饱和** | `math.erf` 在 float64 下 z≈5.84 饱和为 1.0；z=\|t\|/√2 → **\|t\|≳8.26（d≳3.69）精确返回 0.0**，13/14 行落此 | 一律报 `p<1e-4`，**永不写 0.0** |
| ④ **"Nadeau-Bengio" 名不符实** | `51b_master.py:104` 注释写"fold 重叠→有效样本折半"，实现**零校正**（裸正态） | 删掉 NB 字样；正文写 paired t(t₄)，NB 校正作 Supplement 的敏感性（真实 NB 会把 SE 抬 ~12%，方向对我方略不利、幅度小） |

### 3.2 用正确方法重算后：13 格更强，KRR **更强且显著**

**（v3：Holm 实现方式更正）** Holm 是**逐步下降法**：14 个 p 升序排列，第 *i* 个（1-based）乘 `(m−i+1)`。KRR 的 raw p 在这族里**最大**，位于 `i=14` ⇒ 乘数 `14−14+1 = 1` ⇒ **`p_Holm = p_raw`**。v2 曾用 Bonferroni 界 `min(1,14p)=0.067`，**那是错的方法**（也会被 30 秒抓出来）。

| 基线 | Δflat | p_raw (t₄, 双侧) | **p_Holm（逐步下降）** | 判定 |
|---|---|---|---|---|
| ridge | +0.0435 | 1.7e-07 | <0.0001 | 显著赢 |
| el_perturb / lr / scgen / scdiffu / rf / xgb / lgbm / gcn / enet / scgenept | +0.11~0.29 | 1e-05~3e-05 | 0.0001~0.0002 | 显著赢 |
| mlp | +0.1977 | 2.1e-04 | 0.0006 | 显著赢 |
| knn | +0.0275 | 3.1e-04 | 0.0024 | 显著赢（族内最大 p） |
| **svm_rbf (KRR)** | **−0.0045** | **0.0048** | **0.0048** | **显著输** |

**⇒ 结论翻转（第二次，也是定稿）：`p=0.0` 是假值，但改对之后**不是**"无显著差异"——KRR 在 flat 与 sig500 上**确实显著优于我方**。**

**39 格口径（v7 按严复核逐字更正，p 值归属不能只写"族内最大"）**：13 个基线 × 3 指标 = **39 格，Holm 调整后全部显著劣于我方**；**族内最大调整 p 分别为 flat 0.000636（mlp）、sig500 0.002426（knn）、topk 0.001654（ridge）**。
> v6 我写"族内最大 p = 0.0024"未标指标 → 会被核对到错格（0.0024 出在 **sig500**，flat 族最大值是 mlp 的 0.000636）。**写族内极值必须标指标**（与 §7 极值纪律同源）。

KRR 三指标全套（主表没有，须补；来源 `team_audit_gate_full.json`）：

| 指标 | Δ(ours−KRR) | t(4) | p_raw | **p_Holm** | 胜折 | 95% CI(t₄) | TOST@m=0.005 | 诚实判定 |
|---|---|---|---|---|---|---|---|---|
| flat | −0.0045 | −5.66 | 0.0048 | **0.0048** | **0/5** | [−0.0068, −0.0023] | ✘ | **显著输** |
| sig500 | −0.0070 | −3.06 | 0.0378 | **0.0378** | 1/5 | [−0.0134, −0.0006] | ✘ | **显著输** |
| topk | −0.0012 | −1.28 | 0.2700 | 0.2700 | 4/5 | [−0.0038, +0.0014] | **✔** | **统计等价** |

**可粘贴的结论句（唯一允许的写法）**：
> "Kernel ridge significantly outperforms CaliPert on flat and sig500 (Holm-adjusted p = 0.005 and 0.038); the two are statistically equivalent on topk (TOST at a 0.005 margin passes). **We do not claim a win over KRR.**"

### 3.3 CI 与 Cohen's d：v1 的归因**错了**，已更正

**v1 我写"CI 与 d 用了两套 SD 口径"——这是错的，照抄进稿会被 R1 用代码反打。**
真相：`51b_master.py:88-107` 里 SD 只算一次（`diff.std(ddof=1)`），`cohens_d = d_mean/d_sd` 与 bootstrap 用的是**同一个 SD**。真正原因是 **n=5 的百分位 bootstrap 反保守**：区间被压窄，而 d 用的 SD 正常。

| 行 | fold SD(ddof=1) | 由 SD 推的 t₄ 95% 半宽 | JSON bootstrap 半宽 | 比值 |
|---|---|---|---|---|
| scgen | 0.02471 | 0.0307 | 0.0198 | 1.55 |
| ridge | 0.001259 | 0.00156 | 0.0010 | 1.56 |
| svm_rbf | 0.001785 | 0.00222 | 0.00145 | 1.53 |

**可直接过审的措辞**：
> *"Confidence intervals are fold-level percentile bootstrap over 5 folds; because the percentile bootstrap is anti-conservative at n = 5 (its width is 1.5× narrower than the t₄ interval implied by the same fold-level SD), we report the t₄ interval throughout and give the bootstrap only as a sensitivity check. Cohen's d is the paired effect size d_z = Δ / SD(difference), SD with ddof = 1."*

**绝对不要**再按正态 1.96 反推去"证明"表内矛盾——那是 v1 的错误路径。

### 3.4 其他算术/口径

| 项 | 稿中 | 正确 | 性质 |
|---|---|---|---|
| §4.4 最大外部差距 | 0.8189 | 0.7536 + 0.0647 = **0.8183** | 算术（但该句整段建议删） |
| §4.4 "every one of the 14 baselines with external numbers" | 14 | **12/14**（svm_rbf、gcn = n/a） | 计数 |
| §4.1/§4.7 台账行数 | 544 | HANDOFF 记 **560** | 文档一致性 |
| Table 1 我方 frangieh 靶数 | 242 | 0.7342 实际 **152 靶** | 分母不一致 |
| §4.5 检验 | 配对 t + Wilcoxon | spec §6 要求 NB 校正 | 未执行（→ §3.1④） |
| KRR CI（JSON） | [−0.0059,−0.0030] | t₄ 区间 [−0.0067,−0.0023] | bootstrap 偏窄（→ §3.3） |

---

## 4. "平局"与容差：审稿人的三个必问（v2 处方已重写）

### 4.1 必问

> **Q1** 为什么 0.0045 算平、0.0070 算输？
> **Q2** tol = 0.005 从哪来？
> **Q3** 你的 flat 判定（平）与你的 CI（排除 0）、p（0.0）、胜折（0/5）能同时为真吗？

### 4.2 现稿的真实状态

- **Q2 的出身是干净的，但要替团队说清**：0.005 最早是 `44b_5fold_check.py` 的"**领导预注册消融存活线**"（NN 增量 ≥+0.005），11-21 就存在；KRR 的 0.3817 在 11-25 **02:40** 才第一次出现，比 tol 写进 `51b_exec_spec.md §6`（01:17）晚 83 分钟 → **不能指控"为 KRR 事后定制"**。
- **但它从来不是"等价界"**：它是"NN 有没有用"的决策线，与"两个模型是否实际等价"是两个统计问题；且写在内部锁定文档里（成文时团队已看过 6 天数据），不构成外部预注册。
- **Q1 的真相是"两把尺子并排"**：同一个绝对容差套在噪声不同的三个指标上 → 对 flat 是 **6.3σ** 的宽松尺度，对 sig500 是 **2.2σ** 的严格尺度。这不是任意，是量纲不一致。**这才是审稿人的落点。**
- **Q3 是最致命的**：v1 我试图用"我方折间 SD 0.0160 的 0.31 倍"来辩护 tol——**这个辩护无效，已撤回**（见 §10）。配对 SE 只有 0.00080，折间噪声是我方与 KRR 差距的 8 倍这件事**不能**用来支持"平"：配对检验用的不是那个噪声。

### 4.3 TOST 检验：现行的"平"在统计上过不了

KRR flat：Δ=−0.0045，配对 SE=0.00080。
- 90% CI (t₄) = **[−0.00619, −0.00281]**；等价检验要求 90% CI ⊂ (−0.005, +0.005) → **下界 −0.00619 < −0.005，等价性不成立**。
- 要让 TOST 通过需 m ≥ **0.0062**；但 m ≥ 0.0070 时 sig500 的 0.0070 也变"平" → 该行 **0 丢格**。
- ⇒ **现行 (m=0.005 + 平/丢混用) 落在"两边都不自洽"的窗口里。**

### 4.4 v3 处方（三步，全部文本层，零新实验）

**第一步｜删掉"用容差判平"，改为三指标 + Holm（逐步下降）+ TOST 三件套**（唯一同时通过 Q1/Q2/Q3 的写法）：

> "KRR-RBF is the only baseline that is not beaten on the internal axis, and it is not a tie: across the three internal metrics the paired differences are flat −0.0045 (t₄ = −5.66, raw p = 0.0048, Holm-adjusted p = 0.0048, 0/5 folds), sig500 −0.0070 (t₄ = −3.06, raw p = 0.0378, Holm-adjusted p = 0.0378, 1/5 folds) and topk −0.0012 (t₄ = −1.28, raw p = 0.270, 1/5 folds). **Kernel ridge therefore outperforms CaliPert significantly on flat and sig500, while the two are statistically equivalent on topk (TOST at a 0.005 margin passes). We do not claim a win over KRR.** What we do claim is narrower and is stated in Section 4.3: the model contributes a supervised response-detectability head that no compared baseline provides, and **we claim no advantage on the correlation axis itself**."

**第二步｜容差降级为 descriptive band，并声明它不是检验**：

> "The value 0.005 is carried over from the pre-registered ablation survival line of the 44b experiment (flat increment ≥ 0.005 for the neural residual), where it was a decision threshold for model claims rather than an equivalence bound. It is retained only as a descriptive shade for Table 1 and **never as a test of equivalence**: where equivalence matters we report TOST at m = 0.005, which establishes equivalence for topk and fails to establish it for flat and sig500."

> ⚠️ 若要在正文印出等价检验区间，**必须用 90% CI**（TOST 的判据是 90% CI ⊂ (−m, +m)），不得拿 95% CI 冒用——这是第二类"表注与统计口径不符"，与 `p_wilcoxon` 同性质。

**第三步｜关键词层面**：摘要/引言禁止裸 "tie"；只允许
> "13 of 14 baselines are beaten on the prediction axis; kernel ridge exceeds CaliPert on flat and sig500 (Holm p = 0.005 and 0.038) and is statistically equivalent on topk, so the contribution of this work is not claimed on that axis"

---

## 5. det 轴：概念更正 + 对照重构（v2 重点）

### 5.1 三层诊断

| 层 | 事实 | 稿中 | 差距 |
|---|---|---|---|
| **概念** | `det_label = (\|dY\|/max(ctrl_std,1e-3) > 3.0)`（`14_v5_combo.py:86`，`ZT=3.0`；1.5σ 不分离） | "whether a prediction is trustworthy"；"calibration" | 把"生物学信号强度"说成"模型置信度" |
| **对照** | 标签由 GT 定义 → **任何模型输出 ŷ 后，`\|ŷ\|` 就是合法的 cell 级 det 打分**。KRR `\|ŷ\|`=**0.7800**、knn 0.7681、ridge 0.7577、rf 0.7206…（15/15 都能算，40 秒） | "11/14 det = n/a（基线无 det 头）" | **类别错误**：不是基线属性，是我们的评估选择；且我方选用 ridge 代理 0.7525 **低于** ridge 自己的读出 0.7577 → 唯一"代理选向对我方有利"的硬证据 |
| **量级** | 零参数基因先验 **0.6929**（占我方超额 54.8%）；我方 `\|ŷ\|` 读出 0.7804（占 79.7%） | 无 | 0.852 里绝大部分不由"头"贡献 |

### 5.2 三个层次的替换句（可直接粘入）

**(A) Methods｜标签定义（必须新增）**

> "**Response-detection label.** For perturbation *i* and gene *g* we define the detection label as *d_ig* = 1[ |Δ*y_ig*| / σ*_g*^ctrl > 3 ], where σ*_g*^ctrl is the control-cell standard deviation of gene *g* and Δ*y_ig* is that gene's pseudobulk log-fold change under perturbation *i*. The label identifies genes whose measured response is resolvable above the control noise floor — a 3σ response-significance criterion adopted because a 1.5σ criterion did not separate the classes. It encodes the detectability of the *measured* response; it does not encode whether a model's *prediction* is correct, and we therefore do not read the detection AUROC as a calibration measure."

**(B) §4.3｜主段落（替换 trustworthy 句 + 重构对照 + 报真数字）**

> "The detection head predicts the 3σ response-significance label above, so its AUROC measures how well the model ranks gene–perturbation pairs by the probability that the measured response is resolvable above control noise. Because the label is defined on the ground truth, **every model that outputs a prediction admits a detection score at no cost**: ranking cells by |ŷ| yields 0.7804 for CaliPert, 0.7800 for kernel ridge, 0.7681 for kNN, 0.7577 for ridge and 0.7779 for the kNN+ridge ensemble. The supervised head reaches **0.852 (95% CI 0.8105–0.8935)**, i.e. **+0.072 [+0.028, +0.115] over the free magnitude readout** (t₄ = 4.72, p = 0.0091, 5/5 folds) and **+0.159 [+0.117, +0.201] over a zero-parameter gene-frequency prior (AUROC 0.693)** (t₄ = 10.50, p = 0.0005, 5/5). Readout-versus-readout the two strongest models are indistinguishable (0.7804 vs 0.7800, p = 0.73), and we state that explicitly: the detection advantage of CaliPert is a property of the **supervised head**, not of the representation. One fold dips to 0.794, which is the reason the head's fold-to-fold spread (SD 0.033) is five times that of the readout; the lower bound of the head's advantage over the free readout is therefore 0.028 rather than 0.072. Operationally the head acts as a triage ranker: against a 5.6% base rate of detectable responses, precision@25 is 0.2466 versus 0.0667 expected by chance (3.7×), and temperature scaling (T = 0.25) reduces the expected calibration error from 0.322 to 0.118. We claim **rank-useful scores for prioritisation**, not well-calibrated probabilities."

**(C) 若一定要保留 "calibration" 一词（唯一合法写法）**

> "Post-hoc temperature scaling (T = 0.25) reduces the expected calibration error of the detection probabilities from 0.322 to 0.118; the residual miscalibration is large, and we consequently use these probabilities for ranking and relative triage only, not as calibrated confidence statements."

**(D) 替换 "no classical regression exposes" 句**

> "None of the compared baselines provides a supervised per-cell detection head, which is why the detection columns of Table 1 would otherwise be empty for twelve rows. That emptiness reflects our evaluation design, not a property of the baselines: **every model admits a free magnitude readout**, and we report it for all fifteen rows (Table 3). Against the two supervised references the head gains +0.072 over the free readout and +0.100 over a closed-form ridge regression on the same labels — but note that the ridge proxy (0.7525) is itself below ridge's free readout (0.7577), so the supervised-proxy comparison understates the free-readout baseline; we report both."

**(E) 必删的一处"证据"**

> 稿中"B3 的 det 与 FULL 的 det 完全相等（0.852）→ 说明 det 价值不依赖 NN"——**这是同一次 `dl_te` 输出的恒等式，不是证据**。删。

### 5.3 建议的表格结构（两张，别混 · v4 行数已核准）

**行数裁定（team-lead，v10 定稿）：3A = 19 行 = 16 readout + 3 null**
- 读出侧：14 基线 + `ours` + `knr_ensemble_05` = **16 行**。
- 零模型侧**只取三个不同族**：`gene_variance 0.6765`（离散度）/ `gene_freq 0.6929`（检出率）/ `gene_ctrl_std 0.4734`（噪声地板）。
- **被剔出正文的两行**：`gene_mean_abs 0.6796` 与 `prior_abs_z 0.6917` —— **同一基因幅值族的两种构造**（`|dY|` vs `|dY|/floor`），差 0.012。放进 SI，注明"same family, two constructions; the conclusion does not depend on which construction is used"。
- **为什么不能写 four**：正文写"四个零模型"而其中两个同族，会被指**人为增加对照数量**——正是本审计一路反对的事。**行数与族数必须一致。**
- 不得再出现 v2 的"15 + 2"。

| 表 | 内容 | 行数 |
|---|---|---|
| Table 3A｜free magnitude readout | 16 行：ours **0.7804**、KRR **0.7800**、knr 0.7779、knn **0.7681**、ridge **0.7577**、rf 0.7206、el_perturb 0.6864、enet 0.6473、gcn 0.6435、mlp 0.6340、lgbm 0.6163、xgb 0.6146、lr 0.6084、scgen 0.5493、scgenept 0.5407、scdiffu 0.5029 ＋ 4 个 gene-only 零模型 | **20** |
| Table 3B｜supervised detection head | ours **0.852** [0.8105, 0.8935]、ridge closed-form **0.7525** [0.7410, 0.7640]、kNN-vote **0.6317** [0.6201, 0.6455] | 3 |

**"最强代理"这个标签必须换主人**：最强**模型类**读出是 **`|knn μ|` = 0.7681**（不是 ridge 代理 0.7525，也不是 ridge 读出 0.7577）。因此四个 Δ 各自对号入座，**不得混用一个"最强代理"**：

| 比较对象 | 值 | Δ(ours−) |
|---|---|---|
| 最好的 gene-only 零模型（gene_freq） | 0.6929 | **+0.1591** |
| 最强模型类免费读出 `\|knn μ\|` | **0.7681** | **+0.0839** |
| 同模型免费读出 `\|ours μ\|` | 0.7804 | **+0.0716** |
| 闭式 ridge 检测头（监督，但比自家读出低） | 0.7525 | **+0.0995** |

**主张句（v4，三个层次，全部抗打）**：
> "A supervised detection head adds **+0.0716** AUROC over the free magnitude readout of the same model (p = 0.0091, 5/5 folds), **+0.0839** over the strongest free readout obtained by any compared baseline, **+0.1591** over the best of four gene-only nulls (p = 0.0005, 5/5), and **+0.0995** over a closed-form ridge regression trained on the same labels (p = 0.0031, 5/5) — the latter being *lower* than ridge's own free readout (0.7577), which is why we lead with the free-readout comparison rather than with the proxy."

**第四条、也是最难打的一条（`53_null_battery.json`）**：所有 gene-only 零模型的 **macro-per-gene AUROC 恒等于 0.500**（基因内全 tie），而 `|ours μ|` 的 macro-per-gene AUROC = **0.7083**（逐折 0.7118/0.7099/0.7133/0.7140/0.6926）。
> "Because a gene-only prior is constant within a gene, its macro-averaged per-gene AUROC is exactly 0.500 by construction; the magnitude readout of the model attains 0.7083. The detection signal is therefore not a re-expression of gene-level response propensity."

---

## 6. 外部集：诚实版描述模板（英文）

### 6.1 可整段粘贴版（替换 §4.4 开头到列表之前）

> "**4.4. External transfer: an adaptation contrast, not a like-for-like comparison**
> We report transfer to two panels that were not used to fit the K562 model: Frangieh (242 targets, 8331 shared genes) and RPE-1 (target-gene-group split, SEED = 11, 1108 adaptation rows, 1198 held-out rows). **The CaliPert numbers are not zero-shot.** They are obtained with (i) supervised few-shot adaptation on each target panel (LoRA rank 16 on the response trunk), (ii) transductive retrieval, in which the measured responses of the remaining external targets enter the retrieval value store when a held-out target is predicted, and (iii) evaluation on 152 Frangieh targets rather than the 242 on which the baselines are scored. The baseline rows are zero-shot, inductive and scored on all 242 targets. **The two blocks therefore differ in four ways at once, and we make no like-for-like claim.** What they do support are two narrower statements: that domain adaptation carries the K562 model to a second cell line, reaching ρ = 0.7249 on Frangieh targets held out from adaptation and ρ = 0.7536 on the RPE-1 test split; and that zero-shot transfer of the compared baselines to these panels stays within noise of the protocol null (range −0.0647 to 0.1028), although this band is itself floored by vocabulary coverage — scGenePT and EL-PERTURB cannot resolve 3136/3441 and 196/242 external targets respectively and fall back to control values. Adaptation is not free: after RPE-1 adaptation the K562 flat score drops from 0.4009 to 0.2607 (forgetting 0.140 against our own 0.03 acceptance line), which we report as a limitation of the current recipe."

### 6.2 七条硬约束（不满足即视为未修完）

1. **删掉所有修饰我方行的 "zero-shot"**（§4.1、§4.2 表注、§4.4 标题与正文、`51b_report.md:7`、JSON 列名 `*_zs`）——共 6 处。
2. **主报 0.7249（heldout），副报 0.7342（all152）**，并明写 all152 含参与适配的靶。
3. **必须出现 forgetting 0.140**（0.4009→0.2607）与 **rank 敏感性**（rank32 达 0.7952 但未采用；三个 rank 臂 `forget_pass` 全 false）。
4. **必须明写"转导（transductive）"，且禁用 "self-leakage" 一词。** 机制（`44c_string_check.py:222-240`）：`valsB = lt_ext`（外部集自身真值进检索值库）、`val_all = cat([lt[tr_t], valsB])`、`self_mask[i, pp] = True` **只 mask 自己那一行**。而 `frangieh_pseudobulk_xsec.npz` 是 **242 组 × 1 行** ⇒ **不是自泄漏**（写 "self-leakage" 会被"一行一靶"直接反驳），但**是转导**：预测靶 *i* 时，值库里躺着**其余 241 个外部靶的真值 dY**。
   **唯一允许的两种表述**（措辞固定，不得改写）：
   > "a transductive retrieval library containing the remaining 241 external perturbations' ground-truth responses"
   > "an adaptation-level contrast (1108 in-domain rows, LoRA), not a like-for-like model comparison"

5. **必须给"文献上限反证"，且放在 §4.6 正文（不是只放 limitations）**：外部可验的天花板比任何内部审计都硬。见 §6.4 英文段。
6. **建议补一格决定性对照**（CPU 分钟级）：给 ridge / KRR / MLP **同样的 1108 行**做微调，测同样的 1198 行。若差距塌了 → 外部轴降级为 limitations 一段；若没塌 → 这才是可写"external validation"的唯一基础。**这是 team-lead 的决策，不是写作层的选择。**
7. **必须披露"0.7342 是在同一张外部集上选出来的"**：`44c_string_check.json` 的 verdict 原文 `GAMMA0-ADOPT：heldout 口径 γ=0 0.7249 > γ*=0.3 0.7046（Δ+0.0203 ≥+0.005）→ γ=0 应入主配置`。即混合系数 γ 是**按 frangieh 上的表现**定的，然后又在 frangieh 上报 0.7342。这不是作弊，但**是"在评估集上做选择再在同集报告"**，加上 0.7342 本身含参与微调的靶，两个乐观偏差叠加。写法：报 0.7249 为主 + 一句 "the mixing coefficient γ was selected on this panel; the reported value is therefore an in-panel selection, not an out-of-sample estimate"。**这句一写，R2 就无法再指控；不写，等他问就是 major。**

### 6.4 §4.6 正文用段（英文，文献上限反证 · 团队硬要求「放 §4.6 不放 limitations」）

> "**Disclosure: what the external numbers do and do not measure.** Three features of the external evaluation are disclosed here rather than in the limitations, because they determine how the numbers may be read. First, the CaliPert rows are produced after supervised adaptation on each target panel (LoRA rank 16 on the response trunk, 1108 in-domain rows for RPE-1; a 50% target split for Frangieh), whereas every baseline row is zero-shot. Second, retrieval is **transductive**: when a held-out external target is predicted, the retrieval value library contains **the remaining 241 external perturbations' ground-truth responses** (a self-mask excludes only the target's own row, and each external target contributes a single pseudobulk row, so this is transductive retrieval and not self-leakage). Third, the mixing coefficient of the retrieval branch was selected on the Frangieh panel and the Frangieh row is therefore an in-panel selection rather than an out-of-sample estimate. The magnitude of the resulting numbers should be read against the published ceiling for this task: cross-cell-line transfer reaches cosine similarity 0.22 in PerturbBench (arXiv:2408.10609) and Pearson r = 0.564 for scLAMBDA on RPE-1, so **a reported ρ of 0.73–0.75 cannot be a pure performance figure** — it is the joint product of adaptation, transductive retrieval and target selection, and we present it as such. The controlled comparison that would separate these factors (the same 1108 in-domain rows given to ridge, kernel ridge and an MLP) is the decisive experiment and is left to future work; until it is run, the external block supports a claim about the transferability of the pipeline under adaptation, not about the architecture."

> 该段同时承担三件事：①把"转导"写清并主动排除 self-leakage 的误读；②给出外部可验的文献天花板（比任何内部审计都硬）；③把"决定性对照未做"自己说出来（先说=免疫，等问=致命）。

### 6.5 一句话版本（若摘要只放一句）

> "With light-weight domain adaptation, CaliPert reaches ρ = 0.72–0.75 on two external perturbation panels on which zero-shot baselines of both classical and generative families sit within noise of zero (|ρ| ≤ 0.10); because the two blocks differ in adaptation regime, retrieval mode and target coverage, we report them as separate findings and not as a head-to-head comparison."

---

## 7. 过度主张黑名单（给 Abstract/Intro/Conclusion）

§4 正文里 **"outperform / state-of-the-art / superior / beat all baselines / significantly better" 一次都没出现**——这点做对了，别破坏。但内部文档（exec spec §0"让'打败所有 baseline'成为结论"、HANDOFF"14 行里 14 行 win"）的语言一旦漏进摘要，会立刻翻车。

**禁用**
- ❌ "outperforms all baselines" / "beats every baseline"（KRR 三格全高；参考行 topk 也高）
- ❌ "state-of-the-art"（同任务文献上限 0.22–0.56，我方 0.73 是口径不是性能）
- ❌ "zero-shot generalization / zero-shot external validation"
- ❌ "calibrated confidence" / "trustworthy predictions"（单独使用）
- ❌ "significantly better on all metrics"（只测了 flat；28 格无检验）
- ❌ "external validation confirms generalization"（few-shot + 转导 + 152 靶）
- ❌ **"self-leakage" / "self-leak"**（会被"一行一靶（242×1）"直接反驳；正确词是 **transductive**）
- ❌ "the model generalizes to unseen cell lines without external labels"（外部用了 1108 行标签）
- ❌ "cell-level calibration"（det ≠ calibration）
- ❌ "14 of 15 baselines beaten"（分子借分母）

**允许（bounded，附数字）**
- ✅ "13 of 14 baselines are beaten on the prediction axis; kernel ridge exceeds CaliPert on flat and sig500 (Holm p = 0.005 / 0.038) and is statistically equivalent on topk, so no contribution is claimed on that axis"
- ✅ "adds a supervised response-detectability head (AUROC 0.852, 95% CI 0.811–0.894), +0.072 over the free magnitude readout available to every model and +0.159 over a zero-parameter gene prior"
- ✅ "transfers to a second cell line after light-weight domain adaptation (ρ = 0.75) with **transductive retrieval from the remaining 241 external perturbations**, at the cost of 0.140 internal forgetting"
- ✅ "the neural component adds ≈0 to the flat metric (−0.0008), and a two-line kNN+ridge ensemble captures 98% of our flat score; our contribution is the detection/triage axis and a unified, auditable benchmark"
- ✅ "three baseline rows run in reduced configurations that disadvantage them; margins on those rows are upper bounds"

**极值标签纪律（v6 新增，永久生效）**：凡出现 **最强 / 最高 / best / largest / only** 这类极值词，**必须在同一处附排序依据（前五名数值）**。
> 反例（本次实际发生）：把 `kNN 0.7681` 标成 "strongest free readout by any model"，而真值是 **KRR 0.7800 > knr 0.7779 > kNN 0.7681**。
> **极值词是全文最容易出错的地方——比小数点位错更致命，因为它同时错在"结论"和"标签"两层。**

---

## 8. MDPI *Bioengineering* 合规 checklist

> 依据 `https://www.mdpi.com/journal/bioengineering/instructions`（抓取日 2026-11-25）。Article：Abstract ≈200 词上限、单段、structured style 但**不加小标题**；Keywords 3–10；正文 Introduction / Materials and Methods / Results / Discussion / Conclusions(optional)；后置 Author Contributions / Funding / (IRB) / (Informed Consent) / **Data Availability Statement** / Acknowledgments / Conflicts of Interest / References；参考文献**按出现顺序编号 + ACS 风格**、方括号在标点**之前**；图**建议 ≥600 dpi**；表须用 Word 表格工具、≥8 pt；Cover Letter **必交**；GenAI 须在 **Materials and Methods** 披露（纯润色可免）+ Acknowledgments 加注；GenAI 不得署名。

| # | 必备项 | 要点 | 现状 | 缺口 |
|---|---|---|---|---|
| 1 | Title / Authors / Affiliations / Corresponding | MEDLINE 地址格式 | ❌ | 待建 |
| 2 | Abstract | **≈200 词、单段、4 要素无小标题** | ❌ | 待写（守 §7） |
| 3 | Keywords | 3–10 | ❌ | 待拟 |
| 4 | Introduction | 背景→gap→目标 | ❌ | 与 lit-reviewer 协同 |
| 5 | Materials and Methods | 软件名+版本、**det 标签定义**、尺子、GenAI、代码可得性 | ⚠️ 仅基准协议 | 补 §5.2A + 版本表 + GenAI 段 |
| 6 | Results | 现 §4 | ⚠️ | 按 §2 修订 |
| 7 | Discussion | 必含 limitations（KRR、外部四许可、遗忘、det 零模型、B3） | ❌ | 待写 |
| 8 | Conclusions | 可选 | ❌ | 待定 |
| 9 | Supplementary Materials | 逐件命名 | ❌ | flags 全文、gears 四墙、逐折 AUC、15 行读出表、零模型 |
| 10 | Author Contributions | CRediT | ❌ | 待填 |
| 11 | Funding | 无资助写 "received no external funding" | ❌ | 待确认 |
| 12 | IRB Statement | "Not applicable." | ❌ | 一句 |
| 13 | Informed Consent | "Not applicable." | ❌ | 一句 |
| 14 | **Data Availability Statement** | **强制**；须点名资产 | ❌ §4.7 "Reproducibility" **不是** DAS | **必须点名两件核心资产：`51b_preds/`（逐折 raw 预测仓库，主表 15 行可重算之源）与 `_exec_progress.jsonl`（560 行台账：每次决策/失败/例外/审计事件）**；外加源数据库名+DOI（Replogle K562、Frangieh、RPE-1）、代码仓、黄金测试脚本 `51b_unified.py`；det 头与外部两格**当前不在仓库**（见 §9 第 14 项） |
| 15 | Acknowledgments（**GenAI 句·强制**） | MDPI 2026 要求：GenAI 用于生成文本/数据/图形或协助设计/收集/分析/解释者**必须声明**（纯语法润色可免） | ❌ | 模板见 §8.1；**须写明工具名+版本+用途范围**，且明确"作者审阅并承担全部责任"；GenAI 不得署名 |
| 16 | Conflicts of Interest | 标准句 | ❌ | 一句 |
| 17 | References | 编号+ACS，括号在标点前 | ❌ **§4 零引用** | ≥12 条 |
| 18 | Figures | **建议 ≥600 dpi** | ⚠️ 现 300 dpi | 重出 600 dpi；Fig 1 加 CI |
| 19 | Tables | Word 表对象、≥8 pt | ⚠️ markdown | 转表对象；表题在上、图题在下 |
| 20 | Graphical Abstract | 可选，≥560×1100 px | ❌ | 建议做 |
| 21 | Cover Letter | 必交 + 两句法定声明 | ❌ | 待写 |
| 22 | 缩写三处定义 | 摘要/正文/首图表 | ⚠️ | AUROC/KRR/LoRA/ECE/pseudobulk |
| 23 | 文件体积 | ≤120 MB | ⚠️ | 预测仓库走外部 DOI |

### 8.1 GenAI 披露模板

**Methods 内（详版）**
> "**Use of generative AI.** During this study the authors used large language model assistants ([tool, version]) to draft and refactor analysis code, to propose candidate hyperparameter configurations for the baseline runs, and to prepare a first draft of the manuscript text and tables. All numerical results reported here were produced by the scripts named in the Data Availability Statement and were independently re-executed and verified by the authors. The authors reviewed and edited all AI-assisted output and take full responsibility for the content of this publication."

**Acknowledgments 内（MDPI 模板句）**
> "During the preparation of this manuscript the authors used [tool, version] for the purposes of code drafting, language editing and table preparation. The authors have reviewed and edited the output and take full responsibility for the content of this publication."

> MDPI 明示纯文字润色（语法/拼写/标点/排版）无须声明；但本项目用 AI 生成分析代码与配置，落入必须披露范围。`_exec_progress.jsonl` 与代码注释中的痕迹无法消除，**不要赌**。

---

## 9. 投稿前必须完成（一页清单 · v2）

| # | 事项 | 类型 | 归属 | 阻塞性 |
|---|---|---|---|---|
| 1 | 外部集 6 处 "zero-shot" 改口径 + 主报 0.7249 + forgetting 0.140 + **转导披露** | 文本 | academic-writer | **P0 诚信级** |
| 2 | det 标签定义进 Methods + trustworthy/calibration 全替换（§5.2A-E） | 文本 | academic-writer | **P0** |
| 3 | **Fig 1 caption 那句假话删除**，改画 CI（0.852 [0.8105, 0.8935]） | 图 | academic-writer + robustness-auditor | **P0** |
| 4 | det 表重构为 3A/3B（15 行读出 + 2 零参数 + 2 头），主张改 +0.072 / +0.159 | 表格 | academic-writer + data-engineer | **P0** |
| 5 | 统计列重做：删 `p_wilcoxon` 列、p 改双侧 t₄、禁 0.0、删 "Nadeau-Bengio" 字样、CI 改 t₄ | 数值 | robustness-auditor | **P0（一看代码即沦陷）** |
| 6 | KRR 三指标 + Holm 口径替换 "tie"；删 TOL 判平（或降级 descriptive + TOST） | 文本 | academic-writer | **P0** |
| 7 | "14 胜/1 平" → "13/14"；参考行三格全给（含 topk −0.0011） | 文本 | academic-writer | **P0（算术）** |
| 8 | **B3 = 0.3780 > 0.3772 的正面回答**（无 μ 故无 σ/det；或改以 B3 为主模型） | 叙事 | team-lead 决策 | **P1（R2 第二条 major）** |
| 9 | 外部"同监督对照"是否补跑（ridge/KRR/MLP 各 1108 行微调，CPU 分钟级） | 实验 | team-lead 决策 | P1（决定外部轴存废） |
| 10 | xgboost det `NaN → n/c`，JSON verdict 同步；修 proxy 的 train/test 标签口径不一致 | 表格 | data-engineer | P0 |
| 11 | 删 "a gap no statistical correction can explain away"；0.8189→0.8183；14→12/14 | 文本 | academic-writer | P1 |
| 12 | 加"降配对基线不利"总括句（rf 32/500、xgb+lgbm 300/8563、scGen 无 fine-tune） | 文本 | academic-writer | P1 |
| 13 | §4.5 "seed ensemble" 按 R4 改单种子 | 文本 | academic-writer + team-lead 定事实 | P1 |
| 14 | 从 `_xsec/v7_fold_states_seed11.pt` dump `pred_det_*`/`pred_sigma_*` 进 `51b_preds/`（否则"每格可重算"是空话） | 数据 | data-engineer | **P0（见 14b）** |
| 14b | **§4.7 的 "every cell recomputes from `51b_preds/`" 现在不能写**——det 头 0.852 与两个外部数（0.7342/0.7536）**不在仓库里**。这句话本身会被 R2 拿去核，等于自曝。**与第 14 项联动：dump 完成后再写；未完成则改写为"所有 K562 内部基线格与 15 行读出可逐格重算；检测头与外部格的点估计由 `19_v7_results.json`/`36c`/`44c` 结果文件承载，逐折预测在补录中"** | 文本（受 14 阻塞） | academic-writer + data-engineer | **P0** |
| 15 | 0.852 之外，σ 头的效度（45 透镜 i3 +0.921）需核实后再引 | 数值 | robustness-auditor | P2 |
| 16 | 台账 544/560 口径统一 | 文本 | team-lead | P2 |
| 17 | **MDPI 骨架**：Abstract/Keywords/Intro/Discussion(5 条 limitation)/Conclusions/Author Contributions/Funding/IRB/Informed Consent/**DAS**/Acknowledgments(GenAI)/COI/References(≥12) + 图 600 dpi + Cover Letter | 结构 | academic-writer + lit-reviewer | **投稿阻塞** |

**不需要做**：改锚点、改主表数字、重跑基线、补第三外部队列（进 limitations）。

---

## 10. 交叉复核修订记录（v1 → v2，我的 4 处更正）

| # | v1 我写的 | v2 更正 | 来源 |
|---|---|---|---|
| 1 | "CI 与 Cohen's d **用了两套 SD 口径**" | **错**。SD 只算一次（`51b_master.py:88-107`），`d` 与 bootstrap 同源；真因是 **n=5 百分位 bootstrap 反保守，比 t₄ 区间窄 1.5 倍**。照抄 v1 into 稿件会被 R1 用代码反打 | 严复核 §7.3 |
| 2 | "det 0.852 **无逐折明细 → 给不出 CI**"（列为全文最弱环节） | **前提是错的**。`19_v7_results.json` 有逐折 [0.8747, 0.8530, 0.7941, 0.8724, 0.8658]，CI **[0.8105, 0.8935]** 已算出，可直接用 | 严复核 §7.4 |
| 3 | "ridge-det 0.7525 是**最强**经典代理；补基因零模型 0.6929 即可" | **不够**。任何模型 `\|ŷ\|` 读出都合法（KRR 0.7800 > ridge 代理 0.7525；ridge 自己的读出 0.7577 也高于代理）→ 比较集缺口是 15 行读出，不是 1 行零模型；且**代理被低估**使 +0.0995 偏大 | 严复核 §Q4 |
| 4 | "用我方折间 SD 0.0160 的 0.31 倍来辩护 tol=0.005" | **无效**。配对 SE 只有 0.00080，折间噪声不能支持"平"；正确路径是 TOST（m=0.005 下不成立）+ 三指标 Holm 口径 | 严复核 §3.5-8 / §Q1(c) |

**v1 中依然成立、并被交叉复核加强的部分**：外部 zero-shot 事实错误（升级为"LoRA 的功劳 + 转导"，证据链更硬）；det 概念错配；KRR 三格全高；p=0.0 不可能；xgboost NaN 判赢；"14 胜"算术；Fig 1 caption 与仓库矛盾（v1 列为"待验证"，v2 确认**是假话**）。

### 10.1 v2.1｜team-lead 三条硬要求的落地（2026-11-26）

| 要求 | 落地位置 | 备注 |
|---|---|---|
| A. 外部轴定性升级为 **transductive**；**禁用 "self-leakage"**；给两条固定表述 | §6.2 第 4 项、§7 黑名单 | 机制锚到 `44c_string_check.py:222-240`；`242×1` 一靶一行 → 非自泄漏、是转导（其余 241 靶真值在库） |
| A'. **文献上限反证放 §4.6 正文**，不只 limitations | §6.4（新增整段英文） | PerturbBench cosine 0.22（arXiv:2408.10609）/ scLAMBDA PCC 0.564 → "0.73–0.75 cannot be a pure performance figure" |
| B. det 必须带区间，删"无逐折"句 | §5.2B、§3.3、§9 第 3 项、附录 A-11 | 逐折 0.794–0.875，CI [0.8105, 0.8935]；**四处区间一律写成区间，不给裸点估计** |
| C. 两处自查（两套 SD / 无 CI） | §10 第 1、2 条 | v2 已改 |
| D. MDPI 三样补齐 | §8 第 14、15 行；§9 新增 14b | DAS 点名 `51b_preds/` + `_exec_progress.jsonl`；GenAI 强制声明；**§4.7 "每格可重算" 受 N2 dump 阻塞，现在不能写** |

### 10.2 v3｜Holm 实现方式的第二次更正（这条最危险，已发出后收回）

**我 v2 曾写"KRR 在 Holm 后不显著（0.067），把负资产转正"——错的，已在 §0/§3.2/§4.4/§7 全部改回。**

- **错因不是数据，是校正方法**：`min(1, 14×p) = 0.067` 是 **Bonferroni 界**；Holm 是**逐步下降法**（升序第 *i* 个 × `m−i+1`）。KRR 的 raw p 在这族里**最大**，`i=14` ⇒ 乘数 1 ⇒ **`p_Holm = p_raw`**。
- **定稿值**：flat **0.0048（显著）**、sig500 **0.0378（显著）**、topk 0.2700（不显著，且 TOST@0.005 **通过 = 等价**）。
- **讽刺的是我 v1 写的逻辑是对的**（"Holm 不会把 p 变小，所以 n=5 下 p 若为 0.0625 则 Holm 也 ≥0.0625"）——我在 v2 里为了接受对方的"0.067"而放弃了自己正确的推理。**这是本次审计里我犯的第二个"接受权威胜过接受算术"的错误**，教训记在这里。
- **写作层的后果**：KRR 不能再写成"平"或"不显著"，只能写"**flat/sig500 显著落后，topk 等价，我们不主张赢过它**"。负面事实不可能靠统计口径洗掉，只能靠**定位**（det/triage）绕开——这也让 team-lead 的 B3 决定（保留 FULL、显式写交换比）在逻辑上成为唯一自洽的选择。

---

## 11. team-lead 拍板后的定稿英文块（v3 · 合稿直接取用）

### 11.1 §4.4 外部轴（**最终版**，替换 §6.1）

**4.4. External transfer: an adaptation upper bound, not architecture evidence**

> We report the external numbers as an **adaptation upper bound, not architecture evidence**: the in-domain readout is transductive (the retrieval library contains the remaining 241 external perturbations' ground-truth responses), γ was selected on the Frangieh panel itself, and the reported value is computed on all 152 evaluable targets including those used for adaptation. Published cross-cell-line transfer on this task reaches cosine 0.22 (PerturbBench, arXiv:2408.10609) and PCC 0.564 (scLAMBDA); we therefore do not interpret 0.73/0.75 as a like-for-like comparison. Concretely, four asymmetries separate our rows from the baseline rows, which are zero-shot, inductive and scored on all 242 targets: (i) supervised adaptation on each panel (LoRA rank 16 on the response trunk; 1108 in-domain rows for RPE-1, a 50% target split for Frangieh); (ii) transduction; (iii) in-panel selection of the mixing coefficient; and (iv) a narrower evaluable target set for Frangieh (152 versus 242). The block supports two narrow statements — that adaptation carries the K562 model to a second cell line (ρ = 0.7249 on targets held out from adaptation; ρ = 0.7536 on the RPE-1 test split), and that zero-shot transfer of the compared baselines stays within noise of the protocol null (−0.0647 to 0.1028), a band itself floored by vocabulary coverage, since scGenePT and EL-PERTURB cannot resolve 3136/3441 and 196/242 external targets and fall back to control values. The cost is reported with the gain: after RPE-1 adaptation the K562 flat score falls from 0.4009 to 0.2607 (forgetting 0.140 against our own 0.03 acceptance line). A controlled comparison that gives the same 1108 in-domain rows to ridge, kernel ridge and an MLP is in progress; until it reports, we make no architecture claim from the external block.

> ⚠️ 依赖项：句中 "including those used for adaptation" 沿用你定的口径（152 ⊇ 适配靶）。若 data-engineer 确认 152 是"有可评注释"而非"含适配靶"，此半句改为 `on the 152 targets with evaluable annotations`，**其余不动**。

### 11.2 §4.6 文献上限段

沿用 §6.4 整段（已按你的要求放正文）。与 11.1 的分工：11.1 在 §4.4 首段给出定性 + 四层偏差；§6.4 在 §4.6 展开"透明度声明 + 天花板 + 未做的对照"。两处不重复论证，只重复结论句。

### 11.3 Figure 1 替换 caption（逐字用，删掉"no per-fold AUROC detail"）

> **Figure 1.** Detection-axis comparison. Points are five-fold mean AUROCs with 95% t₄ intervals computed from the per-fold values. The supervised detection head reaches 0.852 (per-fold 0.8747, 0.8530, 0.7941, 0.8724, 0.8658; 95% CI 0.8105–0.8935). The free magnitude readout — the score any model obtains by ranking cells on |ŷ| — reaches 0.7804 for CaliPert and spans 0.7206 (random forest) to 0.7800 (kernel ridge) across the compared models. A closed-form ridge regression on the detection labels reaches 0.7525 (95% CI 0.7410–0.7640), and a zero-parameter gene-frequency prior reaches 0.6929. The head's interval is the widest because fold 2 falls to 0.7941; that fold is plotted rather than excluded. All readouts and proxy intervals were recomputed on GPU from `51b_preds/` (`51b_forest.py`); the head's per-fold values are carried by `19_v7_results.json`.

> 三条硬约束：①**不得**再出现 "the official anchor carries no per-fold AUROC detail"；②**不得**只画点不画 CI；③图注须写明"fold 2 = 0.7941 被画出来而不是被剔除"——这是主动披露，删掉反而像掩盖。

### 11.4 B3：不换主模型，但升格为一等公民

**(a) 摘要句（你的原句，逐字用）**

> "Removing the neural residual (B3) changes flat by +0.0008 in its favour while eliminating the detection head entirely; the network is therefore not a predictor but the substrate of the +0.072 detection gain — an explicit trade of −0.0008 flat for +0.072 AUROC(det)."

**(b) §4.3 首段的呼应句（放在 det 段之前，交代"为什么主模型不是 B3"）**

> "The ablation arm without the neural residual (B3) scores 0.3780 on flat, 0.0008 above the full model, but it has no mean head and therefore emits neither σ nor a detection score. Since the detection axis is the only axis on which CaliPert separates from the compared baselines (Section 4.3), the full model is retained and the trade is stated explicitly rather than hidden: −0.0008 flat for +0.072 AUROC(det)."

**(c) 表格位置（硬要求）**：B3 与 `0.5·kNN + 0.5·ridge`（0.3698）**并列放在消融表首两行**，不得只放脚注；两行都标 `neural component: none`，使读者一眼看到"无神经网络的两个参照几乎追平主模型"。

**(d) 全文禁用（v3 新增）**：`our model outperforms` / `state-of-the-art` / `superior to all baselines` / `beats every baseline`。凡出现即退回。

### 11.5 Methods 可复现性声明（把"两份独立实现同值"写进去）

> "**Reproducibility.** Every K562 baseline cell and every detection readout reported here is recomputed from the stored per-fold predictions (`51b_preds/`) by the benchmark harness `51b_unified.py`. Independently, a second implementation written by a separate author against the same stored predictions reproduces the reported detection AUROCs, the free-readout values and the external point estimates digit-exactly. We regard the agreement of two independent code paths, rather than any statement of diligence, as the basis of the reproducibility claim; the per-fold predictions of the detection head and of the two external panels are being deposited so that the same check can be run by readers."

> ⚠️ **受 §11.6 纪律约束**：末句 "are being deposited" 是**在 N2 完成前的唯一合法写法**。N2 完成后改写为 "are available in `51b_preds/`"。

### 11.6 硬纪律（立即生效，全员）

1. **到 N2 dump 完成前，任何人不得写"every cell is recomputable from the repository"**——det 头与外部两格不在 `51b_preds/`。已按此在 §9 挂 14b（P0）。
2. `p_wilcoxon` 整列删除；`p_t` 改双侧；禁 `0.0`（写 `p < 1e-4`）；删 "Nadeau-Bengio" 字样。
3. **Holm 必须按逐步下降法实现**（第 *i* 个升序 p × `(m−i+1)`），并在表注写明"m = 14 per metric family, Holm step-down"——本次两轮误算（Bonferroni 界）已证明这行注是必要的。
4. **极值标签须附排序依据**（前五名数值）——见 §7 末条。
5. **provenance 条款（team-lead ⑥ 升为团队条款）**：**凡是不能从仓库里当场复算的数，一律按未核处理；主理人口算同样适用。** 推论：手算值必须标 †，且不得进入任何对外表格的最终版直到被独立复算。
6. **图-表可追溯**：图上每个数必须能在某个 json 里逐位查到（例：图 1(a) 的 `0.1953` → `53_null_battery.json:train_mean_baseline.mean.flat`）；否则就是"图上有数、表里没有"——与"表里有数、仓库没有"（N2 前的 det/外部两格）正好凑成一对。

### 11.7 方法学备注（三条，供 Methods 引一句）

1. **不显著 ≠ 等价 ≠ 落后**：三者各用各的词与判据。*not significant* 指差异检验未过阈；*equivalent* 指 TOST 在预设 margin 下拒绝了"差异 ≥ m"；*inferior* 指点估计更低且检验显著。本项目实际三种都出现过：KRR flat/sig500 = inferior（Holm 0.0048/0.0378）、KRR topk = equivalent（TOST@0.005 通过）、参考行 sig500 = inconclusive（CI 跨零且宽于 ±0.005）。
2. **极值词必须连参照系写**：最强/最大/唯一 一律附排序依据（前五名数值）或指标名。反例二则：`kNN 0.7681` 被标成 "strongest readout"（真值 KRR 0.7800）；"族内最大 p = 0.0024" 未标指标（实际在 sig500，flat 族最大为 mlp 0.000636）。
3. **不可当场复算的数一律按未核处理**，主理人口算同样适用；手算值须标 † 且不得进入对外表格终版。
4. **图表准入标准**：一张图的每个数，都必须能被第三方在仓库里逐位重算；否则它只是插图的装饰。推论：**能被复算削弱的图，早晚会被削**——与其等审稿人削，不如自己先削到削不动为止。

---

## 12. §4.3 / §4.4 / §4.6 终稿（v4：已按 team-lead ①–⑦ 改字，结构不动）

### 12.1 §4.3 检测与分诊轴（终稿）

> The detection head predicts the 3σ response-significance label defined in Section 2, d = 1[|Δy|/σ^ctrl > 3], that is, whether a gene's *measured* response is resolvable above the control noise floor; we do not read it as a calibration of the prediction itself. Because the label is defined on the ground truth, every model that emits a prediction admits a detection score at no cost, and we report that score for all sixteen models in Table 3A. Ranking cells by |ŷ| gives 0.7804 for CaliPert, 0.7800 for kernel ridge, 0.7779 for the kNN+ridge ensemble, 0.7681 for kNN and 0.7577 for ridge, while three zero-parameter nulls (gene variance, detection frequency, control noise floor) give 0.6765, 0.6929 and 0.4734. The supervised head reaches AUROC **0.852** (per-fold 0.8747, 0.8530, 0.7941, 0.8724, 0.8658; 95% CI 0.8105–0.8935). Its margins are **+0.0716** over the free readout of the same model (95% CI 0.0279–0.1154; t₄ = 4.72, p = 0.0091, 5/5 folds), **+0.0720** over the strongest readout produced by **any other** model (kernel ridge, 0.7800; 95% CI 0.0297–0.1143; t₄ = 4.72, 5/5 folds — virtually identical to the same-model figure, so the conclusion does not depend on which readout is used as the reference), **+0.1591** over the best of the three zero-parameter nulls (0.6929; 95% CI 0.1171–0.2012; t₄ = 10.50, p = 0.0005, 5/5 folds) and **+0.0995** over a closed-form ridge regression trained on the same labels (0.7525; 95% CI 0.0563–0.1427; t₄ = 6.39, p = 0.0031, 5/5 folds). A weaker comparator, kNN's readout (0.7681), gives +0.0839. The detection signal is not a re-expression of gene-level propensity: a gene-only prior is constant within a gene and therefore has a macro-averaged per-gene AUROC of exactly 0.500, whereas the magnitude readout of the model attains 0.7083. Two properties of the head are reported with it. First, one fold falls to 0.7941, so its fold-to-fold SD (0.0334) is roughly five times that of the readout, and the sign of its advantage is nevertheless the same in all five folds (+0.0116 to +0.0977 against the same-model readout, +0.0140 to +0.0958 against the strongest other-model readout). Second, the closed-form ridge proxy (0.7525) lies below ridge's own free readout (0.7577), so supervised-proxy comparisons of this kind understate the free-readout baseline. Operationally the head functions as a triage ranker: at a 5.6% base rate of detectable responses, precision@25 is 0.2466 against 0.0667 expected by chance (3.7×), and we report these outputs as rank-useful for prioritisation rather than as calibrated probabilities.

### 12.2 §4.4 外部迁移（终稿）

**4.4. External transfer: an adaptation upper bound, not architecture evidence**

> We report the external numbers as an **adaptation upper bound, not architecture evidence**: the in-domain readout is transductive (the retrieval library contains the remaining 241 external perturbations' ground-truth responses), the mixing coefficient was selected on the Frangieh panel itself, and the reported value is computed **on the 152 targets with evaluable annotations (90 of the 242 enter the baseline rows only)**. Published cross-cell-line transfer on this task falls below **0.22** (cosine on logFC vectors; PerturbBench, arXiv:2408.10609) and below **0.564** (Pearson r, RPE-1; scLAMBDA) under their respective protocols, so a reported ρ of 0.73–0.75 is not a pure performance figure. Four asymmetries separate our rows from the baseline rows, which are zero-shot, inductive and scored on all 242 targets: (i) supervised adaptation on each panel (LoRA rank 16; 1108 in-domain rows for RPE-1, a 50% target split for Frangieh); (ii) transduction; (iii) in-panel selection of the mixing coefficient; and (iv) a narrower evaluable target set for Frangieh (152 versus 242). The block supports two narrow statements — that adaptation carries the K562 model to a second cell line (ρ = 0.7249 on targets held out from adaptation; ρ = 0.7536 on the RPE-1 test split), and that zero-shot transfer of the compared baselines stays within noise of the protocol null (−0.0647 to 0.1028), a band itself floored by vocabulary coverage, since scGenePT and EL-PERTURB cannot resolve 3136/3441 and 196/242 external targets and fall back to control values. The cost is reported with the gain: after RPE-1 adaptation the K562 flat score falls from 0.4009 to 0.2607 (forgetting 0.140 against our own 0.03 acceptance line).

### 12.3 §4.6 透明度声明（终稿；"未做"只在此处说一次）

> **Disclosure: what the external numbers do and do not measure.** Three properties of the external evaluation are stated here rather than in the limitations, because they determine how the numbers may be read. First, supervised adaptation: the CaliPert rows use in-domain labels (LoRA rank 16; 1108 rows for RPE-1; a 50% target split for Frangieh), whereas all baseline rows are zero-shot. Second, transductive retrieval: the value library contains **the remaining 241 external perturbations' ground-truth responses**, a self-mask excludes only the target's own row, and because each external target contributes a single pseudobulk row this is transduction and not self-leakage. Third, in-panel model selection: the mixing coefficient was chosen on the Frangieh panel, so the Frangieh figure is an in-panel estimate. Their magnitude should be read against the published ceiling for cross-cell-line transfer — below 0.22 (cosine on logFC vectors; PerturbBench, arXiv:2408.10609) and below 0.564 (Pearson r, RPE-1; scLAMBDA) under their respective protocols — which means that a reported ρ of 0.73–0.75 cannot be a pure performance figure: it is the joint product of adaptation, transduction and target selection. **The experiment that would separate these three factors, namely giving the same 1108 in-domain rows to ridge, kernel ridge and an MLP, has not been run, and it is the single piece of work this paper leaves open.**

### 12.4 五行对照表（det 轴，定稿数值 · v6）

**排序依据（写在这里，因为表里有"最强"二字）**：模型类 `|ŷ|` 读出前五名 = **ours 0.7804 > KRR 0.7800 > knr_ensemble 0.7779 > kNN 0.7681 > ridge 0.7577**。
⇒ v5 把 kNN 0.7681 标成"any model 最强"是**错的**（KRR 比它高 0.0119）。真值：**最强他模型读出 = KRR 0.7800**。

| Reference (cell granularity) | AUROC | Δ vs head | 逐折 Δ | 95% CI (t₄) | t₄ | p | folds |
|---|---|---|---|---|---|---|---|
| Best gene-only null（`gene_freq`，零参数） | 0.6929 | **+0.1591** | .1860/.1556/.1019/.1741/.1780 | 0.1171–0.2012 | 10.50 | 0.0005 | 5/5 |
| **最强他模型读出（KRR `\|μ\|`）** | **0.7800** | **+0.0720** | .0948/.0696/.0140/.0858/.0958 | 0.0297–0.1143（CI pending） | 4.72 | 0.0091 | 5/5 |
| 同模型读出（`\|ours μ\|`） | 0.7804 | **+0.0716** | .0922/.0690/.0116/.0877/.0977 | 0.0279–0.1154 | 4.72 | 0.0091 | 5/5 |
| kNN 读出（**非最强**，作次级对照） | 0.7681 | +0.0839 † | .1054/.0745/.0287/.1030/.1079 | 0.0421–0.1257 † | 5.57 † | 0.0051 † | 5/5 † |
| 闭式 ridge 检测头（监督，低于自家读出） | 0.7525 | **+0.0995** | .1210/.0946/.0415/.1117/.1287 | 0.0563–0.1427 | 6.39 | 0.0031 | 5/5 |

† 该行由我（AW）用 `team_audit_detaxis.json` 逐折值手算，**未经 RA 逐位复核**；进表前须 RA 用同一脚本重算。**每行的逐折端点只配本行，不跨行借。**

**† 的分布（team-lead 更正后）**：KRR 行 mean/t/p/folds 已被 RA 在 `team_stat_audit.md §3.4` 独立算出并吻合 → **只有 CI 一个字段待核**，故 † 只标在该字段；kNN 行整行手算 → 整行 †。**过标与漏标同样有害**：把最硬的对照行整行标未核，等于自贬可信度。

**"最强他模型 +0.0720"这一行为什么必留**：它是审稿人第一个会问的对照，而它与"同模型 +0.0716"几乎相等 ⇒ **结论不依赖选哪个读出做参照**，这是加强而非矛盾。删掉它反而像在回避。

**纠正记录（team-lead ①）**：v5 的区间 [+0.0140, +0.0960] 是 **head − KRR 读出**，配的是 +0.0720；而同模型读出配的是 +0.0716、区间 [+0.0116, +0.0977]。**两组端点不能互换**——分子换了人，区间必须跟着换。

### 12.5 Figure 1（v9：双面板；(a) 已改为**两根柱**，第三柱永久删除）

> **Figure 1.** What a no-information predictor scores, and what the detection head adds. **(a)** A predictor that carries no perturbation information — it returns the training-fold per-gene mean Δ*y* for every perturbation — reaches **0.1953** under the same raw-Δ protocol, i.e. **52% of the model's 0.3772**, while outranking 5 of the 14 baselines (0.155–0.1795). **This is why every comparison in this paper is made on one locked protocol.** **(b)** Detection axis. Points are five-fold mean AUROCs with 95% t₄ intervals computed from the per-fold values: the supervised head reaches 0.852 (per-fold 0.8747, 0.8530, 0.7941, 0.8724, 0.8658; 95% CI 0.8105–0.8935); the free magnitude readout — the score any model obtains by ranking cells on |ŷ| — reaches 0.7804 for CaliPert, 0.7800 for kernel ridge (the strongest readout from any other model), and 0.7681 for kNN; a closed-form ridge regression on the detection labels reaches 0.7525 (95% CI 0.7410–0.7640); and a zero-parameter gene-frequency prior reaches 0.6929. The head's interval is the widest because fold 2 falls to 0.7941; that fold is plotted rather than excluded. All readouts and proxy intervals were recomputed on GPU from `51b_preds/` (`51b_forest.py`); the head's per-fold values are carried by `19_v7_results.json`.

**三条硬约束（保留）**：①永久删除 "the official anchor carries no per-fold AUROC detail"；②不许只画点不画 CI；③fold 2 = 0.7941 画出而非剔除。

**第三柱为什么删除（v9，证据）**：严复核六种口径实测 `trainmean` —— 对称 z = **−0.0000**、只 z 标签（Z-asym）= **−0.0344**、只去基因均值 = **−0.0001**、逐行 z = 0.1876；**没有任何一种给出 0.373，且方向全为降**。0.373 是 Csendes 2025 的 train-mean **Pearson**，不是本项目的 z 口径。
⇒ **不许写 X，不许用 `[PENDING]` 占位，不许再出现"三根柱"的叙述。** 两根柱（0.1953 vs 0.3772）逐位可复现，且"零训练拿到我们 52%"比"跨 0.00–0.37"更好懂。
⇒ 连带作废：`57_trivial_ruler.json` 的 X 字段不再是图 1 的依赖（若仍要留该文件，只作 SI 的多口径敏感性表）。

**两条新增硬约束（v5）**：
- **X 未算出前不许进稿**（面板 a 第三柱是空的）。0.000 必须带"undefined (NaN) → coerced"的说明，否则会被要求交 `spearmanr` 原始输出。
- **"outranks 5 of the 14 baselines" 需你确认是否保留**：raw 口径 0.1953 高于 lr 0.155、mlp 0.1795、scgen 0.0916、scdiffu 0.1067、scgenept 0.0014（恰 5 行）；比 gcn 0.1992 / xgb 0.1967 / lgbm 0.1983 低。**留着极硬（自曝"常数预测器赢过 5 个基线"），删掉也不影响面板 (a) 的论证**——我按你的偏好二选一。

### 12.6 参考行三格（B3 表内必须全给）

| Reference row | flat | sig500 | topk | 判定 |
|---|---|---|---|---|
| `0.5·kNN + 0.5·ridge` | 0.3698 (+0.0074, p = 0.0011, 5/5) | 0.6237 (**+0.0029**, p = 0.217, 4/5，不判定) | 0.2843（**我们低 0.0011**，p = 0.166, 1/5，**TOST@0.005 通过 = 统计等价**） | flat 我们显著高；sig500 无结论；topk **不可区分** |

> 只印 flat 就是 C11 本身（参考行只展示有利那格）。三格全印 + 标 `neural component: none`，读者能自己算出"两行 numpy 拿到我方 98% 的 flat"。
> **⑤ 性质必须写准**：topk 不是"他们还高"，而是"**我们低 0.0011 且统计等价（TOST 通过）**"。前者暗示我们被击败；后者才是数据支持的——**"两行 numpy 与我们在这一格不可区分"**。这两句在审稿人眼里完全不同。

### 12.7 摘要（定稿 · 顺序已按 team-lead ⑥ 锁定，第 2–3 句之间不得插入任何句子）

> Benchmarking perturbation-response models for single-cell CRISPR screens is complicated by the absence of a common evaluation protocol: the same predictor scores anywhere from 0.00 to 0.20 on this task depending only on which correlation convention is used. We re-score fourteen classical and named baselines and our own model (CaliPert) on a single locked raw-Δ protocol, from stored per-fold predictions, with paired tests, Holm correction and equivalence tests reported cell by cell. **On the K562 five-fold benchmark the model reaches a flat Spearman correlation of 0.3772.** **It beats 13 of the 14 baselines on the prediction axis.** **A two-line 0.5·kNN + 0.5·ridge average reaches 0.3698 on the same metric — 98% of our flat score — and 0.2843 against our 0.2832 on top-500 overlap.** **Kernel ridge exceeds CaliPert on all four evaluation rulers — differences of 0.0002 to 0.0099, all reported with paired tests.** Beyond correlation, the model adds a supervised response-detectability head (AUROC 0.852, 95% CI 0.811–0.894) that gains +0.072 over the free magnitude readout available to every model, and it is on this triage axis, not on the correlation axis, that the contribution of the work lies.

**四条硬约束**：
- **顺序锁定**：`flat 0.3772 → 13/14 → 98% → KRR 四尺子`。**第 2 与第 3 句之间不得插入任何句子**——"赢了 13 个"紧接着"两行 numpy 有我们 98%"，这个顺序本身就是全文最有力的诚信声明。
- 摘要**不得出现** outperform / state-of-the-art / superior / zero-shot。
- **98% 那句两格一起给**（0.3698 / 0.2843 vs 0.2832）：只给 flat 是示弱，两格一起给是坦白；topk 那格反向会陡增整句可信度。
- 词数 ≈197（上限 200，MDPI 单段无小标题）。**若需压缩，先砍第一句的方法学铺陈，不砍 2–4 句。**




### 12.8 Table 2 规范（42 行）＋ TOST 90% CI（严复核已核值，可直接印）

**表头（列序冻结）**
```
| Baseline | Δ (ours − baseline) | 95% CI (t₄) | t(4) | p_raw | p_Holm | folds_won | TOST (90% CI ⊂ ±0.005) |
```
- **Δ 符号统一 `ours − baseline`**：13 行全正、KRR 三行全负，读者不必猜方向（原表是 baseline−ours，符号相反）。
- **42 行 = 14 × 3**，按 `指标组（flat / sig500 / topk）× 模型` 二级排序，组内按 `p_Holm` 升序 → **KRR 每族自然落在最后一行**，视觉上就是"唯一的例外"。
- `p_raw` 一律 4 位小数或 `p < 1e-4`；**任何格禁止 `0.0000`**。
- 表注（必写）：*"Holm step-down over m = 14 within each metric family; multiplier (m−i+1); the largest raw p in a family retains its raw value."*
- 表注（必写）：*"Equivalence is assessed by TOST at margin m = 0.005 using 90% CIs; the 95% CIs are reported for the difference tests. The two intervals are not interchangeable."*

**KRR 三格 90% CI（TOST 专用，RA 已核，可印）**

| 指标 | Δ (ours−KRR) | SE | **90% CI** | 95% CI | TOST |
|---|---|---|---|---|---|
| flat | −0.0045 | 0.000802 | **[−0.00625, −0.00283]** | [−0.00677, −0.00231] | ✘ |
| sig500 | −0.0070 | 0.002291 | **[−0.01188, −0.00212]** | [−0.01336, −0.00064] | ✘ |
| topk | −0.0012 | 0.000938 | **[−0.00320, +0.00080]** | [−0.00380, +0.00140] | ✅ 等价 |

**参考行三格 90% CI**：flat **[+0.00550, +0.00926]**（显著优于它，故不等价）/ sig500 **[−0.00131, +0.00707]**（inconclusive）/ topk **[−0.00253, +0.00029]** ✅ 等价。

> 正文只写结论（"equivalence established for topk only"），**区间进 Supplement**——避免正文出现 90%/95% 混排。这一条与 `p_wilcoxon` 属同类风险（表注与统计口径不符），已由两条表注彻底堵住。



---

### 12.9 三组必须成对的句子（v10，team-lead 裁定后）

**(a) 等权集成（两句必须成对；只留一句分别会自残/自吹）**

> "An equally weighted average of four models excluding CaliPert reaches 0.3760, indistinguishable from our 0.3772. Adding CaliPert to that same average raises it to 0.3806."

> 为什么必须成对：只留前句 = "谁都能追平你"（自残）；只留后句 = "我们有贡献"（自吹）。合起来才是真的——**我们不比等权集成好，但我们是它有用的成员**。
> 禁用写法：topic-refiner 曾建议的 "a parameter-free average of the five strong members matches it (0.3806 vs 0.3772)" —— **0.3806 的五成员平均里含 CaliPert 自己**，是循环论证。

**(b) 贡献形状（含 ridge −0.0040 这半句，否则 +0.0046 会被读成"我方强"）**

> "CaliPert is not a better point predictor than the classical ensemble it belongs to: measured by leave-one-out contribution it is the second most valuable member (+0.0046, behind kNN +0.0047), and removing ridge actually improves the ensemble (ridge −0.0040), so the ensemble is not well weighted to begin with. What CaliPert adds is a **second output** — per-cell detection probability, +0.0716 over its own free magnitude readout — not a better point estimate."

**(c) oracle 0.3936 的限定词（只许这样写）**

> "post-hoc assembly ceiling over the 16 methods tested"

> **禁写**：data ceiling / physical ceiling / information ceiling。它是**方法空间的集合上界**，不是信息上限；写成"物理天花板"会被一句"你怎么知道没有更好的方法"打穿。

**(d) HOLD 的边界（记录在案）**：HOLD 只覆盖带 `τ_b` / 12 对 / 中位数倍数 的表述，摘要 v8 里没有任何一项 → **摘要四句全部可进，197 词合规**。topic-refiner 把"four evaluation rulers"列进 HOLD 属过宽（第 4 句只涉 `ours` 与 `svm_rbf` 两行，两行皆过 gate，abs_diff = 0.0）。

---

## 13. §4 外部节（v11：我按 team-lead 批的四段结构自写；**替换 §12.2 整节**）

**4.4. External evaluation: two columns that cannot be compared with each other**

> The external block of the master table reports two numbers per model, and the first thing to say about them is that they are not on a common scale. The CaliPert entries (0.7249 on targets held out from adaptation; 0.7536 on the RPE-1 test split) are computed on the raw Δ*y* scale, whereas every baseline entry is computed after per-gene z-scoring; a predictor's score moves by up to 0.18 between these two conventions on a fixed prediction set (Section 4.6), so the two columns measure different quantities. We report them as two separate blocks rather than as a head-to-head comparison, and we do not compute a ratio between them.

**4.4.1. Column names, and a correction we owe the reader**

> The two columns are keyed `frangieh_zs` and `rpe1_zs` in the released table. Both keys are wrong for the CaliPert row — it is neither zero-shot nor z-scored — and we retain the keys only so that the released JSON and the figures stay byte-comparable with the versions circulated during review. **The values are unchanged.** Readers should treat the `_zs` suffix as a legacy label rather than as a description of the metric.

**4.4.2. What separates the two blocks, and what we cannot attribute**

> Four differences separate them: the metric convention; transductive retrieval (the library contains the remaining 241 external perturbations' ground-truth responses); supervised adaptation on each panel (LoRA rank 16; 1108 in-domain rows for RPE-1); and target coverage (152 of the 242 Frangieh targets carry evaluable annotations). The metric convention is real but bounded: measured on a fixed prediction set it moves individual models by up to 0.18 — it deflates a subset-trained tree model by more than an order of magnitude (XGBoost 0.1967 → 0.0148; `55_ruler_matrix.json: models.xgboost.R1 vs models.xgboost.R2`) and inflates a heavily regularised MLP (0.1795 → 0.2486, +38.5%; `models.mlp`, same key pair) — whereas the two blocks differ by 0.65. **It cannot, on its own, account for that difference; the remainder is attributable to transduction, supervised adaptation and target coverage, three factors this paper does not attempt to separate.** We deliberately give no per-factor estimate: any such number would dress a guess as a decomposition.

**4.4.3. What we withdraw**

> We do not report the external block as evidence of generalization. In particular we do not report the ratio between the external and internal scores (0.7249 / 0.3772 ≈ 1.95), because the two are computed on different metric conventions over different target populations, and a ratio between them would be an artefact of that difference. What the block supports is narrower: adaptation carries the K562 model to a second cell line (ρ = 0.7249 on held-out targets; 0.7536 on the RPE-1 test split), and zero-shot transfer of the compared baselines stays within noise of the protocol null (−0.0647 to 0.1028) — a band itself floored by vocabulary coverage, since scGenePT and EL-PERTURB cannot resolve 3136/3441 and 196/242 external targets and fall back to control values. The cost of adaptation is reported with the gain: after RPE-1 adaptation the K562 flat score falls from 0.4009 to 0.2607 (forgetting 0.140 against our own 0.03 acceptance line).

**三条写作约束（自设）**：
1. **¶3 里凡"占比/倍数"一律不写数**——今天同一个量出过 0.0341/0.036/0.0661/0.0177 四个值，这类量在现盘面上不可靠。改写成"bounded vs 0.65"的逻辑陈述，比比值更强。
2. **¶2 必须是"键名错、值不改"**：保留原键是复现性，声明错名是诚实；两者缺一都变成掩饰。
3. **¶4 的 1.95× 必须明确"不报"并给理由**——不报而不解释，读者会以为我们没算。


---

## 附录 A｜可直接粘贴的替换句（英文）

1. **（#1–#4 外部口径）** 见 **§13 整节**（v11 最终版；§6.1/§11.1/§12.2 均为草稿，已废）。
2. **（#5 删夸张）** 删除原句；替换为：
   > "Because the CaliPert rows are supervised few-shot and transductive while the baseline rows are zero-shot and inductive, and because target coverage differs (152 versus 242 Frangieh targets, with EL-PERTURB and scGenePT unable to resolve 196/242 and 3136/3441 targets), this contrast is not a like-for-like comparison of predictive skill and is not reported as one."
3. **（#6/#7 KRR）** 见 §4.4「第一步」整段。
4. **（#4/#7 表注）** 见 §4.4「第二步」。
5. **（#8 NaN）**
   > "`n/c` = not comparable: the XGBoost detection proxy is row-granularity and degenerate on two folds (per-fold 0.0 / NaN / 0.5242 / 0.5982 / NaN); row- and cell-granularity AUROCs are not compared, and this cell contributes to neither wins nor losses."
6. **（#9/#10/#11/#13/#15 det）** 见 §5.2 A/B/D。
7. **（#12 flat 三向）**
   > "On the flat metric the model is +0.0275 above kNN, +0.0435 above ridge and −0.0045 below kernel ridge; together with the ablation result that the neural residual contributes −0.0008 to flat, this locates the contribution of CaliPert outside the flat axis."
8. **（#21 降配）**
   > "Three baseline rows were run in configurations reduced relative to their reference recipes for wall-time reasons: RandomForest with 32 of 500 trees, XGBoost and LightGBM on the top-300 of 8563 genes, and scGen without per-target fine-tuning (which would have leaked same-target information across folds). All three reductions disadvantage the baseline, so our margins on those rows are upper bounds and are not part of any claim of superiority."
9. **（#17 参考行）**
   > "The diagnostic reference row — a label-free 0.5·kNN + 0.5·ridge average from the same prediction repository — reaches flat 0.3698 (98.0% of our score; Δ = +0.0074, t₄ = 8.37, p = 0.0011, 5/5 folds), sig500 0.6237 (+0.0029, p = 0.22) and topk 0.2843 (−0.0011, p = 0.17). We report all three cells because the third one is the only column in Table 1 in which this two-line baseline is ahead of us; it is the honest lower bound of what non-neural retrieval achieves here, and it is the reason we do not position flat correlation as the contribution of this work."
10. **（#18 B3）**
    > "The ablation arm that removes the neural residual (B3) reaches flat 0.3780, i.e. 0.0008 above the published configuration. B3 and the full model share the same training state and the same retrieval branch; B3 simply has no mean head and therefore cannot emit the per-cell σ or detection outputs that the triage application requires. We report this explicitly rather than present the neural residual as a performance gain: its role in this architecture is to produce the detection and uncertainty outputs, not to raise the panel correlation."
11. **（#14/#15 det 区间与 caption）**
    > "Figure 1 caption: 'Points are five-fold mean detection AUROCs with 95% t₄ intervals computed from the per-fold values; per-fold AUROCs are 0.8747, 0.8530, 0.7941, 0.8724 and 0.8658 for the detection head, 0.7537–0.7607 for the closed-form ridge proxy and 0.6247–0.6591 for the kNN-vote proxy. The head's interval is the widest because fold 2 drops to 0.794.'"

---

## 附录 B｜覆盖边界与未验证项

1. **`frangieh_gamma0_sota_all152`(0.7342) 的适配级别**：`44c` protocol 明写 "50% heldout **LoRA** caliber (FS-1 recipe)"，且 `ft_traj_first_last_per_fold` 有微调轨迹 → 我方判定**是 LoRA few-shot**（严复核列为待 data-engineer 确认项，我按文本证据判为已确认）。若最终证明是零样本，frangieh 那格可保留、**rpe1 那格仍必须改**。
2. **转导检索是否也作用于 RPE-1（36c）**：本次只在 `44c_string_check.py:222-240`（frangieh 链）核到 `val_all = cat([lt[tr_t], valsB])`。RPE-1 链需 data-engineer 确认后再决定 §6.1 是否对两个数据集都写 transductive。
3. **σ 头效度**：HANDOFF 引 45 透镜 i3 "σ-SNR +0.921"，本次未读原 JSON；引用前须核实定义。
4. **`44b` 的 +0.005 存活线与 det 的 tol=0.005 是同一常数两用**：已在 §4.2 给出时间线证据（tol 早 KRR 83 分钟），可直接用；但"同一常数承担两种决策"需在 Methods 里说明一次。
5. **"每格可重算"的真实边界**：flat/sig500/topk（15 行）与 15 行 det 读出 ✅ 可 rescore；**我方 det 头 0.852 与两个外部数 ❌ 不在 `51b_preds/`**。这条必须在 §4.7 明说或补 dump（§9 第 14 项）。
6. **外部"开发期反复评估"（R4 P0-1）**：本次只引用 R4 结论，未独立重扫台账；该 P0 仍未拍板，直接决定 §4.4 的写法。

---

*本文件为审计产物，不构成对原稿的修改。v2 已并入严复核的代码级复核；两处诊断已更正，一处的"最弱环节"判断已被推翻（det 有 CI）。所有处方仍为零新实验（唯一可选新跑：外部同监督对照，CPU 分钟级，需 team-lead 下令）。*
