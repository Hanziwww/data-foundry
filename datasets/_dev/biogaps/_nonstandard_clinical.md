# BioGAPs Clinical Records (Family F1): Non-Standard Tasks, Survival/Survey Specs, and Reconciliation Ledger

This companion report documents all non-standard clinical task structures across the 24 BioGAPs Tier-A clinical modules (tracks `CL1`, `CL2`, `CL3`, and `EHR_CODES_TIMELINES`), explaining:

1. Which modules map onto existing upstream `tabarena-v0pt2/` benchmarks or were rejected at screening (and why they are NOT duplicated here);
2. How right-censored time-to-event and landmark longitudinal clinical trials (`CL2`) were projected to fixed-horizon binary classification under `BIO-CENS` and what native survival/IPCW evaluation specs Data Foundry v3 would need;
3. How complex national health surveys (`CL3` and `EHR_CODES_TIMELINES`) carry sampling strata, primary sampling units (PSUs), and post-stratified weights that are excluded from individual clinical prediction (`MET-16`) but required for population-level variance estimation; and
4. Multi-target clinical structures where secondary outcomes were excluded from `X` (`LEAK-10`) and documented for future multi-task benchmarks.

---

## 1. Master Reconciliation Table (All 24 Clinical Modules)

| Track | BioGAPs Module ID | Data Foundry `unique_name` | Reconciliation Status | Wave 2 Action | Primary Target Built / Upstream Target | Split Regime |
|---|---|---|---|---|---|---|
| CL1 | `CL1_CHALLENGE_2012` | `physionet_challenge_2012_icu_mortality` | `EXISTS_RECORD_ONLY` | Built in `biogaps/` | `in_hospital_death` (binary, 14.4% pos, N=11,825) | IID (`L-FORCED.random`, `ForcedIIDFromTemporal`) |
| CL1 | `CL1_DIABETES_130_HOSPITALS` | `diabetes_130_us` | `EXISTS_IN_V0PT2` | Reused upstream (not duplicated) | Upstream `readmitted` (first-stay deduplicated, 71,518 patients) | IID (`v0pt2`) |
| CL1 | `CL1_ELAIA1_MULTICENTER_AKI` | `elaia1_aki_progression` | `EXISTS_RECORD_ONLY` | Built in `biogaps/` | `aki_progression_dialysis_death_14d` (binary, 21.1% pos, N=6,030) | Grouped LOO on `hospital_id` (6 hospitals, `L-PLACE.groups`) |
| CL1 | `CL1_PHYSIONET_2019_HOSP_A` | `sepsis_prediction` | `EXISTS_IN_V0PT2` | Reused upstream (not duplicated) | Upstream `SepsisLabel` (patient-grouped 1M hourly rows, Hosp A+B) | Grouped on patient (`v0pt2`) |
| CL1 | `CL1_PHYSIONET_2019_HOSP_B` | `sepsis_prediction_hospital_b_duplicate` | `NEW_CANDIDATE` (`No`, `Duplicate`) | Rejected (`PROV-6`, not built) | Subset of upstream `sepsis_prediction` (Hospital B, 19,995 patients) | N/A |
| CL1 | `CL1_VITALDB_OPEN` | `vitaldb_postoperative_icu_admission` | `EXISTS_RECORD_ONLY` | Built in `biogaps/` | `icu_admission` (binary, strictly pre-op, 18.1% pos, N=6,090) | IID (`L-FORCED.random`, `ForcedIIDFromTemporal`) |
| CL1 | `CL1_VITALDB_POSTOP_KDIGO_AKI` | `vitaldb_postoperative_kdigo_aki` | `NEW_CANDIDATE` | Built in `biogaps/` | `kdigo_aki_any` (binary, end-of-surgery, 7.2% pos, N=4,045) | IID (`L-FORCED.random`, `ForcedIIDFromTemporal`) |
| CL2 | `CL2_ACTG175_HIV_RCT` | `aids_clinical_trials_group_175` | `EXISTS_RECORD_ONLY` | Built in `biogaps/` (fixed-horizon) | `event_2yr` (binary, 9.35% censored dropped, 18.0% pos, N=1,939) | IID (`L-FORCED.random`, `ForcedIIDFromTemporal`) |
| CL2 | `CL2_AIDS_CD4_LONGITUDINAL` | `aids_ddi_ddc_cd4_longitudinal_rct` | `NEW_CANDIDATE` | Built in `biogaps/` (fixed-horizon) | `mort_6m_post_lm` (binary, 0.25% censored dropped, 20.9% pos, N=402) | IID (`L-FORCED.random`, `ForcedIIDFromTemporal`) |
| CL2 | `CL2_FLCHAIN_LONGITUDINAL` | `flchain_mortality` | `EXISTS_RECORD_ONLY` | Built in `biogaps/` (fixed-horizon) | `mort_5yr` (binary, 2.48% censored dropped, 12.2% pos, N=7,679) | Temporal (`L-ORDER.windows`, 3 pooled draw-year windows) |
| CL2 | `CL2_GBSG2_TRIAL` | `gbsg2_breast_cancer_rct` | `NEW_CANDIDATE` | Built in `biogaps/` (fixed-horizon) | `rfs_2yr` (binary, 9.18% censored dropped, 26.5% pos, N=623) | IID (`L-FORCED.random`, `ForcedIIDFromTemporal`) |
| CL2 | `CL2_IST3_STROKE_RCT` | `ist3_acute_stroke_alteplase_trial` | `NEW_CANDIDATE` | Built in `biogaps/` | `death_6m` (binary, 27.0% pos, N=3,024) | Grouped on `hospital_id` (156 hospitals, `L-PLACE.groups`) |
| CL2 | `CL2_IST_STROKE_RCT` | `international_stroke_trial_outcome` | `EXISTS_IN_V0PT2` | Reused upstream (not duplicated) | Upstream `dead_or_dependent_6m` (N=19,285; BioGAPs uses binary `dead_or_dependent_6m`) | Grouped on `country` (`v0pt2`) |
| CL2 | `CL2_PBCSEQ_TRIAL` | `pbcseq` | `EXISTS_RECORD_ONLY` | Built in `biogaps/` (landmark fixed-horizon) | `composite_5yr_post_landmark` (binary death/transplant, 9.66% censored dropped, 36.6% pos, N=262) | IID (`L-FORCED.random`, `ForcedIIDFromTemporal`) |
| CL2 | `CL2_PROTHRO_CIRRHOSIS_LONGITUDINAL` | `prothro_cirrhosis_prednisone_rct` | `NEW_CANDIDATE` | Built in `biogaps/` (landmark fixed-horizon) | `mort_2yr_post_lm` (binary, 11.39% censored dropped, 29.1% pos, N=350) | IID (`L-FORCED.random`, `ForcedIIDFromTemporal`) |
| CL2 | `CL2_ROTTERDAM_BREAST_TRIAL` | `rotterdam_breast_cancer` | `EXISTS_RECORD_ONLY` | Built in `biogaps/` (fixed-horizon) | `rfs_5yr` (binary, 4.23% censored dropped, 44.6% pos, N=2,856) | Temporal (`L-ORDER.windows`, 5 annual surgery windows) |
| CL2 | `CL2_SUPPORT2_MULTICENTER` | `2_month_survival_rate_prediction` | `EXISTS_IN_V0PT2` | Reused upstream (not duplicated) | Upstream `hospdead` (built from clean raw Vanderbilt `support2.csv`, N=9,105) | IID (`v0pt2`) |
| CL3 | `CL3_CDC_BRFSS_SURVEY` | `brfss_2019_2021_cvd_survey` | `NEW_CANDIDATE` (`No`, `SEL-7`) | Rejected (`SEL-7`, not built) | Cross-sectional self-reported prior CVD diagnosis | N/A |
| CL3 | `CL3_MEPS_LONGITUDINAL` | `meps_total_healthcare_expenditure` | `EXISTS_RECORD_ONLY` | Built in `biogaps/` | `target_log1p_totexp_y2` (regression, RMSLE on dollar scale, N=23,330) | Grouped on `household_id` (13,653 households, `L-FORCED.groups`) |
| CL3 | `CL3_NHANES_1999_2018_LMF` | `nhanes_1999_2018_mortality_lmf` | `NEW_CANDIDATE` | Built in `biogaps/` (admin cutoff) | `mort_5yr` on 1999-2014 (binary, 0.34% censored dropped, 6.9% pos, N=41,456) | Temporal (`L-ORDER.windows`, 3 biennial cycles 2009-2014) |
| CL3 | `CL3_NHIS_LMF_MORTALITY` | `nhis_2006_2015_mortality_lmf` | `NEW_CANDIDATE` | Built in `biogaps/` (admin cutoff) | `mort_5yr` on 2006-2014 (binary, 0.00% censoring, 5.95% pos, N=257,318) | Temporal (`L-ORDER.windows`, 3 annual waves 2012-2014) |
| EHR | `EHR_CDC_NHAMCS_ED_CODES` | `nhamcs_ed_hospitalization` | `EXISTS_RECORD_ONLY` | Built in `biogaps/` | `admitted_hosp_or_icu` (binary, strictly triage-time, 12.2% pos, N=86,833) | Temporal (`L-ORDER.exception`, 3 annual rounds 2020-2022) |
| EHR | `EHR_CDC_NAMCS_AMB_CODES` | `namcs_ambulatory_imaging_codes` | `NEW_CANDIDATE` | Built in `biogaps/` | `any_diagnostic_imaging` (binary, strictly check-in, 13.5% pos, N=31,368) | Grouped on `physician_id` (1,571 practices, `L-PLACE.groups`) |
| EHR | `EHR_MEPS_ICD10_RX_TIMELINES` | `meps_icd10_rx_timelines_utilization` | `NEW_CANDIDATE` | Built in `biogaps/` | `y2_any_inpatient_or_er` (binary, 17.8% pos, N=34,573) | Temporal (`L-ORDER.windows`, 3 annual panels 2020-2022) |

