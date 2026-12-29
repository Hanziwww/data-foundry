---
unique_name: microbiome_crc_yachidas_2019
name: Yachida et al. 2019 Japanese Colorectal Cancer Gut Microbiome (curatedMetagenomicData v3)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Many features
collections:
- BioGAPs
original_source: Other
year: '2019'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41591-019-0458-7
- https://doi.org/10.18129/B9.bioc.curatedMetagenomicData
- https://doi.org/10.1038/nmeth.4468
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: colorectal cancer vs healthy control classification from stool shotgun metagenomic species relative abundances (Yachida et al. 2019, Nature Medicine 25:968-976, JPN, n=509: 258 CRC / 251 controls, via BioGAPs `MICROBIOME_CRC_YACHIDAS_2019` / Bioconductor `curatedMetagenomicData` v3); real non-invasive screening aim (`BIO-CC`), but single-cohort case-control subset (`PROV-6`) of the pooled multi-study CRC cohorts (`phlame_colorectal_cancer_metagenome` and `microbiome_crc_metacyc_pathways`).
- Source: Yachida et al. 2019, Nature Medicine 25:968-976 (https://doi.org/10.1038/s41591-019-0458-7); uniformly reprocessed into MetaPhlAn3 species-level relative abundances in Bioconductor `curatedMetagenomicData` v3 (`2021-03-31.YachidaS_2019.relative_abundance.rda`, Pasolli et al. 2017 Nat Methods, https://doi.org/10.1038/nmeth.4468, Artistic-2.0). BioGAPs artifact `MICROBIOME_CRC_YACHIDAS_2019`: 509 unique subjects (258 CRC / 251 controls, 1 baseline stool sample/subject) x 1,081 MetaPhlAn3 species proportions in [0, 1] summing strictly to 1.0 (`706` detected in-study, `375` = 34.7% all-zero within-cohort columns kept for cross-study schema alignment; `zero_global_clr_leakage=True`), plus 11 metadata/target columns (`age_years`, `sex`, `bmi`, `IlluminaHiSeq`, `JPN`).
- Use case: a gastroenterologist or screening programme triaging adults for colonoscopy using a non-invasive stool shotgun metagenome (`USE-1`, `BIO-CC`); colonoscopy/histopathology provides independent ground truth, resolving `SEL-7`. Fit approximate: case-control hospital recruitment enriched near 50% CRC (`Selection Bias`, `USE-8`). Collection: patients and controls recruited over time without per-sample collection dates in `curatedMetagenomicData` (`Samples: Over Time`, `Time: Lost`), one row per subject; type `Clinical Study`.
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) for standalone within-cohort evaluation because `[CLI.meets]` later patients at the clinic, `[CLI.dated]` no, `[ORDER.order]` no, `[FORCED.groups]` no (single study `YachidaS_2019`, single country `JPN`, 1 sample/subject); open: cross-study deployment (`UnseenGroup` by study) is tested directly in pooled CRC cohorts (`phlame_colorectal_cancer_metagenome`, `microbiome_crc_metacyc_pathways`).
- Siblings and duplicates: `PROV-6` constituent subset of `phlame_colorectal_cancer_metagenome` (`TBD -> Yes`, MetaPhlAn4 pooled across these same CRC cohorts) and shares 100% (509/509) of its subjects/samples with `microbiome_crc_metacyc_pathways` (HUMAnN3 functional pathway view across all 10 CRC studies, n=1,340); also overlaps multi-disease compilations `gmrepo_gut_microbiome_disease` and `meta2db_microbiome_disease_state`. External collections: BioGAPs, curatedMetagenomicData.
- Better data: pooled multi-study CRC metagenomic tasks (`phlame_colorectal_cancer_metagenome`, n~1,100; `microbiome_crc_metacyc_pathways`, n=1,340) test true cross-cohort generalization across 8 countries.
- Papers and pages: Yachida et al. 2019, Nature Medicine 25:968-976; Pasolli et al. 2017 (`curatedMetagenomicData`); Wirbel et al. 2019 & Thomas et al. 2019 (cross-cohort CRC meta-analyses).
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`; also primary discrimination score reported across CRC metagenomic meta-analyses). Inputs: none.
- Risks for /add-dataset: drop direct target copy `study_condition` (`LEAK-10`), IDs (`sample_id`, `subject_id`), and single-study constant columns (`study_name`, `disease_group`, `country`, `sequencing_platform`, `CLEAN-5`); drop 375 within-study all-zero species columns (`CLEAN-5`); keep compositional transforms (CLR/ALR) strictly fold-internal (`LEAK-30`); audit demographic case-control confounding (`age_years` AUROC=0.525, well matched (mean 62.7 vs 60.8); `bmi` AUROC=0.533, well matched (1 NaN; mean 23.0 vs 22.7)); Cleanest and largest individual CRC species cohort (n=509, balanced demographics); `BIO-TP5` Tier 1 standalone eligible (n=509, minority=251, ~83/fold in 3-fold CV).
- Priority: gap 0 (medical & healthcare and binary not thin), use case 0 (approximate case-control), source + (peer-reviewed paper + Bioconductor curatedMetagenomicData v3), shape 0 (n=509, 706 active species), risk - (`PROV-6` single-cohort subset of pooled CRC benchmarks, `Selection Bias`).

## Review

**Outcome:** added. Single-study CRC stool species definition for Yachida et al. 2019 (Japan) (`datasets/_dev/biogaps/microbiome_crc_yachidas_2019/dataset.py`, 509 subjects x 709 features, 0 errors, 0 unaccepted warnings); recommended to remain `TBD -> 2nd Tier` (or park) in favor of pooled multi-study CRC benchmarks.

**Main points:** Decide whether to keep this individual CRC cohort as a standalone `2nd Tier` entry or consolidate under pooled multi-study CRC tasks (`microbiome_crc_metacyc_pathways` and `phlame_colorectal_cancer_metagenome`).

**Record judgment:** clean standalone `TBD -> 2nd Tier` definition. Cleanest and largest individual CRC cohort (age AUROC 0.525, BMI 0.533).

**Issues for the curator:**

1. **Keep `microbiome_crc_yachidas_2019` as a standalone single-cohort dataset or retire in favor of the pooled 10-study CRC benchmarks?**

   * **Problem:**
     - All 509 subjects belong to the exact same cohort pooled inside `microbiome_crc_metacyc_pathways` (functional pathways, `n=1,340`) and `phlame_colorectal_cancer_metagenome` (pooled taxonomic species)[^1].
     - Single-cohort IID splits cannot evaluate cross-country or cross-hospital microbiome transfer.
   * **Experiments:**

     | Probe | Dummy | Linear | RandomForest | LightGBM |
     |---|---|---|---|---|
     | `probe task` (30 IID splits, ROC AUC) | 0.500 | 0.576 | 0.709 | 0.700 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in `2nd Tier` (implemented) | Retains standalone single-cohort definition (`0` check warnings) | Preserves full BioGAPs 1:1 module parity and within-study baseline | Overlaps subjects with pooled CRC benchmarks; cannot test cross-study transfer |
     | B | Park / mark subset of pooled CRC benchmark | Relies exclusively on pooled multi-study CRC tasks | Eliminates subject overlap and enforces cross-country `UnseenGroup` splits | Drops standalone per-study entry |

   * **Recommendation:** B for core TabArena shipping (keeping A only in `2nd Tier` for BioGAPs parity). **Decision:** A or B?

   [^1]: **PROV-6** (Must): individual cohorts contained inside a pooled multi-study benchmark share subjects and target, so curators decide whether only the pooled release ships.

## Reference

@article{yachida2019metagenomic,
  title={Metagenomic and metabolomic analyses reveal distinct stage-specific phenotypes of the gut microbiota in colorectal cancer},
  author={Yachida, Shinichi and Mizutani, Sayaka and Shiroma, Hirotsugu and Shiba, Satoshi and Nakajima, Takeshi and Sakamoto, Taku and Watanabe, Hikaru and Masuda, Keigo and Nishimoto, Yuichiro and Kubo, Masanori and others},
  journal={Nature Medicine},
  volume={25},
  number={6},
  pages={968--976},
  year={2019},
  doi={10.1038/s41591-019-0458-7}
}
