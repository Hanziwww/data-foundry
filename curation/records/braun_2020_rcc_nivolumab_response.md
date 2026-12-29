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
