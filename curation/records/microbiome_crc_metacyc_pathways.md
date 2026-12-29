---
unique_name: microbiome_crc_metacyc_pathways
name: Pooled 10-Cohort Colorectal Cancer Gut Microbiome MetaCyc Pathways (curatedMetagenomicData v3)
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
- Non-IID (Grouped)
- Many features
collections:
- BioGAPs
original_source: Other
year: '2021'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Grouped (NON-IID)
problem_type: Binary Classification
original_data_state: Database (or multiple to-be-joined tables)
source_links:
- https://doi.org/10.18129/B9.bioc.curatedMetagenomicData
- https://doi.org/10.1038/nmeth.4468
- https://doi.org/10.1038/s41591-019-0405-7
- https://doi.org/10.1038/s41591-019-0406-6
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: multi-cohort colorectal cancer vs healthy control classification from HUMAnN3 MetaCyc functional gut microbiome pathway abundances across 1,340 unique subjects from 10 independent studies in 8 countries (BioGAPs `MICROBIOME_CRC_METACYC_PATHWAYS`); genuine clinical non-invasive screening decision (`BIO-CC`) with balanced case/control recruitment in every study (enabling strict study-grouped `UnseenGroup` splits across 10 cohorts) and a distinct functional-pathway feature view relative to taxonomic MetaPhlAn species benchmarks.
- Source: Bioconductor `curatedMetagenomicData` v3 (2021-03-31 / 2021-10-14 HUMAnN3 `*.pathway_abundance.rda` release, Pasolli et al. 2017 Nat Methods, https://doi.org/10.1038/nmeth.4468, Artistic-2.0), pooling 10 published CRC shotgun metagenomics cohorts (2014-2019; year `2021` reflects the curatedMetagenomicData v3 release per `PROV-9`): `YachidaS_2019` (509, JPN), `YuJ_2015` (128, CHN), `WirbelJ_2018` (125, DEU), `ZellerG_2014` (114, FRA), `FengQ_2015` (107, AUT), `VogtmannE_2016` (104, USA), `ThomasAM_2019_c` (80, JPN), `ThomasAM_2018b` (60, ITA), `GuptaA_2019` (60, IND), `ThomasAM_2018a` (53, ITA). BioGAPs artifact: `1,340 x 560` (674 CRC / 666 control, 1,340/1,340 unique subjects, 549 unstratified MetaCyc pathway proportions `pw_*` summing strictly to 1.0000 per sample, only 2 zero-variance columns, plus `age_years` [1 NaN], `bmi` [14 NaN], `sex`, `study_name`, `country`, `sequencing_platform`).
- Use case: a clinician or screening programme triaging adults for colonoscopy from a non-invasive stool metagenome assayed in a new hospital/country (`USE-1`, `BIO-CC`); colonoscopy/pathology provides independent ground truth (passes `SEL-7`). Fit approximate: pooled case-control studies (~50% prevalence vs ~0.5-1% population screening prevalence; `Selection Bias`, `USE-8`). Collection: 10 clinical case-control studies collected over time without per-row dates (`Samples: Over Time`, `Time: Lost`), one stool sample per subject; type `Clinical Study`.
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup`, by `study_name`, 10 independent studies) because `[CLI.meets]` another hospital/country and `[PLACE.several]` yes (10 studies across 8 countries, every study holding both CRC and controls: min 24 controls / 29 CRC in `ThomasAM_2018a` up to 251/258 in `YachidaS_2019`; 10-fold leave-one-study-out or 3-fold study-grouped CV cleanly tests unseen-cohort generalization).
- Siblings and duplicates: shares 100% (1,340/1,340) of subjects/samples with the 10 individual BioGAPs `microbiome_crc_*` species cohorts and substantially overlaps `phlame_colorectal_cancer_metagenome` (`TBD -> Yes`, MetaPhlAn4 taxonomic species across the same CRC studies) plus `gmrepo_gut_microbiome_disease` and `meta2db_microbiome_disease_state`. Distinct functional HUMAnN3 MetaCyc pathway feature modality vs taxonomic species (`PROV-6` decision for curators: keep alongside `phlame_colorectal_cancer_metagenome` as functional vs taxonomic representations, or pick one canonical pooled CRC microbiome task). External collections: BioGAPs, curatedMetagenomicData.
- Better data: `phlame_colorectal_cancer_metagenome` provides MetaPhlAn4 species profiles on ~1,108 subjects from the same core studies; this module provides the full 1,340-subject HUMAnN3 functional pathway view.
- Papers and pages: Pasolli et al. 2017 (`curatedMetagenomicData`); Thomas et al. 2019 Nat Med; Wirbel et al. 2019 Nat Med; constituent study publications (2014-2019).
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`; matches cross-cohort CRC meta-analysis reporting in Thomas 2019 / Wirbel 2019). Inputs: `study_name` as group column (never a feature, `LEAK-33`).
- Risks for /add-dataset: drop direct target copy `study_condition` (`LEAK-10`), IDs (`sample_id`, `subject_id`), constant `disease_group`, and group-key coarsenings/proxies (`country` and `sequencing_platform`, where `IlluminaNextSeq` = 100% `GuptaA_2019`, `LEAK-33`); drop 2 zero-variance `pw_*` columns (`CLEAN-5`); note `YachidaS_2019` holds 509/1,340 (38.0%) of rows (`groups_largest_share_high` warning to accept with justification) and 10 groups triggers `groups_test_groups_few`; pooled demographics are well balanced (`age_years` AUROC = 0.560, `bmi` AUROC = 0.509, `sex_male` AUROC = 0.535), though `GuptaA_2019` has strong within-study age bias (AUROC 0.803).
- Priority: gap 0 (medical & healthcare, binary, grouped not thin), use case + (non-invasive CRC stool screening, cross-study transfer), source + (10 peer-reviewed studies + Bioconductor curatedMetagenomicData v3), shape + (n=1,340 across 10 balanced studies, 549 pathways), risk - (`Selection Bias`, `PROV-6` shared subjects with `phlame_colorectal_cancer_metagenome` and individual CRC species tables).

