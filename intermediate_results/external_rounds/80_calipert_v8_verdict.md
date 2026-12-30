# 80 · CaliPert-v8 verdict (module fusion in the trunk latent space, frozen prereg)

> Naming (81): the model is **CaliPert**; this version is **CaliPert-v8**. The frozen classical rows (kNN / kernel-ridge / ridge) and the `stack_ref` stacking reference are comparison rows, not model versions. The retired internal codename does not appear here.

## E2_rpe1
frozen gate: PASS (labels-free reproduction of CaliMemory_frozen_knn (cited flat_z 0.761, rel_rms 0.0), CaliMemory_frozen_krr (cited flat_z 0.5006, rel_rms 0.0), CaliReadout_frozen_ridge (cited flat_z 0.6402, rel_rms 0.0))
modules (inner-OOF selected): attn=[1.0, 16.0, 5] (oof 0.863685); kern=[0.5, 0.1] (oof 0.599939); ro=1.0 (oof 0.857642); res=fixed (oof 0.40837)
router: chosen lconst=0.01 ent=0.0 epochs=13 inner-OOF flat_z=0.885627
| row | flat_z | flat_raw |
|---|---|---|
| CaliPert-v8 (router) | 0.8595 | 0.8622 |
| ablation: no router (uniform 1/M) | 0.896 | 0.8862 |
| ablation: beta=0 pipeline | 0.7904 | 0.7891 |
| ablation: constant weights = stack_ref | 0.7798 |  |
vs comparison set (13): point-win 12, significant-win 9 (Holm p<0.05)
relative to stack_ref: v8 0.8595 vs stack_ref 0.7798 (+0.0797) | vs strongest frozen 0.761: +0.0985

## E1_frangieh
frozen gate: PASS (labels-free reproduction of CaliMemory_frozen_knn (cited flat_z 0.0616, rel_rms 0.0), CaliMemory_frozen_krr (cited flat_z 0.0141, rel_rms 2e-06), CaliReadout_frozen_ridge (cited flat_z 0.1028, rel_rms 0.0))
modules (inner-OOF selected): attn=[1.0, 16.0, 5] (oof 0.006792); kern=[4.0, 0.1] (oof 0.003418); ro=1.0 (oof -0.015258); res=fixed (oof -6.2e-05)
router: chosen lconst=0.01 ent=0.01 epochs=34 inner-OOF flat_z=0.03861
| row | flat_z | flat_raw |
|---|---|---|
| CaliPert-v8 (router) | 0.037 | 0.7126 |
| ablation: no router (uniform 1/M) | 0.0516 | 0.7611 |
| ablation: beta=0 pipeline | 0.0442 | 0.714 |
| ablation: constant weights = stack_ref | 0.1 |  |
vs comparison set (10): point-win 5, significant-win 4 (Holm p<0.05)
relative to stack_ref: v8 0.037 vs stack_ref 0.1 (-0.0630) | vs strongest frozen 0.1028: -0.0658
**v8 <= stack_ref: the learnable modules did not beat the stacking reference; NO routing-contribution claim is made (prereg 80 section 4).**

## K562 internal axis
v8 on K562 is a SECONDARY analysis only (trunk has seen inner-val rows -> residual leak). It may not be used to claim superiority over the official CaliPert-v7 numbers 0.3878 / 0.6399 / 0.2880 (zero selection). No K562 v8 claim is made here.

## Naming / frozen-special-case correspondence (mandatory methods-section table)
| module | frozen special case | classic estimator |
|---|---|---|
| CaliMemory (attention readout) | beta=0, classic tau/k | kNN |
| CaliMemory (kernel readout) | gamma=1, lam=1 | kernel ridge (svm_rbf) |
| CaliReadout | h = x | ridge regression |
| CaliResidual | LoRA head mu | CaliCore head |
| CaliRouter | removed | constant weights |

## Disclosure
All numbers reported as-is (wins and losses). If v8 <= stack_ref on any panel, the sentence 'learnable modules did not beat the stacking reference' is used and no routing-contribution claim is made. Per-target paired bootstrap B=2000 seed11 + within-panel Holm; point-win and significant-win cells reported separately.
## Additional disclosure (router contribution)
On BOTH panels the learned CaliRouter is BELOW the constant-weight (no-router) ablation:
E2 router 0.8595 vs no-router 0.8960; E1 router 0.0370 vs no-router 0.0516.
**The learned router did not exceed the constant-weight ablation on either panel; NO
routing-contribution claim is made.** Where v8 beats the stacking reference (E2), the gain
comes from the learnable modules + forward-graph fusion with constant weights, not from routing.
