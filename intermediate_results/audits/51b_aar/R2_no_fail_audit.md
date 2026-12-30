# R2 NO-FAIL 达标审计（Compliance Audit）— CaliPert 51b 适配版
- Date: 2026-11-25
- Project: 2026-11-19-calipert（51b 产物链）
- 数字唯一真值：`51b_baseline_comparison.json`（生成 2026-11-25 10:28:21，leader-accepted）
- 锁定胜判面板（pre-registered 2026-11-25，禁改）：①det cell 级 AUROC（我方 0.852）②外部 frangieh flat（0.7342）③外部 rpe1 flat（0.7536）④k562 内部 flat（0.3772，赢/平口径 tol=0.005）；披露轴=k562 sig500（KRR 丢格成对披露）+ topk
- Verdict: **PASS（附 P1×1 措辞：xgboost det=NaN 格 verdict 记"赢"应为 n/a；其余全格达标）**

> 立场：假设"赢了"是包装出来的——选择性报告、擦边胜、p 值作弊、数字美化。

## 胜判面板逐格核对（14 baseline × 4 主战场格，程序化核对输出见下）
| 主战场格 | 我方 | 14 基线结果 | 判定 |
|---|---|---|---|
| ① det（cell 级 AUROC） | 0.852 | ridge 0.7525 赢 · knn 0.6317 赢 · xgboost NaN（行粒度代理，**verdict 记"赢"=P1 措辞**）· 其余 11 行 n/a（无 det 头，n/a flag，禁 0.0 冒充） | 全 win 或 n/a-flag，**无丢格** |
| ② 外部 frangieh flat | 0.7342 | 12 行有数全部 ∈ [−0.0078, 0.0126] → 全赢（最小 Δ=0.7216）；svm_rbf/gcn 2 行 n/a（未计算，flag，非 0.0） | **全赢** |
| ③ 外部 rpe1 flat | 0.7536 | 12 行有数全部 ∈ [−0.0647, 0.1028] → 全赢（最小 Δ=0.6508）；2 行 n/a flag | **全赢** |
| ④ k562 内部 flat（赢/平，tol=0.005） | 0.3772 | 13 行赢（Δ +0.0275…+0.3758）；**svm_rbf(KRR) 0.3817 → Δ=−0.0045 ≤ tol=0.005 = tie-with-flag** | 全 win/tie，**无丢格** |
| 披露轴：k562 sig500 | 0.6266 | KRR 0.6336 > 我方 → **丢格 FLAG**，§4.2 ¶ 与 51b_report 主表注均**成对上报**（同句给出 flat 判平事实 |Δ|=0.0045≤tol）；topk 全列在表 | H32 成对披露 ✓ |

核对方式：`51b_baseline_comparison.json` 程序化逐格扫描（14 行 × flat/sig500/topk/det + external ×2，verdict 与数值重判一致，无隐藏丢格）；KRR 丢格成对披露=§4.2 ¶ 脚注 + §4.6 flags#5 + 51b_report 主表注，三处同句成对。