Summary: **24 clinical modules** = **18 built** in `datasets/_dev/biogaps/` + **4 reused upstream** in `datasets/_dev/tabarena-v0pt2/` + **2 rejected** (`brfss_2019_2021_cvd_survey` [`SEL-7`], `sepsis_prediction_hospital_b_duplicate` [`PROV-6`]).

---

## 2. Right-Censored Time-to-Event & Longitudinal Landmark Survival (`CL2` + `CL3` LMF)

Data Foundry v2 currently supports standard tabular `binary_classification`, `multiclass_classification`, and `regression` tasks without a native `(event_time, event_indicator)` right-censored survival container or IPCW-weighted Brier / Uno C-index scorer.

### 2.1 Fixed-Horizon Binary Projections Shipped Under `BIO-CENS`

Across all seven survival-origin `CL2` modules built in Wave 2, six meet the strict `< 10%` early-censoring ceiling (`BIO-CENS`) and `prothro_cirrhosis_prednisone_rct` sits just above at `11.39%` (surfaced in `## Review`), without coding censored subjects as event-free (`LEAK-24`):

| Dataset (`unique_name`) | Native Survival Columns Stripped | Raw Horizon & Censoring | Shipped Fixed-Horizon Target | Censored Dropped (`n / N`, `%`) | Final `N` (Events `%`) | Key Horizon / Competing-Risk Decision |
|---|---|---|---|---|---|---|
| `aids_clinical_trials_group_175` | `event_time`, `event_indicator` | 2yr composite failure | `event_2yr` | `200 / 2,139` (`9.35%`) | `1,939` (`18.0%`) | 2yr matches trial primary follow-up (~96-143 wks); 20w CD4/CD8 change isolated as secondary regression |
| `aids_ddi_ddc_cd4_longitudinal_rct` | `os_time_from_lm`, `os_event` | BioGAPs primary `mort_12m_post_lm` had **55.3% censoring**! | `mort_6m_post_lm` (secondary clean horizon) | `1 / 403` (`0.25%`) | `402` (`20.9%`) | Switching from 12m (223 censored) to 6m landmark horizon cuts censoring from 55.3% to 0.25% (`84` deaths) |
| `flchain_mortality` | `event_time`, `event_indicator` | 5yr mortality (`mort_10yr` has heavy censoring) | `mort_5yr` | `195 / 7,874` (`2.48%`) | `7,679` (`12.2%`) | All 1995-2003 draws had >5.5 yrs administrative follow-up through June 2009 |
| `gbsg2_breast_cancer_rct` | `event_time`, `event_indicator` | BioGAPs primary `rfs_5yr` had **40.8% censoring**! | `rfs_2yr` (secondary clean horizon) | `63 / 686` (`9.18%`) | `623` (`26.5%`) | Switching from 5yr (280 censored) to 2yr cuts censoring from 40.8% to 9.18% (`165` events) |
| `pbcseq` | `event_time`, `event_indicator`, `status_raw` | BioGAPs primary `mort_5yr_post_landmark` censored 20 transplants (**16.55%**) | `composite_5yr_post_landmark` (death or transplant) | `28 / 290` (`9.66%`) | `262` (`36.6%`) | Composite death/liver-transplant resolves competing-risk informative censoring (matches shipped `cirrhosis_patient_survival_prediction`) |
| `prothro_cirrhosis_prednisone_rct` | `os_time_from_lm`, `os_event` | 0.5-year (6-month) landmark, 2-year post-landmark mortality | `mort_2yr_post_lm` | `45 / 395` (`11.39%`) | `350` (`29.1%`) | 0.5-year landmark (`landmark_years == 0.5`, `102` deaths); exact duplicate `visit_span_lm` (== `last_visit_time_lm`) dropped |
| `rotterdam_breast_cancer` | `event_time`, `event_indicator`, `os_time`, `os_event` | 5yr RFS (`os_5yr` 4.86% censored) | `rfs_5yr` | `126 / 2,982` (`4.23%`) | `2,856` (`44.6%`) | Low 4.23% censoring; note CRAN `survival::rotterdam` caveat of 43 deaths recorded after relapse censoring |

