---
unique_name: nhamcs_ed_hospitalization
name: National Hospital Ambulatory Medical Care Survey (NHAMCS), emergency department public-use visit files
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Survey
- 'Samples: Over Time'
- 'Time: Dated'
collections:
- BioGAPs
original_source: GOV Website
domain: medical & healthcare
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NHAMCS/
- https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Dataset_Documentation/NHAMCS/readme2022.txt
- https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Dataset_Documentation/NHAMCS/doc22-ed-508.pdf
- https://doi.org/10.1186/s13054-019-2351-7
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-10-31):** `TBD -> Yes`, priority 3: NCHS's national sample of emergency department visits, open yearly files 1992-2022 with triage vitals, reasons for visit and the disposition; Raita et al. 2019 used 135,470 adult visits of 2007-2015 to predict hospitalization and critical care at triage, a direct use case on a strong source.
- Source: NCHS, National Hospital Ambulatory Medical Care Survey, emergency department public-use files (ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NHAMCS/: one ED file per year 1992-2022; ed2022.zip is 37.3 MB unzipped, documented in doc22-ed-508.pdf). The 2022 readme: the data are for "statistical reporting and analysis only", may not be linked to identifiable data, and "the application of weights to the sample data is REQUIRED" for national estimates. As published: one row per sampled ED visit (the count per year not checked).
- Use case: a triage nurse at arrival assigns the priority and anticipates admission; Raita et al. 2019 frame exactly this, against the Emergency Severity Index as the reference; fit direct for the triage items; regime temporal by survey year (or grouped by hospital, if a masked hospital code ships: to check).
- Siblings and duplicates: `mimic_iv_ed_triage` (unscreened; one Boston hospital 2011-2019, credentialed access): the same task from another source; `hospital_patient_data` (`TBD -> 2nd Tier`, unknown source), the record it was found next to; `ed_uti_urine_culture_prediction`, `curial_covid_ed_triage`, `pecarn_pediatric_head_trauma_citbi`: other ED tasks. No duplicate. External collections: none found.
- Better data: found as a related task next to `hospital_patient_data`; no further search this round.
- Papers and pages: Raita, Goto, Faridi, Brown, Camargo and Hasegawa, "Emergency department triage prediction of clinical outcomes using machine learning models", Crit Care 23:64, 2019 (doi 10.1186/s13054-019-2351-7; abstract read): adults, 2007-2015; critical care (ICU admission or in-hospital death) 2.1%, hospitalization (direct admission or transfer) 16.2%; predictors "routinely available triage data" (demographics, triage vital signs, chief complaints, comorbidities); a 70/30 split; AUC 0.86 and 0.82 for a deep network against 0.74 and 0.69 for the ESI reference.
- Metric: Raita et al. report the AUC and the net benefit of decision curves, two criteria (MET-5), so the fallback `roc_auc`, which is also their headline; inputs none.
- Risks for /add-dataset: keep only triage-time items (drop diagnoses, tests, procedures, medications, providers, wait and visit times; LEAK-10, USE-3); the triage level is a nurse's reading and the study's reference model, a call whether it is an input; build the target from the disposition items (admit, transfer, ICU, died); items and codes change over the years, so pick a span and harmonise; the 2020-2022 pandemic years; the survey design (weights, hospitals sampled in clusters); the terms forbid re-identification (no criterion, EV-4).
- Priority: gap 0, use case + (a published triage-prediction study with the ESI as its reference), source + (NCHS, documentation per year), shape + (tens of thousands of visits a year, mixed types, many years), risk - (post-triage columns to drop, yearly files to harmonise).

**Assessment (AI, 2026-10-31):** a candidate from the data-scouting run of 2026-10-30/31, not screened yet. Found through a related task next to `hospital_patient_data`.
- as published: one row per sampled ED visit, roughly 15,000-35,000 visits per survey year (count not checked per year); Raita et al. 2019 (Critical Care 23:64) used 135,470 adult ED visits from 2007-2015 with ...; target: hospitalization (direct admission or transfer; 16.2% in Raita et al.) or critical care (ICU admission or in-hospital death; 2.1%); the files also carry the ...; access: open.
- Why: A strong federal source in the record's domain (patient flow in a hospital) with a decision-linked target known only after the visit and predictors known at triage; the record itself has no good target and an unknown source.
- Adds: A traceable, national, multi-year visit-level dataset; a temporal split by survey year is natural. Checks for screening: the survey weights and sampling design, the 2020-2022 pandemic years, and NCHS terms of use (statistical use only, no re-identification).

