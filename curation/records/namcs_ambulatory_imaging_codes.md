---
unique_name: namcs_ambulatory_imaging_codes
name: CDC/NCHS NAMCS Office-Based Ambulatory Visits — Diagnostic Imaging Order Prediction (2016, 2018-2019; BioGAPs EHR_CDC_NAMCS_AMB_CODES)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Survey
- 'Samples: Over Time'
- 'Time: Dated'
- 'Entities: Recur'
collections:
- BioGAPs
original_source: GOV Website
year: '2020'
collection_period: 2016, 2018-2019
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NAMCS/
- https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Dataset_Documentation/NAMCS/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: CDC/NCHS National Ambulatory Medical Care Survey (NAMCS) office-based physician visits (2016, 2018, 2019 — 2017 was never released publicly; 31,368 visits across 1,571 physicians) predicting `any_diagnostic_imaging` (13.48% pos = 4,229); rich national ambulatory RFV + continued-medication + vital dataset, but BioGAPs includes 386 end-of-visit `icd10_*` billing diagnoses (`LEAK-10`) that must be stripped, and the target predicts a clinician ordering decision rather than a clinical patient outcome (`USE-5`, approximate fit).
- Source: CDC/NCHS National Ambulatory Medical Care Survey (NAMCS) Public-Use Office-Based Physician Visit Files for 2016 (`13,165` visits, 14.20% pos), 2018 (`9,953`, 12.64%), and 2019 (`8,250`, 13.36%) (US federal public domain with NCHS DUA statistical-use notice `NCHS_DUA_NOTICE.txt`, `EV-4`). As materialized in BioGAPs `EHR_CDC_NAMCS_AMB_CODES` (`31,368 x 832` parquet): 238 Reason-for-Visit (`rfv_*`) flags, 173 prior continued Multum Rx classes (`rx_cont_mcat_*`, new prescriptions already excluded by BioGAPs), 386 same-visit 3-char `icd10_*` diagnosis flags, vitals/BMI, demographics, specialty, payer, and physician/PSU identifiers; primary target `any_diagnostic_imaging` (4,229 pos = 13.48%).
- Use case: at outpatient clinic check-in (from chief complaints, continued medications, vitals, specialty, and visit reason), a clinic operations or imaging-resource scheduler estimates whether a visit will require diagnostic imaging (X-ray, CT, MRI, ultrasound) for pre-authorization or same-day slot allocation; fit approximate because the target is the physician's ordering behavior (which varies widely by clinician practice style) rather than an independent clinical outcome (`USE-5`, `USE-8`). Collection: `Samples: Over Time` across 3 non-contiguous survey years (2016, 2018, 2019; `Time: Dated`), visits clustered within 1,571 sampled physicians (`Entities: Recur`, `physician_id` == `psu_block` 1:1); type `Survey` (`SPLIT-34`).
- Split: leaf `L-PLACE.groups` (Grouped · `UnseenGroup` on `physician_id`, 1,571 physicians) because 3 non-contiguous years (2016/2018/2019) cannot form 3 temporal test windows above the 50% training floor (`SPLIT-14`: 2019 trains on 73.7%, 2018 on 42.0%) AND clinician ordering habits cluster visits within physician (`SPLIT-29`).
- Siblings and duplicates: `nhamcs_ed_hospitalization` and `nhamcs_ed_death_after_triage` are NCHS's separate Emergency Department survey (NHAMCS, distinct population & clinical setting); no existing NAMCS record in `curation/records/`. External collections: BioGAPs (`EHR_CDC_NAMCS_AMB_CODES`).
- Better data: none open and larger for US national outpatient clinic chief-complaint + continued-medication imaging utilization (2017 was withheld by NCHS; post-2019 NAMCS shifted to health centers).
- Papers and pages: NCHS NAMCS 2016/2018/2019 Public-Use Documentation; BioGAPs `EHR_CDC_NAMCS_AMB_CODES` forensic parquet audit (2026-12-29).
- Metric: none fixed by NCHS; fallback `roc_auc` (`MET-1`, `MET-8`); unweighted (survey weights `patwt`, `survey_weight_adjusted`, `cstratm`, `cpsum` excluded from X per `MET-16`).
- Risks for /add-dataset (verified on parquet, 2026-12-29):
  (1) CRITICAL SAME-VISIT TIMING LEAK (`LEAK-10`, `USE-3`, `USE-4`): the 386 `icd10_*` end-of-visit billing diagnoses + `n_amb_diagnoses` include diagnoses confirmed BY or assigned concurrently with the imaging order (e.g., `icd10_M25` joint disorder r=0.115, `icd10_S82` fracture r=0.085, `icd10_M17` knee OA r=0.073, `icd10_N20` kidney calculus r=0.069) — MUST strip all 386 `icd10_*` and `n_amb_diagnoses` in Stage 2 `_clean`! Also strip `tot_chronic_conditions` (chart-abstracted like NHAMCS, Lennart 2026-12-01 precedent on `nhamcs_ed_death_after_triage`);
  (2) strip secondary same-visit order targets `any_blood_lab_ordered` (r=0.092) and `specialist_referral_out` (r=0.093) (`LEAK-10`);
  (3) strip redundant `speccat` (exact 1:1 map of `specialty_group`), `psu_block` (1:1 with `physician_id`), survey weights (`patwt`, `survey_weight_adjusted`, `cstratm`, `cpsum`), `encounter_id`, `era`;
  (4) verify `rfv_*` + `rx_cont_mcat_*` + vitals (~430 clean pre-order features) signal cleanly in Stage 2 probes.
