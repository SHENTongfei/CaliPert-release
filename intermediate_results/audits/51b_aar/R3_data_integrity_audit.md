# R3 数据真实性审计（Data Integrity Audit）— CaliPert 51b 适配版
- Date: 2026-11-25
- Project: 2026-11-19-calipert（51b 产物链）
- 数字唯一真值：`51b_baseline_comparison.json`
- Verdict: **PASS（附 P1×2 留痕：51b 系列 repo provenance 字段缺失、mlp commit_sha 疑似误填；不影响数字）**

> 立场：假设数据有问题——不可复现、伪造、上下游不一致、产物缺失。

## 上游→下游链路复现
### D3.x 上游 38_fold_preds 黄金测试复跑（GPU，r23_gpu_check.json）
- `check_gpu_budget(4000)` PASS（free=13600MB，RTX 5080 Laptop）；`51b_unified.py` DEV=cuda，OMP/MKL=2
- 黄金测试复跑输出（原文）：
  ```
  fold0 {'flat': 0.4047, 'sig500': 0.6493, 'topk': 0.2968}  golden {...同值} -> PASS
  fold1 {'flat': 0.4111, 'sig500': 0.6671, 'topk': 0.3094}  -> PASS
  fold2 {'flat': 0.3761, 'sig500': 0.6323, 'topk': 0.2804}  -> PASS
  fold3 {'flat': 0.3735, 'sig500': 0.6254, 'topk': 0.2838}  -> PASS
  fold4 {'flat': 0.3206, 'sig500': 0.5589, 'topk': 0.2456}  -> PASS
  mean {'flat': 0.3772, 'sig500': 0.6266, 'topk': 0.2832} -> PASS
  ```
- `te_idx_f ≡ np.where(fold==f)` assert 全 5 折通过 → 官方 5 折折索引与 44b 黄金测试一致（L3 黄金测试已证）
- 上游 `D:/CaliPert/workspace_bigfiles/38_fold_preds.npz` 存在（155.7MB；pred_0..4 各 (455/455/455/454/454, 8563) + te_idx + base 齐全）

### 51b_preds 抽查 3 行 rescore = 主表逐位一致（GPU，r23_gpu_check.json）
| 模型 | rescore mean（flat/sig500/topk） | 主表值 | digit_exact |
|---|---|---|---|
| ridge | 0.3337/0.5866/0.2734（逐折 flat [0.3611,0.367,0.3312,0.332,0.2773]） | 同 | True |
| knn | 0.3497/0.5955/0.2644（逐折 [0.3737,0.3913,0.3467,0.3407,0.296]） | 同 | True |
| scgen | 0.0916/0.2367/0.1059（逐折 [0.1069,0.089,0.0996,0.1146,0.0479]） | 同 | True |

### 外部数据存在性 + 关键 shape（r3_static.json）
| 文件 | 存在 | 大小 | 关键 shape |
|---|---|---|---|
| `D:/CaliPert/embed/prepared/frangieh_pseudobulk_xsec.npz` | ✓ | 20.2MB | dY (242, 22097)、group_syms (242,)、ctrl (22097,) ——与主表 frangieh n_targets=242 一致 |
| `D:/CaliPert/embed/prepared/joint_tensors.npz` | ✓ | 745.4MB | M (4602,8563)、dY_r (2306,8563)、ood_r (462,) ——与 RPE1 n_te_rows=1198（te 子集）/n_genes=8563 一致 |
| `D:/CaliPert/embed/prepared/norman_pairs.npz` | ✓ | 1.9MB | dY_n (77,2000)、pair_feat (52,4354) ——与台账 W3a-pair 条目一致 |
| `D:/CaliPert/workspace_bigfiles/38_fold_preds.npz` | ✓ | 155.7MB | 5 折 pred/te_idx/base 齐全 |

### 台账 547 行复验（json.loads 全合法）
- 审计对象=**开工时 547 行**，逐行 `json.loads` 全合法（bad=0）
- 当前 552 行 = 547 + AAR 新增 5 条（51b-aar-R1-leakcheck / R2R3-gpu-rescore / R1 / R2 / R3-ledger）；全文件逐行复验 bad=0（按当前行数报）
- §4.7 自称"544 行全合法"=主表生成时点（2026-11-25 10:28）台账快照，与工单 547 行口径一致（10:28 后新增 3 行 51b-STATE/report 系列）——非矛盾，留痕

### 基线 repo provenance 清点（repo_url + commit_sha）
- **一代 `51_*_results.json`（12 份）齐全 ✓**：sklearn×6（3d1502a2…）、PyG×1（81583622…）、PyTorch×1、LightGBM（3e906e7a…）、XGBoost（305fddc7…）、geneformer（34241c46…）、scDiffu（e20ee190…）、scGen（d79e1f04…）
- **P1-1（留痕）：`51b_*` 系列 18 份 json 无 repo_url/commit_sha 字段**（有 meta.recipe 但无 repo 级 provenance；scgenept 之 czi-ai repo、el_perturb 之 ElucidataInc/EL-PERTURB 未落 repo_url+commit 于任何 results json）。数字不受影响（预测在 51b_preds 仓库可重算，一代文件有 sha），属 provenance 完整性缺口
- **P1-2（留痕）：`51_classical_mlp_results.json` 的 commit_sha（81583622…）与 gcn(PyG) 行相同**，疑为误填（repo_url 填 pytorch/pytorch 但 sha 非其值）

## 发现的问题
### P1-1: 51b 系列 repo provenance 字段缺失
- 修法：§4.7 或补充材料列"repo provenance 继承自一代 51_*_results.json（sha 清单）；scgenept/el_perturb 补记 repo+commit"
- 验证：补记后清点 18 份 51b json + 2 个补记齐全
### P1-2: mlp commit_sha 疑似误填
- 修法：更正为 PyTorch 实际版本 commit（或记"版本=plm_master_w1 torch x.y，commit 留待补记"）
- 验证：与 `PY -c "import torch;print(torch.__version__)"` 对应

## 敌意追问（每条 PASS 后）
- "rescore 3 行逐位一致——但另外 11 行呢？" 主表 14 行全部可经 `51b_unified.rescore(model)` 重算（工单验收闸②曾抽查 ≥5 行；本审计抽 3 行全逐位；rescore 通道=预测仓库+官方尺子，无手填路径）。若需全量，命令 `PY -I 51b_unified.py` 逐模型 rescore 即可（每模型 <5s，ridge/knn 秒级，scgen 30s 级）。
- "外部数字沿用旧驱动——旧驱动产物在吗？" `51b_preds/*_meta.json` 记 path（reused_v4_ckpt_fold*.pt / v5_sgpred_chunks / v4 partials）；frangieh/rpe1 旧 z 协议数字的 raw 预测在 `D:/CaliPert/workspace_bigfiles/frangieh_zs_preds.npz`（symlink 存在）与 51b_preds 各模型 ext 层
- "台账 547→552 行合法——坏行修过吗？" 51b_exec_spec §7 记录 6 条坏行已修（145/437/439/444/446/449→合法 JSON 墓碑），全文件现 bad=0

## 整改后验证
- 命令：`PY -I 51b_aar/r23_gpu_check.py` + `json.loads` 逐行全文件 + repo 清点脚本（r3_static.json 重跑）
- 预期：黄金 PASS / 3 行逐位 / 台账 bad=0 / P1 两项补记后清点齐全
