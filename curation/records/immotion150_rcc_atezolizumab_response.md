---
unique_name: immotion150_rcc_atezolizumab_response
name: McDermott 2018 IMmotion150 ccRCC anti-PD-L1 atezolizumab pre-treatment RNA-seq response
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
year: '2018'
collection_period: 2014-2016
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41591-018-0053-3
- https://datahub.assets.cbioportal.org/rcc_iatlas_immotion150_2018.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> Yes`, priority 3: Phase 2 IMmotion150 pre-treatment bulk RNA-seq of 165 metastatic ccRCC patients treated with anti-PD-L1 atezolizumab (48 responders / 117 non-responders; 59,368 genes, 16,116 zero-var to drop), cleanly passing updated `BIO-TP5` Tier 1 (`N=165, N_min=48 >= 15`) with zero global z-scoring.
- Source: McDermott et al., "Clinical activity and molecular correlates of response to atezolizumab alone or in combination with bevacizumab versus sunitinib in renal cell carcinoma", *Nature Medicine* 24(6):749-757 (2018, DOI 10.1038/s41591-018-0053-3; cBioPortal iAtlas `rcc_iatlas_immotion150_2018`, open access). BioGAPs `R1_IMMOTION150_RCC` as audited: 165 unique pre-treatment (`timepoint='pre'`) patients × 59,379 cols (59,368 HGNC `log2_tpm` genes, 0% missing, 16,116 zero-variance genes -> 43,252 active genes). Target `responder` (CR 16 + PR 32 = 48 vs SD 65 + PD 52 = 117): 48 responders (`1`, 29.1%), 117 non-responders (`0`, 70.9%), 0% missing.
- Use case: a medical oncologist stratifying advanced ccRCC patients for anti-PD-L1 atezolizumab-based therapy from pre-treatment tumor RNA-seq; fit direct (Phase 2 clinical trial baseline -> RECIST response; USE-1). Collection: multi-center Phase 2 trial (NCT01984242) without per-patient date or site column in the public release (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: single trial release with no site column; external trial transfer evaluated in pooled R1 LOCO); open: none.
- Siblings and duplicates: `braun_2020_rcc_nivolumab_response` (different ccRCC anti-PD-1 trials, PROV-7); `cri_iatlas_checkpoint_inhibitor` (iAtlas parent portal — overlaps IMmotion150, PROV-4 if both enter). External collections: BioGAPs (`R1_IMMOTION150_RCC`), cBioPortal iAtlas.
- Better data: `cri_iatlas_checkpoint_inhibitor` / pooled BioGAPs R1 LOCO (`N=1,210` across 16 open RNA-seq cohorts) pools trials; standalone, IMmotion150 is the 3rd largest open R1 cohort (`N_min=48`, 16 positives/test fold in 3-fold CV).
- Papers and pages: McDermott et al. 2018 *Nature Medicine* (PMID 29867230).
- Metric: paper evaluates RECIST response and PFS without a fixed threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) MUST strip `recist_raw` (`LEAK-10`) and constant metadata/ID cols; (2) drop 16,116 (27.1%) zero-variance gene columns in `_clean()` (`CLEAN-5`); (3) note IMmotion150 pooled atezolizumab monotherapy and atezolizumab+bevacizumab arms (arm indicator not shipped in BioGAPs parquet; flag in `## Review` if arm heterogeneity matters); (4) zero global z-score leak verified (`frac_z_like=0.0`, median mean 5.82); `BIO-WIDE` memory protocol for 43,252 active genes. Open public cBioPortal download.
- Priority: gap 0, use case + (real oncology trial treatment decision), source + (*Nature Medicine* + cBioPortal iAtlas), shape + (N=165, 48 responders, 0% NA, zero z-score leak), risk - (no site/arm column and overlaps pooled iAtlas).

## Review

**Outcome:** added. Pre-treatment metastatic ccRCC atezolizumab trial cohort (N=165) with zero leaks and clear multi-family signal; recommended to ship.

**Main points:** Confirm pooling atezolizumab monotherapy and atezolizumab+bevacizumab arms (arm label omitted in source parquet).

**Record judgment:** valid Phase 2 oncology cohort. Stage-A scan found zero leaks and zero global z-scoring; Stage-B probes confirmed solid signal (Linear AUROC 0.634 vs 0.476 shuffled; LightGBM 0.599 vs 0.447).

**Issues for the curator:**

1. **Keep the pooled atezolizumab monotherapy + bevacizumab combination cohort without an arm indicator?**

   * **Problem:**
     - The harmonized cBioPortal/BioGAPs release pools both atezolizumab-containing Phase 2 arms (N=165: 48 responders, 117 non-responders) without shipping the arm column[^1].
     - Both arms evaluate anti-PD-L1 clinical response in the same metastatic ccRCC population and show strong cross-validated signal (Linear 0.634, LightGBM 0.599).
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep pooled atezolizumab cohort (implemented) | ships N=165 across 43,252 active genes | strong verified signal; avoids small-N arm fragmentation | hides monotherapy vs bevacizumab combination distinction |
     | B | Defer until arm indicator is recovered | parks record as `TBD -> 2nd Tier` | separates monotherapy and combination regimens | reduces each arm below N=90 and requires upstream re-ingestion |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **USE-5** (Should): pooling related trial arms without an arm indicator is documented as an explicit scope caveat.

## Reference

@article{mcdermott2018immotion150,
  title={Clinical activity and molecular correlates of response to atezolizumab alone or in combination with bevacizumab versus sunitinib in renal cell carcinoma},
  author={McDermott, David F and Huseni, Mahrukh A and Atkins, Michael B and Motzer, Robert J and Rini, Brian I and Escudier, Bernard and Fong, Lawrence and Joseph, Richard W and Pal, Sumanta K and Reeves, James A and others},
  journal={Nature Medicine},
  volume={24},
  number={6},
  pages={749--757},
  year={2018},
  doi={10.1038/s41591-018-0053-3}
}
