---
unique_name: snyder_2017_urothelial_atezolizumab
name: Snyder 2017 urothelial carcinoma anti-PD-L1 atezolizumab pre-treatment RNA-seq response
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
original_source: Other
year: '2017'
collection_period: 2014-2016
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1371/journal.pmed.1002309
- https://zenodo.org/records/7332266
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`Too Small`, `TP-5`, `BIO-TP5` Tier 3): pre-treatment bulk RNA-seq of only **21 urothelial carcinoma patients (7 responders / 14 non-responders)** treated with atezolizumab fails `TP-5` (Must) & `BIO-TP5` Tier 3 (`N=21 < 25, N_min=7 < 8`, ~2.3 positives/test fold) and is superseded standalone by `imvigor210_checkpoint_response` (N=298, 14× larger in the same disease & drug); **participates strictly as a held-out test fold inside pooled multi-cohort R1 LOCO (`N=1,210`)**.
- Source: Snyder et al., "Contribution of systemic and somatic factors to clinical response and resistance to PD-L1 blockade in urothelial cancer: an exploratory multi-omic analysis", *PLOS Medicine* 14(5):e1002309 (2017, DOI 10.1371/journal.pmed.1002309); Zenodo `7332266` (CC0 1.0 Public Domain). BioGAPs `R1_SNYDER_2017_BLCA` as audited: 21 unique pre-treatment (`timepoint='pre'`) patients × 24,670 cols (24,659 HGNC TPM genes, 0% missing). Target `responder` (CR 5 + PR 2 = 7 vs SD 5 + PD 9 = 14): **7 responders (`1`, 33.3%)**, 14 non-responders (`0`, 66.7%), 0% missing.
- Use case: predicting anti-PD-L1 atezolizumab response in urothelial carcinoma; clinically valid question (`USE-1`), but **individually underpowered** (`N=21, N_min=7`, `TP-5` Must). Collection: single-center clinical trial cohort without per-patient dates (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` standalone (fails `TP-5`); eligible strictly as a held-out fold inside pooled R1 LOCO (`[L-PLACE.groups]`, documented separately for Stage 2).
- Siblings and duplicates: `imvigor210_checkpoint_response` (N=298 BLCA atezolizumab, 14× larger), `rose_urothelial_icb_gse176307` (N=87 BLCA, 4× larger), `cri_iatlas_checkpoint_inhibitor`. External collections: BioGAPs (`R1_SNYDER_2017_BLCA`), Zenodo (`7332266`).
- Better data: `imvigor210_checkpoint_response` (N=298, 68 responders, same disease & drug) and `rose_urothelial_icb_gse176307` (N=87) completely supersede standalone evaluation; pooled R1 LOCO (`N=1,210`) retains Snyder 2017 as an external fold.
- Papers and pages: Snyder et al. 2017 *PLOS Medicine* (PMID 28552987).
- Metric: paper is exploratory multi-omic analysis without a fixed threshold (MET-6), fallback `roc_auc` (MET-1, MET-8).
- Risks documented: (1) fails `TP-5` Must / `BIO-TP5` Tier 3 standalone (`N=21 < 25, N_min=7 < 8`); (2) strip `recist_raw` (`LEAK-10`) inside pooled R1 LOCO; (3) zero global z-score leak verified (`frac_z_like=0.0`, median mean 3.72). Excluded from standalone Stage 2 curation.

## Review

**Outcome:** not added; too small for standalone supervised splitting (Too Small). Pre-treatment urothelial atezolizumab cohort holds only 21 patients (7 responders).

**Main points:** Confirm `No` standalone (held-out pooled R1 LOCO fold only)?

**Record judgment:** rejected standalone (N=21 < 25, 7 responders < 8).

**Issues for the curator:**

1. **Confirm `No` standalone due to N=21 and only 7 responders?**

   * **Problem:**
     - Twenty-one patients and 7 responders fall below both the hard sample-size floor (N >= 25) and minority-class floor (N_min >= 8)[^1].
     - The cohort remains usable only as an external held-out trial fold inside pooled multi-cohort R1 LOCO.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out as `No` standalone (implemented) | keeps record rejected (`Too Small`) | upholds hard minimum size policy | none found |
     | B | Add standalone | builds 21-row folder | none found | 7-row test folds with 2 positives cannot rank models |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** (Must): hard Tier-3 floor excludes N < 25 or N_min < 8 from standalone curation.

## Reference

@article{snyder2017urothelial,
  title={Contribution of systemic and somatic factors to clinical response and resistance to PD-L1 blockade in urothelial cancer: an exploratory multi-omic analysis},
  author={Snyder, Alexandra and Nathanson, Tavi and Funt, Samuel A and Ahuja, Arun and Buros Novik, Jacqueline and Hellmann, Matthew D and Chang, Emily and Aksoy, Bülent Arman and Al-Ahmadie, Hikmat and Yusko, Erik and others},
  journal={PLOS Medicine},
  volume={14},
  number={5},
  pages={e1002309},
  year={2017},
  doi={10.1371/journal.pmed.1002309}
}
