---
unique_name: neurips2021_bmmc_multiome_atac_gex
name: NeurIPS 2021 Open Problems Bone Marrow Multiome ATAC<->GEX (GSE194122)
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
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE194122
- https://openproblems.bio/datasets/openproblems_neurips2021/bmmc_multiome
- https://openreview.net/forum?id=gN35BGa1Rt
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from the source's pages, papers, and direct inspection of the BioGAPs Tier-A curated artifacts, NOT from building a final Data Foundry container. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-29):** `TBD -> 2nd Tier`, priority 2: NeurIPS 2021 Multimodal Single-Cell Integration Challenge 10x Multiome (chromatin accessibility ATAC <-> gene expression GEX) across 69,249 bone marrow cells from 10 healthy donors and 4 sites (Luecken et al. 2021 NeurIPS, GEO `GSE194122`, BioGAPs `SC1_OPENPROBLEMS_BMMC_MULTIOME`); `NON_STANDARD_PROJECTION` multi-output regression (`116,490` ATAC peaks <-> `13,431` GEX genes, `4.21 GiB` sparse CSR `.h5ad`), distinct modality-prediction task (`PROV-7`) from the CITE-seq sibling `neurips2021_bmmc_modality_prediction` (though sharing 9 of 10 donors and the same GEO accession).
- Source: Luecken, Burkhardt, Cannoodt et al., "A sandbox for prediction and integration of DNA, RNA, and proteins in single cells", NeurIPS 2021 Datasets and Benchmarks (OpenReview `gN35BGa1Rt`); GEO `GSE194122` (`GSE194122_openproblems_neurips2021_multiome_BMMC_processed.h5ad.gz`). BioGAPs `SC1_OPENPROBLEMS_BMMC_MULTIOME` (`sc1_multiome.h5ad`, 4.21 GiB CSR, 325.3M non-zeros): `69,249` cells x `129,921` features (116,490 ATAC peaks + 13,431 GEX genes), 10 unique donors, 4 sites (`site1..site4`), 22 bone-marrow `cell_type` classes, `layers=['binarized', 'counts', 'lognorm']`. BioGAPs Phase 2 fixed per-modality `lognorm` (CP10k+`log1p`, max error 4.4e-7, zero cross-modality count leakage) and removed all global SVD/PCA/UMAP embeddings from `.obsm` (only `ATAC_gene_activity` remains).
- Use case: a single-cell genomics lab measuring only snATAC-seq infers per-cell gene expression (or vice versa) for unseen donors/labs (`USE-1` approximate: scientific modality-imputation benchmark rather than clinical decision, `BIO-MULTI`). Collection: designed multi-site benchmark experiment (`Samples: No Time Dimension`), thousands of cells recur per donor and site (`Entities: Recur`); type `Experimental Results`.
- Split: leaf `[L-PLACE.groups]` (Grouped · `UnseenGroup`, by `donor_id` [10 donors] or `site_id` [4 sites]) because `[EXP.meets]` cells from an unseen donor/site and `[PLACE.several]` yes (note: donor `15078` holds 18,467/69,249 = 26.7% of cells -> `groups_largest_share_high`; 10 donors -> `groups_test_groups_few`).
- Siblings and duplicates: `PROV-7` Multiome ATAC<->GEX sibling of `neurips2021_bmmc_modality_prediction` (BioGAPs `SC1_GSE194122_CITE`, CITE-seq GEX<->134 ADT); note upstream `neurips2021_bmmc_modality_prediction` currently lists both files in its comments/links and the two datasets share 9 of 10 donors (curators decide whether to keep as separate `PROV-7` records or one merged record). External collections: BioGAPs, Open Problems in Single-Cell Analysis.
- Better data: `anderson_2023_brain_multiome_gse214979` has more cells (105,332) and donors (15) in brain tissue; Kaggle Open Problems 2022 Multimodal Single-Cell Integration covers CD34+ HSPCs.
- Papers and pages: Luecken et al. 2021 NeurIPS; Lance et al. 2022 PMLR 176:162-176.
- Metric: `rmse` on log-normalized expression (competition leaderboard metric in Lance et al. 2022, `MET-4`). Inputs: `donor_id` / `site_id` for grouped splitting.
- Risks for /add-dataset: multi-output target (13,431 genes or 116,490 peaks -> `NON_STANDARD_PROJECTION`, full multi-output cross-modality specification noted for Stage 2); 4.21 GiB sparse matrix must never be densified into RAM (`BIO-WIDE`); strip globally computed `obs` columns (`ATAC_pseudotime_order`, `GEX_pseudotime_order`, `GEX_size_factors`, `ATAC_*` QC summaries when predicting ATAC, `LEAK-10`/`LEAK-30`) and `obsm['ATAC_gene_activity']`; for any single-target projection, predicting `cell_type` from GEX risks `SEL-4`/`LEAK-27` circularity, whereas predicting a single landmark gene's GEX strictly from independent ATAC peaks (or vice versa, donor-blocked) is leak-free.
- Priority: gap 0, use case 0 (scientific imputation benchmark), source + (NeurIPS 2021 + GEO), shape + (69k cells, 10 donors, 4 sites), risk - (multi-output non-standard, 4.21 GiB sparse, `PROV-6`/`PROV-7` overlap with `neurips2021_bmmc_modality_prediction`).

## Reference

@inproceedings{luecken2021sandbox,
  title={A sandbox for prediction and integration of DNA, RNA, and proteins in single cells},
  author={Luecken, Malte D and Burkhardt, Daniel B and Cannoodt, Robrecht and Lance, Christopher and Agrawal, Aditi and Aliee, Hananeh and Chen, Ann T and Deconinck, Louise and Detweiler, Angela M and Granados, Alejandro A and others},
  booktitle={Thirty-fifth Conference on Neural Information Processing Systems Datasets and Benchmarks Track},
  year={2021},
  url={https://openreview.net/forum?id=gN35BGa1Rt}
}
