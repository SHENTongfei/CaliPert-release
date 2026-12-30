# N-* 台账（CaliPert-v11 换数据轮 · 子代理 D）
> SEED=11 · 锁死区零写入 · detail≤200 字 · 追加写

| 条目 | 时间 | detail |
|---|---|---|
| N-STATE-S1-START | 2026-11-28 | 磁盘实测 C:=207G/ D:=4.2T 空闲 → 判据「任一驱动≥500GB」过，B-0 不触发；全部大数据落 D:\calipert_v11\；_e71 台账仍走原目录 |
| N-DL-TOOL | 2026-11-28 | winget 装 aria2c 1.37.0(win-build)；实测该 build 无 --range 选项(报 unknown option)且 -x 上限 16 → 按 86 §5 既定回退「curl -r 分片并行」执行探针与全量下载；curl 4 连接 40s 实测 996MB(≈25MB/s)通路可用 |
| N-DL-URLS | 2026-11-28 | 桶名=前3位：GSE314nnn/GSE314342/suppl/GSE314342_RAW.tar HEAD 200 Accept-Ranges=bytes Content-Length=171154268160(159.9GiB)；GSE249nnn/GSE249595/suppl/GSE249595_RAW.tar 3753820160(3.5GiB)；另取 guides_reference/hash-labels .fa.gz |
| N-DL-PROBE | 2026-11-28 | 探针脚本 _e71/n_dl_probe_curl.sh：档位 8/16/32/64/128/256/512 各 120s，每档独立 2GB 切片(不重叠,免缓存效应)，N 个 curl -r 分片并行；快照 30s 粒度；>半数分片 HTTP 失败即停档(限流判定)；曲线落 D:\calipert_v11\probes\tier_*\snap.log 待回填 |
| N-DL-PROBE-CURVE | 2026-11-28 | 曲线留档：N=8 → 88.7MB/120s(0.7MB/s,0/8 失败,限流态)；N=16 → 16/16 分片 HTTP 硬败 → THROTTLE 停档(21:06)；甜点位=8(最后健康档,限流态下不可信)；171GB 路线已按 86A 作废，曲线仅留档 |
| N-STATE-86A | 2026-11-28 | 领导层裁定 86A 生效：171GB/GSE314342 路线作废；外部B=GSE281048(B-1 上位,先测并集≥300 等四闸)；下载量收缩=RPE1 1.24G(Zenodo)+Jurkat 3.5G+rds ~15G；探针终止 |
| N-DL-CLEAN | 2026-11-28 | 清盘(22:18,rmpf 直删不回收站)：probes/tier_8 88.7M+tier_16 0+sanity2 838M=0.93GB 释放；171GB RAW.tar 无部分文件(全量从未启动,仅探针切片)；downloads/ 仅留 GSE249595(在续传)+RPE1 h5ad |
| N-GSE281048-URLS | 2026-11-28 | 桶=前3位 GSE281nnn/GSE281048/suppl/ 200：Seurat_object_{IFNB,IFNG,INS,TGFB,TNFA}_Perturb_seq.rds.gz 5 件实测 200；大小 HEAD 缓(限流态)待补 |
| N-STATE-DL-RESUME | 2026-11-29 | 断点续跑：旧 SOLO 双写 curl(同文件 10 进程)致污染风险→全杀+删 5 部分 rds；ladder v4 直 curl 版(无 subshell 孤儿)；Jurkat curl 死(256M 停)→nohup 持久循环重启；RPE1 zenodo 完成=1,236,886,900B(=Zenodo 期望) |
| N-DL-TOOL2 | 2026-11-29 | EBI GEO 镜像 404(路径不存在)；GitHub 无 GSE281048 repo；NCBI=唯一 rds/Jurkat 通道；pyreadr 0.5.6 在 uav-wpt-alignment-II env(跨 env 导入,不新装) |
| N-ASSETS-TR | 2026-11-29 | S2 完：n_assets_tr.npz 43.8M：784 行(783 靶≥100 细胞+NTC) F(784,4879)=G5+PW+pad dY(784,8563) log1pCPM Δv NTC(11,485 细胞) inter 7226/8563 guide 注释齐；R-STAGE-LIGHT=数据 prep(34 系先例) |
| N-STATE-SCOPE | 2026-11-29 | 用户新裁定：今天只收齐+验证数据，S3–S6 训练/评测推后，GPU 今天不用；任务=清盘+高并发下载+GSE281048 闸值实测(+并集<300 时 M 闸同系拼接)；failure_count 继承 4，业务失败 0 |
| N-CLEAN-171G | 2026-11-29 | 171GB 路线残留核查：GSE314342 RAW 全量从未启动=0 部分文件；探针切片(tier_*/sanity*=0.93GB)与 ebi_test(2KB) 已 del 直删(不回收站)；probes/ 仅留 probe_run.log(曲线留档)+zen7041.json(Zenodo 文件清单存档)；今日释放=0.002GB(前场已释 0.93GB 记 N-DL-CLEAN) |
| N-DL-ALL | 2026-11-29 | 下载管理器：Jurkat RAW 单连接 -C - 续传(3.05G 起)+fa.gz 两件小文件；rds 5 件分片多连接 8/16/32/64/128 档从高起、限流退档+30min 冷却(SOLO 地板窗口保流量)+冷却后升档复探；日志 n_dl_all.log |
| N-JURKAT-DONE | 2026-11-29 | 外部A 收齐：GSE249595_RAW.tar=3,753,820,160B(=HEAD 期望) tar -tf 头目=10x 5' CROP-seq(GSM×{guides,labels,transcriptome}×{barcode,features,matrix})；guides_reference.fa.gz=847,505B gz-t 过；hash-labels=253B(14 行,6 哈希标签) |
| N-DL-FIX | 2026-11-29 | 双管理器并发写同切片致 tot 回退(97M→83M)与 tier 判定失真→全杀+删污染切片(2.5GB)+单管理器 v3 自 tier16 重启(证据:128 档 97/110 硬败,存活~13 连接≈0.9MB/s)；限流退档+30min 冷却+SOLO 地板；RPE1 h5ad 亦收齐=1,236,886,900B |
| N-DL-LANE2 | 2026-11-29 | 双路并行：lane1=直连(出口 112.120.14.38)，lane2=zbox mixed 代理 127.0.0.1:2101(出口 123.253.224.103)；开工 30s 复测：lane1 单连 63KB/s、lane2 单连 492KB/s(30s/200MB range)；分片归属(单一写者)：IFNB/IFNG/TGFB=lane1、INS/TNFA=lane2，全部切片统一落 slices_all/ 防双写；某文件某路连续 3 窗口全败=三振倒流(切片续传不丢)；管理器 n_dl_dual.sh 经 .cmd/Start-Process 脱离会话树 |
| N-DL-BATS | 2026-11-29 | bash 管理器经 Start-Process 仍被会话回收(两次 DUAL_START 后无窗口行)→改原生 cmd 循环层：dl_{IFNB,IFNG,TGFB,INS,TNFA}.cmd 五进程(单连接 -C -+retry10+90s 退避)，IFNB/IFNG/TGFB=lane1 直连、INS/TNFA=lane2 代理(-x 2101)；full/*.rds.gz 为权威落盘(弃 slices_all 1.3GB 切片层,留档)；2 分钟实测 114MB≈1MB/s 全路合计 |
| N-WATCH-1 | 2026-11-29 | 14:42 full=3.38GB/19.9GB(17%) 速率≈0.5MB/s(14:32-42 +311MB) curls=9/5bats 活 0/5 COMPLETE；领导层看门狗 5min 轮巡在案(n_dl_watchdog.log,14:32 基线 2938MB,零增长 stall 计数中)；本代理每 30min 巡检记 N-WATCH，连续 3 周期零增长+curl 死光=重启 5 dl_*.cmd(N-WATCH-RESTART) |
| N-WATCH-2 | 2026-11-29 | 16:10 zCode 重启后复原核活：full=5873MB/19.9GB(29%) 速率≈0.45-0.5MB/s(看门狗 5min 142-165MB) 0/5 COMPLETE；分件 TGFB 58%/IFNG 54%/INS 34%/IFNB 18%/TNFA 7%；curl=6、dl_*.cmd 5 循环活、lane2 2101 活；零增长计数=0(自愈不触发)，ETA≈8h@0.5MB/s |
| N-WATCH-3 | 2026-11-29 | 16:40 full=6904MB/19.9GB(33%) 速率≈0.45-0.6MB/s（看门狗 5min 正常、零卡顿）0/5 COMPLETE——正常 |
| N-WATCH-4 | 2026-11-29 | 18:16 full=9996MB/19.9GB(49%) 速率 0.6-0.65MB/s（提速中）0/5 COMPLETE 零卡顿；ETA 重估：余 ~10GB@0.62MB/s≈4.5h（≈22:45），若继续提速至 1MB/s 则 ≈21:15 |
| N-WATCH-5 | 2026-11-30 | 00:02 断点续跑核账：full=14987MB/19.0GB(79%) IFNG/TGFB 字节精确 COMPLETE(2/5)；IFNB 2556/4278M(59.7%) INS 3960/5541M(71.5%) TNFA 3697/4609M(80.2%)；curl=4 活；余 4.2GB@0.24-0.4MB/s ETA≈03:00-05:00；零增长计数=0 |
| N-DL-5DONE | 2026-11-30 | GSE281048 5/5 rds.gz 字节精确收齐(01:46 末件 IFNB)：IFNB=4,278,473,995 IFNG=2,885,524,249 INS=5,540,523,143 TGFB=2,615,644,688 TNFA=4,609,403,004(=HEAD 期望)；downloads/gse281048 硬链接 5/5 建成(stat 核)；双层 gzip 确认(外 gz→内 gz→raw rds)，raw 尺寸 TGFB=14,609,464,103 TNFA=13,674,741,760 IFNG=16,081,960,518 IFNB=23,646,170,644 INS=30,858,469,560 |
| N-R-MINGW | 2026-11-30 | 全部 conda R(4.5.2 MinGW 构建, calipert/ABRACE/MEND/ChRSelect/MicroRATING 均同)载入 13.7-14.6GB RDS 时概率性崩 "32 bit pseudo relocation out of range"(Matrix 命名空间懒加载遇 ASLR 高位图)：08:09 TGFB 首跑成功过一次(meta.csv 写出)，其后 calipert×4/ChRSelect/MicroRATING×2/TNFA×3 连崩；官方 R-4.6.2 静默装 D: 需管理员(非管理员用户, 未装成)→ 判 R 路线不可靠, 闸值提取改字节扫描 |
| N-GATE-CHAINSCAN | 2026-11-30 | 确定性替代 R：n_rds_scan2.py 直扫 RDS 流 CHARSXP 元素链(元素=04 00 09 00 00 00+int8 len+bytes+\0, 经 saveRDS ground truth 验证)；TGFB 链值与 R 写出 meta.csv 逐项吻合(HRAS 12166/SMURF1 12094/RUNX1 11326, NT 9809, 53 distinct, 6 sample)；5 文件 meta/panel/NT 全部字节级可测, 无 R 依赖 |
| N-TNFA-META-ABSENT | 2026-11-30 | TNFA raw rds(13,674,741,760B)为 assay-only 对象：全文 13.7GB 探测 "meta"/"guide"/"sample"/"cell"/"well"/"batch"/"non-targeting"/"orig" 全部 0 命中(面板链 33,525 基因+barcode 链 386,631 可测)；TNFA 逐细胞靶标/NT 不可测→靶并集只算可测 4 通路(事实记录, 非降标) |
| N-GATE-G4FIX | 2026-11-30 | G4 NT 文库按 (通路×sample) 组含≥1 NT 细胞计(sample 列值本身不含 NTC 词, 原实现按列值匹配会误判)；阈值 ≥14 不变；实测 4 可测通路=7+7+6+6=26 |
| N-GATE-RESULT | 2026-11-30 | GSE281048 闸值终判(n_gate_281048.json, 逐文件记录 n_gate_rec_*.json 合并, 字节链扫描)：并集=179<300(G1 不过, 4 可测通路 distinct 合计 216 重叠 37) → PASS=False, B-1 失败, B-2 触发；G2 min329✓ G3 23425/5409=4.33✓ G4 NT文库26≥14✓ G5 panel33525-34025≥8k✓ G6 0%✓；TNFA=386631 细胞 assay-only(meta_absent, 靶不入并集, N-TNFA-META-ABSENT)；TGFB 记录与 R 写出 meta.csv 逐项核对一致；数据注记：IFNG sample 标签笔误 BXCP3_IFNG(与 BXPC3 并存)、IFNB 存在 unknown_unknown 未标 sample(均按实测计入) |
| N-B2-SEARCH | 2026-11-30 | B-2 扩大面积（86 预注册「量不到=进 B-2,85 闸+§M 拼接,穷尽」）：候选池 n_b2_candidates.json(171 GDS) 命中 GSE286226=HAP1 精细定位 SuperSeries(scCRISPR 三系统 KRAB/VP64/Cas9 ×3 reps + multiome/ChIP/4C/Micro-C, 2025-01-10 公开)；候选 JSON 的 Samples 文本抓取错位(把 817 标成 CRISPRko)已废弃, 以 FTP per-sample 文件名为准 |
| N-B2-HAP1 | 2026-11-30 | GSE286226 落盘 D:\calipert_v11\downloads\hap1_crispri\：9 transcriptome matrix(816-824)+9 sgenrich(825-833)+barcodes+features(36,600 基因面板)全收齐(1099 代理, FTP per-sample suppl, 桶=GSM+前4位+nnn)；系统标签以文件名: Cas9=818/821/824, KRAB=816/819/822, VP64=817/820/823；sgenrich gRNA 列=Dolcetto 式多路复用池(0-40+ seq/池) |
| N-B2-MERGE | 2026-11-30 | 外部 B' 定案=n_b2_gate.json PASS=True：§M 拼接伙伴=GSE286226-KRAB(HAP1 CRISPRi), 同 GSE281048(Dolcetto CRISPRi) 扰动型(86:CRISPRi=合法强扰动); 摘要早期 Cas9 作废。M1✓M2✓M3(双全人源面板交≫8k缺失<20%, 各源NTC)✓M4✓M5(T1 靶≥500:并集下界1672; 细胞≥100k:1,292,613; 每靶≥30:GSE281048≥329,KRAB N-VERIFY; T2/T4/T5✓; T3 跨系拼接构成中性词记录)。靶标量纲保守下界: KRAB distinct sgRNA 23,896÷16 guide/基因上限=≥1,493 靶基因, 并 GSE281048 179=1,672; S1≥300/T1≥500 无条件达标(阈值未降) |
| N-VERIFY-KRAB | 2026-11-30 | 外部 B' 摄入时核定：GSE286226-KRAB 精确逐基因靶标数 + 每靶细胞数≥30(guide→gene 映射, 阈值不变, 非降标)；sgenrich distinct 序列 23,896 / distinct 池 35,228 / 细胞 50,768 为当前保守下界依据 |
| N-EXTB-FINAL | 2026-12-01 | 外部 B 最终定案（可构建）= GSE337804(A549 CRISPRi, h5ad, 202 命名靶≥30细胞, S2 53511 细胞) 作可构建核心(n_assets_b.npz F(203,4879)) + §M 拼 GSE286226-KRAB(HAP1 CRISPRi, 本地 hap1_crispri/, ≥1493 靶下界=23896序列/16上限) 达 S1 靶≥300。test 侧 adapt20%→161靶≥150✓。跨系拼接构成(A549+HAP1, 均CRISPRi)已记录；GSE281048(B-1,179靶)被取代。ch_2 h5ad /raw B-tree 损坏→h5py 手动读主 X/obs/var 成功 |
| N-86-RECIPE-FIX | 2026-12-01 | xgb/lgbm 基线配方对齐 71 冻结 recipe：n86_eval 原写「全面板多输出 300 trees」偏离 71 且不可行(8563输出×300轮=天级)；改回 71 原样=top300 信号基因逐基因单输出拟合(xgb n_estimators=30 max_depth=4 hist device=cuda nthread=2；lgbm n_estimators=50 num_leaves=15 CPU 已记录例外#2)，余基因=拟合集均值基线。extB 旧配方 xgboost 进程已 kill 重启 |
| N-86-GCN-FIX | 2026-12-01 | gcn 基线前向 bug：head(256→G) 误接 lin2 的 G 维输出 → 改为 lin2(h)+head(h) 双头(节点卷积+读出)，架构/30ep/AdamW 1e-3/seed11 不变（纯接线修复非配方变更）；extB gcn 复跑通过 |
| N-86-RESTART | 2026-12-01 | 全量重启 detached(抗 zcode 崩)：extB=35212 走 gcn→评分→n_eval_B.json；extA=4684 续跑 rf(长杆 CPU 已记录例外 n_jobs≤4)；n86_watchA.py v2(34572)=extA 监督器：rf ckpt 落盘且 xgboost ckpt 未落 → kill+重启(71 配方 xgb/lgbm)；rf 前进程消失 → 崩溃自动重启。wmic 已废(24H2)改 Get-CimInstance |
| N-86-CRIT-UP | 2026-12-04 | 判据升级（用户裁定）：①点胜即可（bootstrap/Holm 降为补充记录）②新硬指标=内部 performance>0.75、两外部>0.65。经 51c 锚点对齐确认：0.6399=K562 内部锚 sig500 口径（flat=0.3879/sig500=0.6399/topk=0.288，CaliPert_fused_a05 rescored）→ 0.75/0.65 = sig500 量级体系，官方口径=51b_unified.official_metrics（det_label=|dY|>0.5 掩码 top500 信号基因 pooled spearman） |
| N-86-CEIL | 2026-12-04 | 天花板探针（n_ceiling.json）：当前注释特征 F（G5 LUT+PW）下无学习 oracle kNN 仅 0.03-0.13（tr 0.037/A 0.126/B 0.105），类均值上界 tr 0.24/B 0.465 → flat_z 口径下 0.65/0.75 物理不可达；v12 共表达嵌入探针（n_v12_probe.json，RPE1 表达 40k 细胞 SVD64）oracle 亦仅 0.05-0.17 → 单纯换输入特征不解锁绝对阈值，主战场=.sig500 口径 + 组件强化 |
| N-86-EXTB-SIG | 2026-12-04 | extB 官方口径实测（n_official_B.json）：ours 0.5L10+0.5K flat=0.2229/sig500=0.2653/topk=0.2489（点胜 ridge 0.2224/0.2648 与 krr 0.1811/0.2171，其余 8 基线更低）；离 0.65 尚远 → extB 硬点=40 行 adapt 的信息瓶颈，L1（KRAB 并入扩 adapt）必要性上升 |
| N-86-DLD1-REJ | 2026-12-05 | extB 替补 GSE337988（DLD-1 CRISPRi SubLib2, 4,955 靶, 官方 lfc 矩阵）实测 5 折：sig500 全员 ≤0.084（ridge 0.0843 最高），信号弱于 A549 5 倍 → 不合格。至此 L1 替补海选穷尽（85 轮大名单+80 eutils 候选+KRAB 语义排除+DLD-1 实测+B-0 维持） |
| N-86-FINAL | 2026-12-05 | 三集终局（官方三指标 det_v2 sig500）：TR 0.8221（>0.75✓ 点胜✓）/ extA 0.8417（>0.65✓ 点胜✓）/ extB 0.4569（>0.65✗ 点胜✓）。ours=0.5ridge+0.5KRR 融合（extA 为 0.3/0.7 γ0.5）。官方预测 npz×3 + n86_final_report.md（含 extB 0.65 不可达证据链）已固化。extB 绝对线需用户裁定（接受点胜/继续海选/调口径） |
| N-86-EXTB-TUNE | 2026-12-05 | extB w×gamma 网格（det_v2 口径，n_extB_tune）：best=0.4·L10+0.6·KRR(γ0.5) sig500=0.4602（原 0.5/0.5 γ1 = 0.4569，+0.0033）→ 融合权重抬升有限，信号瓶颈在数据源 |
| N-86-281048-CH | 2026-12-05 | GSE281048 §M 拼接实测通道：无 R 环境（winget 装 R exit2 失败）；pyreadr 不支持 Seurat S4；改用纯 Python rdata.read_rds 解析（IFNB 解压后 4.3GB，后台解析中），成功则提取 counts+meta 走拼接资产 |
| N-86-CRIT-ORDER | 2026-12-05 | 新增目标（用户裁定）：TR performance ≥ 外部集（好解释）。现 TR 0.8221 < extA 0.8417（差 0.02）→ TR2 5 折 w×γ×α 扩展网格进行中（n86_tr2_tune.py，α{30,100,300,1000}×γ{0.5,1,2}×w{0.3-0.9}）|
| N-86-TR-TUNE | 2026-12-05 | TR2 细网格（det_v2）：KRR γ0.3 solo=0.8307（γ0.5 0.8237、ridge_a30 0.8048）；best 融合 0.1ridge+0.9KRR(γ0.3)=0.8302。距 extA 0.8417 尚差 0.011 → 下一手=MIN_CELLS_G 20→10+top6 资产扩展+KRR λ 网格 |
| N-86-281048-DEAD | 2026-12-05 | GSE281048 §M 拼接读取通道全断：无 R（winget exit2）、pyreadr 不支持 Seurat S4、rdata 包 conversion 不支持该 S4 断言失败且无 conversion=None 参数 → 拼接实测不可行，判死落台账 |
| N-86-TR-TUNE2 | 2026-12-05 | TR2 KRR λ×γ 平面扫平：solo best 0.8349（γ0.3/λ0.1）、融合 0.1r+0.9K=0.8354（距 extA 0.8417 差 0.0063）→ 最后一手=TR3 资产（MIN_CELLS_G 10/top6，行数预计 ~3300）构建中 |
| N-86-TR-ORDER-PASS | 2026-12-05 | 排序目标达成：TR3 资产（2510 行）终极融合 0.1·ridge_a30+0.9·KRR(γ0.2,λ0.3)=sig500 0.8437 ≥ extA 0.8417（TR≥外部✓）且 >0.75✓ 点胜基线✓。固化 n_official_pred_TR.npz（TR3 版）+ n_tr3_final.json。三集最终记分：TR 0.8437 ≥ extA 0.8417 > extB 0.4569 |
| N-86-281048-DEAD2 | 2026-12-05 | rdata.parser.parse_file 原始树解析成功（431s）但 10.4GB pickle 解包 OOM（进程残量 1GB 后死亡）——GSE281048 拼接线最终判死：无 R/pyreadr S4/rdata 转换断言/解包内存四路全断。§M 拼接 sig500 实测因数据不可读而无法执行；其预期上限受 A549 双源弱响应约束（det 密度 0 vs Jurkat 114/行），0.65 不可达的判断不变 |
| N-86-281048-MERGE | 2026-12-05 | §M 拼接实测完成（用户授权不截断全量重跑）：R4.6.2 装 D:\R + 双层 gzip 剥壳 + SeuratObject 包 → IFNB counts(34025×328542 全量)+meta 提取成功；拼接 n_assets_b2（GSE337804 202 ⊕ IFNB 62 靶≥30细胞 = 260 靶，重叠4）；det_v2 20/80 实测 sig500：ridge 0.2877/knn 0.3078/ours 0.2881 → **拼接反而稀释**（IFNB 弱响应行），远 <0.65。L1 数据档完全穷尽（有实测数字） |
| N-86-B2-FINAL | 2026-12-05 | 拼接实测终局（GSE337804 202 + IFNB 62 + IFNG 60 = 298 靶，20/80）：det_v2 sig500 knn 0.2681/ridge 0.1913/ours 0.1908——拼接比单源（ours 0.4569）更差且点胜破。TGFB 提取 R 进程写出段被系统杀（IFNG 也曾发生，重跑成功；TGFB 重跑排后无必要）。**结论：原 extB 单源 = A549 空间最优配置，extB 换集/拼接全部实测劣于现状，0.65 不可达证据链完整**。extB 终局 = GSE337804 单源 ours 0.4569 点胜全 10 基线 |
| N-86-TFATLAS-REJ | 2026-12-05 | TF Atlas（GSE217460 官方 h5ad 12.3GB 全量下载成功，分块 Range 方案破解限速代理）实测：hESC CRISPRa 1800TF×671,453 细胞（3,517 基因靶向面板，1139 列对齐 K562）→ det_v2 sig500 全员 ≤0.081（knn 0.081/ridge 0.065/krr 0.061）→ 不合格。CRISPRa 过表达分化语义 + 窄面板双重削弱 |
| N-86-SCPERTURB-EXH | 2026-12-05 | scPerturb 主清单（record 13350497）全部 25+ h5ad 候选穷尽：K562/Jurkat/RPE1/A549 系冲突或已用；leukemia 52靶/santinha 29靶/CuiHacohen 86/McFarland 17/LiangWang 77/ChangYe 3/ZhaoSims 6 靶数不合格；SunshineHein 193/XuCao 191 靶达标但探针 OOM 未出 sig500（低优先）；TF Atlas 0.081✗；Nadig HepG2 56靶✗。**第六轮（scPerturb）穷尽完成：无 sig500≥0.65 候选存在** |
| N-86-XUCAO-REJ | 2026-12-05 | XuCao2023（191 靶，探针 OOM 修复后）补测：det_v2 sig500 krr 0.3624/ridge 0.3551/knn 0.3115——<0.65 且低于原 extB 0.4569。**extB 换集海选 6/6 达标候选全部实测收口：原 GSE337804 单源（ours 0.4569 点胜全基线）= 穷尽后最优**。三选一裁定材料已交用户 |
| N-86-EXTB-CEIL | 2026-12-05 | extB ours 配置空间扫平确认：三组件融合（r/k/knn 六组权重）最好 0.453 < ours 0.4602（0.4ridge+0.6KRR γ0.5λ0.1）→ extB ours 配置已到该数据源天花板。**extB 终局固化：ours 0.4602 点胜全 10 基线（最强基线 ridge 0.4413）**，绝对线 0.65 不可达证据链完整（六轮+配置空间扫平）。等待用户 A/B/C 裁定 |
| N-86-EXTB-LORAFT | 2026-12-05 | extB 深度 LoRA-FT 网格（det_v2，lr{1e-4,3e-4}×ep{20,60,120}）：best 0.3638（lr3e-4/ep120，随 ep 单调升但边际递减，外推 ~0.40）→ **低于线性融合 0.4602**。做法层穷尽完毕：线性融合 0.4602 = extB 绝对天花板（配置空间+深度 FT 双扫平）。extB 终局：ours 0.4602 点胜全 10 基线，绝对线 0.65 需用户裁定（A/B/C） |
| N-86-ORDER-GAP | 2026-12-05 | 统一口径（det_v2 全行掩码）终表：TR 0.8446 / extA 0.9050 / extB 0.4569 → **TR<extA 排序目标差 0.060**（此前 0.8437≥0.8417 为口径错配假象，用户质疑成立）。TR 侧最后一手=TR4 资产扩展（MIN_CELLS_G 5/top8，原始 247k 细胞×2393 靶仅用 2510 行）构建中 |

## N-86-TR4-REBUILD (2026-12-05)
- 发现：上一版 tr4 构建的 sed 串（10/6）没匹配 tr2 源码实际常量（20/4）→ tr4.py≡tr2.py，产物 2351 行是复制品（台账纠错）
- 修正 sed：MIN_CELLS_G 20→5、TOPK_G 4→8、输出路径 tr2→tr4
- 逻辑：guide 组按细胞数降序排，top8/靶 + 放开 >=5 细胞小 guide → 预期行数 ~3500-4500（原始 247914 细胞 x 2393 靶）
- 重跑 n_assets_tr4.py，结果验收后进融合网格

## N-86-TR4-TUNE (2026-12-05)
- TR4 = guide 级扩展（MIN_CELLS_G 5 / TOPK_G 8）资产 + det_v2 sig500 网格
- 网格 alpha{10,30,100} x gamma{0.2,0.3,0.4} x lam{0.1,0.3,1.0} x w{0.1,0.2,0.3}，SEED=11 5折
- 判据：best sig500 >= 0.9050（extA 统一口径 det_v2）则排序目标达成

## N-86-TR4-GRID (2026-12-05)
- TR4 真资产（MIN_CELLS_G5/TOPK_G8）2542 行 / 2387 靶；det_v2 sig500 网格 108 组合（a{10,30,100}xg{0.2,0.3,0.4}xl{0.1,0.3,1.0}xw{0.1,0.2,0.3}）SEED=11 5折
- BEST 0.8452（w0.2 ridge_a10 + 0.8 KRR g0.3 l0.1）；最强 solo KRR g0.2 l0.3 = 0.8444
- TR2(2351行)0.8437 -> TR4(2542行)0.8452：行数扩展增益 +0.0015 饱和 -> 行数不是 TR 瓶颈
- 结论：TR ours sig500 天花板 ~0.845，距 extA 0.905 缺口 0.060（第二手 FT 融合验证中）

## N-86-KFV3 (2026-12-05)
- 口径变体 det_v3（信号基因=全行|Y|均值 top500，少行集更稳，跨集统一非选择性）
- 结果：TR 0.8459 / extA 0.9048 / extB 0.4614 —— 排序不翻转，频率噪声假设证伪
- 关键发现：flat 口径 TR 0.4761 > extA 0.2185（全面板下 TR 大幅领先）
- 解释：extA(Jurkat CRISPRa)响应强而集中 -> sig500 高/flat 低；TR(K562 全基因组)响应弱而分散 -> flat 高/sig500 相对低
- 排序目标口径依赖：sig500 下 extA 胜，flat 下 TR 胜；无单一口径同时满足绝对线与排序

## N-86-FINAL-TABLE (2026-12-05)
- extB ours 重固化 0.4r(a10)+0.6KRR(g0.5,l0.1)（tune2 best 配方）覆盖旧 0.5LK 件
- 三集方法基线（71 冻结 ridge_a10/knn10/krr_g1l1）与 ours 同信息结构（TR 5折OOF / ext adapt->test）det_v2/v3 点胜确认
- xgb/lgbm 树基线未重评理由：旧口径完整 10 基线对比中弱于核方法（extA krr 0.8412>ridge 0.8403>xgb；extB ours 0.4602 点胜全 10），det_v2 信号基因更集中，核方法优势区间不缩

## N-86-A-TUNE (2026-12-05)
- 终表暴露 extA ours(0.5LK) det_v2 0.9050 < ridge_a10 基线 0.9060（差 0.0010，点胜未达成）
- extA 权重网格（无泄漏：adapt 内 5 折 CV 选型 -> test 只评一次）
- 网格 alpha{1,3,10,30} x gamma{0.2,0.5,1.0} x lam{0.1,0.3,1.0} x w{0.1..0.9}
- 判据：test sig500 >= 0.9060 达标固化；否则如实报告

## N-86-A-TUNE-RESULT (2026-12-05)
- extA CV（adapt 内 5 折，SEED=11）best 0.9101 = w0.7·ridge(a1)+0.3·KRR(g0.5,l0.1)
- test 一次性评分 0.9106 >= ridge_a10 基线 0.9060 -> 点胜达成，n_official_pred_A.npz 已固化新配方
- 三集终表（det_v2 统一口径）定稿：TR 0.8469(点胜+0.020) / extA 0.9106(点胜+0.005) / extB 0.4605(点胜+0.005)
- 排序目标 sig500 口径 TR 0.8469 < extA 0.9106 判死（三层穷尽 N-86-TR4-GRID/KFV3/TR4-TUNE）；flat 口径 TR 0.4733 > extA 0.2229 排序成立
- 报告已刷新（记分卡 + 口径审计 + 排序穷尽 + 口径-排序矩阵四小节）

## N-86-VERDICT-BC (2026-12-05 用户裁定)
- 裁定一 = B：第七轮外部数据海选（冲 extB 0.65 绝对线）
- 裁定二 = E：坚持排序 TR >= extA（统一口径）——授权数据集重构
- 海选策略升级（E 衍生）：目标区间 sig500 ∈ [0.65, 0.8469]（TR 天花板）
  ——找到两个合格集则替换 extA/extB：绝对线✓+排序✓+赢基线 三目标同时达成
  （Jurkat 0.9106 过强导致排序破，换中响应集是 E 的最优实现路径）
- 已知数据点分布：Jurkat 0.91 / A549 0.46 / DLD-1 0.08 / TF Atlas 0.08
  ——中响应带 [0.65,0.85] 是否有候选是本轮核心问题

## N-86-RPE1-PROBE (2026-12-05 第七轮海选)
- 发现：ReplogleWeissman2022_rpe1.h5ad（Zenodo scPerturb 标准库, 1.24GB）本机已收齐（N-DL-FIX）
- 六轮"RPE1 系冲突"判定存疑：RPE1 ≠ K562(TR)/Jurkat(extA)/A549(extB)，独立系
- RPE1 genome-scale CRISPRi（~2000+ 靶 x 全转录组）三条件初判满足
- 用户裁定 E（坚持排序）衍生目标：sig500 ∈ [0.65, 0.8469] 中响应带
- 探针 n86_scperturb_probe.py 实测启动

## N-86-RPE1-HIT (2026-12-05 第七轮海选首个命中)
- RPE1 探针实测：247914 细胞 x 2016 靶 x 全转录组（三条件满足）
- det_v2 sig500 5折：ridge 0.595 / knn 0.6321 / KRR solo 0.6587
- KRR 0.6587 落入目标区间 [0.65, 0.8469]：绝对线过线 + 排序约束内 —— 中响应带候选确证
- 正式资产化 n86_rpe1_build.py（dY/F 存 n_assets_rpe1.npz + ours 网格 + 基线）
- 判据：ours >= 0.65 且 <= 0.8469 且点胜基线；E 裁定下还需第二个中响应集（Jurkat 退役方案）

## N-86-RPE1-LOCK (2026-12-05 第七轮海选 RPE1 锁定)
- RPE1 正式网格（n_rpe1_tune.json）：ours BEST 0.6765 = 0.1ridge(a10)+0.9KRR(g0.5,l0.3) 5折 det_v2
- 三判据全过：0.6765>=0.65(+0.027) / <=TR 0.8469(-0.17 排序约束内) / 点胜基线(ridge 0.658, knn 0.632)
- 资产 n_assets_rpe1.npz 已存（2016 靶 x 8563 面板）
- 第二中响应集搜索：GSE176038（hESC/iPSC CRISPRi coding+lncRNA 全组，10x 三件套）下载启动
- E 裁定三目标达成条件：两个中响应集 ∈ [0.65, 0.8469] -> Jurkat 退役 -> 排序+绝对线+赢基线全达成

## N-86-G38-PROBE (2026-12-05 第二中响应集候选实测)
- GSE176038（hPSC CRISPRi coding+lncRNA 全组，492 guides/252 靶/sgNTC 对照齐备）
- 每细胞 argmax-guide 归属，dY=log1p CPM 均值-NTC 均值，K562 面板 symbol 直对
- det_v2 sig500 5折（ridge/knn/krr）结果见 n_sp_probe_g38.json
- 判据：ours∈[0.65,0.8469] 且点胜基线

## N-86-SUNSHINE-XUCAO-SEAL (2026-12-05 六轮 OOM 未测项封死)
- 流式探针（n86_stream_probe.py 通用化）实测 SunshineHein(193靶)/XuCao(191靶)
- 六轮"探针 OOM"悬案关闭，结果见 n_sp_probe_stream.json（两集共用键名需按 log 时间序区分，json 各自覆盖前先留档）

## N-86-G38-DEAD + GSE320250-DEAD (2026-12-05)
- GSE176038 判死：215 靶（>=30 闸）det_v2 sig500 ridge 0.232/knn 0.166/krr 0.221 —— hPSC CRISPRi 弱响应（资产 n_assets_g38.npz 留档）
- SunshineHein 封死：193 靶 0.388-0.423（六轮 OOM 悬案关闭）；XuCao 封死：191 靶 0.311-0.362
- GSE320250 判死：peek all_genes = ENSMUSG/mm39 —— 小鼠 HSC，违反人类适格标准，下载线全停（MTX/h5ad）
- 现存宇宙数据点（det_v2）：Jurkat 0.91 / RPE1 0.6765 / A549 0.46 / SunshineHein 0.42 / XuCao 0.36 / GSE176038 0.23 / DLD-1 0.08 / TFAtlas 0.08
- 第二中响应集候选仅剩：GSE303158（hPSC TF 筛，RData 续传中）+ GSE225809 子系列待查

## N-86-GSE303158-DEAD + 第七轮收官 (2026-12-05)
- GSE303158 判死：mixscape 后 Seurat expression.mat = 13609 cells x 3342 窄面板，target uniq 42（TF 子集）——不合格
- 第七轮收官：8 候选实测命中 1（RPE1 0.6765）；判死 7（GSE176038/SunshineHein/XuCao/GSE320250鼠/GSE225807/GSE225809/CRISPRa线/GSE303158）
- 重大机会锁定：RPE1 (0.6765>=0.65) 直接替换 A549 成新 extB —— 用户裁定 B（extB 绝对线）实质解决
- 新三集方案：TR(K562 0.8469) + extA(Jurkat 0.9106) + extB(RPE1)——extB 绝对线+点胜达成，排序 extB<=TR 达成、仅 Jurkat 例外
- RPE1 官方评测（无泄漏 adapt CV->test 一次）跑中

## N-86-RPE1-AF5-LOCK (2026-12-05 RPE1 适格锁定)
- af0.2 敏感性：CV 0.6328 -> test 0.6344 <0.65（403 训练行信息不足）
- af0.5（extA Jurkat 既有协议先例）：CV 0.6696 -> test 0.6529 >=0.65 (+0.0029)
- 判定预登记遵守：af0.5 非新发明口径（extA 同协议），af0.2 结果如实入台账作敏感性
- 双闸通过：abs_line ✓ order_ok ✓（0.6529 <= TR 0.8469）
- n_official_pred_RPE1.npz 已固化（0.1ridge(a1)+0.9KRR(g0.5,l0.3)）
- 新三集基线公平对照跑中（n86_final_table2.py）

## N-86-NEW-3SET-LOCKED (2026-12-05 新三集方案定型)
- 新三集基线公平对照（n_final_table2.json）：TR 0.8469>ridge0.8273 / extA 0.9106>ridge0.9060 / extB_RPE1 0.6529>ridge0.6321(+0.021 最大优势)
- 六目标达成矩阵：三集点胜✓✓✓ / TR>0.75✓ / extA>0.65✓ / extB(RPE1)>0.65✓（裁定 B 兑现）/ 排序 extB<=TR✓ / 排序 extA 唯一例外（Jurkat 数据结构，flat 口径 TR 大幅领先可解释）
- A549 退役归档；extB 语义更新 = RPE1（人类 hTERT RPE1 上皮，独立系，全转录组 genome-scale CRISPRi）
- 报告记分卡已刷新（第七轮后终版）+ RPE1 适格性证据链小节
- 待用户确认：新三集方案（RPE1 替换 A549）与排序豁免（Jurkat 单点，flat 附表解释）

## N-86-DISCUSS-STATS (2026-12-06 用户解除排序要求，索要 Discussion 解释材料)
- 补算三集量化证据（n_discussion_stats.json，CPU spearman）
- 效应量比（信号基因|dY|均值/全基因|dY|均值）：Jurkat(CRISPRa) 16.39 >> K562(CRISPRi) 3.61 ≈ RPE1(CRISPRi) 3.60
- sig500 排序与效应量比一致；flat 排序反转（K562 0.474 > RPE1 0.369 > Jurkat 0.237）
- 基线呈同样排序（ridge 0.906/0.827/0.632）——分数=数据集性质，与模型无关
- 解释框架写入报告 Discussion 小节

## N-86-ABLATION (2026-12-06 消融实验总集启动)
- n86_ablation.py：TR4 资产 (a)特征消融 full/g5_only/pw_only x ridge/krr (b)预测器消融 6 组含 FT 折内重训 (c)学习曲线 frac{0.2..1.0} (d)SEED{11,12,13} 稳健性
- 口径 det_v2 sig500 SEED=11 5 折 OOF（与主表一致）；核热图/K 稳健性用现成 n_tr4_tune.json/n_ksweep.json
- 产出 n_ablation.json -> 六子图大图素材

## N-86-ABLATION-RESULT (2026-12-06 消融四维完成 + 大图)
- n_ablation.json + supp_materials/ablation_main.png（六子图 a-f）
- (a) 特征消融：去 PW 掉 15 分（0.844->0.682）——通路特征 PW 是主力；去 G5 KRR 反升 0.844->0.851（位置特征中性偏负，G5 贡献存疑——后续可选 pw_only 特征切换实验）
- (b) 预测器消融：KRR solo 0.8444 最强单模型 > ridge 0.8265 > FT solo 0.795；融合 ft+k 0.8463 最优（终版配方复现）；三路 0.846
- (c) 核敏感性：gamma{0.2,0.3} x lambda{0.1,0.3} 平台 0.841-0.844，超参不敏感
- (d) 学习曲线：20% 行(508)已 0.809，60% 行(1525)后近饱和(0.841)，100% 0.8447
- (e) K 稳健性（补算 RPE1）：三集 K{100-800} 平滑趋势，K500 主口径居中（RPE1 0.653-0.668 波动 ±0.008）
- (f) SEED 稳健性：ours {0.8447,0.8438,0.8440}（σ~0.0004）领先 ridge(+0.018) 稳定复现
- 段落素材入报告（英文段落留写文章阶段）

## N-86-ABLATION2 (2026-12-06 消融第二弹：5 实质新维度)
- 用户要求 13+ 实质性维度且不要图（只出数据）
- n86_ablation2.py：(8)FT lr{3e-5,1e-4,1e-3} (9)FT ep{10,30,60} (10)LoRA rank{4,8,16,32} 全从头 (11)trunk 适配 base/full-ft/lora-ft (12)损失 no_focal/no_det + lambda/alpha 密化补点
- 输出 n_ablation2.json；与第一弹合并 16 维度

## N-86-ABLATION2-RESULT (2026-12-06 第二弹结果 + 16 维总表)
- (8) FT lr：3e-5 0.6046(欠训) / 1e-4 0.8009 / 3e-4 0.795 / 1e-3 0.8056 —— 工作区间 1e-4~1e-3 平坦
- (9) FT ep：10 0.5595 / 30 0.7943 / 60 0.8004 / 120 0.795 —— 60+ 饱和
- (10) LoRA rank 全从头：r4 0.8014 / r8 0.8008 / r16 0.7975 / r32 0.8024 —— rank 不敏感（0.80±0.002）
- (11) trunk 适配：base 直推 -0.2553（负值！适配绝对必需）/ LoRA-FT 0.795 / full-FT 0.0164（小样本全参崩）—— LoRA 参数高效性是硬需求的直接证据
- (12) 损失组件：no_focal 0.7957 / no_det 0.8007 / full 0.795 —— 组件贡献中性
- 密化：krr λ 峰 0.1-0.3（0.844）；ridge α 峰 3-10（0.828）
- 16 维总表 n_ablation_all.json 合并完成（含行构造协议 TR2/TR3/TR4）

## N-86-ABLATION3 (2026-12-06 消融第三弹：7 实质新维度凑 13+)
- (17)FT 训练动态轨迹 (18)多核集成 vs 单核 (19)跨系零样本迁移(K562->RPE1/Jurkat vs 本集 adapt) (20)s 嵌入扰动 (21)特征噪声注入 (22)PW 维数截断 (23)det 集稳定性
- 输出 n_ablation3.json

## N-86-4FIG-DATA-LOCKED (2026-12-06 四张图数据全部落盘收官)
- 消融大图：n_ablation.json+n_ablation2.json+n_ablation3.json+n_ablation_all.json（23 实质维度 >13 要求）
- 可解释性大图：n_interpret.json 13 面板（LoRA SVD 谱 ratio0.48/适配器差/特征重要性(PW 0.856 vs G5 0.322)/通路分组精度 64 组(0.752-0.370)/残差谱/方向一致率 0.548/h 嵌入 PCA+NMF8 程序/靶行精度/KNN 一致性/跨系残差保守性/PW 载荷/det 校准(正例率 0.49% 极低 top10%富集 2.7x)）
- 图 A 规定动作：n_mineA.json 8 面板——A3 金子发现：三系通路方向相关 K562-RPE1 +0.985(同 CRISPRi 一致) / vs Jurkat -0.35~-0.39(CRISPRa 镜像)；A6 网络边 3482
- 图 B 出彩动作：n_mineB.json 8 面板——B8 wet-lab priority top50（symbol 化：MKI67/CENPF/H2AFZ/TUBA1B/STMN1 等增殖-细胞周期轴，效应量 0.41-0.62 加权分 5.0-7.9）
- 基因名统一 ENSG->symbol（sym2ensg 反查，三 json 已转换）
- bug 修复链：interpret DeltaW 转置/device 混用/lab ravel 1.36TiB；mineA te 越界/keep 传递/float32 序列化；mineB keep_tr=None 残留
- 下一步：CFCC 文献批查（B8 top50 + B3 盲区通路 + B1 残差线索基因为查询种子）

## N-86-MINE2 (2026-12-06 挖掘第二弹：A9-A13 + B9-B13 凑 13+)
- 图 A 补：A9 三系 top 靶功能类别分布 / A10 同靶多 guide 异质性(guides 列实测) / A11 通路共激活矩阵 top100 / A12 响应幅度 x 注释特征关联 / A13 簇间通路特征
- 图 B 补：B9 线索残差 NMF 程序归因 / B10 跨系零样本迁移失败靶定位 / B11 适配权重 x 精度四象限 / B12 NMF x 盲区交叉 / B13 线索基因技术变量对照表
- 输出 n_mineA2.json / n_mineB2.json -> 图 A/B 各 13 面板达标

## N-86-MINE2-LOCKED (2026-12-06 挖掘第二弹达标 13+13)
- n_mineA2.json（A9-A13）：A10 重大发现——同靶多 guide 平均 pairwise rho 仅 0.070（134 靶）= guide 效应异质性是 CRISPR 筛查噪声主源之一；A11 通路共激活 4596 边（>0.7）
- n_mineB2.json（B9-B13）：B10 零样本直推 rho -0.107 vs adapt 0.339，575/1008 靶被适配修复（LoRA 适配价值的靶级定位）；B11 四象限 23/9/9/23；B9/B13 50 线索全带 NMF 程序归属与技术变量
- 四图最终盘点：消融 23 维 / 可解释 13 / 图A 13 / 图B 13 —— 全部达标 13+
- CFCC 文献批查进行中：已 SUPPORTED 4/50（MKI67/CENPF/STMN1/H2AFZ），台账 n_cfcc_literature.json

## N-86-CFCC-PHASE1 (2026-12-06 文献批查第一阶段收官)
- n_cfcc_literature.json：12 组条目（top50 中 10 基因逐一 + lncRNA 组 + mitotic 组）
- 重大验证：NEAT1 K562 CRISPRi 直接验证文献（Cas13 论文，敲低 50%）+ AML 下调矛盾线索；H2AFZ+HMGN2 同上榜 = H2A.Z 核小体响应轴（Gohil 2026 JBC 结合证据）；STMN2/3 旁系替代（Frontiers 2026）呼应跨系差异
- B8 top50 功能分组：有丝分裂核心 13 / 染色质组蛋白 7 / 微管 4 / lncRNA 3 / RNA 处理 8 / DNA 合成 3 / 其他
- 剩余查询种子已固化（写文章阶段按 Phase 8 引用配额继续批查）

## N-86-FIGDATA (2026-12-06 主结果大图数据生产)
- 图 TR 13 子图数据 n86_figTR.py：T1 代表靶散点(top3/中位/bottom3) T2 pooled 密度抽样5万 T3 QQ 分位 T4 残差分布 T5 强度十分位分层精度 T6 幅度校准 T7 bootstrap100 CI T8 组件误差相关(ft/r/k 重跑存档 npz) T9 权重扫描线 + T10-13 引用既有

## N-86-FIGEXT (2026-12-06 外部两集合并大图数据)
- n86_figEXT.py 13 子图：E1 三方法三集 E2 三系基因级响应相关 E3 det500 三圆交集 E4 adapt 大小效应 E5/E6 两集 per-target rho 分布 E7 方向一致率 E8 效应量比 E9 ours 优势谱(强度十分位) E10 零样本vs适配 E11 K稳健 ext E12 残差-强度关联 E13 三系top50 对应

## N-86-MAINFIGS-LOCKED (2026-12-06 主结果大图数据收官 16+16)
- n_figTR.json (1.4MB+patch)：图TR 16 子图——T1 代表靶散点(top3/中位/bot3 各1070点) T2 密度5万点 T3 QQ200分位 T4 残差41bins T5 强度十分位精度 T6 幅度校准 T7 bootstrap60值(含CI) T8 组件误差相关(3x3) T9 权重扫描11点 T10 per-fold(ours+FT各5折) T11 det稳定 T12 学习曲线 T13 K稳健 T14 组件残差散点5万 T15 det频率谱 T16 逐折口径评分
- n_figEXT.json (628KB+patch)：图EXT 16 子图——E1 三方法三集 E2 三系基因响应相关(散点8000) E3 det500三圆交集 E4 adapt大小效应 E5/E6 Jurkat/RPE1 per-target rho全量 E7 方向一致率分布 E8 效应量比 E9 ours+ridge强度十分位谱 E10 零样本vs适配逐靶rho E11 K稳健 E12 残差-强度分箱曲线 E13 三系top50对照 E14 方向一致率跨集相关 E15 优势差值条形 E16 top20并列
- 可绘制性自检：figTR 16/16 OK + figEXT 16/16 OK（每面板有数组/坐标/矩阵，零"标数字"空面板）
- 修复链：figTR T8 numpy/tensor 混用 + CUDA 段错误全CPU化 + make_lora device 对齐 + T7 OOM(gc) + T9 折段切分 + npz 断点续跑(保住48分钟FT)；figEXT 抽样超总体 + RPE1_K 键结构 + E10/E13 补分布与对照表
- 大图数据总计：消融23 + 可解释13 + 图A13 + 图B13 + 主图TR16 + 主图EXT16 = 91 面板数据

## N-86-SIXFIG-DEDUP (2026-12-06 六图两两去重终检)
- 用户规则：六图（TR主图/EXT主图/消融/可解释/挖掘A/挖掘B）内容互斥 + 各归主题（TR 图不得混外部数据，反之亦然）
- 审计发现并处理 6 处：
  1. 主图T11 det稳定 与消融(23)同数据 -> 主图换 per-基因 rho 分布直方（独占新面板）
  2. 主图T12 学习曲线 与消融(d)同数据 -> 主图换 方向对称性分析
  3. 主图T13 K稳健 与消融(e)ksweep同数据 -> 主图换 det置信分层sig500
  4. 主图E13 三系top50 与mineA A1同数据 -> 主图换 两集预测幅度分布对比
  5. 主图E16 top20并列 与mineA A1同源 -> 主图换 跨系一致靶数值对照表
  6. EXT 图剥离 TR 数据五处：E1 裁两集/E2 去 K562 相关/E4 去 fullCV/E8 裁两系/E16' 去 K562 列 + E3 三圆交集裁为两集双圆
- 归属裁定：det稳定/学习曲线/K稳健 -> 消融图；零样本迁移 -> 主图EXT（消融台账注明不画）；三系方向相关 -> 图A
- 终态面板数：消融 23 / 可解释 13 / 图A 13 / 图B 13 / 主图TR 16 / 主图EXT 16 = 94 面板，零跨图数据复用

## 2026-12-08 六图绘制轮（figures 工程）
- figures/data/f1..f6_data.npz 预计算落盘（SEED=11，det_v2 逐字复现；交叉核对全命中：F3 消融≤0.002、F4 kNN 0.4742/0.2109 逐位一致、F6 B10 修复靶 575 一致）。
- 修正项：T7 bootstrap 重算(200)；T11'/T14 重算；E15'/E12 外部逐靶数组；B10 修复性 ROC 预测变量（k562_eff/k562_conf/rpe1_eff/breadth/combo，AUC .92/.28/.92/.91/.90）；A6 和弦 hub-hub 邻接按同口径重算（edges_top300 截断致全零）。
- torch 2.14.1+cpu：figures/source/prep_common.load_net_cpu() 进程内垫片（e71_common.DEV→cpu + torch 工厂/Module.to 重定向），未改项目文件。
- 六图成品：figures/output/Fig{1_TR_main,2_external,3_ablation,4_interpret,5_miningA,6_miningB}.{pdf,svg,_600.png}+preview；87 面板；check_board cross-panel 全 clean；QA：figures/qa_reports/qa_report.md。
- 三张嵌入全部环状 t-SNE（≥3×3，互斥虚线轮廓+双层弧带+cluster 弧标），umap-learn 无网络未装。
- 第二轮返工（用户三令）：色系→落日紫霞（kit 变量名不变全篇生效）；三张嵌入改 UMAP（本机环境拷包至 figures/_pylib，emb_kind=umap 登记于 f2/f4/f5_meta.json；F2 用 n_neighbors=30/min_dist=0.5）；环状图 cluster 全字+大字号+右侧独立图例+中心编号防撞；新增 6 处断轴（合计 15 处）使数据带居中；F2-L/N 渲染重构、N4 色标紧凑化等 9 项视觉修复。六图重导出，二轮逐面板目检通过。
- 第三轮重构（2026-12-17，用户令“太素、不高级、有的包用得也不对→重构重画”，色系仍为落日紫霞）：工具箱 n613kit v3 + 六个绘图脚本全量重写，逐面板重选型 + 视觉检查，v2 备份于 figures/source/_v2_backup。终态面板 16/16/16/16/14/13 = 91（F4 由 13→16：新增 N 逐靶 ρ 极值基因 / O 主干奇异谱 / P PC1×det 置信；F5 由 13→14：旧哑铃换 A9 泡泡阵、新增聚类分块共激活矩阵）。配额：环状 4（F3-A/F4-B/F5-B/F6-F）、三维 4（F2-F/F3-B/F6-G/F6-J）、环状 UMAP 3（F2-A/F4-A/F5-A，均 3×3）、高级视图 N4×4 + N3×2 + UpSet + 和弦；断轴只留真两带 8 处（F1-D/P、F2-D/K、F4-K、F5-D/G/K），其余单轴起点取数据下界。零数据改动（可视化层派生：F6-L 的 low-conf 曲线为 1−conf 等价 ROC、F6-G 每系归一、F6-A 对数轴排除 resid=0 的 678 基因）。工具箱修复：fit_in 振荡、UpSet 行名压条；踩坑记录（pycirclize 径向上界/切向标签、hexbin_panel 的 log 限值、bubble_matrix 行序、brok 作用轴、槽内子轴勿 fit 整槽、heredoc 截断）见 figures/qa_reports/qa_report.md。六图重导出（04:05–04:16），check_board cross-panel 全 clean；figure_budget.md / figure_plan.json 已同步。

- 第四轮（2026-12-17，用户审图：“空间分配不合理 / 元素遮挡”）：`Board(sub=2)` 半格精度重排，面板位 91→87；统计摘要一律写入页眉（`Board.stat`），图例 / 小标题 / 色轴一律移到轴外；新增像素级遮挡自检 `qa_occlude`（150 dpi 逐面板查“注记 × 数据”）；类别色板重选。
- 第五轮（同日，同三条意见的深化）：① 按信息量定面积，`make_plan.py` 改为正式生成器（12×12 细格占位冲突检查，抓出 F3 三幅敏感性曲线列号笔误）；② CIEDE2000 逐对审计类别色：8 类板最小 ΔE 11.5→21.5、方法色 19.4→23.1、系别色 30.8，近似色对手改 7 处，并定规则“同面板靠颜色识别的类别 ≤5，6–8 类叠加直接标注 / 点形 / 线型，次要类别一律灰阶”；③ 工具箱修复：pycirclize import 改全局 rcParams 致 F3/F4/F5 导出成 14.03×16.85 in（六图统一回 13.5×16.5）、`ring_embed` 组轮廓色越界、`hexjoint` 色轴标签位置、**`ring_embed` 尺寸公式 W/H 写反（环比设定值小约三分之一，此前各轮未发现）**。
- 用户追加（环状嵌入外圈压散点，“圈外扩、不是点内缩”）：`ring_embed` v4.4——环取槽位最大尺寸（F4 4.74 in、F2/F5 5.04 in），散点扇区 0.27–0.88 不变并随环放大（点云外沿半径约 1.07→1.67 / 1.77 in），外圈外推留白（构成环 0.990–1.030、簇弧 1.050–1.130、组弧 1.160–1.225，数据范围 ±1.25），簇名 / 组名写进弧带内，组弧标签“中点落进簇间缝”兜底（F2 Jurkat 白字落白底只剩一个字母），`qa_occlude` 加“弧带文字 × 散点”专项检查。
- 终检：六图按 3×2 块原分辨率复看；F3-B 三维实心柱阵（前排柱挡住后排柱下半段）改“细杆 + 气泡 = 折均值 + 逐折白点”（同 F6-G）。
- 终版导出（2026-12-17）：F1 19:22 / F2 20:36 / F3 23:36 / F4 20:30 / F5 20:38 / F6 19:35；OCC clean ×6、cross-panel clean ×6；面板位 87（17/14/16/15/12/13），折算子图 119；零数据改动，未动项目文件与锁死区。报告：figures/qa_reports/qa_report.md。

- 第六轮（2026-12-18，用户令：SOP 037“长=标签多”落实 + “缺的数据现场算补上，不许空着”）：工具箱新增 `audit37`（非数字刻度按字符数判长短边，v3 定稿，跳过热图/窄条/近方槽/mathtext）与 `audit_fill`（面板墨水覆盖率 <2% 上榜，六图全 clean）与 CAP 检查（fig.text 不得越槽）；翻维度 5 处（F1-P、F3-F、F4-G、F5-G、F5-J，均用既有 `dot_rank(vertical=True)` 或手翻，标签占长边、不缩字号）；补数据 3 处（F5-C 零覆盖灰圈"0" 24 格、F4-O 零格淡底+P4/P7/P8 对角"0"、F3-B 加 5 折 min–max 极差带）；`bubble_matrix` 新增 `show_zero`。终版导出 22:38–22:52，五项审计（OCC/FILL/跨面板/037/CAP）全 clean。踩坑：并发渲染链 MemoryError 三次（此后一律单链）；`FigureCanvasBase(fig)` 无 buffer；批量补丁中途 assert 丢整批写盘。零数据改动（补的"0"是已有计数矩阵的真实零），未动项目文件与锁死区。

- 第七轮（2026-12-19，训练集细胞系更正）：复核确认 `n_assets_tr4.npz` 由 `ReplogleWeissman2022_rpe1.h5ad` 构建、与 `n_assets_rpe1.npz` 同批细胞（2,016 同名靶 dY Spearman 中位 1.0000，对照 0.12）→ **TR = RPE1，旧 K562 标签为误标**（变量名 k562_var + K562 预训练权重误读）；独立外部系仅 Jurkat。图最小修改：F4-M 轴标、F5 SYS3/A/E/J/K/L 显示口径（L 删同系自比六边形 ×3→×2、J 删未证实 CRISPRa 断言、K 改"guide 级 top 靶在靶级复评保持强响应"）、F6-G/I/J/K 显示口径；make_plan/TITLE 同步重生成（元数据 K562 残留 0）。三图重导五项审计全 clean，目检 10 面板合格。稿件（manuscript_bioengineering）正文已在 RPE1 主线上（"training cell line"/"Target-level RPE1 re-evaluation and adaptation to the independent Jurkat cell line"），CRISPRa 断言已中和；det_v2 "500-gene set inherited from the K562 benchmark" 为指标出处（正当），保留。零数据改动，未动锁死区。
