# BioGAPs Clinical Records (Family F1): Forensic Data Wrinkles & Upstream Back-Port Ledger

This engineering ledger documents every data-quality, leakage, censoring, coding, schema, and split-hygiene wrinkle discovered during Wave 1 screening and Wave 2 curation across all **24 BioGAPs Tier-A clinical modules** (`CL1`, `CL2`, `CL3`, and `EHR_CODES_TIMELINES`). Each entry classifies severity (`P0` critical corruption/leakage, `P1` serious censoring/timing/sentinel bug, `P2` schema redundancy/duplicate/outlier/split hygiene), gives exact numeric evidence observed directly on the Tier-A parquets, records how the Data Foundry v2 definition mitigates it, and prescribes the exact upstream BioGAPs fix for Wave 3 back-port.

---

## Severity Summary

- **P0 — Critical Data Corruption / Severe Leakage (6 modules)**:
  1. `CL2_SUPPORT2_MULTICENTER` — Phase II CSV column-shift corruption (`4,782` shifted rows; `age` up to `315.98`, `"male"` inside `avtisst`) + post-admission Day-3 scores/prognoses (`sps`, `aps`, `scoma`, `prg2m`, `prg6m`).
  2. `CL3_NHANES_1999_2018_LMF` — 2015-2018 right-censoring trap (`91.6%` and `100.0%` death rate among non-null rows if `<NA>` dropped without administrative cutoff `sddsrvyr <= 8`) + `lmf_perturbation_disclosure` deterministic proxy of `mortstat`.
  3. `CL3_NHIS_LMF_MORTALITY` — 2015 right-censoring trap (`31,278` `<NA>`, `0` alive, `1,851` dead = `100.0%` death rate among non-null rows!) + `lmf_perturbation_disclosure` deterministic proxy of `mortstat`.
  4. `EHR_CDC_NHAMCS_ED_CODES` — Triple post-triage leakage block in raw parquet: `117` `rx_ed_mcat_*` + `n_ed_meds_given` (`r=0.330`), `319` final ED `icd10_*` + `n_ed_diagnoses` (`r=0.202`) + `injury_flag`, and `12` chart-abstracted `hx_*` + `tot_chronic_conditions` (`r=0.301`).
  5. `EHR_CDC_NAMCS_AMB_CODES` — `386` end-of-visit `icd10_*` billing diagnoses + `n_amb_diagnoses` + `tot_chronic_conditions` + concurrent order targets (`any_blood_lab_ordered`, `specialist_referral_out`) shipped alongside check-in imaging prediction.
  6. `CL3_CDC_BRFSS_SURVEY` — Cross-sectional retrospective already-known CVD diagnosis trap (`SEL-7`: survey asks "Have you ever been told..." concurrently with current symptoms/treatments) + unconverted `alc_binge_days == 76` sentinel.

- **P1 — High-Impact Timing, Censoring, Competing-Risk, & Coding Bugs (11 modules)**:
  1. `CL3_MEPS_LONGITUDINAL` — Four MEPS Round-3 variables (`empst53_y1`, `rthlth53_y1`, `mnhlth53_y1`, `phyexe53_y1`) interviewed in early Year 2 (`LEAK-10`) + post-outcome `perwt_y2`.
  2. `EHR_MEPS_ICD10_RX_TIMELINES` — `rthlth_y1` and `mnhlth_y1` are exact 3-round means incorporating early Year-2 Round 3 (`*53_y1`).
  3. `CL2_AIDS_CD4_LONGITUDINAL` — Primary target `mort_12m_post_lm` suffers `55.3%` early censoring (`223 / 403` `<NA>`), whereas secondary `mort_6m_post_lm` has only `0.25%` (`1 / 403`).
  4. `CL2_GBSG2_TRIAL` — Primary target `rfs_5yr` suffers `40.8%` early censoring (`280 / 686` `<NA>`), whereas secondary `rfs_2yr` has `9.18%` (`63 / 686`).
  5. `CL2_PBCSEQ_TRIAL` — Primary `mort_5yr_post_landmark` treats `20` liver transplants as early-censored `<NA>` (`16.55%` informative competing-risk censoring), whereas `composite_5yr_post_landmark` cuts censoring to `9.66%`.
  6. `CL2_FLCHAIN_LONGITUDINAL` — `flc_grp` (1..10) is an exact global decile of `kappa + lambda_flc` computed across all `7,874` rows (`LEAK-30` transductive leakage).
  7. `EHR_CDC_NHAMCS_ED_CODES` — `triage_immediacy` mixes ordinal urgency `1..5` with `0.0` ("no triage") and `7.0` ("ED without nursing triage") as a numeric float (`CLEAN-14`).
  8. `CL1_CHALLENGE_2012` — `175` Set-C patients carry an all-NaN physiological block (`set_c` ghost rows) plus extreme recording outliers (`hr_min=0`, `temp_min=-17.8 C`, `paco2_max=500`, `weight_min=-1`, `height=431.8 cm`).
  9. `CL1_VITALDB_POSTOP_KDIGO_AKI` — Two `intraop_rbc` rows entered in mL (`400` and `800`) instead of RBC units (`p99 = 8` units, EBL `350-400 mL`).
  10. `CL3_NHANES_1999_2018_LMF` — `20+` unconverted CDC refusal/unknown sentinel columns (`7`/`9`/`77`/`88`/`99`), `81` cycle-disjoint variable-rename columns (`lbdhdlsi`/`lbdhddsi`, `lbxsapsi`/`lbdsapsi`, `lbxsldsi`/`lbdsldsi`, etc.), `19+` exact SI/conventional unit duplicates, `10` all-NaN, and `18` constant columns in 1999-2014.
  11. `CL3_NHIS_LMF_MORTALITY` — Unconverted NHIS sentinel `9.0` ("Unknown") in `alc_status` (`995` rows) and `hispanic_subgroup` (`1` row).

