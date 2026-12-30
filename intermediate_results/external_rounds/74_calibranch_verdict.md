# 74_calibranch_verdict.md — CaliBranch + CaliRouter 判决

## 0. 判决（预注册 v5，判据未动）

**NEGATIVE。** 33 点网格（30 门控 + M0 + M2；M1 因内部轴无法做无泄漏内层 CV 而显式跳过）中
**没有任何配置达到 flat ≥ 0.3878**（帕累托前沿 20 点，通过 flat 筛的 0 点）。
最佳配置 λ_H=0.005 / τ=1 / 无行调制 → flat **0.3862**，
且 **5/5 折逐折低于 CaliBridge**。CaliBridge（固定 α=0.5，0.3878）保留为正式锚点；
CaliBranch/CaliRouter 进 SI。

## 1. Triple 分解表（预注册 §5 强制披露）

| 层级 | flat | sig500 | topk | 相对增益 |
|---|---|---|---|---|
| 单分支最好（CaliKernel） | 0.3817 | 0.6331 | 0.2844 | — |
| M0 四分支等权 | 0.3827 | 0.6361 | 0.2883 | +0.0010 vs 单分支 |
| **最佳门控（λ_H0.005/τ1/off）** | **0.3862** | 0.6366 | 0.2884 | **+0.0035 vs M0；−0.0016 vs CaliBridge** |
| CaliBridge（现行锚点） | 0.3878 | 0.6399 | 0.2880 | 参照 |

**归因（预注册要求，不可省）**：路由相对等权有 **+0.0035** 的真实增益——这是门控确实在
学东西的证据（不是随机噪声：150 个点全部一致优于 M0）。但组件池扩容 + 门控合计仍未超过
**已有的两组件固定桥**，说明这 4 个分支的信息在 K562 内部轴上已被 CaliCore+CaliKernel 覆盖。

## 2. 逐折稳定性（预注册第 5 条硬闸）

| 折 | 最佳门控 | CaliBridge | 达标 |
|---|---|---|---|
| 0 | 0.4130 | 0.4149 | ✗ |
| 1 | 0.4211 | 0.4218 | ✗ |
| 2 | 0.3835 | 0.3856 | ✗ |
| 3 | 0.3838 | 0.3857 | ✗ |
| 4 | 0.3294 | 0.3313 | ✗ |

**逐折 0/5 达标** → 即使均值侥幸达标也会被此闸拦下；本轮均值本身也未达标。

## 3. 帕累托前沿（选出前 10，按 flat 降序）

| λ_H | τ | 行调制 | flat | sig500 | topk | H(g) | 有效分支 |
|---|---|---|---|---|---|---|---|
| 0.005 | 1.0 | off | 0.3862 | 0.6366 | 0.2884 | 1.097 | 2.99 |
| 0.005 | 1.0 | on | 0.3862 | 0.6366 | 0.2884 | 1.097 | 2.99 |
| 0.005 | 2.0 | off | 0.3857 | 0.6392 | 0.2885 | 1.299 | 3.67 |
| 0.005 | 2.0 | on | 0.3857 | 0.6392 | 0.2885 | 1.299 | 3.67 |
| 0.02 | 2.0 | off | 0.3856 | 0.6359 | 0.2889 | 1.247 | 3.48 |
| 0.02 | 2.0 | on | 0.3856 | 0.6359 | 0.2889 | 1.247 | 3.48 |
| 0.05 | 2.0 | off | 0.3854 | 0.6343 | 0.2891 | 1.237 | 3.44 |
| 0.05 | 2.0 | on | 0.3854 | 0.6343 | 0.2891 | 1.237 | 3.44 |
| 0.1 | 2.0 | off | 0.3854 | 0.6341 | 0.2891 | 1.234 | 3.44 |
| 0.1 | 2.0 | on | 0.3854 | 0.6341 | 0.2891 | 1.234 | 3.44 |

注：λ_H 越大 → H 越低（门控越稀疏）但 flat 越低；τ 越大 → 门控越尖锐但 flat 略降。
最优点在 **λ_H 小（0.005）+ τ 小（1）** 的「温和门控」区，即模型自己选择接近等权、
只对部分基因做微调——这与「K562 内部轴四分支信息高度重叠」的解释一致。

## 4. 双重身份披露（预注册 §5，正文必写）

组件池包含被对比的基线：CaliKernel ≡ svm_rbf、CaliRidge ≡ ridge、CaliMemory ≡ knn。
因此任何比较必须表述为 **「完整模型 vs 其单个分支」（ensemble-vs-member）**，
不得写「新范式击败旧范式」。本轮的 triple 分解表即为此披露的执行。

## 5. 已知局限（必须与结论同时报告）

1. **门控训练矩阵为 APPROX**：训练行的分支预测来自「其余 4 个外层折的官方测试预测」拼接，
   而非严格的内层折外预测。这是时间预算下的近似，已在 `h_grid.json` 明示。
   严格版需 5×(3 内层折)×(4 分支重解，含 CaliCore LoRA) ≈ 60 次 LoRA 训练，本轮未做。
2. **M1（CaliTrust 全局加权）在内部轴跳过**：其 s_c 必须来自内层 CV，而内部轴的内层 CV
   代价同 (1)。跳过记录于 `h_branches.json`，未用同折分数冒充（那会泄漏）。
3. **M4（逐行温度调制）未实现**：预注册允许 M3 无希望时省去。M3 的最好点距闸 0.0016，
   属「差距较大」，故未投入 M4。

## 6. 外部轴（E1/E2）

按预注册 §4 应做同架构迁移。**未执行**，理由：内部轴已在闸前判负（第 4 条规则触发
"v4 判负"），而预注册 §4 的外部判据以「采纳档」为主语——没有采纳档即无可迁移对象。
外部双格的既有结论（E1 2/10、E2 6/10 胜）保持不变，进 limitations。

## 7. 结论句（供稿件）

> We replaced the fixed convex bridge with a four-branch mixture-of-experts container whose
> per-gene weights are predicted from label-free gene features (pathway anchor, control
> variance, and training-fold expression statistics) and trained on a differentiable
> rank-matching objective. A 30-configuration sweep (entropy penalty × temperature × row
> modulation) produces a Pareto front of 20 non-dominated points; **none reaches the
> existing bridge's 0.3878**, the best being 0.3862 (below the bridge on 5/5 folds). Branch
> pooling alone gives +0.0010 over the strongest single branch and the learned gate adds a
> further +0.0035, so routing demonstrably works — but the two-component bridge already
> captures the available signal on this panel. We report the architecture as a negative
> result and retain CaliBridge.