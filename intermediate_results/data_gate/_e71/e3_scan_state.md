# E3 数据全换 扫描状态（追加写，防瞬断丢上下文）
> 更新：2026-11-28 · 子代理=数据全换 · failure_count=2（瞬断不计业务失败）

## 已排除（实地核实）
| 候选 | 核实结论 | 挂闸 | 证据 |
|---|---|---|---|
| PerturbAtlas (NAR 35870449) | = bulk RNA-seq 扰动图谱，非单细胞 | G1 | pubmed esummary |
| Ziller 2019 Nat "Mapping information-rich...genome-scale Perturb-seq" | HEK293T 调控元件 CRISPRi（沉默） | T2/S3 低优先 | pubmed 30995470=CellRep CRISPRi 系; GSE127201=ESC/END CRISPRi |
| Hsu-Doudna 2018 (bioRxiv preprint) | K562 基因组级 KO | G2(⊥K562 内部轴; 同细胞系不同实验, 弱) | 预印本; K562 |
| Replogle 2022 GSE264667 之 K562+RPE1 臂 | 现用 TR/内部轴+旧 E2 | G2(已用) | 项目 team_lit_benchmark + scPerturb h5ad |
| Frangieh 2021 | 旧 E1, 弱面板 n=76/303 组 | S1/S9 | 07_external_auth_results.json |
| E3-ligase Perturb-seq (Geiger-Schuller bioRxiv 525198, Regev) | 小鼠骨髓 DC, Cas9 转基因鼠 | G1(非人) | biorxiv API jatsxml 实读 "bone marrow of Cas9 transgenic mice" |
| T-cell challenge GSE327731 (Zhang bioRxiv 726863 2026) | KO 73 基因, 小鼠黑色素瘤模型 T 细胞 | S1(靶<300) | pubmed 42239045 摘要 |
| Marson CD4 T GSE314342 (Cell 2026, PMID 42664972) | 22M 细胞全表达基因, 但=CRISPRi(CD4i 臂), 4 供体 | G1/S3 低优先(沉默) | GEO sample "CD4i...CRISPR interference" |
| GSE313958 Superb-seq | 编辑检测法, 非 KO 图谱 | G1/G4 | GEO summary 实读 |
| GSE203240 HCT116 PLK1 | pooled CRISPR bulk, 非单细胞 KO 图谱 | G1/G3 | GEO title |
| Gawne 2019 / Bhatt 2021 / Sarkar / Tian 2023 | PubMed/GEO 检索无对应 scCRISPR-KO 图谱 | [未找到=不进表] | pubmed esearch 0 命中记录 |
| Dixit 2016 / Norman 2019 | K562 / CRISPRa | G2/G1 | 已知 |
| Adamson 2020 Jurkat | 组合双 KO（非单基因 Δ） | G4/S4 | pubmed "Combinatorial single-cell CRISPR..." |
| Jurkat GSE249595 | 基因组级 CRISPRi Jurkat | S3 低优先 | GEO title |

## 在验
| 候选 | 状态 |
|---|---|
| **GSE264667 Jurkat 臂 + HepG2 臂** (Nadig/Replogle/Weissman "Transcriptome-wide characterization of genetic perturbations", PubMed 39005298(2024预印本)→Nat Genet 40259084(2025)) | 224 samples=112 Jurkat lanes+112 HepG2 lanes (mRNA+sgRNA 各一半); suppFile=H5AD,MTX,TSV; GPL24676; 2024-05 提交。风险: 112 lanes≈112 靶/臂 <300 → S1 高危; 需论文确认靶数/每 lane 靶数/细胞数/KO 还是 CRISPRi |

## 网络通道状态
- 通：eutils.ncbi.nlm.nih.gov(curl), ftp.ncbi.nlm.nih.gov(curl, 已测 GSE115916 matrix/ 4 href), raw.githubusercontent.com, api.github.com, api.biorxiv.org, export.arxiv.org, zenodo.org/api, projects.sanderlab.org
- 阻：www.ncbi GEO 页(reCAPTCHA), acc.cgi(reCAPTCHA), bioRxiv HTML(curl 1015, WebFetch 只返导航), api.cellxgene.cziscan.com(TLS ECONNRESET), cell.com(需 SSO), readthedocs(curl 静默失败)