In addition, both `CL3` NCHS Linked Mortality File cohorts (`nhanes_1999_2018_mortality_lmf` and `nhis_2006_2015_mortality_lmf`) apply `BIO-CENS` Step 0 (administrative follow-up cutoff `<= 2014` under the December 31, 2019 NDI cutoff) *before* dropping missing targets, eliminating catastrophic 91.6%-100.0% death-rate censoring leaks in 2015-2018 (`0.34%` censored dropped on NHANES 1999-2014; `0.00%` censoring on NHIS 2006-2014).

### 2.2 Capability Requirements for Native Data Foundry v3 Survival Tasks

To benchmark the full uncensored time-to-event structure (without dropping early-censored subjects or fixing a single horizon), a future Data Foundry v3 survival container would require:

- **Composite target schema**: `problem_type = "survival"` declaring `(time_col, event_col)` (plus optional `competing_event_codes` for `pbcseq` liver transplant vs death).
- **Primary survival metrics**:
  - **Uno's IPCW C-index** (`uno_c_index`) and **Integrated IPCW Brier Score (IBS)** (`ipcw_ibs`) computed using Kaplan-Meier censoring distribution `G(t)` fit strictly inside each training fold (never globally, avoiding transductive censoring-weight leakage).
  - **Fixed-horizon IPCW AUROC / IPCW Brier** at clinically relevant horizons (`tau = 2yr, 5yr, 10yr`) for `CL2_GBSG2_TRIAL` (`5yr`), `CL2_AIDS_CD4_LONGITUDINAL` (`12m`), `CL2_FLCHAIN_LONGITUDINAL` (`10yr`), `CL3_NHANES_1999_2018_LMF` (`10yr`), and `CL3_NHIS_LMF_MORTALITY` (`10yr`).
  - **Competing-risks cumulative incidence (Fine-Gray / Aalen-Johansen)** for `pbcseq` (`status_raw in {0: censored, 1: transplant, 2: death}`).
