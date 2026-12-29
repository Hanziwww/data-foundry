---
unique_name: kim_2018_gastric_pembrolizumab_prjeb25780
name: Kim 2018 metastatic gastric cancer anti-PD-1 pembrolizumab pre-treatment RNA-seq response (PRJEB25780)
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
original_source: Other
year: '2018'
collection_period: 2016-2017
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41591-018-0101-z
- https://zenodo.org/records/7332153
- https://www.ebi.ac.uk/ena/browser/view/PRJEB25780
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1 (`Too Small`, updated `BIO-TP5` Tier 2): Phase 2 metastatic gastric cancer anti-PD-1 pembrolizumab pre-treatment RNA-seq cohort (N=45: 13 responders / 32 non-responders; 36,668 raw counts, CC-BY-4.0 Zenodo); because `N_min=13 < 15` gives only ~4.3 positives/test fold in 3-fold CV (below `probe task`'s `few_minority < 5` floor), **pooled multi-cohort R1 LOCO (`N=1,210`) is strongly preferred over standalone Stage-2 curation**.
- Source: Kim et al., "Comprehensive molecular characterization of clinical responses to PD-1 inhibition in metastatic gastric cancer", *Nature Medicine* 24(9):1449-1458 (2018, DOI 10.1038/s41591-018-0101-z); ENA `PRJEB25780` / Zenodo `7332153` (CC-BY-4.0). BioGAPs `R1_KIM_2018_GASTRIC` as audited: 45 unique pre-treatment (`timepoint='pre'`) patients × 36,679 cols (36,668 HGNC raw counts, 0% missing). Target `responder` (CR/PR 13 vs SD 14 + PD 18 = 32): 13 responders (`1`, 28.9%), 32 non-responders (`0`, 71.1%), 0% missing.
- Use case: a gastrointestinal oncologist predicting pembrolizumab response in metastatic gastric cancer from pre-treatment tumor RNA-seq; fit direct (prospective single-center Phase 2 trial -> RECIST response; USE-1). Collection: Phase 2 trial NCT02589496 at Samsung Medical Center without per-patient date column (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: single center; **strongly recommended as an external held-out gastric-cancer trial fold inside pooled 16-cohort R1 LOCO** `[L-PLACE.groups]` rather than standalone CV!).
- Siblings and duplicates: `cri_iatlas_checkpoint_inhibitor`, `imvigor210_checkpoint_response`, `su2c_mark_nsclc_icb_2023`. External collections: BioGAPs (`R1_KIM_2018_GASTRIC`), Zenodo (`7332153`), ENA.
- Better data: pooled BioGAPs R1 LOCO (`N=1,210` across 16 open RNA-seq cohorts over 17,367 shared HGNC genes) resolves the standalone minority-count limitation while retaining Kim 2018 as a distinct gastric-cancer test fold.
- Papers and pages: Kim et al. 2018 *Nature Medicine* (PMID 30013197; links MSI-H, EBV+, and mesenchymal subtypes to pembrolizumab response).
- Metric: paper reports response rate by molecular subtype without a fixed probability threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) **Updated `BIO-TP5` Tier 2 (`N_min=13 < 15`, `Too Small`)**: ~4.3 positives/test fold in 3-fold CV falls below `probe task`'s `few_minority < 5` threshold -> do NOT ship standalone unless explicitly requested by curators; include in pooled R1 LOCO; (2) MUST strip `recist_raw` (`LEAK-10`) and constant metadata/ID cols; (3) zero global z-score leak verified (`100%` integer raw counts, `frac_z_like=0.0`). Open CC-BY-4.0 Zenodo download.
- Priority: gap 0, use case + (real oncology decision), source + (*Nature Medicine* + CC-BY-4.0 Zenodo), shape - (Tier 2: only 13 responders -> 4.3/fold standalone), risk - (high standalone variance; pooled R1 LOCO preferred).

## Review

**Outcome:** not added; below standalone minority-class floor (Too Small standalone; reserved for pooled multi-cohort R1 LOCO). Pre-treatment gastric cancer pembrolizumab cohort holds 13 responders across 45 patients.

**Main points:** Confirm reserving for pooled multi-cohort R1 LOCO rather than adding standalone?

**Record judgment:** valid pre-treatment gastric RNA-seq cohort (N=45, 13 responders / 32 non-responders, zero leaks), parked as Tier 2 because 3-fold CV yields ~4.3 responders per test fold.

**Issues for the curator:**

1. **Leave out as standalone and reserve for pooled 16-cohort R1 LOCO?**

   * **Problem:**
     - Only 13 responders exist across 45 patients, falling just below the 15-minority Tier-1 standalone threshold (~4.3 responders per test fold)[^1].
     - Keeping all 45 patients intact as one held-out gastric-cancer trial fold in pooled R1 LOCO avoids fragmenting the 13 responders.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Leave out standalone / reserve for pooled LOCO (implemented) | keeps record `TBD -> 2nd Tier` without standalone folder | respects >= 5 minority/fold stability floor | omits gastric cancer from standalone R1 |
     | B | Add standalone | builds 45-row standalone folder | adds gastric cancer standalone | 4 responders per fold yields high metric variance |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **TP-5** (Should): biomedical Tier-1 standalone floor requires N >= 40 and N_min >= 15.

## Reference

@article{kim2018gastric,
  title={Comprehensive molecular characterization of clinical responses to PD-1 inhibition in metastatic gastric cancer},
  author={Kim, Seung Tae and Cristescu, Razvan and Bass, Adam J and Kim, Kyoung-Mee and Odegaard, Justin I and Kim, Kyung and Liu, Xiao Qiao and Sher, Xinwei and Jung, Hun and Lee, Minjung and others},
  journal={Nature Medicine},
  volume={24},
  number={9},
  pages={1449--1458},
  year={2018},
  doi={10.1038/s41591-018-0101-z}
}
