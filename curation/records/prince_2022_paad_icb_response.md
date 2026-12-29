---
unique_name: prince_2022_paad_icb_response
name: Padron 2022 PRINCE Phase 2 pancreatic adenocarcinoma chemo-immunotherapy pre-treatment RNA-seq response
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 1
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
year: '2022'
collection_period: 2017-2019
domain: medical & healthcare
required_split:
- Random (IID)
problem_type: Binary Classification
original_data_state: One Table
source_links:
- https://doi.org/10.1038/s41591-022-01829-9
- https://datahub.assets.cbioportal.org/paad_iatlas_prince_2022.tar.gz
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and an audit of the BioGAPs Tier-A parquet files (without building a Data Foundry v2 dataset yet). A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 1: Phase 2 PRINCE randomized trial pre-treatment bulk RNA-seq of 40 metastatic pancreatic adenocarcinoma (PAAD) patients receiving chemo-immunotherapy (18 responders / 22 non-responders; 59,368 `log2_tpm` genes, 18,935 zero-var), sitting right at the updated `BIO-TP5` Tier 1 floor (`N=40 >= 40, N_min=18 >= 15`, 6 positives/test fold) and serving as the sole pancreatic-cancer fold inside pooled R1 LOCO.
- Source: Padrón et al., "Sotigalimab and/or nivolumab with chemotherapy in first-line metastatic pancreatic cancer: clinical and immunologic analyses from the randomized phase 2 PRINCE trial", *Nature Medicine* 28(6):1167-1177 (2022, DOI 10.1038/s41591-022-01829-9; cBioPortal iAtlas `paad_iatlas_prince_2022`). BioGAPs `R1_PRINCE_2022_PAAD` as audited: 40 unique pre-treatment (`timepoint='pre'`) patients × 59,379 cols (59,368 `log2_tpm` genes, 0% missing, 18,935 zero-var -> 40,433 active genes). Target `responder` (PR 18 vs SD 14 + PD 8 = 22): 18 responders (`1`, 45.0%), 22 non-responders (`0`, 55.0%), 0% missing.
- Use case: a gastrointestinal oncologist predicting first-line chemo-immunotherapy response in metastatic pancreatic cancer from pre-treatment tumor RNA-seq; fit approximate (small multi-arm Phase 2 trial combining gemcitabine/nab-paclitaxel with nivolumab and/or CD40 agonist sotigalimab, arm label absent from BioGAPs parquet; USE-1). Collection: Phase 2 trial NCT03214250 without per-patient date/site column (`Samples: Over Time`, `Time: Lost`, `Target: Varying Delay`, 1 row/patient); type `Clinical Study` (SPLIT-34).
- Split: leaf `[L-PLACE.random]` (Random · `ForcedIIDFromGrouped`: single trial without site column; external trial transfer evaluated in pooled R1 LOCO); open: verify whether `N=40` justifies standalone curation vs pooled R1 LOCO only.
- Siblings and duplicates: `cri_iatlas_checkpoint_inhibitor` (iAtlas parent portal — overlaps PRINCE, PROV-4 if both enter). External collections: BioGAPs (`R1_PRINCE_2022_PAAD`), cBioPortal iAtlas.
- Better data: pooled BioGAPs R1 LOCO (`N=1,210`) / `cri_iatlas_checkpoint_inhibitor` provides far greater statistical power; standalone, PRINCE is the only open pre-treatment pancreatic ICB RNA-seq trial.
- Papers and pages: Padrón et al. 2022 *Nature Medicine* (PMID 35662283).
- Metric: paper evaluates RECIST response and 1-year OS without a fixed probability threshold (MET-6), so fallback `roc_auc` (MET-1, MET-8); inputs none.
- Risks for /add-dataset: (1) MUST strip `recist_raw` (`LEAK-10`) and constant metadata/ID cols; (2) drop 18,935 (31.9%) zero-variance genes (`CLEAN-5`); (3) **Right at `BIO-TP5` Tier 1 floor (`N=40, N_min=18`)**: 6 positives/test fold in 3-fold CV (requires accepting `splits_test_minority_few` warning + multi-family `TP-2` signal verification, else defer exclusively to pooled R1 LOCO); (4) unrecorded multi-arm chemo-immunotherapy regimen heterogeneity (nivo+chemo vs soti+chemo vs soti+nivo+chemo); (5) zero global z-score leak verified (`frac_z_like=0.0`, median mean 6.76); `BIO-WIDE` memory protocol for 40,433 active genes. Open public cBioPortal download.
- Priority: gap 0, use case 0 (treatment response but multi-arm chemo-immunotherapy label absent), source + (*Nature Medicine* + cBioPortal iAtlas), shape - (right at N=40 floor with p=40,433), risk - (high variance at 6 positives/fold and overlaps pooled iAtlas).

## Reference

@article{padron2022prince,
  title={Sotigalimab and/or nivolumab with chemotherapy in first-line metastatic pancreatic cancer: clinical and immunologic analyses from the randomized phase 2 PRINCE trial},
  author={Padr{\'o}n, Lacey J and Maurer, Deena M and O'Hara, Mark H and O'Reilly, Eileen M and Wolff, Robert A and Wainberg, Zev A and Ko, Andrew H and Fisher, George and Rahma, Osama and Lyman, Jaclyn P and others},
  journal={Nature Medicine},
  volume={28},
  number={6},
  pages={1167--1177},
  year={2022},
  doi={10.1038/s41591-022-01829-9}
}
