---
unique_name: gbsg2_breast_cancer_rct
name: German Breast Cancer Study Group 2 (GBSG2) Primary Breast Cancer Trial (CRAN survival::gbsg; BioGAPs CL2_GBSG2_TRIAL)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Outdated
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Fixed Delay'
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '1994'
collection_period: 1984-1989
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1200/JCO.1994.12.10.2086
- https://doi.org/10.1186/1471-2288-13-33
- https://cran.r-project.org/package=survival
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: the classic German Breast Cancer Study Group 2 (GBSG2) trial of 686 node-positive primary breast cancer patients (1984-1989, CRAN `survival::gbsg` / `TH.data::GBSG2`), standard external validation partner of `rotterdam_breast_cancer`; well-documented and real, but small (406 complete cases at 5 years), narrow (8 baseline features), `Outdated` (1980s therapy), and suffers 40.82% early censoring at the 5-year horizon (`BIO-CENS`).
- Source: Schumacher, Bastert, Bojar et al., "Randomized 2 x 2 trial evaluating hormonal treatment and the duration of chemotherapy in node-positive breast cancer patients", J Clin Oncol 12(10):2086-2093 (1994, doi 10.1200/JCO.1994.12.10.2086); prognostic benchmark pairing in Royston & Altman, BMC Med Res Methodol 13:33 (2013); public data in R `survival::gbsg` and `TH.data::GBSG2` (LGPL/GPL). As published: 686 node-positive primary breast cancer patients with complete baseline covariates (`age`, `meno`, `tumor_size_mm`, `grade`, `nodes`, `pgr`, `er`, `hormon`) and recurrence-free survival (`rfstime`, `status`, 299 events). As materialized in BioGAPs `CL2_GBSG2_TRIAL` (`686 x 15` parquet): adds `size_bin` (coarsening of `tumor_size_mm`) and fixed-horizon `rfs_5yr` (285 events, 121 event-free >=5yr, 280 early-censored `<NA>` = 40.82%).
- Use case: after primary surgery for node-positive breast cancer, an oncologist estimates recurrence-free survival risk from pathology and receptor status to guide adjuvant therapy; fit approximate (`Outdated` 1984-1989 CMF/tamoxifen era before HER2 testing, taxanes, and aromatase inhibitors; `hormon` is an allocated post-surgery therapy, `USE-4`). Collection: `Samples: Over Time` (1984-1989 German multicenter trial), enrollment dates and center IDs omitted (`Time: Lost`), fixed 5-year RFS horizon (`Target: Fixed Delay`), 1 row per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) because no recruitment date or center ID ships (`CLI.dated` no, `PLACE.several` no); open: check `patient_id` order (`SPLIT-22`).
- Siblings and duplicates: `rotterdam_breast_cancer` (`TBD -> Yes`, priority 2; 2,982 patients, same clinical features & external validation partner in Royston & Altman 2013, distinct cohort); `metabric_breast_cancer_clinical` (1,980 patients) and `scan_b_breast_cancer_gse96058` (3,273 patients) are larger breast cancer cohorts. External collections: SurvSet, `scikit-survival`, `pycox`, BioGAPs (`CL2_GBSG2_TRIAL`).
- Better data: `rotterdam_breast_cancer` (2,982 patients, only 4.23% 5-year censoring, dated `surgery_year` 1978-1993) and `scan_b_breast_cancer_gse96058` (3,273 modern 2010-2015 patients) hold the same primary breast cancer prognosis task at 4-5x scale with far less censoring.
- Papers and pages: Schumacher et al. JCO 1994; Sauerbrei & Royston 1999 (JRSS-A 162:71-94); Royston & Altman 2013; CRAN `survival::gbsg` help page; BioGAPs parquet audit (2026-12-29).
- Metric: survival papers report Harrell's C-index, D-statistic, and calibration; none fixed for a binary horizon, so fallback `roc_auc` (`MET-1`, `MET-5`, `MET-8`); inputs none.
- Risks for /add-dataset: (1) SEVERE CENSORING BIAS (`BIO-CENS`, `LEAK-23`): 280/686 (40.82%) patients are censored before 5 years (`rfs_5yr` `<NA>`), shrinking N to 406 and inflating complete-case failure rate to 70.20% (285/406) vs ~49% Kaplan-Meier 5-year failure rate without IPCW (a shorter 3-year horizon or full time-to-event IPCW evaluation avoids this distortion — note in Stage 2 `## Review`); (2) redundant `size_bin` coarsens `tumor_size_mm`; (3) `hormon` is adjuvant therapy (`USE-4` framing call); (4) strip `event_time`, `event_indicator`, `censoring_status_rfs_5yr`, `patient_id`, `cohort` (`LEAK-10`).
- Priority: gap 0 (medical & healthcare and binary not thin), use case 0 (source is a 2x2 therapy trial, prognosis framing is secondary as in `rotterdam_breast_cancer`), source + (JCO 1994 + Royston & Altman 2013 + CRAN `survival`), shape 0 (only 406 uncensored rows at 5y and 8 features), risk - (40.8% 5-year censoring bias without IPCW, `Outdated`, much larger `rotterdam_breast_cancer` exists).

## Review

**Outcome:** added. German Breast Cancer Study Group 2 RCT (`623` patients on 2-year RFS after dropping `9.18%` early censored, `8` features, linear ROC AUC `0.722` vs single feature `0.640`, zero probe flags); the AI recommends shipping it.

**Main points:** Confirm the 2-year recurrence-free survival horizon (`9.18%` censored) over the 5-year horizon (`40.8%` censored).

**Record judgment:** valid. Classic oncology benchmark with clean multi-feature lift (`+0.082` ROC AUC over single feature) and zero probe flags.

**Issues for the curator:**

1. **Keep the 2-year fixed horizon (`rfs_2yr`, `9.18%` censored) rather than 5-year RFS (`40.8%` censored)?**

   * **Problem:**
     - The raw 5-year RFS target loses `280` of `686` patients (`40.8%`) to early censoring, whereas the 2-year horizon drops only `63` patients (`9.18%`, `N = 623`)[^1].
     - Linear models achieve ROC AUC `0.722` (random forest `0.703`, single feature `0.640`) across 30 repeats with zero probe flags.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | 2-year RFS horizon (implemented) | keeps 623 patients with 9.18% early-censored dropped | under 10% censoring ceiling; preserves cohort power | shorter horizon than 5-year Rotterdam sibling |
     | B | 5-year RFS horizon | drops 40.8% of trial cohort (`N = 406`) | matches 5-year oncology convention | severe complete-case censoring selection bias |

   * **Recommendation:** A, keeping censoring below `10%` until native IPCW survival is supported. **Decision:** A or B?

   [^1]: **USE-5** (Should) and **LEAK-24** (Must): complete-case fixed-horizon binary projections should avoid heavy censoring selection bias.

## Reference

@article{schumacher1994randomized,
  title={Randomized 2 x 2 trial evaluating hormonal treatment and the duration of chemotherapy in node-positive breast cancer patients. German Breast Cancer Study Group},
  author={Schumacher, M and Bastert, G and Bojar, H and H{\"u}bner, K and Olschewski, M and Sauerbrei, W and Schmoor, C and Beyerle, C and Neumann, R L and Rauschecker, H F},
  journal={Journal of Clinical Oncology},
  volume={12},
  number={10},
  pages={2086--2093},
  year={1994},
  doi={10.1200/JCO.1994.12.10.2086}
}
