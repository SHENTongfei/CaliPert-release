# 79 · stack_ref round verdict (CaliPert-v7 CLEAN protocol, one-shot test-row evaluation)

> Naming (81 standard, binding): the model has one name, **CaliPert**. This round's fitted-weight row is **`stack_ref`** (the stacking reference: frozen classical estimators + constant fitted weights) - it is **not** a CaliPert version. The fixed 0.5/0.5 row is **CaliPert-v7**. The retired internal codename does not appear in this document.

## 0. Protocol recap (frozen, prereg 79)
- inner OOF: E2 1108 adaptation rows / 4 target-group folds (seed11); E1 76 adaptation rows / 4 target folds (57/19); 7 branches (B1 CaliCore full chain; B2..B7 closed-form / RF-OOB / GPU-enet).
- weights: deterministic greedy-40 (with replacement, from best single branch) + 0.02x2 simplex coordinate refine; main objective flat_z (prior-specified), pareto objective flat_raw. Test rows never involved in weights.
- test rows scored ONCE: E2 1198 rows; E1 ho76 (76 rows x 8331 panel). Branch test-row predictions = full-adaptation-row re-solves (labels-free).
- statistics: per-target paired bootstrap B=2000 seed11 + within-panel Holm; point-win and significant-win cells reported separately.

## 1. Triple decomposition (frozen disclosure)
| panel | best single branch | CaliPert-v7 (0.5/0.5) | stack_ref |
|---|---|---|---|
| E2_rpe1 | CaliMemory (0.761) | 0.5549 (raw 0.754) | 0.7798 (raw 0.7818) |
| E1_frangieh | CaliLinear (0.0999) | 0.0072 (raw 0.2859) | 0.1 (raw 0.7477) |

## 2. E2_rpe1: stack_ref vs the comparison set
comparison set (13): ridge, svm_rbf, knn, lr, elasticnet, rf, xgboost, lightgbm, mlp, gcn, ridge_Tarm, svm_rbf_Tarm, knn_Tarm
| method | flat_z | flat_raw | pt vs stack_ref | holm_p (stack_ref vs m) | cell type |
|---|---|---|---|---|---|
| ridge | 0.6402 | 0.5434 | + | 0.279 | point |
| svm_rbf | 0.5006 | 0.5458 | + | 0.0065 | sig |
| knn | 0.761 | 0.7597 | + | 0.51 | point |
| lr | 0.4371 | 0.3816 | + | 0.0065 | sig |
| elasticnet | 0.5308 | 0.5111 | + | 0.0065 | sig |
| rf | 0.7548 | 0.7511 | + | 0.0065 | sig |
| xgboost | -0.0208 | 0.4271 | + | 0.0065 | sig |
| lightgbm | -0.0212 | 0.4266 | + | 0.0065 | sig |
| mlp | 0.69 | 0.8615 | + | 0.0065 | sig |
| gcn | 0.3721 | 0.5851 | + | 0.0065 | sig |
| ridge_Tarm | 0.6347 | 0.5303 | + | 0.7 | point |
| svm_rbf_Tarm | 0.528 | 0.5631 | + | 0.0065 | sig |
| knn_Tarm | 0.9016 | 0.9033 | - | 0.0065 | loss |

point-win cells: **12/13** ; significant-win cells (point win AND Holm p<0.05): **9/13**.
other model rows (point-win / significant-win vs the same set): best_single_branch: 11/13 pt, 9/13 sig; CaliPert-v7: 7/13 pt, 7/13 sig

ceiling disclosure: 0.5*CaliKernel + 0.5*rf (raw units, post-hoc optimum scanned on the test rows) ->
flat_z=0.6905 with this round's single-fit RF (oob_score=True, n_jobs=4); with the E-round warm-start RF
(32 trees chunked, n_jobs=8) the same mix reproduces the prereg reference 0.7802 exactly.
**test-row ceiling, optimistic (selection bias; NOT a result). The RF recipe difference (chunked warm_start
RNG continuation vs single fit) fully explains the 0.6905 vs 0.7802 gap.**

