# 86 · 换数据轮（CaliPert-v11）冻结预注册 · TR + 双外部全胜

> 生成：2026-11-28 · 决策人：主对话（领导层）· 用户裁定：全部换 data；训练标准≠测试标准；小可拼大（M 闸）；
> 任务口径=「单细胞遗传扰动响应预测」（CRISPRi 属合法扰动，**全文不写披露/妥协**）；外部 A/B 平行可换、不排先后；
> 171GB 用**高并发下载通路**（单文件多连接，非多子代理）；判据/协议落盘即冻结。

## 1. 三集定案（数据子代理已逐闸核验，见 85_dataspec_hardgates.md + _e71/e3_scan_state.md）

| 角色 | 集 | 关键事实（已验证） |
|---|---|---|
| TR 训练 | **RPE1-GWPS**（Replogle/Weissman Cell 2022，Zenodo 10.5281/zenodo.7041849，CC-BY-4.0） | h5ad 实测 247,914×8,749；784 靶（≥100 细胞限定）；NTC 11,485 细胞；基因缺失 0.00%；obs 含 gene/guide_id/perturbation/UMI |
| 外部A | **Jurkat GSE249595**（Li, Nat Cell Biol 2025） | 18,595 靶（9-lane 下界实测）；~128k 细胞；NTC 114,584 细胞（9-lane 实测）；RAW.tar 3.75GB；10x 5' + guide 通道 |
| 外部B | **原代 naive CD4+ T GSE314342**（Cell 2026，4 供体） | 11,526 靶；22M 细胞（记录值）；3×NTC；RAW.tar **171GB**；10x Flex 2024-A + Cell Ranger 9.0.1 |
| 内部锚 | K562（锁死） | 0.3878/0.6399/0.2880 原样引用，**不重打分** |
| 独立性 | 三集两两 ≠ 系/实验/供体，全部 ⊥ K562 | 数据子代理独立性矩阵全绿（TR 与 K562 同 GWPS 研究、不同细胞系零数据重叠，设计级事实陈述而非披露短板） |

**外部B 回退链（按序，触发条件与动作都锁死，不许自创）**：
- **B-0 触发**：171GB 下载或解复用在本机不可行（带宽/磁盘/RAM 实测判据：磁盘需 ≥500GB 空余；Cell Ranger 不可用且官方预处理矩阵不存在；解复用 RAM 实测不足）。
- **B-1**：GSE281048（A549，Jiang/Satija Nat Cell Biol 2025，Seurat rds 官方现成，14 NT，5 通路 M 闸同系拼合）——**先实测靶并集 ≥300 才许上位**，量不到 = 不合格，进 B-2。
- **B-2**：扩大面积再找（85 闸 + 85 §M 拼接，穷尽，不许"找不到"收尾）。
- **B-3 子采样应急（仅当 22M 全量解复用 RAM 实测不足时）**：分层子采样（每靶上限 500 细胞、seed 11、记录抽中清单）——每靶仍 ≥30、测试侧仍 ≥150 靶，判据不变；事实陈述"子采样"。

## 2. 协议（铁律）

- **任务名**：单细胞遗传扰动响应预测（single-cell genetic perturbation response prediction）；CRISPRi = 合法强扰动，不写"非 KO 妥协/披露"。
- **TR 用法**：可学习部件（LoRA/记忆/检索头）在 TR 上训练/更新；检索库 = TR 行。
- **外部 A/B few-shot 公平**（71 协议逐字）：同集内按靶分组拆 适应行（20–50% 靶，seed 11）/ 测试行；**测试行每集只打一次分**；全员同适应行、同划分、同指标；基线 = 既有 10 个 few-shot 基线（ridge/svm_rbf/knn/lr/elasticnet/rf/xgboost/lightgbm/mlp/gcn，配方照 71/79）。
- **赢判据（锁死）**：每外部集 = 对全部基线**点胜 + 配对 bootstrap B=2000 seed11 + Holm p<0.05**（逐格）；SEED=11。
- 相对参照：v11 ≥ stack_ref-v11、≥ 最强冻结特例；消融照 80/82 §4。
- 跨集禁止互比；标题句带集标签（外部A/外部B）。

## 3. 交付

`86_v11_run.py`（stages: assets / train_tr / evalA / evalB / verdict）
`_e71/n_assets_{tr,a,b}.npz`、`n_tr_net.pt`、`n_eval_A.json`、`n_eval_B.json`、`86_calipert_v11_results.json`、`86_calipert_v11_verdict.md`、`manuscript_patch_2026-11-26.md` 追加 **N 节**、台账 `N-*`。

## 4. 纪律

全 CUDA（重活必须 GPU，pmon 自身 PID sm% 留痕；单进程前台；RF 例外 n_jobs≤4 留痕）；**下载 = I/O 通路可多并发（同一文件 aria2c/curl 分片，甜点位实测），但 GPU stage 仍单进程**；锁死区零写入；禁碰用户进程；stdout ASCII；台账 N-* detail ≤200 字，每 2 步 N-STATE-*；PUA 技能开工先加载，L2+ 按 [PUA-REPORT]。

## 5. 下载甜点位协议（用户裁定：通路数越多越好，找帕累托甜点）

- 工具：aria2c（无则装；再不行 curl -r 分片并行 + cat 合并）；`-c` 断点续传全程开。
- 探针：对 171GB 文件先下 1GB 切片，依次测 **8 / 16 / 32 / 64 / 128** 连接各 120s 稳态吞吐；
- 甜点 = **使吞吐达最大值 ≥90% 的最小连接数**（服务器限流/拒绝则退回上一档）；记录档位曲线进台账 N-DL-PROBE。
- 磁盘：开下前实测可用 ≥500GB，不足即触发 B-0 判据。
