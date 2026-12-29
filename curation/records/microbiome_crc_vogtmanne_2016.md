---
unique_name: microbiome_crc_vogtmanne_2016
name: Vogtmann et al. 2016 US Colorectal Cancer Gut Microbiome (curatedMetagenomicData v3)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
- Tiny Data
collections:
- BioGAPs
original_source: Other
year: '2016'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1371/journal.pone.0155362
- https://doi.org/10.18129/B9.bioc.curatedMetagenomicData
- https://doi.org/10.1038/nmeth.4468
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: colorectal cancer vs healthy control classification from stool shotgun metagenomic species relative abundances (Vogtmann et al. 2016, PLoS ONE 11(5):e0155362, USA, n=104: 52 CRC / 52 controls, via BioGAPs `MICROBIOME_CRC_VOGTMANNE_2016` / Bioconductor `curatedMetagenomicData` v3); real non-invasive screening aim (`BIO-CC`), but single-cohort case-control subset (`PROV-6`) of the pooled multi-study CRC cohorts (`phlame_colorectal_cancer_metagenome` and `microbiome_crc_metacyc_pathways`).
- Source: Vogtmann et al. 2016, PLoS ONE 11(5):e0155362 (https://doi.org/10.1371/journal.pone.0155362); uniformly reprocessed into MetaPhlAn3 species-level relative abundances in Bioconductor `curatedMetagenomicData` v3 (`2021-03-31.VogtmannE_2016.relative_abundance.rda`, Pasolli et al. 2017 Nat Methods, https://doi.org/10.1038/nmeth.4468, Artistic-2.0). BioGAPs artifact `MICROBIOME_CRC_VOGTMANNE_2016`: 104 unique subjects (52 CRC / 52 controls, 1 baseline stool sample/subject) x 1,081 MetaPhlAn3 species proportions in [0, 1] summing strictly to 1.0 (`547` detected in-study, `534` = 49.4% all-zero within-cohort columns kept for cross-study schema alignment; `zero_global_clr_leakage=True`), plus 11 metadata/target columns (`age_years`, `sex`, `bmi`, `IlluminaHiSeq`, `USA`).
- Use case: a gastroenterologist or screening programme triaging adults for colonoscopy using a non-invasive stool shotgun metagenome (`USE-1`, `BIO-CC`); colonoscopy/histopathology provides independent ground truth, resolving `SEL-7`. Fit approximate: case-control hospital recruitment enriched near 50% CRC (`Selection Bias`, `USE-8`). Collection: patients and controls recruited over time without per-sample collection dates in `curatedMetagenomicData` (`Samples: Over Time`, `Time: Lost`), one row per subject; type `Clinical Study`.
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) for standalone within-cohort evaluation because `[CLI.meets]` later patients at the clinic, `[CLI.dated]` no, `[ORDER.order]` no, `[FORCED.groups]` no (single study `VogtmannE_2016`, single country `USA`, 1 sample/subject); open: cross-study deployment (`UnseenGroup` by study) is tested directly in pooled CRC cohorts (`phlame_colorectal_cancer_metagenome`, `microbiome_crc_metacyc_pathways`).
- Siblings and duplicates: `PROV-6` constituent subset of `phlame_colorectal_cancer_metagenome` (`TBD -> Yes`, MetaPhlAn4 pooled across these same CRC cohorts) and shares 100% (104/104) of its subjects/samples with `microbiome_crc_metacyc_pathways` (HUMAnN3 functional pathway view across all 10 CRC studies, n=1,340); also overlaps multi-disease compilations `gmrepo_gut_microbiome_disease` and `meta2db_microbiome_disease_state`. External collections: BioGAPs, curatedMetagenomicData.
- Better data: pooled multi-study CRC metagenomic tasks (`phlame_colorectal_cancer_metagenome`, n~1,100; `microbiome_crc_metacyc_pathways`, n=1,340) test true cross-cohort generalization across 8 countries.
- Papers and pages: Vogtmann et al. 2016, PLoS ONE 11(5):e0155362; Pasolli et al. 2017 (`curatedMetagenomicData`); Wirbel et al. 2019 & Thomas et al. 2019 (cross-cohort CRC meta-analyses).
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`; also primary discrimination score reported across CRC metagenomic meta-analyses). Inputs: none.
- Risks for /add-dataset: drop direct target copy `study_condition` (`LEAK-10`), IDs (`sample_id`, `subject_id`), and single-study constant columns (`study_name`, `disease_group`, `country`, `sequencing_platform`, `CLEAN-5`); drop 534 within-study all-zero species columns (`CLEAN-5`); keep compositional transforms (CLR/ALR) strictly fold-internal (`LEAK-30`); audit demographic case-control confounding (`age_years` AUROC=0.520, well matched (mean 61.8 vs 61.2); `bmi` AUROC=0.471, 3 NaN (mean 24.9 vs 25.3)); Well age-, sex-, and BMI-matched 1:1 case-control cohort (52/52); `BIO-TP5` Tier 1 standalone eligible (n=104, minority=52, ~17/fold in 3-fold CV).
- Priority: gap 0 (medical & healthcare and binary not thin), use case 0 (approximate case-control), source + (peer-reviewed paper + Bioconductor curatedMetagenomicData v3), shape - (n=104, 547 active species), risk - (`PROV-6` single-cohort subset of pooled CRC benchmarks, `Selection Bias`).

## Reference

@article{vogtmann2016colorectal,
  title={Colorectal cancer and the human gut microbiome: reproducibility with whole-genome sequencing},
  author={Vogtmann, Emily and Hua, Xing and Zeller, Georg and Sunagawa, Shinichi and Voigt, Anita Y and Hercog, Rajna and Goedert, James J and Shi, Jianxin and Bork, Peer and Sinha, Rashmi},
  journal={PLoS ONE},
  volume={11},
  number={5},
  pages={e0155362},
  year={2016},
  doi={10.1371/journal.pone.0155362}
}
