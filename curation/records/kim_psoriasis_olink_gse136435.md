---
unique_name: kim_psoriasis_olink_gse136435
name: Kim et al. 2020 psoriasis Phase 3 RCT baseline serum Olink Target 96 treatment response (GSE136435)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 4
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Fixed Delay'
- Tiny Data
- Non-IID (Grouped)
collections:
- BioGAPs
original_source: GOV Website
year: '2020'
collection_period: 2010-2013
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1016/j.jid.2019.09.023
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE136435
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 4: prospective Phase 3 RCT (NCT01241591) baseline serum Olink Target 96 (Inflammation + CVD panels, 183 proteins + baseline age/sex/PASI/arm) predicting Week-12 PASI75 clinical response in 267 moderate-to-severe psoriasis patients (179 responders / 88 non-responders), with zero global z-scoring and balanced 6-plate assay grouping.
- Source: Tomalin / Kim et al., "Early quantification of systemic inflammatory proteins predicts long-term treatment response to tofacitinib and etanercept", *Journal of Investigative Dermatology* 140(5):1026-1034 (2020, DOI 10.1016/j.jid.2019.09.023); NCBI GEO `GSE136435` (Phase 3 NCT01241591 randomized trial). BioGAPs `PR1_GSE136435_PSORIASIS_OLINK` as audited: 267 unique Day-1 pre-treatment patients × 198 cols (183 Olink Target 96 NPX proteins + `clin_age`, `clin_sex`, `clin_pasi_baseline`, `meta_treatment_arm`, plate IDs). Target `pasi75_week12_response`: 179 responders (`1`, 67.0%), 88 non-responders (`0`, 33.0%), 0% missing; passes `BIO-TP5` Tier 1 (`N=267 >= 40, N_min=88 >= 15`).
- Use case: a dermatologist initiating systemic psoriasis therapy (tofacitinib vs etanercept) predicting Week-12 PASI75 attainment from Day-1 baseline serum proteins and clinical PASI score to select targeted therapy; fit direct (prospective randomized trial baseline -> Week-12 clinical endpoint; USE-1). Collection: randomized clinical trial patients with Day-1 baseline blood draw and fixed Week-12 outcome, no per-patient enrollment date released (`Samples: Over Time`, `Time: Lost`, `Target: Fixed Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup` on `batch_id`, 6 Olink assay plates `Plate1..Plate6`, 43–46 patients/plate, 11–19 non-responders & 25–34 responders per plate; balanced `chi2_p=0.254`) because deploying a proteomic assay to a new clinical lab/plate meets unseen assay plates (`[CLI.meets]` another site/lab, `[PLACE.several]` yes, passes enough-groups check); open: none.
- Siblings and duplicates: `gse198520_ra_antitnf_response`, `strap_ra_biologic_response`, `wegeners_granulomatosis_remission_proteomics` (different autoimmune diseases and cohorts, PROV-7). External collections: BioGAPs (`PR1_GSE136435_PSORIASIS_OLINK`), NCBI GEO.
- Better data: none found for open-access RCT baseline Olink biologic/JAK-inhibitor response in psoriasis (checked GEO, ArrayExpress, ImmPort).
- Papers and pages: Tomalin et al. 2020 *J Invest Dermatol* (primary ML biomarker prediction paper evaluating baseline and Week-4 Olink panels for Week-12 PASI75).
- Metric: paper reports AUROC (and accuracy/sensitivity/specificity at exploratory cutoffs) for predicting Week-12 PASI75 response (`MET-1`, `MET-5`, `MET-6`), so `roc_auc` (fallback/source); inputs none.
- Risks for /add-dataset: (1) drop plate metadata columns `batch_id`, `meta_plate_inf`, `meta_plate_cvd` from `X` (`LEAK-33`); (2) keep `meta_treatment_arm` (`Tofacitinib` 138 / `Etanercept` 129, balanced `p=0.798`) as a legitimate known-at-baseline treatment assignment feature; (3) preserve natural 5.60% protein missingness without imputation (`CLEAN-22`: 23 patients lack CVD panel and 7 lack INF panel, causing Plate 6 to have 14.7% NaN vs 2.2%–5.7% on Plates 1–5; verify no class-conditional missingness artifact — measured 7.37% NaN in non-responders vs 4.73% in responders); (4) zero global z-score leak verified (`frac_z_like=0.0`, median NPX mean 4.99, std 0.88). Open public GEO download.
- Priority: gap 0, use case + (prospective RCT treatment-response decision), source + (Phase 3 RCT on GEO + *JID* paper), shape + (267 patients, 88 minority, 6 balanced plates, zero z-score leak), risk 0 (clean baseline structure).