- **P2 — Redundancy, Duplicate Columns, Grouping, & Minor Anomalies (12+ modules)**:
  - Duplicate lab columns in `CL1_VITALDB_OPEN` (1 pair) and `CL1_VITALDB_POSTOP_KDIGO_AKI` (5 pairs) + `lmasize` `99.88%` missing (`5` non-null rows).
  - Constant columns: `CL2_ACTG175_HIV_RCT` (`zprior == 1.0`), `CL2_PBCSEQ_TRIAL` (`landmark_days == 365.0`), `CL2_PROTHRO_CIRRHOSIS_LONGITUDINAL` (`landmark_years == 0.5`), `CL2_AIDS_CD4_LONGITUDINAL` (`landmark_months == 6.0`), `CL1_DIABETES_130_HOSPITALS` (`examide`, `citoglipton`).
  - All-NaN column: `CL1_PHYSIONET_2019_HOSP_A` (`etco2` 100% NaN).
  - Redundant 1:1 columns: `CL1_ELAIA1_MULTICENTER_AKI` (`hospital` == `hospital_id`; `hospital_type`/`hospital_setting` deterministic coarsenings of 6 hospitals), `CL2_ACTG175_HIV_RCT` (`trt`/`treat`/`treatment_arm`, `str2`/`strat`), `CL2_IST3_STROKE_RCT` (`country_id` == `country`), `EHR_CDC_NAMCS_AMB_CODES` (`speccat` == `specialty_group`, `psu_block` == `physician_id`), `CL3_MEPS_LONGITUDINAL` & `CL3_NHIS_LMF_MORTALITY` & `EHR_CDC_NHAMCS_ED_CODES` & `EHR_MEPS_ICD10_RX_TIMELINES` (`region` == `region_name`).
  - Hidden/recoverable grouping: `CL3_MEPS_LONGITUDINAL` (`household_id = subject_id[:-3]`, `13,653` households; `82.9%` multi-person households share identical `faminc_y1`), `CL1_DIABETES_130_HOSPITALS` (`101,766` encounters across `71,518` patients).
  - Exact overlap / duplicate modules: `CL1_PHYSIONET_2019_HOSP_B` (subset of upstream `sepsis_prediction`), `CL2_PBCSEQ_TRIAL` (`290` patients shared with `cirrhosis_patient_survival_prediction`), `CL3_MEPS_LONGITUDINAL` (`23,330` persons are a `100%` subset of `EHR_MEPS_ICD10_RX_TIMELINES` Panels 23-27).

---

## Detailed Module-by-Module Ledger (All 24 Clinical Modules)

### Track CL1 — Hospital and ICU Stays (7 modules)

#### 1. `CL1_CHALLENGE_2012` -> `physionet_challenge_2012_icu_mortality`
- **P1 — Five unnamed Set-C ghost duplicate columns (`_count`, `_last`, `_max`, `_mean`, `_min`)**: `100%` NaN in Sets A and B and populated on `1,291` rows exclusively in Set C, where `_mean` correlates `r = 0.9987` with `albumin_mean` (matching identically on `1,279 / 1,291` rows — BioGAPs ETL blank-parameter pivot artifact).
- **P1 — Extreme physiological recording outliers**: Raw table contains arterial pH up to `735` and down to `0`, `height` from `1.8` to `462 cm`, `temp` down to `0 C` (`111` stays `< 25 C`), `weight <= 0` (`7` stays), and zero minimums on HR/MAP/SaO2/ABP; plus constant `mechvent_last`/`max`/`mean`/`min` (`1.0` when non-null) and constant `max_observation_hour == 24.0`.
- **Mitigation in Data Foundry v2**: Dropped all 5 `_count/_last/_max/_mean/_min` ghost columns, constant mechanical-ventilation summary columns, `record_id`, `source_set`, `cohort`, and `max_observation_hour`; masked impossible physiological bounds (`CLEAN-11`), leaving `11,825` stays x `185` features (`probe task` LightGBM AUC `0.839`, 0 flags).
- **Recommended BioGAPs Back-Port**: Drop the 5 blank-parameter `_count/_last/_max/_mean/_min` Set-C duplicate columns and constant `mechvent_{last,max,mean,min}` columns; clip/mask impossible arterial pH, height, temperature, weight, and zero-vital outliers during Challenge 2012 aggregation.