- **Dynamic landmarking**: For `pbcseq`, `prothro_cirrhosis_prednisone_rct`, and `aids_ddi_ddc_cd4_longitudinal_rct`, BioGAPs pre-materializes a single static landmark (`365d` or `6m`); native longitudinal joint-modeling benchmarks would store irregular visit tables `(patient_id, visit_day, markers...)` with fold-safe supermodel landmarking.

---

## 3. Complex National Survey Design & Weights (`CL3` and `EHR_CODES_TIMELINES`)

Five built clinical datasets come from probability-sampled US federal health surveys (CDC/NCHS NHANES, NHIS, NHAMCS, NAMCS; AHRQ MEPS):

| Dataset | Survey Source | Excluded Weight Columns | Excluded Design Columns | Why Unweighted in v2 (`MET-16`) | Population-Estimation Requirement (v3) |
|---|---|---|---|---|---|
| `meps_total_healthcare_expenditure` | AHRQ MEPS P23/24/26 | `perwt_y1`, `perwt_y2`, `survey_weight_adjusted` | `varstr`, `varpsu` | `perwt_y2` is post-outcome (`LEAK-10`); individual prospective risk adjustment scores the enrollee in front of the plan | Taylor linearization / BRR using `(varstr, varpsu, perwt_y2)` for national expenditure totals |
| `nhanes_1999_2018_mortality_lmf` | CDC/NCHS NHANES 1999-2014 | `wtint2yr`, `wtint4yr`, `wtmec2yr`, `wtmec4yr`, `wtsaf2yr`, `survey_weight_adjusted` | `sdmvpsu`, `sdmvstra`, `sdj1repn` | Clinical primary-care 5-year risk stratification scores the examined patient; MEC weights track sampling oversampling strata & nonresponse | Multi-cycle rescaled MEC weights (`wtmec4yr` for 1999-2002, `wtmec2yr` for 2003-2014) + `(sdmvstra, sdmvpsu)` for US adult mortality rates |
| `nhis_2006_2015_mortality_lmf` | CDC/NCHS NHIS 2006-2014 | `wtfa_sa`, `sa_wgt_new`, `survey_weight_adjusted` | `strat_p`, `psu_p` | Individual risk stratification from interview profile; weights encode nonresponse & census post-stratification | Pooled Sample Adult weight (`sa_wgt_new` divided by N waves) + `(strat_p, psu_p)` for national prevalence/mortality variance |
| `nhamcs_ed_hospitalization` | CDC/NCHS NHAMCS 2018-2022 | `patwt`, `survey_weight_adjusted` | `cstratm`, `cpsum`, `hosp_id`, `psu_block` | Triage desk scores the arriving patient (exact precedent of `nhamcs_ed_death_after_triage`) | `patwt` + `(cstratm, cpsum)` required by NCHS readme for national US ED visit estimates |
| `namcs_ambulatory_imaging_codes` | CDC/NCHS NAMCS 2016/18/19 | `patwt`, `survey_weight_adjusted` | `cstratm`, `cpsum`, `psu_block` | Clinic scheduler scores the arriving outpatient visit across unseen physicians | `patwt` + `(cstratm, cpsum)` required by NCHS readme for national ambulatory ordering estimates |
| `meps_icd10_rx_timelines_utilization` | AHRQ MEPS P23-27 | `longwt`, `survey_weight_adjusted` | `varstr`, `varpsu` | Health plan ranks individual enrollees for proactive care-management outreach | `longwt` + `(varstr, varpsu)` for nationally representative two-year utilization estimates |

