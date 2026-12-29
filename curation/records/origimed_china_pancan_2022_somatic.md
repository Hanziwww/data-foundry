---
unique_name: origimed_china_pancan_2022_somatic
name: China Pan-Cancer OrigiMed YuanSu 450-Gene Clinical Sequencing Cohort (Wu et al., Nat Commun 2022)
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
- Random (IID)
- Many features
- Many class
collections:
- BioGAPs
original_source: Other
year: '2022'
collection_period: 2017-2019
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41467-022-31780-9
- https://www.cbioportal.org/study/summary?id=pan_origimed_2020
- https://datahub.assets.cbioportal.org/pan_origimed_2020.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: 10,074 unique Chinese solid-tumor patients sequenced on a single uniform 450-gene clinical panel (OrigiMed YuanSu) across 13 harmonized cancer families (min class 32), with zero patient overlap with MSK/TCGA and no intra-cohort panel-version drift.
- Source: Wu et al., "Genomic landscape of Chinese patients with solid tumors", Nature Communications 13:4121 (2022; doi 10.1038/s41467-022-31780-9; cBioPortal `pan_origimed_2020`, Open Academic Terms); BioGAPs `D1_ORIGIMED_CHINA_PANCAN_2022` (`10,074` unique patients × `1,515` union-panel features -> `653` off-panel all-NaN cols + `6` zero-var cols leave ~856 active YuanSu 450-gene mutation/CNA/SBS6 features; 13-class `harmonized_cancer_family` [min `32` Thyroid, max `2,832` Gastrointestinal], `1` tumor per patient verified, single uniform `seq_assay_id = pan_origimed_2020_panel` with `dna_panel_genes_measured = 450`).
- Use case: classify tumor tissue of origin for Cancer of Unknown Primary (CUP) from clinical targeted panel sequencing in an East Asian clinical population (`USE-1` 2026-11-11 amendment); fit approximate (known primaries from one clinical sequencing network stand in for CUP; `Selection Bias` for tertiary oncology referral mix). Collection `Samples: Over Time`, `Time: Lost`; type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` Random · `ForcedIIDFromGrouped` (single sequencing network `OrigiMed_China`, 1 tumor/patient -> cross-center transfer untested) or `[L-FORCED.random]` Random · `ForcedIIDFromTemporal`.
- Siblings and duplicates: completely patient-disjoint (`0` overlap) independent East Asian panel cohort complementing `msk_met_2021_somatic_cancer_type` (US MSK-IMPACT), `tcga_pancan_mc3_somatic_cancer_type` (US/global WES), and `cuplr_wgs_tissue_of_origin` (EU/global WGS). External collections: BioGAPs (`D1_ORIGIMED_CHINA_PANCAN_2022`).
- Better data: none found for large-scale open East Asian clinical panel pan-cancer sequencing.
- Papers and pages: Wu et al. 2022 (Nat Commun, PMID 35840566).
- Metric: `log_loss` (`MET-11` multiclass fallback for calibrated tissue-of-origin probabilities); inputs none.
- Risks for /add-dataset: (1) **Drop `653` all-NaN off-panel columns** (from BioGAPs 750-gene cross-cohort union alignment) and `6` zero-variance columns + constant `dna_panel_genes_measured` (`CLEAN-5`), leaving ~856 clean uniform-panel features with virtually 0% within-panel missingness — a major advantage over multi-panel MSK cohorts! (2) Drop `patient_id`, `sample_id`, `cohort`, `centre`, `seq_assay_id`, `gene_panel`, and `cancer_type` (finer target leak, `LEAK-10`); (3) note smallest class `Thyroid` has `32` patients (~10–11/fold in 3-fold CV, clearing `BIO-TP5` Tier 1 `N_min >= 15`); open cBioPortal download.
- Priority: gap + (`Multiclass Classification` thin), use case 0 (approximate CUP fit), source + (Nat Commun 2022 / cBioPortal), shape + (10,074 patients, 13 classes, uniform 450-gene panel), risk - (653 union-padding all-NaN cols to strip, single sequencing provider).

## Reference

@article{wu2022genomic,
  title={Genomic landscape of Chinese patients with solid tumors},
  author={Wu, Lin and Yao, Hui and Chen, Hua and Wang, Anqi and Guo, Kun and Gou, Wenfeng and Yu, Yixiang and Li, Xi and Yao, Ming and Yuan, Shuai and others},
  journal={Nature Communications},
  volume={13},
  pages={4121},
  year={2022},
  doi={10.1038/s41467-022-31780-9}
}