#### 2. `CL1_DIABETES_130_HOSPITALS` -> `diabetes_130_us` (Reused Upstream `v0pt2`)
- **P1 — Repeat-patient encounters without deduplication**: BioGAPs keeps all `101,766` encounters across `71,518` unique patients (requiring strict patient grouping if not deduplicated to first stay) and retains constant drug column `examide` and hospice/death discharges (`discharge_disposition_id in {11, 13, 14, 19, 20, 21}`).
- **Mitigation**: Reused upstream `tabarena-v0pt2/diabetes_130_us` (deduplicated to first stay, `71,518` patients, hospice/death and constant cols removed).
- **Recommended BioGAPs Back-Port**: Enforce first-stay deduplication or ship `patient_nbr` strictly as a group key; drop hospice/death discharges (`cannot be readmitted`) and constant columns (`examide`, `citoglipton`).

#### 3. `CL1_ELAIA1_MULTICENTER_AKI` -> `elaia1_aki_progression`
- **P2 — Redundant hospital hierarchy**: `hospital` duplicates `hospital_id`; `hospital_type` (`Teaching`/`NonTeaching`) and `hospital_setting` (`Urban`/`Suburban`) are exact deterministic functions of the 6 Yale hospitals (under LOO hospital CV, both have zero within-hospital variance and risk overfitting to site identity).
- **P2 — Randomized intervention arm (`alert`)**: Pop-up EHR AKI alert arm had null overall effect (RR 1.02) but harmful site interaction in non-teaching Hospitals 5-6 (`+7.7 to +8.4 pp` event rate). Kept under baseline-assigned-alert framing and surfaced in `## Review` (`USE-3`).
- **P2 — HIPAA age censoring & pre-admission timestamps**: `age` is NaN iff `age_over_90 == 1.0` (`507` rows); negative `admit_to_rand_hours` (`min -10.1`) and `aki_to_rand` (`min -33.2`) reflect pre-admission ED/outpatient creatinine draws.
- **Mitigation in Data Foundry v2**: Dropped component outcomes (`aki_progression_14d`, `dialysis_14d`, `death_14d`), `patient_id`, `cohort`, redundant `hospital`, and site-coarsening `hospital_type`/`hospital_setting`; grouped LOO CV on `hospital_id` (6 hospitals).
- **Recommended BioGAPs Back-Port**: Remove redundant numeric `hospital` and document `age_over_90` HIPAA truncation and `alert` arm heterogeneity in `manifest.json`.

#### 4. `CL1_PHYSIONET_2019_HOSP_A` -> `sepsis_prediction` (Reused Upstream `v0pt2`)
- **P2 — All-NaN feature & static compression**: `etco2` summary columns are `100%` NaN across Hospital A (`20,336` patients); BioGAPs compresses hourly ICU trajectories to one static summary row per patient.
- **Mitigation**: Reused upstream `tabarena-v0pt2/sepsis_prediction` (1M patient-grouped hourly rows across Hospitals A+B).
- **Recommended BioGAPs Back-Port**: Drop `etco2` all-NaN columns from Hospital A parquet.

#### 5. `CL1_PHYSIONET_2019_HOSP_B` -> `sepsis_prediction_hospital_b_duplicate` (Rejected `PROV-6`)
- **P2 — Exact subset duplication**: Hospital B (`19,995` patients) is already included inside upstream `sepsis_prediction` (Hospitals A+B). Rejected as `Duplicate` (`PROV-6`).
- **Recommended BioGAPs Back-Port**: Document Hospital A + B pair explicitly as a cross-hospital domain-shift pair rather than independent benchmarks.

