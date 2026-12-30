# 51b 执行规格（领导锁死 · 代理只执行）
> 日期 2026-11-25 · 专家诊断药方落地版 · v5 死因已复盘（平台回收后台任务/上下文膨胀/裸跑 CPU 重活）
> 本文件是决策记录。代理不得改"锁定"项；执行细节可自决并留痕。

## 0. 一句话
所有基线与命名软件统一放到 **44b 官方尺子**（raw dY 量纲扁平 Spearman，已锁：`51b_unified.py` 黄金测试 PASS）上重打分，补齐 A 组 ≥4 个有名有姓的开源扰动预测软件，产出一张带统计检验的主对比表，让"打败所有 baseline"成为**可复核、同尺子、真赢**的结论。

## 1. 环境与 GPU 强制令（PUA，用户原话级）
- 环境 = **plm_master_w1**（PLM 母环境的复制体）：`C:\Users\TS\.conda\envs\plm_master_w1\python.exe`。
- GPU：RTX 5080 Laptop 16GB（现空闲 ~13.7G）。**一切 CUDA 可做的活必须上 GPU，CPU 只做"迫不得已"且逐条台账留痕。**
- GPU 任务一律走 **gpuq 调度器**（do-sci-research SIR-0）：`C:\Users\TS\.agents\skills\gpuq\`。
  `python -I scripts\start_scheduler.py` 启动（自动从 state 恢复）；任务入 `config\tasks.json`
  （task cmd 指向代理新建的 `51_runs\51b_gpuq\<job>.py`，用 `task_wrapper.py` 心跳；
  声明 min/target/max_mem_mb；断点=per-fold partial npz，崩溃 resume 不重跑）。
  若调度器起不来：修好后用；修不动 → 台账记 "gpuq-fallback-direct-foreground" 例外，
  退化为**串行前台** CUDA 直跑（仍 GPU，绝不切 CPU）。
- 线程纪律：每个进程 `OMP_NUM_THREADS=2`、`MKL_NUM_THREADS=2`、`torch.set_num_threads(2)`；串行；绝不杀用户进程；大任务前 `check_gpu_budget(4000)`。
- RAM 守卫：系统 31.7G 总 / ~5.5G 空闲。加载 ≥5GB 对象（rf joblib、单细胞大矩阵）前必须 free≥6G；逐折加载、`del + gc.collect()`；单细胞原生工具（GEARS/scGenePT）用 v5 probe 口径（K562 32-cell 控制子样本、B=64、AMP，峰值 7.7G 已实测）。
- **唯一允许的两个 CPU 例外**（台账 detail 逐条写明，不许新增）：
  1. `rf`：sklearn RandomForest 无 GPU 后端（cuML 仅 WSL）→ 32 树多输出 CPU（gpuq CPU 背填槽）。
  2. `lightgbm`：LightGBM 4.7 PyPI wheel 无 GPU 构建（`-DUSE_GPU=1` 源码构建 out-of-scope）→ CPU 留痕。
  其余 8 个 B 组模型全部有 GPU 通路，禁止 CPU。

## 2. 锁定尺子（不得改动）
- 内部 K562 = `51b_unified.official_metrics`（44b 口径：flat / sig500 / topk，raw dY 量纲）+ 预测仓库 `51b_preds/`（分数一律由仓库重算，禁手填）。
  ANCHORS：k562 5 折 mean flat **0.3772** / sig500 **0.6266** / topk **0.2832** / det **0.852**；
  per-fold flat [0.4047, 0.4111, 0.3761, 0.3735, 0.3206]。
- 外部集（Frangieh 44c / RPE1 36c）= 维持官方 **z 对齐协议**（`51_baseline_common.external_common_eval`）——那本就是外部口径，不动。
  我方锚：frangieh_ra_cal_lora_ho 0.7046、frangieh_gamma0_sota_all152 **0.7342**、rpe1_e1_fewshot_flat_te **0.7536**。
- 旧 `51_*_results.json`（zmetric 内部口径那批）= **隔离件**：外部协议数字可引用（注明协议），内部数字弃用，只进 reference 区。

## 3. A 组工单（有名有姓的开源软件；目标 ≥4 出数，排 3 个）
已有出数：`scgen`、`scdiffu`（保留，仅把内部数字换成同尺子重算行）。**scgen 注意：partials 无 raw pred → 先查
`D:\CaliPert\baselines\scgen` 有无已训权重可复用；无则 CUDA 重训驱动取 raw pred 再重打分。** 补齐：
1. **scGenePT**（czi-ai，norman 预训练权重已落盘 `baselines/scgenept`）：
   `51_runs\v5_sgpred.py` 续跑。partial 已有 fold0/1 预测（`pred_0_*`/`pred_1_*`）→ 只跑 fold2/3/4 + 外部 zero-shot；
   产物 `51b_scgenept_results.json` + 原始预测入 `51b_preds/scgenept.npz`。
2. **GEARS**（snap-stanford）：`51_gears.py`。v4 死于手工 PyG 批形状（pred_perturb 期望 x=[B,2,n_genes]，官方数据集给 [B,n_genes]）→
   **决策：不手工搭 batch，走官方 GEARS dataloader / model.predict 官方路径**，喂 K562 32-cell 控制子样本 + 靶基因扰动标志；
   产物 `51b_gears_results.json`。若官方路径仍被协议堵死 → 台账写 fail+证据，计入 excluded_reference（理由：协议不匹配），不算 A 组出数。
3. **EL-PERTURB**：`51_runs\v5_elpred.py`（v5 已修 RPE1 靶符号 bug）直接跑 → `51b_el_perturb_results.json`。
4. **排除项（用户规则：不是普世传统模型、不是预训练 BLM）**：`geneformer`（=Geneformer LUT+ridge 探针，BLM 探针）与
   `scgptzoo`（scGPT/czi zoo 权重=BLM）→ 只进 `excluded_reference` 区，**不计入"打败的 baseline"**。
A 组出数 ≥2（scgenept + 任一）即过线；3 个全出=满分。

## 4. B 组工单（10 个经典 ML/DL，同尺子重打分）
每个模型 = 拿 5 折 raw 预测 [n_te,8563] → `51b_preds/<m>.npz` → `51b_unified.rescore()` 出官方分。
| 模型 | 通路 | 做法 |
|---|---|---|
| ridge / lr | **GPU 闭式** | torch CUDA 解闭式 |
| elasticnet | **直接重打分（最快通路）** | partials 已存 `fold*_c0000_8563.npz` raw pred(455,8563) → 免重训，直接 `official_metrics(pred)`；α/l1 口径从 bench.json 查并留痕 |
| kNN | **GPU** | cdist(CUDA)+top-k 均值，秒级 |
| svm_rbf | **GPU KRR** | partials 已存 `K_te*/K_tr*.npy` 核矩阵 → CUDA 解 (K+αI)⁻¹Y 全 8563 输出（α 查 fold json；若 v4 是 top-500 子集口径→按全面板重训 KRR-RBF 并留痕，旧 top-500 数字降为 reference） |
| mlp | **GPU 前向** | 复用 `fold*_e*.pt`（选 bench.json 记的官方 epoch）forward → 全面板 raw 预测 |
| gcn | **GPU 重训** | 若无权重 → 30ep CUDA 重训（v4 已修三 bug 版） |
| xgboost | **GPU 重训（弃 v4 top-300 稻草人）** | XGBoost 3.2 **多输出回归** 全 8563 输出，`tree_method='hist', device='cuda'`；先 bench n_estimators=50 单折，OOC/太慢→856×10 输出分块（留痕 block 数）；存 raw 预测 |
| rf | **CPU 例外 #1** | 32 树多输出 sqrt 特征（v4 口径），逐折 fit+predict 存 raw；5G joblib 只在 free≥6G 时逐折加载 |
| lightgbm | **CPU 例外 #2** | v4 top-300+行均值填补变体：保留其 partials npz 预测，全面板官方口径重打分，行内标 `subset-trained(300/8563)` flag |
| （+2 凑数不补） | | B 组 8 个 GPU 通路 + 2 个留痕例外 = 10 行，满足"至少 8 个经典" |
产物：`51b_classical_<m>_results.json` ×10（内部=官方口径重打；外部=沿用旧 z 协议数字+协议注记；`cpu_exception` 字段）。

## 5. det/σ/triage 轴（真差异化战场，同尺子加列）
44b 判 `nn_survives=false`（NN 对 flat 增量 -0.0008）→ **主叙事=det/σ/校准分诊**，flat 如实报"持平/小幅领先"。
主表加 det 列：
- 我方 det head AUROC **0.852**（44b，不动）。
- 经典行给**公平检测代理**（同 5 折、同尺子、全 GPU、秒级）：
  - kNN-det-vote（k 邻居中 det_label=1 占比）；
  - ridge-det-reg（det_label 闭式回归，GPU）；
  - xgb-det（二分类单输出 `device='cuda'`）；
  - 其余行 det=n/a（无检测头，如实写，不虚标）。
- 我方 vs 每个有 det 代理的基线：ΔAUROC + 逐折配对 p（5 折配对 t + Wilcoxon 注 n=5 功效有限）。

## 6. 主表与统计（`51b_baseline_comparison.json` + `51b_report.md`）
- 行 = A 组出数工具 + B 组 10 + **CaliPert-ours(ANCHORS)**；`excluded_reference` 区 = geneformer/scgptzoo/协议不匹配 fail 项。
- 列 = k562 官方 {flat,sig500,topk} + **det** + frangieh(z 协议) + rpe1(z 协议)；n/a 写 `n/a(flag)`，禁 0.0 冒充赢。
- 每行 verdict 逐格 赢/平(tol=0.005)/丢；**丢格如实 FLAG，不隐藏**（H32）。
- 统计（我方 vs 每个基线，官方尺子）：Δ、95% CI（5 折配对 bootstrap 2000）、Nadeau-Bengio 校正 p、Cohen's d、5 折胜折数；我方种子方向率 = 19_v7 seeds(11,12,13) 方向一致性（基线单种子，注记不对称）。
- **reference 诊断行（防审稿人第一刀"去掉模型 numpy 就能算"）**：由 `51b_preds` 的 knn/ridge 预测合成
  `knr_ensemble_05 = 0.5·kNN + 0.5·ridge` 一行，如实报其 flat/det，注明=诊断参考行（非我方模型、非 baseline 计数）。
- `51b_report.md`：markdown 主表 + 每工具/每模型一句话 + GPU/CPU 例外注记 + flags 清单。

## 7. 台账与 STATE 纪律（防死三件套）
- 每完成一个模型/工具：立即 `write_json` + `append_ledger(step,status,detail)`；detail 里写 GPU 政策与任何 CPU 例外。
- 每 3 个模型写一条 `51-STATE`：已完成/剩余/卡点/GPU 政策。
- 崩溃=从 partials+STATE 续跑，不重跑已完成折；日志只 tail 10 行。
- **修复 `_exec_progress.jsonl` 6 条坏行**（145/437/439/444/446/449，Windows 反斜杠未转义）：
  逐行 `json.loads` 校验；坏行 → 替换为合法 JSON 墓碑 `{"step":"51-ledger-repair","status":"repaired","detail":"原第N行 malformed(unescaped backslash)，内容：<安全化文本>"}`；修完全文件可 `json.loads` 逐行通过。

## 8. 交付物清单（领导验收用）
`51b_preds/*.npz`（全部 raw 预测）· `51b_scgenept/el_perturb/gears_results.json` · `51b_classical_*_results.json`×10 ·
`51b_baseline_comparison.json` · `51b_report.md` · 台账+STATE 条目 · 修复后的 ledger。
**验收闸（我跑）**：① `51b_unified.py` 黄金测试仍 PASS；② 主表每个数字可从 `51b_preds` 重算（抽查 ≥5 行）；
③ `51_audit.py` 通过（schema 全、ANCHORS 未动、44/45/49/50 受保护文件 md5 未变）；④ 每个 FLAG 有出处。
任一不过 = 退回重做，不许"差不多"。
