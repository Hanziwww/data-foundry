---
unique_name: prothro_cirrhosis_prednisone_rct
name: Copenhagen Study Group for Liver Diseases (CSL-1) Cirrhosis Prednisone Trial Longitudinal Prothrombin Landmark (CRAN JM::prothro; BioGAPs CL2_PROTHRO_CIRRHOSIS_LONGITUDINAL)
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
year: '1993'
collection_period: 1962-1974
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1007/978-1-4612-4348-9
- https://doi.org/10.1016/0016-5085(85)90328-2
- https://cran.r-project.org/package=JM
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: historic 1962-1974 Copenhagen Study Group (CSL-1) prednisone vs placebo RCT in liver cirrhosis framed at a 0.5-year landmark (395 survivors; 350 uncensored at 2yr post-landmark, 102 deaths = 29.14%, from CRAN `JM::prothro`); real RCT, but 1960s treatment era (`Outdated`), small cohort (`Tiny Data`, though clearing `BIO-TP5` with 102 minority events / 34 per fold), and almost single-biomarker (only treatment arm + longitudinal summaries of prothrombin index, posing a `TP-4` single-feature triviality risk).
- Source: Copenhagen Study Group for Liver Diseases (CSL-1), Christensen et al., Gastroenterology 89(5):1084-1091 (1985, doi 10.1016/0016-5085(85)90328-2); statistical survival dataset published in Andersen, Borgan, Gill & Keiding, "Statistical Models Based on Counting Processes" (Springer, 1993, doi 10.1007/978-1-4612-4348-9); redistributed as `prothro` in CRAN `JM` (Rizopoulos 2010, GPL-2/3). As published: 488 biopsy-proven cirrhosis patients randomized 1962-1974 to prednisone vs placebo with repeated prothrombin index measurements (0-13 yr) and survival follow-up. As materialized in BioGAPs `CL2_PROTHRO_CIRRHOSIS_LONGITUDINAL` (`395 x 27` parquet): 395 patients alive at the 0.5-year landmark with treatment arm + 12 summary stats of prothrombin up to 0.5 yr; primary target `mort_2yr_post_lm` (350 observed [102 deaths = 29.14%], 45 early-censored `<NA>` = 11.39%).
- Use case: at 6 months into cirrhosis follow-up, a hepatologist estimates 2-year mortality from the patient's prothrombin trajectory and treatment; fit approximate and `Outdated` (1962-1974 non-selective prednisone era; modern cirrhosis prognosis uses MELD-Na / Child-Pugh labs absent here). Collection: `Samples: Over Time` (1962-1974), calendar dates removed (`Time: Lost`), longitudinal lab measurements within 0.5 yr (`Time: Within Entity`), fixed 2-year post-landmark target (`Target: Fixed Delay`), 1 row per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) because no calendar date or hospital ID ships (`CLI.dated` no, `PLACE.several` no); open: check `patient_id` order (`SPLIT-22`).
- Siblings and duplicates: `cirrhosis_patient_survival_prediction` (`Yes`, Mayo PBC cohort — distinct disease & trial); `pbcseq` (Mayo PBC longitudinal — distinct trial); `halt_c_hcv_cirrhosis_labs` (distinct US HCV cohort). External collections: CRAN `JM`, BioGAPs (`CL2_PROTHRO_CIRRHOSIS_LONGITUDINAL`).
- Better data: `cirrhosis_patient_survival_prediction` (shipped in v0.2, 18 rich clinical/lab features) and `optn_liver_waitlist_90day_mortality` / `halt_c_hcv_cirrhosis_labs` hold multi-biomarker liver prognosis tasks.
- Papers and pages: Christensen et al. 1985; Andersen et al. 1993; Rizopoulos JSS 2010 (`JM`); BioGAPs parquet audit (2026-12-29).
- Metric: none fixed for binary 2-year classification (source is a counting-process / joint survival benchmark); fallback `roc_auc` (`MET-1`, `MET-8`); inputs none.
- Risks for /add-dataset: (1) CONFIRMED BIOGAPS DUPLICATE-COLUMN BUG (`CLEAN-5`): `last_visit_time_lm == visit_span_lm` on 395/395 rows — drop `visit_span_lm` and log for BioGAPs back-port; (2) redundant `treat_prednisone` vs `treatment_arm`; constant `landmark_years=0.5`, `cohort`; (3) strip `os_time_from_lm`, `os_event`, `censoring_status_2yr_post_lm`, and all 5 future `target_pro_*_post_lm` targets (`LEAK-10`); (4) 45/395 (11.39%) early-censored `<NA>` rows dropped under `BIO-CENS` / `CLEAN-15` (full survival/IPCW framing noted); (5) `TP-4` triviality risk: all clinical features derive from ONE single lab (prothrombin) — test whether `pro_last_lm` alone matches ML models in Stage 2!
- Priority: gap 0 (medical & healthcare and binary not thin), use case 0 (1960s trial, single biomarker), source + (Andersen et al. 1993 / CRAN `JM`), shape 0 (350 uncensored rows, 1 biomarker + treatment), risk - (`TP-4` single-biomarker triviality risk, `Outdated`, `Tiny Data`, 11.4% censoring, duplicate column).

