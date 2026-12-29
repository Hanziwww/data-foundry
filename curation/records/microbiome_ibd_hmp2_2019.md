---
unique_name: microbiome_ibd_hmp2_2019
name: HMP2 / IBDMDB Longitudinal Inflammatory Bowel Disease Baseline Gut Microbiome (curatedMetagenomicData v3)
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
- Tiny Data
- Many features
collections:
- BioGAPs
original_source: Other
year: '2019'
collection_period: 2013-2016
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41586-019-1237-9
- https://ibdmdb.org/
- https://doi.org/10.18129/B9.bioc.curatedMetagenomicData
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: inflammatory bowel disease (Crohn's disease or ulcerative colitis) vs non-IBD control classification from baseline stool shotgun metagenomic species abundances in the US iHMP / IBDMDB cohort (Lloyd-Price et al. 2019 Nature, n=130 unique subjects: 103 IBD / 27 non-IBD controls, BioGAPs `MICROBIOME_IBD_HMP2_2019`); well-matched demographics (`age_years` AUROC 0.503) and single country (`USA`), but compact with only 27 controls (~9/fold) and post-diagnosis treatment confounding (`Selection Bias`, `SEL-7` caveat).
- Source: Lloyd-Price, Arze, Ananthakrishnan et al., "Multi-omics of the gut microbial ecosystem in inflammatory bowel diseases", Nature 569:655-662 (2019, https://doi.org/10.1038/s41586-019-1237-9); uniformly processed in Bioconductor `curatedMetagenomicData` v3 (`HMP_2019_ibdmdb`, Artistic-2.0) and deduplicated in BioGAPs `MICROBIOME_IBD_HMP2_2019` to 1 earliest baseline stool sample per subject (130 unique subjects from the longitudinal 1,638-sample cohort: 103 IBD [79.2%] / 27 non-IBD [20.8%], 1,081 MetaPhlAn3 species proportions summing strictly to 1.0, 707 = 65.4% all-zero within-cohort species, 374 active species, `USA`, `IlluminaHiSeq`).
- Use case: a gastroenterologist triaging patients with suspected GI symptoms for endoscopy/colonoscopy using a stool metagenome (`USE-1`, `BIO-CC`); clinical/endoscopic diagnosis is independent ground truth. Fit approximate: HMP2 recruited mostly established/treated IBD patients (antibiotics, biologics, immunosuppressants alter gut flora; `SEL-7` / treatment-confounding caveat) at 5 US academic hospitals alongside non-IBD symptomatic controls (`Selection Bias`, `USE-8`). Collection: prospective multi-center longitudinal study (2013-2016) collapsed to 1 baseline draw per patient without per-row dates in BioGAPs (`Samples: Over Time`, `Time: Lost`); type `Clinical Study`.
- Split: leaf `[L-FORCED.random]` (Random · `ForcedIIDFromTemporal`) because `[CLI.meets]` later patients, `[CLI.dated]` no, `[ORDER.order]` no, `[FORCED.groups]` no (site/hospital ID is not shipped in the `curatedMetagenomicData` table; 1 baseline row per subject avoids repeat-subject leakage `LEAK-17`).
- Siblings and duplicates: paired cross-study sibling of `microbiome_ibd_nielsenhb_2014` (European MetaHIT IBD cohort); overlaps multi-disease compilations `gmrepo_gut_microbiome_disease` and `meta2db_microbiome_disease_state`. External collections: BioGAPs, curatedMetagenomicData.
- Better data: raw IBDMDB portal (https://ibdmdb.org/) ships hospital site ID and antibiotic/medication metadata omitted in `curatedMetagenomicData` v3.
- Papers and pages: Lloyd-Price et al. 2019 Nature; Pasolli et al. 2017 (`curatedMetagenomicData`).
- Metric: `roc_auc` (fallback `MET-5`/`MET-8`; per `MET-9` note that positive IBD class is 79.2% majority so PR-AUC floor would be 0.792 and uninformative!). Inputs: none.
- Risks for /add-dataset: drop direct target copy `study_condition` (`LEAK-10`), IDs, single-study constants, and 707 all-zero species (`CLEAN-5`); 48/130 (36.9%) missing `bmi` and 6/130 missing `age_years` (preserve NaN without pre-imputation, `CLEAN-2`); only 27 non-IBD controls (~9/test fold -> `splits_test_minority_few` warning, `BIO-TP5` Tier 1 eligible); no hospital-site column for site grouping.
- Priority: gap 0, use case 0 (approximate, treated IBD patients), source + (Nature 2019 + Bioconductor), shape - (n=130, 27 minority controls), risk - (treatment confounding, 36.9% missing BMI, missing site ID).

## Review

**Outcome:** added. US HMP2/IBDMDB baseline IBD stool metagenomics definition (`datasets/_dev/biogaps/microbiome_ibd_hmp2_2019/dataset.py`, 130 subjects x 377 features, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier` given compact control count (27 controls, ~9/fold) and established-IBD treatment confounding.

**Main points:** Weigh the compact non-IBD control count (27 controls) and missing hospital site IDs in the Bioconductor release.

**Record judgment:** valid `TBD -> 2nd Tier` cohort (`probe task` RF ROC AUC 0.645, LightGBM 0.568, Linear 0.554 vs dummy 0.500; beats dummy on 93% of splits; missing-indicator AUROC 0.57 on `bmi` and 0.50 on `age_years`).

**Issues for the curator:**

1. **Keep `microbiome_ibd_hmp2_2019` with 27 minority controls (~9 per test fold) and un-imputed 36.9% missing BMI?**

   * **Problem:**
     - Deduplicating longitudinal HMP2 to one baseline draw per person leaves 103 IBD cases (79.2%) vs 27 non-IBD symptomatic controls (9 per 3-fold test split), triggering an accepted minority-count warning[^1].
     - Hospital site identifiers and antibiotic/biologic medication histories are omitted from `curatedMetagenomicData` v3, leaving multi-site transfer and treatment effects unblocked[^2].
   * **Experiments:**

     | Probe | Dummy | Linear | RandomForest | LightGBM | `bmi` missingness AUC |
     |---|---|---|---|---|---|
     | `probe task` / `leak` (30 splits, ROC AUC) | 0.500 | 0.554 | 0.645 | 0.568 | 0.570 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep as `2nd Tier` (implemented) | Ships 130 baseline subjects with natural missingness preserved | Single-country US symptomatic-control design; clears `N_min >= 15` floor | Moderate signal (RF 0.645); only 9 controls/fold; no site IDs |
     | B | Park pending raw IBDMDB site/medication pull | Waits for full IBDMDB portal metadata | Enables hospital-grouped splits and medication audit | Substantial extra wrangling for `n=130` |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** (Must): minority test-fold count is 9 (>= 5 BioGAPs Tier-1 floor, below 10 default warning).
   [^2]: **USE-8** / **CLEAN-2** (Should): unrecorded treatment confounding and natural missingness must be documented rather than pre-imputed.

## Reference

@article{lloydprice2019multiomics,
  title={Multi-omics of the gut microbial ecosystem in inflammatory bowel diseases},
  author={Lloyd-Price, Jason and Arze, Cesar and Ananthakrishnan, Ashwin N and Schirmer, Melanie and Avila-Pacheco, Julian and Poon, Tiffany W and Andrews, Elizabeth and Ajami, Nadim J and Bonham, Kevin S and Brislawn, Colin J and others},
  journal={Nature},
  volume={569},
  number={7758},
  pages={655--662},
  year={2019},
  doi={10.1038/s41586-019-1237-9}
}
