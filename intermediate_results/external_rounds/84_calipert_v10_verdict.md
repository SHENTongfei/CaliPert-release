# 84 - CaliPert-v10 双靶对症轮裁定（prereg 84_prereg_v10_winctl.md，冻结口径）

> 命名按 81：整体模型=CaliPert，本轮=v10；参照行 stack_ref 不变。v10 = v9 + U5 TarmRetrieval（仅 E2-T 臂）+ U6 E1 探索臂（披露性）。判据锁死，结果无论输赢全报。

## 1. 靶格 A：E2-T knn 格（v9 0.8213 vs knn_Tarm 0.9016）

- v10-E2-T 一次打分：flat_z=0.9093（raw 0.8927）；相对 v9 T 臂引用 0.8213（v10≥v9：True）。
- U5 选择（label-free）：cfg*={'w_scheme': 'invd', 'tau': 1.0, 'topk': 20}（oof 0.9187），w5*=0.7（oof 0.9145），s_u5=24.117456436157227；OOF 4 折 seed11 仅 ft 行，te 行标签零参与（M-U5-SPLIT-ASSERT 留痕）。
- vs ridge_Tarm（引用 0.6347）：点胜=True，Holm p=0.0015。
- vs svm_rbf_Tarm（引用 0.528）：点胜=True，Holm p=0.0015。
- vs knn_Tarm（引用 0.9016）：点胜=True，Holm p=0.0015。
- **靶格 A 判据（knn 点胜且 Holm p<0.05，且对 ridge/svm 维持全胜）：3/3=True**（knn=True, ridge=True, svm=True）。
- 消融：去模块（U5）=v9 T 臂引用 0.8213；常数 w5=0.5：0.907。

## 2. 靶格 B：E1 探索臂（U6，披露性、非主结论）

- U6 再适应：K562 预训练 LoRA（只读资产）+ 76 适应行，lr 1e-3，≤30ep，val=适应行 self-LOO kNN flat_z 早停（patience 5）；实跑 7 ep，best_ep=2（val -0.0478），stop_early=True。
- v10-E1 探索臂一次打分：flat_z=0.0512 vs ridge F 0.1028（引用 79/82 缓存）；点胜=False，Holm p=0.0005（95%CI [-0.03593, -0.017849]）。
- 消融：无再适应=K562 权重直用 0.0525；去 U6=v9 E1-F 引用 0.0228。
- **靶格 B 判据（点胜且 Holm p<0.05）：B 赢=False**——E1 探索臂亦未胜（如实记录，不开第三轮；开新轮需用户裁定）。

## 3. E1 三轮后结论句

E1 exploratory arm (v10, out-of-71/82 protocol) did NOT win the ridge cell: three F-arm generations (v7 0.5549 / v8 0.0370 / v9 0.0228) plus the out-of-protocol U6 re-adaptation arm all lose to ridge 0.1028 - the n=76 panel legal winning margin is exhausted; ridge stays the disclosed panel upper bound. No fourth round (user ruling required).

## 4. E2 总体（论文口径）

- F 臂引用 82：点胜 10/10、Holm 9/10（elasticnet 格 p=0.269 不显著，如实保留）；T 臂 v10：3/3=True。**E2 总体赢=True**。

## 5. 纪律与留痕

- 全 GPU（4 个 stage 的 GPU-WATCH W1-W4 sm_median 见 results json）；测试行每格一次打分；跨臂禁比；F 臂/E 轮其他格引用 82/79 缓存未重打；锁死区零写入；台账 M-*（_exec_progress.jsonl）。