---

## 4. Multi-Target Clinical Modules (Secondary Outcomes Excluded from `X`)

Several BioGAPs clinical modules bundle multiple clinically meaningful endpoints in the same parquet. Under `LEAK-10`, every secondary outcome is stripped from `X` in the single-target v2 definition; they are cataloged here for potential multi-task or sibling curation:

| Dataset | Shipped Primary Target | Excluded Secondary Outcome Columns in BioGAPs Parquet | Notes |
|---|---|---|---|
| `vitaldb_postoperative_icu_admission` | `icu_admission` (18.1% pos) | `death_inhosp` (44 deaths, 0.72%), `postop_aki` | `postop_aki` is modeled at end-of-surgery on `vitaldb_postoperative_kdigo_aki`; `death_inhosp` is ultra-rare (44 events) |
| `vitaldb_postoperative_kdigo_aki` | `kdigo_aki_any` (7.2% pos) | `kdigo_aki_stage` (multiclass 0/1/2/3), `kdigo_aki_stage2_3` (moderate-severe AKI, very rare) | Stage 2-3 binary/ordinal grading is a natural secondary severity task |
| `elaia1_aki_progression` | `aki_progression_dialysis_death_14d` (21.1% pos) | `aki_progression_14d`, `dialysis_14d`, `death_14d` | The three components sum into the trial's primary composite endpoint |
| `ist3_acute_stroke_alteplase_trial` | `death_6m` (27.0% pos) | `death_7d`, `ohs_alive_independent_6m`, `dead_or_dependent_6m`, `time_to_death`, `event` | 7-day early mortality, 6-month functional independence (`ohs_alive_independent_6m`), `dead_or_dependent_6m`, and time-to-death survival |
| `aids_clinical_trials_group_175` | `event_2yr` (18.0% pos) | `target_cd4_change_20w`, `target_cd8_change_20w` | Continuous 20-week immunologic surrogate biomarker responses |
| `meps_total_healthcare_expenditure` | `target_log1p_totexp_y2` (regression) | `target_totexp_y2`, `target_total_visits_y2`, `target_high_utilizer_y2` (34.0% pos), `target_any_hospital_or_er_y2` | BioGAPs primary was binary `target_high_utilizer_y2`; Wave 2 aligns with the existing record's `Regression` continuous expenditure specification (`RMSLE`), while surfacing the binary vs regression choice in `## Review` |
| `nhamcs_ed_hospitalization` | `admitted_hosp_or_icu` (12.2% pos) | `admitted_icu` (strict subset) | Matches Raita et al. (2019) dual endpoints (hospitalization vs critical care) |
| `namcs_ambulatory_imaging_codes` | `any_diagnostic_imaging` (13.5% pos) | `any_blood_lab_ordered`, `specialist_referral_out` | Three concurrent ambulatory clinical ordering decisions at the same visit |
| `meps_icd10_rx_timelines_utilization` | `y2_any_inpatient_or_er` (17.8% pos) | `y2_high_utilization_top10`, `y2_log1p_totexp`, `y2_total_visits` | Note `y2_high_utilization_top10` should be audited for global vs fold-local top-10% quantile definition (`LEAK-30`) if ever activated |

