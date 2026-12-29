---
unique_name: met500_metastatic_cancer_wes_2017
name: UMich MET500 Metastatic Solid Tumours WES Cohort (Robinson et al., Nature 2017)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Too Small
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Random (IID)
- Many features
- Many class
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '2017'
collection_period: 2011-2016
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/nature23306
- https://www.cbioportal.org/study/summary?id=metastatic_solid_tumors_mich_2017
- https://datahub.assets.cbioportal.org/metastatic_solid_tumors_mich_2017.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 417 metastatic WES tumors from UMich MET500 across 11 cancer families, but all 753 CNA columns are 100% NaN (mutation-only WES release) and 2 classes have <15 patients (`Pancreas` 13, `Gynecologic` 14), making it a secondary metastatic shift cohort.
- Source: Robinson et al., "Integrative clinical genomics of metastatic cancer", Nature 548:297-303 (2017; doi 10.1038/nature23306; cBioPortal `metastatic_solid_tumors_mich_2017`, Open Academic Terms); BioGAPs `D1_MET500_MICH_2017` (`417` unique patients × `1,515` union features [`753` all-NaN CNA cols + `69` zero-var cols -> `693` active mutation/SBS6 features], 11-class `harmonized_cancer_family` [Prostate 92, Breast 91, Sarcoma 53, ..., Urinary_Tract 16, Gynecologic 14, Pancreas 13], `49.70%` NaN).
- Use case: metastatic tumor tissue-of-origin classification from somatic mutations (`USE-1`); fit approximate (`Selection Bias`, small UMich metastatic cohort). Collection `Samples: Over Time`, `Time: Lost`; type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` Random · `ForcedIIDFromGrouped` (single center `UMich_MET500`, 1 tumor/patient).
- Siblings and duplicates: zero patient overlap with other D1 cohorts; smaller mutation-only metastatic complement to `msk_met_2021_somatic_cancer_type` and `cuplr_wgs_tissue_of_origin`. External collections: BioGAPs.
- Better data: `msk_met_2021_somatic_cancer_type` (`n=25,775`, includes CNA) and `cuplr_wgs_tissue_of_origin` (`n=7,043`).
- Papers and pages: Robinson et al. 2017 (Nature, PMID 28783718).
- Metric: `log_loss` (`MET-11` multiclass fallback); inputs none.
- Risks for /add-dataset: (1) **All `753` CNA columns are 100% NaN** (cBioPortal release lacks CNA matrix) + `69` zero-var cols -> drop in `_clean()` (`CLEAN-5`), leaving `693` active mutation/SBS6 features (`0%` NaN); (2) **`Too Small` (`TP-8`, `BIO-TP5` Tier 2)**: `n=417` across 11 classes with `Pancreas` (13) and `Gynecologic` (14) yielding ~4–5/fold; (3) drop `cancer_type`, IDs, constant `dna_panel_genes_measured`.
- Priority: gap + (`Multiclass Classification` thin), use case 0, source + (Nature 2017), shape 0 (`Tiny Data`, n=417, 11 classes), risk - (753 all-NaN CNA cols, classes <15) -> 2nd Tier priority 2.

## Reference

@article{robinson2017integrative,
  title={Integrative clinical genomics of metastatic cancer},
  author={Robinson, Dan R and Wu, Yi-Mi and Lonigro, Robert J and Vats, Pankaj and Cobain, Erin and Everett, Jessica and Cao, Xuhong and Rabban, Erica and Kumar-Sinha, Chandan and Raymond, Victoria and others},
  journal={Nature},
  volume={548},
  pages={297--303},
  year={2017},
  doi={10.1038/nature23306}
}
