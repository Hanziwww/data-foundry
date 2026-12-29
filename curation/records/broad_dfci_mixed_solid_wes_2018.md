---
unique_name: broad_dfci_mixed_solid_wes_2018
name: Broad/DFCI MSS Mixed Solid Tumours WES Cohort (Miao et al., Nature Genetics 2018)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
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
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '2018'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41588-018-0200-2
- https://www.cbioportal.org/study/summary?id=mixed_allen_2018
- https://datahub.assets.cbioportal.org/mixed_allen_2018.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: 246 ICB-treated MSS solid tumors from Broad/DFCI covering only 4 cancer families (Skin 151, Lung 56, Urinary_Tract 27, HeadAndNeck 12) with all 753 CNA columns 100% NaN — severely underpowered standalone (`BIO-TP5` Tier 2) and best used as an external shift test cohort.
- Source: Miao et al., "Genomic correlates of response to immune checkpoint blockade in microsatellite-stable solid tumors", Nature Genetics 50:1271-1281 (2018; doi 10.1038/s41588-018-0200-2; cBioPortal `mixed_allen_2018`, Open Academic Terms); BioGAPs `D1_BROAD_DFCI_MIXED_2018` (`246` unique patients × `1,515` union features [`753` all-NaN CNA cols + `57` zero-var cols -> `705` active mutation/SBS6 features], 4-class `harmonized_cancer_family` [Skin 151, Lung 56, Urinary_Tract 27, HeadAndNeck 12], `49.70%` NaN).
- Use case: somatic-mutation cancer-family typing (`USE-1`), though Miao 2018 originally collected this cohort for ICB response analysis (`SEL-8` original task note — primary cancer type is a secondary D1 cross-site shift evaluation target); fit approximate (`Selection Bias` for ICB-treated MSS trial cohort, 61.4% Melanoma/Skin). Collection `Samples: Over Time`, `Time: Lost`; type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` Random · `ForcedIIDFromGrouped` (single cohort, 1 tumor/patient).
- Siblings and duplicates: zero patient overlap with other D1 cohorts; far smaller than `msk_met_2021`, `origimed_china_pancan_2022`, and `tcga_pancan_mc3`. External collections: BioGAPs (`D1_BROAD_DFCI_MIXED_2018`).
- Better data: `msk_met_2021_somatic_cancer_type` (`n=25,775`, 15 classes) and `tcga_pancan_mc3_somatic_cancer_type` (`n=10,106`, 21 classes).
- Papers and pages: Miao et al. 2018 (Nat Genet, PMID 30150660).
- Metric: `log_loss` (`MET-11` multiclass fallback); inputs none.
- Risks for /add-dataset: (1) **`Too Small` (`TP-5`/`TP-8`/`BIO-TP5` Tier 2)**: `n=246` with `HeadAndNeck` only `12` patients (`4`/fold in 3-fold CV); (2) **Direct ID target leak**: `patient_id` & `sample_id` literally contain the cancer type prefix (e.g. `BLADDER-15330_CCPM_0700629`) -> MUST drop (`LEAK-10`); (3) **All `753` CNA cols are 100% NaN** + `57` zero-var cols -> drop (`CLEAN-5`); (4) `61.4%` Melanoma UV-signature (`dna_sbs6_C_T_frac`) dominance may make Skin vs rest easy.
- Priority: gap + (`Multiclass Classification` thin), use case 0 (ICB trial cohort repurposed for 4-class typing), source + (Nat Genet 2018), shape 0 (`Tiny Data` n=246, min class 12), risk - (753 all-NaN cols, HeadAndNeck n=12, ICB selection bias) -> 2nd Tier priority 1.

## Reference

@article{miao2018genomic,
  title={Genomic correlates of response to immune checkpoint blockade in microsatellite-stable solid tumors},
  author={Miao, Diana and Margolis, Claire A and Vokes, Natalie I and Liu, David and Taylor-Weiner, Amaro and Wankowicz, Stephanie M and Adeegbe, Dennis and Keliher, Daniel and Schilling, Bastian and Tracy, Adam and others},
  journal={Nature Genetics},
  volume={50},
  pages={1271--1281},
  year={2018},
  doi={10.1038/s41588-018-0200-2}
}