#### 6. `CL1_VITALDB_OPEN` -> `vitaldb_postoperative_icu_admission`
- **P2 — Exact duplicate lab count**: `preop_lab_ast_count` is `100%` identical to `preop_lab_alt_count` across all `6,090` patients (ordered on the same liver panel).
- **P2 — Protocolized ICU case mix & ASA 6 anomaly**: `optype == 'Breast'` (`434` rows) has `0.2%` ICU admission vs `50.5%` for Major resection; `5` patients carry `asa == 6.0` (brain-dead organ donor code) with `0` in-hospital deaths.
- **Mitigation in Data Foundry v2**: Dropped `preop_lab_ast_count`, secondary targets (`death_inhosp`, `postop_aki`), and IDs; accepted `dataset_pure_feature_value` for `optype == 'Breast'` with clinical justification.
- **Recommended BioGAPs Back-Port**: Deduplicate panel-identical `*_count` features (`preop_lab_ast_count`).

#### 7. `CL1_VITALDB_POSTOP_KDIGO_AKI` -> `vitaldb_postoperative_kdigo_aki`
- **P1 — Unit-coding outliers in `intraop_rbc`**: Two cases recorded blood transfusion in milliliters instead of RBC units (`case_id 3665`: `800` with EBL `400 mL`; `case_id 5505`: `400` with EBL `350 mL`; cohort `p99 = 8` units).
- **P2 — Five exact duplicate lab columns & ultra-sparse `lmasize`**: `preop_lab_ast_count == preop_lab_alt_count`, `preop_lab_ptsec_count == preop_lab_ptinr_count`, `intraop_lab_be_max == intraop_lab_be_min == intraop_lab_be_last`, `intraop_lab_sao2_count == intraop_lab_hco3_count`; `lmasize` is `99.88%` NaN (`5` non-null rows).
- **Mitigation in Data Foundry v2**: Masked `intraop_rbc > 100` to NaN; dropped all 5 duplicate columns, `lmasize`, secondary KDIGO stages, and IDs.
- **Recommended BioGAPs Back-Port**: Mask `intraop_rbc > 100` (or convert known mL errors), drop the 5 duplicate lab columns, and drop `lmasize` (`<0.2%` populated).

---

### Track CL2 — Clinical Trial Records (10 modules)

#### 8. `CL2_ACTG175_HIV_RCT` -> `aids_clinical_trials_group_175`
- **P2 — Constant column & redundant arm/stratum encodings**: `zprior == 1.0` for all `2,139` rows (constant); `trt` / `treat` / `treatment_arm` encode the same 4 arms and `str2` coarsens `strat`.
- **Mitigation in Data Foundry v2**: Dropped `zprior`, `trt`, `treat`, `str2`, survival/censoring columns, and 20-week CD4/CD8 secondary targets; dropped `200` (`9.35%`) early-censored rows on `event_2yr`.
- **Recommended BioGAPs Back-Port**: Drop constant `zprior` and redundant `trt`/`treat`/`str2`.

#### 9. `CL2_AIDS_CD4_LONGITUDINAL` -> `aids_ddi_ddc_cd4_longitudinal_rct`
- **P1 — Excessive censoring on BioGAPs primary horizon**: Primary `mort_12m_post_lm` has `223 / 403` (`55.3%`) early-censored `<NA>` rows (`N = 180`), severely violating `BIO-CENS` (`<= 10%`), whereas secondary `mort_6m_post_lm` has only `1 / 403` (`0.25%`, `N = 402`, `84` deaths = `20.9%`).
- **P2 — Constant landmark column**: `landmark_months == 6.0` is constant across all rows.
- **Mitigation in Data Foundry v2**: Switched target to `mort_6m_post_lm`, dropped `landmark_months`, `mort_12m_post_lm`, and survival/censoring columns.
- **Recommended BioGAPs Back-Port**: Promote `mort_6m_post_lm` as the clean binary benchmark target (reserving 12-month evaluation for IPCW survival) and drop constant `landmark_months`.

#### 10. `CL2_FLCHAIN_LONGITUDINAL` -> `flchain_mortality`
- **P1 — Transductive global decile (`LEAK-30`)**: `flc_grp` (`1..10`) is an exact global decile of `kappa + lambda_flc` computed across all `7,874` rows.
- **P2 — Same-day deaths & unequal draw-year density**: `3` subjects have `event_time == 0` (died on draw day); `61%` of draws occurred in 1995-1996 and `2002` holds only `1` death, requiring pooled temporal windows (`1997`, `1998-1999`, `2000-2003`).
- **Mitigation in Data Foundry v2**: Dropped `flc_grp`, `195` (`2.48%`) early-censored rows, survival/10yr columns, and IDs; used 3 pooled forward draw-year windows.
- **Recommended BioGAPs Back-Port**: Remove transductive `flc_grp` from feature lists in `manifest.json` / parquet.

