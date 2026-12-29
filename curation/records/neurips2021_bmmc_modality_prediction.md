---
unique_name: neurips2021_bmmc_modality_prediction
name: NeurIPS 2021 multimodal single-cell, bone marrow CITE-seq + multiome (GSE194122)
checked_by:
- AI (UNVERIFIED)
suggestion: TBD -> 2nd Tier
priority: 2
tags:
- AI-Filled (Verify)
- Experimental Results
- 'Samples: No Time Dimension'
- 'Entities: Recur'
- Multi-target
- Many features
collections:
- BioGAPs
original_source: Other
year: '2021'
collection_period: Unknown
domain: biology & life sciences
problem_type: Regression
source_links:
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE194122
- '# returned 404 when read on 2026-12-01'
- https://openproblems.bio/datasets/openproblems_neurips2021/bmmc_multiome
needs_review:
- ai_unverified
type_adapter_id: curation-record-v1
---

## Comments

**⚠️ AI-FILLED — UNVERIFIED. The suggestion, metadata, and notes below were drafted by an AI assistant from public knowledge of this competition/dataset, NOT from inspecting the data. A human must verify everything before relying on it.**

**Screening (AI, 2026-12-01):** `TBD -> 2nd Tier`, priority 2: the NeurIPS 2021 Multimodal Single-Cell Integration Challenge data (bone marrow cells of 12 healthy donors at four sites), whose modality-prediction task (surface proteins from a cell's RNA, RNA from its chromatin) has a leaderboard metric and site and donor groups, but 134 targets per cell and a scientific rather than an operational use.
- Source: Luecken et al. 2021, "A sandbox for prediction and integration of DNA, RNA, and proteins in single cells", NeurIPS 2021 Datasets and Benchmarks; GEO GSE194122 (public 24 Jan 2022): "Single-cell multiomics data collected from bone marrow mononuclear cells of 12 healthy human donors. Half the samples were measured using the 10X Multiome ... and half ... with Feature Barcoding in combination with the BioLegend TotalSeq B Universal Human Panel", "generated to support Multimodal Single-Cell Data Integration Challenge at NeurIPS 2021", "prepared using a standard protocol at four sites". As published: two processed AnnData files (CITE-seq 587 MB, multiome 2.7 GB); the proposal's counts (66,175 CITE cells, 134 proteins; 69,249 multiome cells, 13,431 genes, 116,490 ATAC peaks) are not checked here.
- Use case: a lab that measured only RNA infers each cell's surface-protein levels (or RNA from ATAC) to annotate cells; the source names the task, not an actor's decision; fit approximate. Collection: a designed one-off experiment (no time dimension); cells recur within donors and sites; the target is measured with the features in the same cell; type Experimental Results.
- Split: leaf [L-PLACE.groups] (Grouped · `UnseenGroup`, sites or donors) because the model meets cells from another lab or donor ([EXP.meets] another site) and the data holds four sites ([PLACE.several] yes). Open: the challenge's own test split (held-out site and donors, as the competition paper describes; not read) and whether to ship one protein, a few, or all 134 as targets.
- Siblings and duplicates: none among `curation/records/` (searched GSE194122, openproblems, CITE-seq, multiome). External collections: Open Problems in Single-Cell Analysis (task `predict_modality`, 8 datasets, metrics MAE and mean Pearson per cell and per gene).
- Better data: none clearly better (quick look). Related: the Kaggle 2022 "Open Problems - Multimodal Single-Cell Integration" competition (https://www.kaggle.com/competitions/open-problems-multimodal, deadline 2022-11-15, 1,220 teams), the same two tasks on CD34+ cells measured over several days; not checked for size; no record.
- Papers and pages: Luecken et al. 2021; Lance et al. 2022, "Multimodal single cell data integration challenge: Results and lessons learned", PMLR 176:162-176 (280 competitors, over 2,600 submissions); follow-ups report GEX2ADT RMSE about 0.38-0.42.
- Metric: RMSE, the challenge's leaderboard metric for modality prediction (Lance et al. 2022 rank teams by RMSE for GEX2ADT and ATAC2GEX; MET-4), on the processed (log-normalised) scale; inputs: the site or donor for the grouped split (in the AnnData obs, not checked).
- Risks for /add-dataset: multi-output target (the benchmark ships one target; pick a protein panel summary or several definitions; USE-5); very wide sparse inputs (13k genes or 116k peaks); the processed files are normalised and batch-annotated over all cells (LEAK-30); cell-type labels from the same profiles must not be inputs (LEAK-27).
- Priority: gap 0, use case 0 (the source names a task, not a decision), source + (NeurIPS paper, GEO), shape + (tens of thousands of cells, site and donor groups), risk - (134 targets, single-cell processing).

**Assessment (AI, 2026-12-01):** a candidate from the curator's Zotero collection "Data Sources - Domain Benchmarks" (exported 2026-12-01), not screened yet. Found through item 13: "Bio Stuff pointers" ().
- NeurIPS 2021 multimodal single-cell, bone marrow CITE-seq + multiome (GSE194122): Task SC1: 134 surface proteins from per-cell RNA (CITE-seq, 66,175 cells); RNA from ATAC (multiome, 69,249 cells, 13,431 genes, 116,490 ATAC features); multi-output regression; access: open (GEO, no explicit licence); the paper's use: Proposal only, no experiments: SC1, leave-one-donor/site-out, per-protein Pearson; remarks: Cell-level single-cell data, multi-output; 12 or fewer donors, 4 sites.

**BioGAPs Audit Note (AI, 2026-12-29):** Maps to BioGAPs `SC1_GSE194122_CITE` (`sc1_cite.h5ad`, 1.21 GiB CSR sparse, `90,261` cells [66,175 train + 15,066 test + 9,020 iid_holdout] x `14,087` features [13,953 GEX + 134 ADT], 9 unique donors across 4 sites `site1..site4`, `layers=['binarized', 'counts', 'lognorm']`). BioGAPs Phase 2 remediation resolved two raw-file hazards: (1) `X` and `layers['lognorm']` were recomputed strictly per modality (CP10k + `log1p`, max error 4.8e-7), eliminating cross-modality library-size leakage (`LEAK-10`/`LEAK-30`); (2) zero global PCA/SVD/UMAP embeddings remain in `.obsm` (only `ADT_isotype_controls`). Remaining Stage 2 hazards in `.obs`: globally fitted `GEX_pseudotime_order`, `ADT_pseudotime_order`, `GEX_size_factors`, `is_train`, and target-modality summaries (`ADT_total_counts`, `ADT_n_antibodies_by_counts`, `ADT_iso_count`) MUST be stripped (`LEAK-10`/`LEAK-30`). Multi-output GEX->134 ADT prediction is `NON_STANDARD_PROJECTION` (`BIO-MULTI`). Critically, predicting `cell_type` (45 classes) from GEX violates `SEL-4`/`LEAK-27` (annotations derived from clustering the same profiles), whereas a donor-blocked (`UnseenGroup`, 9 donors / 4 sites) single-target cross-modality **GEX -> physically measured surface-protein ADT** regression projection (e.g. `CD14` or `CD8` antibody abundance) avoids `SEL-4` circularity. Shares 9 of 10 donors with sibling `neurips2021_bmmc_multiome_atac_gex` (`SC1_OPENPROBLEMS_BMMC_MULTIOME`, distinct ATAC<->GEX modality task under `PROV-7`; reconcile whether to keep split or merged).

## Review

**Outcome:** added. Donor-blocked single-target CITE-seq cross-modality projection (`ADT -> gex_CD74`, `datasets/_dev/biogaps/neurips2021_bmmc_modality_prediction/dataset.py`, 90,261 cells x 134 biological surface proteins across 9 donors, 0 errors, 0 unaccepted warnings); recommended as `TBD -> 2nd Tier` with full multi-output specification documented separately.

**Main points:** Confirm shipping the lossless single-target `ADT -> gex_CD74` cross-modality projection (avoiding 5 GiB dense GEX RAM blowup and clustering circularity), and track 9/10 shared bone marrow donors with `neurips2021_bmmc_multiome_atac_gex`.

**Record judgment:** strong, clean `TBD -> 2nd Tier` cross-modality regression projection (`probe task` `flags: none`, LightGBM RMSE 0.752 / R^2 0.736, RF 0.760, Linear 0.875 vs single-feature `adt_HLA-DR` 1.101 and dummy 1.480; beats dummy on 100% of splits; `probe leak` 0.0% exact copies across 270,783 test rows, drop-`adt_HLA-DR` R^2 still 0.725). Note on target distribution: `gex_CD74` has `38.05%` exact zeros (`non_positive_pct = 38.05%`) driven by natural lineage-specific MHC-II expression (zero in MHC-II-negative T/NK/erythroid cells, high continuous log1p expression in antigen-presenting B/myeloid cells), creating a biologically expected zero-inflated/two-regime target rather than measurement corruption.

**Issues for the curator:**

1. **Keep this single-target `ADT -> gex_CD74` cross-modality projection (`90,261 x 134`, `<50 MB` RAM) rather than waiting for native multi-output `GEX <-> ADT` support?**

   * **Problem:**
     - The full NeurIPS 2021 BMMC CITE-seq task is multi-output (`13,953` GEX <-> `134` ADT), where densifying all 13,953 genes across 90,261 cells requires >5 GiB RAM in dense pandas[^1].
     - Predicting `cell_type` from GEX would be circular because cell labels come from clustering the GEX matrix, whereas predicting physically measured MHC-II invariant chain `gex_CD74` from all 134 ADT proteins has zero circularity and zero feature dropping[^2].
     - Nine of the ten donors in sibling Multiome cohort `neurips2021_bmmc_multiome_atac_gex` overlap this CITE-seq cohort (Multiome stays deferred as a non-standard spec, avoiding dual donor inclusion)[^3].
   * **Experiments:**

     | Evaluation (9-donor grouped CV, RMSE / R^2) | Dummy | Single feature (`adt_HLA-DR`) | Linear | RandomForest | LightGBM |
     |---|---|---|---|---|---|
     | Official `probe task` (3 splits, RMSE) | 1.480 | 1.101 | 0.875 | 0.760 | 0.752 |
     | Official `probe task` (3 splits, R^2) | -0.020 | 0.431 | 0.643 | 0.731 | 0.736 |

   * **Options:**

     | | Option | What it does | Pro | Con |
     |---|---|---|---|---|
     | A | Keep `ADT -> gex_CD74` projection in `2nd Tier` (implemented) | Retains 100% of 134 biological ADTs across all 90,261 cells, grouped by `donor_id` | Zero feature dropping (`<50 MB` RAM); strong non-linear multi-protein spread (+0.091 over linear, `flags: none`); zero circularity | Single-gene projection standing in for 13,953-gene / 134-ADT multi-output challenge |
     | B | Defer entirely until native multi-output sparse support | Removes `dataset.py` and keeps only the non-standard spec | Matches original NeurIPS 2021 multi-output framing exactly | Leaves zero single-cell CITE-seq cross-modality tasks runnable in v2 |

   * **Recommendation:** A (retaining `Multi-target` flag audit if promoted to core TabArena). **Decision:** A or B?

   [^1]: **CLEAN-22** (Should): measured biological features should not be truncated solely for width.
   [^2]: **SEL-4** (Must): unsupervised clustering labels (`cell_type`) cannot serve as targets predicted from the clustered modality.
   [^3]: **PROV-6** / **PROV-7** (Must/Should): shared donors (`9/10` bone marrow donors) between CITE-seq and Multiome cohorts must be tracked explicitly.
