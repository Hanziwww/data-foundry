---
unique_name: biogaps_distill_meps_rule_phenotypes
name: 'BioGAPs Distillation Teacher: AHRQ MEPS Year-1 ICD-10-CM + Multum Rx Rule-Based Phenotypes (Panels 23-27)'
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
- Non-IID (Temporal)
- Multi-target
collections:
- BioGAPs
original_source: GOV Website
year: '2023'
collection_period: 2018-2023
domain: medical & healthcare
required_split:
- Temporal (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`No Good Target / Scientific Discovery`, `SEL-5`, `SEL-7`, `PROV-6`, `BIO-DISTILL`): isolated BioGAPs rule-distillation teacher whose 6 targets (`rule_t2d`, `rule_htn`, `rule_asthma_copd`, `rule_ihd_chd`, `rule_hyperlipidemia`, `rule_depression_anxiety`) are deterministic Year-1 ICD-10-CM + Multum Rx boolean rules (`SEL-5`) representing concurrent already-diagnosed chronic conditions (`SEL-7`), while the prospective Year-2 MEPS utilization outcomes are already covered by `meps_total_healthcare_expenditure` and `meps_icd10_rx_timelines_utilization` (`PROV-6`).
- Source: AHRQ Medical Expenditure Panel Survey (MEPS) Panels 23–27 (2018–2023, Federal Public Domain); BioGAPs `DISTILLATION/MEPS_RULE_PHENOTYPES` (`34,573` adults across 5 panels × `453` non-rule survey inputs in `meps_rule_phenotypes_nonrule_inputs.parquet`, `6` Year-1 ICD-10/Rx rule teacher phenotypes, and Year-2 independent gold utilization `gold_y2_any_inpatient_or_er` [`6,169/34,573 = 17.8%`]).
- Why out (`SEL-5`, `SEL-7`, `PROV-6`, `BIO-DISTILL`): (1) The module's defining task is distilling 6 deterministic Year-1 ICD-10 + Rx computable-phenotype rules (`SEL-5`), strictly isolated under BioGAPs Anti-Circularity Rules 1–5; (2) even after stripping definitional ICD-10/Rx codes (`nonrule_inputs`), predicting concurrent Year-1 chronic disease diagnoses (`gold_diabdx`, `gold_hibpdx`, etc.) from Year-1 self-reported survey answers fails `SEL-7` (already-known diagnoses, cf. `cdc_diabetes_health_indicators`); (3) the genuine prospective Year-2 outcomes (`gold_y2_any_inpatient_or_er`, `gold_y2_high_utilization_top10`) already live in `meps_total_healthcare_expenditure` (`CL3_MEPS_LONGITUDINAL`) and `meps_icd10_rx_timelines_utilization` (`EHR_MEPS_ICD10_RX_TIMELINES`) (`PROV-6`). The full rule-distillation specification is preserved separately.
- Split: temporal across Panels 23–27 (2018–2023) or regional holdout (`4` US Census regions); not a standalone Data Foundry v2 task.
- Siblings and duplicates: `meps_total_healthcare_expenditure`, `meps_icd10_rx_timelines_utilization`, `meps_health_expenditure`, `meps_total_health_expenditure` (`PROV-6` for Year-2 MEPS utilization). External collections: BioGAPs (`MEPS_RULE_PHENOTYPES` / `TEACHER_MEPS_RULE_PHENOTYPES`).
- Better data: none sought (rejected as isolated Year-1 rule distillation teacher under `SEL-5`/`SEL-7`/`PROV-6`).
- Papers and pages: AHRQ MEPS Longitudinal Data Files documentation (Panels 23–27).
- Metric: rule-distillation fidelity + gold PPV/AUROC inside BioGAPs distillation track only.
- Risks for /add-dataset: rejected under `SEL-5`, `SEL-7`, `PROV-6`, `BIO-DISTILL`; note survey weights `longwt`/`varstr`/`varpsu` must never enter `X` (`LEAK-41`/`MET-16`).

## Reference

@misc{ahrq2023meps,
  title={Medical Expenditure Panel Survey (MEPS) Longitudinal Data Files, Panels 23--27 (2018--2023)},
  author={{Agency for Healthcare Research and Quality (AHRQ)}},
  year={2023},
  howpublished={U.S. Department of Health and Human Services, Federal Public Domain},
  url={https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp}
}
