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

## Review

**Outcome:** not added; non-standard sparse multi-output cross-modality task (`ATAC <-> GEX`, 69,249 cells x 129,921 sparse features, 3.05 GiB CSR `.h5ad`). Full multi-output specification is documented in the BioGAPs non-standard single-cell report pending native sparse and multi-output support.

**Main points:** Keep deferred as a non-standard sparse multi-output benchmark, and note donor overlap with the CITE-seq sibling (`neurips2021_bmmc_modality_prediction`).

**Record judgment:** valid non-standard candidate (`TBD -> 2nd Tier`). Per-modality `lognorm` and empty `.obsm` are verified leak-free, but densifying 116,490 ATAC peaks (32.3 GiB) or 13,431 GEX genes (3.7 GiB) across 69,249 cells exceeds dense tabular containers without dropping >90% of features.

**Issues for the curator:**

1. **Keep `neurips2021_bmmc_multiome_atac_gex` deferred until sparse/multi-output support rather than shipping a truncated dense projection?**

   * **Problem:**
     - Both modalities are ultra-wide sparse CSR matrices (`116,490` ATAC peaks and `13,431` GEX genes across `69,249` cells), requiring 3.7-32.3 GiB in dense `float32` format.
     - Truncating to a small HVG subset or subsampling cells to force a dense tabular frame would discard >90% of measured biological features[^1].
     - Nine of its ten bone marrow donors (`10886`..`32606`) also appear in the CITE-seq sibling `neurips2021_bmmc_modality_prediction`[^2].
   * **Background:** Unlike the three CITE-seq atlases (whose 83-224 ADT proteins fit cleanly in <150 MB RAM for a lossless `ADT -> gex_CD74` projection), neither Multiome direction fits in a standard dense Data Foundry v2 table without severe feature pruning.
   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Defer as non-standard spec (implemented) | Keeps `TBD -> 2nd Tier` with full multi-output `.h5ad` spec documented separately | Zero feature dropping; preserves exact multi-output NeurIPS 2021 benchmark | Not runnable inside dense v2 tabular harness |
     | B | Add a pruned top-HVG single-gene projection | Ships a dense subset (e.g., 2,000 ATAC peaks -> 1 gene) | Runs in v2 tabular harness | Drops >98% of ATAC peaks contrary to width-preservation norms |

   * **Recommendation:** A. **Decision:** A or B?

   [^1]: **CLEAN-22** (Should): width alone is not a reason to discard measured biological features.
   [^2]: **PROV-6** / **PROV-7** (Must/Should): overlapping donor cohorts across sibling modalities must be tracked explicitly so evaluations do not treat shared donors as independent benchmarks.

## Reference

@inproceedings{luecken2021sandbox,
  title={A sandbox for prediction and integration of DNA, RNA, and proteins in single cells},
  author={Luecken, Malte D and Burkhardt, Daniel B and Cannoodt, Robrecht and Lance, Christopher and Agrawal, Aditi and Aliee, Hananeh and Chen, Ann T and Deconinck, Louise and Detweiler, Angela M and Granados, Alejandro A and others},
  booktitle={Thirty-fifth Conference on Neural Information Processing Systems Datasets and Benchmarks Track},
  year={2021},
  url={https://openreview.net/forum?id=gN35BGa1Rt}
}
