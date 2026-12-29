---
unique_name: nhanes_1999_2018_mortality_lmf
name: CDC/NCHS Continuous NHANES 1999-2018 Exam & Lab Panels Linked to NDI 5-Year All-Cause Mortality (BioGAPs CL3_NHANES_1999_2018_LMF)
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
collections:
- BioGAPs
original_source: GOV Website
year: '2022'
collection_period: 1999-2018
domain: medical & healthcare
required_split:
- Temporal (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://www.cdc.gov/nchs/data-linkage/mortality-public.htm
- https://wwwn.cdc.gov/nchs/nhanes/
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct forensic inspection of the BioGAPs Tier-A parquet files, NOT from building a verified Data Foundry v2 dataset. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: prospective 5-year all-cause mortality across continuous CDC/NCHS NHANES exam & blood-lab cycles linked to the NCHS 2019 Public-Use Linked Mortality File (52,287 raw adults; 41,456 uncensored in 1999-2014 [2,850 deaths = 6.87%], zero retrospective diagnosis items); rich objective clinical exam + lab panel, but requires strict Stage-2 cleaning to remove the 2015-2018 right-censoring trap (`LEAK-24`), 20+ unconverted CDC sentinel columns (`7`/`9`/`77`/`99`), 28 constant/all-NaN cols, 19+ SI/conventional lab duplicates, survey weights, and NCHS perturbation indicator (`PROV-3`).
- Source: CDC/NCHS National Health and Nutrition Examination Survey (Continuous NHANES, 10 biennial cycles 1999-2000 through 2017-2018) linked to the NCHS 2019 Public-Use Linked Mortality Files (NDI follow-up through Dec 31, 2019; released 2022; US federal public domain with NCHS statistical-use DUA, `EV-4`). As materialized in BioGAPs `CL3_NHANES_1999_2018_LMF` (`52,287 x 210` parquet): adult MEC-examined participants with demographics, anthropometrics (`BMX*`), blood pressure, CBC, biochemistry, lipids, glucose/insulin, and zero `MCQ`/`DIQ`/`BPQ` retrospective self-reported diagnosis columns (verified 0 hits on parquet). Primary target `mort_5yr`: 41,858 observed, 10,429 `<NA>` (19.95%) across all cycles — critically, 10,288 of those 10,429 `<NA>` sit in 2015-2018!
- Use case: at a preventive primary-care check-up with routine exam and blood panel, a clinician estimates a patient's 5-year mortality risk to prioritize intensive preventive intervention and screening; fit approximate because NHANES is a national surveillance survey with public-use follow-up perturbation on a subset of decedents (`PROV-3`, exact precedent of `nhanes_cvd_mortality` and `framingham_heart_study_fhs`). Collection: `Samples: Over Time` across biennial cycles 1999-2018 with exact cycle recorded (`Time: Dated`), fixed 5-year mortality horizon (`Target: Fixed Delay`), 1 row per unique participant (`SEQN`); type `Survey` (`SPLIT-34`).
- Split: leaf `L-ORDER.windows` (Temporal on biennial `sddsrvyr` cycle across 1999-2014 [8 complete cycles], testing on the newest cycles) because the use case scores later cohorts (`SUR.meets`), cycle is dated (`ORDER.order`), and 8 cycles yield >=3 test windows above 50% train (`ORDER.windows`); open: 5-year outcome delay gap (`SPLIT-10` — a full 5-year gap would leave 2013-2014 training on 1999-2008 [60%], 2011-2012 on 1999-2006 [45.6%]; weigh no-gap vs 2-cycle gap in Stage 2).
- Siblings and duplicates: `nhanes_cvd_mortality` (`TBD -> Yes`, priority 2: 10-year fatal CVD on NHANES III + 1999-2010 — distinct horizon/all-cause target and newer continuous NHANES 1999-2014 span, curator `PROV-6`/`PROV-7` choice); `nhis_2006_2015_mortality_lmf` (independent NHIS interview survey); `nhanes_dxa_body_fat` (`v0pt2/`, different target). External collections: BioGAPs (`CL3_NHANES_1999_2018_LMF`).
- Better data: `nhis_2006_2015_mortality_lmf` is 6x larger (257,318 uncensored adults) but lacks NHANES' physical exam and complete blood/biochemistry lab panels; NCHS 2022 LMF linkage is restricted-access (RDC only).
- Papers and pages: NCHS Public-Use Linked Mortality Files documentation (2022); Continuous NHANES 1999-2018 codebooks; BioGAPs `CL3_NHANES_1999_2018_LMF` forensic parquet audit (2026-12-29).
- Metric: none fixed by NCHS (national surveillance files); fallback `roc_auc` (`MET-1`, `MET-8`); unweighted for individual clinical risk (survey weights `wtmec*`/`wtint*` excluded from X per `MET-16`).
- Risks for /add-dataset (ALL verified numerically on parquet, 2026-12-29):
  (1) CRITICAL CENSORING-BY-CYCLE LEAK TRAP (`LEAK-24`, `SPLIT-9`, `BIO-CENS` Step 0): under Dec 2019 LMF cutoff, `1999-2012` (`sddsrvyr<=7`, 36,019 rows) has ZERO `<NA>` (0.00% censored, 2,490 deaths = 6.91%), `2013-2014` (`sddsrvyr==8`, 5,578 rows) has 141 `<NA>` (2.53%, 360 deaths = 6.62%), whereas `2015-2016` has 5,186 `<NA>` / 23 alive / 250 dead (91.6% pos!) and `2017-2018` has 5,102 `<NA>` / 0 alive / 129 dead (100.0% pos!). MUST apply `BIO-CENS` Step 0 (administrative follow-up cutoff `sddsrvyr <= 8` [1999-2014, 41,456 uncensored] or `<= 7` [1999-2012, 36,019, 0% censored]) BEFORE dropping `<NA>` — dropping `<NA>` without filtering cycles turns every 2015-2018 variable into a ~95-100% death leak!
  (2) 20+ unconverted CDC sentinel codes (`7`/`9`/`77`/`88`/`99` Refused/Don't know) across `dmqmilit`, `dmdborn*`, `dmdcitzn`, `dmdyrsus`, `dmdeduc*`, `dmdmartl`, `indhhinc*`, `indfminc*`, `ridpreg`, `dmdhrbr*`, `dmdhredu`, `dmdhrmar`, `dmdhsedu`, `bmaexcmt`, `dmqmiliz`, `dmqadfc` (`CLEAN-10`);
  (3) 10 columns 100% NaN in 1999-2014 (`dmdhragz`, `bmxhip`, `lbxnrbc`, etc.) + 18 constant cols (`ridstatr`, `eligstat`, 16 anthropometric comment flags, `CLEAN-5`);
  (4) 19+ exact SI/conventional unit-duplicate lab pairs (`r>=0.9999`) where keeping complete SI cols (`lbdscrsi`, `lbdsphsi`, `lbdstbsi`, `lbdhddsi`) eliminates 1999-2000 variable-rename missingness shift (`LEAK-13`);
  (5) `lmf_perturbation_disclosure` is a 100% deterministic proxy of `mortstat` (8,311 deaths vs 43,976 alive, plus 29 alive anomalies) — MUST drop and disclose NCHS public-use synthetic follow-up perturbation (`PROV-3`);
  (6) drop all survey weights (`wtint*`, `wtmec*`, `wtsaf2yr`, `survey_weight_adjusted`, `sdmvpsu`, `sdmvstra`) and survival/target cols (`mortstat`, `permth_*`, `event_*`, `mort_10yr`, `censoring_status_*`, `ucod_leading`, `*_mcod`, `LEAK-10`/`LEAK-41`).
- Priority: gap 0 (medical & healthcare and binary not thin), use case + (prospective 5-year clinical risk stratification from exam + blood panel), source + (CDC/NCHS NHANES + NDI LMF), shape + (41,456 uncensored adults across 8 complete cycles, ~110 clean exam & lab features), risk - (NCHS owner perturbation `PROV-3`, heavy cycle/sentinel/unit-duplicate cleaning, sibling `nhanes_cvd_mortality`).

## Reference

@misc{nchs2022nhaneslmf,
  author={{National Center for Health Statistics (NCHS), Centers for Disease Control and Prevention}},
  title={{Public-Use Linked Mortality Files (1999--2018 NHANES linked to National Death Index through December 31, 2019)}},
  year={2022},
  howpublished={\url{https://www.cdc.gov/nchs/data-linkage/mortality-public.htm}}
}
