---
unique_name: cho_nsclc_antipd1_gse126044
name: Cho 2020 NSCLC anti-PD-1 pre-treatment bulk RNA-seq response cohort (GSE126044)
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
year: '2020'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s12276-020-00493-8
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE126044
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`Too Small`, `TP-5`, `BIO-TP5` Tier 3): pre-treatment bulk RNA-seq of only **16 NSCLC patients (5 responders / 11 non-responders)** treated with anti-PD-1 fails `TP-5` (Must) & `BIO-TP5` Tier 3 (`N=16 < 25, N_min=5 < 8`, ~1.7 positives/test fold) and is superseded standalone by `su2c_mark_nsclc_icb_2023` (N=136, 8.5× larger); **participates strictly as a held-out fold inside pooled multi-cohort R1 LOCO (`N=1,210`)**.
- Source: Cho et al., "Genome-wide identification of differentially methylated promoters and enhancers associated with response to anti-PD-1 therapy in non-small cell lung cancer", *Experimental & Molecular Medicine* 52:1550-1561 (2020, DOI 10.1038/s12276-020-00493-8); NCBI GEO `GSE126044`. BioGAPs `R1_GSE126044` as audited: 16 unique pre-treatment (`timepoint='pre'`) patients × 18,678 cols (18,667 HGNC raw counts, 0% missing). Target `responder`: **5 responders (`1`, 31.3%)**, 11 non-responders (`0`, 68.8%), 0% missing.
- Use case: predicting anti-PD-1 response in NSCLC; clinically valid question (`USE-1`), but **severely underpowered** standalone (`N=16, N_min=5`, `TP-5` Must). Collection: small single-center discovery series (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` standalone (fails `TP-5`); eligible strictly as a held-out test fold inside pooled R1 LOCO (`[L-PLACE.groups]`, documented separately for Stage 2).
- Siblings and duplicates: `su2c_mark_nsclc_icb_2023` (N=136 NSCLC, 8.5× larger), `jung_nsclc_icb_gse135222` (N=27 NSCLC, Tier 2). External collections: BioGAPs (`R1_GSE126044`), NCBI GEO.
- Better data: `su2c_mark_nsclc_icb_2023` (N=136, 52 responders) completely supersedes standalone NSCLC evaluation; pooled R1 LOCO (`N=1,210`) retains GSE126044 as an external test fold.
- Papers and pages: Cho et al. 2020 *Exp Mol Med* (Korea University NSCLC anti-PD-1 cohort).
- Metric: paper reports exploratory differential expression without a fixed clinical threshold (MET-6), fallback `roc_auc` (MET-1, MET-8).
- Risks documented: (1) fails `TP-5` Must / `BIO-TP5` Tier 3 standalone (`N=16 < 25, N_min=5 < 8`, 1.7 positives/fold); (2) strip `recist_raw` (`LEAK-10`) inside pooled R1 LOCO; (3) zero global z-score leak verified (`100%` integer raw counts, `frac_z_like=0.0`). Excluded from standalone Stage 2 curation.

## Review

**Outcome:** not added; too small for standalone supervised splitting (Too Small). Pre-treatment NSCLC anti-PD-1 cohort holds only 16 patients and 5 responders.

**Main points:** Confirm `No` standalone (held-out pooled R1 LOCO fold only)?

**Record judgment:** rejected standalone (N=16 < 25, 5 responders < 8).

**Issues for the curator:**

1. **Confirm `No` standalone due to N=16 and only 5 responders?**

   * **Problem:**
     - Sixteen patients and 5 responders yield just 1-2 positive rows per 3-fold test split, far below the hard standalone floor[^1].
     - The cohort is preserved strictly as an external held-out trial fold inside pooled R1 LOCO.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out as `No` standalone (implemented) | keeps record rejected (`Too Small`) | prevents 1-positive fold noise | none found |
     | B | Add standalone | builds 16-row folder | none found | mathematically uninformative 5-row test splits |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** (Must): hard Tier-3 floor excludes N < 25 or N_min < 8 from standalone curation.

## Reference

@article{cho2020nsclc,
  title={Genome-wide identification of differentially methylated promoters and enhancers associated with response to anti-PD-1 therapy in non-small cell lung cancer},
  author={Cho, Jang-Won and Hong, Min Hee and Ha, Sang-Jun and Kim, Young-Joon and Cho, Byoung Chul and Lee, Insuk and Kim, Hye Ryun},
  journal={Experimental \& Molecular Medicine},
  volume={52},
  pages={1550--1561},
  year={2020},
  doi={10.1038/s12276-020-00493-8}
}
