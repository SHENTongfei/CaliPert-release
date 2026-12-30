# 71 · 外部双集同协议公平获胜轮 —— 预注册 v2（落盘先于任何运行）

> 生成：2026-11-26 · 决策人：主对话（领导层）· 用户硬需求：**train / E1 frangieh / E2 rpe1 三轴全部优于所有 baseline，同协议同口径，外部公平获胜**
> **v2 变更（用户 2026-11-26 二次裁定）**：协议主框架=**全员 few-shot**（我方主模型与全部 baseline 都做 few-shot，同预算同行）；严格零样本降为附录 context 行，不进正文主表、不作标题框架。
> 状态：**PREREG（冻结）**。本文件落盘后臂定义不得再改；运行结果无论输赢全部上报。执行者：在役子代理（S0-S6 交卷并通过领导验收后，SendMessage 同代理续派 E 轮）。
> GPU 强制令适用：一切数值=CUDA（plm_master_w1 优先，calipert env 备选留痕；OMP/MKL=2；禁 detached 长任务）。

## 0. 公平性定义（什么叫"同协议同口径"）
1. **同行**：E1 评 152 行（我们塔特征可解析的靶集——按**特征可得性**选，不按成绩选，预声明于此）；E2 评 1198 测试行（36b 切分不动）。
2. **同基因面板**：8331 公共基因，所有方法一致。
3. **同变换**：主指标 = 逐基因 z（对预测与真值做同一变换）后 pooled Spearman；副指标 = raw 尺 pooled Spearman。两臂两尺度都报。
4. **同信息预算**：按臂（§1）给所有方法**完全相同**的外部信息（零行 / 同 1108 行 / 同转导库），差异只在各方法的拟合机制。
5. **同折叠/同种子**：E1 用 44c 的 seed11 半靶排列；E2 用 36b 的 1108/1198 固定切分。

## 1. 双臂（v2：F=主臂，T=次臂；P1 只进附录；全部预注册，跑完全报，禁止事后挑臂不标注）
| 臂 | 每个方法拿到什么 | 我方的对应实现 | 基线的对应实现 |
|---|---|---|---|
| **F 主臂：全员 few-shot（同预算同协议）** | 同样的域内 few-shot 行：E2=1108 行（36b 切分）；E1=适应半靶（44c seed11 排列）。**无转导库** | 36c FS-1 LoRA rank16 配方（适配行内层 CV 选超参） | 各按自身标准估计器拟合同批行（ridge/KRR 闭式；kNN 以该批行为库；mlp/gcn 同 epochs 微调；scGen/scdiffu/el_perturb 同机制；scGenePT 做不了=披露并留 zero-shot-only 注记） |
| **T 次臂：few-shot + 同一转导库（人人都有）** | F + 同一个转导值库（除本行外全部外部靶行，44c self-mask 规则） | 同 44c 但 **γ=1.0 固定**（杜绝"面板内选 γ"批评）；检索库=F 行∪转导库 | 行法（kNN/KRR/ridge）以 F 行∪库行为输入并 self-mask 本行；逐法披露其用库方式 |
| ~~P1 严格零样本~~ → **附录 context** | 只许用 K562 训练折 | v7/v9 纯前向 | 现有外部 z 预测（复算核对）——只作附录对照行，标注"低于主表协议"，不进主表不作标题 |

## 2. 胜负判据（co-primary，先锁后跑）
- 对每个 臂×集合×基线：配对 per-target bootstrap 95% CI（B=2000, seed11）+ 臂内 Holm 校正。
- **"公平获胜"= 点估计更高 且 Holm p<0.05**。用户硬需求=**F 主臂**在 E1、E2 双集上对**全部**基线公平获胜；T 次臂同判据另报（标题句带 "with equal retrieval library" 标签）。双臂结果无论输赢全部进 `71_external_results.json` 并上报。
- 内部 train 轴：已在锁死的统一尺子下同协议获胜（fused 0.3878，5/5 折胜 14 基线；v9 过闸则用 v9 重报）；四尺矩阵披露层保留（这是 R1 胜利的可辩护性来源）。

## 3. 纪律（NO-FAIL / 不可事后挪门）
- 一切超参（融合 α、LoRA lr/rank、KRR γ=1.0 固定、树模型深度）只在**适应训练行内层 CV 或 K562** 上选；**外部测试行每臂每模型只打分一次**。
- 输了=如实上报 + 允许的唯一动作=F→T 顺延（T 已预注册）；禁止新增臂、禁止改判据、禁止按测试行调参。
- 禁词沿用：F/T 臂语境禁写 zero-shot（我方是 few-shot）；跨臂不得比较；标题句必须带臂标签（F="equal-budget few-shot, identical splits for all methods" / T="…with an identical retrieval library for all methods"）。
- CaliKernel 双重身份披露、ensemble 不写成单模型获胜——红线沿用。

## 4. 交付物
- `71_external_results.json`：臂×集合×方法 → {flat_z, flat_raw, per_target 向量（供配对），预算元数据, 时延}。
- `71_external_verdict.md`：双臂×双集胜负总表 + 每条 Holm p + 面向稿件的臂标签句（供 manuscript 补丁引用）；附录含 P1 零样本 context 行。
- 台账：每臂一条 E-ARM 条目（含 GPU 政策、时长、失败留痕）。
- manuscript 补丁块：§4.4 重写为 F/T 双臂框架（只写补丁文件，等领导审批并入 canonical）。