## Review

**Outcome:** added. Copenhagen prednisone cirrhosis 0.5-year (6-month) landmark trial (`350` patients after dropping `45 / 395` = `11.4%` early censored, `102` deaths = `29.1%`, `13` prothrombin trajectory features, random forest ROC AUC `0.599`, zero probe flags); the AI recommends Tier 2.

**Main points:** Weigh keeping this small, modest-signal 6-month landmark prothrombin cohort (`N = 350`, `11.4%` early censored dropped, ROC AUC `0.599`) in Tier 2.

**Record judgment:** valid. Exact duplicate `visit_span_lm` (identical to `last_visit_time_lm` on all `395` rows), constant `landmark_years` (`0.5`), and all five future post-landmark prothrombin targets are stripped; random forest beats dummy on `97%` of splits, though signal over single prothrombin minimum (`0.582`) is modest.

**Issues for the curator:**

1. **Keep this modest-signal small landmark table (`N = 350`, `11.4%` censored dropped, ROC AUC `0.599`) in Tier 2?**

   * **Problem:**
     - Although zero task or leak probe flags fire and random forest beats the dummy baseline on `97%` of 30 splits (`+0.099` ROC AUC, SE `0.011`), overall discrimination is modest (`0.599` vs `0.582` for `pro_min_lm` alone)[^1].
     - The cohort has only one repeatedly measured biomarker (prothrombin index) across `350` uncensored 0.5-year survivors (`102` deaths, `29.1%`), after dropping `45` of `395` early-censored rows (`11.4%`).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in Tier 2 (implemented) | retains clean 0.5-year landmark longitudinal cirrhosis RCT | zero probe flags; real RCT trajectory task | small N (350), 11.4% censoring dropped, and narrow margin over single-feature baseline |
     | B | Drop as weak/small | removes from benchmark collection | keeps collection focused on higher-signal tasks | loses a clean longitudinal landmark RCT |

   * **Recommendation:** A for Tier 2, or B if the curator wants a stricter signal-spread bar on small trials. **Decision:** A or B?

   [^1]: **TP-2** (Should) and **TP-4** (Should): verify both statistically significant lift over dummy and meaningful separation above a single-feature baseline.

## Reference

@book{andersen1993statistical,
  title={Statistical Models Based on Counting Processes},
  author={Andersen, Per Kragh and Borgan, {\O}rnulf and Gill, Richard D and Keiding, Niels},
  year={1993},
  publisher={Springer},
  doi={10.1007/978-1-4612-4348-9}
}
@article{christensen1985beneficial,
  title={Beneficial effect of prednisone in a subgroup of patients with cirrhosis},
  author={Christensen, Erik and Schlichting, Poul and Andersen, Per Kragh and Fauerholdt, Lis and Schou, Geert and Pedersen, B V and Juhl, E and Poulsen, H and Tygstrup, N},
  journal={Gastroenterology},
  volume={89},
  number={5},
  pages={1084--1091},
  year={1985},
  doi={10.1016/0016-5085(85)90328-2}
}
