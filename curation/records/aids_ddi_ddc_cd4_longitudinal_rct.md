---
unique_name: aids_ddi_ddc_cd4_longitudinal_rct
name: CPCRA 002 HIV ddI vs ddC Longitudinal CD4 Clinical Trial (CRAN JM::aids; BioGAPs CL2_AIDS_CD4_LONGITUDINAL)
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
- 'Time: Within Entity'
- 'Target: Fixed Delay'
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '1996'
collection_period: 1990-1992
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1056/NEJM199403103301001
- https://doi.org/10.1097/00042560-199604150-00004
- https://cran.r-project.org/package=JM
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: historic 1990-1992 CPCRA 002 HIV RCT comparing didanosine (ddI) vs zalcitabine (ddC) with repeated CD4 counts (403 survivors at a 6-month landmark from CRAN `JM::aids`); obsolete nucleoside monotherapy (`Outdated`), small cohort (`Tiny Data`, though clearing `BIO-TP5` with 84 minority events / 28 per fold), and BioGAPs' primary 12-month post-landmark mortality target suffers 55.33% early censoring (`BIO-CENS`), requiring re-targeting to 6-month post-landmark mortality (`mort_6m_post_lm`, 0.25% censoring, N=402) for non-IPCW binary classification.
- Source: Abrams, Goldman, Launer et al. (Terry Beirn Community Programs for Clinical Research on AIDS, CPCRA 002), NEJM 330:657-662 (1994, doi 10.1056/NEJM199403103301001); Goldman et al., JAIDS 11(5):473-482 (1996, doi 10.1097/00042560-199604150-00004); redistributed as `aids` / `aids.id` in R package `JM` (Rizopoulos 2010, J Stat Softw 35(9), GPL-2/3). As published: 467 HIV-infected patients with advanced disease (failed or intolerant to zidovudine) randomized 1990-1992 to ddI vs ddC, with CD4 counts measured at baseline and months 2, 6, 12, 18 and survival follow-up. As materialized in BioGAPs `CL2_AIDS_CD4_LONGITUDINAL` (`403 x 39` parquet): 403 patients alive at the 6.0-month landmark with baseline covariates (`treatment_arm`, `gender`, `prev_oi`, `azt_status`) and 0-6m CD4 trajectory summaries.
- Use case: at month 6 of salvage therapy, an HIV clinician uses the patient's baseline status and 6-month CD4 trajectory to estimate short-term mortality risk; fit approximate and `Outdated` (1990s ddI/ddC monotherapy predates modern combination ART and viral-load monitoring; source trial compared treatment efficacy and joint-model methodology, not risk prediction). Collection: `Samples: Over Time` (1990-1992 multicenter RCT), calendar dates stripped (`Time: Lost`), repeated CD4 visits up to month 6 summarized per patient (`Time: Within Entity`), fixed post-landmark horizon (`Target: Fixed Delay`), 1 row per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) because no calendar date or clinic identifier ships (`CLI.dated` no, `PLACE.several` no); open: check `patient_id` order (`SPLIT-22`).
- Siblings and duplicates: `aids_clinical_trials_group_175` (`TBD -> 2nd Tier`, priority 2; ACTG 175 is a separate NIAID trial of earlier-stage HIV patients with CD4 200-500, distinct cohort); `australian_aids_survival` (different cohort). External collections: CRAN `JM`, BioGAPs (`CL2_AIDS_CD4_LONGITUDINAL`).
- Better data: `aids_clinical_trials_group_175` (2,139 patients, 1,939 uncensored at 2yr) is 5x larger for 1990s HIV RCT prognosis; modern HIV registries (CNICS, IeDEA) are restricted-access.
- Papers and pages: Abrams et al. NEJM 1994; Goldman et al. JAIDS 1996; Rizopoulos JSS 2010 (`JM` package); BioGAPs `CL2_AIDS_CD4_LONGITUDINAL` parquet audit (2026-12-29).
- Metric: none set for fixed-horizon binary prediction (trial compared survival hazard ratios; `JM` benchmarks joint longitudinal-survival models); fallback `roc_auc` (`MET-1`, `MET-8`); inputs none.
- Risks for /add-dataset: (1) CRITICAL CENSORING WRINKLE (`BIO-CENS`, `LEAK-23`): BioGAPs primary `mort_12m_post_lm` is 55.33% early-censored (`223/403` `<NA>`, because max `os_time_from_lm` is 15.4m), leaving only 180 complete cases with severely distorted 67.8% mortality (122/180); secondary `mort_6m_post_lm` has ONLY 1 censored row (0.25% `<NA>`, N=402, 84 deaths = 20.9%) and MUST be used if built as a non-IPCW binary task (full survival/IPCW framing noted); (2) exact redundant feature pairs (`cd4_sqrt_*` vs `cd4_count_*`, `treatment_arm`/`drug_ddi`, `gender`/`sex_female`, `prev_oi`/`prev_aids`, `azt_status`/`azt_failure`); (3) constant `landmark_months=6.0`, `cohort`; (4) strip `os_time_from_lm`, `os_event`, `censoring_status_*`, `target_cd4_*_12m`, `patient_id`, `cohort` (`LEAK-10`); (5) small N (`N=402`, 84 deaths = ~28/fold, ~14 non-redundant features; clears `BIO-TP5` `N_min >= 15` floor).
- Priority: gap 0 (medical & healthcare and binary not thin), use case 0 (1990s drug trial, no modern clinical prediction decision), source + (NEJM 1994 / Goldman 1996 / CRAN `JM`), shape 0 (402 patients, ~14 non-redundant features, mostly one biomarker CD4), risk - (55.3% censoring on primary 12m target, `Outdated`, `Tiny Data`).

