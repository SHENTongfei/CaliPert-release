# AAR Module Review — do-sci-research H39 五轮敌对审计 · CaliPert 51b 实证复盘

> 类型：模块评审（领导诊断 + 子代理 #6 补证据引用定稿）
> 依据：CaliPert 51b 基线套件上实际执行 H39 AAR 的 5 轮记录（`51b_aar/R1-R5 + AAR_full_report.md`，
> 子代理 #4 产出）+ 五轮子代理生命周期事故史（AGENT_OPS.md §1）
> 结论先行：**AAR 机制本身有效（R4 抓到 frangieh/rpe1 开发接触=P0，R2 逼出 KRR 丢格成对披露），
> 但 7 处机制缺口需回填，否则下个课题会重踩同样的坑。**

## 1. 什么起作用了（保留项）
- R1 同靶跨折 leakage=0 实证（`r1_leak_check.json`：2058 唯一靶 0 跨折）——清单 L1.x 直接可用。
- R4 揭盲核查（`r4_eval_events.txt`：frangieh 48 行/rpe1 52 行开发期评估事件流）——**全链路最有价值的一刀**：
  抓出"外部集被反复评估=不再是未接触确认集"，这是纯统计检查永远抓不到的无意识作弊。
- R3 黄金重跑 + rescore 逐位复核（`r23_gpu_check.json`）——预测仓库（51b_preds）让"数据真实性"可机检。

## 2. 历史条目（2026-11，已并入 G1–G7；原编号仅作档案保留，不再作为独立编号引用）
| # | 缺口（CaliPert 实证） | 建议回填到 H39 的位置 | 具体措辞建议 |
|---|---|---|---|
| G1 | **双外部队列没有"事前落盘"检查**：norman-35c 被锚点选择摸过、scPB 无未接触件，都到 R4 才暴露 → 补队列成本最高 | R4 §4.3 前置一节 | 新增 E4.7："未接触备用集必须在**外部 1/2 首次评估前**落盘+SHA 登记；届时没有=E4.7 BLOCK 而非 R4 事后 P0" |
| G2 | **模板路径假设**（perf_gate.json/data_qc.py/escalate.py）在真实课题缺失，五轮全靠临场适配 | §9 启动命令 | 新增"项目适配映射表"：无 perf_gate→主表 json+verdict；无 data_qc→黄金测试+rescore；无 escalate→台账 STATE 链 |
| G3 | **R2 三层全胜 vs 锁锚红线冲突无解法**：H39 要求"全指标严格胜"，但我们锚点已锁（事后改锚=NO-FAIL 红线）→ 全靠领导临场定"胜判面板" | R2 §2.1 前 | 新增 N0："开跑前 pre-register 胜判面板（主战场轴/披露轴二分）；BLOCK 判据按面板，披露轴只报不救；禁止以改锚/改口径替代升级" |
| G4 | **P0 降级只有"降"没有"恢复路径"**：frangieh/rpe1 降级后 H39 未定义 (a)补未接触集/(b)披露口径 二选一 | R4 §4.3 后 | 新增 E6："降级 P0 双路径：(a) 补未接触集（需 SHA+零接触台账证据）(b) 披露口径（数字保留+脚注降级声明）；选 (b) 时 G4a/G4b 改判'辅助证据'而非 FAIL" |
| G5 | **子代理生命周期泄漏无审计项**：#2 孤儿 gears 双写竞争（污染产物+浪费 40min）——R3 数据真实性轮查不出"进程层" | R3 §3.2 增探针 | 新增 D4.7："审计执行环境：交接后 python 孤儿扫（任务签名）+ 共享产物目录写者唯一性检查（mtime/锁文件）" |
| G6 | **AAR 自身无执行纪律**：审计代理死在半路（#4 平台错误、#5 step0 后死）→ AAR 报告可被"半完成"伪装完成 | §6 SOP | 新增"每轮完成=落盘+台账双件；汇总必须附五轮文件 mtime+行数清单；缺一轮=汇总作废" |
| G7 | **R5 提升空间无"锁锚退路"**：KRR sig500 差距的正确处置=进 limitations 不修（锁锚），但 R5 默认"找到提升空间就升级 L0-L8" | R5 §5.4 | 新增 Q8.5："若主模型锚点已锁（如 44b verdict），提升空间项只允许进 limitations/future-work，不得反向触发模型改动" |

