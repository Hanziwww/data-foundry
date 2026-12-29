# Non-Standard, Multi-Output, and Excluded Modules — Single-Cell & Microbiome (`SC1`, `SC2`, `MICROBIOME`)

> **Domain**: `curator-sc-microbiome` (`32` BioGAPs Tier-A modules: `5` `SC1`, `11` `SC2`, `16` `MICROBIOME`)
> **Stage-2 Coverage**: `29` verified `dataset.py` definitions (`16` `MICROBIOME`, `10` `SC2`, `3` `SC1` CITE-seq `ADT -> gex_CD74` single-target projections) + `3` `not added` records (`2` ultra-wide sparse `SC1` Multiome `.h5ad` modules + `1` rejected `SC2` `No` module `hca_kidney_atlas_donor_pseudobulk`).

---

## 1. Full Cross-Modality Single-Cell Specifications (`SC1` — 5 `.h5ad` Modules, `16.87 GiB` CSR)

All 5 `SC1` modules store paired single-cell or single-nucleus multi-omic profiles as compressed sparse row (`CSR`) `.h5ad` matrices (`layers/counts` + `layers/lognorm`, plus `layers/binarized` on Multiome ATAC). Direct `h5py` metadata verification confirmed across all 5 files:
- **Zero global embedding/SVD leakage**: `.obsm` is completely empty on all 5 files (no precomputed PCA, LSI, UMAP, or Harmony coordinates).
- **Strictly per-modality per-cell normalization**: `layers/lognorm` computes CP10k + `log1p` independently within each modality (`GEX`, `ADT`, `ATAC`) per cell (max numerical residual `<= 2.4e-7` from exact per-cell formula; zero cross-cell `LEAK-30`).
- **Critical `SEL-4` anti-circularity guard**: Predicting `obs['cell_type']` from `GEX` violates `SEL-4` / `LEAK-27` because single-cell `cell_type` annotations are derived from clustering the `GEX` matrix itself. In contrast, cross-modality prediction (`ADT -> GEX`, `GEX -> ADT`, `ATAC -> GEX`, `GEX -> ATAC`) predicts an independently measured physical assay on the same cell with zero `SEL-4` circularity.

### Summary Table of All 5 `SC1` Modules

| BioGAPs ID | Data Foundry Slug | Assay / Modalities | Cells × Features | Sparse Size | Dense `float32` RAM (Input Block) | Donors / Sites | Stage-2 Disposition |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `SC1_GSE194122_CITE` | `neurips2021_bmmc_modality_prediction` | 10x CITE-seq (BMMC): `13,953` GEX ↔ `134` ADT | `90,261 × 14,087` | `1.57 GiB` | GEX: `5.04 GiB` / ADT: `0.048 GiB` | `9` donors / `4` sites | **Projection added** (`ADT -> gex_CD74`, 134 ADTs, donor-blocked) + full multi-output spec below |
| `SC1_HAO_2021_PBMC_CITE` | `hao_2021_pbmc_cite_gse164378` | 10x CITE-seq (PBMC): `20,729` GEX ↔ `228` ADT (`4` isotypes) | `161,764 × 20,957` | `3.50 GiB` | GEX: `13.41 GiB` / ADT: `0.145 GiB` | `8` donors / `2` sites | **Projection added** (`ADT -> gex_CD74`, 224 biological ADTs, donor-blocked) + full multi-output spec below |
| `SC1_NIAID_FLU_PBMC_CITE` | `niaid_flu_pbmc_cite_zenodo10546916` | 10x CITE-seq (PBMC flu): `19,733` GEX ↔ `87` ADT (`4` isotypes) | `142,243 × 19,820` (`141,007` non-doublet) | `1.70 GiB` | GEX: `11.23 GiB` / ADT: `0.047 GiB` | `25` donors / `1` site | **Projection added** (`ADT -> gex_CD74`, 83 biological ADTs, 1,236 `DOUBLET`s dropped, donor-blocked) + full spec below |
| `SC1_OPENPROBLEMS_BMMC_MULTIOME` | `neurips2021_bmmc_multiome_atac_gex` | 10x Multiome (BMMC): `116,490` ATAC ↔ `13,431` GEX | `69,249 × 129,921` | `3.05 GiB` | ATAC: `32.27 GiB` / GEX: `3.72 GiB` | `10` donors / `4` sites | **Not added in v2** (multi-output + dense RAM `3.7–32.3 GiB`; requires v3 sparse/multi-output API) |
| `SC1_ANDERSON_2023_BRAIN_MULTIOME` | `anderson_2023_brain_multiome_gse214979` | 10x snMultiome (Brain PFC): `150,614` ATAC ↔ `36,601` GEX | `105,332 × 187,215` | `7.05 GiB` | ATAC: `63.46 GiB` / GEX: `15.42 GiB` | `15` donors / `3` cortical regions / `4` banks | **Not added in v2** (multi-output + dense RAM `15.4–63.5 GiB`; requires v3 sparse/multi-output API) |

