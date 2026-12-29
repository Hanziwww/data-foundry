---
unique_name: prat_pancancer_nanostring_icb_gse93157
name: Prat 2017 multi-cancer anti-PD-1 pre-treatment NanoString PanCancer Immune cohort (GSE93157)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Varying Delay'
- Tiny Data
- Random (IID)
collections:
- BioGAPs
original_source: GOV Website
year: '2017'
collection_period: 2014-2016
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1158/0008-5472.CAN-16-3556
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE93157
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: multi-cancer (melanoma, LUAD, LUSC, HNSC) pre-treatment clinical NanoString nCounter PanCancer Immune panel (N=65: 20 responders / 45 non-responders; 765 genes with 40 all-NaN probes to drop -> 725 active immune genes), passing updated `BIO-TP5` Tier 1 (`N=65 >= 40, N_min=20 >= 15`, ~6.7 positives/fold) as a compact targeted clinical assay complementary to whole-transcriptome RNA-seq.
- Source: Prat et al., "Immune-related gene expression profiling after PD-1 blockade in non-small cell lung carcinoma, head and neck squamous cell carcinoma, and melanoma", *Cancer Research* 77(13):3540-3550 (2017, DOI 10.1158/0008-5472.CAN-16-3556); NCBI GEO `GSE93157`. BioGAPs `R1_GSE93157` as audited: 65 unique pre-treatment (`timepoint='pre'`) patients across 4 cancer types (`SKCM` 25, `LUAD` 22, `LUSC` 13, `HNSC` 5; response balanced across cancer types `chi2_p=0.799`) × 776 cols (765 `nanostring_log2` probes, 5.23% NaN driven by **40 all-NaN genes** -> 725 active probes). Target `responder` (CR 3 + PR 17 = 20 vs SD 16 + PD 29 = 45): 20 responders (`1`, 30.8%), 45 non-responders (`0`, 69.2%), 0% missing.
- Use case: an oncologist using a targeted FFPE-compatible clinical NanoString immune gene panel (725 genes, cheaper and more clinic-ready than bulk RNA-seq) to predict anti-PD-1 response across solid tumors; fit direct (prospective/retrospective clinical FFPE cohort -> RECIST response; USE-1). Collection: clinical multi-cancer cohort without per-patient date column in GEO (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: no hospital site column in GEO, and 4 cancer types include `HNSC=5` which is too small for cancer-type LOO; cancer type kept as baseline clinical feature); open: none.
- Siblings and duplicates: `gse176178_bladder_bcg_response` (different NanoString bladder BCG cohort, PROV-7); `imvigor210_checkpoint_response`, `su2c_mark_nsclc_icb_2023` (whole-transcriptome RNA-seq cohorts). External collections: BioGAPs (`R1_GSE93157`), NCBI GEO.
- Better data: larger whole-transcriptome ICB cohorts exist (`imvigor210_checkpoint_response`, `braun_2020_rcc_nivolumab_response`, `su2c_mark_nsclc_icb_2023`), but GSE93157 is the canonical open **NanoString PanCancer Immune** targeted clinical panel cohort.
- Papers and pages: Prat et al. 2017 *Cancer Research* (derives 12 immune signatures predicting anti-PD-1 response & PFS).
- Metric: paper reports AUROC for immune signatures predicting objective response (`MET-1`, `MET-5`), so `roc_auc`; inputs none.
- Risks for /add-dataset: (1) MUST strip `recist_raw` (`LEAK-10`) and constant metadata/ID cols, while keeping `cancer_type` (`SKCM/LUAD/LUSC/HNSC`, balanced `p=0.799`) as a valid baseline clinical feature; (2) **Drop 40 all-NaN columns** in `_clean()` (`CLEAN-5`, leaving 725 measured probes); note 9 slightly negative log2 values down to `-1.47` (valid background-subtracted NanoString log2); (3) **Compact N (`BIO-TP5` Tier 1)**: 20 responders -> ~6.7/test fold in 3-fold CV (requires accepting `splits_test_minority_few` warning + `TP-2` signal verification); (4) zero global z-score leak verified (`frac_z_like=0.0`, median mean 7.35). Open public GEO download.
- Priority: gap 0, use case + (clinic-ready FFPE NanoString treatment decision), source + (*Cancer Research* + GEO), shape 0 (compact N=65, 20 positives, 725 immune genes), risk - (small N=65 -> 6.7 positives/fold and 40 all-NaN probes to clean).

## Review

**Outcome:** added; recommended `No` (Unpredictable). Small 4-cancer NanoString immune panel cohort (N=65) fails official task signal probe; recommended not to ship standalone.

**Main points:** Retire standalone for zero official task-probe signal (`no_signal`, `unstable`)?

**Record judgment:** valid pre-treatment NanoString panel (N=65, 725 measured probes + cancer type, zero leaks), but official task probe flags `no_signal` and `unstable` (Linear beats dummy on only 30% of splits).

**Issues for the curator:**

1. **Retire `prat_pancancer_nanostring_icb_gse93157` standalone as unpredictable?**

   * **Problem:**
     - Official task probes flag `no_signal` and `unstable` across all families, with the best model (linear) beating the dummy on only 30% of 60 splits (6 responders per test fold)[^1].
     - Pooling four distinct tumor types (SKCM 25, LUAD 22, LUSC 13, HNSC 5) in only 65 patients leaves strong-regularization L2 at 0.532 +/- 0.092 and Random Forest at 0.457.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Retire as `No` (`Unpredictable`) | excludes noisy 65-patient pan-cancer cohort | avoids grading models on noise; aligns with task probe flags | loses the only NanoString immune panel in R1 |
     | B | Keep standalone (implemented) | ships N=65, 726-feature table as defined | preserves compact targeted immune-panel benchmark | fails official learnability and stability checks |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-1**, **TP-2**, and **TP-5** (Must): tasks must show stable learnable signal above dummy controls.

## Reference

@article{prat2017nanostring,
  title={Immune-related gene expression profiling after PD-1 blockade in non-small cell lung carcinoma, head and neck squamous cell carcinoma, and melanoma},
  author={Prat, Aleix and Navarro, Alejandro and Par{\'e}, Laia and Reguart, Noem{\'i} and Galv{\'a}n, Patricia and Pascual, Tom{\'a}s and Mart{\'i}nez, Antonio and Nuciforo, Paolo and Comerma, Laura and Alos, Lucia and others},
  journal={Cancer Research},
  volume={77},
  number={13},
  pages={3540--3550},
  year={2017},
  doi={10.1158/0008-5472.CAN-16-3556}
}