## 3. 对本项目 §4/报告的影响（= 子代理 #6 工单 1 的范围）
- P0-1(b) 披露口径：frangieh/rpe1 加脚注"开发接触集（台账 48/52 行），z 协议揭盲复评=辅助证据；HepG2 补集经 6 项探源物理不可得（51b-hepg2-step0 fail 证据链）→ 前瞻性：未来获得未接触第三外部队列按 H39 补位"（limitations 前瞻性措辞，非自我否定）。
- P1×6：① norman 降级句 ② §4.5 种子声明改"19_v7 单种子 11 + 44 F1 三 seed 交叉" ③ xgb det NaN verdict→n/a（主表 json 该字段+§4 脚注） ④ 51b jsons 补 repo provenance（scgenept/el_perturb 缺；mlp commit_sha 疑误填→null+note） ⑤ rpe1 "few-shot LoRA(0.7536,36c)" 措辞+forgetting 0.1402 注 ⑥ §4.3 两句 limitations（det ~2% 不平衡 + KRR 不修定性）。
- **零数字改动**：14 行 k562 既有数字 + 外部 z 数字 + 统计块一律不动（只动 verdict ③ 一个字段与脚注/措辞）。

## 4. 给 skill 维护者的最小 diff（可选，领导批准后再动 aar_mechanism.md）
G1/E4.7、G2/§9 映射表、G3/N0、G4/E6、G5/D4.7、G6/§6 完成判据、G7/Q8.5 —— 七条一行一条，直接可贴。

---

## 5. G 条目 v2（5 字段生产格式 · 2026-11-26 严复核增补）

> **说明**：§2 的 G1–G7 是"缺口描述"格式（4 字段）。本节按 team-lead 指定的 5 字段生产格式重写，**内容是这一轮实证审计新挖出的、可机检的 7 条**。编号沿用 G1–G7 但语义已更新；§2 保留为历史。合并进 skill 时只需择一。
> 字段：`G# | 触发条件 | 检测方法 | 本项目实例 | 回填 skill 的原文 diff`

