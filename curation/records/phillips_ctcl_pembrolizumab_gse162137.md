---
unique_name: phillips_ctcl_pembrolizumab_gse162137
name: Phillips 2021 cutaneous T-cell lymphoma anti-PD-1 pembrolizumab pre-treatment RNA-seq response (GSE162137)
checked_by:
- AI (UNVERIFIED)
suggestion: 'No'
decision_markers:
- Too Small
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
original_source: GOV Website
year: '2021'
collection_period: 2015-2017
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41467-021-26974-6
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162137
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`Too Small`, `TP-5`, `BIO-TP5` Tier 3): pre-treatment bulk RNA-seq of only **14 cutaneous T-cell lymphoma (CTCL) patients (7 responders / 7 non-responders)** across 56,657 genes (58.1% zero-variance: 32,920 constant columns) fails `TP-5` (Must) & `BIO-TP5` Tier 3 (`N=14 < 25, N_min=7 < 8`, ~2.3 positives/test fold); **participates strictly as a rare-cancer held-out test fold inside pooled multi-cohort R1 LOCO (`N=1,210`)**.
- Source: Phillips et al., "Immune cell topography predicts response to PD-1 blockade in cutaneous T cell lymphoma", *Nature Communications* 12:6726 (2021, DOI 10.1038/s41467-021-26974-6); NCBI GEO `GSE162137`. BioGAPs `R1_GSE162137` as audited: 14 unique pre-treatment (`timepoint='pre'`) patients × 56,668 cols (56,657 HGNC raw counts, 0% missing, **32,920 [58.1%] zero-variance genes**). Target `responder`: **7 responders (`1`, 50.0%)**, 7 non-responders (`0`, 50.0%), 0% missing.
- Use case: predicting anti-PD-1 pembrolizumab response in rare cutaneous T-cell lymphoma; clinically valid precision-oncology question (`USE-1`), but **severely underpowered** standalone (`N=14, N_min=7`, `TP-5` Must). Collection: Phase 2 CTCL trial CITN-10 without per-patient dates (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` standalone (fails `TP-5`); eligible strictly as a rare-cancer held-out fold inside pooled R1 LOCO (`[L-PLACE.groups]`, documented separately for Stage 2).
- Siblings and duplicates: `imvigor210_checkpoint_response`, `braun_2020_rcc_nivolumab_response`, `su2c_mark_nsclc_icb_2023`. External collections: BioGAPs (`R1_GSE162137`), NCBI GEO.
- Better data: pooled BioGAPs R1 LOCO (`N=1,210` across 16 open RNA-seq cohorts) enables zero-shot cross-cancer testing on CTCL without standalone `N=14` overfitting.
- Papers and pages: Phillips et al. 2021 *Nature Communications* (PMID 34785662; CITN-10 trial).
- Metric: paper primarily evaluates spatial CODEX protein score rather than bulk RNA-seq classifier (`MET-6`), fallback `roc_auc` (MET-1, MET-8).
- Risks documented: (1) fails `TP-5` Must / `BIO-TP5` Tier 3 standalone (`N=14 < 25, N_min=7 < 8`, 58.1% zero-var genes); (2) strip `recist_raw` (`LEAK-10`) inside pooled R1 LOCO; (3) zero global z-score leak verified (`100%` integer raw counts, `frac_z_like=0.0`). Excluded from standalone Stage 2 curation.

## Review

**Outcome:** not added; too small for standalone supervised splitting (Too Small). Pre-treatment CTCL pembrolizumab cohort has only 14 patients and 58.1% zero-variance genes.

**Main points:** Confirm `No` standalone (held-out pooled R1 LOCO fold only)?

**Record judgment:** rejected standalone (N=14 < 25, 7 responders < 8, 32,920/56,657 zero-variance genes).

**Issues for the curator:**

1. **Confirm `No` standalone due to N=14?**

   * **Problem:**
     - Fourteen patients (7 responders, 7 non-responders) yield 4-5 row test splits, far below the hard standalone minimum[^1].
     - More than half the gene matrix (58.1%) has zero variance across these 14 patients.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out as `No` standalone (implemented) | keeps record rejected (`Too Small`) | upholds hard minimum size policy | none found |
     | B | Add standalone | builds 14-row folder | none found | 4-5 row test folds cannot distinguish models |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** (Must): hard Tier-3 floor excludes N < 25 or N_min < 8 from standalone curation.

## Reference

@article{phillips2021ctcl,
  title={Immune cell topography predicts response to PD-1 blockade in cutaneous T cell lymphoma},
  author={Phillips, Darci and Matusiak, Magdalena and Gutierrez, Bel{\'e}n R and Bhate, Salil S and Barlow, Graham L and Jiang, Sizun and Demeter, Janos and Smythe, Kimberly S and Pierce, Robert H and Fling, Steven P and others},
  journal={Nature Communications},
  volume={12},
  pages={6726},
  year={2021},
  doi={10.1038/s41467-021-26974-6}
}