## N2.x 达标
| 检查项 | 结果 | 备注 |
|---|---|---|
| N2.1 内部主格（④flat 赢/平 + ①det 赢） | PASS | 见上表；KRR flat=tie-with-flag（锁定口径允许） |
| N2.2/N2.3 外部 ②③ 全赢 | PASS | 12 行有数全赢 + 2 行 n/a flag（未计算≠0.0 冒充） |
| N2.5 效应量 | PASS | det Δ=0.0995（vs ridge）/0.2203（vs knn）；外部 Δ≥0.6508；内部平局格外 13 行 Cohen's d 5.2…34.5（记录值） |
| N2.6 校正 p | PASS | Holm 在 14 基线间校正，`stats_holm_p` 14 项齐全（0.0 记录值） |
| N2.7 擦边判定 | PASS（口径正确） | KRR flat Δ=0.0045≤tol=0.005 判 **tie 非"擦边胜"**（§4.2/§4.5 一致）；主战场 det Δ=0.0995、外部 Δ≥0.63（实测最小 0.6508）非擦边 |
| 数字一致性 N3.1（3 处抽查） | PASS | 0.3337（ridge flat）：§4.2 表=report 主表=JSON=`51b_classical_ridge_results.json` 四处一致；0.7342（frangieh）：§4.4=report=JSON 一致；0.7525（ridge-det）：§4.3=report=`51b_forest_results.json`=`51b_classical_detaxis_results.json`=台账 518 行"0.6317/0.7525/nan vs ours 0.852"一致 |
| N3.4 基线预算公平性 | PASS（有披露） | 等预算声明来源=`51b_classical_*.json` meta（recipe/device/wall_s）；CPU 例外仅 2 条（rf、lightgbm）+ subset 2 条（xgboost、lightgbm）= 4 条 flags 全部在 JSON flags 数组与 §4.6 披露；A 组 4 命名软件前向/推理全 CUDA |
| N3.5 无坏种子隐藏 | PASS | 我方锚点=44b 官方 5 折全报（per_fold_flat [0.4047,0.4111,0.3761,0.3735,0.3206] 入主表 ours 区）；基线 5/5 折全数入 51b_preds 可重算（R3 三行 rescore 逐位一致） |
| H32 反 p-hacking | PASS | 14 行全指标（flat/sig500/topk/det/external×2）逐格上报，丢格（KRR sig500）FLAG 成对；`stats_holm_p` 14 项齐全；无选择性指标 |

## GPU 复核证据（r23_gpu_check.json，check_gpu_budget(4000) PASS，free=13600MB，RTX 5080）
- 黄金测试复跑：fold0-4 全 PASS，mean PASS（0.3772/0.6266/0.2832 逐位）
- rescore 3 行逐位一致：ridge（flat 0.3337/sig 0.5866/topk 0.2734）、knn（0.3497/0.5955/0.2644）、scgen（0.0916/0.2367/0.1059）→ digit_exact=[True,True,True]

## 发现的问题
### P1-1: xgboost det=NaN 格 verdict 记"赢"（措辞）
- 位置：`51b_baseline_comparison.json` rows[xgboost].verdict.det="赢"（数值=NaN）；§4.2 脚注 ‡sub 已有解释（行粒度代理、不跨粒度比大小、"no loss cell exists"），51b_report 主表注同文
- 问题：对**缺失值**（mean NaN）下"赢"的判定词在字面上不严谨（赢应建立在数值格上）
- 修法（披露措辞，不改数字）：verdict.det 改 "n/a（row 粒度代理 mean=NaN，spec §5 不跨粒度比）"
- 验证：JSON verdict 文本与 §4.2 ‡sub 脚注一致即可；**不影响任何数字与胜判面板**

## 敌意追问（每条 PASS 后）
- "②③ 全赢——但外部数字是 51b 新算的还是沿用的？" 外部 z 协议数字**沿用旧驱动产物**（JSON note 明言"外部 z 协议（35c/44c）数字沿用旧驱动产物"），51b 仅重算内部；外部侧的独立性/接触史问题归 R4（P0 证据已列），不影响本轮"面板数字=记录值"的达标判定。
- "KRR flat tie——tol=0.005 是谁定的？" tol 在 §4.2 表头与 exec spec §6（"verdicts 逐格 赢/平(tol=0.005)/丢"）pre-registered，早于 51b 出数 → 非事后放宽。
- "Holm p=0.0 全 0——n=5 折功效？" 记录值 0.0 + §4.5 明言"n=5 折功效有限，Holm 门为主判定规则"；擦边格（KRR Δ=0.0045）CI [−0.0059,−0.003] 已如实给负值 CI → 无美化。

## 整改后验证
- 命令：`PY -I 51b_aar/r23_gpu_check.py`（数字复算通道）+ JSON verdict 文本核对
- 预期：四主战场格 win/tie 判定不变；P1-1 措辞修复后 §4.2 与 JSON 一致
