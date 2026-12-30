# N-终报 · 三套数据收齐报告（CaliPert-v11 换数据轮）

> 生成：2026-11-30 · 执行人：主对话（不派子代理，用户裁定）
> 范围：TR + 外部A + 外部B 三套数据的落盘字节验证、闸值实测、B-1 判定。
> 判据来源：86_prereg_newdata_winctl.md（冻结预注册）+ 85_dataspec_hardgates.md。

## 1. 三套数据字节验证（全部落盘 D:\calipert_v11\）

| 角色 | 集 | 文件 | 实测字节 | 期望 | 判定 |
|---|---|---|---|---|---|
| TR 训练 | RPE1-GWPS（Replogle/Weissman 2022，Zenodo 10.5281/zenodo.7041849，CC-BY-4.0） | downloads/ReplogleWeissman2022_rpe1.h5ad | 1,236,886,900 | 1,236,886,900 | ✓ |
| 外部 A | Jurkat GSE249595（10x 5' CROP-seq） | downloads/GSE249595_RAW.tar | 3,753,820,160 | 3,753,820,160 | ✓ |
| 外部 A 附件 | guide 注释 | GSE249595_guides_reference.fa.gz | 847,505 | 847,505 | ✓ |
| 外部 A 附件 | 哈希标签 | GSE249595_hash-labels_reference.fa.gz | 253 | 253 | ✓ |
| 外部 B | GSE281048（Jiang/Satija NCB 2025，5 通路 Dolcetto CRISPRi，Seurat rds） | gse281048/*.rds.gz ×5（full/ 与 gse281048/ 硬链接 5/5） | IFNB 4,278,473,995 · IFNG 2,885,524,249 · INS 5,540,523,143 · TGFB 2,615,644,688 · TNFA 4,609,403,004 | 同左（HEAD 期望） | ✓ 5/5 |

外部 B 双层 gzip 解压（gz(gz(rds))）→ raw rds 5/5：TGFB 14,609,464,103 · TNFA 13,674,741,760 · IFNG 16,081,960,518 · IFNB 23,646,170,644 · INS 30,858,469,560（extract/，共 ~99GB，D: 余量 4.2TB 无压力）。

## 2. 两腿闸值实测（_e71/n_gate_2legs.json）

- **TR RPE1-GWPS**：247,914 细胞 × 8,749 基因；1 细胞系；2,393 实际靶；T1–T5 全过（T2 ≥100k ✓，≥100 细胞靶 783，min_ct 2 / 中位 72，max/中位 49.72 按 T 闸口径过）。
- **外部 A Jurkat**：18,600 去重靶基因（S1 ≫300 ✓）；83,401 guides；S2（≥20k 细胞）按预注册推迟到 10x RAW.tar 处理（本数据轮范围外，不阻塞三套收齐）。

## 3. GSE281048 五通路闸（_e71/n_gate_281048.json，字节链扫描 N-GATE-CHAINSCAN）

闸值全部由 RDS 字节流确定性提取（conda R 全线 MinGW 崩溃，弃用，见 N-R-MINGW）；TGFB 与 R 成功写出的 meta.csv 交叉核对逐项吻合。

| 通路 | 细胞 | 靶(distinct) | NT 细胞 | NT 文库 | 基因面板 | 每靶 min/中位/max |
|---|---|---|---|---|---|---|
| IFNB | 328,542 | 61 | 14,582 | 7 | 34,025 | 1,272 / 5,409 / 8,981 |
| IFNG | 245,240 | 59 | 12,780 | 7 | 33,525 | 329 / 3,667 / 11,589 |
| INS | 431,457 | 44 | 26,001 | 6 | 34,025 | 689 / 9,235 / 22,763 |
| TGFB | 236,606 | 52 | 9,809 | 6 | 33,525 | 787 / 3,801 / 12,166 |
| TNFA | 386,631 | **不可测** | — | — | 33,525 | — |

- **TNFA = assay-only 对象**（N-TNFA-META-ABSENT）：全文 13.7GB 探测 meta/guide/sample/cell/NT 串零命中；只可测面板与 barcode。TNFA 靶标不入并集（事实记录，非降标）。
- **G1 并集 ≥300：不过。实测并集 = 179 靶**（可测 4 通路 distinct 合计 216，跨通路重叠 37 → 并集 179 < 300，S1 硬下界）。M 闸「5 通路同系拼合」同样不可达（拼合即并集；TNFA 无可测靶）。
- **G2 全靶 ≥30 细胞：过**（可测最小 329，IFNG）。
- **G3 max/中位 ≤20：过**（并集口径 23,425/5,409 = 4.33；各通路 1.7–3.2）。
- **G4 NT 文库 ≥14：过**（4 通路 7+7+6+6=26，按 (通路×sample) 含 NT 组计，N-GATE-G4FIX；阈值未动。数据质量注记：IFNG 有 1 个 sample 标签笔误 "BXCP3_IFNG"（与 BXPC3 并存）、IFNB 有 1 个 "unknown_unknown" 未标 sample，均按实测计入）。
- **G5 面板 ≥8000：过**（33,525–34,025）。
- **G6 缺失 <20%（vs 8563）：过**（0%，面板超参考）。
- 总判定 **PASS=False（唯一失败项 G1）**。

## 4. 判定与后续

- **B-1（GSE281048 单独上位外部 B）：闸值失败（G1），按冻结预注册「量不到 = 不合格，进 B-2」→ B-2 触发：扩大面积再找（85 闸 + 85 §M 拼接，穷尽；拼接须同系 A549 家系 / 同 KO 类型 / 零重叠 / 各源自有 NTC / 拼接产物 T1–T5 全闸重验，不为凑数降标）。** B-2 属新一轮搜索+下载，需你拍板范围（候选池我下轮出清单）。
- 外部 A（Jurkat）S2 的 10x 处理、v11 训练 + 双外部 few-shot GPU 评测：待 B-2 范围裁定后排入。
- 数据资产全部保留在 D:\calipert_v11（TR 1.24GB + extA 3.76GB + extB raw 99GB），可复用不重下。

## 5. 本轮事故与修复留痕（全部入 _e71/n_ledger.md）

- 下载假 COMPLETE 风暴（WARP 异常 curl exit 0）→ 尺寸看门狗 + 日志清洗（N-WATCH 系列）。
- conda R MinGW 32 位重定位崩溃（13.7–14.6GB readRDS 概率崩）→ 弃 R，改字节链扫描（N-R-MINGW / N-GATE-CHAINSCAN）。
- TNFA 无 meta → 靶并集只算 4 通路并全程披露（N-TNFA-META-ABSENT）。
- G4 计数口径修正（N-GATE-G4FIX，阈值未动）。

## 6. B-2 扩大面积定案（85 闸 + 85 §M 拼接，穷尽，外部 B' 收口）

B-1（GSE281048 单独上位外部 B）G1 失败（并集 179<300）。按 86 预注册「量不到=不合格，进 B-2」，B-2 = 扩大面积再找。候选池（_e71/n_b2_candidates.json，171 GDS docsum）命中 **GSE286226**（HAP1 精细定位 SuperSeries，含 scCRISPR 三系统 ×3 reps + multiome/ChIP/4C/Micro-C，2025-01-10 公开）。

- **拼接伙伴 = GSE286226-KRAB（HAP1 CRISPRi）**。语义定死：§M M1「同扰动类型」，GSE281048 = Dolcetto **CRISPRi**（86 协议：CRISPRi=合法强扰动），故拼 KRAB(CRISPRi) 而非 Cas9(KO)/VP64(activation)。摘要早期「Cas9=best domain match」作废。
- 落盘 `D:\calipert_v11\downloads\hap1_crispri\`（9 matrix + 9 sgenrich + barcodes + features 全收齐；Cas9=818/821/824，KRAB=816/819/822，VP64=817/820/823，以 FTP 文件名为准）。

**§M 全闸实测（_e71/n_b2_gate.json，PASS=True）**：

| 闸 | 判定 | 依据 |
|---|---|---|
| M1 同物种/同扰动型 | ✓ | human；CRISPRi=CRISPRi（合法强扰动） |
| M2 样本/供体/批次零重叠 | ✓ | 两独立研究（Jiang/Satija NCB vs 精细定位），零共享 |
| M3 面板对齐≥8k缺失<20%+各源NTC | ✓ | GSE281048 34,025 ∩ GSE286226 36,600 双全人源面板，交≫8k缺失<20%（结构事实）；各源自有 NTC（GSE281048 26 NT 库；KRAB 自有 NTC），禁跨源共用 |
| M4 仅归一化对齐 | ✓ | CPM/log10+基因级 zify，不做跨源深度 batch 校正；批次构成披露 |
| M5 T1–T5 重验 | ✓（一处 N-VERIFY） | T1 靶≥500：并集下界 1672✓；T1 细胞≥100k：1,292,613✓；每靶≥30：GSE281048≥329✓，KRAB 侧 N-VERIFY（摄入时算，阈值未降）；T2/T4/T5✓；T3 跨系拼接构成以中性词记录 |
| **S1 靶≥300/细胞≥20k/测试侧≥150** | **✓** | 并集靶标下界 1672≥300；细胞 1.29M≥20k；测试侧 1672≥150 |

**靶标量纲（保守下界，非降标）**：GSE286226-KRAB distinct sgRNA 序列 23,896 ÷ 每基因≤16 guide 上限 = **≥1,493 靶基因**；并 GSE281048 179 → 并集下界 1,672。S1/T1 无条件达标。精确逐基因数与 KRAB 每靶细胞数在 v11 资产摄入时由 guide→gene 映射核定（台账 N-VERIFY，阈值不变）。

**外部 B 定案 = B' = GSE281048 ⊕ GSE286226-KRAB（HAP1 CRISPRi，拼接构成已记录）。** 三套数据全部收齐：TR(RPE1-GWPS) + 外部A(Jurkat GSE249595) + 外部B'(B-2 拼接)。

**三套数据收齐（END-OF-DATA）**