### Full Multi-Output Cross-Modality Benchmark Specification (Data Foundry v3 Target)

1. **Primary Multi-Output Tasks (NeurIPS 2021 OpenProblems Protocol — Luecken et al. 2021 / Lance et al. 2022)**:
   - **CITE-seq (`SC1_GSE194122_CITE`, `SC1_HAO_2021_PBMC_CITE`, `SC1_NIAID_FLU_PBMC_CITE`)**:
     - Forward direction: `GEX (layers/lognorm, feature_types=='GEX') -> ADT (layers/lognorm, feature_types=='ADT', excluding isotype controls)`.
     - Reverse direction: `ADT (excluding isotype controls) -> GEX`.
     - Metric: Root Mean Squared Error (`RMSE`) flattened across held-out cells × target features, plus per-feature Pearson `r` (mean across targets).
   - **Multiome (`SC1_OPENPROBLEMS_BMMC_MULTIOME`, `SC1_ANDERSON_2023_BRAIN_MULTIOME`)**:
     - Forward direction: `ATAC (layers/lognorm or layers/binarized, feature_types=='ATAC') -> GEX (layers/lognorm, feature_types=='GEX')`.
     - Reverse direction: `GEX -> ATAC`.
     - Metric: Flattened `RMSE` (or `AUROC` / `AUPRC` on `layers/binarized` for `GEX -> ATAC`).
2. **Mandatory Split & Leak Hygiene for All 5 `SC1` Modules**:
   - **Strict donor-blocked splits (`UnseenGroup` on `obs['donor_id']`)**: Never allow cells from the same human donor to span train and test (`LEAK-17`). On multi-site cohorts (`SC1_GSE194122_CITE`, `SC1_OPENPROBLEMS_BMMC_MULTIOME` [4 sites], `SC1_ANDERSON_2023_BRAIN_MULTIOME` [3 cortical regions / 4 brain banks]), leave-one-site-out provides an additional OOD transfer track.
   - **Cross-module donor overlap (`PROV-6`/`PROV-7`)**: `SC1_GSE194122_CITE` (9 donors) and `SC1_OPENPROBLEMS_BMMC_MULTIOME` (10 donors) share **9 of 10 bone marrow donors** (`10886`, `13172`, `15078`, `16710`, `19593`, `28045`, `28483`, `31800`, `32606`). Never pool or cross-evaluate them as independent donor cohorts without donor-level blocking.
   - **Forbidden `obs` columns (must NEVER enter `X`)**: `cell_type`, `cell_subtype`, `celltype_l1/l2/l3`, `cell_type_major`, `GEX_pseudotime_order`, `ADT_pseudotime_order`, `ATAC_pseudotime_order` (globally fitted across cells — `LEAK-30`), `GEX_size_factors`, `is_train`, `donor_id`, `site_id`, `batch`, `Samplename`, `VendorLot`, `lane`, `tenx_lane`, and ALL target-modality QC counters (`ADT_total_counts`, `ADT_n_antibodies_by_counts`, `ADT_iso_count`, `GEX_n_counts`, `GEX_n_genes`, `GEX_pct_counts_mt`, `ATAC_atac_fragments`, `ATAC_nCount_peaks`, `ATAC_reads_in_peaks_frac`).
   - **Row & Feature Cleaning**:
     - `SC1_NIAID_FLU_PBMC_CITE`: Drop `1,236` `obs['cell_type'] == 'DOUBLET'` QC artifacts (`142,243 -> 141,007` singlet cells) and `4` isotype controls (`MouseIgG1kappaisotype_PROT`, `MouseIgG2akappaisotype_PROT`, `Mouse IgG2bkIsotype_PROT`, `RatIgG2bkIsotype_PROT`).
     - `SC1_HAO_2021_PBMC_CITE`: Drop `4` isotype controls (`Rat-IgG1-1`, `Rat-IgG2b`, `Rat-IgG1-2`, `Rag-IgG2c`).
     - `SC1_ANDERSON_2023_BRAIN_MULTIOME`: Never target donor `diagnosis` (only `15` donors — fails `BIO-TP5` Tier 3 and post-mortem `SEL-7`). BioGAPs upstream metadata cites a wrong DOI (`10.1038/s41467-023-36455-5`); verified publication is Anderson et al. 2023 *Cell Genomics* 3(3):100263 (`10.1016/j.xgen.2023.100263`).
