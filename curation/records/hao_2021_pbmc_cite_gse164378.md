---
unique_name: hao_2021_pbmc_cite_gse164378
name: Hao et al. 2021 Human PBMC CITE-seq Reference Atlas (GSE164378)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Non-IID (Grouped)
- Multi-target
- Many features
collections:
- BioGAPs
original_source: Other
year: '2021'
collection_period: Unknown
domain: biology & life sciences
required_split:
- Grouped (NON-IID)
problem_type: Regression
original_data_state: Other
source_links:
- https://doi.org/10.1016/j.cell.2021.04.048
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE164378
- https://zenodo.org/records/22883697
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: Seurat v4 multimodal human PBMC CITE-seq reference atlas (161,764 cells x 20,729 GEX genes + 228 ADT surface proteins across 8 HIV-vaccine donors, 2 batches, and 3 timepoints `day_0/3/7`; Hao et al. 2021 Cell, BioGAPs `SC1_HAO_2021_PBMC_CITE`); `NON_STANDARD_PROJECTION` multi-output cross-modality prediction (`BIO-MULTI`, 3.19 GiB CSR `.h5ad`), with only 8 unique donors (`groups_test_groups_few`) and Seurat WNN-derived `celltype_l1/l2/l3` labels (`SEL-4` circularity if predicted from GEX, whereas GEX -> single physically measured ADT protein is cross-modality leak-free).
- Source: Hao, Hao, Andersen-Nissen et al., "Integrated analysis of multimodal single-cell data", Cell 184(13):3573-3587 (2021, https://doi.org/10.1016/j.cell.2021.04.048); GEO `GSE164378` and Zenodo 22883697 (CC-BY-4.0). BioGAPs `SC1_HAO_2021_PBMC_CITE` (`sc1_hao_2021_pbmc_cite.h5ad`, 3.19 GiB CSR, 370.5M non-zeros): `161,764` cells x `20,957` features (20,729 GEX + 228 ADT), 8 donors (`P1..P8`), 2 batches (`Batch1` 67,090 / `Batch2` 94,674), 3 vaccine timepoints (`day_0` 53,364 / `day_3` 54,345 / `day_7` 54,055), 13 lanes, `layers=['binarized', 'counts', 'lognorm']` (strictly per-modality CP10k+`log1p`, max error 4.8e-7; `.obsm` empty, zero global SVD/PCA/UMAP).
- Use case: single-cell immunology labs measuring scRNA-seq alone impute surface-protein (ADT) markers on unseen donors (`USE-1` approximate: scientific modality-imputation benchmark, `BIO-MULTI`). Collection: designed HIV-vaccine PBMC CITE-seq protocol across 8 volunteers at 3 fixed post-vaccination days (`Samples: No Time Dimension` for fixed protocol factors per `SPLIT-34`, cells recur per donor `Entities: Recur`); type `Experimental Results`.
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup`, by `donor_id`, 8 donors using 8-fold `leave_one_group_out`, or 3-fold donor-blocked CV) because `[EXP.meets]` an unseen donor/batch and `[PLACE.several]` yes (note: only 8 donors triggers `groups_test_groups_few`, and 2 batches is too few for multi-fold batch CV).
- Siblings and duplicates: no duplicate in `curation/records/`; CITE-seq sibling of `neurips2021_bmmc_modality_prediction` (bone marrow, 9 donors, 134 ADT) and `niaid_flu_pbmc_cite_zenodo10546916` (PBMC, 25 donors, 87 ADT). External collections: BioGAPs, Seurat v4.
- Better data: `niaid_flu_pbmc_cite_zenodo10546916` has 3x more donors (25 vs 8) for PBMC CITE-seq, though a smaller antibody panel (87 vs 228 ADT).
- Papers and pages: Hao et al. 2021 Cell.
- Metric: `rmse` (per `neurips2021_bmmc_modality_prediction` / Lance 2022 cross-modality standard, or fallback `MET-8`). Inputs: `donor_id` for grouped splitting.
- Risks for /add-dataset: multi-output 228-protein target (`NON_STANDARD_PROJECTION`, full multi-output cross-modality specification noted for Stage 2); **WRINKLE**: the 228 ADT features include negative isotype control antibodies (e.g. `Rat-IgG1-1`) which must NEVER be selected as biological single-target projections; `celltype_l1/l2/l3` (8/31/58 classes) were derived via Seurat WNN clustering on GEX+ADT (`SEL-4`/`LEAK-27` if predicted from GEX), whereas donor-blocked **GEX -> single clinical surface protein** (e.g., `CD14` or `CD8` / `CD4` / `CD19`, physically measured by antibody barcoding) is leak-free; 3.19 GiB sparse CSR requires sparse loading without dense OOM (`BIO-WIDE`); only 8 donors (`groups_test_groups_few`).
- Priority: gap 0, use case 0 (scientific imputation benchmark), source + (Cell 2021 + GEO/Zenodo CC BY 4.0), shape + (161k cells, 228 ADTs), risk - (multi-output non-standard, only 8 donors, 3.19 GiB sparse, isotype controls in ADT block).

## Review

**Outcome:** added. Donor-blocked single-target PBMC CITE-seq cross-modality projection (`ADT -> gex_CD74`, `datasets/_dev/biogaps/hao_2021_pbmc_cite_gse164378/dataset.py`, 161,764 cells x 224 biological surface proteins across 8 donors, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier`.

**Main points:** Confirm shipping the 224-protein `ADT -> gex_CD74` projection (4 rat-IgG isotype controls removed) with 8-donor grouped splits.

**Record judgment:** clean, large-scale `TBD -> 2nd Tier` cross-modality regression projection (`probe task` `flags: none`, LightGBM RMSE 0.607 / R^2 0.803, RF 0.608, Linear 0.684 vs single-feature `adt_ADT_CD2` 0.917 and dummy 1.417; beats dummy on 100% of splits; `probe leak` 0.0% exact copies across 485,292 test rows, drop-`adt_ADT_CD2` R^2 still 0.801). Note on target distribution: `gex_CD74` has `21.88%` exact zeros (`non_positive_pct = 21.88%`) driven by natural lineage-specific MHC-II expression (low/zero in MHC-II-negative T/NK cells, high continuous log1p expression in antigen-presenting B/myeloid cells), creating a biologically expected zero-inflated/two-regime target rather than measurement corruption.

**Issues for the curator:**

1. **Keep the 224-protein `ADT -> gex_CD74` projection (`161,764` cells, 8 donors) alongside the NeurIPS BMMC and NIAID CITE-seq siblings?**

   * **Problem:**
     - Densifying the full 20,729-gene GEX block across 161,764 cells requires 13.4 GiB RAM, so the single-target `ADT -> gex_CD74` projection retains 100% of the 224 biological surface proteins (`<150 MB` RAM) while dropping 4 negative-control rat-IgG isotype antibodies[^1].
     - With only 8 vaccinated donors (`2-3` donors per 3-fold test split), donor diversity is narrower than in the 25-donor NIAID PBMC sibling `niaid_flu_pbmc_cite_zenodo10546916`[^2].
   * **Experiments:**

     | Evaluation (8-donor grouped CV, RMSE / R^2) | Dummy | Single feature (`adt_ADT_CD2`) | Linear | RandomForest | LightGBM |
     |---|---|---|---|---|---|
     | Official `probe task` (3 splits, RMSE) | 1.417 | 0.917 | 0.684 | 0.608 | 0.607 |
     | Official `probe task` (3 splits, R^2) | -0.071 | 0.552 | 0.750 | 0.802 | 0.803 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep in `2nd Tier` (implemented) | Ships 161,764 cells x 224 biological ADTs grouped by 8 donors | Widest surface-protein panel (224 ADTs); strong non-linear gain (`flags: none`, 0.0% copies); zero isotype controls | Only 8 donors; single-gene projection of full multi-output CITE-seq |
     | B | Consolidate to NIAID (25 donors) + NeurIPS BMMC (9 donors, marrow) | Drops Hao to avoid two PBMC CITE-seq siblings | Reduces sibling count while keeping 25-donor PBMC coverage | Loses the richest 224-antibody PBMC surface panel |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **CLEAN-22** / **CLEAN-11** (Should/Must): retains all 224 biological surface proteins while removing negative-control isotype antibodies (`Rat-IgG*`).
   [^2]: **SPLIT-29** (Must): donor-grouped splits over 8 donors test unseen-donor transfer on few independent donors.

## Reference

@article{hao2021integrated,
  title={Integrated analysis of multimodal single-cell data},
  author={Hao, Yuhan and Hao, Stephanie and Andersen-Nissen, Erica and Mauck, William M and Zheng, Shiwei and Butler, Andrew and Lee, Maddie J and Wilk, Aaron J and Darby, Charlotte and Zager, Michael and others},
  journal={Cell},
  volume={184},
  number={13},
  pages={3573--3587},
  year={2021},
  doi={10.1016/j.cell.2021.04.048}
}
