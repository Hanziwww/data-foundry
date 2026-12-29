---
unique_name: msk_chord_2024_somatic_cancer_type
name: MSK-CHORD Clinical-Genomic Pan-Cancer Targeted Sequencing Cohort (Jee et al., Nature 2024)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
decision_markers:
- Selection Bias
- Class-dependent Recording
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- Random (IID)
- Many features
collections:
- BioGAPs
original_source: Other
year: '2024'
collection_period: 2014-2022
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Multiclass Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41586-024-08167-5
- https://www.cbioportal.org/study/summary?id=msk_chord_2024
- https://datahub.assets.cbioportal.org/msk_chord_2024.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and BioGAPs Tier-A parquet schema inspection, NOT from building a Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: 24,950 MSK-IMPACT patients across 5 major cancer families (Lung, Gastrointestinal, Breast, Prostate, Pancreas; including newer IMPACT505), downgraded to 2nd Tier due to 52% patient overlap (`13,015`) with broader 15-class `msk_met_2021_somatic_cancer_type` (`PROV-6`) and strong panel-era missingness shift (`seq_assay_id` vs cancer mix).
- Source: Jee et al., "Automated real-world data integration improves cancer outcome prediction", Nature 636:728-736 (2024; doi 10.1038/s41586-024-08167-5; cBioPortal `msk_chord_2024`, Open Academic Terms); BioGAPs `D1_MSK_CHORD_2024` (`24,950` unique patients × `1,515` features [`296` all-NaN + `203` zero-var cols], 5-class `harmonized_cancer_family` [min `3,096` Pancreas, max `7,769` Lung], `37.77%` NaN).
- Use case: somatic-panel tissue-of-origin classification across the 5 highest-prevalence solid tumor families (`USE-1`); fit approximate (5-family subset of known primaries at MSK). Collection `Samples: Over Time`, `Time: Lost`; type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` Random · `ForcedIIDFromGrouped` (single center MSK, 1 tumor/patient); note `seq_assay_id` spans 5 assays (`IMPACT468`: 12,848; `IMPACT505`: 7,118; `IMPACT410`: 3,965; `IMPACT341`: 1,017; `IMPACT-HEME-400`: 2).
- Siblings and duplicates: **heavy `PROV-6` cross-release overlap** with `msk_met_2021_somatic_cancer_type` (`13,015` shared patients, 15 families) and `msk_impact_2017_somatic_cancer_type` (`4,261` shared patients, 19 families). Curator decides which MSK release ships (recommend `msk_met_2021` for 15-family breadth; `msk_chord_2024` adds `IMPACT505` and clinical NLP endpoints outside D1). External collections: BioGAPs.
- Better data: `msk_met_2021_somatic_cancer_type` covers 15 cancer families at comparable N (`25,775`).
- Papers and pages: Jee et al. 2024 (Nature, PMID 39506116).
- Metric: `log_loss` (`MET-11` multiclass fallback); inputs none.
- Risks for /add-dataset: (1) **Strong `Class-dependent Recording` panel-era missingness shortcut (`LEAK-13`)**: Breast share drops from `31.3%` in `IMPACT341` to `14.9%` in `IMPACT505`, while Pancreas jumps from `3.2%` to `15.4%` (`IMPACT-HEME-400` n=2 is 100% Prostate!) — because genes added in `IMPACT468`/`505` are NaN in `IMPACT341`/`410`, missingness pattern directly fingerprints panel era! Must drop `seq_assay_id`, `gene_panel`, `dna_panel_genes_measured`, `cancer_type`, IDs, `296` all-NaN and `203` zero-var cols, and quantify panel-missingness shortcut in Stage 2 probes; (2) `PROV-6` overlap with `msk_met_2021`.
- Priority: gap + (`Multiclass Classification` thin), use case 0 (5-class subset, approx), source + (Nature 2024), shape + (24,950 patients), risk - (52% patient overlap with MSK-MET 2021, strong panel-era missingness confounding) -> 2nd Tier priority 2.

## Review

**Outcome:** added. The MSK-CHORD 5-class targeted sequencing cohort (`24,950` patients x `1,009` somatic features across `5` major cancer families) is defined in `datasets/_dev/biogaps/msk_chord_2024_somatic_cancer_type/dataset.py` with 0 bundle errors and 0 task-probe flags; the AI recommends keeping it in 2nd Tier because 52.2% of its patients (`13,015`) overlap with the broader 15-class `msk_met_2021_somatic_cancer_type`.

**Main points:** Decide whether to keep MSK-CHORD in 2nd Tier due to 52% patient overlap with 15-class MSK-MET 2021 (issue 1), and confirm retaining natural IMPACT341–IMPACT505 missingness un-imputed (issue 2).

**Record judgment:** valid 2nd-Tier clinical panel cohort (`0` task flags, smallest test fold class = `1,032`, strong 5-class signal `lightgbm log_loss 0.4525` / macro ROC-AUC `0.971`), narrower in cancer taxonomy (`5` vs `15` classes) and heavily overlapping with `msk_met_2021_somatic_cancer_type`.

**Issues for the curator:**

1. **Keep MSK-CHORD 2024 in 2nd Tier given 52% patient overlap with 15-class MSK-MET 2021?**

   * **Problem:**
     - Exactly 13,015 of the 24,950 MSK-CHORD patients (52.2%) also appear in `msk_met_2021_somatic_cancer_type` (`25,775` patients), and 4,261 appear in `msk_impact_2017_somatic_cancer_type`[^1].
     - MSK-CHORD covers only 5 high-prevalence solid-tumour families (`Lung`, `Gastrointestinal`, `Breast`, `Prostate`, `Pancreas`) rather than MSK-MET 2021's 15-family tissue-of-origin differential, though it adds the newer `IMPACT505` assay (`n = 7,118`).
     - Shipping both MSK releases in Tier 1 would double-count over half of Memorial Sloan Kettering's cohort.
   * **Experiments:**

     | Probe / Model | Metric (`log_loss`, lower is better) | Macro ROC-AUC | Notes |
     |---|---|---|---|
     | Dummy baseline (5 splits) | 1.5500 | 0.500 | prior frequencies |
     | LightGBM (best untuned) | 0.4525 | 0.971 | beats dummy on 5/5 splits (skill +0.708); 0 task flags |
     | Selected Linear (top 500) | 0.6176 | 0.955 | skill +0.602 |
     | Random Forest | 0.6661 | 0.960 | skill +0.570 |
     | Linear (L2, all features) | 0.9017 | 0.940 | skill +0.423 |
     | Single best feature (`mut_APC`) | 1.2961 | 0.651 | 5/5 splits |
     | Leak probe (3 splits) | — | 0.971 | top single `dna_mut_panel_gene_rate` 0.693; overall Probe 23 lookup gain +0.0005 (SE 0.0007) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in 2nd Tier while shipping MSK-MET 2021 as primary MSK cohort (implemented) | retains clean 5-class definition in `datasets/_dev/biogaps/` without duplicating MSK patients in Tier 1 | avoids 52% patient overlap in Tier 1; preserves newer `IMPACT505` cohort in 2nd Tier | does not include `IMPACT505` in Tier 1 |
     | B | Ship MSK-CHORD instead of MSK-MET 2021 | replaces 15-class MSK-MET 2021 with 5-class MSK-CHORD | includes newer `IMPACT505` panel and lower log loss (0.4525) | reduces tissue-of-origin task from 15 classes down to 5 |
     | C | Ship both releases together | includes both MSK cohorts in Tier 1 | includes both `IMPACT505` and 15-class differential | double-counts 13,015 MSK patients |

   * **Recommendation:** A, shipping 15-class `msk_met_2021_somatic_cancer_type` as the primary MSK tissue-of-origin benchmark and keeping 5-class `msk_chord_2024_somatic_cancer_type` in 2nd Tier. **Decision:** A, B, or C?

   [^1]: **PROV-6** (Should): avoid shipping multiple heavily overlapping releases of the same hospital programme in Tier 1.

2. **Retain natural IMPACT341–IMPACT505 panel missingness un-imputed despite panel-era class shifts?**

   * **Problem:**
     - Cancer-family shares shift across MSK panel eras (Breast 31.3% in IMPACT341 vs 14.9% in IMPACT505; Pancreas 3.2% vs 15.4%, plus two `IMPACT-HEME-400` Prostate rows), creating structural missingness on genes added in newer panels[^1].
     - Dropping 203 zero-variance panel-only columns eliminated pure panel-flag features, leaving missingness indicators alone at only 0.525 single-mask macro ROC-AUC (`probe leak`) and 0.539 combined macro ROC-AUC (reducing dummy log loss by only 0.0112, 0.7% of dummy loss)[^2].
     - Restricting to the 273 zero-NaN columns would discard all 496 CNA genes (6 IMPACT505 rows lack CNA) and hundreds of solid-tumour genes, degrading log loss sharply from 0.4791 to 0.6107.
   * **Experiments:**

     | Feature set / Probe | Features (`p`) | Log loss (fold 0) | Macro ROC-AUC |
     |---|---|---|---|
     | Dummy baseline | — | 1.5500 | 0.500 |
     | Missingness indicators only (all NaN masks) | 1,009 masks | 1.5388 | 0.539 (`probe leak` single mask max 0.525) |
     | Full cleaned panel (implemented) | 1,009 | 0.4791 | — |
     | Strict zero-NaN columns only | 273 | 0.6107 | — |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 1,009 active features with natural missingness un-imputed (implemented) | retains all solid-tumour panel genes and CNA calls without imputation | preserves CNA and IMPACT468/505 biology (log loss 0.4791 vs 0.6107); missingness shortcut is only 0.0112 log loss | minor panel-era missingness signal (0.539 AUC) |
     | B | Drop the 2 `IMPACT-HEME-400` and 6 missing-CNA rows, then restrict to IMPACT341 core | eliminates all panel missingness | zero missingness | discards IMPACT410/468/505 genes and 8 patients |

   * **Recommendation:** A, retaining natural panel missingness un-imputed after stripping all 203 zero-variance panel-only indicators. **Decision:** A or B?

   [^1]: **LEAK-13** (Must): audit and quantify class-dependent missingness across clinical assay generations.
   [^2]: **CLEAN-2** / **CLEAN-5** (Must / Should): strip constant-when-non-null panel flags while leaving true missing assay measurements un-imputed.

## Reference

@article{jee2024automated,
  title={Automated real-world data integration improves cancer outcome prediction},
  author={Jee, Justin and Fong, Christopher and Pichotta, Karl and Tran, Thinh Ngoc and Luthra, Anisha and Waters, Michele and Fu, Chenlian and Altoe, Mirella and Liu, Si-Yang and Maron, Steven B and Ahmed, Mehnaj and Kim, Susie and Park, Wungki and Chatila, Walid and Boe, Lior and Ho, George and Weiss, Jeremy and Zehir, Ahmet and Berger, Michael F and Solit, David B and Shah, Sohrab P and Schultz, Nikolaus and Riely, Gregory J},
  journal={Nature},
  volume={636},
  pages={728--736},
  year={2024},
  doi={10.1038/s41586-024-08167-5}
}
