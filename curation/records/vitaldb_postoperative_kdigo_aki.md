---
unique_name: vitaldb_postoperative_kdigo_aki
name: VitalDB End-of-Surgery Postoperative KDIGO Acute Kidney Injury Cohort (BioGAPs CL1_VITALDB_POSTOP_KDIGO_AKI)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Fixed Delay'
collections:
- BioGAPs
original_source: Other
year: '2022'
collection_period: Aug 2016 - Jun 2017
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1038/s41597-022-01411-5
- https://physionet.org/content/vitaldb/1.0.0/
- https://vitaldb.net/dataset/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: end-of-surgery prediction of postoperative KDIGO acute kidney injury (AKI) across 4,045 unique non-cardiac surgical patients at Seoul National University Hospital (VitalDB v1.0.0, 292 AKI events = 7.22%); distinct clinical decision and feature horizon (`PROV-7`) from `vitaldb_postoperative_icu_admission`, combining pre-op labs/demographics with intra-op hemodynamics, fluids, and drugs (excluding intra-op creatinine/BUN/eGFR).
- Source: Lee, Jung et al., "VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients", Scientific Data 9:279 (2022, doi 10.1038/s41597-022-01411-5); PhysioNet v1.0.0 (DOI 10.13026/czw8-9p62, CC BY 4.0) / vitaldb.net (CC BY-NC-SA 4.0 noted under `EV-4`). As materialized in BioGAPs `CL1_VITALDB_POSTOP_KDIGO_AKI` (`4,045 x 206` parquet): deduplicated to 1 case per unique `subject_id` among VitalDB surgeries with both pre-op baseline creatinine (`dt <= 0`) and postoperative creatinine within 7 days; 200 pre-op + intra-op features (demographics, ASA, operation/anesthesia, pre-op labs, intra-op blood loss, fluids, transfusions, vasopressors, airway/line metrics; intra-op Cr/BUN/eGFR excluded); target `kdigo_aki_any` (292 pos = 7.22%, KDIGO creatinine rise >=0.3 mg/dL within 48h or >=1.5x baseline within 7d).
- Use case: at the end of non-cardiac surgery, an anesthesiologist or surgical intensivist flags patients at high risk of postoperative KDIGO AKI to initiate nephroprotective bundles (fluid optimization, avoiding nephrotoxins, closer creatinine/urine monitoring, nephrology consult); fit approximate because eligibility requires a postoperative creatinine draw (surgeries without post-op labs are excluded, `Selection Bias` / ascertainment bias, `USE-8`). Collection: `Samples: Over Time` (Aug 2016 - Jun 2017 at one hospital), calendar dates stripped (`Time: Lost`; `case_id` rank correlation with `kdigo_aki_any` rho=-0.021, p=0.19), KDIGO 7-day postoperative window (`Target: Fixed Delay`), 1 surgery per patient; type `Clinical Study` (`SPLIT-34`).
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) because VitalDB is a single hospital (`CLI.meets` later patients at the same center), calendar dates are withheld (`CLI.dated` no), and `case_id` is undocumented as time (`ORDER.order`); open: test `case_id` order drift in Stage 2 (`SPLIT-22`) and `AssumedStationaryRelation` for 10-month surgical cohort.
- Siblings and duplicates: `vitaldb_postoperative_icu_admission` (`TBD -> Yes`, priority 2) shares 4,045/4,045 cases (`CL1_VITALDB_OPEN` has 6,090 unique subjects; `V1.postop_aki` agrees with `V2.kdigo_aki_any` on 4,036/4,044 cases) — distinct target and prediction point (pre-op ICU triage vs end-of-surgery KDIGO AKI with intra-op features, `PROV-7`); `vitaldb_inhospital_mortality` (`TBD -> 2nd Tier`, only 57 deaths); `elaia1_aki_progression` (inpatient AKI progression, different source/cohort); `inspire_surgical_case_duration` (same hospital 2011-2020, credentialed, check `PROV-4` overlap). External collections: BioGAPs (`CL1_VITALDB_POSTOP_KDIGO_AKI`).
- Better data: INSPIRE (Seoul National University Hospital, ~130,000 surgeries 2011-2020, credentialed PhysioNet access) and MOVER (UC Irvine, 64,354 surgeries) are larger perioperative databases, though neither has an open uncredentialed KDIGO AKI benchmark table ready; no larger open-access perioperative AKI dataset found.
- Papers and pages: Lee et al. 2022 (Sci Data 9:279); PhysioNet VitalDB v1.0.0 page; BioGAPs `CL1_VITALDB_POSTOP_KDIGO_AKI` schema report & parquet audit (2026-12-29).
- Metric: none fixed by the VitalDB data paper (no canonical prediction task declared); fallback `roc_auc` (`MET-1`, `MET-8`); inputs none.
- Risks for /add-dataset: (1) 2 confirmed severe `intraop_rbc` unit-coding errors (`case_id 3665`: `intraop_rbc=800` with EBL 400 mL; `case_id 5505`: `intraop_rbc=400` with EBL 350 mL — mL entered instead of RBC units, p99=8; set to missing or repair under `CLEAN-11`); (2) `lmasize` is 99.88% NaN (5 non-null); (3) `baseline_cr == preop_cr` on 93.3% of rows (near-duplicate); (4) strip secondary targets `kdigo_aki_stage`, `kdigo_aki_stage2_3` and IDs `subject_id`, `case_id`, `cohort` (`LEAK-10`); (5) cohort requires post-op creatinine (`Selection Bias`, `USE-8`); (6) CC BY-NC-SA 4.0 / CC BY 4.0 terms noted (`EV-4`).
- Priority: gap 0 (medical & healthcare and binary not thin), use case + (concrete end-of-surgery AKI prevention decision), source + (Sci Data 2022, PhysioNet VitalDB), shape + (4,045 unique patients, ~195 rich pre-op + intra-op features), risk - (post-op lab ascertainment bias, 2 `intraop_rbc` unit errors, 100% subject overlap with `vitaldb_postoperative_icu_admission`).