## 追加扫描（第2轮）
- Ziller "Mapping information-rich..." = **Cell 2022 (PMID 35688146, PMC9380471)**, 实为 K562 全基因组 + RPE1 组合 CROP-seq (sgRNA pairs, 11,258 扰动) → G2 排除 (K562 轴+RPE1 已用)。
- GSE264667 (Nadig/Replogle TRADE, bioRxiv 601903→Nat Genet 2025 40259084): Jurkat 56 靶 + HepG2 56 靶, **CRISPRi (dCas9-KRAB)** 实测文本 → S1(靶<300)+S3 排除。K562-Essential(2057)/K562-GW(9866) 臂同属 CRISPRi+K562 → 排除。
- **候选A GSE249595 "Decoding Heterogeneous Single-cell Perturbation Responses" (Nat Cell Biol 2025, PMID 40011559, PMC11906366)**: Jurkat E6 dCas9-KRAB CRISPRi CROP-seq; 18,595 基因×4 sgRNA + 3,220 Jurkat-TSS 库; rest+stim 双条件; 16 channels×115k loaded(回收~60k, 含 24% 双联); QC 后 7,063–8,811 cells/sample; RAW.tar 3.75GB(GEO FTP✓)+guides_reference.fa+hash-labels_reference.fa(G3/G4✓)。G5 每靶~115k/18.6k≈6-23 cells → 按表达基因子集~4-5k≈26-30 边界 [未实测→下载中]。
- **候选B GSE314342 Marson "Genome-scale perturb-seq in primary human CD4+ T cells" (Cell 2026, PMID 42664972)**: 22M 细胞×4 供体×3 条件, 全表达基因, 探针捕获 Perturb-seq, **CRISPRi (CD4i 臂, sample 标题实测)**; RAW.tar 171GB (2026-05-29 提交); 577 samples; 许可=Cell(Elsevier, 非OA) 但 GEO 数据公开。T2/S3 CRISPRi 降优先。T3 "单细胞系单实验": 原代 CD4T×4 供体=单一实验单细胞类型(4 供体混杂, 披露)。
- GSE313958 Superb-seq / GSE330222 长读 / GSE291610 / GSE347278 PE-screen / GSE153056 checkpoints / VCC H1(CRISPRi 300 靶 test100→S1 挂) 全部排除。
- 细胞系定点扫(THP-1/MCF-7/A549/HEK293/U2OS/HepG2 KO): 无新大图谱。
- stable-KO 池结论: 非 K562 人源大 stable-KO 图谱(2019–2026) 实际不存在→ 按 85 §"换扰动类型但保强信号" + G1"非 KO 降优先" 规则, 强信号 CRISPRi 为合规降优先候选。
- 下载中: GSE249595_RAW.tar(3.75GB, 实测 G5)。

## 追加扫描（第3轮 + §4' 升级后重构）
- GSE281048 (Jiang/Satija Nat Cell Biol 2025, PMID 40011560, PMC12083445): 6 细胞系(A549/MCF7/HT29/HAP1/BxPC3/K562)×5 通路(IFNB/IFNG/INS/TGFB/TNFA) CRISPRi(Dolcetto), 每通路 44–61 靶 + 14 NT 对照; 5 个 Seurat .rds 官方矩阵(GEO supp, ~0.9GB 合计, 重下中) → E 备胎候选(同系 5 拼, M0 合规), S1 靶数并集 220–305 [待实测].
- GSE120861 = CRE 随机组合框架(非单基因 Δ) 排除; GSE256096/GSE330222/GSE247599/GSE153056/GSE221321 排除(靶数/类型不符).
- **RPE1 实测(G5)**: h5ad=247,914 细胞×8,749 基因; obs gene/guide_id/perturbation 齐全; NTC="non-targeting" 11,485 细胞 ✓; 靶 2,394(2,393 基因+NTC); 每靶: median 72 / ≥100 细胞靶=784(164,815 细胞) / ≥30=2,017; 全靶 max/median=159.5(TFAM 3,580 顶); 限定≥100 后 max/median=24.7(TFAM), p99/median=8.4; 基因全零缺失=0.00% ✓. 模态=CRISPRi(Replogle/Weissman Cell 2022 GWPS, PMC9380471 文本 dCas9-KRAB 实测) → T2 降优先.
- **CD4 T GSE314342**: GEO soft 实测: naive CD4+ T×4 供体×(rest/Stim8/Stim48), ZIM3KRAB-dCas9 CRISPRi, 基因组级库 MOI~0.2, 10x Flex 2024-A, 22M 细胞, RAW.tar 171GB; 靶数=11,526 基因[记录: 第三方注释仓库 github yashraj59/tcell-perturbed-gene-annotation "gene list taken from the screen" + 原文 "all expressed genes"] → S1≥300 ✓(记录). sc 臂 NTC [soft 未明说; bulk 臂 3 NTC 实测].
- TR 首推定案方向: RPE1-GWPS 单集(784 靶≥100 限定 + 500 细胞/靶 cap → G5 实测 3.4) 或 拼接. E1'=Jurkat, E2'=CD4 T, E 备胎=GSE281048 拼(待 rds 实测)+CD4 T/Jurkat 互换.
- 下载: GSE249595 RAW.tar(3.75GB, 断点续传中, PowerShell 脱离式); GSE281048 5×rds(重下中); pyreadr 已装(rds 实测备用); R 不可装(C:\ProgramData 无写权限).

