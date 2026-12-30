# CaliPert — Release Repository

**CaliPert: calibrated perturbation-response predictor** — combining protein language model (PLM) descriptors with pathway features to predict single-cell transcriptional responses to genetic perturbation.

This repository hosts the **intermediate results, preregistration documents, audit trails, negative/unsuccessful rounds, and the Supplementary Material (S1)** of the CaliPert manuscript. Per the authors' disclosure policy, **final model weights, final prediction matrices and the headline main-table truth files are NOT included**; everything here is intermediate evidence — including the rounds that did not pass their gates.

> Manuscript: *CaliPert: Combining Protein Language Model Descriptors with Pathway Features to Predict Single-Cell Transcriptional Responses to Genetic Perturbation* (MDPI Bioengineering, submission).

---

## Repository layout

```
CaliPert-release/
├── README.md                        ← this usage guide
├── intermediate_results/
│   ├── ablation/                    ← full ablation grid: 31 arms (+ per-arm JSONs), F1 multi-seed summary
│   ├── external_rounds/             ← preregistered external fair-win rounds (E1/E2), all baselines × 4 calibers,
│   │                                  v7–v10 round results & verdicts, module/branch selection, inner-CV records,
│   │                                  frozen preregistration documents (71–86 series)
│   ├── interpretability/            ← six-lens interpretability round (routing, programme semantics, sigma
│   │                                  calibration, domain attribution, RA-retrieval biology)
│   ├── mining/                      ← prescribed & AI-driven mining results (A/B series), literature tiering
│   │                                  (CFCC per-claim verdicts: FULL-SUP / HALF-SUP / NOVEL)
│   ├── baselines/                   ← per-baseline result JSONs with commit-sha provenance, execution spec, reports
│   ├── audits/                      ← five-round adversarial audit (leak check, independence, P0 downgrade trail),
│   │                                  ruler matrix (self-check gate disclosed as failing), tie sensitivity
│   ├── data_gate/                   ← dataset-expansion scan log: excluded candidates with per-gate reasons,
│   │                                  candidate metadata, download ledger, acceptance reports
│   └── features_meta/               ← feature/label/preprocessing metadata, gene mappings (symbol→ENSG),
│                                      external target list (2,208 rows)
└── supplementary/
    ├── supplementary.pdf            ← Supplementary Material S1 (compiled)
    └── supplementary.tex            ← S1 source (XeLaTeX; tables S4a–S10)
```

## What is in `intermediate_results/`

| Sub-directory | What you will find | Notable disclosures |
|---|---|---|
| `ablation/` | 31-arm grid, fold-0 exact caliber (flat / sig500 / topk / det per arm) | arms that did not move the metric are listed with expected-vs-observed roles |
| `external_rounds/` | E1 (melanoma Perturb-CITE-seq) and E2 (RPE1 target-level) rounds: 13 methods × 4 calibers; v7/v8/v9/v10 round records | **negative rounds disclosed in full**: v8 router below constant fusion, v9/v10 not winning, K562-forgetting exceedance, learned-gate no-gain, CaliTrust bug & retraction, CaliBranch NEGATIVE verdict |
| `interpretability/` | six-lens verdicts (routing entropy, programme semantics |ρ|≈0.93, sigma ≠ noise floor, PW-domain 60.6% attribution, routed-Q axis, RA retrieval = functional neighbours 27×) | judge-未过 items kept with `a_pass` flags |
| `mining/` | A-series (clusters, co-activation, enrichment) and B-series (blind spots, clue genes, wet-lab priority) mining outputs | literature tiering: FULL-SUP 1 / HALF-SUP 7 / NOVEL 0, with premise corrections |
| `baselines/` | 14+ classical/FLM baselines, per-tool JSONs with git-commit provenance, golden-test PASS trail | — |
| `audits/` | 5-round hostile audit: leakage PASS, external independence (P0 downgrade kept on record), data integrity | self-check gate failing pair disclosed |
| `data_gate/` | dataset-expansion scan: excluded candidates and per-gate reasons, 171GB download route abandoned, acceptance reports | retrieval-expansion negative trail |
| `features_meta/` | MSigDB pathway source metadata, universe (8,563 genes), symbol→ENSG map, external target list | — |

## How to use these files

1. **Start from the manuscript's Supplementary S1** (`supplementary/supplementary.pdf`): tables S5–S10 give
   condensed, human-readable views of the external-round grid (S5), the full ablation grid (S6), the
   failed-gate components (S7), mining/literature tiering (S8), interpretability verdicts (S9) and the
   dataset-exclusion log (S10). Each table names its machine-readable source file.
2. **Machine-readable originals** live in `intermediate_results/` as JSON/Markdown. Example:
   ```python
   import json
   x = json.load(open("intermediate_results/external_rounds/71_external_results.json", encoding="utf-8"))
   print(x["scores"]["E2"]["F"]["CaliPert_fused"]["flat_z"])      # headline-adjacent caliber value
   print(len(x["scores"]["E2"]["T"]["ridge"]["per_target_z"]))    # per-target vector (RPE1)
   ```
3. **Preregistrations** (`71_external_fairwin_prereg.md`, `*_prereg*.md`) were frozen before the rounds they
   govern; compare them with the matching `*_verdict.md` to audit the decisions.
4. **Source data** (public): RPE1 CRISPRi genome-scale screen via scPerturb
   (`ReplogleWeissman2022_rpe1`, Zenodo doi:10.5281/zenodo.13350497); Jurkat Perturb-seq via GEO
   (GSE249595). Pathway prior: MSigDB C5 GO / hallmark. This repository contains derived intermediate
   results only — raw counts stay at their public sources.

## What is intentionally **not** here

- trained model weights (`.pt`) and OOF/prediction matrices (`.npz`);
- the final baseline-comparison main-table truth file and the assembled manuscript figures;
- raw count matrices (available from the public sources above).

## License & citation

Data and documents in this repository are released for review and research-reuse purposes; cite the
manuscript (citation block to be updated upon acceptance). Questions: corresponding author.

---

*Repository prepared 2026-12-30; supplementary compiled from `supplementary/supplementary.tex` (XeLaTeX).*