| G# | 触发条件（什么现象该报警） | 检测方法（文件:行 / 命令） | 本项目的实例 | 回填 skill 的原文 diff |
|---|---|---|---|---|
| **G1** | **外部数字超过文献同任务上限的 2 倍**，而主表未给出"评测许可分解" | `python -c "import json;print(json.load(open('44c_string_check.json'))['protocol'])"`（应见 `transductive`）；`grep -n "valsB = lt_ext\|val_all = torch.cat" 44c_string_check.py` | **K1**：外部 0.7342/0.7536 vs 文献上限 cosine 0.01–0.22（PerturbBench v4, arXiv:2408.10609）/ RPE-1 PCC 0.564（scLAMBDA）。许可分解：①**转导检索**（`44c_string_check.py:222-240`，检索值库含外部测试集其余 241 个扰动的真值 dY，仅 mask 本行；`frangieh_pseudobulk_xsec.npz` 为 242 组×1 行）②LoRA 域内监督（`36c_lora_rpe1_results.json`：`ft_rows=1108/te_rows=1198`；`36b_qonly` −0.0082 → 0.7536，Δ+0.76）③z 对齐（基线同享）④all152/242。 | 新增 **E6.1**：「P0 外部集降级必须附『许可分解表』，逐条给文件级出处并标注**基线是否同享**；若差值由『基线不享有的许可』承载，处置强制走 (b) 披露口径，不得走 (a) 补队列」 |
| **G2** | **主模型与"自身原料"的对照未强制**：基线是模型的组件、或诊断参考行只出现在单指标列 | `python -c "import json;d=json.load(open('51b_baseline_comparison.json'));print([r['k562_official'] for r in d['rows'] if r['group']=='reference'])"` —— 缺 `sig500`/`topk` 即报警 | **K2**：参考行 `0.5·kNN+0.5·ridge` = 0.3698，我方 0.3772（**+0.0074 = +2.0% 相对**），且它 topk 0.2843 > 我方 0.2832；**消融 B3（去掉 NN 残差）= 0.3780 > FULL 0.3772**（`44_ablation.py:553-554`）。分解：检索工程 +0.0082、神经残差 **−0.0008**。 | 新增 **E7.1**：「任何基线若为主模型的组件（或其集成），必须在主表标注『非独立对照』并单独计分；任何诊断参考行**必须三指标并列**，禁止只展示获胜指标；若 ablation 移除后主指标上升，论文不得以该指标作为主张」 |
| **G3** | **报告里的统计量不是它声称的那个检验** | `grep -n "p_w =\|p_t =\|Nadeau" 51b_master.py`；若 `p_wilcoxon` 由 `p_t` 赋值、或注释声称校正而实现无校正 → 报警 | **本项目三处**：`51b_master.py:105` `p_w = min(1.0, p_t)`（**p_Wilcoxon 是 p_t 副本，从未跑过 Wilcoxon**；n=5 精确下限 0.0625，故 0.0 数学不可能）；`:104` 注释写 Nadeau-Bengio 但实现是**裸单侧正态**；`p=0.0` 是 `math.erf` 在 z≈5.84 饱和（\|t\|≳8.26）。 | 新增 **E8.1**：「统计块必须附『检验实现自检』：每个 p 值注明检验名/分布/自由度/单双侧；凡由另一 p 赋值的列一律删除；Holm 必须用逐步下降乘数 (m−i+1)，禁止用 Bonferroni 界冒充」 |
| **G4** | **判定阈值（容差/等价界）无事前登记，或从另一个决策搬用** | `grep -rn "TOL\s*=" *.py`；若容差常数与另一判据（如消融存活线）同值且无 TOST → 报警 | **本项目**：`51b_master.py:37 TOL=0.005` 搬自 11-21 消融存活线 `44b_5fold_check.py:12`。同一绝对容差在三指标上分别是 **6.3σ / 2.2σ / 5.3σ**；TOST@0.005 在 KRR flat 上**不成立**（90% CI 下界 −0.00625 < −0.005）。 | 新增 **E8.2**：「任何『平/等价』判定必须：(i) 阈值事前登记并给出来源；(ii) 用 TOST（90% CI ⊂ ±m）而非点估计容差；(iii) 若阈值从其他决策搬用，禁止跨用」 |
| **G5** | **比较集小于可计算集**，且未说明为何只选这些 | 数非空格：`python -c "import json;d=json.load(open('51b_baseline_comparison.json'));print(sum(1 for r in d['rows'] if r['group']!='ours' and isinstance(r['k562_official'].get('det'),(int,float))))"` vs 行数 | **K5**：det 列只有 **2 个**有限值（ridge 0.7525 / knn 0.6317）+ 1 个 NaN（xgb，因 `synthetic 0.0/NaN` 且 `NaN>0.852` 恒 False → 被判「赢」），**11 行 n/a**；而 det 标签是 GT 定义（`|dY|/ctrl_std>3σ`），**15/15 个模型都能用 \|ŷ\| 打分**（我 40 秒算完）。 | 新增 **E9.1**：「凡断言『基线不具备某能力』，必须区分『能力不存在』与『未计算』；若该能力可由已有预测免费导出，比较集必须穷举或给出排除依据」 |
| **G6**（**重点条**） | **读者无法取证**：主表任何一格的原始预测不在预测仓库里 | `python -c "import numpy as np;print(np.load('51b_preds/<m>.npz').files)"` —— 缺 `pred_main_*` 或 `pred_det_*` 即报警 | **K3**：det 0.852 与外部 0.7342/0.7536 **三格从未落盘**（`51b_preds/*.npz` 只有 `pred_main_0..4`，无 det 层无 σ；`51b_unified.py:142-143` 只聚合 flat/sig500/topk）。**全文最重的主张恰好是唯一不可重算的数字**；而 15 行的 \|ŷ\| det 读出反而可 1 分钟重算。 | 新增 **E10.1**：「主表**每一格**的原始输出必须在首次报告前落盘到预测仓库（含派生头：det logits / σ），且 `rescore()` 能逐位重算；做不到的格在表内标 `not-reproducible` 并降为非主张」 |
| **G7** | **正文声明与仓库数据直接冲突**（不只是数字错） | 对照 caption 与文件：`python -c "import json;print(list(json.load(open('19_v7_results.json'))['per_fold'].values())[0])"` | **本项目**：`51b_section4_draft.md` Fig 1 caption 写 *"the official anchor carries no per-fold AUROC detail"*，但 `19_v7_results.json:per_fold` 有 `auc=[0.8747,0.8530,0.7941,0.8724,0.8658]`，44b 同有；真实 95% CI = **[0.8105, 0.8935]**，且 fold2=0.7941 是唯一软肋（只比最强免费读出高 0.014）。 | 新增 **E11.1**：「凡写『无 X 数据/无法计算』，必须先跑一次『该数据是否存在』的检查并把命令写进附录；声明与数据冲突按 P0 处理（性质同数据造假，只是方向相反）」 |

**§5 与 §3（#6 工单）的关系**：§5 的 G1/G5/G6 直接覆盖 §3 的 P0-1(b)（外部口径）与 P1-③（xgb det NaN→n/a）；G6 是新增项，需在 #6 工单里加一条"从 `_xsec/v7_fold_states_seed11.pt` 前向 dump `pred_det_{0..4}.npz` / `pred_sigma_{0..4}.npz`"。

**合并纪律（防止双写）**：本节为**追加**，未改动 §1–§4 任何字节。落盘者：严复核（2026-11-26）。若 team-lead 决定改用 §2 的 4 字段编号，直接删本节即可，不影响其他内容。