3. **Why Data Foundry v2 Ships 3 CITE-seq Projections (`ADT -> gex_CD74`) and Defers the 2 Multiome Modules**:
   - Data Foundry v2 containers serialize dense `pandas.DataFrame` tables with a single scalar target.
   - For the 3 CITE-seq datasets, the official reverse direction (`ADT -> GEX`) uses `83–224` biological surface proteins across all `90k–162k` cells (`47–145 MB` float32), requiring **zero `CLEAN-22` feature dropping** and **zero cell subsampling** while remaining 100% immune to `SEL-4` circularity. `gex_CD74` (MHC class II invariant chain) is expressed in `61.9%–78.1%` of cells across all 3 atlases with continuous dynamic range and strong multi-protein biological correlation (`max |r| = 0.60–0.74`).
   - For the 2 Multiome datasets (`SC1_OPENPROBLEMS_BMMC_MULTIOME`, `SC1_ANDERSON_2023_BRAIN_MULTIOME`), even the smaller modality (`13,431–36,601` GEX genes × `69k–105k` cells) requires `3.7–15.4 GiB` dense float32 (and ATAC requires `32.3–63.5 GiB`). Truncating to 500–2,000 HVGs or subsampling 95% of cells would violate `CLEAN-22` and distort single-cell population structure; therefore both Multiome modules await Data Foundry v3 native sparse (`scipy.sparse` / AnnData) + multi-output task support.

---

## 2. Rejected Single-Cell Pseudobulk Module (`SC2`)

### `hca_kidney_atlas_donor_pseudobulk` (`SC2_HCA_KIDNEY_ATLAS`) — Screened `No` (`Not Added`)
- **Decision**: Rejected in Stage 1 (`No`, `priority: None`, `Class-dependent Recording`, `Selection Bias`, `No Good Target / Scientific Discovery`, `Too Small`) and **not added** as a `dataset.py` definition in Stage 2.
- **Forensic Evidence**:
  1. **Near-total study & chemistry confounding (`LEAK-14`/`LEAK-15`)**: Across 133 donors (`16` diseased / `117` normal) from 12 studies, `10x 3' v3` contains `78` controls / `0` disease, while `10x 5' v1+v2` contains `10` disease / `0` controls. Nine of 12 studies are 100% single-class (`109/117 = 93.2%` of controls sit in 7 control-only studies; `11/16 = 68.8%` of cases sit in 2 disease-only studies).
  2. **Composite unrelated pathology target (`SEL-3`/`USE-2`)**: Pools 8 transplant injury, 6 clear-cell renal cell carcinoma, and 2 ANCA glomerulonephritis donors into one heterogeneous binary label with no clinical actor or unified diagnostic decision.
  3. **Severe underpowering once deconfounded (`TP-5` / `BIO-TP5` Tier 3)**: Only **13 donors (`5` cases / `8` controls)** remain across the 3 mixed studies (`N_min = 5 < 8`), failing standalone `BIO-TP5` Tier 3 completely.
  4. **Raw-UMI library-size leak**: Raw pseudobulk UMI sum alone yields `libsize_auroc = 0.683`.

---

## 3. Recommended Pooled Multi-Cohort Extensions (Cross-Study LOCO Opportunities)

While individual single-cohort `SC2` and `MICROBIOME` tables are built cleanly as standalone `dataset.py` definitions for full parity with BioGAPs Tier A, two natural multi-cohort pooled benchmarks resolve single-cohort small-N and site-confounding limitations:
1. **Pooled 4-Cohort COVID-19 PBMC Donor Pseudobulk (`SC2_COMBAT_COVID19` + `SC2_STEPHENSON_2021` + `SC2_REN_2021_COVID_PBMC` + `SC2_YOSHIDA_2022_COVID`)**:
   - Shares `18,620` harmonized Ensembl genes across `~370` unique clinical donors (verified `0` duplicate donors between Yoshida and Stephenson; drop 6 `LPS_90mins` ex-vivo rows in Stephenson, drop 22 `10X 3'` rows in Ren, apply strictly per-donor `log1p(CPM)` normalization).
   - Enables leave-one-cohort-out (`UnseenGroup` by study) cross-country COVID-19 host-response validation, mitigating the tiny `N=64–68` standalone constraints on Yoshida and acute-Ren.
2. **Pooled 10-Cohort CRC Gut Microbiome Taxonomic vs Functional Views (`MICROBIOME`)**:
   - `microbiome_crc_metacyc_pathways` (`n=1,340`, 10 studies, 8 countries, HUMAnN3 MetaCyc pathways) is already shipped as a single study-grouped `UnseenGroup` definition (`TBD -> Yes`).
   - Its 10 constituent `microbiome_crc_*` species modules (`n=53–509` each) share `100%` (`1,340/1,340`) of the same subjects and align cleanly across `1,081` MetaPhlAn3 species; upstream `phlame_colorectal_cancer_metagenome` (`TBD -> Yes`) already represents the pooled taxonomic CRC view (`PROV-6` decision surfaced in `## Review`).