## Review

**Outcome:** added. Clean study-grouped colorectal cancer functional gut microbiome benchmark (`datasets/_dev/biogaps/microbiome_crc_metacyc_pathways/dataset.py`, 1,340 subjects x 531 features across 10 balanced studies in 8 countries, 0 bundle errors, 0 unaccepted warnings); recommended to ship pending cross-modality reconciliation with `phlame_colorectal_cancer_metagenome`.

**Main points:** Decide whether to keep both functional MetaCyc pathways and taxonomic MetaPhlAn4 species (`phlame_colorectal_cancer_metagenome`) as distinct CRC microbiome representations, and confirm keeping participant demographics (`age_years`, `bmi`, `sex`).

**Record judgment:** strong `TBD -> Yes` candidate. Probe checks confirm genuine cross-country generalization (`probe task` LightGBM ROC AUC 0.753, RF 0.733, Linear 0.634 vs dummy 0.500; `probe group` LightGBM 0.721 across unseen studies with IID-vs-grouped gap only +0.016; 0 leak flags).

**Issues for the curator:**

1. **Keep `microbiome_crc_metacyc_pathways` alongside `phlame_colorectal_cancer_metagenome` as functional vs taxonomic views of the pooled CRC cohorts?**

   * **Problem:**
     - All 1,340 subjects overlap with the 10 individual BioGAPs CRC species tables and substantially overlap `phlame_colorectal_cancer_metagenome` (which profiles taxonomic MetaPhlAn4 species across the same core CRC cohorts)[^1].
     - Keeping both provides complementary biological feature modalities (528 unique HUMAnN3 MetaCyc functional pathways vs taxonomic species), while keeping only one avoids shared-subject redundancy across the benchmark.
   * **Experiments:**

     | Probe / Split | Dummy | Linear | RandomForest | LightGBM |
     |---|---|---|---|---|
     | `probe task` (30 grouped splits, ROC AUC) | 0.500 | 0.634 | 0.733 | 0.753 |
     | `probe group` (unseen-study per row, ROC AUC) | 0.500 | 0.633 | 0.705 | 0.721 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep as functional pathway benchmark (implemented) | Ships MetaCyc pathways (`n=1,340`, 10 studies) alongside or instead of taxonomic species | Distinct functional representation; strong cross-study transfer (gap +0.016); 19 exact pathway aliases deduplicated | Shares subjects with `phlame_colorectal_cancer_metagenome` and the 10 single-study CRC tables |
     | B | Park in favor of `phlame_colorectal_cancer_metagenome` | Keeps only one pooled CRC microbiome dataset | Zero subject overlap across pooled CRC tasks | Drops functional pathway modality and full 1,340-subject coverage |

   * **Recommendation:** A, keeping the pooled functional view (and retiring/parking single-cohort CRC slices in Issue 1 of each slice). **Decision:** A or B?

   [^1]: **PROV-6** / **PROV-7** (Must/Should): same subjects processed into distinct biological representations (functional pathways vs taxonomic species) require an explicit curator choice on whether both enter the benchmark.

## Reference

@article{pasolli2017curatedmetagenomicdata,
  title={Accessible, curated metagenomic data through ExperimentHub},
  author={Pasolli, Edoardo and Schiffer, Lucas and Manghi, Paolo and Renson, Audrey and Obenchain, Valerie and Truong, Duy Tin and Beghini, Francesco and Malik, Faizan and Ramos, Marcel and Dowd, Jennifer B and Huttenhower, Curtis and Morgan, Martin and Segata, Nicola and Waldron, Levi},
  journal={Nature Methods},
  volume={14},
  number={11},
  pages={1023--1024},
  year={2017},
  doi={10.1038/nmeth.4468}
}