**BioGAPs Audit Note (AI, 2026-12-29):** Maps BioGAPs `EHR_CDC_NHAMCS_ED_CODES` (86,833 x 703, CDC/NCHS NHAMCS ED 2018-2022, primary `admitted_hosp_or_icu` 12.19% pos = 10,584). CRITICAL TRIPLE POST-TRIAGE LEAKAGE WRINKLE (`LEAK-10`, `USE-3`, `USE-4`, `CLEAN-14`): Whereas this upstream screening warned to keep strictly triage-time items, the BioGAPs parquet ships three post-triage blocks that dominate target correlation: (1) `n_ed_meds_given` (`r=0.3303`), `n_ed_rx_classes_given` (`r=0.3272`), and 117 `rx_ed_mcat_*` ED-administered medications (`r` up to 0.2676, given during ED workup); (2) `n_ed_diagnoses` (`r=0.2017`), 300+ `icd10_*` final ED diagnoses (`icd10_N17` AKI `r=0.190`, `icd10_A41` Sepsis `r=0.177`), and diagnosis-derived `injury_flag`; (3) 12 `hx_*` chronic-condition boxes + `tot_chronic_conditions` (`r=0.3011`) — the exact Census-FR chart-abstraction leak removed under `LEAK-10` on shipped sibling `nhamcs_ed_death_after_triage` (Lennart 2026-12-01, Review issue 5 B: within every triage level 1-4, zero-`hx` rate is 22-31 pp lower in admitted vs discharged visits, e.g. Triage 3: 25.0% vs 52.4%). Coding/cleaning wrinkles: `triage_immediacy` mixes ordinal 1..5 (35.6%->1.6% admit) with `0.0` ('no triage', 2,568 rows, 8.7% admit), `7.0` ('no nursing triage', 3,907 rows, 10.3% admit), and 22,248 NaN — MUST be decoded/categorical, never numeric (`CLEAN-14`); clean `temp_f > 107.0` (max 109.9) and `resp_rate > 90` (max 120) per `nhamcs_ed_death_after_triage` (`CLEAN-11`); drop secondary `admitted_icu`, weights (`patwt`, `survey_weight_adjusted`, `cstratm`, `cpsum`), and IDs (`encounter_id`, `hosp_id`, `psu_block`). Stripping all post-triage blocks leaves a clean triage-time ED hospitalization benchmark (~240 RFV + vitals + triage across 5 survey years 2018-2022) ready for Stage 2 build.

## Review

**Outcome:** added. Strictly triage-time CDC/NCHS NHAMCS emergency department hospitalization benchmark (`86,833` visits across `2018-2022`, `239` triage features after stripping `453` post-triage diagnosis, medication, and chronic-condition columns, LightGBM ROC AUC `0.837` vs `age_years` `0.719`, zero probe flags); the AI recommends shipping it.

**Main points:** Confirm the `splits_train_under_half` exception on the `2020` test window (`45.8%` train), matching shipped sibling `nhamcs_ed_death_after_triage`.

**Record judgment:** valid. Stripping all post-triage blocks, decoding `triage_immediacy` (`0` and `7` non-ordinal codes), and cleaning vital outliers reproduces the Raita et al. (2019) triage discrimination (`0.837`) with zero leak or task probe flags.

**Issues for the curator:**

1. **Approve the curator exception for the 2020 test window training on `45.8%` of rows (`L-ORDER.exception`)?**

   * **Problem:**
     - The `2018-2022` extract contains five annual NHAMCS sampling rounds, so testing three annual windows (`2020`, `2021`, `2022`) puts `2020` at `45.8%` training data (`39,767` of `86,833` visits), `4.2` percentage points below the `50%` floor[^1].
     - Shipped sibling `nhamcs_ed_death_after_triage` granted the same exception (`49.996%` and `39.5%`) to keep full annual NHAMCS rounds across the pandemic shift; `2021` and `2022` train on `62.9%` and `81.6%`, and LightGBM scores ROC AUC `0.837` across all three years.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Three annual windows `2020-2022` with exception (implemented) | evaluates three full NHAMCS sampling rounds covering pandemic shift | three test windows with 1,952-2,121 positives each; consistent with `nhamcs_ed_death_after_triage` | 2020 window trains on 45.8% (<50%) |
     | B | Two annual windows `2021-2022` only | drops 2020 test window | every window trains on >62% | only two test windows (below 3-window minimum) |

   * **Recommendation:** A, matching the precedent on `nhamcs_ed_death_after_triage`. **Decision:** A or B?

   [^1]: **SPLIT-14** (Should) and **SPLIT-33** (Should): a small exception below 50% training share requires explicit curator sign-off to maintain three full sampling rounds.