#### 11. `CL2_GBSG2_TRIAL` -> `gbsg2_breast_cancer_rct`
- **P1 — Excessive censoring on BioGAPs primary horizon**: Primary `rfs_5yr` has `280 / 686` (`40.8%`) early-censored `<NA>` rows (`N = 406`), whereas secondary `rfs_2yr` has `63 / 686` (`9.18%`, `N = 623`, `165` events = `26.5%`).
- **Mitigation in Data Foundry v2**: Switched target to `rfs_2yr` (`9.18%` censoring dropped) and dropped `rfs_5yr`, survival/censoring columns, and IDs.
- **Recommended BioGAPs Back-Port**: Promote `rfs_2yr` for standard binary benchmarking (reserving 5-year RFS for IPCW survival).

#### 12. `CL2_IST3_STROKE_RCT` -> `ist3_acute_stroke_alteplase_trial`
- **P2 — Missing 6-month outcomes, redundant columns, & hospital clustering**: `11` of `3,035` randomized patients lack `death_6m` (`N = 3,024` complete outcomes, `815` deaths = `27.0%`, across `156` hospitals); `allocated_rtpa` duplicates `treatment_arm` and `country_region` coarsens `country_code`.
- **Mitigation in Data Foundry v2**: Dropped the `11` rows with missing primary outcome, grouped on `hospital_id` (`156` hospitals, `L-PLACE.groups`, `probe group` split gap `+0.003`), dropped secondary/survival outcomes (`death_7d`, `ohs_alive_independent_6m`, `dead_or_dependent_6m`, `time_to_death`, `event`), `allocated_rtpa`, `country_region`, and IDs; retained `treatment_arm` under prognosis-under-assigned-treatment framing and surfaced in `## Review`.
- **Recommended BioGAPs Back-Port**: Flag the `11` missing-outcome rows explicitly in `manifest.json`, drop redundant `allocated_rtpa`/`country_region`, and document `hospital_id` (`156` sites) as the primary grouping key.

#### 13. `CL2_IST_STROKE_RCT` -> `international_stroke_trial_outcome` (Reused Upstream `v0pt2`)
- **P2 — Upstream parity**: Already cleanly curated in `tabarena-v0pt2/international_stroke_trial_outcome` from raw IST CSV (`N = 19,285`, country-grouped). No BioGAPs duplication.

#### 14. `CL2_PBCSEQ_TRIAL` -> `pbcseq`
- **P1 — Competing-risk informative censoring on primary target**: Primary `mort_5yr_post_landmark` treats `20` liver-transplant recipients as early-censored `<NA>` (`48 / 290 = 16.55%`), whereas `composite_5yr_post_landmark` (death or liver transplant within 5 years post-landmark, matching shipped `cirrhosis_patient_survival_prediction`) reduces censoring to `28 / 290` (`9.66%`, `N = 262`).
- **P2 — Constant column, redundant treatment arm, & overlap with `cirrhosis_patient_survival_prediction`**: `landmark_days == 365.0` is constant; `trt` duplicates `treatment_arm`; shares `290` randomized trial patients with shipped baseline `cirrhosis_patient_survival_prediction`.
- **Mitigation in Data Foundry v2**: Switched target to `composite_5yr_post_landmark`, dropped `landmark_days`, `trt`, `mort_5yr_post_landmark`, survival/censoring columns, and surfaced overlap + small-N (`262`) in `## Review`.
- **Recommended BioGAPs Back-Port**: Promote `composite_5yr_post_landmark` as primary fixed-horizon binary endpoint (or publish competing-risks target `status_raw`) and drop constant `landmark_days` + duplicate `trt`.

#### 15. `CL2_PROTHRO_CIRRHOSIS_LONGITUDINAL` -> `prothro_cirrhosis_prednisone_rct`
- **P2 — Constant landmark column, exact duplicate `visit_span_lm`, & 11.4% early censoring**: `landmark_years == 0.5` (6-month landmark) is constant; `visit_span_lm` equals `last_visit_time_lm` identically on all `395` rows (baseline visit is at time 0); `treat_prednisone` duplicates `treatment_arm`; `45 / 395` (`11.39%`) 0.5-year survivors are censored before 2 years post-landmark (`N = 350`, `102` deaths = `29.1%`).
- **Mitigation in Data Foundry v2**: Dropped constant `landmark_years`, exact duplicate `visit_span_lm`, redundant `treat_prednisone`, all five future post-landmark prothrombin targets (`target_pro_*_post_lm`), survival/censoring columns, IDs, and the `45` (`11.39%`) early-censored rows (`N = 350`).
- **Recommended BioGAPs Back-Port**: Drop constant `landmark_years`, exact duplicate `visit_span_lm`, and redundant `treat_prednisone`.

