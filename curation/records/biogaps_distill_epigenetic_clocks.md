---
unique_name: biogaps_distill_epigenetic_clocks
name: BioGAPs Isolated Distillation + Non-Horvath Multi-Cohort Blood DNAm Chronological Age Panel (6 GEO Cohorts)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Needs extensive data wrangling
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
- Many features
collections:
- BioGAPs
original_source: Other
year: '2013'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.1186/gb-2013-14-10-r115
- https://github.com/bio-learn/biolearn
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE87571
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE51032
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: isolated BioGAPs epigenetic-clock distillation module (`SEL-5` excludes predicting linear clock scores `clock_horvath1`..`clock_grimage_v2`), BUT uniquely ships **3,530 whole-blood 450K/EPIC methylation profiles across 6 independent GEO cohorts with 100% observed chronological `age_years` (14–103 yrs)** strictly excluding all 122 Horvath/Hannum training cohorts — cleanly resolving the `PROV-15` clock-training-overlap caveat of v0.2 `gse40279_methylation_age`!
- Source: 6 open GEO blood DNA methylation cohorts (`GSE51032` n=845, `GSE87571` n=729, `GSE179325` n=574, `GSE111629` n=572, `GSE246337` n=500, `GSE61496` n=310; `3,530` total samples, `3,370` unique `family_group_id` clusters) + `1,774` non-Horvath TCGA tumors, with `bio-learn/biolearn` (BSD-3-Clause) clock reference coefficients and `horvath2013_excluded_datasets.parquet` (`122` excluded training sets); BioGAPs `DISTILLATION/EPIGENETIC_CLOCKS` (`epigenetic_clocks_blood_geo_beta_inputs.parquet`: `3,530` × `22,821` CpG beta features + `epigenetic_clocks_blood_geo_scores_and_labels.parquet`: `age_years` [3,530 non-null, 14–103 yrs], `phenotype_binary` [1,890 non-null], and 10 isolated `clock_*` teacher scores).
- Use case: predict chronological age (and biological aging deviation) from whole-blood DNA methylation CpG beta values across unseen cohorts/platforms (`450K`/EPIC), directly extending `gse40279_methylation_age` without Hannum/Horvath training contamination (`PROV-15`, `BIO-DISTILL`); fit direct for forensic/epigenetic age estimation. Collection `Samples: No Time Dimension`, `Entities: Recur` (`3,370` `family_group_id` clusters incl. twins in `GSE61496` + `6` `cohort_id` studies); type `Experimental Results` (SPLIT-34).
- Split: leaf `[L-PLACE.groups]` Grouped · `UnseenGroup` (leave-one-cohort-out across the `6` GEO cohorts `cohort_id`, or `family_group_id` kinship-blocked CV; note 6 cohorts gives 6 LOSO folds / 20+ 3-fold groupings).
- Siblings and duplicates: `gse40279_methylation_age` (`Yes`, v0.2, Hannum `n=656` blood 450K — explicitly excluded from this module in `horvath2013_excluded_datasets.parquet`, so **ZERO sample overlap**, `PROV-4` clean!); distinct from BioGAPs `ME1` CNS/sarcoma tumor methylation cohorts. External collections: BioGAPs (`EPIGENETIC_CLOCKS` / `TEACHER_EPIGENETIC_CLOCKS`).
- Better data: this 6-cohort non-Horvath blood panel (`n=3,530`) is 5.4× larger than `gse40279_methylation_age` (`n=656`) and strictly uncontaminated by published Horvath/Hannum clock weights.
- Papers and pages: Horvath 2013 (Genome Biol, doi 10.1186/gb-2013-14-10-r115); Hannum et al. 2013 (Mol Cell); biolearn (Ying et al. 2024).
- Metric: `mae` in years on chronological `age_years` (`MET-5`, matching `gse40279_methylation_age` and epigenetic-clock literature); inputs none.
- Risks for /add-dataset: (1) **STRICT ANTI-CIRCULARITY (`BIO-DISTILL`, `SEL-5`)**: NEVER ship any of the `10` `clock_*` teacher scores as targets OR features (`LEAK-10`); ONLY independent observed `age_years` (joining `blood_geo_beta_inputs` to `age_years` on `sample_id`) is a valid non-circular projection! (2) **Drop `cohort_id`, `gse_accession`, `platform_gpl`, `array_generation`, `sample_id`, `gsm_id`, `phenotype_label`, `phenotype_binary`, `time_to_diagnosis_years`, `race_ethnicity`, `family_group_id`** from `X` (`LEAK-33`) and audit platform (`450K` vs EPIC) batch shift across the 6 GEO cohorts; (3) Wide matrix `p=22,821 > 20,000` -> apply `BIO-WIDE` two-stage probe protocol; (4) multi-table join across beta inputs and scores/labels (`Needs extensive data wrangling`); open GEO + BSD-3-Clause.
- Priority: gap 0, use case + (uncontaminated multi-cohort blood DNAm age estimation), source + (6 GEO studies + biolearn), shape + (3,530 samples, 6 cohorts, 22,821 CpGs), risk - (isolated distillation module requiring strict teacher stripping, multi-table join, 450K/EPIC platform shift) -> 2nd Tier priority 2.

## Reference

@article{horvath2013dna,
  title={DNA methylation age of human tissues and cell types},
  author={Horvath, Steve},
  journal={Genome Biology},
  volume={14},
  pages={R115},
  year={2013},
  doi={10.1186/gb-2013-14-10-r115}
}
