---
unique_name: microbiome_crc_yuj_2015
name: Yu et al. 2015 Chinese Colorectal Cancer Gut Microbiome (curatedMetagenomicData v3)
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
year: '2015'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1136/gutjnl-2014-309800
- https://doi.org/10.18129/B9.bioc.curatedMetagenomicData
- https://doi.org/10.1038/nmeth.4468
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: colorectal cancer vs healthy control classification from stool shotgun metagenomic species relative abundances (Yu et al. 2017 (online 2015), Gut 66:70-78, CHN, n=128: 74 CRC / 54 controls, via BioGAPs `MICROBIOME_CRC_YUJ_2015` / Bioconductor `curatedMetagenomicData` v3); real non-invasive screening aim (`BIO-CC`), but single-cohort case-control subset (`PROV-6`) of the pooled multi-study CRC cohorts (`phlame_colorectal_cancer_metagenome` and `microbiome_crc_metacyc_pathways`).
- Source: Yu et al. 2017 (online 2015), Gut 66:70-78 (https://doi.org/10.1136/gutjnl-2014-309800); uniformly reprocessed into MetaPhlAn3 species-level relative abundances in Bioconductor `curatedMetagenomicData` v3 (`2021-03-31.YuJ_2015.relative_abundance.rda`, Pasolli et al. 2017 Nat Methods, https://doi.org/10.1038/nmeth.4468, Artistic-2.0). BioGAPs artifact `MICROBIOME_CRC_YUJ_2015`: 128 unique subjects (74 CRC / 54 controls, 1 baseline stool sample/subject) x 1,081 MetaPhlAn3 species proportions in [0, 1] summing strictly to 1.0 (`584` detected in-study, `497` = 46.0% all-zero within-cohort columns kept for cross-study schema alignment; `zero_global_clr_leakage=True`), plus 11 metadata/target columns (`age_years`, `sex`, `bmi`, `IlluminaHiSeq`, `CHN`).
- Use case: a gastroenterologist or screening programme triaging adults for colonoscopy using a non-invasive stool shotgun metagenome (`USE-1`, `BIO-CC`); colonoscopy/histopathology provides independent ground truth, resolving `SEL-7`. Fit approximate: case-control hospital recruitment enriched near 50% CRC (`Selection Bias`, `USE-8`). Collection: patients and controls recruited over time without per-sample collection dates in `curatedMetagenomicData` (`Samples: Over Time`, `Time: Lost`), one row per subject; type `Clinical Study`.
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) for standalone within-cohort evaluation because `[CLI.meets]` later patients at the clinic, `[CLI.dated]` no, `[ORDER.order]` no, `[FORCED.groups]` no (single study `YuJ_2015`, single country `CHN`, 1 sample/subject); open: cross-study deployment (`UnseenGroup` by study) is tested directly in pooled CRC cohorts (`phlame_colorectal_cancer_metagenome`, `microbiome_crc_metacyc_pathways`).
- Siblings and duplicates: `PROV-6` constituent subset of `phlame_colorectal_cancer_metagenome` (`TBD -> Yes`, MetaPhlAn4 pooled across these same CRC cohorts) and shares 100% (128/128) of its subjects/samples with `microbiome_crc_metacyc_pathways` (HUMAnN3 functional pathway view across all 10 CRC studies, n=1,340); also overlaps multi-disease compilations `gmrepo_gut_microbiome_disease` and `meta2db_microbiome_disease_state`. External collections: BioGAPs, curatedMetagenomicData.
- Better data: pooled multi-study CRC metagenomic tasks (`phlame_colorectal_cancer_metagenome`, n~1,100; `microbiome_crc_metacyc_pathways`, n=1,340) test true cross-cohort generalization across 8 countries.
- Papers and pages: Yu et al. 2017 (online 2015), Gut 66:70-78; Pasolli et al. 2017 (`curatedMetagenomicData`); Wirbel et al. 2019 & Thomas et al. 2019 (cross-cohort CRC meta-analyses).
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`; also primary discrimination score reported across CRC metagenomic meta-analyses). Inputs: none.
- Risks for /add-dataset: drop direct target copy `study_condition` (`LEAK-10`), IDs (`sample_id`, `subject_id`), and single-study constant columns (`study_name`, `disease_group`, `country`, `sequencing_platform`, `CLEAN-5`); drop 497 within-study all-zero species columns (`CLEAN-5`); keep compositional transforms (CLR/ALR) strictly fold-internal (`LEAK-30`); audit demographic case-control confounding (`age_years` AUROC=0.639, moderate shift (mean 66.0 vs 61.8); `bmi` AUROC=0.584, 1 NaN (mean 24.0 vs 23.5)); Compact cohort (n=128) with moderate age imbalance; `BIO-TP5` Tier 1 standalone eligible (n=128, minority=54, ~18/fold in 3-fold CV).
- Priority: gap 0 (medical & healthcare and binary not thin), use case 0 (approximate case-control), source + (peer-reviewed paper + Bioconductor curatedMetagenomicData v3), shape - (n=128, 584 active species), risk - (`PROV-6` single-cohort subset of pooled CRC benchmarks, `Selection Bias`).

## Review

**Outcome:** added. Single-study CRC stool species definition for Yu et al. 2017 (China) (`datasets/_dev/biogaps/microbiome_crc_yuj_2015/dataset.py`, 128 subjects x 587 features, 0 errors, 0 unaccepted warnings); recommended to remain `TBD -> 2nd Tier` (or park) in favor of pooled multi-study CRC benchmarks.

**Main points:** Decide whether to keep this individual CRC cohort as a standalone `2nd Tier` entry or consolidate under pooled multi-study CRC tasks (`microbiome_crc_metacyc_pathways` and `phlame_colorectal_cancer_metagenome`).

**Record judgment:** clean standalone `TBD -> 2nd Tier` definition. Strong oral-pathobiont CRC signature (*Parvimonas micra* AUROC 0.763; age AUROC 0.614).

**Issues for the curator:**

1. **Keep `microbiome_crc_yuj_2015` as a standalone single-cohort dataset or retire in favor of the pooled 10-study CRC benchmarks?**

   * **Problem:**
     - All 128 subjects belong to the exact same cohort pooled inside `microbiome_crc_metacyc_pathways` (functional pathways, `n=1,340`) and `phlame_colorectal_cancer_metagenome` (pooled taxonomic species)[^1].
     - Single-cohort IID splits cannot evaluate cross-country or cross-hospital microbiome transfer.
   * **Experiments:**

     | Probe | Dummy | Linear | RandomForest | LightGBM |
     |---|---|---|---|---|
     | `probe task` (30 IID splits, ROC AUC) | 0.500 | 0.634 | 0.857 | 0.868 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in `2nd Tier` (implemented) | Retains standalone single-cohort definition (`0` check warnings) | Preserves full BioGAPs 1:1 module parity and within-study baseline | Overlaps subjects with pooled CRC benchmarks; cannot test cross-study transfer |
     | B | Park / mark subset of pooled CRC benchmark | Relies exclusively on pooled multi-study CRC tasks | Eliminates subject overlap and enforces cross-country `UnseenGroup` splits | Drops standalone per-study entry |

   * **Recommendation:** B for core TabArena shipping (keeping A only in `2nd Tier` for BioGAPs parity). **Decision:** A or B?

   [^1]: **PROV-6** (Must): individual cohorts contained inside a pooled multi-study benchmark share subjects and target, so curators decide whether only the pooled release ships.

## Reference

@article{yu2017metagenomic,
  title={Metagenomic analysis of faecal microbiome as a tool towards targeted non-invasive biomarkers for colorectal cancer},
  author={Yu, Jun and Feng, Qiang and Wong, Sunny Hei and Zhang, Dongya and Liang, Qiao Yi and Qin, Youwen and Tang, Longqing and Zhao, Hui and Stenvang, Jan and Li, Yanli and others},
  journal={Gut},
  volume={66},
  number={1},
  pages={70--78},
  year={2017},
  doi={10.1136/gutjnl-2014-309800}
}