## Review

**Outcome:** added; recommended `No` (Unpredictable). Day-1 baseline serum Olink proteins show no predictive signal for Week-12 PASI75 when the two randomized drug arms are pooled; recommended not to ship.

**Main points:** Retire as unpredictable under zero baseline signal, or keep pooled/single-arm?

**Record judgment:** valid source, unpredictable baseline task. Official task probe flags `no_signal` and `unstable` (LightGBM AUROC 0.506, beats dummy on 43% of splits; cross-plate group probe 0.434-0.488).

**Issues for the curator:**

1. **Retire the Day-1 baseline psoriasis task as unpredictable?**

   * **Problem:**
     - Official task probes flag no predictive signal above chance on the pooled Day-1 cohort across all model families[^1].
     - Baseline protein associations are negatively correlated between the Tofacitinib JAK-inhibitor and Etanercept anti-TNF arms (r = -0.276), cancelling pooled signal.
     - The original study predicted Week-12 response primarily from Week-4 on-treatment protein changes rather than Day-1 baseline alone[^2].
   * **Experiments:**

     | Evaluation slice | Split | Model | Mean ROC AUC | Shuffled / Note |
     |---|---|---|---|---|
     | Pooled Day-1 (N=267) | Plate-grouped 3-fold (official) | LightGBM (best) | 0.506 | beats dummy 43%; flags `no_signal`, `unstable` |
     | Pooled Day-1 (N=267) | Stratified 10x3-fold | L2 Logistic (C=0.01) | 0.505 | shuffled 0.510 |
     | Tofacitinib arm only (n=138) | Plate-grouped 3-fold | L2 (C=0.1) / RF | 0.563 / 0.471 | weak linear only; RF below chance |
     | Etanercept arm only (n=129) | Stratified 10x3-fold | L2 Logistic (C=0.01) | 0.507 | shuffled 0.488 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Retire as `No` (`Unpredictable`) | excludes the unlearnable baseline task from the benchmark | avoids grading models on noise; matches negative-signal policy | drops a prospective Phase 3 trial dataset |
     | B | Keep pooled Day-1 cohort (implemented) | ships N=267 across 6 plates as defined | preserves prospective RCT structure | every model family scores near 0.50 random noise |
     | C | Restrict to Tofacitinib arm (`n=138`) | drops Etanercept arm to remove opposing drug effects | raises random-CV L2 to 0.598 | plate-grouped RF still drops to 0.471 and N falls to 138 |

   * **Recommendation:** A. **Decision:** A, B, or C?

   [^1]: **TP-1** and **TP-2** (Must): a benchmark task must carry genuine learnable signal above dummy and shuffled controls.
   [^2]: **LEAK-10** (Must): Week-4 on-treatment measurements cannot be added to a Day-1 pre-treatment benchmark.

## Reference

@article{tomalin2020psoriasis,
  title={Early quantification of systemic inflammatory proteins predicts long-term treatment response to tofacitinib and etanercept},
  author={Tomalin, Lewis E and Kim, Jaehwan and Correa da Rosa, Joel and Lee, Juhee and Fitz, Lorna J and Berstein, Gabriel and Valdez, Hernan and Wolk, Robert and Krueger, James G and Suarez-Farinas, Mayte},
  journal={Journal of Investigative Dermatology},
  volume={140},
  number={5},
  pages={1026--1034},
  year={2020},
  doi={10.1016/j.jid.2019.09.023}
}