#### 16. `CL2_ROTTERDAM_BREAST_TRIAL` -> `rotterdam_breast_cancer`
- **P2 — Adjuvant therapy timing & CRAN relapse-censoring note**: `hormon` and `chemo` are post-surgery adjuvant decisions (retained under prognosis-under-regimen framing, surfaced in `## Review`); `grade` takes only `{2, 3}`; CRAN `survival::rotterdam` documents `43` deaths recorded after relapse censoring.
- **Mitigation in Data Foundry v2**: Used integer `surgery_year` for 5 annual forward temporal windows (`1989-1993`, `55.9%-92.5%` train), dropped `126` (`4.23%`) early-censored rows (`N = 2,856`), `os_*` and survival columns.
- **Recommended BioGAPs Back-Port**: Document the `43` deaths-after-relapse-censoring caveat and `hormon`/`chemo` post-surgery timing in `manifest.json`.

#### 17. `CL2_SUPPORT2_MULTICENTER` -> `2_month_survival_rate_prediction` (Reused Upstream `v0pt2`)
- **P0 — CRITICAL CSV PARSER / COLUMN-SHIFT CORRUPTION**: In `cl2_support2_multicenter.parquet`, **4,782 of 9,105 rows (Phase II)** are column-shifted due to unquoted commas in the raw CSV (`avtisst` contains `"male"`/`"female"`, `age` reaches `315.98`, numeric labs shifted into adjacent columns)! Furthermore, BioGAPs retains post-admission Day-3 physiology/prognosis scores (`sps`, `aps`, `scoma`, `prg2m`, `prg6m`) and post-admission patient interviews (`dnrday`, `hospdead`-adjacent variables).
- **Mitigation**: Reused clean upstream `tabarena-v0pt2/2_month_survival_rate_prediction` (parsed cleanly from raw Vanderbilt `support2.csv`).
- **Recommended BioGAPs Back-Port (P0 URGENT)**: Re-parse raw `support2.csv` with proper CSV quoting (verifying `age <= 105` and numeric `avtisst` across all `9,105` rows!), strip Day-3 physician prognosis estimates (`prg2m`, `prg6m`, `surv2m`, `surv6m`) and post-admission `dnrday`/`slos`/`totcst`, and re-generate `cl2_support2_multicenter.parquet` + SHA-256.

---

### Track CL3 — National Health Surveys and Cohorts (4 modules)

#### 18. `CL3_CDC_BRFSS_SURVEY` -> `brfss_2019_2021_cvd_survey` (Rejected `SEL-7`)
- **P0 — Retrospective cross-sectional diagnosis trap (`SEL-7`)**: BRFSS asks respondents concurrently whether they have *ever been told* they had heart attack/angina/stroke alongside current health status, medications, and behaviors; predicting an already-known past diagnosis from post-diagnosis variables is scientifically invalid as a clinical risk task.
- **P1 — Unconverted CDC sentinel**: `alc_binge_days` contains `76` (BRFSS sentinel / invalid extreme code).
- **Mitigation**: Rejected in Wave 1 (`No`, `SEL-7`), not built in Wave 2.
- **Recommended BioGAPs Back-Port**: Deprecate or flag `CL3_CDC_BRFSS_SURVEY` as cross-sectional prevalence association rather than prospective clinical risk prediction; mask `alc_binge_days` sentinels.

#### 19. `CL3_MEPS_LONGITUDINAL` -> `meps_total_healthcare_expenditure`
- **P1 — MEPS Round-3 early Year-2 timing leak (`LEAK-10`)**: `empst53_y1`, `rthlth53_y1`, `mnhlth53_y1`, and `phyexe53_y1` come from MEPS Round 3, which is interviewed in early Year 2 (AHRQ HC-252 Sec. C 2.1.1 note 2; indeed `rthlth53_y1` correlates more strongly with Y2 utilization `r = 0.246` than Round-1 `rthlth31_y1` `0.209` and Round-2 `rthlth42_y1` `0.223`).
- **P1 — Post-outcome survey weight (`perwt_y2`)**: `perwt_y2` reflects Year-2 attrition/mortality nonresponse adjustment (`LEAK-10`/`MET-16`).
- **P2 — Missing explicit household group column & 100% overlap with `EHR_MEPS_ICD10_RX_TIMELINES`**: MEPS dwelling unit (`DUID`) is omitted as an explicit column but recoverable via `subject_id[:-3]` (`13,653` households; `82.9%` of multi-person households share identical `faminc_y1`). All `23,330` persons are a strict subset of `EHR_MEPS_ICD10_RX_TIMELINES`.
- **Mitigation in Data Foundry v2**: Dropped all 4 `*53_y1` columns, all weights/design vars, and secondary Year-2 targets; recovered `household_id` for grouped CV; built regression target `target_log1p_totexp_y2` (`RMSLE`) matching the existing record.
- **Recommended BioGAPs Back-Port**: Remove `*53_y1` Round-3 columns from Year-1 feature lists, add explicit `household_id` (`DUID`), and exclude `perwt_y2` from features.

