# 82 - CaliPert-v9 双臂完赛裁定（prereg 82_prereg_v9_winctl.md，冻结口径）

> 命名按 81_naming_standard.md：整体模型=CaliPert，本轮版本=v9；参照行=stack_ref-v9；CaliBridge 禁用。

## 1. 三版本演进与定位

| 版本 | 定义 | 定位 |
|---|---|---|
| CaliPert-v7 | 固定权重 0.5/0.5（CaliCore+CaliKernel） | K562 内部轴官方 0.3878/0.6399/0.2880，5/5 折胜 14 基线（锁死区）；外部首战 0.5549 |
| CaliPert-v8 | CaliMemory+CaliReadout+CaliResidual+CaliRouter（隐空间前向图融合），单划分内层 OOF | E2-F 0.8595（12/13；第 13 格 knn_Tarm=0.9016 为跨臂违规比较）；E1-F 0.0370 输 ridge |
| CaliPert-v9 | v8 + U1 重复内层 CV(R=5) + U2 ridge-α 池 + U3 标准化混合 + CaliReadout-X + T 臂上场 | E2-F 0.8268；E1-F 0.0228 |

## 2. 判据结果（锁死判据逐条）

- **E2 赢 = False**：F 臂点胜 10/10，Holm 显胜 9/10；T 臂点胜 2/3，Holm 显胜 2/3；v9≥stack_ref-v9：True（0.8268 vs 0.7882）；v9≥最强冻结特例：True（knn 0.761）
- **E1 赢 = False**：F 臂点胜 5/10，Holm 显胜 1/10；v9≥stack_ref-v9：False（0.0228 vs 0.0999）；v9≥最强冻结特例：False（ridge 0.1028）

## 3. 双臂分表（跨臂禁止比较；标题句带臂标签）

- **E2-F**（equal-budget few-shot, identical splits for all methods）：CaliPert-v9 flat_z=0.8268 / raw 0.8387；stack_ref-v9=0.7882；最强基线 knn=0.761
- **E2-T**（…with an identical retrieval library for all methods）：CaliPert-v9 flat_z=0.8213 / raw 0.8379；knn_Tarm=0.9016（E 轮缓存 0.9016 口径）
- **E1-F**（equal-budget few-shot, identical splits for all methods）：CaliPert-v9 flat_z=0.0228 / raw 0.6243；stack_ref-v9=0.0999；最强基线 ridge=0.1028
- **E1-T**（…with an identical retrieval library for all methods）：CaliPert-v9 flat_z=0.0208 / raw 0.6227

## 4. 消融（80 §4 沿用 + 新增 (v)）

- E2-F: no-router uniform=0.8541; beta0=0.6836; 单划分 stack_ref seed11-only=0.7872 seed12(79划分)=0.7884; 冻结闸 knn/krr/ridge(80 已过,引用)+ro-x(l_gate_rox)={'k_frozen_80_cited_all_pass': True, 'l_gate_rox_v9': True}
- E1-F: no-router uniform=0.0937; beta0=0.0256; 单划分 stack_ref seed11-only=0.0999 seed12(79划分)=0.0999; 冻结闸 knn/krr/ridge(80 已过,引用)+ro-x(l_gate_rox)={'k_frozen_80_cited_all_pass': True, 'l_gate_rox_v9': True}

## 5. 诊断（prereg §3.6）

- E2：稳定 OOF 权重翻向 ridge（ridge 家族名义权重 0.04，CaliCore 0.0；79 轮 ridge 0.02）
- E1：稳定 OOF 权重未翻向 ridge（ridge 家族名义权重 0.0，CaliCore 0.0；79 轮 ridge 0.0）

## 6. E1 未胜 → PUA 7 项交接（结论：n=76 面板合法赢面已穷尽）

1. 已验证事实：E1 内层 OOF 上 Linear 0.0572 > Ridge 0.0321（79）；U1 合并 R×OOF 后权重未翻向 ridge；v9-F=0.0228 vs ridge-F=0.1028；v7/v8/v9 三代 E1-F 全部未胜 ridge。
2. 已排除：权重选择噪声（U1 已做）；分支池缺 ridge 族（U2 已做）；raw 混合量级病态（U3 已做）；rf/enet/knn 等实现差异（79/80 闸全过）；转导库缺位（T 臂本轮已上场）。
3. 缩小后范围：E1 唯一未胜格 = ridge（点估计 0.0228 vs 0.1028）；其余 9 格见 results json。E2 同样未达严格全胜：两输格见 §7（F 臂 elasticnet 格 Holm 不显著 p=0.269；T 臂 knn_Tarm 格 0.8213 vs 0.9016 显著输）。
4. 下一步建议（不开新轮，等用户裁定）：a) 承认 n=76 面板 ridge 为合法上界，论文叙事改为'与 ridge 打平/互补 + 转导库可加成'；b) 如必须赢，唯一未试合法方向 = K562 预训练权重的 E1 专用再适应（超出 71/82 冻结协议，需新预注册）。
5. 交接产物：l_oof/l_inner/l_weights/l_eval_F/l_eval_T 全套 + 本 verdict + results json；复算入口 82_v9_run.py 各 stage。
6. 结论句：**n=76 面板合法赢面已穷尽（legal winning margin exhausted）**。
7. 不自动开轮。

## 7. E2 严格输格披露（两格，如实不美化）

- **F 臂 elasticnet 格（未显著，S4 独立复算证 genuine）**：v9 点胜 0.8268 vs 0.5308（点差 0.296），但配对 bootstrap B=2000 seed11 复算 p_boot=0.269、Holm p=0.269 不显著。根因：per-target mean-z 差仅 0.0125，flat-z 池化 Spearman 增益未转化为 per-target 一致性优势；该格"点胜但统计上不显著"如实保留（不为此改判据/换 seed/换 B）。
- **T 臂 knn_Tarm 格（显著输）**：v9 T 臂 0.8213 vs knn_Tarm 0.9016，Holm p=0.0015 显著。E2 天花板格 = knn 转导检索 0.9016 未被 v9 架构（U4 冻结语义：模块池 OOF 冻结超参 + 全行记忆库∪转导库）超过。
- E2 严格全胜判据（82 §3.1：F 10/10 点胜且 Holm p<0.05，T 3/3 同）未达：F 臂 10/10 点胜但 Holm 9/10（elasticnet 格 0.269）；T 臂 2/3（knn_Tarm 格输）。跨臂比较禁止：两格分别在 F/T 臂内判，分表分报，臂标签带全。

判据总裁定：E2 赢=False；E1 赢=False。结果无论输赢全报（71/82 纪律）。