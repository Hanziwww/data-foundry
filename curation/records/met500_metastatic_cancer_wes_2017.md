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

## Review

**Outcome:** added. The UMich MET500 metastatic WES cohort (`417` patients x `671` complete mutation-only features across `11` cancer families) is defined in `datasets/_dev/biogaps/met500_metastatic_cancer_wes_2017/dataset.py` with 0 bundle errors; the AI recommends keeping it in 2nd Tier because all 753 copy-number columns are missing from the public release and two classes fall below 15 patients.

**Main points:** Decide whether to keep MET500 in 2nd Tier as a mutation-only metastatic shift cohort given its small sample size (`n = 417`, two classes with 4 test rows per fold) and absent CNA block (issue 1).

**Record judgment:** valid 2nd-Tier external mutation-only metastatic cohort (`0` patient overlap with MSK, TCGA, OrigiMed, POG570, or CUPLR), limited standalone by small N (`Pancreas` 13, `Gynecologic` 14) and missing CNA modality.

**Issues for the curator:**

1. **Keep MET500 in 2nd Tier given missing CNA calls and two classes under 15 patients?**

   * **Problem:**
     - Two of the 11 cancer families (`Pancreas` 13, `Gynecologic` 14) hold fewer than 15 patients, yielding only 4 test patients per fold in 3-fold cross-validation (`few_minority`)[^1].
     - All 753 copy-number columns are completely absent in the public cBioPortal MET500 release, restricting the task to 671 mutation-only features where untuned linear and LightGBM models overfit on log loss[^2].
     - Larger patient-disjoint cohorts (`msk_met_2021_somatic_cancer_type`, `tcga_pancan_mc3_somatic_cancer_type`, `cuplr_wgs_tissue_of_origin`) include both mutations and copy-number profiles across far more patients per class.
   * **Experiments:**

     | Probe / Model | Metric (`log_loss`, lower is better) | Macro ROC-AUC | Notes |
     |---|---|---|---|
     | Dummy baseline (30 splits) | 2.1726 | 0.500 | prior frequencies |
     | Random Forest (best untuned) | 1.8164 | 0.783 | beats dummy on 30/30 splits (skill +0.164) |
     | Linear (L2) | 2.9706 | 0.671 | unregularized high-p/small-N overfitting |
     | LightGBM (untuned) | 3.7554 | 0.729 | overconfident probabilities; `probe leak` all-features 0.742, missingness 0% |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep all 11 classes in 2nd Tier (implemented) | retains all 417 patients intact in `datasets/_dev/biogaps/` as a 2nd-Tier mutation-only shift cohort | preserves full published cohort; clean 0% NaN mutation-only metastatic benchmark | 4 test patients per fold in two rarest classes; no CNA features |
     | B | Promote to main benchmark as-is | ships all 11 classes despite `few_minority` and absent CNA | adds an independent US metastatic WES cohort | high small-N variance and weak mutation-only calibration |
     | C | Retire standalone (`No`) | leaves MET500 out of standalone tabular benchmarks | avoids tiny-N 11-class evaluation | loses an independent external metastatic shift test set |

   * **Recommendation:** A, keeping MET500 in 2nd Tier as an external mutation-only shift comparator while shipping the larger Tier-1 D1 cohorts. **Decision:** A, B, or C?

   [^1]: **TP-5** / **TP-8** (Must / Should) and **BIO-TP5**: standalone Tier-1 biomedical cohorts require at least 15 patients per class (>= 5 per test fold); classes of 13–14 patients sit in Tier 2.
   [^2]: **CLEAN-5** (Should): all 753 all-missing CNA columns, 67 constant columns, and 22 exact duplicate rare-mutation columns are dropped cleanly.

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