#### 20. `CL3_NHANES_1999_2018_LMF` -> `nhanes_1999_2018_mortality_lmf`
- **P0 — Catastrophic 2015-2018 censoring-by-cycle leak trap (`LEAK-24`, `BIO-CENS` Step 0)**: Under the Dec 31, 2019 NDI cutoff, `1999-2012` (`sddsrvyr <= 7`, `36,019` rows) has `0.00%` `<NA>` (`6.91%` death), `2013-2014` (`sddsrvyr == 8`, `5,578` rows) has `2.53%` `<NA>` (`6.62%` death), whereas `2015-2016` has `5,186` `<NA>`, `23` alive, `250` dead (`91.6%` positive!) and `2017-2018` has `5,102` `<NA>`, `0` alive, `129` dead (`100.0%` positive!). Any pipeline dropping `<NA>` without filtering `sddsrvyr <= 8` turns every 2015-2018-only variable into a ~95-100% death leak!
- **P0 — Deterministic perturbation leak (`lmf_perturbation_disclosure`)**: Maps 1:1 onto `mortstat` (`8,311` deaths vs `43,976` alive).
- **P1 — Unconverted CDC sentinels (`20+` cols), `81` cycle-disjoint variable renames, `19+` SI/conventional unit duplicates, `10` all-NaN, and `18` constant cols (in 1999-2014)**: Outer-joining unharmonized NHANES XPT tables left `lbdhdlsi`/`lbdhddsi`, `lbxsapsi`/`lbdsapsi`, and `lbxsldsi`/`lbdsldsi` split across cycles, duplicated 19+ lab analytes in mg/dL vs mmol/L, and left CDC refusal codes `7`/`9`/`77`/`88`/`99` as numeric values.
- **Mitigation in Data Foundry v2**: Enforced `sddsrvyr <= 8` Step 0 before dropping `141` `<NA>` rows (`N = 41,456`), coalesced HDL/ALP/LDH into continuous all-8-cycle SI columns, retained only the `66` harmonized all-8-cycle clinical/exam/lab features, masked all CDC refusal sentinels via `set_missing`, and dropped weights/perturbation/survival columns.
- **Recommended BioGAPs Back-Port**: Restrict `mort_5yr` cohort to `sddsrvyr <= 8` (or split `2015-2018` out of 5-year binary tasks), coalesce CDC-renamed lab columns, deduplicate SI/conventional units, mask `7`/`9`/`77`/`88`/`99` sentinels, and remove `lmf_perturbation_disclosure` from features.

#### 21. `CL3_NHIS_LMF_MORTALITY` -> `nhis_2006_2015_mortality_lmf`
- **P0 — Catastrophic 2015 censoring-by-year leak trap (`LEAK-24`, `BIO-CENS` Step 0)**: Under the Dec 31, 2019 NDI cutoff, `2006-2014` (`257,318` rows) has `0.00%` censoring (`15,310` deaths = `5.95%`), while `2015` (`33,129` rows) has `31,278` `<NA>`, `0` alive, and `1,851` dead (`100.0%` positive!).
- **P0 — Deterministic perturbation leak (`lmf_perturbation_disclosure`)**: Maps 1:1 onto `mortstat`.
- **P1 — Unconverted NHIS sentinel `9.0`**: `alc_status == 9.0` (`995` rows = "Drinking status unknown") and `hispanic_subgroup == 9.0` (`1` row) left as numeric values.
- **P2 — Exact duplicate / constant columns**: `publicid == subject_id`, `event_indicator == mortstat`, `eligstat == 1`, `synthetic_followup_flag == False` (in 2006-2014).
- **Mitigation in Data Foundry v2**: Enforced `srvy_yr <= 2014` Step 0 (`N = 257,318`, `0.00%` censoring), masked `9.0` sentinels, dropped weights/perturbation/survival/constant/duplicate columns.
- **Recommended BioGAPs Back-Port**: Restrict `mort_5yr` cohort to `srvy_yr <= 2014`, mask `alc_status == 9` and `hispanic_subgroup == 9`, and remove `lmf_perturbation_disclosure` from features.

---

### Track EHR_CODES_TIMELINES — EHR Codes and Timelines (3 modules)

