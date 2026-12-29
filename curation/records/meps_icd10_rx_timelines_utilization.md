---
unique_name: meps_icd10_rx_timelines_utilization
name: AHRQ MEPS Longitudinal Panels 23-27 Year-1 ICD-10-CM + Multum Rx + Visit Timelines Predicting Year-2 ER/Inpatient Utilization (BioGAPs EHR_MEPS_ICD10_RX_TIMELINES)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Survey
- 'Samples: Over Time'
- 'Time: Dated'
- 'Target: Fixed Delay'
- 'Entities: Recur'
collections:
- BioGAPs
original_source: GOV Website
year: '2021'
collection_period: 2018-2023
domain: medical & healthcare
required_split:
- Temporal (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp
- https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_detail.jsp?cboPufNumber=HC-217
- https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_detail.jsp?cboPufNumber=HC-252
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: clean prospective 2-year longitudinal clinical-claims/timeline dataset from AHRQ MEPS Panels 23-27 (5 consecutive baseline years 2018-2022 -> outcome years 2019-2023, 34,573 persons in 20,602 households) predicting Year-2 emergency department or inpatient hospital utilization (`y2_any_inpatient_or_er`, 17.84% pos = 6,169) from Year-1 3-character ICD-10-CM diagnosis codes (328), Multum therapeutic Rx classes (90), and irregular visit-timeline features; directly mirrors prospective CMS-HCC care-management risk stratification (`USE-1`), with one verified Round-3 wrinkle (`rthlth_y1`/`mnhlth_y1` average Rounds 1-3) to strip in Stage 2.
- Source: Agency for Healthcare Research and Quality (AHRQ), Medical Expenditure Panel Survey (MEPS) Household Component Longitudinal Files + Medical Conditions, Prescribed Medicines, and Event Files for Panels 23 (2018-2019, `n=10,447`), 24 (2019-2020, `7,533`), 25 (2020-2021, `4,730`), 26 (2021-2022, `5,350`), and 27 (2022-2023, `6,513`) (US federal public domain; AHRQ DUA restricts to statistical reporting and analysis, no re-identification, `EV-4`). As materialized in BioGAPs `EHR_MEPS_ICD10_RX_TIMELINES` (`34,573 x 484` parquet): strictly Year-1 clinical codes (328 `icd10_*`, 90 `rx_mcat_*`), Year-1 encounter timeline statistics (`y1_visits_q1..q4`, `y1_visits_r1..r3`, inter-visit gaps, Shannon entropies — verified `y1_visits_r1+r2+r3 == y1_visits_q1+q2+q3+q4 == y1_total_encounters` on 100.0% of rows!), Year-1 spending (`y1_totexp_log1p`), and baseline demographics/limitations; primary target `y2_any_inpatient_or_er` (6,169 pos = 17.84%).
- Use case: at the end of a coverage year, a health plan, ACO, or care-management program predicts which enrollees will have an emergency-department visit or inpatient hospitalization in the coming year from their Year-1 diagnoses, medications, and outpatient utilization cadence, to target proactive care-management outreach (prospective CMS-HCC paradigm, Pope et al. 2004); fit approximate because MEPS self-reported education/income/functional-limitation items extend beyond pure administrative claims (`USE-8`). Collection: `Samples: Over Time` across 5 consecutive annual panels (2018-2022 baseline years, `Time: Dated`), fixed 1-year prospective outcome horizon (`Target: Fixed Delay`), persons clustered within 20,602 households (`Entities: Recur`, exact household key recovered via `subject_id[:-3]`, mean 1.68 persons/household); type `Survey` (`SPLIT-34`).
- Split: leaf `L-ORDER.windows` (Temporal across baseline years 2018-2022; 3 test panels 2020/2021/2022 train on 52.0%, 65.7%, 81.2% without gap) OR `L-PLACE.groups` (Grouped by household `DUID` = `subject_id[:-3]`, 20,602 households, matching Andrej's split on `meps_total_healthcare_expenditure` because one respondent reports for the entire household, HC-252 Sec. B 1.0); open: weigh 1-year outcome-maturity gap under `SPLIT-10` (with 1-year gap, 2020 trains only on 2018 = 30.2%, below 50% floor!) vs household grouping in Stage 2 `## Review`.
- Siblings and duplicates: `meps_total_healthcare_expenditure` (`TBD -> 2nd Tier`, Andrej; Panels 27-28 continuous dollar expenditure regression — distinct acute ER/inpatient binary outcome, 5 panels 2018-2022, and structured ICD-10 + Multum Rx + irregular visit-timeline modality, `PROV-7`); `meps_health_expenditure` (`TBD -> Yes`, priority 2, HC-251 spending regression); note 100% of `CL3_MEPS_LONGITUDINAL`'s 23,330 subjects (Panels 23, 24, 26) are a strict subset of this 34,573-subject table (`PROV-4`/`PROV-7` documented). External collections: BioGAPs (`EHR_MEPS_ICD10_RX_TIMELINES`).
- Better data: none open and public with linked multi-year US ICD-10-CM + Multum Rx + irregular outpatient/ED/IP event timelines (Medicaid/Medicare claims and Optum/MarketScan require paid DUAs; MEPS Panel 28 2023-2024 is a newer wave that can extend this series).
- Papers and pages: AHRQ MEPS HC-217 through HC-252 longitudinal documentation; Pope et al. 2004 (Health Care Financ Rev 25(4):119-141, PMC4194896); BioGAPs `EHR_MEPS_ICD10_RX_TIMELINES` forensic parquet audit (2026-12-29).
- Metric: none fixed by AHRQ; fallback `roc_auc` (`MET-1`, `MET-8`); unweighted for individual outreach ranking (survey weights `longwt`, `survey_weight_adjusted`, `varstr`, `varpsu` excluded from X per `MET-16`).
- Risks for /add-dataset (verified numerically on parquet, 2026-12-29):
  (1) VERIFIED ROUND-3 COMPONENT (`LEAK-10`): direct merge against `CL3_MEPS_LONGITUDINAL` proves `rthlth_y1` and `mnhlth_y1` are exact 3-round averages of Rounds 1, 2, AND Round 3 (`rthlth31_y1`, `rthlth42_y1`, `rthlth53_y1`; e.g., `(2+2+3)/3 = 2.3333`) — since MEPS Round 3 is interviewed in early Year 2 (HC-252 Sec. C 2.1.1 note 2), drop `rthlth_y1` and `mnhlth_y1` in Stage 2 `_clean` (whereas `y1_visits_r3` is verified strictly calendar Year-1: `r1+r2+r3 == q1+q2+q3+q4 == y1_total_encounters` on 100.0% of rows!);
  (2) household grouping (`DUID` = `subject_id[:-3]`, 20,602 households) MUST be respected if using CV or audited across temporal panels (`SPLIT-13`, `SPLIT-24`);
  (3) strip secondary Year-2 targets (`y2_high_utilization_top10`, `y2_log1p_totexp`, `y2_total_visits`), survey weights/design (`longwt`, `survey_weight_adjusted`, `varstr`, `varpsu`), IDs (`subject_id`, `panel_label`, `outcome_year`), and redundant `region`/`region_name` (`LEAK-10`, `MET-16`);
  (4) AHRQ statistical-use DUA noted (`EV-4`); COVID-19 disruption in Panel 24/25 (2020) documented in `splits_comment`.
- Priority: gap 0 (medical & healthcare and binary not thin), use case + (concrete prospective care-management / ER+inpatient risk outreach, CMS-HCC paradigm), source + (AHRQ MEPS linked longitudinal/conditions/Rx/events), shape + (34,573 persons, 5 consecutive baseline years 2018-2022, 460+ rich ICD-10 + Rx + timeline features), risk - (Round-3 average in `rthlth_y1`/`mnhlth_y1`, household clustering, 1-yr delay gap vs 5 panels, overlap with `meps_total_healthcare_expenditure`).

## Review

**Outcome:** added. Five-panel AHRQ MEPS `2018-2022` longitudinal EHR-code and encounter-timeline benchmark (`34,573` adults across `20,602` households, `469` strictly Year-1 ICD-10, Multum Rx, and visit-cadence features, random forest ROC AUC `0.739` vs single feature `0.695`, zero probe flags); the AI recommends shipping it.

**Main points:** Confirm three annual forward panel windows (`2020-2022`, zero cross-panel household overlap) without a 1-year outcome-maturity gap.

**Record judgment:** valid. Stripping Round-3-contaminated `rthlth_y1` and `mnhlth_y1` while retaining verified calendar-Year-1 `y1_visits_r1..r3` leaves a clean prospective acute-care risk benchmark (Probe 13 `|z| < 3`, zero probe flags).

**Issues for the curator:**

1. **Confirm three annual temporal windows (`2020`, `2021`, `2022`) without a 1-year outcome-maturity gap?**

   * **Problem:**
     - Inserting a 1-year outcome-maturity gap drops the `2020` panel's training share to `30.2%` (`2018` only), below the `50%` training floor and leaving only two test panels[^1].
     - Without the gap, baseline years `2020`, `2021`, and `2022` train on `52.0%`, `65.7%`, and `81.2%` of rows with verified zero household overlap across panels (`0` of `20,602` dwelling units recur across panels), and random forest scores ROC AUC `0.739` against `0.695` for total conditions alone.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Three annual panel windows, no gap (implemented) | evaluates 2020, 2021, 2022 forward with zero cross-panel household overlap | all three windows above 50% train; tests real COVID-19 utilization shift; zero probe flags | omits 1-year label-maturity lag |
     | B | Household-grouped CV across pooled 2018-2022 panels | groups on 20,602 MEPS dwelling units | standard 9 grouped splits | loses temporal shift evaluation across 2020-2022 |

   * **Recommendation:** A, because MEPS panels have zero cross-panel household overlap and temporal evaluation captures real year-to-year acute utilization drift. **Decision:** A or B?

   [^1]: **SPLIT-10** (Should) and **SPLIT-13** (Must): panel temporal splits with zero cross-panel household overlap preserve both temporal order and household separation.

## Reference

@misc{ahrq2021mepslong,
  author={{Agency for Healthcare Research and Quality (AHRQ)}},
  title={{Medical Expenditure Panel Survey (MEPS) Household Component Longitudinal Data Files, Panels 23--27 (2018--2023)}},
  year={2021},
  howpublished={\url{https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp}}
}
@article{pope2004risk,
  title={Risk adjustment of Medicare capitation payments using the CMS-HCC model},
  author={Pope, Gregory C and Kautter, John and Ellis, Randall P and Ash, Arlene S and Ayanian, John Z and Iezzoni, Lisa I and Ingber, Melvin J and Levy, Jesse M and Robst, John},
  journal={Health Care Financing Review},
  volume={25},
  number={4},
  pages={119--141},
  year={2004}
}