---

## 5. Parity & Overlap Notes for Reused Upstream (`v0pt2`) and Sibling Records

1. **`diabetes_130_us` (`CL1_DIABETES_130_HOSPITALS`)**: Upstream `v0pt2/` already deduplicates to each patient's first hospital encounter (71,518 unique patients, zero repeat-patient leakage) and drops constant/leaky columns (`examide`, `citoglipton`, hospice/death discharges). BioGAPs preserves all 101,766 encounters (requiring patient grouping) and retains constant `examide`. Reusing upstream `v0pt2` directly avoids duplication.
2. **`sepsis_prediction` (`CL1_PHYSIONET_2019_HOSP_A` + rejected `CL1_PHYSIONET_2019_HOSP_B`)**: Upstream `v0pt2/` builds from raw PhysioNet 2019 hourly files across both Hospital A and Hospital B (1M hourly rows, patient-grouped). BioGAPs splits Hospital A (`20,336` patients, `etco2` 100% NaN) and Hospital B (`19,995` patients) into separate static admission summaries; Hospital A maps to `sepsis_prediction` and Hospital B is rejected as a `Duplicate` (`PROV-6`).
3. **`international_stroke_trial_outcome` (`CL2_IST_STROKE_RCT`)**: Upstream `v0pt2/` builds cleanly from the raw IST trial CSV (N=19,285, grouped by `country`). Reusing upstream `v0pt2` avoids duplication.
4. **`2_month_survival_rate_prediction` (`CL2_SUPPORT2_MULTICENTER`)**: Upstream `v0pt2/` builds cleanly from the original Vanderbilt `support2.csv` (`N=9,105`). Critically, our forensic audit of BioGAPs `CL2_SUPPORT2_MULTICENTER` revealed severe Phase II column-shift corruption (`4,782` rows with `avtisst` holding categorical strings like `"male"` and `age` containing `315.98`, plus baseline-leak post-admission scores `sps`/`aps`/`scoma`/`prg2m`/`prg6m` and patient interview items) — reusing upstream `v0pt2` is strictly safer, and the BioGAPs corruption is logged as a P0 back-port bug in `_wrinkles_clinical.md`.
5. **`pbcseq` vs shipped `cirrhosis_patient_survival_prediction`**: Both derive from the Mayo Clinic PBC trial (sharing 290 of the 312 randomized trial patients), which is why Lennart marked `pbcseq` with `Duplicate` in its existing record. `pbcseq` adds 1-year longitudinal trajectory features (`baseline`, `last_1yr`, `min_1yr`, `max_1yr`, `delta_1yr` across 12 biomarkers) for 262 uncensored 1-year survivors. Built here as a BioGAPs landmark benchmark with the overlap and small-N (`262`) trade-off surfaced explicitly in `curation/records/pbcseq.md` `## Review` for curator disposition.
6. **`meps_total_healthcare_expenditure` vs `meps_icd10_rx_timelines_utilization`**: All 23,330 persons in `CL3_MEPS_LONGITUDINAL` (Panels 23, 24, 26) are a strict subset of the 34,573 persons in `EHR_MEPS_ICD10_RX_TIMELINES` (Panels 23-27), but the two definitions evaluate distinct clinical tasks and feature modalities (continuous total-dollar expenditure regression from survey demographics/spending vs binary acute ED/inpatient utilization from 328 ICD-10 diagnoses, 90 Multum Rx classes, and encounter timelines). Both are documented in their respective `## Review` sections for curator overlap sign-off (`PROV-4`/`PROV-7`).
