---
unique_name: van_allen_2015_melanoma_ipilimumab
name: Van Allen 2015 metastatic melanoma anti-CTLA-4 ipilimumab pre-treatment RNA-seq response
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
year: '2015'
collection_period: before 2015
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1126/science.aad0095
- https://zenodo.org/records/7332289
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `No` (`Too Small`, `TP-5`, `BIO-TP5` Tier 3): pre-treatment bulk RNA-seq of 41 metastatic melanoma patients treated with anti-CTLA-4 ipilimumab contains **only 7 responders** (7 pos / 34 neg -> ~2.3 positives/test fold in 3-fold CV, below `parkinsons`' retired 8-subject floor and below `BIO-TP5` Tier 3 floor `N_min < 8`), so it cannot ship standalone under `TP-5` (Must); **remains valuable strictly as a held-out anti-CTLA-4 evaluation fold inside pooled multi-cohort R1 LOCO (`N=1,210`)**.
- Source: Van Allen et al., "Genomic correlates of response to CTLA-4 blockade in metastatic melanoma", *Science* 350(6257):207-211 (2015, DOI 10.1126/science.aad0095); Zenodo `7332289` (CC0 1.0, cross-checked against cBioPortal `skcm_dfci_2015`). BioGAPs `R1_VAN_ALLEN_2015_MELANOMA` as audited: 41 unique pre-treatment (`timepoint='pre'`) patients × 34,052 cols (34,041 HGNC TPM genes, 0% missing, 8,546 zero-var -> 25,495 active genes). Target `responder` (CR 2 + PR 5 = 7 vs SD 7 + PD 27 = 34): **7 responders (`1`, 17.1%)**, 34 non-responders (`0`, 82.9%), 0% missing.
- Use case: predicting anti-CTLA-4 ipilimumab response in metastatic melanoma from pre-treatment tumor RNA-seq; clinically valid oncology question (`USE-1`), but **individually underpowered** for standalone tabular ML benchmarking (2.3 responders per test fold gives unacceptably noisy AUROC variance, `TP-5` Must). Collection: single-cohort clinical series without per-patient date column (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` standalone (fails `TP-5`); eligible strictly as a held-out cohort fold inside pooled R1 LOCO (`[L-PLACE.groups]`, 7 pos / 34 neg in test fold, documented separately for Stage 2).
- Siblings and duplicates: `gide_melanoma_checkpoint_response` (N=41, 19 pos), `gse91061_melanoma_nivolumab_response` (N=49, 10 pos), `gse78220_melanoma_antipd1_response` (N=26, 14 pos), `cri_iatlas_checkpoint_inhibitor` (overlaps Van Allen 2015, PROV-4). External collections: BioGAPs (`R1_VAN_ALLEN_2015_MELANOMA`), Zenodo (`7332289`).
- Better data: pooled BioGAPs R1 LOCO (`N=1,210`) / `cri_iatlas_checkpoint_inhibitor` aggregates this and 15 other RNA-seq ICB trials.
- Papers and pages: Van Allen et al. 2015 *Science* (PMID 26359337; landmark cytolytic/neoantigen melanoma ICB study).
- Metric: paper evaluates response/benefit groups without a fixed probability threshold (MET-6), fallback `roc_auc` (MET-1, MET-8).
- Risks documented: (1) fails `TP-5` Must / `BIO-TP5` Tier 3 standalone (`N_min=7 < 8`, 2.3 positives/fold); (2) strip `recist_raw` (`LEAK-10`) and 8,546 zero-var genes inside pooled R1 LOCO; (3) zero global z-score leak verified (`frac_z_like=0.0`, median mean 5.86). Excluded from standalone Stage 2 curation.

## Review

**Outcome:** not added; too small for standalone supervised splitting (Too Small). Pre-treatment melanoma anti-CTLA-4 cohort has only 7 responders across 41 patients.

**Main points:** Confirm `No` standalone (held-out pooled R1 LOCO fold only)?

**Record judgment:** rejected standalone (N=41, only 7 responders -> ~2.3 positives per 3-fold test split, below hard minority floor).

**Issues for the curator:**

1. **Confirm `No` standalone due to having only 7 minority-class responders?**

   * **Problem:**
     - Only 7 responders exist across 41 patients, putting the cohort below the hard minimum of 8 minority cases needed for standalone 3-fold cross-validation[^1].
     - Retaining the cohort solely as a held-out external fold inside pooled R1 LOCO preserves scientific reuse without unstable 2-positive splits.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out as `No` standalone (implemented) | keeps record rejected (`Too Small`) for standalone benchmarking | enforces hard minority-class stability floor | not benchmarked standalone |
     | B | Add standalone | builds 41-row folder with 2-3 positives/fold | none found | fails hard minority-count floor |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** (Must): standalone supervised tasks require at least 8 minority-class instances (Tier-3 floor).

## Reference

@article{vanallen2015melanoma,
  title={Genomic correlates of response to CTLA-4 blockade in metastatic melanoma},
  author={Van Allen, Eliezer M and Miao, Diana and Schilling, Bastian and Shukla, Sachet A and Blank, Christian and Zimmer, Lisa and Sucker, Antje and Hillen, Uwe and Foppen, Marnix H Geukes and Goldinger, Simone M and others},
  journal={Science},
  volume={350},
  number={6257},
  pages={207--211},
  year={2015},
  doi={10.1126/science.aad0095}
}