#### 22. `EHR_CDC_NHAMCS_ED_CODES` -> `nhamcs_ed_hospitalization`
- **P0 — Triple post-triage leakage block (`LEAK-10`)**: Raw parquet includes:
  1. `117` `rx_ed_mcat_*` ED-administered medications + `n_ed_meds_given` (`r = 0.3303`) + `n_ed_rx_classes_given` (`r = 0.3272`) given during ED workup;
  2. `319` `icd10_*` final ED diagnoses + `n_ed_diagnoses` (`r = 0.2017`) + diagnosis-derived `injury_flag`;
  3. `12` chart-abstracted `hx_*` chronic boxes + `tot_chronic_conditions` (`r = 0.3011`; within triage level 3, zero-`hx` rate is `25.0%` in admitted vs `52.4%` in discharged visits, matching the `nhamcs_ed_death_after_triage` chart-abstraction leak).
- **P1 — Non-ordinal numeric `triage_immediacy` (`CLEAN-14`)**: Mixes ordinal `1..5` (`35.6% -> 1.6%` admit) with `0.0` (`2,568` rows, `8.7%` admit) and `7.0` (`3,907` rows, `10.3%` admit) as a numeric float.
- **P2 — Vital-sign recording outliers**: `5` `temp_f > 107.0 F` (max `109.9 F`) and `117` `resp_rate > 90/min` (max `120/min`, SpO2 typed into respiratory rate).
- **Mitigation in Data Foundry v2**: Stripped all `453` post-triage columns (`rx_ed_mcat_*`, `icd10_*`, `hx_*`, counts, `injury_flag`), decoded `triage_immediacy` as 7-level categorical, masked vital outliers, and dropped weights/IDs/secondary `admitted_icu`.
- **Recommended BioGAPs Back-Port**: Separate strictly triage-time features from post-triage ED workup (`rx_ed_*`, `icd10_*`, `hx_*`) in `manifest.json` / parquet, decode `triage_immediacy` as categorical, and apply vital bounds (`temp_f <= 107`, `resp_rate <= 90`).

#### 23. `EHR_CDC_NAMCS_AMB_CODES` -> `namcs_ambulatory_imaging_codes`
- **P0 — End-of-visit billing diagnoses & concurrent order leakage (`LEAK-10`)**: Raw parquet ships `386` same-visit `icd10_*` diagnoses + `n_amb_diagnoses` + `tot_chronic_conditions` (often confirmed by or paired with the imaging order, e.g., `icd10_M25`, `icd10_S82`, `icd10_N20`) alongside secondary same-visit targets `any_blood_lab_ordered` and `specialist_referral_out`. (Positively, BioGAPs *did* already exclude new visit prescriptions, keeping only `173` prior continued `rx_cont_mcat_*` classes.)
- **P2 — Redundant 1:1 columns**: `speccat` is 1:1 with `specialty_group`; `psu_block` is 1:1 with `physician_id` (`1,571` practices).
- **Mitigation in Data Foundry v2**: Stripped all `386` `icd10_*`, `n_amb_diagnoses`, `tot_chronic_conditions`, secondary order targets, weights, and redundant columns; grouped CV on `physician_id`.
- **Recommended BioGAPs Back-Port**: Exclude same-visit `icd10_*`, `n_amb_diagnoses`, `tot_chronic_conditions`, and secondary orders from pre-visit imaging feature lists; drop redundant `speccat` and `psu_block`.

#### 24. `EHR_MEPS_ICD10_RX_TIMELINES` -> `meps_icd10_rx_timelines_utilization`
- **P1 — Round-3 component inside `rthlth_y1` and `mnhlth_y1` (`LEAK-10`)**: Direct subject-level join against `CL3_MEPS_LONGITUDINAL` proved `rthlth_y1` and `mnhlth_y1` are exact 3-round means of Rounds 1, 2, AND Round 3 (`*53_y1`, interviewed in early Year 2). Conversely, `y1_visits_r1..r3` were verified `100.0%` calendar Year-1 (`r1+r2+r3 == q1+q2+q3+q4 == y1_total_encounters` on all `34,573` rows).
- **P2 — Verified zero cross-panel household overlap & overlap with `CL3_MEPS_LONGITUDINAL`**: Direct audit of `DUID = subject_id[:-3]` confirmed `0` of `20,602` households span multiple panels (safe temporal panel splits); all `23,330` persons of `CL3_MEPS_LONGITUDINAL` are a strict subset of Panels 23-27.
- **Mitigation in Data Foundry v2**: Dropped `rthlth_y1`, `mnhlth_y1`, secondary Year-2 targets, weights, and IDs; temporal splits on `baseline_year` (`2020-2022`).
- **Recommended BioGAPs Back-Port**: Recompute `rthlth_y1` and `mnhlth_y1` using only Rounds 1-2 (`*31_y1`, `*42_y1`), excluding Round 3 (`*53_y1`), and add explicit `household_id` (`DUID`).
