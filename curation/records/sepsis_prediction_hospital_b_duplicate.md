---
unique_name: sepsis_prediction_hospital_b_duplicate
name: PhysioNet/Computing in Cardiology Challenge 2019 — Hospital B 24-Hour Landmark Sepsis Slice (Duplicate of sepsis_prediction; BioGAPs CL1_PHYSIONET_2019_HOSP_B)
checked_by:
- AI (UNVERIFIED)
suggestion: 'No'
decision_markers:
- Duplicate
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Time: Within Entity'
- 'Target: Varying Delay'
collections:
- BioGAPs
original_source: Other
year: '2019'
collection_period: 2010s
domain: medical & healthcare
problem_type: Binary Classification
original_data_state: Other
source_links:
- https://physionet.org/content/challenge-2019/1.0.0/
- https://doi.org/10.1097/CCM.0000000000004145
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`Duplicate`, `PROV-6`): Hospital B slice of the PhysioNet/CinC Challenge 2019 (`CL1_PHYSIONET_2019_HOSP_B`, 12,917 adult ICU stays >=30h summarized at hour 24, 614 future sepsis cases = 4.75%); the shipped canonical dataset `sepsis_prediction` (`datasets/_dev/tabarena-v0pt2/sepsis_prediction_1m/dataset.py`, `Yes`, Lennart & Andrej) ALREADY pools BOTH Hospital A and Hospital B at full hourly resolution (40,336 stays, 1,552,210 patient-hours) with the challenge's exact `normalized_early_detection_utility` metric. Keeping Hospital A under `sepsis_prediction` and Hospital B as a standalone candidate would be asymmetric under `PROV-6` (`heart_disease` precedent).
- Source: Reyna, Josef, Jeter et al., "Early Prediction of Sepsis From Clinical Data: The PhysioNet/Computing in Cardiology Challenge 2019", Critical Care Medicine 48(2):210-217 (2020, doi 10.1097/CCM.0000000000004145); PhysioNet v1.0.0 (2019, CC BY 4.0 / ODC-BY open access). As materialized in BioGAPs `CL1_PHYSIONET_2019_HOSP_B` (`12,917 x 181` parquet): one row per adult ICU stay from Hospital B with `LOS >= 30h` and zero positive `SepsisLabel` at `ICULOS <= 24h` (clinical onset >30h); 175 24h summary features (`count`, `last`, `mean`, `min`, `max` of vitals/labs + demographics/ICU unit); target `sepsis_after_window` (614 pos = 4.75%). Uniquely retains `etco2_*` measurements (17.5% non-null in Hospital B vs 100% NaN in Hospital A).
- BioGAPs Hospital B wrinkles logged for BioGAPs back-port: (1) BioGAPs cohort filter `LOS >= 30h` selects on post-landmark stay length (`USE-5`/`LEAK-22`); (2) confirmed recording outliers: `fio2_max` up to 4000 (`14` rows >1.0, `7` <0.2), `temp_max` up to 50.0 (`1` row >43), `resp_max` up to 100 (`17` rows >70) (`CLEAN-11`); (3) redundant `unit1`/`unit2` duplicating `icu_unit`; drop `record_id`, `hospital`, `cohort`, `max_observation_hour`.
- Reject check (AI, 2026-12-29): confirmed. `sepsis_prediction_1m/dataset.py` explicitly loads all 40,336 stays from both Hospital A (`Patient_ID <= 100,000`) and Hospital B (`Patient_ID > 100,000`) with a `Hospital` feature column. All Hospital B patients in `CL1_PHYSIONET_2019_HOSP_B` are a strict subset of `sepsis_prediction_1m`, re-framed as a 24h landmark summary of the same sepsis onset signal (`PROV-6`). If the curator ever wants a 24h stay-level cross-hospital shift benchmark (Hospital A -> Hospital B), both hospitals would be argued together as one symmetric sibling task (`PROV-7`).
- Siblings and duplicates: `sepsis_prediction` (`Yes`, canonical record holding both Hospitals A & B in `sepsis_prediction_1m`); `sepsis` (`No`, `Duplicate`); `physionet_challenge_2012_icu_mortality` (different MIMIC-II cohort/target). External collections: BioGAPs (`CL1_PHYSIONET_2019_HOSP_B`).

## Reference

@article{reyna2020early,
  title={Early prediction of sepsis from clinical data: the PhysioNet/Computing in Cardiology Challenge 2019},
  author={Reyna, Matthew A and Josef, Christopher S and Jeter, Russell and Shashikumar, Supreeth P and Westover, M Brandon and Nemati, Shamim and Clifford, Gari D and Sharma, Ashish},
  journal={Critical Care Medicine},
  volume={48},
  number={2},
  pages={210--217},
  year={2020},
  doi={10.1097/CCM.0000000000004145}
}