- Priority: gap 0 (medical & healthcare and binary not thin), use case 0 (predicting clinician imaging order rather than patient health outcome, `USE-5`), source + (CDC/NCHS NAMCS), shape + (31,368 visits, 1,571 physicians, ~430 clean pre-order RFV/continued-Rx/vital features), risk - (386 end-of-visit `icd10_*` diagnoses + `tot_chronic_conditions` must be stripped, 2017 missing, NCHS DUA note).

## Review

**Outcome:** added. CDC/NCHS NAMCS outpatient check-in diagnostic imaging benchmark (`31,368` visits across `1,571` physicians, `431` check-in features after stripping `386` end-of-visit ICD-10 diagnoses and concurrent orders, LightGBM ROC AUC `0.779` vs single feature `0.602`, zero probe flags); the AI recommends Tier 2.

**Main points:** Confirm physician-grouped splits (`probe group` split gap `+0.022`) and Tier 2 placement given clinician-ordering target framing.

**Record judgment:** valid. Stripping all end-of-visit `icd10_*` billing codes, `tot_chronic_conditions`, and concurrent lab/referral orders still yields strong multi-feature lift (`+0.177` ROC AUC over single feature), and the `+0.022` IID-vs-grouped gap proves physician grouping is essential.

**Issues for the curator:**

1. **Keep physician-grouped outpatient imaging order prediction in Tier 2?**

   * **Problem:**
     - The target (`any_diagnostic_imaging`, `13.5%` positive) is a clinician's ordering decision rather than an independent patient health outcome, motivating approximate fit and Tier 2 placement[^1].
     - Holding `1,571` physicians out whole prevents `+0.022` ROC AUC inflation from memorizing physician practice styles (IID `0.804` vs grouped `0.782`), while LightGBM still achieves `0.779` against `0.602` for any single check-in feature.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in Tier 2 with physician grouping (implemented) | ships check-in RFV + continued-Rx + vitals radiology ordering benchmark | clean check-in boundary, proven `+0.022` group-leak prevention, strong `+0.177` lift | clinician ordering behavior rather than clinical endpoint; 2017 survey missing |
     | B | Reject as clinician-behavior target | removes from benchmark collection | restricts medical tasks strictly to biological patient outcomes | loses national ambulatory clinic check-in resource-planning task |

   * **Recommendation:** A, kept in Tier 2 with approximate fit documented transparently. **Decision:** A or B?

   [^1]: **USE-5** (Should) and **SPLIT-29** (Must): clinician ordering targets carry approximate fit and require clinician-grouped evaluation across unseen practices.

## Reference

@misc{nchs2020namcs,
  author={{National Center for Health Statistics (NCHS), Centers for Disease Control and Prevention}},
  title={{National Ambulatory Medical Care Survey (NAMCS) Public Use Data Files, 2016, 2018, and 2019}},
  year={2020},
  howpublished={\url{https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NAMCS/}}
}
