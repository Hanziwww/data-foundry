---
unique_name: jung_nsclc_icb_gse135222
name: Jung 2019 advanced NSCLC anti-PD-1/PD-L1 pre-treatment bulk RNA-seq response (GSE135222)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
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
year: '2019'
collection_period: Unknown
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41467-019-12159-9
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE135222
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1 (`Too Small`, `BIO-TP5` Tier 2): pre-treatment bulk RNA-seq of 27 advanced NSCLC patients treated with anti-PD-1/PD-L1 (8 responders / 19 non-responders; 34,041 TPM genes, 8,342 zero-var); underpowered standalone (`N=27 < 40`, `N_min=8 < 15`, ~2.7 positives/fold) and superseded standalone in NSCLC by `su2c_mark_nsclc_icb_2023` (N=136), **best used strictly as an external validation fold inside pooled R1 LOCO (`N=1,210`)**.
- Source: Jung et al., "DNA methylation loss promotes immune evasion of tumours with high mutation and copy number load", *Nature Communications* 10:4278 (2019, DOI 10.1038/s41467-019-12159-9); NCBI GEO `GSE135222`. BioGAPs `R1_GSE135222` as audited: 27 unique pre-treatment (`timepoint='pre'`) patients × 34,052 cols (34,041 HGNC TPM genes, 0% missing, 8,342 zero-var -> 25,699 active genes). Target `responder` (8 R / 19 NR): 8 responders (`1`, 29.6%), 19 non-responders (`0`, 70.4%), 0% missing.
- Use case: predicting anti-PD-1/PD-L1 clinical benefit in advanced NSCLC from pre-treatment tumor RNA-seq; fit direct clinically but severely underpowered standalone (`TP-5`, `BIO-TP5` Tier 2). Collection: clinical NSCLC cohort without per-patient date column (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` standalone (not recommended — **use inside pooled R1 LOCO `[L-PLACE.groups]`**); open: none.
- Siblings and duplicates: `su2c_mark_nsclc_icb_2023` (N=136 NSCLC, 5× larger, PROV-7), `cho_nsclc_antipd1_gse126044` (N=16 NSCLC, Tier 3 `No`). External collections: BioGAPs (`R1_GSE135222`), NCBI GEO.
- Better data: `su2c_mark_nsclc_icb_2023` (N=136, 52 responders, 2023) is 5× larger and newer for standalone NSCLC ICB response; pooled BioGAPs R1 LOCO (`N=1,210`) retains GSE135222 as an external Asian NSCLC validation fold.
- Papers and pages: Jung et al. 2019 *Nature Communications* (Korean NSCLC cohort).
- Metric: paper reports durable clinical benefit / PFS without a fixed probability threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) **`BIO-TP5` Tier 2 (`N=27 < 40`, `N_min=8 < 15`, `Too Small`)**: only 2.7 positives/fold in 3-fold CV -> do NOT ship standalone `dataset.py`; use inside pooled R1 LOCO; (2) MUST strip `recist_raw` (`LEAK-10`), drop 8,342 zero-var genes (`CLEAN-5`); (3) zero global z-score leak verified (`frac_z_like=0.0`, median mean 7.22). Open public GEO download.
- Priority: gap 0, use case + (real oncology decision), source + (*Nat Commun* + GEO), shape - (Tier 2: N=27, only 8 positives), risk - (underpowered standalone and superseded by `su2c_mark_nsclc_icb_2023`).

## Review

**Outcome:** not added; below standalone sample and minority-class floor (Too Small standalone; reserved for pooled multi-cohort R1 LOCO). Pre-treatment NSCLC cohort has only 27 patients and 8 responders.

**Main points:** Confirm reserving for pooled multi-cohort R1 LOCO rather than adding standalone?

**Record judgment:** Tier-2 small cohort (N=27, 8 responders / 19 non-responders; 8,342 zero-variance genes out of 34,041 TPM genes).

**Issues for the curator:**

1. **Leave out as standalone and reserve for pooled 16-cohort R1 LOCO?**

   * **Problem:**
     - Only 27 patients and 8 responders exist, yielding just 2-3 responders per 3-fold test split[^1].
     - Using the cohort as an intact held-out external trial fold in pooled R1 LOCO scores all 8 responders together.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out standalone / reserve for pooled LOCO (implemented) | keeps record `TBD -> 2nd Tier` without standalone folder | avoids 2-3 positive test folds | not available standalone |
     | B | Add standalone | builds 27-row standalone folder | none found | fails standalone size floor severely |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** (Should): biomedical Tier-1 standalone floor requires N >= 40 and N_min >= 15.

## Reference

@article{jung2019nsclc,
  title={DNA methylation loss promotes immune evasion of tumours with high mutation and copy number load},
  author={Jung, Hyunchul and Kim, Hyun Su and Kim, Jung Yong and Sun, Jong-Mu and Ahn, Jin Seok and Ahn, Myung-Ju and Park, Keunchil and Esteller, Manel and Lee, Se-Hoon and Choi, Jung Kyoon},
  journal={Nature Communications},
  volume={10},
  pages={4278},
  year={2019},
  doi={10.1038/s41467-019-12159-9}
}