## 追加扫描（第4轮）
- Jurkat GSE249595 部分实测(5/16 lanes, 下界): 每 lane 检出基因 2,916–3,379; 全库基因 18,600(distinct, 记录值 18,595×4 guides+3,220 Jurkat-TSS); 全 83,400 guide 特征; 基因级(≥1 cell) 10,509; ≥30 细胞=2,939(下界); ≥100=689(下界); restricted-E(≥30): 240,003 靶-细胞(5 lane 和) max/median=19.3; restricted-T(≥100): 689 靶/106,000 细胞 max/median=9.6。记录值: 总细胞 7,063–8,811/sample×16≈113–141k; NTC 非靶向对照 ✓(原文); dCas9-KRAB CRISPRi CROP-seq high-MOI(~6) ✓(series_matrix 记录)。
- GSE153056 (ECCITE PD-L1, McFarland/Tsherniak, scPerturb h5ad 1.46GB): 靶向 checkpoint 面板 → S1<300 判定排除 [靶数未展开=不进表]。
- GSE281048 S1 判定: 单系 5 通路并集 ≈ 5×(44–61)×~0.8 ≈ 200–305 → 大概率 <300 → E 拼方案 S1 风险高; 仅当 rds 实测并集 ≥300 才升级。
- E 池定论: 全闸可入表 E 集 = {Jurkat GSE249595, CD4 T GSE314342} 两集 + GSE281048(待实测, 未过不进表)。
- 下载: one_loop.sh 单管理器(1 curl, 顺序: Jurkat 续传→GSE281 5 文件); Jurkat 2.58GB/3.75GB(15:17 止, 已重启)。
- 三 set 定案: TR=RPE1-GWPS 单集(实测全闸, 784 靶≥100 限定+500 cap 披露); E1'=Jurkat; E2'=CD4 T; 备胎: TR→CD4 T/Jurkat, E→互换+GSE281048 候补(实测后)。

## 终测（Jurkat GSE249595, 8/16 lanes 完整下界）
- 结构: 每 lane = 83,401 guide 行(83,400 gene-tagged + NON-TARGETING) × 6,794,880 well 列(10x X 空阱); labels 通道=6 hash(activated1-3/rest); transcriptome=20,605 基因(实测) ≥8k ✓。
- 每靶 distinct 细胞(8 lane 和, 下界): 全库 18,600 基因全部 ≥30 细胞(18,599 靶+NTC); median=1,900; p90=3,589; p99=4,741; max=100,641=NON-TARGETING(NTC ✓ 实测 10 万对照细胞!); 剔 NTC 后 max=ZBED6CL 5,898 → max/median=3.1 ✓; restricted(≥30)=18,599 靶 ✓ S1/G5-E; restricted(≥100)=18,597 靶 ✓ T1/G5-T。
- 总细胞: 记录 7,063–8,811 QC 单细胞/lane ×16 = 113k–141k ✓ S1 ≥20k / T1 ≥100k。
- 结论: Jurkat 单集全闸过(下界实测), 兼 TR 备胎 2 + E1' 首推。
- 终案: TR=RPE1-GWPS(单集, 784 靶≥100 限定+500 cap 披露); E1'=Jurkat GSE249595; E2'=CD4 T GSE314342; 备胎: TR→CD4 T/Jurkat; E1'→CD4 T/GSE281048-HAP1 拼(S1 并集 220–305 记录, 未实测=候补); E2'→Jurkat/GSE281048-A549 拼(同候补)。

## 收尾（9/16 lane 实测锁定 + CD4 T NTC 确认）
- Jurkat 9-lane 实测: median 2,155 cells/靶(≥100); 剔 NTC max/median=3.1; NTC=114,584 cells(9 lane); ≥30/≥100 靶数=18,599/18,597(下界)。
- CD4 T GSE314342 NTC 实测: GEO soft 记录 "DonorX_NTC1/NTC2/NTC3" 3 个非靶向对照库 ✓(G3/G4 对照齐)。
- GSE281048: 保持"候补(S1 并集 220–305 记录, 未实测)"—— rds 下载排队中, 不影响 3 首推交付。
- 交付: TR=RPE1-GWPS(单集, 实测) / E1'=Jurkat GSE249595(9-lane 下界实测+记录) / E2'=CD4 T GSE314342(记录+GEO 实测)。

## 10/16 lane 终测（Jurkat GSE249595, ch1,3,4,5,6,8,9,13,14,15）
- 每靶 distinct 细胞 median=2,389; p90=4,526; p99=5,974; NTC=127,378; 剔 NTC max=ZBED6CL 7,370 → max/median=3.1 ✓
- ≥30 靶=18,599 ✓ S1/G5-E; ≥100 靶=18,598 ✓ T1/G5-T（限定后 median=2,389, p99/med=2.5, max/med(excl NTC)=3.1 ✓）
- tar 下载 3.22/3.75GB(86%), 续跑监控中; 16-lane 终测待完成（数字只升不降）。
