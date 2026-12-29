---
unique_name: braun_2020_rcc_nivolumab_response
name: Braun 2020 CheckMate 009/010/025 ccRCC anti-PD-1 nivolumab pre-treatment RNA-seq response
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> Yes
priority: 3
tags:
- AI-Filled (Verify)
- Clinical Study
- 'Samples: Over Time'
- 'Time: Lost'
- 'Target: Varying Delay'
- Tiny Data
- Many features
- Random (IID)
collections:
- BioGAPs
original_source: Other
year: '2020'
collection_period: 2011-2015
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41591-020-0839-y
- https://static-content.springer.com/esm/art%3A10.1038%2Fs41591-020-0839-y/MediaObjects/41591_2020_839_MOESM2_ESM.xlsx
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: pre-treatment bulk RNA-seq of 172 clear-cell renal cell carcinoma (ccRCC) patients treated with anti-PD-1 nivolumab across CheckMate 009/010/025 trials (39 responders / 133 non-responders; 43,790 HGNC genes), cleanly passing updated `BIO-TP5` Tier 1 (`N=172, N_min=39 >= 15`) with zero global z-scoring and CC-BY-4.0 provenance; also a core cohort for pooled multi-trial R1 LOCO.
- Source: Braun et al., "Interplay of somatic alterations and immune infiltration modulates response to PD-1 blockade in advanced clear cell renal cell carcinoma", *Nature Medicine* 26(6):909-918 (2020, DOI 10.1038/s41591-020-0839-y; Nature Medicine ESM Table S2, CC-BY-4.0). BioGAPs `R1_BRAUN_2020_RCC` as audited: 172 unique pre-treatment (`timepoint='pre'`) patients × 43,801 cols (43,790 HGNC genes, `upper_quartile_log2_norm`, 0% missing, 0% zero-var). Target `responder` (CR/PR=1 vs SD/PD=0): 39 responders (`1`, 22.7%), 133 non-responders (`0`, 77.3%), 0% missing.
- Use case: a medical oncologist deciding whether to initiate anti-PD-1 nivolumab in advanced ccRCC using pre-treatment tumor RNA-seq; fit direct for pre-treatment response stratification (approximate: pooled trial population, all treated; USE-1). Collection: pooled CheckMate 009/010/025 clinical trials with no per-patient date column or trial-ID column in the BioGAPs parquet (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 pre-treatment row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: individual trial IDs CM-009/010/025 are not retained in the harmonized BioGAPs parquet; transfer to another clinical trial is tested directly inside BioGAPs' pooled 16-cohort R1 RNA-seq LOCO benchmark, `N=1,210`); open: check whether raw ESM Table S2 retains `Cohort` (`CM-009/010/025`) if trial grouping is preferred.
- Siblings and duplicates: `immotion150_rcc_atezolizumab_response` (different ccRCC anti-PD-L1 trial, PROV-7); `cri_iatlas_checkpoint_inhibitor` (pan-ICB portal — note Braun 2020 is included in newer iAtlas releases, PROV-4 if both enter); `imvigor210_checkpoint_response`. External collections: BioGAPs (`R1_BRAUN_2020_RCC`).
- Better data: `cri_iatlas_checkpoint_inhibitor` / pooled BioGAPs R1 LOCO (`N=1,210` across 16 open RNA-seq cohorts over 17,367 shared HGNC genes) pools multi-trial generalization, while Braun 2020 is the largest open anti-PD-1 ccRCC trial cohort.
- Papers and pages: Braun et al. 2020 *Nature Medicine* (PMID 32472114).
- Metric: paper evaluates RECIST response and survival associations without a fixed probability threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) **CRITICAL direct leak column (`LEAK-10`)**: MUST strip `recist_raw` (`PD/SD/CR/PR`) and constant metadata cols (`cohort_id`, `cancer_type`, `therapy_class`, `platform`, `strand_protocol`, `expression_unit`, `timepoint`, IDs); (2) zero global z-score leak verified (`frac_z_like=0.0`, median mean 28.52, std 1.25; library-size `p>0.11`; note mild `LEAK-30` upper-quartile per-sample normalization); (3) `BIO-WIDE` memory protocol for 43,790 genes; 13 minority/test fold in 3-fold CV (cleanly above `TP-5` and `splits_test_minority_few`). Open CC-BY-4.0 Nature ESM download.
- Priority: gap 0, use case + (real oncology treatment-selection decision), source + (*Nature Medicine* CC-BY-4.0), shape + (N=172, 39 responders, 0% NA, zero z-score leak), risk - (no per-trial column in parquet and wide p=43,790; also overlaps pooled ICB meta-cohorts).

## Review

**Outcome:** added; recommended `No` (Unpredictable) standalone, reserve for pooled multi-cohort R1 LOCO. Bulk pre-treatment RNA-seq alone shows near-chance signal for nivolumab response in clear-cell RCC.

**Main points:** Retire standalone for weak/near-null bulk RNA-seq signal, or keep as a hard realistic oncology benchmark?

**Record judgment:** valid pre-treatment clinical trial data (CheckMate 009/010/025, N=172, zero leaks), but bulk RNA-seq probes score near chance across linear and tree models (matching Braun et al. 2020's biological finding in ccRCC).

**Issues for the curator:**

1. **Retire standalone for weak bulk RNA-seq predictive signal or keep as a hard oncology cohort?**

   * **Problem:**
     - Full-matrix L2 logistic regression (AUROC 0.447-0.466), top-2k-variance Linear (0.473), and top-2k-variance LightGBM (0.478) all score near or below chance on the 172 ccRCC patients[^1].
     - Only top-500-variance Random Forest edges marginally above chance (AUROC 0.521 +/- 0.094, beating 0.5 on 67% of splits), reflecting the known weak predictive power of bulk immune transcripts in ccRCC.
   * **Experiments:**

     | Model family | Feature subset | Splits | Mean ROC AUC | Shuffled / Note |
     |---|---|---|---|---|
     | Full-matrix L2 (C=0.001..0.1) | 43,790 genes | 15 | 0.456-0.466 | beats 0.5 on 27-40% of splits |
     | Regularized Linear | Top-2k train var | 6 | 0.473 | shuffled 0.502 |
     | LightGBM | Top-2k train var | 6 | 0.478 | shuffled 0.389 |
     | Random Forest | Top-500 train var | 15 | 0.521 +/- 0.094 | beats 0.5 on 67% of splits |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Retire standalone / reserve for pooled R1 LOCO | sets standalone verdict to `No` (`Unpredictable`) | avoids noisy near-null standalone evaluation | removes second-largest R1 ICB trial cohort from standalone list |
     | B | Keep standalone (implemented) | ships N=172 CheckMate ccRCC cohort | preserves authentic negative/hard clinical genomics benchmark | model rankings are noisy near 0.50 |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-1** and **TP-2** (Must): benchmark datasets should demonstrate reliable learnability above chance across models.

## Reference

@article{braun2020rcc,
  title={Interplay of somatic alterations and immune infiltration modulates response to PD-1 blockade in advanced clear cell renal cell carcinoma},
  author={Braun, David A and Hou, Yue and Bakouny, Ziad and Ficial, Miriam and Sant' Angelo, Miriam and Forman, Juliet and Ross-Macdonald, Petra and Berger, Ashton C and Jegede, Opeyemi A and Elagina, Liudmila and others},
  journal={Nature Medicine},
  volume={26},
  number={6},
  pages={909--918},
  year={2020},
  doi={10.1038/s41591-020-0839-y}
}
