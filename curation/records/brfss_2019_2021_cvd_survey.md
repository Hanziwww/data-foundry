---
unique_name: brfss_2019_2021_cvd_survey
name: CDC BRFSS 2019 & 2021 Cross-Sectional Cardiovascular Disease Survey (BioGAPs CL3_CDC_BRFSS_SURVEY)
checked_by:
- AI (UNVERIFIED)
suggestion: 'No'
decision_markers:
- No Good Target / Scientific Discovery
tags:
- AI-Filled (Verify)
- Survey
- 'Samples: Over Time'
- 'Time: Dated'
collections:
- BioGAPs
original_source: GOV Website
year: '2020'
collection_period: 2019, 2021
domain: medical & healthcare
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://www.cdc.gov/brfss/annual_data/annual_2019.html
- https://www.cdc.gov/brfss/annual_data/annual_2021.html
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`No Good Target / Scientific Discovery`, `SEL-7`, `BIO-CC`): cross-sectional CDC BRFSS telephone survey (2019 & 2021 waves, 832,603 respondents) where the target `cvd_mi_chd` (8.50% pos) is a retrospective lifetime self-reported diagnosis (`CVDINFR4`/`CVDCRHD4`: "(Ever told) you had a heart attack / angina or coronary heart disease?") asked in the SAME interview as the predictors; exact same `SEL-7` failure that retired `cdc_diabetes_health_indicators` (CC 2026-10-15, Lennart) and rejected `brfss_2023_chronic_conditions` (2026-12-02).
- Source: CDC Behavioral Risk Factor Surveillance System (BRFSS) 2019 (`405,536` kept rows, 8.87% pos) and 2021 (`427,067` kept rows, 8.15% pos) Annual Public-Use Survey Data (US federal public domain). As materialized in BioGAPs `CL3_CDC_BRFSS_SURVEY` (`832,603 x 46` parquet): demographics, BMI/height/weight, smoking/alcohol, healthcare access, vaccination, and disability items predicting self-reported lifetime MI/CHD (`cvd_mi_chd`).
- Evidence (`EV-1`, `SEL-7` measured on BioGAPs parquet 2026-12-29): the strongest correlates of `cvd_mi_chd` are post-diagnosis disabilities and secondary-prevention healthcare utilization (`diff_walk` r=0.208, `employment` r=0.207, `pneumonia_shot` r=0.168, `diff_alone` r=0.119, `diff_dress` r=0.112). Respondents were diagnosed years before the telephone interview, so features describe post-MI life and treatment rather than pre-event risk, and undiagnosed CVD patients sit in the negative class — no clinical decision acts on predicting a diagnosis the patient already knows.
- Additional BioGAPs-side wrinkles logged for BioGAPs back-port: (1) `alc_binge_days` contains 87 impossible rows >30 days in past 30 days, including 36 rows at `76.0` (uncleaned BRFSS top-code, `CLEAN-11`); (2) complex survey weights (`llcpwt`, `ststr`, `psu`, `survey_weight_adjusted`) must never enter X (`MET-16`, `LEAK-41`).
- Reject check (AI, 2026-12-29): confirmed. Unlike NHANES (`nhanes_1999_2018_mortality_lmf`) and NHIS (`nhis_2006_2015_mortality_lmf`), BRFSS has NO physical examination, NO objective biomarker/lab label, and NO public National Death Index mortality linkage — every chronic condition in BRFSS is retrospective "(Ever told)". Cannot be re-targeted to a valid prospective outcome.
- Siblings and duplicates: `brfss_2023_chronic_conditions` (`No`, `SEL-7`, explicitly citing `CVDINFR4`); `cdc_diabetes_health_indicators` (`No`, Lennart 2026-10-15, `SEL-7`); `diabetes_2`, `stroke_prediction`, `hypertension` (older BRFSS cuts, all `No`). Better prospective national survey data: `nhanes_1999_2018_mortality_lmf` and `nhis_2006_2015_mortality_lmf` (both linked to objective future NDI deaths).

## Reference

@misc{cdc2020brfss,
  author={{Centers for Disease Control and Prevention (CDC)}},
  title={{Behavioral Risk Factor Surveillance System Survey Data (2019 and 2021)}},
  year={2020},
  publisher={U.S. Department of Health and Human Services, Centers for Disease Control and Prevention},
  howpublished={\url{https://www.cdc.gov/brfss/annual_data/annual_2019.html}}
}