## Review

**Outcome:** added. CPCRA 002 ddI vs ddC longitudinal CD4 trial (`402` 6-month survivors, `84` deaths = `20.9%`, `17` trajectory features, linear ROC AUC `0.746` vs single CD4 feature `0.630`, zero probe flags); the AI recommends Tier 2.

**Main points:** Confirm the 6-month post-landmark horizon (`0.25%` censored) over the 12-month horizon (`55.3%` censored) and Tier 2 placement (`Outdated` 1990s regimens).

**Record judgment:** valid. Clean landmark longitudinal trajectory benchmark with strong `+0.116` ROC AUC multi-feature gain over any single CD4 summary.

**Issues for the curator:**

1. **Keep the 6-month post-landmark mortality horizon (`mort_6m_post_lm`) rather than 12 months?**

   * **Problem:**
     - The 12-month post-landmark mortality column is `55.3%` censored (`223` of `403` patients), whereas the 6-month post-landmark horizon has only `1` censored row (`0.25%`, `N = 402`, `84` deaths = `20.9%`)[^1].
     - Linear models score ROC AUC `0.746` against `0.630` for the best single CD4 feature, with zero probe flags.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | 6-month post-landmark mortality (implemented) | drops 1 censored row (0.25%), retains 402 patients | virtually zero censoring bias; strong signal (`0.746`) | shorter horizon than 12 months; outdated 1990s regimens |
     | B | 12-month post-landmark mortality | drops 55.3% of cohort (`N = 180`) | longer horizon | unacceptable censoring selection bias and tiny N |

   * **Recommendation:** A, placed in Tier 2 with `Outdated` marker. **Decision:** A or B?

   [^1]: **LEAK-24** (Must) and **USE-5** (Should): choosing a well-observed landmark horizon avoids discarding over half the cohort to administrative censoring.

## Reference

@article{abrams1994comparative,
  title={A comparative trial of didanosine or zalcitabine after treatment with zidovudine in patients with human immunodeficiency virus infection},
  author={Abrams, Donald I and Goldman, Anne I and Launer, Cynthia and Korvick, Joyce A and Neaton, James D and Crane, Lawrence R and Grodesky, Michael and Wakefield, Steven and Muth, Katherine and Kornegay, Sandra and others},
  journal={New England Journal of Medicine},
  volume={330},
  number={10},
  pages={657--662},
  year={1994},
  doi={10.1056/NEJM199403103301001}
}
@article{goldman1996comparison,
  title={Response of CD4 lymphocytes and clinical consequences of treatment using ddI or ddC in patients with advanced HIV infection},
  author={Goldman, Anne I and Carlin, Bradley P and Crane, Lawrence R and Launer, Cynthia and Korvick, Joyce A and Deyton, Lawrence and Abrams, Donald I},
  journal={Journal of Acquired Immune Deficiency Syndromes and Human Retrovirology},
  volume={11},
  number={5},
  pages={473--482},
  year={1996},
  doi={10.1097/00042560-199604150-00004}
}