## Review

**Outcome:** added. End-of-surgery VitalDB KDIGO AKI cohort (`4,045` unique patients, `194` pre-op and non-renal intra-op features, random forest ROC AUC `0.870` vs single feature `0.806`, zero probe flags); the AI recommends shipping it.

**Main points:** Confirm shipping this end-of-surgery AKI endpoint alongside pre-operative ICU admission from the same VitalDB database.

**Record judgment:** valid. Distinct clinical endpoint and later decision point (end of surgery with intra-operative hemodynamics, fluids, and non-renal labs) after repairing two `intraop_rbc` unit-coding errors (`400`/`800` mL) and dropping five duplicate lab columns.

**Issues for the curator:**

1. **Ship both VitalDB tasks (`vitaldb_postoperative_icu_admission` and `vitaldb_postoperative_kdigo_aki`)?**

   * **Problem:**
     - All `4,045` patients with paired pre- and postoperative creatinine also appear among the `6,090` patients in `vitaldb_postoperative_icu_admission`[^1].
     - The two definitions model distinct clinical outcomes (7-day KDIGO acute kidney injury at `7.2%` vs ICU admission at `18.1%`) at different moments (end of surgery with `194` features vs strictly pre-operative with `109` features).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Ship both sibling tasks (implemented) | keeps pre-op ICU allocation and end-of-surgery AKI monitoring | distinct clinical endpoints, decision moments, and feature sets; zero probe flags | shared underlying VitalDB surgical cohort |
     | B | Keep only one VitalDB task | drops one of the two definitions | eliminates subject overlap across the collection | loses either perioperative AKI or pre-op ICU triage |

   * **Recommendation:** A, as genuinely distinct perioperative tasks with documented source overlap. **Decision:** A or B?

   [^1]: **PROV-7** (Should): distinct targets and prediction moments from one medical database may coexist when the overlap is documented.

## Reference

@article{lee2022vitaldb,
  title={VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients},
  author={Lee, Hyung-Chul and Park, Yoonsang and Yoon, Soo Bin and Yang, Seong Mi and Park, Dongnyeok and Jung, Chul-Woo},
  journal={Scientific Data},
  volume={9},
  number={1},
  pages={279},
  year={2022},
  doi={10.1038/s41597-022-01411-5}
}
