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

## Review

**Outcome:** added. The Broad/DFCI microsatellite-stable solid-tumour WES cohort (`246` patients x `689` complete mutation-only features across `4` cancer families) is defined in `datasets/_dev/biogaps/broad_dfci_mixed_solid_wes_2018/dataset.py` with 0 bundle errors; the AI recommends keeping it in 2nd Tier (or retiring standalone) because it is tiny (`HeadAndNeck` n = 12), lacks CNA calls, and was originally accrued for immunotherapy response rather than CUP diagnosis.

**Main points:** Decide whether to keep this tiny 4-class repurposed immunotherapy cohort in 2nd Tier or retire it from standalone cancer-type benchmarking (issue 1).

**Record judgment:** valid 2nd-Tier external shift cohort (`0` patient overlap, `0%` NaN after stripping 753 missing CNA columns and cancer-prefixed IDs), severely constrained standalone by `n = 246`, `HeadAndNeck` n = 12, and 61.4% melanoma skew.

**Issues for the curator:**

1. **Keep Broad/DFCI in 2nd Tier or retire it as a standalone cancer-type task?**

   * **Problem:**
     - The cohort has only 246 patients across 4 families, with `HeadAndNeck` at 12 patients (4 per test fold, `few_minority`) and `Skin` melanoma dominating 61.4% of rows[^1].
     - The original study accrued patients for immune checkpoint blockade response rather than tissue-of-origin diagnostics, and all 753 CNA columns are missing from the public release[^2].
     - UV mutational-signature fractions (`dna_sbs6_C_G_frac` and `dna_sbs6_C_T_frac`) alone achieve 0.84–0.85 macro ROC-AUC separating melanoma from lung and urothelial tumours, though multi-gene models still improve log loss substantially over any single feature.
   * **Experiments:**

     | Probe / Model | Metric (`log_loss`, lower is better) | Macro ROC-AUC | Notes |
     |---|---|---|---|
     | Dummy baseline (30 splits) | 1.0264 | 0.500 | prior frequencies |
     | Linear (L2, best untuned) | 0.5438 | 0.930 | beats dummy on 30/30 splits (skill +0.470) |
     | Random Forest | 0.5851 | 0.934 | skill +0.430 |
     | LightGBM (untuned) | 0.9437 | 0.918 | overconfident on small N; `probe leak` all-features 0.923, top single 0.852, missingness 0% |
     | Single best feature | 0.8867 | 0.839 | `dna_sbs6_C_T_frac` (15x) or `dna_sbs6_C_G_frac` (12x) |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in 2nd Tier (implemented) | retains all 246 patients intact in `datasets/_dev/biogaps/` as a 2nd-Tier shift cohort | preserves clean 0% NaN mutation-only cohort for cross-site shift evaluation | tiny N (`HeadAndNeck` 4/fold); repurposed ICB cohort |
     | B | Retire standalone (`No`) | marks record `No` (`Too Small`) for standalone benchmarking | avoids noisy 4-class tiny-N benchmark | removes an independent Broad/DFCI WES shift cohort |
     | C | Promote to main benchmark | ships standalone despite `few_minority` and ICB repurposing | strong signal (0.934 ROC-AUC) | dominated by 4-class UV-melanoma split and `HeadAndNeck` n = 12 |

   * **Recommendation:** A (or B if standalone Tier-2 shift cohorts are excluded), keeping Broad/DFCI out of Tier-1 standalone benchmarks. **Decision:** A, B, or C?

   [^1]: **TP-5** / **TP-8** (Must / Should) and **BIO-TP5**: standalone Tier-1 biomedical cohorts require at least 15 patients in the rarest class (>= 5 per test fold); `HeadAndNeck` (12) sits in Tier 2.
   [^2]: **SEL-8** / **USE-1** and **CLEAN-5**: original study targeted ICB response; cancer-prefixed IDs (`BLADDER-*`, `BLCA-*`), all 753 all-missing CNA columns, 55 constants, and 16 duplicate rare-mutation columns were dropped.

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