## 2. E1_frangieh: stack_ref vs the comparison set
comparison set (10): ridge, svm_rbf, knn, lr, elasticnet, rf, xgboost, lightgbm, mlp, gcn
| method | flat_z | flat_raw | pt vs stack_ref | holm_p (stack_ref vs m) | cell type |
|---|---|---|---|---|---|
| ridge | 0.1028 | 0.783 | - | 0.005 | loss |
| svm_rbf | 0.0141 | 0.5465 | + | 0.005 | sig |
| knn | 0.0616 | 0.7779 | + | 0.005 | sig |
| lr | 0.0999 | 0.7476 | + | 0.03 | sig |
| elasticnet | 0.0133 | 0.7871 | + | 0.005 | sig |
| rf | 0.0418 | 0.7769 | + | 0.005 | sig |
| xgboost | -0.0017 | 0.7862 | + | 0.005 | sig |
| lightgbm | -0.0019 | 0.7867 | + | 0.005 | sig |
| mlp | 0.0906 | 0.7713 | + | 0.124 | point |
| gcn | -0.0022 | 0.6917 | + | 0.005 | sig |

point-win cells: **9/10** ; significant-win cells (point win AND Holm p<0.05): **8/10**.
other model rows (point-win / significant-win vs the same set): best_single_branch: 8/10 pt, 7/10 sig; CaliPert-v7: 3/10 pt, 3/10 sig

ceiling disclosure: 0.6*ridge + 0.3*lr + 0.1*kern (E-round E1 F-arm preds, post-hoc optimum on the test rows) -> flat_z=0.1057 (prereg reference 0.1057); **test-row ceiling, optimistic (selection bias; NOT a result)**.

## 3. K562 internal axis
K562 panel-fit stack_ref is secondary analysis only (residual leak via outer-OOF stitching); no internal-axis advantage is claimed over the official numbers

## 4. Weight shift (nominal -> effective share, stack_ref flat_z weights)
**E2_rpe1**: nominal CaliKernel=0.640, CaliRidge=0.020, CaliMemory=0.200, CaliForest=0.140 | effective share CaliKernel=0.333, CaliRidge=0.026, CaliMemory=0.452, CaliForest=0.189 | score (0.7979,0.7994) | trajectory: ["CaliMemory", "CaliKernel", "CaliForest", "CaliKernel", "CaliKernel", "none", "none", "none"] ...

**E1_frangieh**: nominal CaliKernel=0.020, CaliLinear=0.980 | effective share CaliKernel=0.002, CaliLinear=0.998 | score (0.0572,0.7730) | trajectory: ["CaliLinear", "none", "none", "none", "none", "none", "none", "none"] ...

## 5. Reliability drift check (prereg 4: report, do not refit)
- E2_rpe1: stack_ref 0.7798 vs best single 0.761 -> stack_ref >= best single branch; no drift
- E1_frangieh: stack_ref 0.1 vs best single 0.0999 -> stack_ref >= best single branch; no drift

## 6. Criterion verdict (frozen, prereg 4)
- **E2_rpe1 vs all 13 methods**: point-win 12/13; significant-win 9/13 (Holm p<0.05). FAIL as frozen criterion: 1 cell without a point-estimate win. Detail: the lost cell is knn_Tarm (transduction T-arm kNN, 0.9016; row-method baseline that pools 2306 rows into its library). Non-significant point-win cells: ridge (Holm p=0.279), knn (p=0.51), ridge_Tarm (p=0.70).
- **E1_frangieh vs all 10 baselines**: point-win 9/10; significant-win 8/10 (Holm p<0.05). FAIL as frozen criterion: 1 cell without a point-estimate win. Detail: the lost cell is ridge (0.1028 vs 0.1000, gap 0.0028, Holm p=0.005 - significant IN THE LOST DIRECTION); mlp is a point-win but not significant (p=0.124). E1 differences are ~0.003 at n=76 targets, as the prereg anticipated.
- Honest note: the frozen all-cells criterion is NOT met on either panel; the reported model row (stack_ref) wins most cells on point estimate and most on significance, and the losses are reported as-is. No criterion relaxation, no refit.

## 7. Limitations
1. B1 CaliCore inner scores are mildly optimistic: its (lr 1e-3, 100 ep) recipe was selected in the E round by inner CV on these SAME folds (mu-only criterion); noted in j_inner jsons.
2. K562 internal axis: official CaliPert-v7 numbers stand (zero selection); panel-fit stack_ref on K562 would require 15 full re-trains and is secondary-only with the outer-OOF-stitching leak; no internal-axis advantage is claimed.
3. Double identity: B2..B7 are the classical estimators under fixed configuration; every comparison is ensemble-vs-member. The stack_ref row is a stacking reference, **not the proposed model**.
4. E1 panel: 76 adaptation / 76 test rows; per-target differences ~0.003; the frozen criterion expects honest non-significance there.
